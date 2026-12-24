# What the dishes are made of. Each thing is made in full, as big as it is; the dish puts it where it belongs.
from oven import *

def scatter(r, n, inside, gap, tries=60):      # n places that keep their distance: inside(r) gives one place, gap: a number or one per thing
    P = []; g = np.broadcast_to(gap, (n,))
    for i in range(n):
        for _ in range(tries):
            p = np.asarray(inside(r), float)
            if all(np.linalg.norm(p[:2] - q[:2]) > (g[i] + h) / 2 for q, h in P): P.append((p, g[i])); break
    return np.array([p for p, _ in P])

def ring(r0, r1, mid=(0, 0)): return lambda r: (lambda a, q: (mid[0] + q * math.cos(a), mid[1] + q * math.sin(a), 0))(r.uniform(0, TAU), math.sqrt(r.uniform(r0 * r0, r1 * r1)))

# ---- crumbs and flakes: (V, F) of many little pieces lying at the places P (x, y; z: the ground there); size: from, to in mm
def crumbs(r, P, size=(0.8, 3.0), flat=0.65, n=2, seed=1):
    B = ball(n); S = []; k = len(P)
    for i, p in enumerate(P):
        s = size[0] * (size[1] / size[0]) ** (r.random() ** 1.6) * MM; V = B[0] * s / 2 * [r.uniform(0.8, 1.3), r.uniform(0.7, 1.1), flat * r.uniform(0.8, 1.2)]; V = V * (1 + 0.35 * noise(B[0] * 1.3 + i * 7.1, 1.0, seed) + (0.15 * noise(B[0] * 3 + i * 3.3, 1.0, seed + 1) if n > 3 else 0))[:, None]; V = V @ euler(r.normal(0, 0.3), r.normal(0, 0.3), r.uniform(0, TAU)).T; S.append((V + [p[0], p[1], p[2] - V[:, 2].min() - 0.1 * s], B[1]))
    return merge(*S)

def flakes(r, P, size=(2, 7), n=5, curl=1.0, seed=1, t=0.15):      # thin curled bits of crust
    S = []; g = np.linspace(-1, 1, n)
    for i, p in enumerate(P):
        s = size[0] * (size[1] / size[0]) ** (r.random() ** 1.5) * MM; X, Y = np.meshgrid(g, g, indexing='ij'); a = np.arctan2(Y, X); q = np.maximum(abs(X), abs(Y)); rr = q * (1 + 0.45 * noise(xyz(np.cos(a) * 1.2 + i * 5.3, np.sin(a) * 1.2, 0), 1, seed).reshape(X.shape)); x, y = rr * np.cos(a) * s / 2, rr * np.sin(a) * s / 2 * r.uniform(0.45, 0.8); k = curl * r.uniform(-1, 1) / s * 1.4; z = k * x * x + r.uniform(-0.5, 0.5) * curl / s * y * y + 0.12 * s * noise(xyz(x / s * 3 + i, y / s * 3, 0), 1, seed + 3).reshape(X.shape)
        V, F = xyz(x, y, z), grid(n, n); V, F = thick(V, F, t * MM); V = V @ euler(r.normal(0, 0.35), r.normal(0, 0.35), r.uniform(0, TAU)).T; S.append((V + [p[0], p[1], p[2] - V[:, 2].min()], F))
    return merge(*S)

# ---- a solid as a field: how far a place is from the skin of a closed shape (negative inside), on a raster. Slow to ask for, so ask on a coarse one and read between its points
class Solid:
    def __init__(s, V, F, h=2.0 * MM, pad=4.0 * MM):
        T = BVHTree.FromPolygons(V.tolist(), [f[:3] if f[2] == f[3] else f for f in F.tolist()]); (X, Y, Z), s.o = space(V.min(0) - pad, V.max(0) + pad, h); s.h = h; P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); D = np.empty(len(P), np.float32)
        for i, p in enumerate(P.tolist()): c, n, _, d = T.find_nearest(p); D[i] = d if (p[0] - c[0]) * n[0] + (p[1] - c[1]) * n[1] + (p[2] - c[2]) * n[2] > 0 else -d
        s.D = D.reshape(X.shape); s.lo, s.hi = V.min(0), V.max(0)
    def __call__(s, X, Y, Z):
        u = [np.clip((np.asarray(q) - s.o[i]) / s.h, 0, s.D.shape[i] - 1.001) for i, q in enumerate((X, Y, Z))]; i, j, k = (q.astype(int) for q in u); a, b, c = (q - np.floor(q) for q in u); D = s.D; r = 0
        for e in (0, 1):
            for f in (0, 1):
                for g in (0, 1): r = r + D[i + e, j + f, k + g] * (a if e else 1 - a) * (b if f else 1 - b) * (c if g else 1 - c)
        return r

# ---- noodles: every one is a line that falls on what lies there already
def nest(fl, r, paths, rad, stiff=8, step=1.4, sect=None, n=9, wob=0.05, sink=0.0):      # lays the lines (x, y in meters) one after the other on the floor fl; rad: how thick (a number); sect: a cross-section, for flat ones. -> (V, F, along, which)
    fl.lines = getattr(fl, 'lines', []); S = []; a = np.arange(10) / 10 * TAU; off = np.concatenate([[[0, 0]], np.stack([np.cos(a), np.sin(a)], 1) * 0.55, np.stack([np.cos(a), np.sin(a)], 1) * 0.92]); top = np.sqrt(np.maximum(0, 1 - (off ** 2).sum(1)))
    for i, P in enumerate(paths):
        P = even(P, step * MM); Q3 = drape(fl, P, rad, stiff, lift=-sink); fl.lines.append(Q3); x = (Q3[:, None, 0] + off[None, :, 0] * rad).ravel(); y = (Q3[:, None, 1] + off[None, :, 1] * rad).ravel(); z = (Q3[:, None, 2] + top[None] * rad).ravel(); u, v = np.round((x + fl.half) / fl.h).astype(int), np.round((y + fl.half) / fl.h).astype(int); m = (u >= 0) & (v >= 0) & (u < fl.n) & (v < fl.n); np.maximum.at(fl.H, (u[m], v[m]), z[m])
        q = rad * (1 + wob * noise(xyz(np.arange(len(P)) * 0.13 + i * 9.1, 0), 1, 3)); tw = None if sect is None else np.cumsum(noise(xyz(np.arange(len(P)) * 0.06 + i * 5.7, 1), 1, 4)) * 0.16; V, F = tube(Q3, q, n, sect, twist=tw); S.append((V, F))
    V, F, I = merge(*S); return V, F, np.concatenate([np.repeat(np.arange((len(s[0]) - 2) // (n if sect is None else len(sect))) * step, n if sect is None else len(sect)).tolist() + [0, 0] for s in S]), I

def ropes(L, rad, n=5, step=8.5):      # light tubes along lines, with picture coordinates of their own: each a strip as long as it is. -> (V, F), U, which
    S, U, C = [], [], []
    for i, q in enumerate(L): l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); m = max(4, int(l[-1] / (step * MM)) + 1); j = np.unique(np.searchsorted(l, np.linspace(0, l[-1] * 0.9999, m))); S.append(tube(q[j], rad, n, cap=False)); a, b = np.meshgrid(np.arange(len(j) - 1), np.arange(n), indexing='ij'); a, b = a.ravel(), b.ravel(); w = TAU * rad / n; U.append(np.stack([np.stack([l[j][x], y * w], 1) for x, y in ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1))], 1)[:, ::-1]); C.append(np.full(len(a), i))
    return merge(*S)[:2], np.concatenate(U), np.concatenate(C)

def loops(r, k, R, wide, length, mid=(0, 0), oval=0.12):      # lines that run round in a nest: R(i / k) how far out, wide: how much that changes on the way
    L = []
    for i in range(k):
        q = R(i / max(1, k - 1), r); s = r.choice([-1, 1]) if r.random() < 0.12 else 1; m = max(8, int(length / 0.006)); a0 = r.uniform(0, TAU); t = np.linspace(0, 1, m); w = 1 + wide * noise(xyz(t * 2.2 + i * 3.7, 0), 1, 7) + 0.5 * wide * noise(xyz(t * 6 + i * 1.7, 0), 1, 8); a = a0 + s * t * length / max(0.012, q); e, f = r.normal(0, 0.09, 2) * max(q, 0.02) * 2.2; o = 1 + oval * float(np.clip(r.normal(), -1.2, 1.2)); L.append(arc(np.stack([mid[0] + e + q * w * np.cos(a) * o, mid[1] + f + q * w * np.sin(a) / o], 1), 5))
    return L

def stray(r, k, length, inside, curl=30.0):      # lines that lie about anyhow, in curls about so many mm wide
    L = []
    for i in range(k): p = np.asarray(inside(r), float)[:2]; m = max(8, int(length / 0.004)); s = np.linspace(0, length, m); c = r.choice([-1, 1]) / (curl * MM) * r.uniform(0.35, 1.2) * (1 + 1.1 * noise(xyz(s / 0.035 + i * 11.3, 3), 1, 12) + 0.8 * noise(xyz(s / 0.014 + i * 5.1, 7), 1, 13)); a = r.uniform(0, TAU) + np.cumsum(c) * length / m; P = np.cumsum(np.stack([np.cos(a), np.sin(a)], 1), 0) * length / m; L.append(arc(P - P.mean(0) + p, 4))
    return L

# ---- leaves. n: how finely (the light mesh is the same leaf with fewer points). -> (V, F, dict of numbers at the points: ven: how near a vein, v: out from the middle)
def leaf(kind, L, W, seed=1, n=(46, 30), t=0.28):
    u, v = np.meshgrid(np.linspace(0, 1, n[0]), np.linspace(-1, 1, n[1]), indexing='ij'); av = np.abs(v); L, W = L * MM, W * MM; jig = noise(xyz(u * 2.2 + seed * 7.7, v * 1.1), 1, seed).reshape(u.shape)
    if kind == 'basil': w = (np.maximum(u, 0) ** 0.62 * np.maximum(1 - u, 0) ** 0.72) / 0.40 * W / 2 * 0.92; N = 6.0; s = (u - 0.20 * av ** 1.25) * N; q = np.abs((s + 0.5) % 1 - 0.5); ven = np.maximum(np.exp(-(av * w / (0.7 * MM)) ** 2), 0.75 * np.exp(-(q / 0.07) ** 2) * (1 - smooth(0.7, 1, av))); puff = np.sin(np.clip(q * 2, 0, 1) * math.pi / 2) ** 0.8 * np.sin(math.pi * np.clip(av, 0, 1) ** 0.8) * 0.9 * MM; z = 0.20 * w * np.sin(av * 2.35) - 0.55 * L * (u - 0.4) ** 2 + puff + 1.3 * MM * jig * av
    elif kind == 'spinach': w = np.sin(math.pi * np.clip(u, 0, 1) ** 0.75) ** 0.8 * W / 2; N = 5.0; s = (u - 0.24 * av) * N; q = np.abs((s + 0.5) % 1 - 0.5); ven = np.maximum(np.exp(-(av * w / (1.0 * MM)) ** 2), 0.7 * np.exp(-(q / 0.08) ** 2)); z = 0.12 * w * av ** 2 - 0.35 * L * (u - 0.4) ** 2 + np.sin(np.clip(q * 2, 0, 1) * math.pi / 2) * 1.2 * MM * (av > 0.02) + 4 * MM * av ** 2 * noise(xyz(u * 5 + seed, v * 0.7), 1, seed + 1).reshape(u.shape)
    elif kind == 'mint':
        N = 7.0; tooth = 1 + 0.07 * (2 * np.abs((u * 13) % 1 - 0.5) - 0.5) * smooth(0.6, 1, av); w = (np.maximum(u, 0) ** 0.6 * np.maximum(1 - u, 0) ** 0.7) / 0.40 * W / 2 * 0.92 * tooth; s = (u - 0.26 * av) * N; q = np.abs((s + 0.5) % 1 - 0.5); ven = np.maximum(np.exp(-(av * w / (0.6 * MM)) ** 2), 0.9 * np.exp(-(q / 0.09) ** 2)); z = 0.10 * w * np.sin(av * 2.6) - 0.5 * L * (u - 0.45) ** 2 + np.sin(np.clip(q * 2, 0, 1) * math.pi / 2) * 1.0 * MM * np.sin(math.pi * np.clip(av, 0, 1) ** 0.7) + 0.35 * MM * noise(xyz(u * L / MM / 2.2, v * w / MM / 2.2, seed), 1, 5).reshape(u.shape)
    x, y = v * w, (u - 0.5) * L; bend = 0.10 * W * noise(xyz(u * 1.3 + seed * 3.1, 0), 1, seed + 2).reshape(u.shape); V, F = xyz(x + bend, y, z), grid(*n)[:, ::-1]; ven = ven.ravel(); e = av.ravel(); k = len(V)
    if t: V, F = thick(V, F, t * MM); ven, e = np.tile(ven, 2), np.tile(e, 2)
    return V, F, dict(ven=ven, v=e, under=np.repeat([0.0, 1.0], k) if t else np.zeros(k))

def frill(L, W, seed=1, n=(60, 120), wave=1.0, t=0.35, spread_=1.0, curl=0.25, us=None):      # a leaf of lettuce: a pale rib that fans out into a rim with far too much length for its place, so that it ruffles
    us = np.linspace(0, 1, n[0]) if us is None else np.asarray(us, float); n = (len(us), n[1]); u, a = np.meshgrid(us, np.linspace(-1, 1, n[1]), indexing='ij'); L, W = L * MM, W * MM; rim = 1 + 0.10 * noise(xyz(a * 3.1 + seed * 5, 0), 1, seed).reshape(u.shape) + 0.05 * noise(xyz(a * 11 + seed * 5, 0), 1, seed + 1).reshape(u.shape); th = a * 1.05 * spread_ * (0.35 + 0.65 * u ** 0.7); rr = L * u * rim * (1 - 0.16 * a ** 2); x = np.sin(th) * rr * W / L * 1.05; y = np.cos(th) * rr - L * 0.5
    g = u ** 2.4 * wave; ph = a * 9 + 1.7 * noise(xyz(a * 2.5 + seed, u * 1.2), 1, seed + 3).reshape(u.shape); z = g * (6.0 * np.sin(ph * 1.15 + seed) + 3.4 * np.sin(ph * 2.7 + 1.3 * seed + u * 2)) * MM + g * u ** 2 * 2.0 * MM * np.sin(ph * 6.1 + u * 4) + curl * L * (u * 0.9) ** 2 * 0.5 + 0.10 * W * np.abs(a) ** 1.6 * u; push = g * 3.2 * MM * np.cos(ph * 2.7 + 1.3 * seed + u * 2); y = y + push * np.cos(th) * u; x = x + push * np.sin(th) * u
    net = cells(xyz(x / MM + seed * 13, y / MM), 7.0, seed)[1] - cells(xyz(x / MM + seed * 13, y / MM), 7.0, seed)[0]; ribs = np.abs(np.sin(a * 7.0 * (1 + 0.1 * np.sin(u * 5)))) ; ven = np.maximum(np.maximum(np.exp(-(a * u * 5.5 / (1.15 - 0.75 * u)) ** 2), 0.7 * np.exp(-(ribs / (0.10 + 0.05 * u)) ** 2) * smooth(0.12, 0.4, u) * (1 - 0.5 * u)), 0.55 * np.exp(-(net.reshape(u.shape) / 0.55) ** 2) * smooth(0.25, 0.5, u)); z = z - (1 - ven) * 0.0 + ven * -0.3 * MM * u - np.exp(-(a * 4) ** 2) * (1 - u) * 1.2 * MM
    V, F = xyz(x, y, z), grid(*n)[:, ::-1]; d = dict(ven=ven.ravel(), u=u.ravel()); k = len(V)
    if t: V, F = thick(V, F, (t * (1.0 + 4.5 * np.exp(-(a * 3.5) ** 2) * (1 - u) ** 1.5)).ravel() * MM); d = {q: np.tile(w, 2) for q, w in d.items()}
    return V, F, d

def green(name, base='#4f7d22', dark='#2f5614', vein='#8fb257', rough=0.32, coat=0.25, depth=0.8, sss=0.55, under='#8aa668'):      # the surface of a leaf
    s = Surf(name); v = s.attr('ven'); n = s.noise(7, 4); c = s.mix(s.mix(base, dark, n.step(0.35, 0.7)), vein, v * 0.75); c = s.mix(c, under, s.attr('under') * 0.6); return s.out(c, rough + s.noise(3, 3, seed=2) * 0.16, bump=s.noise(1.1, 3) * 0.10 - v * 0.12, sss=sss, depth=depth, tint=(0.7, 1.0, 0.25), coat=coat, coat_rough=0.15)

def lettuce(name, base='#8cbc3c', dark='#5f9a28', rib='#e2ecba', rough=0.28):
    s = Surf(name); u = s.attr('u'); v = s.attr('ven'); n = s.noise(9, 4); c = s.mix(s.ramp(u + (n - 0.5) * 0.35, (0.0, '#f0f2d8'), (0.28, '#d3e09c'), (0.55, base), (1.0, dark)), rib, v * 0.62); return s.out(c, rough + s.noise(4, 3, seed=2) * 0.2, bump=s.noise(1.6, 3) * 0.12 - v * 0.1, sss=0.6, depth=1.0, tint=(0.7, 1.0, 0.3), coat=0.35, coat_rough=0.12)

# ---- rice: grains all over the skin of a heap (V, F), three layers deep
GRAIN = None
def grain(l=6.0, d=2.5, bend=0.25, n=8, m=9):      # one grain, along x, in mm
    t = np.linspace(-1, 1, m); q = d / 2 * np.maximum(0.02, 1 - np.abs(t) ** 2.7) ** 0.5; q[0] = q[-1] = d * 0.12; q[-2] *= 0.86; P = np.stack([t * l / 2, np.zeros(m), bend * (1 - t * t)], 1); V, F = tube(P * MM, q * MM, n); V[:, 1] *= 0.86; return V, F

def heap_of_grains(r, S, one, k, layers=((-1.9, 1.0), (-0.7, 1.0), (0.45, 0.75)), lean=0.38, size=0.09):      # -> (V, F, rnd)
    V, F = S[:2]; N = normals(V, F); a = np.linalg.norm(np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]), axis=1); c = np.cumsum(a) / a.sum(); P, R, Z = [], [], []
    for d, share in layers:
        m = int(k * share); f = F[np.searchsorted(c, r.random(m))]; w = r.random((m, 2)); q = (V[f[:, 0]] * (1 - w[:, :1]) + V[f[:, 1]] * w[:, :1]) * (1 - w[:, 1:]) + (V[f[:, 3]] * (1 - w[:, :1]) + V[f[:, 2]] * w[:, :1]) * w[:, 1:]; nn = unit(N[f].mean(1) + r.normal(0, lean * 0.4, (m, 3))); t = unit(np.cross(nn, r.normal(size=(m, 3)))); t = unit(t + nn * r.normal(0, lean, (m, 1))); b = unit(np.cross(nn, t)); nn = np.cross(t, b); P.append(q + nn * d * MM); R.append(np.stack([t, b, nn], 2)); Z.append(1 + r.normal(0, size, (m, 3)))
    P, R, Z = np.concatenate(P), np.concatenate(R), np.concatenate(Z); V, F, I = many(one, R, P, Z); return V, F, r.random(len(P))[I]

def ricey(name='rice', c='#f3eee1', warm='#e4dbc2', rough=0.26, sss=0.8): s = Surf(name); a = s.attr('rnd'); return s.out(s.mix(s.mix(warm, c, a.step(0.0, 0.5)), '#fbf8f0', s.noise(1.6, 2).step(0.5, 0.7) * 0.4), rough + a * 0.14, bump=s.noise(0.8, 2) * 0.03, sss=sss, depth=1.6, tint=(1, 0.86, 0.66), coat=0.2, coat_rough=0.12)

# ---- sauces and cheese on a floor of heights
def sauce(fl, t, soak=2.2, lumps=None, keep=-0.4, base=None):      # a thick sauce poured over what lies on the floor: t (a raster, in mm): how much of it stands where; soak: how far it evens out what is under it; lumps: added on top (mm). It raises the floor. -> (V, F)
    H0 = fl.H; S = fl.blur(soak * MM); S = np.maximum(S, H0 * 0.35 + S * 0.65) + t * MM + (0 if lumps is None else lumps * MM * smooth(-0.5, 1.5, t)); on_ = S > H0 + keep * MM; fl.H = np.maximum(H0, S); return fl.sheet(S, on_ if base is None else on_ | (t > 0))

def blob(fl, x, y, R, seed=1, wob=0.35, sharp=1.0):      # about 1 in the middle of a patch with an uneven rim, 0 at its rim, below 0 outside (a raster)
    d = np.stack([fl.X - x, fl.Y - y], 2); q = np.hypot(d[..., 0], d[..., 1]); a = np.arctan2(d[..., 1], d[..., 0]); w = 1 + wob * noise(xyz(np.cos(a) * 1.3 + seed * 3.3, np.sin(a) * 1.3, 0), 1, seed).reshape(q.shape) + wob * 0.5 * noise(xyz(np.cos(a) * 3.1 + seed * 3.3, np.sin(a) * 3.1, 0), 1, seed + 1).reshape(q.shape); return (1 - (q / (R * w)) ** 2) * sharp

def tomatoey(name='sauce', dark='#84260e', mid='#ad3a18', light='#c9582a', oil='#d67a35', rough=0.24, flecks=True):
    s = Surf(name); a = s.noise(5.5, 5, 0.6); b = s.noise(1.3, 3, seed=3); c = s.ramp(a * 0.7 + b * 0.3, (0.33, dark), (0.5, mid), (0.66, light)); c = s.mix(c, oil, s.noise(9, 3, seed=4).step(0.56, 0.72) * 0.6); h = a * 1.1 + b * 0.35
    if flecks: k = s.cells(3.2, p=s.warp(1.2, 3), seed=2); c = s.mix(c, '#2f4a14', k.step(0.13, 0.08) * s.noise(6, 1, seed=6).step(0.5, 0.55) * 0.9)
    return s.out(c, rough + b.step(0.4, 0.8) * 0.18, bump=h * 0.8, sss=0.25, depth=1.4, tint=(1, 0.35, 0.15), coat=0.25, coat_rough=0.12)

def smear(P, R, seed=1, streak=(36, 5), cover=0.55, high=0.35, mid=(0, 0), half=0.1, n=380, wob=0.5):      # what stays on a plate: a film of sauce, wiped about by fork and bread, and drops. -> (V, F, dict(th: how thick, 0..1))
    f = Floor(half, n); r = rng(seed); fl = np.stack([f.X.ravel(), f.Y.ravel(), f.X.ravel() * 0], 1); N = lambda s, k, o=3: fbm(fl, s * MM, o, seed=seed + k).reshape(f.X.shape); t = np.full(f.X.shape, -9.0); X0, Y0 = f.X + 7 * MM * N(26, 1), f.Y + 7 * MM * N(26, 2)
    for i in range(3):      # each wipe goes round a middle of its own
        a0 = r.uniform(0, TAU); cx, cy = mid[0] + R * 0.55 * math.cos(a0), mid[1] + R * 0.55 * math.sin(a0); q = np.hypot(X0 - cx, Y0 - cy); a = np.arctan2(Y0 - cy, X0 - cx); s = noise(xyz(np.cos(a) * q / (streak[0] * MM) + i * 9, np.sin(a) * q / (streak[0] * MM), q / (streak[1] * MM)), 1, seed + i * 5).reshape(q.shape); w = np.clip(blob(f, mid[0] + R * 0.35 * math.cos(a0 + 2), mid[1] + R * 0.35 * math.sin(a0 + 2), R * r.uniform(0.6, 0.9), seed + i, wob), -1.2, 0.6); t = np.maximum(t, w + 0.6 * s)
    t = t + 0.8 * N(13, 5, 4) - (1 - cover) * 1.15
    for i in range(int(26 * cover)): a, q, s = r.uniform(0, TAU), R * math.sqrt(r.uniform(0.1, 1.35)), r.uniform(0.6, 2.2) * MM; d = np.hypot(f.X - mid[0] - q * math.cos(a), (f.Y - mid[1] - q * math.sin(a)) * r.uniform(0.7, 1.3)) / s; t = np.maximum(t, 0.7 * (1 - d * d))
    th = np.clip(t, 0, 1.2) ** 0.7; V, F, u = part(*f.sheet(P.z(f.X, f.Y) + (0.03 + th * high) * MM), (t > 0).ravel(), True); return V, F, dict(th=np.clip(th.ravel()[u], 0, 1))

def filmy(name, thick_='#a5380f', thin_='#dc7a48', ground='#f1eee6', rough=0.2):      # its surface: where it is thin the plate shines through
    s = Surf(name); t = s.attr('th'); n = s.noise(1.6, 3); k = t + (n - 0.5) * 0.35; return s.out(s.mix(s.mix(ground, thin_, k.step(0.0, 0.3)), s.ramp(s.noise(3, 4, seed=3), (0.35, thick_), (0.65, thin_)), k.step(0.3, 0.9)), rough + n * 0.15, bump=n * 0.12 * 1.0, sss=0.15, depth=1.0, coat=0.2, coat_rough=0.12)

def lifted(D, r, m, k=14, rad=0.98, sect=None, wide=17, fall=(50, 90), tris_=640, name='lift', extra=(), **attr):      # noodles hung over the sticks, on their way to the mouth: the bite of every noodle dish. extra: more things in it: [(V, F, surface, numbers), ...]
    L = []
    for i in range(k): t = np.linspace(-1, 1, 60); y = ((i + 0.5) / k - 0.5) * wide + r.normal(0, 0.8); d1, d2 = r.uniform(*fall), r.uniform(*fall); w = 3.6 + 1.5 * (i % 3); x = np.where(np.abs(t) < 0.12, w * np.sin(t / 0.12 * math.pi / 2), np.sign(t) * w) + 2.2 * noise(xyz(t * 3 + i * 4, 0), 1, 3) * np.abs(t); z = np.where(np.abs(t) < 0.12, 2.6 * np.cos(t / 0.12 * math.pi / 2), -np.where(t < 0, d1, d2) * (np.abs(t) - 0.12) / 0.88); L.append(arc(np.stack([x * (1 - 0.35 * np.abs(t)), y * (1 - 0.30 * np.abs(t)) + 1.4 * np.sin(t * 9 + i), z], 1) * MM, 3))
    tw = lambda q, i: None if sect is None else np.cumsum(noise(xyz(np.arange(len(q)) * 0.03 + i * 5.7, 1), 1, 4)) * 0.10; S = [tube(q, rad * MM, 8, sect, twist=tw(q, i), up=(1, 0, 0)) for i, q in enumerate(L)]; V, F, _ = merge(*S); hi = [D.hi(name, (V, F), m, stages='_bite', **{q: np.full(len(V), v) for q, v in attr.items()})] + [D.hi('%s_%d' % (name, i), e[:2], e[2], stages='_bite', **(e[3] if len(e) > 3 else {})) for i, e in enumerate(extra)]; fat = rad * 1.2 if sect is None else rad * 1.05; D.lo(name, melt(merge(*[tube(q, fat * MM, 7, None if sect is None else np.asarray(sect) * [1.8, 1.0], up=(1, 0, 0)) for q in L], *[e[:2] for e in extra])[:2], 0.0015, 2, tris_), src=hi, stages='_bite', back=True, out=1.8, deep=4.5)

def leftovers(D, r, P, st, R, film=None, cover=0.42, ground='#f1eee6', bits_=0, crumb=('#b57636', '#e8c27e'), host=None, mid=(0, 0), seed=5, half=0.13, size=(0.8, 3.6), streak=(40, 8), high=0.4, clear=None):      # what a meal leaves on the plate: a film of sauce (film: thick color, thin color), crumbs (host: the light mesh whose picture they borrow)
    if film: V, F, a = smear(P, R, seed, streak, cover, high, mid, half, 420); P.film(D.hi('film' + st + str(seed), (V, F), filmy('film%s%d' % (st, seed), film[0], film[1], ground, 0.14), stages=st, **a), st)
    if not bits_: return
    s = Surf('crumb' + st); cm = s.out(s.mix(crumb[0], crumb[1], s.noise(2, 3)), 0.6); c = scatter(r, bits_, ring(0.0, R * 1.05, mid), 0.004); c = c[[clear is None or clear(*q[:2]) for q in c]]
    if len(c): c[:, 2] = P.z(c[:, 0], c[:, 1]); s0 = r.bit_generator.state; D.hi('crumbs' + st, crumbs(r, c, size, n=4), cm, stages=st); r.bit_generator.state = s0; D.lo('crumbs' + st, crumbs(r, c, size, n=1)[:2], stages=st, borrow=host)

def sheet_low(W, keep, n=(170, 110), m=(18, 13), t=5.0):      # the light mesh of a bread or the like of which a part is gone: W: its upper side as n x n points, keep: which of them are left. (Melting or thinning such a sheet eats it up)
    j = (np.linspace(0, n[0] - 1, m[0]).astype(int)[:, None] * n[1] + np.linspace(0, n[1] - 1, m[1]).astype(int)[None]).ravel(); V, F = part(W[j], grid(*m), keep[j]); return thick(V, F, t * MM)

def pool(D, P, o, st, level, tint=None, n=26, weight=0.8):      # the light mesh of something that stands in a bowl, up to that height (m): deeper than a film, so it needs a face of its own
    L = level - P.at[2]; k = int(np.argmin(np.abs(P.P[:, 1] - L))); R = float(np.interp(L, P.P[k // 2:, 1], P.P[k // 2:, 0])) + 0.0006; S = lathe(np.array([[0, level], [R * 0.45, level], [R - 0.0022, level], [R, level + 0.0008]])[::-1], n); D.lo(o.name + '_p', (S[0] + [P.at[0], P.at[1], 0], S[1]), src=o, stages=st, out=1.4, deep=2.4, U=S[0][S[1]][..., :2], back=True, tint=tint, weight=weight)

def put(S, at=(0, 0, 0), rx=0.0, ry=0.0, rz=0.0, s=1.0):      # a shape sized, turned (degrees: about x, then y, then z) and moved
    return ((S[0] * s) @ euler(rx * D2R, ry * D2R, rz * D2R).T + np.asarray(at, float), *S[1:])

# ---- stiff things that fall flat on what lies there: chips, sticks, strips
def rest(fl, x, y, h, l, rad, most=0.9):      # a stick of length l with heading h (radians) over x, y: it comes to lie on two points, one on each side of its middle. -> (R, place)
    s = np.linspace(-l / 2, l / 2, 32); z = fl.under(x + np.cos(h) * s, y + np.sin(h) * s, rad * 0.8, 6) + rad; a, b = np.where(s < 0)[0], np.where(s > 0)[0]; m = (z[a][:, None] * s[b][None] - z[b][None] * s[a][:, None]) / (s[b][None] - s[a][:, None]); i, j = np.unravel_index(np.argmax(m), m.shape); k = float(np.clip((z[b[j]] - z[a[i]]) / (s[b[j]] - s[a[i]]), -most, most)); mid = float(np.max(z - k * s)) if abs(k) == most else float(m[i, j]); return euler(0, -math.atan(k), h), np.array([x, y, mid])

def fry(l=70, w=8.5, seed=1, n=(46, 28), bend=2.5, rough=1.0):      # a chip of potato, along x, in mm. -> (V, F, dict)
    r = rng(seed); u = np.linspace(-1, 1, n[0]); a = np.arange(n[1]) / n[1] * TAU + math.pi / 4; q = (np.abs(np.cos(a)) ** 5 + np.abs(np.sin(a)) ** 5) ** -0.2 if n[1] > 6 else np.full(n[1], 1.36); P = np.stack([u * l / 2, bend * (u * u - 0.4) * r.choice([-1, 1]) + 0.8 * np.sin(u * 3 + seed), 0.5 * bend * np.sin(u * 2 + seed)], 1); t = w / 2 * (1 - 0.10 * u * r.choice([-1, 1])) * (1 - 0.18 * smooth(0.93, 1.0, np.abs(u))); V, F = tube(P * MM, np.outer(t, q) * MM, n[1], np.stack([np.cos(a), np.sin(a)], 1)); m = len(V); c = np.concatenate([np.tile((np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))) < 0.86).astype(float), n[0]), [0, 0]]); e = np.concatenate([np.repeat(smooth(0.82, 1, np.abs(u)), n[1]), [1, 1]])
    c = flow(V, F, c, 2) if n[1] > 6 else c; d = (0.30 * fbm(V + seed, 3.2 * MM, 3, seed=seed) + 0.35 * smooth(0.25, 0.7, noise(V + seed, 3.0 * MM, seed + 4)) + 0.10 * noise(V, 0.9 * MM, seed + 9)) * rough if n[1] > 6 else np.zeros(m); return swell(V, F, d * MM), F, dict(edge=c, end=e, lift=d)

def crisped(name='fry', pale='#fbe08e', mid='#f6c358', brown='#dc9632', dark='#96561a', by=0.0):
    s = Surf(name); n = s.noise(9, 4, 0.6); m = s.noise(1.5, 3, seed=2); k = s.attr('edge') * 0.22 + s.attr('end') * 0.30 + s.attr('lift') * 0.35 + (n - 0.5) * 0.85 + (m - 0.5) * 0.3 + 0.16 + by; return s.out(s.ramp(k, (0.05, pale), (0.34, mid), (0.66, brown), (1.0, dark)), 0.42 + m * 0.2 - k * 0.1, bump=m * 0.18 + s.noise(0.6, 2, seed=5) * 0.06, sss=0.45, depth=1.4, tint=(1, 0.66, 0.3), coat=0.18, coat_rough=0.25)

# ---- slices of round things, seen from above: a sheet with its colors written on its points
def disc(R, n, wob=0.03, seed=1):      # a round sheet of even squares (n x n points pressed into a circle). -> V, F, q (0 middle .. 1 rim), a
    g = np.linspace(-1, 1, n); u, v = np.meshgrid(g, g, indexing='ij'); m = np.maximum(np.abs(u), np.abs(v)); l = np.hypot(u, v); k = np.where(l > 0, m / np.maximum(l, 1e-9), 1); x, y = u * k, v * k; a = np.arctan2(y, x); q = np.hypot(x, y); w = 1 + wob * noise(xyz(np.cos(a) * 1.4 + seed * 3, np.sin(a) * 1.4, 0), 1, seed).reshape(u.shape); return xyz(x * w * R, y * w * R, 0), grid(n, n), q.ravel(), a.ravel()

def mixc(a, b, t): return np.asarray(a)[None] * (1 - t[:, None]) + np.asarray(b)[None] * t[:, None] if np.ndim(a) == 1 and np.ndim(b) == 1 else (a if np.ndim(a) == 2 else np.asarray(a)[None]) * (1 - t[:, None]) + (b if np.ndim(b) == 2 else np.asarray(b)[None]) * t[:, None]

def tomato_slice(R=36, t=6, seed=1, n=130, rooms=5):      # -> (V, F, dict(col, wet)): flesh, chambers with jelly and seeds, a pale heart, the skin round it
    r = rng(seed); V, F, q, a = disc(R * MM, n, 0.05, seed); x, y = V[:, 0] / MM, V[:, 1] / MM; d = q * R; P = np.stack([x, y, x * 0 + seed * 5], 1); s = (a / TAU * rooms + 0.10 * noise(P, 14, seed) + seed * 0.37) % 1; wall = np.minimum(s, 1 - s) * TAU / rooms * d; big = 0.8 + 0.25 * r.random(rooms)[(np.floor(a / TAU * rooms + 0.10 * noise(P, 14, seed) + seed * 0.37) % rooms).astype(int)]
    room = smin(smin(wall - 1.9, (R * 0.80 * (0.94 + 0.06 * big) - d), 3.0), d - R * 0.27 * big, 3.0) + 0.5 * noise(P, 5, seed + 3); gel = smooth(-0.2, 0.6, room); flesh = mixc(lin('#d4492e'), lin('#e2735a'), smooth(-0.5, 0.6, fbm(P, 3.5, 3, seed=seed + 1))); flesh = mixc(flesh, lin('#eda58c'), 0.8 * smooth(R * 0.22, R * 0.05, d)); flesh = mixc(flesh, lin('#f0b79a'), 0.35 * smooth(1.6, 0.6, np.abs(noise(P, 6, seed + 7)) * 6) * smooth(R * 0.75, R * 0.6, d)); flesh = mixc(flesh, lin('#b32a16'), smooth(R * 0.93, R * 0.985, d)); jelly = mixc(lin('#b8401c'), lin('#d0762e'), smooth(-0.6, 0.7, noise(P, 5, seed + 5))); col = mixc(flesh, jelly, gel); z = -gel * 1.1 + 0.18 * fbm(P, 2.5, 2, seed=seed + 8) * (1 - gel)
    k = np.where(room > 1.5)[0]; seeds = []
    for _ in range(rooms * 9):
        i = k[r.integers(len(k))]
        if all(np.hypot(*(np.array([x[i], y[i]]) - g[:2])) > 3.4 for g in seeds): seeds.append(np.array([x[i], y[i], a[i] + r.normal(0, 0.6)]))
    for sx, sy, h in seeds: u, w = (x - sx) * math.cos(h) + (y - sy) * math.sin(h), -(x - sx) * math.sin(h) + (y - sy) * math.cos(h); e = np.hypot(u / 1.75, w / (1.15 - 0.22 * u / 1.75)); m = smooth(1.15, 0.8, e); col = mixc(col, mixc(lin('#e9d08c'), lin('#f3e6b8'), smooth(1, 0, e)), m * 0.9); z = np.maximum(z, -0.5 * (e < 1.4) - 9 * (e >= 1.4) + 0.75 * np.sqrt(np.clip(1 - e * e, 0, 1)))
    V[:, 2] = z * MM - smooth(0.965, 1, q) * 0.5 * MM; k = len(V); V, F = thick(V, F, np.full(k, t * MM) + V[:, 2]); return V, F, dict(col=np.concatenate([col, mixc(col * 0 + lin('#c93a22'), lin('#b32a16'), smooth(0.9, 1, q))]), wet=np.tile(gel, 2))

def sliced(name, rough=0.3, wet=0.14, sss=0.5, depth=2.0, tint=(1, 0.5, 0.3), bump=0.08, coat=0.3):      # the surface of such a slice
    s = Surf(name); n = s.noise(1.2, 3); w = s.attr('wet'); return s.out(s.tone(s.attr('col', 'c'), 0.5, 1.0, n.step(0.2, 0.8, 0.88, 1.12)), s.mix_f(rough + n * 0.15, wet, w), bump=n * bump, sss=sss, depth=depth, tint=tint, coat=coat, coat_rough=0.08)

# ---- bitten off, cut through: takes a volume (V, F) out of a thing; the new face gets the surface mat (its inside)
def welded(me, out=False):      # points that lie in one place become one (a shape turned on the wheel has those at its axis many times over, a box those of its edges twice: like that nothing can be cut out of it, or with it); out: all faces look outward
    bm = bmesh.new(); bm.from_mesh(me); k = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if out else None; bm.to_mesh(me) if out or len(bm.verts) != k else None; bm.free(); return me

def carve(o, S, mat=None):      # takes the volume S out of o; mat: the surface of the cut
    welded(o.data); S = capped(*S[:2])[:2] if len(rimof(*S[:2])) else S[:2]
    alone = not o.users_collection; bpy.context.scene.collection.objects.link(o) if alone else None      # (what is in no scene is never worked out: nothing would be cut)
    n = len(o.data.polygons); have = [q.name for q in o.data.materials]
    if mat and mat.name not in have: o.data.materials.append(mat)
    ms = list(o.data.materials); cs = welded(shape('cutter', *S[:2], mats=ms), True); cs.polygons.foreach_set('material_index', np.full(len(cs.polygons), [q.name for q in ms].index(mat.name) if mat else 0, np.int32)); c = bpy.data.objects.new('cutter', cs); bpy.context.scene.collection.objects.link(c); bpy.context.view_layer.update()      # (the new faces keep their number, so both have the same list of surfaces)
    for solver in ('MANIFOLD', 'FLOAT', 'EXACT'):      # (the quick ones first; a shape they cannot do comes back whole or empty)
        m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = solver
        if solver == 'EXACT': m.material_mode = 'INDEX'
        k = o.modifiers.new('t', 'TRIANGULATE'); k.min_vertices = 5; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear()
        if len(me.polygons) and len(me.polygons) != n: o.data = me; break
        bpy.data.meshes.remove(me)
    else:      # (none of them could, or nothing would be left: what lies inside goes, face by face)
        V, F = points(o.data), faces(o.data); gone = np.where(inside_of((points(cs), faces(cs)), V[F].mean(1)))[0]; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context='FACES'); bm.to_mesh(o.data); bm.free(); say('cut face by face:', o.name, len(gone), 'of', len(F))
    bpy.context.scene.collection.objects.unlink(o) if alone else None; bpy.data.objects.remove(c); return o

def bites(mid, along, R=21, k=3, seed=1, step=0.72, tall=0.13, h=1.6, arch=0.25):      # the mark of teeth: k round bites beside each other, across the direction `along` (degrees; what lies on that side of mid is gone). -> (V, F), a closed volume
    a = along * D2R; d, e = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); r = rng(seed); W = (k * R * step + R + 14) * MM; (X, Y, Z), o = space([-W, -W, -0.02], [W, W, tall], h * MM); P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); D = np.full(X.shape, 9.0, np.float32)
    for i in range(k): s = (i - (k - 1) / 2) * 2 * R * step * MM; t = (R * 0.9 + 6 * abs(i - (k - 1) / 2) ** 1.5 * arch * 2) * MM + r.normal(0, 1.2) * MM; q = e * s + d * t; D = smin(D, np.sqrt((X - q[0]) ** 2 + (Y - q[1]) ** 2 + (0.35 * (Z - 0.045)) ** 2) - R * MM * r.uniform(0.95, 1.08), 1.5 * MM)
    D = np.minimum(D, (R * 0.9 * MM) - (X * d[0] + Y * d[1])); D = D + (0.8 * fbm(P, 7 * MM, 3, seed=seed) + 0.35 * noise(P, 2.6 * MM, seed + 5)).reshape(X.shape) * MM; D[0], D[-1], D[:, 0], D[:, -1], D[:, :, 0], D[:, :, -1] = [1.0] * 6; V, F = nets(D, o, h * MM); return V + [mid[0], mid[1], 0], F

def capped(V, F):      # closes every open rim of a shape with a fan, so that it can be cut. -> (V, F), the new points at the end, one for each rim
    e = rimof(V, F)
    if not len(e): return V, F
    g = islands(len(V), np.column_stack([e, e[:, 1:], e[:, 1:]]))[e[:, 0]]; u, g = np.unique(g, return_inverse=True); C = np.stack([V[np.unique(e[g == i])].mean(0) for i in range(len(u))]); k = len(V) + g; return np.concatenate([V, C]), np.concatenate([F, np.column_stack([e[:, 1], e[:, 0], k, k])])

def trimmed(o, S):      # leaves out the faces of an open sheet that lie in the volume S
    V, F = points(o.data), faces(o.data); gone = inside_of(S, V[F].mean(1))
    if gone.any(): bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(gone)[0]], context='FACES'); bm.to_mesh(o.data); bm.free()
    return o

def gnawed(D, name, q, cut, inside=None, tris_=420, voxel=0.0016, wall=None, **kw):      # a thing that is there as a unit once more with bites out of it. cut: the volume that is gone, round the unit's own middle; inside: the surface of what shows there: one for all, or {how a thing's name begins: surface}; wall: (how the name of a thin wall begins, its light mesh): what is too thin to be melted. -> a unit
    h = D.spot(); obs = []; S = (cut[0] + h, cut[1])
    for o in q['src']:
        me = o.data.copy(); me.transform(o.matrix_world); me.transform(Matrix.Translation((h - q['home']).tolist())); c = D._obj(me, 'hi', '_x'); m = next((v for k, v in inside.items() if o.name.startswith(k)), None) if isinstance(inside, dict) else inside
        V, F = points(me), faces(me); shut = len(rimof(V, F)) == 0
        if shut and np.einsum('ij,ij->i', V[F[:, 0]] - V.mean(0), np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) + np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]])).sum() < 0: me.flip_normals()      # (to cut, inside and outside must be the right way round)
        carve(c, S, m) if shut else trimmed(c, S)
        if len(c.data.polygons): obs.append(c)
        else: bpy.data.objects.remove(c)
    L = [(points(o.data), faces(o.data)) for o in obs if not (wall and o.name.startswith(wall[0]))]; low = thin(melt(merge(*[s for s in L if len(rimof(*s)) == 0] or L)[:2], voxel, 1), tris_)
    if wall: t = bpy.data.objects.new('wall', shape('wall', *outward(wall[1][0] + h, wall[1][1]))); carve(t, S); low = merge(low, (points(t.data), faces(t.data)))[:2]
    return D.settle(name, obs, low, h, **{'out': 2.4, 'deep': 6, **kw})

def goo(L, k=4.0, h=0.7, floor=None):      # balls that run together: [(x, y, z, r), ...] in mm. -> (V, F)
    L = np.asarray(L, float); lo, hi = (L[:, :3] - L[:, 3:]).min(0) - 3, (L[:, :3] + L[:, 3:]).max(0) + 3; (X, Y, Z), o = space(lo, hi, h); D = np.full(X.shape, 99.0, np.float32)
    for x, y, z, R in L: D = smin(D, np.sqrt((X - x) ** 2 + (Y - y) ** 2 + (Z - z) ** 2) - R, k)
    if floor is not None: D = smax(D, floor - Z, 0.6)
    V, F = nets(D, o, h); return V * MM, F

# ---- the light mesh over a heap: a cloth laid over the floor of heights, tight, but bridging the narrow gaps
def reach(H, k, up=True):      # the highest (or lowest) within k dots round each
    f = np.maximum if up else np.minimum; R = H.copy()
    for ax in (0, 1):
        Q = R.copy()
        for i in range(1, k + 1): S = np.moveaxis(Q, ax, 0); T = np.moveaxis(R, ax, 0); T[i:] = f(T[i:], S[:-i]); T[:-i] = f(T[:-i], S[i:])
    return R

def cloth(fl, base, tris_=2500, gap=2.6, soft=0.9, rim=1.6, least=0.5, lift=0.12, H=None):      # base: a raster of what it all stands on; gap: how wide the gaps it bridges (mm); rim: how far it goes on over the ground; least: what is lower than that is no heap
    H = fl.H if H is None else H; k = max(1, int(round(gap / 2 * MM / fl.h))); C = reach(reach(H, k), k, False); C = np.maximum(fl.blur(soft * MM, C), H * 0.5 + C * 0.5 - 0.4 * MM); on_ = reach((H - base > least * MM).astype(float), max(1, int(round(rim * MM / fl.h)))) > 0.5; lone = reach((C - base > least * MM).astype(float), 1, False) > 0.5; on_ &= reach(lone.astype(float), max(2, int(round((rim + 2) * MM / fl.h)))) > 0.5; edge = reach(on_.astype(float), 1, False) < 0.5; C = np.where(edge, base, np.maximum(C, base)) + lift * MM; V, F = fl.sheet(C, on_); return thin((V, F), tris_)

# ---- soft slices laid on what is there; broth
def limp(fl, V, F, at, h=0.0, stiff=9.0, t=3.0, lift=0.0, tilt=None):      # a flat thing (its upper side in V, F, z small) put down at `at` = (x, y), turned by h degrees: it bends over what lies there, the less the stiffer it is (mm). -> its points
    W = V @ euler(0, 0, h * D2R).T; x, y = W[:, 0] + at[0], W[:, 1] + at[1]; k = max(1, int(stiff * 0.4 * MM / fl.h)); G = fl.blur(stiff * MM, reach(fl.H, k)); W = np.stack([x, y, W[:, 2] + fl.at(x, y, G) + (t + lift) * MM], 1)
    if tilt: W[:, 2] += (x - at[0]) * tilt[0] + (y - at[1]) * tilt[1]
    d = fl.at(x, y) + t * 0.55 * MM - W[:, 2]; W[:, 2] += np.clip(flow(W, F, np.maximum(d, 0), 6), 0, 0.01); return W

def broth(fl, L, R, seed=1, drops=150, n=None, big=5.5, high=0.0):      # the face of a soup at the height L (m), R wide: how deep what lies under it is, eyes of fat, the rim where it creeps up the bowl. -> (V, F, dict(dep mm, oil, rimd, eye))
    r = rng(seed); V, F, q, a = disc(R, n or 300, 0.0); x, y = V[:, 0], V[:, 1]; dep = np.clip((L - fl.at(x, y, fl.blur(0.9 * MM))) / MM, 0, 60); oil = np.zeros(len(V)); z = np.zeros(len(V)); eye = np.zeros(len(V))
    for i in range(drops):
        s = (0.7 + big * r.random() ** 4) * MM; p, t = math.sqrt(r.random()) * R * 0.97, r.uniform(0, TAU); px, py = p * math.cos(t), p * math.sin(t)
        if fl.at(px, py) > L + 0.4 * MM: continue
        d = np.hypot(x - px, y - py) / s; m = d < 1.15; w = r.uniform(0.6, 1); oil[m] = np.maximum(oil[m], smooth(1.03, 0.9, d[m]) * w); eye[m] = np.maximum(eye[m], np.exp(-((d[m] - 0.97) / 0.10) ** 2) * w); z[m] = np.maximum(z[m], np.sqrt(np.clip(1 - d[m] ** 2, 0, 1)) * min(0.35, s / MM * 0.12))
    near = np.exp(-np.maximum(0, L - fl.at(x, y)) / (0.35 * MM)); z = z + 0.9 * smooth(1 - 2.2 * MM / R, 1, q) + 0.5 * near; V[:, 2] = L + z * MM; return V, F, dict(dep=dep, oil=oil, eye=eye, rimd=smooth(1 - 3.5 * MM / R, 1, q))

def souped(name, tint, deep_, under='#ecd29a', fat='#e0a548', murk=3.0, rough=0.05, specks=None):      # its surface: tint: seen shallow, deep_: seen deep; under: what lies in it; murk: how many mm one sees into it
    s = Surf(name); d = s.attr('dep'); n = s.noise(18, 4, 0.55, dist=0.8); f = s.noise(2.0, 3, seed=3); t = 1.0 - s.math('EXPONENT', d * (-1.0 / murk)); c = s.mix(under, s.mix(tint, deep_, n.step(0.3, 0.75)), t * 0.92); c = s.mix(c, fat, s.attr('oil') * 0.55); c = s.mix(c, '#fbe7b8', s.attr('eye') * 0.35); c = s.mix(c, tint, s.attr('rimd') * 0.6)
    if specks: k = s.cells(2.6, p=s.warp(1.0, 3), seed=7); c = s.mix(c, specks, k.step(0.16, 0.10) * s.noise(9, 2, seed=8).step(0.5, 0.56) * 0.85)
    return s.out(c, rough + f.step(0.5, 0.9) * 0.05, bump=n * 0.05, sss=0.45, depth=3.0, tint=(1, 0.7, 0.42))

# ---- half a soft egg, its cut side up: (top sheet, body), 50 mm long, along x
def egg(seed=1, L=50, W=41, runny=1.0, stain=1.0, n=(96, 40)):
    r = rng(seed); wide = lambda t: np.sqrt(np.maximum(0, 1 - t * t)) * (1 + 0.16 * t) * (1 - 0.03 * t * t); V, F, q, a = disc(1.0, n[0], 0.0); t = V[:, 0]; y = V[:, 1] / np.maximum(np.sqrt(np.maximum(1e-9, 1 - t * t)), 1e-4); y = np.clip(y, -1, 1); X, Y = t * L / 2, y * wide(t) * W / 2 / 1.02; P = np.stack([X, Y, X * 0 + seed * 9], 1); yo = np.hypot((X - 1.6) / 1.05, Y) / (14.6 * (1 + 0.05 * noise(xyz(np.cos(a) * 1.5 + seed, np.sin(a) * 1.5, 0), 1, seed))); yk = smooth(1.02, 0.97, yo); edge_ = 1 - np.maximum(np.abs(y), np.abs(t))
    deepc = lin('#d85a04'); outer = lin('#f0a02c'); white = lin('#f8f1e2'); jelly = smooth(0.95, 0.35, yo + 0.12 * noise(P, 6, seed + 2)) * runny; yolk = mixc(outer, deepc, jelly); w = mixc(white, lin('#efe2c6'), 0.6 * smooth(0.9, 0.5, noise(P, 9, seed + 3) + 0.6)); rimm = smooth(0.07, 0.0, edge_); w = mixc(w, lin('#b07a42'), rimm * stain); col = mixc(w, yolk, yk); z = -0.9 * yk * jelly + 0.35 * yk * (1 - jelly) + 0.12 * noise(P, 5, seed + 5) - 0.6 * smooth(0.05, 0, edge_) + 0.25 * smooth(1.06, 1.0, yo) * smooth(0.94, 1.0, yo)
    top = np.stack([X, Y, z], 1) * MM; m, k = n[1], n[1]; u = np.cos(np.linspace(0, math.pi, m)); b = np.linspace(0, math.pi, k); B = np.stack([np.repeat(u * L / 2, k), (wide(u)[:, None] * W / 2 * np.cos(b)[None]).ravel(), (-wide(u)[:, None] * W / 2 * 0.97 * np.sin(b)[None]).ravel() - 0.55], 1) * MM; G = grid(m, k)
    return (top, F, dict(col=col, wet=yk * (0.4 + 0.6 * jelly))), (B, G)

def egg_low(L=50, W=41): wide = lambda t: np.sqrt(np.maximum(0, 1 - t * t)) * (1 + 0.16 * t); a = np.arange(16) / 16 * TAU; t = np.cos(a); R = np.stack([t * L / 2, np.sign(np.sin(a)) * wide(t) * W / 2, 0 * t], 1); I = R * [0.45, 0.45, 0] + [1, 0, -0.3]; M = R * [0.93, 0.86, 0] - [0, 0, 11]; Bt = R * [0.6, 0.45, 0] - [0, 0, 18.5]; V = np.concatenate([I, R, M, Bt, [[1, 0, -0.5]]]) * MM; F = grid(4, 16, False, True); j = np.arange(16); k = (j + 1) % 16; return V, np.concatenate([F, np.stack([np.full(16, 64), j, k, k], 1)])

def eggwhite(name, stain='#c08a50'): s = Surf(name); n = s.noise(12, 4); return s.out(s.mix('#e9d3ae', stain, n.step(0.35, 0.75)), 0.28, sss=0.5, depth=2.0, tint=(1, 0.8, 0.6), coat=0.2)

# ---- braised pork, a slice of a roll: meat and fat wound up. -> (V, F, dict) of the upper side
def chashu(R=37, seed=1, n=150):
    V, F, q, a = disc(R * MM, n, 0.07, seed); P = V / MM + [seed * 11, 0, 0]; d = q * R; w = fbm(P, 16, 3, seed=seed); s = (d / 19.0 + a / TAU + 0.16 * w + seed * 0.3); f = s % 1; fat = smooth(0.36, 0.28, f + 0.10 * noise(P, 6, seed + 1)) * smooth(0.02, 0.10, f + 0.03); fat = np.maximum(fat, smooth(R - 8.5, R - 7, d + 2.2 * w) * smooth(R - 2.4, R - 3.6, d + 1.2 * noise(P, 8, seed + 4))); fat = np.maximum(fat, 0.75 * smooth(0.52, 0.62, noise(np.stack([a * d / 9, d / 2.0, d * 0], 1), 1, seed + 6)) * smooth(4, 9, d)); fiber = noise(np.stack([a * np.maximum(d, 6) / 5.0, d / 0.9, d * 0], 1), 1, seed + 8); meat = mixc(lin('#9a5c3e'), lin('#bd8059'), smooth(-0.5, 0.6, fiber)); meat = mixc(meat, lin('#8a4c33'), 0.6 * smooth(0.1, 0.8, fbm(P, 9, 3, seed=seed + 9))); fatc = mixc(lin('#ecd6b2'), lin('#f6e8cd'), smooth(-0.5, 0.5, noise(P, 5, seed + 2))); col = mixc(meat, fatc, fat); rim = smooth(R - 3.2, R - 0.8, d + 0.9 * noise(P, 5, seed + 3)); col = mixc(col, lin('#5b2c14'), rim * 0.9); sear = smooth(0.35, 0.75, fbm(P, 13, 4, seed=seed + 12)) * 0.45; col = mixc(col, lin('#7a4320'), sear * (1 - 0.5 * fat)); V[:, 2] = (0.35 * fat + 0.22 * fiber * (1 - fat) + 0.4 * noise(P, 10, seed + 5) - 0.8 * smooth(0.96, 1, q)) * MM; return V, F, dict(col=col, wet=fat * 0.5)

def seaweed(name='nori'): s = Surf(name); g = s.noise(2.6, 5, 0.65, p=s.scaled(1, 0.55, 1)); m = s.noise(0.7, 3, seed=2); return s.out(s.ramp(g * 0.7 + m * 0.3, (0.3, '#0f150e'), (0.55, '#1d2a1b'), (0.75, '#33422a')), 0.38 + g * 0.2, bump=g * 0.35 + m * 0.1, sss=0.0, coat=0.1, coat_rough=0.3)

def ringlet(R=3.6, t=0.9, h=2.2, seed=1, n=28):      # a ring of spring onion, upright. -> (V, F, dict(deep: 0 outside .. 1 inside))
    r = rng(seed); a = np.arange(n) / n * TAU; w = 1 + 0.10 * np.cos(2 * a + seed) + 0.05 * np.cos(3 * a + seed * 2); prof = [(1, 0, 0), (1, h * 0.12, 0), (1, h * 0.5, 0), (1, h * 0.88, 0), (1 - 0.25 * t / R, h, 0.35), (1 - 0.75 * t / R, h, 0.75), (1 - t / R, h * 0.88, 1), (1 - t / R, h * 0.5, 1), (1 - t / R, h * 0.12, 1), (1 - 0.75 * t / R, 0, 0.75), (1 - 0.25 * t / R, 0, 0.35)]; V = np.concatenate([np.stack([np.cos(a) * w * R * k, np.sin(a) * w * R * k, np.full(n, z - h / 2) + 0.2 * np.sin(a + seed)], 1) for k, z, _ in prof]) * MM; return V, grid(len(prof), n, True, True)[:, ::-1], dict(deep=np.repeat([p[2] for p in prof], n))
def ringlet_low(R=3.6, t=0.9, h=2.2, seed=1): a = np.arange(8) / 8 * TAU; o = np.stack([np.cos(a), np.sin(a)], 1); V = np.concatenate([np.column_stack([o * R * 1.04, np.full(8, -h / 2)]), np.column_stack([o * R * 1.04, np.full(8, h / 2)]), np.column_stack([o * R * 0.72, np.full(8, h / 2 - 0.1)]), [[0, 0, h / 2 - 0.7]]]) * MM; j = np.arange(8); return V, np.concatenate([grid(3, 8, False, True)[:, ::-1], np.stack([16 + j, 16 + (j + 1) % 8, np.full(8, 24), np.full(8, 24)], 1)])      # (its hole is a dimple)
def oniony(name='scallion', out_='#5d8c2c', in_='#cfe0a0'): s = Surf(name); d = s.attr('deep'); n = s.noise(2.5, 3); return s.out(s.mix(s.mix(out_, '#87ad45', n.step(0.3, 0.7)), in_, d.step(0.05, 0.6)), 0.25, sss=0.6, depth=1.0, tint=(0.75, 1, 0.35), coat=0.35)

def strips(L=46, W=9, t=3.6, seed=1, n=(40, 22)):      # a strip of bamboo shoot or the like, along x: (V, F, dict)
    u = np.linspace(-1, 1, n[0]); a = np.arange(n[1]) / n[1] * TAU + math.pi / 4; q = (np.abs(np.cos(a)) ** 6 + np.abs(np.sin(a)) ** 6) ** (-1 / 6); P = np.stack([u * L / 2, 1.8 * np.sin(u * 2 + seed), 1.6 * np.cos(u * 1.6 + seed)], 1) * MM; V, F = tube(P, (1 - 0.22 * smooth(0.9, 1, np.abs(u))) * MM, n[1], np.stack([np.cos(a) * q * t / 2, np.sin(a) * q * W / 2], 1)); return (swell(V, F, 0.22 * noise(V * [0.12, 1, 1] + seed, 1.3 * MM, seed) * MM) if n[0] > 10 else V), F, {}
def bamboo(name='menma'): s = Surf(name); g = s.noise(1.2, 4, p=s.scaled(0.08, 1, 1)); n = s.noise(9, 3, seed=2); return s.out(s.ramp(g * 0.6 + n * 0.4, (0.3, '#a9743a'), (0.5, '#c89654'), (0.7, '#ddb678')), 0.25, bump=g * 0.3, sss=0.5, depth=1.8, tint=(1, 0.7, 0.4), coat=0.35)

# ---- little blocks and bits thrown on a heap, each comes to lie on what is under it
def bits(r, fl, shapes, P, s=1.0, sink=0.25, tumble=0.5):      # shapes: [(V, F), ...] in meters round their middle; P: [(x, y), ...]; -> (V, F, rnd at the points)
    S, R_ = [], []
    for i, (x, y) in enumerate(P):
        V, F = shapes[i % len(shapes)][:2]; k = s if np.ndim(s) == 0 else s[i]; V = (V * k) @ euler(r.normal(0, tumble), r.normal(0, tumble), r.uniform(0, TAU)).T; h = np.max(np.where(V[:, 2] < 0.3 * V[:, 2].max(), fl.at(V[:, 0] + x, V[:, 1] + y) - V[:, 2], -9)); W = V + [x, y, h - sink * np.ptp(V[:, 2])]; fl.lay(W); S.append((W, F)); R_.append(np.full(len(W), r.random()))
    V, F, _ = merge(*S); return V, F, np.concatenate(R_)

def lump(l, w, h, seed=1, n=8, rough=1.0, p=3.0):      # a chunk with worn corners, mm. -> (V, F) in meters
    V, F = ball(n); V = V * ((np.abs(V) ** p).sum(1) ** (-1 / p))[:, None] * [l / 2, w / 2, h / 2]; m = min(l, w, h); return (V + normals(V, F) * (0.10 * m * noise(V, m * 0.9, seed) + 0.05 * m * fbm(V, m * 0.4, 3, seed=seed + 1))[:, None] * rough) * MM, F

# ---- citrus: a wedge lying on its peel
def lemon_wedge(kind='lemon', seed=1, R=26, long=52, wedge=1.15, n=(70, 60)):      # lying on its peel. -> (V, F, dict(col, wet, peel)) one closed thing, in meters, foot at 0
    pulp, pale, pith, peel = dict(lemon=('#efcf4e', '#f8e48c', '#f6f0d6', '#f0c21e'), lime=('#b9cf6a', '#dbe69a', '#eef2d2', '#5d8f2a'), orange=('#ee9a2a', '#f8bc5a', '#f7ead0', '#ea8412'))[kind]; u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(0, 1, n[1] + 1)[:-1], indexing='ij'); half = np.sqrt(np.maximum(1e-4, 1 - np.abs(u) ** 2.4)); Rr = R * half; m = v * 3; a = wedge / 2; s = np.where(m < 1, m, np.where(m < 2, m - 1, m - 2)); y = np.where(m < 1, -np.sin(a) * Rr * s, np.where(m < 2, np.sin(a * (2 * s - 1)) * Rr, np.sin(a) * Rr * (1 - s))); z = np.where(m < 1, -np.cos(a) * Rr * s, np.where(m < 2, -np.cos(a * (2 * s - 1)) * Rr, -np.cos(a) * Rr * (1 - s))); q = np.where(m < 1, s, np.where(m < 2, 1.0, 1 - s)); x = u * long / 2; cut = (m < 1) | (m >= 2); P = np.stack([x.ravel(), (q * Rr).ravel(), np.where(m < 1, 0, 50).ravel() + seed * 9.0], 1); ves = noise(P * [1 / 1.5, 1 / 6.0, 1], 1, seed).reshape(u.shape); mm = (1 - q) * Rr; c = mixc(lin(pulp), lin(pale), smooth(-0.4, 0.6, ves).ravel()); c = mixc(c, lin(pith), smooth(3.4, 2.4, mm).ravel()); c = mixc(c, lin(pith), (0.7 * smooth(1.3, 0.4, q * Rr)).ravel()); c = mixc(c, lin(peel), np.where(cut, smooth(1.2, 0.5, mm), 1.0).ravel()); V = np.stack([x, y, z], 2).reshape(-1, 3); F = grid(n[0], n[1], False, True)[:, ::-1]; N = normals(V, F); d = np.where(cut, 0.30 * ves * smooth(2.4, 3.4, mm), 0.22 * noise(V, 2.0, seed + 3).reshape(u.shape)); V = V + N * d.ravel()[:, None]; V[:, 2] += R; return V * MM, F, dict(col=c, wet=(cut * smooth(2.4, 3.4, mm)).ravel())

# ---- what several dishes share: chunks, flat bread, coriander, blocks, asparagus, potatoes, bread crumb, cheese, ketchup, sesame, chips, ice
def chunk(l, w, h, seed, n=16):      # a piece of meat or the like: a block with worn corners. In mm. -> (V, F)
    V, F = ball(n); p = 3.0; V = V * ((np.abs(V) ** p).sum(1) ** (-1 / p))[:, None]; V = V * [l / 2, w / 2, h / 2]; return V + normals(V, F) * (1.6 * noise(V, 13, seed) + 0.9 * fbm(V, 5, 3, seed=seed + 1))[:, None], F

def naan(l=205, w=118, seed=1, n=(170, 110), t=6.0):      # a flat bread, along x, wider at one end, blown up here and there. -> (V, F, dict) of its upper side, thickness at the points
    u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(-1, 1, n[1]), indexing='ij'); k = np.sqrt(np.maximum(0, 1 - np.abs(u) ** 2.4)); a = np.arctan2(v * k, u); wob = 1 + 0.05 * noise(xyz(np.cos(a) * 1.6 + seed, np.sin(a) * 1.6, 0), 1, seed).reshape(u.shape); x = u * l / 2 * wob; y = v * k * w / 2 * (1 + 0.26 * u) * wob; P = xyz(x + seed * 300, y, 0); e = np.minimum(1 - np.abs(v), (1 - np.abs(u)) * 1.6)
    f1, f2, rnd = cells(P, 27, seed + 3, 0.95); dome_ = np.sqrt(np.clip(1 - (f1 / (6 + 9 * rnd)) ** 2, 0, 1)) * (3.0 + 6.5 * rnd ** 2); g1, _, r2 = cells(P, 11, seed + 8, 0.95); small = np.sqrt(np.clip(1 - (g1 / (1.8 + 2.6 * r2)) ** 2, 0, 1)) * 1.5 * r2; h = (np.maximum(dome_, small) + 0.8 * fbm(P, 16, 4, seed=seed + 11)).reshape(u.shape); inn = smooth(0.02, 0.22, e); h = h * inn + 2.2 * smooth(0.0, 0.05, e) * smooth(0.30, 0.10, e); th = t * (0.45 + 0.55 * smooth(0, 0.10, e)); b = 0.20 + 0.055 * h * 1.5 + 0.16 * fbm(P, 9, 3, seed=seed + 14).reshape(u.shape) + 0.22 * smooth(0.12, 0.02, e); blk = smooth(4.0, 8.0, h) * smooth(-0.1, 0.45, noise(P, 5.0, seed + 17).reshape(u.shape) + 0.2 * rnd.reshape(u.shape)); return np.stack([x.ravel(), y.ravel(), h.ravel()], 1) * MM, grid(*n), dict(brn=np.clip(b, 0, 1).ravel(), blk=blk.ravel()), th.ravel() * MM

def naany(name='naan'):
    s = Surf(name); b, k = s.attr('brn'), s.attr('blk'); n, m = s.noise(6, 4), s.noise(1.0, 3, seed=2); c = s.ramp(b + (n - 0.5) * 0.35, (0.1, '#f8e9c8'), (0.35, '#f1d49a'), (0.6, '#d9a052'), (0.9, '#a3642a')); c = s.mix(c, '#2e190d', (k + (n - 0.5) * 0.6 + (m - 0.5) * 0.3).step(0.35, 0.85) * 0.92); g = s.cells(4.6, p=s.warp(2, 4), seed=5); c = s.mix(c, '#4a6a22', g.step(0.17, 0.10) * s.noise(12, 1, seed=6).step(0.5, 0.56) * 0.9); return s.out(c, 0.40 + m * 0.15, bump=m * 0.18 + n * 0.25, sss=0.4, depth=1.6, tint=(1, 0.75, 0.45), coat=0.30, coat_rough=0.22)

def cilantro(L=17, seed=1, n=(9, 40)):      # a leaf of coriander: three lobes, each with teeth. -> (V, F, dict)
    a = np.linspace(-2.45, 2.45, n[1]); R = 0.16 + 0.84 * np.maximum.reduce([np.exp(-((a - c) / s) ** 2) * k for c, s, k in ((0, 0.36, 1.0), (-1.05, 0.33, 0.86), (1.05, 0.33, 0.86), (-1.95, 0.26, 0.6), (1.95, 0.26, 0.6))]); R = R * (1 + 0.16 * np.cos(a * 11)) if n[1] > 20 else R; q = np.linspace(0, 1, n[0])[:, None]; x, y = q * R * np.sin(a) * L * 0.62, q * R * np.cos(a) * L * 0.62; z = 1.5 * np.sin(x / L * 5 + seed) * q + 1.8 * (q * R) ** 2 * np.cos(a * 2 + seed) - 1.5 * q ** 2 + 0.8 * noise(xyz(x / 6 + seed, y / 6, 0), 1, seed).reshape(x.shape); ven = np.exp(-(np.minimum(np.minimum(np.abs(a), np.abs(np.abs(a) - 1.05)), np.abs(np.abs(a) - 1.95)) * q * 4.5) ** 2); V, F = xyz(x, y, z) * MM, grid(*n); k = len(V)
    if n[1] > 20: V, F = thick(V, F, 0.25 * MM); return V, F, dict(ven=np.tile(ven.ravel(), 2), v=np.zeros(2 * k), under=np.repeat([0.0, 1.0], k))
    return V, F, {}
def leaves_of(D, fl, M, st, P, name='cil', L=17, seed=1, up=0.8, tilt=16):      # some of them scattered: P: [(x, y, heading), ...]; each lies on what is there
    U = [D.unit('%s%d%s' % (name, i, st), [((lambda S: (S[0], S[1]))(cilantro(l, seed + i)), M, cilantro(l, seed + i)[2])], cilantro(l, seed + i, (3, 11))[:2], out=1.4, deep=2.5, weight=1.2, back=True) for i, l in enumerate((L, L * 0.86, L * 1.12))]; T = [[], [], []]; r = rng(seed)
    for i, (x, y, h) in enumerate(P): z = float(fl.under(np.array([x]), np.array([y]), 4 * MM)[0]); T[i % 3].append((euler(r.normal(0, tilt) * D2R, r.normal(0, tilt) * D2R, h * D2R), (x, y, z + up * MM), r.uniform(0.85, 1.1)))
    [D.again(u, t, st) for u, t in zip(U, T) if t]

def box_soft(w, h, H, R, n): Q = rounded(w, h, R, n * 4); k = len(Q); V = np.concatenate([np.column_stack([Q * s, np.full(k, z)]) for s, z in ((1, 0), (1, H - 0.6), (0.96, H - 0.1), (0.85, H + 0.1), (0.5, H + 0.15))] + [[[0, 0, H + 0.15]]]) * MM; F = grid(5, k, False, True)[:, ::-1]; j = np.arange(k); return V, np.concatenate([F, np.stack([4 * k + j, 4 * k + (j + 1) % k, np.full(k, len(V) - 1), np.full(k, len(V) - 1)], 1)])

def spear(l=150, w=9.5, seed=1, n=(110, 20)):      # a spear of asparagus along x, its tip at +x. -> (V, F, dict)
    r = rng(seed); u = np.linspace(0, 1, n[0]); tip = smooth(0.70, 0.86, u); R = w / 2 * (0.92 + 0.10 * tip - 0.98 * smooth(0.90, 1.004, u) ** 1.6); P = np.stack([(u - 0.5) * l, 5.0 * np.sin(u * 2.6 + seed) * (seed % 2 * 2 - 1), 1.5 * np.sin(u * 4 + seed)], 1); a = np.arange(n[1]) / n[1] * TAU; V, F = tube(P * MM, R * MM, n[1]); m = len(V) - 2; U = np.concatenate([np.repeat(u, n[1]), [0, 1]]); A = np.concatenate([np.tile(a, n[0]), [0, 0]])
    if n[0] < 20: return V, F, {}
    row = U * l / 7.5; k = np.floor(row); ph = A / TAU * 3 + k * 0.38; s1 = row % 1; t1 = np.abs(ph % 1 - 0.5) * 2; scale = smooth(1.0, 0.75, s1 + 0.55 * t1 ** 2) * smooth(0.0, 0.18, s1); T = smooth(0.66, 0.82, U); lone = sum(np.exp(-((U - c) / 0.020) ** 2 - ((np.angle(np.exp(1j * (A - b)))) / 0.55) ** 2) for c, b in [(0.16, 1.0), (0.29, 3.4), (0.41, 5.5), (0.52, 2.2), (0.61, 4.4)]); d = T * scale * 1.15 * (1 - smooth(0.965, 1, U)) + 0.8 * lone + 0.10 * np.sin(A * 9); return swell(V, F, d * MM), F, dict(tip=T, sc=np.clip(scale * T + lone, 0, 1), u=U)
def asparagus(name='asparagus'): s = Surf(name); u, t, k = s.attr('u'), s.attr('tip'), s.attr('sc'); n = s.noise(6, 4); g = s.noise(0.8, 2, seed=2, p=s.scaled(0.05, 1, 1)); c = s.ramp(u + (n - 0.5) * 0.2, (0.0, '#c3cd8c'), (0.2, '#8fae4c'), (0.6, '#6f973a'), (0.85, '#5c8136'), (1.0, '#4a6a35')); c = s.mix(c, '#6d6a4c', t * k * 0.45); c = s.mix(c, '#3a2a14', s.noise(9, 3, seed=5).step(0.62, 0.74) * 0.8); return s.out(c, 0.28 + n * 0.12, bump=g * 0.12 + n * 0.1, sss=0.45, depth=1.5, tint=(0.75, 1, 0.3), coat=0.45, coat_rough=0.12)

def potato(seed=1, l=42, w=33, half=True, n=26):      # a small roast potato, cut in half, the cut side up. -> (V, F, dict)
    V, F = ball(n); P = V * [l / 2, w / 2, w * 0.46]; P = P + V * (1.6 * noise(V, 0.9, seed) + 0.7 * noise(V, 0.45, seed + 1))[:, None]; c = 2.0 + 0.8 * noise(P, 9, seed + 2); f = smooth(-1.2, 1.2, P[:, 2] - c); P[:, 2] = np.where(P[:, 2] > c, c + (P[:, 2] - c) * 0.05, P[:, 2]); q = np.hypot(P[:, 0] / (l / 2), P[:, 1] / (w / 2)); flat = f; wr = 0.35 * fbm(P, 2.6, 3, seed=seed + 4, ridge=True) * (1 - flat); br = 0.55 * smooth(0.55, 0.95, q) + 0.30 * fbm(P, 7, 3, seed=seed + 5) + 0.35; P = P + normals(P, F) * (wr + flat * (0.35 * fbm(P, 3.0, 3, seed=seed + 6) - 0.7 * smooth(0.9, 0.2, q)))[:, None]; return P * MM, F, dict(flat=flat, brn=np.clip(br, 0, 1))
def roast(name='potato'): s = Surf(name); f, b = s.attr('flat'), s.attr('brn'); n, m = s.noise(4, 4), s.noise(1.1, 3, seed=2); skin = s.ramp(n + b * 0.2, (0.35, '#7c4a1f'), (0.55, '#ab7234'), (0.8, '#d1a05a')); cut = s.ramp(b + (n - 0.5) * 0.5 + (m - 0.5) * 0.25, (0.15, '#f4d98c'), (0.45, '#e9b858'), (0.75, '#c67f2e'), (1.0, '#7d4517')); c = s.mix(skin, cut, f); k = s.cells(2.8, p=s.warp(1.2, 3), seed=4); c = s.mix(c, '#33421a', k.step(0.15, 0.09) * s.noise(7, 1, seed=6).step(0.5, 0.56) * 0.9); return s.out(c, 0.38 + m * 0.2, bump=m * 0.25 + n * 0.3, sss=0.35, depth=1.4, tint=(1, 0.7, 0.35), coat=0.35, coat_rough=0.18)

def crumby(name='crumb', a='#fbe9c0', b='#ecc98a'):      # what is inside of bread
    s = Surf(name); h = s.cells(2.1, 'SMOOTH_F1', s.warp(0.8, 2)); g = s.cells(4.6, 'SMOOTH_F1', s.warp(1.2, 4), seed=3); k = h.step(0.62, 0.15) * 0.6 + g.step(0.5, 0.1) * 0.8; return s.out(s.mix(a, b, k), 0.75, bump=-k * 0.6 + s.noise(0.5, 2) * 0.1, sss=0.95, depth=1.6, tint=(1, 0.78, 0.5))

def cheddar(name='cheddar'): s = Surf(name); n = s.noise(9, 3); return s.out(s.mix('#f2a02c', '#f7b548', n.step(0.35, 0.7)), 0.28 + n * 0.1, bump=s.noise(3, 3, seed=3) * 0.08, sss=0.6, depth=2.2, tint=(1, 0.62, 0.2), coat=0.3, coat_rough=0.15)

def ketchup(name='ketchup', c='#a51f0c'): s = Surf(name); return s.out(s.mix(c, '#c23516', s.noise(6, 2).step(0.4, 0.7) * 0.5), 0.16, bump=s.noise(2.5, 2) * 0.05, sss=0.3, depth=1.5, tint=(1, 0.25, 0.1), coat=0.3, coat_rough=0.05)

def sesame(n=8):      # one seed, 3.2 mm long, along x
    t = np.linspace(-1, 1, 9); q = (1 - t * t) ** 0.5 * (0.85 - 0.28 * t) * 1.15; q[0] = q[-1] = 0.12; V, F = tube(np.stack([t * 1.6, 0 * t, 0 * t], 1) * MM, q * MM, n); V[:, 2] *= 0.55; return V, F

def dome(prof, seed, n=200, wob=0.035, dent=0.8):      # a bun turned on the wheel and then not quite: (V, F)
    V, F = lathe(arc(prof, 9) * MM, n); a = np.arctan2(V[:, 1], V[:, 0]); w = 1 + wob * noise(xyz(np.cos(a) * 1.2 + seed, np.sin(a) * 1.2, V[:, 2] / 0.05), 1, seed); V = V * np.stack([w, w, 1 + 0.03 * noise(V, 30 * MM, seed + 1)], 1); N = normals(V, F); return V + N * ((dent * noise(V, 16 * MM, seed + 2) + 0.28 * noise(V, 5 * MM, seed + 3)) * MM)[:, None], F

def tri3(me): me.calc_loop_triangles(); a = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', a); a = a.reshape(-1, 3); return a[:, [0, 1, 2, 2]]
def inside_of(S, P): T = BVHTree.FromPolygons(S[0].tolist(), [f[:3] if f[2] == f[3] else f for f in S[1].tolist()]); return np.array([(lambda c, n, i, q: (Vector(p) - c).dot(n) < 0)(*T.find_nearest(p)) for p in P.tolist()])

def chips(D, r, fl, st, U, n, where, keep_off=(), edge=0.118, tries=16, piece=0):      # a heap of chips: they fall one after the other, each to where it lies lowest and flattest of a few places; keep_off: [(x, y, radius), ...] stands there already
    T = [[] for _ in U]
    for i in range(n):
        k = i % len(U); l = U[k]['len'] * MM; best = None
        for _ in range(tries * 3):
            x, y = where(r)[:2]; h = r.uniform(0, TAU); s = np.linspace(-l / 2, l / 2, 9); px, py = x + np.cos(h) * s, y + np.sin(h) * s
            if np.hypot(px, py).max() > edge or any(np.hypot(px - a, py - b).min() < c + 5 * MM for a, b, c in keep_off): continue
            R, p = rest(fl, x, y, h, l * 0.92, 4.2 * MM, 0.8); v = p[2] + 0.55 * abs(float(R[2, 0])) * l + 0.10 * math.hypot(x - where.mid[0], y - where.mid[1]); best = (v, R, p) if best is None or v < best[0] else best
            if _ > tries and best: break
        if best is None: continue
        _, R, p = best; R = R @ euler(r.integers(4) * math.pi / 2 + r.normal(0, 0.12), 0, 0) @ (np.eye(3) if r.random() < 0.5 else euler(0, 0, math.pi)); T[k].append((R, p, 1.0)); fl.lay((U[k]['V'] @ R.T) + p)
    for q, t in zip(U, T): (D.again(q['lo'], t, st, piece) if t else None)
def about(x, y, sx, sy): f = lambda r: np.array([x, y]) + next(v for v in (r.normal(0, 1, 2) for _ in range(99)) if v @ v < 4.0) * [sx, sy]; f.mid = (x, y); return f      # places round a middle

def potatoes(D, k=8):      # so many different chips
    M = [crisped('fry%d' % i, by=b) for i, b in enumerate((0, 0.10, -0.06))]; U = []
    for i in range(k): l = [78, 62, 88, 54, 71, 46, 83, 66][i % 8]; w = [8.6, 9.2, 8.0, 9.6, 8.4, 9.0, 8.8, 7.8][i % 8]; V, F, a = fry(l, w, 21 + i); v, f, _ = fry(l, w, 21 + i, (4, 4)); U.append(dict(len=l, V=V, lo=D.unit('fry%d' % i, [((V, F), M[i % 3], a)], (v, f), out=1.5, deep=3.5, sharp=None, up=1.0, weight=0.62)))
    return U

def cube(s=22, seed=1, n=7, melt_=0.16):      # ice: a block with rounded corners, sunk in where the cold came last. mm, round its middle
    V, F = ball(n); p = 5.0; V = V * ((np.abs(V) ** p).sum(1) ** (-1 / p))[:, None]; V = V * s / 2 * [1, 0.94, 1.05]; return V * (1 - melt_ * 0.25 * np.exp(-((V[:, 0] ** 2 + V[:, 1] ** 2) / (s * 0.25) ** 2)))[:, None] + normals(V, F) * (0.35 * noise(V, 9, seed))[:, None], F

# ---- breakfast
def fried_egg(seed=1, R=52, n=150):      # sunny side up. -> (V, F, dict(yolk, brown, thin)) from above, foot at 0
    V, F, q, a = disc(R * MM, n, 0.16, seed); P = V / MM + [seed * 50, 0, 0]; d = np.hypot(V[:, 0], V[:, 1]) / MM; m = np.array([4 * math.cos(seed * 2.1), 4 * math.sin(seed * 2.1)]); e = np.hypot(V[:, 0] / MM - m[0], V[:, 1] / MM - m[1]); Ry = 19.0 * (1 + 0.03 * noise(xyz(np.cos(a) * 2, np.sin(a) * 2, seed), 1, 3)); dome_ = np.sqrt(np.clip(1 - (e / Ry) ** 2, 0, 1)); thick2 = 2.2 + 3.4 * np.exp(-((e - Ry) / 10.0) ** 2) * (e > Ry) + 3.4 * (e <= Ry); fr = smooth(0.78, 1.0, q + 0.08 * noise(P, 7, seed)); z = thick2 * smooth(1.0, 0.93, q) * (1 - 0.45 * fr) + 0.55 * fbm(P, 11, 3, seed=seed + 2) * smooth(Ry, Ry + 6, e) + 1.5 * fr * np.abs(noise(P, 5.0, seed + 4)) + 0.5; z = np.where(e < Ry, np.maximum(z, 4.0 + 10.5 * dome_ ** 0.86), z); lace = smooth(0.86, 1.0, q + 0.10 * noise(P, 4.0, seed + 5)); V[:, 2] = z * MM; return V, F, dict(yolk=smooth(Ry + 0.2, Ry - 0.9, e), brown=np.clip(lace, 0, 1), thin=smooth(0.6, 0.95, q))
def eggy(name='friedegg'): s = Surf(name); y, b, t = s.attr('yolk'), s.attr('brown'), s.attr('thin'); n, m = s.noise(7, 4), s.noise(1.0, 3, seed=2); w = s.mix(s.mix('#fbf7ee', '#f1e8d6', n.step(0.3, 0.7)), '#e8d9bc', t * 0.4); w = s.mix(w, s.ramp((b + (m - 0.5) * 0.5), (0.3, '#e9c58a'), (0.7, '#b9742e'), (1.0, '#6b3a14')), (b + (n - 0.5) * 0.5).step(0.25, 0.75)); c = s.mix(w, s.mix('#ee8a08', '#f5a51e', n.step(0.35, 0.75)), y); k = s.cells(3.6, seed=5); c = s.mix(c, '#2a211a', k.step(0.09, 0.05) * s.noise(8, 1, seed=6).step(0.45, 0.52) * 0.9); return s.out(c, s.mix_f(0.26 + m * 0.12, 0.10, y), bump=n * 0.35 * (1 - y) + m * 0.10 * (1 - y), sss=0.6, depth=2.5, tint=(1, 0.75, 0.45), coat=0.4, coat_rough=0.08)

def bacon(L=175, W=30, seed=1, n=(170, 34), low=False):      # a strip, wavy from the pan. -> (V, F, dict) of its upper side
    u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(-1, 1, n[1]), indexing='ij'); x = u * L / 2; w = W / 2 * (1 + 0.10 * noise(xyz(x / 26 + seed * 7, 0), 1, seed).reshape(u.shape)); y = v * w + 3.5 * np.sin(x / 34 + seed); z = 4.2 * np.sin(x / 9.5 + 1.2 * np.sin(x / 40 + seed) + 0.6 * v) * (0.6 + 0.4 * np.abs(v)) + 2.0 * np.sin(x / 21 + seed * 2 + v) + 1.4 * v ** 2; V = xyz(x * 0.97, y, z + 7) * MM
    if low: return V, grid(*n), {}
    P = np.stack([x.ravel() / 5 + seed * 40, (v * 15).ravel(), 0 * x.ravel()], 1); g = v.ravel() + 0.22 * noise(P * [0.25, 0, 1], 1, seed + 1) + 0.10 * noise(P * [1, 0, 1], 1, seed + 2); band = np.maximum.reduce([smooth(0.12, 0.03, np.abs(g - 0.30)), smooth(0.20, 0.06, np.abs(g + 0.42)), smooth(0.80, 0.90, np.abs(g)), 0.7 * smooth(0.05, 0.01, np.abs(g + 0.06))]); V = V + normals(V, grid(*n)) * ((0.45 * band + 0.25 * fbm(np.stack([x.ravel(), (v * 15).ravel(), 0 * x.ravel()], 1), 3.0, 3, seed=seed)) * MM)[:, None]; return V, grid(*n), dict(fat=band, rim=smooth(0.86, 1, np.abs(v)).ravel())
def bacony(name='bacon'): s = Surf(name); f, e = s.attr('fat'), s.attr('rim'); n, m = s.noise(5, 4), s.noise(1.0, 3, seed=2); c = s.mix(s.ramp(n * 0.7 + m * 0.3, (0.3, '#481a0e'), (0.5, '#7a3320'), (0.75, '#a65638')), s.mix('#e3a868', '#f0cd9a', n), (f + (m - 0.5) * 0.4).step(0.3, 0.75) * 0.9); c = s.mix(c, '#4a2110', e * n.step(0.45, 0.7) * 0.8); return s.out(c, 0.26 + m * 0.12, bump=m * 0.12 + n * 0.12, sss=0.4, depth=1.2, tint=(1, 0.5, 0.3), coat=0.45, coat_rough=0.12)

def toast(w=104, h=100, t=14, seed=1, n=120, cut=None):      # a slice of bread lying down, its crust round it; cut: keep one side of the diagonal (+1, -1). -> (V, F, dict)
    V, F = ball(n // 3); p = 5.0; Q = V * ((np.abs(V) ** p).sum(1) ** (-1 / p))[:, None]; x, y, z = Q[:, 0] * w / 2, Q[:, 1] * h / 2, Q[:, 2] * t / 2; y = y + 2.5 * smooth(0.5, 1, Q[:, 1]) * np.cos(Q[:, 0] * 2.6); x = x * (1 + 0.05 * smooth(0.45, 0.9, Q[:, 1]) - 0.04 * np.exp(-((Q[:, 1] - 0.35) / 0.16) ** 2)); P = np.stack([x, y, z], 1)
    side = np.zeros(len(P))
    if cut:
        d = cut * (x / w + y / h) * 70; side = smooth(1.5, 0.3, d) ; P[:, 0] -= np.minimum(d, 0) * cut * 0.74; P[:, 1] -= np.minimum(d, 0) * cut * 0.70
    e = np.maximum(np.abs(Q[:, 0]), np.abs(Q[:, 1])); crust = smooth(0.93, 0.985, e) * (1 - side); face = (np.abs(Q[:, 2]) > 0.8).astype(float) * (1 - smooth(0.90, 0.96, e)); f1, _, rn = cells(P + seed * 60, 4.2, seed); g1, _, r2 = cells(P + seed * 60, 1.9, seed + 1); hole = np.maximum(smooth(1.9, 0.6, f1 / (0.4 + rn)) * 1.0, 0.6 * smooth(1.0, 0.3, g1 / (0.5 + r2))) * np.maximum(face, side); P = P + normals(P, F) * (0.45 * fbm(P, 14, 3, seed=seed + 3) - 0.9 * hole)[:, None]; br = np.clip(0.42 + 0.5 * fbm(P, 24, 3, seed=seed + 5) - 0.35 * hole + 0.35 * smooth(0.75, 0.95, e), 0, 1); return (P + [0, 0, t / 2]) * MM, F, dict(brn=br, crust=crust, hole=hole, side=side)
def toasty(name='toast'): s = Surf(name); b, c0, h, sd = s.attr('brn'), s.attr('crust'), s.attr('hole'), s.attr('side'); n, m = s.noise(4, 4), s.noise(0.8, 3, seed=2); c = s.ramp(b + (n - 0.5) * 0.35, (0.1, '#f3d9a2'), (0.4, '#deab60'), (0.7, '#b9752f'), (1.0, '#7a4517')); c = s.mix(c, '#f5e3b8', h * 0.45 + sd * 0.6); c = s.mix(c, s.mix('#8a5020', '#b97a38', n), c0); return s.out(c, 0.6 + m * 0.15, bump=m * 0.3 + n * 0.15 - h * 0.2, sss=0.35, depth=1.2, tint=(1, 0.75, 0.45))

# ---- berries
def blueberry(seed=1, R=6.8, n=9, low=0): V, F = ball(low or n); q = np.hypot(V[:, 0], V[:, 1]); a = np.arctan2(V[:, 1], V[:, 0]); crown = smooth(0.42, 0.30, q) * (V[:, 2] > 0); rim_ = np.exp(-((q - 0.36) / 0.07) ** 2) * (V[:, 2] > 0) * (0.7 + 0.5 * np.cos(5 * a)); P = V * [1, 1, 0.88] * R; P = P + V * (0.9 * rim_ - 1.5 * crown + 0.10 * noise(V, 0.8, seed))[:, None]; return P * MM, F, dict(crown=crown + 0 * rim_)
def blue(name='blueberry'): s = Surf(name); c = s.attr('crown'); n = s.noise(5, 4); return s.out(s.mix(s.mix('#26335c', '#6b7fae', n.step(0.35, 0.7)), '#161c30', c * 0.8), 0.45, bump=n * 0.1, sss=0.2, depth=1.0, coat=0.1, coat_rough=0.3)
def strawberry(seed=1, L=32, W=26, n=(60, 70), half=True):      # cut in half lengthwise, the cut side up, its tip along +x. -> (V, F, dict) closed, foot at 0
    t = np.linspace(0, 1, n[0]); w = W / 2 * (np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) ** 0.75) * (1 - 0.22 * t); a = np.linspace(0, 1, n[1] + 1)[:-1]; T, A = np.meshgrid(t, a, indexing='ij'); Wt = w[:, None]; f = A < 0.5; yy = np.where(f, (1 - 4 * A) , np.cos((A - 0.5) * 2 * math.pi + math.pi)); y = yy * Wt; z = np.where(f, 0.0, -np.sin((A - 0.5) * 2 * math.pi) * Wt * 0.86); x = (T - 0.42) * L; q = np.where(f, np.abs(yy), 1.0); P = np.stack([x.ravel(), y.ravel(), z.ravel()], 1); F = grid(n[0], n[1], False, True)[:, ::-1]; N = normals(P, F); qq = np.where(f, np.maximum(np.abs(yy), smooth(0.80, 1.0, T)), 1).ravel(); ray = noise(np.stack([x.ravel() / 9 + seed, np.where(f, yy, 3).ravel() * 9, 0 * x.ravel()], 1), 1, seed); flesh = mixc(lin('#f7c9b6'), lin('#ea5a44'), smooth(0.25, 0.72, qq + 0.16 * ray)); flesh = mixc(flesh, lin('#c5141a'), smooth(0.80, 0.97, qq)); core = smooth(0.24, 0.10, np.abs(np.where(f, yy, 3)).ravel()) * smooth(0.85, 0.5, T.ravel()) * smooth(0.02, 0.15, T.ravel()); flesh = mixc(flesh, lin('#fbe6da'), core * 0.9); f1, _, rn = cells(P, 3.9, seed, 0.55); seed_ = smooth(0.95, 0.65, f1) * (~f).ravel(); skin = mixc(lin('#c1121a'), lin('#db3327'), smooth(-0.4, 0.5, noise(P, 9, seed + 1))); skin = mixc(skin, lin('#e8c169'), seed_); col = np.where(f.ravel()[:, None], flesh, skin); d = np.where(f.ravel(), 0.18 * ray - 0.9 * core * 0.5, -0.45 * smooth(1.7, 0.7, f1) + 0.6 * seed_); P = P + N * d[:, None]; P[:, 2] -= P[:, 2].min(); return P * MM, F, dict(col=col, wet=np.where(f, 0.6, 0.2).ravel())

# ---- fried in a coat: crags, flakes, bubbles. size: how big the crags are (mm)
def coated(l, w, h, seed=1, n=26, crag=3.0, size=9.0, p=2.4, bend=0.0):      # -> (V, F, dict(hi)): in meters round its middle
    V, F = ball(n); Q = V * ((np.abs(V) ** p).sum(1) ** (-1 / p))[:, None] * [l / 2, w / 2, h / 2]; Q[:, 1] += bend * (Q[:, 0] / (l / 2)) ** 2 * w * 0.4; Q = Q + normals(Q, F) * (0.12 * min(w, h) * noise(Q, min(l, w) * 0.7, seed))[:, None]; r1 = fbm(Q, size, 4, gain=0.55, seed=seed + 1, ridge=True); f1, f2, rn = cells(Q, size * 0.55, seed + 2); fl = smooth(0.0, 0.28, (f2 - f1) / size) * (rn - 0.3); d = crag * (0.75 * r1 + 0.75 * fl) + 0.12 * crag * noise(Q, 1.0, seed + 5); return (Q + normals(Q, F) * d[:, None]) * MM, F, dict(hi=np.clip(d / crag * 0.6 + 0.35, 0, 1))
def crusty(name='crust', pale='#f0c36a', mid='#d9932f', brown='#a85c1a', dark='#5f2e0c', shift=0.0): s = Surf(name); h = s.attr('hi'); n, m = s.noise(11, 4, 0.6), s.noise(1.2, 4, 0.6, seed=2); return s.out(s.ramp(h * 0.55 + (n - 0.5) * 0.7 + (m - 0.5) * 0.5 + 0.18 + shift, (0.08, pale), (0.36, mid), (0.66, brown), (0.95, dark)), 0.42 + m * 0.22, bump=m * 0.55 + n * 0.3, sss=0.3, depth=1.2, tint=(1, 0.62, 0.28), coat=0.22, coat_rough=0.22)

# ---- shrimp, cooked: curled up, its tail on
def shrimp(seed=1, R=15.5, n=(90, 30), body=15.0, turn=4.1):      # lying on its side, in mm round its middle. -> (V, F, dict(red))
    t = np.linspace(0, 1, n[0]); a = -0.5 + t * turn; rr = R * (1 + 0.14 * t); P = np.stack([np.cos(a) * rr, np.sin(a) * rr, 1.5 * np.sin(t * 5 + seed)], 1); w = body / 2 * (1 - 0.62 * t ** 1.4) * (0.80 + 0.20 * smooth(0, 0.10, t)) * np.where(t < 0.03, 0.75, 1); seg = t * 6.2; saw = (seg % 1); w = w * (1 + 0.10 * (1 - saw) * (t < 0.90)); V, F = tube(P * MM, w * MM, n[1], up=(0, 0, 1)); m = len(V) - 2; b = np.arange(n[1]) / n[1] * TAU; T = np.concatenate([np.repeat(t, n[1]), [0, 1]]); out_ = unit(np.stack([np.cos(-0.5 + T * turn), np.sin(-0.5 + T * turn), 0 * T], 1)); N = normals(V, F)
    if n[0] < 24: tl = tail_(P, a, seed, 2); S = merge((V, F), tl); return S[0], S[1], {}
    back = np.clip((N * out_).sum(1), -1, 1); P3 = V / MM; sg = (T * 6.2) % 1; red = smooth(0.15, 0.9, 0.55 * back + 0.5 * np.exp(-((sg - 0.12) / 0.20) ** 2) + 0.35 * fbm(P3 + seed * 30, 6, 3, seed=seed) + 0.25 * T); V = V + N * ((-0.8 * np.exp(-((sg - 0.98) / 0.06) ** 2) * (T < 0.9) + 0.15 * noise(P3, 2.5, seed + 1)) * MM)[:, None]; tl = tail_(P, a, seed, 8); S = merge((V, F), tl); return S[0], S[1], dict(red=np.concatenate([red, np.full(len(tl[0]), 1.0)]))
def tail_(P, a, seed, k):      # its fan
    e = P[-1]; d = np.array([-math.sin(a[-1]), math.cos(a[-1]), 0]); s = np.array([math.cos(a[-1]), math.sin(a[-1]), 0]); S = []
    for i, w in enumerate((-0.5, 0.0, 0.5)): u, v = np.meshgrid(np.linspace(0, 1, k + 1), np.linspace(-1, 1, k + 1), indexing='ij'); h = d * math.cos(w) + s * math.sin(w); g = np.cross([0, 0, 1], h); b = (0.8 + 3.6 * np.sin(np.pi * np.clip(u * 0.9 + 0.05, 0, 1)) ** 0.8) * v; X = e[None] + (u.ravel() * 13)[:, None] * h + b.ravel()[:, None] * g + np.array([0, 0, 1]) * ((1 - v ** 2) * 0.9 + (i - 1) * 0.5).ravel()[:, None]; V, F = X * MM, grid(k + 1, k + 1); S.append(thick(V, F, 0.7 * MM) if k > 3 else (V, F))
    return merge(*S)[:2]
def pinky(name='shrimp', red='#e8703f', white='#fbe6d8'): s = Surf(name); q = s.attr('red'); n = s.noise(3.5, 4); return s.out(s.mix(white, s.mix('#f3a27c', red, n.step(0.3, 0.75)), (q + (n - 0.5) * 0.4).step(0.1, 0.95) * 0.95), 0.2 + n * 0.1, bump=n * 0.1, sss=0.6, depth=2.5, tint=(1, 0.6, 0.45), coat=0.45, coat_rough=0.08)

# ---- green things cut up: cucumber, avocado, radish, olive, chili; beans and peas
def cucumber(R=17, t=4.0, seed=1, n=70): V, F, q, a = disc(R * MM, n, 0.03, seed); P = V / MM; s = (a / TAU * 3 + 0.02 * noise(P, 9, seed)) % 1; d = q * R; w = np.minimum(s, 1 - s) * TAU / 3 * d; core = smooth(R * 0.60, R * 0.50, d) * smooth(0.8, 2.2, w); f1, _, rn = cells(P * [1, 1, 1] + seed * 9, 4.0, seed, 0.6); sd = smooth(1.5, 0.9, f1) * core * (d > R * 0.16); c = mixc(lin('#dfeab2'), lin('#c5d98a'), smooth(-0.5, 0.6, noise(P, 5, seed))); c = mixc(c, lin('#e9efc6'), core * 0.7); c = mixc(c, lin('#f3efd2'), sd); c = mixc(c, lin('#a9c566'), smooth(R * 0.80, R * 0.92, d) * 0.8); c = mixc(c, lin('#3e6a24'), smooth(R * 0.945, R * 0.985, d)); V[:, 2] = (0.3 * sd - 0.35 * core - 0.4 * smooth(0.97, 1, q)) * MM; k = len(V); V, F = thick(V, F, np.full(k, t * MM) + V[:, 2]); return V, F, dict(col=np.concatenate([c, np.broadcast_to(lin('#4c7c2c'), (k, 3))]), wet=np.tile(core * 0.7, 2))
def coin(R, t, n=14, up=0.0): return lathe(np.array([[0, -t / 2], [R * 0.99, -t / 2], [R * 1.01, t / 2], [0, t / 2 + up]]) * MM, n)      # the light mesh of any slice

def avocado(L=62, W=17, T=9, seed=1, n=(80, 30)):      # a slice, a crescent lying on its flat side, along x. -> (V, F, dict(col, wet))
    u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.arange(n[1]) / n[1] * TAU, indexing='ij'); k = np.sqrt(np.maximum(0.004, 1 - np.abs(u) ** 2.6)); a = np.cos(v); b = np.sin(v); p = 3.4; sq = (np.abs(a) ** p + np.abs(b) ** p) ** (-1 / p); y = a * sq * W / 2 * k + 9.0 * (1 - u * u) - 4; z = b * sq * T / 2 * k ** 0.6; x = u * L / 2; q = (a * sq + 1) / 2; P = np.stack([x.ravel() + seed * 80, y.ravel(), z.ravel()], 1); q = np.clip(q.ravel() + 0.04 * noise(P, 9, seed), 0, 1); c = mixc(lin('#f0e59a'), lin('#dbdf86'), smooth(0.1, 0.6, q)); c = mixc(c, lin('#a9c257'), smooth(0.62, 0.90, q)); c = mixc(c, lin('#5f8a30'), smooth(0.92, 1.0, q)); V = np.stack([x.ravel(), y.ravel(), z.ravel() + T / 2], 1); F = grid(n[0], n[1], False, True); N = normals(V, F); V = V + N * (0.12 * fbm(P, 5, 3, seed=seed))[:, None]; return V * MM, F, dict(col=c, wet=0.4 * smooth(1, 0.5, q))

def olive(R=8.5, L=21, seed=1, n=12, low=0): V, F = ball(low or n); hole = np.exp(-((V[:, 1] ** 2 + V[:, 2] ** 2) / 0.07)) * (V[:, 0] > 0); P = V * [L / 2, R, R]; P[:, 0] -= hole * 5; return (P + (normals(P, F) * 0.12 * noise(P, 3, seed)[:, None] if not low else 0)) * MM, F
def pip(l=11, w=7.5, h=6, seed=1, n=8, dent=0.0): V, F = ball(n); P = V * [l / 2, w / 2, h / 2]; P[:, 1] -= dent * np.exp(-(V[:, 0] / 0.45) ** 2) * (V[:, 1] > 0); return P * MM, F      # a bean, a pea, a kernel
def dressed(name, a, b, rough=0.25, sss=0.5, coat=0.4, depth=1.5, tint=(1, 0.8, 0.5), size=6, bump=0.1): s = Surf(name); n = s.noise(size, 4); return s.out(s.mix(a, b, n.step(0.3, 0.7)), rough + s.noise(1.1, 2, seed=2) * 0.12, bump=n * bump, sss=sss, depth=depth, tint=tint, coat=coat, coat_rough=0.1)

def filled_up(fl, r, k, inside, to, foot=5.0, tries=14):      # k places inside, one after the other: each where the most is still missing up to the height to(x, y) (m); the floor there is thought raised by about a bit, so that a filling grows evenly over all of its width and not into a tower
    P, H = [], fl.H.copy(); g = foot * MM
    for _ in range(k):
        C = np.array([np.asarray(inside(r), float)[:2] for _ in range(tries)]); z = fl.at(C[:, 0], C[:, 1], H); i = int(np.argmax(np.array([to(x, y) for x, y in C]) - z)); x, y = C[i]; P.append((x, y)); d = np.hypot(fl.X - x, fl.Y - y) / g; H = np.where(d < 1, np.maximum(H, z[i] + 0.8 * g * np.sqrt(np.clip(1 - d * d, 0, 1))), H)
    return P

def scatter_on(fl, r, k, inside, up=0.0, foot=4.0):      # k places inside, with the height of what lies there: [(x, y, z), ...] in m
    P = []
    for _ in range(k): x, y = np.asarray(inside(r), float)[:2]; P.append((x, y, float(fl.under(np.array([x]), np.array([y]), foot * MM)[0]) + up * MM))
    return P

def drop_unit(D, r, fl, U, P, st='', up=1.0, tilt=12, size=(0.9, 1.1), lay=6.0, piece=0, flat=False):      # sets copies of units (one after the other) down on the floor at P [(x, y), ...] and raises the floor there. up: how high its middle is above what it lies on, mm
    T = [[] for _ in U]; H0 = getattr(fl, 'bare', None); H0 = fl.H.copy() if H0 is None else H0; piled = lambda c: float(np.mean([fl.at(c[0] + dx, c[1] + dy) - fl.at(c[0] + dx, c[1] + dy, H0) for dx, dy in ((0, 0), (0.007, 0), (-0.007, 0), (0, 0.007), (0, -0.007))]))
    for i, p in enumerate(P if not callable(P[0]) else range(P[1])):
        if callable(P[0]): p = min((np.asarray(P[0](r), float)[:2] for _ in range(9)), key=piled)      # (P: (where, how many): each goes where the least lies yet, so that nothing grows into a tower)
        q = U[i % len(U)]; h = p[2] if len(p) > 2 else r.uniform(0, 360); R = euler(r.normal(0, tilt) * D2R, r.normal(0, tilt) * D2R, h * D2R); s = r.uniform(*size); V = (q['S'][0] - q['home']) @ R.T * s; low = V[:, 2] < np.quantile(V[:, 2], 0.6); z = float(np.max(fl.at(V[low, 0] + p[0], V[low, 1] + p[1]) - V[low, 2])) if not flat else float(fl.at(p[0], p[1])); z -= 0.22 * np.ptp(V[:, 2]) * (0 if flat else 1); T[i % len(U)].append((R, (p[0], p[1], z + (up * MM if flat else 0)), s)); a = np.arange(10) / 10 * TAU; top = V[:, 2].max() + z
        for k in (0.0, 0.5, 0.9): fl.lay(np.stack([p[0] + np.cos(a) * lay * k * MM, p[1] + np.sin(a) * lay * k * MM, 0 * a + top - 0.0005 - k * k * 0.0015], 1))
    for q, t in zip(U, T): (D.again(q, t, st, piece) if t else None)
def curried(name='sauce', a='#d9772c', b='#c25a18', oil='#a63a0c', rough=0.2):
    s = Surf(name); n = s.noise(14, 5, 0.6, dist=1.0); m = s.noise(1.6, 4, seed=2); o = s.attr('oil'); c = s.mix(a, b, n.step(0.35, 0.75)); c = s.mix(c, oil, (o + (n - 0.5) * 0.9).step(0.35, 0.9) * 0.85); c = s.mix(c, '#5a3a12', s.cells(2.6, p=s.warp(1.5, 3), seed=7).step(0.13, 0.07) * s.noise(8, 1, seed=8).step(0.48, 0.55) * 0.8); return s.out(c, s.mix_f(rough + m * 0.1, 0.09, o), bump=m * 0.35 * 1.0 + n * 0.3, sss=0.35, depth=2.0, tint=(1, 0.5, 0.2), coat=0.35, coat_rough=0.08)

def crumpled(R=24, seed=1, n=30): V, F = ball(n); f = cells(V + seed, 0.55, seed)[0]; g = cells(V + seed, 0.25, seed + 2)[0]; return V * (R * (0.78 + 0.42 * f + 0.10 * g))[:, None] * [1, 0.9, 0.62] * MM, F      # paper crushed into a ball
