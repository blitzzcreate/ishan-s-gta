# index.py: writes lib/INDEX.md from names.txt and from what is in the library
import json, os
from pathlib import Path
LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[3] / 'lib'); HERE = Path(__file__).resolve().parent
meta = lambda p: json.loads(p.read_text()) if p.exists() else None
out, have, plan, sect, seen = ['# What is in the library', '', 'Names are settled: use them at once, what is missing yet shows as a gray box and turns up by itself. **[x]** is in, [ ] is planned. Sizes in meters (w x d x h). Pictures of all: `sheets/`, of each: `props/<name>/look.png`.', ''], 0, 0, '', set()
for l in (HERE / 'names.txt').read_text().split('\n'):
    if l.startswith('## '): sect = l[3:]; out += ['', '## ' + sect, '']; continue
    if not l or l[0] == '#' or '|' not in l: continue
    n, what = [v.strip() for v in l.split('|', 1)]; m = meta(LIB / ('mats' if sect.startswith('Surfaces') else 'props') / n / 'meta.json'); seen.add(n); plan += 1; have += bool(m)
    more = '' if not m else (' (%g m)' % m['size'] if sect.startswith('Surfaces') else ' (%s, %d triangles)' % (' x '.join('%.2f' % v for v in m['size']), m.get('tris', 0)))
    out.append('- [%s] `%s`: %s%s' % ('x' if m else ' ', n, what, more))
for kind in ('mats', 'props'):
    more = [d.name for d in sorted((LIB / kind).iterdir()) if (d / 'meta.json').exists() and d.name not in seen]
    if more:
        out += ['', '## More %s' % ('surfaces' if kind == 'mats' else 'props, also those of others'), '']
        for n in more: m = meta(LIB / kind / n / 'meta.json'); out.append('- [x] `%s`: %s%s' % (n, m.get('what', ''), '' if kind == 'mats' or 'size' not in m else ' (%s)' % ' x '.join('%.2f' % v for v in m['size'])))
(LIB / 'INDEX.md').write_text('\n'.join(out) + '\n'); print('%d of %d' % (have, plan))

# where things come from, for the credits: tools/rooms/sources.json. Made from the "source" of every meta.json; lines others have put in by hand stay
def sources():
    import gzip, csv
    f = HERE.parent / 'sources.json'; old = json.loads(f.read_text()) if f.exists() else []; made = {}; ph = {}
    for t in ('textures', 'models'):
        q = LIB / 'src' / 'polyhaven' / (t + '.json'); ph.update(json.loads(q.read_text()) if q.exists() else {})
    made['letters', ''] = {'name': 'letters on labels, book spines, covers and the newspaper', 'from': 'Liberation Fonts 2 (Serif, Sans)', 'url': 'https://github.com/liberationfonts/liberation-fonts', 'author': 'Red Hat, Inc.', 'license': 'SIL Open Font License 1.1', 'changed': 'only words drawn with them, in pictures'}
    a = LIB.parents[2] / 'abo' / '3dmodels.csv.gz'; path = {r['3dmodel_id']: r['path'] for r in csv.DictReader(gzip.open(a, 'rt'))} if a.exists() else {}
    for kind in ('mats', 'props'):
        for d in sorted((LIB / kind).iterdir()):
            m = meta(d / 'meta.json')
            if not m or d.name[0] == '_': continue
            s = m.get('source'); s = s if isinstance(s, list) else [s]
            for x in s:
                if isinstance(x, dict): made.setdefault((x.get('from'), x.get('url')), dict(x, name=[])).setdefault('name', []).append(d.name) if isinstance(made.get((x.get('from'), x.get('url')), {}).get('name', []), list) else None; continue
                if not isinstance(x, str) or ':' not in x: continue
                k, i = x.split(':', 1); ch = 'turned, colors and size changed' if kind == 'mats' else 'fewer triangles, smaller pictures' if k == 'ph' else 'fewer triangles, other surfaces and pictures'
                if k == 'ph': e = {'from': 'Poly Haven, ' + ph.get(i, {}).get('name', i), 'url': 'https://polyhaven.com/a/' + i, 'author': ', '.join(ph.get(i, {}).get('authors', {})) or 'Poly Haven', 'license': 'CC0 1.0', 'changed': ch}
                elif k == 'abo': e = {'from': 'Amazon Berkeley Objects, ' + i, 'url': 'https://amazon-berkeley-objects.s3.us-east-1.amazonaws.com/3dmodels/original/' + path.get(i, ''), 'author': 'Amazon.com (data set: M. Guillaumin, T. Dideriksen, K. Deng, H. Arora, J. Collins, J. Malik)', 'license': 'CC BY 4.0', 'changed': ch}
                elif k == 'bistro': e = {'from': 'Amazon Lumberyard Bistro, ' + i, 'url': 'https://developer.nvidia.com/orca/amazon-lumberyard-bistro', 'author': 'Amazon Lumberyard', 'license': 'CC BY 4.0', 'changed': ch}
                else: continue
                made.setdefault((e['from'], e['url']), dict(name=[], **e))['name'].append(d.name)
    new = [dict(v, name=', '.join(v['name']) if isinstance(v['name'], list) else v['name']) for _, v in sorted(made.items(), key=lambda q: str(q[0]))]; have = {(e.get('from'), e.get('url')) for e in new}; new += [e for e in old if (e.get('from'), e.get('url')) not in have and not e.get('auto')]
    for e in new: e.update(auto=1) if (e.get('from'), e.get('url')) in have else None
    f.write_text('[\n' + ',\n'.join(json.dumps(e, ensure_ascii=False) for e in new) + '\n]\n'); print('sources: %d' % len(new))
sources()
