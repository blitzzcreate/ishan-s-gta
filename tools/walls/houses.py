"""What was written down about each building from photographs (one JSON object a line: `python3 tools/walls/houses.py lines.jsonl ...`) -> src/js/36_houses.js, the table the towns are built with. Later files win over earlier ones."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent; TOWNS = ['kirkland', 'redmond', 'bellevue']
SKIN = dict(brick='brick', painted='painted', longbrick='long', long='long', block='block', stucco='stucco', float='float', ledge='ledge', stone='ledge', boards='boards', battens='battens', shingles='shingle', shingle='shingle', cedar='cedar', panel='panel', metal='metal', ribs='ribs', tin='ribs', concrete='conc', conc='conc', granite='granite', lime='lime', limestone='lime', tile='tile', glass='glass')
AT = {'bays': 'b', 'bands': 'h', 'top': 't', 'corner': 'c', 'gable': 'g'}
hexed = lambda s: (m.group(0).lower() if (m := re.search(r'#[0-9a-fA-F]{6}', str(s or ''))) else None)


def skin(q): return [SKIN[q[0]], hexed(q[1])] if q and q[0] in SKIN and hexed(q[1] if len(q) > 1 else '') else None


def one(d):
    o = {}; w = skin(d.get('wall'))
    if w: o['w'] = w
    if (q := skin(d.get('low'))): o['l'] = q
    if (q := skin(d.get('other'))): o['o'] = q + [AT.get(str(d['other'][2]).split()[0] if len(d['other']) > 2 else 'bays', 'b')]
    if (q := skin(d.get('foot'))): o['f'] = q + [round(min(1.4, max(0.15, float(d['foot'][2] if len(d['foot']) > 2 and d['foot'][2] else 0.5))), 2)]
    if (q := skin(d.get('piers'))): o['p'] = q + [round(float(d['piers'][2] if len(d['piers']) > 2 and d['piers'][2] else 0.5), 2)]
    if d.get('win') in ('white', 'dark', 'bronze', 'wood'): o['n'] = 'wdbo'['white dark bronze wood'.split().index(d['win'])]
    if d.get('glass') in ('store', 'punched', 'ribbon', 'curtain', 'bays'): o['g'] = d['glass'][0]
    if (c := d.get('cornice')) and hexed(c[-1]): o['c'] = [c[0][0], hexed(c[-1])]      # plain, stepped, deep, metal
    if (c := d.get('canopy')) and hexed(c[1] if len(c) > 1 else ''): o['k'] = [c[0][0], hexed(c[1])]      # steel, wood, glass
    a = d.get('awning')
    if isinstance(a, list) and len(a) > 1 and hexed(a[1]): o['a'] = [a[0][:2], hexed(a[1])]
    elif hexed(a): o['a'] = ['sh', hexed(a)]
    if d.get('rail') in ('bars', 'glass', 'white'): o['r'] = d['rail'][0]
    if d.get('balcony') is not None: o['b'] = int(d['balcony'])
    if isinstance(d.get('storeys'), (int, float)): o['s'] = int(d['storeys'])
    if isinstance(d.get('height'), (int, float)): o['h'] = round(float(d['height']), 1)
    if d.get('roof'): o['t'] = [d['roof'][0][0], hexed(d['roof'][1] if len(d['roof']) > 1 else '')] if hexed(d['roof'][1] if len(d['roof']) > 1 else '') else d['roof'][0][0]
    if d.get('ground'): o['e'] = d['ground'][0]      # shop windows, windows, parking, closed, arcade
    if d.get('lamps'): o['i'] = 1
    if d.get('sure', 1) < 0.5: o['q'] = round(d.get('sure', 1), 1)
    if d.get('sure', 1) <= 0.3:      # (hardly more than guessed: only what it is made of)
        for k in 'aki': o.pop(k, None)
    return o


if __name__ == '__main__':
    T = {t: {} for t in TOWNS}; n = 0
    for f in sys.argv[1:]:
        for l in Path(f).read_text(encoding='utf-8').splitlines():
            if not l.strip(): continue
            try: d = json.loads(l)
            except ValueError as e: print(f, e); continue
            if d.get('town') in T: T[d['town']][str(d['id'])] = one(d); n += 1
    js = lambda o: '{ ' + ', '.join(f'{k}: ' + json.dumps(v).replace('"', "'") for k, v in o.items()) + ' }'
    text = '''// =====================================================================================
// What the buildings of the towns look like in life, read off street photographs, by the number each has on the map. Made by tools/walls/houses.py; whoever finds something wrong may well change it here.
//   w: what the wall is made of (17_walls.js: WALL.of) and its color in daylight; l: the street floor, where that is another; o: a second material, and where: b every other bay, h bands, t the top floor, c a corner, g the gable;
//   f: a band along the ground and how high it is (m); p: the piers between shop windows and how wide they are (m); n: window frames: w white, d dark, b bronze, o wood; g: what the windows are like: store (shop windows), punched, ribbon,
//   curtain, bays; c: the top edge: p plain, s stepped, d deep, m metal; k: a canopy of s steel, w wood, g glass; a: awnings: sh slanting, do domed, st striped; r: rails of b bars, g glass, w white; b: balconies, 0 none to 3 many;
//   s: floors; h: height (m); t: roof: f flat, g gable, h hip, m mansard, s shed, and its color; e: the street floor: s shop windows, w windows, p parking, c closed, a arcade; i: lamps on the wall; q: how sure (left out: sure)
// =====================================================================================
const HOUSES = (() => {
  const T = {
'''
    for t in TOWNS: text += f'    {t}: {{\n' + ',\n'.join(f"      '{i}': {js(o)}" for i, o in T[t].items()) + '\n    },\n'
    text = text.rstrip(',\n') + '\n  };\n  return { of: (town, id) => T[town] && T[town][id] || null, T };\n})();\n'
    (ROOT / 'src/js/36_houses.js').write_text(text, encoding='utf-8'); print(n, 'lines,', {t: len(v) for t, v in T.items()}, f'{len(text) / 1000:.0f} KB')
