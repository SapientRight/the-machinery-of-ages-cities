"""Large city large_dune: sail tower, twisting tower, terraced hotel, pale flats behind screens, town houses, villa."""
import math

from metropolis_lakeshore import avenue_house
from metropolis_rows import *
from metropolis_tower import Design, helipad, plates, spire

INFO = dict(tiers=['large'], styles=['large_dune'])
WHITE, GRAY, LIGHT, CON = T + 'white_concrete', T + 'gray_concrete', T + 'light_gray_concrete', T + 'concrete'
SAND, SANDS, BLUE = M + 'smooth_sandstone', M + 'cut_sandstone', M + 'light_blue_stained_glass'
STEEL = [CON, M + 'smooth_sandstone', M + 'cobblestone', M + 'sandstone']
DESERT = [M + 'sandstone', CON, M + 'cut_sandstone', M + 'white_concrete']


# ---------------------------------------------------------------- sail tower, 24 x 22

def sail():
    def skin(x, y, z, side, u):
        if y == 0:
            return WHITE
        return LIGHT if u % 4 == 2 and side in ('west', 'east') else M + 'cyan_stained_glass' if y == 3 else BLUE

    def relief(x, y, z, side, u):
        if side == 'corner':
            return WHITE
        if side in ('west', 'east'):
            return WHITE if z in (1, 20) or y == 0 and z % 2 else None
        return WHITE if u in (1, 22) else slab(WHITE, 'top') if y == 0 else None

    d = Design(24, 22, 'A', (2, 2), rect(1, 1, 22, 20), skin, relief, corewall=M + 'white_concrete', wood='birch', soft='light_blue', soft2='white')
    base = d.base('sail', lambda x, y, z, side, u: WHITE if y in (0, 7) or u % 6 == 2 else BLUE, lambda x, y, z, side, u: WHITE if side == 'corner' or u in (1, 22) else None, canopy=WHITE)
    floors = [d.storey(t, f'sail{i}', **pal) for i, (t, pal) in enumerate(((plates.HOTEL_A, {}), (plates.OFFICE_A1, dict(soft='cyan')), (plates.HOTEL_A2, dict(soft='orange', live=M + 'cyan_wool'))))]
    H = 40
    span = lambda y: 11.6 * math.sqrt(max(0, 1 - (y / (H + .5)) ** 2))

    def deco(p, y):
        # two curved screens, one per front, tied together by beams
        for yy in range(H):
            s = span(yy)
            for z in (0, 21):
                for x in range(24):
                    dist = abs(x - 11.5)
                    if dist <= s:
                        rim = dist > s - 1.6 or yy + 1 >= H or abs(x - 11.5) > span(yy + 1)
                        inner = 1 if z == 0 else 20
                        if rim:
                            p.set(x, yy, z, WHITE)
                        elif yy > 3:
                            p.put(x, yy, inner, WHITE if yy % 8 == 0 or x in (8, 15) else BLUE)
            if yy % 8 == 7 and yy > 8:
                for x in range(24):
                    if s - 1.6 < abs(x - 11.5) <= s:
                        for z in range(1, 21):
                            p.put(x, yy, z, WHITE)
        helipad(p, 11, y + 6, 10, 5)
        for x, z in ((8, 8), (14, 8), (8, 13), (14, 13)):
            p.fill(x, y + 5, z, x, y + 5, z, WHITE)

    m = [rect(1 + k, 2, 22 - k, 19) for k in (0, 1, 1, 2, 3, 4)]
    kinds = ('lounge', 'desks', 'dining', 'desks', 'club', 'plant')
    roof = d.crown([(a, k, skin, None) for a, k in zip(m, kinds)], 16, deco=deco, seed='sailtop', parapet=WHITE)
    build('large_dune_sail', base, floors, roof, category='office', zones=['core'], weight=12, max=1, min_development=.55, min_floors=20, max_floors=min(36, (LIMIT - base.h - roof.h) // 4),
          variants=[{}, {M + 'light_blue_stained_glass': M + 'blue_stained_glass'}, {M + 'light_blue_stained_glass': M + 'white_stained_glass'}], rubble=STEEL, **INFO)


# ---------------------------------------------------------------- twisting tower, 28 x 28; four storeys make a quarter turn

def turned(angle, r=10.4, p=5):
    c, s, out = math.cos(math.radians(angle)), math.sin(math.radians(angle)), set()
    for x, z in rect(1, 1, 26, 26):
        a, b = x - 13.5, z - 13.5
        u, v = a * c + b * s, b * c - a * s
        if abs(u / r) ** p + abs(v / r) ** p <= 1:
            out.add((x, z))
    return out


def widen(text, at, size=26):
    """Plate plan carried on to the facade: walls run on outwards, rooms grow with them."""
    rows = text.removeprefix('\n').removesuffix('\n').split('\n')
    w = max(map(len, rows))
    rows, (ox, oz), out = [r.ljust(w) for r in rows], at, []
    for z in range(1, size + 1):
        row = ''
        for x in range(1, size + 1):
            a, b = min(max(x - ox, 0), w - 1), min(max(z - oz, 0), len(rows) - 1)
            c = rows[b][a]
            row += c if (a, b) == (x - ox, z - oz) or c in '+G ~' else '.'
        out.append(row)
    return '\n'.join(out)


def twist():
    def skin(x, y, z, side, u):
        return WHITE if y == 0 else BLUE if y != 1 else M + 'white_stained_glass'

    relief = lambda x, y, z, side, u: WHITE if y == 0 else None
    at = (6, 5)
    d = Design(28, 28, 'C', at, turned(0), skin, None, corewall=M + 'white_concrete', wood='birch', soft='white', soft2='cyan')
    d.at, d.iw, d.id = (1, 1), 26, 26
    d.lobby_text, d.mezz_text = widen(d.lobby_text, at), widen(d.mezz_text, at)
    base = d.base('twist', lambda x, y, z, side, u: WHITE if y in (0, 7) or u % 5 == 2 else BLUE, None, canopy=None, doors=2)
    # part n takes floors[n % 4], so it is turned by n steps
    floors = [d.storey(widen(text, at), f'twist{i}', mask=turned(22.5 * i), relief=relief, **pal) for i, (text, pal) in enumerate((
        (plates.HOME_C1, dict(live=M + 'birch_planks')), (plates.OFFICE_C1, {}), (plates.HOTEL_C, dict(soft='orange', live=M + 'cyan_wool')), (plates.OFFICE_C2, dict(soft='blue'))))]

    # shelves in the pockets behind the furniture along the bent facade
    for p, y, cells in ((base, 1, ((5, 20), (5, 21))), (base, 5, ((22, 20), (22, 21))), (floors[3], 1, ((19, 3), (19, 4)))):
        for x, z in cells:
            p.put(x, y, z, M + 'bookshelf')

    def deco(p, y):
        for k in range(18):
            ring = edge(turned(11.25 * k, 9.4 - k * .35, 4))
            for x, z in ring:
                if y + 1 + k < p.h and (math.atan2(z - 13.5, x - 13.5) * 4 / math.pi + 100) % 1 < .55:
                    p.put(x, y + 1 + k, z, WHITE)
        p.unit(9, y + 5, 12, 4, 2)

    roof = d.crown([(turned(0, 10.4), 'lounge', skin, relief), (turned(22.5, 9.9), 'plant', skin, relief)], 20, deco=deco, seed='twisttop', parapet=WHITE)
    build('large_dune_twist', base, floors, roof, category='office', zones=['core', 'mid'], weight=10, max=2, min_development=.5, min_floors=16, max_floors=35,
          variants=[{}, {M + 'light_blue_stained_glass': M + 'cyan_stained_glass'}, {M + 'light_blue_stained_glass': M + 'gray_stained_glass'}], rubble=STEEL, **INFO)


# ---------------------------------------------------------------- terraced hotel, 20 x 22

def hotel():
    def skin(x, y, z, side, u):
        if y == 0:
            return SAND
        if side in ('west', 'east'):
            return SAND if u % 4 != 1 else M + 'gray_stained_glass'
        return SANDS if u % 6 in (0, 1) else M + 'gray_stained_glass'

    def relief(x, y, z, side, u):
        if side in ('north', 'south'):
            if u % 6 in (0, 1):
                return SANDS
            return WHITE if y == 0 else f'{C}framed_glass_trapdoor[facing={OPP[side]},half=bottom,open=true]' if y == 1 else None
        return SAND if side == 'corner' or z % 4 == 3 else None

    d = Design(20, 22, 'C', (2, 2), rect(1, 1, 18, 20), skin, relief, corewall=M + 'white_concrete', wood='jungle', soft='orange', soft2='white')
    base = d.base('duneh', lambda x, y, z, side, u: SANDS if u % 6 in (0, 1) or y in (0, 7) else M + 'light_gray_stained_glass', lambda x, y, z, side, u: SANDS if u % 6 in (0, 1) else None, canopy=WHITE, doors=2)
    floors = [d.storey(t, f'duneh{i}', **pal) for i, (t, pal) in enumerate(((plates.HOTEL_C, dict(live=M + 'jungle_planks')), (plates.HOTEL_C2, dict(soft='red', live=M + 'acacia_planks')), (plates.HOME_C1, dict(soft='cyan'))))]
    a, b, c = rect(1, 3, 18, 20), rect(2, 4, 17, 18), rect(3, 5, 16, 17)

    def deco(p, y):
        # pool terrace, palms in tubs, three arches over the top
        for x, z in ((3, 2), (16, 2)):
            p.put(x, 1, z, M + 'potted_bamboo')
        for k, (x0, x1) in enumerate(((3, 16), (3, 16), (3, 16))):
            z = 6 + 5 * k
            for x in range(x0, x1 + 1):
                h = int(8 * math.sqrt(max(0, 1 - ((x - 9.5) / 6.9) ** 2)))
                for yy in range(max(0, h - 2), h + 1):
                    p.put(x, min(p.h - 1, y + 1 + yy), z, SAND)
        p.antenna(9, y + 10, 11, 5)

    roof = d.crown([(a, 'lounge', skin, None), (b, 'dining', skin, None), (c, 'plant', skin, None)], 15, deco=deco, seed='dunehtop', parapet=SAND)
    build('large_dune_hotel', base, floors, roof, category='residential', zones=['core', 'mid'], weight=12, max=4, min_development=.3, min_floors=9, max_floors=26,
          variants=[{}, {SAND: WHITE, SANDS: LIGHT}, {SAND: M + 'white_terracotta', SANDS: M + 'smooth_quartz'}], rubble=STEEL, **INFO)


# ---------------------------------------------------------------- pale flats with screens, 18 x 21

def palms():
    wall = M + 'white_terracotta'

    def skin(x, y, z, side, u):
        if side in ('west', 'east'):
            return sidewall(z, y, 21, SAND if side == 'east' else wall, (7, 13), (10, 11, 12), (2, 5), T + 'orange_concrete')
        if y == 0:
            return WHITE
        return SAND if u in (0, 6, 11, 17) else M + 'light_blue_stained_glass' if u in (7, 8, 9, 10) and side == 'north' else M + 'gray_stained_glass' if u % 5 in (1, 3) or side == 'north' else wall

    def relief(x, y, z, side, u):
        if side == 'north':
            return WHITE if u in (0, 6, 11, 17) else slab(WHITE, 'top') if y == 0 and 6 < u < 11 else None
        return slab(M + 'smooth_quartz', 'top') if side == 'south' and u in (4, 13) and y == 1 else None

    def balconies(p, i):
        for x0, x1, door in ((1, 5, 3), (12, 16, 13)):
            balcony(p, x0, x1, 0, (door,), rail='glass', floor=WHITE)
            screen = (x0, x0 + 1) if i else (x1 - 1, x1)
            for x in screen:
                p.fill(x, 2, 0, x, 3, 0, M + 'jungle_trapdoor[facing=south,half=bottom,open=true]')

    def crown(p):
        p.unit(2, 1, 13, 4, 2)
        for x, z in ((12, 13), (14, 13), (12, 15), (14, 15)):
            p.fill(x, 1, z, x + 1, 2, z, M + 'white_concrete')
        for x in range(2, 16):
            for z in (2, 4):
                p.set(x, 4, z, slab(M + 'jungle')) if x % 2 == 0 else None
        for x in (2, 7, 15):
            p.fill(x, 1, 2, x, 3, 2, WHITE)
        p.fill(2, 4, 3, 15, 4, 3, WHITE)
        p.put(4, 1, 3, F + 'deck_chair[facing=north,color=orange]')
        p.put(6, 1, 3, F + 'deck_chair[facing=north,color=white]')

    lobby = lambda x, y, z, side, u: skin(x, y, z, side, u) if side != 'north' else SAND if u in (0, 6, 7, 9, 10, 11, 17) or y == 0 else M + 'light_gray_stained_glass'
    avenue_house('large_dune_apartments', skin, relief, lobby, [dict(soft='orange', wood='jungle'), dict(soft='white', soft2='orange', wood='jungle'), dict(soft='cyan', live=M + 'jungle_planks'), WHITE, SAND], balconies, crown, 'dunea',
                 zones=['core', 'mid'], weight=20, min_development=0, min_floors=4, max_floors=12, variants=[{}, {M + 'white_terracotta': M + 'yellow_terracotta', **swap(orange='brown')}, {SAND: M + 'terracotta', **swap(orange='cyan')}, {SAND: T + 'white_concrete', M + 'white_terracotta': M + 'light_gray_terracotta'}],
                 rubble=DESERT, **INFO)


# ---------------------------------------------------------------- narrow town house, 10 x 18

def town_house():
    w, d, mask, well = 10, 18, rect(0, 1, 9, 16), (8, 5)
    wall = M + 'white_terracotta'

    def skin(x, y, z, side, u):
        if side in ('west', 'east'):
            return sidewall(z, y, d, wall if side == 'west' else SAND, (5, 11), (9, 10) if side == 'west' else (), (12, 14), T + 'cyan_concrete')
        if side == 'south':
            return SAND if y == 0 else M + 'gray_stained_glass_pane' if u in (2, 3, 6, 7) and y > 1 else wall
        return SAND if y == 0 or u in (0, 5, 9) else M + 'gray_stained_glass' if u in (1, 2, 3, 4) or y > 1 else wall

    def relief(x, y, z, side, u):
        if side != 'north':
            return None
        if u in (0, 5, 9):
            return SAND
        return WHITE if y == 0 else SAND if y == 3 and u < 5 else M + 'acacia_trapdoor[facing=south,half=bottom,open=true]' if u > 5 else None

    front = lambda x, y, z, side, u: skin(x, y, z, side, u) if side != 'north' else SANDS if u in (0, 6, 9) or y == 0 else M + 'light_gray_stained_glass'
    base = storey(EATERY, w, d, mask, front, 'duneh0', well, wood='acacia', soft='orange', counter=SAND)
    entry(base, (4,), 1)
    entry(base, (7,), 1, kind=M + 'acacia_door')
    entry(base, (6,), 16, 'south', kind=M + 'iron_door', open_=1)
    for x in range(0, 10):
        base.put(x, 3, 0, SAND if x in (0, 5, 9) else slab(T + 'orange_concrete', 'top'))
    for x in (0, 5, 9):
        base.fill(x, 0, 0, x, 3, 0, SAND)
    floors = [storey(HOME_TWO, w, d, mask, skin, 'duneh1', well, relief=relief, below=4, soft='orange', wood='acacia', live=M + 'acacia_planks'), storey(HOME_ONE, w, d, mask, skin, 'duneh2', well, relief=relief, below=4, soft='cyan', wood='jungle', live=M + 'jungle_planks')]
    for f in floors:
        f.rooms[0] |= {(2, 0), (3, 0)}
        for x in range(1, 5):
            f.set(x, 1, 0, f'{C}framed_glass_trapdoor[facing=south,half=bottom,open=true]')
        f.fill(4, 1, 1, 4, 2, 1, None)
        f.door(4, 1, 1, 'south', A + 'folding_metal_door', open_=True)
    roof = flat_roof(w, d, mask, well, h=7, parapet=wall, house=SAND)
    for x in range(1, 5):
        for z in range(11, 15):
            if x in (1, 4) and z in (11, 14):
                roof.fill(x, 1, z, x, 2, z, M + 'stripped_acacia_log')
            roof.set(x, 3, z, M + ('white' if z % 2 else 'orange') + '_wool')
    roof.set(2, 1, 12, F + 'oak_table[legs=wood]')
    roof.set(3, 1, 12, R + 'acacia_chair[facing=east,tucked=false]')
    roof.unit(1, 1, 3, 3, 2)
    roof.dish(5, 1, 14)
    build('large_dune_townhouse', base, floors, roof, category='residential', zones=['core', 'mid', 'edge'], weight=20, min_development=0, min_floors=1, max_floors=5,
          variants=[{}, {SAND: WHITE}, {M + 'white_terracotta': M + 'orange_terracotta'}, {M + 'white_terracotta': M + 'yellow_terracotta', **swap(cyan='brown')}], rubble=DESERT, **INFO)


# ---------------------------------------------------------------- villa with a pool, 22 x 20

VILLA_LOW = """
SSSS.p+HPH.fh+....
.cc...+.C...h+..**
......+......d..**
V...L.++++++++..**
......:.........**
CTTTTC+++d++++..**
CTTTTC+x.....+..**
......+i.&x..+....
KKkKO.++++++++d+++
F.....:..w.t+...R.
i..KKK+..q.o+nBb..
"""
VILLA_HIGH = """
R..R.h+.Uu.w+j...h
...n..+....t+bB.**
bB....d.....+...**
+++d++++++++++d.**
................**
++++d+++++d++++.**
SS...V+mM..PH+..**
S.c...+mM.l.C+....
......+......+....
..hh..+R.g..R+W.W.
p..L..+R.%..$+p..a
"""


def villa():
    w, d, mask, well = 22, 20, rect(1, 6, 20, 18), (19, 8)

    def skin(x, y, z, side, u):
        if y == 0:
            return LIGHT
        if side == 'north':
            return M + 'jungle_planks' if u in (8, 15) or 16 <= u < 20 and y == 3 else BLUE if u not in (1, 20) else WHITE
        if side == 'south':
            return M + 'gray_stained_glass' if u % 5 in (2, 3) and y > 1 else WHITE
        return M + 'light_gray_stained_glass' if z in (9, 10, 15) and y in (2, 3) else WHITE if z < 12 else SAND

    def part(text, seed, below, up=True):
        s = Sheet(w, d).put(2, 7, text)
        s.wells.append((19, 8, -1, 1))
        return level(s, mask, skin, seed, below=below, up=up, soft='white', soft2='orange', wood='jungle', live=M + 'polished_diorite', bed=M + 'jungle_planks')

    base = part(VILLA_LOW, 'villa0', None)
    entry(base, (17, 18), 6)
    # garden: wall with gate, pool, terrace, palms, car port
    for x in range(22):
        for z in range(20):
            if base.get(x, 0, z) is None:
                base.set(x, 0, z, M + 'smooth_stone' if x > 14 or z == 5 or x in (0, 21) or z > 18 else M + 'sand' if (x + z) % 5 else M + 'coarse_dirt')
    for x, z in rect(2, 1, 9, 3):
        base.set(x, 0, z, M + 'light_blue_terracotta')
    for x, z in edge(rect(1, 0, 10, 4)):
        base.set(x, 0, z, WHITE)
        base.put(x, 1, z, slab(WHITE)) if z else None
    base.rooms[0] |= rect(11, 1, 20, 5) | {(x, 5) for x in range(1, 21)}
    for x in range(22):
        if x not in (16, 17, 18, 19):
            base.fill(x, 1, 0, x, 2, 0, WHITE if x % 4 else SAND)
    for z in range(1, 20):
        for x in (0, 21):
            base.fill(x, 1, z, x, 2, z, WHITE if z % 4 else SAND)
    for x in (15, 20):
        base.fill(x, 1, 0, x, 3, 0, SAND)
        base.set(x, 3, 5, WHITE)
    for x in (12, 13):
        base.set(x, 1, 2, F + 'deck_chair[facing=west,color=white]') if x == 12 else base.set(x, 1, 3, M + 'potted_cactus')
    base.fill(11, 1, 4, 11, 3, 4, M + 'jungle_log')
    for x, z in ((10, 4), (12, 4), (11, 3), (11, 5)):
        base.set(x, 3, z, M + 'jungle_leaves[persistent=true]')
    up = part(VILLA_HIGH, 'villa1', 4)
    for x in range(1, 16):
        balcony(up, x, x, 5, (4,) if x == 4 else (12,) if x == 12 else (), floor=WHITE)
    for x in range(16, 21):
        up.set(x, 0, 5, WHITE)
        up.fill(x, 1, 5, x, 3, 5, M + 'jungle_trapdoor[facing=south,half=bottom,open=true]') if x % 2 == 0 else None
    roof = flat_roof(w, d, mask, well, h=6, parapet=WHITE, house=SAND, door='west')
    for x in range(1, 21):
        roof.set(x, 0, 5, slab(WHITE, 'top'))
    for x in (3, 7):
        for z in (13, 16):
            roof.fill(x, 1, z, x + 2, 1, z, slab(M + 'polished_blackstone'))
            roof.fill(x, 1, z + 1, x + 2, 1, z + 1, st(M + 'polished_blackstone', 'south'))
    roof.unit(12, 1, 14, 3, 2)
    for x in range(3, 13):
        for z in (7, 11):
            roof.set(x, 3, z, M + 'jungle_planks')
        if x % 2:
            for z in range(8, 11):
                roof.set(x, 3, z, slab(M + 'jungle'))
    for x in (3, 12):
        for z in (7, 11):
            roof.fill(x, 1, z, x, 2, z, M + 'jungle_fence')
    roof.set(6, 1, 9, F + 'oak_table[legs=wood]')
    roof.set(7, 1, 9, F + 'oak_table[legs=wood]')
    roof.set(8, 1, 9, R + 'jungle_chair[facing=east,tucked=false]')
    build('large_dune_villa', base, [up], roof, category='residential', zones=['edge', 'mid'], weight=18, min_development=0, min_floors=1, max_floors=1,
          variants=[{}, {SAND: M + 'smooth_red_sandstone'}, {SAND: LIGHT, M + 'jungle_planks': M + 'dark_oak_planks'}], rubble=DESERT, **INFO)


def main():
    sail()
    twist()
    hotel()
    palms()
    town_house()
    villa()


if __name__ == '__main__':
    main()
    report()