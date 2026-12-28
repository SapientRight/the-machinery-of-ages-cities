"""Builds the 3D model page of all buildings and one example of every city type. Starts no game.

From the project folder: python -B tmoa-mods/cities/tools/maket/maket.py [--buildings] [--jar FILE]
--buildings leaves the cities out, which is quicker. --jar takes the generator from a built jar instead of the sources, for the time
in which the sources do not compile. Writes 'Sehir Maketi/' in the project folder; open Maket.html there.
The page holds textures of the game and of other mods, so it is only for looking at home, never to be published.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1]
OUT = MOD.parents[1] / 'Sehir Maketi'
JAVA = Path('C:/Program Files/Java/jdk-21.0.12.1/bin')
GSON = Path.home() / 'curseforge/minecraft/Install/libraries/com/google/code/gson/gson/2.10.1/gson-2.10.1.jar'


def main():
    jar = Path(sys.argv[sys.argv.index('--jar') + 1]).resolve() if '--jar' in sys.argv else None
    cities = '--buildings' not in sys.argv
    data = OUT / 'veri'
    page = OUT / 'Maket.html'
    with tempfile.TemporaryDirectory() as tmp:
        sources = [] if jar else [str(p) for p in (MOD / 'src/main/java/dev/tmoa/cities/core').glob('*.java')]
        sources += [str(MOD / f'tools/{n}.java') for n in ('Data', 'City', 'Iso')] + [str(HERE / 'Maket.java')]
        path = os.pathsep.join(str(p) for p in (GSON, jar) if p)
        if subprocess.run([JAVA / 'javac.exe', '-nowarn', '-encoding', 'UTF-8', '-d', tmp, '-cp', path, *sources]).returncode:
            sys.exit('does not compile')
        subprocess.run([JAVA / 'java.exe', '-Xmx3G', '-Djava.awt.headless=true', '-cp', f'{tmp}{os.pathsep}{path}', 'Maket',
                        str(MOD / 'src/main/resources/data/tmoa_cities'), str(data), *(['cities'] if cities else [])],
                       check=True, cwd=MOD.parents[1])
    found = json.loads((data / 'maket.json').read_text(encoding='utf-8'))
    (data / 'maket.json').unlink()
    html = (HERE / 'maket.html').read_text(encoding='utf-8')
    # City files of an earlier run that the page no longer asks for.
    if cities:
        for old in set(data.glob('sehir_*.js')) - {data / c['file'] for c in found['cities']}:
            old.unlink()
    page.write_text(html.replace('/*DATA*/null', json.dumps(found, separators=(',', ':'))), encoding='utf-8')
    print(page, page.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
