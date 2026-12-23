import pickle,collections
sets,res=pickle.load(open('setfam.pkl','rb'))
items={}
for l in open('setitems.tsv',encoding='utf8'):
    p=l.rstrip('\n').split('\t'); items[int(p[0])]=[int(x) for x in p[1:]]
FAM={3:8,4:1,5:9,6:5,7:11,8:4,9:3,10:2,11:7,15:6}
out=[]
for k,s in sets.items():
    its=[i for i in s['items'] if i in items]
    if not its: continue
    fs={x for x in res[k] if x in FAM}
    cls=FAM[list(fs)[0]] if len(fs)==1 else 0
    il=max(items[i][4] for i in its); rl=max(items[i][5] for i in its)
    out.append((il,k,s['name'],cls,len(its),rl))
out.sort()
for o in out:
    if o[3]: print(o)
