# sheets.py [family ...]: contact sheets of what is in the library, one for the surfaces and one for each family of names.txt -> lib/sheets/. Where there is no studio picture yet (or an old one), a rough drawing stands in for it (preview.py; "~" before the name)
import json, os, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import preview
LIB = preview.LIB; HERE = Path(__file__).resolve().parent; f = ImageFont.load_default(13); (LIB / 'sheets').mkdir(exist_ok=True)
fam, sect, seen = {}, '', set()
for l in (HERE / 'names.txt').read_text().split('\n'):
    if l.startswith('## '): sect = l[3:].split(' (')[0].split('. ')[0]; fam[sect] = []
    elif l and l[0] != '#' and '|' in l: n = l.split('|')[0].strip(); fam[sect].append(n); seen.add(('mats' if sect == 'Surfaces' else 'props', n))
fam['Surfaces'] += [d.name for d in sorted((LIB / 'mats').iterdir()) if ('mats', d.name) not in seen]; fam['More'] = [d.name for d in sorted((LIB / 'props').iterdir()) if ('props', d.name) not in seen and d.name[0] != '_']
def shot(kind, n, z):      # -> picture, whether it is only a drawing
    d = LIB / kind / n; p = d / 'look.png'; q = preview.PREV / (n + '.npz'); b = d / 'prop.blend'
    if kind == 'mats':
        if p.exists(): return Image.open(p).convert('RGB').resize((z, z), Image.LANCZOS), False
        c = next((c for c in d.glob('color.*')), None); return (Image.open(c).convert('RGB').resize((z, z), Image.LANCZOS), True) if c else (None, True)
    if p.exists() and not (q.exists() and b.exists() and p.stat().st_mtime < b.stat().st_mtime - 60): return Image.open(p).convert('RGB').resize((z, z), Image.LANCZOS), False
    try: return preview.draw(n, z, 1 if z > 150 else 2).convert('RGB'), True
    except Exception: return (Image.open(p).convert('RGB').resize((z, z), Image.LANCZOS), False) if p.exists() else (None, True)
for s, names in fam.items():
    if sys.argv[1:] and not any(a.lower() in s.lower() for a in sys.argv[1:]): continue
    kind = 'mats' if s == 'Surfaces' else 'props'; c, z = 8, 224; L = [(n, *shot(kind, n, z - 4)) for n in names if (LIB / kind / n / 'meta.json').exists()]; L = [q for q in L if q[1]]
    if not L: continue
    W = Image.new('RGB', (c * z, ((len(L) + c - 1) // c) * (z + 20)), (250, 250, 250)); q = ImageDraw.Draw(W)
    for i, (n, im, rough) in enumerate(L):
        x, y = i % c * z, i // c * (z + 20); W.paste(im, (x + 2, y + 2)); m = json.loads((LIB / kind / n / 'meta.json').read_text()); q.text((x + 4, y + z), ('~ ' if rough else '') + n + ('  %g m' % m['size'] if kind == 'mats' else '  %d' % m.get('tris', 0)), fill=(20, 20, 20), font=f)
    W.save(LIB / 'sheets' / (re.sub(r'\W+', '_', s.lower()).strip('_') + '.png')); print(s, len(L), 'drawings:', sum(r for *_, r in L))
