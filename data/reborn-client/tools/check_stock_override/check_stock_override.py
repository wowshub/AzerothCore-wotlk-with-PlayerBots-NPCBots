# -*- coding: utf-8 -*-
"""Read only. Does any custom patch of a 3.3.5 client occupy stock model paths in a way that breaks them?

  python check_stock_override.py [client root]

Reports
  1. folder patches (Data\\*.MPQ directories): every file that sits on a base-archive path with different content
  2. MPQ patches: every model on a base-archive path that is not in the old format (MD20, version 264)
Exit code 0 = nothing found, 1 = something to look at.
"""
import ctypes
import glob
import io
import os
import struct
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
DEFAULT_CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
STORMLIB = os.environ.get('STORMLIB', r'D:\soft\python3.9\Lib\site-packages\pympq\StormLib.dll')
BASE = ('common.mpq', 'common-2.mpq', 'expansion.mpq', 'lichking.mpq', 'patch.mpq', 'patch-2.mpq', 'patch-3.mpq')
# 2026-12-04 已核对: 版本 272 但带配套文件的两个老特效模型
KNOWN = (
    'world\\khazmodan\\ironforge\\passivedoodads\\lavasteam\\lavasteam.m2',
    'world\\generic\\passivedoodads\\particleemitters\\lavasmokeemitterb.m2',
)
L = ctypes.WinDLL(STORMLIB)
P = ctypes.c_void_p
for _fn, _args, _res in (('SFileOpenArchive', [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(P)], ctypes.c_bool),
                         ('SFileOpenFileEx', [P, ctypes.c_char_p, ctypes.c_uint32, ctypes.POINTER(P)], ctypes.c_bool),
                         ('SFileHasFile', [P, ctypes.c_char_p], ctypes.c_bool),
                         ('SFileGetFileSize', [P, ctypes.POINTER(ctypes.c_uint32)], ctypes.c_uint32),
                         ('SFileReadFile', [P, ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p], ctypes.c_bool),
                         ('SFileCloseFile', [P], ctypes.c_bool)):
    getattr(L, _fn).argtypes, getattr(L, _fn).restype = _args, _res


def open_mpq(path):
    h = P()
    return h if L.SFileOpenArchive(path, 0, 0x100 | 0x200 | 0x10000 | 0x20000, ctypes.byref(h)) else None


def read(h, name, limit=None):
    f = P()
    if not L.SFileOpenFileEx(h, name.encode('utf-8'), 0, ctypes.byref(f)):
        return None
    size = L.SFileGetFileSize(f, None)
    size = size if limit is None else min(size, limit)
    buf = ctypes.create_string_buffer(size or 1)
    got = ctypes.c_uint32()
    L.SFileReadFile(f, buf, size, ctypes.byref(got), None)
    L.SFileCloseFile(f)
    return buf.raw[:got.value]


def names(h):
    d = read(h, '(listfile)')
    if not d:
        return None
    return {x.strip().lower() for x in d.decode('latin1').replace(';', '\n').split('\n') if x.strip()}


def main():
    client = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CLIENT
    data = os.path.join(client, 'Data')
    if not os.path.isdir(data):
        print(u'找不到客户端 Data 目录: ' + data)
        return 2
    base, custom, folders = [], [], []
    for p in sorted(glob.glob(os.path.join(data, '*'))):
        n = os.path.basename(p)
        if not n.lower().endswith('.mpq'):
            continue
        if os.path.isdir(p):
            folders.append((n, p))
            continue
        h = open_mpq(p)
        if h is None:
            print(u'打不开(跳过): ' + n)
            continue
        (base if n.lower() in BASE else custom).append((n, h))
    stock_models = set()
    for n, h in base:
        listed = names(h)
        assert listed, 'base archive without listfile: ' + n
        stock_models |= {x for x in listed if x.endswith('.m2')}
    found = 0

    for fname, root in folders:
        hits = []
        for p, _, files in os.walk(root):
            for f in files:
                q = os.path.join(p, f)
                rel = os.path.relpath(q, root).replace('/', '\\')
                stock = None
                for n, h in base:
                    if L.SFileHasFile(h, rel.encode('utf-8')):
                        stock = h
                if stock is not None and read(stock, rel) != open(q, 'rb').read():
                    hits.append(rel)
        print(u'[文件夹补丁] %s: 占用原版路径且内容不同 %d 个' % (fname, len(hits)))
        for x in sorted(hits)[:40]:
            print(u'    ' + x)
        found += len(hits)

    for n, h in custom:
        listed = names(h)
        if listed is None:
            listed = [x for x in stock_models if L.SFileHasFile(h, x.encode('utf-8'))]
        else:
            listed = stock_models & listed
        bad = []
        for x in listed:
            d = read(h, x, 8)
            if x not in KNOWN and d and not (d[:4] == b'MD20' and struct.unpack_from('<I', d, 4)[0] == 264):
                bad.append((x, d[:4].decode('latin1')))
        if bad:
            print(u'[MPQ] %s: 原版路径上的非旧格式模型 %d 个' % (n, len(bad)))
            for x, k in sorted(bad)[:20]:
                print(u'    %s  (%s)' % (x, k))
        found += len(bad)
    print(u'完成: %s' % (u'没有发现问题' if not found else u'共 %d 项需要看' % found))
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
