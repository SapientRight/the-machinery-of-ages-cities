"""Plays the whole way of a player in the real game: own building, swap, own city, travel, restore, restart, second world.

From the project folder: python -B tmoa-mods/cities/tests/play.py prepare
prepares tmoa-backups/cities-solo with only the required mods, two fresh worlds and the script player (tests/probe). Then
python -B tmoa-mods/cities/tests/play.py run <script>
starts the game with one of tests/probe/*.txt, waits until it closes itself and prints what the script player noted.
It opens a game window, so ask first when somebody uses the computer.

With "hidden" at the end the window opens on a desktop of its own, where nobody sees it.
With "pack" at the end both work on tmoa-backups/city-lab instead, a copy of the whole modpack.
"""
import contextlib
import gzip
import json
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import lab  # noqa: E402
import labworld  # noqa: E402
import solo  # noqa: E402
sys.path.insert(0, str(HERE / 'tests'))
import schematics  # noqa: E402

sys.path.insert(0, str(HERE.parents[1] / 'tmoa-tests'))
import hidden  # noqa: E402

PROBE = HERE / 'tests/probe'
PACK = 'pack' in sys.argv
GAME = lab.LAB if PACK else solo.SOLO
LIMIT = 1800 if PACK else 600
SOURCE = Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages/saves/Project Machinery/level.dat'
TOML = '''modLoader="javafml"
loaderVersion="[4,)"
license="Test only"
[[mods]]
modId="tmoa_probe"
version="1"
displayName="Script player for tests"
'''


def script_player(to):
    out = GAME / 'probe-classes'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    path = ';'.join(j.as_posix() for j in build.classpath())
    args = out.parent / 'probe.args'
    args.write_text(f'-proc:none -nowarn --release 21 -encoding UTF-8 -d "{out.as_posix()}" -cp "{path}" "{(PROBE / "Probe.java").as_posix()}"', encoding='utf-8')
    subprocess.run([str(build.JAVAC), f'@{args}'], check=True)
    with zipfile.ZipFile(to, 'w') as z:
        z.writestr('META-INF/neoforge.mods.toml', TOML)
        for p in out.rglob('*.class'):
            z.write(p, p.relative_to(out).as_posix())


def prepare():
    if PACK:
        # The mods stay as they are there; only ours is exchanged.
        for old in (GAME / 'mods').glob('tmoa_cities-*.jar'):
            old.unlink()
        shutil.copy2(build.current(), GAME / 'mods')
        (GAME / 'cities.args').write_text(lab.arguments('CityPlay'))
    else:
        solo.main()
    shutil.rmtree(GAME / 'config/tmoa_cities', ignore_errors=True)
    (GAME / 'config/tmoa_cities-common.toml').unlink(missing_ok=True)
    for name in ('CityPlay', 'Second') if PACK else ('Solo', 'Second'):
        save = GAME / 'saves' / name
        shutil.rmtree(save, ignore_errors=True)
        if PACK:
            save.mkdir(parents=True)
            labworld.fresh(SOURCE, save / 'level.dat', 4242)
        else:
            solo.world(save)
    if not PACK:
        shutil.rmtree(GAME / 'screenshots', ignore_errors=True)
    print('ready', GAME)


@contextlib.contextmanager
def alone():
    """The script player goes in for one run only, and scripts of other tests in the pack copy, which may close the game, go aside."""
    aside, moved = GAME / 'kubejs-aside', []
    script_player(GAME / 'mods/tmoa_probe.jar')
    try:
        for name in ('server_scripts/items_probe.js', 'client_scripts/vulnus_probe_client.js') if PACK else ():
            if (GAME / 'kubejs' / name).exists():
                aside.mkdir(exist_ok=True)
                shutil.move(GAME / 'kubejs' / name, aside / Path(name).name)
                moved.append(name)
        yield
    finally:
        for name in moved:
            shutil.move(aside / Path(name).name, GAME / 'kubejs' / name)
        shutil.rmtree(aside, ignore_errors=True)
        (GAME / 'mods/tmoa_probe.jar').unlink(missing_ok=True)
        (GAME / 'probe.txt').unlink(missing_ok=True)


def structure(block, size=5):
    """A floor of one block as a structure file."""
    cells = [(10, {b'pos': (9, (3, [x, 0, z])), b'state': (3, 0)}) for x in range(size) for z in range(size)]
    root = {b'size': (9, (3, [size, 3, size])), b'palette': (9, (10, [{b'Name': (8, block.encode())}])),
            b'blocks': (9, (10, [c[1] for c in cells])), b'entities': (9, (10, [])), b'DataVersion': (3, 3955)}
    return gzip.compress(b'\x0a\0\0' + labworld.write(10, root))


def gifts():
    """What other people send: a collection with a city, one with a building of a missing mod, one packed the wrong way, one file."""
    folder = GAME / 'config/tmoa_cities'
    data = folder / 'gift_pack/data/tmoa_cities'
    (data / 'cities/style').mkdir(parents=True, exist_ok=True)
    (data / 'cities/building').mkdir(exist_ok=True)
    (data / 'structure/strange').mkdir(parents=True, exist_ok=True)
    style = json.loads((HERE / 'src/main/resources/data/tmoa_cities/cities/style/town_savanna.json').read_text(encoding='utf-8'))
    (data / 'cities/style/gift_town.json').write_text(json.dumps(style | {'copy_of': 'town_savanna'}))
    (data / 'cities/building/strange.json').write_text(json.dumps({'parts': {'base': 'tmoa_cities:strange/base'}, 'weight': 10}))
    (data / 'structure/strange/base.nbt').write_bytes(structure('nomod:marble'))
    (folder / 'wrapped/inside/data').mkdir(parents=True, exist_ok=True)
    (folder / 'import/gift.nbt').write_bytes(structure('minecraft:oak_planks'))


def schematic():
    """A house of several storeys, once in our folder and once where WorldEdit keeps its files."""
    for to, version in ((GAME / 'config/tmoa_cities/import/house2.schem', 2), (GAME / 'config/worldedit/schematics/towns/house3.schem', 3)):
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(gzip.compress(schematics.sponge(version)))


def old():
    """Designs, swaps and cities that were made with an older version."""
    shutil.copytree(HERE / 'tests/old_designs/data', GAME / 'config/tmoa_cities/my_designs/data', dirs_exist_ok=True)


def busy():
    """Another game on this computer would not leave enough memory for this one."""
    done = subprocess.run(['tasklist', '/fo', 'csv', '/nh'], capture_output=True, text=True)
    return [row for row in done.stdout.splitlines() if re.match(r'"javaw?\.exe"', row)]


def watch(game, log, start, script):
    """Waits for the end of the game and says why it must be stopped before, so that a stuck test costs little time."""
    size, moved = 0, time.time()
    while True:
        try:
            game.wait(5)
            return None
        except subprocess.TimeoutExpired:
            pass
        lines = [s for s in log.read_text(encoding='utf-8', errors='replace').splitlines() if ' PROBE ' in s] if log.exists() else []
        failed = [s.split(' PROBE ', 1)[1] for s in lines if ' PROBE FAILED' in s]
        if len(lines) != size:
            size, moved = len(lines), time.time()
        # Behind a button or a screen that does not come, all that follows fails as well.
        stuck = [s for s in failed if any(w in s for w in ('button', 'no row', 'waiting for screen'))]
        if stuck or len(failed) >= 3:
            return (stuck or failed)[-1]
        # The game loads before the first line; the count of all places works for long without a word.
        quiet = 900 if script == 'sites' else 180 if len(lines) > 1 else 540
        if time.time() - moved > quiet:
            return f'nothing new for {quiet} s'
        if time.time() - start > LIMIT:
            return f'over {LIMIT} s'


def run(script):
    if busy():
        sys.exit(f'java is running already: {busy()}')
    shutil.copy2(PROBE / f'{script}.txt', GAME / 'probe.txt')
    if script == 'second':
        gifts()
    if script == 'worldedit':
        schematic()
    if script == 'old':
        old()
    log = GAME / 'logs/latest.log'
    log.unlink(missing_ok=True)
    start = time.time()
    with alone(), open(GAME / 'cities_out.txt', 'w') as out:
        args = [lab.JAVA, '@cities.args' if PACK else '@solo.args']
        game = hidden.Popen(args, GAME, GAME / 'cities_hidden.txt') if 'hidden' in sys.argv else subprocess.Popen(args, cwd=GAME, stdout=out, stderr=subprocess.STDOUT)
        why = watch(game, log, start, script)
        if why:
            game.kill()
            game.wait(60)
            print(f'TIMED OUT, stopped: {why}')
    print(f'{time.time() - start:.0f} s, exit {game.returncode}')
    text = log.read_text(encoding='utf-8', errors='replace') if log.exists() else ''
    for line in text.splitlines():
        if ' PROBE ' in line or 'City data:' in line or ('tmoa' in line.lower() and ('/ERROR' in line or 'Exception' in line)):
            print(re.sub(r'^\[[^\]]*\] \[[^\]]*\] (\[[^\]]*\]: )?', '', line))
    for crash in (GAME / 'crash-reports').glob('*.txt'):
        if crash.stat().st_mtime > start:
            print('CRASH', crash.name, '\n'.join(crash.read_text(encoding='utf-8', errors='replace').splitlines()[5:20]))


if __name__ == '__main__':
    prepare() if sys.argv[1] == 'prepare' else run(sys.argv[2])
