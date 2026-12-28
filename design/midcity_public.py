"""Rooms of public buildings: school, hospital, police, fire station. Same conventions as midcity_rooms."""
from midcity_lib import *
from midcity_rooms import *


# ---------------------------------------------------------------- school

def blackboard(v, w0, w1):
    """Board on the wall at the left end of the room (the cell before u = 0)."""
    for w in range(w0, w1 + 1):
        v.set(-1, 2, w, 'black_concrete')


def classroom(kind='normal'):
    def room(v, r):
        U, N = v.U, v.N
        for u in (2, 6):
            ceiling(v, u, N // 2)
        if kind == 'shelter':
            boarded(v, r, 0, U - 1)
            for u in range(1, U - 1, 2):
                bed(v, u, 2, 'o', r.choice(SOFT))
            for u in range(3, U, 2):
                v.put(u, 1, 4, RF + 'oak_table')
                v.put(u, 2, 4, rf('oak_chair', 'i', tucked='false'))
            v.put(U - 1, 1, N - 1, 'campfire[lit=false]'), v.put(0, 1, 2, 'cauldron')
            v.sign(3, 2, N - 1, 'o', 'Room 4: 11 kids', '3 teachers', 'Bus never came')
            return
        blackboard(v, 1, N - 3)
        if v.put(1, 1, 2, rf('spruce_desk', 'l', left='false', right='false')):
            v.put(1, 2, 2, r.choice(('white_carpet', 'potted_fern', RF + 'plate')))
        chair(v, 0, 2, 'r', 'spruce')
        c = r.choice(('oak', 'birch'))
        for u in range(3, U - 1, 2):
            for w in range(1, N - 1, 2):
                if r.random() < .93 and v.put(u, 1, w, rf(f'{c}_desk', 'r', left='false', right='false')):
                    if r.random() < .5:
                        v.put(u, 2, w, r.choice(('white_carpet', 'white_carpet', 'stone_button[face=floor]')))
                    chair(v, u + 1, w, 'l', c, r.random() < .5)
        for u in range(U - 3, U):
            v.put(u, 1, N - 1, r.choice((books('o'), 'bookshelf')))
        v.sign(3, 2, N - 1, 'o', *r.choice((('Homework:', 'write to a', 'friend'), ('Trip to the lake', 'POSTPONED'), ('School closed', 'until Monday'))))
    return room


def science(v, r):
    U, N = v.U, v.N
    blackboard(v, 1, N - 3), ceiling(v, 2, 3), ceiling(v, 6, 3), tiles(v, 'polished_andesite')
    for w in (1, 4):
        for u in range(2, U - 1):
            v.put(u, 1, w, rf('light_gray_kitchen_sink' if u % 3 == 0 else 'light_gray_kitchen_drawer', 'i', **({} if u % 3 == 0 else {'open': 'false'})))
            if u % 2:
                v.put(u, 2, w, r.choice(('flower_pot', 'potted_cactus', 'candle', RF + 'oak_storage_jar[facing=north]')))
            else:
                stool(v, u, w + 1, 'black')
    for w in range(N - 1):
        wardrobe(v, U - 1, w, 'l', 'birch', r.random() < .3)


def library(v, r):
    U, N = v.U, v.N
    ceiling(v, 2, 3), ceiling(v, 6, 3)
    for u in range(3, U, 2):
        for w in range(N - 4, N - 1):
            v.put(u, 1, w, r.choice(('bookshelf', books('l')))), v.put(u, 2, w, books('l'))
    for w in range(N):
        v.put(U - 1, 1, w, books('l')), v.put(U - 1, 2, w, books('l') if r.random() < .8 else 'potted_fern')
    dining(v, 2, 1, r, True, 'oak'), recliner(v, 5, 0, 'i', 'red'), recliner(v, 6, 1, 'l', 'cyan')
    carpet(v, 4, 0, 6, 2, 'green')


def canteen(v, r):
    U, N = v.U, v.N
    tiles(v, IA + 'ceramic_tiles'), ceiling(v, 2, 3), ceiling(v, 6, 3)
    for w in (1, 4):
        for u in range(2, U - 1):
            if table(v, u, w, 'birch', r if r.random() < .6 else None):
                chair(v, u, w - 1, 'i', 'birch', True), chair(v, u, w + 1, 'o', 'birch', r.random() < .5)
    v.put(U - 1, 1, 0, rf('recycle_bin', 'l', open='true'))


def food_counter(v, r):
    """Kitchen behind the canteen; also fits the small corner beside the stairs."""
    tiles(v, 'polished_andesite'), ceiling(v, v.U // 2, 1)
    worktop(v, 0, 0, min(5, v.U), 'i', r, 'light_gray', 'dark'), v.put(0, 1, v.N - 1, 'barrel[facing=up]')


def staff_room(v, r):
    U, N = v.U, v.N
    ceiling(v, 2, 3), ceiling(v, 6, 3)
    dining(v, 2, 1, r, True, 'oak'), sofa(v, U - 1, 0, 'l', 3, 'green'), v.put(U - 3, 1, 1, CNF + 'oak_coffee_table')
    worktop(v, max(3, U - 4), N - 1, min(4, U - 3), 'o', r, 'oak'), v.put(0, 1, N - 3, books('r')), v.put(0, 2, N - 3, 'potted_fern')
    v.sign(2, 2, N - 1, 'o', 'Rota', 'gate: Hill, Reyes', 'roof: Okada')


def store(v, r):
    """Small store beside the stairs."""
    ceiling(v, v.U // 2, 1)
    for u in range(v.U):
        if v.put(u, 1, 0, r.choice((box(r, 'i'), rf('spruce_storage_cabinet', 'i', hinge='left', open='false')))) and r.random() < .6:
            v.put(u, 2, 0, box(r, 'i'))
    v.put(0, 1, v.N - 1, 'composter')


def washroom(v, r):
    """Toilets in the corner beside the stairs: stalls at the window, basins at the stair wall."""
    tiles(v), ceiling(v, v.U // 2, v.N // 2)
    for u in range(0, v.U, 2):
        toilet(v, u, 0, 'i')
        if u + 1 < v.U and v.put(u + 1, 1, 0, 'birch_planks'):
            v.put(u + 1, 2, 0, 'birch_planks')
    if v.N > 2:
        for u in range(0, v.U - 1, 2):
            basin(v, u, v.N - 1, 'o')


# ---------------------------------------------------------------- hospital

def drip(v, u, w):
    if v.put(u, 1, w, 'iron_bars'):
        v.put(u, 2, w, 'white_stained_glass')


def ward(kind='normal'):
    def room(v, r):
        U, N = v.U, v.N
        tiles(v, 'polished_diorite'), ceiling(v, U // 2, 2), ceiling(v, U // 2, N - 2)
        color = 'light_blue' if kind != 'child' else 'yellow'
        for w in range(0, N - 1, 3):
            for head, foot, to in ((0, 1, 'l'), (U - 1, U - 2, 'r')):
                if not v.free(head, 1, w):
                    continue
                bed(v, foot, w, to, 'white' if r.random() < .8 else color)
                if w + 1 < N - 1 and v.put(head, 1, w + 1, rf('birch_drawer', BACK[to], left='false', right='false', open=str(r.random() < .3).lower())):
                    v.put(head, 2, w + 1, r.choice(('potted_dandelion', RF + 'plate', 'white_candle')))
        for w in range(2, N - 2, 3):
            v.put(2, 1, w, f'{color}_stained_glass_pane'), v.put(2, 2, w, f'{color}_stained_glass_pane')
        drip(v, U - 3, 0)
        if kind == 'child':
            carpet(v, 3, 1, 4, 3, 'yellow', 'light_blue'), v.put(3, 1, 0, 'red_wool')
        elif kind == 'camp':
            boxes(v, 3, 2, r, 2), v.put(4, 1, 3, 'white_candle[candles=3]')
            v.sign(3, 2, N - 1, 'o', 'Quarantine', 'Bitten: bed 1-3', 'Ask before', 'you sleep here')
    return room


def operating(v, r):
    U, N = v.U, v.N
    tiles(v, IA + 'ceramic_tiles')
    m = U // 2
    bed(v, m, 3, 'o', 'white')
    for u in (m - 1, m, m + 1):
        v.put(u, 3, 2, 'redstone_lamp')
    drip(v, m + 2, 2)
    v.put(m - 2, 1, 2, 'smooth_quartz_slab[type=top]'), v.put(m - 2, 1, 3, 'smooth_quartz_slab[type=top]'), v.put(m - 2, 2, 2, RF + 'plate')
    desk(v, U - 2, 0, 'i', r, 'birch', 'light_blue')
    for w in range(1, N - 1):
        wardrobe(v, 0, w, 'r', 'birch', r.random() < .3)
    basin(v, U - 1, N - 1, 'o'), basin(v, U - 2, N - 1, 'o')
    carpet(v, m, 4, m + 1, 4, 'red')


def xray(v, r):
    """Imaging room with a glazed control booth."""
    U, N = v.U, v.N
    tiles(v, 'polished_andesite'), ceiling(v, U // 2, 1)
    bed(v, U - 3, 1, 'r', 'white')
    for w in (0, 2):
        v.put(U - 2, 1, w, 'smooth_quartz'), v.put(U - 2, 2, w, 'smooth_quartz')
    v.put(U - 2, 3, 1, 'smooth_quartz'), v.put(U - 2, 3, 0, 'smooth_quartz'), v.put(U - 2, 3, 2, 'smooth_quartz')
    w = N - 3
    for u in range(3, U):
        v.put(u, 1, w, con('light_gray')), v.put(u, 2, w, 'light_gray_stained_glass'), v.put(u, 3, w, con('light_gray'))
    desk(v, U - 3, w + 1, 'i', r, 'birch', 'gray')
    cabinets(v, r, 0, 0, 0, 'i')


def doctor(v, r):
    U, N = v.U, v.N
    ceiling(v, U // 2, N // 2)
    desk(v, U - 3, 1, 'o', r, 'birch', 'black'), chair(v, U - 3, 2, 'o', 'birch')
    bed(v, 1, 1, 'l', 'white'), basin(v, 0, 3, 'r'), cabinets(v, r, 0, 1, 0, 'i')
    wardrobe(v, U - 1, N - 1, 'o', 'birch', True), wardrobe(v, U - 2, N - 1, 'o', 'birch')
    v.put(U - 1, 1, 0, 'potted_azalea_bush'), v.sign(3, 2, N - 1, 'o', *r.choice((('Dr. Okada', 'gone home'), ('Fever + bite?', 'Do NOT admit'), ('Vaccine: none', 'Do not ask'))))


def waiting(v, r, counter_block='smooth_quartz', note=('Triage outside', 'Take a number', 'Now: 412')):
    """Reception and waiting area, open to the corridor."""
    U, N = v.U, v.N
    ceiling(v, 2, 2), ceiling(v, U - 2, 2)
    for u in range(3, U - 1):
        v.p.set(*v.at(u, 1, N), None), v.p.set(*v.at(u, 2, N), None)
    for w in range(1, N - 1):
        v.put(U - 3, 1, w, counter_block)
    v.put(U - 3, 2, 2, rf('computer', 'r', powered='false')), swivel(v, U - 2, 2, 'l', 'black')
    cabinets(v, r, U - 2, U - 1, 0, 'i')
    for w in range(1, N - 1):
        if w % 3:
            chair(v, 0, w, 'r', 'birch')
    v.put(0, 1, 0, 'potted_azalea_bush'), v.put(0, 1, 3, 'potted_fern')
    v.sign(U - 1, 2, 3, 'l', *note)


def nurses(v, r):
    U, N = v.U, v.N
    ceiling(v, 2, 2), ceiling(v, U - 2, 2)
    desk(v, 2, 2, 'o', r, 'birch', 'light_blue'), desk(v, 5, 2, 'o', r, 'birch', 'light_blue') if U > 7 else None
    worktop(v, max(3, U - 4), N - 1, min(4, U - 3), 'o', r, 'white')
    for w in range(0, N - 2):
        wardrobe(v, U - 1, w, 'l', 'birch', r.random() < .3)
    v.put(0, 1, 0, 'chest[facing=@i]'), sofa(v, 0, 2, 'r', 2, 'light_blue')


# ---------------------------------------------------------------- police

def front_desk(v, r):
    waiting(v, r, 'spruce_planks', ('No visitors', 'Lost persons:', 'use the wall'))


def cells(v, r):
    """Barred cells on the window side, guard passage behind."""
    U, N = v.U, v.N
    w, m = N - 3, U // 2
    tiles(v, 'smooth_stone')
    for u in range(U):
        for y in (1, 2, 3):
            v.set(u, y, w, 'iron_bars')
    v.fill(m, 1, 0, m, 3, w, 'stone_bricks')
    for u0, u1, d, open_ in ((0, m - 1, m - 1, True), (m + 1, U - 1, U - 1, False)):
        v.door(d, w, 'o', IA + 'metal_door', open_=open_)
        bed(v, u0, 1, 'o', 'gray'), toilet(v, u1, 0, 'i', 'light_gray')
    v.put(U - 1, 1, N - 1, books('l')), v.put(0, 1, N - 2, 'cauldron') if v.free(0, 1, N - 2) else None
    ceiling(v, U // 2 - 1, N - 2)


def interview(v, r):
    U, N = v.U, v.N
    ceiling(v, U // 2, 2)
    m = U // 2
    table(v, m, 2, 'dark_oak', r), table(v, m - 1, 2, 'dark_oak'), chair(v, m, 1, 'i', 'dark_oak'), chair(v, m, 3, 'o', 'dark_oak'), chair(v, m - 1, 3, 'o', 'dark_oak')
    v.put(U - 1, 1, 0, 'potted_fern'), v.put(0, 2, 0, 'light_gray_stained_glass'), v.put(0, 1, 0, 'smooth_stone')
    v.sign(m, 2, N - 1, 'o', 'He says he was', 'bitten on', 'Tuesday')


def evidence(v, r):
    U, N = v.U, v.N
    ceiling(v, U // 2, 2)
    for u in range(0, U, 2):
        for w in range(0, N - 2):
            shelf(v, u, w, 'r', r)
    v.put(U - 1, 1, 0, 'chest[facing=@i]')


def lockers(v, r):
    U, N = v.U, v.N
    ceiling(v, U // 2, 2)
    for w in range(N - 2):
        wardrobe(v, 0, w, 'r', 'spruce', r.random() < .4), wardrobe(v, U - 1, w, 'l', 'spruce', r.random() < .4)
    for w in range(1, N - 2):
        v.put(U // 2, 1, w, 'spruce_slab[type=bottom]')


def bullpen(v, r):
    desks(v, r, 1, 1, 3, 5, 'blue'), cabinets(v, r, v.U - 1, v.U - 1, 0, 'i')


def dormitory(v, r):
    U, N = v.U, v.N
    ceiling(v, 2, 2), ceiling(v, U - 2, 2)
    for w in range(0, N - 1, 2):
        c = r.choice(('red', 'gray', 'blue'))
        bed(v, 1, w, 'l', c), bed(v, U - 2, w, 'r', c)
        if w + 1 < N - 1:
            nightstand(v, 0, w + 1, 'r', 'spruce'), nightstand(v, U - 1, w + 1, 'l', 'spruce')
    v.put(U // 2, 1, 0, box(r))


def showers(v, r):
    U, N = v.U, v.N
    tiles(v), ceiling(v, U // 2, 2)
    for u in range(0, U, 2):
        shower(v, u, 0)
        if u + 1 < U and v.put(u + 1, 1, 0, 'light_gray_stained_glass_pane'):
            v.put(u + 1, 2, 0, 'light_gray_stained_glass_pane')
    toilet(v, U - 1, 2, 'l'), toilet(v, U - 1, 4, 'l') if N > 5 else None
    for w in range(2, N - 1):
        basin(v, 0, w, 'r')


def mess(v, r):
    U, N = v.U, v.N
    tiles(v, 'polished_andesite'), ceiling(v, 2, 2), ceiling(v, U - 2, 2)
    dining(v, 2, 1, r, True, 'spruce'), dining(v, 4, 1, r, False, 'spruce') if U > 6 else None
    worktop(v, max(3, U - 4), N - 1, min(4, U - 3), 'o', r, 'gray', 'dark')
    v.put(U - 1, 1, 0, 'barrel[facing=up]')
