"""Large city large_lakeshore: bundled steel tower, round tower, dark slab tower, brick loft offices, flats, department store."""
from metropolis_rows import *
from metropolis_tower import Design, helipad, plates, spire
from metropolis_strait_low import AVENUE_GROUND, AVENUE_ONE, AVENUE_TWO

INFO = dict(tiers=['large'], styles=['large_lakeshore'])
WHITE, GRAY, LIGHT, BLACK, CON = T + 'white_concrete', T + 'gray_concrete', T + 'light_gray_concrete', T + 'black_concrete', T + 'concrete'
STEEL = [T + 'rebar_concrete', CON, M + 'cobblestone', M + 'gravel']


def fit(base, roof, most, floor=4):
    return min(most, (LIMIT - base.h - roof.h) // floor)


# ---------------------------------------------------------------- bundled tubes, 28 x 28

def bundle():
    dark, glass = BLACK, M + 'gray_stained_glass'

    def skin(x, y, z, side, u):
        return dark if y == 0 or u % 3 == 1 else T + 'gray_concrete' if y == 1 else glass

    def relief(x, y, z, side, u):
        if side == 'corner':
            return dark
        return dark if u % 9 in (0, 1) or u % 3 == 1 else None

    d = Design(28, 28, 'B', (2, 2), rect(1, 1, 26, 26), skin, relief, corewall=T + 'gray_concrete', wood='dark_oak', wood2='spruce', soft='brown', soft2='gray')
    base = d.base('bundle', lambda x, y, z, side, u: dark if y in (0, 4, 7) or u % 9 in (0, 1) else M + 'light_gray_stained_glass',
                  lambda x, y, z, side, u: dark if side == 'corner' or u % 9 in (0, 1) else None, canopy=dark)
    floors = [d.storey(t, f'bundle{i}', **pal) for i, (t, pal) in enumerate(((plates.OFFICE_B1, {}), (plates.OFFICE_B2, dict(soft='blue', wood='oak')), (plates.HOME_B1, dict(soft='red', live=M + 'spruce_planks'))))]
    full_ = d.mask
    one = full_ - rect(1, 1, 7, 8)
    two = one - rect(20, 19, 26, 26)
    three = two - rect(20, 1, 26, 8) - rect(1, 19, 7, 26)
    core = rect(7, 8, 20, 19)

    def deco(p, y):
        p.unit(9, y + 5, 11, 3, 1) if y + 6 < p.h else None
        for x in (10, 16):
            p.fill(x, y + 5, 13, x, y + 9, 13, WHITE)
            p.antenna(x, y + 10, 13, 14)

    roof = d.crown([(one, 'desks', skin, relief), (one, 'dining', skin, relief), (two, 'lounge', skin, relief), (two, 'desks', skin, relief), (three, 'camp', skin, relief), (three, 'club', skin, relief), (core, 'plant', skin, None)], 12,
                   deco=deco, seed='bundletop', parapet=dark)
    build('large_lakeshore_bundle', base, floors, roof, category='office', zones=['core'], weight=12, max=2, min_development=.5, min_floors=20, max_floors=fit(base, roof, 34),
          variants=[{}, {M + 'gray_stained_glass': M + 'brown_stained_glass'}, {M + 'gray_stained_glass': M + 'blue_stained_glass'}], rubble=STEEL, **INFO)


# ---------------------------------------------------------------- round tower, 24 x 22

def rounded(x0, z0, x1, z1, r):
    out = set()
    for x, z in rect(x0, z0, x1, z1):
        dx, dz = max(x0 + r - x, x - (x1 - r), 0), max(z0 + r - z, z - (z1 - r), 0)
        if (dx * dx + dz * dz) ** .5 <= r + .3:
            out.add((x, z))
    return out


def round_tower():
    glass = M + 'light_gray_stained_glass'
    mask = rounded(1, 1, 22, 20, 6)

    def skin(x, y, z, side, u):
        return CON if y == 0 else WHITE if u % 6 == 2 else glass

    def relief(x, y, z, side, u):
        if side == 'corner':
            return slab(WHITE, 'top') if y == 0 else None
        if y == 0:
            return WHITE
        if y == 1 and u % 6 != 2:
            return f'{C}framed_glass_trapdoor[facing={OPP[side]},half=bottom,open=true]'
        return WHITE if u % 6 == 2 else None

    d = Design(24, 22, 'A', (2, 2), mask, skin, relief, wood='oak', soft='orange', soft2='white', live=M + 'oak_planks')
    base = d.base('round', lambda x, y, z, side, u: GRAY if y in (0, 4) or u % 6 == 2 else M + 'gray_stained_glass',
                  lambda x, y, z, side, u: WHITE if side != 'corner' and (u % 6 == 2 or y == 7) else None, canopy=WHITE, doors=2)
    floors = [d.storey(t, f'round{i}', **pal) for i, (t, pal) in enumerate(((plates.HOME_A1, {}), (plates.HOME_A2, dict(soft='blue', wood='birch')), (plates.HOTEL_A2, dict(soft='red', live=M + 'red_wool'))))]
    top = rounded(3, 3, 20, 18, 5)

    def deco(p, y):
        for x, z in edge(rounded(5, 5, 18, 16, 4)):
            p.put(x, y + 5, z, WHITE)
            p.put(x, y + 6, z, A + 'metal_vent')
        p.antenna(12, y + 5, 12, 6)

    roof = d.crown([(top, 'lounge', skin, None)], 11, deco=deco, seed='roundtop', parapet=WHITE)
    build('large_lakeshore_round', base, floors, roof, category='residential', zones=['core', 'mid'], weight=10, max=4, min_development=.35, min_floors=12, max_floors=28,
          variants=[{}, swap(white='light_gray'), {M + 'light_gray_stained_glass': M + 'light_blue_stained_glass'}], rubble=STEEL, **INFO)


# ---------------------------------------------------------------- dark slab, 20 x 22

def slab_tower():
    glass, bronze = M + 'brown_stained_glass', T + 'brown_concrete'

    def skin(x, y, z, side, u):
        if side in ('west', 'east') and z in (7, 14):
            return bronze
        return BLACK if y == 0 else bronze if u % 4 == 3 else glass

    def relief(x, y, z, side, u):
        if side == 'corner':
            return None
        if y == 0:
            return bronze
        if y == 3 and side in ('north', 'south'):
            return slab(BLACK, 'top')
        return BLACK if u % 4 == 3 else None

    d = Design(20, 22, 'C', (2, 2), rect(1, 1, 18, 20), skin, relief, corewall=T + 'light_gray_concrete', wood='spruce', soft='gray', soft2='orange')
    base = d.base('slabt', lambda x, y, z, side, u: BLACK if y == 0 or u % 8 == 3 else M + 'light_gray_stained_glass', lambda x, y, z, side, u: BLACK if u % 8 == 3 else bronze if y == 7 else None, canopy=BLACK, doors=2)
    floors = [d.storey(t, f'slabt{i}', **pal) for i, (t, pal) in enumerate(((plates.OFFICE_C2, {}), (plates.OFFICE_C1, dict(soft='cyan')), (plates.HOME_C1, dict(soft='blue', wood='birch'))))]

    def deco(p, y):
        for x in range(1, 19):
            for z in (1, 20):
                p.fill(x, y + 1, z, x, y + 3, z, A + 'metal_vent' if x % 4 != 3 else BLACK)
        for z in range(2, 20):
            for x in (1, 18):
                p.fill(x, y + 1, z, x, y + 3, z, A + 'metal_vent' if z % 4 != 3 else BLACK)
        p.unit(3, y + 1, 15, 5, 3)
        p.unit(11, y + 1, 15, 5, 3)
        p.antenna(5, y + 4, 16, 8)

    roof = d.crown([], 13, deco=deco, seed='slabtop', parapet=BLACK)
    build('large_lakeshore_slab', base, floors, roof, category='office', zones=['core', 'mid'], weight=12, max=5, min_development=.3, min_floors=10, max_floors=26,
          variants=[{}, {**swap(brown='gray'), M + 'brown_stained_glass': M + 'gray_stained_glass'}, {**swap(brown='cyan'), M + 'brown_stained_glass': M + 'green_stained_glass'}], rubble=STEEL, **INFO)


# ---------------------------------------------------------------- brick loft offices, 16 x 20, stairs at (14, 8)

LOFT_HALL = """

################
#CTC.CTC.+s.s..#
#........+...i.#
#CTC.CTC.+s.s.i#
#........:....i#
#----X-..+.-X-.#
#.C...-..++++d+#
#KkOF.K..:...**#
#........+N..**#
#++d++++++p..**#
#i....+t.+...**#
#i.x..+..:...**#
#i....+w.+...**#
#++d+++++++++++#
#i...ii.x..&...#
#i.x.......xx.i#
#ii..ii.i..xx.i#
################
"""
LOFT_DESKS = """

################
#PH.PH.PH.G.hhp#
#C..C..C..G...S#
#.........d...S#
#.........G.c.S#
#HP.HP.HP.GGGGG#
#C..C..C.......#
#............**#
#GGdGG+KkO+..**#
#CTTC.+...:..**#
#CTTC.+F.t+..**#
#CTTC.+++++..**#
#.....+N.....**#
#GGdGG++d+++++##
#......+.wt+xi.#
#.PH...+..q+.i.#
#.C..f.d...d.&.#
################
"""
LOFT_HOME = """

################
#SS.hhhPH.+R..R#
#S.c....C.d...n#
#S....a...+..bB#
#V.p.l....+...j#
#+++++.+++++++++
#KkOKF......N..#
#.....CTTC...**#
#..--.CTTC.+.**#
#+d+++d++++x.**#
#w.t+R.n+.Q..**#
#...+..bBx+..**#
#Uu.+j...+...**#
#+++++d+++.++++#
#mM..x..g+....x#
#mM.z....d.x.%i#
#mM..Q.QQ+.i.$i#
################
"""


def loft():
    w, d, mask, well = 16, 20, rect(0, 1, 15, 18), (14, 8)
    brick, stone = M + 'bricks', C + 'cut_limestone'

    def skin(ground=False):
        def fn(x, y, z, side, u):
            if side in ('west', 'east'):
                return sidewall(z, 1 if ground else y or 1, d, brick, (), (12, 16), (4, 8), WHITE if side == 'west' else brick) if y else stone
            if y == 0:
                return stone
            if ground and side == 'north':
                return M + 'polished_deepslate' if u % 5 == 0 else M + 'light_gray_stained_glass' if y < 3 else T + 'green_concrete'
            return brick if u % 5 == 0 or y == 1 else M + 'gray_stained_glass_pane' if u % 5 in (1, 4) else M + 'gray_stained_glass'
        return fn

    def relief(x, y, z, side, u):
        if side in ('north', 'south'):
            return brick if u % 5 == 0 and x not in (-1,) else st(stone, 'south' if side == 'north' else 'north', 'top') if y == 0 else None
        return None

    base = storey(LOFT_HALL, w, d, mask, skin(True), 'loft0', well, wood='dark_oak', soft='brown', live=M + 'spruce_planks')
    entry(base, (4,), 1)
    entry(base, (12, 13), 1)
    entry(base, (10,), 18, 'south', kind=M + 'iron_door', open_=1)
    for x in range(1, 15):
        base.put(x, 3, 0, slab(M + 'dark_oak', 'top') if x % 5 else brick)
    for x in (0, 5, 10, 15):
        base.fill(x, 0, 0, x, 3, 0, M + 'polished_deepslate')
    floors = [storey(t, w, d, mask, skin(), f'loft{i + 1}', well, relief=relief, below=4, **pal) for i, (t, pal) in enumerate((
        (LOFT_DESKS, dict(wood='spruce', soft='orange', work=M + 'spruce_planks', live=M + 'spruce_planks')), (LOFT_HOME, dict(wood='oak', soft='brown', live=M + 'dark_oak_planks', wall=M + 'white_terracotta'))))]
    roof = flat_roof(w, d, mask, well, h=11, parapet=stone, house=brick, door='west')
    for x in range(16):
        roof.set(x, 0, 0, st(stone, 'south', 'top'))
        roof.set(x, 2, 1, slab(stone))
        roof.set(x, 1, 1, brick)
    roof.tank(3, 1, 11)
    roof.unit(3, 1, 4, 3, 2)
    for x in (8, 9, 10):
        for z in (4, 6):
            roof.set(x, 1, z, M + 'composter[level=0]' if x != 9 else M + 'potted_fern')
    build('large_lakeshore_loft', base, floors, roof, category='office', zones=['core', 'mid', 'edge'], weight=20, min_development=0, min_floors=3, max_floors=9,
          variants=[{}, {M + 'bricks': A + 'ash_bricks'}, {M + 'bricks': A + 'muddy_bricks', **swap(green='red')}, {M + 'bricks': T + 'brown_concrete', **swap(green='blue')}], rubble=[M + 'bricks', C + 'cut_limestone', M + 'gravel'], **INFO)


# ---------------------------------------------------------------- narrow flats with a stone bay, 10 x 18

def flats():
    w, d, mask, well = 10, 18, rect(0, 1, 9, 16), (8, 5)
    stone, brick = C + 'cut_limestone', M + 'bricks'

    def skin(x, y, z, side, u):
        if side in ('west', 'east'):
            return sidewall(z, y, d, brick, (5, 11), (9, 10) if side == 'west' else (), (12, 14), LIGHT)
        if side == 'south':
            return brick if u in (0, 4, 5, 9) or y < 2 else M + 'gray_stained_glass_pane'
        return stone if y in (0,) or u in (0, 1, 6, 9) else M + 'gray_stained_glass' if u in (2, 3, 4, 5) or y > 1 else stone

    def relief(x, y, z, side, u):
        if side == 'north':
            return stone if u in (1, 6) or 1 < u < 6 and y == 0 else M + 'gray_stained_glass' if 1 < u < 6 and y in (2, 3) else stone if 1 < u < 6 else slab(LIGHT, 'top') if y == 0 else None
        return None

    porch = lambda x, y, z, side, u: skin(x, y, z, side, u) if side != 'north' else M + 'polished_deepslate' if u in (0, 6, 9) or y == 0 else M + 'light_gray_stained_glass'
    base = storey(BOUTIQUE, w, d, mask, porch, 'lake0', well, wood='spruce', soft='blue')
    entry(base, (4,), 1)
    entry(base, (7,), 1, kind=M + 'dark_oak_door')
    entry(base, (4,), 16, 'south', kind=M + 'iron_door', open_=1)
    base.fill(1, 3, 0, 6, 3, 0, T + 'blue_concrete')
    base.fill(7, 3, 0, 9, 3, 0, slab(stone, 'top'))
    floors = [storey(HOME_ONE, w, d, mask, skin, 'lake1', well, relief=relief, below=4, soft='green', wood='spruce'), storey(HOME_TWO, w, d, mask, skin, 'lake2', well, relief=relief, below=4, soft='red', live=M + 'dark_oak_planks')]
    for f in floors:
        balcony(f, 1, 4, 17, (2,), rail='metal', side='south', floor=M + 'spruce_planks')
    roof = flat_roof(w, d, mask, well, parapet=stone, house=brick)
    for x in range(1, 7):
        roof.set(x, 0, 0, slab(stone))
    roof.unit(2, 1, 13, 3, 2)
    for z in range(4, 8):
        for x in range(1, 5):
            roof.set(x, 0, z, M + 'spruce_planks')
    roof.set(2, 1, 5, F + 'deck_chair[facing=north,color=blue]')
    roof.set(4, 1, 7, M + 'potted_spruce_sapling')
    build('large_lakeshore_flats', base, floors, roof, category='residential', zones=['core', 'mid', 'edge'], weight=12, min_development=0, min_floors=2, max_floors=7,
          variants=[{}, {C + 'cut_limestone': M + 'bricks', C + 'cut_limestone_slab': M + 'brick_slab', M + 'bricks': A + 'ash_bricks'}, {**swap(blue='green')}, {C + 'cut_limestone': T + 'gray_concrete', C + 'cut_limestone_slab': T + 'gray_concrete_slab', **swap(blue='orange')}],
          rubble=[M + 'bricks', C + 'cut_limestone', M + 'gravel'], **INFO)


# ---------------------------------------------------------------- apartment house, two homes a storey, 18 x 20

def avenue_house(name, skin, relief, lobby, pals, balconies, crown, seed, **info):
    """Avenue flats plan behind another facade; shared with the desert city."""
    w, d, mask, well = 18, 21, rect(0, 1, 17, 19), (9, 7)
    base = storey(alter(AVENUE_GROUND, z18='#..+.......+.....#', z19='#' * 18), w, d, mask, lobby, seed + '0', well, **pals[0])
    entry(base, (3, 13), 1)
    entry(base, (8,), 1, kind=M + 'dark_oak_door')
    entry(base, (7,), 19, 'south', kind=M + 'iron_door', open_=1)
    floors = []
    for i, text in enumerate((AVENUE_ONE, AVENUE_TWO)):
        p = storey(text, w, d, mask, skin, f'{seed}{i + 1}', well, relief=relief, below=4, **pals[i + 1])
        balconies(p, i)
        floors.append(p)
    roof = flat_roof(w, d, mask, well, h=9, parapet=pals[3], house=pals[4])
    crown(roof)
    build(name, base, floors, roof, category='residential', **info)


def apartments():
    dark, brick = BLACK, M + 'bricks'

    def skin(x, y, z, side, u):
        if side in ('west', 'east'):
            return sidewall(z, y, 21, brick if side == 'east' else LIGHT, (7, 13), (10, 11, 12), (2, 5), GRAY)
        if y == 0:
            return GRAY
        return brick if u in (0, 6, 7, 10, 11, 17) else dark if u in (3, 14) else M + 'gray_stained_glass'

    def relief(x, y, z, side, u):
        if side == 'north':
            return brick if u in (6, 11) else slab(GRAY, 'top') if y == 0 and 6 < u < 11 else None
        return slab(M + 'smooth_quartz', 'top') if side == 'south' and u in (4, 13) and y == 1 else None

    def balconies(p, i):
        balcony(p, 1, 5, 0, (3,), rail='metal', floor=GRAY)
        balcony(p, 12, 16, 0, (13,), rail='metal', floor=GRAY)
        p.set(1, 1, 0, M + 'potted_fern')
        p.set(16, 1, 0, M + 'potted_dead_bush')

    def crown(p):
        p.unit(2, 1, 12, 4, 2)
        p.unit(12, 1, 12, 4, 2)
        for x in range(1, 17):
            p.set(x, 4, 3, slab(dark)) if x % 2 else None
        for x in (1, 6, 11, 16):
            for z in (2, 5):
                p.fill(x, 1, z, x, 4, z, dark)
        for z in (2, 5):
            p.fill(1, 4, z, 16, 4, z, dark)

    lobby = lambda x, y, z, side, u: skin(x, y, z, side, u) if side != 'north' else dark if u in (0, 6, 7, 9, 10, 17) or y == 0 else M + 'light_gray_stained_glass'
    avenue_house('large_lakeshore_apartments', skin, relief, lobby, [dict(soft='green'), dict(soft='brown', wood='spruce'), dict(soft='blue', live=M + 'birch_planks'), GRAY, brick], balconies, crown, 'lakeav',
                 zones=['core', 'mid'], weight=26, min_development=0, min_floors=6, max_floors=14, variants=[{}, {M + 'bricks': A + 'ash_bricks'}, {M + 'bricks': T + 'light_gray_concrete'}, {M + 'bricks': A + 'sandy_bricks'}],
                 rubble=[M + 'bricks', CON, M + 'gravel'], **INFO)


def store():
    stone = C + 'cut_limestone'

    def skin(x, y, z, side, u):
        if y == 0 or side in ('west', 'east', 'south') and (u % 5 == 2 or y == 4):
            return stone
        k = u % 5
        if side == 'north':
            return stone if k in (1, 0) else M + 'gray_stained_glass'
        return M + 'gray_stained_glass' if y in (2, 3) and k in (0, 4) else M + 'bricks'

    def relief(x, y, z, side, u):
        if side == 'north':
            return stone if u % 5 in (0, 1) or y == 4 and u % 5 in (2, 4) else T + 'green_concrete' if y == 0 else None
        return stone if u % 5 == 2 and side != 'corner' else None

    def crown(p):
        for x in range(0, 30):
            p.set(x, 0, 1, stone)
            p.set(x, 1, 1, slab(stone))
        p.fill(3, 1, 3, 26, 1, 3, GRAY)
        write(p, 25, 3, 3, 'STORE', T + 'green_concrete', -1)
        for x in (4, 10, 16, 22, 26):
            p.fill(x, 1, 4, x, 7, 4, M + 'iron_bars')
        p.fill(3, 2, 3, 26, 2, 3, slab(GRAY))
        p.unit(3, 1, 17, 5, 3)
        p.tank(21, 1, 16)

    ground = lambda x, y, z, side, u: skin(x, y, z, side, u) if side != 'north' else M + 'polished_deepslate' if y == 0 or u % 5 in (0, 1) else T + 'green_concrete' if y == 4 else M + 'light_gray_stained_glass'
    department('large_lakeshore_store', skin, relief, crown, ['core', 'mid'], [{}, swap(green='red'), {C + 'cut_limestone': T + 'white_concrete', C + 'cut_limestone_slab': T + 'white_concrete_slab', **swap(green='blue')}],
               palettes=(dict(soft='green'), dict(soft='brown', wood='spruce'), dict(soft='red')), ground=ground, weight=30, max=2, min_development=0, rubble=[C + 'cut_limestone', M + 'bricks', M + 'gravel'], **INFO)


def main():
    bundle()
    round_tower()
    slab_tower()
    loft()
    flats()
    apartments()
    store()


if __name__ == '__main__':
    main()
    report()