"""Towns outside the frontier: homes, shops, public services and roadside places, one set of materials per style."""
import rural_village as village
from rural_lib import B, CNF, IA, RF, TF, SIDES, done, shade

TILE = IA + 'ceramic_floortiles'
WHITE = 'smooth_quartz'

HEARTLAND = dict(wall='bricks', wains='stone_bricks', band=TF + 'concrete', post=WHITE, inner=TF + 'white_concrete', floor='oak_planks', base='stone_bricks', roofing=TF + 'gray_concrete',
                 cap='smooth_stone_slab', verge='smooth_quartz_stairs', roof='deepslate_tile_stairs', sill='spruce_trapdoor', shutter=None, porch='smooth_stone', fence='spruce_fence', door='spruce_door', idoor='birch_door',
                 wood='oak', unit='white', chest='oak', color='blue', bed='blue', carpet='blue_carpet', counter='birch_planks', kind='flat', steps='oak_stairs', style='town_heartland', awn='blue')
TIMBER = dict(wall='stripped_spruce_wood', wains='cobblestone', band='spruce_planks', post='spruce_log', gable='spruce_planks', inner='birch_planks', floor='spruce_planks', base='cobblestone',
              cap='deepslate_tile_slab', verge='dark_oak_stairs', roof='deepslate_tile_stairs', sill='dark_oak_trapdoor', shutter='dark_oak_trapdoor', porch='spruce_planks', fence='spruce_fence', door='dark_oak_door', idoor='spruce_door',
              wood='spruce', unit='spruce', chest='dark_oak', color='green', bed='green', carpet='green_carpet', counter='dark_oak_planks', kind='gable', steps='spruce_stairs', style='town_timber', awn='green')
SAVANNA = dict(wall='packed_mud', wains='mud_bricks', band='white_terracotta', post='stripped_acacia_log', gable=IA + 'slightly_rusted_iron_sheetmetal', inner='white_terracotta', floor='smooth_sandstone', base='mud_bricks',
               cap=IA + 'rusted_metal_plate_block_slab', verge='acacia_stairs', roof=IA + 'rusted_metal_plate_block_stairs', sill='acacia_trapdoor', shutter='acacia_trapdoor', porch='terracotta', fence='acacia_fence', door='acacia_door',
               idoor='acacia_door', wood='acacia', unit='white', chest='acacia', color='orange', bed='orange', carpet='orange_carpet', counter='acacia_planks', kind='low', steps='acacia_stairs', style='town_savanna', awn='orange')
BAYOU = dict(wall='jungle_planks', wains='dark_oak_planks', band='birch_planks', post='stripped_dark_oak_log', gable='birch_planks', inner='birch_planks', floor='jungle_planks', base='dark_oak_planks',
             cap=IA + 'slightly_rusted_metal_plate_block_slab', verge='birch_stairs', roof=IA + 'slightly_rusted_metal_plate_block_stairs', sill='birch_trapdoor', shutter='mangrove_trapdoor', porch='spruce_planks', fence='birch_fence', door='mangrove_door',
             idoor='birch_door', wood='jungle', unit='white', chest='jungle', color='cyan', bed='cyan', carpet='cyan_carpet', counter='mangrove_planks', kind='low', steps='jungle_stairs', style='town_bayou', awn='cyan')
FRONTIER = dict(HEARTLAND, wall='spruce_planks', wains='cobblestone', band='birch_planks', post='stripped_dark_oak_log', inner='birch_planks', floor='oak_planks', base='cobblestone', porch='spruce_planks', gable='spruce_planks',
                cap='spruce_slab', verge='birch_stairs', roof='spruce_stairs', door='dark_oak_door', color='red', bed='red', carpet='red_carpet', kind='low', style='town_frontier', awn='red', wood='spruce', unit='oak')
STYLES = {'heartland': HEARTLAND, 'timber': TIMBER, 'savanna': SAVANNA, 'bayou': BAYOU, 'frontier': FRONTIER}


def info(c, category, **more):
    return {**dict(category=category, tiers=['town'], styles=[c['style']], zones=['core', 'mid'], weight=8), **more}


def cross(p, x, y, z, color):
    p.fill(x - 1, y, z, x + 1, y + 2, z, 'white_concrete')
    p.fill(x, y, z, x, y + 2, z, color)
    p.fill(x - 1, y + 1, z, x + 1, y + 1, z, color)


def star(p, x, y, z, color):
    p.fill(x - 1, y + 1, z, x + 1, y + 2, z, 'blue_concrete')  # a shield
    p.set(x, y, z, 'blue_concrete')
    p.set(x, y + 1, z, color)


def book(p, x, y, z, color):
    p.fill(x - 1, y, z, x + 1, y + 2, z, color)
    p.set(x - 1, y + 1, z, 'white_concrete')
    p.set(x + 1, y + 1, z, 'white_concrete')


def civic_front(p, c, posts, door, board, icon, color):
    """Pilasters, a deep lintel and a raised name board on the street line."""
    w = p.w
    for x in posts:
        p.fill(x, 1, 0, x, 4, 0, c['post'])
        p.set(x, 1, 0, c['wains'])
    for x in range(w):
        p.set(x, 5, 0, f"{c['cap']}[type=bottom]")
        p.put(x, 4, 0, f"{c['verge']}[facing=south,half=top]")
    x0, x1 = board
    p.fill(x0, 5, 0, x1, 7, 0, c['band'])
    p.fill(x0, 8, 0, x1, 8, 0, f"{c['cap']}[type=bottom]")
    for x in (x0, x1):
        p.fill(x, 5, 0, x, 7, 0, c['post'])
    p.fill(x0 + 1, 5, 1, x1 - 1, 6, 1, c['band'])
    icon(p, (x0 + x1) // 2, 5, 0, color)
    for x in door:
        p.put(x, 3, 0, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')


def finish_civic(p, c, name, door, back, **more):
    p.sides(0, p.w - 1, 1, p.d - 1, pane='iron_bars' if more.get('role') == 'police' else None)
    if c['kind'] == 'flat':
        p.cover('flat', 0, 1, p.w - 1, p.d - 1, 5)
        p.ac(3, 6, 5)
        p.ac(p.w - 5, 6, p.d - 6)
        p.solar(6, 7, p.w - 7, 9, 6)
    else:
        p.cover(c['kind'], 0, 1, p.w - 1, p.d - 1, 5, front=0, back=0, side=0)
    p.dress(skip=('north',))
    if c is BAYOU:
        p.lift(1, c['post'], [(x, 0, 'south') for x in range(p.w) if p.get(x, 1, 0) is None or x in door] + [(back, p.d + 1, 'north')], c['steps'], front=1, back=1)
    done(p, name, **more)


def pharmacy(name, c):
    p = B(14, 15, 16, **c)
    p.plan(1, 4, [
        '______________',
        '+VVVV#DD#VVVV+',
        '#y..........m#',
        '#...........m#',
        '#.gg.gg.gg..!#',
        '#.gg.gg.gg...#',
        '#............#',
        '#UUUiUUUiU..y#',
        '#...c...c....#',
        '#gggggg.ggg..#',
        '#%%%%%%d%%%%%#',
        '#J..wc...%v.q#',
        '#J.......d...#',
        '#J.X.xR.C%%%%#',
        '#kKnF..tc.L.x#',
        '+#WW##D##WW##+'], extra={'U': c['counter']})
    p.tiles(1, 2, 12, 6, IA + 'ceramic_tiles')
    p.rug(6, 2, 7, 3)
    p.set(9, 1, 13, 'light_gray_carpet')
    p.lamp(4, 5, 6)
    p.lamp(9, 5, 6)
    civic_front(p, c, (0, 5, 8, 13), (6, 7), (4, 9), cross, 'lime_concrete')
    p.set(1, 1, 0, RF + c['wood'] + '_crate[open=true]')
    finish_civic(p, c, name, (6, 7), 6, **info(c, 'medical', role='pharmacy', max=1))


def clinic(name, c):
    p = B(18, 16, 17, **{**c, 'bed': 'white'})
    p.plan(1, 4, [
        '_' * 18,
        '+HHHH##DD##HHHHH#+',
        '#mmm.p....%v..wc.#',
        '#.........d......#',
        '#m........%.bB..g#',
        '#UUiUU....%%%%%%%#',
        '#..c......%v..wc.#',
        '#JS.J.C...d......#',
        '#%%%%%%...%gBb...#',
        '#Bb.vq%...%%%%%%%#',
        '#.....d...%k.kn.J#',
        '#Bb...%...d......#',
        '#...J.%...%.Bb.l.#',
        '#Bb..L%...%..J...#',
        '#%%%%%%...%%%%%%%#',
        '#X.xR.d.M.d.v.qZ.#',
        '+#WWW##D##WW##WW#+'], extra={'U': c['counter']})
    p.tiles(11, 9, 16, 13, TILE)
    p.tiles(7, 8, 9, 15, 'light_blue_terracotta' if c is HEARTLAND else 'white_terracotta')
    p.set(8, 1, 14, 'light_gray_carpet')
    p.set(9, 1, 14, 'candle[candles=2,lit=false]')
    for x in (12, 14):
        p.set(x, 1, 13, 'iron_bars')
    p.lamp(13, 5, 12, 1)
    p.lamp(5, 5, 4)
    p.lamp(8, 5, 11)
    p.set(8, 1, 13, CNF + 'train_bench[color=white,facing=north]')
    civic_front(p, c, (0, 5, 10, 17), (7, 8), (5, 10), cross, 'light_blue_concrete')
    p.set(12, 1, 0, CNF + 'train_bench[color=blue,facing=north]')
    p.set(13, 1, 0, CNF + 'train_bench[color=blue,facing=north]')
    finish_civic(p, c, name, (7, 8), 7, **info(c, 'medical', role='clinic', max=1))


def police(name, c):
    p = B(18, 16, 17, **{**c, 'color': 'blue'})
    bars = lambda x, y, z, f: p.fill(x, y, z, x, y + 2, z, 'iron_bars')
    p.plan(1, 4, [
        '_' * 18,
        '+HHHH##DD##HHHHH#+',
        '#mm......p%wc...h#',
        '#.........d.....h#',
        '#m......!.%wc..J.#',
        '#UUUiUU...%%%%%%%#',
        '#...c.....%cw.cw.#',
        '#J.h......o......#',
        '#%%%%%%...o......#',
        '#Bb.vqI...%cw.cw.#',
        '#.........%....R.#',
        '#%%%%%%...%%%%d%%#',
        '#Bb.vqI...%J....J#',
        '#.........%JS.X.C#',
        '#%%%%%%...%%%%%%%#',
        '#G.Gm.d...d.v.qZ.#',
        '+#WWW##D##WW##WW#+'], extra={'U': c['counter'], 'I': bars, '!': lambda x, y, z, f: None})
    for z in (10, 13):
        p.door(6, 1, z, 'east', 'iron_door', open_=True)
        p.set(6, 3, z, 'iron_bars')
    for z in (9, 10, 12, 13):
        p.set(6, 4, z, c['inner'])
    if c is BAYOU:  # stands on stilts, so its weapon room cannot be below
        p.stocks[16, 2, 14] = 'weapon_room'
    p.tiles(1, 9, 9, 13, TF + 'concrete')
    p.set(8, 1, 12, RF + c['wood'] + '_chair[facing=west,tucked=false]')
    p.lamp(4, 5, 4)
    p.lamp(13, 5, 8)
    p.lamp(8, 5, 12)
    civic_front(p, c, (0, 5, 10, 17), (7, 8), (5, 10), star, 'yellow_concrete')
    for x in (12, 13, 14):  # sandbags and a barrier from the last days
        p.set(x, 1, 0, TF + 'yellow_caution_block[facing=north]' if x == 13 else 'packed_mud')
    p.set(3, 1, 0, RF + 'post_box[facing=south]')
    finish_civic(p, c, name, (7, 8), 7, **info(c, 'police', role='police', max=1))


def school(name, c):
    """Two classrooms, library, canteen, office, toilets and a yard."""
    p = B(24, 17, 23, **c)
    p.plan(1, 4, [
        '_' * 24,
        '+#HHHHHH###DD###HHHHHH#+',
        '#h.......%....%.......h#',
        '#cw.cw..w%....%w..wc.wc#',
        '#.......c%....%c.......#',
        '#cw.cw...%....%...wc.wc#',
        '#........d....d........#',
        '#cw.cw...%....%...wc.wc#',
        '#h..Y...p%....%p...Y..h#',
        '#%%%%%%%%%....%%%%%%%%%#',
        '#h.hh.h..%....%kKnfF...#',
        '#.....tc.d....o.......S#',
        '#h.h..tc.%....%.ctc.ctc#',
        '#h.h....3%....%.ctc.ctc#',
        '#%%%%%%%%%....%%%%%%%%%#',
        '#wc..h.R.%....%v.v.q.q.#',
        '#........d....d........#',
        '#s.e...C.%MM..%.....x.J#',
        '+#WWW#WWW##DD###WWW#WW#+'])
    for x, inside in ((9, 8), (14, 15)):  # blackboards
        for z in (4, 5):
            p.fill(x, 2, z, x, 3, z, 'green_terracotta')
    for z, f in ((3, 'east'), (8, 'east'), (12, 'east')):
        p.set(10, 2, z, 'create:clipboard[face=wall,facing=east,written=true]')
        p.set(13, 2, z + 1, 'create:clipboard[face=wall,facing=west,written=true]')
    for z in (2, 3, 4, 7, 8):  # lockers
        p.fill(10, 1, z, 10, 2, z, f"{RF}{c['chest']}_storage_cabinet[facing=west,hinge=left,open={str(z == 4).lower()}]") if z not in (3, 8) else None
        p.fill(13, 1, z, 13, 2, z, f"{RF}{c['chest']}_storage_cabinet[facing=east,hinge=left,open={str(z == 7).lower()}]") if z not in (4,) else None
    p.set(12, 1, 17, 'candle[candles=3,lit=false]')
    p.tiles(15, 10, 22, 17, TILE)
    p.rug(2, 7, 5, 8, color='yellow')
    for x in (4, 18):
        p.lamp(x, 5, 6)
    p.lamp(11, 5, 5)
    p.lamp(12, 5, 13)
    civic_front(p, c, (0, 5, 9, 14, 18, 23), (11, 12), (8, 15), book, 'red_concrete')
    p.sides(0, 23, 1, 18)
    if c['kind'] == 'flat':
        p.cover('flat', 0, 1, 23, 18, 5)
        p.fill(10, 6, 3, 13, 6, 16, TF + 'white_concrete')  # skylight over the corridor
        p.fill(11, 6, 4, 12, 6, 15, 'glass')
        p.fill(11, 5, 4, 12, 5, 15, 'glass')
        for z in range(4, 16, 4):
            p.fill(11, 5, z, 12, 6, z, TF + 'white_concrete')
        p.lamp(11, 5, 4)
        p.ac(4, 6, 11)
        p.solar(16, 5, 21, 7, 6)
    else:
        p.cover('low', 0, 1, 23, 18, 5, front=0, back=0, side=0)
    p.dress(skip=('north',))
    for x in range(24):  # yard
        for z in (19, 20, 21, 22):
            if x in (0, 23) or z == 22:
                p.set(x, 1, z, c['fence'])
            p.set(x, 0, z, TF + 'concrete' if x > 11 else c['floor'] if c is BAYOU else 'coarse_dirt' if (x + z) % 5 == 0 else 'grass_block')
    p.set(3, 1, 20, RF + 'red_trampoline[shape=east]')
    p.set(4, 1, 20, RF + 'red_trampoline[shape=west]')
    for x in (7, 11):  # swings
        p.fill(x, 1, 21, x, 3, 21, c['fence'])
    p.fill(7, 4, 21, 11, 4, 21, c['post'] + ('' if c is HEARTLAND else '[axis=x]'))
    for x in (8, 10):
        p.fill(x, 2, 21, x, 3, 21, 'chain[axis=y]')
        p.set(x, 1, 21, 'spruce_slab[type=top]')
    for i, x in enumerate(range(14, 21)):  # hopscotch
        p.set(x, 0, 20, 'white_concrete' if i % 2 else 'yellow_concrete')
    p.fill(22, 1, 19, 22, 5, 19, 'iron_bars')
    p.set(21, 5, 19, 'red_wool')
    p.set(20, 5, 19, 'white_wool')
    p.set(16, 1, 21, RF + c['wood'] + '_table')
    p.set(17, 1, 21, RF + c['wood'] + '_table')
    if c is BAYOU:
        p.lift(1, c['post'], [(x, 0, 'south') for x in range(24) if x not in (0, 5, 9, 14, 18, 23)], c['steps'], front=1)
    if c is not BAYOU:
        p.notice(10, 2, 10, 'east', 'SHELTER', 'down the stairs', 'Room for 60.', '112 came')
    done(p, name, **info(c, 'civic', role='school', max=1, zones=['core', 'mid', 'edge']))


def main_shop(name, c, sort=0):
    """Shop with a real flat above it and a bay window over the street."""
    p = B(12, 16, 17, **c)
    p.plan(1, 4, [
        '____________',
        '+VVV#D#VVV#+',
        '#yy.....yy.#',
        '#..........#',
        '#.gg..gg..g#',
        '#.gg..gg..g#',
        '#.........g#',
        '#.UUiU...R!#',
        '#....c.....#',
        '#%%d%%%%%%%#',
        '#X.....J%qv#',
        '#x......d..#',
        '#%%d%%%%%%%#',
        '#..........#',
        '#./////..LS#',
        '#p........P#',
        '+#W###D##W#+'], extra={'U': c['counter']})
    rows = [
        '    +WW+    ',
        '+WW#....#WW+',
        '#s.......hh#',
        '#s.e..a....#',
        '#T......ctc#',
        '#%%%%%d%%%%#',
        '#KnfF%.%Bb.#',
        '#....o.d..G#',
        '#ctc.%.%.YY#',
        '#%%%%%.%%%%#',
        '#v.q.d.%Bb.#',
        '#zz..%.%Bb.#',
        '#%%%%%.d..l#',
        '#.......%%%#',
        '#./////....#',
        '#p.X.x..C..#',
        '+#WW##WW#W#+']
    p.slab(5, rows, c['band'], '#+W')
    p.ground = 0
    p.fill(4, 5, 0, 7, 5, 0, c['band'])
    p.plan(6, 3, rows)
    p.fill(5, 8, 1, 6, 8, 1, c['band'])
    p.flight(6, 1, 14, 'west', 5)
    p.tiles(1, 6, 4, 8, TILE, 5)
    p.tiles(1, 10, 4, 11, TILE, 5)
    p.rug(2, 2, 4, 3, 6)
    p.lamp(5, 5, 4)
    p.lamp(5, 5, 8)
    color = c['awn']
    for x in range(12):  # striped awning
        if x in (0, 4, 7, 11) and x in (0, 11):
            p.fill(x, 1, 0, x, 4, 0, c['post'])
            p.set(x, 1, 0, c['wains'])
        else:
            p.set(x, 4, 0, f"{TF}{color if x % 2 else 'white'}_concrete_slab[type=top]") if x not in range(4, 8) else p.set(x, 4, 0, f"{c['verge']}[facing=south,half=top]")
    p.set(2, 1, 0, RF + c['wood'] + '_crate[open=true]')
    p.set(8, 1, 0, 'potted_fern')
    p.set(9, 1, 0, RF + c['wood'] + '_chair[facing=south,tucked=false]')
    p.sides(0, 11, 1, 16)
    p.sides(0, 11, 1, 16, 6, high=1)
    p.dress(boxes=True)
    if c['kind'] == 'flat':
        p.cover('flat', 0, 1, 11, 16, 9)
        for x in range(12):
            p.set(x, 10, 0, f"{c['cap']}[type=bottom]")
            p.set(x, 9, 0, f"{c['verge']}[facing=south,half=top]")
        p.ac(3, 10, 6)
        p.solar(6, 5, 9, 7, 10)
        p.fill(8, 10, 12, 8, 11, 12, 'bricks')
        p.set(8, 12, 12, 'flower_pot')
    else:
        for x in range(4, 8):
            p.set(x, 9, 0, f"{c['cap']}[type=bottom]")
        if c['kind'] == 'low':
            p.cover('low', 0, 1, 11, 16, 9, axis='z', front=0, back=0, side=0)
        else:
            p.cover(c['kind'], 0, 1, 11, 16, 9, axis='z', front=0, back=0, side=0)
            p.set(5, 11, 1, 'glass_pane')
            p.set(6, 11, 1, 'glass_pane')
    if c is BAYOU:
        p.lift(1, c['post'], [(5, 0, 'south'), (6, 18, 'north')], c['steps'], front=1, back=1)
    brick = [{'minecraft:bricks': b, 'tfmg:blue_concrete_slab': f'tfmg:{a}_concrete_slab'} for b, a in (
        ('minecraft:bricks', 'blue'), ('i_architecture:sandy_bricks', 'red'), ('i_architecture:muddy_bricks', 'green'), ('minecraft:mud_bricks', 'orange'), ('i_architecture:ash_bricks', 'cyan'))]
    done(p, name, **info(c, 'retail', weight=16, **({'variants': brick} if c is HEARTLAND else {})))


def ranch(name, c, siding):
    """Single storey family house with a garage: hall, living room, kitchen, bath and laundry, two bedrooms."""
    p = B(22, 15, 18, **{**c, **siding})
    p.plan(1, 4, [
        '',
        '',
        ' +OOOO+               ',
        ' #....#______________ ',
        ' #....#D##HHHH##HHH#+ ',
        ' #J...%..%.eT..%kKnf# ',
        ' #....%..o.....%...F# ',
        ' #x...%..%s.sa.o....# ',
        ' #X...d..%.....%ctc.# ',
        ' #X...%..%hh..h%ctc.# ',
        ' #%%%%%..%%%%%%%%%%%# ',
        ' #q.v.d.............# ',
        ' #zz..%%%d%%%%%d%%%%# ',
        ' #..Z.%Bb..G%Bb..YYG# ',
        ' #4...%Bb..L%Bb....w# ',
        ' #x.R.%p.l..%l..C.c.# ',
        ' +#WW##WWW##WWW##WW#+ '])
    p.fill(2, 1, 2, 5, 3, 2, 'air')
    p.fill(2, 4, 2, 5, 4, 2, IA + 'iron_sheetmetal')
    for x in range(2, 6):
        for z in range(0, 3):
            p.set(x, 0, z, TF + 'concrete')
    p.tiles(2, 3, 5, 9, TF + 'concrete')
    for x in (7, 8):
        for z in range(0, 3):
            p.set(x, 0, z, 'smooth_stone')
    p.tiles(16, 5, 19, 9, TILE)
    p.tiles(2, 11, 5, 15, TILE)
    p.rug(10, 6, 12, 7)
    p.rug(13, 14, 16, 14, color='yellow')
    # half packed car boot things in the garage
    p.set(3, 1, 4, CNF + 'cardboard_crate[facing=north]')
    p.set(4, 1, 5, RF + 'red_cooler[facing=south,open=true]')
    p.set(4, 1, 7, CNF + 'pouf[color=brown,facing=north]')
    p.set(7, 1, 3, RF + 'door_mat[facing=south]')
    p.set(11, 1, 3, 'potted_fern')
    p.set(13, 1, 3, f"{RF}{c['wood']}_chair[facing=south,tucked=false]")
    p.set(14, 1, 3, f"{RF}{c['wood']}_chair[facing=south,tucked=false]")
    p.set(19, 1, 3, c['fence'])
    p.sides(1, 20, 4, 16, post=False)
    p.dress(boxes=True)
    p.porch(7, 20, 3, h=4, posts=(9, 15, 20), rail=False, post=c['post'])
    for x in (10, 11, 12, 16, 17, 18):
        p.put(x, 1, 3, c['fence'])
    kind = 'low' if c['kind'] == 'low' else 'gable'
    p.cover(kind, 1, 4, 20, 16, 5)
    if kind == 'gable':
        p.cross_gable(4, 4, 1, 2, 4)
        p.chimney(21, 10, 0, 11, 'bricks')
    else:
        p.shed(0, 1, 7, 3, 5, slab=c['cap'])
    p.set(9, 1, 1, f"{RF}{c['wood']}_mail_box[facing=south]")
    colors = [{'minecraft:' + siding['wall'] if ':' not in siding['wall'] else siding['wall']: w} for w in siding['paint']] if 'paint' in siding else None
    done(p, name, **info(c, 'residential', weight=16, zones=['mid', 'edge'], **({'variants': colors} if colors else {})))


def aframe(name, c):
    """Steep cabin: living room and kitchen, bedroom, bath, sleeping loft for the children."""
    p = B(13, 15, 16, **{**c, 'wall': 'spruce_planks', 'band': None})
    p.gable(0, 1, 12, 15, 1, 'z', walls=(2, 14), steep=True, fill='spruce_planks')
    p.plan(1, 4, [
        ' ___________ ',
        ' ___________ ',
        ' +#HHHDHHH#+ ',
        ' #s.eT..kKn# ',
        ' #s......fF# ',
        ' #a..r....P# ',
        ' #.....ctc.# ',
        ' #h....ctc.# ',
        ' #%%%%%.%%%# ',
        ' #BbG.%.%v.# ',
        ' #Bb..d.d.q# ',
        ' #L..C%.%zz# ',
        ' #%%%%%.%%%# ',
        ' #xX.R.....# ',
        ' +#WW##D#W#+ '])
    p.fill(3, 5, 6, 9, 5, 13, 'spruce_planks')
    for x in (1, 11):
        p.fill(x, 4, 2, x, 4, 14, None)
    p.gable(0, 1, 12, 15, 1, 'z', steep=True)
    for z in range(2, 15):  # the plan's side walls stop below the slope
        for x in (1, 11):
            for y in (1,):
                p.set(x, y, z, c['wains'])
    # loft
    p.ladder(8, 1, 13, 5, 'north')
    p.levels.add(6)
    for x in range(3, 10):
        p.set(x, 6, 6, c['fence']) if p.get(x, 6, 6) is None else None
    p.bed(5, 6, 9, 'west', 'yellow')
    p.bed(5, 6, 11, 'west', 'light_blue')
    p.set(8, 6, 8, RF + c['wood'] + '_drawer[facing=east,left=false,open=true,right=false]')
    p.set(8, 7, 8, RF + 'yellow_lamp[powered=false]')
    p.set(8, 6, 10, CNF + 'pouf[color=red,facing=west]')
    p.set(7, 6, 12, 'red_carpet')
    p.set(6, 6, 8, 'lime_carpet')
    p.set(4, 6, 8, 'bookshelf')
    p.set(4, 6, 13, CNF + 'cardboard_crate[facing=north]')
    # glass gable towards the street
    for y, xs in ((5, range(3, 10)), (6, range(4, 9)), (7, range(4, 9)), (8, range(5, 8)), (9, range(5, 8))):
        for x in xs:
            p.set(x, y, 2, 'glass_pane' if y != 5 and x != 6 else 'stripped_spruce_log')
    p.set(5, 7, 14, 'glass_pane')
    p.set(7, 7, 14, 'glass_pane')
    p.chimney(9, 4, 5, 13, 'cobblestone')
    p.porch(2, 10, 0, h=1, posts=(), gaps=(5, 6, 7))
    p.set(3, 1, 1, f"{RF}{c['wood']}_chair[facing=south,tucked=false]")
    p.set(9, 1, 1, 'stripped_spruce_log[axis=x]')
    p.set(10, 1, 1, 'stripped_spruce_log[axis=x]')
    p.rug(3, 4, 5, 6)
    p.dress(skip=('east', 'west', 'north'))
    done(p, name, **info(c, 'residential', weight=14, zones=['mid', 'edge']))


def stilt_house(name, c):
    """Wooden house on posts with a veranda all around; boat and crates below."""
    p = B(17, 13, 17, **c)
    p.plan(1, 4, [
        ' _______________ ',
        ' _______________ ',
        ' _+HH##D##HHH#+_ ',
        ' _#s.e%..%kKnf#_ ',
        ' _#s..d..o...F#_ ',
        ' _H..T%..%.tc.H_ ',
        ' _#h.a%..%.tc.#_ ',
        ' _#%%%%..%%%%%#_ ',
        ' _#Bb.%..%v..q#_ ',
        ' _H...d..d....H_ ',
        ' _#BbG%..%zz.Z#_ ',
        ' _#%%%%..%%%%%#_ ',
        ' _#Bb.%..%w.bB#_ ',
        ' _HY..d..d.c..H_ ',
        ' _#BbC%.X%R.lG#_ ',
        ' _+WW##D##WWW#+_ ',
        ' _______________ '])
    p.tiles(10, 3, 13, 6, TILE)
    p.tiles(10, 8, 13, 10, TILE)
    p.rug(3, 4, 4, 5)
    p.dress(boxes=True)
    ring = [(x, z) for x in range(1, 16) for z in (0, 16)] + [(x, z) for z in range(1, 16) for x in (1, 15)]
    for x, z in ring:
        if (x - 1) % 7 == 0 and z in (0, 16) or x in (1, 15) and z in (5, 11):
            p.fill(x, 1, z, x, 3, z, c['post'])
        elif not (z == 0 and x in (7, 8)):
            p.set(x, 1, z, c['fence'])
    p.low(0, 0, 16, 16, 5, 'x', (2, 14))
    p.cover('none', 2, 2, 14, 15, 5)
    for x, z in ring:
        if (x - 1) % 7 == 0 and z in (0, 16) or x in (1, 15) and z in (5, 11):
            y = 4
            while p.inside(x, y, z) and p.get(x, y, z) in (None, 'minecraft:air'):
                p.set(x, y, z, c['post'])
                y += 1
    p.set(3, 1, 1, RF + 'cyan_sofa[facing=south,shape=default]')
    p.set(4, 1, 1, RF + 'cyan_sofa[facing=south,shape=default]')
    p.set(12, 1, 1, f"{RF}{c['wood']}_crate[open=true]")
    p.set(13, 1, 1, 'potted_fern')
    p.lift(3, c['post'], [(7, 0, 'south'), (8, 0, 'south')], c['steps'], front=2)
    # below: a rowing boat, crates and a clothes line
    for z in range(7, 12):
        p.set(5, 1, z, 'spruce_slab[type=bottom]')
        for x, f in ((4, 'west'), (6, 'east')):
            p.set(x, 1, z, f'spruce_trapdoor[facing={OPPOSITE[f]},half=bottom,open=true]')
    p.set(5, 1, 6, 'spruce_stairs[facing=north,half=bottom]')
    p.set(5, 1, 12, 'spruce_stairs[facing=south,half=bottom]')
    for x, z in ((11, 8), (12, 8), (12, 9)):
        p.set(x, 1, z, CNF + 'wooden_crate[facing=west]')
    done(p, name, **info(c, 'residential', weight=16, zones=['core', 'mid', 'edge']))


OPPOSITE = {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}


def sawmill(name, c):
    """Open saw hall with log piles and a cut in progress, office and workers' room."""
    p = B(26, 16, 20, **{**c, 'wall': 'spruce_planks', 'inner': 'spruce_planks', 'floor': 'cobblestone', 'gable': IA + 'rusted_iron_sheetmetal'})
    hall = '#' + '.' * 15
    p.plan(1, 5, [
        '',
        '+OOOOOOO+OOOOOO+##D##HHH#+',
        *[hall + r + '#' for r in (
            '%.....wch', '%.......h', '%!.....cw', '%....R...', '%%%%d%%%%', '%kKnF.tc.', '%.....tc.', '%mm......', '%%%%d%%%%', '%.....v.q', '%Z....%%%', '%......CG',
            '%%d%%%%%%', '.........', '.........', '.........', '.........')],
        '+##WW##WW##WW##WW##WW##D#+'])
    p.fill(1, 1, 1, 7, 4, 1, 'air')
    p.fill(9, 1, 1, 14, 4, 1, 'air')
    # saw bench along the hall
    for z in range(4, 14):
        p.set(8, 1, z, 'stripped_spruce_log[axis=z]' if z < 8 else 'spruce_planks')
        p.set(9, 1, z, 'spruce_slab[type=top]')
    for z in (4, 5, 6):
        p.set(8, 2, z, 'spruce_log[axis=z]')
        p.set(9, 2, z, 'stripped_spruce_log[axis=z]')
    p.set(8, 2, 8, 'stonecutter[facing=east]')
    p.fill(7, 1, 8, 7, 3, 8, 'iron_bars')
    p.fill(8, 3, 8, 9, 3, 8, 'iron_bars')
    for z in (11, 12):
        p.set(8, 2, z, 'spruce_slab[type=bottom]')
        p.set(9, 2, z, 'spruce_slab[type=bottom]')
    # log pile and sawn boards
    for i, (x, y) in enumerate(((1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (1, 3), (2, 3))):
        p.fill(x, y, 9 + (i % 3 == 2), x, y, 15, 'spruce_log[axis=z]')
    for x in (13, 14):
        p.fill(x, 1, 4, x, 2 + x % 2, 9, 'spruce_planks')
        p.fill(x, 4 if x % 2 else 3, 4, x, 4 if x % 2 else 3, 8, 'spruce_slab[type=bottom]')
    p.fill(17, 1, 16, 20, 1, 17, 'spruce_planks')
    p.fill(17, 2, 16, 19, 2, 17, 'spruce_slab[type=bottom]')
    p.set(22, 1, 17, CNF + 'wooden_crate[facing=north]')
    for x, z in ((6, 10), (6, 11), (10, 12), (11, 13), (7, 13), (10, 7)):  # sawdust
        p.set(x, 1, z, 'yellow_carpet')
    p.set(12, 1, 15, 'spawner')
    p.set(1, 1, 3, 'smithing_table')
    p.set(1, 1, 4, 'grindstone[face=floor,facing=east]')
    p.set(1, 1, 5, 'fletching_table')
    for x in (4, 11):
        p.fill(x, 6, 2, x, 6, 18, 'stripped_spruce_log[axis=z]')
    p.tiles(17, 7, 24, 9, TILE)
    p.sides(0, 25, 1, 19)
    p.dress()
    p.slab(5, [''] * 1 + [''] + [' ' * 16 + 'oooooooo '] * 12, 'spruce_planks', 'o')
    p.cover('low', 0, 1, 25, 19, 6, back=0, side=0, ceiling=False)
    p.attic = 4
    p.fill(22, 6, 9, 22, 13, 9, 'cobblestone')
    p.set(22, 14, 9, 'cobblestone_wall')
    for x in (1, 2, 3):  # logs waiting outside
        p.set(x, 1, 0, 'spruce_log[axis=x]')
    done(p, name, **info(c, 'industrial', max=1, weight=10, zones=['mid', 'edge']))


def grocery(name, c):
    p = B(24, 13, 20, **{**c, 'color': 'red'})
    p.plan(1, 4, [
        '_' * 24,
        '+VVVVVV#DD#VVVVVVVVVVV#+',
        '#P.............y.y.y..!#',
        '#......................#',
        '#..Ui..Ui..Ui....y.y.y.#',
        '#..Uc..Uc..Uc..........#',
        '#......................#',
        '#F.gg..gg..gg..gg..gg.F#',
        '#F.gg..gg..gg..gg..gg.F#',
        '#F.gg..gg..gg..gg..gg.F#',
        '#......................#',
        '#F.gg..gg..gg..gg..gg.F#',
        '#F.gg..gg..gg..gg..gg.F#',
        '#F.gg..gg..gg..gg..gg.F#',
        '#......................#',
        '#KKnKK...FFFFFFggg.....#',
        '#%%%%%%d%%%%%%%%%%%d%%%#',
        '#X.xJ....%wc.h%q.v%..XS#',
        '#R.......d....d...%J..C#',
        '+##WW##DD###WW##W###WW#+'], extra={'U': 'gray_concrete'})
    p.checker(1, 2, 22, 15, IA + 'ceramic_tiles', 'light_gray_concrete')
    for x in (5, 11, 17):
        for z in (6, 10, 14):
            p.lamp(x, 5, z)
    p.set(6, 1, 6, 'light_gray_carpet')
    p.set(14, 1, 10, CNF + 'cardboard_crate[facing=north]')
    p.set(9, 1, 14, CNF + 'cardboard_crate[facing=east]')
    for x in (0, 7, 10, 16, 23):
        p.fill(x, 1, 0, x, 4, 0, c['post'])
    for x in range(24):
        p.set(x, 5, 0, TF + 'red_concrete' if 5 < x < 12 else TF + 'white_concrete')
        p.put(x, 4, 0, 'smooth_quartz_stairs[facing=south,half=top]')
    p.fill(6, 6, 0, 11, 7, 0, TF + 'red_concrete')
    p.fill(8, 6, 0, 9, 7, 0, 'yellow_concrete')
    p.fill(6, 8, 0, 11, 8, 0, 'smooth_quartz_slab[type=bottom]')
    for x in (2, 3, 4):  # trolleys
        p.set(x, 1, 0, 'iron_bars')
    p.set(12, 1, 0, 'potted_fern')
    p.set(13, 1, 0, RF + 'white_cooler[facing=south,open=true]')
    p.sides(0, 23, 1, 19)
    p.cover('flat', 0, 1, 23, 19, 5)
    p.ac(4, 6, 6)
    p.ac(4, 6, 10)
    p.solar(9, 5, 19, 7, 6)
    p.solar(9, 10, 19, 12, 6)
    p.dress(skip=('north',))
    done(p, name, **info(c, 'retail', role='supermarket', max=1))


def diner(name):
    """Chrome diner on the old highway."""
    red = TF + 'red_concrete'
    p = B(20, 14, 15, wall=WHITE, wains=red, band=red, post='light_gray_concrete', inner=IA + 'ceramic_tiles', floor='white_concrete', base='stone_bricks', porch='smooth_stone', cap='smooth_quartz_slab', roofing='light_gray_concrete',
          door='birch_door', idoor='birch_door', sill=None, shutter=None, color='red', wood='birch', unit='white', chest='birch', fence='birch_fence', counter=red)
    seat = lambda f: f'{CNF}train_bench[color=red,facing={f}]'
    p.plan(1, 4, [
        '_' * 20,
        '+HHHHHH#DD#HHHHHHHH+',
        '#>t<>t<....>t<>t<p.#',
        '#>t<>t<....>t<>t<..#',
        '#..................#',
        '#..................#',
        '#.jjjjjjjj.jjjj....#',
        '#.UUUUUUiUUUUUUU.P.#',
        '#.........c........#',
        '#%%%%%%%%d%%%%%%d%%#',
        '#fKknkFF....x%.....#',
        '#...........X%%d%d%#',
        '#.uu.uu......%v.%.v#',
        '#J.R.Swc..C..%q.%.q#',
        '+#WW##D##WW###W##W#+'], extra={'>': seat('east'), '<': seat('west'), 'U': WHITE, 'u': WHITE})
    p.checker(1, 2, 18, 8, 'black_concrete', 'white_concrete')
    p.tiles(1, 10, 18, 13, TILE)
    for x in (3, 6, 12, 14):
        p.set(x, 2, 7, RF + 'plate' if x % 2 == 0 else 'flower_pot')
    for x in (3, 9, 15):
        p.lamp(x, 5, 5, 1)
    p.set(10, 1, 4, RF + 'birch_chair[facing=east,tucked=false]')  # knocked over in a hurry
    p.sides(0, 19, 1, 14)
    p.dress()
    # rounded steel canopy with neon bands
    p.cover('flat', 0, 1, 19, 14, 5)
    for x in range(20):
        p.set(x, 4, 0, 'smooth_quartz_slab[type=top]')
        p.set(x, 5, 0, red if x not in (0, 19) else 'smooth_quartz_stairs[facing=%s,half=bottom]' % ('east' if x == 0 else 'west'))
        p.set(x, 6, 1, 'light_gray_concrete')
        p.set(x, 7, 1, 'smooth_quartz_slab[type=bottom]')
    for x in (0, 19):
        p.fill(x, 1, 0, x, 3, 0, WHITE)
    # coffee cup sign
    p.fill(6, 6, 0, 13, 6, 0, WHITE)
    p.fill(8, 7, 0, 11, 9, 0, 'cyan_concrete')
    p.fill(8, 10, 0, 11, 10, 0, WHITE)
    p.set(12, 9, 0, 'cyan_concrete')
    p.set(13, 8, 0, 'cyan_concrete')
    p.set(12, 7, 0, 'cyan_concrete')
    p.set(9, 12, 0, 'white_stained_glass')
    p.set(10, 11, 0, 'white_stained_glass')
    p.ac(14, 6, 9)
    p.fill(4, 6, 10, 4, 9, 10, 'polished_blackstone_wall')
    paint = lambda a, b: {f'tfmg:red_concrete': f'tfmg:{a}_concrete', f'{CNF}train_bench': f'{CNF}train_bench', 'minecraft:cyan_concrete': f'minecraft:{b}_concrete'}
    done(p, name, category='retail', loot='cafe', role='diner', tiers=['town'], styles=['town_heartland', 'town_frontier', 'town_savanna'], zones=['core', 'mid', 'edge'], weight=6, max=1,
         variants=[paint('red', 'cyan'), paint('cyan', 'red'), paint('yellow', 'red')])


def gas_station(name):
    red, white = TF + 'red_concrete', WHITE
    p = B(24, 14, 21, wall=white, wains='stone_bricks', band=red, post='light_gray_concrete', inner=TF + 'white_concrete', floor=TF + 'light_gray_concrete', base='stone_bricks', roofing='light_gray_concrete', cap='smooth_quartz_slab',
          door='birch_door', idoor='birch_door', sill=None, shutter=None, color='red', wood='birch', unit='white', chest='birch', fence='birch_fence')
    p.plan(1, 4, [''] * 10 + [
        '+VVVVV#DD#VVV+OOOOOOO##+',
        '#P.........yy%........J#',
        '#g..gg.gg...g%........J#',
        '#g..gg.gg...g%........2#',
        '#g..........g%........X#',
        '#...UiUU...y.%........x#',
        '#....c......!%........7#',
        '#%%%%%d%%d%%%%%%%d%%%%%#',
        '#h.wc..L%..v%X.x...J.X.#',
        '#R.....C%q..%....S.....#',
        '+#WWW####W###WWW##WWW##+'], extra={'U': red})
    p.fill(14, 1, 10, 20, 3, 10, 'air')
    p.fill(14, 4, 10, 20, 4, 10, IA + 'iron_sheetmetal')
    p.tiles(14, 11, 22, 16, TF + 'concrete')
    # car on the lift
    p.fill(15, 1, 13, 19, 1, 13, 'smooth_stone_slab[type=bottom]')
    p.fill(17, 1, 13, 17, 1, 13, 'polished_andesite')
    for x in (15, 19):
        p.set(x, 2, 12, 'black_concrete')
        p.set(x, 2, 14, 'black_concrete')
    p.fill(15, 2, 13, 19, 2, 13, TF + 'light_blue_concrete')
    p.fill(16, 2, 12, 18, 2, 14, TF + 'light_blue_concrete')
    p.fill(16, 3, 12, 17, 3, 14, 'light_blue_stained_glass')
    # forecourt
    for x in range(24):
        for z in range(10):
            p.set(x, 0, z, TF + 'asphalt' if 1 < z < 9 else 'smooth_stone')
    for x0 in (4, 17):
        p.fill(x0 - 1, 0, 4, x0 + 3, 0, 5, 'smooth_stone')
        p.fill(x0 + 1, 1, 4, x0 + 1, 5, 5, 'light_gray_concrete')
        for x in (x0, x0 + 2):
            p.set(x, 1, 4, red)
            p.set(x, 1, 5, red)
            p.set(x, 2, 4, white)
            p.set(x, 2, 5, white)
            p.set(x, 3, 4, f'{TF}red_concrete_slab[type=bottom]')
            p.set(x, 3, 5, f'{TF}red_concrete_slab[type=bottom]')
        p.set(x0 - 1, 1, 4, 'iron_bars')
        p.set(x0 + 3, 1, 5, 'iron_bars')
    p.fill(1, 6, 1, 22, 6, 8, white)
    p.ring(1, 7, 1, 22, 7, 8, red)
    p.fill(2, 7, 2, 21, 7, 7, 'smooth_quartz_slab[type=bottom]')
    p.ring(0, 6, 0, 23, 6, 9, f'{TF}red_concrete_slab[type=top]')
    for x in (4, 11, 18):
        for z in (3, 6):
            p.set(x, 5, z, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')
    p.fill(9, 8, 1, 14, 9, 1, white)
    p.fill(10, 8, 1, 13, 9, 1, 'yellow_concrete')
    p.fill(9, 10, 1, 14, 10, 1, 'smooth_quartz_slab[type=bottom]')
    for x in (9, 14):
        p.set(x, 7, 1, white)
    p.set(10, 1, 9, RF + 'red_cooler[facing=south,open=false]')
    p.set(11, 1, 9, CNF + 'stepped_stall[facing=north]')
    p.set(12, 1, 9, CNF + 'stepped_stall[facing=north]')
    p.fill(22, 1, 9, 22, 1, 9, 'black_concrete')
    p.set(21, 1, 9, 'black_concrete')
    p.set(22, 2, 9, 'black_concrete')
    for x, z in ((8, 7), (9, 7), (13, 2)):  # traffic cones and a dropped case
        p.set(x, 1, z, 'orange_candle[candles=1,lit=false]' if x != 13 else CNF + 'cardboard_crate[facing=east]')
    p.sides(0, 23, 10, 20)
    p.cover('flat', 0, 10, 23, 20, 5)
    p.ac(4, 6, 15)
    p.solar(12, 13, 19, 16, 6)
    p.dress()
    paint = lambda a: {'tfmg:red_concrete': f'tfmg:{a}_concrete', 'tfmg:red_concrete_slab': f'tfmg:{a}_concrete_slab'}
    done(p, name, category='retail', tiers=['town'], styles=list('town_' + s for s in STYLES), zones=['mid', 'edge'], weight=6, max=1, role='gas_station',
         variants=[paint(a) for a in ('red', 'green', 'blue', 'orange')])


def motel(name):
    """Two storeys of rooms on a gallery, office with the manager's flat, parking and a tall sign."""
    p = B(24, 15, 20, wall='white_terracotta', wains='cyan_terracotta', band=TF + 'cyan_concrete', post=WHITE, inner=TF + 'white_concrete', floor='orange_terracotta', base='smooth_stone', roofing='smooth_stone', cap='smooth_quartz_slab',
          verge='smooth_quartz_stairs', porch='smooth_stone', door='acacia_door', idoor='birch_door', sill='birch_trapdoor', shutter=None, color='orange', bed='orange', carpet='orange_carpet', wood='birch', unit='white', chest='birch',
          fence='birch_fence', counter='cyan_terracotta', steps='stone_brick_stairs')
    side = ' ' * 16
    p.plan(1, 4, [
        '', '',
        '+HHH#D#+' + side,
        '#p.h..m#' + side,
        '#.....m#' + side,
        '#UiU...W' + side,
        '#..c...W' + side,
        '#%%d%%%#' + side,
        '#sT...J#' + '_' * 16,
        '#se....#' + '_' * 16,
        '#tc....+D#HHHH#+D#HHHH#+',
        '#%%d%%%#.T.wc..%.T.wc..#',
        '#Bb.%qv#.......%.......#',
        '#G..d..#Bb...L.%Bb..Q.M#',
        '#l..%zz#l.....s%l.....M#',
        '#...%..#Bb.....%Bb.....#',
        '#%%d%%%#%%%d%%%%%%%d%%%#',
        '#X.xJ..#q....v.%q....v.#',
        '#S.....#.zz..Z.%.zz..Z.#',
        '+#WW#D#+##WW###+##WW###+'])
    rows = [''] * 10 + [
        '+D#HHH#+D#HHHH#+D#HHHH#+',
        '#.T.wc.#.T.wc..%.T.wc..#',
        '#......#....L..%.......#',
        '#Bb....#Bb.....%Bb...Q.#',
        '#l..M..#l..Y...%l....X.#',
        '#Bb.M.L#Bb.....%Bb....a#',
        '#%%%d%%#%%%d%%%%%%%d%%%#',
        '#q...v.#q....v.%q....v.#',
        '#.zz.Z.#.zz..Z.%.zz.CZR#',
        '+##WW##+##WW###+##WW###+']
    p.slab(5, rows, TF + 'cyan_concrete', '#+HDW')
    for x in range(24):
        for z in (8, 9):
            p.set(x, 5, z, 'smooth_stone')
    p.fill(0, 5, 2, 7, 5, 7, 'smooth_stone')
    p.ground = 0
    p.plan(6, 3, rows)
    p.fill(0, 9, 8, 23, 9, 19, 'smooth_stone')
    p.attic = 9
    for x in range(24):  # roof edge with a colour band
        p.set(x, 9, 7, 'smooth_quartz_slab[type=top]')
        p.set(x, 10, 7, TF + 'cyan_concrete_slab[type=bottom]')
        p.set(x, 10, 19, 'smooth_quartz_slab[type=bottom]')
    for z in range(8, 20):
        for x in (0, 23):
            p.set(x, 10, z, 'smooth_quartz_slab[type=bottom]')
    for x in range(1, 23):
        p.set(x, 5, 7, 'smooth_quartz_slab[type=top]') if x > 7 else None
    for x in (8, 15, 23):  # gallery posts
        p.fill(x, 1, 8, x, 4, 8, WHITE)
    for x in (0, 8, 15, 23):
        p.fill(x, 6, 8, x, 8, 8, WHITE)
    p.rails(6, [(x, 8) for x in range(24) if x not in (17, 18)] + [(0, 9), (23, 9)], 'iron_bars')
    p.flight(22, 1, 7, 'west', 5, 'stone_brick_stairs')
    p.rails(6, [(16, 7)], 'iron_bars')
    p.set(17, 5, 7, 'smooth_stone')
    # office roof terrace with a sign on it
    p.ring(0, 6, 2, 7, 6, 7, TF + 'cyan_concrete_slab[type=bottom]')
    p.ac(4, 6, 4)
    for x in range(8, 24):  # parking
        for z in range(8):
            p.set(x, 0, z, 'white_concrete' if x % 5 == 3 and z > 1 else TF + 'asphalt')
    p.fill(0, 0, 0, 7, 0, 1, 'smooth_stone')
    p.fill(1, 4, 1, 6, 4, 1, 'smooth_quartz_slab[type=top]')
    p.set(1, 1, 1, 'potted_cactus')
    p.set(3, 1, 1, RF + 'birch_chair[facing=south,tucked=false]')
    for x in (9, 17):
        p.set(x + 3, 1, 9, RF + 'orange_stool')
    p.set(14, 1, 9, RF + 'orange_cooler[facing=south,open=true]')
    p.fill(10, 0, 3, 12, 0, 3, TF + 'asphalt')
    # highway sign
    p.fill(21, 1, 1, 21, 11, 1, 'light_gray_concrete')
    p.fill(17, 7, 1, 22, 10, 1, TF + 'cyan_concrete')
    p.fill(18, 8, 1, 21, 9, 1, WHITE)
    p.fill(17, 11, 1, 22, 11, 1, 'orange_concrete')
    p.set(16, 11, 1, 'orange_concrete')
    p.fill(16, 6, 1, 20, 6, 1, 'yellow_concrete')
    p.set(15, 6, 1, 'yellow_concrete')
    p.set(16, 7, 1, 'yellow_concrete')
    p.set(16, 5, 1, 'yellow_concrete')
    p.sides(0, 23, 10, 19)
    p.sides(0, 23, 10, 19, 6)
    p.dress(skip=('north',))
    paint = lambda a, b: {'tfmg:cyan_concrete': f'tfmg:{a}_concrete', 'tfmg:cyan_concrete_slab': f'tfmg:{a}_concrete_slab', 'minecraft:cyan_terracotta': f'minecraft:{a}_terracotta', 'minecraft:orange_concrete': f'minecraft:{b}_concrete'}
    done(p, name, category='residential', tiers=['town'], styles=['town_frontier', 'town_heartland', 'town_savanna'], zones=['mid', 'edge'], weight=6, max=1,
         variants=[paint('cyan', 'orange'), paint('red', 'yellow'), paint('green', 'orange')])


def reuse(name, function, c, category, **more):
    village.PLACES[name] = {k: v for k, v in info(c, category, **more).items() if k != 'category'}
    function(name, {**c, 'barn': c.get('barn', IA + 'slightly_rusted_iron_sheetmetal')})


def make():
    for key, c in STYLES.items():
        school(f'town_school_{key}', c)
        if key != 'frontier':
            pharmacy(f'town_pharmacy_{key}', c)
            clinic(f'town_clinic_{key}', c)
            police(f'town_police_{key}', c)
            main_shop(f'town_shop_{key}', c)
    diner('town_diner')
    gas_station('town_gas_station')
    motel('town_motel')
    grocery('town_grocery', HEARTLAND)
    # homes and work places
    ranch('town_ranch_heartland', HEARTLAND, dict(wall='birch_planks', gable='birch_planks', band='smooth_quartz', shutter='dark_oak_trapdoor', paint=['minecraft:birch_planks', 'minecraft:light_blue_terracotta', 'minecraft:yellow_terracotta', 'minecraft:light_gray_terracotta', 'minecraft:white_terracotta']))
    reuse('town_house_heartland', village.farmhouse, {**HEARTLAND, 'kind': 'gable', 'gable': 'birch_planks', 'cap': 'deepslate_tile_slab', 'shutter': 'dark_oak_trapdoor', 'post': 'stripped_birch_log', 'color': 'light_gray', 'carpet': 'light_gray_carpet'}, 'residential', weight=14, zones=['mid', 'edge'])
    reuse('town_garage_heartland', village.machine_shed, {**HEARTLAND, 'post': 'light_gray_concrete', 'barn': IA + 'iron_sheetmetal'}, 'industrial', max=1, zones=['mid', 'edge'])
    aframe('town_cabin_timber', TIMBER)
    reuse('town_house_timber', village.farmhouse, TIMBER, 'residential', weight=14, zones=['core', 'mid', 'edge'])
    sawmill('town_sawmill_timber', TIMBER)
    ranch('town_ranch_savanna', SAVANNA, {})
    reuse('town_house_savanna', village.cottage, {**SAVANNA, 'wall': 'create:small_ochrum_bricks', 'color': 'yellow', 'carpet': 'yellow_carpet', 'bed': 'yellow'}, 'residential', weight=16, zones=['core', 'mid', 'edge'])
    reuse('town_garage_savanna', village.machine_shed, SAVANNA, 'industrial', max=2, zones=['mid', 'edge'])
    stilt_house('town_stilt_house_bayou', BAYOU)
    reuse('town_cottage_bayou', village.cottage, {**BAYOU, 'kind': 'gable', 'color': 'red', 'carpet': 'red_carpet', 'bed': 'red', 'wall': 'spruce_planks'}, 'residential', weight=12, zones=['core', 'mid', 'edge'])
    reuse('town_garage_bayou', village.machine_shed, BAYOU, 'industrial', max=2, zones=['mid', 'edge'])


if __name__ == '__main__':
    make()
