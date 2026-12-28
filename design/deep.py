"""Basements that are planned by hand: the shelters of the schools and the car parks of several storeys.

basements.py calls this for the buildings in PLANS and digs all others by itself. A plan returns its storeys, the upper
one first; each is a part of its own (basement, basement_2, ...) whose uppermost layer is the floor of the storey above.
"""
import basement_rooms as R
from kit import AIR, SIDES, rng, split
from midcity_lib import CNF, IA, RF, V, Piece, car, con

DEEP, H = 5, 6
FB = 'factory_blocks:'
CONCRETE = 'tfmg:concrete'
BACK = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}


class Level:
    """One storey below. What is dug stays a set of cells until finish(), so furniture knows where it may stand."""

    def __init__(self, house, wall=CONCRETE, floor='smooth_stone', ceiling=CONCRETE):
        self.house, self.p, self.open = house, Piece(house.w, H, house.d), set()
        self.wall, self.floor, self.ceiling, self.ways = wall, floor, ceiling, []
        self.most = None  # how many containers may stay

    def room(self, x0, z0, x1, z1, thick=1, floor=None):
        """An empty box between two inner corners, with walls around it where nothing is dug yet."""
        p = self.p
        for x in range(max(0, x0 - thick), min(p.w, x1 + thick + 1)):
            for z in range(max(0, z0 - thick), min(p.d, z1 + thick + 1)):
                if x0 <= x <= x1 and z0 <= z <= z1:
                    self.open.add((x, z))
                    p.set(x, 0, z, floor or self.floor)
                    for y in (1, 2, 3):
                        p.set(x, y, z, None)
                elif (x, z) not in self.open and p.get(x, 1, z) is None:
                    p.fill(x, 0, z, x, 3, z, self.wall)
                p.set(x, 4, z, self.ceiling)
        return V(p, 'north', (x0, z0, x1, z1))

    def solid(self, x0, z0, x1, z1):
        """Closes a box again, for walls and rooms inside a larger one."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.open.discard((x, z))
                self.p.fill(x, 0, z, x, 3, z, self.wall)
        return self

    def keep(self, cells):
        self.p.keep.update((x, y, z) for x, z in cells for y in (1, 2, 3))

    def arrive(self, way, step='tfmg:concrete_stairs'):
        """The stairs or the ramp by which this storey is reached."""
        self.ways.append(way)
        descend(self.p, way, self.wall, step)
        self.keep(way.at(a, b) for a in (-1, -2, -3)[:3 if way.ramp else 2] for b in range(way.width))

    def leave(self, way, railing=False):
        """The hole for a way down to the next storey, with bars around it."""
        opened = sorted(set(way.opened()))
        hole = {way.at(a, b) for a in opened for b in range(way.width)}
        self.keep(hole)
        self.keep(way.at(way.length + k, b) for k in range(3 if way.ramp else 1) for b in range(way.width))
        landing = {way.at(way.length, b) for b in range(way.width)}
        if railing:
            for side, (dx, dz) in SIDES.items():
                for x, z in sorted(hole - {way.at(way.length - 1, b) for b in range(way.width)}):
                    out = (x + dx, z + dz)
                    if out in self.open and out not in hole and out not in landing:
                        self.p.set(out[0], 1, out[1], f'{IA}metal_railing[{BACK[side]}=true]')
            return
        for a, b in [(a, b) for a in opened[:-1] for b in (-1, way.width)] + [(opened[0] - 1, b) for b in range(-1, way.width + 1)]:
            x, z = way.at(a, b)
            if (x, z) in self.open and self.p.get(x, 1, z) is None:
                self.p.set(x, 1, z, 'iron_bars')

    def finish(self):
        for x, z in self.open:
            for y in (1, 2, 3):
                self.p.cells.setdefault((x, y, z), AIR)
        return self.p


def descend(p, way, wall, step):
    """The way down: solid under the steps, clear above them."""
    for b in range(way.width):
        for i, half in enumerate(way.steps):
            x, z = way.at(i, b)
            for y in range(1, half // 2 + 1):
                p.set(x, y, z, wall)
            if way.ramp:
                if half % 2:
                    p.set(x, half // 2 + 1, z, 'tfmg:concrete_slab[type=bottom]')
                else:
                    p.set(x, half // 2, z, CONCRETE)
            else:
                p.set(x, half // 2, z, f'{step}[facing={way.facing},half=bottom]')
        for i, y in way.clear():
            if y <= DEEP:
                x, z = way.at(i, b)
                p.set(x, y, z, AIR)
                p.keep.add((x, y, z))


# ---------------------------------------------------------------- shelters of the schools

BLANKETS = ('blue', 'light_blue', 'red', 'orange', 'yellow', 'lime', 'purple', 'pink', 'brown', 'gray', 'cyan')


def sleepers(level, r, hall, first):
    """Places to sleep on the floor: a blanket and a pillow each. Two side by side, then a path or the row of pillars (first is one of
    them, they stand six apart); a path across behind every row. All heads on one side. A few lie askew, a few are gone."""
    p, (x0, z0, x1, z1) = level.p, hall
    free = lambda x, z: (x, z) in level.open and (x, 1, z) not in p.keep and p.get(x, 1, z) is None
    rows = (z1 - z0 - 2) // 3
    for z in range(z0 + (z1 - z0 + 1 - 3 * rows + 1) // 2, z1 - 1, 3):
        colour = r.choice(BLANKETS)
        for x in range(x0 + 2, x1 - 1):
            place = (x - first) % 6
            if place in (0, 3):
                if place == 0 and free(x, z) and r.random() < .2:  # between the pillars: what they carried
                    p.set(x, 1, z, r.choice(('brown_wool', 'create:cardboard_block[axis=x]', f'{CNF}cardboard_crate[facing=south]', 'white_candle',
                                             'orange_wool', 'sea_pickle[pickles=1,waterlogged=false]', 'yellow_wool')))
                continue
            head, foot = z, z + 1
            if place in (1, 4) or r.random() < .5:  # two of one family have the same blankets
                colour = r.choice(BLANKETS)
            if not (free(x, head) and free(x, foot)):
                continue
            luck = r.random()
            if luck < .05:
                continue
            p.set(x, 1, foot, f'{colour}_carpet')
            if luck > .13:  # else the pillow is gone
                p.set(x, 1, head, 'smooth_quartz_slab[type=bottom]' if luck < .4 else 'white_carpet')
            elif free(x + 1 if place in (2, 5) else x - 1, head):  # pushed aside when somebody left in a hurry
                p.set(x + 1 if place in (2, 5) else x - 1, 1, head, f'{colour}_carpet')


def supplies(v, r, first, last):
    """Shelves along a wall: tins and boxes below, water above."""
    for u in range(first, last + 1):
        if v.put(u, 1, 0, r.choice(('create:cardboard_block[axis=@b]', 'dried_kelp_block', IA + 'iron_sheetmetal', 'spruce_planks'))) and (u % 2 or r.random() < .6):
            v.put(u, 2, 0, 'light_blue_stained_glass' if u % 2 else 'create:cardboard_block[axis=@b]')


def first_aid(v, r, u):
    """A corner marked with a green cross on a white wall."""
    for k in (0, 1, 2):
        for y in (1, 2, 3):
            v.set(u + k, y, -1, con('lime') if k == 1 or y == 2 else con('white'))
    v.put(u, 1, 0, 'smooth_quartz'), v.put(u + 2, 1, 0, 'smooth_quartz')
    v.put(u, 2, 0, 'green_candle'), v.put(u + 2, 2, 0, 'white_carpet')
    v.put(u, 1, 2, 'lime_carpet'), v.put(u, 1, 3, 'white_carpet')


def shelter(house, way, lobby, door, hall, boiler, boiler_door, inside=()):
    """A hall with pillars and blankets on the floor, a lobby with the steel door, and a boiler room.
    inside are boxes that stay closed although they lie in the hall."""
    r = rng(house.name + ' shelter')
    level = Level(house, wall=con('light_gray'), floor='smooth_stone')
    p = level.p
    v = level.room(*hall, thick=2)
    for box in inside:
        level.solid(*box)
    level.room(*boiler)
    level.room(*lobby, thick=2)
    ends = [way.at(a, b) for a in (0, way.length - 1) for b in (0, way.width - 1)]
    level.room(min(x for x, _ in ends), min(z for _, z in ends), max(x for x, _ in ends), max(z for _, z in ends))
    level.arrive(way)
    # green and white stripes beside the stairs, a sign on the way down and one at the door
    for a in range(-1, 5):
        for b in (-1, way.width):
            x, z = way.at(a, b)
            if (x, z) not in level.open:
                for y in (1, 2, 3, 4):
                    p.set(x, y, z, con('lime') if a % 2 else con('white'))
    where = way.at(0, 0) if way.outside else way.at(1, 0)
    p.notice(where[0], 4 if way.outside else DEEP, where[1], way.facing, 'SHELTER', 'down the stairs', 'Walk, do not run')
    if way.outside:
        ajar = r.randrange(2)
        side = {'north': ('west', 'east'), 'south': ('west', 'east'), 'east': ('north', 'south'), 'west': ('north', 'south')}[way.facing]
        for i in sorted(set(way.opened()) - {way.length - 1}):
            for b in range(way.width):
                x, z = way.at(i, b)
                p.set(x, DEEP, z, f'warped_trapdoor[facing={side[1 - b]},half=top,open={str(b == ajar).lower()}]')
    # the steel door, through a wall two thick
    side, cells = door
    dx, dz = SIDES[side]
    deep = 1 if (cells[0][0] + dx, cells[0][1] + dz) in level.open else 2  # how thick the wall is
    for k, (x, z) in enumerate(cells):
        for y in (1, 2):
            p.set(x, y, z, f'iron_door[facing={side},half={"lower" if y == 1 else "upper"},hinge={"left" if k else "right"},open=true]')
            p.set(x + dx, y, z + dz, None)
            p.keep.update((x + dx * s, y, z + dz * s) for s in (-1, 1, 2, 3))
        level.open.add((x + dx, z + dz))
        p.set(x, 0, z, FB + 'grate'), p.set(x + dx, 0, z + dz, FB + 'grate')
        for s in range(deep):
            p.set(x + dx * s, 3, z + dz * s, FB + 'large_plating')
            for t in (-1, 1):
                x1, z1 = x + dx * s + dz * t, z + dz * s + dx * t
                if (x1, z1) not in cells and (x1 - dx, z1 - dz) not in cells:
                    p.fill(x1, 1, z1, x1, 3, z1, FB + 'large_plating')
    x, z = cells[0]
    if (x - dx, z - dz) in level.open:
        p.notice(x - dx, 3, z - dz, BACK[side], 'SCHOOL SHELTER', 'Door stays SHUT', 'Knock twice,', 'say your name')
    # boiler room
    bx, bz, bside = boiler_door
    b = V(p, bside, boiler)
    bdx, bdz = SIDES[bside]
    if (bx - bdx, bz - bdz) not in level.open:
        level.open.add((bx - bdx, bz - bdz)), p.set(bx - bdx, 1, bz - bdz, None), p.set(bx - bdx, 2, bz - bdz, None)
    p.keep.update((bx - bdx * s, y, bz - bdz * s) for s in (1, 2, 3) for y in (1, 2))
    V(p, 'north').door(bx, bz, {'north': 'o', 'south': 'i', 'east': 'r', 'west': 'l'}[bside], IA + 'metal_door', open_=True)
    R.boiler(b, r)
    # pillars in a regular grid
    x0, z0, x1, z1 = hall
    band = con('lime')
    columns = [x for x in range(x0 + 4, x1 - 2, 6)]
    shift = (x1 - (columns[-1] - x0) - x0 - columns[0]) // 2 if columns else 0
    for x in columns:
        for z in range(z0 + 2, z1 - 1, 4):
            if all((x + shift, y, z) not in p.keep and p.get(x + shift, y, z) is None for y in (1, 2, 3)):
                p.set(x + shift, 1, z, CONCRETE), p.set(x + shift, 2, z, band), p.set(x + shift, 3, z, CONCRETE)
            if (z - z0) % 8 == 2 and (x + shift + 3, z) in level.open:
                p.set(x + shift + 3, 4, z, 'redstone_lamp')
    # along the edge: water and tins, first aid, the battery, the rules
    far = V(p, side, hall)  # v = 0 is the wall opposite the door
    U = far.U
    first_aid(far, r, 1)
    supplies(far, r, U // 2 - 3, U // 2 + 3)
    far.put(U // 2 + 5, 1, 0, 'chest[facing=@i]')
    for k, block in enumerate((FB + 'metalbox', FB + 'circuit', FB + 'cables')):
        far.put(U - 1, k + 1, 0, block)
    far.put(U - 2, 1, 0, 'black_wool'), far.put(U - 1, 1, 1, 'black_carpet')
    far.sign(4, 2, 0, 'i', 'FIRST AID', 'Wash hands', 'before AND after')
    far.sign(U // 2 - 5, 2, 0, 'i', 'SHELTER RULES', '1 Door stays shut', '2 Two cups a day', '3 No crying aloud')
    far.sign(U - 2, 2, 0, 'i', 'Lamp: 1 hour', 'a day. Then', 'tell stories')
    wing = V(p, {'north': 'west', 'south': 'east', 'east': 'north', 'west': 'south'}[side], hall)
    for u in range(3, min(wing.U - 3, 12)):
        R.rack(wing, u, 0, 'i', r, 'food' if u % 3 else 'mixed') if u % 5 else None
    wing.sign(1, 2, 0, 'i', *r.choice((('Class 4b', '21 came in', '9 went out'), ('Day 12', 'Radio silent', 'Nobody came'), ('Mrs Reyes counts', 'at 7 and at 19.', 'ANSWER her'))))
    other = wing.turned('back')
    other.put(2, 1, 0, 'note_block'), other.put(3, 1, 0, 'spruce_slab[type=bottom]')
    other.put(4, 1, 0, 'chest[facing=@i]')
    other.sign(1, 2, 0, 'i', 'Toys: ask first', 'then SHARE')
    sleepers(level, r, hall, columns[0] + shift if columns else x0 + 4)
    return [level]


# ---------------------------------------------------------------- car parks

PAINT = ('white', 'gray', 'red', 'blue', 'light_gray', 'black', 'green', 'orange')
BANDS = ('yellow', 'light_blue', 'lime', 'orange')


def band(level, number):
    """Every storey has its colour on the walls, so that people find their car again."""
    colour = con(BANDS[number - 1])
    for (x, y, z), block in list(level.p.cells.items()):
        if y == 2 and split(block)[0] == level.wall and any((x + dx, z + dz) in level.open for dx, dz in SIDES.values()):
            level.p.set(x, y, z, colour)


def bays(level, side, x0, z0, x1, z1, r, colour, full=.55):
    """A row of parking bays with their noses to the wall on this side; one in two still holds its car."""
    v = V(level.p, side, (x0, z0, x1, z1))
    free = lambda cells: all(v.free(a, 1, c) and (v.at(a, 1, c)[0], v.at(a, 1, c)[2]) in level.open for a, c in cells)
    for k, u in enumerate(range(0, v.U - 1, 3)):
        spot = [(a, c) for a in (u, u + 1) for c in range(v.N)]
        line = [(u + 2, c) for c in range(v.N)] if u + 2 < v.U else []
        for a, c in line:
            if free([(a, c)]):
                v.set(a, 0, c, 'white_concrete')
        if line and k % 2 and free([(u + 2, v.N - 1)]):
            v.set(u + 2, 1, v.N - 1, colour), v.set(u + 2, 2, v.N - 1, CONCRETE), v.set(u + 2, 3, v.N - 1, CONCRETE)
        if not free(spot):
            continue
        luck = r.random()
        if luck < full:
            car(v, u, 0, r.choice(PAINT), 5, True)
        elif luck < full + .14:
            v.put(u, 1, 1, 'black_wool'), v.put(u + 1, 1, 0, r.choice(('create:cardboard_block[axis=x]', 'black_wool', 'composter')))
        elif luck < full + .2:  # somebody slept in the bay
            v.put(u, 1, 1, f'{r.choice(BLANKETS)}_carpet'), v.put(u, 1, 0, 'white_carpet'), v.put(u + 1, 1, 1, 'campfire[lit=false]')


def lamps(level, step=6):
    for x, z in level.open:
        if x % step == 2 and z % step == 3 and level.p.get(x, 4, z) == CONCRETE:
            level.p.set(x, 4, z, 'redstone_lamp')


def lobby(level, x, z, number, up, down, words):
    """The stairs for people: five wide, nine deep, the flight up on one side and the flight down on the other."""
    level.solid(x - 1, z - 1, x + 5, z + 9)
    hall = level.room(x, z, x + 4, z + 8, floor='polished_andesite')
    level.arrive(up)
    if down:
        level.leave(down, railing=True)
    hall.door(5, 0, 'r', IA + 'metal_door', open_=True)
    hall.door(-1, 8, 'l', IA + 'metal_door', open_=number % 2 == 0)
    level.p.notice(x + 2, 3, z, 'south', f'LEVEL -{number}', *words)


def ways(way):
    """Ramps are 4 wide unless said otherwise."""
    return lambda x, z, facing, width=4, ramp=True, outside=False: way(x, z, facing, width, ramp, outside)


def mall(house, way):
    """Three storeys: stores and the first cars, a full deck, and one where nobody should sleep."""
    make = ways(way)
    ramps = [make(17, 29, 'east'), make(38, 22, 'north'), make(2, 13, 'south')]
    flights = [make(21, 12, 'south', 2, False), make(18, 12, 'south', 2, False), make(21, 12, 'south', 2, False)]
    signs = (('Shops upstairs', 'Stores: staff'), ('Yellow is above', 'you are BLUE'), ('Do not sleep', 'down here'))
    out = []
    for n in (1, 2, 3):
        r, level, colour = rng(f'{house.name} deck {n}'), Level(house), con(BANDS[n - 1])
        level.room(2, 3, 41, 32)
        if n == 1:
            for x in (10,):
                level.p.fill(x, 1, 3, x, 3, 23, CONCRETE), level.open.difference_update((x, z) for z in range(3, 24))
            for z in (9, 16, 23):
                level.p.fill(2, 1, z, 10, 3, z, CONCRETE), level.open.difference_update((x, z) for x in range(2, 11))
        level.arrive(ramps[n - 1])
        if n < 3:
            level.leave(ramps[n])
        lobby(level, 18, 10, n, flights[n - 1], flights[n] if n < 3 else None, signs[n - 1])
        band(level, n)
        if n == 1:
            for (z0, z1), kind in (((3, 8), 'stock'), ((10, 15), 'cold'), ((17, 22), 'larder')):
                v = V(level.p, 'west', (2, z0, 9, z1))
                v.door(2 if kind != 'cold' else 3, v.N, 'i', IA + 'metal_door', open_=kind == 'stock')
                getattr(R, kind)(v, r), R.fill_up(v, r)
            rows = [('north', 11, 3, 16, 7), ('north', 25, 3, 36, 7), ('south', 25, 12, 36, 16), ('north', 25, 17, 36, 21), ('north', 11, 20, 22, 24), ('south', 29, 28, 40, 32), ('west', 2, 24, 6, 32)]
        elif n == 2:
            rows = [('north', 2, 3, 16, 7), ('north', 25, 3, 36, 7), ('south', 25, 12, 36, 16), ('north', 25, 17, 36, 21), ('north', 11, 20, 22, 24), ('south', 8, 28, 40, 32)]
        else:
            level.solid(32, 25, 41, 32), level.room(33, 26, 41, 32)
            nest = V(level.p, 'east', (33, 26, 41, 32))
            nest.door(3, nest.N, 'i', IA + 'metal_door', open_=True)
            R.nest(nest, r), R.fill_up(nest, r)
            rows = [('north', 8, 3, 16, 7), ('north', 25, 3, 40, 7), ('east', 37, 10, 41, 23), ('south', 22 + 3, 12, 33, 16), ('north', 25, 17, 33, 21), ('north', 11, 20, 22, 24), ('south', 2, 28, 30, 32)]
        for row in rows:
            bays(level, *row, r, colour, (.5, .62, .4)[n - 1])
        if n == 2:
            level.p.set(24, 1, 25, 'barrel[facing=up]')
        lamps(level)
        out.append(level)
    return out


def furnish(level, r, side, box, kind, door):
    """A room with its door in the wall opposite to side; door counts along that wall."""
    v = level.room(*box)
    v = V(level.p, side, box)
    v.door(door, v.N, 'i', IA + 'metal_door', open_=r.random() < .5)
    getattr(R, kind)(v, r), R.fill_up(v, r)


def ambulance(level, x, z):
    """The same as in the yard of mega_hospital.py."""
    for a in range(6):
        for cx in (x, x + 1):
            level.p.set(cx, 1, z + a, con('black') if a in (1, 4) else con('lime') if a == 3 else con('white'))
            if a:
                level.p.set(cx, 2, z + a, 'black_stained_glass' if a == 1 else con('white'))
            if a > 1:
                level.p.set(cx, 3, z + a, 'smooth_quartz_slab[type=bottom]')


def west_wing(level, r, kinds):
    """Four rooms on a corridor that starts at the west door of the stairs."""
    level.room(20, 12, 21, 16), level.room(2, 15, 21, 16)
    for (side, box), kind in zip((('north', (2, 3, 9, 13)), ('north', (11, 3, 18, 13)), ('south', (2, 18, 9, 28)), ('south', (11, 18, 18, 28))), kinds):
        furnish(level, r, side, box, kind, 3)
    level.p.notice(20, 2, 15, 'west', 'Quiet, please') if level.p.get(21, 2, 15) else None


def hospital(house, way):
    """Ambulances and stores, the car park of the visitors, and what keeps a hospital running."""
    make = ways(way)
    flights = [make(26, 6, 'south', 2, False), make(23, 6, 'south', 2, False), make(26, 6, 'south', 2, False)]
    ambulances, visitors = make(40, 34, 'south', 4, True, True), make(21, 34, 'south', 4, True, True)
    on = make(21, 21, 'south')
    signs = (('Ambulances', 'Lift: emergency'), ('Car park', 'Lift: no'), ('Technical', 'STAFF ONLY'))
    out = []
    for n in (1, 2, 3):
        r, level = rng(f'{house.name} storey {n}'), Level(house, wall=CONCRETE if n != 1 else con('white'))
        if n == 1:
            level.room(29, 3, 43, 33), level.room(26, 15, 43, 33), level.room(40, 34, 43, 43)
            level.room(21, 21, 24, 43)  # the lane of the visitors passes through to the storey below
            level.arrive(ambulances), level.arrive(visitors), level.leave(on)
            level.p.door(25, 1, 32, 'west', IA + 'metal_door', open_=True)
            west_wing(level, r, ('ward_store', 'staff', 'laundry', 'lockers'))
        elif n == 2:
            level.room(2, 2, 43, 43), level.arrive(on)
        else:
            level.room(29, 3, 30, 28)
            west_wing(level, r, ('morgue', 'laundry', 'ward_store', 'stock'))
            furnish(level, r, 'east', (32, 3, 43, 10), 'power', 4), furnish(level, r, 'east', (32, 12, 43, 19), 'plant', 4), furnish(level, r, 'east', (32, 21, 43, 28), 'nest', 4)
        lobby(level, 23, 4, n, flights[n - 1], flights[n] if n < 3 else None, signs[n - 1])
        if n == 1:
            for x, z in ((31, 6), (35, 6), (39, 6), (28, 19)):
                ambulance(level, x, z)
            # the lift to the emergency storey, right below it
            for x in (32, 33, 34):
                level.p.fill(x, 1, 33, x, 3, 33, IA + 'iron_sheetmetal' if x != 33 else con('lime'))
                level.open.discard((x, 33))
            level.p.notice(33, 2, 32, 'north', 'EMERGENCY', 'Lift up', 'out of order:', 'carry them')
            for z in range(16, 32, 5):
                for x in (29, 37):
                    if level.p.get(x, 1, z) is None:
                        level.p.fill(x, 1, z, x, 3, z, CONCRETE), level.p.set(x, 2, z, con('lime'))
            for x, z, b in ((42, 5, 'white_bed[facing=north,part=foot]'), (42, 4, 'white_bed[facing=north,part=head]'), (42, 20, 'white_wool'), (42, 21, 'create:cardboard_block[axis=x]'),
                            (42, 22, FB + 'metalbox'), (30, 31, 'barrel[facing=up]')):
                level.p.set(x, 1, z, b)
            level.most = 1
        elif n == 2:
            band(level, n)
            for k, row in enumerate((('north', 2, 2, 20, 6), ('west', 2, 9, 6, 38), ('east', 39, 8, 43, 40), ('south', 8, 39, 37, 43), ('north', 30, 2, 38, 6), ('south', 28, 16, 36, 20),
                                     ('north', 28, 21, 36, 25), ('south', 10, 16, 18, 20), ('north', 10, 21, 18, 25), ('south', 28, 30, 36, 34))):
                bays(level, *row, r, con(BANDS[1]), .5)
            level.p.set(26, 1, 37, 'barrel[facing=up]')
            level.most = 1
        else:
            level.most = 2
        lamps(level)
        out.append(level)
    return out


def garage(house, way, ramps, rows, signs):
    """The storeys under a parking garage, ramps on alternating sides."""
    make = ways(way)
    ramps = [make(*q) for q in ramps]
    out = []
    for n, places in enumerate(rows, 1):
        r, level = rng(f'{house.name} deck {n}'), Level(house)
        level.room(2, 2, 21, 19)
        level.arrive(ramps[n - 1])
        if n < len(rows):
            level.leave(ramps[n])
        band(level, n)
        for row in places:
            bays(level, *row, r, con(BANDS[n - 1]))
        lamps(level, 5)
        facing, x, z, sx, sz, lines = signs[n - 1]
        level.p.set(x, 1, z, 'barrel[facing=up]' if n < len(rows) else 'chest[facing=north]')
        level.p.notice(sx, 2, sz, facing, f'LEVEL -{n}', *lines)
        out.append(level)
    return out


def town(house, way):
    """The hall runs around the stairs, which lie in the middle of the school."""
    return shelter(house, way(10, 11, 'south', 2, False, False), (10, 9, 11, 10), ('north', [(10, 8), (11, 8)]), (2, 2, 21, 19), (16, 15, 21, 19), (18, 14, 'south'),
                   ((9, 8, 12, 16), (15, 14, 21, 19)))


def bunker(house, way):
    """Under the store room of the prepper: a lobby with a steel door and the rooms of a family; below it what should have lasted ten years."""
    down, on = way(17, 15, 'north', 2, False, False), way(13, 18, 'west', 2, False, False)
    up, low = Level(house, wall=con('light_gray')), Level(house)
    p, r = up.p, rng('bunker 1')

    def box(level, side, *corners):
        level.room(*corners)
        return V(level.p, side, corners)
    box(up, 'north', 17, 11, 18, 15), box(up, 'north', 15, 16, 20, 19)
    hall = box(up, 'west', 7, 11, 13, 19)
    bunks, radio, cell = box(up, 'north', 2, 3, 7, 9), box(up, 'north', 9, 3, 13, 9), box(up, 'east', 15, 3, 20, 8)
    wash, larder = box(up, 'west', 2, 11, 5, 14), box(up, 'west', 2, 16, 5, 19)
    up.arrive(down), up.leave(on)
    R.shut(hall, 5, hall.N), R.shut(cell, 2, cell.N)
    bunks.door(5, bunks.N, 'i', IA + 'metal_door', open_=True), radio.door(1, radio.N, 'i', IA + 'metal_door', open_=True)
    wash.door(1, wash.N, 'i', IA + 'metal_door'), larder.door(1, larder.N, 'i', IA + 'metal_door', open_=True)
    p.notice(15, 2, 18, 'east', 'Shoes off.', 'Boots OFF.', 'I mean it', wood='spruce')
    p.set(20, 1, 19, 'cauldron'), p.set(20, 1, 16, FB + 'metalbox'), p.set(20, 2, 16, FB + 'metalbox'), p.set(19, 1, 19, 'black_carpet')
    # the family
    R.shelter(bunks, r), R.fill_up(bunks, r)
    R.wash(wash, r), R.larder(larder, r)
    R.sofa(hall, 2, 0, 'i', 3, 'brown'), hall.put(3, 1, 2, CNF + 'spruce_coffee_table[legs=wood]')
    for u in (0, 1):
        R.rack(hall, u, 0, 'i', r, 'paper')
    hall.put(0, 1, 5, 'spruce_planks'), hall.put(0, 2, 5, RF + 'television[facing=@l,powered=false]')
    R.dining(hall, 3, 3, r, True, 'spruce')
    hall.sign(2, 2, 0, 'i', 'Year 1: 4 of us', 'Year 2: 4', 'Year 3: 3', wood='spruce')
    # the radio, and the one who was locked in
    for u in range(radio.U):
        radio.put(u, 1, 0, 'spruce_planks' if u % 2 else FB + 'metalbox')
        radio.put(u, 2, 0, (FB + 'circuit', RF + 'computer[facing=@o,powered=false]', FB + 'bcircuit', 'note_block', FB + 'circuit')[u])
        radio.put(u, 3, 0, FB + 'cables')
    R.chair(radio, 1, 1, 'i', 'spruce')
    radio.sign(0, 2, 3, 'r', '4625 kHz', 'answers at night', 'Is it one of us?', wood='spruce')
    radio.put(0, 1, 5, 'chest[facing=@r]'), p.stocks.update({radio.at(0, 1, 5): 'prepper'})
    R.rack(radio, 0, 4, 'r', r, 'paper')
    p.notice(13, 2, 6, 'west', 'DO NOT OPEN', 'That is not', 'Karl any more', wood='spruce')
    R.bed(cell, 0, 1, 'o', 'gray'), cell.put(3, 1, 1, 'spawner'), cell.put(5, 1, 0, 'composter')
    for u, w, colour in ((2, 1, 'red'), (3, 2, 'brown'), (4, 0, 'gray'), (1, 4, 'red')):
        cell.put(u, 1, w, colour + '_carpet')
    # the storey below
    p, r = low.p, rng('bunker 2')
    box(low, 'north', 9, 18, 13, 19), box(low, 'north', 14, 3, 15, 20)
    grow, food = box(low, 'west', 3, 3, 12, 8), box(low, 'west', 3, 10, 12, 16)
    power, guns, shop = box(low, 'east', 17, 3, 21, 8), box(low, 'east', 17, 10, 21, 14), box(low, 'east', 17, 16, 21, 20)
    low.arrive(on)
    R.shut(guns, 2, guns.N)
    for v, u, ajar in ((grow, 3, True), (food, 3, False), (power, 3, True), (shop, 2, False)):
        v.door(u, v.N, 'i', IA + 'metal_door', open_=ajar)
    for w in range(1, grow.N - 2):  # mushrooms in beds on both sides, water along the end wall
        for u in (0, 1, 4, 5):
            grow.set(u, 0, w, 'podzol')
            if r.random() < .6:
                grow.put(u, 1, w, r.choice(('brown_mushroom', 'red_mushroom', 'brown_mushroom', 'moss_carpet')))
    for u in range(grow.U):
        for y in (1, 2):
            grow.put(u, y, 0, IA + 'iron_sheetmetal' if u % 2 else 'light_blue_stained_glass')
    grow.put(0, 1, grow.N - 1, 'composter[level=4]'), grow.put(5, 1, grow.N - 1, 'cauldron')
    R.rows(food, r, 'food')
    food.put(food.U - 1, 1, food.N - 1, 'chest[facing=@o]'), p.stocks.update({food.at(food.U - 1, 1, food.N - 1): 'prepper'})
    food.sign(0, 2, food.N - 1, 'r', '10 years of food', 'for one.', 'We are four.', wood='spruce')
    R.power(power, r), R.weapon_room(guns, r), R.hobby(shop, r)
    p.notice(14, 3, 3, 'south', 'Count every', 'Sunday. Tell', 'no one how low', wood='spruce')
    for level, most in ((up, 3), (low, 3)):
        level.most = most
        for x, z in ((10, 15), (18, 17), (11, 6), (14, 6), (14, 14), (8, 13)):
            if level.p.get(x, 4, z) == CONCRETE and (x, z) in level.open:
                level.p.set(x, 4, z, 'redstone_lamp')
    return [up, low]


def containment(house, way):
    """What the laboratory did not show its visitors: cells, cold rooms and the one who opened them."""
    r, level = rng('containment'), Level(house, wall=con('white'), floor=IA + 'ceramic_floortiles')
    level.room(20, 3, 23, 27)
    level.arrive(way(20, 20, 'north', 2, False, False))
    for side, x0, x1, kinds in (('west', 3, 18, ('lab', 'morgue', 'cold')), ('east', 25, 40, ('jail', 'nest', 'power'))):
        for (z0, z1), kind in zip(((3, 10), (12, 18), (20, 27)), kinds):
            furnish(level, r, side, (x0, z0, x1, z1), kind, 2 if kind == 'morgue' else 4)
    level.p.notice(22, 2, 3, 'south', 'CONTAINMENT', 'Subject 9 is', 'NOT asleep') if level.p.get(22, 2, 3) is None else None
    for z in range(4, 27, 6):
        level.p.set(22, 0, z, con('orange')), level.p.set(23, 0, z, con('orange'))
    lamps(level)
    level.most = 3
    return [level]


PLANS = {
    'lone_laboratory': containment,
    'lone_prepper': bunker,
    **{f'town_school_{c}': town for c in ('frontier', 'heartland', 'savanna', 'timber')},
    'metro_mall': mall,
    'mega_hospital': hospital,
    'medium_parking': lambda h, way: garage(h, way, [(18, 14, 'north'), (2, 6, 'south')],
                                            [[('north', 6, 2, 17, 6), ('south', 9, 15, 14, 19)], [('north', 9, 2, 21, 6), ('east', 17, 8, 21, 18), ('south', 6, 15, 14, 19)]],
                                            [('south', 17, 8, 12, 2, ('Exit: ramp', 'Lift: no'),), ('north', 2, 19, 13, 19, ('Ramp blocked?', 'Walk. QUIETLY'))]),
    'metro_garage': lambda h, way: garage(h, way, [(18, 16, 'west'), (5, 2, 'east'), (18, 16, 'west')],
                                          [[('west', 2, 7, 6, 15), ('east', 17, 4, 21, 12)], [('west', 2, 8, 6, 16), ('east', 17, 4, 21, 12)],
                                           [('north', 6, 2, 17, 6), ('west', 2, 8, 6, 16), ('east', 17, 8, 21, 13)]],
                                          [('north', 2, 18, 4, 19, ('Long term', 'Very long term')), ('north', 3, 18, 5, 19, ('Residents only', 'Those who are left')),
                                           ('north', 3, 19, 5, 19, ('LAST LEVEL', 'I came down here', 'to be alone'))]),
    'small_school': lambda h, way: shelter(h, way(2, 8, 'south', 1, False, False), (1, 5, 3, 7), ('east', [(4, 6)]), (6, 2, 21, 19), (1, 15, 3, 19), (4, 17, 'west')),
    'medium_school': lambda h, way: shelter(h, way(11, 12, 'north', 2, False, True), (11, 13, 12, 14), ('south', [(11, 15), (12, 15)]), (4, 17, 32, 31), (35, 18, 38, 24), (34, 21, 'east')),
    'metro_school': lambda h, way: shelter(h, way(29, 20, 'south', 2, False, True), (29, 18, 30, 19), ('north', [(29, 17), (30, 17)]), (10, 2, 37, 15), (2, 3, 7, 9), (8, 6, 'west')),
}
