"""Append a small rigid cape to the exact Snagtooth 126 M2 and its only skin.

Based on the repository's SETHCAPE append-only method. Run from the repo root.
"""
from pathlib import Path
import math
import struct

source = Path('snagtooth-intake/stage/after/Patch-YJ.mpq/custom/snagtooth')
out = Path('workfix/snagtooth_20261201/Patch-YJ.mpq/custom/snagtooth')
out.mkdir(parents=True, exist_ok=True)
original = (source / 'snagtooth.m2').read_bytes()
skin_original = (source / 'snagtooth00.skin').read_bytes()
assert original[:4] == b'MD20' and struct.unpack_from('<I', original, 4)[0] == 264
assert skin_original[:4] == b'SKIN'

model = bytearray(original)
skin = bytearray(skin_original)
def header(blob, offset):
    return struct.unpack_from('<II', blob, offset)
def align(blob, to=16):
    blob.extend(b'\0' * (-len(blob) % to))

nv, ov = header(model, 0x3c)
nt, ot = header(model, 0x50)
nr, orepl = header(model, 0x68)
nm, om = header(model, 0x70)
nlookup, olookup = header(model, 0x80)
nuv, ouv = header(model, 0x88)
nb, ob = header(model, 0x78)
bone_count, bone_offset = header(model, 0x2c)
assert nv == 2071 and nt == 3 and nm == 4
assert [struct.unpack_from('<I', model, ot + i*16)[0] for i in range(nt)] == [11, 0, 12]
replacements = list(struct.unpack_from(f'<{nr}H', model, orepl))
assert replacements[2] == 0xffff
bone_lookup = struct.unpack_from(f'<{nb}H', model, ob)
assert bone_lookup[0] == 2
assert bone_count == 115 and nb == 220
existing_keys = {struct.unpack_from('<I', original, bone_offset+i*88)[0] for i in range(bone_count)}
assert not existing_keys.intersection(range(36,41))

# Five neutral animation bones, parented beneath the chest and each other.
# CapePhysics finds keys 36..40 by bone records, not by the key lookup table.
# Bone 95 is an authored static helper: it carries valid empty animation tracks.
align(model)
new_bone_offset = len(model)
model.extend(original[bone_offset:bone_offset+bone_count*88])
chain_pivots = [(-0.31,0.0,1.00),(-0.34,0.0,0.89),(-0.37,0.0,0.78),(-0.40,0.0,0.67),(-0.43,0.0,0.56)]
for k,pivot in enumerate(chain_pivots):
    bone = bytearray(original[bone_offset+95*88:bone_offset+96*88])
    struct.pack_into('<I',bone,0,36+k)
    struct.pack_into('<I',bone,4,0)
    struct.pack_into('<h',bone,8,2 if k==0 else bone_count+k-1)
    struct.pack_into('<3f',bone,76,*pivot)
    model.extend(bone)
struct.pack_into('<II',model,0x2c,bone_count+5,new_bone_offset)

# The old body sections keep their original 60-bone window. New cape sections
# use a private five-bone window, so existing skin properties cannot drift.
align(model)
new_bone_lookup_offset = len(model)
model.extend(original[ob:ob+nb*2])
model.extend(struct.pack('<5H',*range(bone_count,bone_count+5)))
struct.pack_into('<II',model,0x78,nb+5,new_bone_lookup_offset)

# Local X is forward. At the shoulder the back is around X=-0.29; the cape
# hangs behind X=-0.39 and fans gently toward the hem, clear of the back.
rows, columns = 12, 12
vertices = []
for row in range(rows+1):
    t = row / rows
    z = 1.00 - 0.44*t
    centre = -0.31 - 0.125*t
    half_width = 0.13 + 0.115*t
    for col in range(columns+1):
        side = 2*col/columns-1
        # Longitudinal folds follow the wearer; the middle pleat is deepest.
        x = centre - 0.028*(1-t)*math.cos(3*math.pi*side) + 0.012*side*side
        y = side*half_width
        u = 0.25 + 0.74*(1-abs(side))
        vertices.append((x,y,z,u,0.99*t))
triangles = []
for row in range(rows):
    for col in range(columns):
        a = row*(columns+1)+col
        b = a+1
        c = a+columns+1
        d = c+1
        triangles.extend(((a,c,b),(b,c,d)))
assert len(vertices) == 169 and len(triangles) == 288

# Per-vertex normals retain the fold highlights. A constant normal made the
# previous grid look like a flat rectangular card even where X varied.
normal_sum=[[0.0,0.0,0.0] for _ in vertices]
for a,b,c in triangles:
    p,q,r=vertices[a],vertices[b],vertices[c]
    edge1=[q[i]-p[i] for i in range(3)]
    edge2=[r[i]-p[i] for i in range(3)]
    normal=[edge1[1]*edge2[2]-edge1[2]*edge2[1],
            edge1[2]*edge2[0]-edge1[0]*edge2[2],
            edge1[0]*edge2[1]-edge1[1]*edge2[0]]
    for index in (a,b,c):
        for axis in range(3):normal_sum[index][axis]+=normal[axis]
normals=[]
for n in normal_sum:
    length=math.sqrt(sum(a*a for a in n)) or 1.0
    n=[a/length for a in n]
    if n[0]>0:n=[-a for a in n]
    n=[0.72*n[0]-0.28,0.72*n[1],0.72*n[2]]
    length=math.sqrt(sum(a*a for a in n)) or 1.0
    normals.append(tuple(a/length for a in n))

def cape_weights(z):
    for k in range(4):
        top,lower=chain_pivots[k][2],chain_pivots[k+1][2]
        if z >= lower or k == 3:
            frac=max(0.0,min(1.0,(top-z)/(top-lower)))
            lower_weight=round(frac*255)
            return (255-lower_weight,lower_weight,0,0),(k,k+1,0,0)
    raise AssertionError('cape row outside chain')

align(model)
new_vertex_offset = len(model)
model.extend(original[ov:ov+nv*48])
for (x,y,z,u,v),normal in zip(vertices,normals):
    weights,bones=cape_weights(z)
    model.extend(struct.pack('<3f4B4B3f4f',x,y,z,*weights,*bones,*normal,u,v,0.0,0.0))
struct.pack_into('<II',model,0x3c,nv+len(vertices),new_vertex_offset)

align(model)
new_texture_offset = len(model)
model.extend(original[ot:ot+nt*16])
model.extend(struct.pack('<4I',2,0,0,0))
struct.pack_into('<II',model,0x50,nt+1,new_texture_offset)

lookup = list(struct.unpack_from(f'<{nlookup}H', original, olookup)) + [nt]
align(model)
lookup_offset = len(model)
model.extend(struct.pack(f'<{len(lookup)}H',*lookup))
struct.pack_into('<II',model,0x80,len(lookup),lookup_offset)

replacements[2] = nt
align(model)
repl_offset = len(model)
model.extend(struct.pack(f'<{len(replacements)}H',*replacements))
struct.pack_into('<II',model,0x68,len(replacements),repl_offset)

align(model)
material_offset = len(model)
model.extend(original[om:om+nm*4])
model.extend(struct.pack('<HH',4,0))  # double sided, opaque
struct.pack_into('<II',model,0x70,nm+1,material_offset)
uv_lookup = list(struct.unpack_from(f'<{nuv}H',original,ouv))
uv0 = uv_lookup.index(0)

ni,oi = header(skin,4)
ntri,otri = header(skin,12)
np,op = header(skin,20)
ns,os = header(skin,28)
nu,ou = header(skin,36)
assert (ni,np,ns,nu) == (2071,2071,2,2)
assert ntri == 8094 and ni+len(vertices)<65536 and ntri+len(triangles)*3<65536
indices = list(struct.unpack_from(f'<{ni}H',skin,oi)) + list(range(nv,nv+len(vertices)))
new_triangles = [ni+i for triangle in triangles for i in triangle]
align(skin,4); new_oi=len(skin)
skin.extend(struct.pack(f'<{len(indices)}H',*indices))
align(skin,4); new_otri=len(skin)
skin.extend(skin_original[otri:otri+ntri*2])
skin.extend(struct.pack(f'<{len(new_triangles)}H',*new_triangles))
align(skin,4); new_op=len(skin)
skin.extend(skin_original[op:op+np*4])
skin.extend(b''.join(bytes(cape_weights(z)[1]) for x,y,z,u,v in vertices))
sample_section = skin_original[os:os+48]
sections = bytearray(skin_original[os:os+ns*48])
cx = sum(v[0] for v in vertices)/len(vertices)
cz = sum(v[2] for v in vertices)/len(vertices)
radius = max(math.dist((v[0],v[1],v[2]),(cx,0,cz)) for v in vertices)
for geoset in range(1501,1511):
    section = bytearray(sample_section)
    struct.pack_into('<6H',section,0,geoset,0,ni,len(vertices),ntri,len(new_triangles))
    struct.pack_into('<2H',section,12,5,nb)
    struct.pack_into('<3f',section,20,cx,0,cz)
    struct.pack_into('<3f',section,32,cx,0,cz)
    struct.pack_into('<f',section,44,radius)
    sections.extend(section)
align(skin,4); new_os=len(skin)
skin.extend(sections)

sample_unit = list(struct.unpack_from('<BbHHHHHHHHHHH',skin_original,ou))
units = bytearray(skin_original[ou:ou+nu*24])
for index in range(10):
    unit = sample_unit.copy()
    unit[3]=ns+index
    unit[4]=0
    unit[5]=0xffff
    unit[6]=nm
    unit[7]=0
    unit[8]=1
    unit[9]=len(lookup)-1
    unit[10]=uv0
    unit[11]=unit[12]=0
    units.extend(struct.pack('<BbHHHHHHHHHHH',*unit))
align(skin,4); new_ou=len(skin)
skin.extend(units)
for offset,count,pointer in ((4,len(indices),new_oi),(12,ntri+len(new_triangles),new_otri),(20,np+len(vertices),new_op),(28,ns+10,new_os),(36,nu+10,new_ou)):
    struct.pack_into('<II',skin,offset,count,pointer)

(out/'snagtooth.m2').write_bytes(model)
(out/'snagtooth00.skin').write_bytes(skin)
print('cape ready',len(model),len(skin),'geosets',list(range(1501,1511)))
