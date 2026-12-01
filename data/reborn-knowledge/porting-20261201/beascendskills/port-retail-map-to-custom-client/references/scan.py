import struct,collections
rows=[l.split() for l in open('tiles_root.txt')]
land={};areas=collections.Counter();ch={}
for tx,ty,fd in rows:
    tx,ty=int(tx),int(ty)
    d=open('raw/%s.adt'%fd,'rb').read();o=0;zs=[]
    while o+8<=len(d):
        t=d[o:o+4][::-1];s=struct.unpack('<I',d[o+4:o+8])[0]
        if t==b'MCNK':
            a=struct.unpack('<I',d[o+8+0x34:o+8+0x38])[0]
            ix,iy=struct.unpack('<II',d[o+8+4:o+8+12])
            pos=struct.unpack('<3f',d[o+8+0x68:o+8+0x74])
            p=o+8+128;e=o+8+s;hs=None
            while p+8<=e:
                tt=d[p:p+4][::-1];ss=struct.unpack('<I',d[p+4:p+8])[0]
                if tt==b'MCVT': hs=struct.unpack('<145f',d[p+8:p+8+580]);break
                p+=8+ss
            if hs:
                zs.append((pos[2]+min(hs),pos[2]+max(hs)));areas[a]+=1
                ch[(tx,ty,ix,iy)]=(pos,a,pos[2]+hs[72])
        o+=8+s
    land[(tx,ty)]=(min(z[0] for z in zs),max(z[1] for z in zs)) if zs else None
