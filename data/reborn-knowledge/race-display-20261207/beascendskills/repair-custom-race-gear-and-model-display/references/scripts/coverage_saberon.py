# Saberon reader rejects the whole table if any mask is >=128 (it has no foot shell): strip bit 7, drop empty rows.
import struct,hashlib
def load(p):
    d=open(p,'rb').read();m,v,n=struct.unpack_from('<III',d,0);assert m==0x56434253 and v==1 and len(d)==12+8*n
    return [struct.unpack_from('<II',d,12+8*i) for i in range(n)]
def reader(rows,limit):   # same rules as the client code
    if len(rows)>65536: return {}
    out={}
    for i,v in rows:
        if not i or not v or v>=limit: return {}
        out[i]=v
    return out
src=load('dk/EsteriaDrakonidCoverage.bin')
rows=[(i,v&127) for i,v in src if v&127]
out=struct.pack('<III',0x56434253,1,len(rows))+b''.join(struct.pack('<II',*r) for r in rows)
open('dk/EsteriaSaberonCoverage.bin','wb').write(out)
print('V1 file read by Saberon code :',len(reader(src,128)),'rows')
print('V2 file read by Saberon code :',len(reader(load('dk/EsteriaSaberonCoverage.bin'),128)),'rows')
print('original read by Saberon code:',len(reader(load('dk/Patch-YB.mpq__EsteriaDrakonidCoverage.bin') if False else load('dk/orig_cov.bin'),128)),'rows')
print('Drakonid file read by Drakonid code:',len(reader(src,256)),'rows')
print('rows with foot bit in V1',sum(v>=128 for i,v in src),'sha',hashlib.sha256(out).hexdigest()[:16])
S=reader(rows,128)
for label,g in (('mage T14',(112504,113448)),('druid T14',(111909,111907)),('mage T7?',(54268,53664))):
    m=0
    for x in g:m|=S.get(x,0)
    print(label,bin(m))
