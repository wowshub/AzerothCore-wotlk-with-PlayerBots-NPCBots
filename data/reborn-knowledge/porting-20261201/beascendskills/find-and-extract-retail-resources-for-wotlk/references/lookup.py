import re, sys
D = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world' + chr(92)
names = [n for n in sys.argv[1].split(',') if n]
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
for n in names:
    hits = [(e, mod.get(e)) for e, nm in tpl.items() if nm == n and e in mod]
    print(n, hits[:4])
