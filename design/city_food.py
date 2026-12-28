"""Places to eat: a cafe on two storeys, a pizzeria, a noodle house, and a grill for the towns that have no diner.

Run from the project folder, after rural.py.
"""
from city_services import INFO, WHITE, board, paint
from rural_lib import *
from rural_town import BAYOU, TIMBER

NEW = dict(category='retail', loot='cafe', since='1.4.0')


def parasol(p, x, z, cloth):
    """Table under a parasol, chairs on both sides."""
    p.set(x, 1, z, RF + 'spruce_table')
    p.fill(x, 2, z, x, 3, z, 'spruce_fence')
    p.fill(x - 1, 4, z - 1, x + 1, 4, z + 1, cloth)
    p.set(x - 1, 1, z, RF + 'spruce_chair[facing=west,tucked=false]')
    p.set(x + 1, 1, z, RF + 'spruce_chair[facing=east,tucked=false]')


def cafe():
    """Cafe on two storeys with a terrace: counter and kitchen below, quiet tables, sofas and toilets above."""
    p = B(16, 19, 17, wall='white_concrete', wains='spruce_planks', band='brown_concrete', post='stripped_spruce_log', inner='birch_planks', floor='spruce_planks', base='stone_bricks',
          roofing='gray_concrete', cap='smooth_stone_slab', porch='smooth_stone', door='spruce_door', idoor='birch_door', sill=None, color='brown', wood='spruce', chest='spruce', carpet='brown_carpet',
          counter='dark_oak_planks', fence='spruce_fence', steps='spruce_stairs')
    p.plan(1, 5, [
        '_' * 16, '_' * 16, '_' * 16,
        '+VVVVV#DD#VVVVV+',
        '#ct.ctc....ctc.#',
        '#ct.ctc.....tc.#',
        '#............p.#',
        '#ct.ctc.jjjj...#',
        '#ct.ctc.uuiu...#',
        '#..........c...#',
        '#%%%%%%d%%%%%..#',
        '#q.%fKk.nFF.%..#',
        '#v.d........%..#',
        '#%%%.KK..R.x%..#',
        '#X....KK...J%..#',
        '+#WW###D###W###+'])
    p.plan(6, 4, [
        '', '', '_' * 16,
        '+VVVVV#D##VVVVV+',
        '#ct.ctc...ctc..#',
        '#ct.ctc...ctc..#',
        '#..............#',
        '#..............#',
        '#ct.ctc.sss....#',
        '#ct.ctc..e.....#',
        '#..............#',
        '#%%%%%%d%%d%...#',
        '#q%q..v.%C.%...#',
        '#.......%X.%.p.#',
        '#...vv..%Jx%...#',
        '+#W###W###W##WW+'], floor='birch_planks')
    p.tiles(1, 11, 11, 14, 'smooth_quartz')
    p.flight(14, 1, 12, 'north', 5)
    p.rails(6, [(13, z) for z in range(8, 13)] + [(14, 13)], 'iron_bars')
    p.rails(6, [(x, 2) for x in range(16)], 'spruce_fence')
    for x in (3, 12):
        parasol(p, x, 1, 'brown_wool' if x == 3 else 'white_wool')
    for x in (0, 15):
        p.set(x, 1, 0, 'potted_oak_sapling')
    for x, y, z in ((4, 5, 6), (10, 5, 6), (4, 10, 7), (10, 10, 7), (7, 5, 12)):
        p.lamp(x, y, z)
    p.sides(0, 15, 3, 15), p.sides(0, 15, 3, 15, 6)
    p.cover('flat', 0, 3, 15, 15, 10)
    # a cup with steam
    board(p, 5, 11, 11, 3, ('  w w  ', ' w w   ', ' cccc  ', ' cccccc', ' cccc c', ' cccccc', 'wwwwww '), {'c': 'brown_concrete', 'w': WHITE})
    p.ac(3, 11, 11)
    p.ac(10, 11, 9)
    p.dress()
    done(p, 'city_cafe', zones=['core', 'mid', 'edge'], weight=5, max=3, **NEW, **INFO,
         variants=[{}, *({'minecraft:brown_concrete': f'minecraft:{c}_concrete', 'minecraft:brown_wool': f'minecraft:{c}_wool'} for c in ('green', 'red', 'cyan'))])


def pizzeria():
    """Pizzeria: a terrace under a pergola, checked floor, an open counter and a tiled roof."""
    p = B(20, 15, 18, wall='white_terracotta', wains='bricks', band='white_terracotta', post='stripped_oak_log', inner='white_concrete', floor='terracotta', base='bricks', roofing='bricks',
          cap='brick_slab', verge='brick_stairs', roof='brick_stairs', porch='smooth_stone', door='oak_door', idoor='oak_door', sill='spruce_trapdoor', shutter='spruce_trapdoor', color='green', wood='oak', chest='oak',
          carpet='green_carpet', counter='bricks', fence='oak_fence', gable='white_terracotta')
    p.plan(1, 4, [
        '_' * 20, '_' * 20, '_' * 20, '_' * 20,
        '+VVVVVV#DD#VVVVVVVV+',
        '#ct.ctc....ctc.ctc.#',
        '#ct.ctc....ctc.ctc.#',
        '#..................#',
        '#ct.ctc.....tc..ct.#',
        '#ct.ctc.jjjjj...ct.#',
        '#.......uuiuu.....p#',
        '#P........c........#',
        '#%%%d%%%%%d%%%%%%d%#',
        '#v...v%fKk.knFF%x.J#',
        '#..%..%........%X.J#',
        '#q.%.q%.KK.R..f%C.x#',
        '+#W###+#WWW##D##W##+'])
    p.checker(1, 5, 18, 11, 'white_concrete', 'terracotta')
    p.tiles(7, 13, 14, 15, 'smooth_quartz')
    # pergola with vines over the terrace
    for x in (0, 6, 13, 19):
        p.fill(x, 1, 0, x, 3, 0, 'stripped_oak_log')
        p.fill(x, 4, 0, x, 4, 2, 'stripped_oak_log[axis=z]')
    p.fill(0, 4, 0, 19, 4, 0, 'stripped_oak_log[axis=x]')
    for x in range(1, 19):
        if x not in (6, 13):
            p.set(x, 4, 1, 'oak_leaves[distance=1,persistent=true]' if x % 3 else 'oak_slab[type=top]')
    for x in (3, 16):
        p.set(x, 1, 1, RF + 'oak_table')
        p.set(x, 2, 1, 'candle[candles=2,lit=false]')
        p.set(x - 1, 1, 1, RF + 'oak_chair[facing=west,tucked=false]')
        p.set(x + 1, 1, 1, RF + 'oak_chair[facing=east,tucked=false]')
    p.porch(0, 19, 0, h=1, gaps=(7, 8, 9, 10, 11, 12), fence='oak_fence')
    p.set(11, 1, 2, RF + 'recycle_bin[facing=south,open=true]')
    for x in (4, 10, 16):
        p.lamp(x, 5, 8)
    p.sides(0, 19, 4, 16)
    p.dress()
    p.cover('low', 0, 4, 19, 16, 5, side=0)
    # sign on the pergola: a slice on green, white and red
    board(p, 6, 13, 5, 0, ('gggwwrrr', 'ggyyyyrr', 'ggyryyrr', 'gggyywrr', 'gggwyrrr'), {'g': 'green_concrete', 'w': WHITE, 'r': 'red_concrete', 'y': 'yellow_concrete'})
    p.chimney(7, 14, 5, 10)
    done(p, 'city_pizzeria', zones=['core', 'mid', 'edge'], weight=1, max=4, role='restaurant', **NEW, **INFO,
         variants=[{}, {'minecraft:white_terracotta': 'minecraft:yellow_terracotta'}, {'minecraft:white_terracotta': 'minecraft:orange_terracotta'}])


def noodle_house():
    """Noodle house: dark wood, a red gate with the sign before the terrace, a long bar in front of the open kitchen."""
    red = 'red_concrete'
    p = B(18, 16, 18, wall='dark_oak_planks', wains='stone_bricks', band='stripped_dark_oak_log', post='stripped_mangrove_log', inner='birch_planks', floor='dark_oak_planks', base='stone_bricks',
          cap='deepslate_tile_slab', verge='deepslate_tile_stairs', roof='deepslate_tile_stairs', porch='smooth_stone', pane='white_stained_glass_pane', door='dark_oak_door', idoor='birch_door', sill=None, color='red',
          wood='dark_oak', chest='dark_oak', carpet='red_carpet', counter='stripped_oak_wood', fence='dark_oak_fence')
    p.plan(1, 4, [
        '_' * 18, '_' * 18, '_' * 18,
        '+VVVV#VDDV#VVVV##+',
        '#ct.ctc....ctc.p.#',
        '#ct.ctc....ctc...#',
        '#................#',
        '#ct.ctc....ctc.ct#',
        '#................#',
        '#.jjjjjjjjj......#',
        '#.UUUUUUiUU.%%d%%#',
        '#...........%.v.q#',
        '#fKkfKknFF..%%%%%#',
        '#%%%%%%%%%d%%%%%%#',
        '#xJR.......d...Mh#',
        '#X..xKK....%wcl.C#',
        '+#WW###D####+WW##+'])
    p.tiles(1, 11, 11, 12, 'smooth_quartz')
    for x in (3, 6, 9):
        p.set(x, 2, 10, RF + 'plate' if x != 6 else 'candle[candles=2,lit=false]')
    # gate with the sign
    for x in (5, 12):
        p.fill(x, 1, 0, x, 5, 0, red)
    p.fill(4, 6, 0, 13, 6, 0, 'black_concrete')
    p.fill(3, 7, 0, 14, 7, 0, 'deepslate_tile_slab[type=bottom]')
    p.fill(6, 5, 0, 11, 5, 0, WHITE)
    for x in (7, 9, 11):
        p.set(x, 5, 0, red)
    for x in (2, 15):
        p.set(x, 1, 1, RF + 'dark_oak_table')
        p.set(x, 2, 1, RF + 'plate')
        p.set(x - 1, 1, 1, RF + 'red_stool')
        p.set(x + 1, 1, 1, RF + 'red_stool')
    for x in (0, 17):
        p.set(x, 1, 0, 'potted_bamboo')
    for x in (4, 9, 14):
        p.lamp(x, 5, 6)
    p.sides(0, 17, 3, 16)
    p.dress()
    p.cover('hip', 0, 3, 17, 16, 5, side=0)
    # upright sign on the corner of the house
    board(p, 16, 17, 5, 2, ('rr', 'wr', 'rw', 'wr', 'rr'), {'r': red, 'w': WHITE})
    done(p, 'city_noodle_house', zones=['core', 'mid', 'edge'], weight=1, max=4, role='restaurant', **NEW, **INFO,
         variants=[{}, {'minecraft:red_concrete': 'minecraft:orange_concrete'}, {'minecraft:dark_oak_planks': 'minecraft:spruce_planks'}])


def grill(name, c):
    """Roadside grill in a log house, the diner of the towns in the woods and swamps."""
    p = B(20, 18, 17, **{**c, 'color': 'red', 'carpet': 'red_carpet', 'shutter': None})
    p.plan(1, 4, [
        '_' * 20, '_' * 20,
        '+VVVVV#DD#VVV+#WW##+',
        '#ct.ctc....ctc%c.wh#',
        '#ct.ctc....ctc%...l#',
        '#.............d..C.#',
        '#ct.ctc.....p.%%%%%#',
        '#ct.ctc.......%v..q#',
        '#.............d....#',
        '#.jjjjjjjj....%%%%%#',
        '#.UUUUUUiU....%x..J#',
        '#.......c.....d...X#',
        '#%%%%%d%%%%%%%%..xJ#',
        '#fKkn....FF.K.%...R#',
        '#f....KK......d...x#',
        '+#WW##WW#D##+##WW##+'])
    p.tiles(1, 13, 13, 14, 'smooth_quartz')
    for x in (3, 7):
        p.set(x, 2, 10, RF + 'plate' if x == 3 else 'candle[candles=1,lit=false]')
    p.porch(0, 19, 0, h=3, posts=(0, 5, 10, 14, 19), gaps=(6, 7, 8, 9), post=c['post'])
    p.fill(0, 4, 0, 19, 4, 0, c['post'] + '[axis=x]')
    p.set(2, 1, 1, RF + c['wood'] + '_chair[facing=south,tucked=false]')
    p.set(12, 1, 1, RF + 'red_grill[facing=south]')
    for x in (3, 10):
        p.lamp(x, 5, 5)
    p.sides(0, 19, 2, 15)
    p.dress()
    p.cover('low' if c['kind'] == 'low' else 'gable', 0, 2, 19, 15, 5, side=0)
    p.fill(0, 5, 0, 19, 5, 0, c['cap'] + '[type=bottom]')
    # sign over the porch: a steak
    board(p, 5, 12, 6, 0, ('rrrrrrrr', 'rrbbbbrr', 'rbbwbbbr', 'rrbbbbrr', 'rrrrrrrr'), {'r': 'red_concrete', 'b': 'brown_concrete', 'w': WHITE})
    for x in (5, 12):
        p.fill(x, 5, 0, x, 5, 0, c['post'])
    p.chimney(2, 14, 5, 13, 'cobblestone')
    done(p, name, tiers=['town'], styles=[c['style']], zones=['core', 'mid', 'edge'], weight=6, max=1, role='diner', **NEW,
         variants=[{}, {'minecraft:red_concrete': 'minecraft:orange_concrete'}, {'minecraft:red_concrete': 'minecraft:green_concrete'}])


if __name__ == '__main__':
    cafe(), pizzeria(), noodle_house(), grill('town_grill_timber', TIMBER), grill('town_grill_bayou', BAYOU)
    print(*BUILT, sep='\n')
