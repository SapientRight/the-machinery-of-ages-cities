"""Proves that a changed version of the mod still makes the same world. No game needed.

world-1.1.1.txt is the world of 1.1.1 to 1.2.0: settlements begun then must stay as they are, so the check runs as if every
settlement had been begun with 1.2.0. tests/old_looks holds the parts whose blocks were changed on purpose since then. Other references are compared with what a new world gets.

From the project folder:
python -B tmoa-mods/cities/tests/same_world.py write <mod folder> <out.txt> [first seed] [seeds]
python -B tmoa-mods/cities/tests/same_world.py check <reference.txt> [first seed] [seeds]

"write" stores the checksums of any version, "check" compares the current sources with such a file.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
JAVA = Path('C:/Program Files/Java/jdk-21.0.12.1/bin')
GSON = Path.home() / 'curseforge/minecraft/Install/libraries/com/google/code/gson/gson/2.10.1/gson-2.10.1.jar'


def fingerprint(mod, first, seeds, *version):
    with tempfile.TemporaryDirectory() as out:
        sources = [str(p) for p in (mod / 'src/main/java/dev/tmoa/cities/core').rglob('*.java')]
        sources += [str(HERE / 'tools' / f'{n}.java') for n in ('Data', 'City', 'Iso')] + [str(HERE / 'tests/Fingerprint.java')]
        subprocess.run([JAVA / 'javac.exe', '-nowarn', '-encoding', 'UTF-8', '-d', out, '-cp', GSON, *sources]).returncode and sys.exit('does not compile')
        done = subprocess.run([JAVA / 'java.exe', '-Xmx3G', '-Djava.awt.headless=true', '-cp', f'{out}{os.pathsep}{GSON}', 'Fingerprint',
                               str(mod / 'src/main/resources/data/tmoa_cities'), first, seeds, *version], check=True, capture_output=True, text=True)
    print(done.stderr.strip())
    return done.stdout


def main():
    mode, rest = sys.argv[1], sys.argv[2:]
    if mode == 'write':
        text = fingerprint(Path(rest[0]).resolve(), *(rest[2:] or ['1', '6']))
        Path(rest[1]).write_text(text, encoding='utf-8')
        print(text)
        return
    old, new = Path(rest[0]).read_text(encoding='utf-8').splitlines(), fingerprint(HERE, *(rest[1:] or ['1', '6']), *(['1.2.0', str(HERE / 'tests/old_looks')] if '1.1.1' in rest[0] else [])).splitlines()
    # The first line counts all designs, new ones included.
    different = [(a, b) for a, b in list(zip(old, new))[1:] if a != b]
    for a, b in different:
        print('OLD', a, '\nNEW', b)
    if different or len(old) != len(new):
        raise SystemExit(f'DIFFERENT WORLD: {len(different)} of {len(old)} lines')
    print(f'same world: all {len(old)} checksums are equal')


if __name__ == '__main__':
    main()
