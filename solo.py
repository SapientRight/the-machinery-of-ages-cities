"""Checks the mod without the pack: only NeoForge, the required mods and this one, in a copy of its own.

From the project folder: python -B tmoa-mods/cities/solo.py, then start java with @solo.args from tmoa-backups/cities-solo.
The test world walks through one settlement of each size and rolls every loot table; results are chat lines starting with SOLO.
It also adds a faulty style, which must only be reported in the log, and a spawner that must burn out after one zombie.
"""
from pathlib import Path
import gzip
import json
import shutil

import build
import lab
import labworld

HERE, ROOT = lab.HERE, lab.ROOT
SOLO = ROOT / 'tmoa-backups/cities-solo'
NEEDED = ('create-1', 'create_new_furnitures', 'factory_blocks', 'architectury', 'i_architecture', 'tfmg')
TIERS = ('mega', 'large', 'medium', 'small', 'town', 'village')


def world(save):
    save.mkdir(parents=True)
    labworld.fresh(Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages' / 'saves/Project Machinery/level.dat', save / 'level.dat', 4242)
    r = labworld.Reader(gzip.decompress((save / 'level.dat').read_bytes()))
    r.num('>b')
    r.text()
    root = r.value(10)
    data = {k: v for k, v in root[b'Data'][1].items() if k in (b'WorldGenSettings', b'LevelName', b'allowCommands', b'GameType', b'initialized', b'DataVersion', b'Version', b'version', b'SpawnX', b'SpawnY', b'SpawnZ', b'Difficulty', b'hardcore')}
    data[b'LevelName'] = (8, b'Solo')
    dims = data[b'WorldGenSettings'][1][b'dimensions'][1]
    for name in [n for n in dims if not n.startswith(b'minecraft:')]:
        del dims[name]
    for name, preset in ((b'the_nether', b'nether'),):
        dims[b'minecraft:' + name][1][b'generator'] = (10, {b'type': (8, b'minecraft:noise'), b'settings': (8, b'minecraft:nether'),
                                                           b'biome_source': (10, {b'type': (8, b'minecraft:multi_noise'), b'preset': (8, b'minecraft:nether')})})
    dims[b'minecraft:the_end'][1][b'generator'] = (10, {b'type': (8, b'minecraft:noise'), b'settings': (8, b'minecraft:end'), b'biome_source': (10, {b'type': (8, b'minecraft:the_end')})})
    (save / 'level.dat').write_bytes(gzip.compress(b'\x0a\0\0' + labworld.write(10, {b'Data': (10, data)})))


def pack(save):
    base = save / 'datapacks/solo'
    out = base / 'data/solo/function'
    out.mkdir(parents=True)
    (base / 'pack.mcmeta').write_text(json.dumps({'pack': {'pack_format': 48, 'description': 'solo check'}}))
    tag = base / 'data/minecraft/tags/function'
    tag.mkdir(parents=True)
    (tag / 'load.json').write_text('{"values":["solo:start"]}')
    (out / 'start.mcfunction').write_text('scoreboard objectives add solo dummy\nexecute unless score started solo matches 1 run schedule function solo:loot 200t\nscoreboard players set started solo 1\n')
    broken = base / 'data/solo/cities/style'
    broken.mkdir(parents=True)
    (broken / 'broken.json').write_text('{"tiers": ["village"], "climates": ["*"], "blocks": []}')
    loot = HERE / 'src/main/resources/data/tmoa_cities/loot_table'
    lines = ['gamemode spectator @a']
    for f in sorted(loot.rglob('*.json')):
        name = f.relative_to(loot).as_posix()[:-5]
        lines += ['scoreboard players set n solo 0'] + [f'execute as @p at @s store result score one solo run loot spawn ~ ~ ~ loot tmoa_cities:{name}\nscoreboard players operation n solo += one solo'] * 20
        lines += [f'tellraw @a ["SOLO LOOT {name} ",{{"score":{{"name":"n","objective":"solo"}}}}]']
    (out / 'loot.mcfunction').write_text('\n'.join(lines + ['kill @e[type=item]', f'schedule function solo:go_{TIERS[0]} 20t']) + '\n')
    for tier, after in zip(TIERS, (*TIERS[1:], None)):
        (out / f'go_{tier}.mcfunction').write_text(f'execute as @p at @s run cities tp {tier}\ntellraw @a "SOLO GO {tier}"\nschedule function solo:see_{tier} 300t\n')
        (out / f'see_{tier}.mcfunction').write_text(f'execute as @p at @s run cities here\nexecute as @p run cities stats\ntellraw @a "SOLO SEEN {tier}"\n' + ('schedule function solo:nest 5t\n' if tier == 'mega' else f'schedule function solo:go_{after} 5t\n' if after else 'execute as @p at @s run cities save solo_probe base ~ ~ ~ ~4 ~4 ~4\nreload\nschedule function solo:edited 100t\n'))

    rules = 'custom_spawn_rules:{block_light_limit:{min_inclusive:0,max_inclusive:15},sky_light_limit:{min_inclusive:0,max_inclusive:15}}'
    (out / 'nest.mcfunction').write_text('difficulty hard\ngamemode survival @a\neffect give @a resistance 60 4 true\n'
        f'execute at @p run setblock ~3 ~ ~ spawner{{SpawnData:{{entity:{{id:"minecraft:zombie"}},{rules}}},Delay:40s,MinSpawnDelay:20s,MaxSpawnDelay:40s,SpawnCount:4s,SpawnRange:4s,MaxNearbyEntities:20s,RequiredPlayerRange:32s}}\n'
        'execute at @p run summon marker ~3 ~ ~ {Tags:["nest"]}\nschedule function solo:burnt 160t\n')
    (out / 'burnt.mcfunction').write_text('execute at @e[tag=nest] if block ~ ~ ~ spawner run tellraw @a "SOLO SPAWNER still there"\n'
        'execute at @e[tag=nest] unless block ~ ~ ~ spawner if entity @e[type=zombie,distance=..24] run tellraw @a "SOLO SPAWNER burnt out"\n'
        f'gamemode spectator @a\ndifficulty peaceful\nschedule function solo:go_{TIERS[1]} 5t\n')


def edited(save):
    (save / 'datapacks/solo/data/solo/function/edited.mcfunction').write_text('execute as @p at @s run cities show solo_probe\ntellraw @a "SOLO DONE"\n')


def main():
    folder = SOLO / 'mods'
    folder.mkdir(parents=True, exist_ok=True)
    wanted = [p for p in (Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages/mods').glob('*.jar') if p.name.lower().startswith(NEEDED)] + list((HERE / 'extra-mods').glob('*.jar')) + [build.current()]
    for old in folder.glob('*.jar'):
        old.unlink()
    for p in wanted:
        shutil.copy2(p, folder)
    save = SOLO / 'saves/Solo'
    if save.exists():
        shutil.rmtree(save)
    world(save)
    pack(save)
    edited(save)
    (SOLO / 'config').mkdir(exist_ok=True)
    (SOLO / 'config/tmoa_cities-common.toml').write_text('[danger]\nspawnerCharges = 1\n')
    (SOLO / 'options.txt').write_text('soundCategory_master:0.0\npauseOnLostFocus:false\nmaxFps:120\nonboardAccessibility:false\nskipMultiplayerWarning:true\ntutorialStep:none\n')
    (SOLO / 'solo.args').write_text(lab.arguments('Solo').replace(lab.LAB.as_posix(), SOLO.as_posix()).replace('-Xmx6G', '-Xmx3G'))
    print(sorted(p.name for p in folder.glob('*.jar')))


if __name__ == '__main__':
    main()
