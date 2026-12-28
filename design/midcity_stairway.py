"""Flats over a cafe that are entered from an open stair beside the house, not through a stairwell.

small: the stair leads to flats on the second and third storey. medium: the cafe has two storeys, the flats begin on the third.
"""
import units
from midcity_lib import *
from midcity_rooms import *

RAIL = IA + 'metal_railing'


class Open(Core):
    """The flights of a core without its walls: x 1 and 2, walkway x 3, wall of the house x 4."""

    def __init__(self, c0):
        super().__init__(c0)
        self.cw, self.xw = 3, 4

    def deck(self, p, y, h):
        """Landings, walkway, railings and posts at one height; draw it before the flights."""
        c0, c1 = self.c0, self.c1
        p.fill(0, y, c0, 3, y, c1, con('light_gray'))
        for z in range(c0, c1 + 1):
            p.set(0, y + 1, z, 'iron_bars')
        for z in range(c0 + 1, c1):
            p.set(3, y + 1, z, RAIL + '[west=true]')
        for x in (1, 2, 3):
            p.set(x, y + 1, c0, RAIL + '[north=true]')
            p.set(x, y + 1, c1, RAIL + '[south=true]')
        self.posts(p, y, h)

    def posts(self, p, y, h):
        for z in (self.c0, self.c1):
            p.fill(0, y, z, 0, y + h - 1, z, con('gray'))


def make(name, wall, trim, panel, floors, two_storeys, cloth, **info):
    W, D, f, b = 16, 22, 2, 20
    core = Open(9)
    le = letters(wall, trim, panel)
    gh = 8 if two_storeys else 4

    def body(p, y, h, floor):
        """Slab and walls of the house right of the stair."""
        p.fill(4, y, f, W - 1, y, b, trim)
        p.fill(5, y, f + 1, W - 2, y, b - 1, floor)
        p.ring(4, y + 1, f, W - 1, y + h - 1, b, wall)

    def yard_windows(p, y):
        V(p, 'south', (4, 0, W - 1, D - 1), y).face(['############', '##gg###ggg##', '##gg###ggg##', '============'], 3, 1, le)

    def flat(look, story):
        r, p = rng(f'{name} {look}'), Piece(W, 4, D)
        body(p, 0, 4, ('oak_planks', 'birch_planks', 'spruce_planks')[look])
        core.deck(p, 0, 4)
        core.arrive(p), core.up(p, 0, 4)
        v = V(p, 'north', (4, 0, W - 1, D - 1))
        v.face(['############', '#VV%VVVV%VV#', '#VV%VVVV%VV#', '============'], 3, f, le)
        for u in range(3, 9):                           # balcony
            v.set(u, 0, 1, trim)
            v.set(u, 1, 1, RAIL + ('[north=true,west=true]' if u == 3 else '[east=true,north=true]' if u == 8 else '[north=true]'))
        v.door(5, f, 'i', 'spruce_door', open_=look == 0)
        yard_windows(p, 0)
        inner = con('white')
        p.fill(5, 1, 8, 14, 3, 8, inner), p.fill(5, 1, 15, 14, 3, 15, inner)
        p.fill(8, 1, 9, 8, 3, 14, inner), p.fill(9, 1, 12, 14, 3, 12, inner)
        w = V(p)
        w.door(4, 11, 'r', 'dark_oak_door', open_=look == 1)
        w.door(6, 8, 'o', 'birch_door', open_=True), w.door(6, 15, 'i', 'birch_door', open_=look == 2)
        w.door(8, 10, 'r', 'birch_door', open_=True), w.door(8, 13, 'r', 'birch_door', open_=look != 1)
        living(V(p, 'north', (5, 3, 14, 7)), r, story)
        kitchen(V(p, 'north', (9, 9, 14, 11)), r, story)
        bath(V(p, 'south', (9, 13, 14, 14)), r, story)
        hall(V(p, 'west', (5, 9, 7, 14)), r, story)
        if look == 1:
            bedroom(V(p, 'south', (5, 16, 14, 19)), r, story)
        else:
            p.fill(10, 1, 16, 10, 3, 19, inner), w.door(10, 17, 'r', 'birch_door', open_=True)
            bedroom(V(p, 'south', (5, 16, 9, 19)), r, story)
            (child if story == 'family' else study)(V(p, 'south', (11, 16, 14, 19)), r, story)
        for z in (5, 17):                               # windows to the open side and over the neighbour's yard
            p.set(4, 2, z, GLASS), p.set(4, 2, z + 1, GLASS)
        for z in (10, 13):
            p.set(W - 1, 2, z, GLASS)
        landing(p, 0, core, r)
        put(p, 3, 1, 13, 'potted_azalea_bush' if look else 'potted_fern')
        if look == 2:
            put(p, 7, 1, 7, 'spawner')
        return p

    def front(v, door):
        v.face(['############', '#VVVV__VVVV#', '#VVVV__VVVV#', '============'], 3, f, le)
        for u, hinge in ((5, 'left'), (6, 'right')):
            v.door(u, f, 'i', door, open_=u == 5, hinge=hinge)

    def base():
        r, p = rng(f'{name} ground'), Piece(W, gh, D)
        p.fill(0, 0, 0, W - 1, 0, D - 1, 'smooth_stone')
        body(p, 0, 4, 'polished_andesite')
        core.posts(p, 1, gh - 1)
        if two_storeys:
            body(p, 4, 4, 'spruce_planks')
            core.deck(p, 4, 4)
        core.up(p, 0, 4)
        if two_storeys:
            core.up(p, 4, 4)
        v = V(p, 'north', (4, 0, W - 1, D - 1))
        front(v, 'spruce_door')
        yard_windows(p, 0)
        V(p, 'south', (4, 0, W - 1, D - 1)).door(9, 1, 'i', IA + 'metal_door')
        if two_storeys:                                 # stair inside, along the right wall
            for x in (13, 14):
                for y in (1, 2):
                    p.keep.add((x, y, 3)), p.keep.add((x, y + 4, 8))
            flight(p, 13, 4, 'south', 0, 4, 2, 'minecraft:spruce_stairs')
        shop(V(p, 'north', (5, 3, 14, 19)), r, 'cafe', 3)
        for x in (4, 10):                               # tables on the pavement
            if table(v, x - 3, 1, 'spruce', r):
                chair(v, x - 2, 1, 'l', 'spruce'), chair(v, x - 4, 1, 'r', 'spruce')
        V(p).sign(3, 2, 7, 'o', 'Flats 1-6', 'up the stairs')
        for z in (1, 3):
            put(p, 0, 1, z, RF + 'azalea_hedge')
        for x in (0, 1):
            V(p).put(x, 1, 18, box(r))
        if two_storeys:
            upper(p, r)
            for x in range(4, W):                       # terrace over the pavement tables
                p.set(x, 4, 0, trim), p.set(x, 4, 1, 'spruce_planks')
                p.set(x, 5, 0, RAIL + ('[north=true,west=true]' if x == 4 else '[east=true,north=true]' if x == W - 1 else '[north=true]'))
            for x in (4, W - 1):
                p.set(x, 5, 1, RAIL + ('[west=true]' if x == 4 else '[east=true]'))
                p.fill(x, 1, 0, x, 3, 0, trim)
            for x in (6, 12):
                if put(p, x, 5, 1, RF + 'spruce_table'):
                    put(p, x, 6, 1, RF + 'plate'), put(p, x + 1, 5, 1, RF + 'spruce_chair[facing=east,tucked=false]')
            units.board(p, 'cafe', 6, 13, 7, 1)
        else:
            for x in range(4, W):
                p.set(x, 3, 0, con(cloth if x // 2 % 2 else 'white') + '_slab[type=top]')
            units.board(p, 'cafe', 5, 14, 3, 1)
        return p

    def upper(p, r):
        """Second storey of the cafe: tables, a sofa corner, toilets; a door leads out to the open stair."""
        v = V(p, 'north', (4, 0, W - 1, D - 1), 4)
        front(v, 'spruce_door')
        yard_windows(p, 4)
        for z in range(4, 8):                           # railing around the stair
            p.set(12, 5, z, RAIL + '[east=true]')
        for x in (13, 14):
            p.set(x, 5, 3, RAIL + '[south=true]')
        w = V(p, y=4)
        w.door(4, 11, 'r', 'dark_oak_door', open_=True)
        q = V(p, 'north', (5, 3, 14, 19), 4)
        inner = con('white')
        q.fill(0, 1, 12, 9, 3, 12, inner), q.fill(5, 1, 13, 5, 3, 16, inner)
        q.door(2, 12, 'i', 'birch_door', open_=True), q.door(7, 12, 'i', 'birch_door')
        toilets(q.sub(0, 13, 4, 16), r)
        store = q.sub(6, 13, 9, 16)
        store.put(0, 1, 3, 'barrel[facing=up]'), boxes(store, 2, 2, r, 3), ceiling(store, 1, 1)
        for u, k in ((1, 1), (5, 1), (1, 5), (5, 6), (8, 7)):
            dining(q, u, k, r, u == 1, 'spruce')
        sofa(q, 9, 9, 'l', 2, 'brown'), q.put(7, 1, 10, CNF + 'spruce_coffee_table')
        q.put(0, 1, 11, 'potted_azalea_bush'), q.put(4, 1, 11, books('o')), q.put(5, 1, 11, books('o'))
        ceiling(q, 3, 4), ceiling(q, 3, 9), ceiling(q, 7, 9)

    def roof():
        r, p = rng(f'{name} roof'), Piece(W, 5, D)
        p.fill(4, 0, f, W - 1, 0, b, trim)
        p.fill(5, 0, f + 1, W - 2, 0, b - 1, con('gray'))
        p.ring(4, 1, f, W - 1, 1, b, wall), p.ring(4, 2, f, W - 1, 2, b, slab(trim))
        core.deck(p, 0, 2)
        core.arrive(p)
        for y in (1, 2):
            p.set(4, y, core.c1, None)
        cooler(p, 12, 16), antenna(p, 6, 4), solar(p, 11, 5)
        terrace(p, 6, 10, r)
        return p

    part = base()
    part.stock = 'cafe'
    save(name, part, [flat(*look) for look in ((0, 'family'), (1, 'packing'), (2, 'holdout'))], roof(), category='residential', zones=['core', 'mid', 'edge'],
         min_floors=floors[0], max_floors=floors[1], since='1.4.0', rubble=[wall, trim, 'minecraft:cobblestone', 'minecraft:gravel'], **info)


BRICKS = 'minecraft:bricks'
SAND = IA + 'sandy_bricks'
if wanted('small_stairway_flats'):
    make('small_stairway_flats', BRICKS, con('light_gray'), 'spruce_planks', (2, 3), False, 'green', tiers=['small'],
         styles=['small_aegean', 'small_nordic', 'small_rosewood'], weight=9, max=4,
         variants=[{BRICKS: BRICKS}, {BRICKS: 'minecraft:white_terracotta', con('green') + '_slab': con('blue') + '_slab'},
                   {BRICKS: IA + 'ash_bricks', con('green') + '_slab': con('red') + '_slab'}])
if wanted('medium_stairway_flats'):
    make('medium_stairway_flats', SAND, con('gray'), 'dark_oak_planks', (2, 4), True, 'red', tiers=['medium', 'large'],
         styles=['*'], weight=9, max=4,
         variants=[{SAND: SAND}, {SAND: BRICKS}, {SAND: IA + 'ash_bricks'}, {SAND: 'minecraft:white_terracotta'}])
