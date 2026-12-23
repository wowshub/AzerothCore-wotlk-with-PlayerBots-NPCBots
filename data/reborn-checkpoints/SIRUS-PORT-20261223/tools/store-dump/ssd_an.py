import sys,json,pickle
sys.path.insert(0,'lupatgt'); sys.stdout.reconfigure(encoding='utf-8')
from lupa import LuaRuntime
lua=LuaRuntime(); lua.execute(open('ssd_v6.lua',encoding='utf8').read())
db=lua.eval('SirusStoreDumpDB')
def conv(t):
    if hasattr(t,'keys'): 
        ks=list(t.keys())
        if ks and all(isinstance(k,(int,float)) for k in ks): return [conv(t[k]) for k in sorted(ks)]
        return {str(k):conv(t[k]) for k in ks}
    return t
D=conv(db); pickle.dump(D,open('ssd.pkl','wb')); json.dump(D,open('ssd.json','w',encoding='utf8'),ensure_ascii=False)
ents=D['entries']
import collections
nm=sum(1 for e in ents for p in e['products'] if p.get('itemName'))
print('with itemName',nm,'of',sum(len(e['products']) for e in ents))
for idx in (0,3,5,7,17,18):
    e=ents[idx]; print(e['catName'],e['subName']); 
    for p in e['products'][:3]: print('  ',p)
kinds=collections.Counter((p['kind']) for e in ents for p in e['products']); print(kinds)
print('no spell',sum(1 for e in ents for p in e['products'] if not p.get('spellID')))
