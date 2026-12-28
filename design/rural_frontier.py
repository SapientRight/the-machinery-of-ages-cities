"""town_frontier: a Wild West main street that people still lived and worked in last year.

Row buildings: boardwalk on z = 0..2, front wall on z = 3, false front above it.
"""
from rural_lib import B, CNF, IA, RF, TF, OPP, SIDES, done, shade

TILE = IA + 'ceramic_floortiles'
WOOD = dict(wains='stripped_spruce_wood', post='stripped_dark_oak_log', trim='smooth_quartz', inner='birch_planks', floor='spruce_planks', base='cobblestone', porch='spruce_planks',
            fence='dark_oak_fence', door='dark_oak_door', idoor='spruce_door', cap='spruce_slab', verge='dark_oak_stairs', sill='spruce_trapdoor', shutter='dark_oak_trapdoor',
            ceiling='spruce_planks', wood='spruce', unit='oak', chest='dark_oak', color='red', bed='red', carpet='red_carpet')


def awning(p, posts, y=4, slab=None):
    """Boardwalk roof on posts with brackets."""
    w = p.w
    p.shed(0, 0, w - 1, 2, y, slab=slab)
    for x in posts:
        p.fill(x, 1, 0, x, y - 1, 0, p.pal['post'])
        for d in (-1, 1):
            if 0 <= x + d < w:
                p.put(x + d, y - 1, 0, f"{p.pal['verge']}[facing={'west' if d > 0 else 'east'},half=top]")


def balcony(p, posts, top, y=5):
    """Walkable balcony over the boardwalk with its own roof."""
    w = p.w
    p.fill(0, y, 0, w - 1, y, 2, p.pal['porch'])
    p.fill(0, y, 0, w - 1, y, 0, p.pal['post'] + '[axis=x]')
    for x in posts:
        p.fill(x, 1, 0, x, y - 1, 0, p.pal['post'])
        p.fill(x, y + 1, 0, x, top - 1, 0, p.pal['post'])
        for d in (-1, 1):
            if 0 <= x + d < w:
                p.put(x + d, y - 1, 0, f"{p.pal['verge']}[facing={'west' if d > 0 else 'east'},half=top]")
                p.put(x + d, top - 1, 0, f"{p.pal['verge']}[facing={'west' if d > 0 else 'east'},half=top]")
    p.rails(y + 1, [(x, 0) for x in range(w)])
    p.rails(y + 1, [(0, z) for z in (1, 2)] + [(w - 1, z) for z in (1, 2)])
    p.shed(0, 0, w - 1, 2, top)


def loft(p, y, z0=3):
    """Ceiling and a very flat roof hidden behind the false front; posts show in the side walls, a stove pipe on top."""
    w, z1 = p.w, p.d - 1
    p.attic = y
    for x in range(w):
        half = min(x, w - 1 - x) // 2
        for z in range(z0, z1 + 1):
            p.set(x, y, z, p.pal['ceiling'])
            end = z in (z0, z1) and half % 2
            p.set(x, y + 1 + half // 2, z, f"{p.pal['cap']}[type={'double' if end else 'top' if half % 2 else 'bottom'}]")
        for z in (z0, z1):
            for yy in range(y + 1, y + 1 + half // 2):
                p.set(x, yy, z, p.pal['wall'])
    wall = p.pal['wall'] if ':' in p.pal['wall'] else 'minecraft:' + p.pal['wall']
    for x in (0, w - 1):
        for z in range(z0 + 5, z1 - 2, 5):
            for yy in range(1, y):
                if p.get(x, yy, z) == wall:
                    p.set(x, yy, z, p.pal['post'])
    x, top = w - 4, y + 1 + (3 // 2) // 2
    p.fill(x, top, z1 - 4, x, top + 2, z1 - 4, 'cobblestone_wall')
    p.set(x, top + 3, z1 - 4, 'polished_blackstone_slab[type=bottom]')


def crown(p, y, heights, frame='birch', sign=None, z=3):
    """False front: heights is the number of layers above y for the left half, mirrored; with a moulding on top."""
    w = p.w
    full = heights + heights[::-1][w % 2:]
    if len(full) != w:
        raise ValueError(f'crown is {len(full)} wide, building {w}')
    for x, h in enumerate(full):
        p.fill(x, y, z, x, y + h, z, p.pal['wall'])
        p.set(x, y + h + 1, z, f'{frame}_slab[type=bottom]')
        p.set(x, y + h, z - 1, f'{frame}_stairs[facing=south,half=top]')
    for x in (0, w - 1):
        p.fill(x, y, z, x, y + full[x], z, p.pal['post'])
    if sign:
        x0, x1, y0, board, edge = sign
        y0 += 1
        p.fill(x0, y0, z, x1, y0 + 1, z, board)
        for x in range(x0 - 1, x1 + 2):
            p.put(x, y0 - 1, z - 1, f'{edge}_trapdoor[facing=north,half=top,open=false]')
            p.put(x, y0 + 2, z - 1, f'{edge}_trapdoor[facing=north,half=bottom,open=false]')
        for x in (x0 - 1, x1 + 1):
            p.fill(x, y0, z, x, y0 + 1, z, edge + '_planks')


def boards(p, cells):
    for x, item in cells:
        p.set(x, 1, 2, item)


def town(name, category, **info):
    return {**dict(category=category, tiers=['town'], styles=['town_frontier'], zones=['core', 'mid'], weight=8), **info}


def saloon():
    p = B(19, 17, 22, **{**WOOD, 'wall': 'mangrove_planks', 'counter': 'dark_oak_planks', 'color': 'red', 'inner': 'spruce_planks', 'floor': 'oak_planks'})
    p.plan(1, 4, [
        '_' * 19, '_' * 19, '_' * 19,
        '+VVVV#+#OOO#+#VVVV+',
        '#p...............p#',
        '#..c.....c...juu.g#',
        '#.ctc...ctc..ju..g#',
        '#..c.....c...ju..g#',
        '#............ju..g#',
        '#..c.....c...ji..g#',
        '#.ctc...ctc..ju..g#',
        '#..c.....c...ju..g#',
        '#............ju..R#',
        '#%%%%oo%%%%%%%%d%%#',
        '#.......%kKnfF...X#',
        '#./////.%........x#',
        '#./////.%..tcc..S.#',
        '#%%%%%%.%%%%%%%d%%#',
        '#v..q.d.%hh.wc..bB#',
        '#%%%%%%.%.......LG#',
        '#X.xX.d.%p..s.l..G#',
        '+#W##W#D##W##W##W#+'], extra={'U': 'dark_oak_planks'})
    rows = [
        '', '', '',
        '+WWW#+#W#D#W#+#WWW+',
        '#Gp.wc.%...%.cw..G#',
        '#......d...d......#',
        '#Bb..s.%...%.s..bB#',
        '#Bb...L%...%Q...bB#',
        '#%%%%%%%...%%%%%%%#',
        '#BbQ..G%...%M...zz#',
        '#......d...d......#',
        '#x.l.wc%...%v.q..Z#',
        '#%%%%%%%...%%%%%%%#',
        '#..........%Bb...G#',
        '#..........%....h.#',
        '#./////....d.....e#',
        '#./////....%s.L..s#',
        '#%%%%%%%...%%%%%%%#',
        '#Bb..GC%...%wc..hh#',
        '#......d...d.....h#',
        '#l.L...%.p.%3..x..#',
        '+#WW###WWW#WW###W#+']
    p.slab(5, rows, 'stripped_spruce_wood[axis=x]', '#+W')
    p.ground = 0
    p.plan(6, 3, rows)
    p.flight(6, 1, 15, 'west', 5, 'oak_stairs', width=2)
    p.rails(6, [(x, 14) for x in range(3, 8)] + [(7, 15), (7, 16)])
    for x in (8, 10):  # swing doors
        p.set(x, 2, 3, f"spruce_trapdoor[facing={'west' if x == 8 else 'east'},half=bottom,open=true]")
    for x, y, z in ((9, 5, 6), (4, 5, 10), (12, 5, 10)):
        p.lamp(x, y, z, 1)
    for z in range(4, 13):
        p.put(9, 6, z, 'red_carpet')
    p.tiles(9, 14, 17, 16, TILE)
    p.tiles(12, 9, 17, 11, TILE, 5)
    p.set(10, 1, 9, 'air')
    balcony(p, (0, 6, 12, 18), 9)
    loft(p, 9)
    crown(p, 9, [3, 3, 3, 4, 4, 5, 5, 6, 6, 6], sign=(4, 14, 10, 'yellow_terracotta', 'dark_oak'))
    p.dress()
    boards(p, [(2, RF + 'spruce_chair[facing=south,tucked=false]'), (3, RF + 'spruce_crate[open=false]'), (4, RF + 'spruce_chair[facing=south,tucked=false]'),
               (15, CNF + 'train_bench[color=brown,facing=north]'), (16, CNF + 'train_bench[color=brown,facing=north]')])
    done(p, 'town_saloon', **town('', 'retail', max=1, weight=14, zones=['core', 'mid']))


def sheriff():
    p = B(13, 14, 18, **{**WOOD, 'wall': 'birch_planks', 'wains': 'cobblestone', 'inner': 'stone_bricks', 'color': 'brown', 'carpet': 'brown_carpet', 'floor': 'dark_oak_planks', 'idoor': 'dark_oak_door'})
    bars = lambda x, y, z, f: p.fill(x, y, z, x, y + 2, z, 'iron_bars')
    p.plan(1, 4, [
        '_' * 13, '_' * 13, '_' * 13,
        '+VVV##D##VVV+',
        '#m......!h.h#',
        '#m.........J#',
        '#...ww.ww..P#',
        '#...c...c...#',
        '#p.........R#',
        '#%%%%%o%%%%%#',
        '#Bb.I...I.bB#',
        '#vq......IqM#'.replace('IqM', '.qv'),
        '#%%%%...%%%%#',
        '#Bb.I...I.bB#',
        '#vq.......qv#',
        '#%%%%...%%%%#',
        '#gJ.....d.vq#',
        '+##W##D##W##+'], extra={'I': bars})
    for z in (11, 14):
        p.door(4, 1, z, 'east', 'iron_door', open_=True)
        p.door(8, 1, z, 'west', 'iron_door', open_=True)
        for x in (4, 8):
            p.set(x, 3, z, 'iron_bars')
    for z in (10, 11, 13, 14):
        for x in (4, 8):
            p.set(x, 4, z, 'stone_bricks')
    p.set(6, 1, 13, f'{RF}spruce_chair[facing=north,tucked=false]')
    p.rug(5, 6, 7, 7)
    p.lamp(6, 5, 7)
    p.lamp(6, 5, 13)
    awning(p, (0, 4, 8, 12))
    loft(p, 5)
    crown(p, 5, [3, 3, 4, 4, 5, 6, 6], sign=(3, 9, 6, 'brown_terracotta', 'dark_oak'))
    for x, y in ((6, 9), (5, 10), (6, 10), (7, 10), (6, 11)):  # star
        p.set(x, y, 3, 'yellow_terracotta')
    p.dress()
    boards(p, [(2, RF + 'spruce_chair[facing=south,tucked=false]'), (10, CNF + 'train_bench[color=brown,facing=north]'), (11, CNF + 'train_bench[color=brown,facing=north]')])
    p.set(4, 2, 2, 'create:clipboard[face=wall,facing=north,written=true]')
    done(p, 'town_sheriff', **town('', 'police', role='police', max=1))


def bank():
    p = B(13, 14, 19, **{**WOOD, 'wall': IA + 'muddy_bricks', 'wains': 'cut_sandstone', 'post': 'cut_sandstone', 'base': 'smooth_sandstone', 'inner': 'birch_planks', 'color': 'green', 'carpet': 'green_carpet',
                         'counter': 'dark_oak_planks', 'floor': 'dark_oak_planks', 'verge': 'sandstone_stairs', 'porch': 'smooth_sandstone', 'shutter': None, 'pane': 'create:dark_oak_window_pane', 'fence': 'cobblestone_wall'})
    p.plan(1, 5, [
        '_' * 13, '_' * 13, '_' * 13,
        '+HHH#+D+#HHH+',
        '#p.........p#',
        '#m.........m#',
        '#m.........m#',
        '#...........#',
        '#UiUUiUUiU..#',
        '#.c..c..c...#',
        '#..........!#',
        '#%%%d%%=o===#',
        '#h.....=.JJJ#',
        '#h.wwc.=...J#',
        '#.....x=J..C#',
        '#l..L..=J..J#',
        '#%%%%d%=====#',
        '#q.vd..XX.xR#',
        '+#W###D##W##+'], extra={'U': 'dark_oak_planks'})
    for x in range(1, 10):
        if x not in (2, 5, 8):
            p.set(x, 2, 8, 'iron_bars')
        p.set(x, 5, 8, 'dark_oak_slab[type=top]')
    p.door(8, 1, 11, 'south', 'iron_door', open_=True)
    p.set(10, 1, 13, 'light_gray_carpet')  # torn paper around the empty shelves
    p.set(9, 1, 14, 'white_carpet')
    p.rug(5, 4, 7, 7)
    p.lamp(6, 6, 6, 1)
    p.lamp(4, 6, 14)
    awning(p, (0, 4, 8, 12), 5, slab='smooth_sandstone_slab')
    loft(p, 6)
    crown(p, 6, [3, 3, 3, 4, 4, 5, 5], sign=(3, 9, 7, 'green_terracotta', 'dark_oak'))
    p.dress()
    done(p, 'town_bank', **town('', 'office', max=1))


def general_store():
    p = B(15, 16, 18, **{**WOOD, 'wall': 'oak_planks', 'color': 'blue', 'bed': 'blue', 'carpet': 'blue_carpet', 'counter': 'spruce_planks', 'unit': 'white', 'floor': 'dark_oak_planks'})
    p.plan(1, 4, [
        '_' * 15, '_' * 15, '_' * 15,
        '+VVVV##D##VVVV+',
        '#y.y.......y.y#',
        '#............g#',
        '#.gg..gg..g..g#',
        '#.gg..gg..g..g#',
        '#.............#',
        '#.gg..gg..X..g#',
        '#.gg..gg..X..g#',
        '#.............#',
        '#..UUiUU...R..#',
        '#.!..c....3...#',
        '#%%%%%%%%%%d%%#',
        '#xX.%./////..J#',
        '#X..d........J#',
        '+#W##W###D##W#+'], extra={'U': 'spruce_planks'})
    rows = [
        '', '', '',
        '+WWW##WDW##WWW+',
        '#s.eT...h%Bb.Y#',
        '#s.......d...w#',
        '#a.....p.%.YGc#',
        '#%%%..%%%%%%%%#',
        '#BbG%.%kKKnfF.#',
        '#Bb.%.%.......#',
        '#L..d.o..ctc..#',
        '#Q.l%.%..ctc..#',
        '#%%%%.%%%%%%%%#',
        '#vzz%.......hh#',
        '#...d.........#',
        '#..q%./////..x#',
        '#Z..%.......XC#',
        '+#W##WW##WW##W+']
    p.slab(5, rows, 'stripped_spruce_wood[axis=x]', '#+W')
    p.ground = 0
    p.plan(6, 3, rows)
    p.flight(10, 1, 15, 'west', 5, 'spruce_stairs')
    p.rails(6, [(x, 14) for x in range(7, 11)] + [(x, 16) for x in range(7, 11)] + [(11, 15)])
    p.tiles(7, 8, 13, 11, TILE, 5)
    p.tiles(1, 13, 3, 16, TILE, 5)
    p.rug(2, 4, 4, 6, 6)
    p.lamp(4, 5, 8)
    p.lamp(9, 5, 8)
    balcony(p, (0, 5, 9, 14), 9)
    loft(p, 9)
    crown(p, 9, [2, 2, 3, 3, 4, 4, 4, 4], sign=(3, 11, 10, 'blue_terracotta', 'spruce'))
    p.dress()
    boards(p, [(1, RF + 'spruce_crate[open=true]'), (2, CNF + 'wooden_crate[facing=north]'), (3, RF + 'oak_crate[open=false]'), (11, CNF + 'stepped_stall[facing=north]'), (12, CNF + 'stepped_stall[facing=north]')])
    done(p, 'town_general_store', **town('', 'retail', max=2, role='supermarket'))


def hotel():
    p = B(17, 21, 22, **{**WOOD, 'wall': 'create:small_ochrum_bricks', 'inner': 'birch_planks', 'color': 'green', 'bed': 'green', 'carpet': 'green_carpet', 'counter': 'dark_oak_planks', 'verge': 'spruce_stairs',
                         'post': 'stripped_spruce_log', 'fence': 'spruce_fence', 'floor': 'dark_oak_planks', 'ceiling': 'dark_oak_planks'})
    p.plan(1, 4, [
        '_' * 17, '_' * 17, '_' * 17,
        '+VVVV#W#D#W#VVVV+',
        '#ps.s.....%gg..p#',
        '#.........%.ctc.#',
        '#a.e.a....o.ctc.#',
        '#.........o.....#',
        '#Lx.......%.ctc.#',
        '#UUiUU....%.ctc.#',
        '#..c...g..%.....#',
        '#%%%%%....%%%%%d#',
        '#wc.C%....%kKnf.#',
        '#....%.../%F....#',
        '#h.J.d.../%..tc.#',
        '#%%%%%.../%..tc.#',
        '#v.Z%..../%%%%%%#',
        '#q..d..../%X.x.x#',
        '#%%%%.....d.....#',
        '#XJ.d.....%.J.XX#',
        '#x..%..L..%4....#',
        '+#WW###D##W##WW#+'], extra={'U': 'dark_oak_planks'})
    second = [
        '', '', '',
        '+WWW##W#D#W#WWW#+',
        '#Bb..wc%..%.cw.G#',
        '#Bb....d..d...bB#',
        '#..L.v.%..%..Q.v#',
        '#%%%%%%%..%%%%%%#',
        '#Bb..lG%./%Gl.bB#',
        '#......d./%...bB#',
        '#.s..v.%./%..e..#',
        '#%%%%%%%./%.s..v#',
        '#BbBb..d..d.....#',
        '#......%./%%%%%%#',
        '#M.L..N%./%z.q.v#',
        '#%%%%%%%./%z....#',
        '#Bb..wc%./%.....#',
        '#......d./%Z....#',
        '#G...v.%..d.....#',
        '#%%%%%%%..%%%%%%#',
        '#xJ.......p....s#',
        '+WW###WWW#WW##WW+']
    third = [r.replace('Bb..wc', 'X..Lwc').replace('BbBb..', 'BbMb..').replace('BbMb', 'Bb.M').replace('Gl.bB', 'p.QbB').replace('xJ.......p....s', 'R..hh..........').replace('#D#', '#W#') for r in second]
    third[13] = '#......%..%%%%%%#'
    third[12] = '#Bb.M..d..d.....#'
    for z in (14, 15, 16, 17):
        third[z] = third[z][:9] + '.' + third[z][10:]
    p.slab(5, second, 'stripped_spruce_wood[axis=x]', '#+W')
    p.ground = 0
    p.plan(6, 3, second)
    p.slab(9, third, 'stripped_spruce_wood[axis=x]', '#+W')
    p.plan(10, 3, third)
    p.flight(9, 1, 13, 'south', 5, 'oak_stairs')
    p.flight(9, 6, 8, 'south', 4, 'oak_stairs')
    p.tiles(11, 12, 15, 15, TILE)
    for y in (5, 9):
        p.tiles(11, 14, 15, 18, TILE, y)
    p.rug(7, 4, 8, 10)
    p.rug(8, 4, 8, 18, 6)
    p.rug(8, 4, 8, 18, 10)
    p.lamp(6, 5, 7, 1)
    p.board_up(1, 11, 9, 'east')
    balcony(p, (0, 5, 11, 16), 9)
    loft(p, 13)
    crown(p, 13, [2, 2, 3, 3, 3, 4, 5, 5, 5], sign=(4, 12, 14, 'white_terracotta', 'dark_oak'))
    p.dress()
    boards(p, [(2, RF + 'spruce_chair[facing=south,tucked=false]'), (3, RF + 'spruce_table'), (4, RF + 'spruce_chair[facing=south,tucked=false]'), (13, CNF + 'cardboard_crate[facing=north]'), (14, CNF + 'pouf[color=brown,facing=north]')])
    done(p, 'town_hotel', **town('', 'residential', max=2))


def livery():
    p = B(17, 16, 22, **{**WOOD, 'wall': 'spruce_planks', 'wains': 'cobblestone', 'inner': 'oak_planks', 'floor': 'packed_mud', 'post': 'stripped_oak_log', 'verge': 'oak_stairs', 'fence': 'oak_fence', 'shutter': None, 'color': 'brown', 'bed': 'brown'})
    p.plan(1, 5, [
        '_' * 17, '_' * 17, '_' * 17,
        '+#WW##OOOOO##WW#+',
        '#x.............2#',
        '#J.............8#',
        *['#...............#'] * 9,
        '#%%%%%.....%%%%%#',
        '#Bb.L%.....%x.JJ#',
        '#....d.....d....#',
        '#C.wc%.....%R..X#',
        '#%%%%%.....%%%%%#',
        '#7..x......X.x.1#',
        '+#WW##DDD####WW#+'.replace('DDD', '#D#')])
    p.fill(6, 1, 3, 10, 4, 3, 'air')
    for x in (4, 5, 11, 12):
        for y in range(1, 5):
            p.set(x, y, 2, f"{'birch' if y in (1, 4) else 'dark_oak'}_trapdoor[facing=north,half=bottom,open=true]")
    for z0 in (6, 9, 12):  # stalls
        for x in (1, 2, 3, 4, 12, 13, 14, 15):
            p.set(x, 1, z0, 'oak_fence')
        for x in (5, 11):
            p.fill(x, 1, z0, x, 5, z0, 'stripped_oak_log')
            p.set(x, 1, z0 + 1, 'oak_fence')
            p.set(x, 1, z0 + 2, f"oak_fence_gate[facing={'east' if x == 5 else 'west'},open=true]")
        p.set(1, 1, z0 + 1, 'hay_block[axis=x]')
        p.set(15, 1, z0 + 2, 'hay_block[axis=z]')
    p.set(1, 1, 8, 'cauldron')
    p.set(15, 1, 10, 'water_cauldron[level=1]')
    p.set(8, 1, 12, 'spawner')
    for x, z in ((7, 7), (9, 7), (7, 10), (9, 10)):  # a wagon on the aisle
        p.set(x, 1, z, 'spruce_trapdoor[facing=east,half=bottom,open=true]' if x == 9 else 'spruce_trapdoor[facing=west,half=bottom,open=true]')
    p.fill(8, 1, 7, 8, 1, 10, 'spruce_slab[type=top]')
    p.set(8, 2, 8, 'hay_block[axis=z]')
    p.set(8, 2, 10, RF + 'spruce_crate[open=true]')
    p.set(8, 1, 6, 'oak_fence')
    # hay loft over the stalls on both sides
    p.fill(1, 6, 6, 5, 6, 20, 'spruce_planks')
    awning(p, (0, 5, 11, 16), 6, slab='oak_slab')
    loft(p, 6)
    crown(p, 6, [3, 3, 4, 4, 5, 5, 6, 6, 6], sign=(4, 12, 7, 'orange_terracotta', 'dark_oak'))
    p.dress()
    boards(p, [(1, 'hay_block[axis=x]'), (2, 'hay_block[axis=x]'), (15, 'water_cauldron[level=3]')])
    done(p, 'town_livery', **town('', 'industrial', max=1, zones=['mid', 'edge']))


def blacksmith():
    p = B(14, 14, 18, **{**WOOD, 'wall': 'dark_oak_planks', 'wains': 'stone_bricks', 'inner': 'stone_bricks', 'floor': 'stone_bricks', 'color': 'gray', 'bed': 'gray', 'shutter': None, 'post': 'stripped_spruce_log', 'verge': 'spruce_stairs'})
    p.plan(1, 4, [
        '_' * 14, '_' * 14, '_' * 14,
        '+OOOOO+#D##WW+',
        '#......%m...h#',
        '#2.....%....w#',
        '#J.....d...cw#',
        '#......%x...!#',
        '#7.....%%%%%%#',
        '#......%kKnfF#',
        '#8.....d.....#',
        '#J.....%.ctc.#',
        '#...S..%d%%%%#',
        '#X.....%.%Bb.#',
        '#Xx....%.d..G#',
        '#%%%d%%%.%L.l#',
        '#RxX.J.d.%qvC#',
        '+#W#D##W#WWW#+'])
    p.fill(1, 1, 3, 5, 3, 3, 'air')
    p.fill(4, 1, 7, 6, 1, 9, 'bricks')  # forge with hood
    p.set(5, 1, 8, 'campfire[facing=north,lit=false]')
    p.set(4, 1, 7, 'cauldron')
    p.fill(4, 4, 7, 6, 4, 9, 'bricks')
    p.set(5, 4, 8, 'air')
    for x in (4, 6):
        p.fill(x, 2, 9, x, 3, 9, 'cobblestone_wall')
    p.set(3, 1, 5, 'polished_blackstone_slab[type=top]')  # anvil shape without the iron
    p.set(3, 2, 5, 'polished_blackstone_slab[type=bottom]')
    awning(p, (0, 6, 13))
    loft(p, 5)
    p.fill(5, 4, 8, 5, 9, 8, 'air')
    p.fill(4, 5, 7, 6, 9, 9, 'bricks')
    p.fill(5, 5, 8, 5, 9, 8, 'air')
    p.set(5, 9, 8, 'iron_bars')
    crown(p, 5, [2, 2, 3, 3, 4, 4, 4], sign=(4, 9, 6, 'gray_terracotta', 'spruce'))
    p.dress()
    boards(p, [(7, RF + 'spruce_crate[open=true]'), (12, CNF + 'train_bench[color=gray,facing=north]')])
    done(p, 'town_blacksmith', **town('', 'industrial', max=2, zones=['mid', 'edge']))


def drugstore():
    p = B(12, 13, 18, **{**WOOD, 'wall': 'create:small_calcite_bricks', 'wains': 'dark_oak_planks', 'color': 'lime', 'inner': 'white_terracotta', 'floor': 'birch_planks', 'counter': 'smooth_quartz', 'shutter': None, 'base': 'stone_bricks'})
    p.plan(1, 4, [
        '_' * 12, '_' * 12, '_' * 12,
        '+VVV##D#VVV+',
        '#p........y#',
        '#ju.......g#',
        '#ju..g.g..g#',
        '#ju..g.g..g#',
        '#ju..g.g..g#',
        '#..........#',
        '#uUiUUUiU..#',
        '#...c......#',
        '#gggg..gggg#',
        '#%%%%%d%%%%#',
        '#kKn..%v.q!#',
        '#w.c..d....#',
        '#J.JR.%.xXC#',
        '+#W##D##WW#+'], extra={'U': 'smooth_quartz'})
    for x in (2, 4, 7):
        p.set(x, 2, 10, RF + 'birch_storage_jar[facing=south]' if x != 4 else 'flower_pot')
    p.set(2, 2, 6, RF + 'plate')
    p.set(2, 2, 8, 'flower_pot')
    p.tiles(1, 4, 10, 9, 'i_architecture:ceramic_tiles')
    p.lamp(5, 5, 6)
    p.lamp(6, 5, 11)
    awning(p, (0, 4, 7, 11), slab='birch_slab')
    loft(p, 5)
    crown(p, 5, [3, 3, 4, 5, 6, 6])
    p.fill(3, 7, 3, 8, 9, 3, 'white_terracotta')
    p.fill(5, 7, 3, 6, 9, 3, 'green_terracotta')  # cross
    p.fill(4, 8, 3, 7, 8, 3, 'green_terracotta')
    p.dress()
    done(p, 'town_drugstore', **town('', 'medical', role='pharmacy', max=1))


def doctor():
    p = B(13, 16, 19, **{**WOOD, 'wall': 'stripped_birch_wood', 'wains': 'stone_bricks', 'color': 'light_blue', 'bed': 'white', 'carpet': 'light_blue_carpet', 'inner': 'white_terracotta', 'floor': 'birch_planks', 'counter': 'birch_planks',
                         'shutter': 'spruce_trapdoor', 'post': 'stripped_spruce_log', 'verge': 'spruce_stairs'})
    p.plan(1, 4, [
        '_' * 13, '_' * 13, '_' * 13,
        '+HHH#D##HHH#+',
        '#m....p%v.wc#',
        '#m.....d....#',
        '#uiu...%..bB#',
        '#.c...!%%%%%#',
        '#%%%...%v..g#',
        '#BbJ%..d....#',
        '#...d..%.Bb.#',
        '#BbJ%..%..J.#',
        '#...d..%l..g#',
        '#BbL%..%%%%%#',
        '#%%%%..%q.vZ#',
        '#hwc%..d....#',
        '#...d..%%%%%#',
        '#R.C%..M..xX#',
        '+#W###D##WW#+'])
    p.lamp(10, 5, 10, 1)
    p.lamp(5, 5, 6)
    p.lamp(6, 5, 12)
    p.set(9, 2, 9, 'air')
    p.set(9, 1, 11, 'iron_bars')
    p.tiles(8, 8, 11, 12, TILE)
    p.tiles(8, 14, 11, 15, TILE)
    awning(p, (0, 4, 8, 12), slab='spruce_slab')
    loft(p, 5)
    crown(p, 5, [3, 3, 4, 4, 5, 6, 6], frame='spruce')
    p.fill(4, 7, 3, 8, 9, 3, 'white_terracotta')
    for x, y in ((6, 7), (6, 8), (5, 8), (7, 8), (6, 9)):
        p.set(x, y, 3, 'light_blue_terracotta')
    p.dress(boxes=True)
    boards(p, [(1, CNF + 'train_bench[color=light_blue,facing=north]'), (2, CNF + 'train_bench[color=light_blue,facing=north]'), (10, 'potted_fern')])
    done(p, 'town_doctor', **town('', 'medical', role='clinic', max=1))


def rowhouse():
    """The ordinary home of the street; eight paint jobs."""
    p = B(10, 15, 16, **{**WOOD, 'wall': 'spruce_planks', 'wains': 'cobblestone', 'color': 'orange', 'bed': 'orange', 'carpet': 'orange_carpet', 'floor': 'oak_planks', 'shutter': None, 'unit': 'spruce'})
    p.plan(1, 4, [
        '_' * 10, '_' * 10, '_' * 10,
        '+#D##HHHH+',
        '#..%s.eT.#',
        '#..d.....#',
        '#L.%a...h#',
        '#/.%%%%%%#',
        '#/.%kKnfF#',
        '#/.o.....#',
        '#/.%.ctc.#',
        '#/.%.ctcP#',
        '#..%%%%%%#',
        '#..d...qv#',
        '#x.%zz..R#',
        '+#D##WW##+'])
    rows = [
        '', '', '',
        '+WWW#D#WW+',
        '#.G...lbB#',
        '#L.....bB#',
        '#%d%%%%%%#',
        '#/.%BbYh.#',
        '#/.d.....#',
        '#/.%w..G.#',
        '#/.%c...Q#',
        '#/.%%%%%%#',
        '#..d.v.q.#',
        '#p.%....x#',
        '#N.%zz..C#',
        '+WW##WW##+']
    p.slab(5, rows, 'stripped_spruce_wood[axis=x]', '#+W')
    p.ground = 0
    p.plan(6, 3, rows)
    p.flight(1, 1, 7, 'south', 5, 'oak_stairs')
    p.rug(5, 5, 6, 6)
    p.rug(4, 5, 6, 5, 6)
    p.tiles(4, 8, 8, 11, TILE)
    p.tiles(4, 13, 8, 14, TILE)
    p.tiles(4, 12, 8, 14, TILE, 5)
    p.set(2, 1, 4, RF + 'door_mat[facing=south]')
    balcony(p, (0, 4, 9), 9)
    loft(p, 9)
    crown(p, 9, [2, 2, 3, 4, 4], frame='spruce', sign=(3, 6, 10, 'brown_terracotta', 'dark_oak'))
    p.dress(boxes=True)
    boards(p, [(6, RF + 'spruce_chair[facing=south,tucked=false]'), (7, 'potted_dead_bush')])
    paint = lambda wall, trim='spruce': {'minecraft:spruce_planks': wall, 'minecraft:dark_oak_fence': f'minecraft:{trim}_fence', 'minecraft:stripped_dark_oak_log': f'minecraft:stripped_{trim}_log'}
    done(p, 'town_rowhouse', **town('', 'residential', weight=22, zones=['core', 'mid', 'edge'], variants=[
        paint('minecraft:spruce_planks', 'dark_oak'), paint('minecraft:birch_planks'), paint('minecraft:acacia_planks', 'dark_oak'), paint('minecraft:oak_planks', 'dark_oak'),
        paint('minecraft:yellow_terracotta'), paint('minecraft:light_blue_terracotta', 'dark_oak'), paint('minecraft:mangrove_planks', 'oak'), paint('minecraft:mud_bricks')]))


def water_tower(name, styles, wood='spruce', legs='stripped_spruce_log', band=IA + 'rusted_metal_plate_block'):
    """Wooden tank on a braced tower with a pump room below."""
    p = B(11, 21, 11, wall=wood + '_planks', post=legs, inner=wood + '_planks', floor='cobblestone', base='cobblestone', fence=wood + '_fence', door=wood + '_door', wains='cobblestone', shutter=None, sill=wood + '_trapdoor',
          roof=IA + 'rusted_metal_plate_block_stairs', cap=IA + 'rusted_metal_plate_block_slab', verge=wood + '_stairs', wood='spruce', color='brown')
    p.plan(1, 3, [
        '           ',
        ' +       + ',
        '           ',
        '   +WDW+   ',
        '   #x.J#   ',
        '   W..R#   ',
        '   #w.c#   ',
        '   +#W#+   ',
        '           ',
        ' +       + ',
        '           '], extra={'c': RF + 'spruce_chair[facing=east,tucked=false]'})
    corners = [(1, 1), (9, 1), (1, 9), (9, 9)]
    for x, z in corners:
        p.fill(x, 0, z, x, 10, z, legs)
        p.set(x, 0, z, 'cobblestone')
        p.set(x, 1, z, 'cobblestone')
    p.fill(3, 4, 3, 7, 4, 7, f'{p.pal["cap"]}[type=bottom]')
    for y in (5, 10):  # rings of beams
        for i in range(2, 9):
            for z in (1, 9):
                p.set(i, y, z, legs + '[axis=x]')
                p.set(z, y, i, legs + '[axis=z]')
    for i in range(4):  # braces
        for a, b in ((1, 6 + i), (9, 6 + i)):
            for z in (1, 9):
                p.set(2 + i if a == 1 else 8 - i, b, z, f"{wood}_stairs[facing={'east' if a == 1 else 'west'},half=bottom]")
                p.set(z, b, 2 + i if a == 1 else 8 - i, f"{wood}_stairs[facing={'south' if a == 1 else 'north'},half=bottom]")
    p.fill(0, 11, 0, 10, 11, 10, f'{wood}_slab[type=bottom]')
    p.fill(1, 11, 1, 9, 11, 9, f'{wood}_planks')
    p.rails(12, [(x, z) for x in range(11) for z in (0, 10)] + [(x, z) for z in range(11) for x in (0, 10)])
    for x in range(11):
        for z in range(11):
            if x in (0, 10) or z in (0, 10):
                p.set(x, 11, z, f'{wood}_slab[type=double]')
    disc = [(x, z) for x in range(2, 9) for z in range(2, 9) if abs(x - 5) + abs(z - 5) < 5]
    for x, z in disc:
        rim = any((x + dx, z + dz) not in disc for dx, dz in SIDES.values())
        p.set(x, 12, z, f'{wood}_planks')
        for y in range(13, 17):
            if rim:
                p.set(x, y, z, band if y in (13, 16) else f'stripped_{wood}_log')
        p.set(x, 17, z, f'{p.pal["cap"]}[type=bottom]' if rim else IA + 'rusted_metal_plate_block')
        if abs(x - 5) + abs(z - 5) < 3:
            p.set(x, 18, z, f'{p.pal["cap"]}[type=bottom]')
    p.set(5, 18, 5, IA + 'rusted_metal_plate_block')
    p.set(5, 19, 5, f'{p.pal["cap"]}[type=bottom]')
    p.fill(5, 5, 5, 5, 11, 5, 'cobblestone_wall')
    p.fill(8, 1, 1, 8, 11, 1, 'air')
    for y in range(1, 12):  # ladder up the leg
        p.set(1, y, 10, 'ladder[facing=south]')
    p.set(1, 12, 10, 'air')
    p.attic = 12
    p.fill(8, 1, 7, 8, 1, 8, CNF + 'wooden_crate[facing=east]')
    p.dress()
    done(p, name, category='industrial', tiers=['town'], styles=styles, zones=['mid', 'edge'], weight=6, max=2)


def make():
    saloon()
    sheriff()
    bank()
    general_store()
    hotel()
    livery()
    blacksmith()
    drugstore()
    doctor()
    rowhouse()
    water_tower('town_water_tower', ['town_frontier', 'town_savanna'])


if __name__ == '__main__':
    make()
