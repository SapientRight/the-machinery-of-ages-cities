"""Buildings every medium city shares: general hospital, school with yard, office block, car park, substation."""
from midcity_lib import *
from midcity_rooms import *
from midcity_public import *

INFO = dict(tiers=['medium'], styles=['medium_eixample', 'medium_harbour', 'medium_motor'])
WHITE, GRAY, LIGHT, PALE = 'minecraft:white_concrete', con('gray'), con('light_gray'), con('white')
METAL, PLATE, PILLAR = IA + 'metal_door', IA + 'metal_plate_block', IA + 'metal_pillar[axis=y]'
LAMP = RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]'


def hospital():
    """40 x 28, five to seven storeys: glazed entrance hall, projecting ward bays, helicopter deck."""
    W, D, f, b = 40, 28, 7, 25
    core = Core(13, wall=PALE)
    teal = con('cyan')
    le = letters(WHITE, PALE, teal, d=GRAY, r='red_concrete', h=con('light_blue'))
    rooms = [(6, 13), (15, 22), (24, 31), (33, 38)]

    def floor(look, front, back, annex, spawn=False):
        r, p = rng(f'hospital {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'polished_diorite', PALE)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        g = bar(W, '#', (1, 4, 'V'), *[(a, c, 'V') for a, c in rooms], *[(a + 3, a + 3, 'h' if look % 2 else '%') for a, c in rooms])
        v.face([bar(W, '#', (0, 5, '%')), g, g, bar(W, '=')], 3, f, le)
        # box frames that jump from bay to bay
        for i, (a, c) in enumerate(rooms):
            deep = 2 if (i + look) % 2 else 1
            for w in range(f - deep, f):
                for y in (0, 3):
                    v.fill(a - 1, y, w, c + 1, y, w, teal if deep == 2 else PALE)
                for u in (a - 1, c + 1):
                    v.fill(u, 0, w, u, 3, w, teal if deep == 2 else PALE)
            if deep == 2:
                v.fill(a, 1, f - 2, c, 1, f - 2, 'light_blue_stained_glass_pane')
        w = bar(W, '#', (2, 3, 'g'), *[(a + 1, c - 1, 'g') for a, c in rooms], *[(a + 4, a + 4, '=') for a, c in rooms])
        k.face([bar(W, '#'), w, w, bar(W, '=')], 3, 2, le)
        k.face([bar(W, '.', *[(a + 1, c - 1, 'u') for a, c in rooms]), bar(W, '.', *[(a + 4, a + 4, 'a') for a, c in rooms])], 3, 1, le)
        e = V(p, 'east')
        for z in (15, 16):
            for y in (1, 2):
                e.set(z, y, 0, le['V'])
        corridor(p, 0, f, b, core, r, front, back, 8, inner=PALE, annex=annex, spawn=spawn, runner=None, glazed=True)
        c = V(p, 'north', (6, 15, 38, 16))
        bed(c, 9, 0, 'l', 'white'), bed(c, 22, 1, 'r', 'white'), c.put(14, 1, 0, 'light_gray_wool'), drip(c, 7, 0), c.put(19, 1, 0, box(r)), c.put(17, 1, 1, rf('birch_chair', 'o', tucked='false'))
        c.sign(16, 2, 1, 'o', *(('Ward 1-4', 'Masks on!'), ('Theatre 1-2', 'No entry'), ('Children', 'be brave'))[look])
        return thin(p, r, 3)

    def base():
        r, p = rng('hospital ground'), Piece(W, 5, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'smooth_stone'), p.fill(24, 0, 0, W - 1, 0, 6, 'tfmg:asphalt')
        shell(p, 0, 5, f, b, WHITE, 'polished_diorite', GRAY)
        core.up(p, 0, 5)
        v, k = V(p), V(p, 'south')
        v.face([bar(W, '='), bar(W, '#', (33, 38, 'V')), bar(W, '#', (1, 4, 'V'), (33, 38, 'V')), bar(W, '#', (1, 4, 'V'), (33, 38, 'V'))], 4, f, le)
        # entrance hall in front of the house
        p.fill(6, 0, 1, 23, 0, 7, 'polished_diorite'), p.ring(6, 1, 1, 23, 3, 7, PALE), p.fill(5, 4, 0, 24, 4, 6, PALE), p.fill(5, 4, 0, 24, 4, 0, teal)
        q = bar(W, '.', (7, 22, 'V'), (10, 10, '='), (14, 14, '='), (17, 17, '='), (21, 21, '='), (15, 16, '_'))
        v.face([bar(W, '.', (7, 22, 'V'), (10, 10, '='), (21, 21, '=')), q, q], 3, 1, le)
        v.door(15, 1, 'i', METAL, open_=True), v.door(16, 1, 'i', METAL, hinge='right', open_=True)
        for side, at in (('west', 6), ('east', 23)):
            for z in (3, 4, 5):
                p.fill(at, 1, z, at, 3, z, le['V'])
        for a, c in rooms[:2]:
            for u in range(a + 1, c):
                for y in (1, 2, 3):
                    p.set(u, y, f, None)
                p.keep |= {(u, 1, f), (u, 2, f)}
        hall_ = V(p, 'north', (7, 2, 22, 6))
        for u in (0, 1, 2, 12, 13, 14):
            chair(hall_, u, 2, 'i' if u % 2 else 'o', 'birch')
        hall_.put(4, 1, 1, 'potted_azalea_bush'), hall_.put(11, 1, 1, 'potted_azalea_bush'), bed(hall_, 1, 0, 'l', 'white'), hall_.put(5, 1, 3, 'white_wool')
        hall_.sign(3, 2, 0, 'i', 'Triage', 'red: wait', 'black: pray')
        for u in (3, 8, 12):
            hall_.put(u, 3, 2, LAMP)
        # ambulance bay
        p.fill(24, 4, 3, 32, 4, 6, PALE), p.fill(32, 1, 3, 32, 3, 3, PILLAR), p.fill(25, 0, 3, 31, 0, 3, 'yellow_concrete')
        for x in range(26, 31):
            for z in (4, 5):
                p.set(x, 1, z, 'black_concrete' if x in (27, 29) else 'white_concrete'), p.set(x, 2, z, 'black_stained_glass' if x == 30 else 'white_concrete' if x != 28 else 'red_concrete')
        v.set(25, 1, f, None), v.door(25, f, 'i', METAL, open_=True)
        # sandbags and fence of the last cordon
        for u in (25, 26, 34, 35, 36):
            v.put(u, 1, 1, 'smooth_sandstone'), v.put(u, 2, 1, 'smooth_sandstone_slab[type=bottom]') if u % 2 else None
        for u in (27, 28, 37, 38):
            v.put(u, 1, 1, 'iron_bars')
        g = bar(W, '#', (3, 3, '_'), *[(a + 1, c - 1, 'g') for a, c in rooms])
        k.face([bar(W, '='), bar(W, '#'), g, g.replace('g', '=')], 4, 2, le)
        k.door(3, 2, 'i', METAL)
        for u in (10, 11, 12, 20, 21):
            k.put(u, 1, 1, rf('recycle_bin', 'o', open='true') if u % 3 else 'white_wool')
        corridor(p, 0, f, b, core, r, [lambda q, s: waiting(q, s), nurses, doctor, evidence], [xray, operating, canteen, food_counter], 8, inner=PALE, h=5, annex=(store, washroom), runner=None)
        put(p, 37, 1, 16, 'spawner')
        c = V(p, 'north', (6, 15, 38, 16))
        bed(c, 12, 0, 'l', 'white'), bed(c, 20, 1, 'l', 'white'), c.put(23, 1, 1, 'red_carpet'), c.put(24, 1, 1, 'red_carpet')
        return thin(p, r, 4)

    def roof():
        r, p = rng('hospital roof'), Piece(W, 8, D)
        flat_roof(p, f, b, core, WHITE, PALE)
        v = V(p)
        v.face([bar(W, '=')], 0, 6, le)
        v.fill(6, 1, 6, 12, 7, 6, WHITE), cross(v, 9, 4, 5, 'lime_concrete')
        for u, y in ((9, 6), (9, 2), (7, 4), (11, 4)):
            v.set(u, y, 5, 'lime_concrete')
        # helicopter deck on columns with a stair
        x0, z0, x1, z1 = 22, 9, 36, 23
        for x in (x0 + 1, 29, x1 - 1):
            for z in (z0 + 1, 16, z1 - 1):
                p.fill(x, 1, z, x, 2, z, PILLAR)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                d = ((x - 29) ** 2 + (z - 16) ** 2) ** .5
                if abs(x - 29) + abs(z - 16) < 12:
                    letter = (x in (27, 31) and 13 <= z <= 19) or (z == 16 and 27 <= x <= 31)
                    p.set(x, 3, z, 'white_concrete' if letter else 'yellow_concrete' if 5.4 < d < 6.5 else GRAY)
        flight(p, 19, 15, 'east', 0, 3, 2, 'tfmg:concrete_stairs')
        for z in range(15, 17):
            p.set(22, 3, z, GRAY)
        p.set(31, 4, 21, 'white_wool'), p.set(32, 4, 21, box(r).replace('@o', 'south')), p.set(26, 4, 11, 'orange_wool'), p.set(26, 4, 12, 'orange_carpet')
        cooler(p, 8, 20), cooler(p, 12, 20), cooler(p, 16, 20), panels(p, 8, 9, 8), panels(p, 8, 11, 8), antenna(p, 17, 23)
        return p
    save('medium_hospital', base(), [floor(0, [ward(), ward('camp'), ward(), doctor], [ward(), nurses, ward(), store], (store, washroom), True),
                                     floor(1, [operating, nurses, operating, doctor], [xray, science, ward(), evidence], (store, washroom)),
                                     floor(2, [ward('child'), ward('child'), ward(), boss], [doctor, meeting, ward('camp'), store], (washroom, store))], roof(), core, teal,
         category='medical', role='hospital', zones=['mid', 'core'], weight=5, max=1, min_floors=4, max_floors=6, rubble=[WHITE, PALE, 'minecraft:cobblestone', PLATE], **INFO)


def school():
    """40 x 34: three storeys of class rooms behind a fenced yard with ball court and bicycle stand."""
    W, D, f, b = 40, 34, 14, 32
    core = Core(20, wall=LIGHT)
    brick = IA + 'dark_bricks'
    le = letters(brick, PALE, con('yellow'), y='yellow_concrete', o='orange_concrete', t='cyan_concrete', x='lime_concrete')
    rooms = [(6, 13), (15, 22), (24, 31), (33, 38)]

    def windows(look):
        return bar(W, '#', (1, 4, 'V'), *[(a, c, 'V') for a, c in rooms], *[(a + 2, a + 2, 'yotx'[(i + look) % 4]) for i, (a, c) in enumerate(rooms)], *[(a + 5, a + 5, 'yotx'[(i + look + 2) % 4]) for i, (a, c) in enumerate(rooms)])

    def back_wall(k, h):
        w = bar(W, '#', (2, 3, 'g'), *[(a + 1, a + 2, 'g') for a, c in rooms], *[(c - 2, c - 1, 'g') for a, c in rooms])
        k.face([bar(W, '#'), w, w, bar(W, '=')], 3, 1, le)

    def floor(look, front, back, annex, spawn=False):
        r, p = rng(f'medium school {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, brick, ('birch_planks', 'oak_planks')[look], PALE)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        g = windows(look)
        v.face([bar(W, '='), g, g, bar(W, '=')], 3, f, le)
        fin = bar(W, '.', (0, 0, '#'), (5, 5, '#'), (14, 14, '#'), (23, 23, '#'), (32, 32, '#'), (39, 39, '#'))
        v.face([bar(W, '#'), fin, fin, bar(W, '#')], 3, f - 1, le)
        v.face([bar(W, '.', *[(a, c, 'u') for a, c in rooms])], 3, f - 2, le)
        back_wall(k, 4)
        corridor(p, 0, f, b, core, r, front, back, 8, inner=PALE, annex=annex, spawn=spawn, runner=None, glazed=True)
        c = V(p, 'north', (6, 22, 38, 23))
        for u in (6, 7, 8, 15, 16, 24, 25, 26):
            c.put(u, 1, 0 if u in (15, 16) else 1, rf('oak_storage_cabinet', 'i' if u in (15, 16) else 'o', hinge='left', open=str(u % 5 == 0).lower()))
        c.put(12, 1, 0, 'red_wool'), c.put(20, 1, 1, box(r)), c.sign(12, 2, 1, 'o', 'Spring concert', 'moved to', 'next year')
        return thin(p, r, 3)

    def base():
        r, p = rng('medium school ground'), Piece(W, 4, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'tfmg:asphalt')
        shell(p, 0, 4, f, b, brick, 'polished_andesite', PALE)
        core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        g = bar(W, '#', (1, 4, 'V'), *[(a, c, 'V') for a, c in rooms], (16, 17, '_'))
        v.face([bar(W, '='), g, g, bar(W, '=')], 3, f, le)
        v.door(16, f, 'i', 'oak_door', open_=True), v.door(17, f, 'i', 'oak_door', hinge='right', open_=True)
        for u, c in ((13, 'yellow_concrete'), (20, 'cyan_concrete')):
            v.fill(u, 1, 10, u, 3, 13, c)
        v.fill(13, 3, 9, 20, 3, 13, PALE)
        for u in (0, 5, 14, 23, 32, 39):
            v.fill(u, 1, f - 1, u, 3, f - 1, brick) if u not in (14,) else None
        v.sign(15, 2, 13, 'o', 'SCHOOL', 'Assembly point', 'full since 6:00')
        p.notice(14, 2, 13, 'north', 'SHELTER', 'under the hatch', 'Room for 60.', '112 came')
        k.face([bar(W, '#'), bar(W, '#', (3, 3, '_'), *[(a + 1, c - 1, 'g') for a, c in rooms]), bar(W, '#', (3, 3, '_'), *[(a + 1, c - 1, '=') for a, c in rooms]), bar(W, '=')], 3, 1, le)
        k.door(3, 1, 'i', METAL)
        corridor(p, 0, f, b, core, r, [store, lambda q, s: waiting(q, s, 'oak_planks', ('Visitors', 'sign in here')), library, boss], [canteen, food_counter, classroom(), staff_room], 8, inner=PALE,
                 annex=(washroom, store), runner=None)
        # yard: court, trees, bicycle stand, fence with an open gate
        p.fill(24, 0, 2, 37, 0, 10, 'green_concrete'), p.ring(24, 0, 2, 37, 0, 10, 'white_concrete'), p.fill(31, 0, 2, 31, 0, 10, 'white_concrete')
        for x, d in ((25, 1), (36, -1)):
            p.fill(x, 1, 6, x, 3, 6, 'iron_bars'), p.fill(x, 3, 5, x, 3, 7, 'white_concrete')
        p.set(30, 1, 4, 'orange_wool')
        for x, z in ((3, 4), (9, 9), (3, 10), (21, 3)):
            p.set(x, 0, z, 'grass_block'), p.fill(x, 1, z, x, 3, z, 'oak_log[axis=y]')
            for a in (-1, 0, 1):
                for c in (-1, 0, 1):
                    if (a, c) != (0, 0):
                        p.set(x + a, 3, z + c, 'oak_leaves[persistent=true,distance=1]')
        for x in (8, 9, 10, 11):
            p.set(x, 1, 2, 'iron_bars')
        for x, z in ((6, 6), (7, 6), (21, 7), (21, 8)):
            p.set(x, 1, z, 'spruce_slab[type=bottom]')
        for x in range(W):
            if x not in (15, 16, 17, 18):
                p.set(x, 1, 0, 'iron_bars'), p.set(x, 2, 0, 'iron_bars')
        for z in range(1, 13):
            for x in (0, W - 1):
                p.set(x, 1, z, 'iron_bars'), p.set(x, 2, z, 'iron_bars')
        for x in (0, 14, 19, 39):
            p.fill(x, 1, 0, x, 3, 0, brick)
        # tents: the yard was the assembly point
        for x, c in ((5, 'white'), (10, 'orange')):
            for z in (7, 8, 9) if x == 5 else ():
                p.set(x - 1, 1, z, f'{c}_wool'), p.set(x + 1, 1, z, f'{c}_wool'), p.set(x, 2, z, f'{c}_wool')
        put(p, 12, 1, 5, 'campfire[lit=false]'), put(p, 13, 1, 6, 'spruce_slab[type=bottom]'), put(p, 37, 1, 22, 'spawner')
        return thin(p, r, 4)

    def roof():
        r, p = rng('medium school roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, brick, PALE)
        V(p).face([bar(W, '=')], 0, f - 1, le)
        for x in range(8, 36, 7):
            p.ring(x, 1, 18, x + 4, 1, 21, PALE), p.fill(x, 2, 18, x + 4, 2, 21, 'light_gray_stained_glass'), panels(p, x, 27, 5), panels(p, x, 29, 5)
        cooler(p, 9, 24), cooler(p, 23, 24), antenna(p, 37, 16), terrace(p, 8, 15, r)
        return p
    save('medium_school', base(), [floor(0, [classroom(), classroom(), classroom('shelter'), staff_room], [science, classroom(), classroom(), washroom], (store, washroom), True),
                                   floor(1, [classroom(), science, classroom(), boss], [classroom('shelter'), library, classroom(), store], (washroom, store))], roof(), core, PALE,
         category='civic', role='school', zones=['mid', 'edge', 'core'], weight=5, max=2, min_floors=2, max_floors=3, rubble=[brick, PALE, 'minecraft:cobblestone', 'minecraft:oak_planks'],
         variants=[{brick: brick}, {brick: IA + 'ash_bricks'}, {brick: IA + 'sandy_bricks'}], **INFO)


def office():
    """22 x 22 office block, eight to fourteen storeys: glass front between fins, open plan, private offices, canteen."""
    W, D, f, b = 22, 22, 2, 20
    core = Core(8, wall=LIGHT)
    le = letters(GRAY, PALE, con('blue'), q='create:framed_glass', d=con('black'), m=PLATE)

    def side_glass(p):
        for side in ('west', 'east'):
            e = V(p, side)
            for a, c in (((3, 5), (16, 18)) if side == 'west' else ((3, 5), (9, 11), (16, 18))):
                for y in (1, 2):
                    e.fill(a, y, 0, c, y, 0, le['V'])

    def floor(look, kind, spawn=False):
        r, p = rng(f'office {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, GRAY, ('polished_andesite', 'light_gray_wool', 'gray_wool')[look], GRAY)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        g = bar(W, 'V', (0, 0, '#'), (21, 21, '#'), (7, 7, '='), (14, 14, '='))
        v.face([bar(W, ('%', '=', '=')[look], (0, 0, '#'), (21, 21, '#')), g, g, bar(W, '=')], 3, f, le)
        fins = bar(W, '.', (0, 0, '='), (3, 3, '|'), (7, 7, '='), (10, 10, '|'), (14, 14, '='), (17, 17, '|'), (21, 21, '='))
        v.face([fins] * 4, 3, 1, le)
        if look == 1:       # winter garden pushed out of the front
            v.fill(8, 0, 0, 13, 0, 1, PALE), v.fill(8, 3, 0, 13, 3, 1, PALE)
            for y in (1, 2):
                v.fill(8, y, f, 13, y, f, None), v.fill(8, y, 0, 13, y, 0, le['V']), v.set(8, y, 0, PALE), v.set(13, y, 0, PALE), v.set(10, y, 1, None)
            v.put(9, 1, 1, 'potted_azalea_bush'), v.put(12, 1, 1, 'potted_fern')
        w = bar(W, 'g', (0, 0, '#'), (5, 6, '#'), (11, 12, '#'), (16, 17, '#'), (21, 21, '#'), (1, 1, '#'))
        k.face([bar(W, '#'), w, w, bar(W, '=')], 3, 1, le)
        k.face([bar(W, '.', (5, 5, '|'), (11, 11, '|'), (17, 17, '|'))] * 4, 3, 0, le), k.face([bar(W, '.', (6, 6, 'a'), (12, 12, 'a'))], 1, 0, le)
        side_glass(p)
        offices(p, 0, f, b, core, r, kind, spawn=spawn)
        return thin(p, r, 2)

    def base():
        r, p = rng('office lobby'), Piece(W, 6, D)
        shell(p, 0, 6, f, b, GRAY, 'polished_diorite', PALE)
        core.up(p, 0, 6), core.walls(p, 0, 6, 6, front=False)
        p.fill(0, 0, 0, W - 1, 0, 1, 'smooth_stone'), p.fill(0, 0, 21, W - 1, 0, 21, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        g = bar(W, 'q', (0, 0, '#'), (21, 21, '#'), (7, 7, '='), (14, 14, '='))
        low = bar(W, 'q', (0, 0, '#'), (21, 21, '#'), (7, 7, '='), (14, 14, '='), (10, 11, '_'))
        v.face([bar(W, '='), g, g, low, low], 5, f, le)
        v.door(10, f, 'i', METAL, open_=True), v.door(11, f, 'i', METAL, hinge='right')
        v.fill(6, 3, 0, 15, 3, 1, PALE), v.fill(6, 3, 0, 15, 3, 0, con('blue'))
        for u in (0, 7, 14, 21):
            v.fill(u, 1, 1, u, 5, 1, PALE), v.set(u, 5, 0, le['u'])
        for u in (3, 4, 17, 18):
            v.put(u, 1, 0, RF + 'spruce_hedge')
        v.sign(9, 2, 1, 'o', 'Tower closed', 'Staff: go home', 'and stay there')
        k.face([bar(W, '='), bar(W, '#'), bar(W, '#', (3, 3, '='), (15, 18, 'g')), bar(W, '#', (3, 3, '_'), (15, 18, 'g')), bar(W, '#', (3, 3, '_'))], 5, 1, le)
        k.door(3, 1, 'i', METAL)
        # lobby: reception, gates, lounge; behind it mail room, toilets and the post counter
        p.fill(core.xw, 1, core.c1 + 1, W - 2, 5, core.c1 + 1, LIGHT), p.fill(13, 1, 15, 13, 5, 19, LIGHT), p.fill(core.xw, 1, 15, core.xw, 5, 19, LIGHT)
        v.door(9, 14, 'i', 'birch_door', open_=True), v.door(17, 14, 'i', 'birch_door'), v.door(core.cw, 14, 'i', METAL)
        q = V(p, 'north', (1, 3, 20, 13))
        for u in range(9, 14):
            q.put(u, 1, 6, 'smooth_quartz')
        q.put(9, 1, 7, 'smooth_quartz'), q.put(13, 1, 7, 'smooth_quartz'), q.put(10, 2, 6, rf('computer', 'i', powered='false')), swivel(q, 10, 7, 'o', 'black'), swivel(q, 12, 8, 'l', 'black')
        q.fill(9, 2, 10, 13, 4, 10, con('blue')), q.fill(9, 1, 10, 13, 1, 10, con('blue')), q.sign(11, 3, 9, 'o', 'Floor 1-4 law', '5-9 insurance', '10 canteen')
        for z in (5, 7, 9):
            q.put(5, 1, z, 'iron_bars'), q.put(5, 1, z + 1, 'light_blue_stained_glass_pane') if z != 7 else None
        sofa(q, 16, 0, 'i', 3, 'gray'), sofa(q, 19, 2, 'l', 2, 'gray'), q.put(17, 1, 2, CNF + 'dark_oak_coffee_table'), carpet(q, 15, 1, 18, 4, 'light_gray')
        for u, w in ((0, 0), (14, 0), (19, 8)):
            q.put(u, 1, w, 'potted_azalea_bush')
        # barricade against the glass
        for u in (2, 3, 4):
            q.put(u, 1, 0, RF + 'spruce_table'), q.put(u, 2, 0, rf('spruce_chair', 'i', tucked='false')) if u != 3 else None
        for u, w in ((4, 3), (11, 3), (17, 6)):
            p.set(u + 1, 5, w + 3, LAMP)
        toilets(V(p, 'north', (14, 15, 20, 19)), r)
        m = V(p, 'south', (6, 15, 12, 19))
        for u in range(0, 7):
            shelf(m, u, 0, 'i', r)
        m.put(0, 1, 2, 'barrel[facing=up]'), m.put(6, 1, 1, box(r))
        put(p, 18, 1, 12, 'spawner')
        return p

    def roof():
        r, p = rng('office roof'), Piece(W, 14, D)
        flat_roof(p, f, b, core, GRAY, PALE)
        v = V(p)
        v.face([bar(W, '=')], 0, 1, le)
        # setback plant floor with louvres and blue crown
        x0, z0, x1, z1 = 8, 5, 19, 17
        p.ring(x0, 1, z0, x1, 5, z1, GRAY), p.fill(x0, 6, z0, x1, 6, z1, PALE)
        for side in SIDES:
            e = V(p, side, (x0, z0, x1, z1))
            for u in range(1, e.U - 1):
                if u % 4:
                    e.fill(u, 3, 0, u, 4, 0, 'factory_blocks:grate')
        v.door(12, z0, 'i', METAL, open_=True)
        inner = V(p, 'north', (x0 + 1, z0 + 1, x1 - 1, z1 - 1))
        for u in (1, 4, 7):
            inner.fill(u, 1, 6, u + 1, 2, 8, PLATE), inner.set(u, 3, 7, 'factory_blocks:medium_fan[facing=north]')
        bed(inner, 1, 1, 'l', 'gray'), inner.put(3, 1, 0, 'campfire[lit=false]'), inner.put(9, 1, 0, box(r)), inner.put(9, 1, 1, 'chest[facing=west]'), put(p, 16, 1, 9, 'spawner')
        for x in (x0, x1):
            for z in (z0, z1):
                p.fill(x, 7, z, x, 8, z, con('blue'))
        p.ring(x0, 9, z0, x1, 9, z1, con('blue')), antenna(p, 14, 11, 7, 7), panels(p, 10, 8, 3, 7), panels(p, 10, 13, 3, 7)
        cooler(p, 2, 4), cooler(p, 2, 17), panels(p, 9, 3, 9)
        return p
    save('medium_office', base(), [floor(0, 'open'), floor(1, 'cells', True), floor(2, 'staff')], roof(), core, PALE, category='office', zones=['core', 'mid'], weight=9, max=6, min_floors=6, max_floors=12,
         min_development=.3, rubble=[GRAY, PALE, 'minecraft:gravel', IA + 'metal_plate_block'],
         variants=[{GRAY: GRAY}, {GRAY: IA + 'dark_bricks', con('blue'): con('orange')}, {GRAY: con('light_gray'), con('blue'): con('green')}, {GRAY: IA + 'sandy_bricks', con('blue'): con('brown')}], **INFO)


def parking():
    """24 x 22 car park: a real ramp on every deck, abandoned cars, camps, stair tower in colour."""
    W, D, f, b = 24, 22, 1, 20
    core = Core(8, wall=con('yellow'))
    le = letters(con('light_gray'), GRAY, con('yellow'), m=IA + 'iron_sheetmetal')
    deck = 'tfmg:concrete'
    r0, r1 = 18, 21  # ramp lanes

    def ramp(p, y=0, from_below=True, up=True):
        if from_below:
            p.fill(r0, y, 7, r1, y, 18, None), p.fill(r0, y, 5, r1, y, 6, 'tfmg:concrete_slab[type=bottom]')
        if up:
            for i in range(6):
                s = i + 1
                for z in (18 - 2 * i, 17 - 2 * i):
                    for x in range(r0, r1 + 1):
                        p.set(x, y + (s + 1) // 2, z, 'tfmg:concrete_slab[type=bottom]' if s % 2 else 'tfmg:concrete')
        for z in range(5, 19):
            p.set(r0 - 1, y + 1, z, 'tfmg:concrete_wall')

    def level(p, y, h, r, cars):
        """Open decks: parapet bands, columns, bay lines."""
        W1 = W - 1
        for x in (0, W1):
            for z in (f, 6, 11, 16, b):
                p.fill(x, y + 1, z, x, y + h - 1, z, con('light_gray'))
        for z in (f, b):
            for x in (5, 11, 17):
                p.fill(x, y + 1, z, x, y + h - 1, z, con('light_gray'))
        for x in (11,):
            for z in (6, 15):
                p.fill(x, y + 1, z, x, y + h - 1, z, con('light_gray'))
        core.walls(p, y, h), V(p, y=y).door(core.xw, core.c1, 'r', METAL, open_=r.random() < .5)
        p.fill(0, y + 1, core.c0 - 1, 0, y + h - 1, core.c1 + 1, con('yellow'))
        for z in (core.c0 + 2, core.c0 + 3):
            p.set(0, y + 2, z, GLASS)
        for u, w, c in cars:
            car(V(p, y=y), u, w, c, 5, True)

    def lines(p, y, z0, z1, xs):
        for x in xs:
            p.fill(x, y, z0, x, y, z1, 'white_concrete')

    def floor(look, cars, spawn=False):
        r, p = rng(f'parking {look}'), Piece(W, 4, D)
        p.fill(0, 0, f, W - 1, 0, b, le['#']), p.fill(1, 0, f + 1, W - 2, 0, b - 1, deck)
        core.arrive(p), core.up(p, 0, 4), ramp(p)
        lines(p, 0, 2, 6, (2, 5, 8, 12, 15)), lines(p, 0, 15, 19, (7, 10, 13, 16))
        v, k = V(p), V(p, 'south')
        # parapet, coloured fins, mesh on part of the front
        v.face([bar(W, '#')], 1, f, le)
        k.face([bar(W, '#')], 1, 1, le), p.fill(0, 1, f, 0, 1, b, con('light_gray')), p.fill(W - 1, 1, f, W - 1, 1, b, con('light_gray'))
        level(p, 0, 4, r, cars)
        for u in range(1, W - 1, 2):
            if (u + look * 4) % 12 < 7:
                v.fill(u, 0, 0, u, 3, 0, con('yellow') if (u // 2 + look) % 3 else GRAY)
        for u in range(6, W - 1, 3):
            k.fill(u, 0, 0, u, 3, 0, PILLAR)
        s = V(p, 'north', (1, 2, 16, 19))
        for u, w in ((7, 6), (12, 6), (7, 13)):
            s.put(u, 3, w, LAMP)
        if look:
            bed(s, 6, 13, 'l', 'gray'), bed(s, 6, 15, 'l', 'brown'), s.put(8, 1, 14, 'campfire[lit=false]'), boxes(s, 9, 16, r, 2), s.put(6, 1, 12, 'barrel[facing=up]')
            s.sign(10, 2, 14, 'i', 'We sleep here.', 'Bring fuel,', 'not friends')
        else:
            s.put(8, 1, 17, box(r)), s.put(9, 1, 17, 'chest[facing=north]'), s.put(14, 1, 10, 'iron_bars')
        if spawn:
            put(p, 9, 1, 10, 'spawner')
        return p

    def base():
        r, p = rng('parking ground'), Piece(W, 4, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'tfmg:asphalt'), p.fill(1, 0, f + 1, W - 2, 0, b - 1, deck)
        core.up(p, 0, 4), ramp(p, from_below=False)
        level(p, 0, 4, r, [(8, 15, 'red'), (13, 15, 'white')])
        lines(p, 0, 15, 19, (7, 10, 13, 16))
        v, k = V(p), V(p, 'south')
        v.face([bar(W, '%'), bar(W, '.', (0, 0, '#'), (1, 4, 'V'), (11, 11, '#'), (23, 23, '#')), bar(W, '.', (0, 0, '#'), (1, 4, 'V'), (11, 11, '#'), (23, 23, '#'))], 3, f, le)
        v.set(5, 1, f, None), v.set(5, 2, f, None), v.set(5, 3, f, con('yellow'))
        v.fill(3, 1, f, 3, 2, f, None), v.door(3, f, 'i', METAL, open_=True)
        k.face([bar(W, '='), bar(W, '#', (7, 10, 'I'), (13, 16, 'I'), (3, 3, '_')), bar(W, '#', (3, 3, '_'))], 3, 1, le), k.door(3, 1, 'i', METAL)
        p.fill(W - 1, 1, f, W - 1, 3, b, con('light_gray')), p.fill(0, 1, f, 0, 3, b, con('light_gray'))
        # barrier, pay booth, height bar
        v.fill(6, 3, 0, 22, 3, 0, con('yellow')), v.fill(7, 2, 0, 9, 2, 0, 'chain[axis=x]')
        p.fill(12, 1, 3, 14, 3, 5, PALE), p.fill(13, 1, 4, 13, 2, 4, None), p.set(12, 2, 4, GLASS), p.set(13, 2, 3, GLASS), v.door(13, 5, 'i', METAL, open_=True)
        p.set(9, 1, 3, 'red_concrete'), p.fill(10, 1, 3, 10, 1, 3, 'iron_bars'), p.set(16, 1, 3, 'red_concrete')
        car(V(p), 7, 4, 'blue', 5, True)
        v.sign(13, 2, 2, 'o', 'FULL', 'Lost tickets:', 'pay a day') if (13, 2, 2) not in p.cells else None
        s = V(p, 'north', (1, 2, 16, 19))
        s.put(15, 1, 8, rf('recycle_bin', 'l', open='true')), s.put(15, 1, 9, box(r)), s.put(6, 1, 12, 'barrel[facing=up]')
        put(p, 10, 1, 11, 'spawner')
        return p

    def roof():
        r, p = rng('parking roof'), Piece(W, 7, D)
        p.fill(0, 0, f, W - 1, 0, b, le['#']), p.fill(1, 0, f + 1, W - 2, 0, b - 1, deck)
        core.arrive(p), ramp(p, up=False), stair_house(p, core, con('yellow'), GRAY)
        p.ring(0, 1, f, W - 1, 1, b, le['#']), p.ring(0, 2, f, W - 1, 2, b, 'iron_bars'), lines(p, 0, 2, 6, (2, 5, 8, 12, 15)), lines(p, 0, 15, 19, (7, 10, 13, 16))
        p.set(r0 - 1, 1, 19, 'tfmg:concrete_wall')
        for u, w, c in ((3, 2, 'green'), (13, 2, 'white'), (8, 15, 'orange')):
            car(V(p), u, w, c, 5, True)
        for z in (4, 17):
            p.fill(11, 1, z, 11, 4, z, 'iron_bars'), p.set(11, 5, z, 'redstone_lamp')
        s = V(p, 'north', (1, 2, 16, 19))
        for u, w in ((13, 9), (14, 9), (13, 11), (14, 11)):
            s.put(u, 1, w, 'cauldron' if w == 9 else 'composter[level=5]')
        # SOS in white paint
        for z in range(9, 12):
            p.set(8, 0, z, 'white_concrete')
        terrace(p, 11, 15, r)
        return p
    save('medium_parking', base(), [floor(0, [(3, 2, 'white'), (13, 2, 'gray'), (11, 15, 'cyan')], True), floor(1, [(6, 2, 'orange'), (3, 2, 'red'), (14, 15, 'green')])], roof(), None, None,
         category='industrial', zones=['core', 'mid'], weight=5, max=2, min_floors=2, max_floors=4, rubble=['tfmg:concrete', con('light_gray'), 'minecraft:gravel'],
         variants=[{con('yellow'): con('yellow')}, {con('yellow'): con('orange')}, {con('yellow'): con('cyan')}], **INFO)


def substation():
    """22 x 20 substation: transformers behind blast walls, busbars on gantries, control house."""
    W, D = 22, 20
    brick = IA + 'muddy_bricks'
    r, p = rng('substation'), Piece(W, 12, D)
    v = V(p)
    p.fill(0, 0, 0, W - 1, 0, D - 1, 'cobblestone'), p.fill(9, 0, 0, 12, 0, D - 1, 'tfmg:asphalt')
    # wall and fence, sliding gate left open
    p.ring(0, 1, 0, W - 1, 1, D - 1, 'tfmg:cinder_block'), p.ring(0, 2, 0, W - 1, 3, D - 1, 'iron_bars')
    for x in (0, 7, 14, 21):
        for z in (0, D - 1):
            p.fill(x, 1, z, x, 3, z, con('light_gray'))
    for y in (1, 2, 3):
        for x in (9, 10, 11):
            p.set(x, y, 0, None)
    p.fill(8, 1, 0, 8, 3, 0, con('light_gray')), p.fill(12, 1, 0, 12, 3, 0, con('light_gray')), v.fill(5, 1, 1, 7, 2, 1, IA + 'iron_sheetmetal')
    # three transformers with radiators and insulators
    for i, z in enumerate((3, 9, 14)):
        x = 14
        p.fill(x, 1, z, x + 4, 3, z + 2, con('light_gray') if i != 1 else IA + 'rusted_iron_sheetmetal')
        for a in (0, 2, 4):
            p.set(x + a, 2, z, 'factory_blocks:grate'), p.set(x + a, 1, z, 'factory_blocks:grate'), p.fill(x + a, 4, z + 1, x + a, 5, z + 1, 'lightning_rod[facing=up]')
        p.fill(x - 1, 1, z, x - 1, 2, z + 2, PLATE), p.fill(x + 5, 1, z, x + 5, 2, z + 2, PLATE), p.set(x + 4, 3, z + 2, IA + 'metal_vent')
        if z < 14:
            p.fill(x - 1, 1, z + 4, x + 6, 5, z + 4, 'tfmg:concrete') if z == 3 else p.fill(x - 1, 1, 13, x + 6, 5, 13, 'tfmg:concrete')
    # gantries with busbars and hanging insulators
    for z in (2, 17):
        for x in (13, 20):
            p.fill(x, 1 if (x, 1, z) not in p.cells else 4, z, x, 8, z, 'tfmg:steel_truss[axis=y]')
        p.fill(12, 9, z, 21, 9, z, 'tfmg:steel_truss[axis=x]')
        for x in (14, 16, 18):
            p.set(x, 8, z, 'chain[axis=y]'), p.set(x, 7, z, 'chain[axis=y]')
    for x in (14, 16, 18):
        p.fill(x, 6, 2, x, 6, 17, 'chain[axis=z]')
    p.fill(16, 10, 2, 16, 11, 2, 'lightning_rod[facing=up]')
    # control house: switch room, desk room, washroom, store
    x0, z0, x1, z1 = 1, 4, 8, 17
    p.fill(x0, 0, z0, x1, 0, z1, 'polished_andesite'), p.ring(x0, 1, z0, x1, 4, z1, brick), p.fill(x0 - 1, 5, z0 - 1, x1 + 1, 5, z1 + 1, con('light_gray')), p.fill(x0 + 1, 6, z0 + 1, x1 - 1, 6, z1 - 1, GRAY)
    p.ring(x0, 1, z0, x1, 1, z1, GRAY), p.ring(x0, 4, z0, x1, 4, z1, con('yellow'))
    e, q = V(p, 'east', (x0, z0, x1, z1)), V(p, 'north', (x0, z0, x1, z1))
    e.set(3, 1, 0, None), e.door(3, 0, 'i', METAL, open_=True), e.set(10, 1, 0, None), e.door(10, 0, 'i', METAL)
    for u in (1, 5, 6, 8, 12):
        e.fill(u, 2, 0, u, 3, 0, GLASS)
    q.fill(2, 2, 0, 5, 3, 0, 'create:industrial_iron_window'), e.fill(2, 4, -1, 4, 4, -1, slab(GRAY))
    white = PALE
    p.fill(2, 1, 11, 7, 4, 11, white)
    q.door(3, 7, 'i', 'birch_door', open_=True)
    ctl = V(p, 'north', (2, 5, 7, 10))
    for u in range(0, 4):
        ctl.put(u, 1, 0, 'smooth_stone'), ctl.put(u, 2, 0, rf('computer', 'i', powered='false') if u % 2 else IA + 'metal_vent')
    swivel(ctl, 1, 1, 'o', 'black'), swivel(ctl, 3, 1, 'o', 'black'), cabinets(ctl.turned('west'), r, 2, 4, 0, 'i'), ctl.put(2, 1, 5, 'potted_fern'), ctl.put(3, 1, 5, 'chest[facing=north]')
    ctl.sign(4, 2, 5, 'o', 'Grid down 03:12', 'Restart failed', 'x3'), ceiling(ctl, 3, 3, 5)
    sw = V(p, 'south', (2, 12, 7, 16))
    for u in (0, 1, 2, 4, 5):
        sw.put(u, 1, 0, PLATE), sw.put(u, 2, 0, 'factory_blocks:grate'), sw.put(u, 3, 0, PLATE)
    bed(sw, 1, 2, 'l', 'orange'), sw.put(0, 1, 3, box(r)), sw.put(3, 1, 0, 'cauldron'), ceiling(sw, 3, 2, 5)
    cooler(p, 3, 7, y=7), panels(p, 3, 12, 4, 7), antenna(p, 6, 15, 7)
    # yard clutter: cable drums, pole stack, van
    for x, z in ((2, 1), (4, 1)):
        p.fill(x, 1, z, x, 2, z, 'spruce_log[axis=z]')
    p.fill(10, 1, 15, 10, 1, 18, 'stripped_spruce_log[axis=z]'), p.fill(9, 1, 18, 9, 1, 18, box(r).replace('@o', 'south'))
    car(v, 10, 5, 'orange', 6, True), put(p, 12, 1, 13, 'spawner')
    save('medium_substation', p, category='industrial', zones=['edge'], weight=8, max=2, rubble=['minecraft:cobblestone', brick, 'tfmg:concrete', PLATE], **INFO)


for n, make in (('medium_hospital', hospital), ('medium_school', school), ('medium_office', office), ('medium_parking', parking), ('medium_substation', substation)):
    if wanted(n):
        make()
