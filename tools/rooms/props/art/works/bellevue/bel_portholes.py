# The skin of the three posts, unrolled: red cedar with its grain upright on the bands, crowns a little silvered by weather, the edges along the cuts worn lighter, the cuts burnt black with the marks of the gouge, long fine cracks as old posts have them.
# Where the cuts run is read from bel_portholes.js (POSTS), with the same reckoning as there, so that depth and color agree.
import importlib.util as iu, json, math, pathlib, re
import numpy as np
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
POSTS = json.loads(re.search(r'const POSTS = (\[.*?\n\]);', pathlib.Path(__file__).with_suffix('.js').read_text(), re.S).group(1)); C = 2 * math.pi * 0.21
PARTS, PX = {f'p{i}': (round(C, 4), p['high']) for i, p in enumerate(POSTS)}, 122


def edge(kind, t):
    t = np.abs(t); return np.sqrt(np.maximum(0, 1 - t * t)) if kind == 'oval' else np.sqrt(np.maximum(0, 1 - t)) if kind == 'leaf' else np.maximum(0, 1 - t ** 1.7)


def line(w, Y, side, a):      # as in bel_portholes.js: how high the cut of the height Y runs at the angles a
    h, c = w['high'], np.radians(a); calm = min(1, Y / 0.45) * min(1, (h - Y) / 0.45); y = Y + w['swell'] * calm * (np.sin(c + 2.1 * Y + w['phase']) + 0.55 * np.sin(2 * c - 1.6 * Y + 2 * w['phase'])) + w['tilt'] * np.cos(c - 0.9) * max(0, 1 - (h - Y) / 0.8) ** 2
    for g in [*w['gaps'], *[{**g, 'a': g['a'] + 180} for g in w['gaps']], *w['knots']]:
        d = abs(Y - g['y'])
        if d >= g['reach']: continue
        t = ((a - g['a'] + 540) % 360 - 180) / g['w']; e = edge(g.get('kind', 'knot'), t); q = min(1, d / 0.16); m = g['up'] if Y > g['y'] or (d == 0 and side > 0) else g['lo']; y = y + m * (e + (np.exp(-0.9 * t * t) - e) * q if d else e) * (1 - d / g['reach']) ** 2
    return y


def cutw(w, Y): d = lambda L: min(abs(g['y'] - Y) for g in L); return min(0.043, 0.014 + 0.027 * math.exp(-d(w['gaps']) / 0.50) + 0.017 * math.exp(-d(w['knots']) / 0.16))


def paint(p, part):
    w = POSTS[int(part[1])]; h = w['high']; q = B.Pad(C, h, p.px * p.SS, seed=40 + int(part[1])); r = q.r; X, Y = q.grid(); a = X[0] / C * 360 - 180; D = np.full(X.shape, -0.05, 'f4'); L = w['lines']; n = len(L) - 1
    # how far from the lip of the next cut: more than 0 on the wood; band by band, then the knots
    for lo, hi, e0, e1, k in [(line(w, L[i], 1, a) if i else np.full(a.shape, -9.0), line(w, L[i + 1], -1, a) if i < n - 1 else np.full(a.shape, 9.0), cutw(w, L[i]), cutw(w, L[i + 1]), 0.30) for i in range(n)] + [(line(w, g['y'], -1, a), line(w, g['y'], 1, a), cutw(w, g['y']), cutw(w, g['y']), 0.24) for g in w['knots']]:
        t = np.maximum(hi - lo, 0); s0, s1 = (1 / np.sqrt(1 + np.gradient(y, C / len(a)) ** 2) for y in (lo, hi)); q_ = np.minimum((Y - lo[None] - np.minimum(e0, t * k)[None]) * s0[None], (hi[None] - Y - np.minimum(e1, t * k)[None]) * s1[None]) + 0.0015; D = np.where((Y >= lo[None]) & (Y < hi[None]) & (t[None] > 0.012), q_, D)
    for g in w['gaps']: lo, up = line(w, g['y'], -1, a), line(w, g['y'], 1, a); D = np.where((Y > lo[None]) & (Y < up[None]), -0.05, D)
    wob = 0.022 * q.field(0.8, 1, 2, 0.18); g = q.field(0.55, 2, 1, 0.010) * 0.6 + q.field(0.9, 3, 1, 0.028) * 0.7; ring = np.sin((X + wob) * 2 * math.pi / 0.036 + 2.4 * q.field(0.9, 4, 2, 0.22)); q.fill('#8f5434'); q.cloudy(['#7d4528', '#965a37', '#874b2b', '#a5683f', '#8d5232'], 0.60, 5, 0.12, much=0.8); q.tone(ring, 0.080); q.tone(g, 0.12)
    q.wash(np.clip((D - 0.030) / 0.05, 0, 1) * (0.35 + 0.65 * np.clip(q.field(0.30, 7, 2, 0.05), 0, 1)), '#b58a68', 0.26)      # the crowns, dry and a little silvered
    q.wash(np.exp(-((D - 0.008) / 0.006) ** 2) * (0.5 + 0.5 * q.field(0.10, 6, 2)), '#c4834f', 0.60); q.tone(np.exp(-np.maximum(D, 0) / 0.004), -0.35)
    for _ in range(int(8 * h / 3)): x, y = r.uniform(0, C), r.uniform(0.1, h - 0.4); l = r.uniform(0.18, 0.80); q.line([(x, y), (x + r.gauss(0, 0.006), y + l * 0.4), (x + r.gauss(0, 0.008), y + l)], r.uniform(0.0025, 0.0055), '#23130c', thin=1, much=0.9)      # cracks
    for _ in range(int(4 * h / 3)): x, y = r.uniform(0.05, C - 0.05), r.uniform(0.1, h - 0.1); s = r.uniform(0.008, 0.015); q.disk(x, y, s * 1.5, '#6c3c22', b=s * 2.0, much=0.6); q.disk(x, y, s * 0.7, '#3b2013', b=s, much=0.8)      # branches
    # the cuts: burnt, with short level scoops of the gouge that catch a little light
    m = 1 - B.step(-0.003, 0.003, D); K = B.Pad(C, h, p.px * p.SS, seed=60 + int(part[1])); K.fill('#17120f'); K.cloudy(['#120e0c', '#1f1814', '#17120f', '#2a201a'], 0.05, 1, 0.10, much=0.8)
    for _ in range(int(560 * h / 3)): x, y = r.uniform(0, C), r.uniform(0, h); K.dab(x, y, r.gauss(0, 25), r.uniform(0.02, 0.05), r.uniform(0.005, 0.011), r.choice(['#33281f', '#0d0a09', '#3b2e25', '#1c1512']), dry=0.2, much=0.6)
    q.wash(m, np.clip(K.a, 0, 255), 1.0); q.wash(np.exp(-((D + 0.005) / 0.004) ** 2) * m, '#4c2b18', 0.45); q.tone(np.exp(-Y / 0.05), -0.30); o = np.clip(q.a * 0.92, 0, 255); p.im = B.Image.fromarray(o.astype('u1')).resize((p.W, p.H))
