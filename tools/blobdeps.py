#!/usr/bin/env python3
# Dependency closure of stock vendor ELF blobs (read-only).
# For each root blob, follow DT_NEEDED through the stock vendor tree and classify every
# library as: in stock vendor (path), available from the system side (system.img / LineageOS
# out dir / VNDK list), or MISSING (needs a shim, stub or another blob).
#
# usage: blobdeps.py <stock_vendor_root> <system_libs_dir_or_list>... -- <root blob path>...
#   stock_vendor_root: extracted stock vendor (contains lib64/, bin/, ...)
#   system side: directories whose *.so names count as provided, or text files with one name per line
import os, subprocess, sys

def needed(path):
    out = subprocess.run(['readelf', '-dW', path], capture_output=True, text=True).stdout
    return [l.split('[')[1].split(']')[0] for l in out.splitlines() if '(NEEDED)' in l]

def main():
    args = sys.argv[1:]
    sep = args.index('--')
    vroot, sysargs, roots = args[0], args[1:sep], args[sep + 1:]
    vendor_libs = {}
    for sub in ('lib64', 'lib64/hw', 'lib64/egl'):
        d = os.path.join(vroot, sub)
        if os.path.isdir(d):
            for f in os.listdir(d):
                vendor_libs.setdefault(f, os.path.join(sub, f))
    system = set()
    for a in sysargs:
        if os.path.isdir(a):
            for dp, _, fs in os.walk(a):
                system.update(f for f in fs if f.endswith('.so'))
        elif os.path.isfile(a):
            system.update(l.strip() for l in open(a) if l.strip() and not l.startswith('#'))
    seen, todo = set(), []
    vend, sysd, missing = set(), set(), {}
    for r in roots:
        todo.append((r, os.path.join(vroot, r.split('vendor/', 1)[-1]) if not os.path.isabs(r) else r))
    while todo:
        name, path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        for lib in needed(path):
            if lib in vendor_libs:
                rel = 'vendor/' + vendor_libs[lib]
                if rel not in vend:
                    vend.add(rel)
                    todo.append((rel, os.path.join(vroot, vendor_libs[lib])))
            elif lib in system:
                sysd.add(lib)
            else:
                missing.setdefault(lib, set()).add(os.path.basename(path))
    print('# vendor blobs needed (%d)' % len(vend))
    for v in sorted(vend):
        print(v)
    print('\n# provided by system side (%d): %s' % (len(sysd), ' '.join(sorted(sysd))))
    print('\n# MISSING (%d) -> shim/stub/blob needed' % len(missing))
    for m, users in sorted(missing.items()):
        print('%-45s used by: %s' % (m, ', '.join(sorted(users))))

if __name__ == '__main__':
    main()
