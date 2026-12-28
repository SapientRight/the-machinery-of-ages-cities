"""The furniture shop of the larger cities and the courthouse of a mega city. Run from the project folder."""
from city_services import WHITE, board
from rural_lib import *


def furniture_shop():
    """Show rooms on two storeys, a cash desk by the door, a store with a delivery gate behind."""
    p = B(32, 14, 22, wall='bricks', wains='polished_andesite', band='gray_concrete', post='gray_concrete', inner='white_concrete', floor='birch_planks', base='stone_bricks', roofing='gray_concrete',
          cap='smooth_stone_slab', porch='smooth_stone', door='dark_oak_door', idoor='birch_door', sill=None, color='orange', bed='orange', wood='birch', chest='birch', carpet='orange_carpet',
          counter='birch_planks', steps='spruce_stairs', fence='birch_fence')
    p.plan(1, 5, [
        '_' * 32, '_' * 32,
        '+VVVVV#VVVVV##DD##VVVVV#VVVVVVV+',
        '#p............................p#',
        '#..sss...T............c.c......#',
        '#..............uiu....tct.c.tt.#',
        '#...e....l.....c........c.....c#',
        '#rrrrr.........................#',
        '#.a.a....p.....................#',
        '#.....................m.m.m..l.#',
        '#%%%%%%....%%%%%%..............#',
        '#l....%....%...l%......hh..hh..#',
        '#.B...............B....hh..hh..#',
        '#.b...G....G......b....hh..hh..#',
        '#..............................#',
        '#%%%%%%%%%%%%%%%%%%%d%%%%%%%%%%#',
        '#q..%w.wh%JJ..XX..x....JJ..X...#',
        '#v..d....%JJ..XX.......JJ..X...#',
        '#...%c.c.d..............S......#',
        '#%%%%....%x..R...KK.xX......C..#',
        '#........d.....................#',
        '+#WW##WW##WW##WW##WW##+DDDD##WW+'])
    p.plan(6, 4, [
        '', '',
        '+WWWWW#WWWWW#WWWW#WWWWW#WWWWWWW+',
        '#..T.......Kn.fKF.p.w.w.w.w....#',
        '#..................c.c.c.c.....#',
        '#.sss..a.......................#',
        '#.......p.....tt...............#',
        '#rrrr.........cc......h.h.h.h..#',
        '#.....................h.h.h.h..#',
        '#%%%%%%%....%%%%%..............#',
        '#l.....%....%..l%......G.G.G.G.#',
        '#.B.B...........B..............#',
        '#.b.b..G......G.b.........p....#',
        '#..............................#',
        '#%%%%%%%....%%%%%..............#',
        '#Y..Y..%....%.zz%..............#',
        '#.BB...%.......v.q.............#',
        '#.bb...G....G..................#',
        '#..............................#',
        '#..................a.a..e......#',
        '#p.............................#',
        '+#WWWW##WWWW##WWWW##WWWW##WWWW#+'], floor='oak_planks')
    # the stairs rise along the east wall
    for z in range(9, 15):
        for y in (1, 2, 3, 4):
            p.set(30, y, z, 'air'), p.set(29, y, z, 'air')
        for x in (29, 30):
            for y in (6, 7):
                p.set(x, y, z, 'air')
    p.flight(29, 1, 14, 'north', 5, width=2)
    p.rails(6, [(28, z) for z in range(10, 15)] + [(29, 15), (30, 15)], 'iron_bars')
    for x, z in ((4, 6), (12, 6), (25, 6), (8, 13), (22, 13), (20, 18)):
        p.lamp(x, 5, z)
    for x, z in ((5, 6), (15, 6), (24, 6), (9, 12), (22, 17)):
        p.lamp(x, 10, z)
    p.cover('flat', 0, 2, 31, 21, 10)
    board(p, 10, 21, 7, 1, ('oooooooooooo', 'owowwowwowwo', 'oooooooooooo'), {'o': 'orange_concrete', 'w': WHITE})
    p.ac(4, 11, 15), p.ac(12, 11, 15), p.solar(20, 8, 27, 14, 11)
    p.notice(12, 2, 1, 'north', 'EVERYTHING', 'MUST GO', '(so did we)')
    done(p, 'city_furniture_shop', category='retail', loot='furniture', tiers=['medium', 'large', 'mega'], styles=['*'], zones=['mid', 'edge'], weight=1, max=1, role='furniture_shop', since='1.4.0',
         variants=[{}, *({f'minecraft:orange_{k}': f'minecraft:{c}_{k}' for k in ('concrete', 'carpet')} for c in ('blue', 'green', 'red'))])


def courthouse():
    """Columns and a pediment in front; a great and a small court, cells and clerks below, judges, jury and archive above."""
    w, d = 44, 34
    p = B(w, 22, d, wall='smooth_quartz', wains='polished_andesite', band='quartz_bricks', post='quartz_pillar[axis=y]', inner='white_terracotta', floor='polished_diorite', base='stone_bricks',
          roofing='light_gray_concrete', cap='smooth_quartz_slab', porch='polished_andesite', door='dark_oak_door', idoor='dark_oak_door', sill=None, color='green', bed='gray', wood='dark_oak', chest='dark_oak',
          carpet='green_carpet', counter='dark_oak_planks', steps='tfmg:concrete_stairs', fence='dark_oak_fence')
    p.most = 5
    p.plan(1, 6, ['_' * w] * 5 + [
        '+#WW##WW##WW##WW#+DD##DD+#WW##WW##WW##WW##W+',
        '#mmm...%..........%.......%.w.w.w.%c.c.c.c.#',
        '#......%.p......p.%m.....m%.c.c.c.%........#',
        '#......d..........%m.....m%.......%tt.tt.t.#',
        '#..uuu.%..........%.......%uuiuuu.%c.c.c.c.#',
        '#..c.c.%..........%.......%.......d........#',
        '#hh..hh%...uuiuu..%p.....p%.......%hh....p.#',
        '#%%%%%%%...c...c..%%oo%%%%%%%%d%%%%%%%d%%%%#',
        '#..........................................#',
        '#..........................................#',
        '#%%%%%%%%oo%%%%%%%........%%%%%%oo%%%%%%%%%#',
        '#p..mmmm..mmmm..p%........%p..mmm..mmm..p..#',
        '#................%........%................#',
        '#...mmmm..mmmm...%........%...mmm..mmm.....#',
        '#................%........%................#',
        '#...mmmm..mmmm...%........%...mmm..mmm.....#',
        '#................%........%................#',
        '#jjj..jjjj..jjj..%........%.jjj......jjj...#',
        '#................%........%................#',
        '#..tt......tt..mm%........%..tt......tt....#',
        '#..cc......cc..mm%........%..cc......cc..m.#',
        '#..............mm%........%..............m.#',
        '#......3.......mm%%%%dd%%%%.....3........m.#',
        '#..............mm%.....JJ.%................#',
        '#.....uuuuu......%.....JJ.%....uuuuu.......#',
        '#.....u.c.u......%R.....X.%....u.c.u.......#',
        '#..............p.d.....S..d................#',
        '#%%%%%%%%%%%%%%%%%........%%%%%%%%%%%%%%%%%#',
        '+#WW##WW##WW##WW##WW##WW##WW##WW##WW##WW##W+'])
    p.plan(7, 5, [''] * 5 + [
        '+#WW##WW##WW##WW##WW##WW##WW##WW##WW##WW##W+',
        '#hh..w..h%..w..hh%..tttt....%hh..w..h%.h.h.#',
        '#....c...%..c....%.ctttt.c..%....c...%.h.h.#',
        '#.a.a....%.a.a...%..cccc....%.a.a....%.....#',
        '#p....e..%....e.C%p.........%p....e..%.h.h.#',
        '#........%.......%.......KnF%........%.h.h.#',
        '#%%%d%%%%%%%d%%%%%%%%d%%%%%%%%%d%%%%%%%%d%%#',
        '#..........................................#',
        '#..........................................#',
        '#%%%%%%d%%%%%%%%%%........%%%%%%%%d%%%%%%%%#',
        '#hhhh.....hhhhh..%........%JJ..JJ..JJ..JJ..#',
        '#................%........%JJ..JJ..JJ..JJ..#',
        '#..t.t...t.t.....%........%................#',
        '#..c.c...c.c.....%........%JJ..JJ..JJ..JJ..#',
        '#................%........%JJ..JJ..JJ..JJ..#',
        '#hhhh.hhhh.hhhh..%........%................#',
        '#................%........%JJ..JJ..JJ..JJ..#',
        '#hhhh.hhhh.hhhh..%........%JJ..JJ..JJ..JJ..#',
        '#................%........%................#',
        '#..t.t...t.t...p.%........%XX.Xx..C..xx.XX.#',
        '#%%%%%%%%d%%%%%%%%........%%%%%%%%d%%%%%%%%#',
        '#q.%q.%..........%........%..........%M.M..#',
        '#..%..%..v.v.v...%........%..w.w.w.w.%.....#',
        '#d%%d%%..........%........%..c.c.c.c.%.N...#',
        '#................d........d..........d.....#',
        '#................%........%p........h%M..L.#',
        '#%%%%%%%%%%%%%%%%%........%%%%%%%%%%%%%%%%%#',
        '+#WW##WW##WW##WW##WW##WW##WW##WW##WW##WW##W+'], floor='dark_oak_planks')
    finish_courthouse(p, w)


def finish_courthouse(p, w):
    # stairs in the well between the courts
    p.flight(18, 1, 25, 'north', 6, width=2)
    p.rails(7, [(20, z) for z in range(20, 26)] + [(18, 26), (19, 26)], 'iron_bars')
    # portico: eight columns, an architrave and a pediment
    for x in range(2, w - 1, 5):
        p.fill(x, 1, 1, x + 1, 1, 2, 'polished_andesite'), p.fill(x, 2, 1, x + 1, 10, 2, 'quartz_pillar[axis=y]')
        p.fill(x, 11, 1, x + 1, 11, 2, 'chiseled_quartz_block')
    p.fill(0, 12, 0, w - 1, 12, 5, 'smooth_quartz'), p.fill(0, 13, 0, w - 1, 13, 4, 'quartz_bricks')
    for i in range(7):
        p.fill(3 * i, 14 + i, 0, w - 1 - 3 * i, 14 + i, 4, 'smooth_quartz')
        for x in range(3):
            p.set(3 * i + x, 14 + i, 0, 'quartz_bricks'), p.set(w - 1 - 3 * i - x, 14 + i, 0, 'quartz_bricks')
    # scales of justice, green on white
    for x, y in ((21, 15), (22, 15), (21, 16), (22, 16), (21, 17), (22, 17), *((x, 18) for x in range(16, 28)), (16, 17), (27, 17), (15, 16), (16, 16), (17, 16), (26, 16), (27, 16), (28, 16)):
        p.set(x, y, 0, 'green_concrete')
    p.cover('flat', 0, 5, w - 1, 33, 12)
    p.fill(0, 13, 5, w - 1, 14, 5, 'smooth_quartz')
    p.sides(0, w - 1, 21, 31), p.sides(0, w - 1, 5, 14, y=7), p.sides(0, w - 1, 21, 32, y=7)
    for x, z in ((12, 9), (22, 8), (30, 9), (38, 9), (8, 24), (8, 30), (34, 24), (34, 30), (6, 13), (22, 13), (38, 13), (22, 22)):
        p.lamp(x, 6, z)
    for x, z in ((4, 9), (13, 9), (23, 9), (33, 9), (6, 13), (22, 13), (38, 13), (8, 22), (34, 22), (12, 29), (31, 29)):
        p.lamp(x, 11, z)
    p.ac(8, 13, 20), p.ac(30, 13, 20), p.ac(20, 13, 28), p.solar(12, 24, 17, 30, 13)
    p.notice(17, 3, 4, 'north', 'COURTHOUSE', 'All sessions', 'are adjourned')
    for (x, y, z), b in p.cells.items():
        if split(b)[0] in ('minecraft:chest', 'minecraft:barrel'):
            p.stocks[x, y, z] = 'court'
    done(p, 'mega_courthouse', category='civic', loot='court', tiers=['mega'], styles=['*'], zones=['core', 'mid'], weight=1, max=1, role='courthouse', since='1.4.0',
         variants=[{}, {'minecraft:green_concrete': 'minecraft:blue_concrete', 'minecraft:green_carpet': 'minecraft:blue_carpet'}])


if __name__ == '__main__':
    furniture_shop(), courthouse()
