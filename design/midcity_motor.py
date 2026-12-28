"""medium_motor: stepped brick towers, row houses, a picture house and a car plant with a sawtooth roof."""
from midcity_lib import *
from midcity_rooms import *
from midcity_public import lockers, mess

INFO = dict(tiers=['medium'], styles=['medium_motor'])
STONE, GRAY, LIGHT, PALE, BLACK = IA + 'sandy_bricks', con('gray'), con('light_gray'), con('white'), con('black')
BRICK, METAL, PLATE, SHEET = IA + 'dark_bricks', IA + 'metal_door', IA + 'metal_plate_block', IA + 'iron_sheetmetal'
LAMP = RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]'


def tower():
    """22 x 22 office tower of nine to sixteen storeys: brick piers, dark spandrels, two setbacks and a mast."""
    W, D, f, b = 22, 22, 1, 20
    core = Core(8, wall=LIGHT)
    le = letters(STONE, PALE, GRAY, h=IA + 'horizontal_sandy_bricks', q='create:industrial_iron_window', d=BLACK, w='create:ornate_iron_window')
    piers = [(0, 0, '#'), (4, 4, '#'), (8, 8, '#'), (13, 13, '#'), (17, 17, '#'), (21, 21, '#')]

    def skin(p, h, top):
        """Piers one block in front of the windows, on all four sides as the tower stands free above its row."""
        v, k = V(p), V(p, 'south')
        g = bar(W, 'V', *piers, (2, 2, '%'), (6, 6, '%'), (15, 15, '%'), (19, 19, '%'))
        v.face([bar(W, '%', *piers), g, g, bar(W, '%', *piers)], 3, f, le)
        v.face([bar(W, '.', *piers)] * 4, 3, 0, le)
        for a, c in ((1, 3), (5, 7), (9, 12), (14, 16), (18, 20)):
            v.fill(a, 0, 0, c, 0, 0, le['h'] if top else le['u'])
        k.face([bar(W, '#'), bar(W, '#', (2, 3, 'V'), (6, 7, 'V'), (10, 11, 'V'), (14, 15, 'V'), (18, 19, 'V')), bar(W, '#', (2, 3, 'V'), (6, 7, 'V'), (10, 11, 'V'), (14, 15, 'V'), (18, 19, 'V')), bar(W, '#', (1, 20, 'h'))], 3, 1, le)
        k.face([bar(W, '.', (4, 4, '#'), (8, 8, '#'), (13, 13, '#'), (17, 17, '#'))] * 4, 3, 0, le)
        k.face([bar(W, '.', (5, 5, 'a'), (12, 12, 'a'))], 1, 0, le)
        for side in ('west', 'east'):
            e = V(p, side)
            for a in (3, 5, 15, 18) if side == 'west' else (3, 5, 9, 12, 15, 18):
                e.fill(a, 1, 0, a, 2, 0, le['V']), e.set(a, 0, 0, GRAY), e.set(a, 3, 0, GRAY)

    def floor(look, kind, spawn=False):
        r, p = rng(f'motor tower {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, STONE, ('polished_andesite', 'brown_wool', 'dark_oak_planks')[look], STONE)
        core.arrive(p), core.up(p, 0, 4)
        skin(p, 4, look == 2)
        offices(p, 0, f, b, core, r, kind, inner=(PALE, 'dark_oak_planks', PALE)[look], spawn=spawn)
        return thin(p, r, 2)

    def base():
        r, p = rng('motor lobby'), Piece(W, 6, D)
        shell(p, 0, 6, f, b, STONE, 'polished_diorite', BLACK)
        core.up(p, 0, 6), core.walls(p, 0, 6, 6, front=False)
        p.fill(0, 0, 0, W - 1, 0, 0, 'smooth_stone'), p.fill(0, 0, 21, W - 1, 0, 21, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        # black stone plinth, tall lobby windows, brass canopy
        v.face([bar(W, 'd'), bar(W, 'w', *[(a, c, 'd') for a, c, _ in piers]), bar(W, 'w', *[(a, c, 'd') for a, c, _ in piers]), bar(W, 'w', *[(a, c, 'd') for a, c, _ in piers], (10, 11, '_')),
                bar(W, 'd', (1, 3, 'w'), (5, 7, 'w'), (14, 16, 'w'), (18, 20, 'w'), (10, 11, '_'))], 5, f, le)
        v.door(10, f, 'i', 'dark_oak_door', open_=True), v.door(11, f, 'i', 'dark_oak_door', hinge='right')
        v.face([bar(W, 'h'), bar(W, '.', *[(a, c, 'd') for a, c, _ in piers]), bar(W, '.', *[(a, c, 'd') for a, c, _ in piers], (8, 13, 'd')), bar(W, '.', *[(a, c, 'd') for a, c, _ in piers]), bar(W, '.', *[(a, c, 'd') for a, c, _ in piers])], 5, 0, le)
        v.fill(9, 3, 0, 12, 3, 0, 'yellow_terracotta')
        v.sign(9, 2, 0, 'o', 'MOTOR TRUST', 'All pensions', 'suspended', wood='dark_oak')
        k.face([bar(W, '#'), bar(W, '#'), bar(W, '#', (14, 18, 'q')), bar(W, '#', (3, 3, '_'), (14, 18, 'q')), bar(W, '#', (3, 3, '_'))], 5, 1, le), k.door(3, 1, 'i', METAL)
        z = core.c1 + 1
        p.fill(core.xw, 1, z, W - 2, 5, z, 'dark_oak_planks'), p.fill(core.xw, 1, z + 1, core.xw, 5, b - 1, LIGHT), p.fill(14, 1, z + 1, 14, 5, b - 1, LIGHT)
        v.door(core.cw, z, 'i', METAL), v.door(9, z, 'i', 'dark_oak_door', open_=True), v.door(18, z, 'i', 'dark_oak_door')
        q = V(p, 'north', (1, 2, 20, z - 1))
        for w in range(1, q.N):     # inlaid walk
            for u in (9, 10):
                p.set(1 + u, 0, 1 + w, 'black_concrete' if w % 3 == 0 else 'yellow_terracotta')
        # bank counter with grilles along the right
        for w in range(2, 10):
            q.put(15, 1, w, 'dark_oak_planks'), q.put(15, 2, w, 'iron_bars') if w % 3 else q.put(15, 2, w, 'dark_oak_planks')
        for w in (3, 6, 9):
            swivel(q, 17, w, 'l', 'red')
        for w in (4, 7):
            q.put(16, 1, w, rf('dark_oak_drawer', 'r', left='false', right='false', open='true'))
        for w in range(1, 10):
            if w != 8:
                q.put(19, 1, w, rf('dark_oak_storage_cabinet', 'l', hinge='left', open=str(w % 4 == 0).lower())), q.put(19, 2, w, box(r, 'l') if w % 3 == 0 else books('l'))
        q.put(16, 1, 0, 'white_carpet'), q.put(17, 1, 1, 'white_carpet')
        for u, w in ((7, 3), (12, 3), (7, 8), (12, 8)):
            q.fill(u, 1, w, u, 4, w, BLACK)
        sofa(q, 1, 0, 'i', 3, 'red'), sofa(q, 1, 4, 'o', 3, 'red'), q.put(2, 1, 2, CNF + 'dark_oak_coffee_table'), bed(q, 13, 0, 'r', 'gray')
        q.sign(12, 2, 7, 'o', 'Board meeting', '15th floor', 'bring food'), q.put(0, 1, 2, 'potted_azalea_bush')
        for u, w in ((4, 6), (10, 5), (14, 8)):
            p.set(u + 1, 5, w + 2, LAMP)
        # vault room and mail room
        vault = V(p, 'south', (15, z + 1, W - 2, b - 1))
        for u in range(0, vault.U):
            vault.put(u, 1, 0, PLATE), vault.put(u, 2, 0, 'factory_blocks:metalbox' if u % 2 else PLATE)
        vault.put(0, 1, 1, 'chest[facing=@i]'), vault.sign(4, 2, 1, 'i', 'Somebody was', 'faster')
        mail = V(p, 'south', (6, z + 1, 13, b - 1))
        for u in range(mail.U):
            shelf(mail, u, 0, 'i', r)
        dining(mail, 4, 2, r, False, 'dark_oak'), put(p, 7, 1, 12, 'spawner')
        return p

    def roof():
        r, p = rng('motor tower roof'), Piece(W, 30, D)
        flat_roof(p, f, b, core, STONE, PALE)
        v = V(p)
        v.face([bar(W, '=')], 0, 0, le)
        for a, c, _ in piers:
            v.fill(a, 1, 0, a, 2, 0, STONE)
        # first setback: executive floor around the stairs' far side
        x0, x1, z0, z1 = 7, 19, 4, 18

        def tier(x0, z0, x1, z1, y0, y1, step):
            p.ring(x0, y0 + 1, z0, x1, y1, z1, STONE), p.fill(x0, y1, z0, x1, y1, z1, PALE)
            for side in SIDES:
                e = V(p, side, (x0, z0, x1, z1))
                for u in range(2, e.U - 2, step):
                    e.fill(u, y0 + 1, 0, u, y1 - 2, 0, GRAY), e.fill(u, y0 + 2, 0, u, y1 - 3, 0, le['V'])
        tier(x0, z0, x1, z1, 0, 6, 2), p.ring(x0, 7, z0, x1, 7, z1, slab(PALE))
        v.door(9, z0, 'i', METAL, open_=True)
        e = V(p, 'north', (x0 + 1, z0 + 1, x1 - 1, z1 - 1))
        p.fill(x0 + 1, 1, 11, x1 - 1, 5, 11, 'dark_oak_planks'), v.door(12, 11, 'i', 'dark_oak_door', open_=True)
        meet = e.sub(0, 0, e.U - 1, 5)
        carpet(meet, 1, 1, 9, 5, 'red'), meeting(meet, r, 'black')
        flat = e.sub(0, 7, e.U - 1, e.N - 1)
        bed(flat, 1, 3, 'l', 'red', 1), sofa(flat, 4, 5, 'o', 3, 'brown'), worktop(flat, 7, 0, 3, 'i', r, 'dark_oak'), cabinets(flat, r, 0, 2, 0, 'i', 'dark_oak'), flat.put(10, 1, 5, 'chest[facing=@l]')
        flat.sign(5, 2, 5, 'o', 'Last board', 'meeting:', 'nobody came'), ceiling(flat, 5, 3, 6), put(p, 12, 1, 9, 'spawner')
        # ladder shaft to the upper steps
        for y in range(1, 8):
            p.set(x1 - 1, y, z1 - 1, 'ladder[facing=west]')
        p.set(x1 - 1, 7, z1 - 1, None)
        tier(9, 6, 16, 16, 6, 13, 2), v.fill(12, 7, 6, 12, 8, 6, None), v.door(12, 6, 'i', METAL, open_=True, y=6)
        for u, w in ((10, 14), (12, 14), (14, 14)):
            p.fill(u, 7, w, u, 9, w + 1, PLATE)
        for y in range(7, 14):
            p.set(10, y, 7, 'ladder[facing=south]')
        tier(11, 8, 14, 13, 13, 19, 2), p.fill(12, 20, 10, 13, 21, 11, PALE), p.fill(12, 22, 10, 12, 28, 10, 'iron_bars'), p.set(12, 29, 10, 'lightning_rod[facing=up]')
        for x in (9, 16):
            for z in (6, 16):
                p.fill(x, 14, z, x, 15, z, STONE)
        cooler(p, 2, 4), panels(p, 8, 2, 9), tank(p, 2, 16)
        return p
    save('medium_motor_tower', base(), [floor(0, 'open'), floor(1, 'cells', True), floor(2, 'staff')], roof(), core, IA + 'horizontal_sandy_bricks', category='office', zones=['core'], weight=14, max=6,
         min_floors=8, max_floors=15, min_development=.35, rubble=[STONE, GRAY, 'minecraft:cobblestone', PALE],
         variants=[{STONE: STONE}, {STONE: BRICK, IA + 'horizontal_sandy_bricks': IA + 'horizontal_dark_bricks'}, {STONE: IA + 'ash_bricks', IA + 'horizontal_sandy_bricks': IA + 'horizontal_ash_bricks'},
                   {STONE: LIGHT, IA + 'horizontal_sandy_bricks': PALE}], **INFO)


def row_house():
    """11 x 22 brick row house: stoop, bay window, painted cornice, fenced yard with a shed."""
    W, D, f, b = 11, 22, 4, 17
    core = Core(7, 1, wall=PALE)
    le = letters(BRICK, PALE, 'spruce_planks', o=STONE, r=IA + 'roof_shingles', h=IA + 'horizontal_dark_bricks')

    def yard(k):
        k.face([bar(W, '#', (2, 3, '='), (6, 8, '=')), bar(W, '#', (2, 3, 'g'), (6, 8, 'g')), bar(W, '#', (2, 3, 'g'), (6, 8, 'g')), bar(W, 'h')], 3, D - 1 - b, le)
        k.face([bar(W, '.', (2, 3, 'u'), (6, 8, 'u'))], 0, D - 2 - b, le), k.face([bar(W, '.', (4, 4, 'a'))], 1, D - 2 - b, le)

    def floor(look, story, spawn=False):
        r, p = rng(f'row house {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, BRICK, ('oak_planks', 'spruce_planks')[look], IA + 'horizontal_dark_bricks')
        core.arrive(p), core.up(p, 0, 4)
        v = V(p)
        v.face([bar(W, '#', (1, 3, '='), (6, 9, '=')), bar(W, '#', (2, 2, 'V'), (6, 9, 'V')), bar(W, '#', (2, 2, 'V'), (6, 9, 'V')), bar(W, 'h')], 3, f, le)
        # bay window with timber panels
        for w in (2, 3):
            v.fill(5, 0, w, 10, 0, w, le['%']), v.fill(5, 3, w, 10, 3, w, PALE)
        for y in (1, 2):
            v.fill(6, y, f, 9, y, f, None), v.fill(5, y, 2, 10, y, 2, le['V']), v.set(5, y, 2, PALE), v.set(10, y, 2, PALE), v.set(5, y, 3, le['V']), v.set(10, y, 3, le['V'])
        v.put(6, 1, 3, 'potted_fern'), v.put(9, 1, 3, r.choice(('potted_azalea_bush', box(r))))
        v.set(2, 0, 3, le['u']), v.put(2, 1, 3, RF + 'azalea_hedge')
        yard(V(p, 'south'))
        apartment_narrow(p, 0, f, b, core, r, story, spawn=spawn)
        return p

    def base():
        r, p = rng('row house ground'), Piece(W, 4, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'grass_block'), p.fill(1, 0, 0, 3, 0, 3, 'smooth_stone')
        shell(p, 0, 4, f, b, BRICK, 'dark_oak_planks', STONE)
        core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        v.face([bar(W, '#', (1, 3, '=')), bar(W, '#', (2, 2, '_'), (6, 9, 'V')), bar(W, 'o', (2, 2, '_'), (6, 9, 'V'))], 3, f, le)
        v.door(2, f, 'i', 'dark_oak_door', open_=True)
        for w in (2, 3):
            v.fill(5, 3, w, 10, 3, w, PALE), v.fill(5, 0, w, 10, 0, w, STONE)
        for y in (1, 2):
            v.fill(6, y, f, 9, y, f, None), v.fill(5, y, 2, 10, y, 2, le['V']), v.set(5, y, 2, STONE), v.set(10, y, 2, STONE), v.set(5, y, 3, le['V']), v.set(10, y, 3, le['V'])
        # stoop roof on posts, front garden
        v.fill(1, 3, 2, 3, 3, 3, IA + 'roof_shingles_slab[type=bottom]')
        for u in (1, 3):
            v.fill(u, 1, 2, u, 2, 2, 'spruce_fence')
        for u in range(5, 11):
            v.put(u, 1, 0, RF + 'oak_hedge')
        v.put(0, 1, 0, 'iron_bars'), v.put(4, 1, 0, RF + 'oak_mail_box[facing=@i]'), v.put(4, 1, 2, rf('recycle_bin', 'o', open='true')), v.put(0, 1, 2, box(r)), v.sign(1, 2, 3, 'o', 'EVACUATED', '2 adults', '1 child')
        # rooms: hall, living room, kitchen to the yard, washroom behind the stairs
        core.walls(p, 0, 4, 4, front=False), p.fill(core.xw, 1, f + 1, core.xw, 3, b - 1, PALE)
        v.door(core.xw, 6, 'r', 'birch_door', open_=True)
        p.fill(5, 1, 11, W - 2, 3, 11, PALE), v.door(6, 11, 'i', 'birch_door', open_=True)
        v.put(9, 1, 3, 'potted_azalea_bush')
        living(V(p, 'north', (5, 5, 9, 10)), r, 'packing'), kitchen(V(p, 'south', (5, 12, 9, 16)), r)
        v.door(core.cw, core.c1 + 1, 'i', 'birch_door')
        wet = V(p, 'south', (1, 14, 3, 16))
        tiles(wet), toilet(wet, 0, 0, 'r'), basin(wet, 0, 1, 'r'), ceiling(wet, 1, 1)
        front = V(p, 'north', (1, 5, 3, 6))
        front.put(0, 1, 0, rf('oak_drawer', 'r', left='false', right='false', open='true')), ceiling(front, 1, 1)
        k.face([bar(W, '#'), bar(W, '#', (2, 2, 'g'), (5, 5, '_'), (7, 8, 'g')), bar(W, '#', (5, 5, '_'), (7, 8, 'g')), bar(W, 'o')], 3, D - 1 - b, le)
        k.door(5, D - 1 - b, 'i', 'spruce_door', open_=True)
        # yard: shed, washing line, grill
        p.fill(8, 1, 19, 10, 2, 21, 'spruce_planks'), p.fill(8, 3, 19, 10, 3, 21, IA + 'roof_shingles_slab[type=bottom]'), p.fill(9, 1, 20, 9, 2, 20, None), v.door(8, 20, 'r', 'spruce_door', open_=True)
        for x in range(0, 8):
            p.set(x, 1, 21, RF + 'oak_lattice_fence')
        for z in range(18, 21):
            p.set(0, 1, z, RF + 'oak_lattice_fence')
        put(p, 2, 1, 19, RF + 'red_grill[facing=south]'), put(p, 3, 1, 20, 'spruce_slab[type=bottom]'), put(p, 9, 1, 14, 'spawner')
        return p

    def roof():
        r, p = rng('row house roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, BRICK, PALE)
        v = V(p)
        for w in (2, 3):
            v.fill(0, 0, w, 10, 0, w, PALE if w == 3 else le['c'])
        v.fill(0, 1, 3, 10, 1, 3, PALE), v.fill(0, 2, 3, 10, 2, 3, le['n']), v.fill(0, 1, 2, 10, 1, 2, le['n'])
        for x, z in ((9, 13), (9, 6)):
            p.fill(x, 1, z, x, 4, z, BRICK), p.set(x, 5, z, 'flower_pot')
        solar(p, 6, 13), antenna(p, 6, 6), put(p, 8, 1, 10, 'chest[facing=west]'), bed(v, 7, 8, 'l', 'gray')
        return p
    save('medium_motor_row', base(), [floor(0, 'elder'), floor(1, 'family', True)], roof(), core, IA + 'horizontal_dark_bricks', category='residential', zones=['mid', 'edge'], weight=16, min_floors=1, max_floors=3,
         rubble=[BRICK, 'minecraft:cobblestone', PALE, 'minecraft:oak_planks'],
         variants=[{BRICK: BRICK}, {BRICK: IA + 'muddy_bricks', 'minecraft:spruce_planks': con('green')}, {BRICK: IA + 'ash_bricks', 'minecraft:spruce_planks': con('blue')},
                   {BRICK: STONE, 'minecraft:spruce_planks': con('red')}], **INFO)


def theatre():
    """22 x 22 picture house: marquee and tall sign, foyer with bar, raked hall with balcony, stage, projection room."""
    W, D, f, b = 22, 22, 2, 20
    le = letters(BRICK, PALE, con('red'), d=BLACK, w='create:ornate_iron_window', y='yellow_terracotta')
    r, p = rng('theatre'), Piece(W, 20, D)
    H = 13
    p.fill(0, 0, 0, W - 1, 0, D - 1, 'smooth_stone'), p.fill(0, 0, f, W - 1, 0, b, BRICK), p.fill(1, 0, f + 1, W - 2, 0, b - 1, 'red_wool')
    p.ring(0, 1, f, W - 1, H, b, BRICK), p.fill(0, H, f, W - 1, H, b, GRAY)
    v, k = V(p), V(p, 'south')
    # facade: glass doors, marquee, tall windows between pilasters, stepped gable
    doors = bar(W, 'd', (2, 4, 'V'), (8, 9, '_'), (12, 13, '_'), (17, 19, 'V'), (10, 11, 'V'), (7, 7, 'V'), (14, 14, 'V'))
    tall = bar(W, '#', (3, 4, 'w'), (7, 8, 'w'), (10, 11, 'w'), (13, 14, 'w'), (17, 18, 'w'))
    v.face([bar(W, '=')] + [bar(W, '#')] + [tall] * 5 + [bar(W, '=')] + [bar(W, 'd')] * 2 + [doors, doors], 12, f, le)
    for u, h in ((8, 'left'), (9, 'right'), (12, 'left'), (13, 'right')):
        v.door(u, f, 'i', 'dark_oak_door', open_=u in (8, 13), hinge=h)
    for u in (0, 2, 5, 6, 9, 12, 15, 16, 19, 21):
        v.fill(u, 5, 1, u, 11, 1, BRICK), v.set(u, 12, 1, le['n'])
    v.fill(1, 4, 0, 20, 4, 1, 'white_concrete'), v.fill(1, 3, 0, 20, 3, 1, con('red')), v.fill(1, 5, 0, 20, 5, 0, con('red')), v.fill(5, 4, 0, 16, 4, 0, 'white_concrete')
    for u in range(2, 20, 2):
        v.set(u, 3, 0, 'redstone_lamp')
    v.fill(10, 5, 0, 11, 13, 0, con('red'))
    for y in range(6, 13, 2):
        v.fill(10, y, 0, 11, y, 0, 'yellow_terracotta')
    p.fill(4, 14, f, 17, 14, f, BRICK), p.fill(7, 15, f, 14, 16, f, BRICK), p.fill(7, 17, f, 14, 17, f, slab(PALE)), p.fill(0, 14, f, 3, 14, f, slab(PALE)), p.fill(18, 14, f, 21, 14, f, slab(PALE)), p.fill(4, 15, f, 6, 15, f, slab(PALE)), p.fill(15, 15, f, 17, 15, f, slab(PALE))
    v.sign(10, 2, 1, 'o', 'Tonight:', 'sold out', 'Tomorrow:', 'cancelled', wood='dark_oak')
    k.face([bar(W, '#'), bar(W, '#', (2, 2, '_'), (19, 19, '_')), bar(W, '#', (2, 2, '_'), (19, 19, '_'))], 3, 1, le), k.door(2, 1, 'i', METAL, open_=True), k.door(19, 1, 'i', METAL)
    for y in (6, 7, 8):
        k.fill(4, y, 0, 6, y, 0, IA + 'metal_vent')
    # foyer z 3..6: bar, ticket booth, stairs to the balcony on the left
    p.fill(1, 1, 7, W - 2, 12, 7, 'red_terracotta'), p.fill(1, 5, 3, W - 2, 5, 6, 'dark_oak_planks')
    for x in (9, 13):
        v.door(x, 7, 'i', 'dark_oak_door', open_=x == 9)
    foyer = V(p, 'north', (1, 3, 20, 6))
    flight(p, 6, 3, 'west', 0, 5, 1, 'dark_oak_stairs')
    for u in (15, 16, 17):
        foyer.put(u, 1, 1, 'dark_oak_planks')
    foyer.put(16, 2, 1, f'{CNF}cash_register[facing=@i]'), foyer.put(14, 1, 3, 'potted_azalea_bush'), foyer.put(18, 1, 3, rf('light_freezer', 'l', open='true')), foyer.put(19, 1, 2, books('l')), foyer.put(19, 1, 3, books('l'))
    foyer.sign(10, 2, 3, 'o', 'No refunds'), foyer.put(6, 1, 3, 'potted_azalea_bush'), bed(foyer, 1, 3, 'l', 'gray'), foyer.put(4, 1, 3, box(r))
    for u in (8, 12):
        foyer.put(u, 4, 1, LAMP)
    # upper foyer and projection room, door to the balcony
    up = V(p, 'north', (1, 3, 20, 6), 5)
    p.fill(12, 6, 3, 12, 12, 6, 'dark_oak_planks'), up.door(11, 1, 'r', 'birch_door', open_=True)
    p.set(4, 6, 7, None), v.door(4, 7, 'i', 'dark_oak_door', open_=True, y=5)
    sofa(up, 7, 0, 'i', 3, 'red'), up.put(6, 1, 0, 'potted_fern'), up.put(9, 1, 3, box(r))
    up.put(14, 1, 3, PLATE), up.put(14, 2, 3, IA + 'metal_vent'), p.set(15, 7, 7, GLASS), up.put(16, 1, 0, 'chest[facing=@i]'), up.put(17, 1, 0, books('i')), up.put(17, 2, 0, books('i')), up.put(18, 1, 0, box(r)), bed(up, 18, 2, 'r', 'red')
    up.sign(16, 2, 3, 'o', 'Reel 4 missing')
    # hall: rows of seats, centre aisle, balcony over the back rows
    p.fill(1, 5, 8, W - 2, 5, 10, 'dark_oak_planks'), p.fill(1, 6, 10, W - 2, 6, 10, 'dark_oak_fence')
    for z in (9, 11, 13):
        for x in range(2, W - 2):
            if x not in (10, 11, 6, 15):
                if r.random() < .85:
                    put(p, x, 1, z, 'dark_oak_stairs[facing=north,half=bottom]' if r.random() < .15 else 'red_nether_brick_stairs[facing=north,half=bottom]')
    for x in range(6, W - 2):
        if x not in (10, 11):
            put(p, x, 6, 9, 'red_nether_brick_stairs[facing=north,half=bottom]')
    # stage with torn curtain, screen, rope ladder, camp of the last audience
    p.fill(1, 1, 16, W - 2, 1, 19, 'spruce_planks')
    for x in (9, 10, 11, 12):
        p.set(x, 1, 15, 'spruce_stairs[facing=south,half=bottom]')
    p.fill(1, 2, 16, 3, 11, 16, 'red_wool'), p.fill(18, 2, 16, 20, 11, 16, 'red_wool'), p.fill(4, 9, 16, 17, 11, 16, 'red_wool'), p.fill(5, 4, 19, 16, 9, 19, 'white_concrete')
    for x, y in ((5, 8), (6, 8), (15, 8), (16, 8), (16, 7), (9, 5), (10, 5), (10, 6)):
        p.set(x, y, 16 if y > 6 else 19, 'red_wool' if y > 6 else 'gray_wool')
    for x in (3, 18):
        p.set(x, 2, 16, None), p.set(x, 3, 16, None)
    for z in (17, 18):
        p.keep |= {(2, 2, z), (19, 2, z), (2, 3, z), (19, 3, z)}
    for x in (2, 19):
        p.fill(x, 1, 18, x, 1, 19, None), p.set(x, 1, 17, 'spruce_stairs[facing=north,half=bottom]'), p.keep.add((x, 1, 18))
    s = V(p, 'north', (4, 17, 17, 18), 1)
    bed(s, 2, 1, 'l', 'gray'), bed(s, 6, 1, 'l', 'brown'), bed(s, 11, 1, 'r', 'red'), s.put(4, 1, 1, 'campfire[lit=false]'), s.put(8, 1, 0, box(r)), s.put(9, 1, 1, 'barrel[facing=up]'), s.put(4, 1, 0, 'spruce_slab[type=bottom]')
    put(p, 10, 1, 12, 'spawner')
    for x in (6, 15):
        for z in (11, 14):
            p.fill(x, 11, z, x, 12, z, 'chain[axis=y]'), p.set(x, 10, z, 'redstone_lamp')
    # side walls with panels, roof with plant and access ladder
    for x in (0, W - 1):
        for z in (8, 12, 16):
            p.fill(x, 2, z, x, 11, z, IA + 'horizontal_dark_bricks')
        p.fill(x, 12, f, x, 12, b, PALE)
    p.ring(0, 14, 3, W - 1, 14, b, slab(PALE)), p.fill(1, 14, 3, W - 2, 14, b - 1, None)
    cooler(p, 4, 8, y=14), cooler(p, 9, 8, y=14), panels(p, 13, 8, 6, 14), panels(p, 13, 10, 6, 14), p.fill(3, 14, 15, 8, 15, 18, SHEET), p.fill(4, 16, 16, 7, 16, 17, 'factory_blocks:grate')
    for y in range(1, 15):
        p.set(20, y, 21, 'ladder[facing=south]')
    p.set(20, 14, 20, None)
    save('medium_motor_theatre', p, category='civic', zones=['core', 'mid'], weight=4, max=1, rubble=[BRICK, 'minecraft:red_wool', PALE, 'minecraft:cobblestone'], **INFO)


def factory():
    """46 x 34 car plant: sawtooth roof, body line with half-built cars, press shop, lockers, offices, chimney."""
    W, D = 46, 34
    x0, z0, x1, z1 = 1, 3, 44, 31
    r, p = rng('factory'), Piece(W, 26, D)
    le = letters(BRICK, GRAY, con('yellow'), q='create:industrial_iron_window', m=SHEET, o=STONE)
    v0 = V(p)
    p.fill(0, 0, 0, W - 1, 0, D - 1, 'tfmg:asphalt'), p.fill(x0, 0, z0, x1, 0, z1, 'tfmg:factory_floor'), p.ring(x0, 0, z0, x1, 0, z1, GRAY)
    p.ring(x0, 1, z0, x1, 8, z1, BRICK), p.ring(x0, 1, z0, x1, 1, z1, STONE), p.ring(x0, 8, z0, x1, 8, z1, GRAY)
    v, k = V(p, 'north', (x0, z0, x1, z1)), V(p, 'south', (x0, z0, x1, z1))
    # window bands between piers on all sides
    for side in SIDES:
        e = V(p, side, (x0, z0, x1, z1))
        for a in range(2, e.U - 5, 6):
            if side == 'north' and a < 14:
                continue
            for y in range(3, 7):
                e.fill(a, y, 0, a + 3, y, 0, le['q'])
            e.fill(a, 2, 0, a + 3, 2, 0, STONE)
        for a in range(0, e.U, 6):
            e.fill(a, 1, -1, a, 7, -1, BRICK), e.set(a, 8, -1, slab(GRAY))
    # loading doors, one open
    for a, open_ in ((20, False), (32, True)):
        v.fill(a, 1, 0, a + 5, 5, 0, None if open_ else SHEET), v.fill(a - 1, 6, 0, a + 6, 6, 0, con('yellow')), v.fill(a - 1, 1, 0, a - 1, 5, 0, con('yellow')), v.fill(a + 6, 1, 0, a + 6, 5, 0, con('yellow'))
        for y in range(1, 8):
            v.set(24 if a == 20 else 36, y, -1, None)
        if open_:
            v.fill(a, 5, 0, a + 5, 5, 0, SHEET)
    k.set(8, 1, 0, None), k.door(8, 0, 'i', METAL, open_=True), k.set(38, 1, 0, None), k.door(38, 0, 'i', METAL)
    # office front: two storeys, entrance, clock of the plant
    ox = 14
    p.fill(ox, 1, z0 + 1, ox, 7, 12, PALE), p.fill(x0 + 1, 1, 12, ox, 7, 12, PALE), p.fill(x0 + 1, 4, z0 + 1, ox - 1, 4, 11, 'birch_planks')
    for row, y in ((bar(14, '%'), 7), (bar(14, '#', (2, 5, 'V'), (8, 11, 'V')), 6), (bar(14, '#', (2, 5, 'V'), (8, 11, 'V')), 5), (bar(14, '='), 4), (bar(14, '#', (2, 4, 'V'), (9, 11, 'V')), 3),
                   (bar(14, '#', (2, 4, 'V'), (9, 11, 'V'), (6, 7, '_')), 2), (bar(14, 'o', (6, 7, '_')), 1)):
        for u, c in enumerate(row):
            v.set(u, y, 0, None if c == '_' else le[c])
    for y in range(1, 8):
        v.set(6, y, -1, None)
    v.set(6, 8, -1, None), v.fill(5, 3, -2, 8, 3, -1, con('yellow')), v.door(6, 0, 'i', METAL, open_=True), v.door(7, 0, 'i', METAL, hinge='right')
    p.set(6, 1, 1, RF + 'spruce_hedge'), p.set(5, 1, 1, RF + 'spruce_hedge'), p.set(10, 1, 1, RF + 'spruce_hedge'), v.sign(4, 2, -1, 'o', 'PLANT 3', 'Shift B: go home', 'Shift A: pray')
    # office rooms below: time clock hall, lockers, mess; above: drawing office, manager, first aid
    p.fill(6, 1, 4, 6, 3, 11, PALE), p.fill(10, 1, 4, 10, 3, 11, PALE)
    v0.door(6, 8, 'l', 'birch_door', open_=True), v0.door(10, 6, 'r', 'birch_door'), v0.door(8, 12, 'i', METAL, open_=True)
    hall_ = V(p, 'north', (7, 4, 9, 11))
    hall_.put(0, 1, 2, rf('birch_storage_cabinet', 'r', hinge='left', open='true')), hall_.sign(0, 2, 1, 'r', 'Time clock', '214 in', '0 out'), ceiling(hall_, 1, 3)
    lockers(V(p, 'north', (2, 4, 5, 11)), r)
    flight(p, 11, 7, 'south', 0, 4, 1, 'spruce_stairs')
    for z in range(6, 12):
        put(p, 12, 1, z, box(r).replace('@o', 'west')) if z != 6 else None
    p.fill(7, 5, 4, 7, 7, 11, PALE), v0.door(7, 8, 'l', 'birch_door', open_=True, y=4)
    for z in range(7, 11):
        p.set(12, 5, z, 'iron_bars'), p.set(10, 5, z, 'iron_bars')
    draw = V(p, 'north', (8, 4, 13, 11), 4)
    desk(draw, 0, 1, 'o', r, 'spruce', 'blue'), desk(draw, 3, 1, 'o', r, 'spruce', 'blue'), draw.put(0, 1, 5, books('r')), draw.put(0, 1, 6, books('r')), draw.put(0, 2, 5, 'potted_fern'), draw.sign(5, 2, 4, 'l', 'Model 9', 'never built')
    boss(V(p, 'north', (2, 4, 6, 11), 4), r)
    # hall doors from the upper office to a catwalk
    v0.door(ox, 10, 'r', METAL, open_=True, y=4)
    p.fill(ox + 1, 4, 9, ox + 2, 4, 28, 'factory_blocks:grate'), p.fill(ox + 3, 5, 9, ox + 3, 5, 28, 'iron_bars'), p.fill(ox + 1, 5, 8, ox + 2, 5, 8, 'iron_bars')
    flight(p, 9, 27, 'east', 0, 4, 2, 'spruce_stairs')
    p.fill(13, 4, 27, 14, 4, 28, 'factory_blocks:grate')
    for z in range(12, 29, 8):
        p.fill(ox + 3, 1, z, ox + 3, 3, z, IA + 'metal_pillar[axis=y]')
    # columns, body line with half-built cars, robots of the welding cell as steel arms
    for x in (23, 32, 41):
        for z in (10, 17, 24):
            p.fill(x, 1, z, x, 8, z, 'tfmg:steel_truss[axis=y]')
    for x in range(18, 43):
        for z in (13, 14):
            p.set(x, 0, z, 'yellow_concrete' if z == 14 and x % 4 == 0 else 'factory_blocks:hazard'), p.set(x, 0, z + 7, 'factory_blocks:hazard')
    v1 = V(p)
    for i, x in enumerate((18, 25, 34)):
        for a in range(5):
            for z in (13, 14):
                if i == 0:
                    p.set(x + a, 1, z, 'black_concrete' if a in (1, 3) else PLATE)
                elif i == 1:
                    p.set(x + a, 1, z, 'black_concrete' if a in (1, 3) else con('red')), p.set(x + a, 2, z, 'iron_bars') if a in (2, 4) else None
        if i == 2:
            car(v1, x, 13, 'red', 6)
    car(v1, 26, 20, 'cyan', 6), car(v1, 34, 20, 'white', 5)
    for x in (21, 30):
        for z, s in ((11, 1), (16, -1)):
            p.fill(x, 1, z, x, 3, z, con('orange')), p.set(x, 4, z, 'factory_blocks:metalbox'), p.set(x, 4, z + s, 'iron_bars'), p.set(x, 3, z + s, 'lightning_rod[facing=down]')
    # stores, press, tool cages along the back and right
    back = V(p, 'south', (18, 25, 43, 30))
    for u in range(0, 26):
        if u % 5 != 4:
            shelf(back, u, 0, 'i', r)
            if u % 5 in (0, 1, 2) and u > 8:
                shelf(back, u, 3, 'o', r)
    for x in (37, 41):
        p.fill(x, 1, 6, x + 1, 4, 8, PLATE), p.set(x, 2, 6, None), p.set(x + 1, 2, 6, None), p.fill(x, 5, 7, x + 1, 6, 7, 'tfmg:steel_frame')
    for x, z in ((17, 5), (18, 5), (17, 6), (28, 6), (29, 6), (43, 12), (43, 13), (43, 21)):
        put(p, x, 1, z, 'black_wool' if x < 28 else 'factory_blocks:metalbox'), put(p, x, 2, z, 'black_wool') if x == 17 else None
    camp = V(p, 'north', (19, 4, 27, 9))
    bed(camp, 4, 1, 'l', 'gray'), bed(camp, 4, 3, 'l', 'orange'), camp.put(6, 1, 2, 'campfire[lit=false]'), boxes(camp, 7, 0, r, 2), camp.put(2, 1, 4, 'barrel[facing=up]')
    p.set(24, 1, 26, 'chest[facing=north]') if (24, 1, 26) not in p.cells else None
    put(p, 24, 1, 17, 'spawner')
    # paint shop left at the back, tiled, with a washroom
    p.fill(2, 1, 20, 8, 7, 20, PALE), p.fill(8, 1, 13, 8, 7, 20, PALE), v0.door(8, 16, 'l', METAL, open_=True)
    for z in (14, 18):
        p.set(8, 2, z, GLASS)
    shop_ = V(p, 'north', (2, 13, 7, 19))
    tiles(shop_, IA + 'ceramic_tiles'), car(shop_, 2, 1, 'orange', 5, True)
    for u, c in ((0, 'red'), (0, 'yellow'), (0, 'blue')):
        shop_.put(u, 1, {'red': 4, 'yellow': 5, 'blue': 6}[c], f'{c}_concrete')
    mess(V(p, 'south', (2, 21, 7, 30)), r), p.fill(8, 1, 21, 8, 7, 26, PALE), p.fill(8, 1, 27, 8, 7, 30, PALE), v0.door(8, 23, 'l', METAL, open_=True)
    # sawtooth roof: every tooth 6 deep, glass to the north, sheet metal slope to the south
    for z in range(z0, z1 + 1):
        p.set(x0, 8, z, GRAY), p.set(x1, 8, z, GRAY)
    n = 0
    for t in range(z0, z1 - 3, 7):
        n += 1
        for x in range(x0, x1 + 1):
            side = x in (x0, x1)
            for y in range(9, 13):
                p.set(x, y, t, BRICK if side else GRAY if y == 12 or (x - x0) % 6 == 0 else 'create:industrial_iron_window')
            for i in range(0, 7):
                z = t + 1 + i
                if z <= z1:
                    y = 12 - (i * 4) // 7
                    half = (i * 8 // 7) % 2
                    p.set(x, y, z, GRAY if side else SHEET), p.set(x, y + 1, z, slab(GRAY)) if not half else None
                    if side:
                        p.fill(x, 9, z, x, y - 1, z, BRICK)
    for x in (12, 23, 32):
        for t in range(z0 + 3, z1 - 3, 7):
            p.fill(x, 9, t, x, 9, t + 2, 'tfmg:steel_truss[axis=z]')
    p.fill(x0 + 1, 8, z0 + 1, ox, 8, 12, GRAY)
    # chimney, fire ladder, trucks in the yard
    for y in range(9, 25):
        p.ring(3, y, 27, 5, y, 29, BRICK if y % 6 else 'white_concrete')
    p.fill(3, 9, 27, 5, 9, 29, BRICK), p.ring(3, 25, 27, 5, 25, 29, slab(GRAY))
    for x in (12, 13):
        p.set(x, 1, 1, 'iron_bars')
    car(V(p), 21, 0, 'blue', 6), put(p, 40, 1, 1, box(r).replace('@o', 'south')), put(p, 41, 1, 1, box(r).replace('@o', 'south')), put(p, 28, 1, 32, 'factory_blocks:metalbox')
    p = thin(p, r, 4)
    save('medium_motor_factory', p, category='industrial', zones=['edge', 'mid'], weight=12, max=2, rubble=[BRICK, SHEET, GRAY, 'minecraft:cobblestone'],
         variants=[{BRICK: BRICK}, {BRICK: IA + 'ash_bricks'}, {BRICK: IA + 'muddy_bricks', con('yellow'): con('blue')}], **INFO)


for n, make in (('medium_motor_tower', tower), ('medium_motor_row', row_house), ('medium_motor_theatre', theatre), ('medium_motor_factory', factory)):
    if wanted(n):
        make()
