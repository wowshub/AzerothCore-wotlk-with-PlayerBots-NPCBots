import json, sys
OUT = sys.argv[1]

# (chapter title, summary/story, completion text, [(quest_id, title)])
HORDE = [
 ("登陆与热身", "你的船在迷雾中触礁，萨尔在甲板上安排你们先熟悉战斗。",
  "舰队遇袭，你被抛上了陌生的海岸。", [(59926, "热身"), (59928, "准备迎接冲击"), (59927, "守住阵地")]),
 ("海滩营地", "幸存者聚在沙滩上，先包扎伤员、填饱肚子，再去找失散的远征队。",
  "营地站稳了脚跟，你知道队伍被冲散在北边。", [(59929, "鱼人狂潮"), (59930, "紧急急救"), (59931, "寻找失落的远征队"), (59932, "烹饪肉"), (59933, "强化战斗战术")]),
 ("北行", "沿着海岸向北，野猪人挡路，缴获的机械装置能帮你行动得更快。",
  "你到达了鹰身人的领地。", [(59935, "北行"), (59938, "打倒野猪人"), (59940, "斩切者助推器5型"), (59941, "重新调整局势"), (59942, "重新亡者化"), (59950, "补充补给")]),
 ("鹰身人之地", "被困的同伴要靠你解救，鹰身人的图腾必须烧掉。",
  "鹰身人的威胁暂时解除，消息送回了营地。", [(59943, "鹰身人问题"), (59944, "营救赫伯特·格鲁姆伯斯特"), (59945, "猎杀鹰身人"), (59946, "清除图腾"), (59947, "向营地传讯")]),
 ("深坑", "向西穿过荒地，坑底有东西在窥视。",
  "深坑里的东西被解决，通往暗槌要塞的路开了。", [(59948, "向西前进"), (59949, "深坑里的潜伏者")]),
 ("暗槌要塞", "食人魔占据着要塞。你混进去，捣毁投石机，夺取他们的石头，最后进入要塞深处。",
  "要塞的威胁解除，流放者之岛的旅程到此结束，真正的冒险才开始。", [(59975, "前往暗槌要塞"), (59978, "就在他们眼皮底下"), (59979, "如同食人魔去屠宰"), (59980, "摧毁投石机"), (59981, "夺取他们的石头"), (59984, "副本：暗槌要塞"), (59985, "终结即开始")]),
]
ALLY = [
 ("登陆与热身", "你的船在迷雾中触礁，被抛上了陌生的海岸，先熟悉战斗。",
  "舰队遇袭，你被抛上了陌生的海岸。", [(56775, "热身"), (58208, "准备迎接冲击"), (58209, "守住阵地")]),
 ("海滩营地", "幸存者聚在沙滩上，先包扎伤员、填饱肚子，再去找失散的远征队。",
  "营地站稳了脚跟，你知道队伍被冲散在北边。", [(55122, "鱼人狂潮"), (54951, "紧急急救"), (54952, "寻找失落的远征队"), (55174, "烹饪肉"), (59254, "强化战斗战术")]),
 ("北行", "沿着海岸向北，野猪人挡路，缴获的机械装置能帮你行动得更快。",
  "你到达了鹰身人的领地。", [(55173, "北行"), (55186, "打倒野猪人"), (55184, "打倒野猪人（另一条路）"), (55193, "斩切者助推器5型"), (56034, "重新调整局势"), (55879, "重新亡者化")]),
 ("鹰身人之地", "被困的同伴要靠你解救，鹰身人的图腾必须烧掉。",
  "鹰身人的威胁暂时解除，消息送回了营地。", [(55196, "鹰身人问题"), (55763, "营救梅瑞迪·亨茨韦尔"), (55764, "猎杀鹰身人"), (55881, "清除图腾"), (55882, "向营地传讯")]),
 ("深坑", "向西穿过荒地，坑底有东西在窥视。",
  "深坑里的东西被解决，通往暗槌要塞的路开了。", [(55965, "向西前进"), (55639, "深坑里的潜伏者"), (55194, "补充补给")]),
 ("暗槌要塞", "食人魔占据着要塞。你混进去，捣毁投石机，夺取他们的石头，最后进入要塞深处。",
  "要塞的威胁解除，流放者之岛的旅程到此结束，真正的冒险才开始。", [(56344, "前往暗槌要塞"), (55981, "就在他们眼皮底下"), (55988, "如同食人魔去屠宰"), (55989, "摧毁投石机"), (55990, "夺取他们的石头"), (55992, "副本：暗槌要塞"), (55991, "终结即开始")]),
]

def build(key, title, team, chapters, order, intro):
    chs, deps, tasks, texts = [], [], [], []
    texts.append({"body_text": intro, "chapter_no": None, "locale": "zhCN", "sort_order": 0, "text_key": "story.%s.overview" % key})
    n = 0
    for i, (ct, cs, cc, qs) in enumerate(chapters, 1):
        chs.append({"chapter_no": i, "title": ct, "summary": cs, "story_text": cs, "completion_text": cc,
                    "min_level": 1, "sort_order": i, "start_quest_id": qs[0][0], "end_quest_id": qs[-1][0],
                    "completion_rule": "ALL_TASKS"})
        if i > 1:
            deps.append({"chapter_no": i, "required_story_key": key, "required_chapter_no": i - 1, "dependency_type": "COMPLETE"})
        texts.append({"body_text": cs, "chapter_no": i, "locale": "zhCN", "sort_order": i, "text_key": "story.%s.chapter.%d" % (key, i)})
        for q, qt in qs:
            n += 1
            tasks.append({"chapter_no": i, "class_mask": 0, "display_order": n, "enabled": 1, "quest_id": q,
                          "race_mask": 0, "task_flags": 0, "team_mask": team, "title": qt,
                          "type_key": "chapter", "variant_key": "default"})
    return {
        "schema_version": 1, "catalog_version": 2026120501, "story_key": key, "title": title,
        "summary": intro, "story_text": intro,
        "completion_text": "你走出了流放者之岛，带着在这里学到的一切，前往真正的世界。",
        "map_id": 12175, "zone_id": 0, "map_file": "ExilesReach", "team_mask": team, "race_mask": 0, "class_mask": 0,
        "min_level": 1, "max_level": 10, "sort_order": order, "content_version": key + "_2026_12_05_v1",
        "source_files": ["Reborn ER-CHAIN-20261125 / ER-ALLIANCE-20261126 quest data"],
        "chapters": chs, "dependencies": deps, "tasks": tasks, "objects": [], "points": [],
        "virtual_tasks": [], "poi_polygons": [], "texts": texts,
    }

h = build("exiles_reach_horde", "流放者之岛（部落）", 2, HORDE, 2001,
          "部落舰队在迷雾中遭到袭击，你被抛上流放者之岛，要从海滩一路杀到暗槌要塞。")
a = build("exiles_reach_alliance", "流放者之岛（联盟）", 1, ALLY, 2002,
          "联盟的船在迷雾中触礁，你被抛上流放者之岛，要从海滩一路杀到暗槌要塞。")
for d in (h, a):
    with open("%s/Catalog/content/stories/%s.json" % (OUT, d["story_key"]), "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
print("ok", len(h["tasks"]), len(a["tasks"]))
