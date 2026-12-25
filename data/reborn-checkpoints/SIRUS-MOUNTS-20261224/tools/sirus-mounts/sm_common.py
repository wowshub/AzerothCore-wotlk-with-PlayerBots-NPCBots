import sys,glob,ctypes,os,struct,hashlib,json,csv,re,collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'D:\_zsdc\wing'); sys.path.insert(0,'.')
from sir import L,vp,sget,sfind
from dbclib import DBC
CL=r'C:\000ref\WarcraftXL试装_client\Data'
SRV=r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\imrebornwowServer\Data\dbc'
ours=[]
_fl=[f for f in glob.glob(CL+r'\*.mpq')+glob.glob(CL+r'\enUS\*.mpq') if not os.path.isdir(f)]
def _prio(f):
    b=os.path.basename(f); inenus=os.path.dirname(f).lower().endswith('enus')
    return (2 if b.startswith('Patch-') and not inenus else (1 if inenus else 0), b.upper())
for f in sorted(_fl,key=_prio):
    h=vp()
    if L.SFileOpenArchive(f,0,0x100,ctypes.byref(h)): ours.append((f,h))
folders=[p for p in glob.glob(CL+r'\**\*.mpq',recursive=True) if os.path.isdir(p)]
def osrc(p):
    for f,h in reversed(ours):
        if L.SFileHasFile(h,p.encode()): return os.path.basename(f)
def oget(p):
    for f in folders:
        fp=os.path.join(f,p)
        if os.path.isfile(fp): return open(fp,'rb').read()
    for f,h in reversed(ours):
        if L.SFileHasFile(h,p.encode()): return sget(h,p)
def ohas(p): return oget(p) is not None
def odbc(n):
    return DBC(oget('DBFilesClient\\'+n+'.dbc'))
def sdbc(n): return DBC(open(SRV+'\\'+n+'.dbc','rb').read())
def sirdbc(n): return DBC(open('sirus_'+n+'.dbc','rb').read())
def norm(p): return (p or '').replace('/','\\')
def m2name(p):
    p=norm(p)
    return p[:-4]+'.m2' if p.lower().endswith('.mdx') else p
lf=[l.rstrip('\n').split('\t')[1] for l in open('sir_listfiles.txt',encoding='utf-8') if '\t' in l]
lfl=[x.lower() for x in lf]
def m2tex(m2):
    if m2[:4]!=b'MD20': return []
    n,o=struct.unpack_from('<II',m2,0x50); res=[]
    for i in range(n):
        t,fl,ln,of=struct.unpack_from('<IIII',m2,o+i*16)
        if t==0 and ln>1: res.append((i,m2[of:of+ln-1].split(b'\0')[0].decode('latin1')))
    return res
