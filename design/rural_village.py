"""Villages: present-day farms and hamlets, one set of materials per climate."""
from rural_lib import B, CNF, IA, RF, TF, done, shade

CLIMATES = {
    'plains': dict(wall='birch_planks', wains='stone_bricks', band='stripped_spruce_wood', post='stripped_dark_oak_log', gable='birch_planks',
                   inner='tfmg:white_concrete', floor='oak_planks', base='stone_bricks', roof='deepslate_tile_stairs', cap='deepslate_tile_slab', verge='spruce_stairs',
                   shutter='dark_oak_trapdoor', sill='spruce_trapdoor', porch='spruce_planks', fence='spruce_fence', door='spruce_door', idoor='birch_door',
                   color='green', bed='green', carpet='green_carpet', wood='oak', unit='white', chest='oak', kind='gable',
                   barn='mangrove_planks', crop=('wheat', 7, 'carrots', 7)),
    'desert': dict(wall='white_terracotta', steps='acacia_stairs', wains='smooth_sandstone', band='orange_terracotta', post='stripped_oak_log', roofing='smooth_sandstone',
                   inner='tfmg:white_concrete', floor='light_gray_terracotta', base='cut_sandstone', roof='smooth_sandstone_stairs', cap='smooth_sandstone_slab', verge='sandstone_stairs',
                   shutter='acacia_trapdoor', sill='acacia_trapdoor', porch='terracotta', fence='oak_fence', door='acacia_door', idoor='oak_door',
                   color='orange', bed='orange', carpet='orange_carpet', wood='acacia', unit='cyan', chest='acacia', kind='flat',
                   barn=IA + 'slightly_rusted_iron_sheetmetal', crop=('beetroots', 3, 'wheat', 7)),
    'cold': dict(wall='spruce_planks', wains='cobblestone', band='birch_planks', post='stripped_spruce_log', gable='spruce_planks',
                 inner='birch_planks', floor='dark_oak_planks', base='cobblestone', roof=TF + 'light_gray_concrete_stairs', cap=TF + 'light_gray_concrete_slab', verge='birch_stairs',
                 shutter='birch_trapdoor', sill='birch_trapdoor', porch='spruce_planks', fence='birch_fence', door='birch_door', idoor='spruce_door',
                 color='red', bed='red', carpet='red_carpet', wood='spruce', unit='spruce', chest='spruce', kind='gable',
                 barn='red_terracotta', crop=('potatoes', 7, 'beetroots', 3)),
    'warm': dict(wall='create:small_ochrum_bricks', wains='mud_bricks', band='packed_mud', post='stripped_dark_oak_log', gable='acacia_planks',
                 inner='white_terracotta', floor='acacia_planks', base='mud_bricks', roof=IA + 'rusted_metal_plate_block_stairs', cap=IA + 'rusted_metal_plate_block_slab',
                 verge='dark_oak_stairs', shutter='dark_oak_trapdoor', sill='acacia_trapdoor', porch='packed_mud', fence='dark_oak_fence', door='acacia_door', idoor='acacia_door',
                 color='yellow', bed='yellow', carpet='yellow_carpet', wood='acacia', unit='white', chest='dark_oak', kind='low',
                 barn=IA + 'rusted_iron_sheetmetal', crop=('wheat', 7, 'potatoes', 7)),
    'wet': dict(wall='jungle_planks', wains='bamboo_planks', band='stripped_jungle_wood', post='stripped_jungle_log', gable='bamboo_planks',
                inner='bamboo_planks', floor='jungle_planks', base='jungle_planks', roof=IA + 'slightly_rusted_metal_plate_block_stairs', cap=IA + 'slightly_rusted_metal_plate_block_slab',
                verge='bamboo_stairs', shutter='mangrove_trapdoor', sill='mangrove_trapdoor', porch='jungle_planks', fence='jungle_fence', door='mangrove_door',
                idoor='bamboo_door', color='cyan', bed='cyan', carpet='cyan_carpet', wood='jungle', unit='white', chest='mangrove', kind='gable',
                barn='mangrove_planks', crop=('potatoes', 7, 'carrots', 7)),
}
TILE = IA + 'ceramic_floortiles'
PLACES = {}  # towns reuse some of these houses with their own materials


def where(name):
    if name in PLACES:
        return PLACES[name]
    return dict(tiers=['village'], styles=['hamlet_' + name.split('_')[-1]], zones=['core', 'mid', 'edge'])


def furnish_porch(p, c, bench, box):
    for x in bench:
        p.set(x, 1, 2, f"{RF}{c['wood']}_chair[facing=south,tucked=false]")
    p.set(box, 1, 2, f"{RF}{c['wood']}_crate[open=true]")


def cottage(name, c):
    """Hall, living room, kitchen, bathroom and one bedroom; the back door was boarded up."""
    k = c['kind']
    p = B(15, 13, 14, **c)
    p.plan(1, 4, [
        '               ',
        ' _____________ ',
        ' _____________ ',
        ' +HHH##D##HHH+ ',
        ' #p.eh%..%kKn# ',
        ' Hs..T%..%..cH ',
        ' Hs...d..o..tH ',
        ' #a.Y.%N.%fFc# ',
        ' #%%%%%..%%%%# ',
        ' HBb.G%..%v.q# ',
        ' HBb..d..d...H ',
        ' #p.LQ%.X%R.Z# ',
        ' +HHH##D##HHH+ '])
    p.tiles(10, 4, 12, 7, TILE)
    p.tiles(10, 9, 12, 11, TILE)
    p.rug(3, 5, 4, 7)
    p.set(7, 1, 4, RF + 'door_mat[facing=south]')
    p.board_up(12, 2, 10, 'west')
    p.dress(boxes=True)
    p.porch(1, 13, 1, h=3, posts=(1, 5, 9, 13), gaps=(6, 7, 8), post=c['post'])
    p.set(1, 1, 2, c['fence'])
    p.set(13, 1, 2, c['fence'])
    furnish_porch(p, c, (3, 4), 11)
    p.set(9, 1, 2, 'potted_fern')
    if k == 'flat':
        p.cover('flat', 1, 3, 13, 12, 5)
        for x in range(1, 14):
            p.set(x, 4, 1, 'stripped_oak_log[axis=x]')
            if x % 2:
                p.set(x, 4, 0, 'stripped_oak_log[axis=z]')
                p.set(x, 4, 2, 'stripped_oak_log[axis=z]')
        for x in (3, 7, 11):
            p.put(x, 4, 13, 'stripped_oak_log[axis=z]')
        p.ac(9, 6, 8)
        p.solar(9, 5, 11, 6, 6)
        p.fill(4, 6, 7, 5, 7, 8, IA + 'ceramic_tiles')
        p.set(4, 8, 7, 'smooth_quartz_slab[type=bottom]')
    else:
        p.shed(0, 0, 14, 2, 3, half=1)
        p.cover(k, 1, 3, 13, 12, 5, front=0)
        p.chimney(14, 7, 0, 10, 'bricks' if k == 'gable' else 'mud_bricks')
        if k == 'gable':
            p.cross_gable(7, 4, 2, 3, 5)
    if 'bayou' in name:
        p.lift(2, c['post'], [(x, 0, 'south') for x in (6, 7, 8)] + [(7, 15, 'north')], shade(c['porch'], 'stairs'), front=1, back=1)
    if name.endswith('wet'):
        p.lift(1, 'stripped_jungle_log', [(7, 0, 'south'), (6, 0, 'south'), (8, 0, 'south'), (7, 13, 'north')], 'jungle_stairs')
    done(p, name, category='residential', **{'weight': 12, **where(name)})


def farmhouse(name, c):
    """Two storeys: living room, kitchen, study, laundry and bath below, three bedrooms and a bath above."""
    k = c['kind']
    p = B(17, 19, 16, **c)
    p.plan(1, 4, [
        ' _______________ ',
        ' _______________ ',
        ' _______________ ',
        ' +HHH###D##HHH#+ ',
        ' #p...h%..%kKnK# ',
        ' Hs..eT%..%...fH ',
        ' Hs....d..o...FH ',
        ' #a.Y..%..%.ctc# ',
        ' #%%%%%%/.%.ctc# ',
        ' #h.w.3%/.%%%%%# ',
        ' Hh.c..%/.d....H ',
        ' #.....%/.%vzz.# ',
        ' H..L..d/.%....H ',
        ' #pX..l%.N%4.xq# ',
        ' +HHH###D##HHH#+ '])
    rows = [
        '', '', '',
        ' +WWW##WWW##WWW+ ',
        ' #GG..p%.p%BbYY# ',
        ' W.....%..%...YW ',
        ' WBb...d..d..cwW ',
        ' #Bb..L%..%Bb.G# ',
        ' #%%%%%%/.%%%%%# ',
        ' WBb.Lp%/.%v.q.# ',
        ' #.....%/.%....W ',
        ' #Q..G.%/.d..zz# ',
        ' W..c..d/.%....# ',
        ' #h.w.C%.N%Z.Q.# ',
        ' +WW##WWWWW##WW+ ']
    p.slab(5, rows, c['band'], '#+W')
    p.pal['wains'] = None
    p.plan(6, 3, rows)
    p.flight(8, 1, 8, 'south', 5)
    p.tiles(11, 4, 14, 8, TILE)
    p.tiles(11, 10, 14, 13, TILE)
    p.tiles(11, 9, 14, 13, TILE, 5)
    p.rug(3, 5, 5, 7)
    p.rug(3, 5, 4, 7, 6)
    p.board_up(2, 2, 12, 'east')
    p.set(8, 1, 4, RF + 'door_mat[facing=south]')
    p.dress(boxes=True)
    p.porch(1, 15, 1, h=3, posts=(1, 5, 10, 15), gaps=(6, 7, 8, 9), post=c['post'])
    p.set(1, 1, 2, c['fence'])
    p.set(15, 1, 2, c['fence'])
    furnish_porch(p, c, (3, 4), 12)
    p.set(13, 1, 2, 'potted_fern')
    p.set(5, 1, 2, f"{RF}{c['wood']}_mail_box[facing=south]")
    if k == 'flat':
        for x in range(1, 16):
            p.set(x, 4, 1, 'stripped_oak_log[axis=x]')
            for z in (0, 2):
                p.set(x, 4, z, 'smooth_sandstone_slab[type=top]')
        p.cover('flat', 1, 3, 15, 14, 9)
        for x in (3, 6, 10, 13):
            p.put(x, 8, 15, 'stripped_oak_log[axis=z]')
            p.put(x, 8, 2, 'stripped_oak_log[axis=z]')
        p.ac(11, 10, 9)
        p.solar(9, 5, 12, 6, 10)
        p.fill(4, 10, 8, 5, 11, 9, IA + 'ceramic_tiles')
    else:
        p.shed(0, 0, 16, 2, 4)
        p.cover(k, 1, 3, 15, 14, 9)
        p.chimney(16, 6, 0, 14, 'bricks' if k == 'gable' else 'mud_bricks')
        if k == 'gable':
            p.cross_gable(8, 4, 2, 3, 9)
    done(p, name, category='residential', **{'weight': 8, **where(name)})


def barn(name, c):
    """Gambrel barn with stalls and a hay loft where somebody slept."""
    wood = c['barn']
    p = B(15, 15, 18, **{**c, 'wall': wood, 'wains': c['base'], 'band': None, 'shutter': None, 'gable': wood, 'post': 'stripped_birch_log', 'floor': 'packed_mud', 'inner': 'spruce_planks'})
    p.plan(1, 5, [
        '',
        ' +##W#OOO#W##+ ',
        ' #x.........8# ',
        ' #2.........J# ',
        ' W7.........JW ',
        ' #..........x# ',
        ' #..........X# ',
        ' W...........W ',
        ' #...........# ',
        ' #..........1# ',
        ' W...........W ',
        ' #...........# ',
        ' #...........# ',
        ' W...........W ',
        ' #...........# ',
        ' #...........# ',
        ' +##W##D##W##+ '])
    p.fill(6, 1, 1, 8, 4, 1, 'air')
    white = 'stripped_birch_log'
    p.fill(5, 1, 0, 5, 4, 0, white)
    p.fill(9, 1, 0, 9, 4, 0, white)
    p.fill(5, 5, 0, 9, 5, 0, white + '[axis=x]')
    for x in (3, 4, 10, 11):
        for y in range(1, 5):
            p.set(x, y, 0, f"{'birch' if y in (1, 4) or (x + y) % 2 else 'spruce'}_trapdoor[facing=north,half=bottom,open=true]")
    for z0 in (8, 11):  # stalls
        for x in (2, 3, 4, 10, 11, 12):
            p.set(x, 1, z0, 'spruce_fence')
        for x in (4, 10):
            p.set(x, 1, z0 + 1, 'spruce_fence_gate[facing=east,open=true]')
            p.set(x, 1, z0 + 2, 'spruce_fence')
    for x, z in ((2, 9), (2, 12), (12, 12), (11, 9), (3, 12)):
        p.set(x, 1, z, 'hay_block[axis=x]')
    p.set(2, 1, 10, 'cauldron')
    p.set(4, 1, 14, 'spruce_fence')
    p.set(12, 1, 15, 'spawner')
    p.fill(2, 6, 7, 12, 6, 15, 'spruce_planks')  # loft
    p.levels.add(7)
    p.fill(6, 6, 7, 8, 6, 11, 'air')
    for x in (2, 3, 4, 5, 9, 10, 11, 12):
        p.set(x, 7, 7, 'spruce_fence')
    for z in range(8, 12):
        p.set(5, 7, z, 'spruce_fence')
        p.set(9, 7, z, 'spruce_fence')
    for x in range(5, 10):
        p.set(x, 7, 12, 'spruce_fence')
    for x, z in ((2, 13), (3, 14), (2, 14), (12, 9), (12, 13), (11, 14), (12, 14), (12, 10)):
        p.set(x, 7, z, 'hay_block[axis=y]')
    p.set(12, 8, 14, 'hay_block[axis=z]')
    p.set(3, 7, 9, 'barrel[facing=up]')
    p.set(3, 7, 10, 'gray_carpet')
    p.set(3, 7, 11, 'light_gray_carpet')
    p.set(2, 7, 11, 'candle[candles=2,lit=false]')
    p.fill(2, 7, 9, 2, 7, 10, 'hay_block[axis=x]')
    p.ladder(8, 1, 15, 6, 'north')
    for x, z in ((4, 3), (4, 5), (6, 3), (6, 5)):  # tractor
        p.set(x, 1, z, 'black_concrete')
    p.fill(5, 1, 3, 5, 1, 5, 'gray_concrete')
    p.fill(5, 2, 3, 5, 2, 4, TF + 'green_concrete')
    p.set(5, 2, 5, RF + 'black_sofa[facing=south,shape=default]')
    p.set(5, 3, 3, 'iron_bars')
    roof, cap = c['roof'], c['cap']
    full = 'deepslate_tiles' if 'deepslate' in roof else roof[:-7]
    for z in range(18):
        for x in range(15):
            i, f = min(x, 14 - x), 'east' if x < 7 else 'west'
            if i == 0:
                p.set(x, 5, z, f'{roof}[facing={f},half=bottom]')
            elif i < 3:
                p.set(x, 4 + 2 * i, z, full)
                p.set(x, 5 + 2 * i, z, f'{roof}[facing={f},half=bottom]')
            else:
                kind = 'bottom' if (i - 3) % 2 == 0 else 'double' if z in (1, 16) else 'top'
                p.set(x, 10 + (i - 3) // 2, z, f'{cap}[type={kind}]')
            if z in (1, 16) and i:
                for y in range(6, 4 + 2 * i if i < 3 else 10 + (i - 3) // 2):
                    p.set(x, y, z, wood)
    for z in (1, 16):
        p.fill(6, 7, z, 8, 8, z, white)
        p.set(7, 8, z, p.pal['pane'])
        p.set(7, 7, z, 'spruce_planks')
    for y in (7, 8):
        p.set(6, y, 0, 'birch_trapdoor[facing=north,half=bottom,open=true]')
        p.set(8, y, 0, 'birch_trapdoor[facing=north,half=bottom,open=true]')
    p.dress()
    done(p, name, category='industrial', **{'weight': 6, 'max': 2, **where(name)})


def machine_shed(name, c):
    """Open fronted metal shed: tractor, work bench, office and the bunk room of a farm hand."""
    metal = c['barn'] if ':' in c['barn'] else IA + 'rusted_iron_sheetmetal'
    plate = IA + 'slightly_rusted_metal_plate_block'
    p = B(18, 11, 15, **{**c, 'wall': metal, 'wains': c['base'], 'shutter': None, 'gable': metal, 'floor': TF + 'concrete', 'post': c['post'],
                         'cap': plate + '_slab', 'verge': IA + 'metal_plate_block_stairs'})
    p.plan(1, 5, [
        '',
        ' +OOO+OOO+##D#WW+ ',
        ' #x......X%...wx# ',
        ' W........%...c.W ',
        ' #J.......d.....# ',
        ' W........%L...TW ',
        ' #........%%d%%%# ',
        ' #........%..%.q# ',
        ' W........%b.d.vW ',
        ' #1.......%BC%Z.# ',
        ' W........%%%%%%# ',
        ' #8............J# ',
        ' W2.7....X..x..JW ',
        ' +##WW##WW##WW##+ '])
    for x in (2, 3, 4, 6, 7, 8):
        p.fill(x, 1, 1, x, 4, 1, 'air')
        p.set(x, 5, 1, IA + 'rusted_metal_plate_block')
    p.fill(3, 1, 4, 3, 1, 8, 'gray_concrete')  # tractor
    for x, y, z in ((2, 1, 4), (4, 1, 4), (2, 1, 8), (4, 1, 8), (2, 1, 7), (4, 1, 7), (2, 2, 7), (4, 2, 7)):
        p.set(x, y, z, 'black_concrete')
    p.fill(3, 2, 4, 3, 2, 6, TF + 'red_concrete')
    p.set(3, 2, 7, RF + 'black_sofa[facing=south,shape=default]')
    p.set(3, 3, 4, 'iron_bars')
    for x, y, z in ((8, 1, 6), (8, 1, 7), (8, 2, 6), (7, 1, 9), (8, 1, 9)):
        p.set(x, y, z, 'hay_block[axis=x]')
    p.set(6, 1, 12, 'spawner')
    p.dress()
    p.cover('low', 1, 1, 16, 13, 6, ceiling=False)
    p.attic = 5
    p.set(3, 2, 8, TF + 'gray_concrete_slab[type=bottom]')
    p.slab(5, ['', '', *['           ooooo'] * 4, '           ooooo', *['           ooooo'] * 3], c['band'], 'o')
    for x in range(10, 16):
        p.set(x, 4, 0, f"{plate}_slab[type=bottom]")
    done(p, name, category='industrial', **{'weight': 6, 'max': 2, **where(name)})


def field(name, c):
    """Fenced crop field with a tool lean-to and a scarecrow."""
    p = B(17, 7, 14, **c)
    a, age_a, b, age_b = c['crop']
    fence = c['fence']
    p.ring(0, 1, 0, 16, 1, 13, fence)
    for x in (0, 4, 12, 16):
        for z in (0, 13):
            p.set(x, 1, z, c['post'])
            p.set(x, 0, z, 'coarse_dirt')
    p.set(8, 1, 0, f'{fence}_gate[facing=south,open=true]')
    for z in range(1, 13):
        for x in range(1, 16):
            if x == 8 or z in (1, 12) or x > 11 and z > 7:
                p.set(x, 0, z, 'dirt_path' if x == 8 and z < 12 else 'coarse_dirt')
            elif x in (4, 12):
                p.set(x, 0, z, 'water[level=0]')
            else:
                p.set(x, 0, z, 'farmland[moisture=7]')
                crop, age = (a, age_a) if x < 8 else (b, age_b)
                if (x * 7 + z * 11) % 9:
                    p.set(x, 1, z, f'{crop}[age={age if (x + z) % 4 else max(1, age - 3)}]')
    p.fill(12, 0, 9, 15, 0, 12, c['porch'])
    p.fill(15, 1, 9, 15, 3, 12, c['wall'])
    p.fill(12, 1, 12, 15, 3, 12, c['wall'])
    p.fill(12, 1, 12, 15, 1, 12, c['wains'])
    p.fill(15, 1, 9, 15, 1, 12, c['wains'])
    p.fill(13, 2, 12, 14, 2, 12, p.pal['pane'])
    p.fill(12, 1, 9, 12, 3, 9, c['post'])
    p.fill(11, 4, 8, 16, 4, 13, c['cap'] + '[type=bottom]')
    p.fill(11, 4, 8, 16, 4, 8, c['cap'] + '[type=double]')
    p.attic = 3
    p.set(14, 1, 11, 'barrel[facing=up]')
    p.set(13, 1, 11, 'composter[level=6]')
    p.set(14, 1, 9, 'water_cauldron[level=2]')
    p.set(14, 2, 11, 'flower_pot')
    p.set(13, 1, 10, 'air')
    p.set(6, 0, 6, 'coarse_dirt')  # scarecrow
    p.fill(6, 1, 6, 6, 2, 6, fence)
    p.set(6, 3, 6, 'carved_pumpkin[facing=north]')
    for x in (5, 7):
        p.set(x, 2, 6, f"{c['sill']}[facing=north,half=top,open=false]")
    done(p, name, category='industrial', **{'weight': 9, **where(name)})


def greenhouse(name):
    white = 'smooth_quartz'
    p = B(13, 9, 17)
    p.fill(1, 0, 1, 11, 0, 15, 'stone_bricks')
    for z in range(1, 16):
        rib = z in (1, 5, 8, 11, 15)
        for x in (1, 11):
            p.set(x, 1, z, 'stone_bricks')
            p.fill(x, 2, z, x, 3, z, white if rib else 'glass')
        for x in range(2, 11):
            i = min(x, 12 - x)
            y = min(7, 2 + i)
            if z in (1, 15):
                p.set(x, 1, z, 'stone_bricks')
                p.fill(x, 2, z, x, y - 1, z, white if x in (4, 8) else 'glass')
            p.set(x, y, z, (white if i == 6 or i == 5 and False else f"{white}_stairs[facing={'east' if x < 6 else 'west'},half=bottom]") if rib else 'glass')
    for z in (1, 15):
        p.fill(5, 3, z, 7, 3, z, white)
    p.door(6, 1, 1, 'south', 'birch_door')
    p.door(6, 1, 15, 'north', 'birch_door')
    for z in range(3, 14):
        for x in (2, 3, 9, 10, 5, 6, 7):
            if x in (5, 6, 7) and not 5 <= z <= 11:
                continue
            wet = x in (3, 9) and z in (5, 11) or x == 6 and z in (6, 10)
            p.set(x, 0, z, 'water[level=0]' if wet else 'farmland[moisture=7]')
            if not wet and (x * 5 + z * 3) % 8:
                crop = 'potatoes' if x < 4 else 'carrots' if x > 8 else 'beetroots'
                p.set(x, 1, z, f"{crop}[age={3 if crop == 'beetroots' else 7 if z % 3 else 4}]")
    p.set(2, 1, 14, 'barrel[facing=up]')
    p.set(3, 1, 14, 'composter[level=5]')
    for x in (9, 10):
        p.set(x, 1, 14, RF + 'birch_table')
    p.set(9, 2, 14, 'potted_fern')
    p.set(10, 2, 14, 'flower_pot')
    p.set(10, 1, 2, 'potted_oak_sapling')
    p.set(9, 1, 2, RF + 'lime_cooler[facing=north,open=true]')
    p.set(2, 1, 2, RF + 'birch_crate[open=true]')
    p.set(5, 1, 13, 'light_gray_carpet')  # a bed on the warm floor
    p.set(5, 1, 14, 'light_gray_carpet')
    p.set(4, 1, 14, 'candle[candles=2,lit=false]')
    done(p, name, category='industrial', tiers=['village'], weight=4, max=1, styles=[f'hamlet_{c}' for c in CLIMATES], zones=['mid', 'edge'])


def shop(name, c):
    """Roadside shop with a fuel pump; the owner lived in the back."""
    p = B(18, 13, 18, **c)
    canopy = TF + c['color'] + '_concrete'
    p.plan(1, 4, [
        ' ________________ ',
        ' ________________ ',
        ' ________________ ',
        ' ________________ ',
        ' +VVV#D#VVV+HHHH+ ',
        ' #x.......P%kKnf# ',
        ' H.........%....H ',
        ' #gg.gg.gg.%F.tc# ',
        ' H.........d..tcH ',
        ' #gg.gg.gg.%%d%%# ',
        ' H.........%s..hH ',
        ' #...UiU.y.%s.eT# ',
        ' H....c...3%..L.H ',
        ' #%%%%%d%%%%%d%%# ',
        ' H6R.X...%.q%.bBH ',
        ' #Jx.....d.v%G.C# ',
        ' +HHH#D##H##HHH#+ '], extra={'U': f"{RF}{c['wood']}_kitchen_cabinetry[facing=south,shape=default]"})
    p.tiles(12, 5, 15, 8, TILE)
    p.tiles(2, 5, 10, 12, IA + 'ceramic_tiles')
    p.windows = [w for w in p.windows if w[4] != 'north' or w[0] > 11]
    p.dress(boxes=True)
    if c['kind'] == 'flat':
        p.cover('flat', 1, 4, 16, 16, 5)
        p.ac(4, 6, 8)
        p.solar(8, 7, 13, 8, 6)
        p.solar(8, 10, 13, 11, 6)
    else:
        p.cover(c['kind'], 1, 4, 16, 16, 5, front=0)
        p.chimney(17, 6, 0, 9, c['base'])
    p.fill(1, 4, 0, 16, 4, 3, 'smooth_quartz_slab[type=top]')
    for x in range(1, 17):
        p.set(x, 4, 0, canopy)
        p.set(x, 5, 0, f'{canopy}_slab[type=bottom]' if x not in range(4, 9) else canopy)
    p.fill(4, 6, 0, 8, 6, 0, 'smooth_quartz_slab[type=bottom]')
    for x in (1, 16):
        p.fill(x, 1, 0, x, 3, 0, 'smooth_quartz')
    for x in (4, 8, 12):
        p.set(x, 3, 1, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')
    p.fill(12, 1, 1, 13, 2, 1, canopy)  # fuel pump
    p.set(12, 2, 1, 'smooth_quartz')
    p.set(14, 1, 1, 'iron_bars')
    p.set(11, 1, 1, TF + 'yellow_caution_block[facing=north]')
    p.set(3, 1, 3, f"{RF}{c['wood']}_chair[facing=south,tucked=false]")
    p.set(9, 1, 3, f'{CNF}stepped_stall[facing=north]')
    p.set(10, 1, 3, RF + 'recycle_bin[facing=south,open=false]')
    done(p, name, category='retail', **{'weight': 6, 'max': 1, 'role': 'gas_station', **where(name)})


def shelter(name, c):
    """Well, notices and benches: the village meeting place."""
    p = B(11, 10, 11, **c)
    log = c['post']
    p.fill(1, 0, 1, 9, 0, 9, c['base'])
    p.ring(2, 0, 2, 8, 0, 8, c['porch'])
    for x in (1, 9):
        for z in (1, 9):
            p.set(x, 1, z, c['base'])
            p.fill(x, 2, z, x, 3, z, log)
    p.fill(1, 4, 1, 9, 4, 1, log + '[axis=x]')
    p.fill(1, 4, 9, 9, 4, 9, log + '[axis=x]')
    p.fill(1, 4, 2, 1, 4, 8, log + '[axis=z]')
    p.fill(9, 4, 2, 9, 4, 8, log + '[axis=z]')
    brace = c['verge']
    for x, z, f in ((2, 1, 'west'), (8, 1, 'east'), (2, 9, 'west'), (8, 9, 'east'), (1, 2, 'north'), (1, 8, 'south'), (9, 2, 'north'), (9, 8, 'south')):
        p.set(x, 3, z, f'{brace}[facing={f},half=top]')
    p.hip(0, 0, 10, 10, 4, c['roof'], c['cap'])
    p.attic = 4
    for x in (1, 9):  # the beams stay below the first roof ring
        for z in range(1, 10):
            p.put(x, 4, z, log + '[axis=z]')
    p.ring(4, 1, 4, 6, 1, 6, 'cobblestone_wall')
    p.ring(4, 0, 4, 6, 0, 6, c['base'])
    for x in (4, 6):
        for z in (4, 6):
            p.set(x, 1, z, c['base'])
    p.set(5, 0, 5, 'water[level=0]')
    p.fill(2, 4, 5, 8, 4, 5, log + '[axis=x]')
    p.fill(5, 2, 5, 5, 3, 5, 'chain[axis=y]')
    p.set(5, 1, 5, 'cauldron')
    p.fill(2, 1, 9, 8, 1, 9, c['wains'])
    p.fill(2, 2, 9, 8, 3, 9, c['wall'])
    p.set(2, 3, 9, f'{brace}[facing=west,half=top]')
    p.set(8, 3, 9, f'{brace}[facing=east,half=top]')
    for x in (3, 4, 6):
        p.set(x, 2, 8, 'create:clipboard[face=wall,facing=north,written=true]')
    p.set(5, 1, 8, 'lectern[facing=north,has_book=false,powered=false]')
    for z in (4, 5, 6):
        p.set(1, 1, z, f"{CNF}train_bench[color={c['color']},facing=east]")
        p.set(9, 1, z, f"{CNF}train_bench[color={c['color']},facing=west]")
    p.set(8, 1, 8, 'barrel[facing=up]')
    p.set(7, 1, 8, f"{RF}{c['color']}_cooler[facing=south,open=true]")
    p.set(2, 1, 8, 'gray_carpet')
    p.set(3, 1, 8, 'gray_carpet')
    p.set(1, 1, 3, 'potted_fern')
    p.set(9, 1, 3, 'potted_dead_bush')
    p.set(2, 1, 6, 'campfire[facing=north,lit=false]')
    done(p, name, category='civic', **{'weight': 5, 'max': 1, **where(name)})


def make():
    for climate, c in CLIMATES.items():
        cottage(f'village_cottage_{climate}', c)
        farmhouse(f'village_farmhouse_{climate}', c)
        (barn if climate in ('plains', 'cold') else machine_shed)(f'village_barn_{climate}', c)
        field(f'village_field_{climate}', c)
        shop(f'village_shop_{climate}', c)
        shelter(f'village_shelter_{climate}', c)
    greenhouse('village_greenhouse')


if __name__ == '__main__':
    make()
