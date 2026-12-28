"""Runs Rules.java: swaps, additions, removals, own cities and settings, without the game.

From the project folder: python -B tmoa-mods/cities/tests/rules.py
With "shapes <data folder>" it lists the size of every building instead; tests/shapes-1.3.0.txt was made that way.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from same_world import GSON, HERE, JAVA


def main():
    data = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / 'src/main/resources/data/tmoa_cities'
    with tempfile.TemporaryDirectory() as out:
        sources = [str(p) for p in (HERE / 'src/main/java/dev/tmoa/cities/core').glob('*.java')]
        sources += [str(HERE / 'tools' / f'{n}.java') for n in ('Data', 'City', 'Iso')] + [str(HERE / 'tests/Rules.java')]
        if subprocess.run([JAVA / 'javac.exe', '-nowarn', '-encoding', 'UTF-8', '-d', out, '-cp', GSON, *sources]).returncode:
            sys.exit('does not compile')
        return subprocess.run([JAVA / 'java.exe', '-Xmx3G', '-Djava.awt.headless=true', '-cp', f'{out}{os.pathsep}{GSON}', 'Rules',
                               str(data), str(HERE / 'tests'), *(['shapes'] if len(sys.argv) > 1 else [])]).returncode


if __name__ == '__main__':
    sys.exit(main())
