# things.py [name ...]: what lies about, hangs and stands in corners: books, magazines, bags, curtains, umbrellas, cushions, bowls of spices, ducts, a round booth. Modelled here
from plib import *
from fittings import text, plate, screw
from lamps import brass, black
from tableware import quad, lerp, silver, F
from plants import Leaves, soil
from PIL import Image, ImageDraw, ImageFont
fnt = lambda z, f='LiberationSerif-Bold.ttf': ImageFont.truetype(F + f, int(z))

# ------------------------------------------------------------------------- books: backs of made-up books, 24 on one picture, shared by all (lib/mats/spines, size 1)
TITLES = 'THE LONG HARBOR|ON BREAD|FIELD NOTES|SALT & SMOKE|A WINTER GARDEN|ATLAS OF RIVERS|THE QUIET ROAD|MODERN HOUSES|SMALL ROOMS|COFFEE|THE ART OF STEW|NORTHERN LIGHT|HOW TO SAIL|PAPER & INK|OLD MAPS|THE ORCHARD|TIDEWATER|RAIN STUDIES|THE GLASS HILL|WILD MUSHROOMS|LETTERS HOME|A BOOK OF KNOTS|THE FERRY|WOOD & JOINT'.split('|')
CLOTH = '#7c2f2a #2b3f52 #d8cdb4 #3c4a3a #1f2022 #b8893d #5a3b52 #e4ddcc #2f5a5a #8a5a34 #a34a2c #34384a #c8bfa8 #4e5b3a #6b2430 #e9e2d2 #27424e #8e8a7e #503a2a #9aa38c #22303c #c26a3a #d9d2c0 #44526a'.split()
def spines():
    d_ = LIB / 'mats' / 'spines'
    if (d_ / 'color.jpg').exists(): return
    d_.mkdir(parents=True, exist_ok=True); S = 1024; im = Image.new('RGB', (S, S)); n = 12; w, h = S / n, S // 2
    for i, (t, c) in enumerate(zip(TITLES, CLOTH)):
        dark = sum(int(c[k:k + 2], 16) for k in (1, 3, 5)) < 330; ink = ('#e6d6a8', '#f1ece0', '#d9b35c')[i % 3] if dark else ('#2a2320', '#7c2a22', '#27424e')[i % 3]; b = Image.new('RGB', (h, int(w) + 1), c); q = ImageDraw.Draw(b); f = fnt((30, 34, 27, 38)[i % 4], ('LiberationSerif-Bold.ttf', 'LiberationSans-Bold.ttf', 'LiberationSerif-Italic.ttf', 'LiberationSans-Regular.ttf')[i % 4])
        while q.textlength(t, font=f) > h * 0.60: f = fnt(f.size - 1, f.path.split('/')[-1])
        q.text((h * 0.44, w / 2), t, font=f, fill=ink, anchor='mm'); k = i % 5
        if k in (0, 3): [q.rectangle((x, 0, x + 3, w), fill=ink) for x in (28, 38, h - 42, h - 32)]
        if k == 1: q.rectangle((h - 96, 0, h - 60, w), fill=ink)
        if k == 2: q.ellipse((h - 74, w / 2 - 16, h - 42, w / 2 + 16), outline=ink, width=3)
        if k == 4: q.line((40, w / 2, 78, w / 2), fill=ink, width=3); q.rectangle((h - 60, w / 2 - 9, h - 42, w / 2 + 9), fill=ink)
        b = b.rotate(-90, expand=True); im.paste(b, (int((i % n) * w), (i // n) * h))
    a = np.asarray(im, float); r = np.random.default_rng(2); a = np.clip(a * (1 + 0.035 * r.standard_normal((S, S, 1))), 0, 255); Image.fromarray(a.astype(np.uint8)).save(d_ / 'color.jpg', quality=93); Image.new('L', (16, 16), 150).save(d_ / 'rough.jpg'); (d_ / 'meta.json').write_text(json.dumps(dict(size=1, what='backs of books, all made up: 12 x 2 on one picture (for coordinates 0..1)', metal=0, dots=1024, rough=0.6, source='own')))
def book_(p, i, t, d, h, M):      # standing, its back toward -y, its left side on x = 0; M moves it to its place
    spines(); c = p.paint(CLOTH[i % 24], 0.62); pg = p.paint('#e9e1cc', 0.9); b = 0.0022; V, Fc, mt = [], [], []; N = 4; arc = [(t * k / N, -0.0035 * math.sin(math.pi * k / N)) for k in range(N + 1)]
    def part(vs, fs, m): o = p.add('bk', [M @ Vector(v) for v in vs], fs, m, uv=False); return o
    sp = part([(x, y, z) for x, y in arc for z in (0, h)], [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(N)], p.mat('spines')); u = sp.data.uv_layers.new(name='uv'); u0, v0 = (i % 12) / 12, 0.5 if i % 24 < 12 else 0.0; [setattr(u.data[l.index], 'uv', (u0 + (0.03 + 0.94 * (l.vertex_index // 2) / N) / 12, v0 + 0.004 + 0.492 * (l.vertex_index % 2))) for l in sp.data.loops]; p.smooth(sp, 60)
    bx = lambda x0, y0, z0, x1, y1, z1: ([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); part(*bx(0, 0, 0, b, d, h), c); part(*bx(t - b, 0, 0, t, d, h), c); q = part(*bx(b, 0.0005, 0.003, t - b, d - 0.004, h - 0.003), pg); top = part([(0, 0, h), (t, 0, h), (t, 0.004, h), (0, 0.004, h)] + [(x, y, h) for x, y in arc[1:-1]][::-1], [(0, *range(4 + N - 2, 3, -1), 1, 2, 3)], c); return p
def row_(p, n0, W, x0=0.0, z=0, lean=True, y=0.0):
    r = p.rnd; x, i = x0, n0
    while x < x0 + W - 0.03:
        t, d, h = r.uniform(0.014, 0.042), r.uniform(0.13, 0.17), r.uniform(0.19, 0.265)
        if x + t > x0 + W: break
        book_(p, i, t, d, h, Matrix.Translation((x, y + r.uniform(-0.006, 0.010), z))); x += t + 0.0006; i += 1 + r.randrange(3)
    if lean: t, h, a = 0.024, 0.23, 14 * D2R; book_(p, i, t, 0.15, h, Matrix.Translation((x + math.sin(a) * h + 0.002, y, z)) @ Matrix.Rotation(-a, 4, 'Y')) if False else book_(p, i, t, 0.15, h, Matrix.Translation((x + 0.0005, y, z + t * math.sin(a) * 0)) @ Matrix.Rotation(-a * 0, 4, 'Y'))
    return x
def row_books(n): p = P(n); row_(p, 3, 0.33, -0.18); o = p.join(); p.move(o, y=-0.075); p.save('a foot of books standing, backs toward -y', solid=None, at='table')
def row_books_b(n): p = P(n); row_(p, 14, 0.52, -0.28); o = p.join(); p.move(o, y=-0.075); p.save('half a meter of books standing, backs toward -y', solid=None, at='table')
def flat_book(p, i, w, d, t, z, a, x=0, y=0): book_(p, i, t, w, d, Matrix.Translation((x, y, z + 0)) @ Matrix.Rotation(a * D2R, 4, 'Z') @ Matrix.Translation((-d / 2, -w / 2, 0)) @ Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, t), (0, 0, 0, 1))))
def books_stack(n): p = P(n); flat_book(p, 5, 0.20, 0.28, 0.034, 0, 4); flat_book(p, 8, 0.18, 0.25, 0.026, 0.0345, -7); flat_book(p, 20, 0.15, 0.22, 0.021, 0.061, 12); p.lathe('b', [[0, 0.0825], [0.018, 0.0825], [0.034, 0.094], [0.041, 0.112], [0.0395, 0.112], [0.032, 0.0955], [0, 0.0865]], p.paint('#c98d6a', 0.55, slot='tile'), at=(0.02, 0.01, 0), n=28, angle=60); p.save('three books lying, a small bowl on top', solid=None, at='table')
def book(n): p = P(n); flat_book(p, 10, 0.15, 0.215, 0.022, 0, 0); p.save('book lying', solid=None, at='table')
def book_open(n):
    p = P(n); pg = p.paint('#eee7d6', 0.85); c = p.paint(CLOTH[8], 0.6); p.box('c', -0.152, -0.108, 0, 0.152, 0.108, 0.003, c, 0.0008, 1); N = 9
    for s in (-1, 1):
        prof = [(s * 0.147 * k / N, 0.003 + 0.017 * (1 - (k / N) ** 2.2) * min(1, (k / N) * 7 + 0.15) + 0.001) for k in range(N + 1)]; V = [(x, y, z) for x, z in prof for y in (-0.104, 0.104)]; F_ = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) if s > 0 else (2 * k + 1, 2 * k + 3, 2 * k + 2, 2 * k) for k in range(N)]; p.add('pg', V, F_, pg, smooth=True); [p.add('e', [(x, y, z) for x, z in prof] + [(x, y, 0.003) for x, z in prof], [tuple((k, k + 1, N + 2 + k, N + 1 + k)[::(-1 if (y < 0) == (s > 0) else 1)]) for k in range(N)], pg) for y in (-0.104, 0.104)]
        for j in range(15): y = 0.082 - j * 0.0112; k0, k1 = 0.16, (0.90 if j % 5 != 4 else 0.55); q = lambda t: (s * 0.147 * t, 0.0044 + 0.017 * (1 - t ** 2.2) * min(1, t * 7 + 0.15) + 0.0006); a, b, m_ = q(k0), q(k1), q((k0 + k1) / 2); p.add('l', [(a[0], y - 0.0016, a[1]), (a[0], y + 0.0016, a[1]), (m_[0], y - 0.0016, m_[1]), (m_[0], y + 0.0016, m_[1]), (b[0], y - 0.0016, b[1]), (b[0], y + 0.0016, b[1])], [(0, 2, 3, 1), (2, 4, 5, 3)] if s > 0 else [(1, 3, 2, 0), (3, 5, 4, 2)], p.paint('#8b857a', 0.9))
    p.save('open book', solid=None, at='table')

def covers():      # six covers of made-up magazines on one picture (lib/mats/covers, size 1: 3 x 2)
    d_ = LIB / 'mats' / 'covers'
    if (d_ / 'color.jpg').exists(): return
    d_.mkdir(parents=True, exist_ok=True); W, H = 340, 512; im = Image.new('RGB', (1020, 1024)); names = ('NORTH', 'TABLE', 'HOUSE', 'RIDE', 'GARDEN', 'FORM'); pal = (('#d9e0de', '#27424e', '#c96f3f'), ('#efe6d3', '#7c2a22', '#b8893d'), ('#c9c2b2', '#2b2f33', '#e9e2d2'), ('#24313c', '#e8ddc4', '#c94f2f'), ('#b9c7a8', '#2f4a30', '#e6b9a8'), ('#e9e7e1', '#17181a', '#d1452f'))
    for i, nm in enumerate(names):
        a, b, c = pal[i]; q = Image.new('RGB', (W, H), a); d = ImageDraw.Draw(q)
        if i == 0: d.polygon([(0, 400), (90, 230), (150, 310), (240, 170), (340, 330), (340, 512), (0, 512)], fill=b); d.ellipse((220, 90, 290, 160), fill=c)
        if i == 1: d.ellipse((50, 180, 290, 420), fill='#f7f3ea', outline=b, width=6); d.ellipse((95, 225, 245, 375), fill=c); d.ellipse((130, 255, 210, 335), fill=b)
        if i == 2: d.polygon([(40, 320), (170, 200), (300, 320)], fill=b); d.rectangle((70, 320, 270, 470), fill=c); d.rectangle((150, 380, 200, 470), fill=b)
        if i == 3: [d.line((0, 220 + k * 34, 340, 140 + k * 52), fill=(c if k % 2 else b), width=12) for k in range(8)]
        if i == 4: [d.ellipse((30 + 95 * (k % 3), 170 + 105 * (k // 3), 120 + 95 * (k % 3), 260 + 105 * (k // 3)), fill=(b, c, '#efe9d6')[(k + k // 3) % 3]) for k in range(9)]
        if i == 5: d.rectangle((60, 170, 200, 440), fill=b); d.ellipse((130, 230, 300, 400), fill=c)
        z = 96
        while d.textlength(nm, font=fnt(z)) > W * 0.86: z -= 2
        d.text((W / 2, 72), nm, font=fnt(z), fill=b, anchor='mm'); d.text((W / 2, 490), 'No. %d' % (12 + 7 * i), font=fnt(17, 'LiberationSans-Regular.ttf'), fill=b if i not in (0, 3) else '#ffffff', anchor='mm'); im.paste(q, ((i % 3) * W, (i // 3) * H))
    im.resize((1024, 1024)).save(d_ / 'color.jpg', quality=92); Image.new('L', (16, 16), 85).save(d_ / 'rough.jpg'); (d_ / 'meta.json').write_text(json.dumps(dict(size=1, what='covers of magazines, all made up: 3 x 2 on one picture (for coordinates 0..1)', metal=0, dots=512, rough=0.33, source='own')))
def mag(p, i, x, y, z, a):
    covers(); w, h = 0.21, 0.28; o = p.box('m', -w / 2, -h / 2, 0, w / 2, h / 2, 0.004, p.paint('#ece7db', 0.7), 0); N = 6; V = [(-w / 2 + w * k / N, s * h / 2, 0.0042 + 0.0016 * math.sin(math.pi * k / N) + (0.003 * ((k / N) ** 3))) for k in range(N + 1) for s in (-1, 1)]; c = p.add('c', V, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(N)], p.mat('covers'), smooth=True, uv=False); u = c.data.uv_layers.new(name='uv'); [setattr(u.data[l.index], 'uv', (((i % 3) + 0.004 + 0.992 * (l.vertex_index // 2) / N) / 3, (1 - i // 3) / 2 + (0.002 + 0.996 * (l.vertex_index % 2)) / 2)) for l in c.data.loops]; [p.move(q, rz=a) for q in (o, c)]; [p.move(q, x=x, y=y, z=z) for q in (o, c)]
def magazine(n): p = P(n); mag(p, 0, -0.02, 0.0, 0, 6); mag(p, 1, 0.015, -0.01, 0.0072, -9); mag(p, 4, 0.0, 0.012, 0.0144, 16); p.save('three magazines', solid=None, at='table')
def magazine_one(n): p = P(n); mag(p, 2, 0, 0, 0, 0); p.save('one magazine', solid=None, at='table')

def phone(n): p = P(n); p.slab('b', 0.072, 0.148, 0.0078, p.paint('#1c1d20', 0.25, 0.4), r=0.010, n=5, bevel=0.002); p.slab('g', 0.069, 0.145, 0.0004, p.paint('#050608', 0.03), r=0.009, n=5, bevel=0, at=(0, 0, 0.0078)); p.save('phone lying, its screen dark', solid=None, at='table')
def keys_bowl(n):
    p = P(n); r = p.rnd; p.lathe('b', [[0, 0], [0.035, 0], [0.037, 0.003], [0.062, 0.020], [0.080, 0.046], [0.0775, 0.0465], [0.058, 0.023], [0, 0.007]], p.paint('#51645e', 0.25, coat=0.4, slot='tile'), n=36, angle=60); b, s = p.mat('brass'), silver(p); p.pipe('rg', [(0.014 * math.cos(a) + 0.005, 0.014 * math.sin(a), 0.022 + 0.004 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], 0.0009, s, 4, cyclic=True, res=1)
    for i in range(4): a = i * 1.5 + 0.4; L = [p.lathe('h', [[0.0035, 0], [0.0105, 0], [0.0105, 0.002], [0.0035, 0.002]], b if i % 2 else s, n=14), p.box('k', -0.0032, 0.008, 0, 0.0032, 0.040, 0.0018, b if i % 2 else s)] + [p.box('t', 0.003, 0.018 + j * 0.006, 0, 0.0055 - 0.001 * (j % 2), 0.021 + j * 0.006, 0.0018, b if i % 2 else s) for j in range(3)]; [p.move(q, rz=a / D2R, rx=r.uniform(-14, 14)) for q in L]; [p.move(q, x=0.005 + 0.012 * math.cos(a + 1.57), y=0.012 * math.sin(a + 1.57), z=0.015 + i * 0.003) for q in L]
    p.save('keys in a bowl', solid=None, at='table')
def candle_jar(n): p = P(n); p.lathe('g', [[0, 0], [0.036, 0], [0.039, 0.003], [0.039, 0.086], [0.0365, 0.086], [0.0365, 0.006], [0, 0.005]], p.glass('#e9e2d4'), n=36, angle=50); p.lathe('w', [[0, 0.0055], [0.036, 0.0065], [0.036, 0.060], [0.020, 0.0588], [0, 0.0585]], p.sort(p.paint('#efe6d3', 0.5), 'wax'), n=28, angle=50); p.pipe('k', [(0, 0, 0.058), (0.0005, 0, 0.066)], 0.0008, p.paint('#1a120c', 0.9), 4, res=1); V = [(0.0395 * math.cos(a), 0.0395 * math.sin(a), z) for a in np.linspace(-2.3, -0.84, 9) for z in (0.022, 0.060)]; p.add('l', V, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(8)], p.paint('#f2ede1', 0.8), smooth=True); V = [(0.0397 * math.cos(a), 0.0397 * math.sin(a), z) for a in np.linspace(-1.9, -1.24, 5) for z in (0.040, 0.0435)]; p.add('l2', V, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(4)], p.paint('#2a2a2a', 0.8), smooth=True); p.save('scented candle in a glass', solid=None, at='table')

# ------------------------------------------------------------------------- bowls and jars for the counters of spice and salsa
def spice_bowls(n):
    p = P(n); r = p.rnd; b = p.paint('#e6ddca', 0.3, slot='tile'); 
    for i, (x, y, c) in enumerate(((-0.09, 0.035, '#d9a01c'), (0.0, 0.04, '#9c2c16'), (0.09, 0.03, '#6b4a2a'), (-0.045, -0.045, '#5f1a22'), (0.048, -0.045, '#8d8a3c'))): p.lathe('b', [[0, 0], [0.020, 0], [0.022, 0.002], [0.036, 0.018], [0.041, 0.034], [0.0392, 0.0345], [0.033, 0.019], [0, 0.007]], b, at=(x, y, 0), n=26, angle=60); p.lathe('s', [[0.0375, 0.028], [0.026, 0.036], [0.012, 0.044], [0, 0.047]], p.paint(c, 0.95), at=(x, y, 0), n=18, angle=180)
    p.save('five bowls of ground spices', solid=None, at='table')
def mortar(n): p = P(n); m = p.paint('#5b5d5e', 0.75); p.lathe('m', [[0, 0], [0.052, 0], [0.056, 0.004], [0.050, 0.020], [0.062, 0.050], [0.072, 0.090], [0.071, 0.096], [0.062, 0.096], [0.052, 0.050], [0.030, 0.026], [0, 0.022]], m, n=36, angle=60); p.bar('ps', [(0.006, 0, 0.030), (0.022, 0.004, 0.075), (0.050, 0.012, 0.145), (0.056, 0.014, 0.162)], [[0.036, 0.036], [0.024, 0.024], [0.027, 0.027], [0.018, 0.018]], m, up=(0, 1, 0), n=12, round_=1, res=3); p.save('stone mortar with its pestle', solid=None, at='table')
def tortilla_press(n): p = P(n); m = p.mat('steel_black', rough=1.25); p.lathe('a', [[0, 0.010], [0.098, 0.010], [0.100, 0.013], [0.100, 0.020], [0, 0.020]], m, n=40); q = [p.lathe('b', [[0, 0], [0.098, 0], [0.100, 0.003], [0.100, 0.010], [0, 0.012]], m, n=40), p.bar('r', [(0, -0.09, 0.012), (0, 0.10, 0.014)], [[0.018, 0.010], [0.018, 0.010]], m, up=(0, 0, 1), n=8, res=1)]; [p.move(o, rx=-34, about=(0, 0.112, 0)) for o in q]; [p.move(o, z=0.0225) for o in q]; p.bar('h', [(0, -0.115, 0.016), (0, -0.135, 0.060), (0, -0.06, 0.150), (0, 0.03, 0.215)], [[0.020, 0.012], [0.018, 0.012], [0.016, 0.014], [0.020, 0.018]], m, n=8, res=3); [p.lathe('f', [[0, 0], [0.010, 0], [0.012, 0.010]], m, at=(0.075 * math.cos(a), 0.075 * math.sin(a), 0), n=10) for a in (0.8, 2.3, 3.9, 5.5)]; p.box('hg', -0.03, 0.098, 0.008, 0.03, 0.124, 0.034, m, 0.003, 1); p.save('iron tortilla press', solid=None, at='table')
def jar_kimchi(n):
    p = P(n); r = p.rnd; p.lathe('g', [[0, 0], [0.056, 0], [0.060, 0.005], [0.060, 0.145], [0.052, 0.162], [0.050, 0.172], [0.0485, 0.172], [0.0485, 0.162], [0.0575, 0.144], [0.0575, 0.008], [0, 0.006]], p.glass('#f2f6f3'), n=32, angle=50); p.lathe('k', [[0, 0.007], [0.0565, 0.009], [0.0565, 0.138], [0.03, 0.142], [0, 0.140]], p.paint('#a83a1c', 0.25), n=26); cs = ('#c9542a', '#d98a4a', '#8c2412', '#d9c08a', '#6f7d3a')
    for i in range(46): a, z = r.uniform(0, 6.28), r.uniform(0.014, 0.130); w, h = r.uniform(0.010, 0.022), r.uniform(0.012, 0.028); R = 0.0570; V = [(R * math.cos(a + u * w / R / 2), R * math.sin(a + u * w / R / 2), z + v * h / 2 + 0.3 * u * h * ((i % 3) - 1)) for u, v in ((-1, -1), (1, -0.7), (0.8, 1), (-0.7, 0.8))]; p.add('c', V, [(0, 1, 2, 3)], p.paint(cs[i % 5], 0.3))
    p.lathe('l', [[0, 0.170], [0.0535, 0.170], [0.0545, 0.173], [0.0545, 0.188], [0.052, 0.191], [0, 0.191]], p.paint('#c9382a', 0.4), n=32); p.save('jar of kimchi', solid=None, at='table')
def menu_clipboards(n):
    p = P(n); w = p.mat('wood_oak', tint='#80593c', slot='wood'); s = silver(p); r = p.rnd; p.slab('b', 0.30, 0.16, 0.018, w, r=0.006, n=3, along='x'); p.slab('bk', 0.30, 0.012, 0.13, w, r=0.004, n=2, at=(0, 0.066, 0.016), along='x'); p.slab('fr', 0.30, 0.012, 0.05, w, r=0.004, n=2, at=(0, -0.066, 0.016), along='x')
    for i in range(5): L = [p.box('c', -0.118, -0.0015, 0, 0.118, 0.0015, 0.32, p.mat('wood_ply', tint='#a9825a'), 0.0008, 1), p.box('p', -0.108, -0.0022, 0.012, 0.108, -0.0016, 0.292, p.paint('#f1ede3', 0.8)), p.box('k', -0.045, -0.009, 0.290, 0.045, -0.001, 0.312, s, 0.003, 1)]; [p.move(q, rx=-9 - i * 0.9) for q in L]; [p.move(q, y=-0.048 + i * 0.022, z=0.0185, x=r.uniform(-0.012, 0.012)) for q in L]; f = quad(p, (-0.104, -0.0024, 0.016), (0.104, -0.0024, 0.016), (0.104, -0.0024, 0.286), (-0.104, -0.0024, 0.286), p.slot('menu', 0.208, 0.27, rough=0.7)) if i == 0 else None; f and (p.move(f, rx=-9), p.move(f, y=-0.048, z=0.0185))
    p.save('menus on clipboards in a stand (slot menu on the first)', solid=None, at='table')

def plume(p):      # one dry plume of pampas grass: hundreds of fine strands that leave the stalk upward and droop
    W, H = 256, 512; r = np.random.default_rng(8); S = 3; im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cols = ((206, 184, 146), (226, 207, 172), (184, 160, 122), (238, 224, 196))
    for i in range(1500):
        t = r.random() ** 0.85; y = 0.04 + 0.90 * t; side = r.choice((-1, 1)); L = (0.42 * math.sin(math.pi * min(1, 0.10 + 0.90 * t)) ** 0.8 + 0.06) * r.uniform(0.45, 1.0); a = r.uniform(0.9, 1.45) - 0.35 * t; pts = []; x0 = 0.5 + r.normal() * 0.010
        for k in range(7): q = k / 6; pts.append(((x0 + side * L * 0.95 * math.cos(a) * q * (1 + 0.4 * q)) * W * S, (1 - (y + 0.42 * L * math.sin(a) * q - 0.16 * L * q * q * (1 + side * 0.1))) * H * S))
        c = cols[r.integers(0, 4)]; g = r.uniform(0.80, 1.08); d.line(pts, fill=(*[int(min(255, v * g)) for v in c], 255), width=int(r.integers(2, 5)))
    im = im.resize((W, H), Image.LANCZOS); a = np.asarray(im).astype(float); al = a[..., 3] > 90; m = np.array([214, 194, 158.0]); rgb = np.where(a[..., 3:] > 8, a[..., :3], m); return p.pics('plume', Image.fromarray(np.dstack([rgb, al * 255.0]).astype(np.uint8), 'RGBA'), rough=Image.new('L', (8, 8), 235), alpha=1, two=1)
def vase_pampas(n):      # a floor vase with dry plumes
    p = P(n); r = p.rnd; pm = plume(p); PV, PF, PU = [], [], []
    def card(at, d, L, w, u, bend):
        d = d.normalized(); sd = d.cross(u).normalized(); c = Vector(at); k0 = len(PV); n_ = 4
        for j in range(n_ + 1):
            for s in (-1, 1): PV.append(tuple(c + sd * s * w / 2)); PU.append((0.5 + s * 0.5, j / n_))
            d = (Matrix.Rotation(-bend / n_, 3, sd) @ d).normalized(); c = c + d * L / n_
        PF.extend((k0 + 2 * j, k0 + 2 * j + 1, k0 + 2 * j + 3, k0 + 2 * j + 2) for j in range(n_))
    p.lathe('v', [[0, 0], [0.090, 0], [0.098, 0.006], [0.135, 0.12], [0.145, 0.24], [0.120, 0.38], [0.070, 0.47], [0.055, 0.50], [0.055, 0.535], [0.064, 0.552], [0.060, 0.553], [0.048, 0.535]], p.paint('#b9ad98', 0.8, slot='tile'), n=48, angle=80); s = p.paint('#b79b6a', 0.85)
    for i in range(13):
        a = i * 2.399; q = 0.10 + 0.34 * math.sqrt(i / 13); H = r.uniform(1.15, 1.45) - 0.25 * (i / 13); t = Vector((q * math.cos(a), q * math.sin(a), H)); b = Vector((0.02 * math.cos(a), 0.02 * math.sin(a), 0.45)); m = b.lerp(t, 0.55) - Vector((math.cos(a), math.sin(a), 0)) * 0.05; p.pipe('s', [tuple(b), tuple(m), tuple(t)], 0.0024, s, 4, res=3); d = (t - m).normalized(); L = r.uniform(0.34, 0.46)
        for k in range(3): u = Matrix.Rotation(k * math.pi / 3, 3, d) @ d.orthogonal().normalized(); card(t - d * 0.05, d, L, L * 0.46, u, 0.0 if k else 0.12)
    o = p.add('plumes', PV, PF, pm, smooth=True, uv=False); u = o.data.uv_layers.new(name='uv'); [setattr(u.data[l.index], 'uv', PU[l.vertex_index]) for l in o.data.loops]; p.save('floor vase with dry pampas grass, 1.8 m', solid=[[-0.15, -0.15, 0.15, 0.15, 1.2]])

# ------------------------------------------------------------------------- cloth that hangs and lies
def drape(p, w, h, folds, amp, m, z0, y=0.0, pinch=None, seed=1, nx=None, nz=16, flare=1.25, x=0.0):      # a curtain hanging from z0: its folds drawn, not simulated. pinch: (height, how narrow, to which side): held together there
    r = np.random.default_rng(seed); nx = nx or folds * 8; ph = r.uniform(-0.5, 0.5, folds * 2 + 4); aw = r.uniform(0.7, 1.3, folds * 2 + 4); V, U, Fc = [], [], []
    for j in range(nz + 1):
        t = j / nz; z = z0 - h * t; k = 0.55 + 0.45 * min(1, t * 3); wd, off = w, 0.0
        if pinch: q = (z0 - h * t - pinch[0]) / (0.55 if t * h < z0 - pinch[0] else 0.42); f = math.exp(-q * q * 1.6); wd = w * (1 - (1 - pinch[1]) * f); off = pinch[2] * (w - wd) / 2
        for i in range(nx + 1):
            s = i / nx; a = s * folds * 2 * math.pi; q = int(s * folds); d = amp * k * aw[q] * math.sin(a + ph[q] * 0.6 * math.sin(math.pi * ((s * folds) % 1)) + 0.35 * math.sin(t * 3 + q)) * (1 + (flare - 1) * t); V.append((x + off + (s - 0.5) * wd + 0.18 * amp * math.sin(2 * a), y + d * (1.0 if not pinch else (0.6 + 0.9 * wd / w)), z + (0.004 * math.sin(a * 0.5 + 1) if j == nz else 0))); U.append((s * w * 1.9, -h * t))
    for j in range(nz):
        for i in range(nx): b = j * (nx + 1) + i; Fc.append((b, b + nx + 1, b + nx + 2, b + 1))
    o = p.add('cu', V, Fc, p.two(m), uv=False); u = o.data.uv_layers.new(name='uv'); [setattr(u.data[l.index], 'uv', U[l.vertex_index]) for l in o.data.loops]; return p.smooth(o, 180)
def rod(p, x0, x1, z, m, y=-0.07, k=10):
    p.pipe('rod', [(x0, y, z), (x1, y, z)], 0.0125, m, 12, res=1)
    for x, s in ((x0, -1), (x1, 1)): q = p.lathe('fi', [[0.0125, 0], [0.020, 0.004], [0.022, 0.018], [0.014, 0.034], [0, 0.038]], m, n=16); p.move(q, ry=90 * s); p.move(q, x=x, y=y, z=z)
    for x in (x0 + 0.05, x1 - 0.05): p.pipe('br', [(x, 0, z - 0.02), (x, y, z - 0.014)], 0.006, m, 8, res=1); plate(p, 0.03, 0.06, 0.004, m, r=0.01, bevel=0.001, x=x, z=z - 0.02)
def rings(p, xs, z, m, y=-0.07): [p.pipe('ri', [(x, y + 0.019 * math.cos(a), z - 0.005 + 0.019 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], 0.0017, m, 4, cyclic=True, res=1) for x in xs]
def curtain(n): p = P(n); m = p.mat('linen', tint='#d9cfbd', slot='cloth'); z = 2.45; b = brass(p); rod(p, -0.55, 0.55, z, b); rings(p, np.linspace(-0.44, 0.44, 8), z, b); drape(p, 0.95, 2.38, 7, 0.036, m, z - 0.03, y=-0.07, pinch=(1.05, 0.30, -1), nz=20); p.lathe('tb', [[0.150, 1.030], [0.152, 1.05], [0.150, 1.070]], m, n=24).data.transform(Matrix.Translation((-0.335, -0.07, 0)) @ Matrix.Diagonal((1, 0.42, 1, 1))); p.save('curtain on its rod 1.0 x 2.4, drawn aside to the left (origin on the floor at the wall)', solid=None, at='wall')
def curtain_closed(n): p = P(n); m = p.mat('linen', tint='#d9cfbd', slot='cloth'); z = 2.45; b = brass(p); rod(p, -0.75, 0.75, z, b); rings(p, np.linspace(-0.66, 0.66, 12), z, b); drape(p, 1.40, 2.38, 11, 0.030, m, z - 0.03, y=-0.07); p.save('curtain on its rod 1.4 x 2.4, closed (origin on the floor at the wall)', solid=None, at='wall')
def curtain_sheer(n): p = P(n); m = p.mat('linen', tint='#ffffff', slot='cloth'); z = 2.45; k = black(p); rod(p, -0.75, 0.75, z, k); drape(p, 1.40, 2.40, 13, 0.026, m, z - 0.012, y=-0.07); p.save('thin white curtain 1.4 x 2.4, closed (origin on the floor at the wall)', solid=None, at='wall')
def blind(n): p = P(n); m = p.mat('canvas', tint='#e6e0d2', slot='cloth'); q = p.lathe('t', [[0, -0.5], [0.024, -0.5], [0.024, 0.5], [0, 0.5]], m, n=20); p.move(q, ry=90); p.move(q, y=-0.035, z=0); p.box('s', -0.49, -0.0600, -0.80, 0.49, -0.0588, 0.0, m); p.box('b', -0.49, -0.066, -0.815, 0.49, -0.052, -0.79, p.paint('#efece5', 0.5), 0.003, 1); [p.box('e', x - 0.004, -0.064, -0.034, x + 0.004, 0, 0.034, p.paint('#dedbd3', 0.45), 0.003, 1) for x in (-0.506, 0.506)]; p.pipe('ch', [(0.515, -0.05, 0.02), (0.515, -0.05, -0.62)], 0.0016, p.paint('#e9e7e1', 0.5), 4, res=1); p.save('roller blind 1.0 m, drawn down 0.8 m (origin at its upper edge at the wall)', solid=None, at='wall')
def towel(n):
    p = P(n); c = p.paint('#c9c9c6', 0.2, 1.0, slot='metal'); p.pipe('r', [(-0.30, -0.07, 0), (0.30, -0.07, 0)], 0.008, c, 12, res=1); [(p.pipe('a', [(x, 0, 0), (x, -0.07, 0)], 0.008, c, 10, res=1), plate(p, 0.045, 0.045, 0.006, c, r=0.02, bevel=0.0015, x=x)) for x in (-0.285, 0.285)]; m = p.two(p.mat('terry', tint='#dfe3e0', slot='cloth')); V, U, Fc = [], [], []; path = [(-0.0835 - 0.004 * math.sin(k * 0.9), -0.62 + 0.62 * k / 9) for k in range(9)] + [(-0.0835, -0.004), (-0.080, 0.0085), (-0.070, 0.0125), (-0.060, 0.0085), (-0.0565, -0.004)] + [(-0.0565 + 0.003 * math.sin(k), -0.50 * k / 7) for k in range(1, 8)]; nx = 12
    for j, (y, z) in enumerate(path): [(V.append((-0.20 + 0.40 * i / nx, y + 0.0035 * math.sin(i * 1.1 + 0.4 * j) * min(1, abs(z) * 5), z)), U.append((0.4 * i / nx, j * 0.05))) for i in range(nx + 1)]
    Fc = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(len(path) - 1) for i in range(nx)]; o = p.add('t', V, Fc, m, uv=False); u = o.data.uv_layers.new(name='uv'); [setattr(u.data[l.index], 'uv', U[l.vertex_index]) for l in o.data.loops]; q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = 0.006; q.offset = 0; p.apply(o); p.smooth(o, 70); p.save('towel on its rail 0.6', solid=None, at='wall')
def towels(n):
    p = P(n); r = p.rnd; z = 0
    for i, c in enumerate(('#e9e6de', '#dfe3e0', '#c9d2cc', '#e9e6de')): h = 0.052; m = p.mat('terry', tint=c, slot='cloth' if i == 1 else None); [p.slab('t', 0.33 - 0.004 * k, 0.24, h / 3, m, r=0.004, n=2, bevel=h / 7, seg=3, at=(r.uniform(-0.004, 0.004), r.uniform(-0.004, 0.004), z + k * h / 3.05), along='x') for k in range(3)]; z += h
    p.save('four folded towels', solid=None, at='table')
def pillow_(p, w, d, h, m, at=(0, 0, 0), **k):      # a cushion with pointed corners and a welt
    N = 14; V, Fc, idx = [], [], {}
    for s in (1, -1):
        for i in range(N + 1):
            for j in range(N + 1):
                u, v = i / N * 2 - 1, j / N * 2 - 1; e = 1 - 0.055 * (1 - u * u) * 0 ; px = u * (1 - 0.075 * (1 - v * v) * abs(u) ** 3); py = v * (1 - 0.075 * (1 - u * u) * abs(v) ** 3); f = max(0, (1 - u ** 4) * (1 - v ** 4)) ** 0.42
                if s < 0 and (i in (0, N) or j in (0, N)): idx[s, i, j] = idx[1, i, j]; continue
                idx[s, i, j] = len(V); V.append((px * w / 2, py * d / 2, s * h / 2 * f + 0.010 * math.sin(u * 5 + v * 3 + s) * f))
        for i in range(N):
            for j in range(N): q = [idx[s, i, j], idx[s, i + 1, j], idx[s, i + 1, j + 1], idx[s, i, j + 1]]; Fc.append(tuple(q if s > 0 else q[::-1]))
    o = p.add('pi', V, Fc, m, uv=False); p.smooth(o, 120); p.grain(o, 'y'); return o
def pillow(n): p = P(n); o = pillow_(p, 0.46, 0.46, 0.15, p.mat('linen', tint='#b8a88c', slot='cloth')); p.move(o, z=0.075); p.save('cushion 0.46, lying', solid=None, at='table')
def pillow_b(n): p = P(n); o = pillow_(p, 0.55, 0.34, 0.13, p.mat('velvet', tint='#7c4a3a', slot='seat')); p.move(o, z=0.065); p.save('long cushion 0.55 x 0.34, velvet, lying', solid=None, at='table')
def pillow_up(n): p = P(n); o = pillow_(p, 0.46, 0.46, 0.15, p.mat('wool', tint='#cfc6b4', slot='cloth')); p.move(o, rx=72); p.move(o, z=0.232); p.save('cushion 0.46, leaning back', solid=None, at='floor')
def bench_cushion(n): p = P(n); m = p.mat('leather', tint='#7a4a2c', slot='seat'); p.cushion('c', 1.2, 0.46, 0.085, m, r=0.035, puff=0.30, n=22, pipe=m); p.save('seat cushion 1.2 x 0.46 for a bench', solid=None, at='table')
def bench_back(n): p = P(n); m = p.mat('leather', tint='#7a4a2c', slot='seat'); c = p.cushion('c', 1.2, 0.42, 0.075, m, r=0.035, puff=0.30, n=22, pipe=m); [p.move(o, rx=78) for o in p.all()]; b = [v.co.z for o in p.all() for v in o.data.vertices]; [p.move(o, z=-min(b)) for o in p.all()]; p.save('back cushion 1.2 x 0.42 for a bench, leaning back', solid=None, at='floor')

def booth_round(n, R=1.02, arc=210):      # a curved bench with upright channels, open toward -y; the table (up to 1.1) stands in its middle
    p = P(n); m, w = p.mat('leather', tint='#38463a', slot='seat'), p.mat('wood_oak', tint='#4a3022', slot='wood'); a0, a1 = (90 - arc / 2) * D2R, (90 + arc / 2) * D2R; N = 26
    def ring(prof, mat, seg, name, bulge=0.0, ch=0, cap=True):
        V, Fc = [], []; k = len(prof)
        for i in range(seg + 1):
            a = a0 + (a1 - a0) * i / seg; f = abs(math.sin(math.pi * ((i / seg * ch) % 1))) ** 0.5 if ch else 0
            for r, z, b in prof: q = r - b * bulge * f; V.append((q * math.cos(a), q * math.sin(a), z))
        Fc = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(seg) for j in range(k - 1)] + ([tuple(range(k)), tuple(seg * k + j for j in reversed(range(k)))] if cap else []); o = p.add(name, V, Fc, mat, uv=False); p.outward(o) if cap else None; p.smooth(o, 50); u = o.data.uv_layers.new(name='uv'); L = np.cumsum([0] + [math.dist(prof[j][:2], prof[j + 1][:2]) for j in range(k - 1)]); [setattr(u.data[l.index], 'uv', ((l.vertex_index // k) / seg * arc * D2R * R, float(L[l.vertex_index % k]))) for l in o.data.loops]; return o
    ring([(R + 0.02, 0.06, 0), (R + 0.02, 0.40, 0), (R + 0.52, 0.40, 0), (R + 0.52, 0.06, 0), (R + 0.02, 0.06, 0)], w, 40, 'base'); ring([(R + 0.07, 0, 0), (R + 0.07, 0.06, 0), (R + 0.50, 0.06, 0), (R + 0.50, 0, 0), (R + 0.07, 0, 0)], p.paint('#141414', 0.7), 30, 'kick'); ring([(R + 0.03, 0.40, 0), (R - 0.01, 0.415, 0), (R - 0.02, 0.445, 0), (R + 0.0, 0.472, 0), (R + 0.06, 0.482, 0), (R + 0.24, 0.480, 0), (R + 0.42, 0.468, 0), (R + 0.46, 0.40, 0)], m, 52, 'seat')
    ring([(R + 0.40, 0.45, 0), (R + 0.385, 0.50, 0.6), (R + 0.405, 0.70, 1), (R + 0.440, 0.92, 1), (R + 0.462, 1.03, 0.7), (R + 0.485, 1.065, 0.2), (R + 0.515, 1.065, 0), (R + 0.545, 1.03, 0), (R + 0.545, 0.40, 0), (R + 0.40, 0.40, 0)], m, N * 5, 'back', bulge=0.030, ch=N); ring([(R + 0.545, 0.06, 0), (R + 0.565, 0.06, 0), (R + 0.565, 1.02, 0), (R + 0.545, 1.02, 0), (R + 0.545, 0.06, 0)], w, 40, 'outer')
    pts = [(math.cos(a) * (R + 0.30), math.sin(a) * (R + 0.30)) for a in np.linspace(a0, a1, 9)]; p.save('round booth for a table up to 1.1 (its middle is the origin), open toward -y, outside radius %.2f' % (R + 0.565), solid=[[x - 0.27, y - 0.27, x + 0.27, y + 0.27, 1.05] for x, y in pts], seats=[[round(math.cos(a) * (R + 0.18), 3), round(math.sin(a) * (R + 0.18), 3), 0.48, round((270 - a / D2R) % 360, 1)] for a in np.linspace(a0 + 0.35, a1 - 0.35, 5)])

# ------------------------------------------------------------------------- in corners and by the door
def high_chair(n):
    p = P(n); w = p.mat('wood_oak', tint='#b98a5a', slot='wood'); L = {}
    for sx in (-1, 1):
        for sy in (-1, 1): L[sx, sy] = lambda z, sx=sx, sy=sy: (sx * (0.235 - 0.055 * z / 0.72), sy * (0.235 - 0.075 * z / 0.72), z); p.bar('l', [L[sx, sy](0), L[sx, sy](0.74 if sy < 0 else 0.76)], [[0.034, 0.028]] * 2, w, res=1, n=8, round_=0.25)
    def rail_(a, b, s=(0.030, 0.018), up=(0, 0, 1)): p.bar('r', [a, b], [s] * 2, w, up=up, res=1, n=8, round_=0.2)
    for z in (0.16, 0.50, 0.70): [rail_(L[sx, -1](z), L[sx, 1](z), (0.018, 0.034)) for sx in (-1, 1)]
    for z in (0.22, 0.50): rail_(L[-1, -1](z), L[1, -1](z), (0.018, 0.036)); 
    for z in (0.30, 0.50, 0.735): rail_(L[-1, 1](z), L[1, 1](z), (0.020, 0.044))
    [rail_((x, L[1, 1](0.51)[1], 0.51), (x, L[1, 1](0.72)[1], 0.72), (0.020, 0.010), (0, 1, 0)) for x in (-0.10, -0.035, 0.035, 0.10)]; p.slab('s', 0.36, 0.30, 0.016, w, r=0.02, n=3, bevel=0.003, at=(0, 0.0, 0.515), along='x'); rail_((L[-1, -1](0.70)[0] - 0.02, L[-1, -1](0.70)[1], 0.715), (L[1, -1](0.70)[0] + 0.02, L[1, -1](0.70)[1], 0.715), (0.034, 0.024)); b = p.paint('#26231f', 0.7); p.bar('st', [(0, L[1, -1](0.70)[1], 0.700), (0, -0.13, 0.60), (0, -0.02, 0.535)], [[0.026, 0.003]] * 3, b, up=(0, -1, 0.3), n=4, res=2, round_=0); p.save('wooden high chair for children, seat 0.53', solid=[[-0.24, -0.24, 0.24, 0.24, 0.75]], seat=(0, -0.02, 0.53))
def umbrella_(p, x, y, z, h, c, lean, a, hook=True):      # a closed umbrella, tip down
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(lean * D2R, 4, 'Y'); k, w = p.paint('#17181a', 0.4), p.mat('wood_walnut'); O = [p.pipe('s', [(0, 0, 0.0), (0, 0, h)], 0.0045, k, 6, res=1)]; S = 16; V, Fc = [], []; prof = ((0.045, 0.006), (0.12, 0.020), (0.30, 0.029), (0.52, 0.026), (0.62, 0.030), (0.66, 0.026)); 
    for t, r in prof: V += [(r * (0.62 + 0.38 * abs(math.cos(i / S * 2 * math.pi * 4 + t * 5))) * math.cos(i / S * 2 * math.pi), r * (0.62 + 0.38 * abs(math.cos(i / S * 2 * math.pi * 4 + t * 5))) * math.sin(i / S * 2 * math.pi), t * h / 0.9) for i in range(S)]
    Fc = [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(len(prof) - 1) for i in range(S)] + [tuple((len(prof) - 1) * S + i for i in range(S))]; O.append(p.add('c', V, Fc, p.paint(c, 0.75), smooth=True)); O.append(p.lathe('b', [[0.0255, 0.52 * h / 0.9], [0.0300, 0.525 * h / 0.9], [0.0300, 0.545 * h / 0.9], [0.0255, 0.55 * h / 0.9]], p.paint(c, 0.6), n=14))
    O.append(p.bar('h', [(0, 0, h - 0.02), (0, 0, h + 0.05), (0.018, 0, h + 0.085), (0.045, 0, h + 0.085), (0.060, 0, h + 0.055)] if hook else [(0, 0, h - 0.03), (0, 0, h + 0.03), (0, 0, h + 0.075)], [[0.016, 0.016]] * (5 if hook else 3), w if hook else k, up=(0, 1, 0), n=8, res=4 if hook else 1, round_=1)); [o.data.transform(M) for o in O]
def umbrella_stand(n): p = P(n); m = p.mat('steel_black', slot='metal'); p.lathe('b', [[0, 0], [0.105, 0], [0.108, 0.004], [0.108, 0.018], [0.100, 0.018], [0.098, 0.006], [0, 0.006]], m, n=36, angle=50); [p.pipe('r', [(0.105 * math.cos(a), 0.105 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.004, m, 6, cyclic=True, res=1) for z in (0.27, 0.50)]; [p.pipe('u', [(0.105 * math.cos(a), 0.105 * math.sin(a), 0.012), (0.105 * math.cos(a), 0.105 * math.sin(a), 0.50)], 0.0035, m, 6, res=1) for a in [i * math.pi / 4 for i in range(8)]]; umbrella_(p, -0.035, 0.02, 0.008, 0.78, '#1d2733', 4, 0.4); umbrella_(p, 0.045, 0.03, 0.008, 0.74, '#7c2f2a', 5, 2.4); umbrella_(p, 0.0, -0.05, 0.008, 0.80, '#2f3a33', -5, 1.2, False); p.save('umbrellas in a stand', solid=[[-0.11, -0.11, 0.11, 0.11, 0.8]])
def doormat(n): p = P(n); p.slab('m', 0.75, 0.45, 0.014, p.mat('carpet', tint='#6b543a'), r=0.006, n=2, bevel=0.004, along='x'); p.slab('e', 0.79, 0.49, 0.006, p.mat('rubber'), r=0.01, n=3, bevel=0.002, along='x'); p.save('doormat 0.8 x 0.5', solid=None, at='floor', view=(-24, 38))
def backpack(n):
    p = P(n); m = p.mat('canvas', tint='#33414a', slot='cloth'); k = p.paint('#1a1b1d', 0.6); N, S = 14, 28; V, Fc = [], []; H, W, D = 0.44, 0.30, 0.17
    for j in range(N + 1):
        t = j / N; s = math.sin(math.pi * min(1, 0.09 + 0.86 * t)) ** 0.38 if t < 0.5 else (1 - max(0, (t - 0.62) / 0.38) ** 2.4) ** 0.5; s = max(0.02, s)
        for i in range(S): a = (i + 0.5) / S * 2 * math.pi; ca, sa = math.cos(a), math.sin(a); e = 0.55; back = 0.62 if sa > 0 else 1.0; V.append((math.copysign(abs(ca) ** e, ca) * W / 2 * (0.88 + 0.12 * s), math.copysign(abs(sa) ** e, sa) * D / 2 * s * back * (1 + 0.10 * math.sin(3 * t + 1)) + 0.004 * math.sin(7 * a + 5 * t), H * t))
    Fc = [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(N) for i in range(S)] + [tuple(reversed(range(S))), tuple(N * S + i for i in range(S))]; o = p.add('b', V, Fc, m, uv=False); p.smooth(o, 80); p.grain(o, 'z'); c = p.cushion('po', 0.23, 0.20, 0.055, m, r=0.045, puff=0.5, n=12); p.move(c, rx=90); p.move(c, y=-0.060, z=0.135); p.pipe('z1', [(-0.146, -0.02, 0.24), (-0.128, -0.045, 0.36), (-0.06, -0.050, 0.425), (0.06, -0.050, 0.425), (0.128, -0.045, 0.36), (0.146, -0.02, 0.24)], 0.0035, k, 4, res=4); p.pipe('z2', [(-0.095, -0.103, 0.205), (0, -0.112, 0.212), (0.095, -0.103, 0.205)], 0.003, k, 4, res=3); p.bar('h', [(-0.04, 0.035, 0.425), (-0.035, 0.035, 0.468), (0.035, 0.035, 0.468), (0.04, 0.035, 0.425)], [[0.022, 0.007]] * 4, k, up=(0, 1, 0), n=6, res=3); [p.bar('st', [(s * 0.065, 0.045, 0.41), (s * 0.088, 0.105, 0.33), (s * 0.095, 0.095, 0.18), (s * 0.11, 0.045, 0.05)], [[0.055, 0.012], [0.058, 0.014], [0.034, 0.006], [0.022, 0.003]], m, up=(0, 1, 0), n=8, res=3) for s in (-1, 1)]; p.save('backpack standing on the floor, its front toward -y', solid=None)
def crate(n):
    p = P(n); w = p.mat('wood_oak', tint='#b98a5a', slot='wood'); W, D, H = 0.50, 0.34, 0.27; r = p.rnd
    for z in (0.012, 0.100, 0.188): h = 0.076; [p.box('s', -W / 2, s * D / 2 - 0.006, z, W / 2, s * D / 2 + 0.006, z + h, w, 0.0015, 1) for s in (-1, 1)]; [p.box('e', s * W / 2 - 0.010 + (0.0 if s < 0 else 0), -D / 2, z, s * W / 2 + 0.010, D / 2, z + h, w, 0.0015, 1) for s in (-1, 1)] if z != 0.188 else [p.box('e', s * W / 2 - 0.010, y0, z, s * W / 2 + 0.010, y1, z + h, w, 0.0015, 1) for s in (-1, 1) for y0, y1 in ((-D / 2, -0.05), (0.05, D / 2))] + [p.box('e', s * W / 2 - 0.010, -0.05, z + 0.046, s * W / 2 + 0.010, 0.05, z + h, w, 0.0015, 1) for s in (-1, 1)]
    [p.box('p', sx * (W / 2 - 0.028) - 0.018, sy * (D / 2 - 0.022) - 0.016, 0.0, sx * (W / 2 - 0.028) + 0.018, sy * (D / 2 - 0.022) + 0.016, H - 0.01, w, 0.0015, 1) for sx in (-1, 1) for sy in (-1, 1)]; [p.box('b', -W / 2 + 0.01, -D / 2 + 0.012 + i * 0.080, 0.003, W / 2 - 0.01, -D / 2 + 0.082 + i * 0.080, 0.012, w) for i in range(4)]; [p.grain(o) for o in p.all()]; p.save('wooden crate of slats 0.5 x 0.34 x 0.27, empty', solid='box')
def crate_bottles(n):
    p = P(n); m = p.paint('#a5321f', 0.5, slot='panel'); W, D, H = 0.40, 0.30, 0.24; [p.box('w', *a, m, 0.003, 1) for a in ((-W / 2, -D / 2, 0, W / 2, -D / 2 + 0.008, 0.10), (-W / 2, D / 2 - 0.008, 0, W / 2, D / 2, 0.10), (-W / 2, -D / 2, 0, -W / 2 + 0.008, D / 2, 0.10), (W / 2 - 0.008, -D / 2, 0, W / 2, D / 2, 0.10), (-W / 2, -D / 2, H - 0.05, W / 2, -D / 2 + 0.012, H), (-W / 2, D / 2 - 0.012, H - 0.05, W / 2, D / 2, H), (-W / 2, -D / 2, H - 0.05, -W / 2 + 0.012, D / 2, H), (W / 2 - 0.012, -D / 2, H - 0.05, W / 2, D / 2, H), (-W / 2, -D / 2, 0, W / 2, D / 2, 0.006))]; [p.box('c', x - 0.012, y - 0.008, 0.09, x + 0.012, y + 0.008, H - 0.04, m) for x in (-W / 2 + 0.012, -0.066, 0.066, W / 2 - 0.012) for y in (-D / 2 + 0.008, D / 2 - 0.008)]; g = p.paint('#3a1f0c', 0.06, coat=0.3)
    for i in range(6):
        for j in range(4): x, y = -0.158 + i * 0.0632, -0.108 + j * 0.072; p.lathe('b', [[0.0285, 0.02], [0.0285, 0.150], [0.0135, 0.192], [0.0120, 0.246]], g, at=(x, y, 0), n=8, angle=60); p.lathe('k', [[0.0140, 0.243], [0.0138, 0.250], [0, 0.251]], p.paint('#c9b06a', 0.35, 0.8), at=(x, y, 0), n=8)
    p.save('plastic crate with 24 bottles', solid='box')
def steamer(n):
    p = P(n); w, k = p.paint('#e6e4de', 0.35, slot='metal'), p.paint('#2a2b2d', 0.45); p.slab('b', 0.30, 0.26, 0.13, w, r=0.06, n=5, bevel=0.018, seg=3); p.slab('t', 0.20, 0.13, 0.22, p.glass('#dfeef2'), r=0.03, n=4, bevel=0.01, at=(0, 0.04, 0.125), along='z'); [p.lathe('w', [[0, 0], [0.024, 0.0], [0.024, 0.02]], k, at=(x, y, -0.001), n=12) for x in (-0.11, 0.11) for y in (-0.09, 0.09)]; [p.pipe('po', [(x, -0.07, 0.12), (x, -0.07, 1.42)], 0.0085, p.paint('#c9c9c6', 0.25, 1.0), 10, res=1) for x in (-0.03, 0.03)]; p.bar('hg', [(-0.21, -0.07, 1.375), (-0.12, -0.07, 1.42), (0, -0.07, 1.45), (0.12, -0.07, 1.42), (0.21, -0.07, 1.375)], [[0.020, 0.012]] * 5, k, n=8, res=3); p.pipe('ho', [(0.08, -0.06, 0.12), (0.14, -0.10, 0.40), (0.15, -0.12, 0.85), (0.09, -0.12, 1.16), (0.02, -0.11, 1.28)], 0.013, k, 8, res=5); p.slab('hd', 0.15, 0.055, 0.035, w, r=0.02, n=4, bevel=0.006, at=(0.0, -0.115, 1.29)); p.bar('hh', [(0.0, -0.11, 1.30), (0.02, -0.112, 1.20)], [[0.034, 0.034], [0.028, 0.028]], w, n=10, res=1, round_=0.9); p.save('garment steamer', solid=[[-0.16, -0.14, 0.16, 0.14, 1.4]])
def suitcase_(n): pass

# ------------------------------------------------------------------------- ceiling and walls
def tube_x(p, r, L, m, x=0, z=0, ribs=True, n=32):      # a round duct along x, its spiral seam as rings
    prof = []; k = max(1, int(L / 0.10))
    for i in range(k): a = -L / 2 + L * i / k; prof += [[r, a + 0.002], [r, a + L / k - 0.010], [r + 0.0035, a + L / k - 0.006], [r, a + L / k - 0.002]]
    o = p.lathe('du', prof, m, n=n, angle=40); p.move(o, ry=90); return p.move(o, x=x, z=z)
def duct(n): p = P(n); m = p.two(p.mat('steel_brushed', slot='metal', rough=1.25)); r = 0.16; tube_x(p, r, 1.2, m, z=-0.45); [(p.lathe('st', [[r + 0.004, x - 0.012], [r + 0.006, x - 0.012], [r + 0.006, x + 0.012], [r + 0.004, x + 0.012]], m, n=32), p.move(p.all()[-1], ry=90), p.move(p.all()[-1], z=-0.45), p.pipe('ro', [(x, 0, 0), (x, 0, -0.45 + r)], 0.004, m, 6, res=1)) for x in (-0.35,)]; p.save('round duct 0.32, 1.2 m along x, hung 0.45 below the ceiling, both ends open', solid=None, at='ceiling')
def duct_bend(n):
    p = P(n); m = p.two(p.mat('steel_brushed', slot='metal', rough=1.25)); r, R, S = 0.16, 0.26, 28; V, Fc = [], []; secs = [(-0.02, 0)] + [(a, 1) for a in np.linspace(0, 90, 6)] + [(90.0, 2)]
    for q, (a, k) in enumerate([(0, 0)] + [(b, 1) for b in np.linspace(9, 81, 5)] + [(90, 2)]):
        t = a * D2R; c = Vector((R * math.sin(t), R * (1 - math.cos(t)), 0)); u = Vector((-math.sin(t), math.cos(t), 0)); V += [tuple(c + u * r * math.cos(s) + Vector((0, 0, r * math.sin(s) - 0.45))) for s in [i / S * 2 * math.pi for i in range(S)]]
    N = len(V) // S; Fc = [(j * S + i, (j + 1) * S + i, (j + 1) * S + (i + 1) % S, j * S + (i + 1) % S) for j in range(N - 1) for i in range(S)]; o = p.add('be', V, Fc, m); o.data.update(); c = o.data.polygons[0]; o.data.flip_normals() if (Vector(c.center) - Vector((0.02, 0, -0.45))).dot(c.normal) < 0 else None; p.smooth(o, 25); p.save('bend for the round duct: comes from -x, goes to +y (middle line 0.26)', solid=None, at='ceiling')
def duct_vent(n):
    p = P(n); m = p.two(p.mat('steel_brushed', slot='metal', rough=1.25)); r = 0.16; tube_x(p, r, 1.2, m, z=-0.45); L = [p.box('f', -0.25, -0.05, -0.006, 0.25, 0.05, 0.010, m, 0.002, 1), p.box('h', -0.23, -0.036, -0.0072, 0.23, 0.036, -0.0060, p.paint('#121212', 0.9))] + [p.box('b', -0.225 + i * 0.030, -0.036, -0.0095, -0.2215 + i * 0.030, 0.036, -0.0062, m) for i in range(16)]; [p.move(q, z=-r - 0.004) for q in L]; [p.move(q, rx=-38) for q in L]; [p.move(q, z=-0.45) for q in L]; p.save('round duct 0.32 with a grille looking down and to -y', solid=None, at='ceiling')
def shelf_wall(n, w=1.0): p = P(n); o = p.box('b', -w / 2, -0.20, 0, w / 2, 0, 0.030, p.mat('wood_oak', tint='#80593c', slot='wood'), 0.003); p.grain(o, 'x'); [bracket_(p, x) for x in (-w / 2 + 0.16, w / 2 - 0.16)]; p.save('wooden wall shelf 1.0 x 0.2 on two brackets; origin at its underside', solid=None, at='wall', top=0.03)
def bracket_(p, x=0): m = p.mat('steel_black', slot='metal'); p.box('v', x - 0.014, -0.005, -0.15, x + 0.014, 0, 0, m, 0.001, 1); p.box('h', x - 0.014, -0.185, -0.005, x + 0.014, 0, 0, m, 0.001, 1); p.bar('d', [(x, -0.004, -0.135), (x, -0.165, -0.004)], [[0.022, 0.005]] * 2, m, up=(0, -1, -1), n=4, res=1, round_=0)
def shelf_bracket(n): p = P(n); bracket_(p); p.save('steel shelf bracket 0.18', solid=None, at='wall')
def ac_unit(n): p = P(n); m = p.paint('#eceae5', 0.35); L = p.plate('b', [(0, 0), (0, 0.29), (-0.17, 0.29), (-0.205, 0.26), (-0.215, 0.10), (-0.17, 0.02), (-0.08, 0)], 0.86, m, bevel=0.008, seg=2); p.move(L, rx=90, rz=90); b = [v.co for v in L.data.vertices]; p.move(L, x=-(min(v.x for v in b) + max(v.x for v in b)) / 2, z=-0.145); [p.box('l', -0.39, -0.2045 + i * 0.030, -0.128 - i * 0.0052, 0.39, -0.186 + i * 0.030, -0.122 - i * 0.0050, m, 0.002, 1) for i in range(2)]; p.box('s', -0.40, -0.190, -0.1335, 0.40, -0.100, -0.120, p.paint('#1b1b1b', 0.8)); t = plate(p, 0.05, 0.014, 0.0005, p.glow('#9fe0c0', 1.5), r=0.003, bevel=0, y=-0.2145, x=0.36, z=0.02); p.save('wall air conditioner 0.86', solid=None, at='wall')
def neon_frame(n): p = P(n); g = p.glow('#ff8a5c', 6); p.pipe('n', [(0.30 * math.cos(a), -0.045, 0.30 * math.sin(a)) for a in np.linspace(-1.35, 4.49, 40)], 0.0055, g, 8, res=1); k = p.glass(); [p.pipe('h', [(0.30 * math.cos(a), 0, 0.30 * math.sin(a)), (0.30 * math.cos(a), -0.045, 0.30 * math.sin(a))], 0.0035, k, 6, res=1) for a in (0.2, 1.6, 3.1, 4.3)]; p.box('tr', -0.06, -0.03, -0.34, 0.06, 0, -0.29, p.paint('#17181a', 0.5), 0.004); p.save('neon ring 0.6 on the wall', solid=None, at='wall')
def photo_frames(n):
    p = P(n)
    for i, (x, y, w, h, a, c, s) in enumerate(((-0.11, 0.02, 0.13, 0.18, 14, 'brass', 'art1'), (0.05, 0.035, 0.18, 0.13, -8, 'dark', 'art2'), (0.03, -0.055, 0.09, 0.12, 6, 'oak', 'art3'))): m = brass(p) if c == 'brass' else p.paint('#17161a', 0.4) if c == 'dark' else p.mat('wood_oak', tint='#c9a27a'); f = 0.009; L = [p.box('f', *q, m, 0.0012, 1) for q in ((-w / 2, -0.012, 0, w / 2, 0, f), (-w / 2, -0.012, h - f, w / 2, 0, h), (-w / 2, -0.012, f, -w / 2 + f, 0, h - f), (w / 2 - f, -0.012, f, w / 2, 0, h - f))] + [p.box('b', -w / 2 + 0.002, -0.002, 0.002, w / 2 - 0.002, 0.001, h - 0.002, p.paint('#3a332b', 0.8)), quad(p, (-w / 2 + f, -0.006, f), (w / 2 - f, -0.006, f), (w / 2 - f, -0.006, h - f), (-w / 2 + f, -0.006, h - f), p.slot(s, w - 2 * f, h - 2 * f, rough=0.15)), p.bar('st', [(0, h * 0.125 + 0.004, h * 0.58), (0, h * 0.42, 0.0)], [[0.022, 0.003]] * 2, p.paint('#3a332b', 0.8), up=(0, 1, 1), n=4, res=1, round_=0)]; [p.move(q, rx=-12) for q in L[:-1]]; [p.move(q, rz=a) for q in L]; [p.move(q, x=x, y=y) for q in L]
    p.save('three photographs in standing frames (slots art1 to art3)', solid=None, at='table')
def toiletries(n):
    p = P(n); g = p.glass('#d9a86a'); p.lathe('b', [[0, 0], [0.030, 0], [0.033, 0.004], [0.033, 0.105], [0.026, 0.122], [0.013, 0.128], [0.013, 0.138]], p.paint('#6b3d1c', 0.08, coat=0.3), at=(-0.075, 0.0, 0), n=28, angle=50); p.lathe('l', [[0.0335, 0.030], [0.0335, 0.085]], p.paint('#f0ebdf', 0.75), at=(-0.075, 0, 0), n=28); k = p.paint('#17181a', 0.4); p.lathe('c', [[0.015, 0.132], [0.016, 0.134], [0.016, 0.148], [0.006, 0.152], [0.005, 0.175], [0.010, 0.177], [0.010, 0.184], [0, 0.186]], k, at=(-0.075, 0, 0), n=18); p.bar('sp', [(-0.075, 0, 0.180), (-0.075, -0.030, 0.182), (-0.075, -0.040, 0.174)], [[0.010, 0.007]] * 3, k, up=(0, 0, 1), n=8, res=2); p.lathe('cu', [[0, 0], [0.032, 0], [0.035, 0.003], [0.037, 0.095], [0.0350, 0.095], [0.0325, 0.006], [0, 0.005]], p.paint('#e6e2d8', 0.25, coat=0.3, slot='tile'), at=(0.015, 0.01, 0), n=30, angle=50)
    for a, c in ((0.6, '#5f8f9c'), (2.9, '#c96f5a')): t = Vector((0.015 + 0.034 * math.cos(a), 0.01 + 0.034 * math.sin(a), 0.172)); b = Vector((0.015 - 0.014 * math.cos(a), 0.01 - 0.014 * math.sin(a), 0.008)); p.bar('tb', [tuple(b), tuple(b.lerp(t, 0.6)), tuple(t)], [[0.008, 0.006], [0.009, 0.006], [0.010, 0.005]], p.paint(c, 0.3), n=6, res=2); q = b.lerp(t, 0.93); p.box('br', q.x - 0.005, q.y - 0.008, q.z - 0.010, q.x + 0.005, q.y + 0.008, q.z + 0.012, p.paint('#eceae5', 0.8))
    p.slab('so', 0.085, 0.055, 0.024, p.paint('#e9dfc9', 0.35), r=0.018, n=5, bevel=0.009, seg=3, at=(0.105, -0.015, 0.007)); p.slab('sd', 0.115, 0.075, 0.009, p.paint('#e6e2d8', 0.25, slot='tile'), r=0.02, n=5, bevel=0.003, at=(0.105, -0.015, 0)); p.save('soap, pump bottle, cup with brushes', solid=None, at='table')

NAMES = [k for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__ and hasattr(v, '__code__') and v.__code__.co_varnames[:1] == ('n',) and k[-1] != '_']
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        try: globals()[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
