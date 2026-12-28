"""small_rosewood: brick warehouse lofts with fire escapes, a book shop, a craftsman bungalow, a food cart yard."""
from midcity_lib import *
from midcity_rooms import *

INFO = dict(tiers=['small'], styles=['small_rosewood'])
BRICK, STEEL = IA + 'dark_bricks', con('black')
GREEN = con('green')


def loft():
    """18 x 22 converted warehouse: steel windows between brick piers, fire escape on the street, taproom below."""
    W, D, f, b = 18, 22, 2, 20
    core = Core(8, wall=IA + 'ash_bricks')
    le = letters(BRICK, STEEL, 'spruce_planks', h=IA + 'horizontal_dark_bricks', e='iron_trapdoor[facing=north,half=top,open=false]', k='ladder[facing=@l]',
                 S=con('light_gray') + '_slab[type=bottom]', v=IA + 'metal_vent')

    def floor(look, story, second=None, spawn=False):
        r, p = rng(f'loft {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, BRICK, ('spruce_planks', 'dark_oak_planks', 'oak_planks')[look], IA + 'horizontal_dark_bricks')
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        v.face(['#======#=========#', '#=I_III#=III=III=#', '#=I_III#=III=III=#', 'hhhhhhhhhhhhhhhhhh'], 3, f, le)
        v.door(3, f, 'i', IA + 'metal_door', open_=look == 1)
        v.face(['#.....k#....#....#', '#.....k#....#....#', '#.....k#SSSS#SSSS#', 'heeeeekh....h....h'], 3, 1, le)
        v.face(['..................', '..................', '#bbbbbb#..........', 'heeeeeeh..........'], 3, 0, le)
        if look == 0:
            v.put(1, 1, 1, 'potted_fern'), v.put(9, 2, 1, 'potted_azalea_bush')
        elif look == 1:
            v.put(2, 1, 1, box(r)), v.put(1, 1, 1, f'{RF}orange_cooler[facing=@i]')
        k.face(['#======#=========#', '#=III==#=III=III=#', '#=III==#=III=III=#', 'hhhhhhhhhhhhhhhhhh'], 3, 1, le)
        k.face(['#......#....#....#', '#......#....#....#', '#.....a#SSSS#SSSS#', 'h......h....h....h'], 3, 0, le)
        apartment(p, 0, f, b, core, r, story, plan=(look + 1) % 2, spawn=spawn, second=second, inner=(con('white'), IA + 'sandy_bricks', con('light_gray'))[look])
        # exposed ducts
        for x in range(8, 17):
            if (x, 3, 4) not in p.cells:
                p.set(x, 3, 4, IA + 'metal_pillar[axis=x]')
        return p

    def base(kind=None):
        r, p = rng(f'loft ground {kind}' if kind else 'loft ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, BRICK, 'polished_andesite', con('gray'))
        core.up(p, 0, 4)
        p.fill(0, 0, 0, W - 1, 0, 1, 'smooth_stone'), p.fill(0, 0, 21, W - 1, 0, 21, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        v.face(['#======#%%%%%%%%%#', '#=III__#=IIII__I=#', '#%%%%__#%%%%%__%%#', 'hhhhhhhhhhhhhhhhhh'], 3, f, le)
        v.door(4, f, 'i', IA + 'metal_door', open_=True), v.set(5, 1, f, BRICK), v.set(5, 2, f, BRICK), v.set(6, 1, f, BRICK), v.set(6, 2, f, BRICK)
        v.door(13, f, 'i', 'dark_oak_door', open_=True), v.door(14, f, 'i', 'dark_oak_door', hinge='right')
        v.face(['#......#nnnnnnnnn#', '#......#.........#', '#......#.........#'], 3, 1, le)
        v.face(['#nnnnnn#nnnnnnnnn#', '|......|.........|', '|......|.........|'], 3, 0, le)
        for u in (9, 12):
            v.put(u, 1, 0, 'barrel[facing=up]') if u == 9 else v.put(u, 1, 0, 'potted_azalea_bush')
            stool(v, u + 1, 0, 'black') if u == 9 else None
        v.sign(8, 2, 1, 'o', 'TAPROOM', 'open till', 'it is over', wood='dark_oak')
        ground(p, f, b, core, r, kind or 'bar')
        k.face(['#======#=========#', '#=I=_==#=III=III=#', '#===_==#=III=III=#', 'hhhhhhhhhhhhhhhhhh'], 3, 1, le)
        k.door(4, 1, 'i', IA + 'metal_door')
        k.face(['#......#....#....#', '#......#....#....#', '#......#SSSS#SSSS#'], 3, 0, le)
        put(p, 11, 1, 12, 'spawner')
        unit(p, core, f, 4, kind)
        return p

    def roof():
        r, p = rng('loft roof'), Piece(W, 9, D)
        flat_roof(p, f, b, core, BRICK, STEEL)
        v, k = V(p), V(p, 'south')
        v.face(['CCCCCCCCCCCCCCCCCC', 'h......h....h....h'], 1, 1, le)
        k.face(['CCCCCCCCCCCCCCCCCC', 'h......h....h....h'], 1, 0, le)
        # old water tower on steel legs
        for x in (11, 14):
            for z in (13, 16):
                p.fill(x, 1, z, x, 3, z, 'iron_bars')
        p.fill(11, 4, 13, 14, 7, 16, 'spruce_planks')
        for x in (11, 14):
            for z in (13, 16):
                p.fill(x, 4, z, x, 7, z, None)
        p.fill(12, 8, 14, 13, 8, 15, 'spruce_slab[type=bottom]')
        cooler(p, 8, 5), cooler(p, 11, 5, 'east'), panels(p, 8, 8, 6), antenna(p, 16, 18), terrace(p, 1, 17, r)
        return p
    info = dict(category='residential', zones=['core', 'mid', 'edge'], weight=12, rubble=[BRICK, 'minecraft:cobblestone', con('gray'), 'minecraft:gravel'])
    storeys = lambda: [floor(0, 'share'), floor(1, 'holdout'), floor(2, 'family', None, True)]
    save('medium_motor_loft', base(), storeys(), roof(), core, STEEL, **unit_floors(base), min_floors=3, max_floors=7, tiers=['medium'], styles=['medium_motor'],
         variants=[{BRICK: BRICK}, {BRICK: IA + 'ash_bricks', BRICK + '_stairs': IA + 'ash_bricks_stairs', IA + 'horizontal_dark_bricks': IA + 'horizontal_ash_bricks', STEEL: con('gray')}], **info)
    save('small_rosewood_loft', base(), storeys(), roof(), core, STEEL, **unit_floors(base), min_floors=2, max_floors=5, **info,
         variants=[{BRICK: BRICK}, {BRICK: IA + 'sandy_bricks', BRICK + '_stairs': IA + 'sandy_bricks_stairs', IA + 'horizontal_dark_bricks': IA + 'horizontal_sandy_bricks'},
                   {BRICK: IA + 'muddy_bricks', BRICK + '_stairs': IA + 'muddy_bricks_stairs', IA + 'horizontal_dark_bricks': IA + 'horizontal_muddy_bricks'}], **INFO)


def book_shop():
    """10 x 20 book shop with a timber front, flats above behind tall framed windows, planted roof."""
    W, D, f, b = 10, 20, 1, 18
    core = Core(7, 1, wall='spruce_planks')
    le = letters(BRICK, con('light_gray'), 'dark_oak_planks', E=GREEN, h=IA + 'horizontal_dark_bricks', A=GREEN + '_slab[type=top]')

    def floor(look, story, spawn=False):
        r, p = rng(f'rosewood books {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, BRICK, ('oak_planks', 'spruce_planks')[look], IA + 'horizontal_dark_bricks')
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        v.face(['h========h', '#=VV==VV=#', '#=VV==VV=#', 'hhhhhhhhhh'], 3, f, le)
        v.face([('.uuuuuuuu.', '..cc..cc..')[look], '..........', '.nLLnnLLn.', 'u========u'], 3, 0, le)
        k.face(['##########', '#=gg=#=gg#', '#=gg=#=gg#', 'hhhhhhhhhh'], 3, 1, le)
        k.face(['.....a....', '..bb...bb.', '..uu...uu.'], 2, 0, le)
        apartment_narrow(p, 0, f, b, core, r, story, spawn=spawn)
        return p

    def base():
        r, p = rng('rosewood books ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, BRICK, 'dark_oak_planks', con('gray'))
        core.up(p, 0, 4)
        p.fill(0, 0, 0, W - 1, 0, 0, 'smooth_stone'), p.fill(0, 0, 19, W - 1, 0, 19, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        v.face(['EEEEEEEEEE', 'E%V_E_VVVE', 'E%%_E_%%%E', '=========='], 3, f, le)
        v.door(3, f, 'i', 'dark_oak_door', open_=True), v.door(5, f, 'i', 'spruce_door', open_=True)
        v.face(['.AAAAAAAA.'], 3, 0, le)
        v.put(7, 1, 0, 'chiseled_bookshelf[facing=@o]'), v.put(8, 1, 0, box(r)), v.sign(4, 2, 0, 'o', 'USED BOOKS', '1 for 2, 5 for 8', 'take one', 'leave one')
        ground(p, f, b, core, r, 'books', camp=False)
        k.face(['##########', '###_#=gg##', '###_#=gg##', '=========='], 3, 1, le)
        k.door(3, 1, 'i', IA + 'metal_door')
        return p

    def roof():
        r, p = rng('rosewood books roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, BRICK, con('light_gray'), 'spruce_planks')
        v = V(p)
        v.face(['CCCCCCCCCC', 'hhhhhhhhhh'], 1, 0, le)
        for z in (3, 6, 14):
            for x in (6, 7, 8) if z < 14 else (5, 6, 7):
                p.set(x, 1, z, 'composter[level=7]' if x % 2 else 'spruce_slab[type=bottom]')
        terrace(p, 1, 15, r), cooler(p, 1, 3), antenna(p, 8, 11)
        return p
    save('small_rosewood_books', base(), [floor(0, 'elder', True), floor(1, 'packing')], roof(), core, con('light_gray'), category='retail', zones=['core', 'mid'], weight=12,
         min_floors=1, max_floors=3, rubble=[BRICK, 'minecraft:cobblestone', 'minecraft:dark_oak_planks', 'minecraft:gravel'],
         variants=[{BRICK: BRICK}, {GREEN: con('blue'), GREEN + '_slab': con('blue') + '_slab', BRICK: IA + 'ash_bricks', IA + 'horizontal_dark_bricks': IA + 'horizontal_ash_bricks', BRICK + '_stairs': IA + 'ash_bricks_stairs'},
                   {GREEN: con('orange'), GREEN + '_slab': con('orange') + '_slab', BRICK: IA + 'soot_bricks', IA + 'horizontal_dark_bricks': IA + 'horizontal_soot_bricks', BRICK + '_stairs': IA + 'soot_bricks_stairs'}], **INFO)


def craftsman():
    """15 x 20 bungalow: deep porch on stone piers, shingle roof with a wide dormer, carport side, bedrooms under the roof."""
    W, D, x0, x1, f, b = 15, 20, 1, 13, 4, 17
    wall, stone, white, roof_ = con('green'), IA + 'ash_bricks', con('white'), IA + 'roof_shingles'
    le = letters(wall, white, 'spruce_planks', o=stone)
    inner = con('white')

    def stairs(p, up, below):
        if below:
            flight(p, 2, 9, 'south', -4, 4, 1, 'spruce_stairs')
        if up:
            flight(p, 2, 9, 'south', 0, 4, 1, 'spruce_stairs'), p.fill(3, 1, 9, 3, 3, 12, 'spruce_planks')
        for k in (1, 2):
            for z in (8, 13):
                p.keep |= {(2, k, z), (3, k, z)}
            for z in range(8, 14):
                p.keep.add((4, k, z))

    def ground_():
        r, p = rng('craftsman ground'), Piece(W, 4, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'grass_block')
        p.fill(3, 0, 0, 5, 0, 1, 'smooth_stone'), p.fill(9, 0, 18, 13, 0, 19, 'smooth_stone')
        house(p, 0, 4, x0, f, x1, b, wall, 'oak_planks', white, stone)
        p.ring(x0, 1, f, x1, 1, b, stone)
        p.fill(x0, 0, 2, x1, 0, 3, 'spruce_planks'), stairs(p, True, False)
        v, k = V(p, 'north', (x0, f, x1, b)), V(p, 'south', (x0, f, x1, b))
        v.face(['=============', '==_==.=ggggg=', '==_==.=ggggg=', '.............'], 3, 0, le)
        v.door(2, 0, 'i', 'dark_oak_door', open_=True)
        k.face(['.====...=====', '.=gg=...=V_V=', '.====...=V_V=', '.............'], 3, 0, le)
        k.door(10, 0, 'i', 'spruce_door', open_=True)
        # porch: tapered piers, railing, swing seat
        for x in (1, 6, 13):
            p.set(x, 1, 2, stone), p.set(x, 2, 2, stone + '_wall'), p.set(x, 3, 2, white)
        for x in (*range(7, 13), 2):
            p.set(x, 1, 2, RF + 'oak_lattice_fence')
        sofa(V(p, 'north', (7, 3, 12, 3)), 1, 0, 'o', 3, 'light_gray'), p.set(12, 1, 3, 'potted_azalea_bush'), p.set(3, 1, 3, RF + 'door_mat[facing=south]')
        p.set(6, 1, 0, RF + 'oak_mail_box[facing=south]')
        for x in (7, 8, 9, 10, 11, 12, 13):
            p.set(x, 1, 1, RF + 'oak_hedge')
        p.set(12, 1, 18, RF + 'black_grill[facing=north]')
        for side, spots in (('west', (6, 15)), ('east', (6, 13))):
            e = V(p, side)
            for u in spots:
                e.fill(u - 1, 1, 1, u + 1, 3, 1, white), e.set(u, 2, 1, GLASS)
        p.fill(5, 1, 5, 5, 3, 16, inner), p.fill(6, 1, 10, 12, 3, 10, inner), p.fill(2, 1, 14, 4, 3, 14, inner)
        w = V(p)
        w.door(5, 7, 'r', 'birch_door', open_=True), w.door(5, 12, 'r', 'birch_door', open_=True), w.door(4, 14, 'i', 'birch_door')
        entry = V(p, 'north', (2, 5, 4, 8))
        entry.put(0, 1, 0, 'spruce_fence'), entry.put(0, 2, 0, 'brown_wool'), entry.put(0, 1, 2, rf('oak_drawer', 'r', left='false', right='false', open='true')), entry.put(0, 2, 2, 'potted_fern')
        entry.sign(0, 2, 1, 'r', 'Truck is full.', 'Meet at the', 'reservoir. Dad'), ceiling(entry, 1, 1)
        living(V(p, 'north', (6, 5, 12, 9)), r, 'packing'), kitchen(V(p, 'east', (6, 11, 12, 16)), r)
        wet = V(p, 'south', (2, 15, 4, 16))
        tiles(wet), toilet(wet, 0, 0, 'r'), basin(wet, 0, 1, 'r'), wet.put(2, 1, 0, rf('light_freezer', 'l', open='false')), ceiling(wet, 1, 0)
        put(p, 11, 1, 9, 'spawner')
        return p

    def roof():
        r, p = rng('craftsman roof'), Piece(W, 14, D)
        p.fill(x0, 0, f, x1, 0, b, 'spruce_planks')
        stairs(p, False, True)
        p.fill(3, 1, 9, 3, 1, 12, 'spruce_fence')
        # porch roof and main roof in one sweep, ridge along the street
        gable(p, 0, x0, x1, 2, 19 - 1, roof_, wall, axis='x', over=0)
        for x in (0, W - 1):
            for i in range(9):
                p.set(x, i, 2 + i, f'{roof_}_stairs[facing=south,half=bottom]'), p.set(x, i, 18 - i, f'{roof_}_stairs[facing=north,half=bottom]')
        # dormer
        p.fill(5, 1, 4, 10, 5, 7, None), p.fill(5, 1, 8, 10, 5, 9, None)
        for x in range(5, 11):
            for z in range(4, 10):
                p.set(x, 0, z, 'spruce_planks')
        p.fill(5, 1, 4, 10, 4, 4, wall), p.fill(5, 1, 4, 5, 4, 8, wall), p.fill(10, 1, 4, 10, 4, 8, wall)
        V(p).face(['======', '=gggg=', '=gggg=', '======'], 4, 4, le, 5)
        for z in range(3, 9):
            for x in range(4, 12):
                p.set(x, 5, z, roof_ + '_slab[type=bottom]')
        p.fill(5, 5, 9, 10, 5, 9, roof_)
        for side in ('west', 'east'):
            e = V(p, side, (x0, 2, x1, 18))
            e.fill(6, 1, 0, 10, 4, 0, white), e.fill(7, 2, 0, 9, 3, 0, GLASS)
        # rooms under the roof
        under_roof(p, 5, 1, 5, 5, 7, 16, inner), under_roof(p, 5, 1, 11, 12, 8, 11, inner), under_roof(p, 2, 1, 14, 4, 5, 14, inner)
        w = V(p)
        w.door(5, 9, 'r', 'birch_door', open_=True), w.door(5, 13, 'r', 'birch_door')
        bedroom(V(p, 'north', (6, 5, 9, 10)), r, 'packing'), child(V(p, 'south', (6, 12, 12, 15)), r)
        p.fill(2, 1, 15, 4, 2, 15, 'spruce_planks')
        front = V(p, 'north', (2, 5, 4, 8))
        front.put(0, 1, 0, box(r)), front.put(1, 1, 0, box(r)), front.put(2, 1, 0, rf('oak_storage_cabinet', 'i', hinge='left', open='true'))
        p.fill(11, 4, 12, 11, 11, 12, stone)
        return p
    save('small_rosewood_craftsman', ground_(), (), roof(), category='residential', zones=['mid', 'edge'], weight=12, rubble=['minecraft:cobblestone', stone, 'minecraft:spruce_planks', roof_],
         variants=[{wall: wall}, {wall: con('blue')}, {wall: con('brown')}, {wall: con('yellow')}], **INFO)


def carts():
    """22 x 18 food cart yard: five trailers, a container bar with a deck, picnic tables under poles."""
    W, D = 22, 18
    r, p = rng('carts'), Piece(W, 9, D)
    p.fill(0, 0, 0, W - 1, 0, D - 1, lambda x, y, z: con('gray') if r.random() < .85 else 'smooth_stone')
    v = V(p)

    def cart(x, z, color, side, name, seed):
        """6 x 3 trailer whose hatch looks towards side (n or s)."""
        s = rng(seed)
        q = V(p, side, (x, z, x + 5, z + 3))
        q.fill(0, 1, 1, 5, 1, 3, 'smooth_stone_slab[type=top]')
        for u in (1, 4):
            q.set(u, 1, 1, con('black')), q.set(u, 1, 3, con('black'))
        q.fill(0, 2, 1, 5, 3, 3, con(color)), q.fill(1, 2, 2, 4, 3, 2, None), q.fill(1, 3, 1, 4, 3, 1, None), q.fill(1, 2, 1, 4, 2, 1, 'smooth_quartz_slab[type=top]')
        q.fill(0, 4, 1, 5, 4, 3, con('white') + '_slab[type=bottom]')
        for u in range(0, 6):
            q.set(u, 4, 0, (con(color) if u % 2 else con('white')) + '_slab[type=bottom]')
        q.set(1, 2, 2, rf('dark_stove', 'o', open='false')), q.set(4, 2, 2, rf('light_freezer', 'o', open='true')), q.set(2, 2, 2, rf('spruce_kitchen_sink', 'o'))
        q.set(4, 5, 2, IA + 'metal_vent')
        q.sign(5, 2, 0, 'o', *name), q.put(0, 1, 0, 'potted_azalea_bush' if s.random() < .5 else rf('recycle_bin', 'o', open='true'))
    cart(1, 13, 'red', 'north', ('DUMPLINGS', '6 for 9', 'cash only'), 'a')
    cart(8, 13, 'yellow', 'north', ('TACO TRAILER', 'sold out', 'sold out'), 'b')
    cart(15, 13, 'cyan', 'north', ('COFFEE', 'pay what', 'you can'), 'c')
    cart(1, 5, 'orange', 'south', ('CURRY CART', 'mild - hot -', 'sorry'), 'd')
    # container bar with stairs to a deck
    p.fill(13, 0, 1, 20, 0, 3, 'spruce_planks')
    p.ring(13, 1, 1, 20, 3, 3, IA + 'iron_sheetmetal'), p.fill(13, 4, 1, 20, 4, 3, 'spruce_planks')
    for x in range(14, 20):
        p.set(x, 2, 3, None), p.set(x, 3, 3, None), p.set(x, 1, 3, 'spruce_planks')
    p.set(13, 1, 2, None), p.set(13, 2, 2, None)
    bar = V(p, 'north', (14, 2, 19, 2))
    for u in range(1, 6):
        bar.put(u, 1, 0, r.choice((rf('light_freezer', 'i', open='false'), box(r, 'i'), books('i'))))
    for x in range(14, 20, 2):
        stool(v, x, 4, 'black')
    flight(p, 9, 2, 'east', 0, 4, 1, 'spruce_stairs')
    p.ring(13, 5, 1, 20, 5, 3, 'spruce_fence'), p.set(13, 5, 2, None)
    deck = V(p, 'north', (14, 2, 19, 2), 4)
    for u in (1, 4):
        table(deck, u, 0, 'spruce', r), chair(deck, u + 1, 0, 'l', 'spruce'), chair(deck, u - 1, 0, 'r', 'spruce')
    for x in (13, 20):
        p.fill(x, 5, 3, x, 7, 3, 'spruce_fence'), p.fill(x, 5, 1, x, 7, 1, 'spruce_fence')
    for x in range(13, 21):
        for z in (1, 2, 3):
            p.set(x, 8, z, ('white_wool', 'red_wool')[x // 2 % 2])
    # picnic tables, light poles
    for x, z in ((9, 7), (13, 7), (17, 7), (10, 10), (14, 10), (18, 10)):
        dining(v, x, z, r, True, 'spruce')
    for x in (8, 20):
        for z in (6, 11):
            p.fill(x, 1, z, x, 4, z, 'spruce_fence'), p.set(x, 5, z, 'redstone_lamp')
    for z in (6, 11):
        p.fill(9, 5, z, 19, 5, z, 'chain[axis=x]')
        for x in range(10, 19, 3):
            p.set(x, 4, z, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')
    # toilets and fence
    for z, c in ((1, 'blue'), (3, 'blue')):
        p.fill(1, 1, z, 3, 3, z + 1, None)
    p.fill(1, 1, 1, 6, 3, 3, con('blue')), p.fill(1, 4, 1, 6, 4, 3, con('white') + '_slab[type=bottom]')
    for x in (2, 5):
        p.fill(x, 1, 2, x, 3, 2, None), v.door(x, 3, 'o', 'birch_door', open_=x == 2), toilet(V(p, 'north', (x, 2, x, 2)), 0, 0, 'l')
    p.fill(0, 1, 17, W - 1, 1, 17, RF + 'spruce_lattice_fence')
    for z in range(0, 17):
        p.set(0, 1, z, RF + 'oak_hedge'), p.set(21, 1, z, RF + 'oak_hedge')
    for x in (0, 7, 21):
        p.set(x, 1, 0, 'spruce_planks'), p.set(x, 2, 0, 'potted_azalea_bush')
    v.put(20, 1, 12, 'chest[facing=west]'), put(p, 12, 1, 12, 'spawner')
    save('small_rosewood_carts', p, category='retail', zones=['core', 'mid', 'edge'], weight=6, max=2, rubble=['minecraft:spruce_planks', con('gray'), 'minecraft:cobblestone'], ruin=.5, **INFO)


for n, make in (('small_rosewood_loft', loft), ('small_rosewood_books', book_shop), ('small_rosewood_craftsman', craftsman), ('small_rosewood_carts', carts)):
    if wanted(n):
        make()
