# python3 tools/rooms/dishes.py <folder>: the pictures of dishes on the bright boards of the mall (87_screens.js), out of one picture of each, <folder>/<name>.png, transparent, all from the same angle.
# (tools/rooms/food/boards.py paints them.) What comes in several colors has that part gray in it, by light and shade only, and a second picture, <name>_c.png, of the same size, black, in which only that part is white: here it is made as light
# as paper, so that a color laid over it is that color. (Not in a latte, whose picture is in its own colors.) They go onto one sheet, src/data/shot_dishes.webp; where each lies is written into
# 87_screens.js (PICS). Dishes that are shown large get more dots
import sys, re, json
import numpy as np
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent; SRC = Path(sys.argv[1]); BIG, SMALL, PART, WIDE, QUALITY = 232, 128, 116, 1160, 62
LARGE = 'pretzel bites cinnamon cone latte mac orangechicken mochidonut corndog coconutjar squarepizza burrito jianbing boba sandwich pho juice coldcup'.split()
def trimmed(p, like=None):      # square, as large as goes in. like: cut as that one is
    im = Image.open(p).convert('RGBA'); b = (Image.open(like).convert('RGBA') if like else im).getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox(); im = im.crop(b); s = int(max(im.size) * 1.04) + 1; q = Image.new('RGBA', (s, s), (0, 0, 0, 0)); q.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
    if like: v = Image.composite(q.convert('L'), Image.new('L', q.size, 0), q.getchannel('A')); q = Image.merge('RGBA', [Image.new('L', q.size, 255)] * 3 + [v])
    return q
def light(im, part):
    a, m = np.asarray(im).astype(float), np.asarray(part.getchannel('A')) / 255; y = a[..., :3] @ np.array([0.2126, 0.7152, 0.0722]); k = 222 / max(1, np.percentile(y[m > 0.6], 45)); a[..., :3] = np.clip(a[..., :3] * (1 + (k - 1) * m[..., None]), 0, 255); return Image.fromarray(a.round().astype(np.uint8), 'RGBA')
def small(im, s): return im.convert('RGBa').resize((s, s), Image.LANCZOS).convert('RGBA')      # (what is clear has no color of its own)
have = {p.stem: p for p in sorted(SRC.glob('*.png')) if not p.stem.endswith('_c')}; parts = {n: SRC / f'{n}_c.png' for n in have if (SRC / f'{n}_c.png').exists()}; order = [n for n in LARGE if n in have] + [n for n in have if n not in LARGE]; at, x, y, row, cells = {}, 0, 0, 0, []
for n, s, part in [(n, BIG if n in LARGE else SMALL, 0) for n in order] + [(n, PART, 1) for n in order if n in parts]:
    if x + s > WIDE or row and row != s and x: x = 0; y += row; row = 0
    at.setdefault(n, []).extend([x, y, s]); cells.append((n, x, y, s, part)); x += s; row = max(row, s)
sheet = Image.new('RGBA', (WIDE, y + row), (0, 0, 0, 0))
for n, x, y, s, part in cells: sheet.paste(small(trimmed(parts[n], have[n]) if part else light(trimmed(have[n]), trimmed(parts[n], have[n])) if n in parts and n != 'latte' else trimmed(have[n]), s - 4), (x + 2, y + 2))
out = ROOT / 'src/data/shot_dishes.webp'; sheet.save(out, quality=QUALITY, method=6, alpha_quality=80)
p = ROOT / 'src/js/87_screens.js'; t = p.read_text(encoding='utf-8'); t, k = re.subn(r'const PICS = \{/\*dishes\*/.*?\};', lambda m: 'const PICS = {/*dishes*/' + ', '.join(f'{n}: {json.dumps(v)}' for n, v in at.items()) + '};', t, flags=re.S); assert k == 1, 'where they are written down is gone'
p.write_text(t, encoding='utf-8', newline='\n'); print(f'{len(at)} dishes, {sheet.size[0]} x {sheet.size[1]}, {out.stat().st_size / 1e3:.0f} kB')
