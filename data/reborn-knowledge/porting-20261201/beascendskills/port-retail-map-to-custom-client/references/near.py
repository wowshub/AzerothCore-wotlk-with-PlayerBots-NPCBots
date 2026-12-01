import struct,glob,os,sys
sys.stdout.reconfigure(encoding='utf-8')
PX,PY,PZ=6020.53,-3207.81,123.87
def ch(d,o=0,e=None):
    e=e or len(d)
    while o+8<=e:
        t=d[o:o+4][::-1];s=struct.unpack('<I',d[o+4:o+8])[0];yield t,o+8,s;o+=8+s
for f in glob.glob('D:/_zsdc/forbidden/obj0/*.adt'):
    d=open(f,'rb').read()
    for t,o,s in ch(d):
        if t==b'MODF':
            for k in range(s//64):
                b=o+k*64
                fd,uid=struct.unpack('<II',d[b:b+8])
                pos=struct.unpack('<3f',d[b+8:b+20]);rot=struct.unpack('<3f',d[b+20:b+32])
                mn=struct.unpack('<3f',d[b+32:b+44]);mx=struct.unpack('<3f',d[b+44:b+56])
                fl,ds,ns=struct.unpack('<HHH',d[b+56:b+62])
                gx=17066.666-pos[2];gy=17066.666-pos[0];gz=pos[1]
                # bbox in adt coords -> game
                x0,x1=sorted([17066.666-mx[2],17066.666-mn[2]]);y0,y1=sorted([17066.666-mx[0],17066.666-mn[0]]);z0,z1=mn[1],mx[1]
                if x0-30<=PX<=x1+30 and y0-30<=PY<=y1+30 and z0-60<=PZ<=z1+60:
                    print(os.path.basename(f),'wmo',fd,'pos',round(gx),round(gy),round(gz),'bbox X',round(x0),round(x1),'Y',round(y0),round(y1),'Z',round(z0),round(z1),'flags',hex(fl),'ds',ds,'ns',ns,'rot',[round(r) for r in rot])
