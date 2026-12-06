import struct,re,io,sys,json,collections,os
OUT=sys.argv[1]
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
CORE=r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world'
d=open(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261201Ascend\Data\dbc\AreaTable.dbc','rb').read()
n,fc,rs,ss=struct.unpack('<4xIIII',d[:20])
area={}
for i in range(n):
    r=d[20+i*rs:20+(i+1)*rs]
    aid,cont,parent=struct.unpack('<III',r[:12]); area[aid]=cont
data=open(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendclient\newrebornWOWli20261130beAscend\Interface\AddOns\RebornDungeonBook\Data.lua',encoding='utf-8').read()
dun=[x for x in re.findall(r'\{ "(c\w+)", "(m\d+)", "([^"]*)", "([^"]*)", "(\w+)", "[^"]*", (\d+), (\d+), (\d+), "[^"]*" \}',data)]
def split_vals(s):
    out=[];cur='';q=False;depth=0;i=0
    while i<len(s):
        c=s[i]
        if q:
            cur+=c
            if c=="\\": cur+=s[i+1];i+=1
            elif c=="'":
                if i+1<len(s) and s[i+1]=="'": cur+="'";i+=1
                else:q=False
        else:
            if c=="'":q=True;cur+=c
            elif c==',' and depth==0: out.append(cur.strip());cur=''
            else:cur+=c
        i+=1
    out.append(cur.strip());return out
def unq(v):
    v=v.strip()
    if v.startswith("'") and v.endswith("'"): v=v[1:-1].replace("''","'").replace("\'","'").replace('\\"','"').replace("\n"," ").replace("\\\\","\\")
    return v
sql=open(CORE+r'\quest_template.sql',encoding='utf-8',errors='replace').read()
i=sql.index('CREATE TABLE');cols=re.findall(r'^\s+`(\w+)`',sql[i:sql.index(') ENGINE',i)],re.M)
ix={c:cols.index(c) for c in ('ID','QuestLevel','MinLevel','QuestSortID','AllowableRaces','LogTitle')}
quests={}
for m in re.finditer(r"^[(]([0-9]+),.*[)][,;]\s*$",sql,re.M):
    v=split_vals(m.group(0).strip()[1:].rstrip(';').rstrip(',').rstrip(')'))
    if len(v)!=len(cols): continue
    q=int(v[ix['ID']]); quests[q]=dict(lvl=int(v[ix['QuestLevel']]),minl=int(v[ix['MinLevel']]),sort=int(v[ix['QuestSortID']]),races=int(v[ix['AllowableRaces']]),title=unq(v[ix['LogTitle']]))
loc=open(CORE+r'\quest_template_locale.sql',encoding='utf-8',errors='replace').read()
zh={}
for m in re.finditer(r"^[(]([0-9]+),'zhCN','((?:[^']|'')*)'",loc,re.M):
    zh[int(m.group(1))]=m.group(2).replace("''","'").replace("\'","'")
print('quests',len(quests),'zh',len(zh))
bad=re.compile(r'deprecated|unused|\bDND\b|\bTEST\b|<TXT>|\[PH\]|REUSE',re.I)
ALL=1101;HOR=690
def team(r):
    if r==0: return 0
    a=bool(r&ALL);h=bool(r&HOR)
    return 1 if a and not h else 2 if h and not a else 0
bymap=collections.defaultdict(list)
for q,v in quests.items():
    if v['sort']>0 and v['sort'] in area and not bad.search(v['title']):
        bymap[area[v['sort']]].append(q)
stories=[];zones=collections.defaultdict(list);goals=[]
IMG={'c1':'eastern_kingdoms','c2':'outland','c3':'northrend'}
order=0
for cat,did,zhn,en,kind,minl,status in [(x[0],x[1],x[2],x[3],x[4],int(x[5]),x[6]) for x in dun]:
    mp=int(did[1:]);qs=sorted(bymap.get(mp,[]),key=lambda q:(quests[q]['lvl'],q))
    if not qs: continue
    order+=1
    key='dungeon_'+did
    tasks=[]
    for k,q in enumerate(qs,1):
        t=zh.get(q) or quests[q]['title']
        tasks.append({"chapter_no":None,"class_mask":0,"display_order":k,"enabled":1,"quest_id":q,"race_mask":0,"task_flags":0,"team_mask":team(quests[q]['races']),"title":t,"type_key":"challenge","variant_key":"default"})
    ov=zhn+"的副本任务：完成副本里和副本相关的任务。"
    story={"schema_version":1,"catalog_version":2026120501,"story_key":key,"title":zhn,"summary":ov,"story_text":ov,"completion_text":"你完成了"+zhn+"的全部任务。",
      "map_id":mp,"zone_id":0,"map_file":"dg_"+did,"team_mask":0,"race_mask":0,"class_mask":0,"min_level":minl,"max_level":0,"sort_order":3000+order,
      "content_version":key+"_2026_12_06_v1","source_files":["AreaTable.dbc + quest_template QuestSortID (stock 3.3.5)"],
      "chapters":[],"dependencies":[],"tasks":tasks,"objects":[],"points":[],"virtual_tasks":[],"poi_polygons":[],
      "texts":[{"body_text":ov,"chapter_no":None,"locale":"zhCN","sort_order":0,"text_key":"story.%s.overview"%key}]}
    json.dump(story,open(OUT+'/Catalog/content/stories/%s.json'%key,'w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1)
    zones[cat].append({"key":"dg_"+did,"title":zhn,"map_file":"dg_"+did,"story_keys":[key],"team_mask":3,"home_races":[],"main_races":[],"min_level":minl,"max_level":0,"fallback_image":"Journeys/"+IMG.get(cat,'eastern_kingdoms'),"goal_key":"journey_dg_"+did,"sort_order":order*10})
    goals.append({"key":"journey_dg_"+did,"title":"完成"+zhn+"副本任务","category":"journey","source_type":"journey","source_id":"dg_"+did,"sort_order":2000+order})
    print(cat,did,zhn,len(qs))
CT={'c1':'1.x 经典旧世','c2':'2.x 燃烧的远征','c3':'3.x 巫妖王之怒'}
p=OUT+'/Catalog/content/adventure_guide.json'
g=json.load(open(p,encoding='utf-8'))
for k,(cat,title) in enumerate(CT.items()):
    g['continents'].append({"key":"dg_"+cat,"title":title,"sort_order":200+k,"zones":zones[cat]})
g['goals'].extend(goals)
json.dump(g,open(p,'w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=2); open(p,'a',newline='\n').write('\n')
print('stories',order,'tasks',sum(len(v) for v in bymap.values()))
