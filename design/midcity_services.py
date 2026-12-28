"""Public services every small city needs. Most of them also stand in medium cities."""
from midcity_lib import *
from midcity_rooms import *
from midcity_public import *

SMALL = ['small_aegean', 'small_nordic', 'small_rosewood']
MEDIUM = ['medium_eixample', 'medium_harbour', 'medium_motor']
ONLY = dict(tiers=['small'], styles=SMALL)
BOTH = dict(tiers=['small', 'medium'], styles=SMALL + MEDIUM)
WHITE, GRAY, LIGHT = 'minecraft:white_concrete', con('gray'), con('light_gray')
METAL = IA + 'metal_door'
VV = 'create:vertical_framed_glass'


def paving(p, f, b, block='smooth_stone'):
    p.fill(0, 0, 0, p.w - 1, 0, f - 1, block)
    if b + 1 < p.d:
        p.fill(0, 0, b + 1, p.w - 1, 0, p.d - 1, block)


def pharmacy():
    """12 x 20: green crosses, glazed corner shop, dispensary with cooled stock, flats above."""
    W, D, f, b = 12, 20, 2, 18
    core = Core(7, 1)
    green = con('green')
    le = letters(con('white'), con('white'), 'birch_planks', E=green, e=green + '_slab[type=top]', d=GRAY)

    def base():
        r, p = rng('pharmacy ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, con('white'), IA + 'ceramic_floortiles', GRAY)
        core.up(p, 0, 4), paving(p, f, b)
        v, k = V(p), V(p, 'south')
        v.face(['EEEEEEEEEEEE', 'E%V_EV__VVVE', 'E%%_EV__VVVE', 'dddddddddddd'], 3, f, le)
        v.door(3, f, 'i', 'birch_door', open_=True), v.door(6, f, 'i', IA + 'metal_door', open_=True), v.door(7, f, 'i', IA + 'metal_door', hinge='right')
        v.face(['eeeeeeeeeeee'], 3, 1, le), v.face(['....eeeeeeee'], 3, 0, le)
        v.sign(4, 2, 1, 'o', 'PHARMACY', 'one customer', 'at a time'), v.put(9, 1, 1, 'potted_azalea_bush'), v.put(5, 1, 1, box(r))
        core.walls(p, 0, 4, 4, front=False)
        p.fill(core.xw, 1, f + 1, core.xw, 3, b - 1, core.wall), v.door(core.cw, core.c1 + 1, 'i', METAL)
        front = V(p, 'north', (1, 3, 3, 6))
        front.put(0, 1, 0, rf('birch_storage_cabinet', 'i', hinge='left', open='true')), front.put(0, 2, 0, rf('birch_storage_cabinet', 'i', hinge='left', open='false')), ceiling(front, 1, 2)
        yard = V(p, 'south', (1, 14, 3, 17))
        yard.put(0, 1, 0, rf('recycle_bin', 'i', open='true')), yard.put(1, 1, 0, box(r))
        # sales room 6 x 7, counter, dispensary behind, small consulting room
        s = V(p, 'north', (5, 3, 10, 17))
        for w in (1, 2, 3, 4):
            s.put(5, 1, w, books('l')), s.put(5, 2, w, books('l') if r.random() < .6 else None or rf('birch_storage_cabinet', 'l', hinge='left', open='true'))
        for w in (2, 3):
            s.put(2, 1, w, rf('birch_drawer', 'r', left='false', right='false', open=str(w == 3).lower())), s.put(2, 2, w, books('r')) if w == 2 else None
        s.put(3, 1, 3, 'white_carpet'), s.put(0, 1, 2, rf('birch_chair', 'r', tucked='false')), ceiling(s, 3, 2)
        for u in range(1, 6):
            s.put(u, 1, 6, 'smooth_quartz'), s.put(u, 2, 6, 'light_blue_stained_glass_pane') if u in (2, 4, 5) else None
        s.put(3, 2, 6, f'{CNF}cash_register[facing=@i]')
        for u in range(1, 6):
            s.put(u, 1, 8, books('o') if u % 2 else rf('light_freezer', 'o', open=str(u == 2).lower())), s.put(u, 2, 8, books('o'))
        s.fill(0, 1, 9, 5, 3, 9, con('white')), s.door(0, 9, 'i', 'birch_door', open_=True), s.sign(5, 2, 5, 'o', 'No antibiotics', 'No bite kits', 'No arguments')
        s.fill(3, 1, 10, 3, 3, 14, con('white')), s.door(3, 10, 'r', 'birch_door')
        lab = s.sub(0, 10, 2, 14)
        lab.put(0, 1, 2, 'chest[facing=@r]'), lab.put(0, 1, 3, rf('light_freezer', 'r', open='true')), lab.put(0, 1, 4, box(r)), lab.put(1, 1, 4, box(r)), lab.put(0, 2, 4, box(r)), ceiling(lab, 1, 2)
        cons = s.sub(4, 10, 5, 14)
        bed(cons, 1, 3, 'i', 'white'), basin(cons, 0, 4, 'o'), ceiling(cons, 1, 1)
        k.face(['############', '#=_=#=gg=gg#', '#=_=#=gg=gg#', 'dddddddddddd'], 3, 1, le)
        k.door(2, 1, 'i', METAL)
        put(p, 9, 1, 10, 'spawner')
        return p

    def floor(look, story):
        r, p = rng(f'pharmacy {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, con('white'), ('birch_planks', 'oak_planks')[look], GRAY)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        v.face([('#%%%%=%%%%%#', '#%%%%%%%=%%#')[look], '#%VV%=VVVV%#', '#%VV%=VVVV%#', 'dddddddddddd'], 3, f, le)
        v.face([('E..eeeeeeee.', 'E......eeee.')[look], 'E...........', ('E..LLL......', 'E.......LLL.')[look], 'E===========' if look else 'E...======..'], 3, 1, le)
        if look:
            v.face(['............', '............', '...bbbbbbbb.', '...========.'], 3, 0, le), v.door(6, f, 'i', 'birch_door', open_=True)
        k.face(['############', '#=gg=#=gg=##', '#=gg=#=gg=##', 'dddddddddddd'], 3, 1, le)
        k.face(['.....a....a.', '..bb...bb...', '..uu...uu...'], 2, 0, le)
        apartment_narrow(p, 0, f, b, core, r, story, spawn=look == 1)
        return p

    def roof():
        r, p = rng('pharmacy roof'), Piece(W, 8, D)
        flat_roof(p, f, b, core, con('white'), GRAY)
        v = V(p)
        for w in (0, 1):
            v.fill(8, 0, w, 10, 0, w, GRAY)
        v.fill(9, 1, 1, 9, 2, 1, GRAY), cross(v, 9, 4, 1, green)
        for q in ((9, 6), (8, 4), (10, 4)):
            v.set(q[0], q[1] if q[0] == 9 else 4, 1, green)
        panels(p, 6, 5, 4), panels(p, 6, 7, 4), cooler(p, 6, 14), antenna(p, 10, 16)
        return p
    save('small_pharmacy', base(), [floor(0, 'family'), floor(1, 'packing')], roof(), core, GRAY, category='medical', role='pharmacy', zones=['core', 'mid'], weight=6, max=2,
         min_floors=1, max_floors=3, rubble=['minecraft:cobblestone', con('white'), 'minecraft:birch_planks', 'minecraft:gravel'], **BOTH)


def clinic():
    """24 x 22 general hospital of a small town: emergency entrance, wards, operating room, imaging."""
    W, D, f, b = 24, 22, 2, 20
    core = Core(8, wall=con('white'))
    teal = con('cyan')
    le = letters(WHITE, con('white'), teal, r='red_concrete', x=IA + 'metal_plate_block')

    def floor(look, front, back, spawn=False):
        r, p = rng(f'clinic {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'polished_diorite', LIGHT)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        glass = bar(W, '#', (1, 4, 'V'), (6, 13, 'V'), (15, 22, 'V'), (8, 8, '%'), (11, 11, '%') if look else (12, 12, '%'), (17, 17, '%'), (20, 20, '%'))
        v.face([bar(W, '#', (6, 13, '%')) if look else bar(W, '#', (15, 22, '%')), glass, glass, bar(W, '=')], 3, f, le)
        fins = bar(W, '.', (0, 0, '='), (5, 5, '%'), (14, 14, '%'), (23, 23, '='))
        v.face([bar(W, 'u', (5, 5, '='), (14, 14, '='), (0, 0, '='), (23, 23, '=')), fins, fins, bar(W, 'n', (5, 5, '='), (14, 14, '='), (0, 0, '='), (23, 23, '='))], 3, 1, le)
        v.face([bar(W, '.', (5, 5, '|'), (14, 14, '|'))] * 4, 3, 0, le)
        w = bar(W, '#', (2, 3, 'g'), (7, 12, 'g'), (16, 21, 'g'), (9, 10, '='), (18, 19, '='))
        k.face([bar(W, '#', (6, 22, '=')), w, w, bar(W, '=')], 3, 1, le)
        k.face([bar(W, '.', (7, 8, 'u'), (11, 12, 'u'), (16, 17, 'u'), (20, 21, 'u')), bar(W, '.', (9, 9, 'a'), (18, 18, 'a'))], 3, 0, le)
        corridor(p, 0, f, b, core, r, front, back, 8, inner=con('white'), annex=(store, washroom), spawn=spawn, runner=None, glazed=True)
        c = V(p, 'north', (6, 10, 22, 11))
        bed(c, 10, 0, 'l', 'white'), c.put(6, 1, 1, 'light_gray_wool'), c.put(5, 1, 1, box(r))
        c.sign(14, 2, 0, 'i', *(('Ward B', 'STAFF ONLY') if look else ('Ward A', 'visits 14-16')))
        return p

    def base():
        r, p = rng('clinic ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'polished_diorite', LIGHT)
        core.up(p, 0, 4), paving(p, f, b)
        v, k = V(p), V(p, 'south')
        g = bar(W, '#', (1, 4, 'V'), (6, 13, 'V'), (7, 8, '_'), (15, 22, '%'), (17, 20, 'V'))
        v.face([bar(W, '%', (14, 14, '=')), g, g, bar(W, '=')], 3, f, le)
        v.door(7, f, 'i', METAL, open_=True), v.door(8, f, 'i', METAL, hinge='right', open_=True)
        for w in (0, 1):
            v.face([bar(W, 'u', (5, 11, 'x'))], 3, w, le)
        v.face([bar(W, '.', (5, 5, '|'), (11, 11, '|'), (0, 0, '|'), (23, 23, '|'))] * 2, 2, 0, le)
        v.put(3, 1, 0, 'white_wool'), v.put(12, 1, 1, 'potted_azalea_bush'), v.sign(9, 2, 1, 'o', 'EMERGENCY', 'Full. Go to the', 'school gym')
        for u in (15, 16, 17, 18, 19):
            v.put(u, 1, 0, 'polished_andesite_slab[type=bottom]') if u in (15, 19) else v.put(u, 1, 0, 'iron_bars')
        k.face([bar(W, '#'), bar(W, '#', (3, 3, '_'), (7, 12, 'g'), (16, 21, 'g')), bar(W, '#', (3, 3, '_'), (7, 12, '='), (16, 21, '=')), bar(W, '=')], 3, 1, le)
        k.door(3, 1, 'i', METAL)
        corridor(p, 0, f, b, core, r, [waiting, doctor], [xray, nurses], 8, inner=con('white'), annex=(food_counter, store), runner=None)
        put(p, 21, 1, 11, 'spawner')
        c = V(p, 'north', (6, 10, 22, 11))
        bed(c, 9, 0, 'l', 'white'), c.put(12, 1, 1, 'red_carpet'), c.put(13, 1, 0, 'red_carpet')
        return p

    def roof():
        r, p = rng('clinic roof'), Piece(W, 8, D)
        flat_roof(p, f, b, core, WHITE, LIGHT)
        v = V(p)
        v.face([bar(W, '=')], 0, 1, le), v.face([bar(W, '=')], 1, 1, le)
        v.fill(15, 1, 1, 21, 7, 1, WHITE), cross(v, 18, 4, 0, 'lime_concrete')
        for u, y in ((18, 6), (18, 2), (16, 4), (20, 4)):
            v.set(u, y, 0, 'lime_concrete')
        for x in (8, 12, 16):
            cooler(p, x, 12), panels(p, x, 7, 3), panels(p, x, 9, 3)
        tank(p, 20, 16), antenna(p, 21, 5), p.fill(8, 1, 15, 13, 2, 18, IA + 'metal_plate_block'), p.fill(9, 3, 16, 12, 3, 17, 'factory_blocks:grate')
        # tent of the last crew
        for x in (15, 16, 17):
            p.set(x, 1, 18, 'white_wool'), p.set(x, 2, 17, 'white_wool')
        bed(V(p), 16, 15, 'o', 'light_gray')
        return p
    save('small_clinic', base(), [floor(0, [ward(), operating], [ward('camp'), nurses], True), floor(1, [ward('child'), ward()], [doctor, ward()])], roof(), core, teal, category='medical',
         role='hospital', zones=['core', 'mid'], weight=5, max=1, min_floors=1, max_floors=3, rubble=[WHITE, LIGHT, 'minecraft:cobblestone', IA + 'metal_plate_block'], **ONLY)


def police():
    """22 x 20 police station: barred cells, interview room, evidence, bullpen, radio mast."""
    W, D, f, b = 22, 20, 2, 18
    core = Core(7, wall=LIGHT)
    blue, brick = con('blue'), IA + 'ash_bricks'
    le = letters(brick, LIGHT, blue, m=IA + 'iron_sheetmetal', w='white_concrete')

    def floor(look, front, back, spawn=False):
        r, p = rng(f'police {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, brick, 'polished_andesite', LIGHT)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        g = bar(W, '=', (1, 4, 'V'), (6, 12, 'V'), (14, 20, 'V'), (9, 9, '='), (17, 17, '='))
        v.face([bar(W, '='), g, g, bar(W, '%')], 3, f, le)
        # brick frame in front of the ribbon windows, sun blades
        v.face([bar(W, '#'), bar(W, '.', (0, 0, '#'), (5, 5, '#'), (13, 13, '#'), (21, 21, '#')), bar(W, '.', (0, 0, '#'), (5, 5, '#'), (13, 13, '#'), (21, 21, '#')), bar(W, '#')], 3, 1, le)
        v.face([bar(W, '.', (6, 12, 'u'), (14, 20, 'u'))], 3, 0, le)
        w = bar(W, '#', (2, 3, 'g'), (7, 11, 'g'), (15, 19, 'g'))
        k.face([bar(W, '#'), w, bar(W, '#', (2, 3, 'g'), (7, 11, '='), (15, 19, '=')), bar(W, '=')], 3, 1, le)
        k.face([bar(W, '.', (7, 11, 'b'), (15, 19, 'b')), bar(W, '.', (9, 9, 'a'), (17, 17, 'a'))], 2, 0, le)
        corridor(p, 0, f, b, core, r, front, back, 7, inner=con('light_gray'), annex=(store, washroom), spawn=spawn, runner='blue')
        return p

    def base():
        r, p = rng('police ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, brick, 'polished_andesite', LIGHT)
        core.up(p, 0, 4), paving(p, f, b)
        v, k = V(p), V(p, 'south')
        g = bar(W, '#', (1, 4, 'g'), (6, 12, 'V'), (7, 8, '_'), (15, 19, 'g'))
        v.face([bar(W, '%'), g, g, bar(W, '=')], 3, f, le)
        v.door(7, f, 'i', METAL, open_=True), v.door(8, f, 'i', METAL, hinge='right')
        v.face([bar(W, '%'), bar(W, '.', (1, 4, 'b'), (15, 19, 'b'))], 3, 1, le)
        v.face([bar(W, '.', (5, 13, 'u'))], 3, 0, le)
        for u in (5, 13):
            v.fill(u, 1, 0, u, 2, 0, le['|'])
        # sandbag line left of the door
        for u in (9, 10, 11, 12):
            v.put(u, 1, 0, 'smooth_sandstone_slab[type=double]' if u % 2 else 'smooth_sandstone')
        v.put(10, 2, 0, 'smooth_sandstone_slab[type=bottom]'), v.sign(10, 2, 1, 'o', 'POLICE', 'Curfew 20:00', 'Shoot on sight', wood='spruce')
        k.face([bar(W, '#'), bar(W, '#', (3, 3, '_'), (7, 11, 'g'), (15, 19, 'g')), bar(W, '#', (3, 3, '_')), bar(W, '=')], 3, 1, le)
        k.face([bar(W, '.', (7, 11, 'b'), (15, 19, 'b'))], 2, 0, le)
        k.door(3, 1, 'i', METAL)
        corridor(p, 0, f, b, core, r, [front_desk, interview], [cells, evidence], 7, inner=con('light_gray'), annex=(washroom, store), runner=None)
        put(p, 19, 1, 9, 'spawner')
        return p

    def roof():
        r, p = rng('police roof'), Piece(W, 12, D)
        flat_roof(p, f, b, core, brick, LIGHT)
        v = V(p)
        v.face([bar(W, '=')], 0, 1, le)
        v.fill(0, 1, 1, 21, 1, 1, brick), v.fill(0, 2, 1, 21, 2, 1, slab(LIGHT))
        for u in (6, 20):
            v.fill(u, 0, 0, u, 2, 0, blue)
        # radio mast with cross arms
        p.fill(17, 1, 13, 17, 9, 13, IA + 'metal_truss[axis=y]'), p.set(17, 10, 13, 'lightning_rod[facing=up]')
        for y in (6, 8):
            p.set(16, y, 13, 'iron_bars'), p.set(18, y, 13, 'iron_bars'), p.set(17, y, 12, 'iron_bars'), p.set(17, y, 14, 'iron_bars')
        cooler(p, 8, 13), cooler(p, 12, 13), panels(p, 8, 6, 8), panels(p, 8, 8, 8)
        # lookout post
        q = V(p)
        for u in (15, 16, 17, 18):
            q.put(u, 1, 4, 'smooth_sandstone'), q.put(u, 2, 4, 'smooth_sandstone_slab[type=bottom]')
        chair(q, 16, 6, 'o', 'spruce'), q.put(18, 1, 6, box(r))
        return p
    rooms = dict(category='police', role='police', core=core, panel=LIGHT, rubble=[brick, LIGHT, 'minecraft:cobblestone', blue])
    a, c = floor(0, [bullpen, boss], [lockers, meeting], True), floor(1, [bullpen, evidence], [dormitory, showers])
    save('small_police', base(), [a, c], roof(), zones=['core', 'mid'], weight=5, max=1, min_floors=1, max_floors=2, **rooms, **ONLY)
    save('medium_police', base(), [floor(0, [bullpen, boss], [lockers, meeting], True), floor(1, [bullpen, evidence], [dormitory, showers]), floor(2, [boss, meeting], [bullpen, mess])], roof(),
         zones=['core', 'mid'], weight=5, max=2, min_floors=3, max_floors=6, tiers=['medium'], styles=MEDIUM, **rooms)


def school():
    """24 x 22 town school: class rooms, laboratory, library, canteen, ball court on the roof."""
    W, D, f, b = 24, 22, 2, 20
    core = Core(8, wall=LIGHT)
    brick, sun = IA + 'sandy_bricks', con('orange')
    le = letters(brick, WHITE.replace('minecraft:white_concrete', 'tfmg:white_concrete'), sun, y='yellow_concrete', o='orange_concrete', t='cyan_concrete')

    def floor(look, front, back, spawn=False):
        r, p = rng(f'school {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, brick, ('oak_planks', 'birch_planks')[look], LIGHT)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        c = 'yot'
        g = bar(W, '=', (1, 1, c[look]), (2, 3, 'V'), (4, 4, c[look + 1]), (6, 7, 'V'), (8, 8, c[look]), (9, 10, 'V'), (11, 11, c[look + 1]), (12, 13, 'V'),
                (15, 16, 'V'), (17, 17, c[look + 1]), (18, 19, 'V'), (20, 20, c[look]), (21, 22, 'V'))
        v.face([bar(W, '='), g, g, bar(W, '=')], 3, f, le)
        piers = bar(W, '.', (0, 0, '#'), (5, 5, '#'), (14, 14, '#'), (23, 23, '#'))
        v.face([bar(W, '#'), piers, piers, bar(W, '#')], 3, 1, le)
        v.face([bar(W, '.', (6, 13, 'u'), (15, 22, 'u'))], 3, 0, le)
        w = bar(W, '#', (2, 3, 'g'), (7, 8, 'g'), (11, 12, 'g'), (16, 17, 'g'), (20, 21, 'g'))
        k.face([bar(W, '#'), w, w, bar(W, '=')], 3, 1, le)
        k.face([bar(W, '.', (2, 3, 'u'), (7, 8, 'u'), (11, 12, 'u'), (16, 17, 'u'), (20, 21, 'u'))], 0, 0, le)
        corridor(p, 0, f, b, core, r, front, back, 8, annex=(washroom, store), spawn=spawn, runner=None, glazed=True)
        c = V(p, 'north', (6, 10, 22, 11))
        for u in (6, 7, 8, 14, 15):
            c.put(u, 1, 0 if u > 10 else 1, rf('oak_storage_cabinet', 'i' if u > 10 else 'o', hinge='left', open=str(u in (7, 14)).lower()))
        c.sign(12, 2, 1, 'o', *(('Fire drill', 'was real'), ('Running in the', 'corridor is', 'now allowed'))[look])
        return p

    def base():
        r, p = rng('school ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, brick, 'polished_andesite', LIGHT)
        core.up(p, 0, 4), paving(p, f, b)
        v, k = V(p), V(p, 'south')
        g = bar(W, '=', (1, 4, 'V'), (6, 13, 'V'), (7, 8, '_'), (15, 22, 'V'), (18, 18, '='))
        v.face([bar(W, '='), g, bar(W, '#', (1, 4, 'V'), (6, 13, 'V'), (7, 8, '_')), bar(W, '=')], 3, f, le)
        v.door(7, f, 'i', 'oak_door', open_=True), v.door(8, f, 'i', 'oak_door', hinge='right', open_=True)
        v.face([bar(W, '#', (5, 10, '%')), bar(W, '.', (0, 0, '#'), (5, 5, '%'), (10, 10, '%'), (14, 14, '#'), (23, 23, '#')), bar(W, '.', (0, 0, '#'), (5, 5, '%'), (10, 10, '%'), (14, 14, '#'), (23, 23, '#'))], 3, 1, le)
        v.face([bar(W, '.', (5, 10, '%')), bar(W, '.', (5, 5, '%'), (10, 10, '%')), bar(W, '.', (5, 5, '%'), (10, 10, '%'))], 3, 0, le)
        for u in range(16, 22):
            v.put(u, 1, 0, 'iron_bars')
        for u in (1, 2, 3, 12, 13):
            v.put(u, 1, 1, RF + 'oak_hedge')
        v.sign(9, 2, 1, 'o', 'SCHOOL', 'closed until', 'further notice')
        k.face([bar(W, '#'), bar(W, '#', (3, 3, '_'), (7, 8, 'g'), (11, 12, 'g'), (16, 17, 'g'), (20, 21, 'g')), bar(W, '#', (3, 3, '_'), (7, 8, 'g'), (11, 12, 'g')), bar(W, '=')], 3, 1, le)
        k.door(3, 1, 'i', METAL)
        p.notice(3, 2, 8, 'south', 'SHELTER', 'down the stairs', 'Room for 60.', '112 came')
        corridor(p, 0, f, b, core, r, [lambda q, s: waiting(q, s, 'oak_planks', ('Parents wait', 'at the gate')), library], [canteen, staff_room], 8, annex=(store, food_counter), runner=None)
        put(p, 22, 1, 11, 'spawner')
        return p

    def roof():
        r, p = rng('school roof'), Piece(W, 9, D)
        flat_roof(p, f, b, core, brick, le['='])
        v = V(p)
        v.face([bar(W, '=')], 0, 1, le)
        # caged ball court
        p.fill(8, 0, 4, 21, 0, 17, 'green_concrete')
        p.ring(8, 0, 4, 21, 0, 17, 'white_concrete'), p.fill(8, 0, 11, 21, 0, 11, 'white_concrete')
        for x in (8, 21):
            for z in (4, 17):
                p.fill(x, 1, z, x, 4, z, IA + 'metal_pillar[axis=y]')
        for y in (1, 2, 3, 4):
            for x in range(9, 21):
                p.set(x, y, 4, 'iron_bars'), p.set(x, y, 17, 'iron_bars')
            for z in range(5, 17):
                p.set(21, y, z, 'iron_bars')
                if z not in (13, 14) or y > 2:
                    p.set(8, y, z, 'iron_bars')
        for z, d in ((5, 1), (16, -1)):
            p.fill(14, 3, z, 15, 4, z, 'white_concrete'), p.set(14, 3, z + d, 'iron_trapdoor[facing=north,half=top,open=false]')
        put(p, 17, 1, 9, 'orange_wool'), bed(v, 10, 6, 'l', 'gray'), bed(v, 10, 8, 'l', 'blue'), put(p, 13, 1, 7, 'campfire[lit=false]')
        return p
    save('small_school', base(), [floor(0, [classroom(), classroom('shelter')], [classroom(), science], True), floor(1, [science, classroom()], [classroom(), classroom()])], roof(), core, LIGHT,
         category='civic', role='school', zones=['mid', 'core'], weight=5, max=1, min_floors=1, max_floors=2, rubble=[brick, LIGHT, 'minecraft:cobblestone', 'minecraft:oak_planks'], **ONLY)


def fire_station():
    """22 x 20 fire station: two bays (one engine never left), slide pole, dormitory, mess, hose tower."""
    W, D, f, b = 22, 20, 2, 18
    core = Core(7, wall=LIGHT)
    red, brick = con('red'), IA + 'dark_bricks'
    le = letters(brick, LIGHT, 'red_concrete', m=IA + 'iron_sheetmetal', M=IA + 'folding_metal_door', w='white_concrete', q=IA + 'metal_plate_block')

    def base():
        r, p = rng('fire ground'), Piece(W, 6, D)
        shell(p, 0, 6, f, b, brick, 'polished_andesite', LIGHT)
        core.up(p, 0, 6), paving(p, f, b, GRAY)
        core.walls(p, 0, 6, 6, front=False)
        p.fill(5, 1, 3, 5, 5, 17, LIGHT)
        v, k = V(p), V(p, 'south')
        bay = lambda c: bar(W, '#', (0, 0, '='), (2, 3, '_'), (6, 6, '%'), (7, 12, c), (13, 14, '%'), (15, 20, c), (21, 21, '%'))
        v.face([bar(W, '%'), bar(W, '#', (6, 21, '%'), (7, 12, 'q'), (15, 20, 'q')), bar(W, '#', (6, 21, '%'), (7, 12, '_'), (15, 20, 'm')), bar(W, '#', (1, 4, 'g'), (6, 21, '%'), (7, 12, '_'), (15, 20, 'H')),
                bar(W, '#', (1, 4, 'g'), (6, 21, '%'), (7, 12, '_'), (15, 20, 'm'))], 5, f, le)
        v.set(3, 1, f, None), v.door(3, f, 'i', METAL, open_=True)
        v.face([bar(W, '='), bar(W, '.', (5, 6, '%'), (13, 14, '%'), (21, 21, '%'))], 5, 1, le)
        for y in range(1, 5):
            for u in (6, 13, 14, 21):
                v.set(u, y, 1, 'white_concrete' if y % 2 else 'red_concrete')
        v.face([bar(W, 'u')], 5, 0, le)
        for u in (7, 12, 15, 20):
            p.set(u, 0, 1, 'yellow_concrete'), p.set(u, 0, 0, 'yellow_concrete')
        v.sign(2, 3, 1, 'o', 'FIRE STATION', 'crew 2 lost', 'crew 1 on foot')
        # engine in the right bay
        for x in (16, 17, 18):
            for z in range(5, 13):
                wheel = x != 17 and z in (6, 11)
                p.set(x, 1, z, 'black_concrete' if wheel else red), p.set(x, 2, z, red if z > 6 else 'white_concrete')
                p.set(x, 3, z, 'black_stained_glass' if z in (5, 6) else red if z < 11 else IA + 'metal_plate_block')
            p.set(x, 4, 7, red + '_slab[type=bottom]')
        for z in range(8, 13):
            p.set(17, 4, z, IA + 'metal_truss[axis=z]')
        for x in (16, 18):
            p.set(x, 1, 4, 'smooth_stone_slab[type=bottom]')
        # gear along the left wall, tools at the back, slide pole
        g = V(p, 'west', (6, 3, 9, 17))
        for u in (2, 3, 4, 5, 6):
            if g.put(u, 1, 0, 'spruce_slab[type=bottom]') and u != 4:
                g.put(u, 2, 0, 'yellow_wool' if u % 2 else 'orange_wool')
        g.put(9, 1, 0, 'cauldron'), g.put(10, 1, 0, 'cauldron')
        p.fill(13, 1, 14, 13, 5, 14, 'iron_bars')
        back = V(p, 'south', (6, 13, 20, 17))
        for u in range(0, 15):
            if u not in (4, 5, 6, 10):
                back.put(u, 1, 0, r.choice((box(r, 'i'), rf('spruce_storage_cabinet', 'i', hinge='left', open='true'), 'red_wool', 'barrel[facing=up]' if u == 2 else box(r))))
                if r.random() < .5:
                    back.put(u, 2, 0, box(r, 'i'))
        k.face([bar(W, '#', (5, 8, 'g'), (15, 18, 'g')), bar(W, '#', (5, 8, 'g'), (15, 18, 'g')), bar(W, '#', (11, 11, '_')), bar(W, '#', (11, 11, '_')), bar(W, '=')], 4, 1, le)
        k.door(11, 1, 'i', METAL), k.face([bar(W, '.', (10, 12, 'u'))], 3, 0, le)
        # watch room by the street, store behind the stairs
        v.door(5, 4, 'r', METAL, open_=True), v.door(5, 15, 'r', METAL)
        w = V(p, 'north', (1, 3, 4, 5))
        w.put(0, 1, 0, rf('spruce_desk', 'i', left='false', right='true')), w.put(1, 1, 0, rf('spruce_desk', 'i', left='true', right='false'))
        w.put(0, 2, 0, rf('computer', 'i', powered='false')), w.sign(0, 2, 1, 'r', 'Calls today', '212'), ceiling(w, 1, 1, 6)
        boxes(V(p, 'south', (1, 14, 4, 17)), 0, 0, r, 4)
        for x in (9, 17):
            for z in (6, 11):
                p.set(x, 5, z, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')
        put(p, 10, 1, 9, 'spawner')
        boxes(V(p, 'north', (8, 12, 12, 14)), 0, 0, r, 2)
        return p

    def floor():
        r, p = rng('fire upper'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, brick, 'oak_planks', LIGHT)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        g = bar(W, '#', (1, 4, 'V'), (6, 12, 'V'), (14, 20, 'V'), (9, 9, '='), (17, 17, '='))
        v.face([bar(W, '='), g, g, bar(W, '=')], 3, f, le)
        v.face([bar(W, '.', (0, 0, '#'), (5, 5, '#'), (13, 13, '#'), (21, 21, '#'))] * 4, 3, 1, le)
        v.face([bar(W, '.', (6, 12, 'n'), (14, 20, 'n'))], 0, 1, le)
        w = bar(W, '#', (2, 3, 'g'), (7, 11, 'g'), (15, 19, 'g'))
        k.face([bar(W, '#'), w, w, bar(W, '=')], 3, 1, le), k.face([bar(W, '.', (9, 9, 'a'), (17, 17, 'a')), bar(W, '.'), bar(W, '.', (7, 11, 'u'), (15, 19, 'u'))], 2, 0, le)
        corridor(p, 0, f, b, core, r, [dormitory, mess], [showers, lockers], 7, inner=con('white'), annex=(store, washroom), runner='red')
        return p

    def roof():
        r, p = rng('fire roof'), Piece(W, 13, D)
        flat_roof(p, f, b, core, brick, LIGHT)
        V(p).face([bar(W, '=')], 0, 1, le)
        # hose tower
        p.ring(16, 1, 12, 20, 10, 16, brick), p.fill(16, 11, 12, 20, 11, 16, LIGHT)
        for y in (3, 4, 7, 8, 9):
            for t in (17, 18, 19):
                p.set(t, y, 12, 'factory_blocks:grate' if y > 6 else GLASS), p.set(16, y, t - 4, 'factory_blocks:grate' if y > 6 else GLASS)
        V(p).door(18, 12, 'i', METAL, open_=True)
        for y in range(3, 11):
            p.set(18, y, 15, 'white_wool' if y < 9 else 'chain[axis=y]')
        p.set(18, 10, 14, None)
        cooler(p, 8, 13), panels(p, 8, 6, 9), terrace(p, 14, 7, r)
        return p
    save('small_fire_station', base(), [floor()], roof(), core, LIGHT, category='civic', role='fire_station', zones=['mid', 'edge', 'core'], weight=5, max=1, min_floors=1, max_floors=1,
         rubble=[brick, 'minecraft:cobblestone', LIGHT, 'minecraft:red_concrete'], **BOTH)


def supermarket():
    """24 x 22 discount market: glazed front under a deep canopy, looted aisles, checkouts, bakery, cold store."""
    W, D, f, b = 24, 22, 3, 20
    brand, wall = con('orange'), con('light_gray')
    le = letters(wall, GRAY, brand, m=IA + 'iron_sheetmetal')
    r, p = rng('market'), Piece(W, 9, D)
    p.fill(0, 0, 0, W - 1, 0, D - 1, 'smooth_stone')
    p.fill(0, 0, f, W - 1, 0, b, GRAY), p.fill(1, 0, f + 1, W - 2, 0, b - 1, IA + 'ceramic_tiles'), p.ring(0, 1, f, W - 1, 5, b, wall)
    p.fill(0, 5, f, W - 1, 5, b, GRAY)
    v, k = V(p), V(p, 'south')
    g = bar(W, '=', (2, 10, 'V'), (13, 21, 'V'), (6, 6, '='), (17, 17, '='))
    v.face([bar(W, '%'), bar(W, '=', (2, 10, 'V'), (13, 21, 'V'), (6, 6, '='), (17, 17, '='), (11, 12, 'V')), g, bar(W, '=', (3, 5, 'V'), (7, 10, 'V'), (13, 16, '%'), (18, 21, 'V'))], 4, f, le)
    v.door(11, f, 'i', METAL, open_=True), v.door(12, f, 'i', METAL, hinge='right', open_=True)
    # canopy with fascia and posts, brand pylon
    p.fill(0, 5, 0, W - 1, 5, 2, 'smooth_stone'), v.fill(0, 5, 0, W - 1, 6, 0, brand), v.fill(8, 5, 0, 15, 7, 0, GRAY), v.fill(9, 6, 0, 14, 6, 0, 'yellow_concrete')
    for u in (0, 7, 16, 23):
        v.fill(u, 1, 0, u, 4, 0, IA + 'metal_pillar[axis=y]')
    for u in (18, 19, 20, 21):
        v.put(u, 1, 1, 'iron_bars'), v.put(u, 1, 2, 'iron_bars') if u % 2 else None
    v.put(9, 1, 1, 'iron_bars'), v.put(2, 1, 2, box(r)), v.put(3, 1, 2, rf('recycle_bin', 'o', open='true')), v.put(22, 1, 2, 'potted_azalea_bush')
    v.sign(10, 2, 2, 'o', 'MARKET', 'Army ration point', 'EMPTY')
    k.face([bar(W, '#'), bar(W, '#', (14, 15, 'g'), (18, 19, 'g')), bar(W, '#', (3, 5, '_')), bar(W, '#', (3, 5, '_'), (9, 9, '_')), bar(W, '#', (3, 5, '_'), (9, 9, '_'))], 5, 1, le)
    k.door(9, 1, 'i', METAL)
    for u in (3, 4, 5):
        k.set(u, 3, 1, IA + 'iron_sheetmetal')
    k.face([bar(W, '.', (2, 6, 'u')), bar(W, '.', (16, 16, 'a'), (20, 20, 'a'))], 4, 0, le)
    # stock and staff rooms at the back
    white = con('white')
    p.fill(1, 1, 15, 22, 4, 15, white), p.fill(12, 1, 16, 12, 4, 19, white), p.fill(17, 1, 16, 17, 4, 19, white)
    v.door(5, 15, 'i', METAL, open_=True), v.door(14, 15, 'i', 'birch_door', open_=True), v.door(20, 15, 'i', 'birch_door')
    stock = V(p, 'south', (1, 16, 11, 19))
    for u in range(0, 11):
        if u not in (2, 3, 4, 8):
            shelf(stock, u, 0, 'i', r), stock.put(u, 1, 3, box(r)) if u in (0, 6, 10) else None
    stock.put(10, 1, 1, rf('light_freezer', 'l', open='true')), stock.put(10, 1, 2, rf('light_freezer', 'l', open='false')), stock.put(7, 1, 2, 'barrel[facing=up]')
    toilets(V(p, 'north', (18, 16, 22, 19)), r)
    office = V(p, 'south', (13, 16, 16, 19))
    desk(office, 1, 1, 'i', r, 'birch', 'orange'), bed(office, 3, 1, 'o', 'gray'), office.put(0, 1, 0, 'chest[facing=@i]'), office.sign(0, 2, 2, 'r', 'Safe is empty', 'I checked')
    # sales floor: checkouts, aisles, bakery on the right, freezers along the back
    s = V(p, 'north', (1, 4, 22, 14))
    for u in (2, 5, 8):
        s.put(u, 1, 1, GRAY), s.put(u, 1, 2, GRAY), s.put(u, 2, 1, f'{CNF}cash_register[facing=@r]'), s.put(u + 1, 1, 2, 'black_carpet')
    for u in range(1, 16, 3):
        for w in range(4, 9):
            if (u, w) == (7, 6):
                continue
            shelf(s, u, w, 'r' if u % 2 else 'l', r)
    for w in range(4, 9):
        s.put(0, 1, w, rf('light_freezer', 'r', open=str(w == 6).lower())), s.put(0, 2, w, 'light_blue_stained_glass_pane') if w != 6 else None
    for w in (4, 5, 6, 7):
        s.put(18, 1, w, 'smooth_quartz'), s.put(18, 2, w, 'light_gray_stained_glass_pane') if w != 5 else None
    s.put(21, 1, 5, rf('dark_stove', 'l', open='true')), s.put(21, 1, 6, rf('dark_stove', 'l', open='false')), s.put(21, 1, 7, rf('birch_kitchen_drawer', 'l', open='true')), s.put(21, 1, 4, books('l'))
    for u in (14, 15, 16, 17):
        s.put(u, 1, 1, f'{RF}oak_crate[open=true]' if u % 2 else 'composter')
    s.put(12, 1, 5, 'spruce_slab[type=bottom]'), s.put(9, 1, 8, box(r)), s.put(17, 1, 9, 'iron_bars')
    bed(s, 20, 1, 'r', 'light_gray'), s.put(20, 1, 0, 'white_candle[candles=2]')
    for u in (3, 9, 15):
        for w in (2, 6):
            s.put(u, 4, w, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')
    s.sign(16, 2, 10, 'o', '2 per person', '1 per person', 'nothing left'), put(p, 11, 1, 13, 'spawner')
    # roof: skylights, plant deck, ladder
    p.ring(0, 6, f, W - 1, 6, b, wall), p.ring(0, 7, f, W - 1, 7, b, slab(GRAY))
    for x in (5, 11, 17):
        p.ring(x - 1, 6, 6, x + 1, 6, 11, LIGHT), p.fill(x, 5, 7, x, 5, 10, 'glass'), p.fill(x, 6, 7, x, 6, 10, None), p.fill(x - 1, 7, 6, x + 1, 7, 11, 'light_gray_stained_glass')
    cooler(p, 4, 15, y=6), cooler(p, 8, 15, y=6), cooler(p, 12, 15, y=6), tank(p, 19, 16, 6)
    for y in range(1, 7):
        p.set(22, y, 21, 'ladder[facing=south]')
    p.set(22, 6, 20, None), p.set(22, 7, 20, None)
    save('small_supermarket', p, category='retail', role='supermarket', zones=['mid', 'core', 'edge'], weight=5, max=1, rubble=[wall, GRAY, 'minecraft:cobblestone', IA + 'iron_sheetmetal'],
         variants=[{brand: brand}, {brand: con('red')}, {brand: con('blue')}], **BOTH)


def workshop():
    """20 x 20 car workshop: two doors, car on a lift, parts gallery, office, tyre stacks."""
    W, D, f, b = 20, 20, 2, 18
    brick, trim = IA + 'muddy_bricks', con('gray')
    le = letters(brick, trim, con('yellow'), m=IA + 'iron_sheetmetal', M=IA + 'metal_plate_block')
    r, p = rng('workshop'), Piece(W, 14, D)
    p.fill(0, 0, 0, W - 1, 0, D - 1, 'tfmg:asphalt'), p.fill(0, 0, f, W - 1, 0, b, trim), p.fill(1, 0, f + 1, W - 2, 0, b - 1, 'tfmg:factory_floor')
    p.ring(0, 1, f, W - 1, 7, b, brick)
    v, k = V(p), V(p, 'south')
    pier = lambda *more: bar(W, '#', *more)
    v.face([pier((0, 19, '=')), bar(W, '%'), pier((1, 5, 'm'), (7, 11, 'm'), (13, 18, '=')), pier((1, 5, '_'), (7, 11, 'H'), (14, 17, 'g')), pier((1, 5, '_'), (7, 11, 'm'), (14, 17, 'g')), pier((1, 5, '_'), (7, 11, 'm'), (15, 15, '_'))],
           6, f, le)
    v.set(15, 2, f, None), v.door(15, f, 'i', METAL, open_=True), v.set(14, 2, f, GLASS), v.set(16, 2, f, GLASS), v.set(17, 2, f, GLASS), v.set(16, 3, f, GLASS), v.set(15, 3, f, GLASS)
    for u in (0, 6, 12, 19):
        v.fill(u, 1, 1, u, 6, 1, brick), v.set(u, 7, 1, slab(trim))
    v.face([bar(W, '.', (13, 18, 'u'))], 4, 1, le), v.face([bar(W, '.', (1, 5, 'u'), (7, 11, 'u'))], 6, 1, le)
    for x, z, n in ((13, 1, 3), (18, 1, 2), (18, 0, 1)):
        for y in range(1, n + 1):
            put(p, x, y, z, 'black_wool')
    v.sign(17, 2, 1, 'o', 'WORKSHOP', 'Tyres - Oil', 'No petrol left')
    k.face([pier((2, 7, 'I'), (12, 17, 'I')), pier((2, 7, 'I'), (12, 17, 'I')), pier((2, 7, '='), (12, 17, '='), (9, 9, '_')), pier((9, 9, '_')), bar(W, '=')], 4, 1, le)
    k.door(9, 1, 'i', METAL)
    for side in ('west', 'east'):
        e = V(p, side)
        for u in (5, 10, 14):
            e.fill(u, 5, 0, u + 1, 6, 0, 'create:industrial_iron_window')
    # car on a two-post lift, car with its hood off, pit
    for x in (6, 11):
        p.fill(x, 1, 8, x, 6, 8, 'red_concrete')
    for z in (6, 7, 8, 9, 10):
        for x in (8, 9):
            p.set(x, 3, z, 'black_concrete' if z in (7, 9) else con('cyan')), p.set(x, 4, z, 'black_stained_glass' if z in (8, 9) else con('cyan') + '_slab[type=bottom]')
        p.set(7, 3, z, IA + 'metal_plate_block') if z == 8 else None, p.set(10, 3, z, IA + 'metal_plate_block') if z == 8 else None
    car(V(p), 3, 5, 'orange', 6, True)
    # office and washroom under the gallery on the right
    white = con('white')
    p.fill(13, 1, 3, 13, 3, 17, white), p.fill(14, 1, 8, 18, 3, 8, white), p.fill(14, 1, 12, 18, 3, 12, white), p.fill(13, 4, 3, 18, 4, 17, IA + 'metal_plate_block')
    v.door(13, 6, 'l', 'birch_door', open_=True), v.door(13, 10, 'l', 'birch_door'), v.door(13, 15, 'l', METAL, open_=True)
    p.set(13, 2, 4, GLASS), p.set(13, 2, 7, GLASS)
    o = V(p, 'north', (14, 3, 18, 7))
    for u in (2, 3, 4):
        o.put(u, 1, 2, 'spruce_planks')
    o.put(3, 2, 2, f'{CNF}cash_register[facing=@i]'), swivel(o, 3, 3, 'o', 'red'), cabinets(o, r, 2, 4, 4), ceiling(o, 2, 2), sofa(o, 4, 0, 'l', 2, 'brown')
    o.sign(0, 2, 2, 'r', 'Ready: Reyes', 'Ready: Hill', 'Parts: never')
    wc = V(p, 'east', (14, 9, 18, 11))
    toilet(wc, 0, 0, 'i'), basin(wc, 2, 0, 'i'), shower(wc, 1, 0), tiles(wc)
    st = V(p, 'south', (14, 13, 18, 17))
    for u in range(0, 5):
        shelf(st, u, 0, 'i', r)
    st.put(4, 1, 2, 'barrel[facing=up]'), st.put(4, 1, 3, 'black_wool'), st.put(4, 2, 3, 'black_wool')
    # gallery above, stairs along the back wall
    flight(p, 9, 16, 'east', 0, 4, 1, 'spruce_stairs')
    for z in range(3, 18):
        if z != 16:
            put(p, 13, 5, z, 'iron_bars')
    gal = V(p, 'east', (14, 3, 18, 17), 4)
    for u in range(0, 13):
        if u % 4 != 3:
            shelf(gal, u, 0, 'i', r)
    bed(gal, 2, 3, 'l', 'brown'), gal.put(4, 1, 3, 'white_candle[candles=2]'), gal.put(6, 1, 3, 'black_wool'), gal.put(7, 1, 3, 'black_wool'), gal.put(6, 2, 3, 'black_wool')
    # benches on the left, tools on the wall
    t = V(p, 'west', (1, 3, 3, 17))
    for u in range(4, 13):
        if t.put(u, 1, 0, rf('spruce_kitchen_drawer', 'i', open=str(u == 6).lower()) if u % 4 else 'cauldron') and r.random() < .5:
            t.put(u, 2, 0, r.choice((box(r), 'stone_button[face=floor]', RF + 'oak_storage_jar[facing=north]')))
    put(p, 5, 1, 14, 'spawner'), put(p, 11, 1, 13, 'black_wool'), put(p, 11, 1, 14, box(r))
    # roof on trusses with a raised skylight
    p.fill(0, 7, f, W - 1, 7, b, trim), p.fill(1, 7, f + 1, W - 2, 7, b - 1, IA + 'iron_sheetmetal')
    p.ring(0, 8, f, W - 1, 8, b, brick), p.ring(0, 9, f, W - 1, 9, b, slab(trim))
    p.fill(5, 7, 5, 11, 7, 14, None), p.ring(4, 8, 4, 12, 9, 15, trim)
    for z in range(5, 15):
        for x in (4, 12):
            p.set(x, 9, z, 'create:industrial_iron_window')
    for z in range(4, 16):
        for i, x in enumerate((4, 5, 6, 7)):
            p.set(x, 10 + i // 2, z, IA + 'iron_sheetmetal' if i % 2 else trim + '_stairs[facing=east,half=bottom]'), p.set(16 - x, 10 + i // 2, z, IA + 'iron_sheetmetal' if i % 2 else trim + '_stairs[facing=west,half=bottom]')
        p.set(8, 11, z, IA + 'iron_sheetmetal')
    for z in (4, 15):
        p.fill(5, 8, z, 11, 10, z, trim)
        for x in (6, 7, 8, 9, 10):
            p.set(x, 9, z, 'create:industrial_iron_window')
    for z in (6, 9, 12):
        p.fill(5, 8, z, 11, 8, z, IA + 'metal_truss[axis=x]')
    cooler(p, 14, 12, y=8), panels(p, 14, 6, 4, 8), antenna(p, 17, 15, 8)
    for y in range(1, 9):
        p.set(1, y, 19, 'ladder[facing=south]')
    p.set(1, 8, 18, None), p.set(1, 9, 18, None)
    save('small_workshop', p, category='industrial', zones=['edge', 'mid'], weight=8, max=4, rubble=[brick, 'minecraft:cobblestone', IA + 'iron_sheetmetal', trim],
         variants=[{brick: brick, trim: trim}, {brick: IA + 'ash_bricks', con('yellow'): con('blue')}, {brick: IA + 'dark_bricks', con('yellow'): con('white')}], **BOTH)


for n, make in (('small_pharmacy', pharmacy), ('small_clinic', clinic), ('small_police', police), ('small_school', school), ('small_fire_station', fire_station), ('small_supermarket', supermarket),
                ('small_workshop', workshop)):
    if wanted(n):
        make()
