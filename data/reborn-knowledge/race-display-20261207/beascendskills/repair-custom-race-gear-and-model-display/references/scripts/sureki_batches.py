# SUREKIBODY1A: female Sureki body sections carry 27 stacked batches; keep only the base batch (layer 0).
import struct,sys,hashlib,collections
src=open(sys.argv[1],'rb').read();d=bytearray(src)
hdr=list(struct.unpack_from('<4s11I',d,0));bn,bo=struct.unpack_from('<II',d,36);sn,so=struct.unpack_from('<II',d,28)
B=[bytes(d[bo+24*i:bo+24*i+24]) for i in range(bn)]
P=[struct.unpack('<BBH6H4H',b) for b in B]
per=collections.Counter(p[3] for p in P)
bad={s for s,n in per.items() if n>=20}
assert bad=={0,8,9,10,12} and all(per[s]==27 for s in bad),per
keep=[b for b,p in zip(B,P) if p[3] not in bad or p[7]==0]
for s in bad: assert sum(struct.unpack('<BBH6H4H',b)[3]==s for b in keep)==1
d[bo:bo+24*len(keep)]=b''.join(keep)
d[bo+24*len(keep):bo+24*bn]=bytes(24*(bn-len(keep)))
struct.pack_into('<I',d,36,len(keep))
assert len(d)==len(src)
open(sys.argv[2],'wb').write(d)
print('batches',bn,'->',len(keep),'sha',hashlib.sha256(d).hexdigest()[:16],'src',hashlib.sha256(src).hexdigest()[:16])
