"""medium_harbour: shifted office volumes, canal flats, container homes and a vaulted market hall."""
from midcity_lib import *
from midcity_rooms import *

INFO = dict(tiers=['medium'], styles=['medium_harbour'])
WHITE, GRAY, LIGHT, PALE = 'minecraft:white_concrete', con('gray'), con('light_gray'), con('white')
METAL, PLATE, SHEET = IA + 'metal_door', IA + 'metal_plate_block', IA + 'iron_sheetmetal'
LAMP = RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]'


def stack():
    """22 x 22 office tower of boxes that jump three blocks in and out, each pair of storeys in its own skin."""
    W, D, b = 22, 22, 20
    core = Core(9, wall=PALE)
    hot = con('orange')
    le = letters(WHITE, PALE, hot, d=GRAY, q='create:tiled_glass', k=con('black'), m=SHEET)

    def floor(look, kind, spawn=False):
        r, p = rng(f'stack {look}'), Piece(W, 4, D)
        f = (4, 1, 1, 4)[look]
        skin = (GRAY, WHITE, WHITE, hot)[look]
        shell(p, 0, 4, f, b, skin, ('polished_andesite', 'light_gray_wool', 'polished_andesite', 'cyan_wool')[look], skin)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        s = {GRAY: 'd', WHITE: '#', hot: '%'}[skin]
        if look in (1, 2):      # white box: large panes in a staggered grid
            wide = [(2, 8), (10, 14), (16, 19)] if look == 1 else [(2, 5), (7, 11), (13, 19)]
            g = bar(W, s, *[(a, c, 'V') for a, c in wide])
            v.face([bar(W, s), g, g, bar(W, s)], 3, f, le)
            v.face([bar(W, s), bar(W, '.', (0, 0, s), (21, 21, s)), bar(W, '.', (0, 0, s), (21, 21, s)), bar(W, s)], 3, 0, le)
            v.fill(1, 0, 0, 20, 0, 0, le['#'])
        else:                   # recessed box: ribbon glass, roof terrace on the box below
            g = bar(W, 'V', (0, 0, s), (21, 21, s), (7, 7, s), (14, 14, s))
            v.face([bar(W, s), g, g, bar(W, s)], 3, f, le)
            if look == 3:
                p.fill(0, 0, 0, W - 1, 0, 3, WHITE), p.fill(1, 0, 1, W - 2, 0, 3, 'spruce_planks')
                v.face([bar(W, 'g')], 1, 0, le), v.set(0, 1, 1, GLASS), v.set(21, 1, 1, GLASS), v.set(0, 1, 2, GLASS), v.set(21, 1, 2, GLASS), v.set(0, 1, 3, GLASS), v.set(21, 1, 3, GLASS)
                v.door(10, f, 'i', METAL, open_=True)
                for u in (2, 3, 4, 15, 16, 17):
                    v.put(u, 1, 1, RF + 'azalea_hedge')
                dining(v, 7, 1, r, True, 'spruce'), v.put(12, 1, 2, f'{CNF}deck_chair[color=orange,facing=@o]')
            else:
                v.fill(0, 0, f - 1, 21, 0, f - 1, slab(GRAY).replace('bottom', 'top')), v.fill(0, 3, f - 1, 21, 3, f - 1, slab(GRAY).replace('bottom', 'top'))
        g = bar(W, s, (2, 3, 'g'), (7, 11, 'g'), (13, 19, 'g'))
        k.face([bar(W, s), g, g, bar(W, s)], 3, 1, le)
        if look in (1, 3):
            k.face([bar(W, s, (12, 21, '.')), bar(W, '.', (0, 0, s), (11, 11, s)), bar(W, '.', (0, 0, s), (11, 11, s)), bar(W, s, (12, 21, '.'))], 3, 0, le)
        else:
            k.face([bar(W, '.', (15, 15, 'a'), (18, 18, 'a'))], 1, 0, le)
        for side in ('west', 'east'):
            e = V(p, side)
            for a, c in ((f + 1, f + 3), (15, 18)):
                e.fill(a, 1, 0, c, 2, 0, le['V'])
        offices(p, 0, f, b, core, r, kind, inner=PALE, spawn=spawn)
        return thin(p, r, 2)

    def base():
        f = 4
        r, p = rng('stack lobby'), Piece(W, 6, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'smooth_stone')
        shell(p, 0, 6, f, b, GRAY, 'polished_diorite', GRAY)
        core.up(p, 0, 6), core.walls(p, 0, 6, 6, front=False)
        v, k = V(p), V(p, 'south')
        g = bar(W, 'q', (0, 0, 'd'), (21, 21, 'd'), (5, 5, 'd'), (12, 12, 'd'), (17, 17, 'd'))
        low = bar(W, 'q', (0, 0, 'd'), (21, 21, 'd'), (5, 5, 'd'), (12, 12, 'd'), (17, 17, 'd'), (8, 9, '_'))
        v.face([bar(W, 'd'), g, g, low, low], 5, f, le)
        v.door(8, f, 'i', METAL, open_=True), v.door(9, f, 'i', METAL, hinge='right')
        # slanted columns carry the box above
        for u in (2, 10, 19):
            v.set(u, 1, 3, WHITE), v.fill(u, 2, 2, u, 3, 2, WHITE), v.fill(u, 4, 1, u, 5, 1, WHITE), v.set(u, 1, 2, le['s'])
        for u in (4, 5, 6, 14, 15, 16):
            v.put(u, 1, 1, RF + 'spruce_hedge')
        v.sign(11, 2, 3, 'o', 'Dike breach', 'Leave by road', 'NOT by tunnel')
        for z in range(f + 1, b, 3):
            p.fill(W - 1, 2, z, W - 1, 4, z + 1, 'create:tiled_glass')
        k.face([bar(W, 'd'), bar(W, 'd'), bar(W, 'd', (8, 11, 'g'), (15, 19, 'g')), bar(W, 'd', (3, 3, '_'), (8, 11, 'g'), (15, 19, 'g')), bar(W, 'd', (3, 3, '_'))], 5, 1, le), k.door(3, 1, 'i', METAL)
        # ship model, reception, cafe corner; behind: meeting room and store
        z = core.c1 + 1
        p.fill(core.xw, 1, z, W - 2, 5, z, PALE), p.fill(13, 1, z + 1, 13, 5, b - 1, PALE), p.fill(core.xw, 1, z + 1, core.xw, 5, b - 1, PALE)
        v.door(core.cw, z, 'i', METAL), v.door(9, z, 'i', 'birch_door', open_=True), v.door(16, z, 'i', 'birch_door', open_=True)
        q = V(p, 'north', (1, 5, 20, 14))
        for u in range(11, 16):
            q.put(u, 1, 7, 'spruce_planks')
        q.put(12, 2, 7, rf('computer', 'i', powered='false')), swivel(q, 12, 8, 'o', 'orange'), q.sign(14, 2, 9, 'o', 'Harbour desk', 'all ships', 'cancelled')
        for u in range(9, 14):
            q.put(u, 1, 3, PLATE if u in (9, 13) else con('blue')), q.put(u, 2, 3, 'white_concrete' if 9 < u < 13 else GLASS)
        q.put(12, 3, 3, 'orange_concrete')
        dining(q, 17, 1, r, True, 'birch'), dining(q, 17, 4, r, True, 'birch'), sofa(q, 1, 0, 'i', 3, 'orange'), carpet(q, 1, 1, 4, 3, 'orange', 'gray')
        bed(q, 6, 0, 'l', 'gray'), boxes(q, 7, 1, r, 2), ceiling(q, 6, 4, 6), ceiling(q, 14, 5, 6), q.put(19, 1, 9, 'potted_azalea_bush')
        meeting(V(p, 'north', (14, z + 1, W - 2, b - 1)), r)
        st = V(p, 'south', (6, z + 1, 12, b - 1))
        for u in range(7):
            shelf(st, u, 0, 'i', r)
        st.put(0, 1, 2, 'barrel[facing=up]'), put(p, 19, 1, 12, 'spawner')
        return p

    def roof():
        f = 4
        r, p = rng('stack roof'), Piece(W, 10, D)
        p.fill(0, 0, 0, W - 1, 0, 3, WHITE)
        flat_roof(p, f, b, core, WHITE, PALE)
        p.ring(0, 1, 0, W - 1, 1, 4, 'glass_pane'), p.fill(1, 1, 1, W - 2, 1, 3, None), p.fill(1, 0, 1, W - 2, 0, 3, 'spruce_planks')
        for x in range(1, W - 1):
            for y in (1, 2):
                p.set(x, y, 4, None)
        # tilted cube as a crown
        for i in range(0, 6):
            x0, x1 = 10 + i // 2, 18 + i // 2 - (1 if i == 5 else 0)
            p.ring(x0, 1 + i, 7, min(x1, 20), 1 + i, 16, hot)
        p.fill(12, 7, 7, 20, 7, 16, GRAY)
        for y in (2, 3, 4, 5):
            for z in (9, 10, 11, 13, 14):
                p.set(10 + (y - 1) // 2, y, z, 'create:tiled_glass')
        v = V(p)
        v.door(14, 7, 'i', METAL, open_=True)
        inner = V(p, 'north', (13, 8, 17, 15))
        for u in (1, 3):
            inner.fill(u, 1, 5, u, 2, 6, PLATE), inner.set(u, 3, 5, 'factory_blocks:medium_fan[facing=north]')
        inner.put(4, 1, 0, box(r)), bed(inner, 1, 2, 'l', 'orange')
        antenna(p, 19, 14, 8, 2), panels(p, 7, 18, 6), cooler(p, 2, 17)
        return p
    save('medium_harbour_stack', base(), [floor(0, 'staff'), floor(1, 'open', True), floor(2, 'cells'), floor(3, 'open')], roof(), core, PALE, category='office', zones=['core'], weight=12, max=6,
         min_floors=5, max_floors=11, min_development=.4, rubble=[WHITE, GRAY, 'minecraft:gravel', hot],
         variants=[{hot: hot}, {hot: con('blue'), 'minecraft:cyan_wool': 'minecraft:light_blue_wool'}, {hot: con('red'), WHITE: con('light_gray')}, {hot: con('green')}], **INFO)


def canal():
    """10 x 20 flats: every storey has its own window rhythm in a black steel frame, roof house in zinc."""
    W, D, f, b = 10, 20, 2, 18
    core = Core(7, 1, wall=PALE)
    skin, zinc = IA + 'soot_bricks', SHEET
    le = letters(skin, PALE, 'spruce_planks', k=con('black'), m=zinc, y=con('yellow'))

    def back(k):
        k.face([bar(W, '#'), bar(W, '#', (1, 3, 'g'), (6, 8, 'g')), bar(W, '#', (1, 3, 'g'), (6, 8, 'g')), bar(W, '=')], 3, 1, le)
        k.face([bar(W, '.', (5, 5, 'a')), bar(W, '.', (1, 3, 'b'), (6, 8, 'b')), bar(W, '.', (1, 3, 'u'), (6, 8, 'u'))], 2, 0, le)

    def floor(look, story, spawn=False):
        r, p = rng(f'canal {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, skin, ('birch_planks', 'spruce_planks', 'oak_planks')[look], PALE)
        core.arrive(p), core.up(p, 0, 4)
        v = V(p)
        if look == 0:
            v.face([bar(W, '%'), bar(W, '%', (1, 8, 'V')), bar(W, '%', (1, 8, 'V')), bar(W, '=')], 3, f, le)
            v.face([bar(W, 'k'), bar(W, '.', (0, 0, 'k'), (9, 9, 'k')), bar(W, '.', (0, 0, 'k'), (9, 9, 'k')), bar(W, 'k')], 3, 1, le)
        elif look == 1:
            v.face([bar(W, '#'), bar(W, '#', (1, 4, 'V'), (6, 8, 'V')), bar(W, '#', (1, 4, 'V'), (6, 8, 'V')), bar(W, '=')], 3, f, le)
            v.door(4, f, 'i', 'spruce_door', open_=True)
            v.fill(0, 0, 0, 9, 0, 1, le['k']), v.face([bar(W, 'g')], 1, 0, le), v.set(0, 1, 1, GLASS), v.set(9, 1, 1, GLASS)
            v.put(1, 1, 1, RF + 'azalea_hedge'), v.put(2, 1, 1, RF + 'azalea_hedge'), v.put(7, 1, 1, f'{CNF}deck_chair[color=yellow,facing=@o]')
        else:
            v.face([bar(W, '#'), bar(W, '#', (2, 3, 'V'), (5, 8, 'V')), bar(W, '#', (2, 3, 'V'), (5, 8, 'V')), bar(W, '=')], 3, f, le)
            for w in (0, 1):
                v.fill(4, 0, w, 9, 0, w, le['y']), v.fill(4, 3, w, 9, 3, w, le['y'])
            for y in (1, 2):
                v.fill(5, y, f, 8, y, f, None), v.fill(4, y, 0, 9, y, 0, le['V']), v.set(4, y, 0, le['y']), v.set(9, y, 0, le['y']), v.set(4, y, 1, le['V']), v.set(9, y, 1, le['V'])
            v.put(5, 1, 1, 'potted_azalea_bush'), v.put(8, 1, 1, box(r))
        back(V(p, 'south'))
        apartment_narrow(p, 0, f, b, core, r, story, spawn=spawn)
        return p

    def base():
        r, p = rng('canal ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, skin, 'polished_andesite', GRAY)
        core.up(p, 0, 4), p.fill(0, 0, 0, W - 1, 0, 1, 'smooth_stone'), p.fill(0, 0, 19, W - 1, 0, 19, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        v.face([bar(W, 'k'), bar(W, 'k', (1, 1, 'V'), (2, 2, '_'), (5, 8, 'V')), bar(W, 'k', (1, 1, 'V'), (2, 2, '_'), (5, 8, 'V'))], 3, f, le)
        v.door(2, f, 'i', 'spruce_door', open_=True), v.door(6, f, 'i', 'spruce_door', open_=True)
        v.fill(0, 3, 1, 9, 3, 1, le['k'])
        for u in (8, 9):
            v.put(u, 1, 0, 'iron_bars')
        v.put(4, 1, 1, 'potted_azalea_bush'), v.put(0, 1, 1, rf('recycle_bin', 'o', open='true')), v.sign(3, 2, 1, 'o', 'Quay 31', 'boat repairs', 'bike repairs')
        ground(p, f, b, core, r, 'clothes', camp=False)
        k.face([bar(W, '#'), bar(W, '#', (2, 2, '_'), (6, 8, 'g')), bar(W, '#', (2, 2, '_'), (6, 8, 'g')), bar(W, '=')], 3, 1, le), k.door(2, 1, 'i', METAL)
        return p

    def roof():
        r, p = rng('canal roof'), Piece(W, 8, D)
        flat_roof(p, f, b, core, skin, PALE, 'spruce_planks')
        v = V(p)
        # zinc roof studio beside the stairs
        p.fill(5, 1, 6, 9, 4, 12, None), p.ring(4, 1, 5, 9, 4, 13, zinc), p.fill(4, 5, 5, 9, 5, 13, GRAY)
        v.fill(5, 1, 5, 8, 3, 5, le['V']), v.door(5, 5, 'i', 'birch_door', open_=True)
        p.fill(4, 1, 5, 4, 3, 13, core.wall), v.door(4, core.c1, 'r', METAL, open_=True)
        s = V(p, 'north', (5, 6, 8, 12))
        desk(s, 2, 1, 'i', r, 'birch', 'yellow'), s.put(3, 1, 4, books('l')), s.put(3, 1, 5, books('l')), bed(s, 1, 6, 'l', 'yellow'), ceiling(s, 1, 3, 5)
        panels(p, 2, 16, 6), panels(p, 2, 14, 6), terrace(p, 3, 3, r), cooler(p, 1, 16)
        return p
    save('medium_harbour_canal', base(), [floor(0, 'family'), floor(1, 'packing'), floor(2, 'elder', True)], roof(), core, zinc, category='residential', zones=['core', 'mid', 'edge'], weight=8,
         min_floors=2, max_floors=5, rubble=[skin, PALE, 'minecraft:cobblestone', zinc],
         variants=[{skin: skin}, {skin: IA + 'dark_bricks', con('yellow'): con('white')}, {skin: PALE, con('yellow'): con('red')}, {skin: 'minecraft:spruce_planks', con('yellow'): con('cyan')},
                   {skin: con('light_blue'), con('yellow'): con('orange')}], **INFO)


def quay():
    """17 x 22 quay flats: white frame, coloured panels, deep loggias that swap sides, roof pavilion."""
    W, D, f, b = 17, 22, 2, 20
    core = Core(8, wall=PALE)
    tone = con('yellow')
    le = letters(WHITE, PALE, tone, k=GRAY, d=IA + 'dark_bricks')

    def back(k):
        k.face([bar(W, '#', (1, 6, '%')), bar(W, '#', (2, 5, 'g'), (9, 11, 'g'), (13, 15, 'g')), bar(W, '#', (2, 5, 'g'), (9, 11, 'g'), (13, 15, 'g')), bar(W, 'k')], 3, 1, le)
        k.face([bar(W, '.', (7, 7, 'a'), (12, 12, 'a')), bar(W, '.', (2, 5, 'b'), (9, 11, 'b')), bar(W, '.', (2, 5, 'u'), (9, 11, 'u'))], 2, 0, le)

    def floor(look, story, second=None, spawn=False):
        r, p = rng(f'quay {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, ('birch_planks', 'oak_planks', 'spruce_planks')[look], GRAY)
        core.arrive(p), core.up(p, 0, 4)
        v = V(p)
        v.face([bar(W, '%', (0, 0, '#'), (7, 7, '#'), (16, 16, '#')), bar(W, '%', (0, 0, '#'), (7, 7, '#'), (16, 16, '#'), (2, 5, 'V'), (9, 14, 'V')),
                bar(W, '%', (0, 0, '#'), (7, 7, '#'), (16, 16, '#'), (2, 5, 'V'), (9, 14, 'V')), bar(W, 'k')], 3, f, le)
        v.door(3, f, 'i', 'spruce_door', open_=look == 1), v.door(12, f, 'i', 'spruce_door', open_=look == 0)
        a, c = ((0, 7), (7, 16), (0, 16))[look]
        # white frame around the loggia, plain ledge beside it
        for w in (0, 1):
            v.fill(a, 0, w, c, 0, w, WHITE), v.fill(a, 3, w, c, 3, w, WHITE)
            for u in (a, c):
                v.fill(u, 1, w, u, 2, w, WHITE)
        v.fill(a + 1, 1, 0, c - 1, 1, 0, 'light_blue_stained_glass_pane')
        if look < 2:
            q0, q1 = ((8, 15), (1, 6))[look]
            v.fill(q0, 0, 1, q1, 0, 1, GRAY), v.fill(q0, 1, 1, q1, 1, 1, 'iron_bars'), v.fill(q0, 0, 0, q1, 0, 0, slab(GRAY).replace('bottom', 'top')) if look else None
        for u in ((1, 6), (8, 15), (1, 15))[look]:
            v.put(u, 1, 1, r.choice((RF + 'azalea_hedge', box(r), 'potted_azalea_bush')))
        back(V(p, 'south'))
        apartment(p, 0, f, b, core, r, story, plan=look % 2, spawn=spawn, second=second)
        return p

    def base(kind=None):
        r, p = rng(f'quay ground {kind}' if kind else 'quay ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, IA + 'dark_bricks', 'polished_andesite', GRAY)
        core.up(p, 0, 4), p.fill(0, 0, 0, W - 1, 0, 1, 'smooth_stone'), p.fill(0, 0, 21, W - 1, 0, 21, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        g = bar(W, 'd', (2, 2, 'V'), (3, 3, '_'), (4, 5, 'V'), (8, 15, 'V'), (11, 11, '_'))
        v.face([bar(W, 'k'), g, g], 3, f, le)
        v.door(3, f, 'i', METAL, open_=True), v.door(11, f, 'i', 'spruce_door', open_=True), v.fill(1, 3, 1, 6, 3, 1, tone)
        for u in (0, 7, 16):
            v.fill(u, 1, 1, u, 3, 1, WHITE)
        for u in (13, 14):
            v.put(u, 1, 0, 'iron_bars')
        if table(v, 9, 1, 'spruce', r):
            chair(v, 9, 0, 'i', 'spruce')
        v.sign(6, 2, 1, 'o', 'Quay 12-18', 'High water', 'use the stairs')
        ground(p, f, b, core, r, kind or 'cafe')
        k.face([bar(W, 'k'), bar(W, 'd', (3, 3, '_'), (9, 11, 'g'), (13, 14, 'g')), bar(W, 'd', (3, 3, '_'), (9, 11, 'g'), (13, 14, 'g')), bar(W, 'k')], 3, 1, le), k.door(3, 1, 'i', METAL)
        unit(p, core, f, 4, kind)
        return p

    def roof():
        r, p = rng('quay roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, WHITE, GRAY, 'spruce_planks')
        for x in (8, 14):
            for z in (4, 9):
                p.fill(x, 1, z, x, 2, z, WHITE)
        p.fill(8, 3, 4, 14, 3, 9, slab(PALE))
        dining(V(p), 11, 6, r, True, 'spruce'), panels(p, 8, 14, 7), panels(p, 8, 16, 7), cooler(p, 13, 12), antenna(p, 7, 16), terrace(p, 1, 15, r)
        return p
    save('medium_harbour_quay', base(), [floor(0, 'elder', 'holdout'), floor(1, 'family', 'child', True), floor(2, 'packing')], roof(), core, tone, **unit_floors(base), category='residential', zones=['core', 'mid', 'edge'], weight=16,
         min_floors=3, max_floors=6, rubble=[WHITE, GRAY, 'minecraft:cobblestone', IA + 'dark_bricks'],
         variants=[{tone: tone}, {tone: con('red')}, {tone: con('cyan')}, {tone: IA + 'dark_bricks', WHITE: con('light_gray')}, {tone: con('green')}], **INFO)


def containers():
    """23 x 18: homes in stacked freight containers, open gallery, steel stairs, a shared kitchen garden on top."""
    W, D = 23, 18
    core = Core(4, x=18, wall=GRAY, steps='tfmg:concrete_stairs')
    COLORS_ = (('red', 'blue', 'orange', 'cyan'), ('yellow', 'gray', 'green', 'red'))

    def deck(p, y=0):
        p.fill(0, y, 1, 21, y, 3, 'factory_blocks:sturdy'), p.fill(17, y, 4, 21, y, 10, 'factory_blocks:sturdy')

    def rails(p, y=1):
        p.fill(0, y, 1, 21, y, 1, 'iron_bars'), p.fill(0, y, 2, 0, y, 3, 'iron_bars')
        for z in range(1, 11):
            p.set(22, y, z, 'iron_bars'), p.set(22, y - 1, z, PLATE)
        p.fill(17, y, 11, 22, y, 11, 'iron_bars'), p.fill(17, y - 1, 11, 22, y - 1, 11, PLATE), p.set(22, y, 1, 'iron_bars')

    def unit(p, x, y, color, r, story, last):
        """5 x 14 container: kitchen at the glazed end, bed niche, bathroom at the back."""
        skin = con(color)
        p.fill(x, y, 4, x + 4, y, 16, PLATE), p.fill(x + 1, y, 5, x + 3, y, 15, 'birch_planks'), p.ring(x, y + 1, 4, x + 4, y + 3, 16, skin)
        for z in range(5, 16, 2):
            for a in (x, x + 4):
                p.fill(a, y + 1, z, a, y + 3, z, con(color) if r.random() < .8 else IA + 'rusted_iron_sheetmetal')
        v, k = V(p, 'north', (x, 4, x + 4, 16), y), V(p, 'south', (x, 4, x + 4, 16), y)
        v.face(['#####', '#V_V#', '#V_V#'], 3, 0, letters(skin, skin))
        v.door(2, 0, 'i', 'birch_door', open_=r.random() < .4)
        k.face(['#####', '#ggg#', '#ggg#'], 3, 0, letters(skin, skin))
        v.fill(1, 1, 9, 3, 3, 9, PALE), v.door(2, 9, 'i', 'birch_door', open_=True)
        room = v.sub(1, 1, 3, 8)
        color2 = r.choice(SOFT)
        for u in (0, 1, 2, 3):
            room.put(0, 1, u + 1, rf(('birch_kitchen_drawer', 'birch_kitchen_sink', 'light_stove', 'light_freezer')[u], 'r', **({'open': 'false'} if u != 1 else {})))
        room.put(0, 2, 1, RF + 'plate'), room.put(2, 1, 2, RF + 'birch_table'), room.put(2, 2, 2, r.choice((RF + 'plate', 'white_candle', 'potted_dandelion')))
        room.put(2, 1, 3, rf('birch_chair', 'o', tucked='true'))
        bed(room, 2, 6, 'i', color2), room.put(2, 1, 4, books('l')), room.put(0, 1, 7, rf('birch_storage_cabinet', 'r', hinge='left', open=str(story == 'packing').lower()))
        room.put(1, 1, 5, f'{color2}_carpet'), room.put(1, 1, 6, f'{color2}_carpet'), ceiling(room, 1, 3)
        if story == 'holdout':
            room.put(0, 1, 6, box(r)), v.set(1, 2, 0, 'spruce_planks'), v.set(3, 2, 0, 'spruce_planks'), room.sign(0, 2, 6, 'r', 'Nobody opens', 'at night')
        else:
            room.put(0, 1, 6, 'chest[facing=@r]' if story == 'packing' else 'potted_fern')
        wet = v.sub(1, 10, 3, 11)
        tiles(wet), toilet(wet, 2, 1, 'o'), basin(wet, 0, 1, 'o'), wet.put(0, 1, 0, 'cauldron') if story == 'holdout' else None

    def storey(p, y, look, r):
        for i in range(4):
            unit(p, i * 4, y, COLORS_[look][i], r, ('family', 'holdout', 'packing', 'share')[(i + look * 2) % 4], i == 3)

    def level(look, spawn=False):
        r, p = rng(f'containers {look}'), Piece(W, 4, D)
        deck(p), storey(p, 0, look, r)
        core.arrive(p), core.up(p, 0, 4), rails(p)
        p.fill(20, 1, 5, 20, 1, 8, 'iron_bars')
        for x in (0, 8, 16, 22):
            p.fill(x, 1, 1, x, 3, 1, IA + 'metal_pillar[axis=y]')
        v = V(p)
        for u in (3, 7, 11):
            v.put(u, 1, 3, r.choice(('potted_fern', box(r), 'potted_azalea_bush')))
        v.put(13, 1, 2, f'{CNF}deck_chair[color=red,facing=@o]')
        for u in range(9, 13):
            v.set(u, 2, 1, r.choice(('white_wool', 'cyan_wool', 'chain[axis=x]')))
        v.sign(5 + look * 4, 2, 3, 'o', *(('Quiet hours', '22:00 - 6:00', '(they hear it)'), ('Water rota', '4 - 3 - 2 - 1'))[look])
        if spawn:
            put(p, 21, 1, 9, 'spawner')
        return p

    def base():
        r, p = rng('containers ground'), Piece(W, 4, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'tfmg:asphalt'), storey(p, 0, 1, r), core.up(p, 0, 4)
        p.fill(20, 1, 5, 20, 1, 8, 'iron_bars')
        for x in (0, 8, 16, 22):
            p.fill(x, 1, 1, x, 3, 1, IA + 'metal_pillar[axis=y]')
        for z in (5, 11):
            p.fill(22, 1, z, 22, 3, z, IA + 'metal_pillar[axis=y]')
        v = V(p)
        v.put(17, 1, 2, 'iron_bars'), v.put(19, 1, 2, rf('recycle_bin', 'o', open='true')), v.put(20, 1, 2, rf('recycle_bin', 'o', open='false'))
        for u in (5, 6, 9, 10):
            v.put(u, 1, 2, RF + 'spruce_hedge')
        # work bench and bicycles below the stairs' far side
        for z in range(12, 17):
            put(p, 21, 1, z, box(r).replace('@o', 'west') if z % 2 else 'barrel[facing=up]' if z == 14 else 'spruce_slab[type=bottom]')
        put(p, 18, 1, 13, 'campfire[lit=false]'), put(p, 18, 1, 15, 'spruce_stairs[facing=south,half=bottom]'), put(p, 19, 1, 12, 'spawner')
        return p

    def roof():
        r, p = rng('containers roof'), Piece(W, 6, D)
        deck(p), p.fill(0, 0, 4, 16, 0, 16, PLATE), core.arrive(p), rails(p)
        p.fill(20, 1, 5, 20, 1, 8, 'iron_bars')
        for x in range(0, 17):
            p.set(x, 1, 16, 'iron_bars')
        for z in range(4, 17):
            p.set(0, 1, z, 'iron_bars')
            if z > 10:
                p.set(16, 1, z, 'iron_bars')
        for x in (2, 5):
            for z in range(6, 14):
                p.set(x, 1, z, 'composter[level=7]' if z % 3 else 'spruce_planks')
        # tarpaulin shelter
        for x in (9, 14):
            for z in (6, 11):
                p.fill(x, 1, z, x, 3, z, 'spruce_fence')
        for x in range(9, 15):
            for z in range(6, 12):
                p.set(x, 4, z, ('orange_wool', 'white_wool')[z // 2 % 2])
        dining(V(p), 11, 8, r, True, 'spruce'), panels(p, 9, 14, 6), put(p, 14, 1, 13, 'cauldron'), put(p, 13, 1, 13, 'cauldron'), put(p, 10, 1, 13, 'chest[facing=north]'), antenna(p, 1, 15)
        return p
    save('medium_harbour_containers', base(), [level(0, True), level(1)], roof(), category='residential', zones=['mid', 'edge'], weight=8, max=5, min_floors=1, max_floors=3, ruin=.8,
         rubble=[con('red'), con('blue'), PLATE, IA + 'rusted_iron_sheetmetal'], **INFO)


def market():
    """40 x 30 market hall: a vault with homes in both legs, glazed ends, painted ceiling, stalls below."""
    W, D = 40, 30
    r, p = rng('market hall'), Piece(W, 28, D)
    z0, z1 = 2, 27
    p.fill(0, 0, 0, W - 1, 0, D - 1, 'smooth_stone')
    inner = lambda x: 13 + 10 * max(0, 1 - ((x - 19.5) / 12.5) ** 2) ** .5
    outer = lambda x: 17 + 9 * max(0, 1 - ((x - 19.5) / 20) ** 2) ** .5
    paint = ('orange_terracotta', 'yellow_terracotta', 'lime_terracotta', 'red_terracotta', 'orange_terracotta', 'light_blue_terracotta', 'yellow_terracotta')
    stone, dark = PALE, GRAY
    for x in range(W):
        top = round(outer(x))
        low = 0 if x < 8 or x > 31 else round(inner(x))
        for z in range(z0, z1 + 1):
            for y in range(low, top + 1):
                leg = x < 8 or x > 31
                if leg and y <= 12 and 0 < x % 32 < 7 and z0 < z < z1:
                    continue
                skin = y == top or x in (0, W - 1) or z in (z0, z1)
                p.set(x, y, z, stone if skin else paint[(x // 3 + z // 4 + y // 5) % 7] if y == low and not leg else dark)
            if low:
                p.set(x, low, z, paint[(x // 3 + z // 4) % 7])
    for x in (7, 32):
        for z in range(z0 + 1, z1):
            for y in range(1, 14):
                p.set(x, y, z, paint[(z // 4 + y // 3) % 7])
    p.fill(8, 0, z0, 31, 0, z1, IA + 'large_ceramic_tiles'), p.fill(1, 0, z0 + 1, 6, 0, z1 - 1, 'polished_andesite'), p.fill(33, 0, z0 + 1, 38, 0, z1 - 1, 'polished_andesite')
    # glazed ends on a steel net, doors in the middle
    for z in (z0 + 1, z1 - 1):
        for x in range(8, 32):
            for y in range(1, round(inner(x))):
                steel = x in (8, 13, 19, 20, 26, 31) or y % 5 == 0
                p.set(x, y, z, IA + 'metal_plate_block' if steel else 'create:framed_glass')
    for side, z in (('north', z0 + 1), ('south', z1 - 1)):
        v = V(p)
        for u in (15, 16, 23, 24):
            for y in (1, 2):
                v.set(u, y, z, None), p.keep.add((u, y, z - 1)), p.keep.add((u, y, z + 1))
        v.door(16, z, 'i', METAL, open_=True), v.door(24, z, 'i', METAL, open_=True), v.fill(14, 3, z - 1 if side == 'north' else z + 1, 25, 3, z - 1 if side == 'north' else z + 1, con('orange'))
        for y in range(8, 14):
            if (22, y, z) in p.cells and y > 9:
                p.set(22, y, z, None), p.set(23, y, z, None)
    # legs: shops on the hall floor, two storeys of homes above, stairs at the back
    for x0, x1, side in ((1, 6, 'east'), (33, 38, 'west')):
        out = 0 if x0 == 1 else W - 1
        wall = 7 if x0 == 1 else 32
        for y in (4, 8):
            p.fill(x0, y, z0 + 1, x1, y, z1 - 1, 'birch_planks')
        fx = x1 - 1 if x0 == 1 else x0
        flight(p, fx, 18, 'south', 0, 4, 2), flight(p, fx, 18, 'south', 4, 4, 2)
        for y in (0, 4, 8):
            # stair room z 17..26, with a wall towards the homes
            p.fill(x0, y + 1, 16, x1, y + 3 + (y == 8), 16, stone)
            if y:
                cx = x0 + 1 if x0 == 1 else x1 - 1
                V(p, y=y).door(cx, 16, 'i', 'birch_door', open_=y == 4)
            for z in (5, 8, 12, 14, 20, 24):
                p.fill(out, y + 1 + (y == 0), z, out, y + 2, z + (z < 16), GLASS)
        for z in (18, 19, 20, 21):
            nx = fx - 1 if x0 == 1 else fx + 2
            p.set(nx, 9, z, 'iron_bars'), p.set(nx, 5, z, 'iron_bars')
        lobby = V(p)
        lobby.door(wall, 24, 'r', METAL, open_=True), p.set(wall, 3, 24, stone)
        # ground floor shops, open to the hall
        s = V(p, side, (x0, z0 + 1, x1, 15))
        for a, c, kind in ((1, 5, 'a'), (7, 12, 'b')):
            for u in range(a, c + 1):
                for y in (1, 2, 3):
                    q = s.at(u, y, -1)
                    p.set(*q, None)
            for u in range(a, c + 1):
                if u != c:
                    s.put(u, 1, 0, 'smooth_quartz' if kind == 'a' else 'spruce_planks')
                shelf(s, u, s.N - 1, 'o', r)
            s.put(a + 1, 2, 0, f'{CNF}cash_register[facing=@i]'), s.put(a, 1, 3, rf('light_freezer', 'r', open='true')), ceiling(s, a + 2, 3)
        s.fill(6, 1, 0, 6, 3, s.N - 1, stone)
        s.put(3, 1, 4, 'barrel[facing=up]') if x0 == 1 else bed(s, 9, 3, 'l', 'gray')
        # homes: living and kitchen at the hall window, bath, bedroom
        for y, story in ((4, 'packing' if x0 == 1 else 'family'), (8, 'holdout' if x0 == 1 else 'elder')):
            h = V(p, side, (x0, z0 + 1, x1, 15), y)
            top = 3 + (y == 8)
            for u in (1, 2, 3, 9, 10, 11):
                h.set(u, 2, -1, GLASS)
            h.fill(5, 1, 0, 5, top, h.N - 1, stone), h.door(5, h.N - 2, 'l', 'birch_door', open_=True)
            bedroom(h.sub(0, 0, 4, h.N - 1), r, story)
            k_ = h.sub(6, 0, 12, h.N - 1)
            k_.fill(0, 1, 2, 2, top, 2, stone), k_.fill(2, 1, 0, 2, top, 2, stone), k_.door(2, 1, 'l', 'birch_door', open_=True)
            wet = k_.sub(0, 0, 1, 1)
            tiles(wet), toilet(wet, 0, 0, 'i'), basin(wet, 0, 1, 'r')
            sofa(k_, 5, 0, 'i', 2, 'cyan'), k_.put(5, 1, 2, CNF + 'oak_coffee_table'), k_.put(5, 2, 2, RF + 'plate')
            for w, name in enumerate(('birch_kitchen_drawer', 'birch_kitchen_sink', 'light_stove')):
                k_.put(1 + w, 1, k_.N - 1, rf(name, 'o', **({} if 'sink' in name else {'open': 'false'})))
            ceiling(k_, 4, 3, 4 + (y == 8))
    # stalls in rows under awnings, one turned over, a kitchen island of the last camp
    tones = ('red', 'yellow', 'lime', 'light_blue', 'orange', 'white')
    hall_ = V(p, 'north', (8, 4, 31, 25))
    for i, (u, w) in enumerate(((2, 3), (9, 3), (16, 3), (2, 10), (16, 10), (2, 16), (9, 16), (16, 16))):
        c = tones[i % 6]
        for a in range(5):
            goods = r.choice((f'{CNF}cardboard_crate[facing=@o]', 'composter[level=4]', f'{RF}oak_crate[open=true]', 'smooth_quartz_slab[type=top]'))
            hall_.put(u + a, 1, w, goods) if a != 2 else None
            for z in (0, 1, 2):
                hall_.set(u + a, 4 if z != 1 else 5, w + z, f'{c}_wool' if a % 2 == 0 else 'white_wool') if i != 4 else None
        for a in (0, 4):
            if i != 4:
                hall_.fill(u + a, 1, w + 2, u + a, 3, w + 2, 'spruce_fence')
        hall_.put(u + 1, 1, w + 2, box(r)), hall_.put(u + 3, 2, w, RF + 'plate') if i % 3 == 0 else None
        if i == 4:
            for a, z in ((0, 1), (2, 2), (3, 1), (5, 2)):
                hall_.put(u + a, 1, w + z, 'spruce_slab[type=bottom]')
    dining(hall_, 10, 9, r, True, 'oak'), dining(hall_, 10, 12, r, True, 'oak'), bed(hall_, 14, 10, 'l', 'gray'), bed(hall_, 14, 12, 'l', 'red')
    hall_.put(13, 1, 14, 'campfire[lit=false]'), hall_.put(8, 1, 11, 'cauldron')
    put(p, 20, 1, 21, 'spawner')
    for x in (14, 19, 25):
        for z in (8, 15, 22):
            top = round(inner(x))
            p.fill(x, top - 4, z, x, top - 1, z, 'chain[axis=y]'), p.set(x, top - 5, z, 'redstone_lamp')
    # skylights in the ridge, plants on the roof
    for z in range(6, 25, 4):
        for x in (17, 18, 21, 22):
            for y in range(round(inner(x)), round(outer(x)) + 1):
                p.set(x, y, z, 'create:tiled_glass'), p.set(x, y, z + 1, 'create:tiled_glass')
    v = V(p)
    for u in (9, 10, 11, 28, 29, 30):
        v.put(u, 1, 1, RF + 'azalea_hedge')
    v.sign(17, 2, 2, 'o', 'MARKET HALL', 'Take what you', 'need. Pay later')
    # facade of the legs: ribs, coloured window surrounds, windows of the homes towards the street
    for x in (0, W - 1):
        for z in range(z0, z1 + 1):
            for y in range(1, 17):
                if (x, y, z) in p.cells and p.cells[x, y, z] == 'tfmg:white_concrete':
                    if z % 4 == 3 or y == 1:
                        p.set(x, y, z, LIGHT)
                    elif y in (4, 8, 12):
                        p.set(x, y, z, GRAY)
    for z in (z0, z1):
        for a in (2, 34):
            for y in (5, 9):
                p.fill(a, y, z, a + 3, y + 2, z, paint[(a + y) % 7]), p.fill(a + 1, y + 1, z, a + 2, y + 1, z, GLASS)
            p.fill(a, 14, z, a + 3, 14, z, LIGHT), p.fill(a, 16, z, a + 3, 16, z, LIGHT)
    # landings on the upper storeys were used as stores
    for x0, x1 in ((1, 6), (33, 38)):
        for y in (0, 4, 8):
            q = V(p, 'south', (x0, 17, x1, z1 - 1), y)
            for u in range(6):
                if r.random() < .75 and q.put(u, 1, 0, r.choice((box(r, 'i'), rf('spruce_storage_cabinet', 'i', hinge='left', open='false'), rf('recycle_bin', 'i', open='false')))) and r.random() < .4:
                    q.put(u, 2, 0, box(r, 'i'))
            q.put(0 if x0 == 1 else 5, 1, 3, r.choice(('potted_fern', 'potted_azalea_bush')))
    p = thin(p, r, 4)
    save('medium_harbour_market', p, category='retail', role='mall', zones=['core', 'mid', 'edge'], weight=10, max=1, rubble=[PALE, GRAY, 'minecraft:orange_terracotta', 'minecraft:gravel'], **INFO)


for n, make in (('medium_harbour_stack', stack), ('medium_harbour_canal', canal), ('medium_harbour_quay', quay), ('medium_harbour_containers', containers), ('medium_harbour_market', market)):
    if wanted(n):
        make()
