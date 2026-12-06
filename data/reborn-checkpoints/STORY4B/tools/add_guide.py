import json
p='Catalog/content/adventure_guide.json'
raw=open(p,encoding='utf-8').read()
d=json.loads(raw)
zs=[]
for k,t,tm,o in (("exiles_reach_horde","流放者之岛（部落）",2,10),("exiles_reach_alliance","流放者之岛（联盟）",1,20)):
    zs.append({"key":k,"title":t,"map_file":"ExilesReach","story_keys":[k],"team_mask":tm,"home_races":[],"main_races":[],
      "min_level":1,"max_level":10,"fallback_image":"Journeys/eastern_kingdoms","goal_key":"journey_"+k,"sort_order":o})
    d["goals"].append({"key":"journey_"+k,"title":"完成"+t+"旅程","category":"journey","source_type":"journey","source_id":k,"sort_order":900+o})
d["continents"].append({"key":"newstart","title":"新出生地","sort_order":100,"zones":zs})
indent=2 if raw.startswith('{\n  "') else 1
open(p,'w',encoding='utf-8',newline='\n').write(json.dumps(d,ensure_ascii=False,indent=indent)+"\n")
print(indent)
