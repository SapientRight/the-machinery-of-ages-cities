"""Everyday places every city needs: filling station, restaurant, hardware store and bank. Run from the project folder."""
from rural_lib import *

WHITE, GRAY = 'white_concrete', 'light_gray_concrete'
INFO = dict(tiers=['small', 'medium', 'large', 'mega'], styles=['*'])


def paint(colour):
    """Swaps for the house colour of a chain; the designs are drawn in red."""
    return {full(f'{space}red_concrete{end}'): full(f'{space}{colour}_concrete{end}') for space, end in ((TF, ''), (TF, '_slab'), ('', ''))}


def colours(*names):
    return [paint(n) for n in names]


def board(p, x0, x1, y, z, rows, blocks):
    """Coloured panel above an entrance."""
    p.false_front(x0, x1, z, y, rows, blocks)


def gas_station():
    """Three pump islands under a wide canopy, a shop with cash desk, staff rooms and a car wash."""
    red = TF + 'red_concrete'
    p = B(36, 14, 22, wall=WHITE, wains='polished_andesite', band=red, post=GRAY, inner=TF + 'white_concrete', floor=TF + 'light_gray_concrete', base='stone_bricks', roofing=GRAY,
          cap='smooth_quartz_slab', door='birch_door', idoor='birch_door', sill=None, color='red', wood='birch', chest='birch', fence='birch_fence')
    p.plan(1, 4, [''] * 12 + [r.ljust(36) for r in (
        '+VVVVVV#DD#VVVVVVVV#HH##+',
        '#.u.........P....FF%w.hh#',
        '#.i..gg.gg.gg....FF%c...#',
        '#.u..gg.gg.gg.....F%...R#',
        '#c.................d...l#',
        '#hh..x.yyy...QMN...%G..C#',
        '#%%%d%%%%d%%%%%%d%%%%d%%#',
        '#qv..%J...JJ%tc....%x..J#',
        '#....%X.J.JX%knfFK.%XX.J#',
        '+#WW##W##D##+#WW##W##WW#+')])
    for x in range(36):
        for z in range(12):
            p.set(x, 0, z, TF + 'asphalt' if 0 < z < 11 else 'smooth_stone')
    p.fill(25, 0, 12, 35, 0, 21, TF + 'asphalt')
    # pumps
    for x0 in (3, 12, 21):
        p.fill(x0, 0, 5, x0 + 4, 0, 6, 'smooth_stone')
        p.fill(x0 + 2, 1, 5, x0 + 2, 5, 6, GRAY)
        for x in (x0 + 1, x0 + 3):
            for z in (5, 6):
                p.set(x, 1, z, red)
                p.set(x, 2, z, WHITE if (x + z) % 2 else 'black_concrete')
                p.set(x, 3, z, TF + 'red_concrete_slab[type=bottom]')
        p.set(x0, 1, 5, 'iron_bars')
        p.set(x0 + 4, 1, 6, 'iron_bars')
        for z in (3, 8):
            p.set(x0 + 2, 5, z, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')
    # canopy
    p.fill(1, 6, 2, 27, 6, 9, WHITE)
    p.ring(1, 7, 2, 27, 7, 9, red)
    p.fill(2, 7, 3, 26, 7, 8, 'smooth_quartz_slab[type=bottom]')
    p.ring(0, 6, 1, 28, 6, 10, TF + 'red_concrete_slab[type=top]')
    # price board
    p.fill(32, 1, 1, 33, 9, 1, 'gray_concrete')
    p.fill(31, 5, 1, 34, 10, 1, 'gray_concrete')
    p.fill(31, 9, 1, 34, 10, 1, red)
    for y in (5, 7):
        p.fill(32, y, 1, 33, y, 1, 'yellow_concrete')
    p.fill(31, 11, 1, 34, 11, 1, 'smooth_quartz_slab[type=bottom]')
    # car wash
    for x in (27, 35):
        p.fill(x, 1, 12, x, 4, 21, WHITE)
        p.fill(x, 1, 12, x, 1, 21, 'polished_andesite')
        p.fill(x, 2, 15, x, 3, 18, 'light_blue_stained_glass')
    p.fill(27, 5, 12, 35, 5, 21, GRAY)
    p.ring(27, 6, 12, 35, 6, 21, red)
    p.fill(28, 4, 12, 34, 4, 12, red)
    for z in (14, 19):
        for x in (28, 34):
            p.fill(x, 1, z, x, 3, z, 'blue_wool')
        p.fill(28, 4, z, 34, 4, z, IA + 'iron_sheetmetal')
    p.fill(29, 4, 16, 33, 4, 16, 'blue_wool')
    p.fill(31, 0, 13, 31, 0, 20, 'polished_deepslate')
    # outside: ice box, bins, cones, a tyre pile and somebody's last stop
    p.set(12, 1, 11, RF + 'red_cooler[facing=south,open=false]')
    for x in (13, 14):
        p.set(x, 1, 11, CNF + 'stepped_stall[facing=north]')
    p.set(3, 1, 11, RF + 'recycle_bin[facing=south,open=true]')
    p.fill(17, 1, 11, 18, 1, 11, 'black_concrete')
    p.set(17, 2, 11, 'black_concrete')
    for x, z in ((8, 9), (10, 9), (25, 3)):
        p.set(x, 1, z, 'orange_candle[candles=1,lit=false]')
    p.set(19, 1, 3, CNF + 'cardboard_crate[facing=east]')
    p.sides(0, 24, 12, 21)
    p.cover('flat', 0, 12, 24, 21, 5)
    p.ac(4, 6, 17)
    p.ac(20, 6, 15)
    p.solar(9, 14, 16, 18, 6)
    p.dress()
    done(p, 'city_gas_station', category='retail', zones=['mid', 'edge'], weight=1, max=5, role='gas_station', variants=colours('red', 'green', 'blue', 'orange', 'cyan'), **INFO)


def restaurant():
    """Burger restaurant: terrace, booths, counter with stools, kitchen, cold store and the manager's office somebody hid in."""
    red = 'red_concrete'
    p = B(22, 13, 17, wall=GRAY, wains='bricks', band=red, post='gray_concrete', inner='white_terracotta', floor='polished_andesite', base='stone_bricks', roofing='gray_concrete',
          cap='smooth_stone_slab', porch='spruce_planks', door='spruce_door', idoor='spruce_door', sill=None, color='red', wood='spruce', carpet='red_carpet', counter='smooth_quartz', fence='spruce_fence')
    p.plan(1, 4, [
        '_' * 22, '_' * 22, '_' * 22,
        '+VVVVVV#DD#VVVVVVVVVV+',
        '#ct.ctc....p.ctc.ctc.#',
        '#ct.ctc......ctc.ctc.#',
        '#....................#',
        '#ct.ctc..jjj.j.......#',
        '#....M%uuuiuuuu.%%d%%#',
        '#hh.NQ%.........%v..q#',
        '#%%d%%%.kfKkf.k.%...q#',
        '#w....%.........%%%%%#',
        '#c....d.........d...J#',
        '#....l%k.KK.FF..%J..J#',
        '#....G%.........%J..X#',
        '#C.MM.%knkfKk.FF%XR.J#',
        '+#WW##+#WW###D##+#WW#+'])
    p.checker(1, 4, 20, 7, 'white_concrete', red)
    p.tiles(7, 9, 15, 15, 'smooth_quartz')
    p.tiles(17, 9, 20, 10, 'white_terracotta')
    # terrace
    p.porch(0, 21, 0, h=1, gaps=(8, 9), fence='spruce_fence')
    for x in (3, 15, 18):
        p.set(x, 1, 1, RF + 'spruce_table')
        p.fill(x, 2, 1, x, 3, 1, 'spruce_fence')
        p.fill(x - 1, 4, 0, x + 1, 4, 2, 'red_wool' if x == 15 else 'white_wool')
    for x, back in ((2, 'west'), (4, 'east'), (14, 'west'), (19, 'east')):
        p.set(x, 1, 1, f'{RF}spruce_chair[facing={back},tucked=false]')
    p.set(12, 1, 2, RF + 'recycle_bin[facing=south,open=true]')
    p.set(6, 1, 2, 'potted_oak_sapling')
    for x in (4, 10, 16):
        p.lamp(x, 5, 6)
    p.sides(0, 21, 3, 16)
    p.cover('flat', 0, 3, 21, 16, 5)
    board(p, 6, 13, 6, 3, ('  rrrr  ', ' ryyyyr ', ' rwwwwr ', ' ryyyyr '), {'r': red, 'y': 'orange_concrete', 'w': 'brown_concrete'})
    p.ac(3, 6, 9)
    p.fill(9, 6, 11, 10, 8, 12, IA + 'iron_sheetmetal')
    p.set(9, 9, 11, 'smooth_stone_slab[type=bottom]')
    p.solar(14, 8, 18, 13, 6)
    p.dress()
    done(p, 'city_restaurant', category='retail', zones=['core', 'mid', 'edge'], weight=1, max=6, role='restaurant', loot='cafe', variants=colours('red', 'green', 'blue', 'yellow'), **INFO)


def hardware_store():
    """Aisles of half empty shelves, a cutting corner, timber racks, garden goods by the door, staff room behind."""
    p = B(24, 15, 17, wall='gray_concrete', wains='stone_bricks', band='orange_concrete', post=GRAY, inner=TF + 'white_concrete', floor=TF + 'light_gray_concrete', base='stone_bricks',
          roofing=GRAY, cap='smooth_stone_slab', door='oak_door', idoor='oak_door', sill=None, color='orange', wood='oak', carpet='orange_carpet', counter='oak_planks')
    p.plan(1, 5, [
        '+VVVV#VVV#DD#VVV#VVVVVV+',
        '#11..yyy.....P..u....hh#',
        '#1..............i.c...h#',
        '#...............u.....w#',
        '#..gggg..gggg...u.....c#',
        '#..gggg..gggg..........#',
        '#......................#',
        '#..gggg..gggg..JJJJ..J.#',
        '#..gggg..gggg..JJJJ..J.#',
        '#......................#',
        '#..gggg..gggg..2.5.7..8#',
        '#......................#',
        '#%%%%d%%%%dd%%%%%%%d%%%#',
        '#qv...%JJ....JJ%tc....G#',
        '#.....%........%......M#',
        '#x.xX.%JJ.XX.JC%knKfF.N#',
        '+#WW##+##D##WW#+#WW#WW#+'])
    # timber on the racks, paint tins, ladders for sale
    for z in (7, 8):
        for x in range(15, 19):
            p.set(x, 3, z, 'stripped_oak_log[axis=x]' if z == 7 else 'stripped_spruce_log[axis=x]')
        p.set(21, 3, z, 'smooth_stone_slab[type=bottom]')
    p.fill(14, 0, 6, 14, 0, 11, 'yellow_concrete')
    p.fill(15, 0, 9, 22, 0, 9, 'yellow_concrete')
    for x in (4, 11, 18):
        for z in (3, 9):
            p.lamp(x, 6, z)
    p.sides(0, 23, 0, 16)
    p.cover('flat', 0, 0, 23, 16, 6)
    board(p, 7, 14, 7, 0, ('oooooooo', 'owwoowwo', 'owoooowo', 'oooooooo'), {'o': 'orange_concrete', 'w': WHITE})
    p.ac(4, 7, 5)
    p.ac(17, 7, 11)
    p.solar(8, 5, 14, 10, 7)
    p.dress()
    done(p, 'city_hardware_store', category='industrial', zones=['mid', 'edge'], weight=1, max=3, role='hardware_store',
         variants=[{}, *({f'minecraft:orange_{k}': f'minecraft:{c}_{k}' for k in ('concrete', 'carpet')} for c in ('blue', 'green', 'red'))], **INFO)


def bank():
    """Banking hall with a long counter, two offices and a vault that was left open."""
    p = B(18, 13, 16, wall='smooth_quartz', wains='polished_andesite', band='gray_concrete', post='polished_deepslate', inner='white_concrete', floor='polished_diorite', base='polished_deepslate',
          roofing=GRAY, cap='polished_deepslate_slab', door='dark_oak_door', idoor='dark_oak_door', sill=None, color='blue', wood='dark_oak', carpet='blue_carpet', counter='polished_andesite')
    p.plan(1, 5, [
        '+VV#VV+DD+VV#VV##+',
        '#m.m........%w.hh#',
        '#...........%c...#',
        '#p..e..e....d...l#',
        '#...........%s..G#',
        '#p.........N%%%%%#',
        '#...........%w.wh#',
        '#uuiuuuiuu..d...c#',
        '#c..c...c...%R..L#',
        '#%%d%%===oo======#',
        '#....G=.......JJ=#',
        '#t...N=.J..J....=#',
        '#cc...=.J..J..J.=#',
        '#%%d%%=.......JC=#',
        '#q..vk===========#',
        '+#WW#############+'])
    # glass on the counter, the vault door swung open against the wall
    for x in (1, 2, 4, 5, 6, 8, 9):
        p.set(x, 2, 7, 'light_blue_stained_glass_pane')
    p.tiles(7, 10, 15, 13, 'polished_deepslate')
    p.fill(8, 1, 10, 8, 3, 10, IA + 'iron_sheetmetal')
    p.fill(9, 3, 9, 10, 5, 9, 'polished_deepslate')
    for x in (5, 9):
        p.lamp(x, 6, 3, 1)
    p.sides(0, 17, 0, 8)
    p.cover('flat', 0, 0, 17, 15, 6)
    board(p, 5, 10, 7, 0, ('bbbbbb', 'bwwwwb', 'bbbbbb'), {'b': 'blue_concrete', 'w': WHITE})
    p.ac(3, 7, 9)
    p.ac(12, 7, 5)
    p.dress()
    done(p, 'city_bank', category='office', zones=['core', 'mid'], weight=1, max=3, role='bank',
         variants=[{}, *({'minecraft:blue_concrete': f'minecraft:{c}_concrete', 'minecraft:blue_carpet': f'minecraft:{c}_carpet'} for c in ('green', 'red', 'black'))], **INFO)


if __name__ == '__main__':
    gas_station(), restaurant(), hardware_store(), bank()
    print(*BUILT, sep='\n')
