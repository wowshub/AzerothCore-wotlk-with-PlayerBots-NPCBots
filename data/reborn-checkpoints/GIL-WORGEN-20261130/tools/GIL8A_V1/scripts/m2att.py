import io, sys, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
for p in ('Creature/NorthrendFrostWurm/NorthrendFrostWurm', 'Creature/FelBat/BatTaxi', 'Creature/Hippogryph/Hippogryph', 'Creature/FelBat/FelBat', 'Creature/Gryphon/Gryphon_Skeletal_Mount', 'Creature/GlaiveThrowerVehicle/GlaiveThrowerVehicle', 'Creature/Hippogryph/Hippogryph_Mount', 'Creature/Hippogryph/RidingHippogryph', 'Creature/Bat/Bat'):
    name = p.replace('/', B) + '.m2'
    c = carriers(name)
    if not c:
        print(p, 'not in MPQ'); continue
    d = c[-1][1]
    if d[:4] != b'MD20':
        print(p, d[:4]); continue
    na, oa = struct.unpack_from('<II', d, 0xF0)
    nl, ol = struct.unpack_from('<II', d, 0xF8)
    ids = [struct.unpack_from('<I', d, oa + i * 40)[0] for i in range(na)]
    nanim, oanim = struct.unpack_from('<II', d, 0x1C)
    anims = sorted({struct.unpack_from('<H', d, oanim + i * 64)[0] for i in range(nanim)})
    pos = {struct.unpack_from('<I', d, oa + i * 40)[0]: [round(v, 1) for v in struct.unpack_from('<3f', d, oa + i * 40 + 8)] for i in range(na)}
    print(p, [a for a, _ in c], '| attachment ids', ids, '| 0:', pos.get(0), '21:', pos.get(21), '| fly anims', [a for a in (0, 4, 5, 135, 136, 137, 158) if a in anims])
