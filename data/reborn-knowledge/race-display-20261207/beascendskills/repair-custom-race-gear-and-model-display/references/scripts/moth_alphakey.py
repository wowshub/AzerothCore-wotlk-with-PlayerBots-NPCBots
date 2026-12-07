# MOTHWING1A: draw the two alpha-blended moth parts (wings, plumes) as alpha-tested, depth-writing geometry
import struct, sys, hashlib
src=open(sys.argv[1],'rb').read(); d=bytearray(src)
nm,om=struct.unpack_from('<II',d,0x70)
for idx,old,new in ((1,(20,2),(4,1)),(5,(16,2),(0,1))):
    assert struct.unpack_from('<HH',d,om+4*idx)==old,(idx,'unexpected source')
    struct.pack_into('<HH',d,om+4*idx,*new)
# wing opacity track 1 is a constant 0.8, which sits below the alpha-test reference: make it 1.0
n,o=struct.unpack_from('<II',d,88); assert n==2
_,_,_,_,vn,vo=struct.unpack_from('<HhIIII',d,o+20)
count=0
for k in range(vn):
    c,p=struct.unpack_from('<II',d,vo+8*k)
    for j in range(c):
        assert struct.unpack_from('<h',d,p+2*j)[0]==26214
        struct.pack_into('<h',d,p+2*j,32767); count+=1
assert len(d)==len(src)
open(sys.argv[2],'wb').write(d)
print('keys',count,'changed bytes',sum(a!=b for a,b in zip(src,d)),'sha256',hashlib.sha256(d).hexdigest()[:16],'src',hashlib.sha256(src).hexdigest()[:16])
