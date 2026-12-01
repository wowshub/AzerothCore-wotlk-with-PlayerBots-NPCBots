# -*- coding: utf-8 -*-
"""Read only: what the community Fading Island patch carries, how it differs from the CoA client's map, and what our client already has."""
import ctypes, glob, os, sys, io, struct, pickle, collections, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
B = chr(92)
L = ctypes.WinDLL(r'D:\soft\python3.9\Lib\site-packages\pympq\StormLib.dll')
P = ctypes.c_void_p
for fn, args, res in (('SFileOpenArchive', [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(P)], ctypes.c_bool),
                      ('SFileOpenFileEx', [P, ctypes.c_char_p, ctypes.c_uint32, ctypes.POINTER(P)], ctypes.c_bool),
                      ('SFileHasFile', [P, ctypes.c_char_p], ctypes.c_bool),
                      ('SFileGetFileSize', [P, ctypes.POINTER(ctypes.c_uint32)], ctypes.c_uint32),
                      ('SFileReadFile', [P, ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p], ctypes.c_bool),
                      ('SFileCloseFile', [P], ctypes.c_bool), ('SFileCloseArchive', [P], ctypes.c_bool)):
    f = getattr(L, fn)
    f.argtypes, f.restype = args, res


def mpq(p):
    h = P()
    assert L.SFileOpenArchive(p, 0, 0x100 | 0x200 | 0x10000 | 0x20000, ctypes.byref(h)), p
    return h


def read(h, name):
    f = P()
    if not L.SFileOpenFileEx(h, name.encode('latin1'), 0, ctypes.byref(f)):
        return None
    size = L.SFileGetFileSize(f, None)
    buf = ctypes.create_string_buffer(size)
    got = ctypes.c_uint32()
    L.SFileReadFile(f, buf, size, ctypes.byref(got), None)
    L.SFileCloseFile(f)
    return buf.raw[:size] if got.value == size else None


PACK = u'D:\\game\\ascend\\coa新地图\\fading-island\\patch-ZZZZZB.MPQ'
pk = mpq(PACK)
listing = read(pk, '(listfile)')
names = [n for n in listing.decode('latin1').replace('\r', '').split('\n') if n and not n.startswith('(')] if listing else []
print('community patch files', len(names))
ext = collections.Counter(n.rsplit('.', 1)[-1].lower() for n in names)
print(dict(ext.most_common(10)))
tops = collections.Counter(B.join(n.split(B)[:2]).lower() for n in names)
print(tops.most_common(14))
for n in names:
    if n.lower().startswith(('dbfilesclient', 'interface')) or n.lower().endswith(('.trs', '.wdt', '.wdl')):
        print('  ', n)
        if len([x for x in names if x.lower().startswith('interface')]) > 60:
            break
inter = [n for n in names if n.lower().startswith('interface')]
mini = [n for n in names if 'minimap' in n.lower()]
print('interface', len(inter), inter[:6], '| minimap', len(mini), mini[:4])
# our client, in load priority order
ROOT = r'C:\000ref\WarcraftXL试装_client\Data'
ours = [(p[len(ROOT) + 1:], mpq(p)) for p in sorted(glob.glob(ROOT + B + '*') + glob.glob(ROOT + B + 'enUS' + B + '*')) if p.lower().endswith('.mpq') and os.path.isfile(p)]


def rank(a):
    n = os.path.basename(a).lower()
    return (0 if a.lower().startswith('enus') else 1 if not n.startswith('patch') else 2, len(n.split('.')[0]) > 7, n)


ours.sort(key=lambda x: rank(x[0]), reverse=True)
state = collections.Counter()
detail = {}
size = collections.Counter()
for n in names:
    d = read(pk, n)
    if d is None:
        state['unreadable'] += 1
        continue
    mine = None
    for a, h in ours:
        if L.SFileHasFile(h, n.encode('latin1')):
            mine = (a, read(h, n))
            break
    if mine is None:
        st = 'missing'
    elif mine[1] == d:
        st = 'same'
    else:
        st = 'different'
    state[st] += 1
    size[st] += len(d)
    detail[n] = (st, mine[0] if mine else None, len(d), hashlib.sha256(d).hexdigest())
print('against our client:', dict(state), {k: '%.0f MB' % (v / 1e6) for k, v in size.items()})
for st in ('different',):
    group = collections.Counter(n.rsplit('.', 1)[-1].lower() for n, v in detail.items() if v[0] == st)
    print(st, 'by type', dict(group), 'carriers', collections.Counter(v[1] for v in detail.values() if v[0] == st).most_common(8))
    print([n for n, v in detail.items() if v[0] == st and n.lower().endswith(('.m2', '.wmo', '.dbc', '.adt'))][:12])
# CoA client's own copy of the map
coa_root = r'D:\game\ascend\coaWOW\coawowClinet20260925OFFICIAL\Data'
coa = sorted(((os.path.basename(p), mpq(p)) for p in glob.glob(coa_root + B + '*') if p.lower().endswith('.mpq') and os.path.isfile(p)), key=lambda x: (x[0].lower().startswith('patch'), x[0].lower()), reverse=True)


def cread(n):
    for a, h in coa:
        if L.SFileHasFile(h, n.encode('latin1')):
            return a, read(h, n)
    return None, None


tiles = collections.Counter()
own = [n for n in names if n.lower().startswith('world' + B + 'maps' + B + 'azzararchipelago')]
for n in own:
    a, d = cread(n)
    tiles['absent in CoA client' if d is None else 'identical' if hashlib.sha256(d).hexdigest() == detail[n][3] else 'edited'] += 1
print('map folder files in the community patch', len(own), dict(tiles))


def wdt_tiles(d):
    mp = d.find(b'NIAM') + 8
    return {(k % 64, k // 64) for k in range(4096) if struct.unpack_from('<I', d, mp + k * 8)[0] & 1}, struct.unpack_from('<I', d, d.find(b'DHPM') + 8)[0]


W = 'World' + B + 'Maps' + B + 'AzzarArchipelago' + B + 'AzzarArchipelago.wdt'
for label, d in (('community', read(pk, W)), ('coa', cread(W)[1])):
    t, flags = wdt_tiles(d)
    print(label, 'wdt tiles', len(t), 'flags', hex(flags))
pickle.dump(dict(names=names, detail=detail), open(r'D:\_zsdc\fading\survey.pkl', 'wb'))
