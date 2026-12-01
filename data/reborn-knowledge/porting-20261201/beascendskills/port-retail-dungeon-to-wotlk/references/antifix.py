# -*- coding: utf-8 -*-
"""OCCFIX1A: neutralise the retail occluder groups on every ported map.
The 3.3.5 client turns each triangle of a group named "antiportal" into a horizon line that hides everything below it
(CMapObjGroup::HandleAntiportal -> CWorldView::AddOccluder). Retail occluders are closed volumes inside rocks, so
open scenery disappears as the camera moves. With every vertex at z 0 the client builds no line; nothing else changes."""
import io, os, sys, struct, collections, pickle, shutil
import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
LIVE = u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\TwoFormsTables'
OUT = r'D:\_zsdc\dung\occfix'
setup()
cached = raw


def read(fid):
    p = os.path.join(LIVE, '%d.bin' % fid)
    return open(p, 'rb').read() if os.path.exists(p) else cached(fid)


def need(fids, tag):
    fetch([f for f in fids if f and read(f) is None], tag)


def walk(b, start, end):
    o = start
    while o + 8 <= end:
        n = struct.unpack_from('<I', b, o + 4)[0]
        yield b[o:o + 4], o + 8, n
        o += 8 + n


def occluders(g):
    """CMapObjGroup::HandleAntiportal in float32: number of horizon lines the client would build from this file."""
    for t, o, n in walk(g, 0, len(g)):
        if t == b'PGOM':
            sub = {t2: (o2, n2) for t2, o2, n2 in walk(g, o + 68, o + n)}
            vo, vn = sub[b'TVOM']
            V = np.frombuffer(g, '<f4', vn // 4, vo).reshape(-1, 3)
            if b'IVOM' not in sub:
                io_, in_ = sub[b'XVOM']
                I = np.frombuffer(g, '<u4', in_ // 4, io_)
            else:
                io_, in_ = sub[b'IVOM']
                I = np.frombuffer(g, '<u2', in_ // 2, io_)
            z = V[I[:len(I) // 3 * 3], 2].reshape(-1, 3)
            h = ((z[:, 1] + z[:, 2]) + z[:, 0]) * np.float32(0.33333334)
            return int(((z > h[:, None]).sum(1) >= 2).sum()), (vo, vn), len(z)


parts = lambda b: {t: d for t, d in chunks(b)}
MAPS = [(13, 5660542, u'创始人要塞(测试图)'), (12175, 2577041, u'流放者离岛'), (12570, 4637866, u'禁忌离岛'), (12694, 5413167, u'哈籁尼尔'), (12859, 6380645, u'夺目谷副本')]
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
done, report = {}, []
for mapid, wdt, label in MAPS:
    need([wdt], 'occ_wdt')
    a = parts(read(wdt))[b'DIAM']
    objs = [struct.unpack_from('<8I', a, i * 32)[1] for i in range(4096)]
    objs = [f for f in objs if f]
    need(objs, 'occ_obj%d' % mapid)
    place = {}
    unread = sum(read(f) is None for f in objs)
    for f in objs:
        b = read(f)
        if not b:
            continue
        for t, d in chunks(b):
            if t == b'FDOM':
                for k in range(len(d) // 64):
                    fid, uid = struct.unpack_from('<2I', d, k * 64)
                    place[uid] = fid
    use = collections.Counter(place.values())
    need(list(use), 'occ_root%d' % mapid)
    roots = {f: read(f) for f in use}
    lost = sum(v is None for v in roots.values())
    groupids = {}
    for f, root in roots.items():
        if root:
            c = parts(root)
            n = struct.unpack_from('<I', c[b'DHOM'], 4)[0]
            groupids[f] = (struct.unpack_from('<%dI' % n, c[b'DIFG']), c.get(b'NGOM', b''))
    need([g for ids, _ in groupids.values() for g in ids], 'occ_grp%d' % mapid)
    files, lines, builds, odd, glost = set(), 0, set(), collections.Counter(), 0
    for f, (ids, names) in groupids.items():
        for g in ids:
            gb = read(g)
            if not gb:
                glost += 1
                continue
            m = parts(gb)[b'PGOM']
            o = struct.unpack_from('<I', m, 0)[0]
            name = names[o:names.find(b'\0', o)] if o < len(names) else b''
            if name != b'antiportal':
                if b'antiportal' in name.lower() or struct.unpack_from('<I', m, 8)[0] & 0x4000000:
                    odd[name] += 1
                continue
            count, (vo, vn), tris = occluders(gb)
            files.add(g)
            builds.add(f)
            lines += count * use[f]
            if g not in done:
                fixed = bytearray(gb)
                fixed[vo:vo + vn] = bytes(vn)
                assert occluders(bytes(fixed))[0] == 0 and len(fixed) == len(gb) and fixed[:vo] == gb[:vo] and fixed[vo + vn:] == gb[vo + vn:]
                open(os.path.join(OUT, '%d.bin' % g), 'wb').write(bytes(fixed))
                done[g] = os.path.exists(os.path.join(LIVE, '%d.bin' % g))
    row = dict(map=mapid, label=label, buildings=len(use), occluding=len(builds), placements=sum(use[f] for f in builds), files=len(files), lines=lines, unread=(unread, lost, glost), odd=dict(odd))
    report.append(row)
    print(row)
print('files to write', len(done), '| replacing files already in the overlay', sum(done.values()))
pickle.dump(dict(done=done, report=report), open(OUT + '.pkl', 'wb'))
