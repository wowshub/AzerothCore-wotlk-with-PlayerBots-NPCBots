import struct,sys,os
sys.stdout.reconfigure(encoding='utf-8')
def ch(d,o=0,e=None):
    e=e or len(d)
    while o+8<=e:
        t=d[o:o+4][::-1];s=struct.unpack('<I',d[o+4:o+8])[0];yield t,o+8,s;o+=8+s
d=open('D:/_zsdc/forbidden/wmo/4235933.wmo','rb').read()
C={t:(o,s) for t,o,s in ch(d)}
print({t.decode():s for t,(o,s) in C.items()})
o,s=C[b'MOHD'];print('MOHD nMat,nGroups,nPortals,nLights,nDoodadNames,nDoodadDefs,nSets',struct.unpack('<7I',d[o:o+28]),'flags',hex(struct.unpack('<I',d[o+60:o+64])[0]))
o,s=C[b'GFID'];g=struct.unpack('<%dI'%(s//4),d[o:o+s]);print('groups',len(g))
o,s=C[b'MOGI'];n=s//32
rows=[]
for i in range(n):
    fl,x0,y0,z0,x1,y1,z1,nm=struct.unpack('<I6fi',d[o+i*32:o+i*32+32])
    rows.append((i,g[i] if i<len(g) else 0,hex(fl),round(x0),round(y0),round(z0),round(x1),round(y1),round(z1)))
for r in rows: print(r)
