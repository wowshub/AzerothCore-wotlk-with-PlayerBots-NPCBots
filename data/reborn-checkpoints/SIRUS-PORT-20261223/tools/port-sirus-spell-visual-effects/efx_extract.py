import sys,glob,ctypes,pickle,struct,hashlib,os,collections,re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'D:\_zsdc\wing')
from sir import L,vp,sget,sfind
exec(open('efx_models.py',encoding='utf8').read().split("missing=[]; present=0")[0].split("used=pickle")[0])
ours=[]
for f in sorted(glob.glob(r'C:\000ref\WarcraftXL试装_client\Data\*.mpq')+glob.glob(r'C:\000ref\WarcraftXL试装_client\Data\enUS\*.mpq')):
    h=vp()
    if L.SFileOpenArchive(f,0,0x100,ctypes.byref(h)): ours.append((f,h))
def oget(p):
    for f,h in reversed(ours):
        if L.SFileHasFile(h,p.encode()): return sget(h,p)
missing=pickle.load(open('efx/missing.pkl','rb'))
out=r'D:/000rebornWOW/000RebornWOWHighForkPRO/000Ascendupdate/000Ascendupdate20261223/claudefix_20261223_阶段EFX1A_V2_补炉石为了蝎子共33项_Claude/01_导入Patch-ZD'
files={}; conflicts=[]; notes=[]
lf=[l.split('\t')[1].lower() for l in open('sir_listfiles.txt',encoding='utf-8')]
def put(p,data): files[p.replace('/','\\')]=data
def textures(m2):
    if m2[:4]!=b'MD20': return None
    n,o=struct.unpack_from('<II',m2,0x50)
    res=[]
    for i in range(n):
        t,fl,ln,of=struct.unpack_from('<IIII',m2,o+i*16)
        if t==0 and ln>1: res.append((i,m2[of:of+ln-1].decode('latin1')))
    return res
def sirname(t):
    b,e=os.path.splitext(t); return b+'_sir'+e
for p in missing:
    m2=bytearray(sfind(p)); orig=bytes(m2)
    ver=struct.unpack_from('<I',m2,4)[0]; notes.append((p,len(m2),ver))
    stem=p[:-3]
    for i in range(4):
        sk=sfind(stem+'%02d.skin'%i)
        if sk: put(stem+'%02d.skin'%i,sk)
    anims=[x for x in lf if x.startswith(stem.lower()) and x.endswith('.anim')]
    if anims: notes.append(('ANIM external',anims))
    n,o=struct.unpack_from('<II',m2,0x50)
    for i,t in textures(orig) or []:
        sd=sfind(t); od=oget(t)
        if sd is None: notes.append(('tex not in sirus',t)); continue
        if od is None: put(t,sd)
        elif hashlib.md5(od).digest()!=hashlib.md5(sd).digest():
            nt=sirname(t); conflicts.append((t,nt)); put(nt,sd)
            nb=nt.encode('latin1')+b'\0'
            while len(m2)%4: m2.append(0)
            newofs=len(m2); m2+=nb
            struct.pack_into('<II',m2,o+i*16+8,len(nb),newofs)
    put(p,bytes(m2))
for p,d in files.items():
    fp=out+'/'+p.replace('\\','/'); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'wb').write(d)
print('files',len(files),'bytes',sum(len(d) for d in files.values()))
for n in notes: print(n)
print('texture conflicts (same path, different content):',conflicts)
