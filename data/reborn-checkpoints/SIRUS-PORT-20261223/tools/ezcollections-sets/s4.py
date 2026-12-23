import pickle,collections
sets,res=pickle.load(open('setfam.pkl','rb'))
items={}
for l in open('setitems.tsv',encoding='utf8'):
    p=l.rstrip('\n').split('\t'); items[int(p[0])]=[int(x) for x in p[1:]]
FAM={3:8,4:1,5:9,6:5,7:11,8:4,9:3,10:2,11:7,15:6}
BIT={1:1,2:2,3:4,4:8,5:16,6:32,7:64,8:128,9:256,11:1024}
OVR={183:9,185:11,189:1,201:8,511:1,513:11,518:9,891:3,895:1,181:8,182:5,184:4,186:3,187:7,188:2,523:1,671:8,794:3}
PVPW=['角斗士','勇士的','少校的','督军的','元帅的','高阶督军','大元帅','复仇','残酷','恐怖','野蛮','致命','狂怒','暴怒','愤怒的']
multi=[]
out=[]
for k,s in sorted(sets.items()):
    its=[i for i in s['items'] if i in items]
    if not its: continue
    cnt=collections.Counter(FAM[f] for f in res[k] if f in FAM)
    if k in OVR: cls=OVR[k]
    elif len(cnt)==1: cls=list(cnt)[0]
    elif len(cnt)>1:
        multi.append((k,s['name'],dict(cnt))); cls=0
    else: cls=0
    il=max(items[i][4] for i in its); rl=max(items[i][5] for i in its)
    honor=any(items[i][6]>0 for i in its)
    name=s['name']
    pvp = honor or name.startswith(('角斗士','勇士的','少校的','督军的','元帅的','高阶督军','大元帅'))
    arm=collections.Counter(items[i][1] for i in its if items[i][0]==4 and items[i][2] in (1,3,5,6,7,8,9,10,20))
    fl=0
    if arm:
        t=arm.most_common(1)[0][0]
        fl |= {1:0x2000,2:0x4000,3:0x8000,4:0x10000}.get(t,0x20000)
    else: fl|=0x20000
    if pvp: fl|=0x10
    if rl==0: exp=0 if il<=92 else (1 if il<=164 else 2)
    else: exp=0 if rl<=60 else (1 if rl<=70 else 2)
    lab=''
    nm=len(its)
    if not pvp and cls:
        if 181<=k<=189 or k==201: lab='T0'
        elif 202<=k<=209: lab='T1 熔火之心'
        elif 210<=k<=218: lab='T2 黑翼之巢'
        elif 493<=k<=508: lab='T2.5 安其拉神殿'
        elif 521<=k<=530: lab='T3 纳克萨玛斯(经典)'
        elif 620<=k<=666 and not 658<=k<=662:
            lab='T4 卡拉赞/格鲁尔/玛瑟里顿' if il<=125 else 'T5 毒蛇神殿/风暴要塞'
        elif 668<=k<=684: lab='T6 海加尔山/黑暗神殿'
        elif 787<=k<=805 and k!=768: lab='T7 纳克萨玛斯'
        elif 820<=k<=838: lab='T8 奥杜尔'
        elif 843<=k<=880: lab='T9 十字军的试炼'
        elif 883<=k<=901: lab='T10 冰冠堡垒'
    if pvp and not lab: lab='PvP 套装'
    out.append(dict(id=k,name=name,mask=BIT.get(cls,0),flags=fl,exp=exp,label=lab,items=its,il=il))
print(len(out),'multi',multi)
c=collections.Counter(o['label'] for o in out); print(c)
print(collections.Counter(o['mask'] for o in out))
tierorder=['T0','T1','T2','T2.5','T3','T4','T5','T6','T7','T8','T9','T10']
def key(o):
    l=o['label'].split(' ')[0]
    return (0 if l in tierorder else 1, tierorder.index(l) if l in tierorder else 0, o['exp'], o['il'], o['id'])
out.sort(key=key)
def q(s): return s.replace('\\','\\\\').replace('"','\\"').replace(':','：').replace(',','，').replace('=','＝')
L=['-- 自动生成：来源 ItemSet.dbc + item_template + 套装效果法术家族(职业)  阶段EZSET1A',
   '-- {id, name, classMask, flags, expansion, label, order, {items...}}','EzSetData = {']
for n,o in enumerate(out,1):
    L.append('{%d,"%s",%d,%d,%d,"%s",%d,{%s}},'%(o['id'],q(o['name']),o['mask'],o['flags'],o['exp'],q(o['label']),n,','.join(map(str,o['items']))))
L.append('}')
open('ezCollectionsDataSets.lua','w',encoding='utf8',newline='\n').write('\n'.join(L)+'\n')
