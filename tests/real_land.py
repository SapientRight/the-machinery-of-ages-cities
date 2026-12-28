"""Counts how many squares find a site for beaches, small and large places and airports on the real land of Minecraft. No game is started.
Terrain mods such as Tectonic are not part of it: for those play "run sites" in the test copy.
From the project folder, after build.py: python -B tmoa-mods/cities/tests/real_land.py [seconds for each count] [seeds]
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from same_world import HERE

sys.path.insert(0, str(HERE))
import build  # noqa: E402

with tempfile.TemporaryDirectory() as out:
    out = Path(out)
    # The jar of the game comes last: only its data is wanted, its classes have other names.
    path = ';'.join(j.as_posix() for j in [build.current(), *build.classpath(), build.INSTALL / 'versions/1.21.1/1.21.1.jar'])
    sources = ' '.join(f'"{p.as_posix()}"' for p in [*(HERE / 'tools' / f'{n}.java' for n in ('Data', 'City', 'Iso')), HERE / 'tests/RealLand.java'])
    (out / 'compile.args').write_text(f'-proc:none -nowarn -encoding UTF-8 -d "{out.as_posix()}" -cp "{path}" {sources}')
    if subprocess.run([str(build.JAVAC), f'@{out / "compile.args"}']).returncode:
        sys.exit('does not compile')
    data = (HERE / 'src/main/resources/data/tmoa_cities').as_posix()
    (out / 'run.args').write_text(f'-Xmx3G -Djava.awt.headless=true -cp "{out.as_posix()};{path}" RealLand "{data}" {" ".join(sys.argv[1:])}')
    sys.exit(subprocess.run([str(build.JAVAC.with_name('java.exe')), f'@{out / "run.args"}']).returncode)
