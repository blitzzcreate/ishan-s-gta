# python3 -I paint.py <id> [...]: paints the picture of a mural, a cabinet, a mosaic, a crosswalk ... from works/<town>/<id>.py into pics/<id>.png (to look at) and pics/<id>.raw (for view.js and pack.py). Everything is painted by code; no photograph is ever read.
# A picture file says SIZE = (wide, high) in meters, PX = dots a meter, or {part: dots} (100 for what one stands before, 60 for a large wall, 40 for a roadway) and has def paint(p): everything in meters, x to the right, y up, 0, 0 the lower left corner. Several pictures for one work: PARTS = { 'left': (1.2, 1.6), ... } and def paint(p, part): pics/<id>_left.png.
# p.fill('#1f3f6a')                        the whole sheet; p.fade('#1f3f6a', '#f2a65a', 90)  from below to above (0: from left to right)
# p.shape([[x, y], ...], '#c33', soft=1)   an area; soft=1: a smooth line through the points; edge='#111', wide=0.01: with an outline; hole=[[...], ...]
# p.line([[x, y], ...], 0.03, '#111', soft=1, thin=1)      a line so wide; thin=1: thinner at both ends (two numbers: wide at the start, at the end)
# p.brush([[x, y], ...], 0.25, '#e8b04a')  a stroke of a flat brush with its hairs; dry=0.4: with gaps; p.spray(x, y, r, '#fff', much=0.6): from the can; p.dots(n, r0, r1, colors, area): splashes
# p.disk(x, y, r, c), p.oval(x, y, a, b, c, turn), p.rect(x0, y0, x1, y1, c), p.star(x, y, r, n, c, inner=0.45), p.arc(x, y, r, a0, a1, wide, c)
# p.words('HELLO', x, y, high, c, face='anton', at='c')    letters (faces: the names of src/data/rooms/font_*.bin); p.leaf(x, y, long, wide, turn, c, vein='#...'), p.waves(y, high, long, c)
# with p.inside([[x, y], ...], soft=1): ...                all that follows only within that line; p.turned(x, y, deg, scale): with p.turned(...): ... in a turned measure
# p.mosaic(0.02, '#8f8a80')                at the end: makes little stones of it, with joints; p.tiles(0.10, '#ddd'), p.bricks(), p.halftone(0.02), p.weather(0.3): faded, streaks of rain, dust at the foot; p.grain(0.06)
import sys, math, random, importlib.util, os
from pathlib import Path
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
HERE = Path(__file__).resolve().parent; WORKS = Path(os.environ.get('ART') or HERE / 'works'); PICS = Path(os.environ.get('ARTPICS') or HERE / 'pics')
def letters():      # the typefaces are the game's own (src/data/rooms/font_<name>.bin); works ask for <name>.ttf, so each lies here under that name
    D = PICS / 'type'; D.mkdir(parents=True, exist_ok=True)
    for f in (HERE.parents[3] / 'src/data/rooms').glob('font_*.bin'):
        t = D / (f.stem[5:] + '.ttf')
        if not t.exists() or t.stat().st_size != f.stat().st_size: q = D / (t.name + '.%d' % os.getpid()); q.write_bytes(f.read_bytes()); q.replace(t)
    return D
TYPE = letters()
def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c)
def mix(a, b, t): a, b = rgb(a), rgb(b); return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def curve(P, n=10, closed=True):      # a smooth line through the points
    N = len(P); at = (lambda i: P[i % N]) if closed else (lambda i: P[max(0, min(N - 1, i))]); R = []
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): t = k / n; R.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return R if closed else R + [tuple(P[-1])]


class Sheet:
    SS = 3
    def __init__(p, w, h, px, seed=1):
        p.w, p.h, p.px, p.k = w, h, px, px * p.SS; p.W, p.H = max(4, round(w * px)) * p.SS, max(4, round(h * px)) * p.SS; p.im = Image.new('RGB', (p.W, p.H), (200, 200, 200)); p.r = random.Random(seed); p.np = np.random.default_rng(seed); p.M = [(1, 0, 0, 0, 1, 0)]; p.clip = None; p.room = (0, 0, p.W, p.H)
    # from meters to dots, through the turned measures that hold just now
    def to(p, x, y): a, b, c, d, e, f = p.M[-1]; return (a * x + b * y + c) * p.k, p.H - (d * x + e * y + f) * p.k
    def size(p): a, b, _, d, e, _ = p.M[-1]; return math.sqrt(abs(a * e - b * d)) * p.k
    @contextmanager
    def turned(p, x, y, deg=0, scale=1, flip=False):
        a, b, c, d, e, f = p.M[-1]; co, si = math.cos(math.radians(deg)) * scale, math.sin(math.radians(deg)) * scale; u, v, m, n = (-co if flip else co), -si, (-si if flip else si), co; p.M.append((a * u + b * m, a * v + b * n, a * x + b * y + c, d * u + e * m, d * v + e * n, d * x + e * y + f))
        try: yield p
        finally: p.M.pop()
    @contextmanager
    def inside(p, P, soft=0):
        old = p.clip, p.room; Q = [p.to(*q) for q in (curve(P) if soft else P)]; b = p.part(Q) or (0, 0, 1, 1); m = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(m).polygon([(x - b[0], y - b[1]) for x, y in Q], fill=255); p.clip = m if old[0] is None else ImageChops.multiply(m, p.cut(b)); p.room = b
        try: yield p
        finally: p.clip, p.room = old
    # (only the part of the sheet that is touched is worked on: box, in dots; f draws there, as if its corner were the sheet's)
    def part(p, P, more=2): x, y = [q[0] for q in P], [q[1] for q in P]; r = p.room; b = (max(r[0], math.floor(min(x) - more)), max(r[1], math.floor(min(y) - more)), min(r[2], math.ceil(max(x) + more)), min(r[3], math.ceil(max(y) + more))); return b if b[2] > b[0] and b[3] > b[1] else None
    def cut(p, b): r = p.room; return p.clip.crop((b[0] - r[0], b[1] - r[1], b[2] - r[0], b[3] - r[1]))      # (the line within which one works just now, as far as the box goes)
    def mask(p, f): m = Image.new('L', (p.W, p.H), 0); f(ImageDraw.Draw(m)); return m
    def lay(p, box, m, c=None, much=1.0):      # a color through a mask: lay(box, mask, color), or lay(mask, color) with a mask as large as the sheet
        if isinstance(box, Image.Image): box, m, c, much = p.room, box.crop(p.room), m, much if c is None else c
        if p.clip is not None: m = ImageChops.multiply(m, p.cut(box))
        if much < 1: m = m.point(lambda v: int(v * much))
        p.im.paste(rgb(c), box, m)
    def fill(p, c): p.im.paste(rgb(c), p.room, p.clip); return p
    def fade(p, a, b, turn=90, much=1.0):
        r = p.room; y, x = np.mgrid[r[1]:r[3], r[0]:r[2]].astype('f4'); co, si = math.cos(math.radians(turn)), math.sin(math.radians(turn)); t = (x / p.W - 0.5) * co - (y / p.H - 0.5) * si; t = np.clip(t / (abs(co) + abs(si)) + 0.5, 0, 1)[..., None]; g = Image.fromarray((np.array(rgb(a)) * (1 - t) + np.array(rgb(b)) * t).astype('u1')); m = p.clip or Image.new('L', g.size, 255); p.im.paste(g, r, m if much >= 1 else m.point(lambda v: int(v * much))); return p
    def shape(p, P, c, soft=0, edge=None, wide=0.01, hole=(), much=1.0):
        Q = curve(P) if soft else P
        D = [p.to(*q) for q in Q]; b = p.part(D) if c and len(D) > 1 else None
        if b:
            m = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); d = ImageDraw.Draw(m); d.polygon([(x - b[0], y - b[1]) for x, y in D], fill=255); [d.polygon([(x - b[0], y - b[1]) for x, y in (p.to(*q) for q in (curve(h) if soft else h))], fill=0) for h in hole]; p.lay(b, m, c, much)
        if edge: p.line(list(Q) + [Q[0]], wide, edge)
        return p
    def line(p, P, wide, c, soft=0, thin=0, much=1.0):
        Q = curve(P, 12, False) if soft else [tuple(q) for q in P]; w0, w1 = wide if isinstance(wide, (list, tuple)) else (wide, wide); s = p.size(); n = len(Q)
        D = [p.to(*q) for q in Q]; box = p.part(D, max(w0, w1) * s / 2 + 3) if D else None
        if not box: return p
        def f(d):
            for i, (a, b) in enumerate(zip(D, D[1:])):
                A, B = (a[0] - box[0], a[1] - box[1]), (b[0] - box[0], b[1] - box[1]); m = max(1, int(math.hypot(B[0] - A[0], B[1] - A[1]) / 2)) if thin or w0 != w1 else 1
                for j in range(m):
                    t = (i + j / m) / max(1, n - 1); w = (w0 + (w1 - w0) * t) * (math.sin(math.pi * min(1, max(0, t))) ** 0.6 if thin else 1) * s; x0, y0, x1, y1 = A[0] + (B[0] - A[0]) * j / m, A[1] + (B[1] - A[1]) * j / m, A[0] + (B[0] - A[0]) * (j + 1) / m, A[1] + (B[1] - A[1]) * (j + 1) / m; d.line((x0, y0, x1, y1), fill=255, width=max(1, round(w))); r = w / 2
                    if r > 1: d.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=255); d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=255)
        m = Image.new('L', (box[2] - box[0], box[3] - box[1]), 0); f(ImageDraw.Draw(m)); p.lay(box, m, c, much); return p
    def brush(p, P, wide, c, dry=0.15, vary=0.10, soft=1, much=1.0):      # a flat brush: many hairs side by side, each a bit lighter or darker, some of them running dry
        Q = curve(P, 14, False) if soft and len(P) > 2 else [tuple(q) for q in P]; N = max(6, int(wide * p.size() / 2.2)); c = rgb(c); T = []
        for i, q in enumerate(Q): a, b = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; T.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
        box = p.part([p.to(*q) for q in Q], wide * p.size() * 0.75 + 4)
        if not box: return p
        lay = Image.new('RGB', (box[2] - box[0], box[3] - box[1])); m = Image.new('L', lay.size, 0); dl, dm = ImageDraw.Draw(lay), ImageDraw.Draw(m); tone = 0.0
        for j in range(N):
            u = (j + 0.5) / N - 0.5; tone = tone * 0.7 + p.r.uniform(-1, 1) * 0.5; col = tuple(max(0, min(255, int(v * (1 + vary * tone)))) for v in c); a, b = (p.r.random() * dry * 0.35 if abs(u) > 0.3 else 0), 1 - p.r.random() ** 2 * dry; i0, i1 = int(a * (len(Q) - 1)), max(1, int(b * (len(Q) - 1))); S = [(x - box[0], y - box[1]) for x, y in (p.to(q[0] + n[0] * u * wide, q[1] + n[1] * u * wide) for q, n in zip(Q[i0:i1 + 1], T[i0:i1 + 1]))]
            if len(S) > 1: w = max(2, int(wide * p.size() / N * 1.7)); dl.line(S, fill=col, width=w, joint='curve'); dm.line(S, fill=255, width=w, joint='curve')
        if p.clip is not None: m = ImageChops.multiply(m, p.cut(box))
        p.im.paste(lay, box, m if much >= 1 else m.point(lambda v: int(v * much))); return p
    def spray(p, x, y, r, c, much=0.8):
        X, Y = p.to(x, y); R = r * p.size(); b = p.part([(X, Y)], R * 1.6 + 2)
        if not b: return p
        w, h = b[2] - b[0], b[3] - b[1]; yy, xx = np.mgrid[b[1]:b[3]:3, b[0]:b[2]:3]; d = np.hypot(xx - X, yy - Y) / R; m = np.exp(-(d * 1.6) ** 2) * much; m *= 0.86 + 0.28 * p.np.random(m.shape); p.lay(b, Image.fromarray((np.clip(m, 0, 1) * 255).astype('u1')).resize((w, h), Image.Resampling.BILINEAR), c); return p
    def dots(p, n, r0, r1, colors, area=None): x0, y0, x1, y1 = area or (0, 0, p.w, p.h); [p.disk(p.r.uniform(x0, x1), p.r.uniform(y0, y1), r0 + (r1 - r0) * p.r.random() ** 2, p.r.choice(colors)) for _ in range(n)]; return p
    def disk(p, x, y, r, c, much=1.0): return p.oval(x, y, r, r, c, much=much)
    def oval(p, x, y, a, b, c, turn=0, much=1.0): co, si = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return p.shape([(x + a * math.cos(t) * co - b * math.sin(t) * si, y + a * math.cos(t) * si + b * math.sin(t) * co) for t in (i / 56 * 2 * math.pi for i in range(56))], c, much=much)
    def rect(p, x0, y0, x1, y1, c, much=1.0): return p.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, much=much)
    def star(p, x, y, r, n, c, inner=0.45, turn=90): return p.shape([(x + r * (1 if i % 2 == 0 else inner) * math.cos(math.radians(turn + i * 180 / n)), y + r * (1 if i % 2 == 0 else inner) * math.sin(math.radians(turn + i * 180 / n))) for i in range(2 * n)], c)
    def arc(p, x, y, r, a0, a1, wide, c): n = max(8, int(abs(a1 - a0) / 4)); return p.line([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], wide, c)
    def leaf(p, x, y, long, wide, turn, c, vein=None, bend=0.0):
        with p.turned(x, y, turn): S = [(long * t, wide / 2 * math.sin(math.pi * t ** 0.8) + bend * long * t * t) for t in (i / 12 for i in range(13))]; D = [(long * t, -wide / 2 * math.sin(math.pi * t ** 0.8) + bend * long * t * t) for t in (i / 12 for i in range(13))]; p.shape(S + D[::-1], c); vein and p.line([(long * t, bend * long * t * t) for t in (i / 8 for i in range(9))], (long * 0.03, long * 0.008), vein)
        return p
    def waves(p, y, high, long, c, shift=0.0, foot=None): return p.shape([(x, y + high * math.sin((x + shift) / long * 2 * math.pi)) for x in np.linspace(-0.1, p.w + 0.1, 160)] + [(p.w + 0.1, foot if foot is not None else -0.1), (-0.1, foot if foot is not None else -0.1)], c)
    def words(p, text, x, y, high, c, face='anton', at='c', turn=0, much=1.0):
        f = next((q for q in (TYPE / (face + '.ttf'), *sorted(TYPE.glob(face + '*.ttf'))) if q.exists()), None); s = p.size(); F = ImageFont.truetype(str(f), max(6, int(high / 0.72 * s))) if f else ImageFont.load_default(); b = F.getbbox(text); im = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8), 0); ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), text, font=F, fill=255); im = im.rotate(turn, expand=True, resample=Image.Resampling.BICUBIC); X, Y = p.to(x, y); x0, y0 = int(X - (im.width / 2 if at == 'c' else 0 if at == 'l' else im.width)), int(Y - im.height / 2); b = p.part([(x0, y0), (x0 + im.width, y0 + im.height)], 0); b and p.lay(b, im.crop((b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0)), c, much); return p
    # ---- at the end, over the whole sheet
    def arr(p): return np.asarray(p.im).astype('f4')
    def put(p, a): p.im = Image.fromarray(np.clip(a, 0, 255).astype('u1')); return p
    def noise(p, m, seed=0): g = np.random.default_rng(seed + 11); q = max(2, int(p.w / m) + 2), max(2, int(p.h / m) + 2); return np.asarray(Image.fromarray(g.random((q[1], q[0])).astype('f4')).resize((p.W, p.H), Image.Resampling.BICUBIC))
    def mosaic(p, s=0.02, joint='#8f8a80', vary=0.16, wide=0.12):      # little stones in rows that are not quite straight
        a = p.arr(); y, x = np.mgrid[0:p.H, 0:p.W] / p.k; x = x + (p.noise(0.35, 1) - 0.5) * s * 1.6; y = y + (p.noise(0.35, 2) - 0.5) * s * 1.6; j = np.floor(y / s).astype(int); g = np.random.default_rng(5); off = g.random(j.max() + 9)[j]; i = np.floor(x / s + off).astype(int); fx, fy = x / s + off - i, y / s - j; cx = ((i - off + 0.5) * s * p.k).astype(int).clip(0, p.W - 1); cy = ((j + 0.5) * s * p.k).astype(int).clip(0, p.H - 1); h = (np.sin(i * 127.1 + j * 311.7) * 43758.5453) % 1; c = a[cy, cx] * (1 + vary * (h - 0.5) * 2)[..., None] * (1.06 - 0.12 * fy)[..., None]; e = (np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) < wide / 2)[..., None]; return p.put(np.where(e, np.array(rgb(joint)), c))
    def tiles(p, s=0.10, joint='#d8d5cc', wide=0.004): a = p.arr(); y, x = np.mgrid[0:p.H, 0:p.W] / p.k; e = (((x % s) < wide) | ((y % s) < wide))[..., None]; return p.put(np.where(e, np.array(rgb(joint)), a))
    def bricks(p, deep=0.16): a = p.arr(); y, x = np.mgrid[0:p.H, 0:p.W] / p.k; j = np.floor(y / 0.075); fx, fy = ((x / 0.22 + (j % 2) * 0.5) % 1), (y / 0.075) % 1; e = (fx < 0.045) | (fy < 0.13); return p.put(a * (1 - deep * e)[..., None])
    def halftone(p, s=0.02, c='#ffffff', much=0.5): r = p.room; y, x = np.mgrid[r[1]:r[3], r[0]:r[2]] / p.k; u, v = (x + y) / s, (x - y) / s; d = np.hypot(u % 1 - 0.5, v % 1 - 0.5) < 0.30; p.lay(r, Image.fromarray((d * 255 * much).astype('u1')), c); return p
    def weather(p, much=0.3, dust='#a39a88'): a = p.arr(); g = a.mean(2, keepdims=True); n = p.noise(0.5, 3)[..., None]; s = np.asarray(Image.fromarray(np.random.default_rng(9).random((3, max(4, int(p.w / 0.05)))).astype('f4')).resize((p.W, p.H), Image.Resampling.BICUBIC))[..., None]; y = (1 - np.arange(p.H) / p.H)[:, None, None]; a = a + (g - a) * much * 0.35 * n + (np.array(rgb('#ffffff')) - a) * much * 0.10 * n; a *= 1 - much * 0.30 * np.clip(s - 0.55, 0, 1); f = np.exp(-y * p.h / 0.18) * much * 0.7; return p.put(a + (np.array(rgb(dust)) - a) * f * (0.5 + 0.5 * n))
    def grain(p, much=0.05): a = p.arr(); n = p.np.normal(0, 1, (p.H // p.SS, p.W // p.SS, 1)).repeat(p.SS, 0).repeat(p.SS, 1); return p.put(a * (1 + much * n))
    def done(p): return p.im.resize((p.W // p.SS, p.H // p.SS), Image.Resampling.LANCZOS)


def find(id): return next(iter(sorted(WORKS.rglob(id + '.py'))), None)
def run(id):
    f = find(id)
    if not f: print('no picture file for', id); return
    s = importlib.util.spec_from_file_location('art_' + id, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); PICS.mkdir(exist_ok=True, parents=True); parts = getattr(m, 'PARTS', None) or {'': m.SIZE}
    for k, (w, h) in parts.items():
        px = getattr(m, 'PX', 100); p = Sheet(w, h, px[k] if isinstance(px, dict) else px, getattr(m, 'SEED', 1)); m.paint(p, k) if k else m.paint(p); im = p.done(); n = id + ('_' + k if k else ''); im.save(PICS / (n + '.png')); a = np.dstack([np.asarray(im), np.full((im.height, im.width), 255, 'u1')]); (PICS / (n + '.size')).write_text(f'{w} {h}'); (PICS / (n + '.raw')).write_bytes(np.array([im.width, im.height], '<u4').tobytes() + a.tobytes()); import io; b = io.BytesIO(); im.save(b, 'WEBP', quality=78, method=4); print(('LARGE, at most 2,048 dots a side: ' if max(im.size) > 2048 else '') + f'{PICS / (n + ".png")}: {w} x {h} m, {im.width} x {im.height} dots, {len(b.getvalue()) // 1024} KB in the pack')
if __name__ == '__main__':
    ids = sys.argv[1:] or sorted(p.stem for p in WORKS.rglob('*.py') if p.stem[0] != '_')
    for i in ids: run(i)
