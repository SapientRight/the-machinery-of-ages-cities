"""Large city large_neon: narrow stacked shops with sign boards, capsule hotel, gallery flats, department store."""
from metropolis_rows import *
from units import SINCE, STOCK, board, fitted

INFO = dict(tiers=['large'], styles=['large_neon'], min_development=0)
WHITE, GRAY, LIGHT, BLACK, CON = T + 'white_concrete', T + 'gray_concrete', T + 'light_gray_concrete', T + 'black_concrete', T + 'concrete'
RUBBLE = [CON, M + 'gravel', T + 'rebar_concrete', M + 'light_gray_concrete']


def sign(p, x, z, block, edge_=WHITE, first=0, last=None, mark=None):
    """Upright sign board, one storey of it: frame every second storey, coloured field, a figure in white."""
    last = p.h - 1 if last is None else last
    for y in range(first, last + 1):
        p.set(x, y, z, edge_ if y == 0 else block)
    for y in mark or ():
        p.set(x, y, z, edge_)


# ---------------------------------------------------------------- stacked shops, 10 x 18

def stack_narrow():
    w, d, mask, well = 10, 18, rect(0, 1, 9, 16), (8, 5)

    def skin(i):
        def fn(x, y, z, side, u):
            if side in ('west', 'east'):
                return sidewall(z, y, d, M + 'light_gray_concrete' if side == 'west' else LIGHT, (5, 11), (13,), (6, 9), T + 'cyan_concrete' if side == 'west' and i % 2 else LIGHT)
            if side == 'south':
                return CON if y == 0 else M + 'gray_stained_glass' if u in (2, 3, 6, 7) and y == 2 else LIGHT
            if y == 0:
                return BLACK
            if u in (0, 9):
                return GRAY
            return [M + 'light_blue_stained_glass' if u % 3 else GRAY, M + 'white_stained_glass' if u % 4 else WHITE, M + 'gray_stained_glass' if y > 1 else T + 'brown_concrete', M + 'gray_stained_glass' if u != 5 else BLACK][i]
        return fn

    def relief(i):
        band = ('red', 'yellow', 'cyan', 'pink')[i]
        def fn(x, y, z, side, u):
            if side == 'north':
                return T + band + '_concrete' if y == 3 and 2 <= u <= 7 else slab(GRAY, 'top') if y == 0 and u > 1 else None
            if side == 'south' and u in (3, 7) and y == 1:
                return slab(M + 'smooth_quartz', 'top')
            if side == 'south' and u == 9:
                return M + 'iron_bars'
            return None
        return fn

    def front(p, i):
        # tall board on the west edge, small lightbox signs stacked on the east edge
        sign(p, 0, 0, T + ('blue', 'red', 'blue', 'red')[i] + '_concrete', mark=(2,) if i % 2 else (1, 3))
        for y in (1, 2):
            p.set(9, y, 0, T + ('yellow', 'pink', 'lime', 'orange')[i] + '_concrete')
        return p

    glassy = lambda x, y, z, side, u: skin(0)(x, y, z, side, u) if side != 'north' else BLACK if y in (0, 3) or u in (0, 6, 9) else M + 'light_gray_stained_glass'
    base = storey(EATERY, w, d, mask, glassy, 'neon0', well, soft='red', wood='dark_oak', counter=M + 'dark_oak_planks')
    entry(base, (4,), 1, kind=C + 'framed_glass_door')
    entry(base, (7,), 1, kind=M + 'dark_oak_door')
    entry(base, (6,), 16, 'south', kind=M + 'iron_door', open_=1)
    base.fill(1, 3, 0, 5, 3, 0, T + 'red_concrete')
    for x in range(1, 6):
        base.put(x, 2, 0, f'{M}{"red" if x % 2 else "white"}_wall_banner[facing=north]') if x != 4 else None
    base.set(0, 3, 0, T + 'blue_concrete')
    base.set(6, 1, 0, M + 'potted_bamboo')
    floors = [front(storey(t, w, d, mask, skin(i), f'neon{i + 1}', well, relief=relief(i), below=4, **pal), i) for i, (t, pal) in enumerate((
        (BAR, dict(wood='dark_oak', soft='red')), (KARAOKE, dict(soft='purple', soft2='pink', live=M + 'dark_oak_planks')), (AGENCY, dict(soft='blue')), (NETCAFE, dict(soft='black', live=M + 'gray_wool', hall=M + 'gray_wool'))))]
    roof = flat_roof(w, d, mask, well, h=12, parapet=GRAY, house=LIGHT)
    # billboard on a frame and a water tank; its dot is a block of its own and never red, because red on white looks like a red cross
    dot = M + 'orange_concrete'
    roof.fill(0, 0, 0, 0, 5, 0, T + 'blue_concrete')
    roof.set(0, 6, 0, WHITE)
    for x in (1, 5):
        roof.fill(x, 1, 3, x, 9, 3, M + 'iron_bars')
    for x in range(1, 8):
        for y in range(3, 10):
            rim = x in (1, 7) or y in (3, 9)
            roof.set(x, y, 2, BLACK if rim else dot if (x - 4) ** 2 + (y - 6) ** 2 <= 4 else WHITE)
    roof.unit(2, 1, 13, 3, 2)
    roof.fill(1, 1, 8, 3, 2, 10, M + 'white_concrete')
    build('large_neon_stack', base, floors, roof, category='retail', zones=['core', 'mid', 'edge'], weight=12, min_floors=3, max_floors=9,
          variants=[{}, {**swap(red='cyan', blue='magenta'), dot: T + 'cyan_concrete'}, swap(blue='green', yellow='orange', cyan='red'),
                    {**swap(red='yellow', blue='black', pink='lime'), dot: T + 'yellow_concrete'}, {**swap(blue='orange', red='purple'), dot: T + 'purple_concrete'}], rubble=RUBBLE, **INFO)


# ---------------------------------------------------------------- wider block, 12 x 20

# Shops besides the arcade, from x 1, z 2 on. The way down to the cellar opens at x 4 to 7, z 7.
WIDE_UNITS = {
    'cafe': 'CT....TC..\n..........\nCT.CT.TC..\n..........\nCT.CT.TC..\n........\nW.W.W..\n--X---.\n.......\nkOKF..i\ni....&p',
    'barber': 'SS....hp..\n..........\n86....68..\n..........\n86....68..\n........\n86...68\n.......\n-X-...i\n......i\ni....&.',
    'gym': '22....22..\n..........\n4......4..\n4.3.3..4..\n..3.3.....\n........\n5.5..33\n.......\n4....33\n4......\n4....&p',
    'clothing': '77....77..\n..........\n7.77.7.7..\n..........\n7.77.7.7..\n........\n7.....7\n7.....7\n.-X-...\n.......\nY.Y..&.'}


def stack_wide():
    w, d, mask, well = 12, 20, rect(0, 1, 11, 18), (10, 7)

    def skin(i):
        tile = (WHITE, T + 'orange_concrete', M + 'white_terracotta')[i]
        def fn(x, y, z, side, u):
            if side in ('west', 'east'):
                return sidewall(z, y, d, LIGHT if side == 'east' else M + 'light_gray_concrete', (7, 13), (15,) , (8, 12), T + 'yellow_concrete' if side == 'west' else LIGHT)
            if side == 'south':
                return CON if y == 0 else M + 'gray_stained_glass' if u % 4 in (1, 2) and y == 2 else LIGHT
            if u in (0, 11) or y == 0:
                return tile
            return M + 'gray_stained_glass' if u not in (3, 8) else BLACK
        return fn

    def relief(i):
        def fn(x, y, z, side, u):
            if side == 'north':
                # rounded frames around pairs of windows
                if u in (0, 11):
                    return None
                return slab(WHITE, 'top') if y == 0 else None if u not in (4, 7) else M + 'iron_bars'
            return M + 'iron_bars' if side == 'south' and u == 11 else slab(M + 'smooth_quartz', 'top') if side == 'south' and u in (3, 7) and y == 1 else None
        return fn

    def front(p, i):
        for x, c in ((11, ('green', 'yellow', 'red')[i]), (10, ('green', 'yellow', 'red')[i])):
            sign(p, x, 0, T + c + '_concrete', first=1)
        p.set(11, 2, 0, WHITE)
        p.set(10, 1 + i, 0, WHITE)
        sign(p, 0, 0, T + ('black', 'magenta', 'black')[i] + '_concrete', first=0, mark=(2,))
        if i == 1:
            p.fill(2, 3, 0, 9, 3, 0, T + 'lime_concrete')
        return p

    lob = lambda x, y, z, side, u: skin(0)(x, y, z, side, u) if side != 'north' else BLACK if y == 0 or u in (0, 11) else M + 'light_gray_stained_glass' if u != 8 else T + 'yellow_concrete'
    def shop_floor(kind=None):
        text = ARCADE.replace('E**', '.**')
        base = storey(fitted(text, 1, 2, WIDE_UNITS[kind]) if kind else text, w, d, mask, lob, f'wide {kind}' if kind else 'wide0', well, soft='blue',
                      live=M + 'polished_diorite' if kind else M + 'blue_wool', hall=M + 'spruce_planks' if kind else M + 'polished_blackstone', work=M + 'polished_blackstone')
        entry(base, (4, 5), 1)
        entry(base, (9,), 1, kind=M + 'iron_door', open_=1)
        entry(base, (9,), 18, 'south', kind=M + 'iron_door', open_=1)
        base.fill(1, 3, 0, 10, 3, 0, T + 'yellow_concrete')
        for x in (2, 5, 8):
            base.set(x, 3, 0, T + 'magenta_concrete')
        if kind:
            board(base, kind, 1, 8, 3, 0)
            base.stock = STOCK[kind]
        return base
    floors = [front(storey(t, w, d, mask, skin(i), f'wide{i + 1}', well, relief=relief(i), below=4, **pal), i) for i, (t, pal) in enumerate((
        (CLINIC, dict(soft='light_blue', live=M + 'birch_planks')), (STUDIO, dict(soft='orange', live=M + 'spruce_planks')), (ARCADE.replace('HC.HC.HC', 'CTC.CTC.').replace('s.s.s.s', 'hh.hh.h'), dict(soft='green', live=M + 'oak_planks'))))]
    roof = flat_roof(w, d, mask, well, h=14, parapet=WHITE, house=LIGHT, door='west')
    # green pitch behind nets, tall mast sign
    for x in range(1, 8):
        for z in range(2, 5):
            roof.set(x, 0, z, T + 'green_concrete')
    for x, z in edge(rect(0, 1, 8, 5)):
        for y in range(1, 6):
            if (x, z) not in ((8, 3), (3, 5)) or y > 2:
                roof.set(x, y, z, M + 'green_stained_glass_pane' if z in (1, 5) or x == 0 else M + 'iron_bars')
    for y in range(0, 13):
        for x in (10, 11):
            roof.set(x, y, 0, T + 'green_concrete' if y % 4 else WHITE)
            roof.set(x, y, 1, BLACK) if y > 1 else None
    roof.unit(2, 1, 13, 4, 2)
    roof.dish(9, 1, 16)
    build('large_neon_block', shop_floor(), floors, roof, [shop_floor(k) for k in WIDE_UNITS], ground_floors_since=SINCE, category='retail', zones=['core', 'mid'], weight=30, min_floors=4, max_floors=11,
          variants=[{}, swap(yellow='red', orange='light_blue', green='orange'), swap(yellow='pink', orange='white', green='blue', magenta='cyan'), swap(yellow='lime', orange='brown', green='red')], rubble=RUBBLE, **INFO)


# ---------------------------------------------------------------- capsule hotel, 14 x 20, stairs at (12, 7)

CAPSULE_HALL = """

##############
#SS.p....CTC.#
#........CTC.#
#.c..........#
#S....--X---.#
#S.....C.f...#
#R.R.R.R.N.**#
#..........**#
#R.R.R.R.+.**#
#.........+**#
#++d+++++d+**#
#i..+KkOF.+**#
#i.&+.....++++
#i.x+CTC..+.v#
#+++++++d++.v#
#t.w......+.i#
#t.w.xx.p...i#
##############
"""
CAPSULES = """

##############
#SS.c.HP.C.hh#
#............#
#V...CTC..p..#
#++++..+++++.#
#Bb....x+....#
#++...+++..**#
#Bb.l.bB+..**#
#++...+++..**#
#gx..gii+..**#
#++...+++..**#
#Bb...bB+..**#
#++:::+++....#
#............#
#+d+++d+++d++#
#t.w+o..+i.$x#
#t..+o.w+i..i#
##############
"""
CAPSULES_LEFT = """

##############
#hh.g.HP.x.QQ#
#.........x..#
#V..mM.mM.z..#
#++++..+++++.#
#Bb..jgx+....#
#++...+++..**#
#ii...bB+..**#
#++...+++..**#
#Bbg...x+..**#
#++...+++..**#
#gx.v.bB+..**#
#++:::+++....#
#.l..........#
#+d+++d+++d++#
#t.w+o..+i.%x#
#t..+o.w+&..i#
##############
"""
ROOMS = """

##############
#nBb.+nBb.+aS#
#V...+...V+c.#
#R..g+R...+..#
#+d+++++d++..#
#.........:..#
#+d+++d++..**#
#w.+tw.+...**#
#t.+...+..+**#
#o.+o..+..+**#
#+++++++..+**#
#nBb..p+..+**#
#V..C..+..++++
#R..PH.d.....#
#+++++++d++d+#
#nBb.R+t.o+..#
#V....d..w+i&#
##############
"""


def capsule():
    w, d, mask, well = 14, 20, rect(0, 1, 13, 18), (12, 7)

    def skin(i):
        def fn(x, y, z, side, u):
            if side in ('west', 'east'):
                return sidewall(z, y, d, LIGHT, (7, 13), (16, 17), (2, 5), T + 'light_blue_concrete')
            if y == 0:
                return WHITE
            if side == 'south':
                return M + 'gray_stained_glass' if u % 4 in (2, 3) and y == 2 else LIGHT
            # square pods with a round window
            k = (u - 1) % 4
            return LIGHT if u in (0, 13) or k == 3 else M + 'gray_stained_glass' if k == 1 and y in (1, 2) or y == 2 else WHITE
        return fn

    def relief(x, y, z, side, u):
        if side == 'north' and 1 <= u <= 12:
            k = (u - 1) % 4
            if k == 3 or y == 0:
                return None
            return None if k == 1 and y == 2 else WHITE if y != 3 else slab(WHITE)
        return None

    lob = lambda x, y, z, side, u: skin(0)(x, y, z, side, u) if side != 'north' else T + 'light_blue_concrete' if u in (0, 13) or y == 0 else M + 'light_gray_stained_glass' if u % 4 else GRAY
    base = storey(CAPSULE_HALL, w, d, mask, lob, 'cap0', well, soft='light_blue', live=M + 'birch_planks')
    entry(base, (6, 7), 1)
    entry(base, (12,), 18, 'south', kind=M + 'iron_door', open_=1)
    for x in range(1, 13):
        base.put(x, 3, 0, slab(T + 'light_blue_concrete', 'top'))
    floors = [storey(t, w, d, mask, skin(i), f'cap{i + 1}', well, relief=relief, below=4, **pal) for i, (t, pal) in enumerate((
        (CAPSULES, dict(wall=M + 'white_concrete', soft='gray')), (ROOMS, dict(soft='orange', live=M + 'oak_planks')), (CAPSULES_LEFT, dict(soft='cyan'))))]
    for f in floors:
        sign(f, 13, 0, T + 'light_blue_concrete', mark=(2,))
    roof = flat_roof(w, d, mask, well, h=13, parapet=WHITE, house=WHITE)
    # wash house and drying lines on the roof
    roof.ring(1, 1, 11, 6, 3, 17, M + 'spruce_planks')
    roof.fill(1, 4, 11, 6, 4, 17, slab(GRAY))
    roof.fill(4, 1, 11, 4, 2, 11, None)
    roof.fill(1, 0, 11, 6, 0, 17, A + 'ceramic_floortiles')
    roof.fill(2, 1, 14, 3, 1, 16, M + 'light_blue_stained_glass')
    roof.set(5, 1, 16, R + 'white_stool')
    for x, c in ((2, 'white'), (3, 'white'), (5, 'light_blue'), (6, 'white')):
        roof.set(x, 1, 6, f'{M}{c}_banner[rotation=0]')
    for y in range(0, 12):
        roof.set(13, y, 0, T + 'light_blue_concrete' if y % 4 != 2 else WHITE)
        roof.set(13, y, 1, GRAY) if y > 1 else None
    roof.unit(3, 1, 3, 3, 2)
    build('large_neon_capsule', base, floors, roof, category='residential', zones=['core', 'mid'], weight=20, max=16, min_floors=5, max_floors=12,
          variants=[{}, swap(light_blue='orange'), swap(light_blue='green', white='light_gray'), swap(light_blue='red')], rubble=RUBBLE, **INFO)


# ---------------------------------------------------------------- small flats with open stairs, 12 x 16

GALLERY_ONE = """

#########
#pSS.hhV#
#...c...#
#V..l...#
#+++.++++
#FkO....#
#....CT.#
#+d++.+++
#w.+R...#
#t.+...n#
#Uu+j.bB#
#++++...#
#i&.PC.g#
#########
"""
GALLERY_TWO = """

#########
#mM.hPHh#
#mM.x.C.#
#SS.....#
#+++.++++
#OkF....#
#....TC.#
#+d++.+++
#w.+h..R#
#t.+.v.n#
#Uu+..bB#
#++++...#
#i&.QQ.g#
#########
"""


def gallery():
    w, d, mask, well = 12, 16, rect(0, 1, 8, 14), (10, 5)

    def skin(x, y, z, side, u):
        if y == 0:
            return CON
        if side in ('west', 'east'):
            return sidewall(z, y, d, M + 'white_terracotta', (5,), (9,) if side == 'west' else (3, 9), (10, 12), T + 'green_concrete')
        if side == 'south':
            return M + 'gray_stained_glass_pane' if u in (2, 3, 6) and y > 1 else M + 'white_terracotta'
        return WHITE if u in (0, 8) else T + 'brown_concrete' if u == 4 else M + 'gray_stained_glass'

    def part(text, seed, below, up=True, **pal):
        p = Tower(w, 4, d)
        p.shell(0, 4, mask, skin)
        p.plan(0, text, seed, clip=mask - edge(mask), **pal)
        p.well(*well, 'south', below=below, up=up, floor=T + 'concrete')
        for z in range(5, 11):
            p.put(11, 1, z, A + 'metal_railing[east=true]') if below else None
        p.fill(11, 0, 4, 11, 3, 4, GRAY)
        p.fill(11, 0, 11, 11, 3, 11, GRAY)
        p.fill(8, 1, 6, 8, 2, 6, None)
        p.door(8, 1, 6, 'east', M + 'dark_oak_door', open_=below is None)
        p.rooms[0].add((8, 6))
        return p

    base = part(GALLERY_ONE, 'gal0', None, soft='brown')
    for x in range(0, 12):
        base.put(x, 0, 0, M + 'smooth_stone')
        for z in range(1, 5):
            base.put(x, 0, z, M + 'smooth_stone')
        base.put(x, 0, 15, M + 'smooth_stone')
    base.rooms[0] |= {(x, z) for x in (9, 10) for z in range(0, 5)}
    for z in (12, 13):
        for x in (9, 10):
            base.set(x, 0, z, M + 'smooth_stone')
    base.fill(11, 1, 1, 11, 2, 2, T + 'red_concrete')
    floors = [part(GALLERY_TWO, 'gal1', 4, soft='green', wood='spruce'), part(GALLERY_ONE.replace('Bb', 'mM').replace('.l.', '%..'), 'gal2', 4, soft='red', live=M + 'spruce_planks')]
    for k, f in enumerate(floors):
        balcony(f, 1, 7, 0, doors=(4 if k else 2,), rail='metal', floor=LIGHT)
        f.set(0, 0, 0, slab(LIGHT, 'top'))
        f.set(3, 1, 0, M + 'potted_azalea_bush')
        f.set(6 if k == 0 else 1, 1, 0, M + 'white_banner[rotation=8]')
    roof = Tower(w, 6, d)
    roof.roof_slab(0, mask, GRAY, parapet=LIGHT)
    roof.well(*well, 'south', below=4, up=False)
    for z in (7, 8):
        roof.fill(8, 1, z, 8, 1, z, None)
    roof.rooms[0].add((8, 7))
    for x in (9, 10, 11):
        for z in range(4, 12):
            roof.set(x, 4, z, slab(GRAY))
    for z in (4, 11):
        roof.fill(11, 0, z, 11, 3, z, GRAY)
        roof.fill(9, 1, z, 9, 3, z, M + 'iron_bars')
    roof.fill(2, 1, 10, 4, 3, 12, M + 'white_concrete')
    roof.unit(2, 1, 3, 3, 2)
    for x, c in ((2, 'white'), (3, 'light_blue'), (5, 'red')):
        roof.put(x, 1, 7, f'{M}{c}_banner[rotation=0]')
    build('large_neon_flats', base, floors, roof, category='residential', zones=['mid', 'edge'], weight=22, min_floors=1, max_floors=4,
          variants=[{}, {M + 'white_terracotta': T + 'light_gray_concrete'}, {M + 'white_terracotta': M + 'light_gray_terracotta', **swap(brown='white')}, {M + 'white_terracotta': M + 'yellow_terracotta'}], rubble=[M + 'white_terracotta', CON, M + 'gravel'], **INFO)


# ---------------------------------------------------------------- department store

def store():
    def skin(x, y, z, side, u):
        if y == 0:
            return WHITE
        if side in ('west', 'east', 'south'):
            return LIGHT if u % 5 == 2 or y == 4 else T + 'pink_concrete' if side != 'south' and 8 <= z <= 16 and u % 5 in (0, 4) else M + 'white_concrete'
        # crossing diagonals in front of glass
        if u in (1, 28):
            return WHITE
        k = (u + 2 * y) % 14, (u - 2 * y) % 14
        return WHITE if k[0] < 2 or k[1] < 2 else M + 'pink_stained_glass' if u % 7 == 3 else M + 'light_gray_stained_glass'

    def relief(x, y, z, side, u):
        if side == 'north':
            return T + 'pink_concrete' if y == 0 else None
        return LIGHT if side in ('west', 'east') and u % 5 == 2 else None

    ground = lambda x, y, z, side, u: skin(x, y, z, side, u) if side != 'north' else GRAY if y == 0 or u % 6 == 1 else WHITE if y == 4 else M + 'light_gray_stained_glass'

    def crown(p):
        # big screen and round sign, small wheel of colour
        p.fill(2, 1, 2, 27, 1, 2, T + 'pink_concrete')
        p.fill(3, 2, 2, 18, 9, 2, BLACK)
        for x in range(4, 18):
            for y in range(3, 9):
                p.set(x, y, 2, M + ('light_blue', 'cyan', 'blue')[(x // 3 + y // 2) % 3] + '_concrete' if (x + y) % 5 else M + 'white_concrete')
        for x, y in disc(23, 7, 4.3):
            r = ((x - 23) ** 2 + (y - 7) ** 2) ** .5
            p.set(x, y, 2, T + 'pink_concrete' if r > 3.3 else WHITE if r > 1.6 else T + 'red_concrete')
        for x in (4, 11, 18, 22, 24):
            p.fill(x, 1, 3, x, 6, 3, M + 'iron_bars')
        p.unit(3, 1, 18, 5, 3)
        p.unit(20, 1, 18, 5, 3)
        p.unit(20, 1, 8, 4, 3)

    department('large_neon_store', skin, relief, crown, ['core', 'mid'], [{}, swap(pink='cyan'), swap(pink='orange')], palettes=(dict(soft='pink'), dict(soft='red'), dict(soft='blue')), ground=ground,
               weight=30, max=3, rubble=RUBBLE, **INFO)


def main():
    stack_narrow()
    stack_wide()
    capsule()
    gallery()
    store()


if __name__ == '__main__':
    main()
    report()