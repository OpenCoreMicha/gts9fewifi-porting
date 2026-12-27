#!/usr/bin/env python3
# Static symbol check for extracted vendor blobs (read-only).
# For every ELF in the given vendor trees, list undefined dynamic symbols and try to resolve them
# against: the other shipped blobs, LLNDK ABI dumps (platform/current), former-VNDK ABI dumps
# (newest vndk/<N>, an approximation of today's source-built vendor variants), and prebuilt
# compat libraries (hardware/lineage/compat/vndk/...). Libraries that are built from source for
# the vendor (Exynos HALs etc.) cannot be checked before a build and are reported separately.
#
# usage: symcheck.py <android_top> <vendor_tree>...
import json, os, re, subprocess, sys
from collections import defaultdict

def elf_syms(path):
    out = subprocess.run(['readelf', '-W', '--dyn-syms', path], capture_output=True, text=True).stdout
    und, defs = set(), set()
    for l in out.splitlines():
        f = l.split()
        if len(f) < 8 or not f[0].rstrip(':').isdigit():
            continue
        bind, ndx, name = f[4], f[6], f[7]
        name = name.split('@')[0]
        if ndx == 'UND':
            if bind != 'WEAK' and name:
                und.add(name)
        elif name:
            defs.add(name)
    return und, defs

def needed(path):
    out = subprocess.run(['readelf', '-dW', path], capture_output=True, text=True).stdout
    return [l.split('[')[1].split(']')[0] for l in out.splitlines() if '(NEEDED)' in l]

def is_elf(p):
    try:
        with open(p, 'rb') as f:
            return f.read(4) == b'\x7fELF'
    except OSError:
        return False

def lsdump_syms(path):
    d = json.load(open(path))
    return {e['name'] for e in d.get('elf_functions', [])} | {e['name'] for e in d.get('elf_objects', [])}

def main():
    top, trees = sys.argv[1], sys.argv[2:]
    providers = {}      # lib name -> (source, symbols)
    abi = os.path.join(top, 'prebuilts/abi-dumps')
    vndk_dirs = sorted((d for d in os.listdir(os.path.join(abi, 'vndk')) if d.isdigit()), key=int)
    # oldest first, so newer dumps overwrite: each library uses the newest dump that has it
    for v in vndk_dirs:
        d = os.path.join(abi, 'vndk', v, '64/arm64/source-based')
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith('.so.lsdump'):
                    providers[f[:-7]] = ('vndk' + v, lsdump_syms(os.path.join(d, f)))
    d = os.path.join(abi, 'platform/current/64/arm64/source-based')
    for f in os.listdir(d):
        if f.endswith('.so.lsdump'):
            providers[f[:-7]] = ('llndk-current', lsdump_syms(os.path.join(d, f)))
    compat = os.path.join(top, 'hardware/lineage/compat')
    for dp, _, fs in os.walk(compat):
        for f in fs:
            p = os.path.join(dp, f)
            if f.endswith('.so') and '/arm64/' in p and is_elf(p):
                providers[f] = ('lineage-compat', elf_syms(p)[1])
    blobs = {}
    for t in trees:
        for dp, _, fs in os.walk(os.path.join(t, 'proprietary')):
            for f in fs:
                p = os.path.join(dp, f)
                if is_elf(p) and not os.path.islink(p):
                    blobs[os.path.relpath(p, os.path.join(t, 'proprietary'))] = p
    blob_by_name = {}
    for rel, p in blobs.items():
        und, defs = elf_syms(p)
        blob_by_name.setdefault(os.path.basename(rel), (rel, defs))
    unknown_libs = defaultdict(set)
    missing = defaultdict(lambda: defaultdict(set))
    checked = 0
    for rel, p in sorted(blobs.items()):
        und, _ = elf_syms(p)
        need = needed(p)
        pool, unknown = set(), []
        # transitive closure over shipped blobs, known providers
        seen, todo = set(), list(need)
        while todo:
            lib = todo.pop()
            if lib in seen:
                continue
            seen.add(lib)
            if lib in blob_by_name:
                pool |= blob_by_name[lib][1]
                todo += needed(blobs[blob_by_name[lib][0]])
            elif lib in providers:
                pool |= providers[lib][1]
            else:
                unknown.append(lib)
        for lib in unknown:
            unknown_libs[lib].add(rel)
        if unknown:
            continue  # cannot judge this blob fully before a build
        checked += 1
        for s in sorted(und - pool):
            src = ','.join(sorted(l for l in need if l in providers and providers[l][0].startswith(('vndk', 'llndk')))) or 'blobs'
            missing[rel][src].add(s)
    from collections import Counter
    print('provider sources:', dict(Counter(v[0] for v in providers.values())))
    print(f'providers: {sum(1 for v in providers.values() if v[0].startswith("vndk"))} former-VNDK, '
          f'{sum(1 for v in providers.values() if v[0]=="llndk-current")} LLNDK (current), '
          f'{sum(1 for v in providers.values() if v[0]=="lineage-compat")} lineage compat; blobs: {len(blobs)}')
    print(f'fully checkable blobs: {checked}; blobs depending on libraries built from source here: {len(blobs)-checked}')
    print('\n# blobs with unresolved symbols')
    if not missing:
        print('  none')
    for rel, d in sorted(missing.items()):
        n = sum(len(v) for v in d.values())
        print(f'  {rel}: {n} unresolved')
        for src, syms in d.items():
            for s in sorted(syms)[:12]:
                print(f'      {s}')
            if len(syms) > 12:
                print(f'      ... {len(syms)-12} more')
    print('\n# libraries not checkable before a build (source-built or unknown), with users')
    for lib, users in sorted(unknown_libs.items()):
        print(f'  {lib}: {len(users)} blob(s)')

if __name__ == '__main__':
    main()
