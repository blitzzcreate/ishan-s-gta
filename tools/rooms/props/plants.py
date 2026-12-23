# plants.py [name ...]: plants, grown here: their leaves are drawn (veins, edges, spots, relief) on one picture that all plants share, bent leaves of a few triangles each sit on real stems
from take import *
from tableware import lerp
from PIL import Image, ImageFilter
CELL = dict(fiddle=0, rubber=1, monstera=2, snake=3, olive=4, pothos=5, frond=6, round=7); HOME = 'plant_big'


def leafpic():      # 4 x 2 fields of 256 x 512 dots, the leaf standing upright in each, its stalk below
    d = LIB / 'props' / HOME; d.mkdir(parents=True, exist_ok=True)
    if (d / 'leaf_color.png').exists() and not os.environ.get('NEWLEAF'): return
    W, H = 512, 1024; C, Hg, R = np.zeros((2 * H, 4 * W, 4)), np.zeros((2 * H, 4 * W)), np.full((2 * H, 4 * W), 0.6); r = np.random.default_rng(4)
    def noise(fx, fy, s=0): g = np.random.default_rng(s).random((fy, fx)); return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float) / 255
    y, x = np.mgrid[0:H, 0:W]; T = 1 - (y + 0.5) / H; X = (x + 0.5) / W * 2 - 1      # T: 0 at the stalk, 1 at the tip; X: -1..1 across the field
    hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    def put(name, width, base, light, dark, vein, nv, slope, rough, t0=0.04, t1=0.985, vstr=0.5, extra=None, bulge=1.0, mid=0.013):
        i = CELL[name]; t = np.clip((T - t0) / (t1 - t0), 0, 1); w = width(t) * ((T > t0) & (T < t1)); a = np.abs(X); s = np.where(w > 1e-3, a / np.maximum(w, 1e-3), 9); n1, n2 = noise(7, 13, i * 7 + 1), noise(40, 80, i * 7 + 2); wob = (n1 - 0.5) * 0.03
        k = ((t - slope * a - 0.25 * slope * a * a + wob) * nv) % 1; dv = np.minimum(k, 1 - k) / nv; side = np.exp(-(dv / 0.0045) ** 2) * ss(1.02, 0.75, s) * (t > 0.03); fine = np.exp(-((((t + slope * 0.8 * a) * nv * 5) % 1 - 0.5) / 0.13) ** 2) * 0.25; mr = np.exp(-(a / (mid * (1.25 - 0.8 * t))) ** 2)
        c = hx(base) + (hx(light) - hx(base)) * (np.clip(0.55 * n1 + 0.25 * n2 + 0.35 * s ** 3 - 0.2, 0, 1))[..., None]; c = c + (hx(dark) - c) * (np.exp(-(dv / 0.02) ** 2) * 0.30 * (1 - side))[..., None]; c = c + (hx(vein) - c) * (np.clip(side * vstr + mr * 0.9 + fine * vstr * 0.25, 0, 1))[..., None]; al = ((s < 1) & (w > 0.01)).astype(float); h = (np.abs(np.sin(np.pi * k)) ** 0.7) * bulge * 0.5 * (1 - 0.5 * s) - mr * 0.8; rr = np.full((H, W), rough) + 0.10 * (n2 - 0.5) + 0.08 * side
        if extra: c, al, h, rr = extra(c, al, h, rr, t, s, a, k, n1, n2)
        st = (a < 0.014) & (T < t0 + 0.02); al = np.maximum(al, st); c = np.where(st[..., None], hx(vein) * 0.8, c); cy, cx = (i // 4) * H, (i % 4) * W; C[cy:cy + H, cx:cx + W, :3], C[cy:cy + H, cx:cx + W, 3], Hg[cy:cy + H, cx:cx + W], R[cy:cy + H, cx:cx + W] = np.clip(c, 0, 1), al, h, np.clip(rr, 0.05, 1)
    ell = lambda m, p, q: (lambda t: m * np.sin(np.pi * np.clip(t, 0, 1) ** p) ** q)
    put('fiddle', lambda t: 0.88 * (0.42 + 0.58 * ss(0.15, 0.68, t)) * np.sqrt(np.clip(np.minimum(t / 0.06, (1 - t) / 0.16), 0, 1)) * (1 - 0.06 * np.sin(t * 34)), '#38552a', '#5d7d3c', '#263f1f', '#a9bb79', 8, 0.30, 0.34, vstr=0.75, bulge=1.5, mid=0.022)
    put('rubber', ell(0.66, 0.92, 0.72), '#20331f', '#38513a', '#152316', '#5f7a4e', 26, 0.22, 0.20, vstr=0.16, bulge=0.3, mid=0.020)
    def mon(c, al, h, rr, t, s, a, k, n1, n2): slit = (np.abs(k - 0.5) < 0.155 * ss(0.38, 0.62, s)) & (s > 0.40) & (t > 0.10) & (t < 0.93); hole = ((np.abs(k - 0.5) / 0.13) ** 2 + ((s - 0.24) / 0.055) ** 2 < 1) & (t > 0.25) & (t < 0.8); return c, al * (1 - slit) * (1 - hole), h, rr
    put('monstera', lambda t: 0.93 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) ** 0.62, '#2c4c26', '#4a6f35', '#1f3a1c', '#8ea86a', 7, 0.34, 0.27, vstr=0.5, bulge=0.9, extra=mon)
    def snk(c, al, h, rr, t, s, a, k, n1, n2): b = noise(3, 64, 91) * 0.65 + noise(9, 150, 92) * 0.35; z = ss(0.42, 0.60, b)[..., None]; c = hx('#2f4a30') * (1 - z) + hx('#8fa383') * z; e = ss(0.76, 0.84, s)[..., None]; c = c * (1 - e) + hx('#c9bf6a') * e; return c * (0.92 + 0.16 * n2[..., None]), al, noise(30, 6, 93) * 0.3, rr
    put('snake', lambda t: 0.50 * np.clip(np.minimum(0.62 + 0.9 * t, np.sqrt(np.clip((1 - t) / 0.30, 0, 1)) * 1.05), 0, 1), '#3d5a3a', '#8fa383', '#2b432b', '#8fa383', 2, 0.0, 0.38, t0=0.0, vstr=0.0, extra=snk, bulge=0.0, mid=0.0005)
    put('olive', ell(0.34, 0.95, 0.8), '#66745a', '#8a9778', '#525f48', '#a9b395', 12, 0.4, 0.45, vstr=0.12, bulge=0.2, mid=0.020)
    def pot(c, al, h, rr, t, s, a, k, n1, n2): z = ss(0.60, 0.74, noise(10, 26, 71) * 0.6 + noise(24, 70, 72) * 0.4)[..., None]; return c * (1 - z) + hx('#c3c874') * z, al, h, rr
    put('pothos', lambda t: 0.86 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.60) ** 0.70, '#4a7a2f', '#6f9a43', '#38642a', '#93b562', 10, 0.36, 0.28, vstr=0.30, bulge=0.6, extra=pot)
    put('round', ell(0.82, 0.88, 0.60), '#5d7a4c', '#7f9a66', '#4c663f', '#a4b887', 9, 0.32, 0.42, vstr=0.35, bulge=0.5)
    # a whole frond of a palm: its rib with many narrow leaflets
    i = CELL['frond']; im = np.zeros((H, W, 4)); hh = np.zeros((H, W)); N = 34; best = np.full((H, W), 9.0)
    for j in range(N):
        tb = 0.06 + 0.88 * j / N; L = 0.95 * math.sin(math.pi * min(1, 0.10 + 0.84 * (j / N) ** 0.8)) ** 0.7 * (1 - 0.35 * (j / N) ** 3); sl = 0.34 + 0.30 * (j / N)      # where it leaves the rib, how long, how steep
        for sg in (-1, 1): u = X * sg; ty = tb + (0.012 if sg > 0 else 0) + sl * u * 0.42 - 0.16 * u * u; w = 0.0125 * np.sqrt(np.clip(np.minimum(u / 0.05, (L - u) / (0.55 * L + 1e-6)), 0, 1)); dd = np.abs(T - ty); on = (u > 0) & (u < L) & (dd < w); e = dd / np.maximum(w, 1e-5); g = (0.85 + 0.25 * ((j * 37) % 10) / 10); col = (hx('#3f6a2e') * (1 - 0.35 * (1 - e)[..., None]) + hx('#6f9544') * 0.35 * (e ** 2)[..., None]) * g; m = on & (e < best); im[m, :3] = np.clip(col[m], 0, 1); im[m, 3] = 1; hh[m] = (1 - e[m]) * -0.6; best[m] = e[m]
    rib = (np.abs(X) < 0.013 * (1.3 - T)) & (T < 0.955); im[rib] = [*hx('#7f8f4a'), 1]; hh[rib] = 0.5; cy, cx = (i // 4) * H, (i % 4) * W; C[cy:cy + H, cx:cx + W] = im; Hg[cy:cy + H, cx:cx + W] = hh; R[cy:cy + H, cx:cx + W] = 0.42
    # color runs on beyond the edge of the leaves, so that no dark seam shows when the picture is made small
    P_ = Image.fromarray((C[..., :3] * C[..., 3:] * 255).astype(np.uint8)); A_ = Image.fromarray((C[..., 3] * 255).astype(np.uint8)); full = C[..., :3].copy(); have = C[..., 3] > 0.5
    for rad in (3, 9, 27, 81): b, w = np.asarray(P_.filter(ImageFilter.GaussianBlur(rad)), float), np.asarray(A_.filter(ImageFilter.GaussianBlur(rad)), float); f = (w > 4) & ~have; full[f] = np.clip(b[f] / w[f][:, None], 0, 1); have |= f
    S = 1024; out = np.dstack([full, C[..., 3]]); col = Image.fromarray((out * 255).astype(np.uint8), 'RGBA'); rgb = col.convert('RGB').resize((S, S), Image.LANCZOS); al = A_.resize((S, S), Image.LANCZOS); rgb.putalpha(al.point(lambda v: 255 if v > 100 else 0)); rgb.save(d / 'leaf_color.png')
    h = np.asarray(Image.fromarray((np.clip(Hg * 0.25 + 0.5, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)).resize((S, S), Image.LANCZOS), float) / 255; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 7, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * 7; n = np.stack([-gx, -gy, np.ones_like(h)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).resize((S // 2, S // 2), Image.LANCZOS).save(d / 'leaf_normal.png'); Image.fromarray((R * 255).astype(np.uint8)).resize((S // 2, S // 2), Image.LANCZOS).save(d / 'leaf_rough.jpg', quality=90)


class Leaves:
    def __init__(s, p): s.p = p; s.V, s.F, s.U = [], [], []; leafpic()
    def leaf(s, kind, at, d, L, w=None, bend=0.5, up=(0, 0, 1), n=4, fold=0.18, twist=0.0, wave=0.0, cols=2):      # from its stalk at "at" along d, L long, bent down on its way; w: how wide the whole field is
        i = CELL[kind]; u0, v0 = (i % 4) / 4, 1 - (i // 4 + 1) / 2; w = w or L * 0.5; d = Vector(d).normalized(); u = Vector(up); sd = d.cross(u); sd = sd.normalized() if sd.length > 1e-3 else d.orthogonal().normalized(); c = Vector(at); k0 = len(s.V); st = L / n; r = s.p.rnd
        for j in range(n + 1):
            t = j / n; q = sd.cross(d).normalized(); a = twist * t; sx = sd * math.cos(a) + q * math.sin(a); qq = sx.cross(d).normalized()
            for m in range(cols + 1): x = m / cols * 2 - 1; z = fold * abs(x) * w / 2 * math.sin(math.pi * min(1, t + 0.15)) + wave * w * math.sin(t * 9 + x * 2) * abs(x); s.V.append(tuple(c + sx * x * w / 2 + qq * z)); s.U.append((u0 + (0.004 + 0.992 * (x * 0.5 + 0.5)) / 4, v0 + (0.002 + 0.996 * t) / 2))
            if j < n: d = (Matrix.Rotation(-bend / n, 3, sd) @ d).normalized(); c = c + d * st
        for j in range(n):
            for m in range(cols): a = k0 + j * (cols + 1) + m; s.F.append((a, a + 1, a + cols + 2, a + cols + 1))
        return c
    def done(s, tint='#ffffff'):
        p = s.p; m = p.sort(p.pics('leaf', src=HOME, alpha=1, two=1, tint=tint), 'leaf'); o = p.add('leaves', s.V, s.F, m, uv=False); u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [c for l in o.data.loops for c in s.U[l.vertex_index]]); p.smooth(o, 180); return o


def soil(p, r, z, x=0, y=0): return p.lathe('soil', [[r, z], [r * 0.6, z + 0.008], [0, z + 0.012]], p.paint('#35271c', 0.95), at=(x, y, 0), n=20, angle=180)
def pot_round(p, r, h, c='#d9d3c6', x=0, y=0, rough=0.5): p.lathe('pot', [[0, 0], [r * 0.74, 0], [r * 0.79, 0.006], [r * 0.98, h * 0.95], [r, h * 0.965], [r, h], [r * 0.94, h], [r * 0.90, h * 0.88]], p.paint(c, rough, slot='tile'), at=(x, y, 0), n=40, angle=45); soil(p, r * 0.91, h * 0.90, x, y)
def pot_tub(p, r, h, c='#4b4e50', x=0, y=0, rough=0.7): p.lathe('pot', [[0, 0], [r * 0.92, 0], [r, 0.012], [r, h - 0.008], [r * 0.985, h], [r * 0.93, h], [r * 0.92, h * 0.88]], p.paint(c, rough, slot='tile'), at=(x, y, 0), n=44, angle=45); soil(p, r * 0.93, h * 0.90, x, y)
def pot_basket(p, r, h):      # a woven basket round the pot
    m = p.mat('hessian', tint='#d8b98a'); prof = [[0, 0], [r * 0.88, 0]]; N = 15
    for i in range(N): z = h * (i + 0.5) / N; e = r * (0.90 + 0.10 * math.sin(math.pi * (i + 0.5) / N) + 0.04 * i / N); prof += [[e - 0.003, h * i / N + 0.001], [e + 0.003, z]]
    prof += [[r * 0.95, h], [r * 0.89, h - 0.004], [r * 0.87, h * 0.86]]; p.lathe('bk', prof, m, n=44, angle=60); [p.bar('hd', [(s * r * 0.94, -0.045, h * 0.90), (s * (r + 0.012), -0.040, h * 1.10), (s * (r + 0.012), 0.040, h * 1.10), (s * r * 0.94, 0.045, h * 0.90)], [[0.012, 0.010]] * 4, m, n=6, res=3) for s in (-1, 1)]; soil(p, r * 0.88, h * 0.88)
def pot_abo(p, id, h=None, s=1.0, tris=1100):      # a pot of the Berkeley collection
    q, o = take(p.name, 'abo:' + id, '', tris, pic=384, into=p, save=False, tag='pot', height=h, s=s); v = np.array([c.co[:] for c in o.data.vertices]); return o, float(np.hypot(v[:, 0], v[:, 1]).max()), float(v[:, 2].max())

def stem(p, pts, r0, r1, m, n=7): k = len(pts); return p.bar('stem', pts, [[r0 + (r1 - r0) * i / (k - 1)] * 2 for i in range(k)], m, n=n, res=3, round_=1.0)
def bark(p): return p.paint('#6b5745', 0.9)


def plant_big(n):      # fiddle leaf fig: two stems, leaning a little
    p = P(n); r = p.rnd; g = Leaves(p); pot_basket(p, 0.19, 0.32); b = bark(p)
    for x0, y0, lean, H, k in ((0.02, 0.0, (0.10, -0.05), 1.60, 30), (-0.05, 0.03, (-0.16, 0.07), 1.22, 20)):
        pts = [(x0 + lean[0] * (i / 6) ** 1.4 + 0.016 * math.sin(i * 1.7), y0 + lean[1] * (i / 6) ** 1.4 + 0.014 * math.cos(i * 2.1), 0.28 + (H - 0.28) * i / 6) for i in range(7)]; stem(p, pts, 0.026, 0.011, b)
        for i in range(k): t = i / (k - 1); q = 0.36 + 0.64 * t; f = q * 6; j = min(5, int(f)); c = Vector(pts[j]).lerp(Vector(pts[j + 1]), f - j); a = i * 2.399 + r.uniform(-0.25, 0.25); e = 0.10 + 1.0 * t ** 1.6 + r.uniform(-0.12, 0.12); L = (0.30 + 0.10 * math.sin(math.pi * min(1, t * 1.1))) * r.uniform(0.88, 1.10) * (0.72 if t > 0.93 else 1); d = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); g.leaf('fiddle', c + Vector(d) * 0.012, d, L, L * 0.60, bend=r.uniform(0.5, 1.0), n=5, fold=0.22, wave=0.035, twist=r.uniform(-0.25, 0.25))
    g.done(); p.save('fiddle leaf fig in a basket, 1.7 m', solid=[[-0.2, -0.2, 0.2, 0.2, 1.5]])
def plant_rubber(n):
    p = P(n); r = p.rnd; g = Leaves(p); pot_tub(p, 0.16, 0.28, '#c9c2b4', rough=0.55); b = bark(p)
    for s in range(3):
        a0 = s * 2.1 + 0.4; H = (1.18, 0.98, 0.80)[s]; lx, ly = 0.13 * math.cos(a0), 0.13 * math.sin(a0); pts = [(0.03 * math.cos(a0) + lx * (i / 4) ** 1.3, 0.03 * math.sin(a0) + ly * (i / 4) ** 1.3, 0.24 + (H - 0.24) * i / 4) for i in range(5)]; stem(p, pts, 0.012, 0.006, b, 6); k = (15, 12, 10)[s]
        for i in range(k): t = i / (k - 1); f = (0.12 + 0.88 * t) * 4; j = min(3, int(f)); c = Vector(pts[j]).lerp(Vector(pts[j + 1]), f - j); a = a0 + i * 2.399; e = 0.25 + 0.75 * t + r.uniform(-0.1, 0.1); L = r.uniform(0.19, 0.25) * (0.75 if t > 0.95 else 1); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); p.pipe('st', [tuple(c), tuple(c + d * 0.045)], 0.0024, p.paint('#5f6b3f', 0.6), 4, res=1); g.leaf('rubber', c + d * 0.04, d, L, L * 0.62, bend=r.uniform(0.35, 0.8), n=4, fold=0.20)
    g.done(); p.save('rubber plant, 1.2 m', solid=[[-0.17, -0.17, 0.17, 0.17, 1.0]])
def plant_monstera(n):
    p = P(n); r = p.rnd; g = Leaves(p); pot_tub(p, 0.17, 0.27, '#45484a'); s_ = p.paint('#5c7a40', 0.5)
    for i in range(17):
        a = i * 2.399 + 0.5; t = i / 16; R, H = 0.12 + 0.34 * (1 - t) + r.uniform(-0.03, 0.03), 0.46 + 0.55 * t + r.uniform(-0.05, 0.05); c = Vector((R * math.cos(a), R * math.sin(a), H)); b = Vector((0.045 * math.cos(a), 0.045 * math.sin(a), 0.24)); p.pipe('pe', [tuple(b), tuple(b.lerp(c, 0.45) + Vector((0, 0, 0.10))), tuple(c)], 0.0048, s_, 5, res=4); L = r.uniform(0.27, 0.36) * (0.8 + 0.25 * (1 - t)); e = -0.35 + 0.5 * t; d = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); g.leaf('monstera', c, d, L, L * 0.92, bend=r.uniform(0.4, 0.8), n=4, fold=0.16, twist=r.uniform(-0.2, 0.2))
    g.done(); p.save('monstera, 1.05 m', solid=[[-0.2, -0.2, 0.2, 0.2, 0.9]])
def snake_(p, g, x, y, z, k, H, R):
    r = p.rnd
    for i in range(k): a = i * 2.399; q = R * math.sqrt((i + 0.5) / k); h = H * r.uniform(0.62, 1.0) * (1.05 - 0.35 * i / k); d = Vector((math.cos(a) * 0.16 * q / R + r.uniform(-0.06, 0.06), math.sin(a) * 0.16 * q / R + r.uniform(-0.06, 0.06), 1)); g.leaf('snake', (x + q * math.cos(a), y + q * math.sin(a), z), d, h, h * 0.16 + 0.055, bend=r.uniform(-0.10, 0.16), up=(math.cos(a + 1.2), math.sin(a + 1.2), 0), n=6, fold=0.42, twist=r.uniform(-0.7, 0.7))
def plant_snake(n): p = P(n); g = Leaves(p); o, R, H = pot_abo(p, POTS['wood'], 0.34); soil(p, R * 0.62, H - 0.035); snake_(p, g, 0, 0, H - 0.04, 16, 0.58, R * 0.50); g.done(); p.save('snake plant in a pot on a wooden stand, 0.9 m', solid='box')
def grow(p, g, at, d, L, th, lev, m, kind, size, dens=3, depth=2, spread=0.75, up=0.35):      # a branch with its twigs and leaves
    r = p.rnd; pts, c = [at], Vector(at); d = Vector(d).normalized(); N = 4 if lev < depth else 3
    for i in range(N): d = (d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.5, 0.7))) * 0.20 + Vector((0, 0, up * 0.1))).normalized(); c = c + d * L / N; pts.append(tuple(c))
    p.bar('br', pts, [[th * (1 - 0.6 * i / N)] * 2 for i in range(N + 1)], m, n=5 if lev == 0 else 3, res=1, round_=1, cap=lev == 0)
    for i in range(1, N + 1):
        if lev < depth:
            for _ in range(2 if lev == 0 else 1 + (i % 2)): s = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.1, 0.8))).normalized(); grow(p, g, pts[i], d * (1 - spread) + s * spread, L * r.uniform(0.45, 0.68), th * 0.50, lev + 1, m, kind, size, dens, depth, spread, up)
        if lev >= depth - 1:
            for q in range(dens): f = Vector(pts[i - 1]).lerp(Vector(pts[i]), (q + 0.5) / dens); s = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.3, 0.8))).normalized(); z = size * r.uniform(0.75, 1.2); g.leaf(kind, f, d * 0.35 + s, z, z * 0.62, bend=r.uniform(0.2, 0.7), n=1, fold=0.3)
def plant_olive(n):
    p = P(n); r = p.rnd; g = Leaves(p); pot_tub(p, 0.20, 0.34, '#b9afa0', rough=0.8); b = p.paint('#7d7263', 0.95); pts = [(0, 0, 0.30), (0.03, 0.01, 0.55), (0.0, -0.02, 0.82), (0.04, 0.0, 1.06)]; stem(p, pts, 0.036, 0.022, b, 8)
    for i in range(6): a = i * 1.05 + 0.3; grow(p, g, (0.035, 0, 0.92 + 0.028 * i), (math.cos(a), math.sin(a), 0.95), 0.36 + 0.02 * i, 0.014, 0, b, 'olive', 0.082, dens=6, depth=1, spread=0.7)
    g.done(); p.save('olive tree in a tub, 1.8 m', solid=[[-0.21, -0.21, 0.21, 0.21, 1.4]])
def plant_ficus(n):
    p = P(n); r = p.rnd; g = Leaves(p); pot_basket(p, 0.18, 0.30); b = p.paint('#8a7a68', 0.9)
    for s in range(3): pts = [(0.018 * math.cos(i * 1.4 + s * 2.09), 0.018 * math.sin(i * 1.4 + s * 2.09), 0.26 + 0.70 * i / 10) for i in range(11)]; stem(p, pts, 0.013, 0.010, b, 5)
    for i in range(7): a = i * 0.9 + 0.2; grow(p, g, (0, 0, 0.90 + 0.03 * i), (math.cos(a), math.sin(a), 0.9), 0.40, 0.012, 0, b, 'round', 0.080, dens=5, depth=1, spread=0.72)
    g.done('#c9dcc0'); p.save('weeping fig with a braided trunk, 1.8 m', solid=[[-0.19, -0.19, 0.19, 0.19, 1.4]])
def plant_palm(n):
    p = P(n); r = p.rnd; g = Leaves(p); pot_tub(p, 0.19, 0.32, '#3f4244'); s_ = p.paint('#7c8a4a', 0.5)
    for i in range(15): a = i * 2.399 + 0.2; t = i / 14; e = 0.75 + 0.70 * t; b = Vector((0.05 * math.cos(a), 0.05 * math.sin(a), 0.29)); L0 = 0.30 + 0.30 * t; d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); c = b + d * L0; p.pipe('st', [tuple(b), tuple(c)], 0.0058, s_, 5, res=1); L = r.uniform(0.85, 1.05) * (0.85 + 0.2 * t); g.leaf('frond', c, d, L, L * 0.52, bend=r.uniform(1.1, 1.7) * (1 - 0.35 * t), n=8, fold=0.30, twist=r.uniform(-0.3, 0.3))
    g.done(); p.save('palm, 1.9 m', solid=[[-0.2, -0.2, 0.2, 0.2, 1.4]])
def vines(p, g, R, z, k, Lmin, Lmax, side=None, kind='pothos'):      # stems that come over the rim and hang down
    r = p.rnd; s_ = p.paint('#6d8a45', 0.55)
    for i in range(k):
        a = (i / k * 2 * math.pi + r.uniform(-0.2, 0.2)) if side is None else side + r.uniform(-1.25, 1.25); L = r.uniform(Lmin, Lmax); pts = [(R * 0.3 * math.cos(a), R * 0.3 * math.sin(a), z), (R * 0.85 * math.cos(a), R * 0.85 * math.sin(a), z + 0.055), (R * 1.16 * math.cos(a), R * 1.16 * math.sin(a), z + 0.015)]; m = max(2, int(L / 0.12)); w = r.uniform(0, 6)
        for j in range(1, m + 1): pts.append((R * 1.20 * math.cos(a) + 0.018 * math.sin(j * 1.3 + w), R * 1.20 * math.sin(a) + 0.018 * math.cos(j * 1.7 + w), z - L * j / m))
        p.pipe('v', pts, 0.0016, s_, 4, res=2); tot = len(pts) - 1; kk = int((L + 0.12) / 0.052)
        for j in range(kk): f = (j + 0.6) / kk * tot; q = min(tot - 1, int(f)); c = Vector(pts[q]).lerp(Vector(pts[q + 1]), f - q); b = a + (1.1 if j % 2 else -1.1) + r.uniform(-0.4, 0.4); o = Vector((math.cos(b), math.sin(b), 0.35)); L_ = r.uniform(0.060, 0.088) * (1 - 0.25 * j / kk); t = c + o * 0.024; g.leaf(kind, t, Vector((math.cos(b) * 0.7, math.sin(b) * 0.7, -0.45 if q > 1 else 0.3)), L_, L_ * 0.86, bend=0.5, up=(math.cos(a), math.sin(a), 0.6), n=2, fold=0.20)
    for i in range(k * 2): a, q = r.uniform(0, 6.28), R * r.uniform(0.1, 0.8); h = r.uniform(0.03, 0.10); d = Vector((math.cos(a) * 0.8, math.sin(a) * 0.8, 0.5)); L_ = r.uniform(0.06, 0.09); g.leaf(kind, (q * math.cos(a), q * math.sin(a), z + h), d, L_, L_ * 0.86, bend=0.6, n=2, fold=0.2)
def plant_hang(n):
    p = P(n); g = Leaves(p); z = -0.95; m = p.paint('#e6e2d8', 0.45, slot='tile'); R, h = 0.105, 0.14; p.lathe('pot', [[0, z], [R * 0.55, z + 0.004], [R * 0.88, z + 0.035], [R, z + h * 0.75], [R * 0.97, z + h], [R * 0.90, z + h], [R * 0.90, z + h * 0.85]], m, n=36, angle=60); p.lathe('soil', [[R * 0.91, z + h * 0.86], [0, z + h * 0.90]], p.paint('#35271c', 0.95), n=18); c = p.paint('#cdbb98', 0.9); [p.pipe('c', [(0, 0, -0.02), (R * 0.4 * math.cos(a), R * 0.4 * math.sin(a), z * 0.45), (R * 1.0 * math.cos(a), R * 1.0 * math.sin(a), z + h * 0.8), (R * 0.62 * math.cos(a), R * 0.62 * math.sin(a), z + 0.01), (0, 0, z - 0.015)], 0.0024, c, 5, res=4) for a in (0.4, 2.5, 4.6)]; p.lathe('hk', [[0, 0], [0.014, 0], [0.012, -0.006], [0, -0.007]], brass_(p), n=14); p.pipe('h', [(0, 0, -0.004), (0.010, 0, -0.014), (0, 0, -0.026)], 0.0018, brass_(p), 5); [setattr(v, 'co', v.co) for v in ()]; q0 = len(p.all()); vines(p, g, R, 0, 9, 0.30, 0.75); L = p.all()[q0:]; [p.move(o, z=z + h * 0.88) for o in L]; o = g.done(); p.move(o, z=z + h * 0.88); p.save('trailing plant in a hanging pot, 1.6 m from the ceiling down', solid=None, at='ceiling', view=(-30, -4))
def brass_(p): return p.mat('brass')
def plant_trail(n): p = P(n); g = Leaves(p); pot_round(p, 0.085, 0.13, '#c98d6a', rough=0.75); q0 = len(p.all()); vines(p, g, 0.085, 0.118, 7, 0.25, 0.60, side=-math.pi / 2); g.done(); p.save('trailing plant for a shelf: it hangs over the edge toward -y', solid=None, at='table', view=(-30, 14))
def herbs(n):
    p = P(n); r = p.rnd; g = Leaves(p); s_ = p.paint('#6d8a45', 0.55); tin = p.paint('#b9bbb8', 0.32, 1.0)
    for x, kind, h, k, z in ((-0.12, 'round', 0.15, 34, 0.040), (0, 'olive', 0.17, 44, 0.032), (0.12, 'round', 0.13, 30, 0.034)):
        p.lathe('t', [[0, 0], [0.046, 0], [0.048, 0.002], [0.050, 0.095], [0.052, 0.098], [0.048, 0.098], [0.046, 0.086]], tin, at=(x, 0, 0), n=28, angle=40); soil(p, 0.0465, 0.086, x)
        for i in range(k // 5): a, q = r.uniform(0, 6.28), r.uniform(0, 0.028); t = Vector((x + (q * 1.9) * math.cos(a), (q * 1.9) * math.sin(a), 0.09 + h * r.uniform(0.7, 1.05))); b = Vector((x + q * math.cos(a), q * math.sin(a), 0.085)); p.pipe('s', [tuple(b), tuple(t)], 0.0010, s_, 3, res=1); [g.leaf(kind, b.lerp(t, 0.35 + 0.16 * j), (math.cos(a + j * 2.4), math.sin(a + j * 2.4), 0.5), z * r.uniform(0.8, 1.2), z * (0.8 if kind == 'round' else 0.35), bend=0.6, n=2, fold=0.25) for j in range(5)]
    g.done('#d5ecc0'); p.save('three tins of kitchen herbs', solid=None, at='table')
def rosette(p, x, y, z, R, k, layers, col, tip, thick=0.30, up0=0.25, up1=1.25, point=0.10, wide=0.24, inner=0.62):      # a succulent: thick pointed leaves in rings, the inner ones upright. Low ones are paler
    V, F, T = [], [], []; g = 2.39996; n = sum(max(4, int(k * (1 - 0.13 * j))) for j in range(layers)); i = 0
    for j in range(layers):
        m = max(4, int(k * (1 - 0.13 * j)))
        for a in range(m):
            q = j / max(1, layers - 1); el = up0 + (up1 - up0) * q ** 0.9 + p.rnd.uniform(-0.05, 0.05); L = R * (1 - inner * q) * p.rnd.uniform(0.93, 1.05); th = a * 2 * math.pi / m + j * g + p.rnd.uniform(-0.05, 0.05); w = L * wide; d = Vector((math.cos(th) * math.cos(el), math.sin(th) * math.cos(el), math.sin(el))); s = Vector((-math.sin(th), math.cos(th), 0)); u = s.cross(d) * -1; u = u if u.z > 0 else -u; b = Vector((x, y, z + 0.10 * R * q)); k0 = len(V)
            for t_, ww, up_ in ((0.08, 0.45, 0.0), (0.42, 0.92, 0.02), (0.72, 1.0, 0.07), (0.92, 0.55, 0.14)): c = b + d * L * t_ + u * L * up_; V += [tuple(c - s * w * ww), tuple(c + u * w * thick * ww * 0.35), tuple(c + s * w * ww), tuple(c - u * w * thick * ww * 1.3)]
            V.append(tuple(b + d * L * 1.0 + u * L * (0.16 + point * 0.4)))
            for r_ in range(3): F += [(k0 + r_ * 4 + v, k0 + r_ * 4 + (v + 1) % 4, k0 + r_ * 4 + 4 + (v + 1) % 4, k0 + r_ * 4 + 4 + v) for v in range(4)]; T += [0.55 + 0.45 * min(1, q + 0.25 * r_)] * 4
            F += [(k0 + 12 + v, k0 + 12 + (v + 1) % 4, k0 + 16) for v in range(4)]; T += [2] * 4
    o = p.add('ros', V, F, col, smooth=True); o.data.materials.append(tip); o.data.polygons.foreach_set('material_index', [1 if q == 2 else 0 for q in T]); return p.outward(o)
def succulent(n):      # three small pots
    p = P(n); so = p.paint('#6b5a48', 0.95)
    for x, y, r, h, pc, (c, t), a in ((-0.075, 0.01, 0.042, 0.062, '#d9d3c6', ('#7f9c86', '#b5747a'), dict(R=0.052, k=9, layers=5)), (0.012, -0.022, 0.036, 0.052, '#b8674a', ('#5f7f58', '#8d6a4a'), dict(R=0.042, k=8, layers=4, thick=0.55)), (0.090, 0.016, 0.040, 0.070, '#4b4e50', ('#9bb0a2', '#c9b7a6'), dict(R=0.048, k=11, layers=5, thick=0.22, point=0.2))):
        p.lathe('pot', [[0, 0], [r * 0.80, 0], [r * 0.84, 0.002], [r, h - 0.003], [r * 0.985, h], [r * 0.90, h], [r * 0.88, h * 0.86]], p.paint(pc, 0.7, slot='tile' if x < 0 else None), at=(x, y, 0), n=26, angle=50); p.lathe('so', [[r * 0.89, h * 0.88], [0, h * 0.95]], so, at=(x, y, 0), n=14); rosette(p, x, y, h * 0.96, col=p.paint(c, 0.5), tip=p.paint(t, 0.5), **a)
    p.save('three succulents in small pots', solid=None, at='table')
def succulent_one(n):
    p = P(n); r, h = 0.050, 0.075; p.lathe('pot', [[0, 0], [r * 0.80, 0], [r * 0.84, 0.002], [r, h - 0.003], [r * 0.985, h], [r * 0.90, h], [r * 0.88, h * 0.86]], p.paint('#d9d3c6', 0.6, slot='tile'), n=30, angle=50); p.lathe('so', [[r * 0.89, h * 0.88], [0, h * 0.95]], p.paint('#6b5a48', 0.95), n=14); rosette(p, 0, 0, h * 0.95, 0.066, 11, 6, p.paint('#7f9c86', 0.5), p.paint('#b5747a', 0.5)); p.save('a succulent in a small pot', solid=None, at='table')
def small(p, r, h, c, rough=0.6, shape='cone'):      # a small pot with its soil; -> how high that lies
    prof = dict(cone=[[0, 0], [r * 0.78, 0], [r * 0.82, 0.002], [r, h - 0.003], [r * 0.985, h], [r * 0.90, h], [r * 0.88, h * 0.86]], rim=[[0, 0], [r * 0.66, 0], [r * 0.70, 0.002], [r * 0.90, h * 0.74], [r * 0.98, h * 0.75], [r, h * 0.77], [r, h - 0.002], [r * 0.98, h], [r * 0.86, h], [r * 0.84, h * 0.84]], ball=[[0, 0], [r * 0.55, 0], [r * 0.62, 0.002], [r * 0.93, h * 0.25], [r, h * 0.52], [r * 0.93, h * 0.85], [r * 0.85, h], [r * 0.78, h], [r * 0.80, h * 0.86]])[shape]
    p.lathe('pot', prof, p.paint(c, rough, slot='tile'), n=30, angle=50); z = h * 0.87; p.lathe('so', [[r * 0.86, z], [0, z + h * 0.05]], p.paint('#43342a', 0.95), n=14); return z
def plant_small_a(n): p = P(n); g = Leaves(p); z = small(p, 0.056, 0.100, '#ded9cd', 0.45); vines(p, g, 0.056, z - 0.004, 5, 0.025, 0.055); g.done(); p.save('small pothos in a white pot, 0.2 m', solid=None, at='table')
def plant_small_b(n): p = P(n); g = Leaves(p); z = small(p, 0.050, 0.085, '#3f4244', 0.7); snake_(p, g, 0, 0, z - 0.004, 8, 0.17, 0.028); g.done(); p.save('small snake plant, 0.25 m', solid=None, at='table')
def plant_small_c(n):
    p = P(n); r = p.rnd; g = Leaves(p); z = small(p, 0.056, 0.092, '#b8674a', 0.8, 'rim')
    for i in range(17): a = i * 2.399; q = i / 16; el = 0.35 + 1.0 * q; L = r.uniform(0.15, 0.20) * (1 - 0.2 * q); g.leaf('frond', (0.010 * math.cos(a), 0.010 * math.sin(a), z), (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)), L, L * 0.42, bend=r.uniform(1.0, 1.6), n=4, fold=0.2)
    g.done('#c4e0a0'); p.save('small fern in a clay pot, 0.25 m', solid=None, at='table')
def plant_small_d(n):
    p = P(n); r = p.rnd; g = Leaves(p); z = small(p, 0.050, 0.080, '#8fa39a', 0.4, 'ball'); s_ = p.paint('#8a5a4a', 0.55); S = []
    for i in range(30): a = i * 2.399; q = math.sqrt((i + 0.5) / 30); h = 0.085 * (1.05 - 0.62 * q * q) * r.uniform(0.85, 1.1); b = Vector((0.014 * q * math.cos(a), 0.014 * q * math.sin(a), z)); e = Vector((0.055 * q * math.cos(a), 0.055 * q * math.sin(a), z + h)); S.append((b, e)); w = r.uniform(0.036, 0.050); g.leaf('round', e, (math.cos(a) * (0.35 + q), math.sin(a) * (0.35 + q), 0.55 - 0.7 * q), w, w * 0.92, bend=0.5, n=2, fold=0.22)
    [p.pipe('s', [tuple(b), tuple(e)], 0.0011, s_, 3, res=1) for b, e in S[::2]]; g.done('#b9d8b0'); p.save('small round-leaved plant in a glazed pot, 0.18 m', solid=None, at='table')
def plant_small_e(n): p = P(n); z = small(p, 0.052, 0.082, '#d9b98f', 0.85, 'rim'); rosette(p, 0, 0, z - 0.004, 0.125, 7, 5, p.paint('#6f8f6a', 0.42), p.paint('#9aa56a', 0.5), thick=0.42, up0=0.62, up1=1.42, point=0.05, wide=0.115, inner=0.35); p.save('small aloe in a clay pot, 0.2 m', solid=None, at='table')
def plant_small_f(n):      # a cactus: twelve ribs, a tuft of spines on each step
    p = P(n); r = p.rnd; z = small(p, 0.045, 0.068, '#c9c4b8', 0.75); V, F = [], []; K_, N_ = 24, 11
    for j in range(N_ + 1):
        t = j / N_; h = 0.105 * t; q = 0.034 * math.sin(math.pi * (0.16 + 0.84 * t) ** 0.85) ** 0.62 if t < 1 else 0.002
        for i in range(K_): w = q * (1.07 if i % 2 == 0 else 0.86); a = i * 2 * math.pi / K_; V.append((w * math.cos(a), w * math.sin(a), z - 0.004 + h))
    F = [(j * K_ + i, j * K_ + (i + 1) % K_, (j + 1) * K_ + (i + 1) % K_, (j + 1) * K_ + i) for j in range(N_) for i in range(K_)]; o = p.add('cac', V, F, p.paint('#5d7f56', 0.55), smooth=True); p.outward(o); sp = p.paint('#efe6c9', 0.7); SV, SF = [], []
    for j in range(1, N_, 1):
        for i in range(0, K_, 2):
            c = Vector(V[j * K_ + i]); d = Vector((c.x, c.y, 0.012)).normalized()
            for s in range(3): e = (d + Vector((r.uniform(-0.7, 0.7), r.uniform(-0.7, 0.7), r.uniform(-0.7, 0.7)))).normalized() * 0.009; u = e.cross(Vector((0, 0, 1))).normalized() * 0.0005; k = len(SV); SV += [tuple(c - u), tuple(c + u), tuple(c + e)]; SF.append((k, k + 1, k + 2))
    p.add('spi', SV, SF, p.two(sp)); p.save('small cactus, 0.17 m', solid=None, at='table')
def planter(n):
    p = P(n); g = Leaves(p); w = p.mat('wood_oak', tint='#80593c', slot='wood'); o = p.slab('b', 1.0, 0.26, 0.42, w, r=0.006, n=2, bevel=0.004, along='x'); p.box('so', -0.48, -0.11, 0.415, 0.48, 0.11, 0.4215, p.paint('#35271c', 0.95)); snake_(p, g, -0.33, 0.0, 0.41, 11, 0.55, 0.085); snake_(p, g, 0.30, 0.01, 0.41, 11, 0.50, 0.085); r = p.rnd
    for i in range(46): a = r.uniform(0, 6.28); x, y = r.uniform(-0.16, 0.16), r.uniform(-0.07, 0.07); L = r.uniform(0.07, 0.10); g.leaf('pothos', (x, y, 0.42 + r.uniform(0.02, 0.20)), (math.cos(a) * 0.8, math.sin(a) * 0.8, 0.8), L, L * 0.86, bend=0.9, n=2, fold=0.2)
    g.done(); p.save('long planter with plants 1.0 m', solid='box')
def vase_flowers(n):
    p = P(n); r = p.rnd; g = Leaves(p); p.lathe('v', [[0, 0], [0.040, 0], [0.044, 0.003], [0.050, 0.06], [0.044, 0.15], [0.048, 0.19], [0.0465, 0.19], [0.0425, 0.15], [0.0485, 0.06], [0.042, 0.006], [0, 0.005]], p.glass('#f2f8f5'), n=36, angle=60); p.lathe('w', [[0, 0.0055], [0.0415, 0.0065], [0.0478, 0.06], [0.0425, 0.13], [0, 0.13]], p.glass('#e9f3f0'), n=28); s_ = p.paint('#5f7d42', 0.55); V, Fc = [], []; cols = [p.two(p.paint(c, 0.6)) for c in ('#f3ece2', '#eac9c0', '#d98f86')]
    for i in range(11):
        a = i * 2.399; R = 0.030 + 0.085 * math.sqrt(i / 11); t = Vector((R * math.cos(a), R * math.sin(a), 0.36 - 0.10 * (R / 0.12) ** 2 + r.uniform(-0.02, 0.02))); b = Vector((-0.020 * math.cos(a), -0.020 * math.sin(a), 0.012)); m_ = Vector((0.030 * math.cos(a), 0.030 * math.sin(a), 0.19)); p.pipe('s', [tuple(b), tuple(m_), tuple(t)], 0.0019, s_, 5, res=4); ax = (t - m_).normalized(); u = ax.orthogonal().normalized(); v = ax.cross(u); V, Fc = [], []
        for ring, (k, L, op, w) in enumerate(((5, 0.034, 0.18, 0.030), (6, 0.040, 0.45, 0.036), (7, 0.044, 0.80, 0.038))):
            for j in range(k):
                b_ = j / k * 2 * math.pi + ring * 0.5; rd = u * math.cos(b_) + v * math.sin(b_); sd = ax.cross(rd); o = len(V)
                for q in range(4): tt = (0, 0.42, 0.80, 1.0)[q]; c = t + rd * (L * math.sin(op) * tt * (1 + 0.3 * tt) + 0.004) + ax * (L * math.cos(op) * tt - 0.010 * tt * tt * op); ww = w / 2 * (0.45, 1.05, 1.15, 0.62)[q]; V += [tuple(c - sd * ww - rd * 0.004), tuple(c + rd * 0.004), tuple(c + sd * ww - rd * 0.004)]
                Fc += [(o + q * 3 + m__, o + q * 3 + m__ + 1, o + q * 3 + m__ + 4, o + q * 3 + m__ + 3) for q in range(3) for m__ in (0, 1)]
        p.add('fl', V, Fc, cols[i % 3], smooth=True); [g.leaf('round', m_.lerp(t, 0.3 + 0.25 * j), (math.cos(a + 2 * j), math.sin(a + 2 * j), 0.35), 0.075, 0.045, bend=0.7, n=2, fold=0.2) for j in range(2)]
    g.done(); p.save('glass vase of flowers', solid=None, at='table')
def pot_empty(n, x=0): p = P(n); pot_round(p, 0.10, 0.16); p.save('pot with soil', solid=None, at='table')
globals()['pot'] = lambda n: pot_empty(n)

POTS = dict(wood='B07JM6HFW3')
NAMES = ['plant_big', 'plant_rubber', 'plant_monstera', 'plant_snake', 'plant_olive', 'plant_ficus', 'plant_palm', 'plant_hang', 'plant_trail', 'herbs', 'planter', 'vase_flowers', 'pot']
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        try: globals()[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
