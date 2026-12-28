"""Writes the loot tables. Deliberately sparse: supplies and early parts, never machines, key items or anything late.

Three grades: rural (villages, towns), city (small, medium), metro (large, mega).
"""
import json
from pathlib import Path

# Items of these mods are only offered when the mod is installed; without it that entry gives nothing.
OPTIONAL = {'triage', 'farmersdelight', 'gtceu', 'sophisticatedbackpacks'}
OUT = Path('tmoa-mods/cities/src/main/resources/data/tmoa_cities/loot_table')


def item(name, weight, lo=1, hi=None):
    entry = {'type': 'minecraft:item', 'name': name if ':' in name else 'minecraft:' + name, 'weight': weight}
    if hi:
        entry['functions'] = [{'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': lo, 'max': hi}}]
    return entry


def worn(name, weight):
    return {**item(name, weight), 'functions': [{'function': 'minecraft:set_damage', 'damage': {'type': 'minecraft:uniform', 'min': 0.1, 'max': 0.5}}]}


def loaded(mod):
    return {'type': 'neoforge:mod_loaded', 'modid': mod}


def guarded(entry):
    """An unknown item would break the whole table, so items of optional mods sit in a small table with a condition."""
    mod = entry.get('name', ':').split(':')[0]
    if mod not in OPTIONAL:
        return entry
    inner = {k: v for k, v in entry.items() if k != 'weight'}
    return {'type': 'minecraft:loot_table', 'value': {'pools': [{'neoforge:conditions': [loaded(mod)], 'rolls': 1, 'entries': [inner]}]}, 'weight': entry['weight']}


def names(pools):
    for p in pools:
        for e in p['entries']:
            yield from names(e['value']['pools']) if 'value' in e else [e['name']]


def potion(kind, weight):
    return {**item('potion', weight), 'functions': [{'function': 'minecraft:set_potion', 'id': 'minecraft:' + kind}]}


def table(path, *pools, without=None):
    """pools: (fewest rolls, most rolls, chance, entries); without: a mod and the pools that stand in when it is missing"""
    out = {'type': 'minecraft:chest', 'pools': []}
    for lo, hi, chance, entries in pools:
        pool = {'rolls': {'type': 'minecraft:uniform', 'min': lo, 'max': hi}, 'entries': [guarded(e) for e in entries if e]}
        if chance < 1:
            pool['conditions'] = [{'condition': 'minecraft:random_chance', 'chance': chance}]
        out['pools'].append(pool)
    if without:
        mod, (lo, hi, chance, entries) = without
        out['pools'].append({'neoforge:conditions': [{'type': 'neoforge:not', 'value': loaded(mod)}], 'rolls': {'type': 'minecraft:uniform', 'min': lo, 'max': hi},
                             'conditions': [{'condition': 'minecraft:random_chance', 'chance': chance}], 'entries': entries})
    file = OUT / f'{path}.json'
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')


JUNK = [item('paper', 10, 1, 4), item('string', 8, 1, 3), item('glass_bottle', 8, 1, 2), item('stick', 6, 1, 4), item('rotten_flesh', 6, 1, 3),
        item('bone', 4, 1, 2), item('bowl', 4), item('leather', 4, 1, 2), item('white_wool', 4, 1, 2), item('flint', 3, 1, 2)]
FOOD = [item('bread', 10, 1, 2), item('apple', 8, 1, 2), item('potato', 8, 1, 3), item('carrot', 7, 1, 3), item('dried_kelp', 6, 1, 4),
        item('cookie', 5, 1, 4), item('farmersdelight:cooked_rice', 3), item('sugar', 4, 1, 3), item('honey_bottle', 1)]
FIRST_AID = [item('triage:bandage', 12, 1, 2), item('triage:antiseptic', 6), item('triage:painkillers', 7, 1, 2), item('triage:splint', 4),
             item('triage:rehydration_salts', 4)]

for i, grade in enumerate(('rural', 'city', 'metro')):
    better = lambda *weights: weights[i]
    table(f'chests/residential/{grade}', (2, 3, 1, JUNK), (1, 2, .7, FOOD),
          (1, 1, .35 + .05 * i, [item('book', 6, 1, 2), item('candle', 6, 1, 3), item('torch', 8, 2, 5), item('iron_nugget', 6, 2, 6), item('gold_nugget', 3, 2, 5),
                                 worn('leather_chestplate', 4), worn('leather_boots', 4), worn('iron_sword', 1), item('triage:bandage', 5),
                                 item('clock', better(0, 1, 2) or 1), item('compass', 2), better(None, None, item('sophisticatedbackpacks:backpack', 1))]))
    table(f'chests/retail/{grade}', (2, 3, 1, JUNK), (1, 2 + i, .8, FOOD),
          (1, 1, .45, [item('torch', 8, 2, 6), item('candle', 5, 1, 4), item('lead', 2), item('bucket', 3), item('shears', 2), item('iron_ingot', 4, 1, 2 + i),
                       item('fishing_rod', 2), item('map', 2), item('farmersdelight:canvas', 3, 1, 2)]))
    table(f'chests/cafe/{grade}', (1, 2, 1, [item('glass_bottle', 8, 1, 2), item('bowl', 7, 1, 2), item('paper', 6, 1, 3), item('rotten_flesh', 8, 1, 3), item('stick', 3, 1, 3)]),
          (1, 2, .85, FOOD + [item('cocoa_beans', 5, 1, 4), item('egg', 3, 1, 2), item('pumpkin_pie', 2), item('dried_kelp', 4, 1, 3)]),
          (1, 1, .3, [item('candle', 6, 1, 3), item('charcoal', 6, 1, 3), item('flint_and_steel', 1), item('bucket', 2), item('gold_nugget', 4, 1, 4)]))
    table(f'chests/clothing/{grade}', (2, 3, 1, [item('string', 10, 1, 4), item('leather', 6, 1, 2), item('white_wool', 6, 1, 3), item('paper', 6, 1, 3), item('light_gray_wool', 4, 1, 2), item('stick', 3, 1, 2)]),
          (1, 1 + (i > 0), .6, [worn('leather_boots', 8), worn('leather_leggings', 6), worn('leather_chestplate', 6), worn('leather_helmet', 6), item('shears', 3), item('blue_dye', 3, 1, 2),
                                item('red_dye', 3, 1, 2), item('farmersdelight:canvas', 3, 1, 2), better(None, None, item('sophisticatedbackpacks:backpack', 1))]))
    table(f'chests/gym/{grade}', (1, 3, 1, [item('white_wool', 6, 1, 2), item('glass_bottle', 9, 1, 2), item('paper', 5, 1, 2), item('leather', 5, 1, 2), item('string', 5, 1, 3), item('apple', 4)]),
          (1, 1, .45, [item('sugar', 6, 1, 4), item('honey_bottle', 2), worn('leather_boots', 5), item('iron_nugget', 6, 2, 6), item('triage:bandage', 6), item('triage:painkillers', 4), item('chain', 4, 1, 2), item('clock', 1)]))
    table(f'chests/highway_shop/{grade}', (1, 3, 1, [item('glass_bottle', 9, 1, 2), item('paper', 7, 1, 3), item('dried_kelp', 6, 1, 3), item('cookie', 4, 1, 3), item('string', 4, 1, 2), item('rotten_flesh', 4, 1, 2)]),
          (1, 2, .75, FOOD + [item('honey_bottle', 2), item('map', 4), item('compass', 1), item('torch', 5, 1, 4), item('leather', 3, 1, 2), item('triage:bandage', 4)]),
          (1, 1, .25, [item('coal', 6, 1, 3), item('iron_nugget', 6, 2, 6), item('bucket', 2), item('tfmg:screw', 3, 1, 3), item('flint_and_steel', 1)]))
    table(f'chests/laboratory/{grade}', (1, 3, 1, [item('glass_bottle', 10, 1, 3), item('paper', 8, 1, 4), item('sugar', 5, 1, 3), item('slime_ball', 4, 1, 2), item('redstone', 5, 1, 4), item('glass_pane', 4, 1, 3)]),
          (1, 1 + (i > 0), .5, [item('triage:bandage', 7, 1, 2), item('iron_nugget', 6, 2, 7), item('copper_ingot', 4, 1, 2), item('tfmg:screw', 5, 1, 4), item('fermented_spider_eye', 3), item('honey_bottle', 3), item('comparator', 1), item('clock', 1)]))
    table(f'chests/prison/{grade}', (1, 3, 1, [item('bread', 6, 1, 2), item('paper', 6, 1, 3), item('string', 6, 1, 3), item('stick', 6, 1, 3), item('orange_wool', 5, 1, 2), item('bowl', 4)]),
          (1, 1, .45, [item('iron_nugget', 8, 2, 7), item('chain', 4, 1, 2), item('triage:bandage', 5), item('leather', 4), item('candle', 4), item('flint', 4), item('iron_bars', 3, 1, 3)]))
    table(f'chests/university/{grade}', (2, 4, 1, [item('paper', 12, 1, 6), item('book', 9, 1, 2), item('feather', 4), item('ink_sac', 5, 1, 2), item('stick', 3, 1, 3)]),
          (1, 1, .45, [item('writable_book', 5), item('compass', 2), item('spyglass', 1), item('map', 3), item('apple', 5, 1, 2), item('candle', 4, 1, 2), item('iron_nugget', 5, 2, 6), item('triage:bandage', 3)]))
    table(f'chests/airport/{grade}', (1, 3, 1, [item('paper', 8, 1, 3), item('leather', 5, 1, 2), item('bread', 5, 1, 2), item('cookie', 5, 1, 4), item('white_wool', 4, 1, 2), item('glass_bottle', 6, 1, 2), item('book', 5)]),
          (1, 1 + (i > 0), .5, [item('map', 5), item('compass', 3), item('clock', 2), item('spyglass', 1), item('triage:bandage', 5), item('leather_boots', 3), item('iron_nugget', 6, 2, 7), item('firework_rocket', 2, 1, 2), item('apple', 5, 1, 2)]))
    table(f'chests/hangar/{grade}', (1, 3, 1, [item('tfmg:screw', 9, 1, 5), item('iron_nugget', 9, 2, 8), item('string', 5, 1, 3), item('leather', 4, 1, 2), item('stick', 4, 1, 4), item('charcoal', 4, 1, 3)]),
          (1, 1, .5, [item('iron_ingot', 4, 1, 2), item('copper_ingot', 6, 1, 3), item('chain', 4, 1, 2), item('redstone', 5, 1, 3), item('bucket', 2), item('shears', 3), item('iron_bars', 4, 1, 4), item('repeater', 2)]))
    table(f'chests/furniture/{grade}', (1, 3, 1, [item('white_wool', 7, 1, 2), item('paper', 7, 1, 3), item('string', 6, 1, 3), item('stick', 6, 1, 4), item('oak_planks', 5, 1, 4), item('light_gray_carpet', 4, 1, 3)]),
          (1, 1 + (i > 0), .5, [item('iron_nugget', 9, 2, 7), item('leather', 5, 1, 2), item('candle', 5, 1, 2), item('tfmg:screw', 5, 1, 4), item('glass_pane', 4, 1, 3), item('item_frame', 3), item('shears', 2), item('farmersdelight:canvas', 3, 1, 2)]))
    table(f'chests/court/{grade}', (2, 4, 1, [item('paper', 14, 2, 8), item('book', 8, 1, 2), item('ink_sac', 5, 1, 2), item('feather', 4), item('string', 3, 1, 2)]),
          (1, 1, .45, [item('writable_book', 5), item('name_tag', 2), item('gold_nugget', 5, 1, 5), item('clock', 2), item('triage:bandage', 4), item('iron_nugget', 5, 2, 6), item('leather', 4), item('candle', 4, 1, 2)]))
    table(f'chests/office/{grade}', (2, 3, 1, [item('paper', 14, 2, 8), item('book', 6, 1, 2), item('ink_sac', 4, 1, 2), item('feather', 3), item('glass_bottle', 4), item('cookie', 4, 1, 3)]),
          (1, 1, .3 + .08 * i, [item('redstone', 8, 1, 3 + i), item('copper_ingot', 7, 1, 3), item('gold_nugget', 5, 2, 6), item('clock', 2),
                                item('tfmg:copper_wire', 4, 1, 3), better(None, item('gtceu:resistor', 3, 1, 2), item('gtceu:resistor', 4, 1, 3)),
                                better(None, None, item('gtceu:basic_electronic_circuit', 1))]))
    table(f'chests/medical/{grade}', (1, 2 + i, 1, FIRST_AID), (1, 2, .8, [item('paper', 6, 1, 3), item('glass_bottle', 8, 1, 3), item('string', 6, 1, 3)]),
          (1, 1, .25 + .1 * i, [item('triage:tourniquet', 6), item('triage:burn_salve', 6), item('triage:saline', 5), item('triage:antibiotics', 3), item('triage:forceps', 3),
                                item('triage:thermometer', 3), better(None, item('triage:antivenom', 2), item('triage:morphine', 2)), better(None, item('triage:stethoscope', 2), item('triage:epinephrine', 2))]),
          without=('triage', (1, 1, .4 + .1 * i, [potion('healing', 3), potion('regeneration', 1), item('honey_bottle', 4), item('white_wool', 4, 1, 2)])))
    table(f'chests/police/{grade}', (1, 2, 1, [item('paper', 10, 1, 4), item('string', 5, 1, 2), item('leather', 5, 1, 2), item('bread', 4), item('triage:bandage', 5)]),
          (1, 1 + (i > 0), .5 + .1 * i, [item('gunpowder', 10, 1, 3 + i), item('iron_nugget', 8, 3, 8), item('copper_ingot', 6, 1, 3), worn('iron_sword', 3), worn('shield', 3),
                                         worn('chainmail_chestplate', 2), worn('chainmail_helmet', 3), worn('crossbow', 2), item('arrow', 6, 2, 8), worn('iron_helmet', 2)]))
    table(f'chests/weapon_room/{grade}', (1, 2, 1, [item('paper', 10, 1, 3), item('string', 7, 1, 2), item('leather', 6, 1, 2), item('stick', 6, 1, 3), item('iron_nugget', 6, 2, 6)]),
          (1, 1 + (i > 0), .65 + .1 * i, [item('gunpowder', 10, 2, 4 + i), item('arrow', 10, 3, 10), worn('crossbow', 4), worn('bow', 4), worn('shield', 4), worn('iron_sword', 3), worn('chainmail_chestplate', 3),
                                          worn('chainmail_helmet', 3), worn('iron_helmet', 2), better(None, None, worn('iron_chestplate', 1))]))
    table(f'chests/prepper/{grade}', (1, 3, 1, [item('dried_kelp', 9, 1, 4), item('paper', 6, 1, 3), item('candle', 6, 1, 2), item('string', 5, 1, 3), item('glass_bottle', 6, 1, 2), item('beetroot', 6, 1, 3)]),
          (1, 2, .7, [item('torch', 9, 2, 6), item('arrow', 6, 2, 6), item('triage:bandage', 7, 1, 2), item('gunpowder', 5, 1, 3), item('iron_ingot', 5, 1, 2), item('coal', 6, 1, 4), item('bread', 7, 1, 3),
                      item('compass', 2), item('redstone', 4, 1, 3), worn('bow', 2), worn('iron_helmet', 1)]))
    table(f'chests/vault/{grade}', (1, 3, 1, [item('paper', 14, 1, 5), item('book', 6), item('string', 4, 1, 2), item('glass_bottle', 3)]),
          (1, 2, .7 + .1 * i, [item('gold_nugget', 12, 3, 9), item('gold_ingot', 4, 1, 1 + (i > 0)), item('emerald', 4, 1, 2), item('amethyst_shard', 4, 1, 3), item('clock', 3), item('lapis_lazuli', 4, 1, 4),
                               item('name_tag', 2)]))
    table(f'chests/industrial/{grade}', (2, 3, 1, [item('iron_nugget', 10, 2, 8), item('coal', 8, 1, 4), item('string', 5, 1, 2), item('flint', 5, 1, 2), item('stick', 6, 1, 4), item('clay_ball', 4, 1, 4), item('copper_ingot', 6, 1, 3)]),
          (1, 1 + (i > 0), .5 + .1 * i, [item('iron_ingot', 9, 1, 3 + i), item('create:andesite_alloy', 7, 1, 3 + i), item('create:shaft', 5, 1, 4), item('create:cogwheel', 5, 1, 3), item('redstone', 5, 1, 4),
                                         item('create:iron_sheet', 4, 1, 2), item('create:belt_connector', 2), item('tfmg:screw', 4, 1, 4), item('bucket', 3)]),
          (1, 1, (.05, .14, .24)[i], [item('create:copper_sheet', 6, 1, 3), item('create:zinc_ingot', 5, 1, 3), item('gtceu:bronze_ingot', 5, 1, 3), item('create:brass_ingot', 2, 1, 2),
                                      item('create:electron_tube', 2), item('tfmg:steel_ingot', 1), item('create:wrench', 2)]))
    table(f'chests/civic/{grade}', (2, 3, 1, [item('paper', 12, 1, 6), item('book', 10, 1, 3), item('candle', 5, 1, 3), item('glass_bottle', 5), item('apple', 4), item('ink_sac', 3)]),
          (1, 1, .35, [item('map', 4), item('compass', 3), item('clock', 2), item('iron_ingot', 5, 1, 2), item('triage:bandage', 6, 1, 2), item('torch', 6, 2, 5), item('bell', 1)]))
table('storage/kitchen', (1, 2, 1, FOOD + JUNK[2:3] + [item('bowl', 6, 1, 2), item('rotten_flesh', 8, 1, 2)]))
table('storage/home', (1, 2, 1, JUNK + [item('candle', 4, 1, 2), item('book', 5), worn('leather_boots', 2), item('triage:bandage', 3)]))

if __name__ == '__main__':
    import re
    import zipfile
    known = {'minecraft:' + n.split('/')[-1][:-5] for n in zipfile.ZipFile(str(Path.home() / 'curseforge/minecraft/Install/versions/1.21.1/1.21.1.jar')).namelist() if n.startswith('assets/minecraft/models/item/')}
    for row in Path('tmoa-backups/runtime-lab/kubejs/audit').glob('rows_*.json'):
        known |= set(re.findall(r'[a-z0-9_]+:[a-z0-9_/.]+', row.read_text(encoding='utf-8')))
    used = {n for f in OUT.rglob('*.json') for n in names(json.loads(f.read_text())['pools'])}
    print('tables', len(list(OUT.rglob('*.json'))), 'items', len(used), 'unknown', sorted(used - known))