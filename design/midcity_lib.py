"""Shared helpers for the small and medium city buildings: views (one drawing works for every side), facades drawn
as text, stair cores and roofs. Furniture and rooms are in midcity_rooms.py.
"""
import gzip
import json
import struct
import sys

from kit import AIR, CONNECTS, DATA, PARTIAL, SIDES, Part, building, full, join, rng, split as parse

CNF = 'create_new_furnitures:'
IA = 'i_architecture:'
RF = 'refurbished_furniture:'
GLASS = 'minecraft:glass_pane'
TURN = {'north': dict(i='south', o='north', r='east', l='west', a='x', b='z'),
        'south': dict(i='north', o='south', r='east', l='west', a='x', b='z'),
        'west': dict(i='east', o='west', r='south', l='north', a='z', b='x'),
        'east': dict(i='west', o='east', r='south', l='north', a='z', b='x')}
STEP = {'l': (-1, 0), 'r': (1, 0), 'i': (0, 1), 'o': (0, -1)}
BACK = {'l': 'r', 'r': 'l', 'i': 'o', 'o': 'i'}


def con(color):
    return f'tfmg:{color}_concrete'


def family(a, b):
    """Variant entries for a block with its slab, stairs and wall."""
    sa, sb = full(a), full(b)
    stem = lambda s: s[:-1] if s.endswith('minecraft:bricks') else s
    return {sa: sb, **{stem(sa) + e: stem(sb) + e for e in ('_slab', '_stairs', '_wall')}}


def recolor(*pairs):
    out = {}
    for a, b in pairs:
        out.update(family(a, b))
    return out


def solid(block):
    """Would a pane or fence join on to it?"""
    n = parse(block)[0]
    return not n.startswith((RF, CNF)) and not n.endswith(PARTIAL) and not n.endswith(('leaves', 'water', 'campfire', 'azalea_bush')) and 'potted' not in n


class Piece(Part):
    """A part that also knows sign texts and the cells which must stay free."""

    def __init__(self, w, h, d):
        super().__init__(w, h, d)
        self.keep, self.signs = set(), {}

    def connect(self):
        """Panes, bars, fences and walls as in kit, plus tables and hedges. Furniture never pulls a pane towards it."""
        for (x, y, z), block in list(self.cells.items()):
            name, props = parse(block)
            joins = name.startswith(RF) and name.endswith(('_table', '_hedge', '_lattice_fence'))
            if not joins and not name.endswith(CONNECTS) or any(s in props for s in SIDES):
                continue
            wall = name.endswith('_wall')
            for side, (dx, dz) in SIDES.items():
                other = self.cells.get((x + dx, y, z + dz))
                if joins:
                    on = bool(other) and parse(other)[0] == name
                else:
                    on = bool(other) and (parse(other)[0].endswith(CONNECTS) or solid(other))
                props[side] = ('low' if on else 'none') if wall else str(on).lower()
            if wall:
                props['up'] = 'true'
            self.cells[x, y, z] = join(name, props)

    def write(self, name):
        self.connect()
        self.shut(name)
        text = lambda s: struct.pack('>H', len(s.encode())) + s.encode()
        tag = lambda kind, key: bytes([kind]) + text(key)
        ints = lambda key, values: tag(9, key) + b'\x03' + struct.pack('>i', len(values)) + struct.pack(f'>{len(values)}i', *values)
        palette, order = {}, []
        for pos in sorted(self.cells, key=lambda p: (p[1], p[2], p[0])):
            order.append((pos, palette.setdefault(self.cells[pos], len(palette))))
        out = bytearray(b'\x0a\x00\x00' + tag(3, 'DataVersion') + struct.pack('>i', 3955))
        out += ints('size', (self.w, self.h, self.d)) + tag(9, 'entities') + b'\x0a' + struct.pack('>i', 0)
        out += tag(9, 'palette') + b'\x0a' + struct.pack('>i', len(palette))
        for block in palette:
            n, props = parse(block)
            out += tag(8, 'Name') + text(n)
            if props:
                out += tag(10, 'Properties') + b''.join(tag(8, k) + text(s) for k, s in sorted(props.items())) + b'\x00'
            out += b'\x00'
        out += tag(9, 'blocks') + b'\x0a' + struct.pack('>i', len(order))
        for pos, state in order:
            out += tag(3, 'state') + struct.pack('>i', state) + ints('pos', pos)
            out += self.extra(pos) + b'\x00'
        out += b'\x00'
        path = DATA / 'structure' / f'{name}.nbt'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(bytes(out), mtime=0))


def put(p, x, y, z, block):
    """Places furniture only on free cells that no door needs."""
    if (x, y, z) in p.keep or (x, y, z) in p.cells or not (0 <= x < p.w and 0 <= y < p.h and 0 <= z < p.d):
        return False
    p.set(x, y, z, block)
    return True


class V:
    """Looks at a box from one side: u runs along the wall, v goes inwards, y counts from the given level.

    Block strings may use @i inwards, @o outwards, @l and @r along the wall, @a and @b for the axes.
    """

    def __init__(self, p, side='north', box=None, y=0):
        self.p, self.side, self.y0 = p, side, y
        self.x0, self.z0, self.x1, self.z1 = box or (0, 0, p.w - 1, p.d - 1)
        lx, lz = self.x1 - self.x0 + 1, self.z1 - self.z0 + 1
        self.U, self.N = (lx, lz) if side in ('north', 'south') else (lz, lx)
        # True if u grows towards the right hand of somebody looking at the wall from outside
        self.right = side in ('south', 'west')

    def at(self, u, y, v):
        x, z = {'north': (self.x0 + u, self.z0 + v), 'south': (self.x0 + u, self.z1 - v),
                'west': (self.x0 + v, self.z0 + u), 'east': (self.x1 - v, self.z0 + u)}[self.side]
        return x, self.y0 + y, z

    def b(self, block):
        if block and '@' in block:
            for k, s in TURN[self.side].items():
                block = block.replace('@' + k, s)
        return block

    def set(self, u, y, v, block):
        at = self.at(u, y, v)
        self.p.set(*at, self.b(block(*at) if callable(block) else block))

    def get(self, u, y, v):
        return self.p.get(*self.at(u, y, v))

    def fill(self, u0, y0, v0, u1, y1, v1, block):
        for y in range(y0, y1 + 1):
            for v in range(min(v0, v1), max(v0, v1) + 1):
                for u in range(u0, u1 + 1):
                    self.set(u, y, v, block)

    def inside(self, u, v):
        return 0 <= u < self.U and 0 <= v < self.N

    def put(self, u, y, v, block):
        return self.inside(u, v) and put(self.p, *self.at(u, y, v), self.b(block))

    def free(self, u, y, v):
        c = self.at(u, y, v)
        return self.inside(u, v) and c not in self.p.keep and c not in self.p.cells

    def sub(self, u0, v0, u1, v1, side=None):
        """The part of this view between two inclusive corners, also as seen from another side."""
        a, c = self.at(u0, 0, v0), self.at(u1, 0, v1)
        return V(self.p, side or self.side, (min(a[0], c[0]), min(a[2], c[2]), max(a[0], c[0]), max(a[2], c[2])), self.y0)

    def turned(self, side):
        """side may be a compass side or 'back'."""
        if side == 'back':
            side = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[self.side]
        return V(self.p, side, (self.x0, self.z0, self.x1, self.z1), self.y0)

    def door(self, u, v, to='i', block='spruce_door', open_=False, hinge='left', y=0):
        """Door in a wall; keeps the cells on both sides free."""
        du, dv = STEP[to]
        for k in (1, 2):
            self.set(u, y + k, v, f'{block}[facing=@{to},half={"lower" if k == 1 else "upper"},hinge={hinge},open={str(open_).lower()}]')
            for s in (-1, 1):
                self.p.keep.add(self.at(u + du * s, y + k, v + dv * s))

    def gap(self, u, v, h=2, y=0):
        """Doorway without a door."""
        for k in range(1, h + 1):
            self.set(u, y + k, v, None)
            for du, dv in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                self.p.keep.add(self.at(u + du, y + k, v + dv))

    def sign(self, u, y, v, to, *lines, wood='birch'):
        """Notice on a wall, reading towards to."""
        if self.inside(u, v) and self.at(u, y, v) not in self.p.cells:
            self.set(u, y, v, f'{wood}_wall_sign[facing=@{to}]')
            self.p.signs[self.at(u, y, v)] = lines
            return True
        return False

    def face(self, rows, top, v, letters, u0=0):
        """Draws rows of text on the plane v, the first row at height top. '.' skips, '_' clears."""
        if isinstance(rows, str):
            rows = rows.split()
        for i, row in enumerate(rows):
            if u0 == 0 and len(row) != self.U:
                raise ValueError(f'row {row} has {len(row)} letters, not {self.U}')
            for j, c in enumerate(row):
                if c != '.':
                    self.set(u0 + j, top - i, v, None if c == '_' else letters[c])


def letters(wall, trim, panel=None, glass=GLASS, **more):
    """Usual letters for facades. wall and trim are families with _slab, _stairs and _wall; panel is a third material."""
    wa, tr = (s[:-1] if s.endswith('minecraft:bricks') else s for s in (full(wall), full(trim)))
    out = {'#': wall, '=': trim, '%': panel or trim, 'g': glass, 'G': 'create:framed_glass', 'I': 'create:industrial_iron_window',
           'V': 'create:vertical_framed_glass', 'H': 'create:horizontal_framed_glass',
           'n': f'{tr}_slab[type=bottom]', 'u': f'{tr}_slab[type=top]',
           'c': f'{tr}_stairs[facing=@i,half=top]', 's': f'{tr}_stairs[facing=@i,half=bottom]',
           'C': f'{wa}_stairs[facing=@i,half=top]', 'S': f'{wa}_stairs[facing=@i,half=bottom]',
           'N': f'{wa}_slab[type=bottom]', 'U': f'{wa}_slab[type=top]',
           '|': f'{tr}_wall', '!': f'{wa}_wall', 'b': 'iron_bars',
           'a': 'factory_blocks:fan[facing=@o,on=false]', 'L': RF + 'azalea_hedge', 'l': RF + 'oak_hedge',
           't': 'spruce_trapdoor[facing=@i,half=top,open=false]', 'T': 'spruce_trapdoor[facing=@o,half=bottom,open=true]',
           'p': 'chain[axis=y]', 'R': 'redstone_lamp', 'f': RF + 'spruce_lattice_fence'}
    out.update(more)
    return out


# ---------------------------------------------------------------- stairs and cores

def flight(p, x, z, facing, y0, rise, width=2, block='tfmg:concrete_stairs'):
    """One flight from the slab at y0 to the slab at y0 + rise; the upper slab opens over the last four steps, head room included."""
    dx, dz = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}[facing]
    for k in range(width):
        for i in range(rise):
            cx, cz = x + dx * i + abs(dz) * k, z + dz * i + abs(dx) * k
            y = y0 + 1 + i
            if 0 <= y0 + rise < p.h and i >= rise - 4:
                p.set(cx, y0 + rise, cz, AIR)
            if 0 <= y < p.h:
                p.set(cx, y, cz, f'{block}[facing={facing},half=bottom]')
            for up in (1, 2):
                p.keep.add((cx, y + up, cz))


class Core:
    """Stair strip on the left party wall. x: flight 1..sw, wall, landing cw, wall xw. z: landings c0 and c1 = c0 + 5.

    Every flight ends with its last step at c0 + 4, so storeys of different height can follow each other.
    """

    def __init__(self, c0, sw=2, x=1, wall=None, steps='tfmg:concrete_stairs'):
        self.c0, self.c1, self.sw, self.x = c0, c0 + 5, sw, x
        self.cw, self.xw = x + sw + 1, x + sw + 2
        self.wall, self.steps = wall or con('light_gray'), steps

    def up(self, p, y, rise):
        flight(p, self.x, self.c0 + 5 - rise, 'south', y, rise, self.sw, self.steps)

    def arrive(self, p, below=4):
        flight(p, self.x, self.c0 + 5 - below, 'south', -below, below, self.sw, self.steps)

    def walls(self, p, y, h, rise=4, front=True):
        t = y + h - 1
        if front:
            p.fill(self.x, y + 1, self.c0 - 1, self.xw, t, self.c0 - 1, self.wall)
        p.fill(self.x, y + 1, self.c1 + 1, self.xw, t, self.c1 + 1, self.wall)
        p.fill(self.xw, y + 1, self.c0 - 1 if front else self.c0 + 5 - rise, self.xw, t, self.c1 + 1, self.wall)
        p.fill(self.x + self.sw, y + 1, self.c0 + 5 - rise, self.x + self.sw, t, self.c0 + 4, self.wall)
        for k in (1, 2):
            for z in range(self.c0, self.c1 + 1):
                p.keep.add((self.cw, y + k, z))
            for x in range(self.x, self.xw):
                p.keep.add((x, y + k, self.c0 + 4 - rise))
                p.keep.add((x, y + k, self.c1))


def shell(p, y, h, f, b, wall, floor, edge=None):
    """Slab, party walls and plain front and back walls between z = f and z = b."""
    W = p.w
    p.fill(0, y, f, W - 1, y, b, edge or wall)
    p.fill(1, y, f + 1, W - 2, y, b - 1, floor)
    if h > 1:
        p.ring(0, y + 1, f, W - 1, y + h - 1, b, wall)


# ---------------------------------------------------------------- roofs

def slab(block):
    b = full(block)
    return (b[:-1] if b.endswith('minecraft:bricks') else b) + '_slab[type=bottom]'


def flat_roof(p, f, b, core, wall, trim, deck=None, below=4, parapet=1, head=True, y=0):
    """Deck, parapet with coping and the stair house. Needs a part at least 6 high."""
    W = p.w
    p.fill(0, y, f, W - 1, y, b, trim)
    p.fill(1, y, f + 1, W - 2, y, b - 1, deck or con('gray'))
    if parapet:
        p.ring(0, y + 1, f, W - 1, y + parapet, b, wall)
        p.ring(0, y + parapet + 1, f, W - 1, y + parapet + 1, b, slab(trim))
    if y == 0:
        core.arrive(p, below)
    if head:
        stair_house(p, core, wall, trim, y)


def stair_house(p, core, wall, trim, y=0):
    x0, x1, z0, z1 = core.x - 1, core.xw, core.c0 - 1, core.c1 + 1
    p.ring(x0, y + 1, z0, x1, y + 3, z1, wall)
    p.fill(x0, y + 4, z0, x1, y + 4, z1, trim)
    p.fill(core.x + core.sw, y + 1, core.c0 + 1, core.x + core.sw, y + 1, core.c0 + 4, 'iron_bars')
    V(p, 'north', y=y).door(x1, core.c1, 'r', IA + 'metal_door', open_=True)
    p.set(x1, y + 2, core.c0 + 1, GLASS)
    p.set(x1, y + 2, core.c0 + 2, GLASS)


def solar(p, x, z, y=1):
    """Solar water heater: dark sloped panel facing the front with a white tank behind it."""
    for k in (0, 1):
        put(p, x + k, y, z, 'deepslate_tile_stairs[facing=south,half=bottom]')
        put(p, x + k, y, z + 1, 'deepslate_tiles')
        put(p, x + k, y + 1, z + 1, 'smooth_quartz_slab[type=bottom]')


def panels(p, x, z, n=3, y=1):
    """Row of solar panels."""
    for k in range(n):
        put(p, x + k, y, z, 'daylight_detector[inverted=false]')


def tank(p, x, z, y=1, color='white'):
    """Water tank on legs."""
    for a in (0, 1):
        for c in (0, 1):
            if put(p, x + a, y, z + c, 'iron_bars'):
                put(p, x + a, y + 1, z + c, con(color))
                put(p, x + a, y + 2, z + c, con(color) + '_slab[type=bottom]')


def cooler(p, x, z, facing='north', y=1):
    """Air conditioning unit with a duct."""
    if put(p, x, y, z, f'factory_blocks:medium_fan[facing={facing}]'):
        put(p, x + 1, y, z, IA + 'metal_vent')
        put(p, x + 1, y, z + 1, IA + 'metal_plate_block')


def antenna(p, x, z, y=1, n=3):
    for k in range(n):
        put(p, x, y + k, z, 'iron_bars' if k < n - 1 else 'lightning_rod[facing=up]')


def gable(p, y, x0, x1, z0, z1, roof, wall, steep=False, axis='z', over=1, close=True):
    """Pitched roof. axis is the ridge direction; x0..x1 and z0..z1 are the walls, eaves stick out by over.

    roof is a family with _stairs and _slab. Gable walls are closed with wall. Returns the ridge height.
    """
    s = V(p, 'north' if axis == 'z' else 'west', (x0, z0, x1, z1), y)
    n, hi = s.U, 0
    for i in range(-over, (n + 1) // 2):
        a, c = i, n - 1 - i
        ys = ([2 * i, 2 * i + 1] if i >= 0 else [2 * i + 1]) if steep else [i]
        for w in range(-over, s.N + over):
            for yy in ys:
                last = yy == ys[-1]
                for u, d in ((a, 'r'), (c, 'l')):
                    if a == c:
                        s.set(u, yy, w, roof + '_slab[type=bottom]' if last else roof)
                    else:
                        s.set(u, yy, w, f'{roof}_stairs[facing=@{d},half=bottom]' if last else roof)
                hi = max(hi, yy)
        if close and i >= 0:
            for w in (0, s.N - 1):
                for u in range(a + 1, c):
                    for yy in ys:
                        s.set(u, yy, w, wall)
    return y + hi


def flank(p, core, panel, y=0, h=4):
    """Side walls rarely stay hidden: vertical strips of the panel material, stair windows on the left, kitchen and bath windows on the right."""
    for x, spots in ((0, ((core.c0 + 2, 2, 3),)), (p.w - 1, ((core.c0 + 1, 2, 2), (core.c0 + 4, 2, 2)))):
        for z in (core.c0 - 1, core.c1 + 1):
            p.fill(x, y, z, x, y + h - 1, z, panel)
        for z, a, b in spots:
            for k in range(a, b + 1):
                p.set(x, y + k, z, GLASS)


def save(name, base, floors=(), roof=None, core=None, panel=None, **info):
    if core:
        for part in floors:
            flank(part, core, panel or con('gray'), 0, part.h)
    building(name, base, floors, roof, **info)


def under_roof(p, x0, y0, z0, x1, y1, z1, block):
    """Fills only empty cells that lie below the roof, for walls in an attic."""
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            top = max((y for y in range(p.h) if (x, y, z) in p.cells), default=0)
            for y in range(y0, min(y1, top) + 1):
                if (x, y, z) not in p.cells:
                    p.set(x, y, z, block)


def stripes(a, b):
    """Corrugated sheet: two close tones in turn along the wall."""
    return lambda x, y, z: a if (x + z) % 2 else b


def house(p, y, h, x0, z0, x1, z1, wall, floor, corner=None, edge=None):
    """Free-standing storey: slab, four walls, corner boards. wall may be a function."""
    p.fill(x0, y, z0, x1, y, z1, edge or corner or floor)
    p.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, floor)
    p.ring(x0, y + 1, z0, x1, y + h - 1, z1, wall)
    if corner:
        for x in (x0, x1):
            for z in (z0, z1):
                p.fill(x, y + 1, z, x, y + h - 1, z, corner)


def bar(width, base, *spans):
    """One row of a wide facade: base letter, then (first, last, letter) spans painted over it."""
    row = [base] * width
    for a, b, c in spans:
        row[a:b + 1] = [c] * (b - a + 1)
    return ''.join(row)


def cross(v, u, y, w, block):
    """Plus sign, 3 x 3."""
    for du, dy in ((0, 1), (-1, 0), (0, 0), (1, 0), (0, -1)):
        v.set(u + du, y + dy, w, block)


def car(v, u, w, color, n=5, deep=False):
    """Parked car, n long and two wide, nose towards the street (or along the wall if deep is False)."""
    at = (lambda a, c: (u + c, w + a)) if deep else (lambda a, c: (u + a, w + c))
    nose, tail = ('i', 'o') if deep else ('r', 'l')
    for c in (0, 1):
        for a in range(n):
            q = at(a, c)
            v.put(q[0], 1, q[1], 'black_concrete' if a in (1, n - 2) else f'{con(color)}_stairs[facing=@{nose},half=bottom]' if a == 0 else con(color))
            if 1 < a < n - 1:
                v.put(q[0], 2, q[1], 'black_stained_glass')
            elif a == n - 1:
                v.put(q[0], 2, q[1], f'{con(color)}_slab[type=bottom]')


def thin(p, r, n=4):
    """Keeps n containers of a large part, the others become plain crates."""
    spots = sorted(c for c, b in p.cells.items() if parse(b)[0] in ('minecraft:chest', 'minecraft:barrel'))
    r.shuffle(spots)
    for c in spots[n:]:
        p.set(*c, CNF + 'wooden_crate[facing=south]')
    return p


def wanted(name):
    """Lets a script be called with building names to write only those."""
    names = [a for a in sys.argv[1:] if not a.startswith('-')]
    return not names or any(name.startswith(n) for n in names)
