"""Small toolkit for writing city building parts as ordinary structure files.

A part is a box of blocks. x runs along the street, y up, z away from the street,
so the front facade is z = 0 and faces north. Cells left unset stay untouched in the world.
"""
import gzip
import json
import random
import struct
import zlib
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'src/main/resources/data/tmoa_cities'
SIDES = {'north': (0, -1), 'east': (1, 0), 'south': (0, 1), 'west': (-1, 0)}
AIR = 'minecraft:air'
CONNECTS = ('_pane', '_bars', '_fence', '_wall')
PARTIAL = ('_slab', '_stairs', '_carpet', '_door', '_trapdoor', '_bed', '_table', 'chair', 'chain', 'lantern', 'torch', 'ladder', 'air',
           'vine', 'sofa', 'stool', '_sign', 'button', 'plate', 'rail', 'railing', '_pot', 'chest', 'cobweb', '_fence_gate', 'lamp_foot',
           'lamp_shaft', 'lamp_arm', 'rod', 'candle', 'skull', 'cauldron', 'bench', 'register', 'lever', 'banner')


# An open cupboard here and there tells a story, many look like a mistake. Of those a script leaves open, one in so many stays open.
AJAR = {'_fridge': 7, '_storage_cabinet': 5, '_stove': 2}


def full(block):
    return block if ':' in block.split('[')[0] else 'minecraft:' + block


def split(block):
    name, _, props = full(block).partition('[')
    return name, dict(p.split('=') for p in props.rstrip(']').split(',') if p)


def join(name, props):
    return name + ('[' + ','.join(f'{k}={v}' for k, v in sorted(props.items())) + ']' if props else '')


class Part:
    def __init__(self, w, h, d):
        self.w, self.h, self.d = w, h, d
        self.cells = {}
        self.stock = None  # what the containers of this part hold, when it is not what the building is known for
        self.signs = {}  # what is written on the signs, by their place
        self.stocks = {}  # the same for single ones, by their place

    def set(self, x, y, z, block):
        """block None removes the cell. Anything outside the box is an error, so mistakes show up at once."""
        if not (0 <= x < self.w and 0 <= y < self.h and 0 <= z < self.d):
            raise ValueError(f'{(x, y, z)} is outside {(self.w, self.h, self.d)}')
        if block is None:
            self.cells.pop((x, y, z), None)
        else:
            self.cells[x, y, z] = full(block)

    def get(self, x, y, z):
        return self.cells.get((x, y, z))

    def fill(self, x0, y0, z0, x1, y1, z1, block):
        """Inclusive box. block may be a function of (x, y, z)."""
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                for x in range(min(x0, x1), max(x0, x1) + 1):
                    self.set(x, y, z, block(x, y, z) if callable(block) else block)

    def ring(self, x0, y0, z0, x1, y1, z1, block):
        """Four outer walls of a box."""
        self.fill(x0, y0, z0, x1, y1, z0, block)
        self.fill(x0, y0, z1, x1, y1, z1, block)
        self.fill(x0, y0, z0, x0, y1, z1, block)
        self.fill(x1, y0, z0, x1, y1, z1, block)

    def door(self, x, y, z, facing, block='oak_door', hinge='left', open_=False):
        for half in ('lower', 'upper'):
            self.set(x, y + (half == 'upper'), z, f'{block}[facing={facing},half={half},hinge={hinge},open={str(open_).lower()}]')

    def bed(self, x, y, z, facing, color='white'):
        """(x, z) is the foot; the head lies towards facing."""
        dx, dz = SIDES[facing]
        self.set(x, y, z, f'{color}_bed[facing={facing},part=foot]')
        self.set(x + dx, y, z + dz, f'{color}_bed[facing={facing},part=head]')

    def stairwell(self, x, z, facing, below=None, up=True, block='tfmg:concrete_stairs', width=2):
        """One level of a stacked stairwell; call it with the same x, z and facing in every part.

        (x, z) is the first step, climbing towards facing; a wide flight grows towards +x or +z.
        below is the height of the part underneath (None in the base): it opens the slab over that
        flight and sets its last step. up=False in the roof. A flight in a part of height h covers
        h cells, so leave h + 1 free cells in that direction and a walkway beside the flight.
        """
        dx, dz = SIDES[facing]
        at = lambda i, k: (x + dx * i + abs(dz) * k, z + dz * i + abs(dx) * k)
        step = f'{block}[facing={facing},half=bottom]'
        for k in range(width):
            if below:
                for i in range(max(0, below - 4), below):
                    cx, cz = at(i, k)
                    self.set(cx, 0, cz, step if i == below - 1 else AIR)
            if up:
                for i in range(self.h - 1):
                    cx, cz = at(i, k)
                    self.set(cx, i + 1, cz, step)

    def connect(self):
        for (x, y, z), block in list(self.cells.items()):
            name, props = split(block)
            if not name.endswith(CONNECTS) or any(s in props for s in SIDES):
                continue
            wall = name.endswith('_wall')
            for side, (dx, dz) in SIDES.items():
                other = self.cells.get((x + dx, y, z + dz))
                on = False
                if other:
                    n = split(other)[0]
                    on = n.endswith(CONNECTS) or not n.endswith(PARTIAL) and not n.split(':')[1].endswith(('leaves', 'water'))
                props[side] = ('low' if on else 'none') if wall else str(on).lower()
            if wall:
                props['up'] = 'true'
            self.cells[x, y, z] = join(name, props)

    def settle_crates(self):
        """The crates of Create: New Furnitures are half a block high, so whatever stands on one hangs in the air."""
        gone = set()
        for x, y, z in sorted(self.cells, key=lambda c: c[1]):
            block, below = split(self.cells[x, y, z])[0], (x, y - 1, z)
            low = split(self.cells.get(below, AIR))[0]
            if low.startswith('create_new_furnitures:') and low.endswith('_crate') and below not in gone:
                if block.endswith((':chest', ':barrel', ':spawner', 'bookshelf')):
                    self.cells[below] = 'create:cardboard_block[axis=x]'
                elif block.endswith(('_crate', 'cardboard_block', *PARTIAL, 'cooler', 'jar', 'computer', 'pouf', 'wool')) or ':potted_' in block:
                    gone.add((x, y, z))
            elif below in gone and block.endswith(('_crate', 'cardboard_block', '_carpet')):
                gone.add((x, y, z))
        for cell in gone:
            self.cells[cell] = AIR

    def thin_beds(self, keep):
        """Turns bedrooms into studies, reading corners and sitting rooms. keep(n) says how many of n sleeping places stay."""
        feet = {}
        for (x, y, z), block in self.cells.items():
            name, props = split(block)
            if name.endswith('_bed') and props['part'] == 'foot':
                feet[x, y, z] = props['facing']
        groups, left = [], set(feet)
        for cell in sorted(feet):
            if cell in left:  # two beds side by side are one double bed
                left.discard(cell)
                x, y, z = cell
                dx, dz = SIDES[feet[cell]]
                mate = next((m for m in ((x + abs(dz), y, z + abs(dx)), (x - abs(dz), y, z - abs(dx))) if m in left and feet[m] == feet[cell]), None)
                left.discard(mate)
                groups.append([cell] + ([mate] if mate else []))
        n = keep(len(groups))
        if len(groups) <= n:
            return
        chosen = groups[:1]  # those that stay lie far apart, so every flat keeps one
        while len(chosen) < n:
            away = lambda g: min(abs(g[0][0] - c[0][0]) + abs(g[0][2] - c[0][2]) + 9 * abs(g[0][1] - c[0][1]) for c in chosen)
            chosen.append(max((g for g in groups if g not in chosen), key=away))
        woods = [split(b)[0][:-6] for b in self.cells.values() if split(b)[0].startswith('refurbished_furniture:') and split(b)[0].endswith('_chair')]
        wood = max(sorted(set(woods)), key=woods.count) if woods else 'refurbished_furniture:oak'
        back = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
        for i, group in enumerate(g for g in groups if g not in chosen):
            kind = (i + self.w + self.d) % 3
            for k, foot in enumerate(group):
                x, y, z = foot
                f = feet[foot]
                head = (x + SIDES[f][0], y, z + SIDES[f][1])
                above = (head[0], y + 1, head[2])
                free = self.cells.get(above, AIR) == AIR
                self.cells[foot] = AIR
                if kind == 2:
                    self.cells[head] = f'refurbished_furniture:gray_sofa[facing={f},shape=default]'
                    if k == 0:
                        self.cells[foot] = 'minecraft:light_gray_carpet'
                elif free and (kind == 1) != (k == 1):
                    self.cells[head] = self.cells[above] = 'minecraft:bookshelf'
                else:
                    self.cells[head] = f'{wood}_desk[facing={f},left=false,right=false]'
                    self.cells[foot] = f'{wood}_chair[facing={back[f]},tucked=false]'
                    if free:
                        self.cells[above] = (f'refurbished_furniture:computer[facing={f},powered=false]', 'minecraft:potted_fern',
                                             f'create:clipboard[face=floor,facing={f},written=true]')[(x + z) % 3]

    def shut(self, name):
        """Closes most furniture doors. Works on the finished part, so no script loses its place in the random numbers."""
        for cell, block in self.cells.items():
            if 'open=true' in block:
                rare = next((n for end, n in AJAR.items() if split(block)[0].endswith(end)), 1)
                if zlib.crc32(f'{name} {cell}'.encode()) % rare:
                    self.cells[cell] = block.replace('open=true', 'open=false')

    def notice(self, x, y, z, facing, *lines, wood='birch'):
        """A sign on the wall behind this cell."""
        self.set(x, y, z, f'minecraft:{wood}_wall_sign[facing={facing}]')
        self.signs[x, y, z] = lines

    def extra(self, pos):
        """Structure file data of a sign with text, and of a container that holds something else than its building."""
        name, kind = split(self.cells[pos])[0], self.stocks.get(pos, self.stock)
        text = lambda s: struct.pack('>H', len(s.encode())) + s.encode()
        tag = lambda kind, key: bytes([kind]) + text(key)
        if pos in self.signs:
            lines = (list(self.signs[pos]) + [''] * 4)[:4]
            return (tag(10, 'nbt') + tag(8, 'id') + text('minecraft:sign') + tag(10, 'front_text') + tag(9, 'messages') + b'\x08' + struct.pack('>i', 4)
                    + b''.join(text(json.dumps(s)) for s in lines) + tag(8, 'color') + text('black') + b'\x00' + b'\x00')
        if kind and name in ('minecraft:chest', 'minecraft:barrel'):
            return tag(10, 'nbt') + tag(8, 'id') + text(name) + tag(8, 'CustomName') + text(f'"loot: {kind}"') + b'\x00'
        return b''

    def write(self, name):
        self.connect()
        self.shut(name)
        palette, order = {}, []
        for pos in sorted(self.cells, key=lambda p: (p[1], p[2], p[0])):
            order.append((pos, palette.setdefault(self.cells[pos], len(palette))))
        states = []
        for block in palette:
            n, props = split(block)
            states.append(('Name', n, props))
        out = bytearray()
        text = lambda s: struct.pack('>H', len(s.encode())) + s.encode()
        tag = lambda kind, key: bytes([kind]) + text(key)
        ints = lambda key, values: tag(9, key) + b'\x03' + struct.pack('>i', len(values)) + struct.pack(f'>{len(values)}i', *values)
        out += b'\x0a\x00\x00' + tag(3, 'DataVersion') + struct.pack('>i', 3955)
        out += ints('size', (self.w, self.h, self.d)) + tag(9, 'entities') + b'\x0a' + struct.pack('>i', 0)
        out += tag(9, 'palette') + b'\x0a' + struct.pack('>i', len(states))
        for _, n, props in states:
            out += tag(8, 'Name') + text(n)
            if props:
                out += tag(10, 'Properties') + b''.join(tag(8, k) + text(v) for k, v in sorted(props.items())) + b'\x00'
            out += b'\x00'
        out += tag(9, 'blocks') + b'\x0a' + struct.pack('>i', len(order))
        for pos, state in order:
            out += tag(3, 'state') + struct.pack('>i', state) + ints('pos', pos) + self.extra(pos) + b'\x00'
        out += b'\x00'
        path = DATA / 'structure' / f'{name}.nbt'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(bytes(out), mtime=0))


def sleeping(name, info):
    """How many sleeping places a storey keeps. Villagers need their beds; wards, cells, dormitories and guest rooms are what they are."""
    if info.get('category') in ('medical', 'police') or name.startswith('village_') or any(k in name for k in ('hotel', 'motel', 'saloon', 'capsule', 'fire_station', 'furniture_shop')):
        return None
    return (lambda n: (n + 1) // 2) if info.get('category') == 'residential' else lambda n: min(n, 1)


def building(name, base, floors=(), roof=None, grounds=(), **info):
    """Writes the parts and the description. floors is a list of interchangeable floor parts of equal size,
    grounds are more ground floors to choose from."""
    for part in (base, *grounds, *floors, roof):
        if part:
            part.settle_crates()
    if keep := sleeping(name, info):
        for part in (base, *grounds, *floors, roof):
            if part:
                part.thin_beds(keep)
    parts = {'base': f'tmoa_cities:{name}/base'}
    base.write(f'{name}/base')
    if grounds:
        parts['ground_floors'] = []
        for i, ground in enumerate(grounds):
            ground.write(f'{name}/ground_{i + 2}')
            parts['ground_floors'].append(f'tmoa_cities:{name}/ground_{i + 2}')
    if floors:
        parts['floors'] = []
        for i, floor in enumerate(floors):
            floor.write(f'{name}/floor_{i + 1}')
            parts['floors'].append(f'tmoa_cities:{name}/floor_{i + 1}')
    if roof:
        roof.write(f'{name}/roof')
        parts['roof'] = f'tmoa_cities:{name}/roof'
    path = DATA / 'cities/building' / f'{name}.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'parts': parts, **info}, indent=2) + '\n', encoding='utf-8')


def rng(name):
    """Repeatable randomness for furniture and trash."""
    return random.Random(name)
