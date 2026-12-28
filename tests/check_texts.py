"""Checks the words of the mod: every key the code uses exists in English, Turkish and Russian, with the same gaps.

From the project folder: python -B tmoa-mods/cities/tests/check_texts.py [--list]
"""
import json
import re
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parents[1]
LANG = MOD / 'src/main/resources/assets/tmoa_cities/lang'
MESSAGE, SCREEN, CONFIG = 'message.tmoa_cities.', 'screen.tmoa_cities.', 'tmoa_cities.configuration.'
# Keys that the code puts together from parts.
BUILT = [MESSAGE + k for k in (
    *(f'help.{i}' for i in range(1, 17)), 'help.title', 'label.front', 'label.floor', 'label.base', 'label.ground', 'label.roof', 'label.basement',
    'label.deeper', 'basement_closed', 'basement_blocked', 'deeper_closed', 'deeper_blocked', 'with_basement', 'with_basements', 'with_shops', 'ground_heights',
    *(f'rarity.{r}' for r in ('common', 'normal', 'rare', 'very_rare', 'never')), 'alone_set', 'alone_never', 'button.alone', 'outside_plot',
    *(f'side.{s}' for s in ('auto', 'north', 'east', 'south', 'west')), 'only_missing', 'nothing_inside', 'abandoned', 'inhabited',
    *(f'done.{k}{w}' for k in ('instead_of', 'like', 'remove') for w in ('', '_in')), *(f'change.{k}' for k in ('instead_of', 'like', 'remove')),
    'too_large_in', 'still_needed_in', 'fits_nowhere', 'still_needed', 'site_at', 'trial_at', 'problem', 'building', 'stands_nowhere', 'none_found', 'none_new')]


def named():
    """Sizes, categories and public services of our own data."""
    data = MOD / 'src/main/resources/data/tmoa_cities/cities'
    keys = {'size.tmoa_cities.' + p.stem for p in (data / 'tier').glob('*.json')}
    for path in (data / 'building').rglob('*.json'):
        building = json.loads(path.read_text(encoding='utf-8'))
        keys |= {'kind.tmoa_cities.' + building[k] for k in ('category', 'role') if building.get(k)}
    return keys


def used():
    keys = set(BUILT) | named() | {SCREEN + 'field.size.tooltip', SCREEN + 'field.front', SCREEN + 'field.deeper'}
    for path in (MOD / 'src/main/java').rglob('*.java'):
        text = path.read_text(encoding='utf-8')
        for call in ('Texts.of', 'Reply.say', 'Reply.fail', 'Reply.button'):
            keys |= {MESSAGE + k for k in re.findall(re.escape(call) + r'\((?:c, )?"([a-z_.0-9]+)"', text)}
        if path.name == 'Reply.java':
            keys |= {MESSAGE + k for k in re.findall(r'(?:fail\(c, |button\()"([a-z_.0-9]+)"', text)}
        keys |= {MESSAGE + k for k in re.findall(r'(?:DesignException\(|, )"([a-z_]+)"', text) if re.search(rf'(?:DesignException\(|check\([^;]*?, )"{k}"', text)}
        keys |= {MESSAGE + k for k in re.findall(r'new Problem\([^;"]*(?:"[a-z/]+" \+ [^,]+, )?"([a-z_]+)"', text)}
        keys |= {'message.tmoa_cities.' + k for k in re.findall(r'translatable\("message\.tmoa_cities\.([a-z_]+)"', text)}
        if path.parent.name == 'client':
            keys |= {SCREEN + k for k in re.findall(r'words\("([a-z_.]+)"', text) if not k.endswith('.')}
            for k in re.findall(r' button\((?:[a-zA-Z]+ \? )?"([a-z_]+)"(?: : "([a-z_]+)")?', text) + re.findall(r'\(button\("([a-z_]+)"()', text):
                keys |= {SCREEN + f'button.{name}{end}' for name in k if name for end in ('', '.tooltip')}
            keys |= {SCREEN + 'field.' + k for k in re.findall(r'Field\.(?:text|choice|question)\("([a-z_]+)"', text)}
            keys |= {SCREEN + 'sure.' + k for k in re.findall(r'sure\("([a-z_]+)"', text)}
            keys |= {SCREEN + 'pick.' + k for k in re.findall(r'choose\("([a-z_]+)"', text)}
            for names in re.findall(r'names = List\.of\(([^)]*)\)', text):
                keys |= {SCREEN + 'field.' + k for k in re.findall(r'"([a-z_]+)"', names)}
        if path.name == 'CitiesConfig.java':
            names = re.findall(r'\.(?:define|defineInRange|defineListAllowEmpty|push)\("([A-Za-z]+)"', text)
            names += re.findall(r'"([a-z]+)"', re.search(r'size : List\.of\(([^)]*)\)', text)[1])
            keys |= {CONFIG + n + end for n in names for end in ('', '.tooltip')} | {CONFIG + 'title'}
    arguments = {'size', 'avenue', 'blocks', 'radius', 'roof', 'street', 'weight', 'road_width', 'floor_', 'ground_', 'basement', 'water_chance', 'river_length', 'basement_wear', 'belt', 'water',
                 'every', 'high'}
    return {k for k in keys if not k.endswith('.') and k.removeprefix(MESSAGE) not in arguments}


def main():
    keys = used()
    if '--list' in sys.argv:
        print('\n'.join(sorted(keys)))
        return
    words = {name: json.loads((LANG / f'{name}.json').read_text(encoding='utf-8')) for name in ('en_us', 'tr_tr', 'ru_ru')}
    wrong = [f'{name}: no {key}' for name, table in words.items() for key in sorted(keys - table.keys())]
    wrong += [f'{name}: {key} is used nowhere' for name, table in words.items() for key in sorted(table.keys() - keys) if not key.startswith(CONFIG)]
    gaps = lambda text: sorted(re.findall(r'%\d+\$s|%s', text))
    for key, text in words['en_us'].items():
        wrong += [f'{name}: other gaps in {key}' for name in ('tr_tr', 'ru_ru') if key in words[name] and gaps(words[name][key]) != gaps(text)]
        wrong += [f'{name}: stray % in {key}' for name in words if re.search(r'%(?!s|\d+\$s)', words[name].get(key, '').replace('%%', ''))]
    print('\n'.join(wrong) or f'{len(keys)} texts, all there in three languages')
    sys.exit(bool(wrong))


if __name__ == '__main__':
    main()
