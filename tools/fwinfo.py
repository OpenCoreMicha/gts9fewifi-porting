#!/usr/bin/env python3
# Read-only parsers for stock firmware inspection: Samsung PIT, Android DTBO table, LP (super) metadata.
# Formats: Heimdall libpit (PIT), AOSP system/libufdt dt_table.h (DTBO), AOSP liblp metadata_format.h (LP).
import struct, sys

def pit(path):
    d = open(path, 'rb').read()
    magic, count = struct.unpack_from('<II', d, 0)
    print(f'magic=0x{magic:08x} entries={count} filesize={len(d)} header_extra={d[8:28]!r}')
    print(f'{"name":<20}{"file":<24}{"bin":>4}{"dev":>4}{"id":>4}{"attr":>5}{"upd":>4}{"start_blk":>11}{"blocks":>10}{"size_MiB":>11}')
    for i in range(count):
        o = 28 + i * 132
        bt, dev, ident, attr, upd, start, blocks, foff, fsize = struct.unpack_from('<9I', d, o)
        name = d[o+36:o+68].split(b'\0')[0].decode()
        fn = d[o+68:o+100].split(b'\0')[0].decode()
        # UFS PIT block unit is 4096 bytes (dev type 8 = UFS); value printed raw, MiB assumes 4096
        print(f'{name:<20}{fn:<24}{bt:>4}{dev:>4}{ident:>4}{attr:>5}{upd:>4}{start:>11}{blocks:>10}{blocks*4096/1048576:>11.2f}')

def dtbo(path):
    d = open(path, 'rb').read()
    (magic, total, hsz, esz, cnt, eoff, page, ver) = struct.unpack_from('>8I', d, 0)
    print(f'magic=0x{magic:08x} total_size={total} header_size={hsz} entry_size={esz} count={cnt} page_size={page} version={ver}')
    for i in range(cnt):
        sz, off, ident, rev, c0, c1, c2, c3 = struct.unpack_from('>8I', d, eoff + i * esz)
        print(f'  entry {i}: size={sz} offset={off} id=0x{ident:x} rev=0x{rev:x} custom0=0x{c0:x} custom1=0x{c1:x} custom2=0x{c2:x} custom3=0x{c3:x}')
    return d, eoff, esz, cnt

def dtbo_extract(path, outprefix):
    d, eoff, esz, cnt = dtbo(path)
    for i in range(cnt):
        sz, off = struct.unpack_from('>2I', d, eoff + i * esz)
        open(f'{outprefix}{i}.dtb', 'wb').write(d[off:off+sz])

def lp(path):
    f = open(path, 'rb')
    f.seek(4096); g = f.read(4096)
    gm, gsz = struct.unpack_from('<II', g, 0)
    mmax, slots, lbs = struct.unpack_from('<III', g, 40)
    print(f'geometry magic=0x{gm:08x} metadata_max_size={mmax} slot_count={slots} logical_block_size={lbs}')
    f.seek(4096 * 3); h = f.read(mmax)
    hm, major, minor, hsize = struct.unpack_from('<IHHI', h, 0)
    tables_size = struct.unpack_from('<I', h, 44)[0]
    desc = [struct.unpack_from('<III', h, 80 + 12 * k) for k in range(4)]
    flags = struct.unpack_from('<I', h, 128)[0] if hsize >= 132 else 0
    print(f'header magic=0x{hm:08x} version={major}.{minor} header_size={hsize} tables_size={tables_size} flags=0x{flags:x}')
    t = h[hsize:hsize + tables_size]
    (po, pn, pe), (xo, xn, xe), (go, gn, ge), (bo, bn, be) = desc
    groups = []
    for i in range(gn):
        name = t[go+i*ge:go+i*ge+36].split(b'\0')[0].decode()
        gflags, gmax = struct.unpack_from('<IQ', t, go + i*ge + 36)
        groups.append(name); print(f'group {i}: {name} flags=0x{gflags:x} maximum_size={gmax}')
    for i in range(bn):
        o = bo + i*be
        first, align, aoff, size = struct.unpack_from('<QIIQ', t, o)
        name = t[o+24:o+60].split(b'\0')[0].decode()
        print(f'block_device {i}: {name} size={size} first_logical_sector={first} alignment={align} alignment_offset={aoff}')
    total = 0; parts = {}
    for i in range(pn):
        o = po + i*pe
        name = t[o:o+36].split(b'\0')[0].decode()
        attr, fx, nx, gi = struct.unpack_from('<IIII', t, o + 36)
        exts = []
        for k in range(nx):
            ns, tt, td, ts = struct.unpack_from('<QIQI', t, xo + (fx+k)*xe)
            exts.append((ns, td))
        parts[name] = exts
        secs = sum(e[0] for e in exts)
        total += secs * 512
        print(f'partition {name:<20} group={groups[gi]:<20} attr=0x{attr:x} extents={nx} size={secs*512}')
    print(f'sum of partition sizes={total}')
    return parts

def lp_extract(path, outdir, names):
    import os
    parts = lp(path)
    f = open(path, 'rb')
    for name, exts in parts.items():
        if names and name not in names: continue
        with open(os.path.join(outdir, name + '.img'), 'wb') as o:
            for secs, start in exts:
                f.seek(start * 512); left = secs * 512
                while left:
                    b = f.read(min(left, 1 << 24)); o.write(b); left -= len(b)
        print('extracted', name)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'pit': pit(sys.argv[2])
    elif cmd == 'dtbo': dtbo(sys.argv[2])
    elif cmd == 'dtbo-extract': dtbo_extract(sys.argv[2], sys.argv[3])
    elif cmd == 'lp': lp(sys.argv[2])
    elif cmd == 'lp-extract': lp_extract(sys.argv[2], sys.argv[3], sys.argv[4:])
