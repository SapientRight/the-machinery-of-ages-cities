"""The service area beside a country road. Run from the project folder; its place file asks for "road".

The plot has its front (z = 0) towards the road. The generator lays the two driveways, which arrive at x = 4 and x = w - 5.
"""
from city_services import WHITE, board, colours
from lone import place
from rural_lib import *

W, D = 46, 34


def truck(p, x, z, colour, trailer):
    """A lorry, three wide and ten long, its nose to the north; the doors of the trailer stand open."""
    for b in (1, 4, 7, 8):
        for a in (0, 2):
            p.set(x + a, 1, z + b, 'black_concrete')
        p.set(x + 1, 1, z + b, 'gray_concrete')
    for b in (0, 2, 3, 5, 6):
        p.fill(x, 1, z + b, x + 2, 1, z + b, 'polished_blackstone_slab[type=top]')
    p.fill(x, 2, z, x + 2, 3, z + 2, TF + colour + '_concrete')
    p.fill(x, 3, z, x + 2, 3, z, 'light_gray_stained_glass')
    p.set(x + 1, 2, z, 'iron_bars')
    p.fill(x, 4, z, x + 2, 4, z + 2, TF + colour + '_concrete_slab[type=bottom]')
    p.fill(x, 2, z + 4, x + 2, 4, z + 9, trailer)
    p.fill(x + 1, 2, z + 5, x + 1, 3, z + 9, 'air')
    p.fill(x, 5, z + 4, x + 2, 5, z + 9, 'smooth_quartz_slab[type=bottom]')
    p.set(x + 1, 2, z + 5, 'create:cardboard_block[axis=x]')
    p.set(x + 1, 2, z + 7, CNF + 'cardboard_crate[facing=south]')
    p.set(x + 1, 1, z + 9, 'gray_concrete')


def service_area():
    """Fuel under a canopy, a shop, a road diner with a kitchen, washrooms and showers for drivers, and a lorry park."""
    red = TF + 'red_concrete'
    p = B(W, 16, D, wall=WHITE, wains='stone_bricks', band=red, post='gray_concrete', inner=TF + 'white_concrete', floor=TF + 'light_gray_concrete', base='stone_bricks', roofing='light_gray_concrete',
          cap='smooth_quartz_slab', door='birch_door', idoor='birch_door', sill=None, color='red', bed='red', wood='birch', chest='birch', fence='birch_fence', carpet='red_carpet', counter='smooth_quartz',
          porch='smooth_stone')
    for x in range(W):
        for z in range(D):
            p.set(x, 0, z, TF + 'asphalt')
    p.plan(1, 5, [''] * 16 + [r.ljust(W) for r in (
        '_' * 32,
        '+VVVV#DD#VVVV#+VVVV#DD#VVV#W##W+',
        '#hh.......u..%ct.ctc...c.%.....#',
        '#h........u..%ct.ctc..tc.%q%.%q#',
        '#...gg.gg.i..%.........c.%%%d%%#',
        '#...gg.gg.uc.o...........d.....#',
        '#...gg.gg....%ct.ctc.....%v.v.v#',
        '#............%ct.ctc.....%%%%%%#',
        '#..yyy...FFF.%....jjjjj..d....l#',
        '#p.......FFF.%.uuuuuiuu..%Bb.G.#',
        '#%d%%%%%d%%%%%...........%.....#',
        '#w..%.......J%k.nKfKf.k..%Bb.G.#',
        '#c..%XX.S..XJ%.........F.%.....#',
        '#h.C%XX....R.d..KK..x..F.%Z.%.Z#',
        '+#W##+##DD#W##WW##D##WW#+#W##W#+')])
    p.checker(14, 18, 24, 25, 'white_concrete', red)
    p.tiles(14, 26, 24, 29, 'smooth_quartz')
    p.tiles(26, 18, 30, 22, IA + 'ceramic_floortiles')
    for x, z in ((6, 21), (6, 26), (19, 21), (19, 28), (28, 21)):
        p.lamp(x, 6, z)
    p.sides(0, 31, 17, 30)
    p.cover('flat', 0, 17, 31, 30, 6)
    board(p, 2, 11, 7, 17, ('rrrrrrrrrr', 'rwwrwwrwwr', 'rrrrrrrrrr'), {'r': red, 'w': WHITE})
    board(p, 16, 23, 7, 17, ('oooooooo', 'owowowwo', 'oooooooo'), {'o': 'orange_concrete', 'w': 'white_concrete'})
    p.ac(5, 7, 25), p.ac(17, 7, 27), p.solar(8, 21, 13, 26, 7)
    p.fill(20, 7, 26, 21, 9, 27, IA + 'iron_sheetmetal')
    p.dress()
    # fuel: three islands for cars under the canopy
    for x0 in (11, 19, 27):
        p.fill(x0, 0, 7, x0 + 3, 0, 8, 'smooth_stone')
        p.fill(x0, 1, 7, x0, 5, 8, 'light_gray_concrete')
        for x in (x0 + 1, x0 + 3):
            for z in (7, 8):
                p.set(x, 1, z, red), p.set(x, 2, z, WHITE if (x + z) % 2 else 'black_concrete'), p.set(x, 3, z, TF + 'red_concrete_slab[type=bottom]')
        p.set(x0 + 1, 5, 5, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')
    p.fill(9, 6, 4, 32, 6, 11, WHITE), p.ring(9, 7, 4, 32, 7, 11, red), p.fill(10, 7, 5, 31, 7, 10, 'smooth_quartz_slab[type=bottom]')
    p.ring(8, 6, 3, 33, 6, 12, TF + 'red_concrete_slab[type=top]')
    # the strip of grass towards the road, with the tall sign
    for x in range(9, 38):
        for z in (0, 1):
            p.set(x, 0, z, 'grass_block[snowy=false]')
    for x in (33, 36):
        p.fill(x, 0, 0, x, 11, 0, 'gray_concrete')
    p.fill(33, 9, 0, 36, 14, 0, red), p.fill(34, 12, 0, 35, 13, 0, WHITE), p.fill(34, 10, 0, 35, 10, 0, 'yellow_concrete')
    p.fill(33, 15, 0, 36, 15, 0, 'smooth_quartz_slab[type=bottom]')
    p.fill(11, 1, 0, 13, 1, 0, 'smooth_stone'), p.set(12, 2, 0, 'smooth_stone')
    # the lorry park, with lines and two that never left
    for x in (33, 38, 43):
        p.fill(x, 0, 18, x, 0, 32, 'white_concrete')
    truck(p, 34, 20, 'blue', 'white_concrete'), truck(p, 39, 22, 'orange', IA + 'iron_sheetmetal')
    for x, z in ((36, 32), (41, 33), (35, 17)):
        p.set(x, 1, z, 'black_wool')
    # parking for cars before the shop
    for x in range(1, 32, 4):
        p.fill(x, 0, 13, x, 0, 15, 'white_concrete')
    # outside: bins, tables, a bench, somebody's camp behind the house
    p.set(1, 1, 16, RF + 'recycle_bin[facing=south,open=true]'), p.set(12, 1, 16, RF + 'red_cooler[facing=south,open=false]')
    p.set(16, 1, 16, CNF + 'train_bench[color=red,facing=north]'), p.set(17, 1, 16, CNF + 'train_bench[color=red,facing=north]')
    p.set(14, 1, 32, 'campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]')
    p.set(16, 1, 32, 'stripped_oak_log[axis=z]'), p.set(12, 1, 32, 'light_gray_carpet'), p.set(12, 1, 33, 'green_carpet')
    p.fill(2, 1, 31, 4, 2, 32, IA + 'iron_sheetmetal'), p.set(3, 3, 32, 'smooth_stone_slab[type=bottom]')
    for x, z in ((8, 10), (24, 13), (30, 2)):
        p.set(x, 1, z, 'orange_candle[candles=1,lit=false]')
    p.notice(28, 2, 16, 'north', 'SHOWERS', 'Drivers only', '10 minutes')
    p.notice(8, 2, 16, 'north', 'NO FUEL', 'since the 3rd.', 'Do not ask')
    done(p, 'highway_service_area', category='retail', loot='highway_shop', tiers=['alone'], styles=['*'], zones=['*'], weight=0, variants=colours('red', 'green', 'blue'))
    place('highway_service_area', 6, ['road'], ruin=.6)


if __name__ == '__main__':
    service_area()
