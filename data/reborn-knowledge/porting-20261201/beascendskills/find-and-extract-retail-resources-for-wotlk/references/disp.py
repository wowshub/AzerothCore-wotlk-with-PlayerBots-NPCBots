import re
D = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world' + chr(92)
names = ['Lor'themar Theron', 'Halduron Brightwing', 'Rommath', 'Ranger Lilatha', 'Magister Kalendris', 'Master Craftsman Kaldonis', 'Zureetha Fargaze', 'Orgnil Soulscar', 'Magistrix Erona', 'Innkeeper Velandra', 'Spirit Healer', 'Thrall', 'Caretaker Folsom']
tpl = {}
for l in open(D + 'creature_template.sql', encoding='utf8', errors='replace'):
    m = re.match(r"\((\d+),\d+,\d+,\d+,\d+,\d+,'((?:[^'\\]|\\.)*)'", l)
    if m:
        tpl[m.group(1)] = m.group(2).replace("\\'", "'")
mod = {}
for l in open(D + 'creature_template_model.sql', encoding='utf8', errors='replace'):
    m = re.match(r"\((\d+),0,(\d+),", l)
    if m:
        mod[m.group(1)] = m.group(2)
for e, n in tpl.items():
    if n in names and e in mod:
        print(e, n, mod[e])
