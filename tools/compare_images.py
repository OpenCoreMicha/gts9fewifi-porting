#!/usr/bin/env python3
# Phase 4 check: compare our built images with stock X510XXSGEZI3 before anything is flashed.
# Read-only. Reports header versions, sizes vs partition sizes, cmdline/bootconfig, dtb/dtbo
# tables, ramdisk contents and kernel module lists, AVB descriptors, and logical partition
# sizes against the super group.
#
# usage: compare_images.py <stock_images_dir> <our_out_dir> [--work DIR]
#   stock_images_dir: firmware/X510XXSGEZI3/images (lz4-decompressed *.img + PIT)
#   our_out_dir:      out/target/product/gts9fewifi
import argparse, os, re, shutil, struct, subprocess, sys, tempfile

TOOLS = os.path.expanduser('~/android/tools')
UNPACK = [sys.executable, os.path.join(TOOLS, 'mkbootimg/unpack_bootimg.py')]
AVBTOOL = [sys.executable, os.path.join(TOOLS, 'avb/avbtool.py')]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fwinfo  # noqa: E402  (PIT/DTBO/LP parsers from this repo)

# Partition sizes from the stock PIT (GTS9FEWIFI_EUR_OPEN.pit, 4096-byte blocks)
PART = {'boot': 67108864, 'init_boot': 16777216, 'vendor_boot': 33554432,
        'recovery': 100663296, 'dtbo': 8388608, 'vbmeta': 65536, 'vbmeta_system': 65536}
SUPER_SIZE = 12817793024
GROUP_MAX = 12813598720

problems = []
def note(ok, msg):
    print(('  ok    ' if ok else '  DIFF  ') + msg)
    if not ok:
        problems.append(msg)

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def bootinfo(img, outdir):
    r = run(UNPACK + ['--boot_img', img, '--out', outdir, '--format=info'])
    run(UNPACK + ['--boot_img', img, '--out', outdir])
    info = {}
    for line in r.stdout.splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            info.setdefault(k.strip(), v.strip())
    return info

def cpio_list(path):
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        return set()
    data = run(['bash', '-c', f'(lz4 -dc "{path}" 2>/dev/null || gzip -dc "{path}" 2>/dev/null || cat "{path}") | cpio -t --quiet 2>/dev/null'])
    return set(l.strip() for l in data.stdout.splitlines() if l.strip())

def modules_load(files, d):
    for f in files:
        if f.endswith('modules.load'):
            return None  # path inside ramdisk; content read separately
    return None

def extract_member(ramdisk, member, outdir):
    os.makedirs(outdir, exist_ok=True)
    run(['bash', '-c', f'cd "{outdir}" && (lz4 -dc "{ramdisk}" 2>/dev/null || cat "{ramdisk}") | cpio -idm --quiet --no-absolute-filenames "{member}" 2>/dev/null'])
    p = os.path.join(outdir, member)
    return open(p).read().split() if os.path.isfile(p) else None

def compare_boot(name, stock, ours, work):
    print(f'\n== {name}.img')
    if not os.path.isfile(ours):
        note(False, f'{name}.img not built ({ours})'); return
    size = os.path.getsize(ours)
    note(size <= PART[name], f'size {size} <= partition {PART[name]}')
    s = bootinfo(stock, os.path.join(work, 'stock', name))
    o = bootinfo(ours, os.path.join(work, 'ours', name))
    for k in ('boot image header version', 'vendor boot image header version', 'page size',
              'kernel load address', 'ramdisk load address', 'kernel tags load address', 'dtb address'):
        if k in s or k in o:
            note(s.get(k) == o.get(k), f'{k}: stock={s.get(k)} ours={o.get(k)}')
    for k in ('command line args', 'vendor command line args'):
        if k in s or k in o:
            sv, ov = set((s.get(k) or '').split()), set((o.get(k) or '').split())
            note(sv == ov, f'{k}: stock={sorted(sv)} ours={sorted(ov)}')
    for k in ('os version', 'os patch level'):
        if k in s or k in o:
            print(f'  info  {k}: stock={s.get(k)} ours={o.get(k)}')
    for k in ('kernel_size', 'ramdisk size', 'dtb size', 'recovery dtbo size'):
        if k in s or k in o:
            print(f'  info  {k}: stock={s.get(k)} ours={o.get(k)}')
    sb = os.path.join(work, 'stock', name, 'bootconfig')
    ob = os.path.join(work, 'ours', name, 'bootconfig')
    if os.path.exists(sb) or os.path.exists(ob):
        sv = open(sb).read().split() if os.path.exists(sb) else []
        ov = open(ob).read().split() if os.path.exists(ob) else []
        note(sorted(sv) == sorted(ov), f'bootconfig: stock={sv} ours={ov}')

def compare_dtbo(stock, ours, label):
    print(f'\n== {label}')
    if not os.path.isfile(ours):
        note(False, f'{label} not built'); return
    def entries(p):
        d = open(p, 'rb').read()
        magic, total, hsz, esz, cnt, eoff = struct.unpack_from('>6I', d, 0)
        if magic != 0xd7b7ab1e:
            return None
        return [struct.unpack_from('>8I', d, eoff + i * esz)[4:6] for i in range(cnt)]
    se, oe = entries(stock), entries(ours)
    note(se == oe, f'DT table custom0/custom1: stock={se} ours={oe}')

def compare_ramdisk_modules(work):
    print('\n== vendor_boot ramdisk / modules')
    st = os.path.join(work, 'stock', 'vendor_boot')
    ou = os.path.join(work, 'ours', 'vendor_boot')
    def frags(d):
        rd = os.path.join(d, 'vendor-ramdisk-by-name')
        names = sorted(os.listdir(rd)) if os.path.isdir(rd) else []
        return {n: os.path.join(rd, n) for n in names}
    sf, of = frags(st), frags(ou)
    print(f'  info  fragments: stock={list(sf)} ours={list(of)}')
    for fs, fo in ((sf.get('ramdisk_dlkm'), of.get('ramdisk_dlkm')),):
        if fs and fo:
            sl = extract_member(fs, 'lib/modules/modules.load', os.path.join(work, 'x', 'sdlkm'))
            ol = extract_member(fo, 'lib/modules/modules.load', os.path.join(work, 'x', 'odlkm'))
            note(sl == ol, f'vendor_boot modules.load identical (stock {len(sl or [])}, ours {len(ol or [])})')
            if sl and ol and sl != ol:
                print('        only stock:', sorted(set(sl) - set(ol))[:20])
                print('        only ours :', sorted(set(ol) - set(sl))[:20])
    sp = os.path.join(st, 'vendor_ramdisk00'); op = os.path.join(ou, 'vendor_ramdisk00')
    if os.path.exists(sp) and os.path.exists(op):
        a, b = cpio_list(sp), cpio_list(op)
        print(f'  info  platform ramdisk files: stock={len(a)} ours={len(b)}')
        for f in sorted(x for x in a - b if 'firmware' in x or 'fstab' in x):
            note(False, f'platform ramdisk missing (stock has): {f}')

def compare_avb(stock_dir, out):
    print('\n== AVB')
    for v in ('vbmeta', 'vbmeta_system'):
        o = os.path.join(out, f'{v}.img')
        if not os.path.isfile(o):
            print(f'  info  {v}.img not built'); continue
        oi = run(AVBTOOL + ['info_image', '--image', o]).stdout
        si = run(AVBTOOL + ['info_image', '--image', os.path.join(stock_dir, f'{v}.img')]).stdout
        get = lambda t, k: (re.search(rf'^{k}:\s+(.*)$', t, re.M) or [None, None])[1]
        print(f'  info  {v}: flags stock={get(si, "Flags")} ours={get(oi, "Flags")}, '
              f'rollback stock={get(si, "Rollback Index")} ours={get(oi, "Rollback Index")}')
        note(get(oi, 'Rollback Index') == '0', f'{v} rollback index 0 (stock 0; never raise it)')
        parts = lambda t: sorted(set(re.findall(r'Partition Name:\s+(\S+)', t)))
        print(f'        descriptors stock={parts(si)}')
        print(f'        descriptors ours ={parts(oi)}')

def compare_super(out):
    print('\n== super / logical partitions')
    total = 0
    for p in ('system', 'system_ext', 'product', 'vendor', 'vendor_dlkm', 'odm', 'system_dlkm'):
        f = os.path.join(out, f'{p}.img')
        if os.path.isfile(f):
            sz = os.path.getsize(f)  # sparse images are converted by the caller if needed
            total += sz
            print(f'  info  {p}.img {sz}')
    if total:
        note(total <= GROUP_MAX, f'sum of logical images {total} <= group_basic {GROUP_MAX}')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stock'); ap.add_argument('out'); ap.add_argument('--work')
    a = ap.parse_args()
    work = a.work or tempfile.mkdtemp(prefix='cmpimg-')
    for name in ('recovery', 'boot', 'init_boot', 'vendor_boot'):
        compare_boot(name, os.path.join(a.stock, f'{name}.img'), os.path.join(a.out, f'{name}.img'), work)
    compare_dtbo(os.path.join(a.stock, 'dtbo.img'), os.path.join(a.out, 'dtbo.img'), 'dtbo.img')
    compare_dtbo(os.path.join(work, 'stock', 'vendor_boot', 'dtb'), os.path.join(work, 'ours', 'vendor_boot', 'dtb'), 'vendor_boot dtb')
    compare_ramdisk_modules(work)
    compare_avb(a.stock, a.out)
    compare_super(a.out)
    print(f'\n{len(problems)} difference(s) to explain. Work dir: {work}')
    for p in problems:
        print('  - ' + p)

if __name__ == '__main__':
    main()
