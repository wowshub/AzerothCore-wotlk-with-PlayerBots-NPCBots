import sys,os,glob,ctypes,struct,hashlib,collections,shutil,pickle
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'D:\_zsdc\wing'); sys.path.insert(0,'.')
from sir import L,vp,sget,sfind
from dbclib import DBC
SB=r'D:/game/sirus wow/World of Warcraft Sirus/dbc/'; SRV=r'D:/000rebornWOW/000RebornWOWHighForkPRO/beascendserver/imrebornwowServer/Data/dbc/'
def rd(p): return open(p,'rb').read()
# our client: Patch-XA tables
D=r'C:\000ref\WarcraftXL试装_client\Data'
xa=vp(); assert L.SFileOpenArchive(D+r'\Patch-XA.mpq',0,0x100,ctypes.byref(xa))
def xaget(n): return sget(xa,'DBFilesClient\\'+n+'.dbc')
names=['Spell','SpellVisual','SpellVisualKit','SpellVisualEffectName','SpellVisualKitModelAttach']
sir={n:DBC(sfind('DBFilesClient\\'+n+'.dbc')) for n in names}
cli={n:DBC(xaget(n)) for n in names}
srv=DBC(rd(SRV+'Spell.dbc'))
_T=None
print({n:len(cli[n].recs) for n in names}, 'srv spell',len(srv.recs))
# which spells
TR={379558:'死亡特效：紧绷',379557:'死亡特效：血溅',379556:'死亡特效：中毒',379555:'死亡特效：覆雪',379554:'死亡特效：灵魂出窍',
379553:'出场特效：禁忌魔法',379552:'出场特效：圣光降临',379551:'出场特效：亡者复苏',379550:'出场特效：电光',379549:'出场特效：生命绽放',379548:'出场特效：能量充盈',379547:'出场特效：暮色现身',379546:'出场特效：燧石',379545:'出场特效：优雅现身',379544:'出场特效：烟雾弹',379543:'出场特效：华丽现身',379542:'出场特效：风之主宰',379541:'出场特效：水之主宰',379540:'出场特效：爆破专家',379539:'出场特效：纵火狂',379538:'出场特效：星界逃亡者',379537:'出场特效：火之主宰',
199211:'炉石特效：为了蝎子！',308924:'炉石特效：辛迪加',308920:'炉石特效：火焰龙卷',308918:'炉石特效：圣光',308917:'炉石特效：梦魇',308913:'炉石特效：绽放',308912:'炉石特效：自然的呼唤',308911:'炉石特效：仪式',308923:'炉石特效：暴风雪',308922:'炉石特效：为了联盟',308921:'炉石特效：为了部落'}
spells=sorted(TR)
srv.recs=[r for r in srv.recs if r[0] not in TR]; srv.idx={r[0]:r for r in srv.recs}
NB=7000000
def newid(i): return NB+i
# EffectName mapping
def norm(p): return p.lower().replace('/','\\').replace('.mdx','.m2')
cef={}
for r in cli['SpellVisualEffectName'].recs: cef.setdefault((norm(cli['SpellVisualEffectName'].S(r[2])),r[4]),r[0])
newef={}; modelsNeeded=set(); used=set()
def map_effect(eid):
    if not eid: return 0
    r=sir['SpellVisualEffectName'].idx.get(eid)
    if not r: return 0
    fn=sir['SpellVisualEffectName'].S(r[2]); key=(norm(fn),r[4])
    used.add(fn)
    if key in cef: return cef[key]
    if eid in newef: return newef[eid][0]
    nid=newid(eid); newef[eid]=(nid,r); modelsNeeded.add(fn); return nid
newkit={}; newattach=[]; newvis={}
def map_kit(kid):
    if not kid: return 0
    if kid in newkit: return newkit[kid]
    r=sir['SpellVisualKit'].idx.get(kid)
    if not r: return 0
    nid=newid(kid); newkit[kid]=nid
    row=list(r); row[0]=nid
    for j in range(3,15): row[j]=map_effect(r[j])
    row[15]=r[15]  # EFX1A V3: kit sounds are stock SoundEntries ids, identical in our client
    # attach rows
    for a in sir['SpellVisualKitModelAttach'].recs:
        if a[1]==kid:
            ar=list(a); ar[0]=newid(a[0]); ar[1]=nid; ar[2]=map_effect(a[2]); newattach.append(ar)
    kitrows[nid]=row
    return nid
kitrows={}
def map_visual(vid):
    if vid in newvis: return newvis[vid]
    r=sir['SpellVisual'].idx[vid]; nid=newid(vid); newvis[vid]=nid
    row=list(r); row[0]=nid
    for j in (1,2,3,4,5,6,14,15,22): row[j]=map_kit(r[j])
    for j in (23,24,25): row[j]=0   # area kits not carried
    row[8]=map_effect(r[8]) if r[7] else 0
    row[11]=0; row[12]=0
    visrows[nid]=row
    return nid
visrows={}
spellrows=[]
for sid in spells:
    s=sir['Spell'].idx[sid]; row=list(s)
    v=s[131]; row[131]=map_visual(v) if v else 0
    v2=s[132]; row[132]=map_visual(v2) if v2 else 0
    spellrows.append((sid,row))
print('new effectnames',len(newef),'kits',len(kitrows),'visuals',len(visrows),'attach',len(newattach),'spells',len(spellrows))
# donor flags from our row 8690
donor=cli['Spell'].idx[8690]
def make_spell(sid,row,name,tab):
    r=list(row)
    for base in (136,154,172,190):
        for k in range(base,base+17): r[k]=0
        r[base+16]=donor[base+16]
    r[136]=tab.addstr(name)
    r[172]=tab.addstr('播放Sirus商城的 '+name+'。')
    r[190]=tab.addstr(name)
    return r
for tab,dst in ((cli['Spell'],'client'),(srv,'server')):
    for sid,row in spellrows:
        assert sid not in tab.idx, sid
        tab.add(make_spell(sid,row,TR[sid],tab))
# add visual tables to client only
def copyrow(row,src,dst):
    r=list(row)
    return r
V=cli['SpellVisual']; K=cli['SpellVisualKit']; E=cli['SpellVisualEffectName']; A=cli['SpellVisualKitModelAttach']
for vid,row in visrows.items(): V.add(row)
for kid,row in kitrows.items(): K.add(row)
for eid,(nid,r) in newef.items():
    row=list(r); row[0]=nid
    row[1]=E.addstr(sir['SpellVisualEffectName'].S(r[1])); row[2]=E.addstr(sir['SpellVisualEffectName'].S(r[2]))
    E.add(row)
for ar in newattach: A.add(ar)
print('field counts',V.f,sir['SpellVisual'].f,K.f,sir['SpellVisualKit'].f,E.f,sir['SpellVisualEffectName'].f,A.f,sir['SpellVisualKitModelAttach'].f)

out=r'D:/000rebornWOW/000RebornWOWHighForkPRO/000Ascendupdate/000Ascendupdate20261223/claudefix_20261223_阶段EFX1A_V3_加上音效_Claude'
pc=out+'/01_导入Patch-ZD/DBFilesClient'; ps=out+'/02_覆盖到服务端Data/dbc'
os.makedirs(pc,exist_ok=True); os.makedirs(ps,exist_ok=True)
for n in names: open(pc+'/'+n+'.dbc','wb').write(cli[n].dump())
open(ps+'/Spell.dbc','wb').write(srv.dump())
pickle.dump(dict(models=sorted(modelsNeeded),spells=spells,newef={k:(v[0],v[1]) for k,v in newef.items()}),open('efx/state.pkl','wb'))
pickle.dump(sorted(used),open('efx/used.pkl','wb')); print('used effect model files',len(used))
for m in sorted(modelsNeeded): print('  ',m)
