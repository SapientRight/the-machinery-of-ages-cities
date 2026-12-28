"""Lone places: what stands far from every settlement, and how often. Writes the buildings and the files in cities/place.

python -B tmoa-mods/cities/design/lone.py, then basements.py lone_ for the bunker.
Plans as in rural_lib. Cells left blank stay the ground of the plot, with the grass and the trees of the biome.
"""
import json

from kit import DATA, full
from rural_lib import B, CNF, IA, RF, TF, done, family, shade

LOGS = dict(wall='spruce_wood', post='stripped_spruce_log', gable='spruce_planks', inner='spruce_planks', floor='oak_planks', base='cobblestone', roof='dark_oak_stairs',
            cap='dark_oak_slab', verge='spruce_stairs', porch='spruce_planks', fence='spruce_fence', door='spruce_door', idoor='spruce_door', shutter='dark_oak_trapdoor',
            sill='spruce_trapdoor', wood='spruce', unit='spruce', chest='spruce', color='green', bed='green', carpet='green_carpet', metal='dark')
BOARDS = dict(wall='smooth_quartz', post='stripped_birch_log', gable='birch_planks', inner='birch_planks', floor='oak_planks', base='stone_bricks', roof=IA + 'rusted_metal_plate_block_stairs',
              cap=IA + 'rusted_metal_plate_block_slab', verge='birch_stairs', porch='oak_planks', fence='birch_fence', door='oak_door', idoor='birch_door', shutter='dark_oak_trapdoor',
              sill='birch_trapdoor', wood='oak', unit='white', chest='oak', color='blue', bed='blue', carpet='blue_carpet')


def alone(p, name, category='residential', **info):
    """Weight 0 keeps a building out of the cities; its places are in cities/place."""
    done(p, name, category=category, tiers=['alone'], styles=['*'], zones=['*'], weight=0, **info)


def place(name, weight, climates, **more):
    path = DATA / 'cities/place' / f'{name}.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    if 'pieces' not in more:
        more = {'building': name, **more}
    path.write_text(json.dumps({**more, 'weight': weight, 'climates': climates}, indent=2) + '\n', encoding='utf-8')


def swap(**blocks):
    return {full(a): full(b) for a, b in blocks.items()}


def privy(p, x, z, wood='spruce', facing='south'):
    """Three by three, with the door to the north."""
    p.fill(x, 0, z, x + 2, 0, z + 2, 'cobblestone')
    p.ring(x, 1, z, x + 2, 3, z + 2, wood + '_planks')
    p.fill(x, 4, z, x + 2, 4, z + 2, wood + '_slab[type=bottom]')
    p.set(x + 1, 0, z + 1, wood + '_planks')
    p.fill(x + 1, 1, z + 1, x + 1, 3, z + 1, 'air')
    p.set(x + 1, 1, z + 1, RF + 'white_toilet[facing=south]')
    p.door(x + 1, 1, z, facing, wood + '_door', open_=True)
    p.set(x + 1, 3, z, wood + '_trapdoor[facing=north,half=top,open=true]')


def firepit(p, x, z, wood='spruce'):
    p.set(x, 1, z, 'campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]')
    for dx, dz, axis in ((-2, 0, 'z'), (0, 2, 'x'), (1, 2, 'x')):
        p.set(x + dx, 1, z + dz, f'stripped_{wood}_log[axis={axis}]')


def wreck(p, x, z, colour, along='z'):
    """An old pickup, three wide and six long, its nose to the north; its load bed holds what was worth taking along."""
    def at(a, y, b, block):
        p.set(*((x + a, y, z + b) if along == 'z' else (x + b, y, z + a)), block)
    for b in (1, 4):
        for a in (0, 2):
            at(a, 1, b, 'black_concrete')
    for b in range(6):
        for a in range(3):
            if not (b in (1, 4) and a != 1):
                at(a, 1, b, f'{TF}{colour}_concrete_slab[type=top]' if b in (0, 5) else 'gray_concrete')
    for a in range(3):
        at(a, 2, 0, f'{TF}{colour}_concrete_slab[type=bottom]')
        at(a, 2, 1, f'{TF}{colour}_concrete_slab[type=bottom]')
        at(a, 2, 2, 'light_gray_stained_glass')
        at(a, 3, 2, f'{TF}{colour}_concrete_slab[type=bottom]')
        at(a, 2, 3, f'{TF}{colour}_concrete')
        at(a, 3, 3, f'{TF}{colour}_concrete_slab[type=bottom]')
    for a in (0, 2):
        at(a, 2, 4, f'{TF}{colour}_concrete_slab[type=bottom]')
        at(a, 2, 5, f'{TF}{colour}_concrete_slab[type=bottom]')
    at(1, 2, 4, 'create:cardboard_block[axis=x]')


def fence(p, cells, block='spruce_fence', gone=5):
    """A fence of which some posts are missing."""
    for x, z in cells:
        if (x * 7 + z * 11) % gone:
            p.put(x, 1, z, block)


def border(x0, z0, x1, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in (z0, z1)] + [(x, z) for z in range(z0 + 1, z1) for x in (x0, x1)]


# ---------------------------------------------------------------- in the woods

def cabin():
    """Two rooms, a porch, a woodpile and a privy behind the house."""
    p = B(18, 13, 18, **LOGS)
    p.plan(1, 4, [
        '', '',
        '   ___________    ',
        '   ___________    ',
        '   +#HH#D#HH#+    ',
        '   #l....%.Gh#    ',
        '   Hs.e..%...W    ',
        '   Hs....d..w#    ',
        '   #..tc.%..cW    ',
        '   #....S%Bb.#    ',
        '   #Kn.fX%.C.#    ',
        '   +#HH###WW#+    '])
    p.rug(5, 6, 7, 7)
    p.dress()
    p.porch(3, 13, 2, posts=(3, 6, 10, 13), gaps=(7, 8, 9), post=LOGS['post'])
    p.set(4, 1, 3, RF + 'spruce_chair[facing=south,tucked=false]')
    p.set(12, 1, 3, RF + 'spruce_crate[open=false]')
    p.set(9, 2, 3, 'create:clipboard[face=wall,facing=north,written=true]')
    p.shed(2, 1, 14, 3, 3, half=1)
    p.cover('gable', 3, 4, 13, 11, 5, front=0)
    p.chimney(2, 7, 0, 10, 'cobblestone')
    p.fill(1, 0, 7, 1, 2, 7, 'cobblestone')
    for z in range(5, 11):  # firewood under the eaves
        p.fill(14, 1, z, 14, 2 if z % 3 else 1, z, 'spruce_log[axis=x]' if z % 2 else 'oak_log[axis=x]')
    p.set(16, 1, 8, 'stripped_oak_log[axis=y]')
    p.set(16, 1, 11, 'oak_log[axis=z]'), p.set(16, 1, 12, 'oak_log[axis=z]')
    privy(p, 1, 14)
    p.laundry(6, 11, 1, 13)
    firepit(p, 14, 14)
    for x, z in ((8, 0), (8, 1), (9, 1), (7, 12), (6, 13), (4, 13)):
        p.set(x, 0, z, 'dirt_path' if z < 2 else 'coarse_dirt')
    alone(p, 'lone_cabin', variants=[{}, family('dark_oak', 'mangrove', ('stairs', 'slab', 'trapdoor')), swap(spruce_wood='dark_oak_wood', stripped_spruce_log='stripped_dark_oak_log')])
    place('lone_cabin', 7, ['forest'])


def watchtower():
    """A fire lookout: four legs, ladders with two landings, and one room with windows all round."""
    top = 21
    p = B(15, 32, 15, **{**LOGS, 'wall': 'spruce_planks', 'color': 'yellow', 'bed': 'yellow', 'carpet': 'yellow_carpet', 'shutter': None, 'sill': None})
    legs = [(3, 3), (11, 3), (3, 11), (11, 11)]
    for x, z in legs:
        p.fill(x, 0, z, x, top, z, 'stripped_spruce_log')
        p.fill(x, 0, z, x, 1, z, 'tfmg:concrete')
    for y in (6, 13):  # landings and the beams between the legs
        for k in range(4, 11):
            for z in (3, 11):
                p.set(k, y, z, 'stripped_spruce_log[axis=x]')
            for x in (3, 11):
                p.set(x, y, k, 'stripped_spruce_log[axis=z]')
        p.fill(4, y, 4, 10, y, 10, 'spruce_planks')
        p.rails(y + 1, [c for c in border(3, 3, 11, 11) if c not in legs])
    for y in (5, 12, 20):  # brackets under the beams
        for z in (3, 11):
            p.put(4, y, z, 'spruce_stairs[facing=west,half=top]'), p.put(10, y, z, 'spruce_stairs[facing=east,half=top]')
        for x in (3, 11):
            p.put(x, y, 4, 'spruce_stairs[facing=north,half=top]'), p.put(x, y, 10, 'spruce_stairs[facing=south,half=top]')
    # each ladder has its own post, on changing sides so that nobody falls all the way
    for y0, y1, x in ((1, 6, 6), (7, 13, 8), (14, top, 6)):
        p.fill(x, y0, 7, x, y1 - 1, 7, 'spruce_log')
        p.ladder(x, y0, 6, y1, 'north')
        p.set(x, y1, 7, 'spruce_planks')
    # the platform with its walkway, the room and the roof
    for x in range(1, 14):
        for z in range(1, 14):
            p.put(x, top, z, 'spruce_planks')
    p.set(6, top, 6, 'ladder[facing=north]')
    p.fill(6, top - 1, 7, 6, top - 1, 7, 'spruce_log')
    y = top + 1
    p.rails(y, border(1, 1, 13, 13))
    p.plan(y, 4, [
        '', '', '',
        '   +HH#D#HH+   ',
        '   H.....lH    ',
        '   H......H    ',
        '   Hw.....H    ',
        '   Hc..t..H    ',
        '   #...c..#    ',
        '   HBb.CX.H    ',
        '   +HHHHHH+    '])
    p.cover('hip', 3, 3, 10, 10, y + 4)
    p.fill(6, top, 6, 6, top + 2, 6, 'air')
    p.set(6, top, 6, 'ladder[facing=north]')
    p.fill(12, y + 1, 12, 12, y + 7, 12, 'iron_bars')
    p.notice(3, 2, 2, 'north', 'LOOKOUT 7', 'One at a time', 'on the ladder', wood='spruce')
    firepit(p, 12, 6)
    p.fill(5, 1, 9, 6, 1, 9, 'spruce_log[axis=x]')
    p.set(5, 2, 9, 'spruce_log[axis=x]')
    alone(p, 'lone_watchtower', category='civic', variants=[{}, {**family('spruce', 'dark_oak', ('stairs', 'slab')), **family('dark_oak', 'spruce', ('stairs', 'slab'))}])
    place('lone_watchtower', 4, ['forest'])


# ---------------------------------------------------------------- in open country

FARM = {**BOARDS, 'roof': 'deepslate_tile_stairs', 'cap': 'deepslate_tile_slab', 'wains': 'stone_bricks', 'color': 'red', 'bed': 'red', 'carpet': 'red_carpet'}


def farmhouse():
    """The old farm: two storeys, a kitchen wing and a porch over the whole front."""
    p = B(21, 19, 17, **FARM)
    main = [
        '',
        '  ___________        ',
        '  ___________        ',
        '  ___________        ',
        ' +#HHH##D##W#+       ',
        ' #T...p%...G.#       ',
        ' #.e...o.....##HHH#+ ',
        ' Hss...%/....#KnfF.# ',
        ' H.....%/....+.....H ',
        ' #%%d%%%/....o..tc.H ',
        ' #Bb..G%/....#..tc.# ',
        ' #....c%/....#%d%%%# ',
        ' #x.hLw%...R.#q.vzz# ',
        ' +#WW#####D##+#W###+ ']
    p.plan(1, 4, main)
    p.cover('gable', 14, 6, 19, 13, 5, side=0, ceiling=False)
    rows = [
        '', '', '', '',
        ' +#WW##WW#WW#+       ',
        ' #GBb..%.....#       ',
        ' #.....d....p#       ',
        ' W.....%/....W       ',
        ' #..cw.%/..l.#       ',
        ' #%%%%%%/....#       ',
        ' #YBb..%/....W       ',
        ' #..Y.Q%/....#       ',
        ' #.G...d.C.h.#       ',
        ' +#WW##W##WW#+       ']
    p.slab(5, rows, 'stripped_spruce_wood[axis=x]', '#+W')
    p.pal['wains'] = None
    p.plan(6, 3, rows)
    p.flight(8, 1, 7, 'south', 5)
    p.rails(6, [(9, z) for z in range(7, 11)])
    p.tiles(14, 7, 18, 10, IA + 'ceramic_floortiles')
    p.tiles(14, 12, 18, 12, IA + 'ceramic_floortiles')
    p.rug(3, 6, 5, 7)
    p.rug(9, 5, 10, 8)
    p.dress(boxes=True)
    p.porch(2, 12, 1, posts=(2, 5, 10, 12), gaps=(7, 8, 9), post=FARM['post'])
    p.set(3, 1, 3, RF + 'oak_chair[facing=south,tucked=false]'), p.set(4, 1, 3, RF + 'oak_chair[facing=south,tucked=false]')
    p.set(11, 1, 3, 'potted_fern')
    p.shed(0, 1, 14, 3, 4)
    p.cover('gable', 1, 4, 13, 13, 9)
    p.chimney(0, 8, 0, 14)
    for x, z in ((8, 0), (7, 0), (10, 14), (10, 15), (11, 15)):
        p.set(x, 0, z, 'dirt_path')
    p.fill(16, 1, 14, 18, 1, 14, 'spruce_log[axis=x]')
    alone(p, 'lone_farmhouse', variants=[{}, swap(smooth_quartz='birch_planks', birch_planks='smooth_quartz'),
                                         {**family('oak', 'spruce', ('door',)), **swap(smooth_quartz='red_terracotta', deepslate_tile_stairs='stone_brick_stairs', deepslate_tile_slab='stone_brick_slab')}])


def field():
    """A tool shed and the field it belongs to; the scarecrow is the last one who stayed."""
    p = B(20, 9, 15, **{**LOGS, 'wall': 'spruce_planks', 'shutter': None})
    p.plan(1, 3, [
        '',
        '  +##D#+            ',
        '  #x..J#            ',
        '  W...8#            ',
        '  #R.1X#            ',
        '  +##W#+            '])
    p.shed(1, 0, 8, 6, 4, low='south')
    for x in range(3, 7):  # the gap under the higher edge of the roof
        p.set(x, 4, 1, 'spruce_planks')
    for x in (2, 7):
        for z in range(1, 6):
            for y in range(4, 9):
                if p.get(x, y, z):
                    break
                p.set(x, y, z, 'spruce_planks')
    for x in range(1, 19):
        for z in range(8, 14):
            if x == 10:
                p.set(x, 0, z, 'water' if z % 3 == 2 else 'dirt_path')
                continue
            bare = (x * 5 + z * 9) % 7 == 0
            p.set(x, 0, z, 'coarse_dirt' if bare else 'farmland[moisture=7]')
            if not bare:
                crop, last = ('wheat', 7) if x < 10 else ('potatoes', 7)
                p.set(x, 1, z, f'{crop}[age={last if (x + z) % 3 else last - 3}]')
    p.set(10, 0, 11, 'dirt_path')
    p.set(5, 0, 10, 'coarse_dirt')
    p.set(5, 1, 10, 'spruce_fence'), p.set(5, 2, 10, 'hay_block[axis=y]'), p.set(5, 3, 10, 'carved_pumpkin[facing=north]')
    p.set(4, 2, 10, 'spruce_fence'), p.set(6, 2, 10, 'spruce_fence')
    fence(p, [c for c in border(0, 7, 19, 14) if c not in ((10, 7), (11, 7))])
    p.set(10, 1, 7, 'spruce_fence_gate[facing=south,open=true]')
    for x, z in ((10, 1), (12, 2), (13, 4)):
        p.set(x, 1, z, 'hay_block[axis=x]')
    p.set(10, 1, 4, 'cauldron')
    for x, z in ((5, 0), (6, 0), (8, 4), (9, 5), (10, 6), (10, 5)):
        p.set(x, 0, z, 'dirt_path')
    alone(p, 'lone_field', category='industrial')
    place('lone_shed', 4, ['open', 'temperate', 'savanna', 'taiga'], building='lone_field')
    place('lone_farm', 5, ['open', 'temperate', 'savanna'], size=[40, 36], pieces=[
        {'building': 'lone_farmhouse', 'x': 0, 'z': 0}, {'building': 'village_barn_plains', 'x': 24, 'z': 2}, {'building': 'lone_field', 'x': 2, 'z': 20}])


def trailer():
    """A mobile home on blocks, with everything its owner never threw away around it."""
    white, stripe = TF + 'white_concrete', TF + 'light_blue_concrete'
    p = B(24, 9, 16, **{**BOARDS, 'wall': white, 'wains': stripe, 'post': IA + 'iron_sheetmetal', 'gable': white, 'base': 'smooth_stone', 'inner': 'birch_planks', 'shutter': None,
                        'sill': None, 'cap': 'smooth_stone_slab', 'verge': 'stone_brick_stairs', 'color': 'orange', 'carpet': 'orange_carpet', 'bed': 'orange'})
    p.plan(1, 3, [
        '', '', '',
        '      ______            ',
        '      ______            ',
        '  +#HH##D#HH#W##+       ',
        '  #Kn.f....%Bb.G#       ',
        '  #........d....#       ',
        '  #F.tc..e.%%%d%#       ',
        '  #C....ss.%vq.Z#       ',
        '  +#HH##HH###W##+       '])
    p.rug(9, 7, 10, 8)
    p.cover('low', 2, 5, 16, 10, 4)
    p.porch(6, 11, 3, h=1, gaps=(8, 9))
    p.set(6, 1, 4, 'birch_fence'), p.set(11, 1, 4, 'birch_fence')
    p.set(10, 1, 4, RF + 'oak_chair[facing=south,tucked=false]')
    p.lift(1, 'smooth_stone', [(8, 2, 'south'), (9, 2, 'south')], 'oak_stairs')
    for x in (4, 5, 14):  # old tyres hold the roof down
        p.put(x, 7, 7, 'black_carpet')
    p.fill(15, 2, 11, 15, 8, 11, 'iron_bars')
    wreck(p, 19, 3, 'red')
    p.fill(4, 1, 13, 7, 1, 13, 'white_concrete'), p.set(5, 2, 13, 'stone_button[face=floor,facing=north,powered=false]')  # gas
    p.laundry(9, 14, 1, 14)
    firepit(p, 5, 1, 'oak')
    p.set(13, 1, 3, RF + 'light_freezer[facing=south,open=false]')
    p.set(14, 1, 3, 'create:cardboard_block[axis=x]'), p.set(14, 2, 3, CNF + 'cardboard_crate[facing=north]')
    p.set(17, 1, 1, RF + 'oak_mail_box[facing=south]')
    p.fill(18, 1, 13, 19, 1, 13, 'black_wool'), p.set(18, 2, 13, 'black_wool')
    for x, z in ((8, 1), (9, 1), (9, 0), (8, 0), (20, 1), (21, 1), (20, 2)):
        p.set(x, 0, z, 'coarse_dirt')
    alone(p, 'lone_trailer', variants=[{}] + [{full(stripe): full(f'{TF}{c}_concrete'), full(f'{TF}red_concrete'): full(f'{TF}{d}_concrete'),
                                               full(f'{TF}red_concrete_slab'): full(f'{TF}{d}_concrete_slab')} for c, d in (('red', 'blue'), ('green', 'yellow'), ('orange', 'gray'))])
    place('lone_trailer', 6, ['open', 'temperate', 'savanna', 'desert', 'badlands', 'swamp'])


# ---------------------------------------------------------------- the one who saw it coming

def prepper():
    """Behind the fence a plain house, in its store room the stairs to a bunker of two storeys (deep.py lays them out)."""
    p = B(24, 17, 24, **{**LOGS, 'wall': IA + 'ash_bricks', 'post': 'tfmg:concrete', 'gable': 'spruce_planks', 'inner': 'spruce_planks', 'base': 'tfmg:concrete', 'floor': 'spruce_planks',
                         'roof': 'deepslate_tile_stairs', 'cap': 'deepslate_tile_slab', 'verge': 'dark_oak_stairs', 'shutter': 'iron_trapdoor', 'sill': None, 'color': 'brown', 'bed': 'brown',
                         'carpet': 'brown_carpet'})
    rows = ['', '', '', '', '',
            '+#WW##D###WW###+',
            '#hss.....%Bb.wG#',
            '#..e.....d...c.#',
            '#T......p%L..l.#',
            '#%%%o%%%%%%%%%%#',
            '#KnKfF...o.....#',
            '#........%.....#',
            '#.tc.....%X....#',
            '#........%x....#',
            '#%%d%....%J....#',
            '#vq.%..R.%J....#',
            '#Z..%...p%h....#',
            '+##W##D###W####+']
    p.plan(1, 4, [r and f'    {r}    ' for r in rows])
    p.rails(1, [(16, z) for z in range(11, 15)] + [(17, 15), (18, 15)])
    p.rug(6, 7, 8, 8)
    p.board_up(6, 2, 6, 'south'), p.board_up(7, 2, 6, 'south')
    p.dress()
    p.cover('gable', 4, 5, 19, 17, 5)
    p.chimney(3, 11, 0, 12)
    for x in range(7, 16):  # panels on the southern slope
        for z in (14, 15):
            y = next(y for y in range(16, 0, -1) if p.get(x, y, z))
            p.set(x, y + 1, z, 'daylight_detector[inverted=false,power=0]') if (x + z) % 9 else None
    # the fence: posts, bars, a gate that nobody closed
    for x, z in border(0, 0, 23, 23):
        if (x, z) in ((10, 0), (11, 0)):
            continue
        if x % 4 == 1 and z in (0, 23) or z % 4 == 1 and x in (0, 23) or (x, z) in ((9, 0), (12, 0), (0, 0), (23, 0), (0, 23), (23, 23)):
            p.fill(x, 1, z, x, 3, z, 'stripped_spruce_log')
        elif not (x == 23 and 14 <= z <= 15):
            p.fill(x, 1, z, x, 2, z, 'iron_bars')
    p.set(22, 1, 14, 'iron_bars')
    # bags of sand before the door
    for x in (6, 7, 8, 13, 14, 15):
        p.set(x, 1, 3, 'cut_sandstone'), p.set(x, 2, 3, 'cut_sandstone_slab[type=bottom]') if x % 3 else None
    for x, z in ((10, 0), (11, 0), (10, 1), (10, 2), (11, 1), (10, 3), (10, 4), (11, 2)):
        p.set(x, 0, z, 'coarse_dirt')
    # beds for vegetables, rain water, the mast, and two pipes through which the bunker breathes
    for x0 in (3, 9):
        for x in range(x0, x0 + 5):
            for z in (19, 20, 21):
                edge = x in (x0, x0 + 4) or z != 20
                p.set(x, 0, z, 'spruce_planks' if edge else 'farmland[moisture=0]')
                if edge:
                    p.set(x, 1, z, 'spruce_slab[type=bottom]')
                elif x % 3:
                    p.set(x, 1, z, 'beetroots[age=3]' if x0 == 3 else 'carrots[age=7]')
    p.set(20, 1, 6, 'cauldron'), p.set(20, 1, 7, 'cauldron')
    p.fill(21, 1, 20, 21, 12, 20, 'iron_bars'), p.set(21, 13, 20, 'lightning_rod[facing=up]')
    for y in (5, 9):
        p.set(20, y, 20, 'iron_bars'), p.set(22, y, 20, 'iron_bars')
    for x, z in ((2, 3), (21, 11)):
        p.set(x, 1, z, 'tfmg:concrete'), p.set(x, 2, z, IA + 'metal_vent')
    alone(p, 'lone_prepper', basement_chance=1)
    place('lone_prepper', 1, [])


def make():
    cabin(), watchtower(), farmhouse(), field(), trailer(), prepper()


if __name__ == '__main__':
    make()