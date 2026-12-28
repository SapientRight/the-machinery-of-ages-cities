"""Prepares a separate test copy of the pack with the cities module. The real pack is only read.

From the project folder: python -B tmoa-mods/cities/lab.py [--probe]
--probe adds the automatic test world and scripts; without it the copy is ready to be played.
"""
import build
import json
import os
import re
import shutil
import sys
from pathlib import Path

import labworld

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAB = ROOT / 'tmoa-backups/city-lab'
INSTALL = Path.home() / 'curseforge/minecraft/Install'
JAVA = 'C:/Program Files/Java/jdk-21.0.12.1/bin/java.exe'
LOADER = 'neoforge-21.1.268'


def mods():
    folder = LAB / 'mods'
    folder.mkdir(parents=True, exist_ok=True)
    wanted = [p for p in (Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages/mods').glob('*.jar') if not p.name.startswith(('CrashAssistant', 'tmoa_cities'))]
    wanted += list((HERE / 'extra-mods').glob('*.jar')) + [build.current()]
    names = {p.name for p in wanted}
    for old in folder.glob('*.jar'):
        if old.name not in names:
            old.unlink()
    for p in wanted:
        to = folder / p.name
        if not to.exists() or to.stat().st_size != p.stat().st_size or p.name.startswith('tmoa_'):
            shutil.copy2(p, to)


def arguments(world):
    libs, cp = INSTALL / 'libraries', {}
    for name in (LOADER, '1.21.1'):
        data = json.loads((INSTALL / f'versions/{name}/{name}.json').read_text(encoding='utf-8'))
        if name == LOADER:
            loader = data
        for row in data['libraries']:
            path = libs / row['downloads']['artifact']['path']
            if path.exists() and not ('natives-' in path.name and not path.name.endswith('natives-windows.jar')):
                parts = row['name'].split(':')
                cp.setdefault(tuple(parts[:2] + parts[3:]), path.as_posix())
    paths = ';'.join([*cp.values(), (INSTALL / f'versions/{LOADER}/{LOADER}.jar').as_posix()])
    args = ['-Xmx6G', '-Xms1G', '-XX:+UseG1GC', *loader['arguments']['jvm'], '-cp', paths, loader['mainClass'], '--username', 'CityTester',
            '--version', LOADER, '--gameDir', LAB.as_posix(), '--assetsDir', (INSTALL / 'assets').as_posix(), '--assetIndex', '17',
            '--uuid', '38686a9c27754dc5af4f000000000002', '--accessToken', '0', '--userType', 'legacy', '--versionType', 'release',
            '--width', '1280', '--height', '720', *(['--quickPlaySingleplayer', world] if world else []), *loader['arguments']['game']]
    fill = lambda a: a.replace('${library_directory}', libs.as_posix()).replace('${version_name}', LOADER).replace('${classpath_separator}', ';')
    return '\n'.join(f'"{fill(a)}"' for a in args)


def main():
    first = not LAB.exists()
    mods()
    skip = shutil.ignore_patterns('engineering', 'audit', 'exported', 'CrashAssistant*')
    for name in ('kubejs', 'config', 'defaultconfigs', 'tacz', 'resourcepacks'):
        if (Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages' / name).exists() and (first or name == 'kubejs'):
            shutil.copytree(Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages' / name, LAB / name, dirs_exist_ok=True, ignore=skip)
    if first and (Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages' / 'options.txt').exists():
        shutil.copy2(Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages' / 'options.txt', LAB)
    (LAB / 'play.args').write_text(arguments('City Lab'))
    (LAB / 'Play City Lab.bat').write_text(f'@echo off\ncd /d "%~dp0"\nstart "" "{JAVA.replace("java.exe", "javaw.exe")}" @play.args\n')
    probes = {'server_scripts/city_probe.js', 'server_scripts/city_check.js', 'server_scripts/city_save.js', 'client_scripts/city_probe_client.js'}
    for p in probes:
        (LAB / 'kubejs' / p).unlink(missing_ok=True)
    own = LAB / 'saves/City Lab'
    if not own.exists():
        own.mkdir(parents=True)
        labworld.fresh(Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages' / 'saves/Project Machinery/level.dat', own / 'level.dat', 4242)
    shutil.rmtree(LAB / 'kubejs/data/cityprobe', ignore_errors=True)
    quiet = '--probe' in sys.argv
    options = LAB / 'options.txt'
    options.write_text(re.sub(r'soundCategory_master:[\d.]+', f'soundCategory_master:{0.0 if quiet else 0.8}', options.read_text(encoding='utf-8')), encoding='utf-8')
    if quiet:
        for p in probes:
            shutil.copy2(HERE / 'tools' / Path(p).name, LAB / 'kubejs' / p)
        save = LAB / 'saves/CityTest'
        if save.exists():
            shutil.rmtree(save)
        save.mkdir(parents=True)
        labworld.fresh(Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages' / 'saves/Project Machinery/level.dat', save / 'level.dat', 4242)
        (LAB / 'audit.args').write_text(arguments('CityTest'))
    print(LAB, len(list((LAB / 'mods').glob('*.jar'))), 'mods')


if __name__ == '__main__':
    main()