# -*- coding: utf-8 -*-
"""FADE1B: give Fading Island its own readable copies of the five files the client cannot read, and point the island at them."""
import sys, struct, pickle, collections
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
LIB = r'D:\_zsdc\fading\fmtlib.py'
exec(open(LIB, encoding='utf-8').read())
FIX = J(W, 'fix1b')
shutil.rmtree(FIX, ignore_errors=True)
C = pickle.load(open(J(W, 'closure.pkl'), 'rb'))
res = C['res']
RETAIL = [r'World\wmo\Dungeon\KezanDungeon\8DU_KEZAN_HORDE_GOBLIN_LAUNCHPAD02.WMO',
          r'World\wmo\Zuldazar\Troll\8TR_ZANDALARI_SHIPMEDWRECKED01.WMO',
          r'World\wmo\Zuldazar\Troll\8TR_ZANDALARI_SHIPMEDWRECKED02.WMO']
MODELS = [r'Spells\6FX_BONFIRE_WIND.m2', r'World\KhazModan\Ironforge\PassiveDoodads\LavaSteam\LavaSteam.m2']
stem = lambda n: n.replace('/', B).rsplit('.', 1)[0].lower()


def renamed(name):
    head, tail = name.rsplit(B, 1)
    return head + B + 'F' + tail[1:]


def donor(name):
    tag, d = source(name)
    assert d is not None, name
    return d


new, newnames = collections.OrderedDict(), {}
effective = lambda n: new[n.lower()][1] if n.lower() in new else get(ours, n)[1]


def put(name, data):
    new[name.lower()] = (name, data)


# 1. the two models under their own names
for n in MODELS:
    m = renamed(n)
    assert get(ours, m)[1] is None, m
    d = donor(n)
    assert d[:4] == b'MD20' and struct.unpack_from('<I', d, 4)[0] == 264, n
    put(m, d)
    newnames[stem(n)] = m
    for v in range(struct.unpack_from('<I', d, 0x44)[0]):
        put(m[:-3] + '%02d.skin' % v, donor(n[:-3] + '%02d.skin' % v))
    ns, so = struct.unpack_from('<II', d, 0x1C)
    for i in range(ns):
        sid, sub = struct.unpack_from('<HH', d, so + i * 64)
        flags = struct.unpack_from('<I', d, so + i * 64 + 12)[0]
        if not flags & 0x130:
            a = source(n[:-3] + '%04d-%02d.anim' % (sid, sub))[1]
            assert a is not None, ('anim', n, sid, sub)
            put(m[:-3] + '%04d-%02d.anim' % (sid, sub), a)
# 2. the three buildings: donor root and groups under their own names
for n in RETAIL:
    m = renamed(n)
    assert get(ours, m)[1] is None, m
    d = donor(n)
    put(m, d)
    newnames[stem(n)] = m
    for g in range(struct.unpack_from('<I', wchunks(d)['MOHD'][0], 4)[0]):
        put(m[:-4] + '_%03d.wmo' % g, donor(n[:-4] + '_%03d.wmo' % g))


def repoint(data, tags):
    """change the first letter of the file name for every listed path that names one of ours; sizes and offsets stay"""
    out, o, hits = bytearray(data), 0, []
    while o + 8 <= len(data):
        n = struct.unpack_from('<I', data, o + 4)[0]
        if data[o:o + 4] in tags:
            p = o + 8
            for s in data[o + 8:o + 8 + n].split(b'\0'):
                text = s.decode('latin1')
                if text and stem(text) in newnames:
                    at = p + max(text.rfind(B), text.rfind('/')) + 1
                    out[at] = ord('F')
                    hits.append(text.split(B)[-1])
                p += len(s) + 1
        o += 8 + n
    return bytes(out), hits


# 3. everything of the island that names them: tiles, and building roots (the new ones too)
refs = collections.Counter()
todo = [(v['name'], (b'XDMM', b'OMWM')) for v in res.values() if v['name'].lower().endswith('.adt')]
todo += [(v['name'], (b'NDOM', b'BSOM')) for v in res.values() if v['kind'] == 'wmo' and stem(v['name']) not in newnames]
todo += [(name, (b'NDOM', b'BSOM')) for name, _ in list(new.values()) if name.lower().endswith('.wmo') and name[-8:-4].lstrip('_').isdigit() is False]
changed = []
for name, tags in todo:
    d = effective(name)
    assert d is not None, name
    e, hits = repoint(d, tags)
    if hits:
        assert len(e) == len(d)
        if name.lower() not in new:
            changed.append((name, d))
        put(name, e)
        refs.update(hits)
print('references moved:', dict(refs))
print('island files rewritten:', len(changed), [c[0].split(B)[-1] for c in changed])
assert all(any(h.lower().rsplit('.', 1)[0] == k.split(B)[-1] for h in refs) for k in map(stem, RETAIL)), 'a building is not referenced'
# 4. what the new buildings and models need and the client does not have
queue = [name for name, _ in new.values()]
while queue:
    name = queue.pop(0)
    d = effective(name)
    deps = []
    low = name.lower()
    if low.endswith('.wmo') and d[12:16] != b'PGOM':
        t = wchunks(d)
        deps = names_(t.get('MOTX', [b''])[0]) + [x.rsplit('.', 1)[0] + '.m2' for x in names_(t.get('MODN', [b''])[0])] + names_(t.get('MOSB', [b''])[0])
    elif low.endswith('.m2'):
        views = struct.unpack_from('<I', d, 0x44)[0]
        deps = [name[:-3] + '%02d.skin' % v for v in range(views)]
        cnt, ofs = struct.unpack_from('<II', d, 0x50)
        for i in range(cnt):
            tt, fl, ln, on = struct.unpack_from('<4I', d, ofs + i * 16)
            if tt == 0 and ln > 1:
                deps.append(d[on:on + ln - 1].decode('latin-1'))
    for x in deps:
        x = x.replace('/', B)
        if x and effective(x) is None:
            put(x, donor(x))
            queue.append(x)
            print('  added dependency', x)
# 5. check the result the way the client will see it
exec("def tags(d, o=0):" + open(r'D:\_zsdc\fading\fmtcheck.py', encoding='utf-8').read().split("def tags(d, o=0):")[1].split("bad, count, missing = [], 0, []")[0])
exec(open(r'D:\_zsdc\fading\fmtcheck.py', encoding='utf-8').read().split("res = C['res']")[1].split("def tags(d, o=0):")[0])
checked, bad, pending = set(), [], [v['name'] for v in res.values() if v['kind'] != 'map'] + [name for name, _ in new.values()]
skip = {stem(n) for n in RETAIL + MODELS}
for name in pending:
    if stem(name) in skip or name.lower() in checked or any(stem(name).startswith(s + '_') for s in map(stem, RETAIL)):
        continue
    checked.add(name.lower())
    d = effective(name)
    if d is None or name.lower().endswith('.anim') or name.lower().endswith('.adt'):
        continue
    why = problem(name, 'wmogroup' if d[12:16] == b'PGOM' else 'x', d)
    if why:
        bad.append((name, why))
    elif name.lower().endswith('.wmo') and d[12:16] != b'PGOM':
        errs = [e for e in check_pair(name, d, effective) if e != 'MODD fewer than header']
        if errs:
            bad.append((name, errs[:3]))
print('checked', len(checked), '| still unreadable', len(bad), bad[:10])
assert not bad
left = collections.Counter()
for name, tags_ in todo:
    left.update(repoint(effective(name), tags_)[1])
assert not left, left
pickle.dump(dict(new=new, changed=changed, refs=refs), open(J(W, 'fix1b.pkl'), 'wb'))
print('new or replaced files', len(new), 'MB %.2f' % (sum(len(d) for _, d in new.values()) / 1e6))
