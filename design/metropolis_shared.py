"""Shared by the large cities and the mega city: office tower, parking garage, building site, factory hall, shopping centre."""
from metropolis_sheet import *
from metropolis_tower import Design, plates
import metropolis_props as props

INFO = dict(tiers=['large', 'mega'], styles=['*'])
GLASS, WHITE, GRAY, LIGHT, CON = M + 'light_blue_stained_glass', T + 'white_concrete', T + 'gray_concrete', T + 'light_gray_concrete', T + 'concrete'
DEBRIS = [T + 'rebar_concrete', CON, M + 'cobblestone', M + 'gravel']


def copy(p, x, y, z, part, **colours):
    """Puts a prop into a building, colours changed like swap()."""
    s = swap(**colours)
    for (a, b, c), block in part.cells.items():
        n, _, rest = block.partition('[')
        p.set(x + a, y + b, z + c, s.get(n, n) + ('[' + rest if rest else ''))


# ---------------------------------------------------------------- office tower, 20 x 22

def office_tower():
    glass = M + 'gray_stained_glass'

    def skin(x, y, z, side, u):
        if y == 0:
            return GRAY
        if side in ('west', 'east') and 8 <= z <= 13:
            return T + 'cyan_concrete' if z in (8, 13) else LIGHT if y == 1 else glass
        return LIGHT if y == 1 or u % 5 == 4 else glass

    def relief(x, y, z, side, u):
        if side == 'corner':
            return WHITE
        if side in ('west', 'east'):
            return T + 'cyan_concrete' if z in (8, 13) else slab(WHITE, 'top') if y == 0 else None
        return WHITE if u in (0, 9, 10, 19) else slab(WHITE, 'top') if y == 3 else slab(GRAY, 'bottom') if y == 0 else None

    d = Design(20, 22, 'C', (2, 2), rect(1, 1, 18, 20), skin, relief, wood='birch', soft='cyan', soft2='light_gray')
    base = d.base('tower', lambda x, y, z, side, u: GRAY if y in (0, 4) or u % 5 == 4 else T + 'cyan_concrete' if y == 7 else M + 'light_gray_stained_glass',
                  lambda x, y, z, side, u: WHITE if side == 'corner' or u in (0, 9, 10, 19) and y > 4 else None, canopy=WHITE, doors=2)
    floors = [d.storey(plates.OFFICE_C1, 'tower1'), d.storey(plates.OFFICE_C2, 'tower2', soft='red', wood='oak'), d.storey(alter(plates.OFFICE_C1, z15='mM.ggf+C...+QQ.f', z16='mM....+TTT.:...%'), 'tower3', soft='green')]

    def deco(p, y):
        for x in range(1, 19):
            for z in (1, 20):
                p.fill(x, y + 1, z, x, y + 4, z, WHITE if x % 3 == 1 else A + 'metal_vent') if x % 3 != 2 else None
        p.unit(4, y + 1, 16, 4, 2)
        p.unit(11, y + 1, 16, 4, 2)
        p.antenna(15, y + 1, 4, 8)
        for x in (4, 6):
            p.dish(x, y + 1, 4)

    roof = d.crown([(rect(2, 3, 17, 18), 'lounge', skin, None)], 9, deco=deco, seed='towertop', parapet=WHITE)
    build('metro_office_tower', base, floors, roof, category='office', zones=['core', 'mid'], weight=12, max=6, min_development=.3, min_floors=10, max_floors=24,
          variants=[{}, {**swap(cyan='orange'), M + 'gray_stained_glass': M + 'blue_stained_glass'}, {**swap(white='brown', cyan='white')}, {**swap(white='gray', cyan='red', light_gray='white')},
                    {M + 'gray_stained_glass': M + 'cyan_stained_glass'}], rubble=DEBRIS, **INFO)


# ---------------------------------------------------------------- parking garage, 24 x 22

def garage():
    w, d, mask, stair = 24, 22, rect(0, 1, 23, 20), (3, 13)

    def storey(seed, below, ground=False, top=False, cars=()):
        p = Tower(w, 4 if not top else 7, d)
        p.fill(0, 0, 1, 23, 0, 20, lambda x, y, z: WHITE if x in (6, 9, 12, 15) and (z < 7 or z > 14) and 1 < z < 20 else GRAY if (x + z) % 7 else T + 'asphalt')
        # parapets, mesh, columns
        for x, z in edge(mask):
            col = z in (1, 20) and x % 6 == (5 if x > 11 else 0) or x in (0, 23) and z in (7, 14)
            p.set(x, 0, z, CON)
            p.fill(x, 1, z, x, 3 if not top else 1, z, CON) if col and not top else p.set(x, 1, z, CON)
            if not col and not top and z in (1, 20):
                p.set(x, 3, z, A + 'metal_vent') if x % 2 else None
        if not top:
            for x in (6, 17):
                for z in (7, 14):
                    p.fill(x, 1, z, x, 3, z, CON)
        p.rooms[0] = {(x, z) for x in range(1, 23) for z in range(2, 20)} - rect(1, 12, 5, 19)
        # ramp to the next deck
        if not top:
            for i in range(8):
                for x in range(18, 22):
                    y, half = 1 + i // 2, i % 2 == 0
                    p.fill(x, 1, 4 + i, x, min(y, 3), 4 + i, CON)
                    if half and y < 4:
                        p.set(x, y, 4 + i, slab(CON))
        if below:
            for i in range(8):
                for x in range(18, 22):
                    p.set(x, 0, 4 + i, AIR if i < 6 else slab(CON) if i == 6 else GRAY)
            for z in range(4, 11):
                p.set(17, 1, z, A + 'metal_railing[east=true]')
            for x in range(18, 22):
                p.set(x, 1, 3, A + 'metal_railing[south=true]')
            p.rooms[0] -= rect(18, 4, 21, 10)
        # stairs in a glazed house
        p.well(*stair, 'south', below=below, up=not top, width=2)
        p.ring(1, 1, 12, 5, 3, 19, WHITE)
        p.fill(2, 1, 12, 2, 2, 12, None)
        p.door(2, 1, 12, 'south', M + 'iron_door', open_=True)
        p.fill(1, 4, 12, 5, 4, 19, slab(CON)) if top else None
        q = rng(seed)
        for x, z, kind, colour in cars:
            part = props.sedan(colour) if kind == 's' else props.hatchback() if kind == 'h' else props.van() if kind == 'v' else props.pickup()
            copy(p, x, 1, z, part)
        return p

    def trace(p, spawner=False):
        """People slept here after the outbreak."""
        for x, z, b in ((8, 18, M + 'red_carpet'), (9, 18, M + 'white_carpet'), (8, 16, M + 'blue_carpet'), (9, 16, M + 'white_carpet'), (11, 17, M + 'campfire[lit=false,facing=north]'),
                        (12, 19, M + 'barrel[facing=up]'), (13, 19, F + 'cardboard_crate[facing=north]'), (7, 19, R + 'red_cooler[facing=south,open=true]'), (13, 17, R + 'blue_stool')):
            p.put(x, 1, z, b)
        if spawner:
            p.put(14, 1, 19, M + 'spawner')
        return p

    base = storey('gar0', None, True, cars=((2, 8, 's', 'white'),))
    for x in range(10, 18):
        base.fill(x, 1, 1, x, 3, 1, None)
        base.set(x, 0, 0, T + 'asphalt')
        base.set(x, 0, 1, T + 'asphalt')
        base.set(x, 3, 1, T + 'yellow_concrete' if x % 2 else T + 'black_concrete')
        base.rooms[0] |= {(x, 0), (x, 1)}
    base.fill(14, 0, 1, 14, 2, 1, T + 'yellow_concrete')
    base.fill(14, 1, 2, 14, 2, 3, GLASS)
    base.fill(14, 1, 4, 14, 1, 4, T + 'yellow_concrete')
    base.set(3, 1, 4, M + 'barrel[facing=up]')
    base.put(4, 1, 4, F + 'cardboard_crate[facing=west]')
    floors = [trace(storey('gar1', 4, cars=((8, 3, 's', 'blue'), (1, 3, 'h', '')))),
              storey('gar2', 4, cars=((9, 16, 'v', ''), (2, 3, 's', 'green'), (8, 8, 's', 'light_gray')))]
    floors[1].put(16, 1, 18, M + 'barrel[facing=up]')
    floors[1].put(16, 1, 19, M + 'spawner')
    roof = storey('gar3', 4, top=True, cars=((9, 3, 'p', ''), (8, 15, 's', 'red')))
    for x in (8, 15):
        roof.fill(x, 1, 10, x, 5, 10, M + 'polished_blackstone_wall')
        roof.set(x, 6, 10, M + 'white_stained_glass')
    # blue panel with a P on the front of the stair house side
    roof.fill(1, 1, 1, 7, 6, 1, T + 'blue_concrete')
    for x, y in ((5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (4, 5), (3, 5), (3, 4), (3, 3), (4, 3)):
        roof.set(x, y, 1, WHITE)
    build('metro_garage', base, floors, roof, category='industrial', zones=['core', 'mid', 'edge'], weight=6, max=5, min_floors=1, max_floors=5, min_development=0,
          variants=[{}, {T + 'concrete': T + 'light_gray_concrete', T + 'concrete_slab': T + 'light_gray_concrete_slab'}], rubble=DEBRIS, **INFO)


# ---------------------------------------------------------------- building site with a tower crane, 34 x 34

def site():
    w, d, stair = 34, 34, (5, 20)
    slabmask = rect(2, 9, 19, 31)
    yellow = T + 'yellow_concrete'

    def frame(p, y, part, h=4):
        """One raw storey: slab with column grid."""
        for x, z in slabmask:
            p.set(x, y, z, CON)
        p.rooms.setdefault(y, set()).update(slabmask - rect(4, 20, 6, 25))
        for x in (3, 8, 13, 18):
            for z in (10, 17, 24, 30):
                p.fill(x, y + 1, z, x, y + h - 1, z, T + 'rebar_concrete' if part > 2 else CON)

    base = Tower(w, 8, d)
    q = rng('site')
    ground = [M + 'coarse_dirt', M + 'packed_mud', M + 'gravel', M + 'coarse_dirt']
    base.fill(0, 0, 0, 33, 0, 33, lambda x, y, z: q.choice(ground))
    base.rooms[0] = rect(1, 1, 32, 32)
    # hoarding with a gate
    for x, z in edge(rect(0, 0, 33, 33)):
        if not (z == 0 and 22 <= x <= 27):
            base.fill(x, 1, z, x, 2, z, WHITE if (x + z) % 6 else T + 'orange_concrete')
    base.rooms[0] |= {(x, 0) for x in range(22, 28)}
    for x in (21, 28):
        base.fill(x, 1, 0, x, 3, 0, yellow)

    def stairs(p, y, below, up=True):
        p.well(*stair, 'south', y=y, below=below, up=up, width=2)

    frame(base, 4, 1)
    frame(base, 0, 0)
    stairs(base, 4, 'in')
    base.up(5, 21, 'south', 0, 4, 2)
    base.fill(4, 0, 20, 6, 0, 25, CON)
    for x in (5, 6):
        for z in (21, 22, 23):
            base.set(x, 4, z, AIR)
        base.set(x, 4, 24, T + 'concrete_stairs[facing=south,half=bottom]')
    base.rooms[0] |= {(4, z) for z in range(20, 26)}
    # half finished block walls on the ground storey, workers' camp behind them
    for x in range(9, 13):
        base.fill(x, 1, 24, x, 1 + x % 3, 24, M + 'cobblestone')
    for z in range(25, 30):
        base.fill(8, 1, z, 8, 1 + z % 3, z, M + 'cobblestone')
    for x, z, b in ((10, 27, M + 'campfire[lit=false,facing=north]'), (9, 28, M + 'gray_carpet'), (9, 29, M + 'white_carpet'), (11, 29, M + 'green_carpet'), (12, 29, M + 'white_carpet'),
                    (12, 26, R + 'spruce_chair[facing=east,tucked=false]'), (15, 29, M + 'chest[facing=north]'), (16, 29, F + 'wooden_crate[facing=north]'), (15, 28, M + 'spawner')):
        base.set(x, 1, z, b)
    # materials: pipes, steel, pallets, mixer
    for k in range(3):
        base.fill(23, 1, 24 + 2 * k, 30, 1, 24 + 2 * k, B + 'large_pipes')
    base.fill(24, 2, 25, 29, 2, 25, B + 'large_pipes')
    base.fill(22, 1, 30, 30, 1, 31, T + 'rebar_concrete')
    for x, z in ((22, 20), (24, 21), (30, 21)):
        base.fill(x, 1, z, x + 1, 1 + x % 2, z + 1, M + 'bricks')
    # two site cabins, one on the other, with outside stairs
    for y, c in ((0, T + 'blue_concrete'), (4, LIGHT)):
        base.fill(3, y, 2, 12, y, 6, M + 'spruce_planks')
        base.ring(3, y + 1, 2, 12, y + 3, 6, c)
        base.fill(4, y + 2, 2, 6, y + 2, 2, M + 'gray_stained_glass_pane')
        base.fill(9, y + 2, 6, 11, y + 2, 6, M + 'gray_stained_glass_pane')
        base.fill(8, y + 1, 3, 8, y + 3, 5, M + 'white_concrete')
        base.fill(8, y + 1, 4, 8, y + 2, 4, None)
        base.door(8, y + 1, 4, 'east', M + 'birch_door', open_=True)
        base.fill(12, y + 1, 4, 12, y + 2, 4, None)
        base.door(12, y + 1, 4, 'west', M + 'iron_door', open_=True)
        base.rooms.setdefault(y, set()).update(rect(4, 3, 7, 5) | rect(9, 3, 11, 5) | {(8, 4), (12, 4)})
    base.fill(3, 7, 2, 12, 7, 6, LIGHT)
    for y, t in ((0, 'HPf.*i.R\nC.......\nSS.f*x.R'), (4, 'mM.p*hh$\n........\nKkOF*HC.')):
        base.plan(y, t.replace('*', ' '), f'cabin{y}', at=(4, 3))
        for z in (3, 5):
            base.fill(8, y + 1, z, 8, y + 3, z, M + 'white_concrete')
        base.fill(8, y, 3, 8, y, 5, M + 'spruce_planks')
    for i in range(4):
        base.set(13, 1 + i, 8 - i, T + 'concrete_stairs[facing=north,half=bottom]')
        base.set(14, 1 + i, 8 - i, T + 'concrete_stairs[facing=north,half=bottom]')
    for x in (13, 14):
        base.set(x, 4, 4, A + 'metal_catwalk')
        base.set(x, 4, 5, T + 'concrete_stairs[facing=north,half=bottom]')
    # toilets, digger
    for z in (3, 6):
        base.ring(30, 1, z, 32, 3, z + 2, T + 'cyan_concrete')
        base.fill(30, 1, z + 1, 30, 2, z + 1, None)
        base.set(31, 1, z + 1, R + 'white_toilet[facing=east]')
        base.door(30, 1, z + 1, 'east', M + 'birch_door', open_=True)
        base.fill(30, 3, z, 32, 3, z + 2, slab(WHITE))
    for x in (22, 25):
        base.fill(x, 1, 5, x, 1, 9, M + 'black_concrete')
    base.fill(22, 2, 5, 25, 2, 9, yellow)
    base.fill(22, 3, 5, 23, 4, 7, M + 'gray_stained_glass')
    base.fill(22, 5, 5, 23, 5, 7, yellow)
    base.fill(24, 3, 8, 25, 3, 9, yellow)
    for k, (yy, zz) in enumerate(((3, 6), (4, 5), (5, 4), (5, 3), (4, 2), (3, 2), (2, 2))):
        base.set(25, yy, zz, yellow if k < 6 else T + 'black_concrete')

    top = Tower(w, 40, d)
    for i in range(3):
        frame(top, 4 * i, 2 + i)
    for i in (2, 1, 0):
        stairs(top, 4 * i, 'in' if i else 4, up=i < 2)
        if i < 2:
            for x in (5, 6):
                for z in (21, 22, 23):
                    top.set(x, 4 * i + 4, z, AIR)
                top.set(x, 4 * i + 4, 24, T + 'concrete_stairs[facing=south,half=bottom]')
    # rebar and formwork on the last slab
    for x in (3, 8, 13, 18):
        for z in (10, 17, 24, 30):
            top.fill(x, 9, z, x, 11, z, M + 'iron_bars')
    top.fill(12, 9, 26, 17, 10, 26, M + 'spruce_planks')
    top.fill(12, 9, 28, 14, 9, 29, M + 'spruce_planks')
    # scaffolding with nets on the street side
    for y in range(12):
        for x in range(2, 20):
            if x % 4 == 2:
                top.set(x, y, 8, M + 'iron_bars')
            elif y % 4 == 0:
                top.set(x, y, 8, slab(M + 'spruce', 'top'))
            elif y < 8 and x < 12:
                top.set(x, y, 8, M + 'green_stained_glass_pane')
    # tower crane: mast, jib over the frame, counterweight, cab, hook
    def mast(p, y0, y1):
        for y in range(y0, y1 + 1):
            for a in (0, 2):
                for b in (0, 2):
                    p.set(25 + a, y, 14 + b, yellow)
            if y % 3 == 0:
                for a, b in ((1, 0), (0, 1), (2, 1), (1, 2)):
                    p.set(25 + a, y, 14 + b, yellow)
            elif y % 3 == 1:
                p.set(26, y, 14, M + 'iron_bars'); p.set(26, y, 16, M + 'iron_bars')
    base.fill(23, 0, 12, 29, 1, 18, CON)
    base.rooms[0] -= rect(23, 12, 29, 18)
    mast(base, 2, 7)
    mast(top, 0, 28)
    top.fill(24, 28, 13, 28, 28, 17, GRAY)
    top.fill(24, 29, 12, 25, 30, 13, M + 'light_gray_stained_glass')
    top.fill(24, 31, 12, 25, 31, 13, yellow)
    for y in range(29, 38):
        top.set(26, y, 15, yellow)
        if y < 34:
            top.set(27, y, 15, yellow)
    for x in range(1, 33):
        for z in (14, 16):
            top.set(x, 30, z, yellow)
        if x % 2:
            top.set(x, 30, 15, M + 'iron_bars')
        if 24 > x:
            top.set(x, 31 + (x % 2 == 0), 15, yellow)
            top.set(x, 31, 15, yellow)
    for i in range(1, 8):
        top.set(26 - 2 * i, max(37 - i, 32), 15, M + 'iron_bars')
        top.set(26 - 2 * i + 1, max(37 - i, 32), 15, M + 'iron_bars')
    top.fill(30, 27, 14, 32, 30, 16, GRAY)
    top.fill(8, 17, 15, 8, 29, 15, M + 'chain[axis=y]')
    top.fill(6, 15, 15, 10, 15, 15, T + 'rebar_concrete')
    top.set(8, 16, 15, yellow)
    build('metro_building_site', base, [], top, category='industrial', zones=['core', 'mid', 'edge'], weight=6, max=3, min_floors=0, max_floors=0, min_development=.25,
          variants=[{}, swap(yellow='red'), swap(yellow='orange', blue='green')], rubble=DEBRIS, ruin=.6, **INFO)


# ---------------------------------------------------------------- factory hall, 24 x 22

def hall():
    w, d = 24, 22
    mask = rect(0, 1, 23, 20)
    sheet_, brick, red = A + 'iron_sheetmetal', M + 'bricks', T + 'red_concrete'
    p = Tower(w, 14, d)

    def skin(x, y, z, side, u):
        if y == 0:
            return CON
        if y > 7:
            return None
        if u % 6 == 5 or side in ('north', 'south') and u == 0:
            return T + 'gray_concrete'
        return brick if y < 3 else M + 'light_gray_stained_glass' if y in (5, 6) else LIGHT

    s = Sheet(w, d)
    s.room(1, 2, 7, 6, 'HPf.h.p\nC......\n....SS.\nN...c..\n.......', (4, 7)).room(1, 8, 7, 11, 'R.R.w.t\n......+\n.TT.o.t\n.CC....', (8, 10))
    s.room(1, 13, 7, 19, 'ii.ii.i\n.......\ni.x.i..\ni.x.i.i\n.......\ni.&.x.i\nii.ii.i', (8, 15))
    p.shell(0, 8, mask, skin)
    p.plan(0, s.text(), 'hall', 4, clip=mask - edge(mask), hall=M + 'smooth_stone', soft='brown', wood='spruce', lights=False)
    # upper wall of the office strip and its flat top, used as storage loft
    for x in range(1, 9):
        for z in range(2, 20):
            p.set(x, 4, z, M + 'spruce_planks' if x < 8 else CON)
    p.rooms[4] = rect(1, 2, 7, 19)
    for z in range(2, 20):
        if z not in (15, 16):
            p.set(8, 5, z, A + 'metal_railing[east=true]')
    for x, z in ((2, 3), (3, 3), (5, 5), (2, 9), (3, 10), (6, 12), (2, 18)):
        p.fill(x, 5, z, x, 5 + (x + z) % 2, z, F + 'wooden_crate[facing=east]')
    p.set(5, 5, 18, M + 'chest[facing=north]')
    for x, z, c in ((5, 8, 'blue'), (5, 10, 'green')):
        p.set(x, 5, z, f'{M}{c}_carpet')
        p.set(x + 1, 5, z, M + 'white_carpet')
    for i in range(4):
        for z in (15, 16):
            p.set(12 - i, 1 + i, z, T + 'concrete_stairs[facing=west,half=bottom]')
    p.fill(9, 1, 14, 11, 1, 14, None)
    # production line: bins, belts of catwalk, pipes, overhead crane
    for z in (4, 9):
        p.fill(12, 1, z, 20, 1, z, B + 'metalbox')
        p.fill(12, 2, z, 20, 2, z, slab(T + 'gray_concrete'))
        for x in (13, 16, 19):
            p.set(x, 2, z, F + 'cardboard_crate[facing=north]')
            p.set(x, 1, z + 1, R + 'gray_stool')
        p.fill(21, 1, z - 1, 21, 3, z + 1, B + 'old_vents')
        p.fill(21, 4, z, 21, 7, z, B + 'small_pipes')
    p.fill(16, 1, 17, 21, 2, 19, F + 'wooden_crate[facing=north]')
    p.fill(17, 2, 17, 19, 2, 18, None)
    p.set(15, 1, 19, M + 'spawner')
    p.fill(9, 7, 12, 22, 7, 12, T + 'yellow_concrete')
    p.fill(15, 6, 11, 16, 7, 13, T + 'yellow_concrete')
    p.fill(15, 4, 12, 15, 5, 12, M + 'chain[axis=y]')
    # saw-tooth roof with north lights
    for tooth in range(4):
        z0 = 1 + 5 * tooth
        for i in range(5):
            y = 12 - i
            for x in range(24):
                p.set(x, y, z0 + i, st(T + 'gray_concrete', 'north') if i else T + 'gray_concrete')
                p.set(x, y - 1, z0 + i, st(T + 'gray_concrete', 'south', 'top')) if i in (1, 2, 3) else None
            for x in (0, 23):
                p.fill(x, 8, z0 + i, x, y - 1, z0 + i, LIGHT) if y > 8 else None
        for x in range(1, 23):
            p.fill(x, 8, z0, x, 11, z0, M + 'light_gray_stained_glass' if x % 4 else GRAY)
    p.fill(3, 11, 10, 4, 13, 11, brick)
    # gate, office door, loading canopy
    for x in range(12, 18):
        for z in (0, 1):
            p.fill(x, 1, z, x, 4, z, None)
            p.set(x, 0, z, CON)
            p.rooms[0].add((x, z))
        p.set(x, 4, 1, A + 'metal_vent')
        p.set(x, 5, 0, slab(red))
    entry(p, (4,), 1)
    p.fill(1, 7, 0, 22, 7, 0, red)
    for x in (0, 5, 11, 18, 23):
        p.fill(x, 0, 0, x, 6, 0, GRAY)
    for x in range(12, 18):
        if x % 3:
            p.set(x, 0, 21, CON)
    build('metro_factory_hall', p, category='industrial', zones=['edge', 'mid'], weight=5, max=6, min_floors=0, max_floors=0, min_development=0,
          variants=[{}, swap(red='blue'), {**swap(red='green'), M + 'bricks': M + 'stone_bricks'}, swap(red='yellow')], rubble=[M + 'bricks', CON, M + 'gravel', A + 'rusted_iron_sheetmetal'], **INFO)


# ---------------------------------------------------------------- shopping centre, 44 x 36

SHOPS = {
    'clothes': 'L.R.R.R.RN\n..........\nv.v.ss.v..\n....ss....\nv.v.....X.\n....a.C.-.\nR.R.R.R.-p',
    'shoes': 'jjjj.jjjjN\n..........\nj.ss.ss.j.\n..........\njj.ss.jjX.\n....a.C.-.\njj.jjjj.-p',
    'electronics': 'V.V.V.V.VV\n..........\ns.s.HP.s..\n....CC....\ns.s.....X.\n......C.-.\nii.i&.i.-p',
    'home': 'SSp.bB.RnL\n..c.......\na.......s.\n...TT.....\nh..CC...X.\nh.....C.-.\nKkOKF.h.-.',
    'toys': 'ii.jj.i.jj\n..........\nj.i.jj.i..\n..i.jj.i..\nj.......X.\n......C.-.\nhh.xx.g.-%',
    'books': 'hhhhhhhh.a\n..........\nhh.hh.hh..\n..........\nhh.hh.. X.\n......C.-.\nS.cS.hh.-p',
    'gym': 'mM.mM.mM.p\n..........\nW.W.W.W...\n..........\nR.R.x...X.\n......C.-.\nR.R.o+w.-t'}
CAFE = """
KkOF.K.X--..TC.CT.
......C...........
.---W-W...TC.CT.p.
..................
p.CTC.CTC..CTC.x..
"""
CINEMA = """
X--.p..x..SSSS..--
..................
.C.C.C.C.C.C.C.CC.
..................
.C.C.C.C.C.C.C.C..
"""


def shop(name, h=8):
    """Shop text 10 wide, brought to the wanted depth."""
    rows = SHOPS[name].replace(' ', '.').split('\n')
    return '\n'.join(rows[:2] + ['..........'] * (h - 7) + rows[2:])


# What the chests of a shop hold when it is not the usual stock of a mall.
KINDS = {'clothes': 'clothing', 'shoes': 'clothing', 'gym': 'gym'}


def sort_stock(p, shops, food=True):
    """Names the chests of clothes shops, the gym and the food court."""
    corners = ((2, 10), (2, 19), (32, 10), (32, 19))
    for (x, y, z), block in p.cells.items():
        if split(block)[0] in (M + 'chest', M + 'barrel'):
            for name, (x0, z0) in zip(shops, corners):
                if name in KINDS and x0 <= x <= x0 + 9 and z0 <= z <= z0 + 7:
                    p.stocks[x, y, z] = KINDS[name]
            if food and 14 <= x <= 30 and 28 <= z <= 32:
                p.stocks[x, y, z] = 'cafe'
    return p


def mall():
    w, d, mask, stair, H = 44, 36, rect(1, 2, 42, 33), (21, 12), 5
    accent = T + 'magenta_concrete'

    def skin(x, y, z, side, u):
        if y == 0:
            return GRAY
        if side == 'north' and 15 <= x <= 28:
            return M + 'light_gray_stained_glass' if x % 4 != 3 else WHITE
        if side in ('north', 'south') and u % 14 in (4, 5, 6, 7) and y > 1:
            return GLASS
        return LIGHT if y in (1, 4) else WHITE

    def relief(x, y, z, side, u):
        if side == 'north' and 14 <= x <= 29:
            return accent if x in (14, 29) else None
        if side == 'north' and (x < 12 or x > 31):
            return slab(WHITE, 'top') if y == 0 else accent if u % 3 == 0 and y > 2 else None
        return LIGHT if side in ('west', 'east') and u % 7 == 3 else None

    def sheet(shops, front, back, ground):
        s = Sheet(w, d).well(*stair, rows=H + 2)
        (a, b, c, e) = shops
        s.room(2, 3, 11, 7, front[0], (12, 5, ':')).room(32, 3, 41, 7, front[1], (31, 5, ':'))
        s.room(2, 10, 11, 17, shop(a)).room(2, 19, 11, 25, shop(b, 7)).room(32, 10, 41, 17, turn(shop(c))).room(32, 19, 41, 25, turn(shop(e, 7)))
        for x in (12, 31):
            s.gap(x, 10, x, 25, 'G').gap(x, 18, x, 18, '+').gap(x, 12, x, 13).gap(x, 21, x, 22)
        s.room(2, 27, 11, 32, 'ii.ii.i..i\n..........\ni.i.xx.i.i\ni.i....i.i\n..........\nii.&i.xx.i', (9, 26), (12, 29)).room(32, 27, 41, 32, 't+t+t+w.w.\n.+.+.+....\nd+d+d+....\n..........\n..........\nt.t.t.wwqq', (31, 29), )
        s.room(14, 28, 30, 32, back).gap(15, 27, 29, 27, 'G').gap(20, 27, 22, 27)
        s.gap(13, 27, 13, 32, '+').gap(12, 27, 12, 32, '+').gap(12, 24, 12, 24, 'G')
        for x, z, k in ((13, 9, 'p'), (30, 9, 'p'), (14, 25, 'W'), (29, 25, 'p'), (18, 25, 'S'), (19, 25, 'S'), (25, 25, 'x')):
            s.put(x, z, k)
        if front[2]:
            s.put(13, 3, front[2])
        return s

    first = sheet(('clothes', 'electronics', 'home', 'books'), ('HPf.xx.ii.\nC.........\n..........\nf.........\n.R.R.&.xx.', 'ii.ii.ii.i\n..........\n..........\n.i.X-..i..\ni..C...i.i', None), '\n'.join(['.' * 17] * 5), True)
    first.put(17, 21, 'p.ss..ss.p').put(17, 23, '..X-..-X..')
    base = level(first, mask, skin, 'mall0', h=H, relief=relief, live=M + 'polished_andesite', hall=M + 'polished_diorite', soft='red')
    thin(base)
    sort_stock(base, ('clothes', 'electronics', 'home', 'books'), False)
    entry(base, (18, 20, 21, 22, 23, 25), 2, open_=2)
    # the gate for cars, and room for the ramp that basements.py cuts into the floor when there is a car park below
    for x in range(26, 32):
        for y in (1, 2, 3):
            base.set(x, y, 33, None if 26 < x < 31 else T + ('yellow_concrete' if y % 2 else 'black_concrete'))
        base.set(x, 4, 33, T + 'yellow_concrete' if x % 2 else T + 'black_concrete')
        base.rooms[0].add((x, 33)) if 26 < x < 31 else None
        base.set(x, 0, 33, T + 'asphalt')
    for x in range(14, 31):
        for z in range(28, 33):
            base.set(x, 0, z, T + 'asphalt' if z > 28 else CON)
        if 18 < x < 27:
            base.set(x, 1, 28, A + 'metal_railing[south=true]')
        if x == 18:
            for z in range(29, 33):
                base.set(x, 1, z, A + 'metal_railing[east=true]')
    for x, z, b in ((29, 28, F + 'cardboard_crate[facing=south]'), (14, 30, B + 'metalbox'), (14, 31, M + 'black_wool'), (14, 32, M + 'black_wool'),
                    (31, 34, M + 'red_concrete')):
        base.set(x, 1, z, b)
    base.set(14, 2, 30, B + 'circuit')
    for x in range(14, 30):
        base.set(x, 4, 1, WHITE)
        base.set(x, 4, 0, accent if x % 2 else WHITE)

    def upper(seed, shops, front, back, **pal):
        p = level(sheet(shops, front, back, False), mask, skin, seed, h=H, relief=relief, below=H, live=M + 'polished_andesite', hall=M + 'polished_diorite', **pal)
        keep = rect(20, 12, 22, 18)
        void = rect(16, 12, 27, 23) - keep
        for x, z in void:
            for y in range(H):
                p.set(x, y, z, AIR if y == 0 else None)
        p.rooms[0] -= void
        for x, z in grow(void) - keep:
            if (x, z) not in void:
                side = next((k for k in DIRS if (x + SIDES[k][0], z + SIDES[k][1]) in void), None)
                p.put(x, 1, z, f'{A}metal_railing[{side}=true]') if side else None
        for z in range(13, 19):
            p.set(22, 1, z, f'{A}metal_railing[east=true]') if p.get(22, 1, z) is None and z > 16 else None
        return sort_stock(thin(p), shops)

    floors = [upper('mall1', ('toys', 'gym', 'shoes', 'electronics'), ('mM.mM.z.gg\n..........\nmM........\n......l.QQ\nmM.x....QQ', 'HP.HP.f.ff\nC..C......\n..........\n..c.......\nSS.SS.p.ii', CINEMA), 'X--.h.h.h.h.hh..p\n.C...............\n....h.h.h.h.h..a.\n....h.h.h.h.h..c.\np......&.....SS.x', soft='purple'),
              upper('mall2', ('home', 'clothes', 'books', 'toys'), ('HP.HP.f.ff\nC..C......\n..........\n..........\nSS.c..p.i&', 'ss.ss.ss.i\n..........\n..........\ns..X-..s.i\ns..C...s.i', CAFE), 'KkOF.X--..TC.CT.p\n.....C...........\n---W-W-....xx....\n.......QQ.TC.CT..\np.CTC.CTC......l.', soft='orange')]
    roof = flat_roof(w, d, mask, stair, h=12, width=2, below=H, parapet=WHITE, house=WHITE, door='north')
    # glass vault over the hall
    hole = rect(16, 12, 27, 23) - rect(18, 11, 23, 19)
    for x in range(15, 29):
        for z in range(20, 25):
            y = 1 + min(x - 15, 28 - x, 3)
            roof.fill(x, 1 if z in (20, 24) else y, z, x, y, z, WHITE if x % 4 == 3 else GLASS)
            if 15 < x < 28 and 20 < z < 24:
                roof.set(x, 0, z, AIR)
    roof.rooms[0] -= rect(15, 20, 28, 24)
    for x, z in ((4, 8), (4, 14), (4, 20), (33, 8), (33, 14), (33, 20)):
        roof.unit(x, 1, z, 5, 3)
    roof.fill(12, 1, 2, 31, 1, 2, accent)
    roof.fill(12, 2, 2, 31, 9, 2, WHITE)
    roof.fill(12, 10, 2, 31, 10, 2, accent)
    write(roof, 28, 3, 2, 'MALL', accent, -1)
    for x in (12, 21, 31):
        roof.fill(x, 1, 3, x, 6, 3, M + 'iron_bars')
    build('metro_mall', base, floors, roof, category='retail', role='mall', zones=['core', 'mid', 'edge'], weight=8, max=2, min_floors=1, max_floors=3, min_development=0,
          variants=[{}, swap(magenta='cyan'), swap(magenta='orange'), swap(magenta='yellow', white='gray')], rubble=DEBRIS, **INFO)


def main():
    office_tower()
    garage()
    site()
    hall()
    mall()


if __name__ == '__main__':
    main()
    report()