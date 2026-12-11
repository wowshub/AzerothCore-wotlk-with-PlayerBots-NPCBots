# adds a stone "foundation" group (visible walls + collision) under a WMO house copy
import struct,math
DEPTH=7.0; TOP=0.15; TILE=5.0; INSET=0.2
def chunks(d,p=0):
    out=[]
    while p+8<=len(d):
        mg=d[p:p+4]; sz=struct.unpack_from('<I',d,p+4)[0]; out.append([mg[::-1],d[p+8:p+8+sz]]); p+=8+sz
    return out
def pack(lst): return b''.join(t[::-1]+struct.pack('<I',len(b))+b for t,b in lst)
def hull(pts):
    pts=sorted(set(pts))
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for p in pts:
        while len(lo)>1 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up)>1 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]          # counter-clockwise
def outline(groups):
    pts=[]
    for g in groups:
        sub=dict(chunks(dict(chunks(g))[b'MOGP'],68))
        for i in range(len(sub[b'MOVT'])//12):
            x,y,z=struct.unpack_from('<3f',sub[b'MOVT'],i*12)
            if -1.5<z<1.2: pts.append((round(x,2),round(y,2)))
    h=hull(pts)
    cx=sum(p[0] for p in h)/len(h); cy=sum(p[1] for p in h)/len(h)
    out=[]
    for x,y in h:
        d=math.hypot(x-cx,y-cy) or 1
        out.append((x-(x-cx)/d*INSET, y-(y-cy)/d*INSET))
    return out
RISE=0.35; TREAD=0.55
def doors(orig_root,outline_pts):
    """doorways = vertical portals between an outdoor and an indoor group, near ground level"""
    d=dict(chunks(orig_root))
    mopv=d.get(b'MOPV',b''); mopt=d.get(b'MOPT',b''); mopr=d.get(b'MOPR',b''); mogi=d[b'MOGI']
    refs={}
    for i in range(len(mopr)//8):
        pi,gi=struct.unpack_from('<HH',mopr,i*8); refs.setdefault(pi,[]).append(gi)
    found=[]
    for pi in range(len(mopt)//20):
        start,count,nx,ny,nz,_=struct.unpack_from('<HH4f',mopt,pi*20)
        gs=refs.get(pi,[])
        if len(gs)!=2 or abs(nz)>0.3: continue
        fl=[struct.unpack_from('<I',mogi,g*32)[0] for g in gs]
        inside=[g for g,f in zip(gs,fl) if f&0x2000]
        if len(inside)!=1: continue
        V=[struct.unpack_from('<3f',mopv,(start+k)*12) for k in range(count)]
        low=min(v[2] for v in V)
        if not -0.8<=low<=2.6: continue
        cx=sum(v[0] for v in V)/count; cy=sum(v[1] for v in V)/count
        L=math.hypot(nx,ny); nx,ny=nx/L,ny/L
        box=struct.unpack_from('<6f',mogi,inside[0]*32+4)
        if (cx-(box[0]+box[3])/2)*nx+(cy-(box[1]+box[4])/2)*ny<0: nx,ny=-nx,-ny
        width=max(abs((v[0]-cx)*-ny+(v[1]-cy)*nx) for v in V)*2
        if width<1.2: continue
        # distance from the doorway to the foundation outline
        best=None
        for k in range(len(outline_pts)):
            a,b=outline_pts[k],outline_pts[(k+1)%len(outline_pts)]
            ex,ey=b[0]-a[0],b[1]-a[1]
            den=nx*ey-ny*ex
            if abs(den)<1e-6: continue
            t=((a[0]-cx)*ey-(a[1]-cy)*ex)/den
            u=((a[0]-cx)*ny-(a[1]-cy)*nx)/den
            if t>=0 and -0.001<=u<=1.001 and (best is None or t<best): best=t
        if best is None or best>6.0: continue
        found.append(dict(x=cx+nx*best,y=cy+ny*best,z=low+0.05,nx=nx,ny=ny,w=min(max(width,2.4),4.0)))
    # one stair per entrance
    out=[]
    for f in sorted(found,key=lambda f:f['z']):
        if all(math.hypot(f['x']-g['x'],f['y']-g['y'])>4.0 for g in out): out.append(f)
    return out[:3]

def build(root,groups,material,stairs=()):
    ol=outline(groups)
    V=[];N=[];T=[];I=[];along=0.0
    bottom=TOP-DEPTH
    for k in range(len(ol)):
        a,b=ol[k],ol[(k+1)%len(ol)]
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<0.05: continue
        n=((b[1]-a[1])/L, -(b[0]-a[0])/L, 0.0)          # outward for a counter-clockwise outline
        u0,u1=along/TILE,(along+L)/TILE; along+=L
        quad=[(a[0],a[1],bottom),(b[0],b[1],bottom),(b[0],b[1],TOP),(a[0],a[1],TOP)]
        uv=[(u0,DEPTH/TILE),(u1,DEPTH/TILE),(u1,0),(u0,0)]
        for side in (1,-1):                              # both sides, so it never looks hollow
            s=len(V)
            V+=quad; T+=uv; N+=[(n[0]*side,n[1]*side,0.0)]*4
            tri=(0,1,2,0,2,3) if side==1 else (0,2,1,0,3,2)
            I+=[s+i for i in tri]
    skirt_faces=len(I)//3
    def quad(pts,normal,uvs):
        a,b,c=pts[0],pts[1],pts[2]
        e=[b[i]-a[i] for i in range(3)]; f=[c[i]-a[i] for i in range(3)]
        cr=(e[1]*f[2]-e[2]*f[1], e[2]*f[0]-e[0]*f[2], e[0]*f[1]-e[1]*f[0])
        order=(0,1,2,0,2,3) if sum(cr[i]*normal[i] for i in range(3))>0 else (0,2,1,0,3,2)
        s=len(V); V.extend(pts); N.extend([normal]*4); T.extend(uvs); I.extend(s+i for i in order)
    for st in stairs:
        nx,ny=st['nx'],st['ny']; px,py=-ny,nx; half=st['w']/2
        count=int(math.ceil((st['z']-bottom)/RISE))
        def P(dist,side,z): return (st['x']+nx*dist+px*side, st['y']+ny*dist+py*side, z)
        for k in range(count):
            z=st['z']-k*RISE; d0=k*TREAD; d1=d0+TREAD; zn=max(z-RISE,bottom)
            quad([P(d0,-half,z),P(d1,-half,z),P(d1,half,z),P(d0,half,z)],(0,0,1),[(0,d0/TILE),(0,d1/TILE),(st['w']/TILE,d1/TILE),(st['w']/TILE,d0/TILE)])
            quad([P(d1,-half,zn),P(d1,half,zn),P(d1,half,z),P(d1,-half,z)],(nx,ny,0),[(0,(st['z']-zn)/TILE),(st['w']/TILE,(st['z']-zn)/TILE),(st['w']/TILE,(st['z']-z)/TILE),(0,(st['z']-z)/TILE)])
            for sd in (-1,1):
                quad([P(d0,sd*half,bottom),P(d1,sd*half,bottom),P(d1,sd*half,z),P(d0,sd*half,z)],(px*sd,py*sd,0),
                     [(d0/TILE,(st['z']-bottom)/TILE),(d1/TILE,(st['z']-bottom)/TILE),(d1/TILE,(st['z']-z)/TILE),(d0/TILE,(st['z']-z)/TILE)])
    drawn_index=len(I); drawn_verts=len(V)
    drawn_faces=drawn_index//3
    # invisible walking ramps over the steps (collision only)
    for st in stairs:
        nx,ny=st['nx'],st['ny']; px,py=-ny,nx; half=st['w']/2
        run=(st['z']-bottom)/RISE*TREAD
        pts=[(st['x']+px*-half,st['y']+py*-half,st['z']+0.02),(st['x']+nx*run+px*-half,st['y']+ny*run+py*-half,bottom),
             (st['x']+nx*run+px*half,st['y']+ny*run+py*half,bottom),(st['x']+px*half,st['y']+py*half,st['z']+0.02)]
        quad(pts,(nx*0.54,ny*0.54,0.84),[(0,0)]*4)
    assert len(V)<65535
    nf=len(I)//3
    # steps are walked on through the ramp, so only the skirt and the ramps are collision faces
    solid=list(range(skirt_faces))+list(range(drawn_faces,nf))
    lo=[min(v[i] for v in V) for i in range(3)]; hi=[max(v[i] for v in V) for i in range(3)]
    sub=[[b'MOPY',bytes([0x20,material])*skirt_faces+bytes([0x24,material])*(drawn_faces-skirt_faces)+bytes([0x08,0xFF])*(nf-drawn_faces)],
         [b'MOVI',struct.pack('<%dH'%len(I),*I)],
         [b'MOVT',b''.join(struct.pack('<3f',*v) for v in V)],
         [b'MONR',b''.join(struct.pack('<3f',*v) for v in N)],
         [b'MOTV',b''.join(struct.pack('<2f',*v) for v in T)],
         [b'MOBA',struct.pack('<6hIHHHBB',*[int(math.floor(x)) for x in lo],*[int(math.ceil(x)) for x in hi],0,drawn_index,0,drawn_verts-1,0,material)],
         [b'MOBN',struct.pack('<HhhHIf',4,-1,-1,len(solid),0,0.0)],
         [b'MOBR',struct.pack('<%dH'%len(solid),*solid)]]
    # header copied from an existing group (fog / liquid fields), then overwritten
    hdr=bytearray(dict(chunks(groups[-1]))[b'MOGP'][:68])
    struct.pack_into('<I',hdr,8,0x1|0x8|0x40)
    struct.pack_into('<6f',hdr,12,*lo,*hi)
    struct.pack_into('<6H',hdr,36,0,0,0,0,1,0)           # no portals, one exterior batch
    group=pack([[b'MVER',struct.pack('<I',17)],[b'MOGP',bytes(hdr)+pack(sub)]])
    rc=chunks(root)
    for c in rc:
        if c[0]==b'MOHD':
            m=bytearray(c[1])
            struct.pack_into('<I',m,4,struct.unpack_from('<I',m,4)[0]+1)
            box=list(struct.unpack_from('<6f',m,36))
            for i in range(3): box[i]=min(box[i],lo[i]); box[i+3]=max(box[i+3],hi[i])
            struct.pack_into('<6f',m,36,*box); c[1]=bytes(m); newbox=box
        elif c[0]==b'MOGI':
            c[1]=c[1]+struct.pack('<I6fi',0x8|0x40,*lo,*hi,-1)
    return pack(rc),group,newbox,len(ol),nf

def add_material(root,texture):
    rc=chunks(root); d=dict(rc)
    motx=bytearray(d[b'MOTX'])
    off=len(motx); motx+=texture.encode('latin1')+b'\0'
    while len(motx)%4: motx+=b'\0'
    idx=len(d[b'MOMT'])//64; assert idx<255
    mat=bytearray(64)
    struct.pack_into('<4I',mat,0,0,0,0,off)
    struct.pack_into('<I',mat,24,off)
    struct.pack_into('<I',mat,28,0xFF969696)
    for c in rc:
        if c[0]==b'MOTX': c[1]=bytes(motx)
        elif c[0]==b'MOMT': c[1]=c[1]+bytes(mat)
        elif c[0]==b'MOHD':
            m=bytearray(c[1]); struct.pack_into('<I',m,0,struct.unpack_from('<I',m,0)[0]+1); c[1]=bytes(m)
    return pack(rc),idx

CELL=0.5
def entrances(groups,ol,indoor,grow=True,lo_h=0.9):
    """walk outwards from inside the house: where the walk reaches the outline there is an entrance"""
    tris=[]
    for gi,g in enumerate(groups):
        sub=dict(chunks(dict(chunks(g))[b'MOGP'],68))
        V=[struct.unpack_from('<3f',sub[b'MOVT'],i*12) for i in range(len(sub[b'MOVT'])//12)]
        I=struct.unpack('<%dH'%(len(sub[b'MOVI'])//2),sub[b'MOVI']); py=sub[b'MOPY']
        for t in range(len(py)//2):
            flags,mat=py[t*2],py[t*2+1]
            if flags&0x04 and not flags&0x08: continue          # detail faces do not block
            a,b,c=(V[I[t*3+k]] for k in range(3))
            if max(a[2],b[2],c[2])<-2 or min(a[2],b[2],c[2])>8: continue
            e=[b[i]-a[i] for i in range(3)]; f=[c[i]-a[i] for i in range(3)]
            n=(e[1]*f[2]-e[2]*f[1], e[2]*f[0]-e[0]*f[2], e[0]*f[1]-e[1]*f[0])
            L=math.sqrt(sum(x*x for x in n))
            if L<1e-6: continue
            tris.append((a,b,c,abs(n[2])/L,gi))
    def samples(a,b,c):
        long=max(math.dist(a,b),math.dist(b,c),math.dist(a,c)); n=int(long/0.2)+1
        for i in range(n+1):
            for j in range(n+1-i):
                u,v=i/n,j/n
                yield tuple(a[k]+(b[k]-a[k])*u+(c[k]-a[k])*v for k in range(3))
    floors={}
    for a,b,c,up,gi in tris:
        if up<0.7: continue
        for x,y,z in samples(a,b,c):
            if -1.5<z<3.0:
                floors.setdefault((round(x/CELL),round(y/CELL)),[]).append((z,gi))
    # ground floor height: the most common walkable height, indoor groups first
    def histogram(only):
        h={}
        for cell,zs in floors.items():
            for z,gi in set((round(z*4)/4,gi) for z,gi in zs):
                if -1.0<=z<=2.0 and (not only or gi in only): h[z]=h.get(z,0)+1
        return h
    hist=histogram(indoor)
    if sum(hist.values())<40:                     # the indoor part is upstairs: use the whole ground floor
        indoor=set(); hist=histogram(indoor)
    if not hist: return []
    floor=max(hist,key=hist.get)
    def inside(x,y):
        hit=False
        for k in range(len(ol)):
            a,b=ol[k],ol[(k+1)%len(ol)]
            if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: hit=not hit
        return hit
    blocked=set()
    for a,b,c,up,gi in tris:
        if max(a[2],b[2],c[2])<floor+lo_h or min(a[2],b[2],c[2])>floor+2.2: continue
        for x,y,z in samples(a,b,c):
            if floor+lo_h<=z<=floor+2.2: blocked.add((round(x/CELL),round(y/CELL)))
    wide={(i+di,j+dj) for i,j in blocked for di,dj in (((0,0),(1,0),(-1,0),(0,1),(0,-1)) if grow else ((0,0),))}
    seeds=[cell for cell,zs in floors.items() if cell not in wide and inside(cell[0]*CELL,cell[1]*CELL)
           and any(abs(z-floor)<0.3 and (not indoor or gi in indoor) for z,gi in zs)]
    if not seeds: return []
    cx=sum(s[0] for s in seeds)/len(seeds); cy=sum(s[1] for s in seeds)/len(seeds)
    seeds.sort(key=lambda s:(s[0]-cx)**2+(s[1]-cy)**2)
    seen=set(seeds[:max(1,len(seeds)//3)]); todo=list(seen); exits=set()
    while todo:
        i,j=todo.pop()
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
            nxt=(i+di,j+dj)
            if nxt in seen or nxt in wide: continue
            seen.add(nxt)
            if not inside(nxt[0]*CELL,nxt[1]*CELL): exits.add((i,j)); continue
            todo.append(nxt)
    # group neighbouring exit cells, one stair per group
    left=set(exits); runs=[]
    while left:
        grp=[left.pop()]; k=0
        while k<len(grp):
            i,j=grp[k]; k+=1
            for di in (-2,-1,0,1,2):
                for dj in (-2,-1,0,1,2):
                    if (i+di,j+dj) in left: left.remove((i+di,j+dj)); grp.append((i+di,j+dj))
        runs.append(grp)
    found=[]
    for grp in sorted(runs,key=len,reverse=True):
        if len(grp)<2: continue
        mx=sum(i for i,_ in grp)/len(grp)*CELL; my=sum(j for _,j in grp)/len(grp)*CELL
        best=None
        for k in range(len(ol)):
            a,b=ol[k],ol[(k+1)%len(ol)]
            ex,ey=b[0]-a[0],b[1]-a[1]; L2=ex*ex+ey*ey
            if L2<0.01: continue
            u=max(0.0,min(1.0,((mx-a[0])*ex+(my-a[1])*ey)/L2))
            px,py_=a[0]+ex*u,a[1]+ey*u; d=math.hypot(mx-px,my-py_)
            if best is None or d<best[0]: best=(d,px,py_,ey/math.sqrt(L2),-ex/math.sqrt(L2),math.sqrt(L2))
        _,px,py_,nx,ny,edge=best
        # floor height just inside that spot
        near=[z for di in range(-3,4) for dj in range(-3,4) for z,_g in floors.get((round((px-nx*1.0)/CELL)+di,round((py_-ny*1.0)/CELL)+dj),[]) if z<=floor+0.6]
        top=(max(near) if near else floor)+0.02
        width=min(max(len(grp)*CELL,2.4),4.0)
        if all(math.hypot(px-g['x'],py_-g['y'])>6.0 for g in found):
            found.append(dict(x=px,y=py_,z=top,nx=nx,ny=ny,w=width))
        if len(found)==3: break
    return found
