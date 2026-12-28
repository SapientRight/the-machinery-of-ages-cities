"""Checks what the mod changes in the furniture of Refurbished, with the real classes and without the game.

From the project folder: python -B tmoa-mods/cities/tests/furniture.py
Mixin puts tmoa_cities.furniture.mixins.json into the classes as the game does. An error there would only show as a line in the
log of the game, because these mixins are optional.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import build  # noqa: E402

SERVICES = {'org.spongepowered.asm.service.IMixinService': 'Furniture$Service',
            'org.spongepowered.asm.service.IMixinServiceBootstrap': 'Furniture$Boot',
            'org.spongepowered.asm.service.IGlobalPropertyService': 'Furniture$Properties'}


def main():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for service, name in SERVICES.items():
            (t / 'META-INF/services').mkdir(parents=True, exist_ok=True)
            (t / 'META-INF/services' / service).write_text(name)
        path = ';'.join(p.as_posix() for p in [t, build.current(), *build.classpath()])
        sources = ' '.join(f'"{(HERE / "tests" / n).as_posix()}"' for n in ('Furniture.java', 'FurnitureCase.java'))
        (t / 'compile.args').write_text(f'-proc:none -nowarn -XDignore.symbol.file -encoding UTF-8 -d "{t.as_posix()}" -cp "{path}" {sources}')
        subprocess.run([str(build.JAVAC), f'@{t / "compile.args"}'], check=True)
        (t / 'run.args').write_text(f'-Xmx2G -cp "{path}" Furniture')
        sys.exit(subprocess.run([str(build.JAVAC.with_name('java.exe')), f'@{t / "run.args"}'], cwd=t).returncode)


if __name__ == '__main__':
    main()
