-- DUNG3A (2026-11-28, Claude): retail-port dungeons for the map boss list. Generated.
local _, YssBossLoot = ...
local name = "The Blinding Vale"
local ext = "高版本副本"
if not YssBossLoot.MapLevels.Dungeon[ext] then
	table.insert(YssBossLoot.Ext, ext)
	YssBossLoot.MapLevels.Dungeon[ext] = {}
end
YssBossLoot.MapLevels.Dungeon[ext][name] = "80|81"
YssBossLoot.IDs.Dungeon[name] = 20420
for _, id in ipairs({ 20420, 20421 }) do
	YssBossLoot.IDs.rDungeon[id] = name
	YssBossLoot.IDs.type[id] = 'Dungeon'
end
YssBossLoot.Levels.Dungeon[name] = 0
YssBossLoot.Bosses.Dungeon[name] = {
	["Lightblossom Trinity"] = "0:5157:2479",
	["Ikuzz the Light Hunter"] = "0:5288:5697",
	["Lightwarden Ruia"] = "0:8816:4220",
	["Ziekket"] = "0:4209:5011",
}
local zh = YssBossLoot.ZoneZhCN
if zh then zh[name] = "夺目谷" end
local bz = YssBossLoot.BossZhCN
if bz then
	bz["Lightblossom Trinity"] = "密林三杰"
	bz["Ikuzz the Light Hunter"] = "圣光猎手伊库兹"
	bz["Lightwarden Ruia"] = "护光者鲁伊亚"
	bz["Ziekket"] = "兹欧凯特"
end
local data = LibStub("LibInstanceLootData_data-1.0.01", true)
if data and data.Loot and data.Loot.Dungeon then
	data.Loot.Dungeon[name] = {
		["SortedBossList"] = "Lightblossom Trinity|Ikuzz the Light Hunter|Lightwarden Ruia|Ziekket|",
		["Lightblossom Trinity"] = "1@9251185:2857,9251183:2857,9251184:2857,9251182:2857,9251180:2857,9251181:2857,9250254:2857",
		["Ikuzz the Light Hunter"] = "1@9251190:3333,9251189:3333,9251187:3333,9251186:3333,9251188:3333,9250238:3333",
		["Lightwarden Ruia"] = "1@9250214:3333,9251194:3333,9251191:3333,9251193:3333,9251192:3333,9251165:3333",
		["Ziekket"] = "1@9251199:2857,9251198:2857,9251200:2857,9251197:2857,9251196:2857,9251195:2857,9250259:2857",
	}
end

-- TWCG2A (2026-11-30, Claude): Turtle WoW dungeons on the map boss list. Generated.
do
	local name = "Crescent Grove"
	local ext = "乌龟服副本"
	if not YssBossLoot.MapLevels.Dungeon[ext] then
		table.insert(YssBossLoot.Ext, ext)
		YssBossLoot.MapLevels.Dungeon[ext] = {}
	end
	YssBossLoot.MapLevels.Dungeon[ext][name] = "32|38"
	YssBossLoot.IDs.Dungeon[name] = 1265
	YssBossLoot.IDs.rDungeon[1265] = name
	YssBossLoot.IDs.type[1265] = 'Dungeon'
	YssBossLoot.Levels.Dungeon[name] = 0
	YssBossLoot.Bosses.Dungeon[name] = {
		["Warden Liferoot"] = "0:4932:5077",
		["Warden Treeshade"] = "0:4466:5332",
		["Elder 'One Eye'"] = "0:5168:3522",
		["Elder Blackmaw"] = "0:5089:3542",
		["Grovetender Engryss"] = "0:5130:3549",
		["Keeper Ranathos"] = "0:4312:4342",
		["High Priestess A'lathea"] = "0:5733:6806",
		["Fenektis the Deceiver"] = "0:4333:7955",
		["Master Raxxieth"] = "0:6047:8807",
	}
	local zh = YssBossLoot.ZoneZhCN
	if zh then zh[name] = "新月林地" end
	local bz = YssBossLoot.BossZhCN
	if bz then
		bz["Warden Liferoot"] = "看守者活根"
		bz["Warden Treeshade"] = "看守者树影"
		bz["Elder 'One Eye'"] = "“独眼”长老"
		bz["Elder Blackmaw"] = "黑喉长老"
		bz["Grovetender Engryss"] = "林地看护者恩格瑞斯"
		bz["Keeper Ranathos"] = "守护者拉纳索斯"
		bz["High Priestess A'lathea"] = "高阶女祭司阿拉西娅"
		bz["Fenektis the Deceiver"] = "欺诈者菲内克提斯"
		bz["Master Raxxieth"] = "拉克西斯大师"
	end
	local data = LibStub("LibInstanceLootData_data-1.0.01", true)
	if data and data.Loot and data.Loot.Dungeon then
		data.Loot.Dungeon[name] = {
			["SortedBossList"] = "Warden Liferoot|Warden Treeshade|Elder 'One Eye'|Elder Blackmaw|Grovetender Engryss|Keeper Ranathos|High Priestess A'lathea|Fenektis the Deceiver|Master Raxxieth|",
			["Warden Liferoot"] = "1@9283230:3330,9283231:3330,9283232:3330",
			["Warden Treeshade"] = "1@9283230:3330,9283231:3330,9283232:3330",
			["Elder 'One Eye'"] = "1@9283201:20,9283202:20,9283200:1,9283203:1,9283204:20,9283205:20,9283206:1,9283207:1,9261552:1,9261553:1,9261554:1,9261555:1",
			["Elder Blackmaw"] = "1@9283201:20,9283202:20,9283200:1,9283203:1,9283204:20,9283205:20,9283206:1,9283207:1,9261552:1,9261553:1,9261554:1,9261555:1",
			["Grovetender Engryss"] = "1@9283220:2375,9283221:2375,9283222:2375,9283223:2375,9283224:500",
			["Keeper Ranathos"] = "1@9283225:2375,9283226:2375,9283227:2375,9283228:2375,9283229:500",
			["High Priestess A'lathea"] = "1@9283208:3000,9283209:3000,9283211:3000,9283210:1000",
			["Fenektis the Deceiver"] = "1@9283212:2500,9283213:2500,9283214:2500,9283215:2500",
			["Master Raxxieth"] = "1@9283216:2500,9283217:2500,9283218:2500,9283219:2500,9260258:50",
		}
	end
end

-- COA937D (2026-12-03, Claude): Road to De Other Side on the map boss list. Generated.
do
	local name = "Road to De Other Side"
	local ext = "飞升副本"
	if not YssBossLoot.MapLevels.Dungeon[ext] then
		table.insert(YssBossLoot.Ext, ext)
		YssBossLoot.MapLevels.Dungeon[ext] = {}
	end
	YssBossLoot.MapLevels.Dungeon[ext][name] = "15|60"
	YssBossLoot.IDs.Dungeon[name] = 2033
	for _, id in ipairs({ 2033, 20450 }) do
		YssBossLoot.IDs.rDungeon[id] = name
		YssBossLoot.IDs.type[id] = 'Dungeon'
	end
	YssBossLoot.Levels.Dungeon[name] = 0
	YssBossLoot.Bosses.Dungeon[name] = {
		["Muzah, the Shadow Hunter"] = "0:4866:7075",
		["Drak'math the Sinister King"] = "0:2621:4695",
		["Chimeric Embryo"] = "0:5747:4626",
	}
	local zh = YssBossLoot.ZoneZhCN
	if zh then zh[name] = "通往彼岸之路" end
	local bz = YssBossLoot.BossZhCN
	if bz then
		bz["Muzah, the Shadow Hunter"] = "暗影猎手穆扎"
		bz["Drak'math the Sinister King"] = "险恶之王德拉克玛斯"
		bz["Chimeric Embryo"] = "嵌合胚胎"
	end
	local data = LibStub("LibInstanceLootData_data-1.0.01", true)
	if data and data.Loot and data.Loot.Dungeon then
		data.Loot.Dungeon[name] = {
			["SortedBossList"] = "Muzah, the Shadow Hunter|Drak'math the Sinister King|Chimeric Embryo|",
			["Muzah, the Shadow Hunter"] = "1@559302:2000,559306:2000,559314:2000,559321:2000,559329:2000,559334:2000,559344:2000,559353:2000,559356:2000,559362:2000|2@278150:2000,278796:2000,282126:2000,285268:2000,291992:2000,292419:2000,294812:2000,295635:2000,295801:2000,298299:2000",
			["Drak'math the Sinister King"] = "1@559308:1667,559312:1667,559316:1667,559322:1667,559327:1667,559328:1667,559336:2000,559338:2000,559345:2000,559350:2000,559355:2000|2@279032:1667,280772:1667,283110:1667,285341:1667,290556:1667,291949:1667,292666:2000,292764:2000,294920:2000,295500:2000,295758:2000",
			["Chimeric Embryo"] = "1@559301:1667,559313:1667,559318:1667,559325:1667,559330:1667,559331:1667,559333:2000,559340:2000,559343:2000,559357:2000,559365:2000|2@278090:1667,281805:1667,283994:1667,289303:1667,292245:1667,292333:1667,292376:2000,293563:2000,294230:2000,297225:2000,298342:2000",
		}
	end
end

-- N1C (2026-12-04, Claude): Vaults of the Inquisition on the map boss list. Generated.
do
	local name = "Vaults of the Inquisition"
	local ext = "飞升副本"
	if not YssBossLoot.MapLevels.Dungeon[ext] then
		table.insert(YssBossLoot.Ext, ext)
		YssBossLoot.MapLevels.Dungeon[ext] = {}
	end
	YssBossLoot.MapLevels.Dungeon[ext][name] = "15|60"
	YssBossLoot.IDs.Dungeon[name] = 2032
	YssBossLoot.IDs.rDungeon[2032] = name
	YssBossLoot.IDs.type[2032] = 'Dungeon'
	YssBossLoot.Levels.Dungeon[name] = 0
	YssBossLoot.Bosses.Dungeon[name] = {
		["Merciless Echo"] = "0:4727:6924",
		["His Majesty Darkandle"] = "0:6319:2380",
		["The Deceiver's Presence"] = "0:7710:4876",
	}
	local zh = YssBossLoot.ZoneZhCN
	if zh then zh[name] = "审判庭地窖" end
	local bz = YssBossLoot.BossZhCN
	if bz then
		bz["Merciless Echo"] = "无情回响"
		bz["His Majesty Darkandle"] = "暗烛陛下"
		bz["The Deceiver's Presence"] = "欺诈者的显现"
	end
	local data = LibStub("LibInstanceLootData_data-1.0.01", true)
	if data and data.Loot and data.Loot.Dungeon then
		data.Loot.Dungeon[name] = {
			["SortedBossList"] = "Merciless Echo|His Majesty Darkandle|The Deceiver's Presence|",
			["Merciless Echo"] = "1@559301:2000,559306:2000,559311:2000,559319:2000,559320:2000,559339:2500,559346:2500,559349:2500,559361:2500|2@278090:2000,278796:2000,559311:2000,559319:2000,559320:2000,559339:2500,559346:2500,559349:2500,559361:2500",
			["His Majesty Darkandle"] = "1@559305:2000,559309:2000,559310:2000,559317:2000,559326:2000,559332:2500,559342:2500,559351:2500,559352:2500|2@559305:2000,559309:2000,559310:2000,559317:2000,559326:2000,559332:2500,559342:2500,559351:2500,559352:2500",
			["The Deceiver's Presence"] = "1@559300:2500,559315:2500,559323:2500,559324:2500,559335:2000,559337:2000,559341:2000,559347:2000,559360:2000|2@559300:2500,559315:2500,559323:2500,559324:2500,559335:2000,559337:2000,559341:2000,559347:2000,559360:2000",
		}
	end
end
