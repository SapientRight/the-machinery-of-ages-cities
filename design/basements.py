"""Digs basements under finished buildings. Run it last, after rural.py, lone.py, midcity.py and metropolis.py:

python -B tmoa-mods/cities/design/basements.py [name prefixes]

The finished ground floor is read, a place for stairs down is looked for (under the stairs that lead up where possible),
and rooms are laid out on both sides of a corridor at the foot of the stairs. Nothing above changes but the opening.
Every basement is walked through afterwards; one that fails is laid out again and never written broken.

Layers of the part: 0 floor, 1 to 3 rooms, 4 ceiling, 5 the height of the ground floor slab, where only the opening is set.
"""
import json
import sys

import basement_rooms as R
import deep
from kit import AIR, DATA, SIDES, rng, split
from midcity_check import read, walk
from midcity_lib import IA, V, Piece, con

DEEP = 5
H = DEEP + 1
SOFT = ('_carpet', 'door_mat', ':air')
BACK = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}

# ---------------------------------------------------------------- what lies under which building
# rooms in order of importance, then largest inner width and depth
HOME = (('lumber', 'boiler', 'pantry', 'laundry', 'hobby'), 9, 8)
FARM = (('pantry', 'casks', 'boiler', 'lumber'), 9, 7)
HIDE = (('shelter', 'pantry', 'boiler', 'lumber'), 9, 8)
VILLA = (('casks', 'hobbyroom', 'laundry', 'boiler', 'lumber'), 13, 12)
FLATS = (('cages', 'laundry', 'boiler', 'cages', 'hobby', 'lumber'), 14, 14)
BLOCK = (('cages', 'laundry', 'plant', 'cages', 'power', 'hobbyroom', 'nest'), 18, 17)
SHOP = (('stock', 'boiler', 'staff', 'wash', 'lumber'), 12, 13)
FOOD = (('larder', 'casks', 'staff', 'boiler', 'wash'), 13, 13)
DRUG = (('stock', 'cold', 'archive', 'wash'), 11, 13)
OFFICE = (('archive', 'server', 'plant', 'staff', 'power', 'stock'), 18, 17)
TOWER = (('plant', 'archive', 'server', 'power', 'staff', 'stock', 'nest'), 20, 18)
HOTEL = (('laundry', 'larder', 'casks', 'staff', 'boiler', 'stock'), 17, 16)
BANK = (('vault', 'archive', 'power', 'staff'), 16, 14)
MARKET = (('stock', 'cold', 'larder', 'plant', 'staff', 'wash', 'nest'), 22, 18)
HARDWARE = (('stock', 'hobby', 'power', 'staff'), 16, 14)
SCHOOL = ((), 18, 16)  # laid out by deep.py
CLINIC = (('ward_store', 'lab', 'archive', 'boiler'), 13, 13)
HOSPITAL = (('lab', 'morgue', 'ward_store', 'plant', 'laundry', 'archive', 'power', 'nest'), 24, 18)
POLICE = (('jail', 'evidence', 'weapon_room', 'lockers', 'archive', 'power'), 17, 17)
SHERIFF = (('jail', 'weapon_room', 'evidence', 'archive'), 11, 13)
FIRE = (('lockers', 'stock', 'boiler', 'hobbyroom'), 15, 14)
STAGE = (('props', 'staff', 'power', 'wash', 'nest'), 18, 16)
CARS = ((), 20, 19)  # laid out by deep.py

PLAN = {
    'lone_prepper': CARS, 'lone_laboratory': CARS, 'lone_farmhouse': FARM,
    **{f'village_cottage_{c}': FARM for c in ('cold', 'plains', 'warm', 'desert')},
    **{f'village_farmhouse_{c}': FARM for c in ('cold', 'plains', 'warm', 'desert')},
    **{f'village_shop_{c}': SHOP for c in ('cold', 'plains', 'warm', 'desert')},
    'town_house_heartland': HOME, 'town_house_savanna': HOME, 'town_house_timber': HIDE, 'town_ranch_heartland': HIDE, 'town_ranch_savanna': HOME,
    'town_rowhouse': HOME, 'town_cabin_timber': FARM, 'town_shop_heartland': SHOP, 'town_shop_savanna': SHOP, 'town_shop_timber': SHOP,
    'town_general_store': SHOP, 'town_grocery': FOOD, 'town_diner': FOOD, 'town_saloon': FOOD, 'town_drugstore': DRUG, 'town_bank': BANK,
    'town_hotel': HOTEL, 'town_doctor': CLINIC, 'town_sheriff': SHERIFF, 'town_blacksmith': HARDWARE,
    **{f'town_pharmacy_{c}': DRUG for c in ('heartland', 'savanna', 'timber')}, **{f'town_clinic_{c}': CLINIC for c in ('heartland', 'savanna', 'timber')},
    **{f'town_police_{c}': SHERIFF for c in ('heartland', 'savanna', 'timber')},
    **{f'town_school_{c}': SCHOOL for c in ('frontier', 'heartland', 'savanna', 'timber')},
    'small_aegean_flats': FLATS, 'small_aegean_narrow': HOME, 'small_aegean_hotel': HOTEL, 'small_aegean_cafe': FOOD, 'small_nordic_flats': FLATS,
    'small_nordic_house': HIDE, 'small_nordic_shop': SHOP, 'small_rosewood_books': SHOP, 'small_rosewood_craftsman': HOME, 'small_rosewood_loft': FLATS,
    'small_clinic': HOSPITAL, 'small_fire_station': FIRE, 'small_pharmacy': DRUG, 'small_police': POLICE, 'small_school': SCHOOL, 'small_supermarket': MARKET,
    'medium_eixample_block': BLOCK, 'medium_eixample_flats': FLATS, 'medium_eixample_narrow': HOME, 'medium_harbour_canal': SHOP, 'medium_harbour_market': MARKET,
    'medium_harbour_quay': FLATS, 'medium_harbour_stack': OFFICE, 'medium_hospital': HOSPITAL, 'medium_motor_loft': FLATS, 'medium_motor_row': HOME,
    'medium_motor_theatre': STAGE, 'medium_motor_tower': OFFICE, 'medium_office': OFFICE, 'medium_parking': CARS, 'medium_police': POLICE,
    'medium_school': SCHOOL, 'city_bank': BANK, 'city_restaurant': FOOD, 'city_cafe': FOOD, 'city_pizzeria': FOOD, 'city_noodle_house': FOOD, 'town_grill_timber': FOOD, 'city_hardware_store': HARDWARE,
    'large_dune_apartments': BLOCK, 'large_dune_hotel': HOTEL, 'large_dune_sail': TOWER, 'large_dune_townhouse': HOME, 'large_dune_twist': TOWER,
    'large_dune_villa': VILLA, 'large_lakeshore_apartments': BLOCK, 'large_lakeshore_bundle': TOWER, 'large_lakeshore_flats': HOME,
    'large_lakeshore_loft': OFFICE, 'large_lakeshore_round': BLOCK, 'large_lakeshore_slab': TOWER, 'large_lakeshore_store': MARKET,
    'large_neon_block': SHOP, 'large_neon_capsule': FLATS, 'large_neon_flats': HOME, 'large_neon_stack': FOOD, 'large_neon_store': MARKET,
    'mega_avenue_flats': BLOCK, 'mega_bay_flats': HOME, 'mega_crown_tower': TOWER, 'mega_hillside_flats': FLATS, 'mega_lattice_tower': TOWER,
    'mega_needle': TOWER, 'mega_office_pair': TOWER, 'mega_setback_tower': TOWER, 'mega_stagger_residences': BLOCK, 'mega_walkup': FLATS,
    'metro_fire_station': FIRE, 'metro_garage': CARS, 'mega_hospital': CARS, 'metro_hospital': HOSPITAL, 'metro_mall': MARKET, 'metro_office_tower': TOWER,
    'metro_pharmacy': DRUG, 'metro_police': POLICE, 'metro_school': SCHOOL, 'metro_supermarket': MARKET,
}
# Public buildings have one more often than the size of the city says.
CHANCE = {'hospital': .9, 'police': .8, 'bank': .8, 'school': .6, 'fire_station': .5}
# The car ramps of these begin at the building, so there is always something under it.
SURE = {'lone_prepper': 1, 'lone_laboratory': 1, 'metro_mall': 1, 'mega_hospital': 1}
# Buildings with a yard that has room for a cellar door.
OUTSIDE = ('medium_eixample_block', 'medium_school', 'metro_school', 'large_dune_villa')
# Rooms behind an iron door with a button; a building that should have one is laid out again until it does.
STRONG = ('vault', 'weapon_room')
# Room that still makes sense when it is small, for what is left over.
SMALL = ('lumber', 'boiler', 'stock', 'power', 'wash')
WALLS = {'home': ('minecraft:bricks', 'stone_bricks', 'cobblestone'), 'work': ('tfmg:concrete', con('light_gray'), 'stone_bricks', IA + 'ash_bricks'),
         'public': (con('white'), 'tfmg:concrete', IA + 'ceramic_tiles')}
FLOORS = {'home': ('packed_mud', 'smooth_stone', 'cobblestone'), 'work': ('smooth_stone', 'tfmg:concrete', 'polished_andesite'), 'public': ('polished_andesite', 'smooth_stone')}


def sort(theme):
    return 'home' if theme in (HOME, FARM, HIDE, VILLA, FLATS) else 'public' if theme in (HOSPITAL, CLINIC, POLICE, SHERIFF, SCHOOL, DRUG) else 'work'


class House:
    """The ground floor as it is, seen from below."""

    def __init__(self, name):
        self.name, self.path = name, DATA / 'cities/building' / f'{name}.json'
        self.info = json.loads(self.path.read_text(encoding='utf-8'))
        parts = self.info['parts']
        file = lambda part: read(DATA / 'structure' / (part.split(':')[1] + '.nbt'))
        (self.w, self.h, self.d), base = file(parts['base'])
        self.cells = {c: b for c, b in base.items() if b[0] != AIR}
        above = parts['floors'][0] if parts.get('floors') else parts.get('roof')
        if above:
            self.cells.update({(x, y + self.h, z): b for (x, y, z), b in file(above)[1].items() if b[0] != AIR})
        top = max(y for _, y, _ in self.cells) + 1
        self.roofed = {(x, z) for x in range(self.w) for z in range(self.d) if any((x, y, z) in self.cells for y in range(3, top))}
        self.top = top
        self.slab = {(x, z) for x, y, z in self.cells if y == 0}
        for x in range(self.w):
            for z in range(self.d):
                self.cells.setdefault((x, 0, z), ('minecraft:grass_block', {}))
        seen = walk(self.cells, self.w, top, self.d, 0)[0]
        self.nodes = {(x, z) for x, y, z in seen if y == 1 and 0 <= x < self.w and 0 <= z < self.d}
        self.up = [(x, z) for (x, y, z), b in self.cells.items() if y == 1 and b[0].endswith('_stairs') and (x, z) in self.roofed]
        self.doors = {(x, z) for (x, y, z), b in self.cells.items() if y == 1 and b[0].endswith('_door')}

    def free(self, x, y, z):
        b = self.cells.get((x, y, z))
        return b is None or b[0].endswith(SOFT)

    def groups(self, nodes):
        left, out = set(nodes), 0
        while left:
            todo, size = [left.pop()], 1
            while todo:
                x, z = todo.pop()
                for dx, dz in SIDES.values():
                    if (x + dx, z + dz) in left:
                        left.discard((x + dx, z + dz))
                        todo.append((x + dx, z + dz))
                        size += 1
            out += 1
        return out


def climb(ramp):
    """For every step of the way up its height in half blocks."""
    return [i + 1 for i in range(2 * DEEP)] if ramp else [2 * i + 2 for i in range(DEEP)]


class Way:
    """One place where stairs down could begin."""

    def __init__(self, house, x, z, facing, width, ramp=False, outside=False):
        self.x, self.z, self.facing, self.width, self.ramp, self.outside = x, z, facing, width, ramp, outside
        self.f = SIDES[facing]
        self.steps = climb(ramp)
        self.length = len(self.steps)
        self.house = house

    def at(self, a, b):
        """a counts along the way up from the first step, b across."""
        return self.x + self.f[0] * a + abs(self.f[1]) * b, self.z + self.f[1] * a + abs(self.f[0]) * b

    def clear(self):
        """Cells that must be free over the steps, with y = 5 at the ground floor slab."""
        for i, half in enumerate(self.steps):
            full = half // 2
            for y in range(full + 1 + half % 2, full + 4 + half % 2):
                yield i, y

    def opened(self):
        """Steps over which the ground floor is open."""
        return [i for i, y in self.clear() if y == DEEP] + [self.length - 1]

    def score(self):
        """None when nothing can be dug here, otherwise the lower the better."""
        h, inside = self.house, lambda c: 1 <= c[0] < h.w - 1 and 1 <= c[1] < h.d - 1
        cells = {(i, b): self.at(i, b) for i in range(-1, self.length) for b in range(self.width)}
        if not all(inside(c) for c in cells.values()) or not all(inside(self.at(i, b)) for i in (-1, 0) for b in (-1, self.width)):
            return None
        for b in range(self.width):
            x, z = self.at(self.length, b)
            if self.outside and not (0 <= x < h.w and 0 <= z < h.d):
                continue
            if (x, z) not in h.nodes or ((x, z) in h.roofed) == self.outside or not h.free(x, 2, z):
                return None
        opened = sorted(set(self.opened()))
        hole = {cells[i, b] for i in opened for b in range(self.width)}
        for i, y in self.clear():
            if y > DEEP and not all(h.free(cells[i, b][0], y - DEEP, cells[i, b][1]) for b in range(self.width)):
                return None
        for x, z in hole:
            on = h.cells.get((x, 1, z))
            if on and not on[0].endswith(SOFT + ('_stairs',)) or ((x, z) in h.roofed) == self.outside:
                return None
            if any((x + dx, z + dz) in h.doors for dx, dz in SIDES.values()) or (x, z) in h.doors:
                return None
            if not self.outside and (x, z) not in h.slab:
                return None
        left = h.nodes - hole
        if h.groups(left) > h.groups(h.nodes):
            return None
        near = min((abs(x - a) + abs(z - c) for x, z in hole for a, c in h.up), default=6)
        sides = [self.at(i, b) for i in opened for b in (-1, self.width)]
        wall = sum(c not in h.nodes for c in sides) / len(sides)
        under = sum(c in h.up for c in hole)
        return near * 1.0 - 9 * wall - 3 * under - 4 * self.z / h.d + (0 if self.width == 2 else 1.5)


class Hatch(Way):
    """A trapdoor in the floor and a ladder, for houses too narrow for a second flight of stairs."""

    def __init__(self, house, x, z, facing):
        super().__init__(house, x, z, facing, 1)
        self.steps, self.length = [], 1

    def clear(self):
        for y in range(1, DEEP + 3):
            yield 0, y

    def opened(self):
        return [0]

    def score(self):
        h, hole = self.house, (self.x, self.z)
        if not all(1 <= c[0] < h.w - 1 and 1 <= c[1] < h.d - 1 for c in (self.at(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1))):
            return None
        if hole not in h.nodes or hole not in h.roofed or hole not in h.slab or not all(h.free(hole[0], y, hole[1]) for y in (1, 2)):
            return None
        beside = [(hole[0] + dx, hole[1] + dz) for dx, dz in SIDES.values()]
        if any(c in h.doors for c in beside) or not any(c in h.nodes for c in beside) or h.groups(h.nodes - {hole}) > h.groups(h.nodes):
            return None
        return 3 * sum(c in h.nodes for c in beside) - 4 * hole[1] / h.d


def ways(house, theme):
    """Every possible way down, the best first."""
    out = []
    kinds = [(4, True, False), (3, True, False)] if theme is CARS else []
    if house.name.startswith(OUTSIDE):
        kinds.append((2, False, True))
    kinds += [(2, False, False)] if theme[1] > 9 else [(1, False, False)]
    kinds += [(1, False, False)]
    for rank, (width, ramp, outside) in enumerate(dict.fromkeys(kinds)):
        for facing in SIDES:
            for x in range(1, house.w - 1):
                for z in range(1, house.d - 1):
                    way = Way(house, x, z, facing, width, ramp, outside)
                    score = way.score()
                    if score is not None:
                        out.append((rank if ramp or outside else 5, score, x, z, facing, way))
    for facing in SIDES:
        for x in range(1, house.w - 1):
            for z in range(1, house.d - 1):
                way = Hatch(house, x, z, facing)
                score = way.score()
                if score is not None:
                    out.append((9, score, x, z, facing, way))
    # Every kind of way gets its turn, or a hundred bad stairs would hide one good hatch.
    out.sort(key=lambda o: o[:5])
    return [o[-1] for rank in (0, 1, 5, 9) for o in [o for o in out if o[0] == rank][:60]]


def span(house, way, theme):
    """Inner size of the basement as (first, last) along and across the way; None when there is no room for a cellar."""
    most = {'a': theme[2], 'b': theme[1]}
    along_x = way.f[0] != 0
    hall = 2 if theme[1] > 12 else 1
    a0, a1, b0, b1 = -hall, way.length - 1, 0, way.width - 1

    def fits(a, b):
        cells = [way.at(i, j) for i in range(a[0] - 1, a[1] + 2) for j in range(b[0] - 1, b[1] + 2)]
        if not all(0 <= x < house.w and 0 <= z < house.d for x, z in cells):
            return False
        return way.outside or sum(c in house.roofed for c in cells) >= .8 * len(cells)
    if not fits((a0, a1), (b0, b1)):
        return None
    grown = True
    while grown:
        grown = False
        for side in ('b1', 'b0', 'a0', 'a1'):
            a, b = [a0, a1], [b0, b1]
            if side == 'b1':
                b[1] += 1
            elif side == 'b0':
                b[0] -= 1
            elif side == 'a0':
                a[0] -= 1
            elif not way.outside and a1 < 8 and not way.ramp:
                a[1] += 1
            else:
                continue
            if b[1] - b[0] < most['b'] and a[1] - a[0] < most['a'] and a[0] >= -hall - 9 and fits(a, b):
                (a0, a1), (b0, b1) = a, b
                grown = True
    return a0, a1, b0, b1, hall


def cut(first, last, r, wide=7):
    """Splits a stretch into rooms of three to wide cells with a wall between them."""
    size = last - first + 1
    if size < 2:
        return []
    n = max(1, round((size + 1) / (wide - 1)))
    while n > 1 and (size - (n - 1)) / n < 3:
        n -= 1
    widths = [(size - (n - 1)) // n] * n
    for k in range((size - (n - 1)) % n):
        widths[k] += 1
    r.shuffle(widths)
    out, at = [], first
    for w in widths:
        out.append((at, at + w - 1))
        at += w + 1
    return out


def dig(house, way, theme, attempt):
    """Lays out one basement. Returns the part and its rooms, or None."""
    name, r = house.name, rng(f'{house.name} below {attempt}')
    size = span(house, way, theme)
    if not size:
        return None
    a0, a1, b0, b1, hall = size
    kind = sort(theme)
    wall, floor = r.choice(WALLS[kind]), r.choice(FLOORS[kind])
    ceiling = 'spruce_planks' if kind == 'home' else 'tfmg:concrete'
    p = Piece(house.w, H, house.d)
    lower = -hall - 1  # the wall between corridor and lower rooms
    rooms = []
    if lower - a0 >= 3:
        rooms += [(a0, lower - 1, *b, 'low') for b in cut(b0, b1, r, 16 if theme is BANK else 8 if theme[1] > 14 else 7)]
        inner = a0
    else:
        inner = a0  # too shallow for rooms: the corridor becomes a hall
        lower = None
    if a1 >= 3:
        for b in cut(b0, -2, r) + cut(way.width + 1, b1, r):
            rooms.append((1, a1, *b, 'high'))

    def box(a, b, y0, y1, block):
        for i in range(a[0], a[1] + 1):
            for j in range(b[0], b[1] + 1):
                x, z = way.at(i, j)
                for y in range(y0, y1 + 1):
                    p.set(x, y, z, block)

    def dug(a, b):
        box((a[0] - 1, a[1] + 1), (b[0] - 1, b[1] + 1), 0, 0, floor)
        box((a[0] - 1, a[1] + 1), (b[0] - 1, b[1] + 1), 1, 3, wall)
        box((a[0] - 1, a[1] + 1), (b[0] - 1, b[1] + 1), 4, 4, ceiling)
    corridor = ((-hall if lower is not None else inner, -1), (b0, b1))
    for a, b in [corridor] + [((q[0], q[1]), (q[2], q[3])) for q in rooms] + [((0, way.length - 1), (0, way.width - 1))]:
        dug(a, b)
    empty = lambda a, b: box(a, b, 1, 3, None)
    empty(*corridor)
    for q in rooms:
        empty((q[0], q[1]), (q[2], q[3]))
    # The way down: solid under the steps, clear above them.
    step = 'tfmg:concrete_stairs' if kind != 'home' else 'cobblestone_stairs'
    deep.descend(p, way, wall, step)
    if isinstance(way, Hatch):
        x, z = way.at(0, 0)
        for y in range(1, DEEP):
            p.set(x, y, z, f'ladder[facing={BACK[way.facing]}]')
        p.set(x, DEEP, z, f'spruce_trapdoor[facing={BACK[way.facing]},half=top,open=true]')
    if way.outside:  # cellar doors in the yard, one of them left open
        side = {'north': ('west', 'east'), 'south': ('west', 'east'), 'east': ('north', 'south'), 'west': ('north', 'south')}[way.facing]
        ajar = r.randrange(2)
        for i in sorted(set(way.opened()) - {way.length - 1}):
            for b in range(way.width):
                x, z = way.at(i, b)
                p.set(x, DEEP, z, f'spruce_trapdoor[facing={side[1 - b]},half=top,open={str(b == ajar).lower()}]')
    for i in (-1, -2)[:hall]:
        for b in range(way.width):
            x, z = way.at(i, b)
            p.keep.update((x, y, z) for y in (1, 2, 3))

    back = BACK[way.facing]
    views = []
    for q in rooms:
        c = [way.at(q[0], q[2]), way.at(q[1], q[3])]
        side = back if q[4] == 'low' else way.facing
        views.append(V(p, side, (min(c[0][0], c[1][0]), min(c[0][1], c[1][1]), max(c[0][0], c[1][0]), max(c[0][1], c[1][1]))))
    leaf = {'home': 'spruce_door', 'work': IA + 'metal_door', 'public': IA + 'metal_door'}[kind]
    ways_in = []
    for v in views:
        spots = [u for u in range(v.U) if v.U < 3 or 0 < u < v.U - 1] or [0]
        u = r.choice(spots)
        ways_in.append(u)
        if r.random() < .8:
            v.door(u, v.N, 'i', leaf, open_=r.random() < .4)
        else:
            v.gap(u, v.N)
    # The most important rooms get the most space.
    order = sorted(range(len(views)), key=lambda k: -views[k].U * views[k].N)
    kinds, used = [k for k in theme[0]], []
    for k in order:
        v = views[k]
        small = min(v.U, v.N) < 3 or v.U * v.N < 12
        choice = next((c for c in kinds if not small or c in SMALL), None) or r.choice(SMALL[:3] if kind == 'home' else SMALL)
        if choice in kinds:
            kinds.remove(choice)
        used.append(choice)
        if choice in STRONG:
            R.shut(v, ways_in[k], v.N)
        R.vault(v, r, ways_in[k]) if choice == 'vault' else getattr(R, choice)(v, r)
        if choice != 'vault':
            R.fill_up(v, r)
    hallway(p, way, corridor, kind, r)
    for (x, y, z) in [c for c in inside(way, corridor, rooms)]:
        p.cells.setdefault((x, y, z), AIR)
    return p, views, used, corridor


def inside(way, corridor, rooms):
    for a, b in [corridor] + [((q[0], q[1]), (q[2], q[3])) for q in rooms]:
        for i in range(a[0], a[1] + 1):
            for j in range(b[0], b[1] + 1):
                x, z = way.at(i, j)
                for y in (1, 2, 3):
                    yield x, y, z


def hallway(p, way, corridor, kind, r):
    """Pipes under the ceiling and what was dropped on the way out."""
    (a0, a1), (b0, b1) = corridor
    along = 'east' if way.f[0] == 0 else 'south'
    for b in (b0, b1):
        x, z = way.at(a0, b)
        if (x, 1, z) not in p.keep and (x, 1, z) not in p.cells:
            p.set(x, 1, z, r.choice(('create:cardboard_block[axis=x]', 'cauldron', 'composter', 'spruce_planks')))
    if kind != 'home' or a1 - a0 > 1:
        for b in range(b0, b1 + 1):
            x, z = way.at(a0, b)
            if (x, 3, z) not in p.keep and (x, 3, z) not in p.cells and r.random() < .85:
                p.set(x, 3, z, f'lightning_rod[facing={along}]' if r.random() < .9 else 'factory_blocks:small_pipes')
    for b in range(b0, b1 + 1):
        for a in range(a0, a1 + 1):
            x, z = way.at(a, b)
            if (x, 1, z) not in p.cells and r.random() < .12:
                p.set(x, 1, z, r.choice(('red_carpet', 'white_carpet', 'brown_carpet', 'moss_carpet')))


def faults(house, way, part):
    """Walks from the street into every room and back."""
    p, views, used, corridor = part
    cells = {(x, y + DEEP, z): b for (x, y, z), b in house.cells.items()}
    for (x, y, z), block in p.cells.items():
        if y == DEEP and isinstance(way, Hatch):
            cells[x, y, z] = cells[x, y + 1, z] = ('minecraft:ladder', {})
        elif split(block)[0] == AIR or way.outside and y == DEEP and 'trapdoor' in block:
            cells.pop((x, y, z), None)
        else:
            cells[x, y, z] = split(block)
    seen = walk(cells, house.w, house.top + DEEP, house.d, DEEP)[0]
    out = []
    lost = [n for n in house.nodes if (n[0], DEEP + 1, n[1]) not in seen and (n[0], DEEP, n[1]) in cells]
    if lost:
        out.append(f'ground floor cut off at {lost[:3]}')
    if not all((way.at(-1, b)[0], 1, way.at(-1, b)[1]) in seen for b in range(way.width)):
        out.append('foot of the stairs out of reach')
    for v, name in zip(views, used):
        floor = [v.at(u, 1, w) for u in range(v.U) for w in range(v.N)]
        free = [c for c in floor if c not in cells or cells[c][0].endswith(SOFT)]
        reached = [c for c in free if c in seen]
        if len(reached) < max(2, .75 * len(free)) or len(reached) < .25 * len(floor):
            out.append(f'{name}: only {len(reached)} of {len(free)} free cells, {len(floor)} in all')
        for (x, y, z) in floor:
            if (x, y, z) in cells and cells[x, y, z][0] in ('minecraft:chest', 'minecraft:barrel', 'minecraft:spawner'):
                if not any((x + dx, 1, z + dz) in seen for dx, dz in SIDES.values()):
                    out.append(f'{name}: container out of reach')
    return out


def limit(p, r, most):
    """Most containers are what they look like: empty boxes."""
    spots = sorted(c for c, b in p.cells.items() if split(b)[0] in ('minecraft:chest', 'minecraft:barrel') and c not in p.stocks)
    most = max(0, most - sum(split(p.cells.get(c, AIR))[0] == 'minecraft:chest' for c in p.stocks))
    r.shuffle(spots)
    for c in spots[most:]:
        p.cells[c] = 'create:cardboard_block[axis=z]'


def enter(house, parts):
    """Writes the storeys, the upper one first, and names them in the description of the building."""
    ids = []
    for i, p in enumerate(parts):
        p.settle_crates()
        ids.append(f'{house.name}/basement' + (f'_{i + 1}' if i else ''))
        p.write(ids[-1])
    for old in (DATA / 'structure' / house.name).glob('basement*.nbt'):
        if f'{house.name}/{old.stem}' not in ids:
            old.unlink()
    house.info['parts']['basement'] = f'tmoa_cities:{ids[0]}' if len(ids) == 1 else [f'tmoa_cities:{i}' for i in ids]
    chance = SURE.get(house.name) or CHANCE.get(house.info.get('role'))
    house.info.pop('basement_chance', None)
    if chance:
        house.info['basement_chance'] = chance
    house.path.write_text(json.dumps(house.info, indent=2) + '\n', encoding='utf-8')


def lost(house, levels):
    """Walks from the street through all storeys below and back; says what cannot be reached."""
    deepest = DEEP * len(levels)
    cells = {(x, y + deepest, z): b for (x, y, z), b in house.cells.items()}
    for n, level in enumerate(levels, 1):
        for (x, y, z), block in level.p.cells.items():
            c = (x, y + deepest - DEEP * n, z)
            if split(block)[0] == AIR or y == DEEP and 'trapdoor' in block:
                cells.pop(c, None)
            else:
                cells[c] = split(block)
    seen = walk(cells, house.w, house.top + deepest, house.d, deepest)[0]
    out = [f'ground floor cut off at {n}' for n in sorted(house.nodes) if (n[0], deepest + 1, n[1]) not in seen and (n[0], deepest, n[1]) in cells][:2]
    for n, level in enumerate(levels, 1):
        y = deepest - DEEP * n + 1
        free = [(x, z) for x, z in level.open if ((x, y, z) not in cells or cells[x, y, z][0].endswith(SOFT)) and (x, y - 1, z) in cells and (x, y + 1, z) not in cells]
        away = sorted(c for c in free if (c[0], y, c[1]) not in seen)
        if len(away) > .03 * len(free):
            out.append(f'storey {n}: {len(away)} of {len(free)} cells out of reach, such as {away[:4]}')
        for (x, h, z), block in level.p.cells.items():
            if split(block)[0] in ('minecraft:chest', 'minecraft:barrel', 'minecraft:spawner') and not any((x + dx, y, z + dz) in seen for dx, dz in SIDES.values()):
                out.append(f'storey {n}: container out of reach at {(x, z)}')
    return out


def by_plan(name):
    """The basements that deep.py lays out."""
    house = House(name)

    def way(x, z, facing, width, ramp, outside):
        return Way(house, x, z, facing, width, ramp, outside)
    levels = deep.PLANS[name](house, way)
    first = levels[0].ways
    parts = [level.finish() for level in levels]
    for n, level in enumerate(levels):
        if level.most is not None:
            limit(level.p, rng(f'{name} loot {n}'), level.most)
    problems = [f'no stairs can begin at {(w.x, w.z)}' for w in first if w.score() is None] + lost(house, levels)
    if problems:
        print('CHECK', name, problems[:4])
        return 0
    enter(house, parts)
    boxes = sum(split(b)[0] in ('minecraft:chest', 'minecraft:barrel') for p in parts for b in p.cells.values())
    print(f'{name:28} by plan, {len(parts)} storeys, {boxes} containers, {sum(split(b)[0] == "minecraft:spawner" for p in parts for b in p.cells.values())} spawners, '
          f'{sum(len(level.open) for level in levels)} cells of floor')
    return len(parts)


def build(name):
    if name in deep.PLANS:
        return by_plan(name)
    house, theme = House(name), PLAN[name]
    problems = ['no place for stairs']
    for way in ways(house, theme):
        for attempt in range(6):
            part = dig(house, way, theme, attempt)
            if not part:
                problems = ['no space']
                break
            if len(part[1]) < 2 or len(part[1]) < 3 and theme[1] > 12:
                problems = ['too few rooms']
                break
            problems = [f'no {k}' for k in STRONG if k in theme[0] and k not in part[2]] or faults(house, way, part)
            if not problems:
                p, views, used, _ = part
                p.settle_crates()
                rooms = len(views)
                limit(p, rng(name + ' loot'), 1 if rooms < 4 else 2 if rooms < 6 else 3)
                enter(house, [p])
                entities = sum(split(b)[0].startswith('refurbished_furniture:') or split(b)[0].endswith(('_sign', '_bed', ':chest', ':barrel', ':spawner'))
                               for b in p.cells.values())
                blocks = sum(split(b)[0] != AIR for b in p.cells.values())
                print(f'{name:28} {"ramp" if way.ramp else "yard" if way.outside else "hatch" if isinstance(way, Hatch) else "stairs"} x{way.width} {rooms} rooms {len(p.cells)} cells {blocks} blocks '
                      f'{entities} with data: {" ".join(used)}')
                return rooms
    print('CHECK', name, problems[:2])
    return 0


def main(prefixes):
    names = [n for n in PLAN if not prefixes or n.startswith(tuple(prefixes))]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        rooms = list(pool.map(build, names))
    done = [n for n in rooms if n]
    print(f'{len(done)} of {len(names)} basements, {sum(done)} rooms')


if __name__ == '__main__':
    main(sys.argv[1:])
