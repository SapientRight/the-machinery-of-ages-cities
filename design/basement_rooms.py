"""Furnished rooms below ground. Same conventions as midcity_rooms: v = 0 is the wall opposite the door, the door is at v = N.

No room holds a light that works, a machine that ticks or anything worth taking apart. Pieces that would each cost a
block entity (cupboards, fridges) are used sparingly; shelves are crates, bookcases and bare wood.
"""
from midcity_lib import BACK, CNF, IA, RF, STEP
from midcity_rooms import (SOFT, basin, bed, books, chair, desk, dining, rf, sofa, stool, table, tiles, toilet, wardrobe)
from midcity_public import cells as cell_block

FB = 'factory_blocks:'


def note(v, r, key, *choices):
    """A notice on the wall opposite the door, wherever it is still bare."""
    for u in sorted(range(v.U), key=lambda k: abs(k - v.U // 2)):
        if v.free(u, 2, 0) and (v.free(u, 1, 0) or r.random() < .5) and v.sign(u, 2, 0, 'i', *r.choice(choices), wood='spruce'):
            return


def crate(v, u, w, r, to='i', high=2):
    """Pile of packed things, up to high."""
    for y in range(1, 1 + high):
        kind = r.random()
        low = kind < .55
        if not v.put(u, y, w, f'{CNF}cardboard_crate[facing=@{to}]' if low else r.choice(('create:cardboard_block[axis=@a]', 'spruce_planks', 'create:cardboard_block[axis=@b]'))):
            return
        if low or r.random() < .35:  # nothing stands on a low crate
            return


def rack(v, u, w, to, r, goods='mixed'):
    """Two boards high shelf unit without a block entity."""
    full = {'mixed': ('bookshelf', 'create:cardboard_block[axis=@a]', books(to)),
            'paper': (books(to), books(to), 'bookshelf'),
            'food': ('create:cardboard_block[axis=@b]', 'dried_kelp_block', 'melon', 'spruce_planks'),
            'steel': (FB + 'metalbox', 'create:cardboard_block[axis=@a]', IA + 'iron_sheetmetal')}[goods]
    if v.put(u, 1, w, r.choice(full)):
        k = r.random()
        if k < .55:
            v.put(u, 2, w, r.choice(full))
        elif k < .85:
            v.put(u, 2, w, f'{CNF}cardboard_crate[facing=@{to}]' if goods != 'paper' else r.choice(('white_carpet', 'candle')))


def rows(v, r, goods, first=1, step=3):
    """Shelf rows running from the far wall towards the door, with an aisle before the door and beside each row."""
    for u in range(first, v.U, step):
        for w in range(0, v.N - 2):
            if r.random() < .92:
                rack(v, u, w, 'r' if u % 2 else 'l', r, goods)


def pipes(v, w, r, y=3):
    for u in range(v.U):
        v.put(u, y, w, 'lightning_rod[facing=@r]' if r.random() < .85 else FB + 'small_pipes')


def fill_up(v, r):
    """A large room gets piles in the middle instead of a bare floor; there is always a way round each of them."""
    spots = [(u, w) for u in range(1, v.U - 1) for w in range(1, v.N - 2)]
    r.shuffle(spots)
    for u, w in spots:
        floor = [(a, b) for a in range(v.U) for b in range(v.N)]
        if sum(v.free(a, 1, b) for a, b in floor) < .66 * len(floor):
            return
        if all(v.free(u + a, 1, w + b) for a in (-1, 0, 1, 2) for b in (-1, 0, 1, 2) if u + a < v.U and w + b < v.N):
            if r.random() < .06:
                heap(v, u, w, r)
            elif r.random() < .3:
                v.put(u, 1, w, 'spruce_slab[type=bottom]'), v.put(u + 1, 1, w, 'spruce_slab[type=bottom]')
            else:
                crate(v, u, w, r), crate(v, u + 1, w, r) if u + 2 < v.U else None


def heap(v, u, w, r):
    """Part of the ceiling has come down in a corner."""
    if v.put(u, 1, w, r.choice(('cobblestone', 'mossy_cobblestone', 'andesite'))):
        v.put(u, 2, w, r.choice(('cobblestone_slab[type=bottom]', 'andesite_slab[type=bottom]')))
        for to in 'lr':
            v.put(u + STEP[to][0], 1, w, 'cobblestone_slab[type=bottom]')


def web(v, r, n=1):
    for _ in range(n):
        v.put(r.choice((0, v.U - 1)), 3, r.choice((0, v.N - 1)), 'cobweb')


def tank(v, u, w, block=FB + 'large_pipes'):
    for a in (0, 1):
        for c in (0, 1):
            for y in (1, 2):
                v.put(u + a, y, w + c, block)
    v.put(u, 3, w, FB + 'small_pipes')


# ---------------------------------------------------------------- homes

def boiler(v, r):
    m = v.U // 2
    v.put(m, 1, 0, FB + 'metalbox'), v.put(m, 2, 0, FB + 'large_pipes'), v.put(m, 3, 0, FB + 'small_pipes')
    if v.U > 3:
        v.put(m - 1, 1, 0, FB + 'large_pipes'), v.put(m - 1, 2, 0, FB + 'old_vents'), v.put(m - 1, 3, 0, FB + 'small_pipes')
    for u in range(m + 1, v.U):
        v.put(u, 3, 0, FB + 'small_pipes')
    v.put(v.U - 1, 1, 0, 'black_wool'), v.put(v.U - 1, 1, 1, 'black_carpet')
    v.put(v.U - 1, 2, 0, 'black_carpet')
    v.put(0, 1, 0, 'cauldron')
    crate(v, 0, v.N - 1, r)
    if v.U > 4:
        v.put(v.U - 1, 1, v.N - 1, 'composter')
    v.sign(0, 2, 0, 'i', *r.choice((('Boiler', 'OUT since', '3 November'), ('Shut the valve', 'BEFORE', 'you leave'), ('Fuel: 2 days', 'then blankets'))), wood='spruce')
    web(v, r)


def laundry(v, r):
    tiles(v, 'polished_andesite')
    for u in range(min(v.U, 4)):
        if v.put(u, 1, 0, FB + 'fan[facing=@i,on=false]' if u % 2 == 0 else 'smooth_quartz'):
            v.put(u, 2, 0, r.choice(('white_carpet', 'light_blue_carpet', f'{CNF}cardboard_crate[facing=@i]')))
    if v.U > 4:
        basin(v, v.U - 1, 0, 'i')
    v.put(v.U - 1, 1, v.N - 1, 'composter')
    if v.N > 3:
        table(v, 0, v.N - 2, 'birch')
        v.put(0, 2, v.N - 2, r.choice(('white_wool', 'light_blue_wool', 'pink_wool')))
        for u in range(1, v.U):
            v.put(u, 3, 2, 'chain[axis=@a]')
    note(v, r, 'laundry', ('Mon: 1st floor', 'Tue: 2nd', 'Wed: me!!'), ('Machine 2', 'eats socks'), ('Who took', 'my sheets?'))


def pantry(v, r):
    for u in range(v.U):
        rack(v, u, 0, 'i', r, 'food')
    for w in range(1, v.N - 1):
        if v.U > 3:
            rack(v, 0, w, 'r', r, 'food')
    v.put(v.U - 1, 1, 1, 'barrel[facing=up]')
    v.put(v.U - 1, 1, v.N - 1, 'hay_block[axis=y]')
    note(v, r, 'pantry', ('Jam 14', 'Beans 9', 'Peaches 0'), ('One tin a day', 'EACH'), ('Eat the old', 'ones first'))
    web(v, r)


def casks(v, r):
    """Wine or cider cellar."""
    for u in range(0, v.U):
        if v.put(u, 1, 0, 'stripped_spruce_log[axis=@b]') and r.random() < .75:
            v.put(u, 2, 0, 'stripped_spruce_log[axis=@b]')
    for w in range(1, v.N - 1):
        if v.U > 3 and v.put(v.U - 1, 1, w, books('l')):
            v.put(v.U - 1, 2, w, books('l') if r.random() < .6 else 'candle')
    if v.U > 4 and v.N > 3:
        table(v, 1, v.N - 2, 'dark_oak', r), stool(v, 0, v.N - 2, 'red')
    v.put(0, 1, v.N - 1, 'barrel[facing=up]')
    web(v, r)


def hobby(v, r):
    """Workbench, tools on the wall, something that was never finished."""
    n = min(4, v.U - 1)
    for u in range(n):
        v.put(u, 1, 0, 'spruce_slab[type=top]' if u else 'spruce_planks')
        v.put(u, 2, 0, r.choice(('tripwire_hook[facing=@i]', 'lever[face=floor,facing=@i]', 'flower_pot', 'stone_button[face=floor]', 'white_carpet')))
    v.put(v.U - 1, 1, 0, 'stonecutter[facing=@i]')
    for w in range(1, v.N - 1):
        rack(v, v.U - 1, w, 'l', r, 'steel' if r.random() < .4 else 'mixed')
    stool(v, 1, 1, 'brown')
    if v.N > 3 and v.U > 4:  # a dinghy on trestles
        for k, block in enumerate(('birch_stairs[facing=@r,half=top]', 'birch_slab[type=top]', 'birch_stairs[facing=@l,half=top]')):
            v.put(k, 1, 3, block)
    v.put(0, 1, v.N - 1, 'chest[facing=@r]')
    note(v, r, 'hobby', ('Finish boat', 'by SUMMER', '(which?)'), ('Boards for', 'windows: 14'), ('Dad: do NOT', 'touch the saw'))


def shelter(v, r):
    """Somebody lived down here for weeks."""
    for u in range(0, max(1, v.U - 2), 2):
        bed(v, u, 1, 'o', r.choice(SOFT))
    v.put(1, 1, 0, 'white_candle[candles=2]')
    v.put(v.U - 1, 1, 0, 'cauldron') if v.U > 2 else None
    v.put(v.U - 1, 1, 1, RF + 'blue_cooler[facing=@l]')
    v.put(v.U - 1, 1, v.N - 1, 'campfire[lit=false]')
    v.put(0, 1, v.N - 1, 'chest[facing=@r]')
    if v.N > 3 and v.U > 4:
        table(v, v.U - 2, v.N - 2, 'oak', r)
        chair(v, v.U - 3, v.N - 2, 'r', 'oak')
        v.put(v.U - 1, 1, 2, 'note_block')
    if v.N > 4:
        crate(v, 0, v.N - 2, r), v.put(0, 1, v.N - 3, 'bookshelf')
    v.sign(v.U - 1, 2, 0, 'i', *r.choice((('Day 31', 'Radio silent', 'Water: 4 l'), ('Three knocks', 'then two.', 'Else NOBODY', 'opens'), ('Anna 9', 'Tom 6', 'Me 41', 'still here'))), wood='spruce')


def lumber(v, r):
    """What a family keeps for later: furniture under dust, toys, a cot, winter things."""
    sofa(v, 0, 0, 'i', 2, r.choice(('brown', 'gray', 'green')))
    crate(v, v.U - 1, 0, r), crate(v, v.U - 2, 0, r)
    for w in range(1, v.N - 1):
        rack(v, v.U - 1, w, 'l', r)
    if v.N > 3:
        chair(v, 0, 2, 'r', 'dark_oak')
        v.put(0, 1, 3, r.choice(('yellow_wool', 'red_wool', 'lime_wool')))
        if v.U > 4:
            v.put(1, 1, v.N - 1, 'spruce_fence'), v.put(1, 2, v.N - 1, 'gray_wool')
    v.put(0, 1, v.N - 1, 'chest[facing=@r]')
    web(v, r, 2)


def cages(v, r):
    """Storage compartments of the tenants, divided by bars; some were forced open."""
    depth = min(3, v.N - 2)
    for u in range(0, v.U, 3):
        for w in range(depth):
            if u:
                for y in (1, 2, 3):
                    v.put(u - 1, y, w, 'iron_bars')
        kind = r.randrange(5)
        if kind == 0:
            crate(v, u, 0, r), crate(v, u + 1, 0, r), crate(v, u, 1, r)
        elif kind == 1:
            v.put(u, 1, 0, 'white_wool'), v.put(u, 2, 0, 'white_wool'), v.put(u + 1, 1, 0, 'spruce_planks')
        elif kind == 2:
            chair(v, u, 0, 'i', 'oak'), v.put(u + 1, 1, 0, 'bookshelf'), v.put(u + 1, 2, 0, 'potted_dead_bush')
        elif kind == 3:
            v.put(u, 1, 0, RF + 'red_cooler[facing=@i]'), v.put(u + 1, 1, 0, 'orange_wool'), crate(v, u + 1, 1, r, high=1)
        else:
            v.put(u, 1, 0, 'cobweb')
        if u + 1 < v.U and r.random() < .55 and depth > 1:
            v.put(u, 1, depth, 'iron_bars'), v.put(u, 2, depth, 'iron_bars'), v.put(u, 3, depth, 'iron_bars')
    v.put(v.U - 1, 1, 0, 'chest[facing=@i]')
    v.sign(0, 2, 0, 'i', *r.choice((('Unit 7', 'Hill'), ('Unit 12', 'NOT yours'), ('Lock broken', 'again. Thanks'))), wood='birch')


def hobbyroom(v, r):
    """Party cellar or music room."""
    sofa(v, 0, 0, 'i', min(3, v.U - 2), r.choice(('red', 'blue', 'green')))
    v.put(1, 1, 2, CNF + 'spruce_coffee_table'), v.put(1, 2, 2, r.choice((RF + 'plate', 'candle')))
    v.put(v.U - 1, 1, 0, 'note_block'), v.put(v.U - 1, 2, 0, 'note_block')
    v.put(v.U - 1, 1, 1, 'spruce_slab[type=bottom]')
    for w in range(2, v.N - 1):
        v.put(v.U - 1, 1, w, 'spruce_planks' if w % 2 else 'dark_oak_planks')
    stool(v, v.U - 2, 2, 'black'), stool(v, v.U - 2, 3, 'black')
    for u in range(v.U - 1):
        for w in range(2, 4):
            if v.N > 4 and (u + w) % 2:
                v.put(u, 1, w, 'red_carpet')
    v.sign(v.U // 2, 2, 0, 'i', *r.choice((('THE DAMP WALLS', 'live here', 'every Friday'), ('Leo 18!', 'Bring music'))), wood='birch')


# ---------------------------------------------------------------- work

def stock(v, r):
    rows(v, r, 'mixed', 1 if v.U > 4 else 0)
    crate(v, 0, v.N - 1, r)
    v.put(v.U - 1, 1, v.N - 1, 'barrel[facing=up]')
    note(v, r, 'stock', ('Delivery', 'never came'), ('Count again', 'Friday'), ('Take ONE box', 'per family'))
    web(v, r)


def larder(v, r):
    """Kitchen store of a restaurant or canteen."""
    tiles(v, IA + 'ceramic_tiles')
    for u in range(v.U):
        rack(v, u, 0, 'i', r, 'food')
    v.put(0, 1, 1, rf('light_freezer', 'r', open='false')), v.put(0, 1, 2, 'smooth_quartz_slab[type=top]')
    for w in range(1, v.N - 1):
        rack(v, v.U - 1, w, 'l', r, 'food')
    v.put(0, 1, v.N - 1, 'barrel[facing=up]')
    note(v, r, 'larder', ('No more meat', 'after Tuesday'), ('Rats again', 'call someone'), ('Ration cards', 'only'))


def archive(v, r):
    rows(v, r, 'paper', 1 if v.U > 4 else 0)
    if v.U > 5:
        table(v, 0, v.N - 1, 'spruce', None)
        v.put(0, 2, v.N - 1, 'white_carpet')
    v.put(v.U - 1, 1, v.N - 1, 'chest[facing=@l]')
    note(v, r, 'archive', ('A - F', 'do not remove'), ('Files 2011-19', 'to be burnt'), ('Flood damage', 'row 3'))


def server(v, r):
    tiles(v, 'polished_andesite')
    for u in range(1, v.U, 2):
        for w in range(0, v.N - 2):
            if v.put(u, 1, w, 'black_concrete'):
                v.put(u, 2, w, FB + r.choice(('circuit', 'circuit', 'bcircuit', 'metalbox', 'vent')))
                v.put(u, 3, w, 'black_concrete' if r.random() < .7 else FB + 'cables')
    v.put(0, 1, v.N - 1, 'stone_button[face=floor,facing=@i]')
    note(v, r, 'server', ('Backup tape 4', 'is missing'), ('Overheating', 'prop door open'))


def plant(v, r):
    """Pumps, tanks and pipes that kept the building going."""
    tiles(v, FB + 'grate')
    for u in range(0, v.U - 1, 3):
        if u + 1 < v.U and v.N > 4:
            tank(v, u, 0, FB + r.choice(('large_pipes', 'old_vents', 'large_plating')))
        else:
            v.put(u, 1, 0, FB + 'metalbox'), v.put(u, 2, 0, FB + 'fan_four')
    pipes(v, 2 if v.N > 4 else 0, r)
    if v.put(v.U - 1, 1, v.N - 2, FB + 'metalbox'):
        v.put(v.U - 1, 2, v.N - 2, FB + 'circuit')
    crate(v, 0, v.N - 1, r)
    v.put(v.U - 1, 1, v.N - 1, 'cauldron')
    v.sign(v.U - 1, 2, v.N - 1, 'l', *r.choice((('Pump 1 dead', 'Pump 2 dying'), ('Pressure', 'MAX 6 bar'), ('Night shift:', 'gone'))), wood='spruce')


def power(v, r):
    """Switch room."""
    for u in range(v.U):
        if v.put(u, 1, 0, FB + ('metalbox' if u % 2 else 'circuit')):
            v.put(u, 2, 0, FB + ('circuit' if u % 2 else 'metalbox'))
            v.put(u, 3, 0, FB + 'cables')
        if u and u < v.U - 1 and v.free(u, 1, 1):
            v.set(u, 0, 1, FB + 'caution')
    v.put(v.U - 1, 1, v.N - 1, 'red_wool')
    crate(v, 0, v.N - 1, r)
    v.sign(0, 2, 1, 'r', 'DANGER', 'high voltage', '(not any more)', wood='birch')


def staff(v, r):
    """Break and changing room."""
    for w in range(0, min(3, v.N - 1)):
        wardrobe(v, 0, w, 'r', 'spruce', r.random() < .4) if w % 2 == 0 else (v.put(0, 1, w, FB + 'metalbox'), v.put(0, 2, w, FB + 'metalbox'))
    if v.U > 4 and v.N > 3:
        dining(v, v.U - 3, 1, r, True, 'spruce')
    else:
        v.put(v.U - 1, 1, 0, 'spruce_slab[type=bottom]')
    v.put(v.U - 1, 1, v.N - 1, 'potted_dead_bush')
    note(v, r, 'staff', ('Shift ends', 'when we say'), ('Who can still', 'come? Sign:'), ('Lena: locker 3', 'take my coat'))


def wash(v, r):
    tiles(v)
    for u in range(0, v.U, 2):
        toilet(v, u, 0, 'i')
        if u + 1 < v.U and v.put(u + 1, 1, 0, 'birch_planks'):
            v.put(u + 1, 2, 0, 'birch_planks')
    if v.N > 2:
        basin(v, 0, v.N - 1, 'r')
    v.put(v.U - 1, 1, v.N - 1, 'composter')


def shut(v, u, w, to='i', frame=FB + 'large_plating'):
    """An iron door in a steel frame, with a button on both sides so that nobody is locked in."""
    v.door(u, w, to, 'iron_door')
    du, dv = STEP[to]
    for a, y in ((-1, 1), (-1, 2), (-1, 3), (0, 3), (1, 3), (1, 2), (1, 1)):
        v.set(u + a * abs(dv), y, w + a * abs(du), frame)
    side = -1 if (u + 1 >= v.U if dv else w + 1 >= v.N) else 1
    a, c = u + side * abs(dv), w + side * abs(du)
    v.set(a + du, 2, c + dv, f'stone_button[face=wall,facing=@{to},powered=false]')
    v.set(a - du, 2, c - dv, f'stone_button[face=wall,facing=@{BACK[to]},powered=false]')


def vault(v, r, door=0):
    """Safe deposit boxes; some were opened with more force than keys. Behind one wall of boxes is a room that is on no plan."""
    if v.U > 7:
        right = door < v.U / 2
        wall, a, b = (v.U - 3, v.U - 2, v.U - 1) if right else (2, 0, 1)
        for w in range(v.N):
            for y in (1, 2, 3):
                v.set(wall, y, w, FB + ('metalbox' if (w + y) % 4 else 'vent'))
        shut(v, wall, 1 if v.N < 5 else 2, 'r' if right else 'l', FB + 'metalbox')
        strongroom(v.sub(a, 0, b, v.N - 1), r)
        v = v.sub(0, 0, wall - 1, v.N - 1) if right else v.sub(wall + 1, 0, v.U - 1, v.N - 1)
    elif v.N > 6:  # narrow and deep: the wall of boxes stands across
        for u in range(v.U):
            for y in (1, 2, 3):
                v.set(u, y, 2, FB + ('metalbox' if (u + y) % 4 else 'vent'))
        shut(v, 1, 2, 'i', FB + 'metalbox')
        strongroom(v.sub(0, 0, v.U - 1, 1), r)
        v = v.sub(0, 3, v.U - 1, v.N - 1)
    tiles(v, 'polished_andesite')
    chest = (1, 1) if v.U > 4 else (0, 1)
    if v.put(chest[0], 1, chest[1], 'chest[facing=@i]' if v.U > 4 else 'chest[facing=@r]'):
        v.p.stocks[v.at(chest[0], 1, chest[1])] = 'vault'
    for u in range(v.U):
        for y in (1, 2, 3):
            v.put(u, y, 0, FB + ('metalbox' if r.random() < .8 else 'vent'))
    for w in range(1, v.N - 1):
        for u, to in ((0, 'r'), (v.U - 1, 'l')):
            for y in (1, 2):
                v.put(u, y, w, FB + 'metalbox')
    m = v.U // 2
    if v.U > 4:
        v.put(m, 1, 2, 'polished_andesite_slab[type=top]'), v.put(m, 2, 2, 'white_carpet') if v.N > 4 else None
    v.sign(m, 2, 1, 'i', *r.choice((('Box 118:', 'only photos'), ('Boxes 40 - 52', 'do not open.', 'They never did'))), wood='birch')


def strongroom(v, r):
    """Two wide: what the bank did not talk about."""
    tiles(v, 'polished_deepslate')
    long = v if v.U > v.N else v.turned('west' if v.side in ('north', 'south') else 'north')
    last = long.U - 1
    far = last if long.free(last, 1, 0) and long.free(last, 1, 1) else 0
    long.put(far, 1, 0, 'chest[facing=@i]')
    v.p.stocks[long.at(far, 1, 0)] = 'vault'
    for u in range(long.U):
        if long.free(u, 1, 0) and r.random() < .7:
            long.put(u, 1, 0, r.choice(('create:cardboard_block[axis=@a]', FB + 'metalbox', 'spruce_planks')))
        long.put(u, 3, 0, FB + 'cables')
    long.sign(far - 1 if far else 1, 2, 0, 'i', *r.choice((('This room', 'does not exist'), ('Ledger 2', 'burn after', 'reading'))), wood='dark_oak')


def weapon_room(v, r):
    """Racks, a cage and very little left in them."""
    tiles(v, 'polished_deepslate')
    for u in range(v.U):  # rifles stood here in a row
        if v.put(u, 1, 0, 'spruce_slab[type=top]'):
            v.put(u, 2, 0, 'lightning_rod[facing=up]' if r.random() < .35 else 'iron_bars' if r.random() < .3 else 'tripwire_hook[facing=@i]')
            v.put(u, 3, 0, FB + 'metalbox' if u % 2 else 'iron_bars')
    for w in range(1, v.N - 1):
        for y in (1, 2):
            v.put(0, y, w, FB + 'metalbox')
        if v.U > 4 and w % 2:
            v.put(v.U - 1, 1, w, FB + 'metalbox'), v.put(v.U - 1, 2, w, 'white_carpet')
    u = v.U - 1
    if v.put(u, 1, v.N - 1, 'chest[facing=@l]') or v.put(0, 1, v.N - 1, 'chest[facing=@r]'):
        for a in (0, u):
            v.p.stocks[v.at(a, 1, v.N - 1)] = 'weapon_room'
    if v.U > 5 and v.N > 4:
        v.put(v.U // 2, 1, 2, 'smooth_stone_slab[type=top]'), v.put(v.U // 2, 2, 2, 'tripwire_hook[facing=@i]')
    note(v, r, 'weapons', ('Out: 14 rifles', 'Back: 0'), ('Sign for', 'EVERY round'), ('Left: hope', 'and one box'))


def cold(v, r):
    """Cold store with sheet metal walls."""
    tiles(v, IA + 'iron_sheetmetal')
    for u in range(v.U):
        if u % 2 == 0:
            v.put(u, 3, 1, 'chain[axis=y]'), v.put(u, 1, 0, 'create:cardboard_block[axis=@a]')
        else:
            v.put(u, 1, 0, 'packed_ice'), v.put(u, 2, 0, 'white_carpet')
    v.put(0, 1, v.N - 1, 'barrel[facing=up]')
    v.put(v.U - 1, 1, v.N - 1, 'composter')
    note(v, r, 'cold', ('Off since', 'the blackout', 'Do NOT eat'),)


# ---------------------------------------------------------------- public

def lab(v, r):
    tiles(v, IA + 'ceramic_tiles')
    for u in range(v.U - 1):
        if v.put(u, 1, 0, 'smooth_quartz_slab[type=top]' if u % 3 else 'smooth_quartz'):
            v.put(u, 2, 0, r.choice(('flower_pot', 'light_blue_stained_glass_pane', 'candle', 'potted_red_mushroom', 'white_carpet')))
    if v.N > 4:
        for u in range(1, v.U - 1):
            v.put(u, 1, 2, 'smooth_quartz_slab[type=top]')
            v.put(u, 2, 2, r.choice(('flower_pot', 'white_carpet', 'lime_stained_glass_pane', 'candle')))
        stool(v, 1, 3, 'white'), stool(v, v.U - 2, 3, 'white')
    v.put(v.U - 1, 1, 0, rf('light_freezer', 'i', open='true'))
    v.put(v.U - 1, 2, 0, 'potted_brown_mushroom')
    v.put(0, 1, v.N - 1, 'chest[facing=@r]')
    note(v, r, 'lab', ('Sample 9: neg', 'Sample 10: POS', 'Sample 11: --'), ('It is not', 'the water'), ('Nobody leaves', 'with a fever'))


def morgue(v, r):
    tiles(v, 'polished_diorite')
    for u in range(v.U):
        for y in (1, 2):
            v.put(u, y, 0, IA + 'iron_sheetmetal' if r.random() < .75 else FB + 'metalbox')
        v.put(u, 3, 0, FB + 'vent')
    for u in range(0, v.U - 1, 3):
        for w in (2, 3):
            if w < v.N - 1 and v.put(u, 1, w, 'smooth_quartz_slab[type=top]'):
                v.put(u, 2, w, 'white_carpet')
    basin(v, v.U - 1, v.N - 1, 'l')
    v.sign(v.U // 2, 2, 1, 'i', *r.choice((('Full.', 'Use the', 'parking deck'), ('Tie the feet.', 'I mean it.'))), wood='birch')


def ward_store(v, r):
    """Beds, drips and linen that found no place upstairs."""
    tiles(v, 'polished_diorite')
    bed(v, 0, 1, 'o', 'white')
    if v.U > 4:
        bed(v, 2, 1, 'o', 'white')
    for w in range(0, v.N - 2):
        rack(v, v.U - 1, w, 'l', r, 'steel' if w % 2 else 'mixed')
    if v.N > 3:
        v.put(0, 1, v.N - 2, 'iron_bars'), v.put(0, 2, v.N - 2, 'white_stained_glass')
    v.put(0, 1, v.N - 1, 'white_wool')
    v.put(v.U - 1, 1, v.N - 1, 'chest[facing=@l]')
    note(v, r, 'ward', ('Linen: wash', 'at 90 or burn'), ('Oxygen: 2', 'for the kids'))


def jail(v, r):
    if v.U >= 6 and v.N >= 6:
        cell_block(v, r)
    else:
        m = v.N - 2
        for u in range(v.U):
            if u != v.U - 1:
                for y in (1, 2, 3):
                    v.put(u, y, m, 'iron_bars')
        bed(v, 0, 1, 'o', 'gray'), toilet(v, 2, 0, 'i', 'light_gray')
    v.sign(0, 2, 0, 'i', 'IIII IIII II', 'they went up', 'and stayed up', wood='spruce')


def evidence(v, r):
    rows(v, r, 'steel', 1 if v.U > 4 else 0)
    v.put(0, 1, v.N - 1, 'chest[facing=@r]')
    note(v, r, 'evidence', ('Case 2207', '"bite marks"', 'do not open'), ('Signed out:', 'everything'))


def lockers(v, r):
    for w in range(v.N - 1):
        for u in (0, v.U - 1):
            for y in (1, 2):
                v.put(u, y, w, FB + 'metalbox')
    for w in range(1, v.N - 2):
        v.put(v.U // 2, 1, w, 'spruce_slab[type=bottom]')
    v.put(v.U // 2, 1, 0, 'chest[facing=@i]')
    note(v, r, 'lockers', ('Vests: none', 'Boots: none', 'Hope: ask'),)


def props(v, r):
    """Theatre: scenery and costumes."""
    for u in range(0, v.U, 2):
        color = r.choice(('red', 'purple', 'yellow', 'white'))
        v.put(u, 1, 0, 'spruce_fence'), v.put(u, 2, 0, f'{color}_wool')
    for w in range(1, v.N - 1):
        v.put(0, 1, w, r.choice(('oak_leaves[persistent=true]', 'white_wool', 'chiseled_stone_bricks')))
        rack(v, v.U - 1, w, 'l', r)
    v.put(v.U - 1, 1, v.N - 1, 'chest[facing=@l]')
    note(v, r, 'props', ('Act 2: the', 'dead return', '(ha ha)'),)


def nest(v, r):
    """Something has made this room its own."""
    m = v.U // 2
    v.put(m, 1, 1, 'spawner')
    v.put(m, 2, 1, 'cobweb'), v.put(0, 2, 0, 'cobweb'), v.put(v.U - 1, 1, 0, 'cobweb'), v.put(0, 1, 0, 'bone_block[axis=@a]')
    if v.N > 3:
        chair(v, v.U - 1, 2, 'l', 'spruce'), v.put(0, 1, 2, 'bookshelf')
    for u in range(v.U):
        for w in range(1, v.N):
            if r.random() < .3:
                v.put(u, 1, w, 'red_carpet' if r.random() < .6 else 'brown_carpet')
    v.sign(v.U - 1, 2, v.N - 1, 'l', *r.choice((('DO NOT', 'MAKE A SOUND'), ('I shut her in.', 'Forgive me.'))), wood='spruce')
