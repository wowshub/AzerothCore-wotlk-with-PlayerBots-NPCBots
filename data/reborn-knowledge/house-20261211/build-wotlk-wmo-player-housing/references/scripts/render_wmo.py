# renders one thumbnail per house straight from the stock WMO (flat shading, average texture colour)
import ctypes,sys,os,glob,re,struct,io,json,math
from PIL import Image,ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
exec(open(r'D:\_zsdc\cls_check.py',encoding='utf-8').read().split("for name in names:")[0])
D=r'C:\000ref\WarcraftXL试装_client\Data'
arcs=[]
for nm in ('patch-3.MPQ','patch-2.MPQ','patch.MPQ','lichking.MPQ','expansion.MPQ','common-2.MPQ','common.MPQ'):
    h=ctypes.c_void_p()
    if L.SFileOpenArchive(os.path.join(D,nm),0,0x100,ctypes.byref(h)): arcs.append(h)
def get(n):
    for h in arcs:
        b=read(h,n)
        if b is not None: return b
def chunks(d,p=0):
    while p+8<=len(d):
        mg=d[p:p+4][::-1]; sz=struct.unpack_from('<I',d,p+4)[0]; yield mg,d[p+8:p+8+sz]; p+=8+sz
cache={}
SIZE=128
def colour(tex):
    if tex not in cache:
        c=(150,140,125)
        try:
            im=Image.open(io.BytesIO(get(tex))).convert('RGB').resize((1,1),Image.BOX); c=im.getpixel((0,0))
        except Exception: pass
        cache[tex]=c
    return cache[tex]
def render(path,out):
    root=get(path)
    ch=dict(chunks(root))
    motx=ch.get(b'MOTX',b''); momt=ch.get(b'MOMT',b'')
    mats=[]
    for i in range(len(momt)//64):
        o=struct.unpack_from('<I',momt,i*64+12)[0]
        mats.append(colour(motx[o:motx.index(b'\0',o)].decode('latin1')))
    ngr=struct.unpack_from('<I',ch[b'MOHD'],4)[0]
    tris=[]
    az=math.radians(35); el=math.radians(28)
    ca,sa,ce,se=math.cos(az),math.sin(az),math.cos(el),math.sin(el)
    def view(v):
        x,y,z=v
        u=x*ca-y*sa; w=x*sa+y*ca
        return (u, z*ce - w*se, w*ce + z*se)
    for g in range(ngr):
        b=get(path[:-4]+'_%03d.wmo'%g)
        if not b: continue
        mogp=dict(chunks(b)).get(b'MOGP')
        sub=dict(chunks(mogp,68))
        vt=sub[b'MOVT']; vi=sub[b'MOVI']; py=sub[b'MOPY']
        V=[struct.unpack_from('<3f',vt,i*12) for i in range(len(vt)//12)]
        I=struct.unpack('<%dH'%(len(vi)//2),vi)
        for t in range(len(py)//2):
            m=py[t*2+1]
            if m==255 or m>=len(mats): continue
            a,bb,c=(V[I[t*3+k]] for k in range(3))
            e1=[bb[k]-a[k] for k in range(3)]; e2=[c[k]-a[k] for k in range(3)]
            nx=e1[1]*e2[2]-e1[2]*e2[1]; ny=e1[2]*e2[0]-e1[0]*e2[2]; nz=e1[0]*e2[1]-e1[1]*e2[0]
            l=math.sqrt(nx*nx+ny*ny+nz*nz) or 1
            shade=0.55+0.6*abs((nx*0.35-ny*0.55+nz*0.75)/l)
            p=[view(v) for v in (a,bb,c)]
            col=tuple(min(255,int(k*shade*1.15)) for k in mats[m])
            tris.append((max(q[2] for q in p)*0.5+sum(q[2] for q in p)/6, [(q[0],q[1]) for q in p], col))
    # far first, near last
    tris.sort(key=lambda t:t[0])
    xs=[q[0] for t in tris for q in t[1]]; ys=[q[1] for t in tris for q in t[1]]
    W=512; sc=(W-24)/max(max(xs)-min(xs),max(ys)-min(ys))
    cx=(max(xs)+min(xs))/2; cy=(max(ys)+min(ys))/2
    im=Image.new('RGBA',(W,W),(38,34,30,255)); dr=ImageDraw.Draw(im)
    for _,p,col in tris:
        dr.polygon([(W/2+(x-cx)*sc, W/2-(y-cy)*sc) for x,y in p],fill=col)
    im.resize((SIZE,SIZE),Image.LANCZOS).save(out)
    return len(tris)
rows=json.load(open(sys.argv[1],encoding='utf-8'))
for r in rows:
    try: print(r['cat'],r['zh'],render(r['wmo'],r['thumb']),flush=True)
    except Exception as e: print('FAIL',r['cat'],r['zh'],repr(e),flush=True)
