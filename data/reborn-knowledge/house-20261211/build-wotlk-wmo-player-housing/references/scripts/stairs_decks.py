exec(open('doors.py',encoding='utf-8').read())
import json,os
S1=S+'/h1/base.py'
code=open(S1,encoding='utf-8').read()
body='def build'+code.split('def build')[1].split('def add_material')[0]
# quad helper first, then floor slab + decks (solid), and the skirt is cut down where a walkway crosses it
a=body.index('    def quad(pts,normal,uvs):'); b=body.index('    for st in stairs:\n        nx,ny')
quadfn=body[a:b]; body=body[:a]+body[b:]
old_loop=body[body.index('    for k in range(len(ol)):'):body.index('    skirt_faces=len(I)//3')]
new_loop='''    def corridor(px_,py_):
        low=TOP
        for st in stairs:
            nx,ny=st['nx'],st['ny']
            lat=abs((px_-st['x'])*-ny+(py_-st['y'])*nx); fwd=(px_-st['x'])*nx+(py_-st['y'])*ny
            if lat<=st['w']/2+0.05 and fwd>=-(st.get('deck',0)+1.0): low=min(low,st['z']-0.06)
        return low
    for k in range(len(ol)):
        a,b=ol[k],ol[(k+1)%len(ol)]
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<0.05: continue
        n=((b[1]-a[1])/L, -(b[0]-a[0])/L, 0.0)
        cnt=max(1,int(math.ceil(L/0.4)))
        tops=[corridor(a[0]+(b[0]-a[0])*(i+0.5)/cnt,a[1]+(b[1]-a[1])*(i+0.5)/cnt) for i in range(cnt)]
        i=0
        while i<cnt:
            j=i
            while j<cnt and tops[j]==tops[i]: j+=1
            p0=(a[0]+(b[0]-a[0])*i/cnt,a[1]+(b[1]-a[1])*i/cnt); p1=(a[0]+(b[0]-a[0])*j/cnt,a[1]+(b[1]-a[1])*j/cnt)
            top=tops[i]; u0,u1=(along+L*i/cnt)/TILE,(along+L*j/cnt)/TILE
            q=[(p0[0],p0[1],bottom),(p1[0],p1[1],bottom),(p1[0],p1[1],top),(p0[0],p0[1],top)]
            uv=[(u0,DEPTH/TILE),(u1,DEPTH/TILE),(u1,0),(u0,0)]
            for side in (1,-1):
                s=len(V); V.extend(q); T.extend(uv); N.extend([(n[0]*side,n[1]*side,0.0)]*4)
                I.extend(s+t for t in ((0,1,2,0,2,3) if side==1 else (0,2,1,0,3,2)))
            i=j
        along+=L
    if slab is not None:
        cx_=sum(p[0] for p in ol)/len(ol); cy_=sum(p[1] for p in ol)/len(ol)
        for k in range(len(ol)):
            a,b=ol[k],ol[(k+1)%len(ol)]
            quad([(cx_,cy_,slab),(a[0],a[1],slab),(b[0],b[1],slab),(cx_,cy_,slab)],(0,0,1),[(cx_/TILE,cy_/TILE),(a[0]/TILE,a[1]/TILE),(b[0]/TILE,b[1]/TILE),(cx_/TILE,cy_/TILE)])
    for st in stairs:
        d_=st.get('deck',0)
        if d_<=0: continue
        nx,ny=st['nx'],st['ny']; px,py=-ny,nx; half=st['w']/2
        def D(dist,side,z): return (st['x']+nx*(dist-d_)+px*side, st['y']+ny*(dist-d_)+py*side, z)
        z=st['z']; lo_=-0.5
        quad([D(lo_,-half,z),D(d_,-half,z),D(d_,half,z),D(lo_,half,z)],(0,0,1),[(0,lo_/TILE),(0,d_/TILE),(st['w']/TILE,d_/TILE),(st['w']/TILE,lo_/TILE)])
        for sd in (-1,1):
            quad([D(0,sd*half,bottom),D(d_,sd*half,bottom),D(d_,sd*half,z),D(0,sd*half,z)],(px*sd,py*sd,0),[(0,(z-bottom)/TILE),(d_/TILE,(z-bottom)/TILE),(d_/TILE,0),(0,0)])
'''
body=body.replace(old_loop,quadfn+new_loop)
body=body.replace('def build(root,groups,material,stairs=()):','def build2(root,groups,material,stairs=(),slab=None):')
ns=dict(base.__dict__); exec(body,ns); build2=ns['build2']

AUTO={10604:[270],10606:[270],10608:None,11010:[180],11011:[0],11012:[45],11014:[0],11015:[0],11016:[0],11021:[0],11022:[0],11024:[0],11026:[0],11027:[0],
      11029:[0],11030:[0],11031:[0],11033:[0],11034:[0],11035:[0,180,270],11036:[0],11037:[270],11038:[0],11039:[180],11040:[0],11041:[0],11044:[0],11045:[0],11046:[0],11048:[0]}
NOFLOOR={11007:270,11013:0,11018:0,11019:0,11020:0}
def lateral_of(d,x,y): return x*-d[1]+y*d[0]
def spot(G,ol,z,ang,fixed=None,low=1.7):
    d=(round(math.cos(math.radians(ang)),6),round(math.sin(math.radians(ang)),6)); p=(-d[1],d[0])
    cells=[]
    xs=[q[0] for q in ol]; ys=[q[1] for q in ol]
    x=min(xs)-4
    while x<=max(xs)+4:
        y=min(ys)-4
        while y<=max(ys)+4:
            h=G.h(x,y,z-low,z+0.45)
            if h is not None: cells.append((x*d[0]+y*d[1],x*p[0]+y*p[1],h))
            y+=0.3
        x+=0.3
    if not cells: return None
    cx=sum(q[0] for q in ol)/len(ol); cy=sum(q[1] for q in ol)/len(ol); mid=cx*p[0]+cy*p[1]
    near=[c for c in cells if abs(c[1]-(fixed if fixed is not None else mid))<6]
    m=max(c[0] for c in near)
    tip=sorted(c[1] for c in near if c[0]>m-1.0)
    s=fixed if fixed is not None else tip[len(tip)//2]
    # threshold = the outermost piece of the model's own floor on this line
    far=exit_dist(ol,(p[0]*s,p[1]*s),d)
    reach=max([m+0.5]+([far+2.0] if far is not None else []))
    t=reach; floor=None
    while t>-40:
        x_,y_=d[0]*t+p[0]*s,d[1]*t+p[1]*s
        h=[G.h(d[0]*(t-k)+p[0]*s,d[1]*(t-k)+p[1]*s,z-low,z+0.45) for k in (0.0,0.25,0.5)]
        if all(v is not None for v in h): floor=h[0]; break
        t-=0.25
    if floor is None: return None
    tx,ty=d[0]*t+p[0]*s,d[1]*t+p[1]*s
    L=exit_dist(ol,(tx,ty),d) or 0.0
    return dict(x=tx+d[0]*L,y=ty+d[1]*L,z=floor+0.02,nx=d[0],ny=d[1],deck=L,w=3.0)
def plan(r):
    groups=r['groups']; ol=base.outline(groups); G=Grid(floors(groups)); cat=r['cat']
    if cat in NOFLOOR:
        a=NOFLOOR[cat]; d=(round(math.cos(math.radians(a)),6),round(math.sin(math.radians(a)),6))
        cx=sum(q[0] for q in ol)/len(ol); cy=sum(q[1] for q in ol)/len(ol)
        L=exit_dist(ol,(cx,cy),d)
        return [dict(x=cx+d[0]*L,y=cy+d[1]*L,z=0.1,nx=d[0],ny=d[1],deck=0.0,w=3.2)],0.08
    angs=AUTO.get(cat)
    if angs:
        z=None
        if cat==10606: z=1.9
        if z is None: z,_=floor_level(G,ol)
        if z is None: return r['steps'],None
        out=[]
        for a in angs:
            s=spot(G,ol,z,a,0.0 if cat in (11035,11038,11040,11046,10606,11029,11030,11031,11015,11016) else None,{11016:3.2,11038:3.2,11046:5.5}.get(cat,1.7))
            if s: out.append(s)
        return out,None
    if cat==11047:
        Q=[]
        x=-45.0
        while x<=45:
            y=-30.0
            while y<=-14:
                h=G.h(x,y,-2.0,2.6)
                if h is not None: Q.append((x,y,h))
                y+=0.3
            x+=0.3
        out=[]
        for side in (-1,1):
            part=[q for q in Q if q[0]*side>4]
            if not part: continue
            m=min(q[1] for q in part); tip=sorted(q[0] for q in part if q[1]<m+0.8); s_=tip[len(tip)//2]
            zz=min(q[2] for q in part if q[1]<m+0.8 and abs(q[0]-s_)<1.0)
            L=exit_dist(ol,(s_,m+0.3),(0.0,-1.0)) or 0.0
            out.append(dict(x=s_,y=m+0.3-L,z=zz+0.02,nx=0.0,ny=-1.0,deck=L,w=3.0))
        print('11047 ramps',[(round(o['x'],1),round(o['y'],1),round(o['z'],1),round(o['deck'],1)) for o in out])
        return out,None
    if cat==-1:
        z=1.9; out=[]
        for s in (-9.0,9.0):
            q=spot(G,ol,z,270,s)
            if q: out.append(q)
        return out or r['steps'],None
    # kept as before; add a walkway where the floor starts further in
    out=[]
    for st in r['steps']:
        st=dict(st); d=(st['nx'],st['ny'])
        k=0.0
        while k<8 and G.h(st['x']-d[0]*k,st['y']-d[1]*k,st['z']-1.2,st['z']+0.4) is None: k+=0.25
        if 0.25<k<8:
            h=G.h(st['x']-d[0]*(k+0.3),st['y']-d[1]*(k+0.3),st['z']-1.2,st['z']+0.4)
            st['deck']=k
        out.append(st)
    return out,None
