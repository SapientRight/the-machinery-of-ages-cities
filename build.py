"""Builds the Cities mod without Gradle or downloads.

Usage, from the project folder: python tmoa-mods/cities/build.py
Writes tmoa-mods/cities/build/tmoa_cities-<version>.jar and installs nothing.
"""
import gzip
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

INSTALL = Path.home() / 'curseforge/minecraft/Install'
LOADER = 'neoforge-21.1.268'
JAVAC = Path('C:/Program Files/Java/jdk-21.0.12.1/bin/javac.exe')

def classpath():
    install = INSTALL / 'libraries'
    base = install / f'net/neoforged/neoforge/21.1.268/{LOADER}'
    jars = [Path(f'{base}-client.jar'), Path(f'{base}-universal.jar'),
            install / 'net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-srg.jar']
    for name in (LOADER, '1.21.1'):
        data = json.loads((INSTALL / f'versions/{name}/{name}.json').read_text(encoding='utf-8'))
        jars += [install / row['downloads']['artifact']['path'] for row in data['libraries']]
    jars += sorted((HERE / 'extra-mods').glob('*.jar'))
    return [j for j in dict.fromkeys(jars) if j.exists()]


def check_loot(data):
    """Every chest must point to a loot table that exists, or it is silently empty in the game."""
    for path in (data / 'cities/building').rglob('*.json'):
        info = json.loads(path.read_text(encoding='utf-8'))
        kinds = {info.get('loot', info.get('category', 'residential'))}
        for part in (data / 'structure' / path.stem).glob('*.nbt'):  # containers with a kind of their own
            kinds |= {k.decode() for k in re.findall(rb'"loot: ?([a-z0-9_]+)"', gzip.decompress(part.read_bytes()))}
        for kind in kinds:
            missing = [g for g in ('rural', 'city', 'metro') if not (data / f'loot_table/chests/{kind}/{g}.json').exists()]
            if missing:
                raise SystemExit(f'{path.name}: no loot table for {kind} {missing}')


def current():
    """The jar of the version these sources have; jars of other versions may lie beside it."""
    toml = HERE / 'src/main/resources/META-INF/neoforge.mods.toml'
    return HERE / 'build' / f'tmoa_cities-{re.search(r"^version=.(.+).$", toml.read_text(encoding="utf-8"), re.M)[1]}.jar'


def main():
    source, build = HERE / 'src/main', HERE / 'build'
    check_loot(source / 'resources/data/tmoa_cities')
    classes = build / 'classes'
    shutil.rmtree(classes, ignore_errors=True)  # jars of other versions stay
    classes.mkdir(parents=True)
    quote = lambda p: '"' + Path(p).as_posix() + '"'
    lines = ['-proc:none', '--release 21', '-encoding UTF-8', '-Xlint:deprecation', '-d ' + quote(classes),
             '-cp "' + ';'.join(j.as_posix() for j in classpath()) + '"']
    lines += [quote(p) for p in sorted((source / 'java').rglob('*.java'))]
    (build / 'javac.args').write_text('\n'.join(lines), encoding='utf-8')
    subprocess.run([str(JAVAC), f'@{build / "javac.args"}'], check=True)
    resources = source / 'resources'
    jar = current()
    with zipfile.ZipFile(jar, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('META-INF/MANIFEST.MF', 'Manifest-Version: 1.0\r\n\r\n')
        for root in (classes, resources):
            for p in sorted(root.rglob('*')):
                if p.is_file():
                    z.write(p, p.relative_to(root).as_posix())
    print(jar, jar.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
