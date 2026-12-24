# leaves.py [cell ...]: the twigs that trees, hedges and beds of the streets are made of (src/js/43_flora.js): photographed leaves of Poly Haven (CC0), each a small bent sheet, set on twigs the way
# they grow, looked at straight from above and written as one picture (color and cover) and one of the way every leaf is turned. python3 -I leaves.py -> work folder: twig_color.png, twig_normal.png
import sys, os, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
LIB = (os.environ.get('ROOMLIB') or str(Path(__file__).resolve().parents[3] / 'lib')); PH = LIB + '/src/polyhaven/'
OUT = os.environ.get('LEAVES_OUT', LIB + '/mats/twigs')
U = 256; GW, GH = 8, 5; SS = 2      # the picture is laid out in fields of 256 dots, eight wide and five high; every field is drawn twice as fine and made smaller
T_ = 1024 / 616                      # (places in the sheets of leaves were read off at that scale)

_src = {}
def sheet(i):
    if i not in _src:
        p = PH + i + '/'; f = lambda n: Image.open(next(p + n + e for e in ('.png', '.jpg') if os.path.exists(p + n + e))); c = f('leafc').convert('RGB'); a = f('leafa').convert('L').resize(c.size, Image.LANCZOS); n = f('leafn').convert('RGB').resize(c.size, Image.LANCZOS)
        _src.clear(); _src[i] = np.dstack([np.asarray(c), np.asarray(a), np.asarray(n)[..., :2]])      # (one sheet at a time, in bytes: there is little memory to be had)
    return _src[i]


class Leaf:      # one photographed leaf, turned upright: its foot at the middle of the lower edge, its tip above. w: half of its width beside its length, with a little room. Pictures of it at full, half, quarter ... size
    def __init__(s, src, foot, tip, w, poly=None, n=320, room=0.02, scale=1.0, glue=2, dark=0.02):
        S = sheet(src); f, t = np.array(foot, float) * scale, np.array(tip, float) * scale; L = np.hypot(*(t - f)); up = (t - f) / L; rt = np.array([-up[1], up[0]]); s.w = w; m = max(8, int(2 * w * n)); s.ext = 1 + 2 * room
        e = [f + (up * v + rt * h) * L for v in (-room, 1 + room) for h in (-w, w)]; x0, y0 = [max(0, int(min(q[k] for q in e)) - 2) for k in (0, 1)]; x1, y1 = [int(max(q[k] for q in e)) + 3 for k in (0, 1)]; S = S[y0:y1, x0:x1]; f = f - [x0, y0]; A = S[..., 3].astype('f4') / 255; C = S[..., :3].astype('f4') / 255; N = S[..., 4:].astype('f4') / 127.5 - 1
        if poly: M = Image.new('L', (S.shape[1], S.shape[0]), 0); ImageDraw.Draw(M).polygon([(x * scale - x0, y * scale - y0) for x, y in poly], fill=255); A = A * (np.asarray(M, 'f4') / 255)
        y, x = np.mgrid[0:int(n * s.ext), 0:m]; v = 1 + room - (y + 0.5) / n; h = ((x + 0.5) / m * 2 - 1) * w; X = f[0] + (up[0] * v + rt[0] * h) * L; Y = f[1] + (up[1] * v + rt[1] * h) * L; g = lambda q: nd.map_coordinates(q, [Y, X], order=1, mode='constant')
        a = np.clip((g(A) - 0.35) / 0.3, 0, 1); c = np.stack([g(C[..., k]) for k in range(3)], -1); a = a * (nd.uniform_filter(c.max(-1), 5) > dark); lab, k = nd.label(nd.binary_dilation(a > 0.4, iterations=glue)); a = a * (lab == 1 + int(np.argmax(nd.sum(a > 0.4, lab, range(1, k + 1))))) if k else a; nx, ny = g(N[..., 0]), g(N[..., 1]); rx = nx * rt[0] - ny * rt[1]; ry = nx * up[0] - ny * up[1]; s.room = room; s.levels(np.dstack([c, a, rx, ry]).astype('f4'))
    def levels(s, q):
        s.mip = [q]
        while min(s.mip[-1].shape[:2]) > 12: p = s.mip[-1]; h, w = p.shape[0] // 2 * 2, p.shape[1] // 2 * 2; p = p[:h, :w]; a = p[..., 3:4] + 1e-4; r = sum(p[i::2, j::2] * np.concatenate([np.repeat(a[i::2, j::2], 3, 2), np.ones_like(a[i::2, j::2]), np.repeat(a[i::2, j::2], 2, 2)], 2) for i in (0, 1) for j in (0, 1)); b = sum(a[i::2, j::2] for i in (0, 1) for j in (0, 1)); r[..., :3] /= b; r[..., 4:] /= b; r[..., 3] /= 4; s.mip.append(r)
    def at(s, x, v, dots):      # x -1..1 across, v 0..1 along; dots: how many dots its length covers where it is drawn
        k = int(np.clip(math.floor(math.log2(max(1, s.mip[0].shape[0] / s.ext / max(dots, 1))) + 0.35), 0, len(s.mip) - 1)); q = s.mip[k]; H, W = q.shape[:2]; Y = np.clip((1 + s.room - v) / s.ext * H - 0.5, 0, H - 1.001); X = np.clip((x * 0.5 + 0.5) * W - 0.5, 0, W - 1.001); i, j = Y.astype(int), X.astype(int); fy, fx = (Y - i)[:, None], (X - j)[:, None]
        return (q[i, j] * (1 - fx) + q[i, j + 1] * fx) * (1 - fy) + (q[i + 1, j] * (1 - fx) + q[i + 1, j + 1] * fx) * fy


def palm(parts, n=420, w=0.62, stalk=0.0, veins=0.0):      # a leaf with lobes: photographed leaves side by side, one to a lobe, each lobe taking what lies nearest to its middle vein. parts: [leaf, which way, how long, how much wider]
    o = Leaf.__new__(Leaf); o.w = w; o.room = 0.02; o.ext = 1.04; m = int(2 * w * n); y, x = np.mgrid[0:int(n * 1.04), 0:m]; v = 1.02 - (y + 0.5) / n; h = ((x + 0.5) / m * 2 - 1) * w; v0 = 0.16; best = np.full(v.shape, -9.0); Q = np.zeros(v.shape + (6,), 'f4')
    for lf, deg, L, wide in parts:
        a = math.radians(deg); X, Y = h, v - v0; t = (X * math.sin(a) + Y * math.cos(a)) / L; k = (X * math.cos(a) - Y * math.sin(a)) / L; q = lf.at((k / (lf.w * wide)).ravel(), np.clip(t, -0.02, 1.02).ravel(), n * L).reshape(v.shape + (6,)); q[..., 3] *= (np.abs(k) < lf.w * wide) & (t > -0.02) & (t < 1.02)
        nx, ny = q[..., 4] * math.cos(a) + q[..., 5] * math.sin(a), -q[..., 4] * math.sin(a) + q[..., 5] * math.cos(a); q[..., 4], q[..., 5] = nx + np.clip(k * 1.6, -0.35, 0.35) * math.cos(a), ny - np.clip(k * 1.6, -0.35, 0.35) * math.sin(a); s = np.where(q[..., 3] > 0.4, 2 - np.abs(k) * 2.2 - 0.12 * np.abs(math.sin(a)), -1); on = s > best; al = np.maximum(Q[..., 3], q[..., 3]); Q[on] = q[on]; Q[..., 3] = al; best = np.maximum(best, s)
    rod = np.abs(h) < 0.011; st = rod & (v < v0 + 0.02) & (v > 0); Q[st] = [0.38, 0.22, 0.13, 1, 0, 0]; o.levels(Q); return o


class Field:      # one field of the picture, seen from above. x to the right, y up the twig, z towards the eye; the field is 1 wide and 1 high
    def __init__(s, w, seed): s.n = w * U * SS; s.C = np.zeros((s.n, s.n, 3), 'f4'); s.A = np.zeros((s.n, s.n), 'f4'); s.N = np.zeros((s.n, s.n, 3), 'f4'); s.Z = np.full((s.n, s.n), -9.0, 'f4'); s.O = np.zeros((s.n, s.n), 'f4'); s.r = np.random.default_rng(seed); s.own = 0
    def u(s, a, b): return s.r.uniform(a, b)
    def tri(s, P, V, K, fn):      # three corners, what they carry, and what gives the color of a dot from that
        n = s.n; X = P[:, 0] * n; Y = (1 - P[:, 1]) * n; x0, x1, y0, y1 = max(0, int(X.min())), min(n, int(X.max()) + 2), max(0, int(Y.min())), min(n, int(Y.max()) + 2)
        if x0 >= x1 or y0 >= y1: return
        d = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
        if abs(d) < 1e-6: return
        y, x = np.mgrid[y0:y1, x0:x1]; x = x + 0.5; y = y + 0.5; a = ((Y[1] - Y[2]) * (x - X[2]) + (X[2] - X[1]) * (y - Y[2])) / d; b = ((Y[2] - Y[0]) * (x - X[2]) + (X[0] - X[2]) * (y - Y[2])) / d; c = 1 - a - b; e = -1e-4; on = (a >= e) & (b >= e) & (c >= e)
        if not on.any(): return
        w = np.stack([a[on], b[on], c[on]], 1); z = w @ P[:, 2]; yy, xx = np.nonzero(on); yy = yy + y0; xx = xx + x0; near = z > s.Z[yy, xx]
        if not near.any(): return
        w, z, yy, xx = w[near], z[near], yy[near], xx[near]; col, al, nm = fn(w @ V, w @ K); keep = al > 0.5; yy, xx = yy[keep], xx[keep]; s.C[yy, xx] = col[keep]; s.A[yy, xx] = 1; s.N[yy, xx] = nm[keep]; s.Z[yy, xx] = z[keep]; s.O[yy, xx] = s.own
    def leaf(s, lf, at, a, L, pitch=0.0, roll=0.0, bend=0.5, fold=0.25, wide=1.0, tone=1.0, tint=(1, 1, 1), n=5, relief=0.6, own=0):      # its foot at at, pointing a (0: up, to the right positive), raised by pitch, rolled about its length
        d = np.array([math.sin(a) * math.cos(pitch), math.cos(a) * math.cos(pitch), math.sin(pitch)]); sd = np.array([math.cos(a), -math.sin(a), 0]); q = np.cross(sd, d); sd = sd * math.cos(roll) + q * math.sin(roll); c = np.array(at, float); P, V, K = [], [], []; hw = lf.w * L * wide
        for j in range(n + 1):
            q = np.cross(sd, d); q = q if q[2] > 0 else -q
            for m in (-1, 0, 1): P.append(c + sd * m * hw * math.cos(fold) + q * abs(m) * hw * math.sin(fold)); V.append([m, j / n]); nn = q - sd * m * math.sin(fold) * 1.4; K.append(np.concatenate([nn / np.linalg.norm(nn), sd, d]))
            if j < n: b = bend / n; d = d * math.cos(b) - np.cross(sd, d) * math.sin(b) * (1 if np.cross(sd, d)[2] > 0 else -1); d /= np.linalg.norm(d); c = c + d * L / n
        P, V, K = map(np.array, (P, V, K)); t = np.array(tint) * tone; dots = L * s.n; s.own = own
        def fn(v, k): g = lf.at(v[:, 0], v[:, 1], dots); nm = k[:, :3] + (k[:, 3:6] * g[:, 4:5] + k[:, 6:9] * g[:, 5:6]) * relief; return g[:, :3] * t, g[:, 3], nm / (np.linalg.norm(nm, axis=1)[:, None] + 1e-6)
        for j in range(n):
            for m in (0, 1): i = j * 3 + m; s.tri(P[[i, i + 1, i + 4]], V[[i, i + 1, i + 4]], K[[i, i + 1, i + 4]], fn); s.tri(P[[i, i + 4, i + 3]], V[[i, i + 4, i + 3]], K[[i, i + 4, i + 3]], fn)
    def stem(s, pts, r0, r1, col=(0.215, 0.175, 0.13)):      # a round twig along a line of points
        p = np.array(pts, float); n = len(p); col = np.array(col); g = s.r.uniform(0, 9); s.own = 1
        def fn(v, k): x = np.clip(v[:, 0], -1, 1); sh = (0.62 + 0.38 * np.sqrt(1 - x * x)) * (0.88 + 0.12 * np.sin(v[:, 1] * 140 + g)); nm = k * x[:, None]; nm[:, 2] = np.sqrt(1 - x * x) + 0.05; return col * sh[:, None], np.ones(len(v)), nm
        for i in range(n - 1):
            t = p[i + 1] - p[i]; sd = np.array([t[1], -t[0], 0]); sd = sd / (np.linalg.norm(sd) + 1e-9); a, b = r0 + (r1 - r0) * i / (n - 1), r0 + (r1 - r0) * (i + 1) / (n - 1); Q = np.array([p[i] - sd * a, p[i] + sd * a, p[i + 1] + sd * b, p[i + 1] - sd * b]); V = np.array([[-1, i / n], [1, i / n], [1, (i + 1) / n], [-1, (i + 1) / n]]); K = np.array([sd] * 4); s.tri(Q[[0, 1, 2]], V[[0, 1, 2]], K[:3], fn); s.tri(Q[[0, 2, 3]], V[[0, 2, 3]], K[:3], fn)
    def shoot(s, at, a, L, r0, sag=0.0, n=6, wig=0.05, col=(0.215, 0.175, 0.13), rise=0.0):      # a side shoot that bends by sag on its way -> its points, and which way it runs at each
        p, d, c = [np.array(at, float)], [a], a
        for i in range(n): c += sag / n + s.u(-wig, wig); p.append(p[-1] + np.array([math.sin(c), math.cos(c), rise]) * L / n); d.append(c)
        s.stem(p, r0, r0 * 0.45, col); return p, d
    def done(s, shade=0.62, hue=1.0, thin=1.0):      # what lies under other leaves is darker; the colors of leaves are divided by their mean (hue: how much they then differ), so that the tree gives the color, wood and blossoms keep theirs (third number of the relief: 1 leaf, 0 the rest); and all run on past the edges
        n = s.n; A = s.A; Z = np.where(A > 0, s.Z, -0.1); bl = lambda q, r: nd.gaussian_filter(q, r); occ = np.zeros_like(Z)
        for r in (n * 0.012, n * 0.035): w = bl(A, r) + 1e-3; occ += np.clip((bl(Z * A, r) / w - Z) * w / (r / n * 2.2), 0, 1) * 0.5
        c = s.C ** 2.0 * ((1 - shade * np.clip(occ * 1.6, 0, 1)) * np.where(s.O > 0.5, 1, 0.60 + 0.40 * np.clip(s.N[..., 2] * 0.8 + s.N[..., 1] * 0.45, 0, 1)))[..., None]; on = A > 0
        lf = on & (s.O < 0.5); m = c[lf].mean(0) if lf.any() else np.ones(3); q = c / m; l = q.mean(-1, keepdims=True); c = np.where(s.O[..., None] > 0.5, c, (l + (q - l) * hue) * 0.42)
        c = np.clip(c, 0, 1) ** 0.5; g = lambda q: q.reshape(n // SS, SS, n // SS, SS, -1).mean((1, 3)); a = g(A[..., None])[..., 0]; cc = g(c * A[..., None]) / np.maximum(a, 1e-3)[..., None]; s.N[..., 2] = 1 - 2 * s.O; nn = g(s.N * A[..., None]) / np.maximum(a, 1e-3)[..., None]; have = a > 0.02
        for q, base in ((cc, None), (nn, None)):
            f = q.copy(); h = have.copy(); W = np.where(have, a, 0)
            for r in (1.2, 3, 8, 24, 70):
                b = np.stack([bl(q[..., k] * W, r) for k in range(3)], -1); w = bl(W, r); z = (w > 1e-3) & ~h; f[z] = b[z] / w[z][:, None]; h |= z
            q[...] = np.where(h[..., None], f, f[have].mean(0) if have.any() else 0.5)
        return cc, a * thin, nn      # (thin: feathered leaves let the light through between their parts, however far off)


# ---------------------------------------------------------------------------------------------------------------- the leaves
def leaves():
    q = lambda *a: [(x, y) for x, y in zip(a[::2], a[1::2])]; S = 'shrub_01'; I = 'island_tree_01'; L = {}
    L['s1'] = Leaf(S, (357, 215), (349, 11), 0.40, q(349, 6, 378, 38, 402, 85, 426, 140, 424, 178, 400, 204, 360, 222, 322, 204, 296, 180, 268, 165, 270, 130, 300, 85, 325, 38), scale=T_)
    L['s2'] = Leaf(S, (222, 465), (207, 253), 0.42, q(207, 248, 232, 290, 268, 330, 294, 380, 290, 402, 262, 432, 224, 470, 186, 430, 158, 400, 132, 392, 122, 372, 150, 330, 182, 288), scale=T_)
    L['s3'] = Leaf(S, (503, 432), (528, 246), 0.38, q(528, 241, 548, 285, 566, 320, 573, 360, 560, 395, 530, 420, 503, 436, 474, 410, 448, 385, 436, 360, 452, 330, 490, 280), scale=T_)
    L['s4'] = Leaf(S, (507, 198), (485, 82), 0.40, q(485, 77, 512, 98, 530, 122, 546, 158, 530, 180, 507, 202, 480, 185, 458, 165, 456, 150, 466, 112), scale=T_)
    L['sy'] = Leaf(S, (95, 548), (82, 366), 0.42, q(82, 360, 105, 390, 135, 440, 156, 480, 140, 500, 118, 522, 96, 552, 60, 522, 30, 495, 13, 478, 30, 445, 58, 395), scale=T_)
    for k, f, t, w in (('i2', (100, 405), (75, 20), 0.20), ('i3', (283, 398), (281, 20), 0.25), ('i4', (771, 420), (722, 22), 0.18), ('i6', (612, 370), (600, 50), 0.23), ('ic', (323, 1000), (288, 592), 0.19), ('ie', (97, 992), (92, 646), 0.27), ('id', (510, 1000), (513, 620), 0.21)): L[k] = Leaf(I, f, t, w)
    for k, f, t, w in (('p3', (137, 325), (225, 104), 0.20), ('p16', (300, 936), (290, 658), 0.19), ('p17', (625, 900), (590, 703), 0.22), ('p2', (578, 372), (555, 80), 0.17)): L[k] = Leaf('shrub_04', f, t, w)
    for k, f, t, w in (('v19', (198, 596), (374, 506), 0.27), ('v18', (376, 596), (538, 508), 0.28), ('v7', (128, 91), (229, 106), 0.25), ('v6', (361, 58), (463, 73), 0.24), ('v17', (339, 440), (459, 421), 0.26), ('v10', (95, 252), (143, 139), 0.27), ('v8', (263, 104), (375, 126), 0.27)): L[k] = Leaf('periwinkle_plant', f, t, w, scale=T_)
    L['f11'] = Leaf('periwinkle_plant', (249, 297), (249, 147), 0.52, scale=T_); L['f16'] = Leaf('periwinkle_plant', (542, 478), (542, 370), 0.50, scale=T_); L['f18'] = Leaf('celandine_01', (212, 536), (212, 455), 0.52, scale=T_); L['f30'] = Leaf('celandine_01', (313, 571), (313, 502), 0.52, scale=T_)
    for k, f, t, w in (('j2', (165, 222), (1008, 214), 0.30), ('j26', (1022, 793), (254, 850), 0.30), ('j14', (4, 519), (437, 548), 0.46)): L[k] = Leaf('jacaranda_tree', f, t, w, n=640)
    for k, f, t, w in (('n237', (492, 794), (511, 411), 0.47), ('n268', (806, 850), (864, 464), 0.46), ('n12', (826, 378), (853, 54), 0.47), ('n5', (312, 319), (292, 49), 0.48), ('n187', (553, 408), (590, 268), 0.52)): L[k] = Leaf('fir_tree_01', f, t, w, n=400)
    for k, f, t, w in (('e1', (240, 468), (232, 15), 0.105), ('e5', (103, 583), (108, 70), 0.095), ('e4', (490, 550), (480, 68), 0.085), ('e2', (374, 306), (373, 16), 0.17), ('e12', (356, 595), (353, 314), 0.14)): L[k] = Leaf('fern_02', f, t, w, n=512, scale=T_)
    for k, x0, y0, x1, y1 in (('g244', 122, 462, 296, 540), ('g245', 362, 468, 492, 524), ('g262', 15, 536, 125, 616), ('g265', 147, 545, 308, 616), ('g261', 355, 531, 487, 616)): L[k] = Leaf('grass_medium_01', ((x0 + x1) / 2, y1 - 1), ((x0 + x1) / 2, y0), (x1 - x0) / (y1 - y0) / 2, n=256, scale=T_, glue=5, dark=0.13)
    for k, f, t, w in (('b1', (8, 592), (85, 12), 0.09), ('b2', (585, 612), (540, 18), 0.09), ('b9', (228, 445), (240, 145), 0.05), ('b16', (478, 590), (176, 570), 0.045)): L[k] = Leaf('grass_medium_02', f, t, w, n=512, scale=T_, dark=0.22)
    # the lobed ones: red maple (three broad lobes and two small ones), sweetgum (five narrow ones, like a star), ivy
    L['m1'] = palm([(L['s1'], 0, 0.86, 0.72), (L['s3'], 50, 0.70, 0.66), (L['s2'], -50, 0.70, 0.62), (L['s4'], 104, 0.40, 0.62), (L['s4'], -104, 0.40, 0.62)]); L['m2'] = palm([(L['s2'], 0, 0.84, 0.70), (L['s1'], 47, 0.72, 0.66), (L['s3'], -52, 0.68, 0.70), (L['s4'], 100, 0.36, 0.7), (L['s4'], -106, 0.40, 0.62)])
    L['my'] = palm([(L['sy'], 0, 0.86, 0.72), (L['sy'], 50, 0.70, 0.66), (L['sy'], -50, 0.70, 0.62), (L['s4'], 104, 0.40, 0.62), (L['s4'], -104, 0.40, 0.62)])
    L['q1'] = palm([(L['s1'], 0, 0.84, 0.44), (L['s3'], 56, 0.72, 0.44), (L['s2'], -56, 0.72, 0.42), (L['s4'], 112, 0.52, 0.42), (L['s4'], -112, 0.52, 0.42)]); L['q2'] = palm([(L['s3'], 0, 0.84, 0.46), (L['s2'], 58, 0.70, 0.42), (L['s1'], -54, 0.74, 0.42), (L['s4'], 114, 0.50, 0.42), (L['s4'], -110, 0.54, 0.42)])
    L['h1'] = palm([(L['s1'], 0, 0.74, 0.80), (L['s3'], 62, 0.54, 0.80), (L['s2'], -62, 0.54, 0.80), (L['s4'], 118, 0.34, 0.9), (L['s4'], -118, 0.34, 0.9)], w=0.56); return L


# ---------------------------------------------------------------------------------------------------------------- the twigs
BR = (0.215, 0.175, 0.13)
def broad(f, L, names, size, wide, shoots, per, reach, sag=0.35, stalk=0.25, yellow=(), droop=(0.1, 0.9), pair=False, tone=(0.62, 1.22), stem=0.011, col=BR, leader=0.80, nodes=1):      # a twig with side shoots, leaves along them
    main, _ = f.shoot((0.5, -0.01, 0), f.u(-0.05, 0.05), leader, stem, sag=f.u(-0.12, 0.12), n=9, col=col); N = len(main) - 1; spots = []
    for k in range(shoots):
        t = 0.10 + 0.82 * k / max(1, shoots - 1); i = min(N - 1, int(t * N)); at = main[i] + (main[i + 1] - main[i]) * (t * N - i)
        for sd in ((-1, 1) if pair else ((-1 if k % 2 else 1),)):
            a = sd * f.u(0.75, 1.12) * (1 - 0.35 * t); l = reach * (1 - 0.52 * t) * f.u(0.78, 1.12); p, d = f.shoot((*at[:2], f.u(-0.10, 0.06)), a, l, stem * 0.55, sag=-sd * sag, col=col, rise=f.u(-0.1, 0.25)); spots += [(p[j] + (p[j + 1] - p[j]) * q, d[j], sd) for j, q in [(int(e), e % 1) for e in np.linspace(1.2, len(p) - 1.02, per)]]; spots.append((p[-1], d[-1], 0))
    spots += [(main[i], 0, (-1) ** i) for i in range(3, N, nodes)] + [(main[-1], 0, 0)]
    for at, a, sd in spots:
        for sg in ((-1, 1) if pair and sd else (sd or (1 if f.u(0, 1) < 0.5 else -1),)):
            b = a + (sg * f.u(0.45, 1.25) if sd else f.u(-0.35, 0.35)); l = f.u(*size); pl = l * stalk * f.u(0.6, 1.3); foot = np.array(at) + np.array([math.sin(b) * pl, math.cos(b) * pl, f.u(0.0, 0.05)]); f.stem([at, foot], 0.0034, 0.0026, (0.27, 0.31, 0.13)); e = foot + np.array([math.sin(b), math.cos(b), 0]) * l
            if min(e[0], e[1], 1 - e[0], 1 - e[1]) < 0.012 or min(foot[0], 1 - foot[0]) < 0.02: b = math.atan2(0.5 - foot[0], 0.55 - foot[1]) + f.u(-0.5, 0.5); e = foot + np.array([math.sin(b), math.cos(b), 0]) * l
            y = yellow and f.u(0, 1) < yellow[1]; nm = yellow[0] if y else names[int(f.u(0, len(names)))]; k = f.u(*tone); f.leaf(L[nm], foot, b, l, pitch=f.u(-0.70, 0.45), roll=f.u(-0.85, 0.85), bend=f.u(*droop), fold=f.u(0.05, 0.45), wide=wide * f.u(0.88, 1.1), tone=k, tint=(f.u(0.94, 1.06), 1, f.u(0.90, 1.05)))
def fronds(f, L, names, n, size, spread, wide=1.0, stem=0.010, tone=(0.85, 1.12), droop=(0.2, 0.8), col=BR):      # feathered leaves to both sides of a twig
    main, _ = f.shoot((0.5, -0.01, 0), 0, 0.62, stem, n=8, col=col); N = len(main) - 1
    for k in range(n):
        t = 0.06 + 0.94 * k / (n - 1); i = min(N - 1, int(t * N)); at = main[i] + (main[i + 1] - main[i]) * (t * N - i); sd = -1 if k % 2 else 1; a = sd * (spread * (1 - 0.92 * t ** 1.5) + f.u(-0.16, 0.16)); l = f.u(*size) * (1.0 - 0.12 * t); r = 0.488 / max(abs(math.sin(a)), 0.3); l = min(l, r, (0.985 - at[1]) / max(0.2, math.cos(a)) if math.cos(a) > 0.1 else 9)
        f.leaf(L[names[k % len(names)]], (*at[:2], f.u(-0.05, 0.07)), a, l, pitch=f.u(-0.15, 0.3), roll=f.u(-0.45, 0.45), bend=f.u(*droop), fold=f.u(0.0, 0.25), wide=wide * f.u(0.9, 1.08), tone=f.u(*tone), tint=(f.u(0.94, 1.07), 1, 1), n=7)
def bough(f, L, names, n, size, spread, wide, tone=(0.80, 1.12), droop=(0.1, 0.6), stem=0.011, tips=5, col=(0.22, 0.17, 0.125)):      # a branch of a conifer: ribs to both sides, each with sprays, the longest a third of the way out
    main, _ = f.shoot((0.5, -0.01, 0.0), 0, 0.86, stem, n=10, wig=0.03, col=col); N = len(main) - 1
    for k in range(n):
        t = 0.04 + 0.90 * k / (n - 1); i = min(N - 1, int(t * N)); at = main[i] + (main[i + 1] - main[i]) * (t * N - i); sd = -1 if k % 2 else 1; R = 0.43 * min(1, 0.62 + 1.6 * t) * (1 - t) ** 0.62 + 0.06; a = sd * (spread - 0.25 * t + f.u(-0.08, 0.08)); p, d = f.shoot((*at[:2], f.u(-0.06, 0.02)), a, R, stem * 0.42, sag=-sd * 0.25, n=5, col=col); m = max(1, round(R / (size[0] * 0.42)))
        for j in range(m):
            q = (j + 0.55) / m * 4.99; e = p[int(q)] + (p[int(q) + 1] - p[int(q)]) * (q % 1); b = d[int(q)] + (-1) ** (j + k) * f.u(0.10, 0.50) * (0.3 if j == m - 1 else 1); l = f.u(*size) * (1 - 0.25 * t); f.leaf(L[names[int(f.u(0, len(names)))]], (*e[:2], f.u(-0.03, 0.05)), b, l, pitch=f.u(-0.15, 0.25), roll=f.u(-0.35, 0.35), bend=f.u(*droop), fold=f.u(0, 0.2), wide=wide * f.u(0.85, 1.1), tone=f.u(*tone) * (0.88 + 0.2 * q / 5), tint=(f.u(0.94, 1.08), 1, f.u(0.92, 1.05)), n=4)
    for j in range(tips): f.leaf(L[names[j % len(names)]], (*(main[-1] - np.array([0, 0.11 * j, 0]))[:2], 0.05), f.u(-0.3, 0.3), size[1] * 0.92 * f.u(0.8, 1), roll=f.u(-0.3, 0.3), bend=0.2, wide=wide, tone=f.u(*tone))
def mass(f, L, names, n, size, wide=1.0, R=0.46, tone=(0.72, 1.12), yellow=(), up=0.0, whorl=0, square=0):      # a wall of leaves without a twig: hedges, bushes
    for k in range(n):
        t = k / n; a0, rad = f.u(0, 6.283), R * math.sqrt(f.u(0, 1)) * (1 - 0.18 * t); x, y = (f.u(0.02, 0.98), f.u(0.02, 0.98)) if square else (0.5 + math.cos(a0) * rad, 0.5 + math.sin(a0) * rad); m = whorl or 1; p0 = f.u(0, 6.283)
        for w in range(m):
            l = f.u(*size); a = p0 + w / m * 6.283 + f.u(-0.2, 0.2) if whorl else (f.u(-1, 1) * (3.14 - 2.2 * up)); e = (x + math.sin(a) * l, y + math.cos(a) * l)
            if not square and (e[0] - 0.5) ** 2 + (e[1] - 0.5) ** 2 > 0.235: continue
            nm = yellow[0] if yellow and f.u(0, 1) < yellow[1] else names[int(f.u(0, len(names)))]; f.leaf(L[nm], (x, y, t * 0.35 + f.u(-0.05, 0.05)), a, l, pitch=f.u(-0.5, 0.5), roll=f.u(-0.6, 0.6), bend=f.u(0.1, 0.8), fold=f.u(0.05, 0.4), wide=wide * f.u(0.9, 1.1), tone=f.u(*tone), tint=(f.u(0.95, 1.06), 1, f.u(0.92, 1.05)), n=3)


# ---------------------------------------------------------------------------------------------------------------- the fields: [column, row, how many fields wide], how
def cells(L):
    G = []
    def cell(name, x, y, w, seed, fn, **k): G.append((name, x, y, w, seed, fn, k))
    cell('maple', 0, 0, 2, 11, lambda f: broad(f, L, ['m1', 'm2', 'm1', 'm2'], (0.165, 0.245), 1.0, 3, 1, 0.40, pair=True, yellow=('my', 0.05), nodes=3))
    cell('gum', 2, 0, 2, 12, lambda f: broad(f, L, ['q1', 'q2'], (0.17, 0.25), 1.0, 5, 2, 0.42, yellow=('my', 0.03), nodes=2))
    cell('oval', 4, 0, 2, 13, lambda f: broad(f, L, ['s1', 's2', 's3', 's4', 'i3', 's1'], (0.115, 0.175), 0.96, 8, 3, 0.47, sag=0.15, stalk=0.35, yellow=('sy', 0.03), nodes=2))
    cell('slim', 6, 0, 2, 14, lambda f: broad(f, L, ['i2', 'i3', 'i6', 'i3', 'ic', 's4', 'v19'], (0.14, 0.21), 1.05, 8, 3, 0.44, sag=0.15, stalk=0.2, yellow=('i4', 0.07), droop=(0.3, 1.2), nodes=2))
    cell('locust', 0, 2, 2, 15, lambda f: fronds(f, L, ['j2', 'j26', 'j2', 'j26', 'j14'], 13, (0.25, 0.37), 1.55, wide=0.70, tone=(0.5, 1.3)), thin=0.62)
    cell('fir', 2, 2, 2, 16, lambda f: bough(f, L, ['n237', 'n268', 'n12', 'n5', 'n187'], 23, (0.15, 0.21), 1.16, 0.95))
    cell('cedar', 4, 2, 2, 17, lambda f: bough(f, L, ['j2', 'j26'], 21, (0.22, 0.31), 1.0, 0.62, tone=(0.7, 1.1), droop=(0.4, 1.1)))
    cell('laurel', 6, 2, 2, 18, lambda f: mass(f, L, ['v19', 'v18', 'i3', 'i6', 'i2', 'v17'], 44, (0.15, 0.20), whorl=6, yellow=('i4', 0.02), tone=(0.6, 1.2)), hue=0.45)
    cell('box', 0, 4, 1, 19, lambda f: mass(f, L, ['v7', 'v6', 'v17', 'v10', 'v19'], 1500, (0.07, 0.10), square=1, up=0.35, yellow=('v8', 0.004), tone=(0.55, 1.2)), hue=0.28)
    cell('ivy', 1, 4, 1, 20, lambda f: mass(f, L, ['h1'], 170, (0.13, 0.21), square=1, up=-0.3, tone=(0.65, 1.1)))
    cell('fern', 2, 4, 1, 21, lambda f: [f.leaf(L[['e1', 'e5', 'e4', 'e2', 'e12'][i % 5]], (0.5 + f.u(-0.05, 0.05), 0.0, f.u(-0.05, 0.05)), (i / 10 - 0.5) * 2.2 + f.u(-0.08, 0.08), f.u(0.72, 0.98) * (0.86 if abs(i - 5) > 3 else 1) * min(1, 0.49 / max(0.3, abs(math.sin((i / 10 - 0.5) * 2.2)))), pitch=f.u(0, 0.3), roll=f.u(-0.3, 0.3), bend=f.u(0.3, 0.9), wide=f.u(0.95, 1.2), tone=f.u(0.8, 1.1), n=9) for i in f.r.permutation(11)])
    cell('grass', 3, 4, 1, 22, lambda f: [f.leaf(L[['b1', 'b2', 'b9', 'b1', 'b2'][int(f.u(0, 5))]], (0.5 + f.u(-0.26, 0.26), -0.02, f.u(-0.2, 0.2)), f.u(-0.42, 0.42), f.u(0.62, 1.0), bend=f.u(0.0, 0.7), roll=f.u(-0.6, 0.6), wide=f.u(0.8, 1.5), tone=f.u(0.7, 1.15), n=8) for i in range(95)])
    def flowers(f, n, size, R):      # blossoms among the leaves, thickest in the middle
        for i in range(n): a, r, q = f.u(0, 6.283), R * math.sqrt(f.u(0, 1)), f.u(0, 6.283); l = f.u(*size); f.leaf(L[['f11', 'f16'][i % 2]], (0.5 + math.cos(a) * r - math.sin(q) * l / 2, 0.5 + math.sin(a) * r - math.cos(q) * l / 2, 0.5 + f.u(0, 0.1)), q, l, pitch=f.u(-0.5, 0.5), roll=f.u(-0.5, 0.5), bend=0.0, fold=0.1, tone=f.u(0.75, 1.1), n=3, own=1)
    cell('bloom', 4, 4, 1, 23, lambda f: (mass(f, L, ['v7', 'v6', 'v17', 'v10', 'v19', 'i3'], 95, (0.12, 0.18), R=0.43, up=0.5, tone=(0.6, 1.2)), flowers(f, 25, (0.13, 0.19), 0.34)), hue=0.5)
    cell('litter', 5, 4, 1, 24, lambda f: [f.leaf(L[k], (x + 0.25, y + 0.035, 0), a, 0.40, bend=0.5, fold=0.12, wide=w, tone=t, tint=c, own=1, relief=1.0) for k, x, y, a, w, t, c in (('my', 0.0, 0.5, 0.1, 1.0, 0.80, (1.0, 0.88, 0.62)), ('sy', 0.5, 0.5, -0.12, 1.0, 0.66, (1.0, 0.80, 0.62)), ('m2', 0.0, 0.0, 0.15, 1.0, 0.62, (1.25, 0.74, 0.55)), ('i4', 0.5, 0.0, -0.2, 1.25, 0.72, (1.1, 0.82, 0.5)))])      # four leaves that have fallen
    cell('maple2', 6, 4, 1, 25, lambda f: broad(f, L, ['m1', 'm2'], (0.085, 0.125), 1.0, 9, 4, 0.52, sag=0.1, pair=True, yellow=('my', 0.05), stem=0.009, leader=0.9))
    cell('oval2', 7, 4, 1, 26, lambda f: broad(f, L, ['s1', 's2', 's3', 's4', 'i3'], (0.062, 0.10), 1.0, 21, 8, 0.50, sag=0.1, stalk=0.35, yellow=('sy', 0.03), stem=0.009, leader=0.92))
    return G


# ---------------------------------------------------------------------------------------------------------------- what holds plants: the iron grate at the foot of a street tree (drawn here, on photographed iron and earth), mulch, concrete, steel, clay, wood, coir
def things():
    n = 256; get = lambda f, z, box=None, sat=1.0, k=1.0: (lambda c: np.clip((c.mean(2, keepdims=True) + (c - c.mean(2, keepdims=True)) * sat) * k, 0, 1))(np.asarray((lambda im: im.crop([int(v * im.width) for v in box]) if box else im)(Image.open(f).convert('RGB')).resize((z, z), Image.LANCZOS), 'f4') / 255); lib = lambda i: next(LIB + '/mats/' + i + '/color' + e for e in ('.png', '.jpg') if os.path.exists(LIB + '/mats/' + i + '/color' + e)); ph = lambda i: PH + i + '/peek.jpg'
    mulch = get(ph('wood_chips'), n, (0.1, 0.1, 0.6, 0.6), 0.75, 0.95); iron = get(lib('steel_black'), n); iron = 0.5 * iron / iron.mean() * np.array([0.215, 0.205, 0.20], 'f4') * 1.0 + 0.5 * get(ph('wood_chips'), n, (0.3, 0.3, 0.9, 0.9), 0.5) * 0.55
    m = 1024; y, x = (np.mgrid[0:m, 0:m] + 0.5) / m * 1.25 - 0.625; r = np.hypot(x, y); a = np.arctan2(y, x); w = lambda d, e=0.0016: np.clip(d / e + 0.5, 0, 1)      # meters; w: a soft edge
    ray = np.abs((a / (2 * np.pi) * 16) % 1 - 0.5) * 2 * np.pi * r / 16; band = np.abs((r - 0.245) / 0.042 % 1 - 0.5) * 0.042; slot = w(0.0095 - band) * w(0.5 * 2 * np.pi * r / 16 - ray - 0.0 - 0.012) * w(r - 0.255) * w(0.575 - r)      # rings of slots between sixteen rays
    far_ = np.maximum(np.abs(x), np.abs(y)); corner = w(np.minimum(np.abs((np.abs(x) + np.abs(y)) / 0.042 % 1 - 0.5) * 0.042 * -1 + 0.0095, 9)) * w(r - 0.605) * w(0.575 - far_); slot = np.maximum(slot, corner); slot *= 1 - w(0.008 - np.minimum(np.abs(x), np.abs(y))); seam = w(0.0022 - np.minimum(np.abs(x), np.abs(y))) * w(r - 0.2); hole = w(0.205 - r); frame = w(np.abs(far_ - 0.606) * -1 + 0.0025)      # (cast in four parts)
    dn = lambda q: q.reshape(n, m // n, n, m // n).mean((1, 3))[..., None]; earth = mulch * np.array([0.62, 0.62, 0.66], 'f4'); deep = dn(slot); g = iron * (1 - deep) + earth * 0.30 * deep; g = g * (1 - 0.7 * dn(seam)) * (1 - 0.6 * dn(frame)); h = dn(hole); rim = dn(w(0.225 - r)) - h; g = g * (1 - h) + earth * h; g = g * (1 + 0.25 * np.clip(rim, 0, 1)); up = np.roll(deep, 1, 0) - deep; g = g + np.clip(up, 0, 1) * 0.10 * (1 - deep)
    S = np.zeros((2 * n, 2 * n, 3), 'f4'); S[:n, :n] = g; S[:n, n:] = mulch; tan = np.array([0.80, 0.60, 0.44], 'f4'); S[n:, :n] = get(lib('out_concrete'), n, (0.03, 0.03, 0.27, 0.27), 0.8, 0.92); z = n // 2
    for i, (f, sat, k) in enumerate(((lib('steel_black'), 0.6, 1.15), (lib('tile_cotto'), 0.9, 1.0), (lib('wood_oak'), 0.9, 0.8), (lib('hessian'), 0.8, 0.62))): S[n + (i // 2) * z:n + (i // 2 + 1) * z, n + (i % 2) * z:n + (i % 2 + 1) * z] = (tan if 'oak' in f else 1) * get(f, z, (0.125, 0.125, 0.216, 0.216) if 'cotto' in f else None, sat, k)
    im = Image.fromarray((np.clip(S, 0, 1) * 255 + 0.5).astype('u1')); im.save(OUT + '/things.png'); return im


# ---------------------------------------------------------------------------------------------------------------- packed for the page: src/data/rooms/pic_green.bin
BARKS = dict(furrow=('bark_brown_02', 0.85, 0.9), band=('sakura_bark', 0.9, 0.78), smooth=('chinese_hackberry_bark', 0.8, 1.25), strip=('chinese_cedar_bark', 0.45, 0.95))      # which photograph, how much of its color it keeps, how bright
def pack(out, q=78):
    import io, json, struct, zlib
    ims = {}; ims['twigs'] = (Image.open(OUT + '/twig_color.png'), dict(quality=q, alpha_quality=70, exact=True)); n = Image.open(OUT + '/twig_normal.png'); ims['turned'] = (n.resize((n.width // 2, n.height // 2), Image.LANCZOS), dict(quality=68))
    for k, (i, sat, bright) in BARKS.items():
        c = np.asarray(Image.open(PH + i + '/peek.jpg').convert('RGB').resize((512, 512), Image.LANCZOS), 'f4') / 255; g = c.mean(2, keepdims=True); ims['bark_' + k] = (Image.fromarray((np.clip((g + (c - g) * sat) * bright, 0, 1) * 255 + 0.5).astype('u1')), dict(quality=66))
    ims['things'] = (things(), dict(quality=76))
    L, B, at = [], [], 0
    for k, (im, how) in ims.items(): b = io.BytesIO(); im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(b, 'WEBP', method=6, **how); b = b.getvalue(); L.append(['webp', at, len(b), im.width, im.height]); B.append(b); at += len(b); print('%-12s %4d x %4d  %d KB' % (k, im.width, im.height, len(b) // 1024))
    j = json.dumps(dict(v=1, kind='pic', name='green', need=[], pics=L, names=list(ims)), separators=(',', ':')).encode(); c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(struct.pack('<I', len(j)) + j) + c.flush(); open(out, 'wb').write(b'RP01' + struct.pack('<I', len(z)) + z + b''.join(B)); print(out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    if sys.argv[1:2] == ['pack']: pack(sys.argv[2]); sys.exit()
    L = leaves(); os.makedirs(OUT, exist_ok=True); want = sys.argv[1:]; P, Q = OUT + '/twig_color.png', OUT + '/twig_normal.png'; W, H = GW * U, GH * U
    C, N = (np.array(Image.open(P)), np.array(Image.open(Q))) if want and os.path.exists(P) else (np.zeros((H, W, 4), 'u1'), np.full((H, W, 3), 128, 'u1'))
    for name, x, y, w, seed, fn, k in cells(L):
        if want and name not in want: continue
        f = Field(w, seed); fn(f); c, a, n = f.done(**k); s = np.s_[y * U:(y + w) * U, x * U:(x + w) * U]; C[s] = np.dstack([c, a]) * 255 + 0.5; N[s] = np.clip(n * 0.5 + 0.5, 0, 1) * 255 + 0.5; print('%-8s covers %.2f of its field' % (name, a.mean()), flush=True)
    Image.fromarray(C, 'RGBA').save(P); Image.fromarray(N).save(Q)
