#!/usr/bin/env python3
"""Puts the files in src/ together into one index.html. Needs only Python 3.

    python3 tools/build.py              writes index.html
    python3 tools/build.py other.html   writes somewhere else

The first time takes a minute or two: the rooms are packed as tightly as they go. What comes out is kept in
~/.cache/town-page (PAGE_KEPT: another folder), so that only what has changed is packed again.

The lists below are the load order. It matters: every file shares one script scope, so
code that runs as the page loads can only use what an earlier file has set up.
"""
import math
import base64
import hashlib
import html
import json
import lzma
import os
import re
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import townpack

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'

# Later rules win over earlier ones, so the order matters here too.
CSS = ['10_hud', '20_home', '25_arrive', '30_city', '32_storymap', '34_talk', '36_people',
       '38_shop', '40_games', '50_race', '55_ride', '60_motion', '70_garage', '72_closet', '74_foot', '76_inside', '77_dwell', '77_wares']

TOWNS = ['kirkland', 'redmond', 'bellevue']

# Runs once.
SHARED = ['10_core', '11_unpack', '12_render', '13_skins', '14_surfaces', '16_decals', '17_walls', '18_solid', '15_towninfo', '15_links', '20_environment', '21_around', '36_houses', '36_square', '37_likeness', '37_twins', '37_places', '37_mall', '37_signs', '38_frontkit', '38_mallmore', '38_mallfront', '38_mallinside', '38_mallsigns', '38_mallguide', '42_facade', '43_flora', '44_carbody', '45_carparts', '46_police',
          '47_carkit', '48_carfleet', '49_human', '49_people', '49_avatar', '49_avatar_skin', '49_avatar_flesh', '49_avatar_cloth', '49_avatar_move', '49_avatar_body', '49_avatar_face', '49_avatar_head', '49_avatar_hair', '49_avatar_styles', '49_avatar_brows', '49_avatar_wear', '49_avatar_tops', '49_avatar_coats', '49_avatar_legs', '49_avatar_shoes', '49_avatar_extras', '49_avatar_looks', '49_avatar_work', '49_avatar_apron',
          '49_people_draw', '49_people_cast', '49_people_atelier',
          '53_pack', '53_interior', '53_interior_art', '53_interior_prints', '53_interior_goods', '53_interior_store', '54_mallthings', '55_art',
          '51_train', '60_car', '61_driver']

# Wrapped together in makeTownInner(), which runs once for each town. It stops after each file (a `yield` goes between
# them), so that the loading screen stays alive while the towns are built: see 74_towns.js.
TOWN = ['22_towncore', '24_light', '26_trim', '29_ends', '30_ground', '40_square', '40_halls', '40_buildings', '41_fronts', '49_furniture', '49_sidewalk', '50_props', '32_meadow', '34_outskirts', '51_roofs', '52_railway',
        '55_towncoll', '56_wreck', '70_traffic', '72_townmap']

# Runs once, after the towns' code.
GAME = ['74_towns', '75_marks', '76_nav', '78_effects', '80_hud', '85_bigmap', '85_showroom', '86_garage', '86_closet', '86_foot', '86_hunt', '86_chase',
        '86_story', '86_portrait', '86_rooms', '86_mission', '86_city', '86_side', '86_heli', '86_heat', '86_circuit', '86_circuit_stand', '86_circuit_land', '86_race', '87_arrive',
        '87_inside_front', '87_inside_sign', '87_inside', '87_twin', '87_mall', '87_square', '87_manners', '87_guests', '87_outdoors', '87_mallfolk', '87_trades', '87_kitchens', '87_print', '87_screens', '87_menucard', '87_seated', '87_roomtone', '87_dine', '87_stocked', '87_stocked_wear', '87_stocked_home', '87_wares', '87_dwell', '87_home', '88_roadkit', '88_roadside', '88_roadway', '88_ends', '88_side_hill', '88_side_sr520', '88_side_405', '88_skyline', '88_roads', '88_roadmap', '88_cabin', '88_ride_land', '88_platform', '88_ride', '89_ready', '90_main']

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
                                ('css', 'css', CSS), ('data', 'json', TOWNS + ['mall', 'mall_things', 'art'])):
        stray = {p.stem for p in (SRC / folder).glob(f'*.{ext}')} - set(listed)
        if stray:
            sys.exit(f'build: in src/{folder} but not listed in tools/build.py: {", ".join(sorted(stray))}')


def town_data():
    """The maps of the towns, a sixth as long as in src/data (townpack.py; a map file that is broken stops the build here). Each is read when it is first asked for: 11_unpack.js."""
    rows = ',\n'.join(f'{t}: "{text91(townpack.pack(read(f"data/{t}.json")))}"' for t in TOWNS)
    return 'const TOWN_TEXT = {\n' + rows + """\n}, TOWN_DATA = {};
for (const id in TOWN_TEXT) Object.defineProperty(TOWN_DATA, id, { enumerable: true, configurable: true, get() { const value = UNPACK.town(TOWN_TEXT[id]); delete TOWN_TEXT[id]; Object.defineProperty(TOWN_DATA, id, { value, enumerable: true, configurable: true, writable: true }); return value; } });"""


def mall():
    """The plan of the mall (src/data/mall.json) and the fronts of its stores (mall_stores.jsonl), as much of it as the game asks for (37_mall.js): the file also has the outlines of the stores, who is next to whom, and notes on where all of it comes from. Without the hall itself (room_mall.bin) there is no way in, and the house stays as the map has it."""
    if not (SRC / 'data' / 'rooms' / 'room_mall.bin').exists():
        return 'const MALL_DATA = null;'
    M = json.loads(read('data/mall.json'))
    pick = lambda o, *keys: {k: o[k] for k in keys if o.get(k) is not None and o.get(k) is not False}
    way = {(L['level'], s['id']): s['door'] for L in M['levels'] for s in L['stores'] if s.get('door')}      # where a store is entered, where that is known and not the middle of its front
    beside = lambda L, f: {'door': way[L['level'], f['store']]} if f.get('main') and (L['level'], f['store']) in way and 0.5 < math.dist(way[L['level'], f['store']], ((f['x0'] + f['x1']) / 2, (f['y0'] + f['y1']) / 2)) < math.dist((f['x0'], f['y0']), (f['x1'], f['y1'])) / 2 else {}
    front = lambda L, f: {**pick(f, 'store', 'kind', 'x0', 'y0', 'x1', 'y1', 'z', 'side', 'depth', 'ends', 'part', 'main', 'gate', *(['name'] if f.get('main') else [])), **beside(L, f)}
    known = [json.loads(l) for l in read('data/mall_stores.jsonl').split('\n')]      # what their fronts look like (38_mallfront.js), a store a line
    words = {s['store']: {'trade': s['trade'], 'front': {k: v for k, v in s['front'].items() if k not in ('year', 'sure')}} for s in known}
    hall = SRC / 'data' / 'rooms' / 'room_mall.bin'; posts = [[round(v, 2) for v in (s.get('x', 0), s.get('y', 0), s.get('h', 180), s.get('z', 0), *s['box'])] for s in pack_head(hall)['solid'] if 'box' in s] if hall.exists() else []      # its columns: the ways go round them
    out = {'words': words, 'posts': posts, 'things': json.loads(read('data/mall_things.json')), 'town': pick(M['town'], 'x', 'z', 'h'), 'heights': pick(M['heights'], 'bulkhead'), 'ways': M['ways'], 'arms': M['arms'], 'floors': {k: [pick(f, 'z', 'box') for f in v] for k, v in M['floors'].items()}, 'steps': [pick(s, 'level', 'axis', 'low', 'high', 'lane', 'z', 'tread') for s in M['steps']], 'ramps': [pick(r, 'level', 'low', 'high', 'w') for r in M['ramps']], 'directories': {k: v for k, v in M['directories'].items() if k != 'note'}, 'also': [pick(a, 'what', 'level', 'at') for a in M['also']],
           'escalators': [pick(e, 'id', 'from', 'to', 'w', 'up') for e in M['escalators']], 'elevators': [pick(e, 'id', 'at', 'size', 'turn', 'poly', 'levels', 'wait', 'doors', 'shaft') for e in M['elevators']], 'stairs': [pick(e, 'id', 'from', 'to', 'w', 'flights', 'landings', 'path') for e in M['stairs']],
           'levels': [{'level': L['level'], 'z': L['z'], 'concourse': [pick(c, 'outer', 'holes') for c in L['concourse']], 'holes': [pick(h, 'poly') for h in L['holes']], 'fronts': [front(L, f) for f in L['fronts']], 'entrances': [pick(e, 'id', 'x0', 'y0', 'x1', 'y1', 'z', 'side', 'kind', 'store') for e in L['entrances']]} for L in M['levels']],
           'map': [{'stores': {s['id']: [round(v, 1) for p in s['poly'] for v in p] for s in L['stores']}, 'rest': [[round((r['x0'] + r['x1']) / 2, 1), round((r['y0'] + r['y1']) / 2, 1)] for r in L.get('rooms', []) if r.get('kind') == 'restroom']} for L in M['levels']]}      # map: for the plan on the stands in the hall and on the little map
    return 'const MALL_DATA = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';'


def people_data(later=False):
    """The human body (src/data/human.bin), the skins (skin_*.webp) and the photographs that come with the page (shot_*.webp: SHOTS in 10_core.js), written into the page as text: see 49_human.js.
    later: the pictures are left to packs(), behind the script."""
    b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
    pictures = lambda kind: '' if later else ',\n'.join(f"{p.stem[5:]}: 'data:image/webp;base64,{b64(p)}'" for p in sorted((SRC / 'data').glob(kind + '_*.webp')))
    faces = SRC / 'data' / 'shot_faces.txt'
    return 'const HUMAN_DATA = "' + text91((SRC / 'data' / 'human.bin').read_bytes()) + '";\nconst SKIN_DATA = {\n' + pictures('skin') + '\n};\nconst SHOT_DATA = {\n' + pictures('shot') + '\n}, SHOT_FACES = ' + (faces.read_text().strip() if faces.exists() else '[]') + ';'


def text91(b):
    """Bytes as text: 13 bits to two of 91 letters, after the number of bytes and a colon. Eight percent shorter than base64. UNPACK.bytes (11_unpack.js) reads it."""
    letters = [chr(c) for c in range(33, 127) if chr(c) not in '"<\\']
    t = [a + c for a in letters for c in letters]
    whole = b + bytes(-len(b) % 13)      # thirteen bytes are eight times thirteen bits
    rows = (int.from_bytes(whole[i:i + 13], 'big') for i in range(0, len(whole), 13))
    text = ''.join([t[x >> 91] + t[x >> 78 & 8191] + t[x >> 65 & 8191] + t[x >> 52 & 8191] + t[x >> 39 & 8191] + t[x >> 26 & 8191] + t[x >> 13 & 8191] + t[x & 8191] for x in rows])
    return f'{len(b)}:' + text[:(len(b) * 8 + 12) // 13 * 2]


LETTERS = bytes(c for c in range(1, 128) if c not in (10, 11, 12, 13, 26, 28, 29, 30, 60))      # 118 of them


def text118(b):
    """Bytes as text for what stands in the page by itself, not between quotation marks: 55 bits to every eight of 118 letters, after the number of bytes and a semicolon; a full stop closes it. The letters are all of ASCII but the ends of lines, the sign that begins a tag, and a few that programs take for an end. Five percent shorter than text91. bytes() in 53_pack.js reads it, and UNPACK.bytes."""
    n = len(b) * 8 // 55 + 1
    whole, two, four = b + bytes(-len(b) % 55 or 55), 118 * 118, 118 ** 4
    try:      # (the same twice: with numpy it takes a tenth of the time)
        import numpy as np
        a = np.frombuffer(whole, 'u1').reshape(-1, 55)
        a = np.concatenate([a, np.zeros((len(a), 2), 'u1')], 1)
        L = np.frombuffer(LETTERS, 'u1').astype('<u2')
        t = (L[:, None] | L[None] << 8).ravel()
        out = np.empty((len(a), 8, 4), '<u2')
        for i in range(8):
            at, r = divmod(i * 55, 8)
            x = np.ascontiguousarray(a[:, at:at + 8]).view('>u8')[:, 0].astype('u8') >> np.uint64(9 - r) & np.uint64((1 << 55) - 1)
            h, l = x // np.uint64(four), x % np.uint64(four)
            for k, v in enumerate((h // np.uint64(two), h % np.uint64(two), l // np.uint64(two), l % np.uint64(two))):
                out[:, i, k] = t[v.astype('i8')]
        text = out.tobytes().decode('ascii')
    except ImportError:
        t = [chr(p) + chr(q) for p in LETTERS for q in LETTERS]
        rows = (int.from_bytes(whole[i:i + 55], 'big') >> k & (1 << 55) - 1 for i in range(0, len(whole), 55) for k in range(385, -1, -55))
        text = ''.join([t[h // two] + t[h % two] + t[l // two] + t[l % two] for h, l in (divmod(x, four) for x in rows)])
    return f'{len(b)};{text[:n * 8]}.'


def tight(b):
    """A pack with its numbers packed the way LZMA does it, a sixth shorter than deflated (53_pack.js reads both): RP02, how long they are now, how long they were, the numbers, and then the pictures as before."""
    if b[:4] != b'RP01':
        return b
    z = int.from_bytes(b[4:8], 'little')
    raw = zlib.decompress(b[8:8 + z], -15)
    q = lzma.compress(raw, format=lzma.FORMAT_RAW, filters=[dict(id=lzma.FILTER_LZMA1, preset=9 | lzma.PRESET_EXTREME, lc=0, lp=0, pb=0, dict_size=1 << 23)])
    return b'RP02' + len(q).to_bytes(4, 'little') + len(raw).to_bytes(4, 'little') + q + b[8 + z:] if len(q) + 4 < z else b


def told(p):
    """A file as it stands in the page. What was worked out once is kept."""
    b = p.read_bytes()
    f = Path(os.environ.get('PAGE_KEPT') or Path.home() / '.cache' / 'town-page') / hashlib.sha1(b'1' + b).hexdigest()
    try:
        return f.read_bytes().decode('ascii')
    except (OSError, UnicodeDecodeError):
        text = text118(tight(b))
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        new = f.with_name(f'{f.name}.{os.getpid()}')
        new.write_bytes(text.encode('ascii'))
        new.replace(f)
    except OSError:
        pass
    return text


def art():
    """The works of art in the streets (src/data/art.json, written by tools/rooms/props/art/pack.js), as much of it as the game asks for (55_art.js): who made them is said in CREDITS.md. A town without its pack keeps the plain shapes of the map."""
    p = SRC / 'data' / 'art.json'
    if not p.exists():
        return 'const ART_DATA = null;'
    A = json.loads(p.read_text(encoding='utf-8')); there = [t for t in TOWNS if (SRC / 'data' / 'rooms' / f'pic_art_{t}.bin').exists()]
    works = [{k: v for k, v in w.items() if k not in ('by', 'place')} for w in A['works'] if w['town'] in there]
    return 'const ART_DATA = ' + json.dumps({'gone': {t: v for t, v in A['gone'].items() if t in there}, 'works': works}, ensure_ascii=False, separators=(',', ':')) + ';'


def pack_head(p):
    """What a pack says about itself, before its numbers."""
    b = p.read_bytes()
    raw = zlib.decompress(b[8:8 + int.from_bytes(b[4:8], 'little')], -15)
    return json.loads(raw[4:4 + int.from_bytes(raw[:4], 'little')])


def packs():
    """The rooms behind the shop doors, and what stands in them (src/data/rooms/*.bin, made by tools/rooms). They come after the game's script, so that the game can start while they are still on their way: see 53_pack.js."""
    # what the loading screen waits for comes first (letters, skins, photographs, leaves), then what stands in the street: the fronts of copied houses with all they need, and the surfaces of the walls. Then all the rest
    first = ('font_', 'skin_', 'shot_', 'pic_green')
    street = {k for p in (SRC / 'data' / 'rooms').glob('room_x_*_front.bin') for k in [p.stem, *(pack_head(p).get('need') or [])]}
    turn = lambda p: (next((i for i, k in enumerate(first) if p.stem.startswith(k)), 4 if p.stem in street else 5 if p.stem.startswith('mat_out_') else 6), p.stem)
    files = [*(SRC / 'data' / 'rooms').glob('*.bin'), *(SRC / 'data').glob('skin_*.webp'), *(SRC / 'data').glob('shot_*.webp')]
    return '\n'.join(f'<script type="text/plain" id="pack:{p.stem}">{told(p)}</script>' for p in sorted(files, key=turn))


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
    hall = {p.stem[5:]: {k: h[k] for k in ('w', 'd', 'h', 'front', 'panes', 'outline') if k in h} for p in sorted((SRC / 'data' / 'rooms').glob('room_*.bin')) if not p.stem.startswith('room_x_') and (f := (h := pack_head(p)).get('front')) and (p.stem.startswith('room_m_') or f.get('leaves') == 0 or f.get('counter'))}      # those of the stores inside the mall, which stand open over their whole width: 37_mall.js
    return 'const ROOM_OWN = ' + json.dumps(own, separators=(',', ':')) + ';\nconst ROOM_HALL = ' + json.dumps(hall, separators=(',', ':')) + ';\nconst WINDOWS = ' + (shots.read_text(encoding='utf-8').strip() if shots.exists() else '{}') + ';'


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
        mall(),
        art(),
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
    if any(a.startswith('-') for a in sys.argv[1:]):
        sys.exit(__doc__)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'index.html'
    page = build()
    out.write_text(page, encoding='utf-8', newline='\n')
    print(f'{out}: {len(page.encode("utf-8")) / 1e6:.2f} MB')
