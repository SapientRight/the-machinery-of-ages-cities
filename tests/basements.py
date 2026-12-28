"""Compares settlements with and without basements. No game needed. From the project folder:
python -B tmoa-mods/cities/tests/basements.py [seeds]
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
JAVA = Path('C:/Program Files/Java/jdk-21.0.12.1/bin')
GSON = Path.home() / 'curseforge/minecraft/Install/libraries/com/google/code/gson/gson/2.10.1/gson-2.10.1.jar'

with tempfile.TemporaryDirectory() as out:
    sources = [str(p) for p in (HERE / 'src/main/java/dev/tmoa/cities/core').rglob('*.java')]
    sources += [str(HERE / 'tools' / f'{n}.java') for n in ('Data', 'City', 'Iso')] + [str(HERE / 'tests/Basements.java')]
    subprocess.run([JAVA / 'javac.exe', '-nowarn', '-encoding', 'UTF-8', '-d', out, '-cp', GSON, *sources], check=True)
    sys.exit(subprocess.run([JAVA / 'java.exe', '-Xmx3G', '-Djava.awt.headless=true', '-cp', f'{out}{os.pathsep}{GSON}', 'Basements',
                             str(HERE / 'src/main/resources/data/tmoa_cities'), *sys.argv[1:]]).returncode)
