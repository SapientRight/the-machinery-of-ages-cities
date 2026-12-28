"""Helpers for the village and town buildings: floor plans as text, roofs, porches and self checks.

A plan is a list of strings, row 0 is z = 0 (street side), column 0 is x = 0.
"""
from pathlib import Path
import glob
import json
import zipfile
from collections import defaultdict

from kit import Part, SIDES, building, full, join, split

OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
CCW = {b: a for a, b in CW.items()}
CNF, IA, TF, RF = 'create_new_furnitures:', 'i_architecture:', 'tfmg:', 'refurbished_furniture:'
SOFT = ('air', '_carpet', '_door', 'vine', '_sign', 'short_grass', 'tall_grass', 'fern', 'poppy', 'dandelion', 'daisy', 'wheat', 'carrots',
        'potatoes', 'beetroots', '_banner', 'ladder', 'torch', 'button', 'dead_bush', 'cornflower', 'pressure_plate', 'rail', 'melon_stem', 'pumpkin_stem', 'sugar_cane', 'clipboard', 'door_mat', 'stepping_stones')
DEFAULT = dict(
    wall='oak_planks', post='stripped_oak_log', inner='birch_planks', floor='spruce_planks', base='cobblestone', trim='stripped_spruce_log',
    pane='glass_pane', door='oak_door', idoor='birch_door', shutter=None, wains=None, band=None, steps=None, roofing='smooth_stone', sill='spruce_trapdoor', porch='spruce_planks', fence='oak_fence',
    roof='spruce_stairs', cap='spruce_slab', verge='dark_oak_stairs', gable=None, ceiling=None,
    cloth='white', chest='dark_oak', wood='oak', unit='white', metal='light', color='red', bed='red', counter='smooth_quartz', top='smooth_stone_slab', cabinet='spruce_trapdoor', stove='smoker', carpet='red_carpet')
WALLS = set('#+%WVHDdOo=')


def shade(block, kind):
    """oak_planks -> oak_stairs and so on."""
    name = full(block)
    for a in ('_planks', '_block'):
        if name.endswith(a):
            name = name[:-len(a)]
    if name.endswith(('bricks', 'tiles')) and not name.startswith((IA,)) or name.endswith('shingles'):
        name = name[:-1]
    return name + '_' + kind



# ---- furniture: one function per piece, so a furniture mod can be used later by changing only these ----------------
# Every function gets the building, the cell, the side it faces, the wall side behind it, a neighbour search and the room height.
def pick(x, y, z, *options):
    return options[(x * 7 + z * 13 + y * 5) % len(options)]


def rf(p, x, y, z, piece, back, props=''):
    """A piece of the furniture mod. Its facing is the side its back stands against."""
    p.set(x, y, z, f"{RF}{piece}[facing={back}{',' + props if props else ''}]")


def bed(p, x, y, z, face, back, near, h):
    p.bed(x, y, z, near(x, z, 'B'), p.pal['bed'])


def chair(p, x, y, z, face, back, near, h):
    side = near(x, z, 'twUkKi')
    rf(p, x, y, z, p.pal['wood'] + '_chair', OPP[side] if side else back, f'tucked={str(bool(side) and (x + z) % 3 == 0).lower()}')


def stool(p, x, y, z, face, back, near, h):
    p.set(x, y, z, f"{CNF}high_stool[color={p.pal['color']},facing={near(x, z, 'UtkKiu') or face}]")


def sofa(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, p.pal['color'] + '_sofa', back, 'shape=default')


def armchair(p, x, y, z, face, back, near, h):
    side = near(x, z, 'eT')
    rf(p, x, y, z, p.pal['color'] + '_sofa', OPP[side] if side else back, 'shape=default')


def bench(p, x, y, z, face, back, near, h):
    p.set(x, y, z, f"{CNF}train_bench[color={p.pal['color']},connected_left=false,connected_right=false,facing={face}]")


def table(p, x, y, z, face, back, near, h):
    """Still laid."""
    p.set(x, y, z, f"{RF}{p.pal['wood']}_table")
    p.set(x, y + 1, z, pick(x, y, z, RF + 'plate', 'candle[candles=2,lit=false]', RF + 'plate', f"{RF}{p.pal['wood']}_cutting_board[facing={back}]", RF + 'plate', 'cake[bites=4]'))


def low_table(p, x, y, z, face, back, near, h):
    p.set(x, y, z, f"{CNF}{p.pal['wood']}_coffee_table[legs=wood]")


def desk(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, p.pal['wood'] + '_desk', back, 'left=false,right=false')
    p.set(x, y + 1, z, pick(x, y, z, f'create:clipboard[face=floor,facing={back},written=true]', f'{RF}computer[facing={back},powered=false]',
                            'candle[candles=1,lit=false]', f'create:clipboard[face=floor,facing={face},written=true]', 'potted_dead_bush'))


def television(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, p.pal['wood'] + '_drawer', back, 'left=false,open=false,right=false')
    rf(p, x, y + 1, z, 'television', back, 'powered=false')


def counter(p, x, y, z, face, back, near, h):
    p.set(x, y, z, p.pal['counter'])


def worktop(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, p.pal['unit'] + '_kitchen_drawer', back, 'open=false')
    if (x + z) % 2:
        p.set(x, y + 1, z, pick(x, y, z, 'flower_pot', RF + 'plate', 'potted_red_mushroom'))


def kitchen_unit(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, p.pal['unit'] + '_kitchen_drawer', back, f'open={str((x + z) % 5 == 0).lower()}')
    rf(p, x, y + 2, z, p.pal['unit'] + '_kitchen_storage_cabinet', back, f'hinge=left,open={str((x + z) % 4 == 0).lower()}')
    things = [f'{p.pal["metal"]}_microwave[facing={back},open=false]', f'{p.pal["wood"]}_storage_jar[facing={back}]', f'{p.pal["metal"]}_toaster[facing={back},powered=false]', f'{p.pal["wood"]}_cutting_board[facing={back}]']
    p.set(x, y + 1, z, RF + things[(x + z * 2) % 4])


def sink(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, p.pal['unit'] + '_kitchen_sink', back)


def stove(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, p.pal['metal'] + '_stove', back, 'open=false')
    rf(p, x, y + 1, z, 'frying_pan', back, 'lit=false')
    rf(p, x, y + 2, z, p.pal['metal'] + '_range_hood', back, 'powered=false')


def fridge(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, p.pal['metal'] + '_freezer', back, 'open=false')
    rf(p, x, y + 1, z, p.pal['metal'] + '_fridge', back, f'open={str((x + z) % 2 == 0).lower()}')


def bookcase(p, x, y, z, face, back, near, h):
    """Some shelves are full, some have gaps."""
    for k in (0, 1):
        if (x * 3 + z * 5 + k) % 3 == 0:
            p.set(x, y + k, z, 'bookshelf')
        else:
            slots = ','.join(f'slot_{i}_occupied={str((x + z * 3 + k * 2 + i * i) % 3 > 0).lower()}' for i in range(6))
            p.set(x, y + k, z, f'chiseled_bookshelf[facing={face},{slots}]')


def goods(p, x, y, z, face, back, near, h):
    """Shop shelf, mostly empty."""
    for k in (0, 1):
        slots = ','.join(f'slot_{i}_occupied={str((x * 5 + z + k * 3 + i) % 7 == 0).lower()}' for i in range(6))
        p.set(x, y + k, z, f'chiseled_bookshelf[facing={face},{slots}]')
    if (x + z) % 3 and h > 3:
        crate(p, x, y + 2, z, face, back, near, h)


def toilet(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, 'white_toilet', back)


def basin(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, 'white_basin', back)


def bath(p, x, y, z, face, back, near, h):
    if 'bath' not in (p.get(x, y, z) or ''):
        side = near(x, z, 'z')
        dx, dz = SIDES[side]
        rf(p, x, y, z, 'white_bath', side, 'type=bottom')
        rf(p, x + dx, y, z + dz, 'white_bath', side, 'type=head')


def shower(p, x, y, z, face, back, near, h):
    p.set(x, y, z, 'smooth_quartz_slab[type=bottom]')
    p.set(x, y + 2, z, f'tripwire_hook[attached=false,facing={face},powered=false]')


def wardrobe(p, x, y, z, face, back, near, h):
    for k in (0, 1):
        rf(p, x, y + k, z, p.pal['chest'] + '_storage_cabinet', back, f"hinge={'left' if x % 2 else 'right'},open={str(k == 0 and (x + z) % 3 == 0).lower()}")


def crate(p, x, y, z, face, back, near, h):
    p.set(x, y, z, f"{CNF}{'cardboard' if (x + z + y) % 3 == 0 else 'wooden'}_crate[facing={face}]")


def crates(p, x, y, z, face, back, near, h):
    p.set(x, y, z, pick(x, y, z, 'create:cardboard_block[axis=x]', f"{RF}{p.pal['wood']}_crate[open=false]", 'create:cardboard_block[axis=z]'))
    crate(p, x, y + 1, z, face, back, near, h)


def luggage(p, x, y, z, face, back, near, h):
    """Packed and left behind."""
    p.set(x, y, z, pick(x, y, z, f'{CNF}cardboard_crate[facing={face}]', f'{CNF}pouf[color=brown,facing={face}]', f'{CNF}wooden_crate[facing={face}]'))


def stall(p, x, y, z, face, back, near, h):
    p.set(x, y, z, f'{CNF}stepped_stall[connected_left=false,connected_right=false,facing={face}]')


def register(p, x, y, z, face, back, near, h):
    p.set(x, y, z, p.pal['counter'])
    p.set(x, y + 1, z, f'{CNF}cash_register[facing={face}]')


def chest(p, x, y, z, face, back, near, h):
    p.set(x, y, z, f'chest[facing={face},type=single]')


def plant(p, x, y, z, face, back, near, h):
    p.set(x, y, z, pick(x, y, z, 'potted_fern', 'potted_dead_bush', 'potted_bamboo', 'potted_oak_sapling'))


def lamp(p, x, y, z, face, back, near, h):
    """Chest of drawers with a lamp."""
    rf(p, x, y, z, p.pal['wood'] + '_drawer', back, f'left=false,open={str((x + z) % 3 == 0).lower()},right=false')
    p.set(x, y + 1, z, f"{RF}{p.pal['color']}_lamp[powered=false]")


def carpet(p, x, y, z, face, back, near, h):
    p.set(x, y, z, p.pal['carpet'])


def toys(p, x, y, z, face, back, near, h):
    p.set(x, y, z, pick(x, y, z, f'{CNF}pouf[color=yellow,facing={face}]', 'lime_carpet', f"{RF}light_blue_stool", 'red_candle[candles=3,lit=false]', 'orange_carpet'))


def mattress(p, x, y, z, face, back, near, h):
    """Somebody slept on the floor here."""
    p.set(x, y, z, pick(x, y, z, 'light_gray_carpet', 'gray_carpet', 'green_carpet'))


def candles(p, x, y, z, face, back, near, h):
    p.set(x, y, z, pick(x, y, z, 'candle[candles=3,lit=false]', 'candle[candles=2,lit=false]'))


def clothes(p, x, y, z, face, back, near, h):
    p.set(x, y, z, pick(x, y, z, 'blue_carpet', 'brown_carpet', 'white_carpet', 'cyan_carpet'))


def notice(p, x, y, z, face, back, near, h):
    p.set(x, y + 1, z, f'create:clipboard[face=wall,facing={face},written=true]')


def rack(p, x, y, z, face, back, near, h):
    """Metal storage rack."""
    p.set(x, y, z, 'iron_bars')
    p.set(x, y + 1, z, 'smooth_stone_slab[type=bottom]')


def bin_(p, x, y, z, face, back, near, h):
    rf(p, x, y, z, 'recycle_bin', back, 'open=true')


def simple(block):
    return lambda p, x, y, z, face, back, near, h: p.set(x, y, z, block.replace('$f', face).replace('$b', back))


FURNITURE = {
    'b': bed, 'c': chair, 'j': stool, 's': sofa, 'a': armchair, 'm': bench, 't': table, 'e': low_table, 'w': desk, 'T': television,
    'k': worktop, 'P': bin_, 'u': counter, 'U': counter, 'K': kitchen_unit, 'n': sink, 'f': stove, 'F': fridge, 'h': bookcase, 'g': goods, 'q': toilet, 'v': basin,
    'z': bath, 'Z': shower, 'G': wardrobe, 'x': crate, 'X': crates, 'L': luggage, 'y': stall, 'i': register, 'C': chest,
    'R': simple('barrel[facing=up,open=false]'), 'p': plant, 'l': lamp, 'r': carpet, 'Y': toys, 'M': mattress, 'N': candles, 'Q': clothes,
    '!': notice, 'J': rack, 'S': simple('spawner'), '1': simple('composter[level=4]'), '2': simple('smithing_table'),
    '3': simple('lectern[facing=$f,has_book=false,powered=false]'), '4': simple('loom[facing=$f]'), '5': simple('fletching_table'),
    '6': simple('cartography_table'), '7': simple('stonecutter[facing=$f]'), '8': simple('grindstone[face=floor,facing=$f]')}


class B(Part):
    def __init__(self, w, h, d, **pal):
        super().__init__(w, h, d)
        self.pal = {**DEFAULT, **pal}
        self.windows, self.outer_doors, self.ground, self.attic, self.levels = [], [], 1, h, set()

    def inside(self, x, y, z):
        return 0 <= x < self.w and 0 <= y < self.h and 0 <= z < self.d

    def put(self, x, y, z, block):
        """Sets a decoration only where nothing stands yet."""
        if self.inside(x, y, z) and self.get(x, y, z) in (None, 'minecraft:air'):
            self.set(x, y, z, block)

    # ---- plans -------------------------------------------------------------------------------------------------
    def plan(self, y, h, rows, floor=None, base=None, extra=None):
        """Walls h high from y up, furniture on y. The layer below becomes floor where the plan is not blank."""
        p, extra = self.pal, extra or {}
        self.levels.add(y)
        grid = {(x, z): c for z, row in enumerate(rows) for x, c in enumerate(row)}
        for z, row in enumerate(rows):
            if z >= self.d or len(row) not in (0, self.w):
                raise ValueError(f'row {z} of the plan at {y} is {len(row)} long, not {self.w}: {row}')
        at = lambda x, z: grid.get((x, z), ' ')
        outside = lambda x, z: next((s for s in ('north', 'south', 'west', 'east') if at(x + SIDES[s][0], z + SIDES[s][1]) in ' _'), None)
        wallside = lambda x, z: next((s for s in ('south', 'north', 'west', 'east') if at(x + SIDES[s][0], z + SIDES[s][1]) in WALLS), 'south')
        near = lambda x, z, cs: next((s for s in SIDES if at(x + SIDES[s][0], z + SIDES[s][1]) in cs), None)
        for (x, z), c in grid.items():
            if c == ' ':
                continue
            if c == '_':
                if y == 1 or floor:
                    self.set(x, y - 1, z, p['porch'])
                continue
            outer = c in '#+WVHDO='
            if y == 1 or c not in '#+WVHDO=':
                self.set(x, y - 1, z, (base or p['base']) if outer else (floor or p['floor']))
            if c in '#+%=':
                self.fill(x, y, z, x, y + h - 1, z, {'#': p['wall'], '+': p['post'], '%': p['inner'], '=': p['base']}[c])
                if c == '#':
                    self.courses(x, y, z, h)
            elif c in 'WVH':
                lo, hi = {'W': (1, 1), 'H': (1, h - 2), 'V': (0, h - 2)}[c]
                self.fill(x, y, z, x, y + h - 1, z, p['wall'])
                self.courses(x, y, z, h)
                self.fill(x, y + lo, z, x, y + hi, z, p['pane'])
                self.windows.append((x, y + lo, z, y + hi, outside(x, z) or 'north'))
            elif c in 'DdOo':
                self.fill(x, y, z, x, y + h - 1, z, p['wall'] if c in 'DO' else p['inner'])
                if c in 'DO':
                    self.courses(x, y, z, h)
                self.fill(x, y, z, x, y + 1, z, 'air')
                self.set(x, y - 1, z, floor or p['floor'])
                if c in 'Dd':
                    out = outside(x, z) if c == 'D' else None
                    face = OPP[out] if out else 'south' if at(x - 1, z) in WALLS and at(x + 1, z) in WALLS else 'east'
                    left = CCW[face]
                    pair = at(x - SIDES[left][0], z - SIDES[left][1]) == c
                    other = at(x + SIDES[left][0], z + SIDES[left][1]) == c
                    self.door(x, y, z, face, p['door'] if c == 'D' else p['idoor'], 'right' if other and not pair else 'left')
                    if out:
                        self.outer_doors.append((x, y, z, out))
            else:
                first = c in 'Bz' and self.get(x, y, z) is not None and any(k in self.get(x, y, z) for k in ('_bed', '_bath'))
                self.fill(x, y + first, z, x, y + h - 1, z, 'air')
                self.furnish(x, y, z, c, extra, wallside(x, z), near, h)

    def courses(self, x, y, z, h):
        """Plinth and band of another material in the outer walls."""
        if self.pal['wains'] and y == self.ground:
            self.set(x, y, z, self.pal['wains'])
        if self.pal['band']:
            self.set(x, y + h - 1, z, self.pal['band'])

    def checker(self, x0, z0, x1, z1, a, b, y=0):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.set(x, y, z, a if (x + z) % 2 else b)

    def tiles(self, x0, z0, x1, z1, block, y=0):
        """Another floor in one room."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if self.get(x, y, z) and 'stairs' not in self.get(x, y, z):
                    self.set(x, y, z, block)

    def furnish(self, x, y, z, c, extra, back, near, h):
        face = OPP[back]
        if c in extra:
            e = extra[c]
            if callable(e):
                e(x, y, z, face)
            else:
                self.set(x, y, z, e.replace('$f', face).replace('$b', back))
        elif c in FURNITURE:
            FURNITURE[c](self, x, y, z, face, back, near, h)
        elif c not in './B':
            raise ValueError(f'unknown plan letter {c!r} at {x},{z}')

    def slab(self, y, rows, block, chars=None, skip=' _'):
        """A ceiling or upper floor over every cell of the plan."""
        for z, row in enumerate(rows):
            for x, c in enumerate(row):
                if c not in skip if chars is None else c in chars:
                    self.set(x, y, z, block)

    def rug(self, x0, z0, x1, z1, y=1, color=None):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if self.get(x, y, z) in (None, 'minecraft:air'):
                    self.set(x, y, z, (color or self.pal['carpet'].replace('_carpet', '')) + '_carpet')

    def board_up(self, x, y, z, inside, wood='spruce'):
        """Planks nailed over a window or door from the inside; (x, y, z) is the cell in front of it."""
        for k in range(2):
            self.set(x, y + k, z, f'{wood}_trapdoor[facing={inside},half=bottom,open=true]')

    def laundry(self, x0, x1, y, z):
        """Clothes line along x between two posts."""
        for x in (x0, x1):
            self.fill(x, y, z, x, y + 1, z, self.pal['fence'])
        for x in range(x0 + 1, x1):
            self.set(x, y + 1, z, 'chain[axis=x]')
            if (x - x0) % 4 != 2:
                self.set(x, y, z, f"create:{pick(x, 0, z, 'white', 'light_blue', 'red', 'white')}_sail[facing=north]")

    def lamp(self, x, y, z, drop=0):
        """Dead ceiling lamp hanging below the block at y."""
        for i in range(drop):
            self.set(x, y - 1 - i, z, 'chain[axis=y]')
        if drop:
            self.set(x, y - 1 - drop, z, 'redstone_lamp[lit=false]')
        else:
            self.set(x, y - 1, z, RF + 'light_ceiling_light[face=ceiling,facing=north,powered=false]')

    def flight(self, x, y, z, facing, n, block=None, width=1, clear=4, under=None):
        """n steps climbing towards facing from (x, y, z), with the slab above opened."""
        block = block or self.pal['steps'] or shade(self.pal['floor'], 'stairs')
        dx, dz = SIDES[facing]
        for k in range(width):
            for i in range(n):
                cx, cz = x + dx * i + abs(dz) * k, z + dz * i + abs(dx) * k
                self.set(cx, y + i, cz, f'{block}[facing={facing},half=bottom]')
                if under:
                    for yy in range(y, y + i):
                        self.set(cx, yy, cz, under)
                elif i:
                    self.set(cx, y + i - 1, cz, f'{block}[facing={OPP[facing]},half=top]')
                for up in range(1, clear + 1):
                    if y + i + up < self.h and i < n - 1:
                        self.set(cx, y + i + up, cz, 'air')

    def ladder(self, x, y0, z, y1, facing):
        for y in range(y0, y1 + 1):
            self.set(x, y, z, f'ladder[facing={facing}]')

    # ---- facades -----------------------------------------------------------------------------------------------
    def sides(self, x0, x1, z0, z1, y=1, pane=None, post=True, high=2):
        """Pairs of windows and wall posts along two blind side walls, wherever no furniture stands in the way."""
        p = self.pal
        free = lambda x, z: all(soft(self.get(x, k, z)) for k in (y + 1, y + 2)) and not soft(self.get(x, y - 1, z))
        for x, i, out in ((x0, x0 + 1, 'west'), (x1, x1 - 1, 'east')):
            z = z0 + 1
            while z < z1 - 1:
                wall = [self.get(x, k, zz) for zz in (z, z + 1) for k in (y, y + 1, y + 2)]
                if all(b and is_solid(b) for b in wall) and free(i, z) and free(i, z + 1):
                    for zz in (z, z + 1):
                        self.fill(x, y + 3 - high, zz, x, y + 2, zz, pane or p['pane'])
                        self.windows.append((x, y + 3 - high, zz, y + 2, out))
                    if post and z + 3 < z1 and self.get(x, y + 1, z + 2) and is_solid(self.get(x, y + 1, z + 2)):
                        self.fill(x, y, z + 2, x, y + 2, z + 2, p['post'])
                    z += 4
                else:
                    z += 1

    def dress(self, only=None, skip=(), boxes=False):
        """Sills and shutters on the outside of every window so far."""
        p = self.pal
        cells = {(x, y1, z) for x, _, z, y1, _ in self.windows}
        for x, y0, z, y1, out in self.windows:
            if only and out not in only or out in skip:
                continue
            dx, dz = SIDES[out]
            if p['sill']:
                kind = f"[facing={out},half=top,open=false]" if 'trapdoor' in p['sill'] else '[type=top]' if 'slab' in p['sill'] else f'[facing={OPP[out]},half=top]'
                self.put(x + dx, y0 - 1, z + dz, p['sill'] + kind)
                if boxes and (x + z) % 2:
                    self.put(x + dx, y0, z + dz, 'potted_fern')
            if p['shutter']:
                sx, sz = SIDES[CW[out]]
                for k in (1, -1):
                    wx, wz = x + sx * k, z + sz * k
                    if (wx, y1, wz) in cells or not self.inside(wx, y0, wz) or self.get(wx, y0, wz) is None:
                        continue
                    for y in range(y0, y1 + 1):
                        self.put(wx + dx, y, wz + dz, f"{p['shutter']}[facing={out},half=bottom,open=true]")
        self.windows = []

    def porch(self, x0, x1, z, y=1, h=3, posts=(), rail=True, gaps=(), post=None, fence=None):
        """Posts and a fence along one row; gaps are x positions without fence."""
        fence = fence or self.pal['fence']
        for x in range(x0, x1 + 1):
            if x in posts:
                self.fill(x, y, z, x, y + h - 1, z, post or fence)
            elif rail and x not in gaps:
                self.put(x, y, z, fence)

    def step(self, x, z, block='stone_brick_slab', y=1):
        self.set(x, y, z, f'{block}[type=bottom]')

    # ---- roofs -------------------------------------------------------------------------------------------------
    def gable(self, x0, z0, x1, z1, y, axis='x', walls=(), roof=None, cap=None, verge=None, fill=None, steep=False, open_=False, lining=None):
        """Pitched roof with the ridge along axis. walls are the coordinates of the end walls to fill below it."""
        p = self.pal
        roof, cap, verge, fill = roof or p['roof'], cap or p['cap'], verge or p['verge'], fill or p['gable'] or p['wall']
        a0, a1, b0, b1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1)
        lo, hi = ('south', 'north') if axis == 'x' else ('east', 'west')
        put = lambda a, yy, b, block: self.set(*((a, yy, b) if axis == 'x' else (b, yy, a)), block)
        rise, n = 2 if steep else 1, (b1 - b0) // 2
        odd = (b1 - b0) % 2 == 0
        for i in range((b1 - b0 + 1) // 2):
            yy = y + i * rise - (steep and i > 0)
            for a in range(a0, a1 + 1):
                s = verge if a in (a0, a1) else roof
                for b, f in ((b0 + i, lo), (b1 - i, hi)):
                    if steep and i:
                        put(a, yy, b, shade_block(s))
                        put(a, yy + 1, b, f'{s}[facing={f},half=bottom]')
                    else:
                        put(a, yy, b, f'{s}[facing={f},half=bottom]')
            for a in walls if i else ():
                for b in range(b0 + i + 1, b1 - i):
                    for k in range(rise):
                        put(a, yy + k, b, fill)
        top = y + n * rise - bool(steep)
        for a in range(a0, a1 + 1):
            if odd:
                put(a, top, b0 + n, f'{shade_slab(verge) if a in (a0, a1) else cap}[type=bottom]')
        return top

    def low(self, x0, z0, x1, z1, y, axis='x', walls=(), slab=None, edge=None, fill=None):
        """Shallow slab roof, half a block per step. y is the layer that rests on the walls."""
        p = self.pal
        slab, edge, fill = slab or p['cap'], edge or shade_slab(p['verge']), fill or p['gable'] or p['wall']
        a0, a1, b0, b1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1)
        put = lambda a, yy, b, block: self.set(*((a, yy, b) if axis == 'x' else (b, yy, a)), block)
        for b in range(b0, b1 + 1):
            half = min(b - b0, b1 - b) + 1
            yy = y - 1 + half // 2
            for a in range(a0, a1 + 1):
                kind = 'double' if a in walls and half % 2 and half > 1 else 'top' if half % 2 else 'bottom'
                put(a, yy, b, f"{edge if a in (a0, a1) else slab}[type={kind}]")
            for a in walls:
                for k in range(y, yy):
                    put(a, k, b, fill)

    def cover(self, kind, x0, z0, x1, z1, y, axis='x', front=1, back=1, side=1, ceiling=True):
        """A whole roof for the walls x0..x1, z0..z1 whose top layer is y - 1."""
        p = self.pal
        a = (x0 - side, z0 - front, x1 + side, z1 + back)
        walls = (x0, x1) if axis == 'x' else (z0, z1)
        if kind == 'flat':
            self.fill(x0, y, z0, x1, y, z1, p['roofing'])
            self.parapet(x0, z0, x1, z1, y + 1, p['wall'], p['cap'] + '[type=bottom]')
            for x in (x0, x1):
                for z in (z0, z1):
                    self.set(x, y + 2, z, p['band'] or p['wall'])
            return
        if kind == 'gable':
            self.gable(*a, y - 1, axis, walls)
        elif kind == 'steep':
            self.gable(*a, y - 1, axis, walls, steep=True)
        elif kind == 'low':
            self.low(*a, y, axis, walls)
        elif kind == 'hip':
            self.hip(*a, y - 1)
        for x in range(x0, x1 + 1):  # close the gap between the wall and the slope
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    yy = y
                    while yy < self.h and self.get(x, yy, z) in (None, 'minecraft:air'):
                        yy += 1
                    if yy < self.h:
                        if 'type=top' in self.get(x, yy, z):
                            self.set(x, yy, z, self.get(x, yy, z).replace('type=top', 'type=double'))
                        for k in range(y, yy):
                            self.set(x, k, z, p['gable'] or p['wall'])
                    if 'type=top' in (self.get(x, y - 1, z) or ''):
                        self.set(x, y - 1, z, self.get(x, y - 1, z).replace('type=top', 'type=double'))
        if ceiling:
            self.attic = y
            for x in range(x0 + 1, x1):
                for z in range(z0 + 1, z1):
                    if self.get(x, y, z) is None:
                        self.set(x, y, z, p['ceiling'] or p['inner'])
    def shed(self, x0, z0, x1, z1, y, low='north', slab=None, edge=None, half=0):
        """One slope, lowest at the given side, half a block per step; half=1 starts in the upper half of layer y."""
        slab, edge = slab or self.pal['cap'], edge or shade_slab(self.pal['verge'])
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                i = {'north': z - z0, 'south': z1 - z, 'west': x - x0, 'east': x1 - x}[low] + half
                side = x in (x0, x1) if low in ('north', 'south') else z in (z0, z1)
                self.set(x, y + i // 2, z, f"{edge if side else slab}[type={'top' if i % 2 else 'bottom'}]")

    def cross_gable(self, xc, half, z0, zwall, y, depth=12, window=True, fill=None):
        """A gable towards the street that runs back into the main roof. xc is its middle, half its half width."""
        p = self.pal
        for z in range(z0, z0 + depth):
            if any(self.get(xc, yy, z) for yy in range(y + half, self.h)):
                break
            for x in range(xc - half, xc + half + 1):
                i = half - abs(x - xc)
                top = max((yy for yy in range(self.h) if self.get(x, yy, z)), default=-1)
                verge = z == z0
                if i < half and top < y + i:
                    self.set(x, y + i, z, f"{p['verge'] if verge else p['roof']}[facing={'east' if x < xc else 'west'},half=bottom]")
                elif i == half and top < y + i:
                    self.set(x, y + i, z, f"{shade_slab(p['verge']) if verge else p['cap']}[type=bottom]")
                if z == zwall and i:
                    self.fill(x, y, z, x, y + i - 1, z, fill or p['gable'] or p['wall'])
        if window and half > 3:
            self.set(xc, y + 1, zwall, p['pane'])
            self.put(xc, y, zwall - 1, f"{p['sill']}[facing=north,half=top,open=false]")

    def lift(self, n, post, steps=(), stair='spruce_stairs', every=3, front=0, back=0):
        """Raises everything on posts. steps are (x, z, facing) of the lowest step of each flight."""
        self.cells = {(x, y, z + front): b for (x, y, z), b in self.cells.items()}
        self.d += front + back
        floor = [(x, z) for x, y, z in self.cells if y == 0]
        self.cells = {(x, y + n, z): b for (x, y, z), b in self.cells.items()}
        self.h += n
        self.attic += n
        self.levels = {y + n for y in self.levels}
        cells = set(floor)
        for x, z in floor:
            edge = any((x + dx, z + dz) not in cells for dx, dz in SIDES.values())
            corner = sum((x + dx, z + dz) not in cells for dx, dz in SIDES.values()) > 1
            if corner or edge and (x + z) % every == 0 or x % 4 == 2 and z % 4 == 2:
                self.fill(x, 0, z, x, n - 1, z, post)
        for x, z, facing in steps:
            dx, dz = SIDES[facing]
            for i in range(n):
                self.set(x + dx * i, 1 + i, z + dz * i, f'{stair}[facing={facing},half=bottom]')
                if self.get(x + dx * i, 2 + i, z + dz * i) and not soft(self.get(x + dx * i, 2 + i, z + dz * i)):
                    self.set(x + dx * i, 2 + i, z + dz * i, 'air')

    def hip(self, x0, z0, x1, z1, y, roof=None, cap=None):
        roof, cap = roof or self.pal['roof'], cap or self.pal['cap']
        while x0 < x1 and z0 < z1:
            for x in range(x0, x1 + 1):
                self.set(x, y, z0, f'{roof}[facing=south,half=bottom]')
                self.set(x, y, z1, f'{roof}[facing=north,half=bottom]')
            for z in range(z0 + 1, z1):
                self.set(x0, y, z, f'{roof}[facing=east,half=bottom]')
                self.set(x1, y, z, f'{roof}[facing=west,half=bottom]')
            x0, z0, x1, z1, y = x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1
        if x0 <= x1 and z0 <= z1:
            self.fill(x0, y, z0, x1, y, z1, f'{cap}[type=bottom]')

    def parapet(self, x0, z0, x1, z1, y, block, cap=None, h=1):
        self.ring(x0, y, z0, x1, y + h - 1, z1, block)
        if cap:
            self.ring(x0, y + h, z0, x1, y + h, z1, cap)

    def chimney(self, x, z, y0, y1, block='bricks'):
        self.fill(x, y0, z, x, y1, z, block)
        self.set(x, y1 + 1, z, 'flower_pot' if block == 'bricks' else 'cobblestone_wall')

    def solar(self, x0, z0, x1, z1, y):
        """Solar panels lying on the roof."""
        self.fill(x0, y, z0, x1, y, z1, 'daylight_detector[inverted=false,power=0]')

    def rails(self, y, cells, fence=None):
        for x, z in cells:
            self.put(x, y, z, fence or self.pal['fence'])

    def ac(self, x, y, z):
        """Rooftop air conditioner."""
        self.fill(x, y, z, x + 1, y, z + 1, IA + 'iron_sheetmetal')
        self.set(x, y + 1, z, 'smooth_stone_slab[type=bottom]')
        self.set(x + 1, y + 1, z + 1, 'smooth_stone_slab[type=bottom]')
        self.set(x + 1, y, z, IA + 'metal_vent')

    def false_front(self, x0, x1, z, y, rows, blocks):
        """Shaped facade above the roof line, drawn top row first."""
        for i, row in enumerate(rows):
            for k, c in enumerate(row):
                if c != ' ':
                    self.set(x0 + k, y + len(rows) - 1 - i, z, blocks[c])

    # ---- finishing ---------------------------------------------------------------------------------------------
    def finish(self):
        solid = lambda b: b is not None and is_solid(b)
        get = self.get
        for (x, y, z), block in list(self.cells.items()):
            name, props = split(block)
            if name.endswith('tripwire_hook'):  # hang the shower head on a wall that can hold it
                walls = [s for s in SIDES if solid(get(x + SIDES[s][0], y, z + SIDES[s][1]))]
                self.cells[x, y, z] = f'minecraft:tripwire_hook[attached=false,facing={OPP[walls[0]]},powered=false]' if walls else 'minecraft:air'
                continue
            short = name.split(':')[1]
            if short.endswith('_stairs') and 'catwalk' not in short:
                props['shape'] = self.stair_shape(x, y, z, props)
            elif short.endswith(('_table',)) and name.startswith(CNF) and 'legs' in props:
                for s, (dx, dz) in SIDES.items():
                    props[s] = str((get(x + dx, y, z + dz) or '').split('[')[0] == name).lower()
            elif name.startswith(RF) and short.endswith('_table'):
                for s, (dx, dz) in SIDES.items():
                    props[s] = str((get(x + dx, y, z + dz) or '').split('[')[0] == name).lower()
            elif name.startswith(RF) and short.endswith(('_sofa', '_desk', '_drawer')) and 'kitchen' not in short:
                f = props['facing']
                same = [(get(x + SIDES[s][0], y, z + SIDES[s][1]) or '').split('[')[0] == name and f'facing={f}' in get(x + SIDES[s][0], y, z + SIDES[s][1]) for s in (CW[f], CCW[f])]
                if short.endswith('_sofa'):
                    props['shape'] = 'middle' if all(same) else 'left' if same[0] else 'right' if same[1] else 'default'
                else:
                    props['left'], props['right'] = str(same[0]).lower(), str(same[1]).lower()
            elif short in ('sofa', 'train_bench', 'stepped_stall'):
                f = props['facing']
                for key, s in (('left', CCW[f]), ('right', CW[f])):
                    other = get(x + SIDES[s][0], y, z + SIDES[s][1]) or ''
                    joined = other.split('[')[0] == name and f'facing={f}' in other
                    if short == 'sofa':
                        props[key] = 'none' if joined else 'arm'
                    else:
                        props['connected_' + key] = str(joined).lower()
            elif short.endswith(('_fence', '_pane', '_bars', '_wall')):
                fence, wall = short.endswith('_fence'), short.endswith('_wall')
                for s, (dx, dz) in SIDES.items():
                    other = get(x + dx, y, z + dz)
                    on = False
                    if other:
                        o, op = split(other)
                        gate = o.endswith('_fence_gate') and op['facing'] in (CW[s], CCW[s])
                        back = o.endswith('_stairs') and op.get('facing') == OPP[s]
                        same = o.endswith('_fence') if fence else o.endswith(('_pane', '_bars', '_wall'))
                        on = same or solid(other) or back or gate and (fence or wall)
                    if wall:
                        above = get(x, y + 1, z)
                        props[s] = ('tall' if solid(above) else 'low') if on else 'none'
                    else:
                        props[s] = str(on).lower()
                if wall:
                    props['up'] = 'true'
            else:
                continue
            self.cells[x, y, z] = join(name, props)
        top = {}
        for x, y, z in self.cells:
            top[x, z] = max(top.get((x, z), 0), y)
        for (x, z), t in top.items():
            for y in range(1, t):
                if (x, y, z) not in self.cells:
                    self.cells[x, y, z] = 'minecraft:air'
        return self

    def stair_shape(self, x, y, z, props):
        f, half = props['facing'], props.get('half', 'bottom')

        def stair(side):
            b = self.get(x + SIDES[side][0], y, z + SIDES[side][1])
            n, q = split(b) if b else ('', {})
            return q if n.endswith('_stairs') and 'catwalk' not in n and q.get('half', 'bottom') == half else None

        def free(side):
            q = stair(side)
            return q is None or q['facing'] != f

        q = stair(f)
        if q and q['facing'] not in (f, OPP[f]) and free(OPP[q['facing']]):
            return 'outer_left' if q['facing'] == CCW[f] else 'outer_right'
        q = stair(OPP[f])
        if q and q['facing'] not in (f, OPP[f]) and free(q['facing']):
            return 'inner_left' if q['facing'] == CCW[f] else 'inner_right'
        return 'straight'


def shade_slab(stairs):
    return stairs.replace('_stairs', '_slab')


def shade_block(stairs):
    """Full block that belongs to a stairs block."""
    name = full(stairs)[:-len('_stairs')]
    space, short = name.split(':')
    if space == 'minecraft':
        if short in ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'warped', 'crimson', 'bamboo'):
            return name + '_planks'
        if short.endswith(('brick', 'tile')):
            return name + 's'
    if space == 'create' and short.endswith(('brick', 'tile', 'shingle')):
        return name + 's'
    return name


NOT_SOLID = ('_slab', '_stairs', '_carpet', '_door', '_trapdoor', '_bed', 'chair', 'chain', 'ladder', 'air', 'vine', 'sofa', 'stool', '_sign',
             'button', 'railing', 'chest', 'cobweb', '_fence_gate', '_fence', '_pane', '_bars', '_wall', 'candle', 'cauldron', 'bench', 'register',
             'banner', 'water', 'wheat', 'carrots', 'potatoes', 'beetroots', 'flower_pot', '_crate', 'stall', 'farmland', 'leaves', 'hook', 'lectern',
             'grindstone', 'stonecutter', 'composter', 'campfire', 'bush', 'grass', 'pouf', 'recliner', 'lever', 'dirt_path', 'rod', 'decorated_pot',
             'scaffolding', 'clipboard', 'cake', 'spawner', 'cactus', 'sugar_cane', 'snow', 'catwalk', 'truss')


def is_solid(block):
    n = block.split('[')[0].split(':')[1]
    return not (n.endswith(NOT_SOLID) or n.startswith('potted_') or block.startswith((CNF, RF)))


# ---- checks ------------------------------------------------------------------------------------------------------
_states = {}


def states(block):
    """Property values listed in the block's blockstate file, or None when the block does not exist."""
    if not _states:
        want = ('minecraft', 'create', 'tfmg', 'i_architecture', 'factory_blocks', 'create_new_furnitures', 'refurbished_furniture')
        for jar in [str(Path.home() / 'curseforge/minecraft/Install/versions/1.21.1/1.21.1.jar')] + glob.glob(str(Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages/mods/*.jar')) + glob.glob('tmoa-mods/cities/extra-mods/*.jar'):
            with zipfile.ZipFile(jar) as z:
                for n in z.namelist():
                    q = n.split('/')
                    if len(q) == 4 and q[0] == 'assets' and q[2] == 'blockstates' and q[1] in want and n.endswith('.json'):
                        _states.setdefault(q[1] + ':' + q[3][:-5], z.read(n))
    data = _states.get(block)
    if isinstance(data, bytes):
        j, props = json.loads(data), defaultdict(set)
        for k in j.get('variants', {}):
            for pair in k.split(','):
                if '=' in pair:
                    a, b = pair.split('=')
                    props[a].add(b)
        for m in j.get('multipart', []):
            w = m.get('when', {})
            for c in w.get('OR', w.get('AND', [w])):
                for a, b in c.items():
                    props[a] |= set(str(b).lower().split('|'))
        data = _states[block] = dict(props)
    return data


HIDDEN = {  # properties that change nothing in the picture, so the blockstate file does not list them
    'lit': {'true', 'false'}, 'powered': {'true', 'false'}, 'type': {'single', 'left', 'right'}, 'facing': set(SIDES), 'part': {'head', 'foot'},
    'attached': {'true', 'false'}, 'has_book': {'true', 'false'}, 'persistent': {'true'}, 'level': {str(i) for i in range(16)}, 'in_wall': {'true', 'false'},
    'power': {'0'}, 'rotation': {str(i) for i in range(16)}, 'distance': {'1'}, 'half': {'lower', 'upper'}, 'cracked': {'false'}, 'age': {str(i) for i in range(16)}, 'layers': {'1'}}
BANNED = ('_ore', 'casing', 'generator', 'workbench', 'toolbox', 'brass', 'beacon', 'diamond', 'gold', 'emerald', 'netherite', 'iron_block', 'copper_block', 'anvil', 'jukebox', 'enchant', 'ender_chest',
          'lantern', 'glowstone', 'shroomlight', 'froglight', 'sand', 'gravel', 'concrete_powder', 'torch', 'lapis', 'brewing', 'zinc')


def soft(b):
    if b is None:
        return True
    n = b.split('[')[0].split(':')[1]
    if n == 'iron_door' and 'open=false' in b:
        return False
    if n.endswith('_trapdoor'):
        return 'open=true' in b
    if n.endswith('_fence_gate'):
        return True
    return n.endswith(SOFT) or n == 'water' or n.startswith('tripwire')


def check(p, name):
    out, get = [], p.get
    counts = defaultdict(int)
    for (x, y, z), b in p.cells.items():
        n, props = split(b)
        s = n.split(':')[1]
        known = states(n)
        if known is None:
            out.append(f'no such block {n}')
            continue
        for k, v in props.items():
            if v not in known.get(k, set()) and v not in HIDDEN.get(k, set()):
                if not (v in ('false', 'none', '0') or k == 'up'):
                    out.append(f'bad state {b}')
        if any(q in s for q in BANNED) and 'sandstone' not in s and 'sandy' not in s and s not in ('damaged_anvil',):
            out.append(f'banned {n}')
        counts['box'] += s in ('chest', 'barrel')
        counts['spawner'] += s == 'spawner'
        below, above = get(x, y - 1, z), get(x, y + 1, z)
        need = None
        if s.endswith(('_carpet', '_door')) and not s.endswith('trapdoor') and props.get('half') != 'upper' or s.startswith('potted_') or s in ('flower_pot', 'short_grass', 'fern'):
            need = y > 0 and (below in (None, 'minecraft:air') or split(below)[0].endswith(('_carpet',)))
        if s == 'ladder' or s.endswith(('_wall_sign', '_wall_banner', 'tripwire_hook')):
            dx, dz = SIDES[OPP[props['facing']]]
            q = get(x + dx, y, z + dz)
            need = q is None or not is_solid(q)
        if s in ('wheat', 'carrots', 'potatoes', 'beetroots'):
            need = not (below or '').startswith('minecraft:farmland')
        if s == 'farmland':
            need = above is not None and is_solid(above)
        if s == 'chain' and props.get('axis') == 'y':
            need = above in (None, 'minecraft:air')
        if need:
            out.append(f'unsupported {s} at {x},{y},{z}')
        if s.endswith('_bed') and props['part'] == 'foot':
            dx, dz = SIDES[props['facing']]
            if 'part=head' not in (get(x + dx, y, z + dz) or ''):
                out.append(f'half a bed at {x},{y},{z}')
            counts['bed'] += 1
    if not 1 <= counts['box'] <= getattr(p, 'most', 2):
        out.append(f"{counts['box']} containers")
    if counts['spawner'] > getattr(p, 'swarm', 1):
        out.append('too many spawners')
    out += walk(p)
    if out:
        print(f'{name}:', *sorted(set(out)), sep='\n    ')
    return counts


def walk(p):
    """Walks in from the street without jumping and lists covered floor that cannot be reached."""
    get = p.get
    clear = lambda x, y, z: not (0 <= x < p.w and 0 <= z < p.d and 0 <= y < p.h) or soft(get(x, y, z))

    def stand(x, y, z):
        if y < 1 or not (clear(x, y, z) and clear(x, y + 1, z)):
            return False
        if not (0 <= x < p.w and 0 <= z < p.d):
            return y == 1
        b = get(x, y - 1, z)
        return not soft(b) if y > 1 else b is None or not soft(b)

    start = [(x, 1, -1) for x in range(-1, p.w + 1)]
    seen, todo = set(start), list(start)
    while todo:
        x, y, z = todo.pop()
        here = get(x, y, z) or ''
        moves = [(x + dx, z + dz) for dx, dz in SIDES.values()]
        if 'ladder' in here or 'ladder' in (get(x, y - 1, z) or ''):
            for yy in (y + 1, y - 1):
                if (x, yy, z) not in seen and clear(x, yy, z):
                    seen.add((x, yy, z))
                    todo.append((x, yy, z))
        for nx, nz in moves:
            if not (-1 <= nx <= p.w and -1 <= nz <= p.d):
                continue
            for ny in (y + 1, y, y - 1, y - 2, y - 3):
                if (nx, ny, nz) in seen or not stand(nx, ny, nz):
                    continue
                if ny == y + 1:
                    under = split(get(nx, y, nz) or 'air')
                    if not under[0].endswith(('_stairs', '_slab')) or not clear(x, y + 2, z):
                        continue
                    if under[0].endswith('_stairs') and under[1].get('half') == 'bottom':
                        dx, dz = SIDES[under[1]['facing']]
                        if (nx - dx, nz - dz) != (x, z) and get(x, y, z) is None:
                            continue
                elif ny < y and not all(clear(nx, k, nz) for k in range(ny, y + 2)):
                    continue
                seen.add((nx, ny, nz))
                todo.append((nx, ny, nz))
    roofed = lambda x, y, z: any(not soft(get(x, k, z)) for k in range(y + 2, p.h))
    lost = [(x, y, z) for x in range(1, p.w - 1) for z in range(1, p.d - 1) for y in range(1, p.h - 1)
            if stand(x, y, z) and (x, y, z) not in seen and roofed(x, y, z) and get(x, y - 1, z) and is_solid(get(x, y - 1, z)) and y <= p.attic and (y in p.levels or not p.levels)]
    groups = []
    while lost:
        todo, group = [lost.pop()], []
        while todo:
            c = todo.pop()
            group.append(c)
            for q in [q for q in lost if abs(q[0] - c[0]) + abs(q[1] - c[1]) + abs(q[2] - c[2]) == 1]:
                lost.remove(q)
                todo.append(q)
        groups.append(group)
    return [f'cannot reach {len(g)} cells near {min(g)}' for g in groups if len(g) > 2]


def family(a, b, kinds=('', 'stairs', 'slab', 'fence', 'trapdoor', 'door')):
    """Swaps for one wood or colour in every shape."""
    out = {}
    for k in kinds:
        if k == '':
            for t in ('_planks',):
                out[full(a + t)] = full(b + t)
        else:
            out[full(f'{a}_{k}')] = full(f'{b}_{k}')
    return out


BUILT = []


def rubble(p):
    """What this building breaks down to: its own five most common full blocks, earth and some stone."""
    count = defaultdict(int)
    for (x, y, z), b in p.cells.items():
        n = b.split('[')[0]
        if y and is_solid(b) and not n.endswith(('concrete_powder', 'sand', 'glass', 'bookshelf', 'barrel', 'hay_block', '_lamp', 'pumpkin', 'cardboard_block', 'detector')):
            count[n] += 1
    top = sorted(count, key=lambda n: (-count[n], n))[:5]
    return top + top[:2] + ['minecraft:coarse_dirt', 'minecraft:cobblestone']


def done(p, name, **info):
    p.finish()
    info.setdefault('rubble', rubble(p))
    counts = check(p, name)
    variants = info.pop('variants', None)
    for v in variants or []:
        for a, b in v.items():
            if states(full(b)) is None:
                print(f'{name}: variant uses unknown block {b}')
    if variants:
        info['variants'] = variants
    building(name, p, **info)
    BUILT.append((name, p.w, p.d, p.h, info.get('category'), info.get('styles'), counts['bed']))
