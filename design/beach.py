"""What stands on a beach. Run from the project folder; the place files ask for "shore", so the front (z = 0) looks at the sea.

Cells left blank stay as the beach is. The first rows are the water's edge.
"""
from lone import place
from rural_lib import *

SHORE = ['shore']  # only natural sandy beaches, whatever grows behind them


def parasol(p, x, z, cloth, other='white'):
    p.fill(x, 1, z, x, 2, z, 'birch_fence')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            p.set(x + dx, 3, z + dz, f'{cloth if (dx + dz) % 2 == 0 else other}_wool')


def lounger(p, x, z, colour):
    """Two long, the raised end inland."""
    p.set(x, 1, z, 'birch_slab[type=bottom]'), p.set(x, 1, z + 1, 'birch_stairs[facing=south,half=bottom]')
    p.set(x + 1, 0, z, 'sandstone'), p.set(x + 1, 1, z, f'{colour}_carpet')


def rowing_boat(p, x, z, wood, along='x'):
    """Six long and three wide, hauled up on the sand; the sides are trapdoors that stand upright."""
    at = (lambda a, b: (x + a, z + b)) if along == 'x' else (lambda a, b: (x + b, z + a))
    left, right, bow, stern = ('north', 'south', 'east', 'west') if along == 'x' else ('west', 'east', 'south', 'north')
    side = lambda a, b, f: p.set(*((at(a, b)[0], 1, at(a, b)[1])), f'{wood}_trapdoor[facing={f},half=bottom,open=true]')
    for a in range(1, 5):
        cx, cz = at(a, 1)
        p.set(cx, 1, cz, f'{wood}_slab[type=bottom]' if a != 3 else f'{wood}_stairs[facing={bow},half=bottom]')
        side(a, 0, left), side(a, 2, right)
    side(0, 1, stern), side(5, 1, bow)


def bar():
    """A thatched bar on a deck, with tables, loungers and parasols down to the water."""
    p = B(26, 11, 18, wall='spruce_planks', wains=None, post='stripped_jungle_log', inner='birch_planks', floor='spruce_planks', base='spruce_planks', gable='spruce_planks', roof='jungle_stairs',
          cap='jungle_slab', verge='stripped_jungle_log', porch='birch_planks', fence='birch_fence', door='birch_door', idoor='birch_door', shutter=None, sill=None, wood='birch', chest='birch', color='cyan',
          bed='cyan', counter='jungle_planks', carpet='cyan_carpet', unit='white')
    p.plan(1, 4, [''] * 6 + [r.center(26) for r in (
        '______________________',
        '_ct______________ct___',
        '_________ct___________',
        '____jjj__jjj__________',
        '____uuuuuiuu___ct_____',
        '____........__________',
        '+KnfKF.......+',
        '#%%%%%%%d%%%%#',
        '#q.%C.....FFF#',
        '#..d....x..XX#',
        '+#W##WW##D##W+')])
    # roof of thatch on posts, over bar and kitchen
    for x in (6, 12, 19):
        p.fill(x, 1, 8, x, 4, 8, 'stripped_jungle_log')
    for i in range(6):
        z0, z1 = 7 + i, 17 - i
        for z in (z0, z1):
            if z0 <= z1:
                p.fill(4, 5 + i, z, 21, 5 + i, z, 'hay_block[axis=x]')
        if z1 - z0 > 1:
            for x in (6, 19):
                p.fill(x, 5 + i, z0 + 1, x, 5 + i, z1 - 1, 'spruce_planks')
    p.notice(12, 3, 7, 'north', 'SUNSET BAR', 'last round', 'was Tuesday')
    parasol(p, 3, 3, 'cyan'), parasol(p, 12, 3, 'orange'), parasol(p, 21, 3, 'cyan')
    for x, c in ((1, 'red'), (5, 'light_blue'), (10, 'yellow'), (14, 'lime'), (19, 'pink'), (23, 'white')):
        lounger(p, x, 2, c)
    p.set(8, 1, 1, RF + 'light_blue_cooler[facing=south,open=false]'), p.set(17, 1, 4, 'yellow_wool')
    p.set(1, 1, 13, RF + 'recycle_bin[facing=north,open=true]')
    for x in (2, 23):
        p.fill(x, 1, 9, x, 3, 9, 'birch_fence'), p.set(x, 4, 9, 'redstone_lamp[lit=false]')
    done(p, 'beach_bar', category='retail', loot='cafe', tiers=['alone'], styles=['*'], zones=['*'], weight=0,
         variants=[{}, {full('cyan_wool'): full('red_wool'), full('cyan_carpet'): full('red_carpet')}, {full('cyan_wool'): full('green_wool'), full('cyan_carpet'): full('green_carpet')}])
    place('beach_bar', 12, SHORE, ruin=.55, slope=3)


def lifeguard():
    """The lifeguards' tower with a look-out, a volleyball court and showers."""
    p = B(28, 12, 18, wall='white_concrete', wains=None, band='red_concrete', post='stripped_birch_log', inner='birch_planks', floor='birch_planks', base='birch_planks', porch='birch_planks', fence='birch_fence',
          door='birch_door', idoor='birch_door', sill=None, wood='birch', chest='birch', color='red', bed='red', carpet='red_carpet', roofing='red_concrete', cap='smooth_quartz_slab')
    # house on posts, five above the sand
    p.levels = {5}
    for x in (3, 10):
        for z in (6, 13):
            p.fill(x, 1, z, x, 3, z, 'stripped_birch_log')
    p.fill(2, 4, 5, 11, 4, 14, 'birch_planks')
    for x in range(2, 12):
        for z in range(5, 15):
            if x in (2, 11) or z in (5, 14):
                p.set(x, 5, z, 'birch_fence')
    p.ring(4, 5, 8, 9, 8, 12, 'white_concrete'), p.ring(4, 8, 8, 9, 8, 12, 'red_concrete')
    p.fill(5, 6, 8, 8, 7, 8, 'glass_pane'), p.fill(4, 6, 10, 4, 7, 11, 'glass_pane'), p.fill(9, 6, 9, 9, 7, 10, 'glass_pane')
    p.fill(5, 5, 9, 8, 7, 11, 'air')
    p.fill(3, 9, 7, 10, 9, 13, 'red_concrete'), p.ring(3, 9, 7, 10, 9, 13, 'smooth_quartz_slab[type=top]')
    p.fill(6, 10, 10, 6, 11, 10, 'iron_bars')
    p.door(7, 5, 12, 'north', 'birch_door', open_=True)
    p.set(5, 5, 11, 'chest[facing=north,type=single]'), p.bed(5, 5, 10, 'north', 'red'), p.set(8, 5, 9, RF + 'birch_desk[facing=north,left=false,right=false]')
    p.set(8, 6, 9, 'create:clipboard[face=floor,facing=north,written=true]'), p.set(8, 5, 10, RF + 'birch_chair[facing=south,tucked=false]')
    # stairs up from behind
    for i in range(4):
        for x in (6, 7):
            p.set(x, 1 + i, 17 - i, f'birch_stairs[facing=north,half=bottom]')
    p.set(6, 5, 14, None), p.set(7, 5, 14, None)
    p.notice(3, 2, 5, 'north', 'NO SWIMMING', 'Look at the', 'water first')
    # flag and rescue board
    p.fill(1, 1, 2, 1, 6, 2, 'birch_fence'), p.fill(2, 5, 2, 3, 6, 2, 'red_wool')
    p.fill(5, 0, 3, 9, 0, 3, 'sandstone'), p.fill(5, 1, 3, 9, 1, 3, 'orange_carpet')
    # volleyball
    for x in range(14, 27):
        for z in (3, 13):
            p.set(x, 0, z, 'white_wool')
    for z in range(3, 14):
        for x in (14, 26):
            p.set(x, 0, z, 'white_wool')
    for z in (3, 13):
        p.fill(20, 1, z, 20, 3, z, 'birch_fence')
    p.fill(20, 3, 4, 20, 3, 12, 'white_stained_glass_pane')
    p.set(23, 1, 9, 'yellow_wool')
    # showers on a slab, benches
    p.fill(15, 0, 15, 21, 0, 17, 'smooth_stone')
    for x in (16, 18, 20):
        p.fill(x, 1, 17, x, 3, 17, 'light_blue_concrete')
        p.set(x, 2, 16, 'tripwire_hook[attached=false,facing=north,powered=false]')
    for x in (23, 24, 25):
        p.set(x, 1, 16, CNF + 'train_bench[color=red,connected_left=false,connected_right=false,facing=north]')
    p.attic = 5
    done(p, 'beach_lifeguard', category='civic', loot='medical', tiers=['alone'], styles=['*'], zones=['*'], weight=0,
         variants=[{}, {full('red_concrete'): full('orange_concrete'), full('red_wool'): full('yellow_wool')}])
    place('beach_lifeguard', 12, SHORE, ruin=.5, slope=3)


def huts():
    """A row of coloured changing huts and a boat hire with its boats on the sand."""
    p = B(32, 8, 16, wall='oak_planks', wains=None, post='stripped_oak_log', inner='birch_planks', floor='oak_planks', base='cobblestone', gable='oak_planks', roof='dark_oak_stairs', cap='dark_oak_slab',
          verge='spruce_stairs', porch='birch_planks', fence='oak_fence', door='oak_door', idoor='birch_door', sill=None, wood='oak', chest='oak', color='blue', bed='blue', carpet='blue_carpet')
    for i, c in enumerate(('red', 'light_blue', 'yellow', 'lime', 'pink')):
        x = 1 + 3 * i
        p.fill(x, 0, 9, x + 3, 0, 13, 'birch_planks')
        for z in range(10, 14):
            p.fill(x, 1, z, x, 3, z, 'white_concrete'), p.fill(x + 3, 1, z, x + 3, 3, z, 'white_concrete')
        p.fill(x + 1, 1, 13, x + 2, 3, 13, f'{c}_concrete'), p.fill(x + 1, 1, 10, x + 2, 3, 10, f'{c}_concrete')
        p.fill(x + 1, 4, 9, x + 1, 4, 13, f'{c}_wool'), p.fill(x + 2, 4, 9, x + 2, 4, 13, f'{c}_wool')
        p.fill(x + 1, 1, 11, x + 2, 3, 12, 'air')
        p.door(x + 1, 1, 10, 'south', 'birch_door', open_=i in (1, 4))
        p.set(x + 1, 1, 12, RF + 'oak_drawer[facing=south,left=false,open=false,right=false]') if i % 2 else p.set(x + 2, 1, 12, RF + f'{c}_stool')
    for x in range(1, 17):
        for z in (9, 13):
            if p.get(x, 4, z) is None:
                p.set(x, 4, z, 'birch_slab[type=bottom]')
        for z in (10, 11, 12):
            if p.get(x, 4, z) is None:
                p.set(x, 4, z, 'birch_slab[type=bottom]')
    p.plan(1, 4, [''] * 8 + [' ' * 19 + r + ' ' for r in (
        '____________', '+WWW#OO#WW#+', '#uiu.....J.#', '#c....x..J.#', '#C...XX...S#', '+#WW####WW#+')])
    p.cover('gable', 19, 9, 30, 13, 5, 'x', side=1, back=1, front=1)
    p.notice(23, 3, 8, 'north', 'BOAT HIRE', '1 hour, 5', 'Bring it back')
    p.dress()
    rowing_boat(p, 18, 2, 'spruce', 'z'), rowing_boat(p, 22, 1, 'oak', 'z'), rowing_boat(p, 26, 4, 'spruce', 'x')
    parasol(p, 6, 4, 'red'), parasol(p, 13, 5, 'yellow')
    lounger(p, 3, 3, 'orange'), lounger(p, 9, 3, 'blue')
    for x in (16, 30):
        p.fill(x, 1, 7, x, 2, 7, 'oak_fence')
    done(p, 'beach_huts', category='retail', tiers=['alone'], styles=['*'], zones=['*'], weight=0, variants=[{}, {full('spruce_stairs'): full('birch_stairs'), full('spruce_slab'): full('birch_slab')}])
    place('beach_huts', 12, SHORE, ruin=.55, slope=3)


if __name__ == '__main__':
    bar(), lifeguard(), huts()
