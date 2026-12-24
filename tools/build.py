#!/usr/bin/env python3
"""Puts the files in src/ together into one index.html. Needs only Python 3.

    python3 tools/build.py              writes index.html
    python3 tools/build.py other.html   writes somewhere else

The lists below are the load order. It matters: every file shares one script scope, so
code that runs as the page loads can only use what an earlier file has set up.
"""
import base64
import html
import json
import re
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'

# Later rules win over earlier ones, so the order matters here too.
CSS = ['10_hud', '20_home', '25_arrive', '30_city', '32_storymap', '34_talk', '36_people',
       '38_shop', '40_games', '50_race', '55_ride', '60_motion', '70_garage', '72_closet', '74_foot', '76_inside', '77_dwell', '77_wares']

TOWNS = ['kirkland', 'redmond', 'bellevue']

# Runs once.
SHARED = ['10_core', '12_render', '13_skins', '14_surfaces', '16_decals', '17_walls', '18_solid', '15_towninfo', '15_links', '20_environment', '21_around', '36_houses', '37_likeness', '37_twins', '37_places', '37_signs', '38_frontkit', '42_facade', '43_flora', '44_carbody', '45_carparts', '46_police',
          '47_carkit', '48_carfleet', '49_human', '49_people', '49_avatar', '49_avatar_skin', '49_avatar_flesh', '49_avatar_cloth', '49_avatar_move', '49_avatar_body', '49_avatar_face', '49_avatar_head', '49_avatar_hair', '49_avatar_styles', '49_avatar_brows', '49_avatar_wear', '49_avatar_tops', '49_avatar_coats', '49_avatar_legs', '49_avatar_shoes', '49_avatar_extras', '49_avatar_looks', '49_avatar_work', '49_avatar_apron',
          '49_people_draw', '49_people_cast', '49_people_atelier',
          '53_pack', '53_interior', '53_interior_art', '53_interior_prints',
          '51_train', '60_car', '61_driver']

# Wrapped together in makeTownInner(), which runs once for each town. It stops after each file (a `yield` goes between
# them), so that the loading screen stays alive while the towns are built: see 74_towns.js.
TOWN = ['22_towncore', '24_light', '26_trim', '29_ends', '30_ground', '40_buildings', '41_fronts', '49_furniture', '49_sidewalk', '50_props', '32_meadow', '34_outskirts', '51_roofs', '52_railway',
        '55_towncoll', '56_wreck', '70_traffic', '72_townmap']

# Runs once, after the towns' code.
GAME = ['74_towns', '75_marks', '76_nav', '78_effects', '80_hud', '85_bigmap', '85_showroom', '86_garage', '86_closet', '86_foot', '86_hunt', '86_chase',
        '86_story', '86_portrait', '86_rooms', '86_mission', '86_city', '86_side', '86_heli', '86_heat', '86_circuit', '86_circuit_stand', '86_circuit_land', '86_race', '87_arrive',
        '87_inside_front', '87_inside_sign', '87_inside', '87_twin', '87_manners', '87_guests', '87_outdoors', '87_kitchens', '87_print', '87_menucard', '87_seated', '87_roomtone', '87_dine', '87_wares', '87_dwell', '87_home', '88_roadkit', '88_roadside', '88_roadway', '88_ends', '88_side_hill', '88_side_sr520', '88_side_405', '88_skyline', '88_roads', '88_roadmap', '88_cabin', '88_ride_land', '88_platform', '88_ride', '89_ready', '90_main']

# What the town files hand to the rest of the game. Each name here must be defined at the
# top level of a TOWN file; outside those files it stands for the town in play.
TOWN_EXPORTS = ['EDGE', 'FLEET', 'FRONTS', 'GROUNDS', 'MAPIMG', 'OGRID', 'OPENINGS', 'PEDS', 'RAIL', 'OUTER', 'SGN', 'SIDEWALK', 'START', 'STOPS', 'TOWN_NAME',
                'TRAF', 'WRECK', 'buildingAt', 'cullFar', 'cullTown', 'groundS', 'lidAt', 'ogAdd',
                'ogDrop', 'onGrass', 'onGround', 'onGroundS', 'onRoad', 'roadAtPoint', 'sigState',
                'townStats', 'updateRail', 'updateSignals', 'woodsAt']


def read(path):
    return (SRC / path).read_text(encoding='utf-8').strip('\n')


def js(names, between='\n\n'):
    return between.join(read(f'js/{n}.js') for n in names)


def check_lists():
    """A file that is in src/ but in no list would be left out without a word."""
    for folder, ext, listed in (('js', 'js', ['00_loaderror'] + SHARED + TOWN + GAME),
                                ('css', 'css', CSS), ('data', 'json', TOWNS)):
        stray = {p.stem for p in (SRC / folder).glob(f'*.{ext}')} - set(listed)
        if stray:
            sys.exit(f'build: in src/{folder} but not listed in tools/build.py: {", ".join(sorted(stray))}')


def town_data():
    rows = []
    for t in TOWNS:
        text = read(f'data/{t}.json')
        json.loads(text)      # stop here if a map file is broken, not in the browser
        rows.append(f'{t}: {text}')
    return 'const TOWN_DATA = {\n' + ',\n'.join(rows) + '\n};'


def people_data(later=False):
    """The human body (src/data/human.bin), the skins (skin_*.webp) and the photographs that come with the page (shot_*.webp: SHOTS in 10_core.js), written into the page as text: see 49_human.js.
    later: the pictures are left to packs(), behind the script."""
    b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
    pictures = lambda kind: '' if later else ',\n'.join(f"{p.stem[5:]}: 'data:image/webp;base64,{b64(p)}'" for p in sorted((SRC / 'data').glob(kind + '_*.webp')))
    faces = SRC / 'data' / 'shot_faces.txt'
    return "const HUMAN_DATA = '" + b64(SRC / 'data' / 'human.bin') + "';\nconst SKIN_DATA = {\n" + pictures('skin') + '\n};\nconst SHOT_DATA = {\n' + pictures('shot') + '\n}, SHOT_FACES = ' + (faces.read_text().strip() if faces.exists() else '[]') + ';'


def text91(b):
    """Bytes as text: 13 bits to two of 91 letters, after the number of bytes and a colon. Eight percent shorter than base64. bytes() in 53_pack.js reads it."""
    letters = [chr(c) for c in range(33, 127) if chr(c) not in '"<\\']
    t = [a + c for a in letters for c in letters]
    whole = b + bytes(-len(b) % 13)      # thirteen bytes are eight times thirteen bits
    rows = (int.from_bytes(whole[i:i + 13], 'big') for i in range(0, len(whole), 13))
    text = ''.join([t[x >> 91] + t[x >> 78 & 8191] + t[x >> 65 & 8191] + t[x >> 52 & 8191] + t[x >> 39 & 8191] + t[x >> 26 & 8191] + t[x >> 13 & 8191] + t[x & 8191] for x in rows])
    return f'{len(b)}:' + text[:(len(b) * 8 + 12) // 13 * 2]


def pack_head(p):
    """What a pack says about itself, before its numbers."""
    b = p.read_bytes()
    raw = zlib.decompress(b[8:8 + int.from_bytes(b[4:8], 'little')], -15)
    return json.loads(raw[4:4 + int.from_bytes(raw[:4], 'little')])


def packs():
    """The rooms behind the shop doors, and what stands in them (src/data/rooms/*.bin, made by tools/rooms). They come after the game's script, so that the game can start while they are still on their way: see 53_pack.js."""
    text = lambda p: text91(p.read_bytes()) if p.stem.split('_')[0] in ('room', 'prop', 'mat') else base64.b64encode(p.read_bytes()).decode()
    # what the loading screen waits for comes first (letters, skins, photographs, leaves), then what stands in the street: the fronts of copied houses with all they need, and the surfaces of the walls. Then all the rest
    first = ('font_', 'skin_', 'shot_', 'pic_green')
    street = {k for p in (SRC / 'data' / 'rooms').glob('room_x_*_front.bin') for k in [p.stem, *(pack_head(p).get('need') or [])]}
    turn = lambda p: (next((i for i, k in enumerate(first) if p.stem.startswith(k)), 4 if p.stem in street else 5 if p.stem.startswith('mat_out_') else 6), p.stem)
    files = [*(SRC / 'data' / 'rooms').glob('*.bin'), *(SRC / 'data').glob('skin_*.webp'), *(SRC / 'data').glob('shot_*.webp')]
    return '\n'.join(f'<script type="text/plain" id="pack:{p.stem}">{text(p)}</script>' for p in sorted(files, key=turn))


def rooms():
    """The rooms made after one real place (room_x_*.bin): how large they are, and what their opening is like. The walls of the town have to be cut before the packs can be read: see 37_places.js."""
    own = {}
    for p in sorted((SRC / 'data' / 'rooms').glob('room_x_*.bin')):
        if p.stem.endswith('_front'):      # (the outside by itself)
            continue
        head, out = pack_head(p), p.with_name(p.stem + '_front.bin')
        if head['front'].get('own') and not out.exists():      # (one that brings its outside along is two packs)
            continue
        if out.exists():      # what it has standing on the sidewalk, for 49_sidewalk.js: [name, x, y, z, heading, size]
            f = pack_head(out)
            head['front']['things'] = [[f['props'][c['p']], *c['at'], c.get('h', 0), c.get('s', 1)] for c in f.get('copies', []) if c['at'][1] < 1]
        own[p.stem[5:]] = {k: head[k] for k in ('w', 'd', 'h', 'front', 'panes', 'outline') if k in head}
    shots = SRC / 'data' / 'rooms' / 'windows.json'      # what goes with the pictures of the rooms as they are seen from the street (tools/rooms/windows.py)
    return 'const ROOM_OWN = ' + json.dumps(own, separators=(',', ':')) + ';\nconst WINDOWS = ' + (shots.read_text(encoding='utf-8').strip() if shots.exists() else '{}') + ';'


def credits():
    """CREDITS.md as the page shows it on the home screen. It may use headings, paragraphs, lists, links and `code`."""
    esc = lambda s: re.sub(r'`([^`]+)`', r'\1', re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', html.escape(s, quote=False)))
    out = []
    for part in (ROOT / 'CREDITS.md').read_text(encoding='utf-8').strip().split('\n\n'):
        if part.startswith('#'):
            n = len(part) - len(part.lstrip('#')); out.append(f'<h{n + 1}>{esc(part[n:].strip())}</h{n + 1}>')
        elif part.startswith('- '):
            out.append('<ul>' + ''.join(f'<li>{esc(x[2:])}</li>' for x in part.split('\n')) + '</ul>')
        else:
            out.append(f'<p>{esc(part)}</p>')
    return '\n'.join(out)


def game():
    names = ', '.join(TOWN_EXPORTS)
    return '\n'.join([
        town_data(),
        people_data(later=True),
        rooms(),
        '',
        '// ----- the town in play: its data, its 3D group, and the things the rest of the game uses from it (see tools/build.py)',
        f'let D = null, world = null, TOWN = null; let {names};',
        f'function TOWN_APPLY(x) {{ ({{ {names} }} = x); }}',
        "'use strict';",      # has no effect this far down: the game runs in sloppy mode, and always has
        js(SHARED),
        '',
        'function* makeTownInner(D, TOWN_ID, world) {',
        js(TOWN, '\n\nyield;\n\n'),
        '',
        f'return {{ {names} }};',
        '}',
        js(GAME),
    ]) + '\n'


def build():
    check_lists()
    page = read('page.html') + '\n'
    for mark, text in (('/*{{css}}*/', '\n'.join(read(f'css/{n}.css') for n in CSS)),
                       ('//{{loaderror}}', read('js/00_loaderror.js')),
                       ('//{{game}}', game()),
                       ('<!--{{credits}}-->', credits()),
                       ('<!--{{packs}}-->', packs())):
        if page.count(mark) != 1:
            sys.exit(f'build: src/page.html should have {mark} in it exactly once')
        page = page.replace(mark, text)
    return page


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'index.html'
    page = build()
    out.write_text(page, encoding='utf-8', newline='\n')
    print(f'{out}: {len(page.encode("utf-8")) / 1e6:.2f} MB')
