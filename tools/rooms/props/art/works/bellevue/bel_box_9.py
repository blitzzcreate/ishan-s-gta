# Down into a clear stream from a bridge: a bed of pebbles, a net of sunlight on it, three great trout seen from above that swim nose to tail in a ring round the box, each with its shadow on the stones; fry in the shallows, two alder leaves on the water, on the lid one that leaps. Every fish is built up along its own winding spine in some thousand strokes; at last lines are scratched into the wet color that follow the water round the bodies. All drawn by us.
import importlib.util as iu, math, pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
PARTS, PX = {'big': B.sheet_size(B.BIG)}, 168
C, S, R = math.cos, math.sin, math.radians
class Trout:      # from above. P: its spine from the mouth to the root of the tail; wide: how broad its back is
    def __init__(f, q, P, wide):
        f.q, f.w, f.L = q, wide, B.curve(P, 24); run = [0]
        for a, b in zip(f.L, f.L[1:]): run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        f.run, f.long = run, run[-1]
    def at(f, t, u):      # t 0 the mouth .. 1 the root of the tail; u -1 .. 1 across the back
        s = min(max(t, 0), 1) * f.long; i = min(max(int(np.searchsorted(f.run, s)), 1), len(f.run) - 1); k = (s - f.run[i - 1]) / max(1e-9, f.run[i] - f.run[i - 1]); a, b = f.L[i - 1], f.L[i]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; w = f.half(t); e = (t - min(max(t, 0), 1)) * f.long; return a[0] + dx * k + dx / l * e - dy / l * u * w, a[1] + dy * k + dy / l * e + dx / l * u * w
    def half(f, t): return f.w / 2 * float(np.interp(min(max(t, 0), 1), [0, 0.012, 0.04, 0.09, 0.14, 0.20, 0.28, 0.42, 0.58, 0.74, 0.88, 1.0], [0.05, 0.20, 0.38, 0.60, 0.78, 0.92, 1.0, 0.96, 0.78, 0.50, 0.27, 0.15]))
    def way(f, t): a, b = f.at(t - 0.015, 0), f.at(t + 0.015, 0); return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    def outline(f, k=1.0, n=46): return [f.at(i / n, k) for i in range(n + 1)] + [f.at(1 - i / n, -k) for i in range(n + 1)]
    def fan(f, t, side, long, spread, lean, cols, n=12, wide=0.018):      # a fin spread flat: rays from one spot at its flank
        q, r = f.q, f.q.r
        for i in range(n): k = i / (n - 1); p = f.at(t + 0.030 * k, side * 0.90); g = f.way(t) + side * (90 - lean - spread * (k - 0.5)); l = long * (0.72 + 0.28 * math.sin(math.pi * (0.2 + 0.7 * k))) * r.uniform(0.94, 1.05); q.petal(p[0], p[1], g, l, wide, [(0, cols[0]), (0.55, r.choice(cols)), (1, r.choice(cols))], c2=r.choice(cols), tip=0.95, broad=0.72, foot=0.5, streak=0.22, thick=1.2, cell=0.004, much=0.92)
    def shadow(f, dx, dy): q = f.q; f.q.wash(B.nd.gaussian_filter(q.cover([[(x + dx, y + dy) for x, y in f.outline(1.08)]]), 7).astype('f4'), '#0c2438', 0.62)
    def paint(f, strokes=1500):
        q, r = f.q, f.q.r; way = f.way
        p, a = f.at(1.0, 0), way(0.985)      # the tail: from above one sees it nearly on edge, a little turned
        for s in (-1, 1): [q.petal(p[0], p[1], a + s * (2 + 3.0 * i), f.w * (0.98 - 0.05 * i) * r.uniform(0.95, 1.05), 0.020, [(0, '#5a4a30'), (0.5, r.choice(['#3a3428', '#6a5238', '#7a4a34'])), (1, r.choice(['#8a5a40', '#4a3a30', '#a07850']))], c2='#2a261e', tip=0.9, broad=0.75, foot=0.6, streak=0.22, thick=1.3, cell=0.004) for i in range(5)]
        FIN = ['#6a5030', '#8a6a3c', '#5a4630', '#a88a54', '#7a5a40']; [(f.fan(0.215, s, f.w * 0.80, 44, 38, FIN, 14, 0.020), f.fan(0.57, s, f.w * 0.46, 36, 40, ['#7a5238', '#9a7048', '#6a4a34', '#c0a070'], 8, 0.014)) for s in (-1, 1)]
        q.shape(f.outline(), '#5a4e2a'); zones = [(0.30, ['#26291c', '#34351f', '#1d211a', '#3d3a22', '#2c3324']), (0.66, ['#54502a', '#6a5e2e', '#4a4a2a', '#766634', '#5c4a2a', '#837440']), (9, ['#8a5a34', '#a0733a', '#94502e', '#b08a44', '#7a4a34', '#a8643a'])]
        with q.inside(f.outline(1.01)):
            for _ in range(strokes): t, u = r.random(), r.uniform(-1, 1); cs = next(c for z, c in zones if abs(u + r.gauss(0, 0.12)) < z); x, y = f.at(t, u); q.dab(x, y, way(t) + r.gauss(0, 12) + u * 6, r.uniform(0.022, 0.060), r.uniform(0.006, 0.015), r.choice(cs), c2=r.choice(cs), streak=0.18, dry=0.22, thick=1.3, much=0.9, bend=r.uniform(-0.08, 0.08))
            n = int(f.long / 0.0150)      # scales
            for i in range(n):
                for j in range(i % 2, 13, 2): t = 0.20 + 0.76 * i / n; u = -0.93 + j * 0.155; x, y = f.at(t, u); a = way(t); q.line([(x + C(R(a + 90)) * 0.0062, y + S(R(a + 90)) * 0.0062), (x + C(R(a)) * 0.0050, y + S(R(a)) * 0.0050), (x - C(R(a + 90)) * 0.0062, y - S(R(a + 90)) * 0.0062)], 0.0018, '#12140d', much=0.34, soft=0)
            for _ in range(int(105 * f.long)):      # dark spots on the back, red ones in pale rings toward the flanks
                t, u = r.uniform(0.10, 0.95), r.uniform(-0.92, 0.92); x, y = f.at(t, u); s = f.w * r.uniform(0.018, 0.040); red = abs(u) > 0.42 and r.random() < 0.45; q.disk(x, y, s * (1.9 if red else 1.5), '#d8cc98' if red else '#8a7c44', b=s * (1.5 if red else 1.2), turn=way(t), much=0.75 if red else 0.5); q.disk(x, y, s, r.choice(['#c02a1e', '#d0401e']) if red else '#15160f', b=s * 0.8, turn=way(t))
            for s in (-1, 1): q.ribbon([f.at(0.08 + 0.88 * i / 18, s * 0.90) for i in range(19)], [0.004, 0.011, 0.003], '#d8b45a', dry=0.55, much=0.55, thick=1.5)
            for _ in range(int(60 * f.long)): t, u = r.uniform(0.05, 0.95), r.gauss(-0.30, 0.22); x, y = f.at(t, u); st = r.uniform(0.02, 0.05); q.dab(x, y, way(t) + r.gauss(0, 6), st, 0.004, r.choice(['#e8e4b8', '#b8d8c8', '#f4f0d0']), dry=0.55, much=0.6, thick=2.2)      # wet light along the back
            for _ in range(190): t, u = r.uniform(0.0, 0.17), r.uniform(-1, 1); x, y = f.at(t, u); cs = ['#1f221a', '#33331f', '#2a2a20', '#454026'] if abs(u) < 0.55 else ['#6a5a2e', '#8a6a34', '#7a4a30', '#a08a40']; q.dab(x, y, way(t) + u * 24 + r.gauss(0, 10), r.uniform(0.014, 0.036), r.uniform(0.005, 0.011), r.choice(cs), c2=r.choice(cs), streak=0.15, dry=0.2, thick=1.3)
        for s in (-1, 1): q.line([f.at(0.185, s * 0.99), f.at(0.202, s * 0.80), f.at(0.196, s * 0.55), f.at(0.172, s * 0.36)], (0.007, 0.003), '#12120c', much=0.85); q.line([f.at(0.180, s * 0.97), f.at(0.194, s * 0.78), f.at(0.188, s * 0.56)], (0.004, 0.002), '#c8a850', much=0.7); q.line([f.at(0.0, s * 0.9), f.at(0.030, s * 0.97), f.at(0.078, s * 0.96)], (0.005, 0.003), '#1a1410', much=0.8); x, y = f.at(0.042, s * 0.42); q.disk(x, y, f.w * 0.014, '#0c0c08')
        for s in (-1, 1): x, y = f.at(0.092, s * 0.70); a = way(0.09); k = f.w * 0.064; q.disk(x, y, k * 1.5, '#14130c', b=k * 1.15, turn=a, much=0.9); q.disk(x, y, k * 1.12, '#e0b23a', b=k * 0.86, turn=a); q.disk(x, y, k * 0.66, '#0a090a', b=k * 0.56, turn=a); q.disk(x - k * 0.15, y + k * 0.28, k * 0.2, '#ffffff')
        P = [f.at(0.40 + 0.17 * i / 10, 0.10 * math.sin(math.pi * i / 10) ** 0.8 + 0.02) for i in range(11)] + [f.at(0.57 - 0.17 * i / 10, -0.14 * math.sin(math.pi * i / 10) ** 0.8) for i in range(11)]; q.shape([(x + 0.012, y - 0.016) for x, y in P], '#0c0e0a', much=0.45); q.shape(P, '#3a3020', c2='#6a5434', streak=0.25, turn=way(0.48), cell=0.004); q.line([f.at(0.405 + 0.16 * i / 6, 0.05) for i in range(7)], (0.003, 0.0015), '#c8b080', much=0.7); q.dab(*f.at(0.80, 0.0), way(0.8), f.w * 0.16, f.w * 0.05, '#7a4a30', thick=1.2)      # the fin on its back, folded
def cells(q, n, seed, wob, cell, sx=1.0):      # nearest middle and how near the next one is (worked out on every third dot)
    g = np.random.default_rng(seed); W = 2 * (1.15 + 0.68); X, Y = q.grid(); k = 3; X, Y = X[::k, ::k], Y[::k, ::k]; X = X + wob * q.field(cell, seed + 1, 2)[::k, ::k]; Y = Y + wob * q.field(cell, seed + 2, 2)[::k, ::k]; P = np.stack([g.uniform(-0.70, 2.98, n), g.uniform(-0.05, 2.40, n)], 1); P = np.concatenate([P, P + [W, 0], P - [W, 0]]); d, i = cKDTree(P * [sx, 1]).query(np.stack([X.ravel() * sx, Y.ravel()], 1), k=2); up = lambda a, o: np.asarray(Image.fromarray(a.reshape(X.shape).astype('f4')).resize((q.W, q.H), o)); return up(i[:, 0] % n, Image.Resampling.NEAREST).astype(int), up(d[:, 1] - d[:, 0], Image.Resampling.BILINEAR), up(X.ravel() - P[i[:, 0], 0], Image.Resampling.BILINEAR), up(Y.ravel() - P[i[:, 0], 1], Image.Resampling.BILINEAR)
def scratch(q, n, way, long, light, dark, wide=2, seed=9, tint=(214, 244, 240)):      # lines scratched into the wet paint: a dark furrow and beside it a ridge that catches the light
    r = np.random.default_rng(seed); A, D = Image.new('L', (q.W, q.H), 0), Image.new('L', (q.W, q.H), 0); a, d = ImageDraw.Draw(A), ImageDraw.Draw(D)
    for _ in range(n):
        x, y = r.uniform(0, q.w), r.uniform(0, q.h); l = r.uniform(*long); k = int(l / 0.02) + 2; g = way(x - q.ox, y - q.oy) + r.normal(0, 8); P = []
        for i in range(k): P.append((float(x * q.k), float(q.H - y * q.k))); x += C(R(g)) * 0.02; y += S(R(g)) * 0.02; g += 0.35 * (way(x - q.ox, y - q.oy) - g)
        v = int(r.uniform(80, 255)); d.line(P, fill=v, width=wide); a.line([(u, w - wide * 1.2) for u, w in P], fill=v, width=wide)
    A, D = np.asarray(A, 'f4') / 255, np.asarray(D, 'f4') / 255; q.a = q.a * (1 - dark * D[..., None]); q.a += (np.array(tint, 'f4') - q.a) * (light * A)[..., None]
def paint(p, part):
    q = B.Wrap(B.BIG, seed=93); r = q.r; w, d, h = B.BIG; X, Y = q.grid()
    # the bed: pebbles, darker and bluer toward the foot
    I, E, U, V = cells(q, 1250, 3, 0.010, 0.05); g = np.random.default_rng(8); pal = np.array([B.rgb(c) for c in ('#7a8a86', '#a09070', '#8a6a4a', '#5a6a70', '#b8a888', '#6a5a50', '#94a4a0', '#9a5a40', '#4a5a5a', '#c8bca0', '#7a7460')]); col = pal[g.integers(0, len(pal), 1250)] * g.uniform(0.78, 1.14, (1250, 1)); a = col[I]; a = a * (1 + np.clip((-U * 0.5 + V) * 7.5, -0.42, 0.42))[..., None] * (1 + 0.10 * q.field(0.012, 5, 2))[..., None]; a = a * (0.30 + 0.70 * B.step(0.002, 0.018, E))[..., None]; q.a = a.astype('f4')
    q.wash(np.full(X.shape, 0.46, 'f4') + 0.30 * (1 - B.step(0.05, 0.75, Y)).astype('f4') + 0.10 * B.step(1.1, 1.6, Y).astype('f4'), np.stack([np.interp(Y, [0, 0.45, 0.9, 1.4, 2.2], [B.rgb(c)[i] for c in ('#123a80', '#17659c', '#2392a8', '#45b8b4', '#62c8c0')]) for i in range(3)], -1).astype('f4'))
    _, E2, _, _ = cells(q, 230, 21, 0.030, 0.16, 0.8); net = np.exp(-(E2 / (0.013 + 0.010 * np.clip(q.field(0.20, 24, 1) + 0.4, 0, 1.4))) ** 1.3); q.wash((net * (0.35 + 0.65 * B.step(0.0, 0.9, Y)) * np.clip(0.75 + 0.5 * q.field(0.35, 25, 1), 0, 1)).astype('f4'), '#e4f4cc', 0.80)      # the net of light
    for _ in range(330): x, y = r.uniform(-0.7, 3.0), r.uniform(-0.02, 2.35); k = min(1, max(0, (y - 0.3) / 0.8)); q.dab(x, y, 14 * math.sin(x * 5.1) + r.gauss(0, 14), r.uniform(0.08, 0.24), r.uniform(0.010, 0.030), r.choice(['#1a5aa0', '#134a90', '#1f7cb4', '#0f3a74'] if r.random() > k else ['#58c0b8', '#8ad8cc', '#2f9cae', '#48b0a8']), streak=0.18, dry=0.55, thick=1.3, much=0.5, bend=r.uniform(-0.1, 0.1))
    # the ring of three, one that leaps, small fry
    ring = [Trout(q, [(0.600, 0.770), (0.42, 0.880), (0.13, 0.890), (-0.18, 0.720), (-0.42, 0.655), (-0.575, 0.740)], 0.250), Trout(q, [(1.850, 0.640), (1.68, 0.560), (1.42, 0.640), (1.17, 0.845), (0.94, 0.840), (0.790, 0.690)], 0.240), Trout(q, [(2.960, 0.900), (2.78, 0.965), (2.52, 0.860), (2.28, 0.640), (2.10, 0.640), (1.985, 0.770)], 0.255)]
    for f in ring: f.shadow(0.055, -0.105)
    for _ in range(2):
        cx, cy = ((0.86, 0.260), (2.62, 0.300))[_]
        for i in range(11): x, y = cx + r.gauss(0, 0.11), cy + r.gauss(0, 0.060); a = 196 + r.gauss(0, 9); l = r.uniform(0.050, 0.075); q.ribbon([(x + 0.015, y - 0.030), (x + 0.015 + C(R(a)) * l, y - 0.030 + S(R(a)) * l)], [0.014, 0.004], '#0c2438', much=0.5); q.ribbon([(x, y), (x + C(R(a)) * l * 0.5, y + S(R(a)) * l * 0.5 + r.gauss(0, 0.005)), (x + C(R(a)) * l, y + S(R(a)) * l)], [0.013, 0.012, 0.003], r.choice(['#4a4a2a', '#6a5a30', '#5a4a34']), c2='#a89a54', thick=1.0); q.disk(x + C(R(a)) * 0.006, y + S(R(a)) * 0.006 + 0.004, 0.002, '#0a090a')
    for f in ring[::-1]: f.paint()
    lx, ly = 0.520, 2.000      # the one that leaps: rings and a crown of spray under it
    for i, k in enumerate((0.15, 0.24, 0.34, 0.46, 0.60)): q.ribbon(B.ring(lx, ly, k * 1.15, k * 0.80, 0, 48, r.uniform(0, 40), r.uniform(300, 420)), 0.020 - 0.0025 * i, '#e4f8f4', c2='#8adcd4', dry=0.45, much=0.80 - 0.10 * i, thick=2.0, n=2); q.ribbon(B.ring(lx, ly - 0.012, k * 1.15, k * 0.80, 0, 48, r.uniform(0, 60), r.uniform(280, 400)), 0.014, '#0f5a7c', dry=0.5, much=0.55, n=2)
    for i in range(90): a = r.uniform(0, 360); l = r.uniform(0.03, 0.14); o = 0.17; q.ribbon([(lx + o * C(R(a)) * 1.1, ly + o * S(R(a)) * 0.8), (lx + (o + l) * C(R(a)) * 1.1, ly + (o + l) * S(R(a)) * 0.8)], [r.uniform(0.008, 0.018), 0.003], r.choice(['#ffffff', '#d8f4f0', '#a8e4dc']), dry=0.35, much=0.85, thick=2.4)
    f = Trout(q, [(0.735, 2.120), (0.660, 2.200), (0.500, 2.190), (0.360, 2.050), (0.350, 1.890), (0.420, 1.800)], 0.185); f.shadow(0.05, -0.06); f.paint(800)
    for _ in range(120): a = r.uniform(0, 360); l = 0.16 + abs(r.gauss(0, 0.20)); q.disk(lx + l * C(R(a)) * 1.15, ly + l * S(R(a)) * 0.85, r.uniform(0.002, 0.009), r.choice(['#ffffff', '#e4f8f4', '#bfeee6']), much=0.9)
    # two alder leaves on the water, each with its shadow far below
    for x, y, t, s, c in ((0.235, 1.320, 28, 0.105, '#d8a42c'), (0.985, 1.235, 144, 0.085, '#b8502a'), (2.30, 1.30, 60, 0.10, '#c88a2a'), (-0.36, 1.26, 200, 0.09, '#b8502a')):
        with q.turned(x + 0.045, y - 0.085, t, s): q.shape(B.ring(0.5, 0, 0.5, 0.36, 0, 20), '#0c2c40', much=0.5)
        with q.turned(x, y, t, s): P = [(0, 0)] + [(u, v * (0.36 * math.sin(math.pi * u ** 0.8) + (0.030 if i % 2 else 0))) for v in (1,) for i, u in enumerate(np.linspace(0.05, 0.97, 13))] + [(1.0, 0)] + [(u, -(0.36 * math.sin(math.pi * u ** 0.8) + (0.030 if i % 2 else 0))) for i, u in enumerate(np.linspace(0.97, 0.05, 13))]; q.shape(P, c, c2=B.mix(c, '#6a3a14', 0.4), streak=0.15, turn=t, cell=0.01); q.line([(-0.22, 0.02), (0.0, 0), (0.95, 0)], (0.05, 0.02), B.mix(c, '#4a2408', 0.6)); [q.line([(u, 0), (u + 0.16, k * 0.27 * math.sin(math.pi * (u + 0.1)))], (0.026, 0.010), B.mix(c, '#4a2408', 0.5), much=0.8, soft=0) for u in (0.15, 0.32, 0.5, 0.67) for k in (-1, 1)]; q.line(P + [P[0]], 0.022, '#fbe8b0', soft=0, much=0.45)
    # scratches: they follow the water round the bodies
    flow = lambda x, y: 34 * math.cos((x - 0.62) * 2 * math.pi / 1.22 + 0.6) * math.exp(-((y - 0.76) / 0.30) ** 2) + (26 * math.sin(x * 4.2 + y * 2.0)) * (1 - math.exp(-((y - 0.76) / 0.30) ** 2))
    q.wet(0.0022, 0.018); q.relief(0.34); scratch(q, 1900, flow, (0.04, 0.24), 0.24, 0.42); scratch(q, 1300, lambda x, y: flow(x, y) + 74, (0.02, 0.07), 0.20, 0.34, seed=10); scratch(q, 70, flow, (0.20, 0.45), 0.30, 0.50, 3, seed=11)
    q.hardware(); q.lay(p, deep=1.16, pure=1.04, soft=0.8)
