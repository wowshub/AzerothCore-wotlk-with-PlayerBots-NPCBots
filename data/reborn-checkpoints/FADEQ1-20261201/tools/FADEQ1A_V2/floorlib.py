# -*- coding: utf-8 -*-
"""Real floor height near the camps: the server's own collision models plus the terrain.  Executed inside build.py."""
_code = open(r'D:\_zsdc\gil\gate2\cross.py', encoding='utf-8').read()
_code = _code[_code.index('def spawns():'):_code.index("if __name__ == '__main__':")]
_code = _code.replace("'12654_*.vmtile'", "'907_*.vmtile'").replace("assert b[:8] == b'VMAP_4.7', b[:8]", "assert b[:6] == b'VMAP_4', b[:8]")
V = J(SRV, 'Data', 'vmaps')
MID = 32 * 533.3333333
_vm = dict(os=os, math=math, struct=struct, glob=glob, V=V, MID=MID)
exec(_code, _vm)
_surf = collections.defaultdict(list)                  # 4 yd cell -> up facing triangles


def load_floors(areas):
    """areas: [(x, y, radius)]"""
    cache, used = {}, 0
    for pos, rot, scale, box, name in _vm['spawns']():
        if box:
            gx, gy = (MID - box[3], MID - box[0]), (MID - box[4], MID - box[1])
            if not any(gx[0] <= x + r and gx[1] >= x - r and gy[0] <= y + r and gy[1] >= y - r for x, y, r in areas):
                continue
        elif not any(math.hypot(MID - pos[0] - x, MID - pos[1] - y) < r + 60 for x, y, r in areas):
            continue
        name = name.rstrip(chr(0))                      # some records keep their end marker
        if name not in cache:
            has = os.path.exists(J(V, name + '.vmo')) or os.path.exists(J(V, name))
            cache[name] = list(_vm['triangles'](name)) if has else []          # models without collision have no file
        M = _vm['matrix'](rot)
        used += 1
        for tri in cache[name]:
            w = []
            for v in tri:
                p = [sum(M[i][k] * v[k] for k in range(3)) * scale + pos[i] for i in range(3)]
                w.append((MID - p[0], MID - p[1], p[2]))
            a, b, c = w
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            length = math.sqrt(nx * nx + ny * ny + nz * nz)
            if not length or abs(nz) / length < 0.6:
                continue
            x0, x1, y0, y1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0]), min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
            if not any(x0 <= x + r and x1 >= x - r and y0 <= y + r and y1 >= y - r for x, y, r in areas):
                continue
            for i in range(int(x0 // 4), int(x1 // 4) + 1):
                for j in range(int(y0 // 4), int(y1 // 4) + 1):
                    _surf[i, j].append((a, b, c))
    return used


def floors_at(x, y):
    out = []
    for a, b, c in _surf.get((int(x // 4), int(y // 4)), []):
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-9:
            continue
        u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
        v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
        if u >= -1e-5 and v >= -1e-5 and u + v <= 1 + 1e-5:
            out.append(u * a[2] + v * b[2] + (1 - u - v) * c[2])
    out.append(terrain(x, y))
    return sorted(out)


def floor_near(x, y, z, reach=2.5):
    """the highest floor not above z + 1.0, if it is within reach of z"""
    under = [f for f in floors_at(x, y) if f <= z + 1.0]
    return under[-1] if under and abs(under[-1] - z) <= reach else None


def solid(x, y, z):
    """a floor at (x, y) near height z that is flat around and has nothing stuck through the person standing there"""
    h = floor_near(x, y, z)
    if h is None:
        return None
    for dx, dy in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2)):
        n = floor_near(x + dx, y + dy, h, 0.5)
        if n is None or abs(n - h) > 0.45:
            return None
    if any(h + 0.3 < f < h + 2.4 for f in floors_at(x, y)):
        return None
    return h
