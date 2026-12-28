"""small_nordic: bright corrugated walls, steep dark roofs, a harbour shed."""
from midcity_lib import *
from midcity_rooms import *

INFO = dict(tiers=['small'], styles=['small_nordic'])
A, B = con('red'), 'minecraft:red_terracotta'
SHEET = stripes(A, B)
WHITE = con('white')
ROOF = IA + 'roof_shingles'
TONES = [{A: A}, {A: con('light_blue'), B: con('cyan')}, {A: con('yellow'), B: 'minecraft:yellow_terracotta'}, {A: con('green'), B: 'minecraft:green_terracotta'},
         {A: con('light_gray'), B: con('gray')}, {A: con('blue'), B: 'minecraft:blue_terracotta'}]
RUBBLE = ['minecraft:cobblestone', A, ROOF, 'minecraft:spruce_planks']


def attic_window(v, le, y, u, w=3):
    """White framed window in a gable."""
    v.fill(u - 1, y - 1, 0, u + w, y + 2, 0, le['='])
    v.fill(u, y, 0, u + w - 1, y + 1, 0, le['g'])


def family_house():
    """13 x 18 detached house: hall, living room, kitchen and utility room, three bedrooms, bathroom, attic."""
    W, D, x0, x1, f, b = 13, 18, 1, 11, 2, 16
    le = letters(A, WHITE, 'spruce_planks')
    inner = con('white')

    def stairs(p, y=0, up=True, below=None):
        if below:
            flight(p, 2, 8, 'south', -below, below, 1, 'spruce_stairs')
        if up:
            flight(p, 2, 8, 'south', y, 4, 1, 'spruce_stairs')
            p.fill(3, y + 1, 8, 3, y + 3, 11, 'spruce_planks')
        for k in (1, 2):
            for z in (7, 12):
                p.keep |= {(2, y + k, z), (3, y + k, z)}
            for z in range(7, 13):
                p.keep.add((4, y + k, z))

    def ground():
        r, p = rng('nordic house ground'), Piece(W, 4, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'smooth_stone')
        house(p, 0, 4, x0, f, x1, b, SHEET, 'spruce_planks', WHITE, con('gray'))
        stairs(p)
        v, k = V(p, 'north', (x0, f, x1, b)), V(p, 'south', (x0, f, x1, b))
        v.face(['====.======', '==_=.=GGG==', '==_=.=GGG==', '...........'], 3, 0, le)
        v.door(2, 0, 'i', 'dark_oak_door', open_=True)
        k.face(['.====..====', '.=V_V=.=gg=', '.=V_V=.====', '...........'], 3, 0, le)
        k.door(3, 0, 'i', 'spruce_door')
        # porch with canopy, steps and bench
        for x in (1, 2, 3, 4, 5):
            p.set(x, 3, 1, 'spruce_slab[type=top]')
        p.set(5, 1, 1, 'stripped_spruce_log[axis=y]'), p.set(5, 2, 1, 'stripped_spruce_log[axis=y]')
        p.set(1, 1, 1, RF + 'spruce_mail_box[facing=south]'), p.set(3, 1, 1, RF + 'door_mat[facing=south]')
        for x in (7, 8, 9):
            p.set(x, 1, 1, RF + 'spruce_hedge')
        p.set(11, 1, 1, 'factory_blocks:fan[facing=north,on=false]')
        for x in range(1, 4):
            p.set(x, 1, 17, RF + 'spruce_lattice_fence')
        p.set(10, 1, 17, RF + 'red_grill[facing=north]')
        for side, spots in (('west', (5, 14)), ('east', (5, 13))):
            e = V(p, side)
            for u in spots:
                e.fill(u - 1, 1, 1, u + 1, 3, 1, WHITE), e.set(u, 2, 1, GLASS)
        for z in range(3, 13):
            p.fill(5, 1, z, 5, 3, z, inner)
        p.fill(5, 1, 13, 5, 3, 15, inner), p.fill(6, 1, 9, 10, 3, 9, inner), p.fill(2, 1, 13, 4, 3, 13, inner)
        w = V(p)
        w.door(5, 6, 'r', 'birch_door', open_=True), w.door(5, 11, 'r', 'birch_door', open_=True), w.door(4, 13, 'i', 'birch_door')
        entry = V(p, 'north', (2, 3, 4, 7))
        entry.put(0, 1, 0, 'spruce_fence'), entry.put(0, 2, 0, 'red_wool'), entry.put(0, 1, 2, rf('spruce_drawer', 'r', left='false', right='false', open='true'))
        entry.put(0, 2, 2, 'potted_fern'), entry.sign(0, 2, 1, 'r', *NOTES['family'][2]), ceiling(entry, 1, 2)
        living(V(p, 'north', (6, 3, 10, 8)), r, 'family')
        kitchen(V(p, 'east', (6, 10, 10, 15)), r, side='i')
        wet = V(p, 'south', (2, 14, 4, 15))
        tiles(wet), toilet(wet, 0, 0, 'r'), basin(wet, 0, 1, 'r'), wet.put(2, 1, 0, rf('light_freezer', 'l', open='false')), ceiling(wet, 1, 0)
        return p

    def upper(story):
        r, p = rng('nordic house upper'), Piece(W, 4, D)
        house(p, 0, 4, x0, f, x1, b, SHEET, 'birch_planks', WHITE, WHITE)
        stairs(p, below=4)
        v, k = V(p, 'north', (x0, f, x1, b)), V(p, 'south', (x0, f, x1, b))
        v.face(['====.======', '=gg=.=___==', '=gg=.=___==', '==========='], 3, 0, le)
        v.face(['.....%%%%%.', '.....%GGG%.', '.....%GGG%.', '.....%%%%%.'], 3, -1, le)
        k.face(['.====.=====', '.=ggg=.=gg=', '.=ggg=.====', '==========='], 3, 0, le)
        for side, spots in (('west', (4, 14)), ('east', (5, 12))):
            e = V(p, side)
            for u in spots:
                e.fill(u - 1, 1, 1, u + 1, 3, 1, WHITE), e.set(u, 2, 1, GLASS)
        p.fill(5, 1, 3, 5, 3, 15, inner), p.fill(2, 1, 6, 4, 3, 6, inner), p.fill(2, 1, 13, 4, 3, 13, inner), p.fill(6, 1, 9, 10, 3, 9, inner)
        w = V(p)
        w.door(5, 8, 'r', 'birch_door', open_=True), w.door(5, 10, 'r', 'birch_door'), w.door(4, 6, 'o', 'birch_door', open_=True), w.door(4, 13, 'i', 'birch_door', open_=True)
        for x in (7, 8, 9):
            p.set(x, 1, 2, 'spruce_slab[type=bottom]')
        bedroom(V(p, 'north', (6, 3, 10, 8)), r, story)
        child(V(p, 'south', (6, 10, 10, 15)), r)
        study(V(p, 'north', (2, 3, 4, 5)), r)
        wet = V(p, 'south', (2, 14, 4, 15))
        tiles(wet), toilet(wet, 0, 0, 'r'), basin(wet, 0, 1, 'r'), shower(wet, 2, 0), ceiling(wet, 1, 0)
        w.sign(4, 2, 7, 'i', *NOTES[story][0])
        return p

    def roof():
        r, p = rng('nordic house attic'), Piece(W, 14, D)
        p.fill(x0, 0, f, x1, 0, b, 'spruce_planks')
        stairs(p, up=False, below=4)
        p.fill(3, 1, 8, 3, 1, 11, 'spruce_fence')
        gable(p, 1, x0, x1, f, b, ROOF, SHEET, steep=True)
        for side in ('north', 'south'):
            attic_window(V(p, side, (x0, f, x1, b)), le, 3, 4)
        under_roof(p, 2, 1, 13, 10, 9, 13, 'spruce_planks')
        V(p).door(6, 13, 'i', 'birch_door', open_=True)
        front = V(p, 'north', (3, 3, 9, 7))
        bed(front, 5, 1, 'r', 'cyan'), front.put(6, 1, 0, rf('birch_drawer', 'l', left='false', right='false', open='false'))
        carpet(front, 1, 1, 4, 3, 'light_gray', 'cyan'), desk(front, 2, 0, 'i', r, 'birch', 'blue', 2, True)
        store = V(p, 'south', (3, 14, 9, 15))
        boxes(store, 0, 0, r, 2), store.put(6, 1, 0, 'chest[facing=north]'), store.put(2, 1, 0, 'note_block')
        # chimney and roof window
        p.fill(10, 6, 11, 10, 13, 11, 'bricks')
        put(p, 7, 1, 11, 'spawner')
        return p
    save('small_nordic_house', ground(), [upper('packing')], roof(), category='residential', zones=['mid', 'edge'], weight=14, min_floors=1, max_floors=1, variants=TONES,
         rubble=RUBBLE, **INFO)


def shop_house():
    """10 x 20 main street house: shop below, flats above, steep gable to the street."""
    W, D, f, b = 10, 20, 1, 18
    core = Core(7, 1, wall='spruce_planks')
    le = letters(A, WHITE, 'spruce_planks', d=con('gray'), D=con('gray') + '_slab[type=top]')

    def paint(p, y, h):
        p.ring(0, y + 1, f, W - 1, y + h - 1, b, SHEET)
        for x in (0, W - 1):
            for z in (f, b):
                p.fill(x, y + 1, z, x, y + h - 1, z, WHITE)

    def base():
        r, p = rng('nordic shop ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, A, 'spruce_planks', con('gray'))
        paint(p, 0, 4)
        core.up(p, 0, 4)
        p.fill(0, 0, 0, W - 1, 0, 0, 'smooth_stone'), p.fill(0, 0, 19, W - 1, 0, 19, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        v.face(['dddddddddd', 'd%%_d_VVVd', 'd%%_d_VVVd', 'dddddddddd'], 3, f, le)
        v.door(3, f, 'i', 'dark_oak_door', open_=True), v.door(5, f, 'i', 'spruce_door', open_=True)
        v.face(['.DDDDDDDD.'], 3, 0, le)
        v.put(8, 1, 0, f'{RF}spruce_crate[open=true]'), v.put(1, 1, 0, 'potted_spruce_sapling'), v.sign(4, 2, 0, 'o', 'Wool, books,', 'fishing gear')
        ground(p, f, b, core, r, 'books', camp=False)
        k.face(['.========.', '===_==gg==', '===_==gg==', 'dddddddddd'], 3, 1, le)
        k.door(3, 1, 'i', IA + 'metal_door')
        return p

    def floor(look, story, spawn=False):
        r, p = rng(f'nordic shop {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, A, ('birch_planks', 'spruce_planks')[look], WHITE)
        paint(p, 0, 4)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        if look:
            v.face(['=.======.=', '=.=V_VV=.=', '=.=V_VV=.=', '=========='], 3, f, le)
            v.door(4, f, 'i', 'spruce_door')
            v.face(['..ffffff..', '..dddddd..'], 1, 0, le)
        else:
            v.face(['=.======.=', '=.=____=.=', '=.=____=.=', '=========='], 3, f, le)
            v.face(['..%%%%%%..', '..%VVVV%..', '..%VVVV%..', '..%%%%%%..'], 3, 0, le)
            for u in (3, 4, 5, 6):
                v.set(u, 1, f, 'spruce_slab[type=bottom]')
        k.face(['.========.', '==gg==gg==', '==gg==gg==', '=========='], 3, 1, le)
        k.face(['.....a....', '..bb..bb..', '..uu..uu..'], 2, 0, le)
        apartment_narrow(p, 0, f, b, core, r, story, spawn=spawn)
        return p

    def roof():
        r, p = rng('nordic shop attic'), Piece(W, 13, D)
        p.fill(0, 0, f, W - 1, 0, b, 'spruce_planks')
        core.arrive(p)
        p.fill(2, 1, 8, 2, 1, 11, 'spruce_fence')
        gable(p, 1, 0, W - 1, f, b, ROOF, SHEET, steep=True, over=0)
        for z in (0, 19):
            for i in range(5):
                for x, d in ((i, 'east'), (W - 1 - i, 'west')):
                    p.set(x, 2 + 2 * i, z, f'{ROOF}_stairs[facing={d},half=bottom]'), p.set(x, 1 + 2 * i, z, ROOF)
        for side in ('north', 'south'):
            attic_window(V(p, side, (0, f, W - 1, b)), le, 3, 4, 2)
        under_roof(p, 1, 1, 13, 8, 8, 13, 'spruce_planks'), V(p).door(4, 13, 'i', 'birch_door', open_=True)
        den = V(p, 'north', (2, 2, 7, 6))
        bed(den, 1, 1, 'l', 'white'), bed(den, 1, 3, 'l', 'gray'), den.put(4, 1, 1, 'campfire[lit=false]'), den.put(5, 1, 0, 'barrel[facing=up]'), boxes(den, 4, 3, r, 2)
        den.sign(3, 2, 0, 'i', 'Harbour is lost', 'Boat left 4th', 'Stay up here')
        store = V(p, 'south', (2, 14, 7, 17))
        boxes(store, 0, 0, r, 4), store.put(5, 1, 0, 'note_block'), store.put(4, 1, 0, box(r)), wardrobe(store, 5, 2, 'l')
        put(p, 6, 1, 9, 'spawner')
        return p
    save('small_nordic_shop', base(), [floor(0, 'family'), floor(1, 'share', True)], roof(), core, WHITE, category='retail', zones=['core', 'mid'], weight=14, min_floors=1, max_floors=2,
         variants=TONES, rubble=RUBBLE, **INFO)


def flats():
    """18 x 20 low apartment house: sheet and timber panels, coloured balcony boxes in a staggered pattern."""
    W, D, f, b = 18, 20, 2, 18
    core = Core(8)
    le = letters(A, con('gray'), 'spruce_planks', o=WHITE, O=WHITE + '_slab[type=top]', w='white_stained_glass_pane')

    def floor(look, story, second=None, spawn=False):
        r, p = rng(f'nordic flats {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, A, ('birch_planks', 'oak_planks', 'spruce_planks')[look], con('gray'))
        p.ring(0, 1, f, W - 1, 3, b, SHEET)
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        v.face(['.%%%%%%.%%%%%%%%%.', '.%V_VV%.%VVV_VVV%.', '.%V_VV%.%VVV_VVV%.', '=================='], 3, f, le)
        v.door(3, f, 'i', 'spruce_door'), v.door(12, f, 'i', 'spruce_door', open_=True)
        # balcony boxes: left ones on one storey, right ones wide or narrow
        for u0, u1 in (((1, 6), (10, 15)), ((2, 5), (8, 16)), ((1, 6), (8, 13)))[look]:
            for w in (0, 1):
                v.fill(u0, 0, w, u1, 0, w, le['o'])
                v.fill(u0, 3, w, u1, 3, w, le['O'])
            for u in (u0, u1):
                v.fill(u, 1, 0, u, 2, 1, le['o'])
            v.fill(u0 + 1, 1, 0, u1 - 1, 1, 0, le['w'])
            if u1 - u0 > 4:
                v.put(u1 - 1, 1, 1, r.choice((f'{CNF}deck_chair[color=orange,facing=@o]', RF + 'spruce_hedge', f'{RF}red_grill[facing=@i]')))
                v.put(u0 + 1, 1, 1, r.choice((RF + 'spruce_hedge', box(r), 'potted_spruce_sapling')))
        k.face(['.%%%%%%.%%%%%%%%%.', '.%gg%%%.%ggg%%gg%.', '.%gg%%%.%ggg%%gg%.', '=================='], 3, 1, le)
        k.face(['.oooo...ooooo.....', '.....a.........a..', '..bb.....bbb..bb..', '.oooo...ooooo.OOO.'], 3, 0, le)
        apartment(p, 0, f, b, core, r, story, plan=look % 2, spawn=spawn, second=second)
        return p

    def base(kind=None):
        r, p = rng(f'nordic flats ground {kind}' if kind else 'nordic flats ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, A, 'polished_andesite', con('gray'))
        core.up(p, 0, 4)
        p.fill(0, 0, 0, W - 1, 0, 1, 'smooth_stone'), p.fill(0, 0, 19, W - 1, 0, 19, 'smooth_stone')
        p.ring(0, 1, f, W - 1, 3, b, con('gray'))
        v, k = V(p), V(p, 'south')
        v.face(['=%%%%%============', '=%VV_%=VVV_VVVVVV=', '=%VV_%=VVV_VVVVVV=', '=================='], 3, f, le)
        v.door(4, f, 'i', IA + 'metal_door', open_=True), v.door(10, f, 'i', 'spruce_door', open_=True)
        for u in range(1, 6):
            v.set(u, 3, 1, 'spruce_slab[type=top]')
        for u in (12, 13, 14, 15):
            v.put(u, 1, 1, RF + 'spruce_hedge')
        v.put(1, 1, 1, rf('recycle_bin', 'o', open='true')), v.sign(6, 2, 1, 'o', 'Harbour St. 9')
        ground(p, f, b, core, r, kind or 'laundry')
        k.face(['==================', '====_===gg===gg===', '====_===gg===gg===', '=================='], 3, 1, le)
        k.door(4, 1, 'i', IA + 'metal_door')
        put(p, 7, 1, 12, 'spawner')
        unit(p, core, f, 4, kind)
        return p

    def roof():
        r, p = rng('nordic flats roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, A, con('gray'), parapet=1)
        p.ring(0, 1, f, W - 1, 1, b, SHEET)
        V(p).face(['uuuuuuuuuuuuuuuuuu'], 0, 1, le), V(p).face(['uuuuuuuuuuuuuuuuuu'], 0, 0, le)
        for z in (5, 7):
            panels(p, 8, z, 7)
        cooler(p, 8, 13), cooler(p, 12, 13, 'west'), antenna(p, 15, 11), terrace(p, 11, 15, r)
        p.fill(7, 1, 10, 7, 3, 10, IA + 'metal_pillar[axis=y]')
        return p
    save('small_nordic_flats', base(), [floor(0, 'elder'), floor(1, 'family', None, True), floor(2, 'packing', 'holdout')], roof(), core, 'spruce_planks', **unit_floors(base), category='residential',
         zones=['core', 'mid'], weight=12, min_floors=2, max_floors=4, variants=TONES, rubble=RUBBLE, **INFO)


def shed():
    """22 x 20 harbour shed: boat on trestles, net loft, cold store, office and changing room."""
    W, D, x0, x1, f, b = 22, 20, 1, 20, 2, 18
    le = letters(A, WHITE, 'spruce_planks', M=IA + 'iron_sheetmetal', d=con('gray'))
    r, p = rng('nordic shed'), Piece(W, 18, D)
    p.fill(0, 0, 0, W - 1, 0, D - 1, 'smooth_stone')
    house(p, 0, 7, x0, f, x1, b, SHEET, con('light_gray'), WHITE, con('gray'))
    p.ring(x0, 1, f, x1, 1, b, con('gray'))
    v, k = V(p, 'north', (x0, f, x1, b)), V(p, 'south', (x0, f, x1, b))
    # sliding door on a rail, one leaf pushed aside
    v.face(['....==========......', '....=MM______=......', '....=MM______=.====.', '....=MM______=.=gg=.', '....=MM______=.=gg=.', '....=MM______=._==..'], 6, 0, le)
    v.set(15, 1, 0, le['=']), v.set(15, 2, 0, le['='])
    v.fill(4, 6, -1, 17, 6, -1, IA + 'metal_plate_block')
    for y in (1, 2, 3, 4):
        v.set(14, y, -1, le['M']), v.set(15, y, -1, le['M']), v.set(16, y, -1, le['M'])
    for u in (1, 2):
        v.set(u, 4, 0, le['g']), v.set(u, 5, 0, le['g'])
    k.face(['....................', '..=ggg=..=ggg=......', '..=ggg=..=ggg=......', '..=====..=====..==..', '................__..', '................__..'], 6, 0, le)
    k.door(16, 0, 'i', IA + 'metal_door', open_=True), k.door(17, 0, 'i', IA + 'metal_door', hinge='right')
    for side in ('west', 'east'):
        e = V(p, side, (x0, f, x1, b))
        for u in (4, 8, 12):
            e.set(u, 5, 0, le['g']), e.set(u + 1, 5, 0, le['g'])
    gable(p, 7, x0, x1, f, b, ROOF, SHEET)
    attic_window(v, le, 10, 8, 4), attic_window(k, le, 10, 8, 4)
    # trusses
    for z in (6, 10, 14):
        p.fill(x0 + 1, 7, z, x1 - 1, 7, z, 'spruce_log[axis=x]')
        for x in (6, 15):
            p.fill(x, 8, z, x, 11, z, 'stripped_spruce_log[axis=y]')
    # rooms on the left: office, changing room, cold store
    p.fill(15, 1, 3, 15, 3, 17, WHITE), p.fill(16, 1, 8, 19, 3, 8, WHITE), p.fill(16, 1, 13, 19, 3, 13, WHITE), p.fill(15, 4, 3, 19, 4, 17, 'spruce_planks')
    w = V(p)
    w.door(15, 6, 'r', 'birch_door', open_=True), w.door(15, 10, 'r', 'birch_door'), w.door(15, 15, 'r', IA + 'metal_door', open_=True)
    for z in (4, 5):
        p.set(15, 2, z, GLASS)
    office = V(p, 'north', (16, 3, 19, 7))
    desk(office, 1, 1, 'i', r, 'spruce', 'red'), cabinets(office, r, 0, 2, 4, 'o', 'spruce'), ceiling(office, 1, 2)
    office.sign(3, 2, 3, 'l', 'Landings', 'Mon 0 t', 'Tue 0 t', 'Wed --')
    change = V(p, 'east', (16, 9, 19, 12))
    toilets(V(p, 'west', (18, 9, 19, 12)), r)
    for u in (0, 2, 3):
        change.put(u, 1, 3, rf('oak_storage_cabinet', 'o', hinge='left', open='false'))
    cold = V(p, 'south', (16, 14, 19, 17))
    for u in range(4):
        for z in (0, 3):
            if cold.put(u, 1, z, rf('light_freezer', 'i', open=str(u == 2).lower())):
                cold.put(u, 2, z, 'white_wool' if u % 2 else f'{CNF}cardboard_crate[facing=north]')
    # net loft over the rooms, reached by a ladder
    for y in range(1, 5):
        p.set(14, y, 12, 'ladder[facing=west]')
        p.set(15, y, 12, WHITE)
    p.set(15, 4, 12, 'spruce_planks')
    for z in range(3, 18):
        if z != 12:
            p.set(15, 5, z, 'spruce_fence')
    loft = V(p, 'north', (16, 3, 19, 17), 4)
    for w_, c in ((1, 'cyan'), (2, 'cyan'), (6, 'orange'), (11, 'green'), (12, 'green')):
        loft.put(3, 1, w_, f'{c}_wool'), loft.put(2, 1, w_, f'{c}_carpet')
    bed(loft, 1, 4, 'i', 'gray'), loft.put(2, 1, 4, 'white_candle[candles=3]'), boxes(loft, 1, 13, r, 3), loft.put(3, 1, 8, 'barrel[facing=up]')
    # the boat
    for z in range(6, 14):
        half = 2 if 7 <= z <= 12 else 1
        for y, h in ((2, half - 1), (3, half)):
            for x in range(8 - h, 8 + h + 1):
                edge = abs(x - 8) == h or z in (6, 13)
                if y == 2 or edge:
                    p.set(x, y, z, 'white_concrete' if y == 3 else con('blue'))
    for z in (7, 10, 12):
        p.set(8, 1, z, 'spruce_log[axis=y]')
    for x in (7, 8, 9):
        p.set(x, 3, 11, 'spruce_slab[type=top]')
    p.set(8, 4, 13, 'spruce_fence'), p.set(8, 4, 6, 'spruce_fence')
    hall_ = V(p, 'west', (2, 3, 4, 17))
    for u in range(0, 15):
        if u % 5 != 4:
            hall_.put(u, 1, 0, r.choice((box(r, 'i'), rf('spruce_kitchen_drawer', 'i', open='false'), rf('spruce_storage_cabinet', 'i', hinge='left', open='true'))))
            if r.random() < .5:
                hall_.put(u, 2, 0, box(r, 'i'))
    hall_.put(4, 1, 0, 'barrel[facing=up]')
    p.set(12, 1, 15, 'spawner'), p.set(12, 1, 4, 'cauldron'), p.set(13, 1, 4, box(r))
    w.sign(14, 2, 8, 'l', 'BOAT IS SOLD', 'do not ask')
    for x in (2, 3):
        p.set(x, 1, 1, f'{RF}spruce_crate[open=false]')
    p.set(2, 2, 1, f'{RF}spruce_crate[open=true]')
    save('small_nordic_shed', p, category='industrial', zones=['mid', 'edge'], weight=8, max=4, variants=TONES, rubble=RUBBLE, **INFO)


for n, make in (('small_nordic_house', family_house), ('small_nordic_shop', shop_house), ('small_nordic_flats', flats), ('small_nordic_shed', shed)):
    if wanted(n):
        make()
