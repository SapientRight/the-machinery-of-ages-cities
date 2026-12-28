"""Mega city, the skyline: supertall towers, office pair, setback tower, stacked-balcony residences."""
from metropolis_tower import *

INFO = dict(tiers=['mega'], styles=['mega_strait'])
CONCRETE = [T + 'rebar_concrete', T + 'concrete', M + 'cobblestone', M + 'gravel']


def fit(base, roof, floor=4):
    """Most floors that stay below the height limit."""
    return (LIMIT - base.h - roof.h) // floor


# ---------------------------------------------------------------- Crown Tower, 30 x 30

def crown_tower():
    white, glass = T + 'white_concrete', M + 'light_blue_stained_glass'

    def skin(x, y, z, side, u):
        if y == 0:
            return T + 'gray_concrete'
        return T + 'gray_concrete' if u % 3 == 2 else M + 'cyan_stained_glass' if y == 1 else glass

    def relief(x, y, z, side, u):
        """Fins on the ring beside the wall, slab edges between them."""
        if side == 'corner':
            return white
        if (u - 2) % 3 == 0:
            return white
        return slab(T + 'light_gray_concrete', 'top') if y == 0 else None

    d = Design(30, 30, 'B', (3, 3), notch(2, 2, 27, 27, 3), skin, relief, wood='dark_oak', wood2='spruce', soft='blue', soft2='light_gray')

    def giant(p):
        """Paired columns two cells deep, all the way up."""
        for y in range(p.h):
            for a in (9, 20):
                for b in (0, 29):
                    p.set(a, y, b, white)
                    p.set(b, y, a, white)
                    p.set(a, y, 1 if b == 0 else 28, white)
                    p.set(1 if b == 0 else 28, y, a, white)
        return p

    lobby = lambda x, y, z, side, u: T + 'gray_concrete' if y == 0 or u % 6 == 2 or y == 7 else M + 'light_gray_stained_glass'
    base = giant(d.base('crown', lobby, lambda x, y, z, side, u: white if u % 6 == 2 or side == 'corner' else slab(white, 'top') if y == 7 else None, canopy=None))
    for x in range(10, 20):
        base.put(x, 4, 1, slab(white))
        base.put(x, 4, 0, slab(white))
    floors = [giant(d.storey(t, f'crown{i}', **pal)) for i, (t, pal) in enumerate((
        (plates.OFFICE_B1, {}), (plates.OFFICE_B2, dict(soft='red', wood='birch')), (plates.HOME_B1, dict(live=M + 'spruce_planks', soft='orange'))))]

    s1, s2, s3 = notch(4, 4, 25, 25, 2), notch(6, 6, 23, 23, 2), notch(8, 9, 21, 20, 1)

    def deco(p, y):
        # lattice of fins closing in on the mast
        for mask, y0, y1 in ((notch(2, 2, 27, 27, 3), 0, 9), (s1, 9, 17), (s2, 17, 25)):
            for x, z in edge(mask):
                u = x if z in (min(b for a, b in mask), max(b for a, b in mask)) else z
                if u % 3 == 2 or (x, z) in notch(0, 0, 29, 29, 9):
                    for yy in range(y0, min(y1, p.h)):
                        if p.get(x, yy, z) is None and u % 3 == 2:
                            p.set(x, yy, z, white)
        for a in (9, 20):
            for b in (1, 28):
                p.fill(a, 0, b, a, 13, b, white)
                p.fill(b, 0, a, b, 13, a, white)
        p.unit(9, y + 1, 9, 3, 1)
        spire(p, 14, 14, y + 5, steps=(5, 8))

    roof = d.crown([(s1, 'club', skin, relief), (s2, 'dining', skin, relief), (s3, 'plant', curtain(A + 'metal_vent', white, white, 3), None)], 28, deco=deco, seed='crowntop')
    build('mega_crown_tower', base, floors, roof, category='office', zones=['core'], weight=12, max=5, min_development=.4, min_floors=28, max_floors=fit(base, roof),
          variants=[{}, {M + 'light_blue_stained_glass': M + 'blue_stained_glass'}, {T + 'white_concrete': T + 'light_gray_concrete', T + 'white_concrete_slab': T + 'light_gray_concrete_slab'}],
          rubble=CONCRETE, **INFO)


# ---------------------------------------------------------------- Lattice Tower, 28 x 28

def lattice_tower():
    steel, glass = T + 'light_gray_concrete', M + 'cyan_stained_glass'

    def skin(x, y, z, side, u):
        return T + 'black_concrete' if y == 0 else glass

    def lattice(offset):
        def relief(x, y, z, side, u):
            if side == 'corner':
                return steel
            v, h = u - 2, offset + y
            return steel if (2 * v + h) % 16 < 2 or (2 * v - h) % 16 < 2 else None
        return relief

    d = Design(28, 28, 'B', (2, 2), rect(1, 1, 26, 26), skin, None, corewall=T + 'gray_concrete', wood='spruce', soft='cyan', soft2='white')
    base = d.base('lattice', lambda x, y, z, side, u: T + 'black_concrete' if y in (0, 7) or u % 5 == 1 else M + 'gray_stained_glass', lattice(0), canopy=steel)
    texts = [(plates.OFFICE_B2, {}), (plates.OFFICE_B1, dict(soft='green')), (plates.HOME_B2, dict(soft='red')), (plates.OFFICE_B1, dict(wood='birch', soft='orange', live=M + 'stripped_oak_log'))]
    # show and game take floors[part % 4], so part 1 is the second text; the lattice repeats every 4 storeys
    floors = [d.storey(t, f'lattice{i}', relief=lattice(4 * i + 4), **pal) for i, (t, pal) in enumerate(texts)]
    cut_ = lambda k: rect(1, 1 + k, 26, 26)

    def deco(p, y):
        # slanted glass sail above the last storeys
        for x in range(1, 27):
            for yy in range(0, p.h):
                z = 1 + yy // 2
                if z <= 9 and yy < 18:
                    p.set(x, yy, z, steel if x % 5 == 1 or yy % 8 == 0 else glass)
                    if yy % 2 and z + 1 < 27 and p.get(x, yy, z + 1) is None:
                        p.set(x, yy, z + 1, steel) if x % 5 == 1 else None
        for x in (1, 26):
            for z in range(1, 27):
                for yy in range(0, min(p.h, 18)):
                    if z > 1 + yy // 2 and p.get(x, yy, z) is None:
                        p.set(x, yy, z, steel if z % 6 == 2 or yy % 8 == 0 else glass)
        for x in range(1, 27):
            for yy in range(y, 18):
                if p.get(x, yy, 26) is None:
                    p.set(x, yy, 26, steel if x % 5 == 1 or yy % 8 == 0 else glass)
        p.unit(4, y + 1, 21, 4, 2)
        p.unit(19, y + 1, 21, 4, 2)
        p.antenna(8, y + 5, 20, 12)
        p.antenna(19, y + 5, 20, 8)

    roof = d.crown([(cut_(2), 'lounge', skin, None), (cut_(4), 'desks', skin, None), (cut_(6), 'plant', skin, None)], 16, deco=deco, seed='latticetop')
    build('mega_lattice_tower', base, floors, roof, category='office', zones=['core'], weight=12, max=5, min_development=.35, min_floors=26, max_floors=fit(base, roof),
          variants=[{}, {M + 'cyan_stained_glass': M + 'blue_stained_glass'}, {M + 'cyan_stained_glass': M + 'gray_stained_glass', T + 'light_gray_concrete': T + 'white_concrete'}],
          rubble=CONCRETE, **INFO)


# ---------------------------------------------------------------- Needle, 24 x 22

def needle():
    rib, glass = T + 'white_concrete', M + 'gray_stained_glass'

    def skin(x, y, z, side, u):
        if y == 0:
            return T + 'black_concrete'
        return T + 'gray_concrete' if u % 4 == 1 else glass

    def relief(x, y, z, side, u):
        if side == 'corner':
            return None
        if u % 4 == 1:
            return rib
        return slab(T + 'gray_concrete') if y == 0 else None

    mask = cut(1, 1, 22, 20, 3)
    d = Design(24, 22, 'A', (2, 2), mask, skin, relief, wood='birch', soft='light_gray', soft2='yellow')
    base = d.base('needle', lambda x, y, z, side, u: T + 'black_concrete' if y in (0, 4) or u % 4 == 1 else M + 'light_gray_stained_glass',
                  lambda x, y, z, side, u: rib if side != 'corner' and u % 4 == 1 else None, canopy=T + 'black_concrete', doors=2)
    floors = [d.storey(t, f'needle{i}', **pal) for i, (t, pal) in enumerate(((plates.OFFICE_A1, {}), (plates.OFFICE_A2, dict(soft='blue')), (plates.OFFICE_A3, dict(wood='oak'))))]
    s1, s2, s3 = cut(3, 3, 20, 18, 3), cut(5, 5, 18, 16, 1), cut(6, 6, 16, 15, 1)

    def deco(p, y):
        for mask_, y0, y1 in ((mask, 0, 6), (s1, 6, 12), (s2, 12, 17)):
            for x, z in edge(mask_):
                side = z in (min(b for a, b in mask_), max(b for a, b in mask_))
                if (x if side else z) % 4 == 1:
                    for yy in range(y0, y1):
                        p.put(x, yy, z, rib)
        for k in range(6):
            for x, z in edge(rect(7 + k // 2, 7 + k // 2, 15 - k // 2, 14 - k // 2)):
                p.put(x, y + 5 + k, z, rib if (x + z) % 2 else glass)
        spire(p, 11, 11, y + 10, steps=(4, 6))

    roof = d.crown([(s1, 'dining', skin, relief), (s2, 'lounge', skin, relief), (s3, 'plant', curtain(A + 'metal_vent', rib, rib, 4, 1), None)], 27, deco=deco, seed='needletop')
    build('mega_needle', base, floors, roof, category='office', zones=['core', 'mid'], weight=12, max=8, min_development=.3, min_floors=20, max_floors=fit(base, roof),
          variants=[{}, {M + 'gray_stained_glass': M + 'blue_stained_glass'}, {M + 'gray_stained_glass': M + 'cyan_stained_glass'}, {**swap(white='brown'), M + 'gray_stained_glass': M + 'black_stained_glass'}],
          rubble=CONCRETE, **INFO)


# ---------------------------------------------------------------- Stagger residences, 24 x 22

def stagger():
    white = T + 'white_concrete'

    def skin(x, y, z, side, u):
        if y == 0:
            return white
        if u % 7 == 3:
            return M + 'dark_oak_planks'
        return M + 'gray_stained_glass' if u % 7 in (0, 1, 5, 6) or y == 3 else T + 'light_gray_concrete' if y == 1 else M + 'gray_stained_glass'

    def balconies(shift):
        def relief(x, y, z, side, u):
            on = side != 'corner' and (u + shift) % 10 < 6
            if y == 0:
                return white if on or side == 'corner' else slab(white, 'top')
            if on and y == 1:
                out = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[side]
                return f'{C}framed_glass_trapdoor[facing={out},half=bottom,open=true]'
            return white if on and y < 4 and (u + shift) % 10 == 0 else None
        return relief

    d = Design(24, 22, 'A', (2, 2), rect(1, 1, 22, 20), skin, None, corewall=M + 'white_concrete', wood='oak', soft='light_gray', soft2='green', live=M + 'oak_planks')

    def homes(text, seed, shift, **pal):
        p = d.storey(text, seed, relief=balconies(shift), **pal)
        for x, z, f in ((6, 1, 'south'), (17, 1, 'south'), (8, 20, 'south'), (15, 20, 'south')):
            zz = 0 if z == 1 else 21
            if p.get(x, 1, zz) and 'trapdoor' in p.get(x, 1, zz) or p.get(x, 0, zz) == white:
                p.door(x, 1, z, f, C + 'framed_glass_door')
        return p

    base = d.base('stagger', lambda x, y, z, side, u: M + 'dark_oak_planks' if u % 7 == 3 or y == 7 else T + 'gray_concrete' if y in (0, 4) else M + 'light_gray_stained_glass',
                  lambda x, y, z, side, u: white if side == 'corner' or u % 7 == 3 else slab(white, 'top') if y == 7 else None, canopy=white)
    floors = [homes(plates.HOME_A1, 'stag1', 0), homes(plates.HOME_A2, 'stag2', 5, soft='blue', live=M + 'birch_planks'),
              homes(plates.HOME_A1, 'stag3', 3, soft='red', wood='spruce', wood2='birch'), homes(plates.HOME_A2, 'stag4', 8, soft='yellow')]
    s1, s2 = rect(3, 3, 20, 18), rect(5, 5, 17, 16)

    def deco(p, y):
        for x in range(1, 23):
            for z in range(1, 21):
                if (x in (1, 22) or z in (1, 20)) and x % 4 == 1 and z in (1, 20):
                    p.fill(x, 1, z, x, 5, z, white)
        for z in (1, 20):
            p.fill(1, 6, z, 22, 6, z, white)
        for x in (1, 22):
            p.fill(x, 6, 1, x, 6, 20, white)
        for x, z in ((2, 5), (2, 6), (21, 12), (21, 13)):
            p.put(x, 1, z, F + 'deck_chair[facing=south,color=white]')
        for x in (3, 7, 16, 20):
            p.put(x, 1, 2, M + 'potted_azalea_bush')
        p.unit(14, y + 1, 6, 3, 2)

    roof = d.crown([(s1, 'lounge', skin, None), (s2, 'plant', curtain(A + 'metal_vent', white, white, 4, 1), None)], 7, deco=deco, seed='stagtop')
    build('mega_stagger_residences', base, floors, roof, category='residential', zones=['core', 'mid'], weight=14, max=11, min_development=.2, min_floors=12, max_floors=36,
          variants=[{}, {M + 'dark_oak_planks': T + 'orange_concrete'}, {**swap(white='light_gray'), M + 'dark_oak_planks': T + 'cyan_concrete'}, {M + 'dark_oak_planks': T + 'black_concrete'}],
          rubble=CONCRETE, **INFO)


# ---------------------------------------------------------------- Setback tower, 24 x 22

def setback():
    stone, dark = C + 'cut_limestone', M + 'gray_stained_glass'

    def skin(x, y, z, side, u):
        if u % 3 == 0:
            return stone
        return T + 'brown_concrete' if y in (0, 1) else dark

    def relief(x, y, z, side, u):
        return stone if side == 'corner' or u % 3 == 0 else None

    d = Design(24, 22, 'A', (2, 2), rect(1, 1, 22, 20), skin, relief, corewall=T + 'light_gray_concrete', wood='dark_oak', wood2='dark_oak', soft='brown', soft2='red')
    base = d.base('setback', lambda x, y, z, side, u: M + 'polished_deepslate' if u % 6 == 3 or y in (0, 4, 7) else M + 'light_gray_stained_glass',
                  lambda x, y, z, side, u: M + 'polished_deepslate' if side == 'corner' or u % 6 == 3 else slab(stone, 'top') if y == 7 else None, canopy=T + 'brown_concrete')
    floors = [d.storey(t, f'setback{i}', **pal) for i, (t, pal) in enumerate(((plates.OFFICE_A1, dict(soft='green')), (plates.HOTEL_A, dict(live=M + 'red_wool')), (plates.OFFICE_A2, {})))]
    m1, m2, m3 = rect(3, 3, 20, 18), rect(4, 4, 19, 17), rect(5, 5, 17, 16)

    def deco(p, y):
        for mask, y0, y1 in ((m1, 8, 10), (m2, 16, 18), (m3, 20, 22)):
            for x, z in edge(mask):
                if (x + z) % 3 == 0:
                    for yy in range(y0, y1):
                        p.put(x, yy, z, stone)
        for k in range(4):
            for x, z in edge(rect(7 + k, 7 + k // 2, 15 - k, 14 - k // 2)):
                p.put(x, y + 5 + k, z, stone if k < 3 else T + 'brown_concrete')
        p.antenna(11, y + 9, 10, 6)

    ring = lambda m: (m, 'desks', skin, None)
    roof = d.crown([ring(m1), (m1, 'dining', skin, None), ring(m2), (m2, 'lounge', skin, None), (m3, 'plant', skin, None)], 14, deco=deco, seed='setbacktop', parapet=stone)
    build('mega_setback_tower', base, floors, roof, category='office', zones=['core', 'mid'], weight=14, max=11, min_development=.2, min_floors=8, max_floors=26,
          variants=[{}, {C + 'cut_limestone': M + 'bricks', C + 'cut_limestone_slab': M + 'brick_slab'}, {C + 'cut_limestone': T + 'light_gray_concrete', C + 'cut_limestone_slab': T + 'light_gray_concrete_slab'}],
          rubble=[C + 'cut_limestone', T + 'concrete', M + 'gravel', M + 'cobblestone'], **INFO)


# ---------------------------------------------------------------- Office pair, 44 x 22

def office_pair():
    """Two slabs on a common plinth, linked by a bridge on one storey in three."""
    fin, glass = T + 'white_concrete', M + 'cyan_stained_glass'

    def skin(x, y, z, side, u):
        if side in ('west', 'east'):
            return fin if z in (1, 20) else T + 'light_gray_concrete' if z % 6 or y == 0 else glass
        return T + 'gray_concrete' if y == 0 else T + 'cyan_concrete' if y == 1 else glass

    def relief(x, y, z, side, u):
        if side in ('north', 'south'):
            return fin if (u - 1) % 22 % 2 == 0 or y == 0 else None
        return fin if side == 'corner' else None

    left, right = (Design(44, 22, 'C', (o, 2), rect(o - 1, 1, o + 16, 20), skin, relief, wood='birch', soft=c, soft2='light_gray') for o, c in ((2, 'blue'), (26, 'green')))

    def pair(a, b, seed, bridge=False, **pal):
        p = left.storey(a, seed + 'l', **pal)
        right.storey(b, seed + 'r', part=p, **pal)
        if bridge:
            for z in range(5, 9):
                for x in range(19, 25):
                    p.set(x, 0, z, T + 'gray_concrete')
                    if z in (5, 8):
                        p.fill(x, 1, z, x, 3, z, glass if x % 2 else fin)
            for x in (18, 19, 24, 25):
                for z in (6, 7):
                    p.fill(x, 1, z, x, 2, z, None)
                    p.set(x, 3, z, fin)
            p.rooms[0] |= {(x, z) for x in range(19, 25) for z in (6, 7)}
        return thin(p)

    lob = lambda x, y, z, side, u: T + 'gray_concrete' if y in (0, 4) or u % 4 == 1 else M + 'light_gray_stained_glass'

    def plinth():
        p = None
        for des, seed in ((left, 'pairl'), (right, 'pairr')):
            q = des.base(seed, lob, None, canopy=None, doors=0)
            if p is None:
                p = q
            else:
                p.cells.update(q.cells)
                for y, s in q.rooms.items():
                    p.rooms.setdefault(y, set()).update(s)
        return p

    def doors(p, x):
        for zz, z in ((0, 1), (21, 20)):
            for k in (0, 1):
                p.fill(x + k, 1, z, x + k, 2, z, None)
                p.door(x + k, 1, z, 'south' if zz == 0 else 'north', C + 'framed_glass_door', hinge='left' if k == 0 else 'right', open_=k == 0)

    base = plinth()
    for x in range(20, 24):
        for z in range(1, 21):
            base.cells = {c: b for c, b in base.cells.items() if not (c[0] == x and c[2] == z)}
    for x in range(20, 24):
        for z in range(1, 21):
            base.set(x, 0, z, M + 'polished_andesite')
    base.rooms[0] = {c for c in base.rooms[0] if not 19 < c[0] < 24}
    for o in (9, 33):
        doors(base, o)
    # glass hall between the slabs and a deep canopy
    for z in range(4, 18):
        for x in range(20, 24):
            base.set(x, 7, z, M + 'light_gray_stained_glass' if (x + z) % 4 else fin)
    for x in range(1, 43):
        base.put(x, 4, 0, slab(fin))
        base.put(x, 7, 0, fin if x % 2 else slab(fin, 'top'))
        base.put(x, 7, 21, fin if x % 2 else slab(fin, 'top'))
    for x, z in ((21, 7), (22, 7), (21, 14), (22, 14)):
        base.set(x, 1, z, M + 'oak_leaves[persistent=true]')
    for x in range(44):
        for z in (0, 21):
            base.set(x, 0, z, T + 'concrete')
            base.rooms[0].add((x, z))
    thin(base)
    texts = [(plates.OFFICE_C1, plates.OFFICE_C2), (plates.OFFICE_C2, plates.OFFICE_C1), (plates.OFFICE_C1, plates.HOTEL_C)]
    floors = [pair(a, b, f'pair{i}', bridge=i == 1, live=M + ('birch_planks', 'spruce_planks', 'oak_planks')[i]) for i, (a, b) in enumerate(texts)]
    roof = None
    for des, seed in ((left, 'pairtl'), (right, 'pairtr')):
        q = des.crown([(des.mask, 'plant', lambda x, y, z, s, u: fin if y == 0 or u % 2 else A + 'metal_vent', relief)], 8, seed=seed, parapet=fin)
        roof = q if roof is None else roof
        if q is not roof:
            roof.cells.update(q.cells)
            for y, s in q.rooms.items():
                roof.rooms.setdefault(y, set()).update(s)
    for x in (1, 18, 25, 42):
        roof.fill(x, 5, 1, x, 7, 20, fin)
    helipad(roof, 10, 9, 10, 4) if roof.h > 9 else None
    roof.antenna(15, 9, 8, 3)
    build('mega_office_pair', base, floors, roof, category='office', zones=['core', 'mid'], weight=10, max=6, min_development=.25, min_floors=12, max_floors=28,
          variants=[{}, {M + 'cyan_stained_glass': M + 'blue_stained_glass', **swap(cyan='blue')}, {M + 'cyan_stained_glass': M + 'gray_stained_glass', **swap(cyan='gray')}],
          rubble=CONCRETE, **INFO)


def main():
    crown_tower()
    lattice_tower()
    needle()
    stagger()
    setback()
    office_pair()


if __name__ == '__main__':
    main()
    report()
