"""medium_eixample: tall flats with iron balconies, shutters and glazed bays, plus a whole block around a courtyard."""
from midcity_lib import *
from midcity_rooms import *

INFO = dict(tiers=['medium'], styles=['medium_eixample'])
STONE, TRIM = IA + 'sandy_bricks', con('white')
METAL = IA + 'metal_door'
STAIR = TRIM + '_stairs'
TONES = [{STONE: STONE}, {STONE: 'minecraft:yellow_terracotta', STONE + '_stairs': STAIR}, {STONE: con('pink'), STONE + '_stairs': con('pink') + '_stairs'},
         {STONE: IA + 'ash_bricks', STONE + '_stairs': IA + 'ash_bricks_stairs', 'minecraft:spruce_trapdoor': 'minecraft:dark_oak_trapdoor'},
         {STONE: 'minecraft:white_terracotta', STONE + '_stairs': STAIR, 'minecraft:spruce_trapdoor': 'minecraft:warped_trapdoor'}]
RUBBLE = [STONE, TRIM, 'minecraft:cobblestone', 'minecraft:gravel']
le = letters(STONE, TRIM, 'dark_oak_planks', O=TRIM, j='spruce_trapdoor[facing=@o,half=bottom,open=true]', d=con('gray'), y=con('yellow'), z=IA + 'metal_plate_block', q='white_stained_glass')


def flats():
    """16 x 22, five to eight storeys: iron balconies, shutters and a glazed bay, cornice, shop below."""
    W, D, f, b = 16, 22, 2, 20
    core = Core(8)

    def base(kind=None):
        r, p = rng(f'eixample ground {kind}' if kind else 'eixample ground'), Piece(W, 5, D)
        shell(p, 0, 5, f, b, STONE, IA + 'ceramic_floortiles', TRIM)
        core.up(p, 0, 5)
        p.fill(0, 0, 0, W - 1, 0, 1, 'smooth_stone'), p.fill(0, 0, 21, W - 1, 0, 21, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        v.face([bar(W, '='), bar(W, '#', (2, 5, '%'), (8, 14, '%')), bar(W, '#', (2, 5, '%'), (3, 4, 'V'), (8, 14, 'V'), (10, 11, '_')), bar(W, '#', (2, 5, '%'), (3, 4, '_'), (8, 14, 'V'), (10, 11, '_'))], 4, f, le)
        v.set(3, 3, f, le['V']), v.set(4, 3, f, le['V'])
        v.door(3, f, 'i', 'dark_oak_door', open_=True), v.door(4, f, 'i', 'dark_oak_door', hinge='right')
        v.door(10, f, 'i', 'spruce_door', open_=True), v.door(11, f, 'i', 'spruce_door', hinge='right')
        for u in (0, 1, 6, 7, 15):
            v.fill(u, 1, 1, u, 3, 1, STONE), v.set(u, 4, 1, le['C'])
        v.face([bar(W, '.', (8, 14, 'c'))], 4, 1, le), v.face([bar(W, '.', (8, 14, 'd'))], 3, 1, dict(le, d=con('green') + '_slab[type=top]'))
        v.sign(7, 2, 0, 'o', 'No. 214', 'Do not ring.', 'We hear you.')
        for u in (9, 13) if kind in (None, 'cafe') else ():
            if table(v, u, 0, 'spruce', r):
                chair(v, u + 1, 0, 'l', 'spruce', False)
        ground(p, f, b, core, r, kind or 'grocery', 5)
        k.face([bar(W, '='), bar(W, '#', (3, 3, '='), (8, 9, '='), (12, 13, '=')), bar(W, '#', (3, 3, '_'), (8, 9, 'g'), (12, 13, 'g')), bar(W, '#', (3, 3, '_'), (8, 9, 'g'), (12, 13, 'g'))], 4, 1, le)
        k.door(3, 1, 'i', METAL)
        put(p, 13, 1, 11, 'spawner')
        unit(p, core, f, 5, kind)
        return p

    def floor(look, story, second=None, spawn=False):
        r, p = rng(f'eixample {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, STONE, ('oak_planks', 'spruce_planks', 'birch_planks', 'oak_planks')[look], TRIM)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        # french windows with shutters
        v.face([bar(W, '#', (3, 4, 'O'), (9, 9, '#'), (10, 12, 'O')), bar(W, '#', (3, 4, 'V'), (10, 12, 'V')), bar(W, '#', (3, 4, 'V'), (10, 12, 'V')), bar(W, '=')], 3, f, le)
        for u in (2, 5, 9, 13):
            if look != 2 or u < 8:
                for y in (1, 2):
                    v.set(u, y, 1, le['j'])
        v.door(3, f, 'i', 'spruce_door', open_=look == 0)
        if look == 0:       # one long balcony
            v.fill(1, 0, 0, 14, 0, 1, TRIM)
            v.face([bar(W, '.', (1, 14, 'b'))], 1, 0, le), v.set(1, 1, 1, le['b']), v.set(14, 1, 1, le['b']), v.door(11, f, 'i', 'spruce_door')
            v.put(6, 1, 1, RF + 'azalea_hedge'), v.put(7, 1, 1, RF + 'azalea_hedge'), v.put(8, 1, 1, box(r))
        elif look in (1, 3):  # two small ones
            for a, c in ((2, 5), (9, 13)):
                v.fill(a, 0, 1, c, 0, 1, TRIM), v.fill(a, 0, 0, c, 0, 0, slab(TRIM).replace('bottom', 'top'))
                v.face([bar(W, '.', (a, c, 'b'))], 1, 0, le)
            v.door(11, f, 'i', 'spruce_door', open_=look == 1)
            v.sign(7, 2, 1, 'o', '3 people', 'alive here', 'Knock x4')
        else:               # glazed bay on the right, balcony on the left
            v.fill(2, 0, 0, 5, 0, 1, TRIM), v.face([bar(W, '.', (2, 5, 'b'))], 1, 0, le)
            v.fill(8, 0, 0, 14, 0, 1, TRIM), v.fill(8, 3, 0, 14, 3, 1, TRIM)
            for y in (1, 2):
                v.fill(9, y, f, 13, y, f, None), v.fill(8, y, 0, 14, y, 0, le['V']), v.set(8, y, 0, TRIM), v.set(14, y, 0, TRIM), v.set(11, y, 0, TRIM)
                v.set(8, y, 1, le['V']), v.set(14, y, 1, le['V'])
            v.put(9, 1, 1, 'potted_azalea_bush'), v.put(13, 1, 1, 'potted_fern')
        k.face([bar(W, '#'), bar(W, '#', (2, 3, 'g'), (8, 9, 'g'), (12, 13, 'g')), bar(W, '#', (2, 3, 'g'), (8, 9, 'g'), (12, 13, 'g')), bar(W, '=')], 3, 1, le)
        k.face([bar(W, '.', (5, 5, 'a'), (10, 10, 'a')), bar(W, '.', (2, 3, 'b'), (8, 9, 'b'), (12, 13, 'b')), bar(W, '.', (2, 3, 'u'), (8, 9, 'u'), (12, 13, 'u'))], 2, 0, le)
        apartment(p, 0, f, b, core, r, story, plan=look % 2, spawn=spawn, second=second)
        return p

    def roof():
        r, p = rng('eixample roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, STONE, TRIM, 'minecraft:bricks')
        v = V(p)
        v.face([bar(W, 'C')], 0, 1, le), v.face([bar(W, 'n', (0, 0, '='), (7, 7, '='), (15, 15, '='))], 1, 1, le), v.face([bar(W, 'u')], 0, 0, le)
        # laundry lines and water tanks
        for x in (8, 13):
            p.fill(x, 1, 12, x, 2, 12, 'spruce_fence')
        for x in (9, 10, 12):
            p.set(x, 2, 12, r.choice(('white_wool', 'light_blue_wool', 'red_wool')))
        p.set(11, 2, 12, 'chain[axis=x]')
        tank(p, 12, 16), tank(p, 9, 16), solar(p, 8, 5), solar(p, 11, 5), antenna(p, 14, 9), antenna(p, 7, 18)
        return p
    save('medium_eixample_flats', base(), [floor(0, 'family', 'child'), floor(1, 'holdout', None, True), floor(2, 'elder', 'packing'), floor(3, 'share')], roof(), core, TRIM, **unit_floors(base), category='residential',
         zones=['core', 'mid', 'edge'], weight=20, min_floors=4, max_floors=7, variants=TONES, rubble=RUBBLE, **INFO)


def narrow():
    """10 x 22, two windows wide, round-the-corner balconies, cafe below."""
    W, D, f, b = 10, 22, 2, 20
    core = Core(8, 1)

    def base():
        r, p = rng('eixample narrow ground'), Piece(W, 5, D)
        shell(p, 0, 5, f, b, STONE, IA + 'ceramic_floortiles', TRIM)
        core.up(p, 0, 5)
        p.fill(0, 0, 0, W - 1, 0, 1, 'smooth_stone'), p.fill(0, 0, 21, W - 1, 0, 21, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        v.face([bar(W, '='), bar(W, '%', (0, 0, '#'), (9, 9, '#'), (2, 2, 'V'), (5, 8, 'V')), bar(W, '%', (0, 0, '#'), (9, 9, '#'), (2, 2, '_'), (5, 8, 'V'), (6, 6, '_')), bar(W, '%', (0, 0, '#'), (9, 9, '#'), (2, 2, '_'), (6, 6, '_'))], 4, f, le)
        v.door(2, f, 'i', 'dark_oak_door', open_=True), v.door(6, f, 'i', 'spruce_door', open_=True)
        v.face([bar(W, '.', (4, 9, 'y'))], 3, 1, dict(le, y=con('red') + '_slab[type=top]')), v.face([bar(W, 'c')], 4, 1, le)
        if table(v, 8, 1, 'spruce', r):
            chair(v, 8, 0, 'i', 'spruce')
        v.put(4, 1, 1, 'potted_azalea_bush'), v.sign(3, 2, 1, 'o', 'Coffee 1.20', 'Truth: free')
        ground(p, f, b, core, r, 'salon', 5, camp=False)
        k.face([bar(W, '='), bar(W, '#'), bar(W, '#', (2, 2, '_'), (6, 7, 'g')), bar(W, '#', (2, 2, '_'), (6, 7, 'g'))], 4, 1, le)
        k.door(2, 1, 'i', METAL)
        return p

    def floor(look, story, spawn=False):
        r, p = rng(f'eixample narrow {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, STONE, ('oak_planks', 'spruce_planks', 'birch_planks')[look], TRIM)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        v.face([bar(W, '#', (2, 3, 'O'), (6, 7, 'O')), bar(W, '#', (2, 3, 'V'), (6, 7, 'V')), bar(W, '#', (2, 3, 'V'), (6, 7, 'V')), bar(W, '=')], 3, f, le)
        v.door(6, f, 'i', 'spruce_door', open_=look == 1)
        for u in (1, 4, 5, 8):
            for y in (1, 2):
                v.set(u, y, 1, le['j'])
        if look == 1:
            v.fill(1, 0, 0, 8, 0, 1, TRIM), v.face([bar(W, '.', (1, 8, 'b'))], 1, 0, le)
        else:
            a, c = ((5, 8), None, (4, 8))[look]
            v.fill(a, 0, 0, c, 0, 1, TRIM), v.face([bar(W, '.', (a, c, 'b'))], 1, 0, le)
            v.fill(1, 0, 1, 4, 0, 1, TRIM), v.put(2, 1, 1, RF + 'azalea_hedge'), v.put(3, 1, 1, RF + 'azalea_hedge')
        k.face([bar(W, '#'), bar(W, '#', (2, 3, 'g'), (6, 7, 'g')), bar(W, '#', (2, 3, 'g'), (6, 7, 'g')), bar(W, '=')], 3, 1, le)
        k.face([bar(W, '.', (5, 5, 'a')), bar(W, '.', (2, 3, 'b'), (6, 7, 'b')), bar(W, '.', (2, 3, 'u'), (6, 7, 'u'))], 2, 0, le)
        apartment_narrow(p, 0, f, b, core, r, story, spawn=spawn)
        return p

    def roof():
        r, p = rng('eixample narrow roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, STONE, TRIM, 'minecraft:bricks')
        v = V(p)
        v.face([bar(W, 'C')], 0, 1, le), v.face([bar(W, 'n')], 1, 1, le), v.face([bar(W, 'u')], 0, 0, le)
        tank(p, 7, 17), solar(p, 6, 4), antenna(p, 8, 11), terrace(p, 1, 17, r)
        return p
    save('medium_eixample_narrow', base(), [floor(0, 'packing'), floor(1, 'elder', True), floor(2, 'family')], roof(), core, TRIM, category='residential', zones=['core', 'mid', 'edge'], weight=6,
         min_floors=3, max_floors=6, variants=TONES, rubble=RUBBLE, **INFO)


# ---------------------------------------------------------------- the block

S = 44
A, C = Core(4, x=7, wall=TRIM), Core(35, x=33, wall=TRIM)
SIDES4 = ('north', 'south', 'west', 'east')


def cut(x, z):
    """Distance from the chamfer line: below 0 outside, 0 and 1 wall."""
    a, c = min(x, S - 1 - x), min(z, S - 1 - z)
    return a + c - 8


def ring(p, y, h, floor):
    """Slab, outer wall with chamfers, wall between flats and gallery. The courtyard stays open."""
    for x in range(1, S - 1):
        for z in range(1, S - 1):
            a, c = min(x, S - 1 - x), min(z, S - 1 - z)
            if cut(x, z) < 0 or min(a, c) > 14:
                continue
            wall = min(a, c) == 1 or cut(x, z) in (0, 1)
            p.set(x, y, z, TRIM if wall or min(a, c) == 14 else 'polished_andesite' if min(a, c) > 11 else floor)
            if wall:
                p.fill(x, y + 1, z, x, y + h - 1, z, STONE)
    for side in SIDES4:
        v = V(p, side, y=y)
        v.fill(12, 1, 11, 31, h - 1, 11, TRIM)
        for u in (12, 31):
            v.fill(u, 1, 2, u, h - 1, 10, TRIM)


def stairs(p, y, h, rise, up=True, below=None):
    for core, door_z in ((A, A.c1 + 1), (C, C.c0 + 3 - rise if rise > 4 else C.c0 - 1)):
        if below:
            core.arrive(p, below)
        if up:
            core.up(p, y, rise)
        core.walls(p, y, h, rise, front=False)
        x0 = core.x - 1
        p.fill(x0, y + 1, core.c0 - 1, x0, y + h - 1, core.c1 + 1, TRIM)
        if core is C:
            p.fill(x0, y + 1, door_z, core.xw, y + h - 1, door_z, TRIM)
        V(p, y=y).door(core.cw, door_z, 'i', METAL, open_=core is A)
    v = V(p, y=y)
    for x, z in ((12, 11), (31, 32), (31, 11), (12, 32)):
        v.gap(x, z)


def corner(x, z):
    """Views and helpers for the corners without stairs: NE and SW."""
    return (lambda a, c: (S - 1 - a, c)) if x else (lambda a, c: (a, S - 1 - c))


def diagonal(p, y, h, glass, top):
    """Windows in the chamfered corners."""
    for x in range(1, 8):
        z = 8 - x
        for ax in (x, S - 1 - x):
            for az in (z, S - 1 - z):
                for k in range(1, h):
                    if x in (2, 3, 5, 6) and k < top:
                        p.set(ax, y + k, az, glass)
        if x > 1:
            z = 9 - x
            for ax in (x, S - 1 - x):
                for az in (z, S - 1 - z):
                    if x in (3, 6):
                        p.fill(ax, y + 1, az, ax, y + top - 1, az, glass)


def court_flat(v, r, story):
    """18 x 9 flat: living room, two bedrooms on the street, kitchen, hall and bathroom towards the gallery."""
    w = TRIM
    v.fill(0, 1, 5, 17, 3, 5, w), v.fill(7, 1, 0, 7, 3, 4, w), v.fill(13, 1, 0, 13, 3, 4, w), v.fill(5, 1, 6, 5, 3, 8, w), v.fill(13, 1, 6, 13, 3, 8, w)
    v.door(6, 5, 'o', 'birch_door', open_=True), v.door(9, 5, 'o', 'birch_door', open_=r.random() < .5), v.set(13, 1, 5, w)
    v.door(5, 7, 'l', 'birch_door', open_=True), v.door(13, 7, 'r', 'birch_door'), v.door(9, 9, 'i', 'dark_oak_door', open_=story in ('packing', 'family'))
    v.fill(12, 1, 5, 12, 3, 5, w)
    living(v.sub(0, 0, 6, 4), r, story)
    bedroom(v.sub(8, 0, 12, 4), r, story)
    # the small room opens from the bedroom side
    v.door(13, 3, 'r', 'birch_door', open_=True)
    small = v.sub(14, 0, 17, 4)
    child(small, r) if story in ('family', 'packing') else study(small, r)
    kitchen(v.sub(0, 6, 4, 8), r, story), bath(v.sub(14, 6, 17, 8), r, story)
    h = v.sub(6, 6, 12, 8)
    h.put(6, 1, 0, 'spruce_fence'), h.put(6, 2, 0, r.choice(('red_wool', 'brown_wool', 'gray_wool'))), h.put(1, 1, 2, rf('oak_drawer', 'o', left='false', right='false', open='true')), h.put(1, 2, 2, 'potted_fern')
    ceiling(h, 3, 1), carpet(h, 2, 1, 5, 1, r.choice(SOFT))
    if story == 'holdout':
        h.put(5, 1, 2, box(r)), h.put(5, 2, 2, box(r))


def studio(p, x, r, y=0):
    """Corner studio behind the chamfer, x = 1 for the north-east corner, 0 for the south-west one."""
    at = corner(x, None)
    for a, c in ((10, 11), (11, 11)):
        q = at(a, c)
        if (a, c) == (10, 11):
            p.fill(q[0], y + 1, q[1], q[0], y + 3, q[1], TRIM)
    q = at(11, 10)
    V(p, y=y).door(q[0], q[1], 'o' if x else 'i', 'dark_oak_door', open_=bool(x))
    x0, z0 = at(2, 2)
    x1, z1 = at(11, 11)
    v = V(p, 'north' if x else 'south', (min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1)), y)
    m = (lambda u: 9 - u) if x else (lambda u: u)
    far = 'r' if not x else 'l'
    near = 'l' if not x else 'r'
    c = r.choice(SOFT)
    bed(v, m(8), 1, far, c, 1), nightstand(v, m(9), 0, near), wardrobe(v, m(9), 3, near)
    for w in range(5, 9):
        v.put(m(0), 1, w, rf('white_kitchen_drawer' if w != 6 else 'white_kitchen_sink', far, **({} if w == 6 else {'open': 'false'})))
    v.put(m(0), 1, 9, rf('light_freezer', far, open='true'))
    dining(v, m(3), 7, r, True), recliner(v, m(5), 4, 'i', 'cyan')
    carpet(v, min(m(4), m(6)), 4, max(m(4), m(6)), 6, c), v.put(m(4), 1, 9, books('o')), v.put(m(5), 1, 9, books('o')), v.put(m(6), 1, 9, box(r)), ceiling(v, m(5), 5), ceiling(v, m(2), 7)
    v.sign(m(7), 2, 9, 'o', *r.choice((('Rent is due', '...to whom?'), ('Keys at 3-B', 'Feed the cat'))))


def block_floor(look, stories, spawn=False):
    r, p = rng(f'eixample block {look}'), Piece(S, 4, S)
    ring(p, 0, 4, ('oak_planks', 'spruce_planks')[look])
    stairs(p, 0, 4, 4, True, 4)
    diagonal(p, 0, 4, 'create:framed_glass', 3)
    for i, side in enumerate(SIDES4):
        v = V(p, side)
        wins = [(9, 10), (14, 15), (17, 18), (22, 24), (28, 29), (33, 34)]
        g = bar(S, '.', *[(a, c, 'V') for a, c in wins])
        v.face([bar(S, '.', *[(a, c, 'O') for a, c in wins]), g, g], 3, 1, le)
        spans = [(13, 19), (21, 25)] if (look + i) % 2 else [(8, 11), (21, 30)]
        v.door(17, 1, 'i', 'spruce_door', open_=True) if spans[0][0] == 13 else None
        v.door(23, 1, 'i', 'spruce_door', open_=look == 1)
        for a, c in spans:
            v.fill(a, 0, 0, c, 0, 0, TRIM), v.fill(a, 1, 0, c, 1, 0, 'iron_bars')
        for a, c in wins:
            if not any(x0 <= a <= x1 for x0, x1 in spans):
                for y in (1, 2):
                    v.set(a - 1, y, 0, le['j']), v.set(c + 1, y, 0, le['j'])
                v.fill(a, 0, 0, c, 0, 0, le['u'])
        court_flat(v.sub(13, 2, 30, 10), r, stories[i])
        # gallery: rail, posts, things left outside
        v.fill(14, 1, 14, 29, 1, 14, 'iron_bars')
        for u in (14, 19, 24, 29):
            v.fill(u, 1, 14, u, 3, 14, IA + 'metal_pillar[axis=y]')
        for u in (15, 17, 24, 28):
            v.set(u, 2, 11, GLASS) if u in (15, 28) else None
        v.put(18, 1, 12, r.choice(('potted_fern', box(r), RF + 'azalea_hedge'))), v.put(26, 1, 12, r.choice(('potted_azalea_bush', box(r)))), v.put(25, 1, 12, rf('recycle_bin', 'o', open='true'))
        v.sign(21, 2, 12, 'i', f'{look + 2}-{"ABCD"[i]}', *(() if r.random() < .5 else ('Quarantine',)))
    studio(p, 1, r), studio(p, 0, r)
    if spawn:
        put(p, 28, 1, 13, 'spawner')
    return thin(p, r)


def block_base():
    r, p = rng('eixample block ground'), Piece(S, 5, S)
    for x in range(S):
        for z in range(S):
            if cut(x, z) > -4:
                p.set(x, 0, z, 'smooth_stone')
    ring(p, 0, 5, IA + 'ceramic_floortiles')
    stairs(p, 0, 5, 5)
    p.fill(15, 0, 15, 28, 0, 28, 'grass_block')
    diagonal(p, 0, 5, 'create:framed_glass', 4)
    kinds = {'north': ('books', 'clothes'), 'south': ('bar', 'grocery'), 'west': ('cafe', 'laundry'), 'east': ('salon', 'grocery')}
    for side in SIDES4:
        v = V(p, side)
        gate = side in ('north', 'south')
        rooms = ((13, 19), (24, 30)) if gate else ((13, 20), (22, 30))
        v.fill(8, 4, 1, 35, 4, 1, TRIM), v.face([bar(S, '.', (8, 35, 'c'))], 4, 0, le)
        for (a, c), kind in zip(rooms, kinds[side]):
            for y in (1, 2, 3):
                v.fill(a, y, 1, c, y, 1, le['V'] if y > 1 or kind != 'grocery' else 'dark_oak_planks')
            v.set(a, 1, 1, 'dark_oak_planks'), v.set(c, 1, 1, 'dark_oak_planks')
            d = (a + c) // 2
            v.door(d, 1, 'i', 'spruce_door', open_=r.random() < .6)
            v.fill(a, 3, 0, c, 3, 0, f'{con(r.choice(("red", "green", "blue", "orange")))}_slab[type=top]')
            v.put(a, 1, 0, 'potted_azalea_bush')
            shop(v.sub(a, 2, c, 10), r, kind, 4)
            # back door to the arcade
            v.door(a + 1, 11, 'i', METAL)
        if gate:
            for u in (20, 23):
                v.fill(u, 1, 2, u, 4, 10, TRIM)
            for z in range(1, 12):
                v.fill(21, 1, z, 22, 3, z, None)
            v.fill(20, 1, 1, 20, 4, 1, STONE), v.fill(23, 1, 1, 23, 4, 1, STONE)
            v.set(21, 1, 5, 'iron_bars'), v.set(21, 2, 5, 'iron_bars'), v.put(22, 1, 8, box(r)) if side == 'south' else None
        else:
            v.fill(21, 1, 2, 21, 4, 10, TRIM)
        for u in (9, 10, 33, 34):
            v.set(u, 2, 1, le['V']), v.set(u, 3, 1, le['V'])
        for u in (14, 19, 24, 29):
            v.fill(u, 1, 14, u, 4, 14, STONE)
    # corner rooms: a kiosk and a bicycle store, entered from the chamfer
    v = V(p)
    for x in (0, 1):
        at = corner(x, None)
        for a, c in ((4, 4), (4, 5), (5, 4)):
            q = at(a, c)
            for y in (1, 2):
                p.set(q[0], y, q[1], None), p.keep.add((q[0], y, q[1]))
        q = at(5, 5)
        p.keep |= {(q[0], 1, q[1]), (q[0], 2, q[1])}
        for a in range(7, 11):
            q = at(a, 8)
            put(p, q[0], 1, q[1], 'dark_oak_planks' if x else 'iron_bars')
        for a, c in ((10, 3), (10, 4), (10, 5), (3, 10), (4, 10), (5, 10)):
            q = at(a, c)
            if put(p, q[0], 1, q[1], 'barrel[facing=up]' if (a, c) == (3, 10) else r.choice(('bookshelf', box(r).replace('@o', 'south')))):
                put(p, q[0], 2, q[1], box(r).replace('@o', 'south'))
    # courtyard: trees, play corner, vegetable beds of the last tenants
    for x, z in ((18, 18), (25, 25), (25, 17)):
        p.fill(x, 1, z, x, 4, z, 'oak_log[axis=y]')
        for a in range(-2, 3):
            for c in range(-2, 3):
                if abs(a) + abs(c) < 4 and 15 <= x + a <= 28 and 15 <= z + c <= 28:
                    if (a, c) != (0, 0):
                        p.set(x + a, 4, z + c, 'oak_leaves[persistent=true,distance=1]')
    for x in range(15, 29):
        for z in (21, 22):
            p.set(x, 0, z, 'smooth_stone')
        p.set(21, 0, x, 'smooth_stone'), p.set(22, 0, x, 'smooth_stone')
    for x in (16, 17, 18, 19):
        for z in (24, 26):
            p.set(x, 1, z, 'composter[level=6]' if x % 2 else 'spruce_slab[type=bottom]')
    p.fill(24, 1, 19, 24, 3, 19, 'spruce_fence'), p.fill(28, 1, 19, 28, 3, 19, 'spruce_fence'), p.fill(24, 4, 19, 28, 4, 19, 'spruce_planks')
    for x in (25, 27):
        p.fill(x, 2, 19, x, 3, 19, 'chain[axis=y]'), p.set(x, 1, 19, 'spruce_slab[type=top]')
    for x in (16, 20):
        put(p, x, 1, 20, 'spruce_stairs[facing=south,half=bottom]')
    p.set(23, 1, 24, 'cauldron'), put(p, 20, 1, 28, 'spawner'), put(p, 16, 1, 16, 'chest[facing=south]')
    return thin(p, r)


def block_roof():
    r, p = rng('eixample block roof'), Piece(S, 7, S)
    for x in range(1, S - 1):
        for z in range(1, S - 1):
            m = min(x, z, S - 1 - x, S - 1 - z)
            if cut(x, z) < 0 or m > 14:
                continue
            edge = m in (1, 14) or cut(x, z) == 0
            p.set(x, 0, z, TRIM if edge else 'minecraft:bricks')
            if edge:
                p.set(x, 1, z, STONE), p.set(x, 2, z, slab(TRIM))
    for side in SIDES4:
        v = V(p, side)
        v.fill(8, 0, 0, 35, 0, 0, le['c']), v.fill(8, 1, 0, 35, 1, 0, le['n'])
    for core in (A, C):
        core.arrive(p, 4), stair_house(p, core, STONE, TRIM)
    p.fill(37, 1, C.c1, 37, 2, C.c1, STONE), V(p).door(32, C.c1, 'l', METAL, open_=True)
    for x in (16, 22, 28):
        solar(p, x, 4), tank(p, x, 8), panels(p, x, 36, 4), panels(p, x, 38, 4)
    for z in (16, 24):
        cooler(p, 4, z), cooler(p, 38, z, 'west'), antenna(p, 9, z + 2)
    # laundry, pigeon loft, water collected in barrels
    for z in (15, 21, 27):
        p.fill(36, 1, z, 36, 2, z, 'spruce_fence')
    for z in range(16, 27):
        if z != 21:
            p.set(36, 2, z, r.choice(('white_wool', 'light_blue_wool', 'chain[axis=z]', 'chain[axis=z]')))
    p.fill(5, 1, 30, 9, 3, 32, 'spruce_planks'), p.fill(6, 1, 31, 8, 2, 31, None), V(p).door(7, 30, 'i', 'spruce_door', open_=True), p.set(6, 2, 32, 'iron_bars'), p.set(8, 2, 32, 'iron_bars')
    put(p, 8, 1, 31, 'chest[facing=west]'), terrace(p, 15, 10, r), terrace(p, 24, 33, r)
    for x in (17, 19, 21):
        put(p, x, 1, 34, 'cauldron')
    return p


def block():
    save('medium_eixample_block', block_base(), [block_floor(0, ('family', 'holdout', 'elder', 'packing'), True), block_floor(1, ('share', 'family', 'packing', 'elder'))], block_roof(),
         category='residential', zones=['core', 'mid', 'edge'], weight=16, max=3, min_floors=4, max_floors=6, min_development=.2, variants=TONES[:3], rubble=RUBBLE, **INFO)


for n, make in (('medium_eixample_flats', flats), ('medium_eixample_narrow', narrow), ('medium_eixample_block', block)):
    if wanted(n):
        make()
