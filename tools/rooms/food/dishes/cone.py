# Two scoops of ice cream, in a waffle cone or in a small dish with a rolled wafer.
from larder import *; from wares import *

def scoop(R=33, seed=1, n=70, low=0):      # a ball of ice cream as the scoop leaves it: drawn out in furrows, a torn skirt at its foot. In mm round its middle. -> (V, F, dict)
    V, F = ball(low or n); a = np.arctan2(V[:, 1], V[:, 0]); z = V[:, 2]; r = rng(seed); ax = unit(np.array([math.cos(seed * 1.7), math.sin(seed * 1.7), 0.25])); lat = V @ ax; P = V * R; fur = fbm(np.stack([lat * R / 2.6, P @ np.cross(ax, [0, 0, 1]) / 26, P[:, 2] / 26], 1), 1, 3, seed=seed); skirt = np.exp(-((z + 0.60) / 0.16) ** 2) * (1.0 + 0.8 * noise(xyz(np.cos(a) * 3.2 + seed, np.sin(a) * 3.2, z * 2), 1, seed + 2)); d = 1.05 * fur + 1.4 * noise(P, 16, seed + 4) + 4.2 * skirt
    if low: return V * (R + d[:, None] * 0.9), F, {}
    pit = fbm(P + 40, 4.2, 4, gain=0.6, seed=seed + 6); rough = smooth(0.05, 0.6, noise(P, 13, seed + 7) + 0.6 * smooth(-0.35, -0.7, z)); d = d + 0.95 * pit * (0.35 + 1.2 * rough) + 1.6 * skirt * fbm(P, 3.4, 3, seed=seed + 9); return V * R + V * d[:, None], F, dict(rgh=rough, fur=np.clip(fur * 0.5 + 0.5, 0, 1), sk=np.clip(skirt, 0, 1))

def icy(name, c, dark, speck=None):
    s = Surf(name); q, f = s.attr('rgh'), s.attr('fur'); n, m = s.noise(5, 4), s.noise(0.8, 3, seed=2); k = s.mix(dark, c, (n * 0.5 + f * 0.5).step(0.2, 0.75))
    if speck: k = s.mix(k, speck, s.cells(2.1, seed=5).step(0.12, 0.07) * 0.85)
    return s.out(k, 0.36 + q * 0.22 - f * 0.08, bump=m * 0.16 * 1.0 + n * 0.15, sss=0.75, depth=3.0, tint=(1, 0.85, 0.7), coat=0.12, coat_rough=0.2)

def waffle(name='waffle'): s = Surf(name); r_, n, m = s.attr('rib'), s.noise(9, 4), s.noise(0.9, 3, seed=2); c = s.ramp(n * 0.55 + r_ * 0.35 + 0.1, (0.25, '#e9bd72'), (0.5, '#d39a4a'), (0.75, '#b0722c'), (0.95, '#8a5019')); return s.out(c, 0.55, bump=m * 0.12, sss=0.3, depth=1.0, tint=(1, 0.7, 0.35), coat=0.12, coat_rough=0.3)

def cone(H=118, R=31, n=(150, 260), low=False):      # a rolled waffle: its rim higher on one side, the seam where it laps over itself
    t = np.linspace(0, 1, n[0]); a = np.arange(n[1]) / n[1] * TAU; T, A = np.meshgrid(t, a, indexing='ij'); h = H * (1 + 0.05 * np.cos(A - 0.6)); z = T * h; q = 2.5 + (R - 2.5) * T ** 0.96; seam = smooth(0.0, 0.07, (A / TAU + 0.10 * T) % 1); q = q + 1.7 * (1 - (A / TAU + 0.10 * T) % 1) * 0 + 1.6 * seam * smooth(0.55, 0.05, (A / TAU + 0.10 * T) % 1)
    if low: return np.stack([q * np.cos(A), q * np.sin(A), z], 2).reshape(-1, 3) * MM, grid(*n, False, True), {}
    L = T * 124; ang = 0.262 * TAU * A / TAU * 1.0; u, v = L * np.cos(A * 0.265), L * np.sin(A * 0.265); g1, g2 = (u + v) / 9.2, (u - v) / 9.2; w = lambda x: smooth(0.30, 0.46, np.abs(x % 1 - 0.5)); rib = np.maximum(w(g1), w(g2)); q = q + 1.35 * rib - 0.2; V = np.stack([q * np.cos(A), q * np.sin(A), z], 2).reshape(-1, 3); V = V + normals(V, grid(*n, False, True)) * (0.16 * noise(V, 2.2, 3))[:, None]; return V * MM, grid(*n, False, True), dict(rib=rib.ravel())

def wafer(L=92, R=6.2, n=(150, 60), low=False):      # a thin wafer rolled into a stick, along z, its seam running round it
    t, a = np.meshgrid(np.linspace(0, 1, n[0]), np.arange(n[1]) / n[1] * TAU, indexing='ij'); k = (a / TAU + t * 3.2) % 1; q = R + (0.75 * k - 0.4) * (not low); z = t * L; V = xyz(q * np.cos(a), q * np.sin(a), z); return V * MM, grid(*n, False, True), dict(seam=np.exp(-(np.minimum(k, 1 - k) / 0.05) ** 2).ravel())

def cup():
    D = Dish('cup', 512, 62); r = D.r; P = Vessel(D, dict(inner=[[0, 8], [22, 8.6], [38, 14], [49, 27], [54, 41], [55.5, 48]], t=3.4, foot=[24, 6]), '#ece9e0', 0.14, under=paint('#8fb0ab', 0.2), weight={'': 0.14, '_b': 0.24, '_c': 0.40}, n=34); V1, V2 = icy('vanilla', '#fdf0d0', '#f4deb0', '#3a2415'), icy('berry', '#f2a3ad', '#dc7486', '#a5283e')
    for nm, m, sd, R, at, tint in (('scoop', V1, 3, 31, (-20.0, 2.0, 40.0), '#fbe9c4'), ('scoop2', V2, 8, 30, (22.0, -5.0, 43.0), '#f09aa6')): V, F, a = scoop(R, sd); o = D.hi(nm, ((V + at) * MM, F), m, **a); v, f, _ = scoop(R, sd, low=7); D.lo(nm, ((v + at) * MM, f), src=o, out=3.0, deep=6, weight=1.0, tint=(nm, tint))
    s = Surf('wafer'); q = s.attr('seam'); n = s.noise(5, 4); wm = s.out(s.mix(s.ramp(n, (0.3, '#f5d79a'), (0.55, '#e8b96c'), (0.8, '#cf9443')), '#a86a28', q * 0.6), 0.55, bump=s.noise(0.9, 3) * 0.1, sss=0.3, depth=1.0, tint=(1, 0.7, 0.35)); W_ = wafer(); U = D.unit('wafer', [((W_[0] - [0, 0, 0.046], W_[1]), wm, W_[2])], (lambda S: (S[0] - [0, 0, 0.046], S[1]))(wafer(92, 6.5, (3, 9), True)), out=1.4, deep=3, weight=0.9, back=True); lean = lambda x, y, z, a, b: (euler(a, 0, b), (x, y, z), 1.0); D.again(U, [lean(-0.004, 0.030, 0.070, -0.42, 0.25)], '')
    # half: the one with the marks of the spoon in it, melting; finished: what ran down
    V, F, a = scoop(30, 3); n1, n2 = unit(np.array([0.75, -0.45, 0.55])), unit(np.array([-0.2, -0.75, 0.65])); d1, d2 = V @ n1 - 9, V @ n2 - 13; hollow = lambda d, V, n: np.maximum(d, 0)[:, None] * n * 0.94 + ((np.maximum(d, 0) > 0.2) * (2.6 * np.exp(-(np.linalg.norm(V - np.outer(V @ n, n), axis=1) / 13) ** 2)))[:, None] * n; W = V - hollow(d1, V, n1); d2 = W @ n2 - 13; W = W - hollow(d2, W, n2); a['rgh'] = a['rgh'] * (1 - 0.7 * (d1 > 0)); v, f, _ = scoop(30, 3, low=9); e1 = v @ n1 - 9; v = v - hollow(e1, v, n1); e2 = v @ n2 - 13; v = v - hollow(e2, v, n2); at = [-8.0, 3.0, 33.0]; o = D.hi('left', ((W + at) * MM, F), V1, stages='_b', **a); D.lo('left', ((v + at) * MM, f), src=o, stages='_b', out=3.0, deep=6, tint=('scoop', '#fbe9c4'))
    s = Surf('melt'); mm = s.out(s.mix('#f6e0b4', '#fdf0d2', s.noise(9, 3)), 0.14, sss=0.6, depth=2.0, tint=(1, 0.9, 0.75), coat=0.25); f_ = Floor(0.054, 200); q = np.hypot(f_.X, f_.Y); p = np.stack([f_.X.ravel(), f_.Y.ravel(), 0 * q.ravel()], 1); nz = noise(p, 16 * MM, 5).reshape(q.shape)
    for st, lv in (('', 12.5), ('_b', 16.0), ('_c', 9.6)): H = lv * MM + 0.5 * MM * nz; S = f_.sheet(H, H > P.z(f_.X, f_.Y) + 0.00015 + 0.0006 * np.maximum(0, nz) * (st == '_c')); pool(D, P, D.hi('melt' + st, S, mm, stages=st), st, lv * MM)
    for st, k in (('_b', 0.30), ('_c', 0.46)): V, F, a = smear(P, 0.050, 5 + len(st), (20, 7), k, 0.5, half=0.0545, n=300); P.film(D.hi('film' + st, (V, F), filmy('run' + st, '#f3dcae', '#f7ead0', '#ece9e0', 0.14), stages=st, **a), st)
    D.again(U, [(euler(math.pi / 2, 0, 0.7), (0.006, -0.006, float(P.z(0.02)) + 0.0085), 0.55)], '_c'); S = lump(27, 21, 15, 9, 16, 1.6, 2.2); o = D.hi('spoonful', S, V1, stages='_bite', rgh=smooth(0, 0.6, noise(S[0] / MM, 8, 4)), fur=0.5 + 0.4 * noise(S[0] / MM * [0.2, 1, 1], 3, 6), sk=np.zeros(len(S[0]))); D.lo('spoonful', lump(27, 21, 15, 9, 4, 0, 2.2), src=o, stages='_bite', out=2.4, deep=5, back=True, tint=('scoop', '#fbe9c4')); D.meta = dict(eat='spoon', plate=0.056, grip=0.04); return D

def make():
    D = Dish('cone', 512, 61); C = waffle(); V, F, a = cone(); o = D.hi('cone', thick(V, F, 2.0 * MM), C, stages=['', '_b', '_c'], rib=np.tile(a['rib'], 2)); lowc = cone(118, 31, (4, 16), True)[:2]; inn = lathe(np.array([[29.5, 118], [22, 88], [0, 80]])[::-1] * MM, 16); D.lo('cone', lowc, src=o, stages=['', '_b', '_c'], out=2.2, deep=4, back=True, weight=0.9)
    V1, V2 = icy('vanilla', '#fdf0d0', '#f4deb0', '#3a2415'), icy('berry', '#f2a3ad', '#dc7486', '#a5283e'); z1, z2 = 131, 176
    for nm, m, sd, R, at, tint in (('scoop', V1, 3, 34, (0.5, 0.3, z1), '#fbe9c4'), ('scoop2', V2, 8, 32, (-1.2, -0.6, z2), '#f09aa6')): V, F, a = scoop(R, sd); o = D.hi(nm, ((V + at) * MM, F), m, stages=['', '_b'] if nm == 'scoop' else '', **a); v, f, _ = scoop(R, sd, low=7); D.lo(nm, ((v + at) * MM, f), src=o, stages=['', '_b'] if nm == 'scoop' else '', out=3.0, deep=6, back=True, weight=1.0, tint=(nm, tint))
    D.meta = dict(eat='hand', grip=0.022, hold=0.065); return D
