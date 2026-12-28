"""Drawing aids for the big-city buildings: furniture, floor plans written as text, tower shells, checks.

Furniture is placed only through the functions in FURNITURE, so another furniture mod needs changes here only.

Floor plan letters
  outside   ' ' nothing   'e' ledge (top slab)   'A' air conditioner   '~' balcony   '`' paving
  facade    '#' wall   '=' window with sill   '_' window to the floor   'D' glass door to a balcony   '|' pier in the accent material
  inside    '+' wall   'I' bars   'J' barred door   'G' glass wall   'd' door   'E' entrance door   ':' opening   '*' filled in by code   '@' solid shaft
            '0' open lift shaft   '!' lift door   '.' floor   ',' rug
  bath      't' toilet  'w' basin  'u' bath (foot) 'U' bath (taps)  'o' shower  'q' bin
  kitchen   'K' worktop  'k' sink  'O' stove  'F' fridge
  bedroom   'b' bed (foot) 'B' bed (head)  'm' 'M' mattress on the floor  'n' nightstand with lamp  'R' wardrobe
  living    'S' sofa  'a' armchair  'c' coffee table  'V' television  'T' table  'C' chair  'h' bookshelf  'L' floor lamp  'p' plant
  office    'P' desk  'H' desk with computer  'f' filing drawer  'N' notice on the wall behind
  shop      's' display stall  'i' stocked shelf  'X' till  '-' counter  'W' stool
  units     '2' treadmill  '3' mat  '4' weights  '5' punch bag  '8' mirror with '6' barber's chair in front  '7' clothes stand
  traces    'x' crates  'g' luggage  'j' toys  'l' candles  'v' laundry  'Q' barricade  'z' cold campfire  'Y' curtain
  roof      '1' machine room equipment
  loot      '$' chest  '&' barrel  '%' spawner
"""
import os

import units
from kit import AIR, SIDES, Part, building, full, rng, split

T, M, F, A, R, B, C = 'tfmg:', 'minecraft:', 'create_new_furnitures:', 'i_architecture:', 'refurbished_furniture:', 'factory_blocks:', 'create:'
DIRS = ('north', 'east', 'south', 'west')
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
SHAPES = ('', '_slab', '_stairs', '_wall')
LIMIT = 200
PROBLEMS = []


def cw(d, n=1):
    return DIRS[(DIRS.index(d) + n) % 4]


def st(block, facing, half='bottom'):
    return f'{full(block)}_stairs[facing={facing},half={half}]'


def slab(block, kind='bottom'):
    return f'{full(block)}_slab[type={kind}]'


def paint(base, *colours):
    """Colour variants: swaps concrete, slabs, stairs and walls of one colour."""
    return [{f'{T}{base}_concrete{s}': f'{T}{c}_concrete{s}' for s in SHAPES} for c in (base,) + colours]


def swap(**blocks):
    """swap(old=new) with names of tfmg concrete, or full ids given as pairs."""
    out = {}
    for old, new in blocks.items():
        for s in SHAPES:
            out[f'{T}{old}_concrete{s}'] = f'{T}{new}_concrete{s}'
    return out


PAL = dict(
    wall=M + 'white_concrete', facade=T + 'light_gray_concrete', accent=T + 'gray_concrete', band=T + 'concrete', sill=T + 'gray_concrete', lintel=None,
    glass=M + 'gray_stained_glass_pane', big=M + 'gray_stained_glass', rail='glass', bdoor=A + 'folding_metal_door',
    door=M + 'birch_door', entrance=M + 'dark_oak_door', slab=T + 'concrete', live=M + 'birch_planks', bed=M + 'light_gray_wool', wet=A + 'ceramic_floortiles',
    hall=M + 'polished_andesite', work=M + 'gray_wool', balcony=M + 'smooth_stone', wood='oak', wood2='spruce', soft='gray', soft2='light_blue',
    counter=M + 'smooth_quartz', kitchen='white', metal='light', lamp='white', blanket=('blue', 'red', 'green', 'gray', 'white', 'cyan', 'orange'),
    frame=(), infill=None, stripe=None, party=T + 'concrete',
    glasswall=M + 'light_gray_stained_glass_pane', cloth=('white', 'light_blue', 'red', 'yellow'), lights=True)


# ---------------------------------------------------------------- furniture; w is the side of the wall behind the piece

def toilet(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["kitchen"]}_toilet[facing={w}]')


def basin(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["kitchen"]}_basin[facing={w}]')


def shower(p, x, y, z, w, q, o):
    p.set(x, y, z, M + 'white_carpet')
    p.set(x, y + 2, z, f'{M}tripwire_hook[facing={OPP[w]}]')


def bin_(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}recycle_bin[facing={w},open=false]')


def worktop(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["wood"]}_{q.choice(["kitchen_drawer", "kitchen_storage_cabinet", "kitchen_cabinetry"])}[facing={w}]')
    top = q.random()
    for limit, item in ((.18, f'{R}{o["metal"]}_microwave[facing={w},open=false]'), (.3, f'{R}{o["metal"]}_toaster[facing={w}]'),
                        (.45, f'{R}{o["wood"]}_cutting_board[facing={w}]'), (.6, f'{R}{o["wood"]}_storage_jar[facing={w}]'), (.7, M + 'potted_fern')):
        if top < limit:
            p.set(x, y + 1, z, item)
            break
    if q.random() < .75 and p.wall_at(x, y + 2, z, w):
        p.set(x, y + 2, z, f'{R}{o["wood"]}_kitchen_cabinetry[facing={w},shape=default]')


def sink(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["wood"]}_kitchen_sink[facing={w}]')


def stove(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["metal"]}_stove[facing={w},open={"true" if q.random() < .2 else "false"}]')
    if q.random() < .7:
        p.set(x, y + 1, z, f'{R}frying_pan[facing={w}]')
    if p.wall_at(x, y + 2, z, w):
        p.set(x, y + 2, z, f'{R}{o["metal"]}_range_hood[facing={w}]')


def fridge(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["metal"]}_freezer[facing={w},open=false]')
    p.set(x, y + 1, z, f'{R}{o["metal"]}_fridge[facing={w},open={"true" if q.random() < .3 else "false"}]')


def nightstand(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["wood"]}_drawer[facing={w}]')
    p.set(x, y + 1, z, f'{R}{o["lamp"]}_lamp[powered=false]')


def wardrobe(p, x, y, z, w, q, o):
    for h in (0, 1):
        p.set(x, y + h, z, f'{R}{o["wood2"]}_storage_cabinet[facing={w},hinge=left,open={"true" if q.random() < .3 else "false"}]')


def armchair(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["soft2"]}_sofa[facing={w},shape=default]')


def coffee_table(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{F}{o["wood"]}_coffee_table[legs=wood]')


def television(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["wood2"]}_drawer[facing={w}]')
    p.set(x, y + 1, z, f'{R}television[facing={w}]')


def bookshelf(p, x, y, z, w, q, o):
    for h in (0, 1):
        books = ','.join(f'slot_{i}_occupied={"true" if q.random() < .55 else "false"}' for i in range(6))
        p.set(x, y + h, z, f'{M}chiseled_bookshelf[facing={OPP[w]},{books}]' if q.random() < .75 else M + 'bookshelf')


def floor_lamp(p, x, y, z, w, q, o):
    p.set(x, y, z, M + 'dark_oak_fence')
    p.set(x, y + 1, z, f'{R}{o["lamp"]}_lamp[powered=false]')


def plant(p, x, y, z, w, q, o):
    p.set(x, y, z, M + 'potted_' + q.choice(['fern', 'dead_bush', 'bamboo', 'azalea_bush', 'spruce_sapling', 'cactus', 'jungle_sapling']))


def filing(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["wood2"]}_drawer[facing={w}]')
    if q.random() < .5:
        p.set(x, y + 1, z, q.choice([M + 'white_carpet', M + 'potted_fern', f'{F}cardboard_crate[facing={OPP[w]}]']))


def notice(p, x, y, z, w, q, o):
    p.set(x, y + 1, z, f'{M}{q.choice(["white", "yellow", "red", "light_gray"])}_wall_banner[facing={OPP[w]}]')


def stall(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{F}stepped_stall[facing={OPP[w]},connected_left=false,connected_right=false]')


def shelf(p, x, y, z, w, q, o):
    p.set(x, y, z, q.choice([f'{F}wooden_crate[facing={OPP[w]}]', f'{R}{o["wood"]}_crate[open=true]', M + 'bookshelf']))
    if q.random() < .7:
        p.set(x, y + 1, z, q.choice([f'{F}cardboard_crate[facing={OPP[w]}]', f'{R}{o["wood"]}_crate[open=false]', f'{R}{o["wood"]}_storage_jar[facing={w}]']))


def till(p, x, y, z, w, q, o):
    p.set(x, y, z, o['counter'])
    p.set(x, y + 1, z, f'{F}cash_register[facing={OPP[w]}]')


def counter(p, x, y, z, w, q, o):
    p.set(x, y, z, o['counter'])
    if q.random() < .2:
        p.set(x, y + 1, z, q.choice([M + 'potted_fern', M + 'white_candle[candles=2]', R + 'plate']))


def stool(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["soft"]}_stool')


def crates(p, x, y, z, w, q, o):
    p.set(x, y, z, q.choice([f'{F}cardboard_crate[facing={w}]', f'{F}wooden_crate[facing={w}]', f'{R}{o["wood"]}_crate[open=true]']))
    if q.random() < .35:
        p.set(x, y + 1, z, f'{F}cardboard_crate[facing={OPP[w]}]')


def luggage(p, x, y, z, w, q, o):
    p.set(x, y, z, q.choice([f'{R}{q.choice(["red", "blue", "gray"])}_cooler[facing={w},open=true]', M + 'brown_wool', f'{F}cardboard_crate[facing={w}]', M + 'gray_wool']))


def toys(p, x, y, z, w, q, o):
    p.set(x, y, z, q.choice([f'{R}{q.choice(["yellow", "pink", "lime"])}_stool', M + 'pink_candle[candles=3]', M + 'yellow_carpet', M + 'light_blue_carpet', M + 'red_wool']))


def candles(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{M}{q.choice(["white", "red", "gray"])}_candle[candles={q.randint(1, 4)}]')


def laundry(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{M}{q.choice(o["cloth"])}_banner[rotation={q.choice([0, 4, 8, 12])}]')


def barricade(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{R}{o["wood2"]}_storage_cabinet[facing={w},hinge=left,open=false]')
    p.set(x, y + 1, z, q.choice([f'{F}wooden_crate[facing={w}]', f'{R}{o["wood2"]}_crate[open=false]']))


def campfire(p, x, y, z, w, q, o):
    p.set(x, y, z, M + 'campfire[lit=false,facing=north]')


def curtain(p, x, y, z, w, q, o):
    p.fill(x, y, z, x, y + 1, z, M + 'white_stained_glass_pane')


def rug(p, x, y, z, w, q, o):
    p.set(x, y, z, f'{M}{o["soft2"]}_carpet')


def machine(p, x, y, z, w, q, o):
    p.fill(x, y, z, x, y + 1, z, B + q.choice(['large_pipes', 'old_vents', 'metalbox', 'vent', 'fan_four', 'small_pipes']))


FURNITURE = {
    '1': machine,     't': toilet, 'w': basin, 'o': shower, 'q': bin_, 'K': worktop, 'k': sink, 'O': stove, 'F': fridge, 'n': nightstand, 'R': wardrobe, 'a': armchair,
    'c': coffee_table, 'V': television, 'h': bookshelf, 'L': floor_lamp, 'p': plant, 'f': filing, 'N': notice, 's': stall, 'i': shelf, 'X': till, '-': counter,
    'W': stool, 'x': crates, 'g': luggage, 'j': toys, 'l': candles, 'v': laundry, 'Q': barricade, 'z': campfire, 'Y': curtain, ',': rug, **units.LETTERS}

WALLS = set('#=_|+G@!0*DIJ')
WET, KITCHEN, BED, WORK = set('twuUo'), set('KkOF'), set('bBnR'), set('PHf')


class Tower(Part):
    """A part that knows which cells people may stand on, for the checks."""

    def __init__(self, w, h, d):
        super().__init__(w, h, d)
        self.rooms = {}

    def wall_at(self, x, y, z, side):
        dx, dz = SIDES[side]
        b = self.get(x + dx, y, z + dz)
        return b is not None and b != AIR and not any(s in b for s in ('pane', 'refurbished', 'glass', '_door'))

    def put(self, x, y, z, block):
        """Set only if the cell exists and is empty."""
        if 0 <= x < self.w and 0 <= y < self.h and 0 <= z < self.d and self.get(x, y, z) is None:
            self.set(x, y, z, block)

    def plan(self, y, text, seed, h=4, at=(0, 0), mirror=False, clip=None, **pal):
        """Draws one storey from text: slab at y, rooms from y + 1 to y + h - 1."""
        o, q = {**PAL, **pal}, rng(seed)
        rows = text.removeprefix('\n').removesuffix('\n').split('\n')
        width = max(map(len, rows))
        rows = [r.ljust(width) if r[:1] in ' ~' else r for r in rows]
        for z, r in enumerate(rows):
            if len(r) != width and r[:1] not in ' ~':
                raise ValueError(f'{seed}: row {z} is {len(r)} long, not {width}: {r}')
        if mirror:
            rows = [r[::-1] for r in rows]
        ox, oz = at
        grid = {(x + ox, z + oz): c for z, r in enumerate(rows) for x, c in enumerate(r)}
        if clip is not None:
            grid = {c: k if c in clip else '*' for c, k in grid.items()}
        for (x, z), k in grid.items():
            if k == '+' and (x in (0, self.w - 1) or z in (0, self.d - 1)):
                grid[x, z] = '#'
        ch = lambda x, z: grid.get((x, z), ' ')
        near = lambda x, z: [(d, ch(x + SIDES[d][0], z + SIDES[d][1])) for d in DIRS]
        top = y + h - 1
        inside = {c for c, k in grid.items() if k not in WALLS and k not in " eA~`"}
        stand = self.rooms.setdefault(y, set())
        stand |= inside | {c for c, k in grid.items() if k in '~DJ`'}

        def back(x, z):
            """Side of the wall behind a piece; prefers walls with free floor in front, and solid ones over glass."""
            best, score = 'north', -1
            for d, k in near(x, z):
                if k in WALLS or k == ' ':
                    front = ch(x - SIDES[d][0], z - SIDES[d][1])
                    s = 4 + (front in '.,dE:NCW') * 3 - (k in '=_GD') * 2
                    if s > score:
                        best, score = d, s
            if score < 0:
                for d, k in near(x, z):
                    if ch(x - SIDES[d][0], z - SIDES[d][1]) in '.,dE:C' and k not in '.,dE:':
                        return d
            return best

        # floors, one material per room
        done = set()
        for cell in sorted(inside):
            if cell in done:
                continue
            room, todo = set(), [cell]
            while todo:
                c = todo.pop()
                if c in room:
                    continue
                room.add(c)
                if grid[c] in 'dE:':
                    continue
                for d in DIRS:
                    n = (c[0] + SIDES[d][0], c[1] + SIDES[d][1])
                    if n in inside and (grid[n] not in 'dE:' or grid[c] not in 'dE:'):
                        todo.append(n)
            room = {c for c in room if grid[c] not in 'dE:' or c == cell}
            done |= room
            kinds = {grid[c] for c in room}
            mat = o['wet'] if kinds & WET or len(kinds & KITCHEN) > 1 and not kinds & set('SaVB') else o['bed'] if kinds & BED else \
                o['live'] if kinds & set('SaVTc') else o['work'] if kinds & WORK else o['hall']
            for x, z in room:
                self.set(x, y, z, mat)
            free = [c for c in room if grid[c] in '.,']
            if o['lights'] and len(room) >= 6 and free and h > 3:
                mx, mz = sum(c[0] for c in room) / len(room), sum(c[1] for c in room) / len(room)
                x, z = min(sorted(free), key=lambda c: (c[0] - mx) ** 2 + (c[1] - mz) ** 2)
                self.put(x, top, z, f'{R}{o["metal"]}_ceiling_light[face=ceiling,facing=north,powered=false]')
        # walls first, so that furniture can lean on them
        for (x, z), k in sorted(grid.items()):
            if k in ' *':
                continue
            if k in 'dE:':
                self.set(x, y, z, o['hall'])
            if k == 'e':
                self.set(x, y, z, slab(o['band'], 'top'))
            elif k in '#|+@':
                block = {'#': o['facade'], '|': o['accent']}.get(k, o['wall'])
                self.set(x, y, z, o['band'] if k == '#' else o['accent'] if k == '|' else o['slab'])
                self.fill(x, y + 1, z, x, top, z, block)
            elif k == '=':
                self.set(x, y, z, o['band'])
                self.set(x, y + 1, z, o['sill'])
                self.fill(x, y + 2, z, x, top, z, o['glass'])
                if o['lintel'] and h > 4:
                    self.set(x, top, z, o['lintel'])
            elif k == '_':
                self.set(x, y, z, o['band'])
                self.fill(x, y + 1, z, x, top, z, o['big'])
            elif k == 'G':
                self.set(x, y, z, o['slab'])
                self.fill(x, y + 1, z, x, top, z, o['glasswall'])
            elif k == 'I':
                self.set(x, y, z, o['slab'])
                self.fill(x, y + 1, z, x, top, z, M + 'iron_bars')
            elif k == '0':
                self.set(x, y, z, AIR)
            elif k == '!':
                self.set(x, y, z, o['slab'])
                self.fill(x, y + 1, z, x, y + 2, z, A + 'iron_sheetmetal')
                self.fill(x, y + 3, z, x, top, z, o['wall'])
            elif k in 'dEDJ':
                along = [d for d, n in near(x, z) if n in WALLS and n != 'D' or n == 'D' and k == 'D']
                facing = 'south' if 'east' in along or 'west' in along else 'east'
                kind = M + 'iron_door' if k == 'J' else o['bdoor'] if k == 'D' else o['entrance'] if k == 'E' else o['door']
                self.door(x, y + 1, z, facing, kind, open_=k == 'J' or q.random() < .55)
                self.set(x, y, z, o['hall'])
                self.fill(x, y + 3, z, x, top, z, M + 'iron_bars' if k == 'J' else o['big'] if k == 'D' else o['wall']) if h > 3 else None
                if k == 'D':
                    self.set(x, y, z, o['band'])
            elif k == ':':
                self.fill(x, y + 3, z, x, top, z, o['wall']) if h > 3 else None
            elif k == '~':
                self.set(x, y, z, o['balcony'])
                sides = [d for d, n in near(x, z) if n in ' eA']
                if sides:
                    if o['rail'] == 'metal':
                        self.set(x, y + 1, z, A + 'metal_railing[' + ','.join(f'{d}=true' for d in sides) + ']')
                    elif o['rail'] == 'glass' and len(sides) == 1:
                        self.set(x, y + 1, z, f'{C}framed_glass_trapdoor[facing={OPP[sides[0]]},half=bottom,open=true]')
                    elif o['rail'] == 'glass':
                        self.set(x, y + 1, z, o['glass'])
                    else:
                        self.set(x, y + 1, z, o['rail'])
            elif k == '`':
                self.set(x, y, z, o['balcony'])
            elif k == 'A':
                self.set(x, y + 1, z, slab(M + 'smooth_quartz', 'top'))
            if k == '#' and x in (0, self.w - 1) and 0 < z < self.d - 1:
                inner = ch(x + (1 if x == 0 else -1), z)
                if z in o['frame']:
                    self.fill(x, y, z, x, top, z, o['party'])
                elif inner in 'twoU' and h > 3:
                    self.fill(x, y + 2, z, x, y + 2 + (inner == 'w'), z, M + 'white_stained_glass_pane')
                elif o['stripe'] and x == o['stripe'][0] and o['stripe'][1] <= z <= o['stripe'][2]:
                    self.fill(x, y, z, x, top, z, o['stripe'][3])
                elif o['infill'] and x == o['infill'][0]:
                    self.fill(x, y + 1, z, x, top, z, o['infill'][1])
        # furniture
        for (x, z), k in sorted(grid.items()):
            around = near(x, z)
            if k in FURNITURE:
                if k in ',' and self.get(x, y + 1, z):
                    continue
                FURNITURE[k](self, x, y + 1, z, back(x, z), q, o)
            elif k in 'ubm':
                d = next((d for d, n in around if n == k.upper()), None)
                if d is None and clip is not None:
                    continue
                if d is None:
                    raise ValueError(f'{seed}: {k} at {x},{z} has no head')
                hx, hz = x + SIDES[d][0], z + SIDES[d][1]
                if k == 'u':
                    self.set(x, y + 1, z, f'{R}{o["kitchen"]}_bath[facing={d},type=bottom]')
                    self.set(hx, y + 1, hz, f'{R}{o["kitchen"]}_bath[facing={d},type=head]')
                elif k == 'b':
                    self.bed(x, y + 1, z, d, q.choice(o['blanket']))
                else:
                    self.set(x, y + 1, z, f'{M}{q.choice(o["blanket"])}_carpet')
                    self.set(hx, y + 1, hz, M + 'white_carpet')
            elif k == 'S':
                f = back(x, z)
                ends = [ch(x + SIDES[cw(f, s)][0], z + SIDES[cw(f, s)][1]) == 'S' for s in (1, -1)]
                self.set(x, y + 1, z, f'{R}{o["soft"]}_sofa[facing={f},shape={["default", "right", "left", "middle"][ends[0] * 2 + ends[1]]}]')
            elif k == 'T':
                sides = ','.join(f'{d}={str(n == "T").lower()}' for d, n in around)
                self.set(x, y + 1, z, f'{R}{o["wood"]}_table[{sides}]')
                item = q.choice([R + 'plate', R + 'plate', M + 'cake[bites=3]', M + 'white_candle[candles=2]', M + 'potted_poppy', None, None])
                if item:
                    self.set(x, y + 2, z, item)
            elif k == 'C':
                d = next((d for d, n in around if n in 'TPHX-'), None) or OPP[back(x, z)]
                self.set(x, y + 1, z, f'{R}{o["wood2"]}_chair[facing={OPP[d]},tucked=false]')
            elif k in 'PH':
                d = next((d for d, n in around if n == 'C'), None) or OPP[back(x, z)]
                f = OPP[d]
                mates = [ch(x + SIDES[cw(f, s)][0], z + SIDES[cw(f, s)][1]) in 'PH' for s in (-1, 1)]
                self.set(x, y + 1, z, f'{R}{o["wood"]}_desk[facing={f},left={str(mates[0]).lower()},right={str(mates[1]).lower()}]')
                item = f'{R}computer[facing={f},powered=false]' if k == 'H' else \
                    q.choice([M + 'white_carpet', R + 'plate', M + 'potted_fern', f'{R}{o["lamp"]}_lamp[powered=false]', None])
                if item:
                    self.set(x, y + 2, z, item)
            elif k == '$':
                self.set(x, y + 1, z, f'{M}chest[facing={OPP[back(x, z)]}]')
            elif k == '&':
                self.set(x, y + 1, z, M + 'barrel[facing=up]')
            elif k == '%':
                self.set(x, y + 1, z, M + 'spawner')
        return grid

    # ------------------------------------------------------------ stairs and cores

    def up(self, x, z, facing, y=0, h=4, width=2, block=T + 'concrete_stairs'):
        """Flight starting on the slab at y and ending on the slab at y + h; the part above continues it with down()."""
        dx, dz = SIDES[facing]
        for i in range(h):
            for k in range(width):
                cx, cz, cy = x + dx * i + abs(dz) * k, z + dz * i + abs(dx) * k, y + 1 + i
                if cy < self.h:
                    self.set(cx, cy, cz, f'{block}[facing={facing},half=bottom]')
                if y + h < self.h and i < h - 1:
                    self.set(cx, y + h, cz, AIR)

    def down(self, x, z, facing, h=4, width=2, block=T + 'concrete_stairs'):
        """Opening and last step of the flight in the part below."""
        dx, dz = SIDES[facing]
        for i in range(h):
            for k in range(width):
                self.set(x + dx * i + abs(dz) * k, 0, z + dz * i + abs(dx) * k, f'{block}[facing={facing},half=bottom]' if i == h - 1 else AIR)

    def well(self, x, z, facing='south', y=0, h=4, up=True, below=None, width=1, walk=-1, floor=T + 'concrete', rail=True):
        """Stairs without walls: (x, z) is the landing in front of the first step, walk the side of the walkway (-1 or 1).
        below is the height of the part underneath, 'in' if the flight below is in this part (draw upper storeys first)."""
        dx, dz = SIDES[facing]
        ax, az = abs(dz), abs(dx)
        stand = self.rooms.setdefault(y, set())
        lanes = list(range(width)) + [width if walk > 0 else -1]
        for i in range(h + 2):
            for k in lanes:
                cx, cz = x + dx * i + ax * k, z + dz * i + az * k
                self.set(cx, y, cz, floor)
                if k == lanes[-1] or i in (0, h + 1):
                    stand.add((cx, cz))
        if below and below != 'in':
            self.down(x + dx, z + dz, facing, below, width)
        if below and rail:
            side = {(True, True): 'west', (True, False): 'east', (False, True): 'north', (False, False): 'south'}[ax == 1, walk > 0]
            for i in range(2, h):
                k = lanes[-1]
                self.set(x + dx * i + ax * k, y + 1, z + dz * i + az * k, f'{A}metal_railing[{side}=true]')
        if up:
            self.up(x + dx, z + dz, facing, y, h, width)

    def core(self, x, z, y=0, h=4, up=True, below=None, wall=T + 'light_gray_concrete', wc=True, door=M + 'spruce_door', lift=True, seed='', top=False):
        """9 x 8 service core, (x, z) its north-west corner: stairs (door north), two lifts (north), toilets (door east)."""
        q, t = rng(f'core{seed}{y}'), min(self.h - 1, y + h - 1)
        self.fill(x, y, z, x + 8, y, z + 7, T + 'concrete')
        self.ring(x, y + 1, z, x + 8, t, z + 7, wall)
        self.fill(x + 4, y + 1, z + 1, x + 4, t, z + 6, wall)
        self.fill(x + 5, y + 1, z + 3, x + 7, t, z + 3, wall)
        if lift:
            self.fill(x + 5, y, z + 1, x + 7, y if top or y == 0 and below is None else y, z + 2, T + 'concrete' if below is None and y == 0 or top else AIR)
            for i in (5, 7):
                self.fill(x + i, y + 1, z, x + i, y + 2, z, A + 'iron_sheetmetal')
            self.set(x + 6, y + 2, z, M + 'polished_blackstone')
        self.fill(x + 3, y + 1, z, x + 3, y + 2, z, None)
        self.door(x + 3, y + 1, z, 'south', door, open_=q.random() < .6)
        stand = self.rooms.setdefault(y, set())
        stand |= {(x + 3, z + i) for i in range(0, 7)} | {(x + i, z + 1) for i in (1, 2)} | {(x + i, z + 6) for i in (1, 2)}
        if below:
            if below != 'in':
                self.down(x + 1, z + 2, 'south', below)
            for i in (3, 4):
                self.set(x + 3, y + 1, z + i, A + 'metal_railing[west=true]')
        if up:
            self.up(x + 1, z + 2, 'south', y, h)
        if wc:
            self.fill(x + 5, y, z + 4, x + 7, y, z + 6, A + 'ceramic_floortiles')
            self.fill(x + 8, y + 1, z + 5, x + 8, y + 2, z + 5, None)
            self.door(x + 8, y + 1, z + 5, 'west', M + 'birch_door', open_=q.random() < .6)
            o = PAL
            for i, f in ((4, toilet), (6, toilet)):
                f(self, x + 5, y + 1, z + i, 'west', q, o)
            basin(self, x + 7, y + 1, z + 4, 'north', q, o)
            bin_(self, x + 7, y + 1, z + 6, 'south', q, o)
            stand |= {(x + i, z + j) for i in (5, 6, 7) for j in (4, 5, 6)} | {(x + 8, z + 5)}

    # ------------------------------------------------------------ shells

    def shell(self, y, h, mask, skin, floor=T + 'concrete'):
        """Slab and outer wall of one storey. skin(x, yy, z, side, u) gives the block; yy = 0 is the slab edge."""
        rim = edge(mask)
        for x, z in mask:
            if (x, z) not in rim:
                if floor and self.get(x, y, z) is None:
                    self.set(x, y, z, floor)
                continue
            side = next(d for d in ('north', 'south', 'west', 'east') if (x + SIDES[d][0], z + SIDES[d][1]) not in mask)
            u = x if side in ('north', 'south') else z
            for yy in range(h):
                if y + yy < self.h:
                    b = skin(x, yy, z, side, u)
                    if b:
                        self.set(x, y + yy, z, b)

    def roof_slab(self, y, mask, floor=T + 'gray_concrete', parapet=None, stand=True):
        rim = edge(mask)
        for x, z in mask:
            if self.get(x, y, z) is None:
                self.set(x, y, z, floor)
            if parapet and (x, z) in rim and y + 1 < self.h:
                self.set(x, y + 1, z, parapet)
        if stand:
            self.rooms.setdefault(y, set()).update(mask - rim)

    def unit(self, x, y, z, w=3, d=2, h=2):
        """Air handling unit on a roof."""
        self.fill(x, y, z, x + w - 1, y + h - 1, z + d - 1, T + 'light_gray_concrete')
        self.fill(x, y, z, x + w - 1, y + h - 1, z, A + 'metal_vent')
        self.fill(x, y + h - 1, z, x + w - 1, y + h - 1, z + d - 1, B + 'fan_four')

    def antenna(self, x, y, z, h, block=T + 'white_concrete_wall'):
        self.fill(x, y, z, x, min(self.h - 1, y + h - 1), z, block)

    def tank(self, x, y, z):
        """Wooden water tank on legs, 4 x 6 x 4."""
        for i in (0, 3):
            for k in (0, 3):
                self.fill(x + i, y, z + k, x + i, y + 1, z + k, M + 'iron_bars')
        self.fill(x, y + 2, z, x + 3, y + 2, z + 3, slab(M + 'dark_oak', 'top'))
        for i in range(4):
            for k in range(4):
                if (i in (0, 3)) + (k in (0, 3)) < 2:
                    self.fill(x + i, y + 3, z + k, x + i, y + 4, z + k, M + ('stripped_spruce_log' if (i + k) % 2 else 'spruce_planks'))
                    self.set(x + i, y + 5, z + k, slab(M + 'dark_oak', 'double' if 0 < i < 3 and 0 < k < 3 else 'bottom'))

    def dish(self, x, y, z):
        self.set(x, y, z, M + 'iron_bars')
        self.set(x, y + 1, z, st(M + 'smooth_quartz', 'south', 'top'))


def stack(*parts):
    """Puts storeys on top of each other inside one part. Flights run on, because every storey is drawn like a part."""
    out, y0 = Tower(parts[0].w, sum(p.h for p in parts), parts[0].d), 0
    for p in parts:
        for (x, y, z), b in p.cells.items():
            out.cells[x, y + y0, z] = b
        for y, s in p.rooms.items():
            out.rooms.setdefault(y + y0, set()).update(s)
        y0 += p.h
    return out


def thin(p, chests=2, spawners=1):
    """Keeps the allowed number of loot containers and spawners, turns the others into crates."""
    for (x, y, z), b in sorted(p.cells.items()):
        n = split(b)[0]
        if n in (M + 'chest', M + 'barrel'):
            chests -= 1
            if chests < 0:
                p.set(x, y, z, F + 'wooden_crate[facing=north]')
        elif n == M + 'spawner':
            spawners -= 1
            if spawners < 0:
                p.set(x, y, z, F + 'cardboard_crate[facing=north]')
    return p


def stash(p):
    """A floor whose container was cut off by the outline gets a barrel in place of a crate."""
    if not any(split(b)[0] in (M + 'chest', M + 'barrel') for b in p.cells.values()):
        for c, b in sorted(p.cells.items()):
            if '_crate' in b and c[1] == 1:
                p.cells[c] = M + 'barrel[facing=up]'
                break


def alter(text, **rows):
    """Copy of a plan with some rows replaced: alter(PLAN, z4='...')."""
    lines = text.removeprefix('\n').removesuffix('\n').split('\n')
    for k, v in rows.items():
        if len(v) != len(lines[int(k[1:])]):
            raise ValueError(f'{k}: {v!r} is {len(v)} long')
        lines[int(k[1:])] = v
    return '\n'.join(lines)


def flat_roof(w, d, mask, well, h=6, floor=T + 'gray_concrete', parapet=T + 'light_gray_concrete', house=T + 'light_gray_concrete', cap=T + 'gray_concrete',
              below=4, width=1, walk=-1, door='north', step=0):
    """Roof with parapet and a stair house over a well() that climbs south. well is its (x, z)."""
    p = Tower(w, h, d)
    x, z = well
    p.well(x, z, 'south', below=below, up=False, width=width, walk=walk)
    x0, x1 = (x - 1, x + width - 1) if walk < 0 else (x, x + width)
    top = min(h - 1, 4)
    p.ring(x0 - 1, 1, z - 1, x1 + 1, top - 1, z + 6, house)
    p.fill(x0 - 1, 0, z - 1, x1 + 1, 0, z + 6, lambda a, b, c: p.get(a, b, c) or floor)
    p.fill(x0 - 1, top, z - 1, x1 + 1, top, z + 6, slab(cap))
    lane = x - 1 if walk < 0 else x + width
    at, face = {'north': ((lane, z - 1), 'south'), 'south': ((lane, z + 6), 'north'), 'west': ((x0 - 1, z), 'east'), 'east': ((x1 + 1, z), 'west')}[door]
    p.fill(at[0], 1, at[1], at[0], 2, at[1], None)
    p.door(at[0], 1, at[1], face, M + 'iron_door', open_=True)
    keep = {(a, c) for a in range(x0 - 1, x1 + 2) for c in range(z - 1, z + 7)}
    p.roof_slab(0, mask, floor, None)
    for a, c in edge(mask) - keep:
        p.set(a, 1, c, parapet)
    p.rooms[0] -= keep
    p.rooms[0] |= {(lane, z)}
    return p


# ---------------------------------------------------------------- shapes

def rect(x0, z0, x1, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def cut(x0, z0, x1, z1, c):
    """Rectangle with corners cut off diagonally."""
    return {(x, z) for x, z in rect(x0, z0, x1, z1) if min(x - x0, x1 - x) + min(z - z0, z1 - z) >= c}


def notch(x0, z0, x1, z1, n):
    """Rectangle with square corners missing."""
    return {(x, z) for x, z in rect(x0, z0, x1, z1) if not (min(x - x0, x1 - x) < n and min(z - z0, z1 - z) < n)}


def disc(cx, cz, r):
    n = int(r) + 1
    return {(x, z) for x in range(int(cx) - n, int(cx) + n + 2) for z in range(int(cz) - n, int(cz) + n + 2) if (x - cx) ** 2 + (z - cz) ** 2 <= r * r}


def edge(mask):
    return {(x, z) for x, z in mask if any((x + dx, z + dz) not in mask for dx, dz in SIDES.values())}


def trim(p, y, h, mask, fn, corners=False):
    """Relief in the ring of cells around a storey: fn(x, yy, z, side, u) gives a block or None."""
    for x, z in sorted(grow(mask)):
        if not (0 <= x < p.w and 0 <= z < p.d):
            continue
        side = next((d for d in DIRS if (x - SIDES[d][0], z - SIDES[d][1]) in mask), 'corner')
        if side == 'corner' and not corners:
            continue
        u = x if side in ('north', 'south', 'corner') else z
        for yy in range(h):
            b = fn(x, yy, z, side, u)
            if b and y + yy < p.h:
                p.put(x, y + yy, z, b)


def curtain(glass, frame, band, step=3, off=0, sill=None, top=None):
    """Skin with a pier every step cells."""
    def skin(x, yy, z, side, u):
        if yy == 0:
            return band
        if step and (u - off) % step == 0:
            return frame
        return sill if sill and yy == 1 else top if top and yy == top[0] else glass
    return skin


def grow(mask):
    """Cells touching the mask from outside."""
    return {(x + dx, z + dz) for x, z in mask for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - mask


# ---------------------------------------------------------------- output and checks

SOFT = ('_carpet', '_door', ':air', '_wall_banner', '_button', 'tripwire_hook', '_railing', 'plate', 'candle', 'door_mat', 'ladder', '_banner', 'ceiling_light')


def blocked(b):
    """0 free, .5 low, 1 full."""
    if not b:
        return 0
    n, props = split(b)
    if n == M + 'iron_door' and props.get('open') != 'true':
        return 1
    if n.endswith('_trapdoor'):
        return 0 if props.get('open') == 'true' else 1
    if n.endswith(SOFT):
        return 0
    if n.endswith('_slab') and props.get('type') == 'bottom' or n.endswith('_stairs') and props.get('half') != 'top':
        return .5
    return 1


def check(name, base, floors, roof, sink):
    """Walks through the building from the street and reports rooms nobody can reach."""
    parts = [base] + list(floors) * 2 + ([roof] if roof else [])
    cells, rooms, y0, start = {}, [], 0, []
    for i, p in enumerate(parts):
        buttons = {c for c, b in p.cells.items() if '_button' in b}
        for (x, y, z), b in p.cells.items():
            v = blocked(b)
            if v and 'iron_door' in b and sum((x + dx, y + dy, z + dz) in buttons for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (0, 1) if 'lower' in b or dy == 0) >= 2:
                v = 0  # opens with a button on either side
            cells[x, y + y0, z] = v, 'ladder' in b
        for y, s in getattr(p, 'rooms', {}).items():
            rooms.append((i, y0 + y, y, s))
        y0 += p.h
    w, d = base.w, base.d
    block = lambda x, y, z: cells.get((x, y, z), (0, False))[0]

    def fits(x, y, z):
        """Can a person stand with the feet in cell y?"""
        v = block(x, y, z)
        if v == 1 or block(x, y + 1, z) or v == .5 and block(x, y + 2, z):
            return False
        return v == .5 or block(x, y - 1, z) > 0 or cells.get((x, y, z), (0, False))[1]

    seen, todo = set(), []
    for x in range(w):
        for z in range(d):
            if (x in (0, w - 1) or z in (0, d - 1)) and fits(x, sink + 1, z):
                todo.append((x, sink + 1, z))
    while todo:
        c = todo.pop()
        if c in seen:
            continue
        seen.add(c)
        x, y, z = c
        steps = [(x + dx, y + dy, z + dz) for dx, dz in SIDES.values() for dy in (0, 1, -1, -2)]
        if cells.get(c, (0, False))[1]:
            steps += [(x, y + 1, z)]
        for n in steps:
            if 0 <= n[0] < w and 0 <= n[2] < d and n not in seen and fits(*n):
                if n[1] < y and any(block(n[0], k, n[2]) for k in range(n[1] + 2, y + 2)):
                    continue
                if n[1] > y and (block(x, y + 2, z) or block(x, y, z) and block(x, y + 3, z)):
                    continue
                todo.append(n)
    for i, y, ly, s in rooms:
        lost = [(x, z) for x, z in s if fits(x, y + 1, z) and (x, y + 1, z) not in seen]
        lost = [(x, z) for x, z in lost if sum((x + dx, z + dz) in lost for dx, dz in SIDES.values()) > 0]  # single corners do not matter
        if lost and (i <= len(floors) or i == len(parts) - 1 and roof):
            PROBLEMS.append(f'{name} part {i} y {ly}: {len(lost)} cells out of reach, e.g. {sorted(lost)[:4]}')
            if os.environ.get('MAPS') and i <= len(floors) or i == len(parts) - 1 and roof:
                for z in range(d):
                    PROBLEMS.append(f'{z:3} ' + ''.join('X' if (x, z) in lost else '.' if (x, y + 1, z) in seen else '#' if block(x, y + 1, z) else ' ' for x in range(w)))
    if roof and not any(c[1] >= y0 - roof.h + 1 for c in seen):
        PROBLEMS.append(f'{name}: roof out of reach')
    for i, p in enumerate([base] + list(floors)):
        n = sum(split(b)[0] in (M + 'chest', M + 'barrel') for b in p.cells.values())
        s = sum(b == M + 'spawner' for b in p.cells.values())
        if not 1 <= n <= 2 or s > 1:
            PROBLEMS.append(f'{name} part {i}: {n} containers, {s} spawners')


def tidy(p):
    """Links tables, drops cells that only repeat air far from any opening."""
    for (x, y, z), b in list(p.cells.items()):
        if '_coffee_table[' in b:
            n = split(b)[0]
            sides = ','.join(f'{d}={str((p.get(x + SIDES[d][0], y, z + SIDES[d][1]) or "").startswith(n)).lower()}' for d in DIRS)
            p.cells[x, y, z] = f'{n}[legs=wood,{sides}]'


def build(name, base, floors=(), roof=None, grounds=(), **info):
    """Writes a building after checking height, stairs, rooms and loot."""
    fh, top = floors[0].h if floors else 0, info.get('max_floors', 0)
    total = base.h - info.get('sink', 0) + fh * top + (roof.h if roof else 0)
    if total > LIMIT:
        PROBLEMS.append(f'{name}: {total} high')
    for p in [base, *grounds, *floors] + ([roof] if roof else []):
        tidy(p)
    for p in [base, *grounds, *floors]:
        stash(p)
    for i, ground in enumerate((base, *grounds)):
        check(name if ground is base else f'{name} ground {i + 1}', ground, floors, roof, info.get('sink', 0))
    building(name, base, floors, roof, grounds, **info)
    print(f'{name:28} {base.w}x{base.d} floors {info.get("min_floors", 0)}-{top} height {total}')


def report():
    for p in PROBLEMS:
        print('CHECK', p)
