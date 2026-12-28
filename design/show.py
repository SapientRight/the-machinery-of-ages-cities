"""Pictures of buildings without the game. From the project folder:
python -B tmoa-mods/cities/design/show.py out.png building_a building_b
Each caller gets its own class folder, so several can run at once.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
JAVA = Path('C:/Program Files/Java/jdk-21.0.12.1/bin')
GSON = Path.home() / 'curseforge/minecraft/Install/libraries/com/google/code/gson/gson/2.10.1/gson-2.10.1.jar'


def run(main, args, memory='2G'):
    with tempfile.TemporaryDirectory() as out:
        sources = [str(p) for p in (HERE / 'src/main/java/dev/tmoa/cities/core').glob('*.java')]
        if main == 'Show':
            tools = [HERE / 'tools' / f'{n}.java' for n in ('Iso', 'Data', 'Show')]
        else:
            tools = list((HERE / 'tools').glob('*.java'))
        subprocess.run([JAVA / 'javac.exe', '-nowarn', '-encoding', 'UTF-8', '-d', out, '-cp', GSON, *sources, *tools], check=True)
        return subprocess.run([JAVA / 'java.exe', f'-Xmx{memory}', '-Djava.awt.headless=true', '-cp', f'{out}{os.pathsep}{GSON}', main, *args],
                              cwd=ROOT).returncode


if __name__ == '__main__':
    sys.exit(run('Show', sys.argv[1:]))
