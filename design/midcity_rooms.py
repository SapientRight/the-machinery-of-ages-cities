"""Furniture and rooms. Single pieces come first: to exchange a furniture mod, change only those small functions.

Directions are l, r (along the wall), i (inwards) and o (outwards) of the view; `to` is always where the front looks.
"""
import sys

import units
from midcity_lib import AIR, BACK, CNF, GLASS, IA, RF, STEP, V, Core, con, put

COLORS = ('gray', 'blue', 'brown', 'red', 'green', 'light_gray', 'cyan', 'orange', 'white')
SOFT = ('light_gray', 'cyan', 'brown', 'white', 'light_blue', 'green', 'gray')
WOODS = ('oak', 'birch', 'spruce', 'dark_oak', 'jungle')


# ---------------------------------------------------------------- pieces

def rf(name, to, **props):
    """Refurbished furniture stores the side of its back in facing."""
    extra = ''.join(f',{k}={v}' for k, v in props.items())
    return f'{RF}{name}[facing=@{BACK[to]}{extra}]'


def box(r=None, to='o'):
    """Packed or stored goods."""
    k = r.random() if r else 0
    return f'{CNF}cardboard_crate[facing=@{to}]' if k < .5 else f'{CNF}wooden_crate[facing=@{to}]' if k < .7 else f'{RF}{r.choice(("oak", "spruce", "birch"))}_crate[open=false]'


def books(to):
    return f'chiseled_bookshelf[facing=@{to}]'


def bed(v, u, w, to, color='white', double=0):
    """(u, w) is the foot, the head lies towards to; double = 1 or -1 adds the second mattress on that side."""
    du, dv = STEP[to]
    for k in ([0, double] if double else [0]):
        a, c = u + abs(dv) * k, w + abs(du) * k
        if v.free(a, 1, c) and v.free(a + du, 1, c + dv):
            v.set(a, 1, c, f'{color}_bed[facing=@{to},part=foot]')
            v.set(a + du, 1, c + dv, f'{color}_bed[facing=@{to},part=head]')


def chair(v, u, w, to, wood='oak', tucked=False):
    return v.put(u, 1, w, rf(f'{wood}_chair', to, tucked=str(tucked).lower()))


def recliner(v, u, w, to, color='gray'):
    return v.put(u, 1, w, f'{CNF}recliner[color={color},facing=@{to}]')


def swivel(v, u, w, to, color='gray'):
    """Office chair."""
    return v.put(u, 1, w, f'{CNF}chair[color={color},facing=@{to}]')


def stool(v, u, w, color='red'):
    return v.put(u, 1, w, f'{RF}{color}_stool')


def sofa(v, u, w, to, n=2, color='gray'):
    """n seats along the wall, looking towards to."""
    grows_right = v.right if to == 'o' else (not v.right) if to == 'i' else (v.right if to == 'r' else not v.right)
    if to in 'lr':
        grows_right = not grows_right
    for k in range(n):
        first, last = k == 0, k == n - 1
        shape = 'default' if n == 1 else 'middle' if not (first or last) else ('left' if first == grows_right else 'right')
        a, c = (u, w + k) if to in 'lr' else (u + k, w)
        v.put(a, 1, c, rf(f'{color}_sofa', to, shape=shape))


def table(v, u, w, wood='oak', laid=None):
    if not v.put(u, 1, w, f'{RF}{wood}_table'):
        return False
    if laid:
        v.put(u, 2, w, laid.choice((RF + 'plate', RF + 'plate', 'white_candle', 'potted_dandelion', f'{RF}{wood}_storage_jar[facing=north]')))
    return True


def tv(v, u, w, to, wood='spruce'):
    if v.put(u, 1, w, rf(f'{wood}_drawer', to, left='false', right='false', open='false')):
        v.put(u, 2, w, rf('television', to, powered='false'))


def lamp(v, u, w, color='white', y=1):
    v.put(u, y, w, f'{RF}{color}_lamp[powered=false]')


def nightstand(v, u, w, to, wood='oak', top=None):
    if v.put(u, 1, w, rf(f'{wood}_drawer', to, left='false', right='false', open='false')):
        v.put(u, 2, w, top or f'{RF}white_lamp[powered=false]')


def wardrobe(v, u, w, to='o', wood='spruce', open_=False):
    if v.free(u, 1, w) and v.free(u, 2, w):
        for y in (1, 2):
            v.set(u, y, w, rf(f'{wood}_storage_cabinet', to, hinge='left', open=str(open_ and y == 2).lower()))


def toilet(v, u, w, to, color='white'):
    return v.put(u, 1, w, rf(f'{color}_toilet', to))


def basin(v, u, w, to, color='white', mirror=True):
    if v.put(u, 1, w, rf(f'{color}_basin', to)):
        if mirror:
            v.put(u, 2, w, 'light_gray_stained_glass_pane')
        return True


def tub(v, u, w, to, color='white'):
    """(u, w) is the foot end, the head lies towards to."""
    du, dv = STEP[to]
    if v.free(u, 1, w) and v.free(u + du, 1, w + dv):
        v.set(u, 1, w, f'{RF}{color}_bath[facing=@{to},type=bottom]')
        v.set(u + du, 1, w + dv, f'{RF}{color}_bath[facing=@{to},type=head]')


def shower(v, u, w):
    if v.put(u, 1, w, 'smooth_quartz_slab[type=bottom]'):
        v.put(u, 2, w, 'light_blue_stained_glass_pane')


def fridge(v, u, w, to, shade='light', open_=False):
    if v.free(u, 1, w) and v.free(u, 2, w):
        v.set(u, 1, w, rf(f'{shade}_freezer', to, open='false'))
        v.set(u, 2, w, rf(f'{shade}_fridge', to, open=str(open_).lower()))


def worktop(v, u0, w, n, to='o', r=None, style='white', shade='light'):
    """Kitchen run along u: fridge, drawers, sink, cooker with hood, cupboards on the wall and things left on top."""
    kit = {1: ['stove'], 2: ['sink', 'stove'], 3: ['fridge', 'sink', 'stove'], 4: ['fridge', 'sink', 'drawer', 'stove'],
           5: ['fridge', 'cabinetry', 'sink', 'drawer', 'stove']}.get(n) or ['fridge', 'cabinetry', 'sink', 'drawer', 'stove'] + ['cabinetry', 'drawer'] * n
    clutter = [rf(f'{shade}_toaster', to), rf(f'{shade}_microwave', to), rf('oak_cutting_board', to), f'{RF}spruce_storage_jar[facing=@{BACK[to]}]', RF + 'plate', 'potted_fern']
    for k, name in enumerate(kit[:n]):
        u = u0 + k
        if name == 'fridge':
            fridge(v, u, w, to, shade, bool(r and r.random() < .3))
        elif name == 'stove':
            if v.put(u, 1, w, rf(f'{shade}_stove', to, open='false')):
                if r and r.random() < .7:
                    v.put(u, 2, w, rf('frying_pan', to, lit='false'))
                v.put(u, 3, w, rf(f'{shade}_range_hood', to, powered='false'))
        else:
            block = {'sink': rf(f'{style}_kitchen_sink', to), 'drawer': rf(f'{style}_kitchen_drawer', to, open='false'),
                     'cabinetry': rf(f'{style}_kitchen_cabinetry', to, shape='default')}[name]
            if v.put(u, 1, w, block):
                v.put(u, 3, w, rf(f'{style}_kitchen_storage_cabinet', to, hinge='left', open=str(bool(r and r.random() < .3)).lower()))
                if name != 'sink' and r:
                    v.put(u, 2, w, r.choice(clutter))


def desk(v, u, w, to, r, wood='birch', color='gray', wide=2, home=False):
    """Desk with computer and papers; the chair stands on the side named by to (i or o)."""
    d = 1 if to == 'i' else -1
    done = False
    for k in range(wide):
        right_hand = v.right == (to == 'o')
        low, high = k > 0, k < wide - 1
        left, right = (low, high) if right_hand else (high, low)
        done |= v.put(u + k, 1, w, rf(f'{wood}_desk', to, left=str(left).lower(), right=str(right).lower()))
    if done:
        v.put(u, 2, w, rf('computer', to, powered='false'))
        if wide > 1 and r.random() < .8:
            v.put(u + 1, 2, w, r.choice(('white_carpet', 'white_carpet', 'potted_fern', RF + 'plate', f'{RF}{color}_lamp[powered=false]')))
        if home:
            chair(v, u, w + d, BACK[to], wood)
        elif r.random() < .85:
            swivel(v, u, w + d, BACK[to], color)
        else:
            swivel(v, u + 1, w + d, r.choice('lr'), color)


def dining(v, u, w, r, long=False, wood=None):
    """Table along u with chairs on both long sides, laid for a meal."""
    wood = wood or r.choice(WOODS)
    for a in ((u, u + 1) if long else (u,)):
        if table(v, a, w, wood, r):
            chair(v, a, w - 1, 'i', wood)
            if r.random() < .8:
                chair(v, a, w + 1, 'o', wood)


def ceiling(v, u, w, h=4):
    v.put(u, h - 1, w, f'{RF}light_ceiling_light[face=ceiling,facing=north,powered=false]')


def carpet(v, u0, v0, u1, v1, color, second=None):
    for a in range(u0, u1 + 1):
        for c in range(v0, v1 + 1):
            if v.inside(a, c) and v.at(a, 1, c) not in v.p.cells and v.get(a, 0, c) not in (None, 'minecraft:air'):
                v.set(a, 1, c, f'{second if second and (a + c) % 2 else color}_carpet')


def tiles(v, block=IA + 'ceramic_floortiles'):
    for u in range(v.U):
        for w in range(v.N):
            if v.get(u, 0, w) not in (None, 'minecraft:air'):
                v.set(u, 0, w, block)


def boxes(v, u, w, r, n=3):
    """Packed belongings."""
    for k in range(n):
        a, c = u + k % 2, w + k // 2
        if v.put(a, 1, c, box(r)) and r.random() < .4:
            v.put(a, 2, c, f'{CNF}cardboard_crate[facing=@o]')


def boarded(v, r, u0, u1, w=0):
    """Boards nailed over a window, seen from inside."""
    for u in range(u0, u1 + 1):
        for y in (1, 2, 3):
            if r.random() < (.8 if y < 3 else .35):
                v.put(u, y, w, 'spruce_trapdoor[facing=@i,half=bottom,open=true]')


# ---------------------------------------------------------------- rooms of a home: v = 0 is the window side

NOTES = {'family': (('Dinner 19:00', 'Do not wait', 'for me'), ('Milk, bread,', 'batteries', 'NAPPIES!'), ('Leo 104 cm', 'Leo 111 cm', 'Leo 117 cm')),
         'packing': (('Gone north', 'with the Hills.', 'Take what', 'you need'), ('Passports', 'Cash, charger', 'Cat???'), ('Mum - we left', 'on Friday.', 'Lake house.')),
         'holdout': (('Day 19', 'Water: 6 litres', 'No more noise'), ('Do NOT open', 'after dark'), ('3 adults', '1 child', 'ALIVE INSIDE')),
         'elder': (('Pills: morning', 'and evening'), ('Nurse comes', 'Tue + Thu'), ('Call Anna', 'on Sunday')),
         'share': (('Whose turn is', 'it to clean??'), ('Rent is due', 'on the 1st'), ('Party SAT', 'bring chairs'))}


def living(v, r, story='family'):
    """Living room: seating, television, shelves, table; what else lies around depends on the story."""
    U, N, color = v.U, v.N, r.choice(COLORS)
    ceiling(v, U // 2, N // 2)
    if story == 'holdout':
        boarded(v, r, 0, U - 1)
        for k in range(0, U - 2, 2):
            bed(v, k, 2 if N > 3 else 1, 'i', r.choice(SOFT))
        v.put(U - 1, 1, 1, 'campfire[lit=false]')
        v.put(U - 2, 1, 1, 'white_candle[candles=2]')
        boxes(v, U - 1, N - 1, r, 1)
        sofa(v, U - 1, 2, 'l', 1, color)
        v.sign(U - 1, 2, 1, 'l', *r.choice(NOTES[story]))
        return
    low = 2 if N > 3 else 1
    sofa(v, 0, 1, 'r', min(3, N - 1) if N > 3 else 2, color)
    v.put(0, 1, 0, r.choice(('potted_oak_sapling', 'potted_azalea_bush', 'potted_fern')))
    v.put(2, 1, low, f'{CNF}spruce_coffee_table')
    v.put(2, 2, low, r.choice((RF + 'plate', 'candle', 'white_carpet')))
    if U <= 6:
        tv(v, U - 1, low, 'l')
        wardrobe(v, U - 1, N - 1, 'l', 'oak')
        v.put(U - 1, 1, 0, books('l'))
        v.put(U - 1, 2, 0, 'potted_dandelion')
    else:
        tv(v, 4, low, 'l')
        recliner(v, 2, 0, 'i', color)
        for k in range(N):
            v.put(U - 1, 1, k, r.choice((books('l'), 'bookshelf', books('l'))))
            v.put(U - 1, 2, k, books('l') if r.random() < .7 else r.choice(('flower_pot', 'potted_cactus', 'candle')))
        dining(v, U - 4, low, r, U > 9)
    if story == 'packing':
        boxes(v, max(3, U - 3), 0, r, 2)
        v.put(3, 1, 0, f'{RF}{color}_cooler[facing=@i]')
    elif story == 'share':
        bed(v, 3, 0, 'l', r.choice(SOFT))
    elif story == 'elder':
        recliner(v, 1, 0, 'i', 'green')
        v.put(3, 1, 0, 'note_block')
        v.put(3, 2, 0, 'potted_red_tulip')
    else:
        v.put(1, 1, 0, r.choice(('yellow_wool', 'light_blue_wool')))
        stool(v, 3, 0, r.choice(COLORS))
    carpet(v, 1, 1, 3, min(3, N - 1), r.choice(COLORS), r.choice((None, 'white', 'light_gray')))


def kitchen(v, r, story='family', side='i'):
    """Kitchen with a full run along the inner (i) or window (o) wall and a laid table."""
    U, N = v.U, v.N
    tiles(v, r.choice(('polished_andesite', 'polished_diorite', IA + 'ceramic_tiles')))
    k = v if side == 'i' else v.turned('back')
    n = min(U, 6)
    worktop(k, U - n, k.N - 1, n, 'o', r, r.choice(('white', 'light_gray', 'cyan', 'green', 'oak', 'spruce', 'light_blue')), r.choice(('light', 'dark')))
    o = 0 if side == 'i' else N - 1
    ceiling(v, U // 2, N // 2)
    if N > 3:
        dining(v, max(1, U // 2 - 1), 1 if side == 'i' else N - 2, r, U > 5)
    elif table(v, U - 1, o, 'oak', r):
        table(v, U - 2, o, 'oak', r)
        chair(v, U - 3, o, 'r', 'oak')
    v.put(U - 1, 1, o, rf('recycle_bin', 'l', open='false'))
    if story in ('packing', 'holdout'):
        if v.put(0, 1, o, box(r)):
            v.put(0, 2, o, box(r))
    v.put(0, 1, o, 'barrel[facing=up]')


def bath(v, r, story='family'):
    """Tiled bathroom: tub or shower, toilet, basin with mirror, mat."""
    tiles(v)
    U, N, c = v.U, v.N, r.choice(('white', 'white', 'light_blue', 'pink', 'light_gray'))
    ceiling(v, U // 2, N // 2)
    if U >= N:
        tub(v, U - 2, 0, 'r', c)
        toilet(v, U - 1, N - 1, 'o', c)
        if N > 2:
            basin(v, max(0, U - 3), N - 1, 'o', c)
        else:
            basin(v, 0, 0, 'i', c)
    else:
        tub(v, U - 1, 1, 'o', c)
        toilet(v, U - 1, N - 1, 'o', c)
        basin(v, 0, N - 1, 'o', c)
    if story == 'holdout':
        v.put(0, 1, 0, 'cauldron')
    carpet(v, max(0, U - 2), min(1, N - 1), max(0, U - 2), min(1, N - 1), r.choice(('light_blue', 'pink', 'white')))


def bedroom(v, r, story='family', chest=True):
    """Double room: bed on the left wall, night tables, wardrobe, dressing table."""
    U, N, color, wood = v.U, v.N, r.choice(SOFT), r.choice(WOODS)
    ceiling(v, U // 2, N // 2)
    bed(v, 1, 1, 'l', color, 1 if N >= 4 else 0)
    nightstand(v, 0, 0, 'r', wood)
    if N >= 4:
        nightstand(v, 0, 3, 'r', wood, r.choice(('candle', 'potted_blue_orchid', RF + 'plate')))
    if N < 4:
        wardrobe(v, U - 1, 0, 'l', wood, story == 'packing')
        if chest:
            v.put(U - 2, 1, 0, 'chest[facing=@i]')
    for k in range((2 if U > 5 else 1) if N > 3 else 0):
        wardrobe(v, U - 1 - k, N - 1, 'o', wood, story == 'packing')
    if chest and N > 3:
        v.put(U - 1, 1, 0, 'chest[facing=@l]')
    if U > 5 and N > 3:
        if v.put(U - 1, 1, 1, rf(f'{wood}_drawer', 'l', left='false', right='false', open='false')):
            v.put(U - 1, 2, 1, 'light_gray_stained_glass_pane')
        stool(v, U - 2, 1, color)
    if story == 'packing':
        v.put(3, 1, 2, box(r))
        v.put(3, 1, 1, f'{RF}{color}_cooler[facing=@l]')
    elif story == 'holdout':
        boarded(v, r, 0, U - 1)
    elif story == 'elder':
        v.put(3, 1, 0, 'potted_pink_tulip')
        if N > 4:
            recliner(v, 3, N - 1, 'o', 'brown')
    # the blanket slid to the floor
    carpet(v, 2, 1, 2, 1 if N < 4 else 2, color)
    carpet(v, 3, 1, min(4, U - 2), min(3, N - 1), r.choice(COLORS))


def child(v, r, story='family'):
    """Child's room: beds, play mat, building blocks, drawings on the wall, small desk."""
    U, N = v.U, v.N
    a, b = r.choice((('pink', 'white'), ('light_blue', 'yellow'), ('lime', 'white'), ('orange', 'light_blue')))
    ceiling(v, U // 2, N // 2)
    bed(v, 1, 1, 'l', a)
    if U > 5 and N > 3:
        bed(v, 1, 3, 'l', b)
    nightstand(v, 0, 0, 'r', 'birch', f'{RF}{a}_lamp[powered=false]')
    if v.put(U - 1, 1, 0, f'{b}_wool'):
        v.put(U - 1, 2, 0, f'{a}_wool')
    v.put(U - 2, 1, 0, r.choice(('red_wool', 'yellow_wool')))
    if v.put(U - 1, 1, 1, rf('birch_desk', 'l', left='false', right='false')):
        v.put(U - 1, 2, 1, 'white_carpet')
        stool(v, U - 2, 1, a)
    wardrobe(v, U - 1, N - 1, 'o', 'birch', True)
    v.put(U - 2, 1, N - 1, 'note_block')
    v.sign(U - 3, 2, N - 1, 'o', *r.choice((('KEEP OUT', 'boys room'), ('My horse', 'by Mia, 6'), ('Mum Dad', 'me + Rex'))))
    carpet(v, 2, 1, U - 2, N - 2, a, b)


def study(v, r, story='family'):
    """Small workroom."""
    ceiling(v, v.U // 2, v.N // 2)
    desk(v, 0 if v.U < 4 else 1, 0, 'i', r, 'oak', 'brown', 1 if v.U < 3 else 2, True)
    for u in range(v.U):
        v.put(u, 1, v.N - 1, r.choice(('bookshelf', books('o'))))
        v.put(u, 2, v.N - 1, r.choice((books('o'), books('o'), 'potted_fern')))
    v.put(v.U - 1, 1, 0, box(r))


def laundry(v, r, story='family'):
    v.put(v.U - 1, 1, 0, rf('light_freezer', 'i', open='false'))
    v.put(v.U - 1, 2, 0, 'light_gray_wool')
    v.put(v.U - 1, 1, v.N - 1, 'composter')
    v.put(0, 1, v.N - 1, box(r))


def hall(v, r, story='family'):
    """Entrance hall: coats, shoes, whatever was dropped on the way out. v = 0 is the door wall."""
    U, N = v.U, v.N
    ceiling(v, U // 2, N // 2)
    carpet(v, 1, N // 2, U - 2, N // 2, r.choice(COLORS))
    if v.put(0, 1, 0, 'spruce_fence'):
        v.put(0, 2, 0, r.choice(('brown_wool', 'gray_wool', 'red_wool')))
    if v.put(U - 1, 1, 0, rf('spruce_drawer', 'i', left='false', right='false', open='true')):
        v.put(U - 1, 2, 0, r.choice(('flower_pot', 'potted_fern', RF + 'white_lamp[powered=false]')))
    if story == 'packing':
        v.put(U - 1, 1, N - 1, box(r))
        v.put(0, 1, N - 1, f'{RF}blue_cooler[facing=@i]')
    elif story == 'holdout':
        # the cupboard that used to stand against the door
        wardrobe(v, U - 1, N - 1, 'o', 'dark_oak')
        v.put(U - 2, 1, 0, 'bookshelf')
    else:
        v.put(U - 1, 1, N - 1, 'potted_azalea_bush')


# ---------------------------------------------------------------- one flat per storey

def apartment(p, y, f, b, core, r, story, inner=con('white'), h=4, plan=0, spawn=False, doors='birch_door', second=None):
    """Hall in the middle, two rooms to the street, two to the yard, kitchen and bathroom beside the hall.

    Room walls meet the facades at u = core.xw + 2. plan 1 puts a big kitchen on the yard side.
    second is the story of the bedrooms if it differs.
    """
    W, xw, c0, c1 = p.w, core.xw, core.c0, core.c1
    s, hw = xw + 2, xw + 4
    core.walls(p, y, h)
    v = V(p, 'north', y=y)
    rnd = lambda k=.5: r.random() < k
    v.fill(xw, 1, c0 - 1, W - 2, h - 1, c0 - 1, inner)
    v.fill(xw, 1, c1 + 1, W - 2, h - 1, c1 + 1, inner)
    v.fill(hw, 1, c0, hw, h - 1, c1, inner)
    v.fill(s, 1, f + 1, s, h - 1, c0 - 2, inner)
    v.fill(s, 1, c1 + 2, s, h - 1, b - 1, inner)
    v.fill(hw + 1, 1, c0 + 3, W - 2, h - 1, c0 + 3, inner)
    v.door(xw, c0 + 2, 'r', 'dark_oak_door', open_=rnd(.4))
    v.door(xw + 1, c0 - 1, 'o', doors, open_=rnd())
    v.door(xw + 3, c0 - 1, 'o', doors, open_=rnd())
    v.door(xw + 1, c1 + 1, 'i', doors, open_=rnd())
    v.door(xw + 3, c1 + 1, 'i', doors, open_=rnd())
    v.door(hw, c0 + 1, 'r', doors, open_=rnd())
    v.door(hw, c0 + 4, 'r', doors, open_=rnd())
    front, back = V(p, 'north', (1, f + 1, W - 2, c0 - 2), y), V(p, 'south', (1, c1 + 2, W - 2, b - 1), y)
    fl, fr = front.sub(0, 0, s - 2, front.N - 1), front.sub(s, 0, front.U - 1, front.N - 1)
    bl, br = back.sub(0, 0, s - 2, back.N - 1), back.sub(s, 0, back.U - 1, back.N - 1)
    mid, wet = V(p, 'north', (hw + 1, c0, W - 2, c0 + 2), y), V(p, 'south', (hw + 1, c0 + 4, W - 2, c1), y)
    if wet.U > 6:
        wet.fill(4, 1, 0, 4, h - 1, wet.N - 1, inner)
        wet.door(4, 1, 'r', doors, open_=True)
        laundry(wet.sub(5, 0, wet.U - 1, wet.N - 1), r)
        wet = wet.sub(0, 0, 3, wet.N - 1)
    sleep = second or story
    big, small = (fr, fl) if fr.U >= fl.U else (fl, fr)
    living(big, r, story)
    (child if sleep in ('family', 'packing') else bedroom)(small, r, sleep)
    if plan == 0:
        kitchen(mid, r, story)
        bedroom(br, r, sleep, False)
        (study if sleep in ('elder', 'family') else bedroom)(bl, r, sleep)
    else:
        study(mid, r, story)
        kitchen(br, r, story)
        bedroom(bl, r, sleep, False)
    bath(wet, r, story)
    hall(V(p, 'west', (xw + 1, c0, hw - 1, c1), y), r, story)
    v.sign(hw - 1, 2, c0 + 2, 'l', *r.choice(NOTES[story]))
    landing(p, y, core, r)
    if spawn:
        put(p, xw + 2, y + 1, c0 + 3, 'spawner')


def landing(p, y, core, r):
    """Name plate beside the flat door."""
    V(p, 'north', y=y).sign(core.xw - 1, 2, core.c0 + 3, 'l', f'Flat {r.randint(1, 9)}{r.choice("AB")}', r.choice(('M. Hill', 'Fam. Reyes', 'J. Okada', 'L. Stern', 'K. Aydin')))


def apartment_narrow(p, y, f, b, core, r, story, inner=con('white'), h=4, spawn=False, doors='birch_door'):
    """The same for houses 10 to 12 wide with a one-wide flight: living room, passage, kitchen, bathroom, bedroom."""
    W, xw, c0, c1 = p.w, core.xw, core.c0, core.c1
    core.walls(p, y, h)
    v = V(p, 'north', y=y)
    rnd = lambda k=.5: r.random() < k
    for z in (c0 - 1, c1 + 1):
        v.fill(xw, 1, z, W - 2, h - 1, z, inner)
    v.fill(xw + 2, 1, c0, xw + 2, h - 1, c1, inner)
    v.fill(xw + 3, 1, c0 + 3, W - 2, h - 1, c0 + 3, inner)
    v.door(xw, c0 + 2, 'r', 'dark_oak_door', open_=rnd(.4))
    v.door(xw + 1, c0 - 1, 'o', doors, open_=rnd())
    v.door(xw + 1, c1 + 1, 'i', doors, open_=rnd())
    v.door(xw + 2, c0 + 4, 'r', doors, open_=rnd())
    v.door(xw + 2, c0 + 1, 'r', doors, open_=True)
    living(V(p, 'north', (1, f + 1, W - 2, c0 - 2), y), r, story)
    k = V(p, 'west', (xw + 3, c0, W - 2, c0 + 2), y)
    tiles(k, 'polished_andesite')
    ceiling(k, 1, 0)
    worktop(k, 0, k.N - 1, 3, 'o', r, r.choice(('white', 'oak', 'cyan')))
    wet = V(p, 'south', (xw + 3, c0 + 4, W - 2, c1), y)
    tiles(wet)
    toilet(wet, wet.U - 1, 0, 'l')
    shower(wet, wet.U - 1, 1)
    basin(wet, 0, 0, 'i')
    back = V(p, 'south', (1, c1 + 2, W - 2, b - 1), y)
    (child if story == 'family' else bedroom)(back, r, story)
    v.sign(xw + 1, 2, c1, 'o', *r.choice(NOTES[story]))
    landing(p, y, core, r)
    if spawn:
        put(p, W - 2, y + 1, c0 - 2, 'spawner')


# ---------------------------------------------------------------- shops

def shelf(v, u, w, to, r):
    k = r.random()
    v.put(u, 1, w, books(to) if k < .3 else rf('spruce_storage_cabinet', to, hinge='left', open=str(k > .85).lower()) if k < .5 else box(r, to))
    k = r.random()
    if k < .5:
        v.put(u, 2, w, f'{CNF}cardboard_crate[facing=@{to}]')
    elif k < .8:
        v.put(u, 2, w, books(to))


def aisles(v, r, v0, v1, u0=1, step=3, u1=None):
    for u in range(u0, (v.U - 1 if u1 is None else u1) + 1, step):
        for w in range(v0, v1 + 1):
            shelf(v, u, w, 'r' if u % 2 else 'l', r)


def counter(v, u0, u1, w, top='smooth_quartz', register=True, to='o'):
    for u in range(u0, u1 + 1):
        v.put(u, 1, w, top)
    if register:
        v.put(min(u0 + 1, u1), 2, w, f'{CNF}cash_register[facing=@{BACK[to]}]')


def rear(v, r, w, h, inner=con('white')):
    """Everything behind the sales room: store room on the left, staff toilet on the right."""
    v.fill(0, 1, w, v.U - 1, h, w, inner)
    m = v.U - 3
    if v.U >= 6 and v.N - w > 2:
        v.fill(m, 1, w + 1, m, h, v.N - 1, inner)
        v.door(m + 1, w, 'i', 'birch_door', open_=r.random() < .5)
        wc = v.sub(m + 1, w + 1, v.U - 1, v.N - 1)
        tiles(wc)
        toilet(wc, 1, wc.N - 1, 'o')
        basin(wc, 0, wc.N - 1, 'o')
        st = v.sub(0, w + 1, m - 1, v.N - 1)
    else:
        st = v.sub(0, w + 1, v.U - 1, v.N - 1)
    v.door(1, w, 'i', 'birch_door', open_=r.random() < .5)
    st.put(st.U - 1, 1, st.N - 1, 'barrel[facing=up]')
    for u in range(st.U - 1):
        if r.random() < .8 and st.put(u, 1, st.N - 1, box(r)) and r.random() < .5:
            st.put(u, 2, st.N - 1, box(r))
    st.put(st.U - 1, 1, 0, box(r))


def shop(v, r, kind, h=3, note=None):
    """Furnishes a shop box whose v = 0 row lies behind the shop window."""
    U, N = v.U, v.N
    w = N - 4
    rear(v, r, w, h)
    for k in range(2, w, 4):
        ceiling(v, U // 2, k, h + 1)
    if kind in ('barber', 'gym', 'clothing'):
        note = note or units.furnish(v, r, kind, w, sys.modules[__name__])
    elif kind == 'grocery':
        for u in range(2, U):
            fridge(v, u, w - 1, 'o', 'light', r.random() < .3)
        aisles(v, r, 3, w - 3, 0, 3)
        counter(v, max(0, U - 4), U - 2, 1)
        note = note or ('2 per person!', 'No water', 'No batteries')
    elif kind == 'books':
        for u in range(0, U - 1, 3):
            for k in range(2, w - 1):
                if k % 4 != 1:
                    v.put(u, 1, k, books('r') if r.random() < .7 else 'bookshelf')
                    v.put(u, 2, k, books('r'))
        counter(v, max(1, U - 3), U - 2, 1, 'spruce_planks')
        recliner(v, U - 1, w - 2, 'l', 'red')
        lamp(v, U - 1, w - 1)
        note = note or ('Readings:', 'every Thursday', 'CANCELLED')
    elif kind == 'cafe':
        counter(v, 1, U - 1, w - 3, 'spruce_planks')
        worktop(v, max(2, U - 4), w - 1, min(4, U - 2), 'o', r, 'spruce', 'dark')
        for u in range(2, U - 1, 2):
            stool(v, u, w - 4, 'brown')
        for k in range(1, w - 5, 3):
            for u in range(1, U - 1, 3):
                dining(v, u, k, r)
        note = note or ('Today:', 'coffee only', 'cash only')
    elif kind == 'clothes':
        for k in range(1, w - 2, 3):
            for u in range(1, U - 1, 3):
                if v.put(u, 1, k, 'spruce_fence'):
                    v.put(u, 2, k, f'{r.choice(COLORS)}_wool')
        for k in range(1, w - 3):
            v.put(U - 1, 1, k, f'{r.choice(COLORS)}_wool' if k % 2 else rf('birch_drawer', 'l', left='false', right='false', open='true'))
        counter(v, max(0, U - 4), U - 3, w - 2)
        stool(v, 0, w - 3, 'pink')
        note = note or ('Closing sale', 'everything', 'must go')
    elif kind == 'salon':
        for k in range(2, w - 1, 2):
            basin(v, 0, k, 'r')
            swivel(v, 1, k, 'l', 'red')
        counter(v, max(1, U - 3), U - 2, 1)
        sofa(v, U - 1, 3, 'l', 2, 'white')
        note = note or ('Back in', '5 minutes')
    elif kind == 'bar':
        for k in range(1, w - 1):
            v.put(U - 3, 1, k, 'dark_oak_planks')
            if k % 2:
                stool(v, U - 4, k, 'black')
            v.put(U - 1, 1, k, books('l'))
            v.put(U - 1, 2, k, rf('dark_oak_storage_cabinet', 'l', hinge='left', open='false') if r.random() < .3 else books('l'))
        for k in range(1, w - 2, 3):
            dining(v, 1, k, r, wood='dark_oak')
        note = note or ('Last round', 'is on us.', 'Good luck.')
    elif kind == 'laundry':
        for k in range(1, w - 1):
            v.put(U - 1, 1, k, rf('light_freezer', 'l', open='false'))
            v.put(U - 1, 2, k, 'light_gray_wool' if r.random() < .3 else None if r.random() < .3 else f'{CNF}cardboard_crate[facing=@l]')
        for k in range(1, w - 2, 3):
            sofa(v, 1, k, 'r', 2, 'blue')
            for u in range(4, U - 3):
                if table(v, u, k, 'birch', r) and u % 2:
                    v.put(u, 1, k + 1, f'{CNF}cardboard_crate[facing=@o]')
        note = note or ('Machine 3', 'out of order')
    v.put(0, 1, 0, 'potted_azalea_bush')
    if note:
        for u in range(U):
            if (u in (0, 2) or u > 2) and v.at(u, 1, w - 1) not in v.p.cells and v.sign(u, 2, w - 1, 'o', *note):
                break


def unit_floors(base):
    """The ground floors a building can have besides its own: base(kind) draws one."""
    return dict(grounds=[base(k) for k in units.UNITS], ground_floors_since=units.SINCE)


def unit(p, core, f, gh, kind):
    """Board outside and the kind of loot for one of the units; nothing for the shop a building always had."""
    if kind:
        units.board(p, kind, core.xw + 1, p.w - 2, gh - 1, f - 1)
        p.stock = units.STOCK[kind]


def ground(p, f, b, core, r, kind, gh=4, note=None, inner=con('white'), camp=True):
    """Lobby with the stairs on the left, bin room behind it, one shop on the right. Street doors come from the facade."""
    W, xw = p.w, core.xw
    v = V(p, 'north', (0, f, W - 1, b))
    core.walls(p, 0, gh, gh, front=False)
    p.fill(xw, 1, f + 1, xw, gh - 1, b - 1, core.wall)
    v.door(core.cw, core.c1 + 1 - f, 'i', IA + 'metal_door')
    front = V(p, 'north', (1, f + 1, core.cw, core.c0 + 3 - gh))
    # letter boxes, a push chair and somebody's last camp
    for u in range(core.sw):
        front.put(u, 1, 0, rf('birch_storage_cabinet', 'i', hinge='left', open='false'))
        front.put(u, 2, 0, rf('birch_storage_cabinet', 'i', hinge='left', open=str(u == 0).lower()))
    front.sign(front.U - 1, 2, 1, 'l', 'Lift broken', 'since March', '- the board')
    if camp and front.N > 3 and front.U > 3:
        bed(front, 1, 3, 'l', 'light_gray')
        front.put(0, 1, 2, 'white_candle[candles=2]')
    yard = V(p, 'south', (1, core.c1 + 2, core.cw, b - 1))
    for u in range(yard.U - 1):
        yard.put(u, 1, 0, r.choice((rf('recycle_bin', 'i', open='true'), rf('recycle_bin', 'i', open='false'), box(r))))
    shop(V(p, 'north', (xw + 1, f + 1, W - 2, b - 1)), r, kind, gh - 1, note)


# ---------------------------------------------------------------- offices

def cabinets(v, r, u0, u1, w, to='o', wood='birch'):
    for u in range(u0, u1 + 1):
        v.put(u, 1, w, books(to) if r.random() < .5 else rf(f'{wood}_storage_cabinet', to, hinge='left', open=str(r.random() < .3).lower()))
        if r.random() < .6:
            v.put(u, 2, w, r.choice((books(to), 'potted_fern', box(r, to))))


def desks(v, r, u0=0, v0=1, du=4, dv=5, color=None):
    """Pairs of desks back to back, plants and low screens between the islands."""
    color = color or r.choice(('gray', 'blue', 'black', 'red', 'cyan'))
    for w in range(v0, v.N - 1, dv):
        for u in range(u0, v.U - 1, du):
            if v.free(u, 1, w) and v.free(u + 1, 1, w):
                desk(v, u, w, 'o', r, color=color)
                if w + 2 < v.N and v.free(u, 1, w + 1) and v.free(u + 1, 1, w + 1):
                    desk(v, u, w + 1, 'i', r, color=color)
            if u + 2 < v.U - 1:
                v.put(u + 2, 1, w, r.choice((f'{color}_stained_glass_pane', 'potted_fern', rf('birch_drawer', 'o', left='false', right='false', open='true'))))
    for u in range(2, v.U, 5):
        for w in range(1, v.N, 5):
            ceiling(v, u, w)


def meeting(v, r, color='blue'):
    m = v.N // 2
    ceiling(v, v.U // 2, m)
    for u in range(1, v.U - 1):
        table(v, u, m, 'dark_oak', r if r.random() < .4 else None)
        if u % 2 or v.U < 6:
            swivel(v, u, m - 1, 'i', color)
            swivel(v, u, m + 1, 'o', color if r.random() < .8 else 'gray')
    tv(v, v.U - 1, m, 'l', 'dark_oak')


def boss(v, r):
    """Private office."""
    desk(v, max(0, v.U // 2 - 1), 1, 'o', r, 'dark_oak', 'black')
    ceiling(v, v.U // 2, v.N // 2)
    cabinets(v, r, 0, 0, v.N - 1)
    recliner(v, v.U - 1, v.N - 1, 'o', 'brown')
    v.put(v.U - 1, 1, 0, 'potted_azalea_bush')
    carpet(v, 0, 1, v.U - 1, v.N - 2, 'gray')


def toilets(v, r):
    """Stalls along the inner wall and basins opposite."""
    tiles(v)
    ceiling(v, v.U // 2, v.N // 2)
    for u in range(0, v.U, 2):
        toilet(v, u, v.N - 1, 'o')
        if u + 1 < v.U and v.put(u + 1, 1, v.N - 1, 'birch_planks'):
            v.put(u + 1, 2, v.N - 1, 'birch_planks')
    if v.N > 2:
        for u in range(0, v.U, 2):
            basin(v, u, 0, 'i')


def offices(p, y, f, b, core, r, kind, inner=con('light_gray'), h=4, spawn=False):
    """Office storey: lift hall at the core, then 'open' (islands, meeting room), 'cells' (private offices) or 'staff' (canteen, archive)."""
    W, xw, c0, c1 = p.w, core.xw, core.c0, core.c1
    core.walls(p, y, h)
    v, s = V(p, 'north', (0, f, W - 1, b), y), V(p, 'south', (0, f, W - 1, b), y)
    room = lambda x0, z0, x1, z1, side='north': V(p, side, (x0, z0, x1, z1), y)
    v.door(xw, c0 + 2 - f, 'r', IA + 'metal_door', open_=r.random() < .5)
    back = b - c1 - 1
    s.fill(xw, 1, 1, xw, h - 1, back, inner)
    s.door(xw, back - 1, 'l', 'birch_door')
    toilets(room(1, c1 + 2, xw - 1, b - 1, 'south'), r)
    # reception and lift hall right of the core, glazed towards the work space
    e = xw + 5
    p.fill(xw, y + 1, c0 - 1, e, y + h - 1, c0 - 1, inner)
    p.fill(xw, y + 1, c1 + 1, e, y + h - 1, c1 + 1, inner)
    p.fill(e, y + 1, c0, e, y + h - 1, c1, inner)
    for z in range(c0 + 1, c0 + 5):
        p.set(e, y + 2, z, GLASS)
    v.gap(e, c0 - f)
    v.gap(xw + 1, c1 + 1 - f)
    q = room(xw + 1, c0, e - 1, c1)
    desk(q, 2, 4, 'i', r, 'dark_oak', 'black')
    sofa(q, 1, 0, 'i', 2, 'gray')
    ceiling(q, 1, 2)
    q.sign(3, 2, 3, 'l', *r.choice((('Floor meeting', 'postponed'), ('Work from home', 'until further', 'notice'), ('Shelter: B1', 'Do not use lift'))))
    if kind == 'open':
        desks(room(1, f + 1, W - 2, c0 - 2), r)
        m = c1 + 1
        p.fill(e, y + 1, m, W - 2, y + h - 1, m, inner)
        for x in range(e + 1, W - 2):
            p.set(x, y + 2, m, GLASS)
        p.fill(e, y + 1, m + 1, e, y + h - 1, b - 1, inner)
        v.door(e, m + 1 - f, 'r', 'birch_door', open_=True)
        meeting(room(e + 1, m + 1, W - 2, b - 1), r)
        desks(room(e + 1, c0 - 1, W - 2, c1), r, u0=1, v0=1)
        cabinets(room(xw + 1, m + 1, e - 1, b - 1, 'south'), r, 0, 2, 0, 'i')
    elif kind == 'cells':
        g = max(W - 6, e + 1)
        p.fill(g, y + 1, f + 1, g, y + h - 1, b - 1, inner)
        n = 3
        size = (b - f) / n
        d = V(p, 'east', (0, f, W - 1, b), y)
        for k in range(n):
            z0, z1 = round(k * size) + 1, round((k + 1) * size) - 1
            if k:
                d.fill(z0 - 1, 1, 1, z0 - 1, h - 1, W - 2 - g, inner)
            m = (z0 + z1) // 2
            for u in range(z0, z1 + 1):
                d.set(u, 2, W - 1 - g, GLASS)
            d.door(m, W - 1 - g, 'o', 'birch_door', open_=r.random() < .5)
            boss(d.sub(z0, 1, z1, W - 2 - g), r)
        desks(room(1, f + 1, g - 2, c0 - 2), r)
        desks(room(xw + 1, c1 + 2, g - 2, b - 1, 'south'), r, u0=1, v0=1)
        put(p, 1, y + 1, f + 1, 'chest[facing=east]')
    else:
        q = room(1, f + 1, W - 2, c0 - 2)
        m = q.U - 6
        q.fill(m, 1, 0, m, h - 1, q.N - 1, inner)
        q.door(m, q.N - 1, 'r', 'birch_door', open_=True)
        a, meet = q.sub(0, 0, m - 1, q.N - 1), q.sub(m + 1, 0, q.U - 1, q.N - 1)
        tiles(a, 'polished_andesite')
        worktop(a, 0, a.N - 1, min(5, xw), 'o', r, 'light_gray')
        for u in range(1, a.U - 1, 4):
            dining(a, u, 1, r)
        bed(meet, 1, 1, 'l', 'light_gray')
        bed(meet, 1, 2, 'l', 'blue')
        boxes(meet, 3, 0, r, 3)
        meet.put(2, 1, 0, 'white_candle[candles=3]')
        meet.sign(meet.U - 1, 2, 2, 'l', 'Day 6', 'Phones dead', 'Roof at noon')
        z = c1 + 1
        p.fill(e, y + 1, z, W - 2, y + h - 1, z, inner)
        v.gap(W - 3, z - f)
        ar = room(xw + 1, z + 1, W - 2, b - 1)
        for u in range(3, ar.U - 3, 2):
            for w in range(1, ar.N):
                ar.put(u, 1, w, r.choice((books('l'), rf('birch_storage_cabinet', 'l', hinge='left', open='false'), box(r))))
                if r.random() < .8:
                    ar.put(u, 2, w, r.choice((box(r), books('l'))))
        desks(room(e + 1, c0 - 1, W - 2, c1), r, u0=1, v0=1)
        put(p, 1, y + 1, f + 1, 'barrel[facing=up]')
    if spawn:
        put(p, xw + 2, y + 1, c0 + 1, 'spawner')


def corridor(p, y, f, b, core, r, front, back, rw, inner=con('white'), h=4, door='birch_door', annex=None, spawn=False, runner='gray', glazed=False):
    """Middle corridor with rooms on both sides (hotel, ward, school). front and back are lists of furnishing functions.

    Room walls stand at x = core.xw + rw + 1, + rw + 1, ... annex furnishes the corners in front of and behind the stairs.
    """
    W, xw, c0 = p.w, core.xw, core.c0
    core.walls(p, y, h)
    for z in (c0 + 2, c0 + 3):
        for k in (1, 2):
            p.set(xw, y + k, z, None)
            p.keep.add((xw + 1, y + k, z))
    for side, cv, funcs in (('north', c0 + 1 - f, front), ('south', b - c0 - 4, back)):
        v = V(p, side, (0, f, W - 1, b), y)
        v.fill(xw + 1, 1, cv, W - 2, h - 1, cv, inner)
        a, k = xw + 1, 0
        while a < W - 2:
            e = a + rw - 1
            if e + 3 > W - 2:
                e = W - 2
            else:
                v.fill(e + 1, 1, 1, e + 1, h - 1, cv, inner)
            if glazed:
                for u in range(a + 2, e):
                    v.set(u, 2, cv, GLASS)
            v.door(a + 1, cv, 'o', door, open_=r.random() < .4)
            if annex and not k:
                m = (((c0 - 1 - f) if side == 'north' else (b - core.c1 - 1))) // 2
                for q in (1, 2):
                    p.keep.add(v.at(xw + 1, q, m))
            funcs[k % len(funcs)](v.sub(a, 1, e, cv - 1), r)
            a, k = e + 2, k + 1
        ev = (c0 - 1 - f) if side == 'north' else (b - core.c1 - 1)
        if annex and ev > 2:
            v.fill(xw, 1, 1, xw, h - 1, ev, inner)
            v.door(xw, ev // 2, 'l', door, open_=r.random() < .5)
            annex[side == 'south'](v.sub(1, 1, xw - 1, ev - 1), r)
    c = V(p, 'north', (xw + 1, c0 + 2, W - 2, c0 + 3), y)
    for u in range(2, c.U, 5):
        ceiling(c, u, 0, h)
    if spawn:
        put(p, W - 2, y + 1, c0 + 2, 'spawner')
    if runner:
        carpet(c, 0, 0, c.U - 1, 1, runner)


def terrace(p, x, z, r, y=1):
    """Two deck chairs, a crate table and planters: somebody used the roof."""
    v = V(p, 'north', (x, z, x + 4, z + 2), y - 1)
    c = r.choice(('blue', 'red', 'orange', 'green'))
    for u in (0, 2):
        v.put(u, 1, 1, f'{CNF}deck_chair[color={c},facing=@o]')
    if v.put(1, 1, 1, f'{RF}spruce_crate[open=false]'):
        v.put(1, 2, 1, 'white_candle')
    v.put(4, 1, 1, f'{RF}{c}_grill[facing=@i]')
    for u in range(5):
        v.put(u, 1, 2, RF + 'azalea_hedge')
