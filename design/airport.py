"""The airport, rarest of all lone places: terminal in two halves, tower, hangar, fuel store and aeroplanes, and the file in cities/place.

python -B tmoa-mods/cities/design/airport.py. Runway, apron, roads and car park are strips on the ground, as in landmarks.py.
"""
import math

from kit import full, rng
from landmarks import ASPHALT, LINE, PALE, PAVING, Sketch, bays, disc_cells, fence, kit, lamps, road, strip, upstairs
from lone import place
from rural_lib import *

HULL, STRIPE, SHEET = TF + 'white_concrete', TF + 'blue_concrete', IA + 'iron_sheetmetal'
YELLOW = 'tfmg:yellow_concrete'
AIR = 'air'
GLASSY = {**PALE, 'wall': 'smooth_quartz', 'wains': None, 'band': 'light_gray_concrete', 'post': 'tfmg:concrete', 'inner': 'white_concrete', 'floor': 'smooth_stone', 'door': 'create:framed_glass_door', 'idoor': 'birch_door',
          'color': 'blue', 'bed': 'blue', 'carpet': 'blue_carpet', 'counter': 'birch_planks', 'pane': 'light_blue_stained_glass_pane'}
ALONE = dict(tiers=['alone'], styles=['*'], zones=['*'], weight=0)
LIVERY = [{}] + [{full(STRIPE): full(f'tfmg:{c}_concrete')} for c in ('red', 'green', 'orange')]

# ---------------------------------------------------------------- terminal

FONT = {'A': '.##.|#..#|####|#..#|#..#', 'I': '###|.#.|.#.|.#.|###', 'R': '###.|#..#|###.|#.#.|#..#', 'P': '###.|#..#|###.|#...|#...', 'O': '.##.|#..#|#..#|#..#|.##.', 'T': '###|.#.|.#.|.#.|.#.'}


def sign(p, x, y, z, text):
    """Letters five high on the edge of the roof. Whoever stands before the house has the east on the left, so x counts down."""
    for c in text:
        rows = FONT[c].split('|')
        for k, row in enumerate(rows):
            for i, dot in enumerate(row):
                if dot == '#':
                    p.set(x - i, y + 4 - k, z, STRIPE)
        x -= len(rows[0]) + 2


def shell(west, doors, up=False):
    """One half of the building; the side where the halves meet has wide openings."""
    s = Sketch(46, 40, doors=() if up else doors, window='VVV')
    x = 45 if west else 0
    for z in range(3, 39):
        s.g[z][x] = '#'
    for z in (*range(6, 10), *range(20, 24)) if up else (*range(5, 15), *range(31, 36)):
        s.g[z][x] = 'O'
    return s


def terminal_west():
    """Departures: check-in under the open roof, security, and the gates towards the apron. Upstairs a restaurant with a view."""
    p = B(46, 18, 40, **GLASSY)
    p.most, p.swarm, extra = 3, 1, kit(p)
    s = shell(True, [(22, 2), (23, 2), (34, 2), (35, 2), (12, 39), (13, 39), (33, 39), (34, 39)])
    s.put(4, 5, 'm.m.m....p').put(4, 7, 'm.m.m')
    for x in (5, 14, 26, 35):
        s.put(x, 12, 'u@uu@u').put(x, 13, '.c..c.').put(x, 14, 'LL.L.L')
    s.put(16, 9, 'L..LL').put(30, 6, 'L.L').put(41, 4, 'p.p')
    s.box(1, 18, 12, 26, 'w..w..w...hh\nc..c..c.....\n............\n............\nGG...ctc...p\nGG...ctc....\n............\n............\nX.x...ss..KF', (6, 17))
    s.box(14, 18, 31, 26, None, *[(x, 17, 'o') for x in (17, 18, 19, 24, 25, 26)], *[(x, 27, 'o') for x in (17, 18, 19, 24, 25, 26)])
    for x in (15, 22, 29):
        s.put(x, 20, '^^').put(x, 24, 'tt')
    s.put(18, 21, 'L').put(25, 22, 'LL').put(27, 25, 'L')
    s.box(33, 18, 37, 26, 'q.q.q\n.....\n.....\nq.q.q\n.....\n.....\n.....\n.....\nv.v.v', (34, 17)).box(39, 18, 44, 26, 'q.q.q.\n......\n......\nq.q.q.\n......\n......\n......\n......\nv.v.v.', (40, 17))
    for x in (3, 9, 20, 26, 38):
        s.put(x, 30, 'mmmm').put(x, 32, 'mmmm')
    s.put(9, 36, 'u@u').put(30, 36, 'u@u').put(1, 29, 'p').put(24, 35, 'L.L').put(4, 35, 'x.L').put(39, 36, 'pC')
    s.put(18, 34, 'M.M').put(22, 37, 'Q')
    p.plan(1, 5, s.rows(), extra=extra)
    s = shell(True, (), up=True)
    s.blank(4, 4, 41, 15)
    s.put(1, 18, 'KnfKF.uuuu......').put(1, 20, 'uuuiuuu')
    for x in (3, 10, 17, 24, 31, 38):
        s.put(x, 24, 'ctc').put(x, 28, 'ctc')
        s.put(x, 34, 'ss.s').put(x, 36, 'e')
    s.put(26, 18, 'hh').put(1, 37, 'p').put(33, 18, 'M.M').put(38, 19, 'M..C').put(36, 21, 'S')
    p.plan(6, 4, s.rows(), extra=extra)
    upstairs(p, 43, 37)
    void = {(x, z) for x in range(4, 42) for z in range(4, 16)}
    p.rails(6, [c for c in {(x + dx, z + dz) for x, z in void for dx, dz in SIDES.values()} - void], 'iron_bars')
    roof(p)
    sign(p, 44, 12, 2, 'PORT')
    p.notice(20, 2, 1, 'north', 'DEPARTURES', 'All flights', 'cancelled')
    done(p, 'airport_terminal_west', category='civic', loot='airport', **ALONE)


def terminal_east():
    """Arrivals: baggage belts, cafe and shop, the police post; upstairs the people who ran the place."""
    p = B(46, 18, 40, **GLASSY)
    p.most, p.swarm, extra = 5, 1, kit(p)
    s = shell(False, [(11, 2), (12, 2), (22, 2), (23, 2), (12, 39), (13, 39), (33, 39), (34, 39)])
    s.put(3, 13, 'uu@uuu').put(4, 14, 'c').put(4, 5, 'm.m').put(17, 13, 'mmmm..mmmm').put(15, 7, 'L.L').put(2, 9, 'p')
    s.box(30, 3, 44, 15, 'KnfKF....tt..tt\n.........cc..cc\nuuiuuuu........\n...............\ntt..tt...tt..tt\ncc..cc...cc..cc\n...............\n%%%%%%o%%%%%%%%\ng.g.g...g.g.g.g\ng.g.g...g.g.g.g\n...............\ng.g.g...ui..g.g\n...............', (29, 6, 'o'), (29, 7, 'o'), (29, 13, 'o'), (29, 14, 'o'))
    s.g[17] = list('O' + '%' * 44 + '#')
    s.g[17][0] = '#'
    for x in (9, 10, 11, 18, 19, 20):
        s.g[17][x] = 'o'
    s.box(30, 18, 44, 26, 'w..w..J.J.%q.v.\nc..c......%....\n..........d....\nG.........%....\nG...uu@u..%%%%%\n....u.c...%B...\n..........%b...\nX.........d....\nx.x...S...%...q', (29, 20))
    s.box(30, 28, 44, 38, 'JJ.JJ.JJ.JJ..X.\n..............x\n...............\nJJ.JJ.JJ.JJ....\n...............\n...............\n...............\nX.x.........x.X\nXx............X\n...............\nX.X.........X..'.replace('X.X.........X..', '...............'), (29, 33))
    s.put(1, 36, 'p').put(25, 36, 'xX').put(26, 20, 'X')
    p.plan(1, 5, s.rows(), extra=extra)
    # two belts that go around, with what nobody fetched any more
    for z0 in (20, 28):
        for x in range(4, 25):
            for z in range(z0, z0 + 4):
                edge = x in (4, 24) or z in (z0, z0 + 3)
                p.set(x, 1, z, 'polished_blackstone_slab[type=bottom]' if edge else TF + 'light_gray_concrete')
                if not edge and (x * 5 + z) % 7 == 0:
                    p.set(x, 2, z, f'{CNF}cardboard_crate[facing=north]')
        for x in (8, 15, 20):
            p.set(x, 1, z0 + 1, f'{CNF}wooden_crate[facing=south]')
    s = shell(False, (), up=True)
    s.blank(1, 4, 26, 15)
    s.box(30, 3, 44, 10, 'p......TT..hhh.\n..cccccc......p\n..tttttt.......\n..cccccc.......\n...............\n...............\naa.....ss..KnfF\ne..............', (29, 7))
    s.box(30, 12, 44, 20, 'w..w..w..w..w.w\nc..c..c..c..c.c\n...............\n...............\nw..w..w..hh..hh\nc..c..c........\n...............\n...............\nGG.x.......C..p', (29, 18))
    s.box(30, 22, 44, 29, '&.&.&.&.%B.B..G\n&.&.&.&.%b.b..G\n........%......\n........d......\n&.&.&.&.%......\n&.&.&.&.%ss.e..\n........%......\n......w.%KnF..l', (29, 25))
    s.box(30, 31, 44, 38, 'w..hh..w..hh..p\nc......c.......\n...............\n....aa.....aa..\n....e......e...\n...............\n...............\nhhh....ss......', (29, 35))
    s.put(2, 20, 'p').put(4, 27, 'ss.ss').put(4, 29, 'e..e').put(14, 27, 'ss.ss').put(14, 29, 'e..e').put(4, 35, 'aa.aa').put(14, 35, 'aa.aa').put(24, 36, 'p')
    s.put(20, 18, 'uuiu').put(20, 20, '.j.j')
    p.plan(6, 4, s.rows(), extra=extra)
    upstairs(p, 26, 22)
    p.rails(6, [(x, z) for x in range(1, 28) for z in (3, 16)] + [(27, z) for z in range(4, 16)], 'iron_bars')
    roof(p)
    sign(p, 15, 12, 2, 'AIR')
    p.notice(20, 2, 1, 'north', 'ARRIVALS', 'Quarantine', 'Keep out')
    p.stocks.update({c: 'cafe' for c, b in p.cells.items() if split(b)[0] in ('minecraft:chest', 'minecraft:barrel') and c[1] == 1 and c[2] < 10})
    done(p, 'airport_terminal_east', category='civic', loot='airport', **ALONE)


def roof(p):
    """Flat, with a glass lantern over the hall and a canopy over the drive."""
    p.cover('flat', 0, 2, 45, 39, 10)
    p.fill(8, 10, 5, 38, 10, 14, AIR)
    p.ring(7, 11, 4, 39, 12, 15, 'light_blue_stained_glass')
    for x in range(7, 40, 8):
        for z in (4, 15):
            p.fill(x, 11, z, x, 12, z, 'tfmg:concrete')
    p.fill(7, 13, 4, 39, 13, 15, lambda x, y, z: 'light_gray_concrete' if (x - 7) % 8 == 0 or z in (4, 15) else 'glass')
    p.fill(0, 5, 0, 45, 5, 1, 'light_gray_concrete')
    for x in (2, 16, 30, 43):
        p.fill(x, 1, 0, x, 4, 0, 'tfmg:concrete')
    p.ac(10, 11, 24), p.ac(34, 11, 30), p.solar(18, 22, 28, 28, 11)
    lamps(p, 5, 6), lamps(p, 10, 6, z0=18)


# ---------------------------------------------------------------- tower and sheds

def control_tower():
    """A shaft with a ladder, two rooms for machines, and the glass room on top where somebody held out."""
    p = B(13, 38, 13, **{**GLASSY, 'wall': 'tfmg:concrete', 'band': None, 'pane': 'glass_pane', 'idoor': IA + 'metal_door', 'door': IA + 'metal_door'})
    p.most, extra = 2, kit(p)
    rows = lambda text, door: ['', '', '', '   +##D##+   ' if door else '   +##W##+   ', *[f'   {"#" if i % 2 else "W"}{r}{"#" if i % 2 else "W"}   ' for i, r in enumerate(text)], '   +#####+   ']
    p.plan(1, 8, rows(['.....', 'J...G', 'J...G', 'x....', '.....'], True), extra=extra)
    p.plan(9, 8, rows(['&.&.&', '.....', '.....', '&...&', '.....'], False), extra=extra)
    p.plan(17, 9, rows(['x.wC.', '..c..', '.....', 'J...J', '.....'], False), extra=extra)
    for x in range(2, 11):
        for z in range(2, 11):
            p.set(x, 25, z, 'light_gray_concrete')
    for x in range(13):
        for z in range(13):
            p.set(x, 26, z, 'light_gray_concrete')
    p.rails(27, [(x, z) for x in range(13) for z in range(13) if x in (0, 12) or z in (0, 12)], 'iron_bars')
    p.plan(27, 5, ['', ' +VVVVVVVVV+ ', ' Vu@uu@uu@.V ', ' V.c..c..c.V ', ' V@.......@V ', ' Vu.......uV ', ' V@.M.....@V ', ' Vu.......uV ', ' VQ.......xV ', ' V.........V ', ' VC...hh..pV ', ' +VVVD#VVVV+ '], extra=extra, floor='light_gray_concrete')
    p.ladder(6, 1, 8, 26, 'north')
    p.set(6, 27, 8, AIR)
    p.cover('flat', 1, 1, 11, 11, 32)
    p.fill(6, 33, 6, 6, 37, 6, 'iron_bars'), p.fill(5, 35, 6, 7, 35, 6, 'iron_bars')
    p.fill(3, 33, 3, 3, 35, 3, 'iron_bars')
    p.levels = {1, 9, 17, 27}
    p.notice(5, 2, 2, 'north', 'TOWER', 'Staff only')
    done(p, 'airport_tower', category='civic', loot='airport', **ALONE)


def arch(x, w=40, low=6, rise=9):
    return low + round(rise * math.sqrt(max(0, 1 - ((x - (w - 1) / 2) / (w / 2)) ** 2)))


def hangar():
    """A half barrel of sheet metal with its gates pushed open; along the walls whatever keeps aeroplanes flying."""
    w, d = 40, 36
    p = B(w, 18, d, **{**PALE, 'wall': 'tfmg:concrete', 'band': None, 'inner': 'light_gray_concrete', 'floor': 'smooth_stone', 'door': IA + 'metal_door', 'idoor': IA + 'metal_door', 'counter': 'polished_andesite', 'color': 'orange',
                         'wood': 'spruce', 'chest': 'spruce'})
    p.most, p.swarm, extra = 2, 1, kit(p)
    rows = [[' '] * w] + [['.'] * w for _ in range(d - 1)]
    for z in range(1, d):
        for x in range(w):
            if x in (0, w - 1) or z in (1, d - 1):
                rows[z][x] = '#'
    for x in range(6, w - 6):
        rows[1][x] = 'O'
    for x in (0, w - 1):
        for z in (1, d - 1):
            rows[z][x] = '+'

    def put(x, z, text):
        for i, r in enumerate(text.split('\n')):
            rows[z + i][x:x + len(r)] = r
    for z in (5, 10, 15, 20):
        put(1, z, 'JJ\nJJ\nJJ')
    put(1, 26, '2.J5\n....\n....'), put(1, 30, 'X.x..R\nXX....\n......')
    put(37, 4, 'X.\nXx\n..\n.x\nJJ\nJJ\nJJ\n..\nJJ\nJJ\nJJ')
    put(28, 26, '%%%d%%%%%%%'), put(28, 27, '%w..w...GG#')
    for z, r in zip(range(28, 35), ('%c..c.....', '%.........', '%.........', '%hh.ss..KF', '%.........', '%p......C.', '%.........')):
        put(28, z, r)
    put(20, 32, 'S')
    p.plan(1, 5, [''.join(r) for r in rows], extra=extra)
    p.fill(29, 5, 27, 38, 5, 34, 'light_gray_concrete')  # the office has a ceiling of its own
    for x in range(w):
        top, side = arch(x), min(arch(max(0, x - 1)), arch(min(w - 1, x + 1)))
        for z in range(1, d):
            p.fill(x, min(top, side + 1), z, x, top, z, SHEET if z % 6 else IA + 'rusted_metal_plate_block')
        for z in (1, d - 1):
            p.fill(x, 6, z, x, top, z, SHEET)
        if x in (0, w - 1):
            p.fill(x, 6, 1, x, top, d - 1, SHEET)
    p.fill(6, 1, 1, w - 7, 10, 1, AIR)
    for a, b in ((1, 6), (w - 7, w - 2)):
        p.fill(a, 1, 0, b, 10, 0, SHEET), p.fill(a, 5, 0, b, 5, 0, YELLOW)
    for z in range(2, d - 1, 3):
        for x in (12, 27):
            p.set(x, 0, z, YELLOW)
    for z in (8, 18, 28):
        for x in (13, 26):
            p.lamp(x, arch(x), z, 2)
    # an engine on its stand
    for x in range(30, 35):
        for y, z in ((1, 18), (3, 18), (2, 17), (2, 19)):
            p.set(x, y, z, SHEET)
        p.set(x, 2, 18, 'black_concrete' if x == 30 else 'tfmg:steel_block')
    done(p, 'airport_hangar', category='industrial', loot='hangar', **ALONE)


def fuel_store():
    """Three tanks, the pipes between them and a hut for the pump."""
    p = B(24, 10, 24, **{**PALE, 'wall': 'tfmg:concrete', 'inner': 'light_gray_concrete', 'floor': 'smooth_stone', 'idoor': IA + 'metal_door', 'door': IA + 'metal_door'})
    p.fill(0, 0, 0, 23, 0, 23, lambda x, y, z: YELLOW if x in (0, 23) or z in (0, 23) else 'tfmg:concrete')
    for cx, cz in ((6, 16), (17, 16), (17, 6)):
        r = 4.3
        cells = disc_cells(cx, cz, r)
        for x, z in cells:
            edge = any((x + dx, z + dz) not in cells for dx, dz in SIDES.values())
            p.set(x, 7, z, HULL)
            for y in range(1, 7):
                p.set(x, y, z, 'black_concrete' if not edge else STRIPE if y == 5 else HULL)
        p.ladder(cx, 1, cz - 5, 7, 'north')
        p.set(cx, 8, cz, IA + 'metal_vent')
    p.fill(6, 1, 10, 6, 1, 11, SHEET), p.fill(11, 1, 16, 12, 1, 16, SHEET), p.fill(17, 1, 11, 17, 1, 11, SHEET)
    p.plan(1, 4, [r.ljust(24) for r in (' ', ' +##D##+', ' W.....W', ' #.@u.J#', ' #.c..J#', ' W....R#', ' +#####+')], extra=kit(p))
    p.cover('flat', 1, 1, 7, 6, 5)
    p.notice(3, 2, 0, 'north', 'FUEL', 'No smoking')
    done(p, 'airport_fuel', category='industrial', loot='hangar', **ALONE)


# ---------------------------------------------------------------- aeroplanes, nose to the west

def hull(p, c=19, low=3):
    """The body and wings of the airliner with an empty cabin; low is the height of its belly."""
    f = low + 1
    for x in range(3, 41):
        p.fill(x, low, c - 2, x, low, c + 2, SHEET)
        for z in (c - 3, c + 3):
            p.fill(x, f, z, x, f + 3, z, HULL), p.set(x, f + 1, z, STRIPE)
        p.fill(x, f, c - 2, x, f, c + 2, TF + 'light_gray_concrete'), p.fill(x, f + 1, c - 2, x, f + 3, c + 2, AIR)
        p.fill(x, f + 4, c - 2, x, f + 4, c + 2, HULL)
        if 9 < x < 36 and x % 2:
            for z in (c - 3, c + 3):
                p.set(x, f + 2, z, 'light_blue_stained_glass')
    p.fill(2, f, c - 3, 2, f + 1, c + 3, HULL), p.fill(2, f + 2, c - 3, 2, f + 2, c + 3, 'black_stained_glass'), p.fill(2, f + 3, c - 2, 2, f + 3, c + 2, HULL)
    p.fill(1, f, c - 2, 1, f + 1, c + 2, HULL), p.fill(0, f, c - 1, 0, f + 1, c + 1, HULL)
    for z in (c - 3, c + 3):
        p.fill(3, f + 2, z, 4, f + 2, z, 'black_stained_glass')
    for x, y0, r in ((41, f, 2), (42, f + 1, 2), (43, f + 2, 1), (44, f + 3, 1), (45, f + 3, 0)):
        p.fill(x, y0, c - r, x, f + 4, c + r, HULL)
    for k in range(7):
        p.fill(min(45, 37 + k), f + 5 + k, c, min(45, 44 + k // 3), f + 5 + k, c, STRIPE)
    for k in range(1, 8):
        for z in (c - 1 - k, c + 1 + k):
            p.fill(40 + k // 2, f + 3, z, min(45, 44 + k // 3), f + 3, z, HULL)
    for k in range(1, 17):
        for z in (c - 3 - k, c + 3 + k):
            p.fill(15 + round(k * .6), f, z, 25 + round(k * .25), f, z, HULL)
            if k == 16:
                p.fill(26, f + 1, z, 29, f + 1, z, STRIPE)
    # the cabin: cockpit, galley, seats two and two, washrooms
    for x in (6, 35, 39):
        p.fill(x, f + 1, c - 2, x, f + 3, c + 2, HULL)
        if x < 39:
            p.fill(x, f + 1, c, x, f + 2, c, AIR)
    p.fill(3, f + 1, c - 2, 3, f + 1, c + 2, 'black_concrete'), p.fill(40, f + 1, c - 2, 40, f + 3, c + 2, SHEET)
    for z in (c - 1, c + 1):
        p.set(4, f + 1, z, f'{CNF}chair[facing=west,color=black]')
    p.set(10, f + 1, c - 2, f'{RF}white_kitchen_drawer[facing=north,open=false]'), p.set(9, f + 1, c - 2, f'{RF}white_kitchen_sink[facing=north]')
    p.set(8, f + 1, c - 2, 'chest[facing=south,type=single]')
    for x in range(12, 34, 2):
        for z in (c - 2, c - 1, c + 1, c + 2):
            p.set(x, f + 1, z, f'{RF}blue_sofa[facing=east,shape=default]')
        for z in (c - 2, c + 2):
            p.set(x, f + 3, z, TF + 'white_concrete_slab[type=top]'), p.set(x + 1, f + 3, z, TF + 'white_concrete_slab[type=top]')
    for x, z in ((15, c), (21, c + 1), (25, c), (29, c - 1), (31, c)):
        p.set(x, f + 1, z, f'{CNF}cardboard_crate[facing=west]') if z != c else p.set(x, f + 1, z, 'blue_carpet')
    for z, side in ((c - 2, 'north'), (c + 2, 'south')):
        p.set(37, f + 1, z, f'{RF}white_toilet[facing={side}]')
    p.fill(8, f + 1, c + 3, 8, f + 2, c + 3, AIR)
    p.levels = {f + 1}


def engine(p, x, z, y=1):
    for a in range(x, x + 6):
        p.fill(a, y, z - 1, a, y + 2, z + 1, TF + 'light_gray_concrete')
    p.set(x, y + 1, z, 'black_concrete'), p.set(x + 5, y + 1, z, 'black_concrete')
    for q in (z - 1, z + 1):
        for yy in (y, y + 2):
            p.cells.pop((x + 5, yy, q), None)


def airliner():
    """Parked at the gate, the stairs still at its door."""
    p = B(46, 16, 39, color='blue')
    hull(p)
    for z in (10, 28):
        engine(p, 16, z)
    p.set(5, 2, 19, 'iron_bars'), p.set(5, 1, 19, 'black_concrete')
    for z in (17, 21):
        p.set(23, 2, z, 'tfmg:steel_block'), p.fill(22, 1, z, 24, 1, z, 'black_concrete')
    for i in range(4):  # the stairs on wheels
        y = 4 - i
        p.set(8, y, 23 + i, 'tfmg:concrete_stairs[facing=north,half=bottom]')
        p.fill(8, 1, 23 + i, 8, y - 1, 23 + i, SHEET) if y > 1 else None
        for x in (7, 9):
            p.fill(x, max(1, y - 1), 23 + i, x, y + 1, 23 + i, 'iron_bars')
    done(p, 'airliner', category='industrial', loot='airport', rubble=['i_architecture:iron_sheetmetal', 'tfmg:white_concrete', 'minecraft:light_gray_concrete'], ruin=0, variants=LIVERY, **ALONE)


def airliner_wreck():
    """The same machine on its belly across the runway: torn in two behind the wings, burnt, one wing gone."""
    p, r = B(46, 14, 39, color='blue'), rng('wreck')
    hull(p, low=1)
    p.most, p.swarm = 1, 1
    for z in range(0, 10):
        for x in range(14, 32):
            p.cells.pop((x, 2, z), None), p.cells.pop((x, 3, z), None)
    for c in [c for c in p.cells if 24 <= c[0] <= 29 and 16 <= c[2] <= 22]:
        p.cells.pop(c)
    st = 'tfmg:concrete_stairs[facing={},half=bottom]'
    for z in (18, 19, 20):  # earth and metal pushed up between the halves
        p.set(24, 1, z, SHEET), p.set(24, 2, z, st.format('west')), p.set(25, 1, z, st.format('west')), p.set(28, 1, z, st.format('east')), p.set(29, 1, z, SHEET), p.set(29, 2, z, st.format('east'))
    for (x, y, z), b in list(p.cells.items()):
        if b.startswith((full(HULL), full(STRIPE), 'minecraft:light_blue', full(TF + 'light_gray_concrete'))) and '[' not in b:
            near = max(0, 1 - abs(x - 26.5) / 14) + (.25 if z < 19 else 0)
            roll = r.random()
            if roll < near * .75:
                p.set(x, y, z, r.choice((TF + 'black_concrete', 'blackstone', 'gray_concrete')))
            if y > 5 and r.random() < near * .3 or y > 11 and r.random() < .5:
                p.cells.pop((x, y, z))
    for x, z in ((33, 5), (36, 8), (30, 3), (12, 7)):  # what is left of the wing and an engine
        p.fill(x, 1, z, x + 1 + x % 2, 1, z + 1, HULL if x % 3 else TF + 'black_concrete')
    engine(p, 35, 32), engine(p, 9, 29)
    for x, z in ((24, 14), (31, 25), (38, 27), (20, 12), (34, 13)):
        p.set(x, 1, z, f'{CNF}cardboard_crate[facing=north]')
    p.set(37, 3, 19, 'spawner')
    done(p, 'airliner_wreck', category='industrial', loot='airport', rubble=['i_architecture:iron_sheetmetal', 'tfmg:black_concrete', 'minecraft:gray_concrete'], ruin=0, variants=LIVERY, **ALONE)


def small_plane():
    """High wings, two seats, one propeller."""
    p, c = B(12, 6, 13, color='gray'), 6
    p.fill(1, 1, c - 1, 6, 1, c + 1, HULL), p.fill(1, 2, c - 1, 2, 2, c + 1, HULL), p.fill(6, 2, c - 1, 6, 2, c + 1, HULL)
    for x in (2, 5):
        for z in (c - 1, c + 1):
            p.set(x, 1, z, 'black_concrete')
    for z in (c - 1, c + 1):
        p.fill(3, 2, z, 5, 2, z, 'light_blue_stained_glass'), p.set(1, 2, z, STRIPE)
    p.set(3, 2, c, 'black_stained_glass'), p.set(4, 2, c, f'{CNF}chair[facing=west,color=black]'), p.set(5, 2, c, 'chest[facing=west,type=single]')
    for z in range(13):
        p.fill(3, 3, z, 5, 3, z, STRIPE if z in (0, 12) else HULL)
    p.fill(7, 2, c, 11, 2, c, HULL), p.fill(10, 3, c, 11, 4, c, STRIPE), p.set(11, 5, c, STRIPE)
    p.fill(10, 2, c - 2, 11, 2, c + 2, HULL)
    p.fill(0, 1, c, 0, 3, c, 'iron_bars'), p.set(0, 2, c, 'black_concrete')
    p.finish()
    building('small_plane', p, category='industrial', loot='airport', rubble=['i_architecture:iron_sheetmetal', 'tfmg:white_concrete'], ruin=0, variants=LIVERY, **ALONE)


# ---------------------------------------------------------------- the place

DIGITS = {'0': '###|#.#|#.#|#.#|###', '9': '###|#.#|###|..#|###', '2': '###|..#|###|#..|###', '7': '###|..#|..#|..#|..#'}


def number(x, z, text, west):
    """Runway numbers, read by whoever lands from that side; every dot is two blocks wide."""
    out = []
    for k, c in enumerate(text):
        for row, line in enumerate(DIGITS[c].split('|')):
            for col, dot in enumerate(line):
                if dot == '#':
                    u, v = (4 - row) * 2, (k * 4 + col) * 2
                    out.append(strip(x + (u if west else 8 - u), z + (v if west else 12 - v), 2, 2, LINE, wear=.1))
    return out


def airport():
    W, D = 448, 224
    tar, concrete = ['tfmg:asphalt', 'minecraft:gray_concrete', 'tfmg:asphalt'], ['tfmg:concrete', 'tfmg:concrete', 'minecraft:light_gray_concrete', 'minecraft:stone']
    grounds = [
        # the way in, the car park and the drive before the doors
        strip(184, 6, 78, 36, ASPHALT, wear=.02), *road(220, -48, 9, 92), strip(120, 42, 212, 7, ASPHALT, wear=.02), strip(120, 45, 212, 1, LINE, every=[4, 5], wear=.35),
        strip(170, 49, 108, 2, PAVING, wear=.02),
        # apron, two links, taxiway and runway
        strip(56, 90, 386, 60, concrete, wear=.02), strip(100, 150, 15, 36, tar, wear=.02), strip(360, 150, 15, 36, tar, wear=.02), strip(14, 156, 420, 15, tar, wear=.02), strip(8, 186, 432, 25, tar, wear=.015),
        strip(60, 146, 378, 1, YELLOW, wear=.2), strip(14, 163, 420, 1, YELLOW, wear=.2), strip(107, 146, 1, 50, YELLOW, wear=.2), strip(367, 146, 1, 50, YELLOW, wear=.2),
        strip(220, 92, 1, 54, YELLOW, wear=.15), strip(262, 92, 1, 54, YELLOW, wear=.15), strip(314, 92, 1, 54, YELLOW, wear=.2), strip(358, 92, 1, 54, YELLOW, wear=.2), strip(402, 92, 1, 54, YELLOW, wear=.2),
        strip(40, 198, 368, 1, LINE, every=[12, 8], wear=.15), strip(8, 187, 432, 1, LINE, wear=.15), strip(8, 209, 432, 1, LINE, wear=.15),
        *[strip(x, z, 14, 2, LINE, wear=.1) for x in (12, 422) for z in (190, 193, 196, 200, 203, 206)], *number(30, 191, '09', True), *number(408, 191, '27', False),
        strip(8, 185, 432, 1, 'minecraft:redstone_lamp', every=[1, 11], wear=.2), strip(8, 211, 432, 1, 'minecraft:redstone_lamp', every=[1, 11], wear=.2),
        # where the wreck slid to its end
        strip(362, 194, 60, 3, ['minecraft:coarse_dirt', 'minecraft:gravel', 'tfmg:black_concrete'], wear=.35), strip(350, 200, 40, 2, ['minecraft:coarse_dirt', 'tfmg:black_concrete'], wear=.45)]
    cars = [strip(x, z, 1, 6, LINE, wear=.25) for z in (7, 16, 25, 35) for x in [*range(186, 219, 4), *range(230, 261, 4)]]
    parked = [('car_sedan', 187, 7), ('car_hatchback', 199, 7), ('car_van', 211, 16), ('car_sedan', 235, 7), ('car_burnt', 247, 16), ('car_pickup', 191, 25), ('car_taxi', 239, 25), ('car_hatchback', 255, 35), ('car_sedan', 203, 35)]
    place('airport', 6, ['temperate', 'taiga', 'savanna'], squares='airport', slope=24, grade=.4, belt=60, water=.15, away=160, size=[W, D], threat=10, ruin=.35, spawners=.7, loot=.25, empty_containers=.3,
          strips=[*grounds, *cars, *fence(2, 2, W - 4, D - 4, (220, 9))],
          pieces=[{'building': 'airport_terminal_west', 'x': 178, 'z': 50}, {'building': 'airport_terminal_east', 'x': 224, 'z': 50}, {'building': 'airport_tower', 'x': 282, 'z': 58},
                  *[{'building': 'airport_hangar', 'x': x, 'z': 54, 'turn': 2} for x in (300, 344, 388)], {'building': 'small_fire_station', 'x': 132, 'z': 66, 'turn': 2},
                  {'building': 'airport_fuel', 'x': 84, 'z': 64}, {'building': 'guard_post', 'x': 231, 'z': 3},
                  {'building': 'airliner', 'x': 201, 'z': 94, 'turn': 1}, {'building': 'airliner_wreck', 'x': 322, 'z': 176},
                  {'building': 'small_plane', 'x': 314, 'z': 68, 'turn': 3}, {'building': 'small_plane', 'x': 352, 'z': 104, 'turn': 1}, {'building': 'small_plane', 'x': 396, 'z': 110, 'turn': 2},
                  {'building': 'prop_truck_tanker', 'x': 250, 'z': 110}, {'building': 'prop_truck_bus', 'x': 196, 'z': 42},
                  *[{'building': 'prop_' + n, 'x': x, 'z': z, 'turn': 1 + 2 * (x % 3 == 0)} for n, x, z in parked]])


def make():
    terminal_west(), terminal_east(), control_tower(), hangar(), fuel_store()
    airliner(), airliner_wreck(), small_plane(), airport()


if __name__ == '__main__':
    make()
