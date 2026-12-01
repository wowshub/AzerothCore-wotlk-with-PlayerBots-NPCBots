# -*- coding: utf-8 -*-
"""Client assets for map 907: renumbered terrain, every file our client lacks, stand-ins for files nobody has,
occluder groups of the imported buildings flattened, sky boxes. Writes out/assets and assets.pkl."""
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
import numpy as np
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
from PIL import Image

C = pickle.load(open(J(W, 'closure.pkl'), 'rb'))
res = C['res']
A = J(OUT, 'assets')
shutil.rmtree(A, ignore_errors=True)
files = {}          # client path -> origin
count = collections.Counter()


def put(name, data, origin):
    key = name.replace('/', B)
    assert data is not None, name
    # a path with a drive letter or ".." would be written outside the work folder
    assert ':' not in key and '..' not in key.split(B) and not os.path.isabs(key), ('unsafe client path', key)
    save(J(A, key), data)
    files[key.lower()] = (key, origin)
    count[origin.split()[0]] += 1


# ---- terrain with our own area numbers
retagged = collections.Counter()
for key, v in res.items():
    if v['kind'] != 'map':
        continue
    origin, d = source(v['name'])
    assert d, v['name']
    assert not find(ours, v['name'])[0], 'client already has ' + v['name']
    if v['name'].lower().endswith('.adt'):
        b = bytearray(d)
        n = 0
        for t, c, o in chunks(d):
            if t == b'KNCM':
                old = struct.unpack_from('<I', c, 0x34)[0]
                struct.pack_into('<I', b, o + 8 + 0x34, RETAG[old])
                retagged[old, RETAG[old]] += 1
                n += 1
        assert n == 256, (v['name'], n)
        d = bytes(b)
    put(v['name'], d, origin)
print('terrain files', sum(1 for v in res.values() if v['kind'] == 'map'), 'chunks renumbered', sum(retagged.values()))
# ---- models, buildings and textures the client lacks
for key, v in res.items():
    if v['kind'] == 'map' or v['ours'] or not v['src']:
        continue
    origin, d = source(v['name'])
    put(v['name'], d, origin)
# ---- sky boxes of the island lights
sky = [B.join(['environments', 'stars', n]) for n in ('7af_shaman_sky01.m2', '8dru_westerndrustsky01.m2')]
queue = list(sky)
while queue:
    name = queue.pop(0)
    if name.lower() in files or find(ours, name)[0]:
        continue
    origin, d = source(name)
    if d is None:
        print('sky box nobody has (its light rows will use no sky box):', name)
        continue
    put(name, d, origin)
    if name.lower().endswith('.m2'):
        assert d[:4] == b'MD20' and struct.unpack_from('<I', d, 4)[0] == 264
        for k in range(struct.unpack_from('<I', d, 0x44)[0]):
            queue.append(name[:-3] + '%02d.skin' % k)
        cnt, ofs = struct.unpack_from('<II', d, 0x50)
        for i in range(cnt):
            tt, fl, ln, on = struct.unpack_from('<4I', d, ofs + i * 16)
            if tt == 0 and ln > 1:
                t = d[on:on + ln - 1].decode('latin-1')
                if source(t)[1] is not None:
                    queue.append(t)
                else:
                    print('sky texture nobody has', t)
# ---- stand-ins for files neither the island's sources nor our client have (invisible model, plain texture)
stalker = B.join(['Creature', 'InvisibleStalker', 'InvisibleStalker'])
sm2 = get(ours, stalker + '.m2')[1]
assert sm2 and sm2[:4] == b'MD20' and struct.unpack_from('<I', sm2, 4)[0] == 264, 'no stock invisible model'
sviews = struct.unpack_from('<I', sm2, 0x44)[0]
skins = [get(ours, stalker + '%02d.skin' % k)[1] for k in range(sviews)]
assert all(skins)
plain = blp(Image.new('RGBA', (32, 32), (104, 96, 84, 255)), opaque=True)
ground = get(ours, B.join(['Tileset', 'Elwynn', 'ElwynnDirtBase2.blp']))[1] or get(ours, B.join(['Tileset', 'Elwynn', 'ElwynnDirtBase.blp']))[1] or plain
stub = collections.Counter()
lacking = []
for key, v in res.items():
    if v['ours'] or v['src'] or v['kind'] not in ('m2', 'blp') or ':' in v['name']:
        continue
    name = v['name']
    lacking.append((v['kind'], name))
    if v['kind'] == 'm2':
        put(name, sm2, 'standin model')
        for k, s in enumerate(skins):
            put(name[:-3] + '%02d.skin' % k, s, 'standin skin')
    else:
        put(name, ground if v['by'].lower().endswith('.adt') else plain, 'standin texture')
    stub[v['kind']] += 1
print('stand-ins', dict(stub), 'dirt texture used', ground is not plain)
# ---- references to an author's own drive: point the building at the same texture (same number) under a proper path
rewritten = {}
for key, v in res.items():
    if ':' not in v['name']:
        continue
    assert v['kind'] == 'blp' and v['by'].lower() in files, v
    tail = v['name'].split('_')[-1].lower()          # "4885803.blp"
    same = sorted(rel for k, (rel, o) in files.items() if k.startswith('dungeons' + B) and k.endswith('_' + tail))
    assert same, ('no replacement texture', v['name'])
    holder = J(A, files[v['by'].lower()][0])
    b = bytearray(open(holder, 'rb').read())
    old, new = v['name'].encode('latin-1'), same[0].encode('latin-1')
    at = bytes(b).lower().find(old.lower() + b'\0')
    assert at > 0 and len(new) <= len(old), (at, len(new), len(old))
    b[at:at + len(old)] = new + bytes(len(old) - len(new))
    save(holder, bytes(b))
    rewritten[key] = same[0]
    print('texture reference rewritten in', v['by'].split(B)[-1], '->', same[0])
# ---- occluder groups of imported buildings: vertices flattened so the client builds no occlusion lines
flat = []
for key, v in res.items():
    if v['kind'] != 'wmo' or v['ours'] or key not in files:
        continue
    d = open(J(A, files[key][0]), 'rb').read()
    p = {t: c for t, c, o in chunks(d)}
    names, info = p.get(b'NGOM', b''), p.get(b'IGOM', b'')
    for g in range(len(info) // 32):
        o = struct.unpack_from('<i', info, g * 32 + 28)[0]
        if o < 0 or names[o:names.find(b'\0', o)].lower() != b'antiportal':
            continue
        gkey = (v['name'][:-4] + '_%03d.wmo' % g).lower()
        assert gkey in files, ('antiportal group not imported', gkey)
        q = J(A, files[gkey][0])
        b = bytearray(open(q, 'rb').read())
        at = b.find(b'TVOM')
        assert at > 0
        size = struct.unpack_from('<I', b, at + 4)[0]
        b[at + 8:at + 8 + size] = bytes(size)
        save(q, bytes(b))
        flat.append(files[gkey][0])
print('occluder groups flattened', len(flat))
total = sum(os.path.getsize(J(A, k)) for k, o in files.values())
print('asset files', len(files), 'MB %.0f' % (total / 1e6), dict(count))
pickle.dump(dict(files=files, lacking=lacking, flat=flat, retagged=retagged, rewritten=rewritten), open(J(W, 'assets.pkl'), 'wb'))
