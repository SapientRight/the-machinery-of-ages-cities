"""Vehicles, street clutter and park pieces for every settlement. Layer y = 0 stands on the ground."""
from kit import Part, building, rng

T, M, F, A = 'tfmg:', 'minecraft:', 'create_new_furnitures:', 'i_architecture:'
BLACK, GLASS, TYRE = T + 'black_concrete', M + 'black_stained_glass', M + 'black_concrete'
SHAPES = ('', '_slab', '_stairs', '_wall')


def paint(base, *colours):
    """Colour variants: swaps concrete, slabs, stairs and walls of one colour."""
    return [{f'{T}{base}_concrete{s}': f'{T}{c}_concrete{s}' for s in SHAPES} for c in (base,) + colours]


def st(block, facing, half='bottom'):
    return f'{block}_stairs[facing={facing},half={half}]'


def slab(block, kind='bottom'):
    return f'{block}_slab[type={kind}]'


# What the crates of a prop hold; everything else is left luggage.
LOOT = {'car_van': 'industrial', 'truck_lorry': 'retail', 'truck_tanker': 'industrial', 'street_checkpoint': 'police',
        'street_container': 'industrial', 'street_food_cart': 'retail', 'street_kiosk': 'retail'}


def prop(name, part, category, weight=10, **info):
    building('prop_' + name, part, category=category, loot=LOOT.get(name, 'residential'), tiers=['prop'], styles=['*'], zones=['core', 'mid', 'edge'], weight=weight, **info)


# ---------------------------------------------------------------- cars, front at x = 0

def chassis(p, body, wheels, z1=2):
    """Lower body with black wheels set into the sides."""
    p.fill(0, 0, 0, p.w - 1, 0, z1, body)
    for x in wheels:
        p.set(x, 0, 0, TYRE)
        p.set(x, 0, z1, TYRE)


def nose(p, c, *bonnet):
    """Grille, and a raised bonnet that hides the tops of the wheels."""
    p.set(0, 0, 1, BLACK)
    for x in (0,) + bonnet:
        for z in range(3):
            p.set(x, 1, z, slab(c))


def sedan(body='white', top=None, doors=None):
    """top is a row of three blocks across the roof."""
    c = f'{T}{body}_concrete'
    p = Part(6, 4 if top else 3, 3)
    chassis(p, c, (1, 4))
    nose(p, c, 1, 5)
    for z in range(3):
        p.set(2, 1, z, st(BLACK, 'east'))
        p.set(4, 1, z, st(BLACK, 'west'))
        for x in (2, 3, 4):
            p.set(x, 2, z, slab(c))
    for z in (0, 2):
        p.set(3, 1, z, GLASS)
    p.set(3, 1, 1, f'{F}chair[facing=west,color=black]')
    if doors:
        for x in (2, 3):
            for z in (0, 2):
                p.set(x, 0, z, doors)
    if top:
        for z, block in enumerate(top):
            if block:
                p.set(3, 2, z, slab(c, 'double'))
                p.set(3, 3, z, block)
    return p


def hatchback():
    c = T + 'red_concrete'
    p = Part(5, 3, 3)
    chassis(p, c, (1, 3))
    nose(p, c)
    for z in range(3):
        p.set(1, 1, z, st(BLACK, 'east'))
        for x in (1, 2, 3, 4):
            p.set(x, 2, z, slab(c))
        p.set(4, 1, z, c if z != 1 else GLASS)
    for x in (2, 3):
        p.set(x, 1, 0, GLASS)
        p.set(x, 1, 2, GLASS)
    p.set(2, 1, 1, f'{F}chair[facing=west,color=gray]')
    p.set(3, 1, 1, f'{F}cardboard_crate[facing=south]')
    return p


def van():
    c = T + 'white_concrete'
    p = Part(6, 3, 3)
    chassis(p, c, (1, 4))
    for z in range(3):
        p.set(1, 1, z, st(BLACK, 'east'))
        for x in range(1, 6):
            p.set(x, 2, z, slab(c))
    nose(p, c)
    for x in range(2, 6):
        for z in (0, 2):
            p.set(x, 1, z, GLASS if x == 2 else c)
    p.set(2, 1, 1, f'{F}chair[facing=west,color=black]')
    p.set(4, 1, 1, M + 'barrel[facing=up]')
    return p


def pickup():
    c = T + 'blue_concrete'
    p = Part(6, 3, 3)
    chassis(p, c, (1, 4))
    for z in range(3):
        p.set(1, 1, z, st(BLACK, 'east'))
        p.set(1, 2, z, slab(c))
        p.set(2, 2, z, slab(c))
    nose(p, c)
    p.set(2, 1, 0, GLASS)
    p.set(2, 1, 2, GLASS)
    p.set(2, 1, 1, f'{F}chair[facing=west,color=brown]')
    for x in (3, 4, 5):
        p.set(x, 0, 1, slab(BLACK))
        for z in (0, 2):
            p.set(x, 1, z, slab(c))
    p.set(5, 0, 1, c)
    p.set(5, 1, 1, slab(c))
    p.set(4, 1, 1, f'{F}wooden_crate[facing=south]')
    return p


def burnt():
    r, p = rng('burnt'), Part(6, 3, 3)
    skin = [T + 'asphalt', A + 'rusted_metal_plate_block', BLACK]
    p.fill(0, 0, 0, 5, 0, 2, lambda x, y, z: r.choice(skin))
    for x, z in ((1, 0), (4, 2), (4, 0)):
        p.set(x, 0, z, slab(T + 'asphalt'))
    for z in range(3):
        p.set(0, 0, z, st(T + 'asphalt', 'east'))
        p.set(3, 2, z, slab(T + 'asphalt'))
    p.set(2, 1, 0, st(T + 'asphalt', 'east'))
    p.set(4, 1, 2, st(T + 'asphalt', 'west'))
    p.set(3, 1, 0, M + 'iron_bars')
    p.set(3, 1, 2, M + 'iron_bars')
    p.set(1, 0, 1, M + 'coarse_dirt')
    return p


def cars():
    prop('car_sedan', sedan(), 'car', 16, variants=paint('white', 'gray', 'blue', 'red', 'cyan', 'light_gray', 'brown'))
    prop('car_hatchback', hatchback(), 'car', 14, variants=paint('red', 'light_blue', 'lime', 'orange', 'white', 'gray', 'green'))
    prop('car_pickup', pickup(), 'car', 10, variants=paint('blue', 'red', 'gray', 'white', 'brown', 'green'))
    prop('car_van', van(), 'car', 9, variants=paint('white', 'gray', 'blue', 'yellow', 'brown'))
    prop('car_taxi', sedan('yellow', (None, M + 'white_carpet', None)), 'car', 9)
    prop('car_police', sedan('white', (M + 'red_carpet', M + 'light_gray_carpet', M + 'blue_carpet'), T + 'gray_concrete'), 'car', 5,
         variants=[{T + 'gray_concrete': M + 'black_concrete'}, {T + 'gray_concrete': T + 'blue_concrete'}])
    prop('car_burnt', burnt(), 'car', 9)


# ---------------------------------------------------------------- trucks, front at x = 0

def bus():
    c, p = T + 'red_concrete', Part(12, 4, 4)
    chassis(p, c, (2, 9), 3)
    p.fill(1, 0, 1, 10, 0, 2, T + 'gray_concrete')
    for x in range(12):
        for z in (0, 3):
            p.fill(x, 1, z, x, 2, z, GLASS if x % 3 else c)
        for z in range(4):
            p.set(x, 3, z, slab(c))
    p.fill(0, 1, 1, 0, 2, 2, GLASS)
    p.fill(11, 1, 1, 11, 1, 2, c)
    p.fill(11, 2, 1, 11, 2, 2, GLASS)
    for z in (0, 3):
        p.set(0, 0, z, T + 'light_gray_concrete')
    for x in (1, 7):
        p.fill(x, 1, 0, x, 2, 0, None)
        p.set(x, 0, 0, st(T + 'gray_concrete', 'south'))
    p.set(1, 1, 2, f'{F}chair[facing=west,color=black]')
    for x in (3, 4, 5, 6, 8, 9, 10):
        p.set(x, 1, 2, f'{F}train_bench[facing=west,color=blue]')
    p.set(9, 1, 1, f'{F}train_bench[facing=west,color=blue]')
    p.set(4, 1, 1, f'{F}cardboard_crate[facing=west]')
    p.set(10, 1, 1, M + 'barrel[facing=up]')
    p.fill(4, 3, 1, 6, 3, 2, slab(T + 'light_gray_concrete', 'double'))
    return p


def cab(p, c, z1=3):
    p.fill(0, 0, 0, 2, 0, z1, c)
    for z in (0, z1):
        p.set(1, 0, z, TYRE)
        p.fill(1, 1, z, 1, 2, z, GLASS)
        p.fill(2, 1, z, 2, 2, z, c)
    for z in range(z1 + 1):
        p.set(0, 1, z, c)
        p.set(0, 2, z, st(BLACK, 'east'))
        p.set(1, 3, z, slab(c))
        p.set(2, 3, z, slab(c))
    for z in range(1, z1):
        p.fill(2, 1, z, 2, 2, z, c)
        p.set(1, 1, z, f'{F}chair[facing=west,color=black]')
        p.set(0, 0, z, T + 'gray_concrete')


def flatbed(p):
    cab(p, T + 'orange_concrete')
    p.fill(3, 0, 0, 11, 0, 3, T + 'gray_concrete')
    for x in (5, 9, 10):
        p.set(x, 0, 0, TYRE)
        p.set(x, 0, 3, TYRE)


def lorry():
    box, p = T + 'white_concrete', Part(12, 5, 4)
    flatbed(p)
    p.fill(4, 1, 0, 11, 3, 0, box)
    p.fill(4, 1, 3, 11, 3, 3, box)
    p.fill(4, 1, 1, 4, 3, 2, box)
    p.fill(4, 4, 0, 11, 4, 3, slab(box))
    for z in (0, 3):
        p.fill(6, 2, z, 9, 2, z, T + 'orange_concrete')
        for x in (4, 11):
            p.fill(x, 1, z, x, 3, z, T + 'light_gray_concrete')
    p.set(5, 1, 1, M + 'barrel[facing=up]')
    p.set(5, 1, 2, f'{F}cardboard_crate[facing=south]')
    p.set(5, 2, 2, f'{F}cardboard_crate[facing=west]')
    p.set(8, 1, 2, f'{F}wooden_crate[facing=west]')
    return p


def tanker():
    tank, p = T + 'light_gray_concrete', Part(12, 5, 4)
    flatbed(p)
    p.fill(4, 1, 0, 11, 3, 3, tank)
    for x in range(4, 12):
        for z, f in ((0, 'south'), (3, 'north')):
            p.set(x, 1, z, st(tank, f, 'top'))
            p.set(x, 3, z, st(tank, f))
    for x in (4, 8, 11):
        p.fill(x, 2, 0, x, 2, 3, T + 'orange_concrete')
    p.fill(5, 2, 1, 10, 2, 2, M + 'air')
    for x in (6, 9):
        p.set(x, 4, 1, slab(T + 'orange_concrete'))
        p.set(x, 4, 2, slab(T + 'orange_concrete'))
    p.set(11, 2, 1, M + 'iron_bars')
    return p


def trucks():
    prop('truck_bus', bus(), 'truck', 12, variants=paint('red', 'blue', 'green', 'white', 'orange'))
    prop('truck_lorry', lorry(), 'truck', 12, variants=paint('orange', 'red', 'green', 'blue'))
    prop('truck_tanker', tanker(), 'truck', 6, variants=paint('orange', 'red', 'blue'))


# ---------------------------------------------------------------- street

def bus_stop():
    p = Part(4, 4, 2)
    p.fill(0, 0, 1, 3, 2, 1, M + 'light_gray_stained_glass_pane')
    for x in (0, 3):
        p.fill(x, 0, 1, x, 2, 1, T + 'gray_concrete_wall')
    p.fill(0, 3, 0, 3, 3, 1, slab(T + 'gray_concrete'))
    p.set(1, 0, 0, f'{F}train_bench[facing=north,color=gray,connected_left=false,connected_right=true]')
    p.set(2, 0, 0, f'{F}train_bench[facing=north,color=gray,connected_left=true,connected_right=false]')
    p.fill(3, 0, 0, 3, 2, 0, T + 'blue_concrete_wall')
    p.set(0, 0, 0, f'{F}cardboard_crate[facing=west]')
    return p


def dumpsters():
    c, p = T + 'green_concrete', Part(4, 2, 2)
    p.fill(0, 0, 0, 1, 0, 1, c)
    p.fill(0, 1, 0, 1, 1, 1, slab(BLACK))
    p.set(0, 0, 0, M + 'barrel[facing=up]')
    p.set(0, 1, 0, None)
    p.set(3, 0, 0, BLACK)
    p.set(3, 1, 0, slab(BLACK))
    p.set(3, 0, 1, f'{F}cardboard_crate[facing=west]')
    p.set(2, 0, 1, M + 'black_wool')
    return p


def kiosk():
    c, p = T + 'green_concrete', Part(4, 4, 3)
    p.fill(0, 0, 2, 3, 2, 2, c)
    for x in (0, 3):
        p.fill(x, 0, 1, x, 2, 1, c)
    p.set(1, 0, 1, M + 'chest[facing=north]')
    p.set(1, 1, 2, M + 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_2_occupied=true,slot_4_occupied=true]')
    p.set(2, 1, 2, M + 'chiseled_bookshelf[facing=north,slot_1_occupied=true,slot_2_occupied=true]')
    for x in range(4):
        p.set(x, 0, 0, f'{F}stepped_stall[facing=north,connected_left={str(x < 3).lower()},connected_right={str(x > 0).lower()}]')
        p.set(x, 3, 0, slab(T + ('white' if x % 2 else 'green') + '_concrete'))
        p.fill(x, 3, 1, x, 3, 2, slab(c))
    p.set(2, 0, 0, None)
    return p


def barricades():
    p = Part(4, 2, 2)
    c = T + 'light_gray_concrete'
    for x in range(4):
        p.set(x, 0, 0, c)
        if x != 2:
            p.set(x, 1, 0, slab(T + ('red' if x % 2 else 'white') + '_concrete'))
    p.set(1, 0, 1, M + 'orange_candle[candles=1]')
    p.set(3, 0, 1, slab(c))
    return p


def checkpoint():
    p = Part(4, 4, 4)
    bag, cloth = M + 'packed_mud', M + 'green_wool'
    for x in (0, 1, 3):
        p.set(x, 0, 0, bag)
        p.set(x, 1, 0, slab(M + 'mud_brick'))
    p.set(0, 0, 1, bag)
    for x, z in ((0, 1), (3, 1), (0, 3), (3, 3)):
        p.fill(x, 1 if (x, z) == (0, 1) else 0, z, x, 2, z, M + 'dark_oak_fence')
    p.fill(0, 3, 1, 3, 3, 3, cloth)
    p.fill(1, 0, 3, 2, 2, 3, cloth)
    p.set(1, 0, 2, M + 'chest[facing=north]')
    p.set(3, 0, 2, f'{F}wooden_crate[facing=west]')
    p.set(3, 1, 2, M + 'green_candle')
    return p


def traffic_light():
    p = Part(4, 6, 2)
    pole = T + 'gray_concrete_wall'
    p.set(0, 0, 1, T + 'gray_concrete')
    p.fill(0, 1, 1, 0, 5, 1, pole)
    p.fill(1, 5, 1, 2, 5, 1, pole)
    for y, c in ((4, 'red'), (3, 'yellow'), (2, 'green')):
        p.set(2, y, 1, BLACK)
        if c != 'green':
            p.set(2, y, 0, f'{M}{c}_stained_glass_pane[east=true,west=true]')
    p.set(3, 0, 0, slab(BLACK))
    p.set(1, 0, 0, M + 'red_carpet')
    return p


def signal_down():
    """A signal post that a lorry has knocked over."""
    p = Part(4, 2, 2)
    p.set(0, 0, 1, T + 'gray_concrete')
    p.set(0, 1, 1, M + 'iron_bars')
    for x, c in ((1, 'red'), (2, 'yellow'), (3, 'green')):
        p.set(x, 0, 0, f'{T}{c}_concrete')
        p.set(x, 0, 1, slab(BLACK))
    return p


def food_cart():
    p = Part(4, 4, 3)
    p.fill(0, 0, 1, 2, 0, 1, T + 'white_concrete')
    for x in (0, 2):
        p.set(x, 0, 2, TYRE)
        p.set(x, 0, 0, TYRE)
    p.set(0, 1, 1, M + 'campfire[lit=false,facing=north]')
    p.fill(1, 1, 1, 1, 2, 1, M + 'spruce_fence')
    p.set(2, 1, 1, M + 'white_candle[candles=3]')
    p.set(3, 0, 1, M + 'iron_bars')
    for x in range(3):
        for z in range(3):
            p.set(x, 3, z, M + ('red' if (x + z) % 2 else 'white') + '_wool')
    p.set(3, 0, 2, M + 'barrel[facing=up]')
    return p


def phone_booth():
    p, c = Part(2, 4, 2), T + 'blue_concrete'
    p.fill(1, 0, 0, 1, 2, 0, M + 'light_gray_stained_glass_pane')
    p.fill(0, 0, 1, 0, 2, 1, M + 'light_gray_stained_glass_pane')
    p.fill(1, 0, 1, 1, 2, 1, c)
    p.fill(0, 3, 0, 1, 3, 1, slab(c))
    return p


def gantry():
    """Road sign on two posts, high enough to walk under."""
    p = Part(4, 7, 2)
    for x in (0, 3):
        p.fill(x, 1, 1, x, 6, 1, T + 'gray_concrete_wall')
        p.set(x, 0, 1, T + 'gray_concrete')
    p.fill(0, 4, 0, 3, 6, 0, T + 'green_concrete')
    p.fill(1, 5, 1, 2, 5, 1, T + 'gray_concrete_wall')
    for x, y in ((1, 4), (2, 4), (3, 4), (0, 6), (1, 6)):
        p.set(x, y, 0, T + 'white_concrete')
    return p


def container():
    """Shipping container, one end open."""
    c, p = T + 'red_concrete', Part(4, 3, 3)
    p.fill(0, 0, 0, 3, 2, 2, c)
    for x in (1, 3):
        for z in (0, 2):
            p.fill(x, 0, z, x, 1, z, T + 'brown_concrete')
    p.fill(0, 0, 1, 2, 1, 1, M + 'air')
    p.fill(0, 2, 0, 3, 2, 2, slab(c))
    p.set(2, 0, 1, M + 'barrel[facing=up]')
    return p


def news_boxes():
    p = Part(3, 1, 1)
    for x, c in enumerate(('red', 'blue', 'yellow')):
        p.set(x, 0, 0, f'{T}{c}_concrete_slab[type=double]')
    return p


def luggage():
    """Dropped while running for the last bus."""
    p = Part(3, 2, 3)
    p.set(0, 0, 1, M + 'barrel[facing=north]')
    p.set(1, 0, 2, f'{F}cardboard_crate[facing=west]')
    p.set(1, 1, 2, M + 'red_carpet')
    p.set(2, 0, 0, M + 'brown_wool')
    p.set(1, 0, 0, M + 'gray_carpet')
    p.set(2, 0, 2, f'{F}pouf[facing=south,color=pink]')
    return p


def street():
    prop('street_bus_stop', bus_stop(), 'street', 9)
    prop('street_dumpsters', dumpsters(), 'street', 12, variants=paint('green', 'blue', 'gray'))
    prop('street_kiosk', kiosk(), 'street', 7, variants=paint('green', 'red', 'blue'))
    prop('street_barricades', barricades(), 'street', 10)
    prop('street_checkpoint', checkpoint(), 'street', 4)
    prop('street_traffic_light', traffic_light(), 'street', 9)
    prop('street_signal_down', signal_down(), 'street', 5)
    prop('street_food_cart', food_cart(), 'street', 6,
         variants=[{}, {M + 'red_wool': M + 'blue_wool'}, {M + 'red_wool': M + 'green_wool'}])
    prop('street_phone_booth', phone_booth(), 'street', 6, variants=paint('blue', 'red', 'gray'))
    prop('street_gantry', gantry(), 'street', 4, variants=paint('green', 'blue'))
    prop('street_container', container(), 'street', 5, variants=paint('red', 'blue', 'green', 'orange', 'white'))
    prop('street_news_boxes', news_boxes(), 'street', 6)
    prop('street_luggage', luggage(), 'street', 6)


# ---------------------------------------------------------------- park

def playground():
    p = Part(12, 6, 10)
    p.fill(0, 0, 0, 11, 0, 9, lambda x, y, z: M + ('orange' if (x // 2 + z // 2) % 3 else 'light_blue') + '_carpet')
    for x in (1, 4):
        for z in (1, 4):
            p.fill(x, 0, z, x, 4, z, M + 'spruce_log')
    for x in range(1, 5):
        for z in range(1, 5):
            if p.get(x, 2, z) is None:
                p.set(x, 2, z, slab(M + 'spruce', 'top'))
            p.set(x, 5, z, slab(T + 'red_concrete'))
    for x in (2, 3):
        for z in (1, 4):
            p.set(x, 3, z, M + 'spruce_fence')
    p.set(1, 3, 2, M + 'spruce_fence')
    for y in (0, 1, 2):
        p.set(1, y, 3, M + 'spruce_planks')
        p.set(0, y, 3, M + 'ladder[facing=west]')
    for z in (2, 3):
        p.set(5, 2, z, st(T + 'yellow_concrete', 'west'))
        p.set(6, 1, z, st(T + 'yellow_concrete', 'west'))
        p.set(7, 0, z, st(T + 'yellow_concrete', 'west'))
        p.set(5, 1, z, st(T + 'yellow_concrete', 'east', 'top'))
        p.set(6, 0, z, st(T + 'yellow_concrete', 'east', 'top'))
    for x in (5, 11):
        p.fill(x, 0, 7, x, 3, 7, T + 'blue_concrete_wall')
    p.fill(5, 4, 7, 11, 4, 7, slab(T + 'blue_concrete'))
    for x in (7, 9):
        p.fill(x, 1, 7, x, 3, 7, M + 'chain[axis=y]')
        p.set(x, 0, 7, slab(M + 'dark_oak', 'top'))
    p.set(9, 0, 3, T + 'gray_concrete')
    p.set(9, 1, 3, slab(T + 'red_concrete'))
    p.set(10, 1, 3, slab(T + 'red_concrete'))
    p.set(8, 0, 3, slab(T + 'red_concrete', 'top'))
    for x in (1, 2, 3):
        p.set(x, 0, 9, st(M + 'spruce', 'south'))
    p.set(4, 0, 9, M + 'barrel[facing=up]')
    p.set(3, 0, 8, f'{F}pouf[facing=south,color=pink]')
    return p


def fountain():
    """Dry basin with leaves in it."""
    r, p = rng('fountain'), Part(11, 4, 11)
    stone, rim = T + 'light_gray_concrete', M + 'smooth_stone'
    for x in range(11):
        for z in range(11):
            d = ((x - 5) ** 2 + (z - 5) ** 2) ** .5
            if 4.4 < d <= 5.6:
                p.set(x, 0, z, slab(rim, 'double') if d < 5.05 else slab(rim))
            elif d <= 4.4 and r.random() < .35:
                p.set(x, 0, z, M + r.choice(['moss_carpet', 'green_carpet', 'moss_carpet', 'brown_carpet']))
    p.fill(4, 0, 4, 6, 0, 6, stone)
    p.set(5, 1, 5, stone + '_wall')
    for x in (4, 5, 6):
        for z in (4, 5, 6):
            p.set(x, 2, z, slab(stone, 'top'))
    p.set(5, 2, 5, stone)
    p.set(5, 3, 5, stone + '_wall')
    return p


def benches():
    p = Part(7, 2, 5)
    p.fill(2, 0, 1, 4, 0, 3, T + 'light_gray_concrete')
    p.set(3, 0, 2, M + 'dirt')
    for x in (2, 3, 4):
        p.set(x, 1, 2, M + 'oak_leaves[persistent=true]')
        p.set(x, 0, 0, st(M + 'spruce', 'south'))
        p.set(x, 0, 4, st(M + 'spruce', 'north'))
    p.set(0, 0, 0, M + 'cauldron')
    p.set(6, 0, 4, M + 'barrel[facing=up]')
    p.set(6, 0, 1, T + 'gray_concrete_wall')
    p.set(6, 1, 1, M + 'redstone_lamp')
    return p


def pavilion():
    """Open shelter with a skylight and a picnic table."""
    p = Part(9, 6, 9)
    white, roof = T + 'white_concrete', T + 'gray_concrete'
    p.fill(1, 0, 1, 7, 0, 7, slab(M + 'smooth_stone'))
    p.fill(2, 0, 2, 6, 0, 6, M + 'smooth_stone')
    for x in (1, 7):
        for z in (1, 7):
            p.fill(x, 0, z, x, 3, z, white)
    p.fill(0, 4, 0, 8, 4, 8, slab(roof))
    p.fill(2, 4, 2, 6, 4, 6, None)
    for x in range(2, 7):
        p.set(x, 4, 2, slab(roof, 'double'))
        p.set(x, 4, 6, slab(roof, 'double'))
        p.set(x, 5, 2, st(roof, 'south'))
        p.set(x, 5, 6, st(roof, 'north'))
    for z in range(3, 6):
        for x, f in ((2, 'east'), (6, 'west')):
            p.set(x, 4, z, slab(roof, 'double'))
            p.set(x, 5, z, st(roof, f))
        for x in (3, 4, 5):
            p.set(x, 5, z, M + 'light_gray_stained_glass')
    p.set(4, 1, 4, F + 'oak_table[legs=iron]')
    p.set(3, 1, 4, f'{F}chair[facing=east,color=green]')
    p.set(5, 1, 4, f'{F}chair[facing=west,color=green]')
    p.set(2, 1, 6, M + 'barrel[facing=up]')
    p.set(6, 1, 6, f'{F}cardboard_crate[facing=west]')
    return p


def court():
    """Half worn basketball court."""
    p = Part(12, 6, 9)
    for x in range(12):
        for z in range(9):
            on = x in (0, 11) or z in (0, 8) or x in (5, 6) and z == 4 or z in (3, 5) and (x < 4 or x > 7) or x in (3, 8) and 3 <= z <= 5
            p.set(x, 0, z, M + ('white' if on else 'orange') + '_carpet')
    for x, dx, f in ((0, 1, 'east'), (11, -1, 'west')):
        p.fill(x, 0, 4, x, 3, 4, T + 'gray_concrete_wall')
        p.fill(x, 4, 3, x, 5, 5, T + 'white_concrete')
        p.set(x + dx, 4, 4, f'{M}iron_trapdoor[facing={f},half=bottom,open=false]')
    return p


def park():
    prop('park_playground', playground(), 'park', 8)
    prop('park_fountain', fountain(), 'park', 8)
    prop('park_benches', benches(), 'park', 14)
    prop('park_pavilion', pavilion(), 'park', 6)
    prop('park_court', court(), 'park', 8)


def main():
    cars()
    trucks()
    street()
    park()


if __name__ == '__main__':
    main()
