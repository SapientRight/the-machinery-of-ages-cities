"""Shops that can move into the ground floor of any flats: cafe, barber, gym and clothes shop.

A building draws its ground floor once for each of them; the generator chooses one for every copy. The boxes of the small and
medium cities are furnished by furnish(), those of the large ones by text plans with the letters of metropolis_lib.
"""
from kit import SIDES

F, R = 'create_new_furnitures:', 'refurbished_furniture:'

# What the containers of a shop are stocked with.
STOCK = {'cafe': 'cafe', 'barber': 'retail', 'gym': 'gym', 'clothing': 'clothing'}
UNITS = tuple(STOCK)
SINCE = '1.4.0'
# Board over the window from left to right: ends, field, mark.
BOARDS = {'cafe': ('brown_concrete', 'white_concrete', 'brown_terracotta'), 'barber': ('blue_concrete', 'white_concrete', 'blue_concrete'),
          'gym': ('black_concrete', 'yellow_concrete', 'black_concrete'), 'clothing': ('white_concrete', 'magenta_concrete', 'pink_concrete')}
CLOTH = ('red', 'blue', 'light_gray', 'lime', 'brown', 'cyan', 'white', 'orange', 'gray')


def board(p, kind, x0, x1, y, z):
    """Coloured board of the shop. A barber also has his pole, a clothes shop dressed dummies stand behind its window."""
    end, field, mark = BOARDS[kind]
    middle = (x0 + x1) // 2
    for x in range(x0, x1 + 1):
        p.set(x, y, z, end if x in (x0, x1) else mark if abs(x - middle) == 1 else field)
    if kind == 'barber':
        x = next((x for x in (x1, x0) if all(p.get(x, k, z) is None for k in (y - 1, y - 2))), None)
        if x is not None:
            p.set(x, y, z, 'red_wool'), p.set(x, y - 1, z, 'white_wool'), p.set(x, y - 2, z, 'blue_wool')


def furnish(v, r, kind, w, lib):
    """Shop box of midcity_rooms; w is the row of the wall to the rooms behind. lib is that module."""
    U = v.U
    if kind == 'barber':
        for k in range(3, w - 1, 2):
            for u, a, to, seen in ((0, 1, 'r', 'l'), (U - 1, U - 2, 'l', 'r')) if U > 7 else ((0, 1, 'r', 'l'),):
                if lib.basin(v, u, k, to):
                    lib.swivel(v, a, k, seen, 'red')
        lib.sofa(v, 0, 0, 'i', 2, 'white'), v.put(2, 1, 0, 'potted_fern')
        lib.counter(v, U - 3, U - 2, 1)
        for u in range(2, U - 2):
            v.put(u, 1, w - 1, lib.rf('birch_drawer', 'o', left='false', right='false', open='false')) if u % 2 else v.put(u, 1, w - 1, lib.books('o'))
        return 'Back in', '5 minutes'
    if kind == 'gym':
        lib.carpet(v, 2, 5, U - 3, w - 3, 'blue')
        for u in range(1, U - 1, 2):                    # treadmills look out of the window
            v.put(u, 1, 1, 'polished_blackstone_stairs[facing=@o,half=bottom]') if u not in (U // 2, U // 2 - 1) else None
        for k in range(3, w - 1):
            v.put(0, 1, k, 'grindstone[face=floor,facing=@r]' if k % 3 else 'polished_blackstone_slab[type=bottom]')
            if k % 3 == 1:                              # bench with a bar over it
                v.put(U - 1, 1, k, 'iron_bars'), v.put(U - 1, 2, k, 'polished_blackstone_slab[type=bottom]')
                v.put(U - 2, 1, k, 'black_carpet')
            elif k % 3 == 2:
                v.put(U - 1, 1, k, 'light_gray_stained_glass_pane'), v.put(U - 1, 2, k, 'light_gray_stained_glass_pane')
        for u in range(3, U - 2, 3):                    # punch bags
            v.put(u, 3, w - 2, 'chain[axis=y]'), v.put(u, 2, w - 2, 'red_wool')
        lib.counter(v, U - 2, U - 1, 2)
        lib.cabinets(v, r, 2, U - 2, w - 1)
        return 'Bring your', 'own towel'
    if kind == 'clothing':
        for u in (1, U - 2):                            # dummies in the window
            v.put(u, 1, 0, 'oak_fence'), v.put(u, 2, 0, f'{r.choice(CLOTH)}_wool')
        for k in range(2, w - 3, 2):
            for u in range(1, U - 1, 3):
                rail(v, r, u, k)
        for k in range(2, w - 2):                       # shoes along the wall
            v.put(U - 1, 1, k, lib.books('l')) and v.put(U - 1, 2, k, lib.books('l') if k % 2 else f'{F}cardboard_crate[facing=@l]')
        lib.counter(v, U - 4, U - 3, w - 2)
        v.put(0, 1, w - 1, 'pink_carpet'), v.put(0, 2, w - 2, 'pink_wall_banner[facing=@o]')
        return 'Closing sale', 'everything', 'must go'
    raise ValueError(kind)


def rail(v, r, u, k):
    """Coats on a stand, or folded things on a table."""
    if (u + k) % 2 and v.put(u, 1, k, f'{R}birch_table'):
        v.put(u, 2, k, f'{r.choice(CLOTH)}_carpet')
    else:
        v.put(u, 1, k, f'{r.choice(CLOTH)}_banner[rotation={r.choice((0, 4, 8, 12))}]')


# ---------------------------------------------------------------- text plans of the large cities

def fitted(text, x0, z0, rows):
    """A floor plan with other furniture from (x0, z0) on; a blank in rows keeps what is there."""
    lines = text.removeprefix('\n').removesuffix('\n').split('\n')
    for i, row in enumerate(rows.split('\n')):
        old = lines[z0 + i]
        lines[z0 + i] = ''.join(row[x - x0] if x0 <= x < x0 + len(row) and row[x - x0] != ' ' else c for x, c in enumerate(old))
    return '\n' + '\n'.join(lines) + '\n'


def treadmill(p, x, y, z, w, q, o):
    p.set(x, y, z, f'minecraft:polished_blackstone_stairs[facing={w},half=bottom]')


def mat(p, x, y, z, w, q, o):
    p.set(x, y, z, 'minecraft:blue_carpet')


def weights(p, x, y, z, w, q, o):
    if q.random() < .6:
        p.set(x, y, z, f'minecraft:grindstone[face=floor,facing={w}]')
    else:
        p.set(x, y, z, 'minecraft:iron_bars')
        p.set(x, y + 1, z, 'minecraft:polished_blackstone_slab[type=bottom]')


def bag(p, x, y, z, w, q, o):
    p.set(x, y + 1, z, 'minecraft:red_wool')
    p.set(x, y + 2, z, 'minecraft:chain[axis=y]')


def clothes(p, x, y, z, w, q, o):
    if q.random() < .4:
        p.set(x, y, z, f'{R}birch_table')
        p.set(x, y + 1, z, f'minecraft:{q.choice(CLOTH)}_carpet')
    else:
        p.set(x, y, z, f'minecraft:{q.choice(CLOTH)}_banner[rotation={q.choice((0, 4, 8, 12))}]')


def mirror(p, x, y, z, w, q, o):
    """Basin, mirror and the chair in front of them."""
    p.set(x, y, z, f'{R}white_basin[facing={w}]')
    p.set(x, y + 1, z, 'minecraft:light_gray_stained_glass_pane')
    p.set(x - SIDES[w][0], y, z - SIDES[w][1], f'{F}chair[color=red,facing={w}]')


LETTERS = {'2': treadmill, '3': mat, '4': weights, '5': bag, '6': lambda *a: None, '7': clothes, '8': mirror}
