# Soup dumplings in a bamboo steamer, on paper, with a dish of vinegar and ginger.
from larder import *; from wares import *

def pouch(seed=1, n=(64, 180), R=24.5, H=29.0, folds=19):      # a soup dumpling: thin dough sagging under its broth, gathered into folds that wind up to a knot. In mm, foot at 0. -> (V, F, dict)
    r = rng(seed); t = np.linspace(0, 1, n[0]); a = np.arange(n[1]) / n[1] * TAU; T, A = np.meshgrid(t, a, indexing='ij'); prof = arc([[0.02, 0], [0.62, 0], [0.90, 1.2], [1.0, 6.0], [0.97, 11.5], [0.84, 17.5], [0.62, 22.0], [0.40, 25.0], [0.22, 26.8], [0.13, 28.2], [0.135, 30.0], [0.08, 31.2], [0.012, 31.4]], 12); d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(prof[:, 0]) * R, np.diff(prof[:, 1])))]); rr, zz = np.interp(t * d[-1], d, prof[:, 0]) * R, np.interp(t * d[-1], d, prof[:, 1]) * H / 31.4; up = zz / H
    tw = 1.15 * smooth(0.45, 1.0, up) ** 1.4; ph = (A - tw[:, None]) * folds + 0.35 * np.sin(A * 3 + seed) + 0.25 * np.sin(A * 5 + 2 * seed); f = np.abs(((ph / TAU) % 1) - 0.5) * 2; deep = smooth(0.30, 0.70, up)[:, None] * (1 - 0.55 * smooth(0.93, 1.0, up))[:, None]; fold = (f ** 0.7 - 0.5); X = rr[:, None] * (1 + 0.045 * np.cos(2 * A + seed)[:] + 0.03 * np.cos(3 * A + 2 * seed)) + fold * deep * 2.3 * np.minimum(1, rr[:, None] / 6.0); z = zz[:, None] + 0.5 * np.sin(2 * A + seed) * up[:, None] - 0.7 * deep * (1 - f); lean = 1.2 * up[:, None] ** 2; V = np.stack([X * np.cos(A) + lean * math.cos(seed), X * np.sin(A) + lean * math.sin(seed), z], 2).reshape(-1, 3); F = grid(n[0], n[1], False, True)[:, ::-1]
    if n[0] < 20: return V * MM, F, {}
    V = V + normals(V, F) * (0.35 * noise(V, 8, seed) * (1 - 0.5 * smooth(8, 20, V[:, 2])) + 0.10 * noise(V, 2.2, seed + 1))[:, None]; full = smooth(0.62, 0.25, up)[:, None] * (0.75 + 0.35 * noise(V, 9, seed + 2).reshape(A.shape)); return V * MM, F, dict(full=np.clip(full, 0, 1).ravel(), fold=(deep * (1 - f)).ravel(), top=np.repeat(smooth(0.86, 0.97, up), n[1]))

def doughy(name='dough'): s = Surf(name); u, f, t = s.attr('full'), s.attr('fold'), s.attr('top'); n, m = s.noise(5, 4), s.noise(1.2, 3, seed=2); c = s.mix('#fbf1db', '#fffaee', n.step(0.3, 0.7)); c = s.mix(c, '#efc49a', (u + (n - 0.5) * 0.7).step(0.25, 1.05) * 0.55); c = s.mix(c, '#fbd3a2', f * 0.60); return s.out(c, 0.20 + m * 0.12 + t * 0.12, bump=m * 0.05 + n * 0.10, sss=1.0, depth=2.6, tint=(1, 0.72, 0.5), coat=0.45, coat_rough=0.09)

def bamboo_(name='bamboo', a='#dcb878', b='#c0914c', along=(1, 1, 0.04)): s = Surf(name); g = s.noise(1.3, 4, p=s.scaled(*along)); n = s.noise(18, 3, seed=2); c = s.mix(s.ramp(g * 0.6 + n * 0.4, (0.3, b), (0.55, a), (0.8, '#ebcf98')), '#8a5a28', s.attr('gap') * 0.85); return s.out(c, 0.42 + g * 0.15, bump=g * 0.12 - s.attr('gap') * 0.9, sss=0.25, depth=1.0, tint=(1, 0.75, 0.45), coat=0.12, coat_rough=0.3)

def make():
    D = Dish('dumplings', 1024, 51); r = D.r; Rw = 97.0; H = 58.0      # the steamer: a hoop of bamboo inside another, tied, a floor of slats
    P = arc([[Rw - 5.2, 18], [Rw - 5.2, 42], [Rw - 4.8, H - 1.2], [Rw - 3.2, H - 0.2], [Rw - 1.2, H], [Rw + 0.4, H - 1.4], [Rw + 0.6, H - 6], [Rw + 0.6, 30.5], [Rw + 3.4, 29.6], [Rw + 3.9, 27], [Rw + 3.9, 4], [Rw + 3.2, 0.6], [Rw + 1.2, 0], [Rw - 4, 0]], 6); V, F = lathe(P * MM, 420); a = np.arctan2(V[:, 1], V[:, 0]); z = V[:, 2] / MM; q = np.hypot(V[:, 0], V[:, 1]) / MM; gap = np.zeros(len(V))
    for c0, z0, z1 in ((0.7, 31, H), (2.9, 0, 29), (-1.9, 31, H)): w = np.abs(np.angle(np.exp(1j * (a - c0)))) * q; gap = np.maximum(gap, smooth(1.0, 0.3, w) * (z > z0) * (z < z1) * (q > Rw - 1))
    for c0 in (0.95, 1.1, 3.15, 3.3, -1.65, -1.5): w = np.abs(np.angle(np.exp(1j * (a - c0)))) * q; s_ = smooth(1.6, 0.8, w) * (q > Rw - 0.5) * (np.abs(((z - (3 if z.any() else 0)) / 9.0) % 1 - 0.5) < 0.36); V = V + np.stack([np.cos(a), np.sin(a), 0 * a], 1) * (0.8 * s_ * MM)[:, None]; gap = np.maximum(gap, 0.35 * s_)
    B = bamboo_(); o = D.hi('hoop', (V, F), B, stages=['', '_b', '_c'], gap=gap); k = [0, 6 * 2, 6 * 3, 6 * 4, 6 * 5, 6 * 7, 6 * 8, 6 * 9, 6 * 10, 6 * 12, len(P) - 1]; D.lo('hoop', lathe(P[k] * MM, 44), src=o, stages=['', '_b', '_c'], out=1.5, deep=3, weight=0.55, back=True, sharp=50)
    # the floor: slats, and a round paper with holes on it that has gone wet and wavy
    fz = 20.0; X, Y = np.meshgrid(np.linspace(-1, 1, 200), np.linspace(-1, 1, 200), indexing='ij'); 
    paper = Surf('paper'); n = paper.noise(16, 4); d_ = paper.attr('damp'); pm = paper.out(paper.mix(paper.mix('#f6f1e4', '#eee4cf', n.step(0.35, 0.7)), '#d9c39a', d_ * 0.7), paper.mix_f(0.62, 0.25, d_), bump=n * 0.5 + paper.noise(3, 3, seed=3) * 0.12, sss=0.45, depth=0.8, tint=(1, 0.85, 0.65))
    spots = [(0, 0)] + [(56 * math.cos(t), 56 * math.sin(t)) for t in np.arange(6) / 6 * TAU + 0.35]; spots = [(x + r.normal(0, 1.2), y + r.normal(0, 1.2)) for x, y in spots]
    def liner(st, gone=()):
        V, F, q, a = disc(Rw * 0.94 * MM, 220, 0.008, 4); p = V / MM; h = 0.9 * fbm(p, 30, 3, seed=5) + 0.35 * noise(p, 9, 6); damp = np.zeros(len(V))
        for i, (x, y) in enumerate(spots): w = np.hypot(p[:, 0] - x, p[:, 1] - y); damp = np.maximum(damp, smooth(27, 19, w + 2.5 * noise(p, 9, 7 + i)) * (1.0 if i in gone else 0.8)); h = h - 0.5 * smooth(26, 20, w)
        hx, hy = (p[:, 0] / 17 + 0.5), (p[:, 1] / 17 + 0.5); hole = np.hypot((hx % 1 - 0.5) * 17, (hy % 1 - 0.5) * 17); V[:, 2] = (fz + 1.6 + h) * MM; V[:, 2] -= smooth(3.4, 2.6, hole) * 1.6 * MM * (q < 0.93); curl = smooth(0.90, 1.0, q); V[:, 2] += curl * 2.6 * MM * (0.6 + 0.5 * np.sin(a * 5)); o = D.hi('paper' + st, (V, F), pm, stages=st, damp=damp); S = lathe(np.array([[0, fz + 1.7], [48, fz + 1.8], [82, fz + 1.8], [Rw * 0.94, fz + 4.4]])[::-1] * MM, 40); D.lo('paper' + st, S, src=o, stages=st, out=3, deep=6, U=S[0][S[1]][..., :2], back=True, weight=0.42 if not st else 0.6); return V, F
    dough = doughy(); U = [D.unit('pouch%d' % i, [(pouch(3 + i)[:2], dough, pouch(3 + i)[2])], (lambda S: (S[0], S[1]))(pouch(3 + i, (9, 15))[:2]), out=2.2, deep=4.5, weight=1.25) for i in range(2)]
    liner(''); z = (fz + 1.4) * MM; order = [0, 4, 5, 6, 1, 3, 2]; T = [[], []]; N = [[], []]
    for i, (x, y) in enumerate(spots): T[i % 2].append((euler(r.normal(0, 0.03), r.normal(0, 0.03), r.uniform(0, TAU)), (x * MM, y * MM, z), r.uniform(0.96, 1.03))); N[i % 2].append(order.index(i) + 1)
    [D.again(u, t, '', k) for u, t, k in zip(U, T, N)]
    # three left; none left; one in the sticks, held by its knot
    left = [order[i] for i in (4, 5, 6)]; liner('_b', [i for i in range(7) if i not in left]); liner('_c', range(7)); T = [[], []]
    for i in left: x, y = spots[i]; T[i % 2].append((euler(0, 0, r.uniform(0, TAU)), (x * MM, y * MM, z), 1.0))
    [D.again(u, t, '_b') for u, t in zip(U, T) if t]; D.again(U[0], [(euler(0.06, 0.05, 0), (0, 0, -0.0275), 1.0)], '_bite', dark=0.0)
    D.meta = dict(eat='sticks', plate=0.101, steam=[0, 0, 0.06], pieces=[dict(at=[round(spots[i][0] * MM, 4), round(spots[i][1] * MM, 4), round(z + 0.026, 4)], r=0.012) for i in order]); return D
