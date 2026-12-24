# The cabinet at the corner of Central Way and Lake Street, wrapped in old gray pictures of the town with its cinema in the forties. The scenes are our own and never were: on the wide side the cinema from straight ahead on a rainy evening, a round ticket booth, people with umbrellas in line, all of it once more in the wet street;
# on the narrow side the wall behind it, a fire escape, washing on a line, the stage door under its lamp. Nothing in them follows the photograph on the real cabinet; house, name and program are made up, set up in meters and seen through a camera of our own (Old)
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import __main__ as MAIN      # (paint.py: where the lettering faces lie)
PARTS, PX = {'front': (1.05, 1.27), 'side': (0.60, 1.27)}, 380


def hull(P):      # the outline round some dots
    P = sorted(set((round(x, 2), round(y, 2)) for x, y in P))
    if len(P) < 3: return P
    def half(Q):
        R = []
        for p in Q:
            while len(R) > 1 and (R[-1][0] - R[-2][0]) * (p[1] - R[-2][1]) - (R[-1][1] - R[-2][1]) * (p[0] - R[-2][0]) <= 0: R.pop()
            R.append(p)
        return R[:-1]
    return half(P) + half(P[::-1])
mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))


class Old:      # an old photograph that never was: a scene set up in meters (x to the right, y up, z away from the camera) and drawn in grays, 0 black to 255. eye: how high the camera stands, f: how long its lens, hor: how high the horizon lies in the picture
    def __init__(o, w, h, px, seed, eye=1.7, f=1.27, hor=0.7, cx=None, pale=232, haze=200.0, sun=(1.1, 0.35)):
        o.w, o.h, o.k = w, h, px * 3; o.W, o.H = round(w * px) * 3, round(h * px) * 3; o.eye, o.f, o.hor, o.cx, o.pale, o.haze, o.sun = eye, f, hor, w / 2 if cx is None else cx, pale, haze, sun; o.r = random.Random(seed); o.g = np.random.default_rng(seed); o.a = np.full((o.H, o.W), 200.0, 'f4')
    def at(o, p): x, y, z = p; z = max(z, 0.35); return (o.cx + o.f * x / z) * o.k, o.H - (o.hor + o.f * (y - o.eye) / z) * o.k
    def far(o, g, z): return g + (o.pale - g) * (1 - math.exp(-max(0, z) / o.haze))
    def soft(o, mx, my, box=None): x0, y0, x1, y1 = box or (0, 0, o.W, o.H); w, h = (x1 - x0) / o.k, (y1 - y0) / o.k; q = max(2, int(w / mx) + 2), max(2, int(h / my) + 2); return np.asarray(Image.fromarray(o.g.random((q[1], q[0])).astype('f4')).resize((x1 - x0, y1 - y0), Image.Resampling.BICUBIC))
    def put(o, D, g, much=1.0, blur=0, line=0, round_=0, vol=0.0, tex=0.0):      # an area by its corners in dots; vol: darker on the side away from the light, tex: how uneven it is
        xs, ys = [q[0] for q in D], [q[1] for q in D]; e = 3 + blur * 3 + line; x0, y0, x1, y1 = max(0, int(min(xs) - e)), max(0, int(min(ys) - e)), min(o.W, int(max(xs) + e) + 1), min(o.H, int(max(ys) + e) + 1)
        if x1 <= x0 or y1 <= y0: return o
        m = Image.new('L', (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(m); P = [(x - x0, y - y0) for x, y in D]
        if line: d.line(P, fill=255, width=max(1, round(line)), joint='curve')
        elif len(P) > 2: d.polygon(P, fill=255)
        if blur: m = m.filter(ImageFilter.GaussianBlur(blur))
        a = np.asarray(m).astype('f4') / 255; c = np.full(a.shape, float(g), 'f4')
        if vol: s = max(2, int(min(x1 - x0, y1 - y0) * 0.16)); b = np.asarray(m.filter(ImageFilter.GaussianBlur(s * 0.8))).astype('f4') / 255; k = np.roll(b, (s // 2, -s if o.sun[0] > 0 else s), (0, 1)); c = c * (1 - vol * np.clip(1.15 - k, 0, 1)) + 26 * vol * np.clip(k - 0.75, 0, 1)
        if tex: c = c * (1 + tex * (o.soft(0.05, 0.05, (x0, y0, x1, y1)) - 0.5) + tex * 0.8 * (o.soft(0.012, 0.012, (x0, y0, x1, y1)) - 0.5))
        a = a * much; R = o.a[y0:y1, x0:x1]; R += (c - R) * a; return o
    depth = staticmethod(lambda P: sum(p[2] for p in P) / len(P))
    def poly(o, P, g, much=1.0, blur=0, **k): return o.put([o.at(p) for p in P], o.far(g, o.depth(P)), much, blur, **k)
    def lump(o, P, g, much=1.0, blur=0, **k): return o.put(hull([o.at(p) for p in P]), o.far(g, o.depth(P)), much, blur, **k)
    def line(o, P, wide, g, much=1.0): z = o.depth(P); return o.put([o.at(p) for p in P], o.far(g, z), much, 0, line=max(1.0, wide * o.f / max(0.5, z) * o.k))
    def disk(o, c, r, g, ry=None, **k): x, y = o.at(c); q = o.f / max(0.4, c[2]) * o.k; ry = r if ry is None else ry; return o.put([(x + r * q * math.cos(t), y + ry * q * math.sin(t)) for t in (i * 0.3142 for i in range(20))], o.far(g, c[2]), **k)
    def limb(o, P, r, g, **k):      # a stalk, an arm, a leg: how thick at each point
        for (a, b), (u, v) in zip(zip(P, P[1:]), zip(r, r[1:])): D = []; [D.append((o.at(c)[0] + s * o.f / c[2] * o.k * math.cos(t), o.at(c)[1] + s * o.f / c[2] * o.k * math.sin(t))) for c, s in ((a, u), (b, v)) for t in (i * 0.7854 for i in range(8))]; o.put(hull(D), o.far(g, (a[2] + b[2]) / 2), **k)
        return o
    def shade(o, D, much=0.5, blur=2.0):      # darker, as it is
        xs, ys = [q[0] for q in D], [q[1] for q in D]; e = 3 + blur * 3; x0, y0, x1, y1 = max(0, int(min(xs) - e)), max(0, int(min(ys) - e)), min(o.W, int(max(xs) + e) + 1), min(o.H, int(max(ys) + e) + 1)
        if x1 > x0 and y1 > y0 and len(D) > 2: m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in D], fill=255); o.a[y0:y1, x0:x1] *= 1 - np.asarray(m.filter(ImageFilter.GaussianBlur(blur)) if blur else m).astype('f4') / 255 * much
        return o
    def shadow(o, P, much=0.5, blur=2.0, y0=0.0): S = [(x - o.sun[0] * (y - y0), y0, z + o.sun[1] * (y - y0)) for x, y, z in P]; return o.shade(hull([o.at(p) for p in S]), much * 1.12 * math.exp(-o.depth(P) / o.haze), blur)
    def words(o, text, face, Q, g, much=1.0, bold=0):      # letters on a surface: Q its corners lower left, lower right, upper right, upper left
        F = ImageFont.truetype(str(MAIN.TYPE / (face + '.ttf')), 110); b = F.getbbox(text); w, h = b[2] - b[0] + 12, b[3] - b[1] + 12; t = Image.new('L', (w, h), 0); ImageDraw.Draw(t).text((6 - b[0], 6 - b[1]), text, font=F, fill=255, stroke_width=bold, stroke_fill=255); D = [o.at(q) for q in Q]; x0, y0, x1, y1 = max(0, int(min(d[0] for d in D)) - 2), max(0, int(min(d[1] for d in D)) - 2), min(o.W, int(max(d[0] for d in D)) + 3), min(o.H, int(max(d[1] for d in D)) + 3)
        if x1 <= x0 or y1 <= y0: return o
        A, B = [], []
        for (x, y), (u, v) in zip([(x - x0, y - y0) for x, y in D], ((0, h), (w, h), (w, 0), (0, 0))): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
        k = max(1, int(max(h / max(1, max(d[1] for d in D) - min(d[1] for d in D)), 1) / 2)); t = t.filter(ImageFilter.BoxBlur(k * 0.6)); m = np.asarray(t.transform((x1 - x0, y1 - y0), Image.Transform.PERSPECTIVE, tuple(np.linalg.solve(np.array(A, 'f8'), np.array(B, 'f8'))), Image.Resampling.BILINEAR)).astype('f4') / 255 * much; R = o.a[y0:y1, x0:x1]; R += (o.far(g, o.depth(Q)) - R) * m; return o
    # the ground, dot by dot where it lies: f(x, z, uneven) gives its tone; uneven(size, seed): a patchy field in meters
    def ground(o, f, z1=1e9):
        y = (np.arange(o.H, 0, -1) - 0.5) / o.k; j = np.nonzero(o.hor - y > o.f * o.eye / min(z1, 4000.0))[0]; z = (o.f * o.eye / (o.hor - y[j]))[:, None]; x = ((np.arange(o.W) + 0.5) / o.k - o.cx)[None] * z / o.f; tile = {}
        def uneven(size, seed, long=1.0):      # (long: how much longer along z than across)
            q = tile.setdefault(seed, np.random.default_rng(seed + 50).random((256, 256)).astype('f4')); u, v = x / size + 1000.3, z / size / long + 500.7; i, k = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - k; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); t = (q[k % 256, i % 256] * (1 - a) + q[k % 256, (i + 1) % 256] * a) * (1 - b) + (q[(k + 1) % 256, i % 256] * (1 - a) + q[(k + 1) % 256, (i + 1) % 256] * a) * b; near = np.clip(size * o.f / z * o.k / 2.2, 0, 1); return 0.5 + (t - 0.5) * near      # (what is finer than a dot is even)
        g = f(x, z, uneven); o.a[j] = g + (o.pale - g) * (1 - np.exp(-z / o.haze)); return o
    # a house: its ground from (x0, z0) to (x1, z1); g: tone of its lit front, shade: of the sides that lie in the shade
    def boards(o, A, B, y0, y1, g, step=0.24, much=0.35): z = (A[1] + B[1]) / 2; n = int((y1 - y0) / step); every = max(1, round(1.6 / max(0.05, step * o.f / z * o.k))); [o.put([o.at((A[0], y0 + i * step, A[1])), o.at((B[0], y0 + i * step, B[1]))], o.far(g, z), much, line=1.4) for i in range(1, n, every)]; return o
    def wall(o, A, B, y0, y1, g, **k): return o.poly([(A[0], y0, A[1]), (B[0], y0, B[1]), (B[0], y1, B[1]), (A[0], y1, A[1])], g, **k)
    def on(o, A, B): l = math.hypot(B[0] - A[0], B[1] - A[1]); return lambda s, y, q=0.0: (A[0] + (B[0] - A[0]) * s / l + (B[1] - A[1]) / l * q, y, A[1] + (B[1] - A[1]) * s / l - (B[0] - A[0]) / l * q)      # a point on a wall: s along it, y up, q out from it
    def quad(o, R, s0, s1, y0, y1, g, q=0.0, **k): return o.poly([R(s0, y0, q), R(s1, y0, q), R(s1, y1, q), R(s0, y1, q)], g, **k)
    def pane(o, R, s0, s1, y0, y1, g=46, frame=200, n=1, q=0.0): e = 0.11; o.quad(R, s0 - e, s1 + e, y0 - e, y1 + e, frame, q); o.quad(R, s0, s1, y0, y1, g + o.r.uniform(-10, 14), q); k = (s1 - s0) * 0.3; o.poly([R(s0 + k, y0, q), R(s0 + 2 * k, y0, q), R(s0 + 2.6 * k, y1, q), R(s0 + 1.7 * k, y1, q)], g + 46, 0.35, 1); [o.line([R(s0 + (s1 - s0) * i / n, y0, q), R(s0 + (s1 - s0) * i / n, y1, q)], 0.07, frame - 16) for i in range(1, n)]; o.line([R(s0, (y0 + y1) / 2, q), R(s1, (y0 + y1) / 2, q)], 0.06, frame - 16); return o
    def shingles(o, P, g, rows=9): o.poly(P, g, tex=0.22); [o.put([o.at(mix(P[0], P[3], t)), o.at(mix(P[1], P[2], t))], o.far(g * 0.72, o.depth(P)), 0.45, line=1.5) for t in (i / rows for i in range(1, rows))]; return o      # a roof: lower left, lower right, upper right, upper left
    # somebody: x, z where he stands; turn: which way he goes (1 right, -1 left, 0 to us or away); step: how far the legs are apart
    def man(o, x, z, h=1.74, g=52, coat=0, step=0.16, turn=0, hat=1, skirt=0, arm=0.0, face=150, cast=1, y0=0.0):
        k = h / 1.74; P = lambda a, y, b=0.0: (x + a * k, y0 + y * k, z + b * k); L = [P(-0.20, 0), P(0.22, 0), P(0.24, 1.40), P(-0.24, 1.40), P(0, 1.78)]; cast and o.shadow(L, 0.55, 1.6, y0)
        if skirt: [o.limb([P(m * 0.07, 0.05), P(m * 0.06, 0.5)], (0.035, 0.05), 120) for m in (-1, 1)]; o.lump([P(-0.25, 0.32), P(0.25, 0.32), P(0.14, 1.0), P(-0.14, 1.0)], g, vol=0.35)
        else: [o.limb([P(m * 0.06, 0.88), P(m * step * 0.6 + 0.02 * turn, 0.47), P(m * step - (0.05 if m * turn < 0 else 0) * turn, 0.05), P(m * step + 0.13 * turn, 0.03)], (0.095, 0.07, 0.05, 0.04), g - 8, vol=0.3) for m in (-1, 1)]
        o.lump([P(-0.17, 0.55 if coat else 0.80), P(0.18, 0.55 if coat else 0.80), P(0.17, 1.05), P(0.21, 1.36), P(0.10, 1.47), P(-0.10, 1.47), P(-0.21, 1.36), P(-0.16, 1.05)], g + 14, vol=0.4); [o.limb([P(m * 0.19, 1.36), P(m * (0.27 - 0.05 * abs(turn)) + turn * arm * 0.3 * m, 1.10), P(m * 0.22 + turn * (0.12 + arm * 0.2) * (1 if m > 0 else -0.4), 0.88 + arm * 0.3)], (0.062, 0.052, 0.04), g + 8, vol=0.3) for m in (-1, 1)]; o.disk(P(0.02 * turn, 1.59), 0.092 * k, face, 0.115 * k, vol=0.45)
        if hat == 1: o.lump([P(-0.095, 1.65), P(0.095, 1.65), P(0.080, 1.755), P(-0.075, 1.765)], g - 6); o.line([P(-0.15 + 0.03 * turn, 1.655), P(0.15 + 0.03 * turn, 1.655)], 0.028, g - 10)
        elif hat == 2: o.lump([P(-0.115, 1.655), P(0.105 + 0.05 * turn, 1.645), P(0.09, 1.715), P(-0.07, 1.735)], g - 4)
        elif hat == 3: o.lump([P(-0.10, 1.66), P(0.10, 1.66), P(0.07, 1.76), P(-0.07, 1.76)], 206); o.lump([P(0.21 * math.cos(t), 1.655 + 0.035 * math.sin(t)) for t in (i * 0.6 for i in range(11))], 216)
        else: o.lump([P(-0.105, 1.60), P(0.105, 1.62), P(0.075, 1.72), P(-0.08, 1.72)], g - 6)
        return o
    def wheel(o, c, r, turn, g=40, spokes=10, wide=0.06): u, v = math.sin(turn), math.cos(turn); R = lambda t, q=1.0: (c[0] + u * r * q * math.cos(t), c[1] + r * q * math.sin(t), c[2] + v * r * q * math.cos(t)); o.put([o.at(R(i * 0.2618)) for i in range(25)], o.far(g, c[2]), line=max(1.2, wide * o.f / c[2] * o.k)); [o.put([o.at(c), o.at(R(i * 6.2832 / spokes))], o.far(g, c[2]), 0.9, line=max(1.0, wide * 0.45 * o.f / c[2] * o.k)) for i in range(spokes)]; return o.disk(c, r * 0.16, g)
    def done(o, blur=1.7, grain=5.0, black=12, white=244, gamma=1.0, tint=(0.985, 0.996, 1.0), dust=8, edge=0.0):      # the lens, the film, the printer
        im = Image.fromarray(np.clip(o.a, 0, 255).astype('u1')); a = np.asarray(im.filter(ImageFilter.GaussianBlur(blur))).astype('f4'); glow = np.asarray(im.filter(ImageFilter.GaussianBlur(15))).astype('f4'); a = a + (glow - a) * 0.12; a = a * (1 + 0.06 * (o.soft(0.25, 0.25) - 0.5) + 0.05 * (o.soft(0.018, 0.018) - 0.5)); g = o.g.normal(0, 1, (o.H // 3, o.W // 3)).astype('f4').repeat(3, 0).repeat(3, 1); a = a + grain * g * (0.4 + 0.6 * np.clip(1 - np.abs(a - 120) / 130, 0, 1))
        if edge: y, x = np.mgrid[-1:1:o.H * 1j, -1:1:o.W * 1j]; a = a * (1 - edge * np.clip(x * x + y * y - 0.7, 0, 1))
        a = black + (white - black) * (np.clip(a, 0, 255) / 255) ** gamma; im = Image.fromarray(np.clip(a, 0, 255).astype('u1')); d = ImageDraw.Draw(im)
        for _ in range(dust): x, y, r = o.r.uniform(0, o.W), o.r.uniform(0, o.H), o.r.uniform(0.5, 1.3); d.ellipse((x - r, y - r, x + r, y + r), fill=int(o.r.choice((240, 225, 90))))
        return Image.fromarray(np.clip(np.asarray(im).astype('f4')[..., None] * np.array(tint, 'f4'), 0, 255).astype('u1'))
    # a block in a measure of its own: T(l, y, w) puts a point of it into the scene; its sides are as bright as the light falls on them
    def block(o, T, l0, l1, y0, y1, w0, w1, g, no='', **k):
        q = lambda v: v / (np.linalg.norm(v) + 1e-9); s = q(np.array((o.sun[0], 1.0, -o.sun[1]))); m = np.array(T((l0 + l1) / 2, (y0 + y1) / 2, (w0 + w1) / 2)); F = {}
        for n, P in (('b', ((l0, y0, w0), (l1, y0, w0), (l1, y1, w0), (l0, y1, w0))), ('B', ((l0, y0, w1), (l1, y0, w1), (l1, y1, w1), (l0, y1, w1))), ('e', ((l0, y0, w0), (l0, y0, w1), (l0, y1, w1), (l0, y1, w0))), ('E', ((l1, y0, w0), (l1, y0, w1), (l1, y1, w1), (l1, y1, w0))), ('t', ((l0, y1, w0), (l1, y1, w0), (l1, y1, w1), (l0, y1, w1)))):
            if n in no: continue
            Q = [T(*p) for p in P]; A = np.array(Q); c = A.mean(0); v = q(np.cross(A[1] - A[0], A[2] - A[0])); v = v if v @ (c - m) > 0 else -v
            if v @ (np.array((0.0, o.eye, 0.0)) - c) > 0: F[n] = (Q, g * (0.42 + 0.72 * max(0.0, float(v @ s))), c[2])
        for n, (Q, t, z) in sorted(F.items(), key=lambda f: -f[1][2]): o.poly(Q, t, **k)
        return o
    frame = staticmethod(lambda x, z, deg: (lambda c, s: lambda l, y, w=0.0: (x + l * s + w * c, y, z + l * c - w * s))(math.cos(math.radians(deg)), math.sin(math.radians(deg))))      # deg: where its nose looks, from straight away from us to the right
    def horse(o, T, g=62, walk=1):
        o.shadow([T(l, y, w) for l, y in ((-1.0, 0), (0.8, 0), (-0.95, 1.5), (0.8, 1.5), (1.4, 1.9)) for w in (-0.25, 0.25)], 0.55, 2); a = 0.16 * walk
        def legs(w, t): o.limb([T(0.58, 1.02, w), T(0.62 + a, 0.56, w), T(0.52 + 1.5 * a, 0.09, w)], (0.12, 0.062, 0.052), t, vol=0.3); o.limb([T(-0.66, 1.08, w), T(-0.78 - a, 0.60, w), T(-0.66 - 1.6 * a, 0.09, w)], (0.17, 0.070, 0.052), t, vol=0.3)
        far = max((-0.17, 0.17), key=lambda w: math.hypot(T(0, 1, w)[0], T(0, 1, w)[2])); legs(far, g * 0.72); o.limb([T(-0.98, 1.32), T(-1.14, 0.98), T(-1.12, 0.60)], (0.06, 0.075, 0.03), g * 0.45); o.limb([T(-0.72, 1.24), T(-0.05, 1.17), T(0.62, 1.25)], (0.31, 0.32, 0.29), g, vol=0.45); a = -a; legs(-far, g); o.limb([T(0.70, 1.36), T(1.06, 1.84)], (0.23, 0.135), g, vol=0.4); o.limb([T(1.02, 1.88), T(1.42, 1.54)], (0.13, 0.078), g * 1.04, vol=0.4); [o.limb([T(1.00, 1.96, w), T(1.02, 2.10, w)], (0.035, 0.012), g * 0.8) for w in (-0.06, 0.06)]; o.limb([T(0.62, 1.66), T(0.94, 2.02)], (0.055, 0.045), g * 0.45); return o
    def wagon(o, T, g=112, load=150):
        o.shadow([T(l, y, w) for l in (-4.5, -1.6) for y in (0.0, 1.5) for w in (-0.9, 0.9)], 0.55, 2); deg = math.atan2(T(1, 0)[0] - T(0, 0)[0], T(1, 0)[2] - T(0, 0)[2]); near = min((-0.88, 0.88), key=lambda w: math.hypot(T(-3, 0, w)[0], T(-3, 0, w)[2])); [o.wheel(T(l, r, -near), r, deg, 34) for l, r in ((-3.9, 0.56), (-2.1, 0.46))]; o.block(T, -4.5, -1.6, 0.62, 1.08, -0.72, 0.72, g); [o.limb([T(l, 1.22 + 0.06 * (i % 2), w - 0.22), T(l, 1.22, w + 0.22)], (0.19, 0.19), load + 22 * (i % 3 - 1), vol=0.4) for i, (l, w) in enumerate(((-4.1, -0.3), (-4.1, 0.3), (-3.5, -0.3), (-3.5, 0.32), (-2.9, -0.3), (-2.9, 0.3)))]; o.limb([T(-3.4, 1.52, -0.1), T(-3.4, 1.50, 0.3)], (0.19, 0.19), load + 16, vol=0.4); [o.wheel(T(l, r, near), r, deg, 30) for l, r in ((-3.9, 0.56), (-2.1, 0.46))]
        [o.line([T(-1.7, 0.72, w), T(0.5, 1.02, w * 0.55)], 0.055, 50) for w in (-0.6, 0.6)]; o.limb([T(-1.95, 1.18), T(-1.95, 1.72)], (0.19, 0.17), 46, vol=0.4); o.limb([T(-1.90, 1.20), T(-1.50, 1.16), T(-1.45, 0.80)], (0.10, 0.08, 0.06), 40); o.limb([T(-1.93, 1.62), T(-1.55, 1.35)], (0.065, 0.05), 52); o.disk(T(-1.93, 1.93), 0.105, 150, 0.12); o.lump([T(-1.93 + a, y, b) for a, b in ((-0.19, 0), (0.19, 0), (0, -0.19), (0, 0.19)) for y in (1.98, 2.0)] + [T(-1.93, 2.12)], 40); o.line([T(-1.5, 1.32, 0.1), T(1.0, 1.55, 0.12)], 0.02, 30); return o
    def truck(o, T, g=96, word='ICE'):
        o.shadow([T(l, y, w) for l in (-2.4, 2.2) for y in (0.0, 2.1) for w in (-0.95, 0.95)], 0.6, 2); deg = math.atan2(T(1, 0)[0] - T(0, 0)[0], T(1, 0)[2] - T(0, 0)[2]); near = min((-1, 1), key=lambda w: math.hypot(T(0, 0, w)[0], T(0, 0, w)[2])); [o.wheel(T(l, 0.42, -near * 0.80), 0.42, deg, 26, 8, 0.10) for l in (-1.55, 1.65)]; o.block(T, -2.45, 0.35, 0.72, 2.25, -0.92, 0.92, 176); o.block(T, 0.35, 1.25, 0.62, 1.12, -0.78, 0.78, g); o.block(T, 1.25, 2.20, 0.70, 1.28, -0.40, 0.40, g); o.block(T, 0.30, 1.42, 2.00, 2.12, -0.86, 0.86, 70); [o.line([T(1.30, 1.10, w), T(1.36, 2.02, w)], 0.05, 40) for w in (-0.76, 0.76)]; o.poly([T(1.32, 1.18, -0.70), T(1.32, 1.18, 0.70), T(1.36, 1.95, 0.70), T(1.36, 1.95, -0.70)], 118, 0.8); o.disk(T(0.8, 1.62, 0.25), 0.11, 142, 0.13); o.limb([T(0.75, 1.15, 0.25), T(0.75, 1.48, 0.25)], (0.18, 0.17), 60)
        [o.limb([T(2.20, 0.62, w), T(1.95, 0.92, w), T(1.45, 0.92, w), T(1.10, 0.60, w)], (0.045, 0.05, 0.05, 0.045), 44) for w in (-0.80, 0.80)]; o.poly([T(2.21, 0.70, -0.34), T(2.21, 0.70, 0.34), T(2.21, 1.24, 0.34), T(2.21, 1.24, -0.34)], 58); o.line([T(2.22, 0.70, -0.34), T(2.22, 1.24, -0.34), T(2.22, 1.24, 0.34), T(2.22, 0.70, 0.34)], 0.05, 200); [o.disk(T(2.26, 1.02, w), 0.13, 214, vol=0.3) for w in (-0.56, 0.56)]; [o.wheel(T(l, 0.42, near * 0.82), 0.42, deg, 22, 8, 0.10) for l in (-1.55, 1.65)]; E = [T(-2.0, 1.2, near * 0.93), T(-0.1, 1.2, near * 0.93), T(-0.1, 1.85, near * 0.93), T(-2.0, 1.85, near * 0.93)]; E = E if E[0][0] < E[1][0] else [E[1], E[0], E[3], E[2]]; o.words(word, 'slab', E, 40); return o


def steel(p, flap=None, louvers=None):      # what is real on the cabinet and goes right through the picture: the seams of a little locked flap, slits for air, scratches
    if flap: x0, y0, x1, y1 = flap; [p.line([(x0 - e, y0 - e), (x1 + e, y0 - e), (x1 + e, y1 + e), (x0 - e, y1 + e), (x0 - e, y0 - e)], w, c, much=k) for e, w, c, k in ((0.004, 0.006, '#ffffff', 0.5), (0, 0.0045, '#3a3d41', 0.85))]; p.line([(x1 + 0.007, y0 - 0.004), (x1 + 0.007, y1 + 0.004)], 0.007, '#4a4d52', much=0.8); p.disk(x0 + 0.045, (y0 + y1) / 2 - 0.01, 0.0115, '#5d6166'); p.disk(x0 + 0.044, (y0 + y1) / 2 - 0.009, 0.0085, '#c9cdd0'); p.line([(x0 + 0.045, (y0 + y1) / 2 - 0.016), (x0 + 0.045, (y0 + y1) / 2 - 0.004)], 0.003, '#24272a')
    if louvers:
        x0, y0, cols, n, w, gap, step = louvers
        for i in range(cols):
            for j in range(n): x, y = x0 + i * (w + gap), y0 + j * step; p.line([(x + 0.004, y - 0.004), (x + w - 0.004, y - 0.004)], 0.013, '#3a3d41', much=0.28); p.line([(x, y), (x + w, y)], 0.0075, '#3a3d42', much=0.90); p.line([(x, y + 0.0095), (x + w, y + 0.0095)], 0.011, '#eceeee', much=0.60)
    r = random.Random(3)
    for _ in range(6): x, y, a, l = r.uniform(0.05, p.w - 0.05), r.uniform(0.1, p.h - 0.1), r.uniform(0, 3.1), r.uniform(0.01, 0.045); p.line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], 0.0016, r.choice(('#6a6d71', '#e6e7e7')), much=0.45)


def glow(o, x, y, rx, ry, k): yy, xx = np.mgrid[0:o.H, 0:o.W].astype('f4'); o.a *= 1 + k * np.exp(-(((xx / o.k - x) / rx) ** 2 + (((o.H - yy) / o.k - y) / ry) ** 2)); return o      # brighter all round a lamp (in meters of the picture)
def umbrella(o, x, y, z, r=0.56, g=34, tilt=0.0, stick=0.028):
    P = lambda a, b: (x + (a * math.cos(tilt) - b * math.sin(tilt)) * r, y + (a * math.sin(tilt) + b * math.cos(tilt)) * r, z); E = [P(math.cos(t), 0.52 * math.sin(t)) for t in (i * math.pi / 12 for i in range(13))]; low = [P(-1 + 2 * (i + s) / 6, (0, 0.06, 0.09, 0.06)[int(s * 4)]) for i in range(6) for s in (0, 0.25, 0.5, 0.75)] + [P(1, 0)]
    o.poly(E + low, g, vol=0.35); o.line([P(0, 0.52), P(0, 0.66)], 0.03, g); o.line([P(0, 0.05), P(0.02, -1.25)], stick, g * 0.8); [o.line([P(0, 0.52), P(a * 0.62, 0.36), P(a, 0.02)], 0.014, g + 30, 0.7) for a in (-0.66, -0.33, 0.0, 0.33, 0.66)]; return o


def front(p):      # the cinema from the other side of the street, in the rain
    o = Old(p.w, p.h, PX, 17, eye=1.65, f=1.11, hor=0.455, cx=0.525, pale=206, haze=900.0, sun=(0.5, 0.2)); o.a[:] = 188 + 26 * (0.6 * o.soft(0.5, 0.2) + 0.4 * o.soft(0.15, 0.08) - 0.5)
    # neighbors, dark at both edges; the front in steps, upright flutes, two round windows
    o.poly([(-14, 0, 17.4), (-7.5, 0, 17.4), (-7.5, 7.6, 17.4), (-14, 7.6, 17.4)], 92, tex=0.15); o.poly([(7.5, 0, 17.4), (14, 0, 17.4), (14, 6.2, 17.4), (7.5, 6.2, 17.4)], 84, tex=0.15); [o.poly([(x, 3.9, 17.38), (x + 0.9, 3.9, 17.38), (x + 0.9, 5.6, 17.38), (x, 5.6, 17.38)], 44) for x in (-8.7, 7.75)]
    o.poly([(-7.5, 0, 17), (7.5, 0, 17), (7.5, 8.6, 17), (5.6, 8.6, 17), (5.6, 9.8, 17), (3.6, 9.8, 17), (3.6, 10.9, 17), (-3.6, 10.9, 17), (-3.6, 9.8, 17), (-5.6, 9.8, 17), (-5.6, 8.6, 17), (-7.5, 8.6, 17)], 158, tex=0.16); [o.line([(a, h, 17), (b, h, 17)], 0.16, 204) for a, b, h in ((-7.5, -5.6, 8.6), (-5.6, -3.6, 9.8), (-3.6, 3.6, 10.9), (3.6, 5.6, 9.8), (5.6, 7.5, 8.6))]; [(o.line([(m * x, 5.5, 16.99), (m * x, 7.75, 16.99)], 0.15, 100), o.line([(m * x + 0.13, 5.5, 16.98), (m * x + 0.13, 7.75, 16.98)], 0.09, 200)) for m in (-1, 1) for x in (1.7, 2.35, 3.0, 3.65, 4.3, 4.95, 5.6, 6.25, 6.9)]
    for m in (-1, 1): o.disk((m * 3.55, 8.75, 16.98), 0.78, 206); o.disk((m * 3.55, 8.75, 16.97), 0.64, 58); [o.line([(m * 3.55 - 0.64 * c, 8.75 - 0.64 * s, 16.96), (m * 3.55 + 0.64 * c, 8.75 + 0.64 * s, 16.96)], 0.06, 190) for c, s in ((1, 0), (0, 1))]
    for _ in range(60): x, h, l = o.r.uniform(-7.3, 7.3), o.r.uniform(5.0, 8.6), o.r.uniform(0.4, 2.2); o.line([(x, h, 16.95), (x + 0.02, h - l, 16.95)], o.r.uniform(0.03, 0.12), 104, o.r.uniform(0.08, 0.26))      # where the rain runs down the plaster
    # the fin with its letters, one under the other, and lamps along its edges
    o.poly([(-0.95, 5.2, 16.2), (0.95, 5.2, 16.2), (0.95, 13.2, 16.2), (0.55, 13.9, 16.2), (-0.55, 13.9, 16.2), (-0.95, 13.2, 16.2)], 60); o.poly([(-0.74, 5.4, 16.18), (0.74, 5.4, 16.18), (0.74, 13.1, 16.18), (-0.74, 13.1, 16.18)], 92); [o.words(c, 'bebas', [(-0.44, h, 16.1), (0.44, h, 16.1), (0.44, h + 1.10, 16.1), (-0.44, h + 1.10, 16.1)], 250) for c, h in zip('ALDER', (11.78, 10.42, 9.06, 7.70, 6.34))]; [o.disk((m * 0.86, 5.5 + 0.40 * i, 16.1), 0.062, 255) for m in (-1, 1) for i in range(20)]
    # below the marquee: a bright hall, doors with round panes, frames with pictures
    o.poly([(-5.4, 0.15, 17), (5.4, 0.15, 17), (5.4, 3.7, 17), (-5.4, 3.7, 17)], 226); o.poly([(-5.4, 0.15, 17), (5.4, 0.15, 17), (4.3, 0.15, 20.5), (-4.3, 0.15, 20.5)], 150); o.poly([(-4.4, 0.15, 20.5), (4.4, 0.15, 20.5), (4.4, 3.6, 20.5), (-4.4, 3.6, 20.5)], 236)
    for x in (-3.9, -2.95, 2.0, 2.95): o.poly([(x, 0.15, 20.4), (x + 0.90, 0.15, 20.4), (x + 0.90, 2.5, 20.4), (x, 2.5, 20.4)], 118); o.disk((x + 0.45, 1.75, 20.35), 0.24, 244); o.line([(x + 0.12, 0.9, 20.3), (x + 0.12, 1.3, 20.3)], 0.05, 230)
    for m in (-1, 1): x = m * 6.35; o.poly([(x - 0.72, 0.75, 16.95), (x + 0.72, 0.75, 16.95), (x + 0.72, 3.0, 16.95), (x - 0.72, 3.0, 16.95)], 58); o.poly([(x - 0.60, 0.87, 16.93), (x + 0.60, 0.87, 16.93), (x + 0.60, 2.88, 16.93), (x - 0.60, 2.88, 16.93)], 214)
    x = -6.35; o.lump([(x - 0.42, 0.95, 16.9), (x + 0.30, 0.95, 16.9), (x + 0.22, 1.62, 16.9), (x - 0.25, 1.72, 16.9)], 70); o.disk((x - 0.02, 1.98, 16.9), 0.27, 128, 0.32, vol=0.5); o.poly([(x - 0.35, 2.18, 16.88), (x + 0.32, 2.14, 16.88), (x + 0.20, 2.42, 16.88), (x + 0.02, 2.24, 16.88), (x - 0.16, 2.46, 16.88)], 40); o.words('OTTER KING', 'oswald_500', [(x - 0.52, 2.54, 16.87), (x + 0.52, 2.54, 16.87), (x + 0.52, 2.80, 16.87), (x - 0.52, 2.80, 16.87)], 40)
    x = 6.35; o.disk((x, 2.1, 16.9), 0.42, 168); [o.limb([(x - 0.45 + i * 0.3, 0.95, 16.9), (x - 0.40 + i * 0.3, 1.45 + 0.12 * (i % 2), 16.9)], (0.10, 0.07), 60 + 30 * (i % 2)) for i in range(4)]; o.words('SOON', 'anton', [(x - 0.4, 1.95, 16.87), (x + 0.4, 1.95, 16.87), (x + 0.4, 2.3, 16.87), (x - 0.4, 2.3, 16.87)], 40)
    # the pavement, wet
    keep = o.a.copy(); o.ground(lambda x, z, u: 172 + 40 * (u(0.9, 1, 0.5) - 0.5) + 24 * (u(0.12, 2, 0.5) - 0.5) - 40 * np.clip(np.cos(x / 1.5 * 6.2832) * 60 - 58.6, 0, 1)); yy = (np.arange(o.H, 0, -1) - 0.5)[:, None] / o.k; back, curb = o.hor + o.f * (0.14 - o.eye) / 17.0, o.hor + o.f * (0.12 - o.eye) / 12.2; o.a = np.where(yy < back, o.a, keep)
    # the marquee: lamps under it, the lit board in front
    o.poly([(-5.0, 3.60, 13.7), (5.0, 3.60, 13.7), (5.6, 3.70, 17), (-5.6, 3.70, 17)], 206); [o.disk((-4.6 + i * 0.84, 3.62, z), 0.085, 255) for z in (16.2, 15.2, 14.3) for i in range(12)]; o.poly([(-5.55, 3.55, 14.5), (-5.2, 3.45, 13.8), (5.2, 3.45, 13.8), (5.55, 3.55, 14.5), (5.55, 5.25, 14.5), (5.2, 5.42, 13.8), (-5.2, 5.42, 13.8), (-5.55, 5.25, 14.5)], 62); o.poly([(-4.95, 3.72, 13.7), (4.95, 3.72, 13.7), (4.95, 5.15, 13.7), (-4.95, 5.15, 13.7)], 250); [o.line([(-4.95, h, 13.69), (4.95, h, 13.69)], 0.025, 176) for h in (4.20, 4.68)]
    for t, a, b, h, g in (('TONIGHT AT SEVEN AND NINE', -3.3, 3.3, 4.755, 0.30), ('THE OTTER KING', -4.3, 4.3, 4.255, 0.36), ('CARTOON   NEWS   TEN CENTS', -3.7, 3.7, 3.79, 0.30)): o.words(t, 'bebas', [(a, h, 13.66), (b, h, 13.66), (b, h + g, 13.66), (a, h + g, 13.66)], 26)
    [o.disk((-5.05 + i * 0.316, h, 13.6), 0.058, 255) for i in range(33) for h in (3.57, 5.29)]
    # the round booth in the middle, somebody in it
    X, Z = 0.0, 15.4; ring = lambda r, h, d: [(X + r * math.cos(t), h, Z + d * math.sin(t)) for t in (i * 0.4 for i in range(16))]; o.lump(ring(0.98, 0.13, 0.35) + ring(0.98, 1.12, 0.35), 74); [o.line([(X - 0.92 + i * 0.204, 0.18, Z - 0.4), (X - 0.92 + i * 0.204, 1.06, Z - 0.4)], 0.055, 186) for i in range(10)]; o.lump(ring(0.96, 1.12, 0.3) + ring(0.96, 2.35, 0.3), 246); o.limb([(X - 0.08, 1.15, Z), (X - 0.05, 1.52, Z)], (0.25, 0.17), 172, vol=0.4); o.disk((X - 0.05, 1.77, Z), 0.125, 176, 0.15, vol=0.4); o.lump([(X - 0.05 + a, h, Z - 0.02) for a, h in ((-0.16, 1.86), (-0.13, 1.95), (0.0, 1.99), (0.12, 1.94), (0.15, 1.85), (0.0, 1.88))], 46); o.lump([(X - 0.05 + a, h, Z - 0.02) for a, h in ((-0.18, 1.70), (-0.12, 1.70), (-0.12, 1.92), (-0.17, 1.90))], 46)
    [o.line([(X + a, 1.12, Z - 0.35), (X + a, 2.35, Z - 0.35)], 0.05, 120) for a in (-0.95, -0.52, 0.45, 0.95)]; o.disk((X + 0.20, 1.50, Z - 0.36), 0.09, 90); o.disk((X + 0.20, 1.50, Z - 0.37), 0.055, 214); o.lump(ring(1.10, 2.35, 0.3) + [(X + 1.05, 2.55, Z), (X - 1.05, 2.55, Z), (X + 0.55, 2.86, Z), (X - 0.55, 2.86, Z), (X, 2.95, Z)], 96, vol=0.4); o.words('TICKETS', 'bebas', [(X - 0.42, 2.41, Z - 0.4), (X + 0.42, 2.41, Z - 0.4), (X + 0.42, 2.60, Z - 0.4), (X - 0.42, 2.60, Z - 0.4)], 244)
    # those who wait in line, seen against the light; the doorman; two who come running under one umbrella
    [o.shade([o.at(q) for q in ((x - 0.35, 0.14, 14), (x + 0.35, 0.14, 14), (x + 0.5, 0.12, 12.4), (x - 0.5, 0.12, 12.4))], 0.34, 7) for x in (1.45, 2.3, 3.1, 3.95, 4.9, 5.7, 6.5, -2.75, -5.3, -4.7, 0.0)]; o.man(-2.75, 14.6, 1.84, 40, coat=1, step=0.07, turn=1, hat=2, y0=0.13, cast=0); [o.disk((-2.75, 1.25 + i * 0.15, 14.5), 0.022, 226) for i in range(3)]; o.line([(-2.90, 1.56, 14.5), (-2.60, 1.56, 14.5)], 0.03, 200)
    for i, (x, h, g, k, r, t) in enumerate(((1.50, 1.70, 44, 1, 0.52, 0.10), (2.35, 1.78, 36, 0, 0.58, -0.08), (3.05, 1.60, 74, 1, 0.0, 0), (3.30, 1.18, 60, 0, 0.0, 0), (4.05, 1.80, 40, 0, 0.60, 0.05), (4.95, 1.66, 58, 1, 0.52, -0.12), (5.75, 1.76, 34, 0, 0.58, 0.08), (6.60, 1.72, 46, 0, 0.56, -0.04))): z = 13.9 - 0.25 * (i % 2); o.man(x, z, h, g, coat=1 - k, skirt=k, step=0.09, turn=-1, hat=2 if i == 3 else 3 if i == 2 else 1, y0=0.13, cast=0, face=120); r and umbrella(o, x - 0.12, 0.13 + h + 0.30, z - 0.05, r, 30 + 9 * (i % 3), t)
    o.man(-5.35, 13.3, 1.78, 40, coat=1, step=0.26, turn=1, y0=0.13, cast=0, arm=0.4); o.man(-4.80, 13.25, 1.64, 86, skirt=1, step=0.2, turn=1, y0=0.13, cast=0, hat=0); umbrella(o, -5.0, 2.20, 13.2, 0.72, 32, -0.18)
    o.a = o.a + 0.42 * np.clip(np.asarray(Image.fromarray(np.clip(o.a, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(34))).astype('f4') - 150, 0, 90)      # the light hangs in the wet air
    # the street: all of it once more, upside down, drawn out by the water; two rails; drops that hit it
    j = int(o.H - curb * o.k); n = o.H - j; src = np.clip((j - np.arange(n) * 1.34).astype(int), 0, j); s = np.asarray(Image.fromarray(np.clip(o.a[src], 0, 255).astype('u1')).resize((o.W // 6, max(2, n // 46)), Image.Resampling.BOX).resize((o.W, n), Image.Resampling.BICUBIC)).astype('f4'); w, w2 = o.soft(0.06, 0.011)[j:], o.soft(0.20, 0.03)[j:]; s = np.take_along_axis(s, np.clip(np.arange(o.W)[None] + (((w - 0.5) * 22 + (w2 - 0.5) * 40) * (0.35 + 0.9 * np.linspace(0, 1, n)[:, None])).astype(int), 0, o.W - 1), 1); t = np.linspace(0, 1, n)[:, None]; o.a[j:] = (46 + s * (0.72 - 0.22 * t)) * (0.86 + 0.28 * w) * (0.90 + 0.2 * w2)
    o.poly([(-9, 0.12, 12.2), (9, 0.12, 12.2), (9, -0.03, 12.2), (-9, -0.03, 12.2)], 58); o.line([(-9, 0.13, 12.2), (9, 0.13, 12.2)], 0.05, 214); [(o.line([(-9, 0, z), (9, 0, z)], 0.10, 40, 0.8), o.line([(-9, 0, z + 0.06), (9, 0, z + 0.06)], 0.035, 230, 0.9)) for z in (8.2, 6.75)]
    for _ in range(150): x, z = o.r.uniform(-4.5, 4.5), 1 / o.r.uniform(1 / 11.5, 1 / 3.6); r = o.r.uniform(0.03, 0.10) * o.f / z * o.k; x, y = o.at((x, 0, z)); o.put([(x + r * math.cos(a), y + r * 0.34 * math.sin(a)) for a in (i * 0.45 for i in range(15))], 224, 0.42, line=1.6); o.put([(x, y), (x, y - r * 0.9)], 236, 0.5, line=1.8)
    # close by, not sharp: somebody with a collar turned up walks through the picture
    f = Old(p.w, p.h, PX, 3, eye=o.eye, f=o.f, hor=o.hor, cx=o.cx, pale=206, haze=9000.0, sun=(0.5, 0.2)); f.a[:] = 0; f.man(-1.12, 4.6, 1.80, 120, coat=1, step=0.30, turn=-1, arm=0.3, cast=0, face=200); umbrella(f, -1.20, 2.12, 4.55, 0.66, 110, 0.14, 0.075); b = lambda a: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(7))).astype('f4'); m = np.clip(b((f.a > 0) * 255.0) / 255 * 1.04, 0, 1); o.a[j:] *= 1 - 0.4 * np.exp(-((np.arange(o.W)[None] / o.k - 0.25) / 0.09) ** 2) * np.clip(1 - np.abs(np.arange(n)[:, None] / o.k - (curb - 0.045)) / 0.07, 0, 1); o.a = o.a * (1 - m) + np.clip(b(f.a) * 0.30, 14, 70) * m
    rain = Image.new('L', (o.W, o.H), 0); d = ImageDraw.Draw(rain)
    for _ in range(620): x, y, l = o.r.uniform(0, o.W), o.r.uniform(0, o.H), o.r.uniform(26, 92); d.line((x, y, x - l * 0.16, y + l), fill=o.r.randint(20, 78), width=2)
    o.a = o.a + (222 - o.a) * np.asarray(rain.filter(ImageFilter.GaussianBlur(0.8))).astype('f4') / 255 * 0.75
    p.im = o.done(1.7, 5, 8, 250, 1.02, edge=0.12); steel(p, (0.27, 0.955, 0.655, 1.135), (0.275, 0.115, 3, 9, 0.082, 0.024, 0.030))


def side(p):      # the wall behind the cinema: bricks, a fire escape, washing, the stage door under its lamp
    o = Old(p.w, p.h, PX, 29, eye=1.65, f=1.0, hor=0.335, cx=0.30, pale=120, haze=9000.0, sun=(-0.55, 0.0)); yy, xx = np.mgrid[0:o.H, 0:o.W].astype('f4'); X = (xx / o.k - o.cx) * 9.0; Y = ((o.H - yy) / o.k - o.hor) * 9.0 + 1.65
    j = np.floor(Y / 0.078); i = np.floor(X / 0.225 + 0.5 * (j % 2)); fx, fy = X / 0.225 + 0.5 * (j % 2) - i, Y / 0.078 - j; h = np.modf(np.abs(np.sin(i * 127.1 + j * 311.7) * 43758.5))[0]; o.a = 74 + 34 * (h - 0.5) + 30 * (o.soft(0.16, 0.12) - 0.5) + 16 * (o.soft(0.03, 0.02) - 0.5); o.a = np.where((fx < 0.055) | (fy < 0.15), 104 + 20 * (o.soft(0.1, 0.1) - 0.5), o.a); o.a = np.where(Y < 0.55, o.a * 0.72 + 8, o.a).astype('f4')
    q = lambda x, y, z=9.0: (x, y, z); box = lambda x0, y0, x1, y1, g, z=9.0, **k: o.poly([q(x0, y0, z), q(x1, y0, z), q(x1, y1, z), q(x0, y1, z)], g, **k)
    for _ in range(26): x, y, l = o.r.uniform(-2.6, 2.6), o.r.uniform(4, 10), o.r.uniform(1, 4); o.shade([o.at(q(x, y)), o.at(q(x + 0.12, y)), o.at(q(x + 0.08, y - l)), o.at(q(x + 0.02, y - l))], o.r.uniform(0.08, 0.25), 4)
    def window(x, y, w=1.05, h=1.75, lit=0):      # one is lit, somebody sits in it with a paper
        box(x - w / 2 - 0.12, y - 0.16, x + w / 2 + 0.12, y, 128); box(x - w / 2 - 0.10, y + h, x + w / 2 + 0.10, y + h + 0.24, 112); box(x - w / 2, y, x + w / 2, y + h, 226 if lit else 30)
        if lit: [o.poly([q(x + m * w / 2, y + h), q(x + m * w * 0.14, y + h), q(x + m * w * 0.36, y + h * 0.45), q(x + m * w * 0.40, y), q(x + m * w / 2, y)], 178, 0.85) for m in (-1, 1)]; o.lump([q(x - 0.27, y), q(x + 0.20, y), q(x + 0.13, y + 0.52), q(x - 0.20, y + 0.52)], 66); o.disk(q(x - 0.02, y + 0.72), 0.13, 74, 0.16); o.poly([q(x + 0.02, y + 0.10), q(x + 0.36, y + 0.16), q(x + 0.35, y + 0.52), q(x + 0.03, y + 0.46)], 246)
        else: o.poly([q(x - w * 0.3, y), q(x - w * 0.05, y), q(x + w * 0.35, y + h), q(x + 0.05, y + h)], 74, 0.6)
        [o.line([q(x - w / 2, y + t), q(x + w / 2, y + t)], 0.07, 150) for t in (0.03, h / 2, h - 0.03)]; [o.line([q(x + s * w / 2, y), q(x + s * w / 2, y + h)], 0.07, 150) for s in (-1, 0, 1)]
    window(-1.35, 3.85); window(0.75, 3.85, lit=1); window(-1.35, 7.0); window(0.75, 7.0); window(-1.35, 10.2); window(0.75, 10.2)
    # the lamp over the door and its light on the bricks; a torn poster
    glow(o, o.cx + 1.55 / 9, o.hor + 0.55 / 9, 0.125, 0.20, 1.55); glow(o, o.cx + 0.75 / 9, o.hor + 2.9 / 9, 0.08, 0.13, 0.35); box(1.02, 0.0, 2.10, 2.22, 122); box(1.12, 0.0, 2.0, 2.12, 60); [box(1.22, a, 1.90, b, 76) for a, b in ((0.25, 0.95), (1.12, 1.95))]; o.disk(q(1.22, 1.05, 8.95), 0.035, 210); box(1.05, 2.36, 2.08, 2.66, 216, 8.95); o.words('STAGE DOOR', 'oswald_500', [q(1.12, 2.42, 8.9), q(2.01, 2.42, 8.9), q(2.01, 2.60, 8.9), q(1.12, 2.60, 8.9)], 36); o.line([q(1.55, 3.02, 8.9), q(1.55, 3.16, 8.6), q(1.55, 3.02, 8.3)], 0.045, 26); o.lump([q(1.36, 2.84, 8.3), q(1.74, 2.84, 8.3), q(1.62, 2.98, 8.3), q(1.48, 2.98, 8.3)], 34); o.disk(q(1.55, 2.82, 8.3), 0.085, 255)
    box(-0.62, 0.95, 0.30, 2.25, 188, 8.95); box(-0.55, 1.02, 0.23, 2.18, 206, 8.94); o.words('CIRCUS', 'slab', [q(-0.50, 1.82, 8.9), q(0.18, 1.82, 8.9), q(0.18, 2.10, 8.9), q(-0.50, 2.10, 8.9)], 50); o.limb([q(-0.38, 1.35, 8.9), q(-0.05, 1.38, 8.9)], (0.17, 0.15), 96, vol=0.3); o.limb([q(0.06, 1.45, 8.9), q(0.10, 1.18, 8.9)], (0.07, 0.035), 96); [o.line([q(x, 1.06, 8.9), q(x, 1.25, 8.9)], 0.07, 88) for x in (-0.45, -0.28, -0.05)]; o.poly([q(0.10, 0.95, 8.9), q(0.30, 0.95, 8.9), q(0.30, 1.20, 8.9)], 82)
    def iron(dx, dy, g, m, z=8.0):      # the stairs, their shadow on the wall first
        L = lambda P, w: o.line([(x + dx, y + dy, z) for x, y in P], w, g, m)
        for y in (3.35, 6.5, 9.65): L([(-2.25, y), (1.45, y)], 0.12); L([(-2.25, y - 0.16), (1.45, y - 0.16)], 0.035); L([(-2.25, y + 0.95), (1.45, y + 0.95)], 0.05); L([(-2.25, y + 0.5), (1.45, y + 0.5)], 0.03); [L([(x, y), (x, y + 0.95)], 0.032) for x in np.arange(-2.25, 1.5, 0.185)]; [L([(x, y - 0.05), (x + 0.42, y - 0.55)], 0.04) for x in (-2.1, 1.0)]
        for (x0, y0), (x1, y1) in (((1.25, 3.35), (-1.55, 6.5)), ((-2.0, 6.5), (0.9, 9.65))): [L([(x0 + s, y0), (x1 + s, y1)], 0.055) for s in (0.0, 0.42)]; L([(x0 + 0.21, y0 + 0.95), (x1 + 0.21, y1 + 0.95)], 0.045); [L([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), (x0 + (x1 - x0) * t + 0.42, y0 + (y1 - y0) * t)], 0.045) for t in np.arange(0.06, 1, 0.075)]
        [L([(x, 1.55), (x, 3.35)], 0.05) for x in (-2.0, -1.62)]; [L([(-2.0, y), (-1.62, y)], 0.035) for y in np.arange(1.65, 3.35, 0.24)]
    iron(0.30, -0.42, 22, 0.42, 8.6); iron(0, 0, 24, 1.0)
    S = lambda t: (-0.2 + 3.0 * t, 5.75 - 1.4 * t * (1 - t)); o.line([(*S(t), 7.4) for t in (i / 10 for i in range(11))], 0.022, 200)      # washing from the landing to a hook
    for t, w, l, g, k in ((0.16, 0.52, 0.66, 216, 1), (0.40, 0.40, 0.62, 176, 2), (0.60, 0.50, 0.70, 228, 1), (0.80, 0.34, 0.34, 204, 0)):
        x, y = S(t); P = [(-0.5, 0), (0.5, 0), (0.46, -1), (-0.44, -0.97)] if k == 0 else [(-0.36, 0), (0.36, 0), (0.62, -0.30), (0.44, -0.38), (0.36, -0.25), (0.40, -1), (-0.38, -0.98), (-0.36, -0.25), (-0.46, -0.38), (-0.62, -0.30)] if k == 1 else [(-0.5, 0), (0.5, 0), (0.5, -1.2), (0.12, -1.2), (0, -0.4), (-0.14, -1.18), (-0.5, -1.18)]; o.poly([(x + a * w, y + b * l, 7.38) for a, b in P], g, vol=0.35)
    # the ground, wet; ash cans, a cat, tins with reels, somebody who has a smoke
    o.ground(lambda x, z, u: 66 + 34 * (u(0.5, 3, 0.6) - 0.5) + 150 * np.exp(-((x - 1.45) / 0.55) ** 2 - ((z - 7.6) / 1.0) ** 2) * np.clip((u(0.7, 4, 0.7) - 0.25) * 2.2, 0, 1) + 60 * np.exp(-((x - 1.3) / 1.6) ** 2 - ((z - 8.6) / 1.6) ** 2), 9.0)
    for x, z, g in ((-2.05, 8.3, 112), (-1.42, 8.45, 96)): o.shade([o.at((x - 0.35, 0, z)), o.at((x + 0.35, 0, z)), o.at((x + 0.30, 0, z - 0.7)), o.at((x - 0.45, 0, z - 0.7))], 0.5, 4); o.poly([(x - 0.29, 0.02, z), (x + 0.29, 0.02, z), (x + 0.31, 0.90, z), (x - 0.31, 0.90, z)], g, vol=0.55); [o.line([(x - 0.24 + i * 0.12, 0.08, z - 0.3), (x - 0.25 + i * 0.125, 0.84, z - 0.3)], 0.022, g * 0.62) for i in range(5)]; o.lump([(x + 0.36 * math.cos(t), 0.92 + 0.05 * math.sin(t), z) for t in (i * 0.5 for i in range(13))] + [(x, 1.04, z)], g + 26, vol=0.4)
    x, z = -1.45, 8.3; o.limb([(x - 0.10, 1.12, z), (x + 0.10, 1.18, z)], (0.11, 0.09), 20); o.disk((x + 0.20, 1.35, z), 0.085, 22); [o.poly([(x + 0.20 + a, 1.40, z), (x + 0.27 + a, 1.40, z), (x + 0.235 + a, 1.50, z)], 22) for a in (-0.085, 0.015)]; o.limb([(x + 0.12, 1.18, z), (x + 0.18, 1.28, z)], (0.08, 0.07), 20); o.limb([(x - 0.20, 1.10, z), (x - 0.36, 0.95, z), (x - 0.34, 0.72, z)], (0.035, 0.03, 0.02), 20); [o.disk((x + 0.17 + a, 1.36, z - 0.1), 0.014, 240) for a in (0, 0.06)]
    o.shade([o.at((0.35, 0, 8.4)), o.at((1.1, 0, 8.4)), o.at((0.75, 0, 7.4)), o.at((0.1, 0, 7.4))], 0.5, 5); [o.lump([(0.02 + 0.24 * math.cos(t), 0.05 + 0.085 * i + e, 8.0 + 0.2 * math.sin(t)) for t in (k * 0.5 for k in range(13)) for e in (0, 0.06)], 150 - 22 * (i % 2), vol=0.35) for i in range(5)]; o.man(0.66, 8.25, 1.78, 74, step=0.10, turn=-1, hat=2, arm=0.2, cast=0, face=196); o.lump([(0.53, 0.55, 8.1), (0.80, 0.55, 8.1), (0.76, 1.30, 8.1), (0.57, 1.30, 8.1)], 190, vol=0.35); o.line([(0.44, 1.58, 8.0), (0.36, 1.57, 8.0)], 0.022, 250)
    for i in range(9): x, y = o.at((0.34 - i * 0.035, 1.60 + i * 0.10, 8.0)); r = 3 + i * 2.2; o.put([(x + r * math.cos(t), y + r * 0.7 * math.sin(t)) for t in (k * 0.5 for k in range(13))], 206, 0.30 - 0.03 * i, 5)
    p.im = o.done(1.7, 5, 12, 250, 0.76, (0.965, 0.985, 1.0), edge=0.20); steel(p)


def paint(p, part): (front if part == 'front' else side)(p)
