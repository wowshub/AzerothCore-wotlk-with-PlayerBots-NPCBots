-- RebornWOW story chain (STORY2A). One main line per expansion; each node is a
-- plain-language story page plus links to what can be played on this server.
-- Texts are written for newcomers: who, why, what happened.
-- verified = false until the facts have been checked against official sources.
local Guide = _G.SoloAdventureGuide

local Data = {}
Guide.AdventureGuideStoryData = Data

Data.eras = {
    {
        key = "c1",
        title = { zh = "1.x 经典旧世", en = "1.x Classic" },
        blurb = {
            zh = "从黑暗之门打开，到纳克萨玛斯升起——旧世界的八个关键故事。",
            en = "From the opening of the Dark Portal to the rise of Naxxramas: eight key stories of the old world.",
        },
        nodes = {
            {
                key = "c1_dark_portal",
                title = { zh = "黑暗之门", en = "The Dark Portal" },
                tag = { zh = "兽人从另一个世界闯入艾泽拉斯", en = "The orcs break into Azeroth from another world" },
                story = {
                    zh = "兽人的故乡德拉诺正在走向毁灭。术士古尔丹用恶魔的力量腐化了兽人，并与艾泽拉斯的守护者麦迪文联手——而麦迪文早已被燃烧军团的主宰萨格拉斯操控。\n\n他们在南方（今天的诅咒之地）打开了黑暗之门，兽人部落涌入艾泽拉斯。人类的王国暴风城在第一次战争中被攻陷，幸存者逃往北方的洛丹伦。这一切，是后面所有战争的起点。",
                    en = "The orcs' homeworld, Draenor, was dying. The warlock Gul'dan corrupted the orcs with demonic power and joined forces with Medivh, Azeroth's Guardian - who was already controlled by Sargeras, master of the Burning Legion.\n\nTogether they opened the Dark Portal in the south (today's Blasted Lands) and the Horde poured into Azeroth. The human kingdom of Stormwind fell in the First War and the survivors fled north to Lordaeron. This is where every later war begins.",
                },
                people = { zh = "古尔丹、麦迪文、萨格拉斯", en = "Gul'dan, Medivh, Sargeras" },
                links = {
                    { kind = "journey", key = "blasted_lands", zh = "诅咒之地", en = "Blasted Lands" },
                    { kind = "journey", key = "elwynn_forest", zh = "艾尔文森林", en = "Elwynn Forest" },
                    { kind = "dungeon", zh = "开启黑暗之门", en = "Opening of the Dark Portal" },
                },
            },
            {
                key = "c1_alliance_horde",
                title = { zh = "联盟与部落", en = "Alliance and Horde" },
                tag = { zh = "第二次战争，与萨尔的新家园", en = "The Second War, and Thrall's new homeland" },
                story = {
                    zh = "暴风城陷落后，人类、矮人、侏儒和高等精灵结成洛丹伦联盟，在第二次战争中击败了部落，被俘的兽人被关进拘禁营。\n\n年轻的兽人萨尔从小被人类当作角斗士奴役。他逃出后找回了祖先的萨满之道，解放了拘禁营里的同胞，带领他们跨海来到卡利姆多，在杜隆塔尔建立了新的家园，首都以战争英雄之名命名——奥格瑞玛。从此，联盟与部落成为艾泽拉斯两大阵营。",
                    en = "After Stormwind fell, humans, dwarves, gnomes and high elves formed the Alliance of Lordaeron and defeated the Horde in the Second War. The captured orcs were locked in internment camps.\n\nThrall, a young orc raised as a gladiator slave by humans, escaped and rediscovered the shamanic ways of his ancestors. He freed the orcs in the camps and led them across the sea to Kalimdor, where they built a new homeland in Durotar and a capital named after a war hero: Orgrimmar. Since then the Alliance and the Horde have been the two great factions of Azeroth.",
                },
                people = { zh = "萨尔、奥格瑞姆·毁灭之锤", en = "Thrall, Orgrim Doomhammer" },
                links = {
                    { kind = "journey", key = "durotar", zh = "杜隆塔尔", en = "Durotar" },
                    { kind = "journey", key = "hillsbrad_foothills", zh = "希尔斯布莱德丘陵", en = "Hillsbrad Foothills" },
                },
            },
            {
                key = "c1_plague",
                label = { zh = "天灾与瘟疫", en = "Scourge and Plague" },
                title = { zh = "天灾与瘟疫", en = "The Scourge and the Plague" },
                tag = { zh = "洛丹伦的陷落与亡灵的崛起", en = "The fall of Lordaeron and the rise of the undead" },
                story = {
                    zh = "瘟疫在洛丹伦蔓延。王子阿尔萨斯为了追查瘟疫的源头一步步走上黑暗之路，最终拿起了霜之哀伤，成为巫妖王的死亡骑士，亲手毁灭了自己的王国。\n\n洛丹伦变成了亡灵的领地，北部大片土地沦为瘟疫之地。一部分亡灵摆脱了巫妖王的控制，成为被遗忘者；而另一些人则组成银色黎明，坚持对抗天灾军团。",
                    en = "A plague spread across Lordaeron. Prince Arthas, chasing its source, walked step by step down a dark road until he took up Frostmourne, became the Lich King's death knight and destroyed his own kingdom with his own hands.\n\nLordaeron became the land of the undead and vast areas in the north turned into the Plaguelands. Some of the undead broke free of the Lich King and became the Forsaken; others formed the Argent Dawn to keep fighting the Scourge.",
                },
                people = { zh = "阿尔萨斯·米奈希尔、巫妖王", en = "Arthas Menethil, the Lich King" },
                links = {
                    { kind = "journey", key = "tirisfal_glades", zh = "提瑞斯法林地", en = "Tirisfal Glades" },
                    { kind = "journey", key = "western_plaguelands", zh = "西瘟疫之地", en = "Western Plaguelands" },
                    { kind = "dungeon", zh = "斯坦索姆", en = "Stratholme" },
                    { kind = "dungeon", zh = "通灵学院", en = "Scholomance" },
                },
            },
            {
                key = "c1_blackrock",
                label = { zh = "黑石山与黑龙", en = "Blackrock and Dragons" },
                title = { zh = "黑石山与黑龙", en = "Blackrock and the Black Dragonflight" },
                tag = { zh = "火焰与龙族阴谋，藏在一座山里", en = "Fire and dragon schemes hidden in one mountain" },
                story = {
                    zh = "黑石山是旧世界最危险的地方。山底的黑石深渊里，黑铁矮人的皇帝受火焰领主拉格纳罗斯奴役，而熔火之心就是拉格纳罗斯的巢穴；山顶的黑石塔里则盘踞着兽人的黑石氏族。\n\n这一切的幕后，是黑龙死亡之翼的子女：奈法利安在黑翼之巢里制造龙人军团，奥妮克希亚则伪装成暴风城的贵族，在人类宫廷中暗中操控。想弄清旧世界的阴谋，就从这座山开始。",
                    en = "Blackrock Mountain is the most dangerous place of the old world. In the Depths below, the emperor of the Dark Iron dwarves is enslaved by the fire lord Ragnaros, whose lair is the Molten Core; in the Spire above, the orcs of the Blackrock clan hold the peaks.\n\nBehind it all stand the children of the black dragon Deathwing: Nefarian breeds armies of dragonkin in Blackwing Lair, while Onyxia disguises herself as a Stormwind noble and pulls strings in the human court. To understand the old world's plots, start with this mountain.",
                },
                people = { zh = "拉格纳罗斯、奈法利安、奥妮克希亚、死亡之翼", en = "Ragnaros, Nefarian, Onyxia, Deathwing" },
                links = {
                    { kind = "journey", key = "burning_steppes", zh = "燃烧平原", en = "Burning Steppes" },
                    { kind = "journey", key = "searing_gorge", zh = "灼热峡谷", en = "Searing Gorge" },
                    { kind = "dungeon", zh = "黑石深渊", en = "Blackrock Depths" },
                    { kind = "dungeon", zh = "黑石塔", en = "Blackrock Spire" },
                    { kind = "dungeon", zh = "熔火之心", en = "Molten Core" },
                    { kind = "dungeon", zh = "黑翼之巢", en = "Blackwing Lair" },
                    { kind = "dungeon", zh = "奥妮克希亚的巢穴", en = "Onyxia's Lair" },
                },
            },
            {
                key = "c1_scarlet",
                label = { zh = "血色十字军·灰烬使者", en = "Scarlet and Ashbringer" },
                title = { zh = "血色十字军与灰烬使者", en = "The Scarlet Crusade and the Ashbringer" },
                tag = { zh = "圣光的狂热，和一把传说中的剑", en = "Zeal in the name of the Light, and a legendary sword" },
                story = {
                    zh = "天灾的瘟疫折磨着洛丹伦北部。圣骑士团和教会的残部组成血色十字军，宣称要净化一切染疫的人，却很快变成对任何外人的狂热迫害。血色修道院就是他们的总部。\n\n传说中的圣剑“灰烬使者”曾属于圣骑士领袖亚历山大·莫格莱尼，他家族在圣光与黑暗之间的悲剧，是旧世界最著名的传说之一。相传，手持堕落的灰烬使者走进血色修道院，血色十字军会向持剑者下跪。",
                    en = "The Scourge's plague tormented northern Lordaeron. The remnants of the paladin order and the Church formed the Scarlet Crusade, vowing to purge everyone who was infected - and soon turned into fanatics who persecuted any outsider. The Scarlet Monastery is their headquarters.\n\nThe legendary holy sword Ashbringer once belonged to the paladin leader Alexandros Mograine; his family's tragedy between Light and darkness is one of the most famous legends of the old world. It is said that anyone who walks into the Scarlet Monastery wielding the Corrupted Ashbringer will see the Crusaders kneel.",
                },
                people = { zh = "亚历山大·莫格莱尼、血色十字军", en = "Alexandros Mograine, the Scarlet Crusade" },
                links = {
                    { kind = "journey", key = "tirisfal_glades", zh = "提瑞斯法林地", en = "Tirisfal Glades" },
                    { kind = "journey", key = "western_plaguelands", zh = "西瘟疫之地", en = "Western Plaguelands" },
                    { kind = "dungeon", zh = "血色修道院", en = "Scarlet Monastery" },
                    { kind = "planned", zh = "灰烬使者任务线（规划中）", en = "Ashbringer questline (planned)" },
                },
            },
            {
                key = "c1_hakkar",
                title = { zh = "血神哈卡", en = "Hakkar the Soulflayer" },
                tag = { zh = "荆棘谷丛林里的古老巨魔帝国", en = "The ancient troll empire in the jungle of Stranglethorn" },
                story = {
                    zh = "在荆棘谷的丛林深处，古拉巴什巨魔帝国的遗民信奉血神哈卡，用活人献祭来唤醒他。哈卡的化身在祖尔格拉布称王，号召周围的巨魔部落为他而战。\n\n另一座与哈卡有关的建筑是沉没的神庙。阿塔莱巨魔的祭司曾在这里召唤哈卡，龙族为阻止这场仪式，把整座神庙沉入了悲伤沼泽。",
                    en = "Deep in the jungle of Stranglethorn, the descendants of the Gurubashi troll empire worship the blood god Hakkar and wake him with living sacrifices. His avatar rules in Zul'Gurub and calls the surrounding troll tribes to war for him.\n\nAnother place tied to Hakkar is the Sunken Temple, where the priests of the Atal'ai summoned him. To stop the ritual, the dragons sank the whole temple into the Swamp of Sorrows.",
                },
                people = { zh = "哈卡、古拉巴什巨魔、阿塔莱祭司", en = "Hakkar, the Gurubashi trolls, the Atal'ai priests" },
                links = {
                    { kind = "journey", key = "stranglethorn_vale", zh = "荆棘谷", en = "Stranglethorn Vale" },
                    { kind = "journey", key = "swamp_of_sorrows", zh = "悲伤沼泽", en = "Swamp of Sorrows" },
                    { kind = "dungeon", zh = "祖尔格拉布", en = "Zul'Gurub" },
                    { kind = "dungeon", zh = "沉没的神庙", en = "The Sunken Temple" },
                },
            },
            {
                key = "c1_ahnqiraj",
                title = { zh = "安其拉之战", en = "The War of Ahn'Qiraj" },
                tag = { zh = "沉睡在沙漠下的上古之神仆从", en = "The servants of an old god sleeping beneath the sands" },
                story = {
                    zh = "数千年前，上古之神克苏恩的仆从——其拉虫族——席卷卡利姆多，被暗夜精灵、龙族与各族联军击退，并被封印在安其拉。\n\n沙漠中的封印松动后，克苏恩的仆从再次苏醒。联盟与部落的勇士必须集齐钥匙、敲响古老的大铜锣，打开安其拉的大门，在虫族出动之前先一步冲进去，终结这场上古的战争。",
                    en = "Thousands of years ago the servants of the old god C'Thun - the qiraji - swept across Kalimdor. They were driven back by the night elves, the dragons and the allied armies, and sealed inside Ahn'Qiraj.\n\nNow the seal in the desert is weakening and the servants are stirring again. Heroes of the Alliance and the Horde must gather the keys, strike the ancient gong, open the gates and storm in before the swarm marches out, to end that ancient war.",
                },
                people = { zh = "克苏恩、其拉虫族、青铜龙", en = "C'Thun, the qiraji, the bronze dragonflight" },
                links = {
                    { kind = "journey", key = "silithus", zh = "希利苏斯", en = "Silithus" },
                    { kind = "journey", key = "tanaris", zh = "塔纳利斯", en = "Tanaris" },
                    { kind = "dungeon", zh = "安其拉废墟", en = "Ruins of Ahn'Qiraj" },
                    { kind = "dungeon", zh = "安其拉神殿", en = "Ahn'Qiraj Temple" },
                },
            },
            {
                key = "c1_naxxramas",
                label = { zh = "纳克萨玛斯·银色黎明", en = "Naxxramas and Dawn" },
                title = { zh = "纳克萨玛斯与银色黎明", en = "Naxxramas and the Argent Dawn" },
                tag = { zh = "旧世界的最后一战，和通往北方的钥匙", en = "The last battle of the old world, and the road north" },
                story = {
                    zh = "天灾的浮空要塞纳克萨玛斯悬在东瘟疫之地上空，指挥它的是巫妖王手下的大巫妖克尔苏加德。与天灾对抗的是银色黎明——一个由各族联合组成、以圣光之愿礼拜堂为据点的反瘟疫组织。\n\n击退纳克萨玛斯的进攻，是旧世界故事的终点。但巫妖王真正的计划在遥远的北方：冰冷的诺森德，那里是下一个故事的开始。",
                    en = "The Scourge's floating fortress Naxxramas hovers over the Eastern Plaguelands, commanded by the Lich King's archlich Kel'Thuzad. Against the Scourge stand the Argent Dawn, an anti-plague order made of all races, based at Light's Hope Chapel.\n\nRepelling the attack from Naxxramas is the end of the old world's story. But the Lich King's real plan lies far to the north, in frozen Northrend - the beginning of the next story.",
                },
                people = { zh = "克尔苏加德、银色黎明", en = "Kel'Thuzad, the Argent Dawn" },
                links = {
                    { kind = "journey", key = "eastern_plaguelands", zh = "东瘟疫之地", en = "Eastern Plaguelands" },
                    { kind = "dungeon", zh = "纳克萨玛斯", en = "Naxxramas" },
                },
            },
        },
    },
    { key = "c2", title = { zh = "2.x 燃烧的远征", en = "2.x Burning Crusade" }, comingSoon = true },
    { key = "c3", title = { zh = "3.x 巫妖王之怒", en = "3.x Wrath" }, comingSoon = true },
    { key = "c4", title = { zh = "4.x 大地的裂变", en = "4.x Cataclysm" }, comingSoon = true },
    { key = "c5", title = { zh = "5.x 熊猫人之谜", en = "5.x Pandaria" }, comingSoon = true },
    { key = "c6", title = { zh = "6.x 德拉诺之王", en = "6.x Draenor" }, comingSoon = true },
    { key = "c7", title = { zh = "7.x 军团再临", en = "7.x Legion" }, comingSoon = true },
    { key = "c8", title = { zh = "8.x 争霸艾泽拉斯", en = "8.x Azeroth" }, comingSoon = true },
    { key = "c9", title = { zh = "9.x 暗影国度", en = "9.x Shadowlands" }, comingSoon = true },
    { key = "c10", title = { zh = "10.x 巨龙时代", en = "10.x Dragonflight" }, comingSoon = true },
    { key = "c11", title = { zh = "11.x 地心之战", en = "11.x War Within" }, comingSoon = true },
    { key = "c12", title = { zh = "12.x 至暗之夜", en = "12.x Midnight" }, comingSoon = true },
}
