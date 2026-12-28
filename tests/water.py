"""Checks which cities have water: how many, that dry ones have none of it, and that the others did not change. No game needed.
From the project folder: python -B tmoa-mods/cities/tests/water.py [seeds]
"""
import os
import subprocess
import sys
import tempfile

from same_world import GSON, HERE, JAVA

with tempfile.TemporaryDirectory() as out:
    sources = [str(p) for p in (HERE / 'src/main/java/dev/tmoa/cities/core').glob('*.java')]
    sources += [str(HERE / 'tools' / f'{n}.java') for n in ('Data', 'City', 'Iso')] + [str(HERE / 'tests/Water.java')]
    if subprocess.run([JAVA / 'javac.exe', '-nowarn', '-encoding', 'UTF-8', '-d', out, '-cp', GSON, *sources]).returncode:
        sys.exit('does not compile')
    sys.exit(subprocess.run([JAVA / 'java.exe', '-Xmx3G', '-Djava.awt.headless=true', '-cp', f'{out}{os.pathsep}{GSON}', 'Water',
                             str(HERE / 'src/main/resources/data/tmoa_cities'), *sys.argv[1:]]).returncode)
