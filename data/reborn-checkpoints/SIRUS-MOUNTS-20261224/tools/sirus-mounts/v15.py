import os,hashlib,collections
from sm_common import *
R='D:/000rebornWOW/000RebornWOWHighForkPRO/000Ascendupdate/000Ascendupdate20261224/'
OUT=R+'claudefix_20261224_阶段BIGFIX1A_V15_补脚步声表与召唤音效_Claude/'
print('FTL from',osrc('DBFilesClient\\FootstepTerrainLookup.dbc'),'SE from',osrc('DBFilesClient\\SoundEntries.dbc'))
SEs=sirdbc('SoundEntries'); SEd=odbc('SoundEntries'); FTs=DBC(sfind('DBFilesClient\\FootstepTerrainLookup.dbc')); FTd=odbc('FootstepTerrainLookup')
csd=odbc('CreatureSoundData')
used={r[9] for k,r in csd.idx.items() if k>=9500000 and r[9]}
have={r[1] for r in FTd.idx.values()}
need=sorted(u for u in used if u not in have)
files={}; notes=collections.Counter(); problems=[]; se_map={}
def put(p,data): files[p.replace('/','\\')]=data
def se_strs(r): return (SEs.S(r[2]),tuple(SEs.S(r[k]) for k in range(3,13)),SEs.S(r[23]))
def se_for(sid):
    if not sid: return 0
    if sid in se_map: return se_map[sid]
    r=SEs.idx.get(sid)
    if r is None: se_map[sid]=sid if sid in SEd.idx else 0; return se_map[sid]
    # already ported in V4?
    if 9600000+sid in SEd.idx: se_map[sid]=9600000+sid; return se_map[sid]
    o=SEd.idx.get(sid)
    if o is not None and (SEd.S(o[2]),tuple(SEd.S(o[k]) for k in range(3,13)),SEd.S(o[23]))==se_strs(r): se_map[sid]=sid; return sid
    name,fl,dirb=se_strs(r); ship=[]; rename=False
    for f in fl:
        if not f: continue
        p=dirb+'\\'+f; sd=sfind(p)
        if sd is None: problems.append(('sound file missing',p)); continue
        od=oget(p)
        if od is None: ship.append((p,sd))
        elif hashlib.md5(od).digest()!=hashlib.md5(sd).digest(): rename=True; ship.append((p,sd))
    if rename:
        ndir=dirb+'_sir'
        for f in fl:
            if f and sfind(dirb+'\\'+f): put(ndir+'\\'+f,sfind(dirb+'\\'+f)); notes['sound _sir']+=1
    else:
        ndir=dirb
        for p,sd in ship: put(p,sd); notes['sound new']+=1
    nid=9600000+sid; row=list(r); row[0]=nid; row[2]=SEd.addstr(name)
    for k in range(3,13): row[k]=SEd.addstr(fl[k-3]) if fl[k-3] else 0
    row[23]=SEd.addstr(ndir); SEd.add(row); se_map[sid]=nid; return nid
nrows=0
for r in sorted(FTs.idx.values(),key=lambda r:r[0]):
    if r[1] in need:
        row=list(r); row[0]=9700000+r[0]; assert row[0] not in FTd.idx
        row[3]=se_for(r[3]); row[4]=se_for(r[4]); FTd.add(row); nrows+=1

# ---- summon sounds: per-spell SpellVisual -> new kit with the Sirus summon sound
import json
o=json.load(open('sm_out.json',encoding='utf-8'))
SP=odbc('Spell'); SPs=sirdbc('Spell'); SVs=sirdbc('SpellVisual'); SKs=sirdbc('SpellVisualKit'); SV=odbc('SpellVisual'); SK=odbc('SpellVisualKit')
newsv={}; changed=0; log=[]
for x in o:
    if x['pet']: continue
    sp=x['spell']; a=SP.idx[sp]; b=SPs.idx.get(sp)
    if not b: continue
    v=SVs.idx.get(b[131]);
    if not v: continue
    kit=SKs.idx.get(v[2]);
    if not kit: continue
    snd=se_for(kit[15]) if kit[15] else 0
    key=(a[131],b[131])
    if key not in newsv:
        base=SV.idx[a[131]]; bk=SK.idx[base[2]]
        nk=list(bk); nk[0]=9500000+v[2]; nk[15]=snd
        if nk[0] not in SK.idx: SK.add(nk)
        nv=list(base); nv[0]=9500000+b[131]; nv[2]=nk[0]
        if nv[0] not in SV.idx: SV.add(nv)
        newsv[key]=nv[0]
    a[131]=newsv[key]; changed+=1
    log.append((sp,x['zh'],snd))
print('summon: spells changed',changed,'new SV',len(newsv))

# ---- moose: point the Sirus CMD row back to our own (retail) model, the _sir one renders white polygons
CMD=odbc('CreatureModelData'); mr=CMD.idx[9990364]; print('moose CMD was',CMD.S(mr[2]))
mr[2]=CMD.addstr('Creature\\Ghostlymoose\\ghostlymoosemount.m2')

print('need',len(need),need); print('FTL rows added',nrows,'SE new',len([v for v in se_map.values() if v>=9600000]),dict(notes),'files',len(files),'MB',round(sum(len(v) for v in files.values())/1e6,1),'problems',problems[:5],len(problems))
os.makedirs(OUT+'01_导入Patch-ZD/DBFilesClient',exist_ok=True); os.makedirs(OUT+'99_撤销/DBFilesClient',exist_ok=True)
open(OUT+'01_导入Patch-ZD/DBFilesClient/FootstepTerrainLookup.dbc','wb').write(FTd.dump())
open(OUT+'01_导入Patch-ZD/DBFilesClient/SoundEntries.dbc','wb').write(SEd.dump())
for nm,T in (('CreatureModelData',CMD),('SpellVisual',SV),('SpellVisualKit',SK),('Spell',SP)):
    open(OUT+'01_导入Patch-ZD/DBFilesClient/'+nm+'.dbc','wb').write(T.dump()); open(OUT+'99_撤销/DBFilesClient/'+nm+'.dbc','wb').write(oget('DBFilesClient\\'+nm+'.dbc'))
open(OUT+'召唤音效清单.txt','w',encoding='utf-8').write('\n'.join(map(str,log)))
open(OUT+'99_撤销/DBFilesClient/FootstepTerrainLookup.dbc','wb').write(oget('DBFilesClient\\FootstepTerrainLookup.dbc'))
open(OUT+'99_撤销/DBFilesClient/SoundEntries.dbc','wb').write(oget('DBFilesClient\\SoundEntries.dbc'))
for p,d in files.items():
    f=OUT+'01_导入Patch-ZD/'+p.replace('\\','/'); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(d)
open(OUT+'需补的脚步声编号.txt','w').write(str(need))
