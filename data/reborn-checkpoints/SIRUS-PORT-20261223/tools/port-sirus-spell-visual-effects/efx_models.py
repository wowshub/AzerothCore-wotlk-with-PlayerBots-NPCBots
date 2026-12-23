import sys,glob,ctypes,pickle,struct,hashlib,os,collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'D:\_zsdc\wing')
from sir import L,vp,sget,sfind
used=pickle.load(open('efx/used.pkl','rb'))
ours=[]
for f in sorted(glob.glob(r'C:\000ref\WarcraftXL试装_client\Data\*.mpq')+glob.glob(r'C:\000ref\WarcraftXL试装_client\Data\enUS\*.mpq')):
    h=vp()
    if L.SFileOpenArchive(f,0,0x100,ctypes.byref(h)): ours.append((f,h))
def oget(p):
    for f,h in reversed(ours):
        if L.SFileHasFile(h,p.encode()): return sget(h,p)
def m2name(fn): 
    p=fn.replace('/','\\'); 
    return p[:-4]+'.m2' if p.lower().endswith('.mdx') else p
missing=[]; present=0
for fn in sorted(used):
    p=m2name(fn)
    if oget(p) is not None: present+=1
    else: missing.append(p)
print('used',len(used),'present in ours',present,'missing',len(missing))
for m in missing: print('  ',m, 'in sirus' if sfind(m) is not None else 'NOT IN SIRUS')
pickle.dump(missing,open('efx/missing.pkl','wb'))
