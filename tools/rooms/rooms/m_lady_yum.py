# A store for macarons in the mall, after its photographs: one comes in over brown boards, on the left behind the glass a carousel horse on its twisted pole, on the right a dark billiard table with a tower of macarons on it, moons of gold on cream walls; and then stands in a round room.
# Its floor is a mosaic of small stones, its walls are hung with palm leaves in gray and wine, arched niches in dark red hold boxes and towers; in the middle a round green counter under glass, full of macarons; over it rings of gold with strings of bulbs, a ball of mirrors, and black above.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('lady_yum', deep=13.4, h=4.0, seed=73, door=(-1.05, 1.05))
LOOKS = [dict(id='own', lamps=0.8, suits=['lady_yum'], art1='jungle', nameInk='#1c1a1f', letters=6)]
CY, RW, RC = 8.55, 4.42, 1.92      # the middle of the round room, how far its wall is from there, how wide the counter
PASTEL = ['#f2a9bb', '#f1dd8c', '#b7d29a', '#c99a72', '#6e4330', '#f1e6d2', '#bfa9d8', '#f09a72', '#8fcfd2', '#d8406c', '#e9c4a0', '#a5c9e8']


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, wood=K.mat('wood_floor', tint='#935c3f', rough=0.75), stones=K.mat('mosaic_pebble'), cream=K.paint('#efe6cf', 0.65), trim=K.paint('#f4edda', 0.5), leaf=K.slot('art1', 8.4, 3.35, 0.85), wine=K.paint('#7c2b34', 0.55), black=K.paint('#121113', 0.8), gold=K.paint('#b98a3c', 0.34, 0.9), ochre=K.paint('#c08a3a', 0.55), rose=K.paint('#d9a08e', 0.7), green=K.paint('#1d5a40', 0.38, coat=0.3), marble=K.mat('marble_white', rough=0.6), mirror=K.paint('#e6eaee', 0.03, 1.0), velvet=K.mat('velvet', tint='#5e2430'), bulb=K.glow('#ffd28a', 11.0), moon=K.glow('#ffcf7a', 2.6), globe=K.glow('#fff1dc', 5.0), line=K.glow('#fff1d8', 6.0), silver=K.paint('#cdd0d4', 0.16, 1.0), feather=K.paint('#eeb0a4', 0.8), dye=K.paint('#ffffff', 0.5, slot='tint'), ivory=K.paint('#f3ead6', 0.6))
    for part in (shell, rings, counter, niches, front, rear, lamps): part(**m)
    ring = [(2.98 * math.sin(L.TAU * i / 14), CY - 2.98 * math.cos(L.TAU * i / 14)) for i in range(15)]; L.ways(K, [(0, 0), (0, 3.9), ring[0]], ring[:8], ring[14:6:-1], staff=[ring[7], (0, CY + 1.2), (0, CY - 0.5)])
    L.about(K, (2.95, 7.2, 280), (-3.05, 9.0, 80), (-0.7, 3.6, 200)); K.mark('staff', 0, 0, 0, 0, top='#1c1a1f', legs='#1c1a1f', apron='#f2a9bb'); P.tidy(K); P.wear(K, much=0.05)
    K.cam('a', (0.4, 0.5, 1.60), (-0.1, 8.6, 1.35), 17); K.cam('b', (0.2, 4.3, 1.62), (0.0, 9.6, 1.55), 15); K.cam('c', (-2.6, 6.6, 1.60), (3.6, 9.4, 1.5), 18); K.cam('d', (0.4, 3.9, 1.60), (-3.2, 0.9, 1.1), 18); K.cam('e', (-0.6, 3.9, 1.60), (3.2, 0.9, 1.1), 18)


def around(a0, a1, n, r): return [(r * math.sin((a0 + (a1 - a0) * i / n) * L.D2R), CY + r * math.cos((a0 + (a1 - a0) * i / n) * L.D2R)) for i in range(n + 1)]      # points on a circle round the middle of the room, degrees from the back wall to the right


def shell(K, T, w, d, h, f, wood, stones, cream, trim, black, leaf, gold, **_):
    L.shell(K, s, wood, cream, black, skirt=trim, skirt_h=0.14); T.turn('rim', [[4.2, 0.004], [0.0, 0.004]], 0, CY, 0, stones, 60); T.turn('rim', [[4.26, 0.005], [4.2, 0.005]], 0, CY, 0, gold, 60)
    # the front part has a cream ceiling, panels on its walls, and a wall across with a wide opening into the round room
    P.sheet(K, 'lid', -w, 0, w, 4.61, h - 0.35, cream, False); A = At(K, 0, 4.60); P.wall(A, 'across', -w - 0.012, w + 0.012, h - 0.34, cream, holes=[(-2.08, 2.08, 0.0, 3.28)], t=0.07, jamb=gold, back=cream); P.casing(A, -2.08, 2.08, 3.28, gold)
    for q, x in ((90, -w), (270, w)):
        A = At(K, x, 0, q)
        for a in (0.95, 2.25, 3.55): e = a if q == 90 else -a; [A.mold('panel', [(e - 0.52, 0, c0), (e + 0.52, 0, c0), (e + 0.52, 0, c1), (e - 0.52, 0, c1)], (0, -1, 0), [[-0.034, 0], [-0.030, 0.012], [-0.012, 0.016], [0, 0.0]], trim, closed=True) for c0, c1 in ((0.28, 0.92), (1.10, 3.1))]; P.along(A, 'rail', *sorted((e - 0.65, e + 0.65)), 0.98, P.RAIL, trim)
    # the round wall: from the opening round to the back on both sides, hung with leaves; it ends where the back wall begins
    for q in (-1, 1):
        n = 12; pts = around(q * 152, q * 44, n, RW); pts = pts if q < 0 else pts[::-1]; V = [(max(-w + 0.02, min(w - 0.02, x)), y, z) for x, y in pts for z in (0.0, 3.35)]; F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
        A = At(K); A.mesh('leaves', V, F, leaf, smooth=True, sharp=60, uv=[c for i in range(n) for c in ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))]); K.wall([(round(v[0], 3), round(v[1], 3)) for v in V[::2]], 0, 3.35); P_ = [(v[0], v[1]) for v in V[::2]]; K.sweep('skirt', P_[::-1], [[0.0, 0.0], [0.016, 0.0], [0.016, 0.12], [0.006, 0.14], [0, 0.14]], trim); K.sweep('cap', P_[::-1], [[0.0, 3.30], [0.03, 3.30], [0.03, 3.36], [0.0, 3.36]], gold)
    L.back_door(At(K, 0, d), f, 3.9, cream, trim); P.smoke(K, f, 0.8, 2.2, h - 0.35); P.camera(K, f, -1.6, 0.8, h - 0.35)


def band(A, r0, r1, z0, z1, outer, under, inner, n=56):      # a flat ring that hangs: its outside, its underside, its inside
    A.turn('rim', [[r1, z0], [r1, z1]], 0, 0, 0, outer, n); A.turn('rim', [[r0, z0], [r1, z0]], 0, 0, 0, under, n); A.turn('rim', [[r0, z1], [r0, z0]], 0, 0, 0, inner, n)


def rings(K, T, h, ochre, rose, gold, black, mirror, bulb, **_):      # the ring under the black ceiling, a smaller one hanging in it, bulbs on wires from one to the other, the ball in the middle
    A = At(K, 0, CY); band(A, 2.70, 3.84, 3.02, 3.42, ochre, ochre, rose); band(A, 1.62, 2.02, 2.72, 2.98, gold, ochre, rose); [A.pipe('wire', [(1.8 * math.cos(t), 1.8 * math.sin(t), 2.98), (1.8 * math.cos(t), 1.8 * math.sin(t), h)], 0.005, black, 4, 1) for t in (0.4, 1.97, 3.54, 5.11)]; n = P.own(K, 'ly_bulb', lambda B: (B.turn('neck', [[0.014, 0.0], [0.014, 0.028]], 0, 0, 0, black, 7), B.turn('bulb', [[0.0, -0.052], [0.018, -0.044], [0.025, -0.026], [0.013, 0.0]], 0, 0, 0, bulb, 8)))
    for i in range(12):      # each string sags from the outer ring to the inner one
        t = L.TAU * i / 12 + 0.13; e = t + 0.34; p, q = (2.69 * math.cos(t), 2.69 * math.sin(t), 3.05), (2.02 * math.cos(e), 2.02 * math.sin(e), 2.90); P_ = [tuple(p[k] + (q[k] - p[k]) * j / 4 - (0.16 * math.sin(math.pi * j / 4) if k == 2 else 0) for k in range(3)) for j in range(5)]; A.pipe('string', P_, 0.004, black, 4, 2); [A.put(n, *P_[j][:2], P_[j][2] - 0.028, solid=False) for j in (1, 2, 3)]
    [A.put(n, 1.62 * math.cos(L.TAU * i / 18), 1.62 * math.sin(L.TAU * i / 18), 2.69, solid=False) for i in range(18)]
    B = At(K, 0, CY - 0.15, 180, 2.42); m, k = 18, 9; V = [(0.27 * math.sin(math.pi * j / k) * math.cos(L.TAU * i / m), 0.27 * math.sin(math.pi * j / k) * math.sin(L.TAU * i / m), 0.27 * math.cos(math.pi * j / k)) for j in range(k + 1) for i in range(m)]; B.mesh('ball', V, [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(1, k - 1) for i in range(m)] + [(i, m + i, m + (i + 1) % m) for i in range(m)] + [((k - 1) * m + (i + 1) % m, (k - 1) * m + i, k * m) for i in range(m)], mirror, sharp=1); B.pipe('chain', [(0, 0, 0.27), (0, 0, h - 2.42)], 0.005, black, 5, 1)


def counter(K, T, green, marble, silver, line, dye, ivory, r, **_):      # a ring of green panels with a gap at the back; on it glass, and under the glass row behind row, each group in a color of its own
    A = At(K, 0, CY); gap = 26; n = 20; a0, a1 = gap, 360 - gap; W = 2 * RC * math.tan((a1 - a0) / n / 2 * L.D2R); ang = [a0 + (a1 - a0) * (i + 0.5) / n for i in range(n)]      # (angles from the back, going round over the right side to the front and on)
    piece = P.own(K, 'ly_piece', lambda B: (B.box('body', -W / 2, 0.035, 0.10, W / 2, 0.60, 0.93, green, 0.002), B.mold('panel', [(-W / 2 + 0.07, 0.035, 0.22), (W / 2 - 0.07, 0.035, 0.22), (W / 2 - 0.07, 0.035, 0.80), (-W / 2 + 0.07, 0.035, 0.80)], (0, -1, 0), [[-0.030, 0], [-0.026, 0.012], [-0.010, 0.016], [0, 0.0]], green, closed=True), B.box('foot', -W / 2, 0.015, 0.0, W / 2, 0.60, 0.12, green, 0.004), B.box('top', -W / 2 - 0.004, -0.012, 0.93, W / 2 + 0.004, 0.66, 0.965, marble, 0.003)))
    glass = L.case(K, 'ly_case', W - 0.004, silver, line, deep=0.52, high=0.30, lean=0.02); mac(K, dye, ivory)      # (a tray of four by six as one thing: whoever sees it sees it through glass)
    def tray(B):
        V, F, G = [], [], []; n_ = 8
        for q in range(4):
            for j in range(6):
                x, y = (q - 1.5) * 0.056 + r.uniform(-0.003, 0.003), 0.052 * j + r.uniform(-0.003, 0.003)
                for R, z0, z1, L_ in ((0.0225, 0.0, 0.0095, F), (0.0221, 0.0095, 0.0140, G), (0.0225, 0.0140, 0.0205, F)): b = len(V); V += [(x + R * math.cos(L.TAU * e / n_), y + R * math.sin(L.TAU * e / n_), z) for z in (z0, z1) for e in range(n_)]; L_ += [(b + e, b + (e + 1) % n_, b + n_ + (e + 1) % n_, b + n_ + e) for e in range(n_)]
                b = len(V); V += [(x + 0.0225 * math.cos(L.TAU * e / n_), y + 0.0225 * math.sin(L.TAU * e / n_), 0.0205) for e in range(n_)] + [(x + 0.0145 * math.cos(L.TAU * e / n_), y + 0.0145 * math.sin(L.TAU * e / n_), 0.0262) for e in range(n_)] + [(x, y, 0.0275)]; F += [(b + e, b + (e + 1) % n_, b + n_ + (e + 1) % n_, b + n_ + e) for e in range(n_)] + [(b + n_ + e, b + n_ + (e + 1) % n_, b + 2 * n_) for e in range(n_)]
        B.mesh('macarons', V, F, dye, smooth=True, sharp=50); B.mesh('cream', V, G, ivory, smooth=True, sharp=50)
    t24 = P.own(K, 'ly_tray', tray)
    for i, a in enumerate(ang):
        t = a * L.D2R; B = At(K, RC * math.sin(t), CY + RC * math.cos(t), a); B.put(piece, 0, 0, 0, solid=False); B.block(-W / 2, 0, W / 2, 0.66, 1.25)
        if 0 < i < n - 1 and i not in (9, 10):
            B.put(glass, 0, 0.05, 0.965, solid=False); [B.put(t24, e * 0.125, 0.115, 0.966, solid=False, tint=PASTEL[(i * 2 + (e > 0)) % 12]) for e in (-1, 1)]; L.goods(B, 'M%d' % ((i - 1) // 3 if i < 9 else (i - 11) // 3 + 3), -W / 2 + 0.06, W / 2 - 0.06, 0.42, 0.966, 0.12, 0.2, 'macarons', shade=0)
    for j in range(6): a = ang[2 + 3 * j if j < 3 else 12 + 3 * (j - 3)]; t = a * L.D2R; B = At(K, RC * math.sin(t), CY + RC * math.cos(t), a); L.rack(B, 'M%d' % j, 0, -0.02, 1.0, 1.4, 'case')
    B = At(K, 0, CY - RC); B.put('till_shop', 0.05, 0.38, 0.966, 0, solid=False); B.put('card_reader', -0.32, 0.18, 0.966, 172, solid=False); B.mark('order', 0, -0.52, 0.97, 0, at=[0, 0.16]); B.mark('stand', 0, 1.05, 0, 180, role='clerk', counter=0.97); B.mark('stand', 1.0, 1.55, 0, 120, role='clerk', counter=1.25); L.queue(K, 0.25, CY - RC - 0.5, 0, 2, 0.75)


def mac(K, dye=None, ivory=None):      # one macaron by itself: the library's, or as long as it has none a plain one
    return 'macaron' if D.have('macaron') else 'ly_macaron' if 'prop:ly_macaron' in K.kept else P.own(K, 'ly_macaron', lambda B: (B.turn('shell', [[0.0, 0.0], [0.0205, 0.0], [0.0225, 0.004], [0.0225, 0.0085]], 0, 0, 0, dye, 9), B.turn('cream', [[0.0200, 0.0085], [0.0205, 0.0135]], 0, 0, 0, ivory, 9), B.turn('cap', [[0.0225, 0.0135], [0.0222, 0.020], [0.0150, 0.0262], [0.0, 0.0275]], 0, 0, 0, dye, 9)))


def niche(A, wine, trim, gold, line, silver):      # an arch cut into the wall, dark red inside, two boards of glass in it
    r, z0, z1, t = 0.42, 0.92, 2.72, 0.24; n = 14; arch = [(r, z0)] + [(r * math.cos(math.pi * i / n), z1 - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-r, z0)]; A.quad('back', [(x, -0.034, z) for x, z in arch], wine); A.mold('sides', [(x, 0, z) for x, z in arch], (0, -1, 0), [[-0.03, 0.0], [-0.03, 0.13], [0.0, 0.13], [0.0, 0.0]], wine, closed=True); A.mold('rim', [(x, 0, z) for x, z in arch], (0, -1, 0), [[-0.055, 0.0], [-0.055, 0.145], [-0.028, 0.145], [-0.028, 0.0]], gold, closed=True)
    A.box('sill', -r - 0.05, -0.30, z0 - 0.04, r + 0.05, 0, z0, wine, 0.004); [A.box('glass', -r + 0.01, -0.24, z - 0.01, r - 0.01, 0, z, A.K.glass('#eef6f4'), 0) for z in (1.42, 1.90)]


def niches(K, wine, trim, gold, line, silver, r, **_):
    n = P.own(K, 'ly_niche', lambda A: niche(A, wine, trim, gold, line, silver), solid=[[-0.47, -0.3, 0.47, 0, 2.7]])
    for i, a in enumerate((62, 78, 104, 120, -62, -78, -104, -120)):
        t = a * L.D2R; x, y = RW * math.sin(t), CY + RW * math.cos(t); x = max(-s['w'] / 2 + 0.03, min(s['w'] / 2 - 0.03, x)); B = At(K, x, y, (a + 180) % 360); B.put(n, 0, 0, 0); id = 'N%d' % i; [L.goods(B, id, -0.38, 0.38, -0.27 if z < 1 else -0.23, z + 0.001, 0.25 if z < 1 else 0.21, 0.42, 'gifts', shade=0.4) for z in (0.92, 1.42)]; L.rack(B, id, 0, -0.32, 1.2, 0.9); tower(K, B, 0, -0.12, 1.901, 0.62, i, r)
        B.lamp('spot', 0, -0.55, 2.95, lm=920, k=2900, deg=58, soft=0.8, r=0.04, aim=(0, -0.05, 1.5))


def tower(K, A, a, b, c, k, i, r):      # macarons round a cone, tier over tier
    H, R0 = 0.52 * k, 0.17 * k; cone = P.own(K, 'ly_cone_%d' % round(k * 100), lambda B: B.turn('cone', [[0.0, 0.0], [R0 + 0.02, 0.0], [R0 + 0.02, 0.012], [R0 - 0.006, 0.014], [0.018, H], [0.0, H + 0.004]], 0, 0, 0, K.paint('#f8f2ea', 0.6), 18)); A.put(cone, a, b, c, solid=False); n = max(3, int((H - 0.04) / 0.052)); lean = math.atan2(R0, H)
    for j in range(n):
        z = 0.044 + j * 0.052; R = R0 * (1 - z / H) + 0.002; m = max(4, int(L.TAU * (R + 0.012) / 0.050)); col = ('#86cfae', '#f29bb2', '#a9d8a0', '#f6bccb')[j % 4] if k > 1 else PASTEL[(i * 5 + j * (3 if i % 2 else 1)) % 12]      # (the tall one in the window: green and pink)
        for q in range(m): t = (q + 0.5 * (j % 2)) / m * L.TAU; v = A.p(a + R * math.cos(t), b + R * math.sin(t), c + z); o = K.put(mac(K), v.x, v.y, v.z, 0, solid=False, tint=col); out = (A.M.to_3x3() @ P.Vector((math.cos(t), math.sin(t), math.tan(lean)))).normalized(); o.rotation_euler = out.to_track_quat('Z', 'Y').to_euler()


def horse(A, white, gold, saddle, mane, pole):      # a horse from a carousel, leaping: body, neck, head, four bent legs, a tail, a saddle with a blanket; its pole goes through it
    V = P.Vector
    def limb(pts, rs, mat, n=10, name='limb'):      # a rounded tube along points, as thick as rs says at each
        P_ = [V(p) for p in pts]; X, F = [], []; up = V((1, 0, 0))
        for i, p in enumerate(P_):
            t = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized(); u = t.cross(up).normalized(); v = u.cross(t); X += [p + (up * math.cos(L.TAU * q / n) * 0.82 + u * math.sin(L.TAU * q / n)) * rs[i] for q in range(n)]
        F = [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(len(P_) - 1) for q in range(n)] + [tuple(reversed(range(n))), tuple(range((len(P_) - 1) * n, len(P_) * n))]; o = A.mesh(name, X, F, mat, smooth=True, sharp=70)
    limb([(0, 0.50, 1.02), (0, 0.42, 1.06), (0, 0.22, 1.04), (0, -0.04, 1.00), (0, -0.26, 1.03), (0, -0.42, 1.08), (0, -0.50, 1.10)], [0.08, 0.175, 0.200, 0.185, 0.195, 0.165, 0.07], white, 14, 'body'); limb([(0, -0.40, 1.12), (0, -0.52, 1.28), (0, -0.62, 1.44), (0, -0.66, 1.56)], [0.155, 0.125, 0.095, 0.075], white, 12); limb([(0, -0.60, 1.58), (0, -0.72, 1.55), (0, -0.86, 1.46), (0, -0.96, 1.38), (0, -0.99, 1.35)], [0.070, 0.088, 0.066, 0.050, 0.030], white, 12); [limb([(x * 0.045, -0.62, 1.63), (x * 0.055, -0.61, 1.72)], [0.022, 0.006], white, 6) for x in (-1, 1)]
    for x, L_ in ((-0.085, [(-0.40, 0.98), (-0.62, 0.84), (-0.66, 0.60), (-0.50, 0.52), (-0.46, 0.47)]), (0.085, [(-0.36, 0.96), (-0.56, 0.72), (-0.74, 0.62), (-0.86, 0.72), (-0.90, 0.70)]), (-0.09, [(0.38, 0.98), (0.44, 0.74), (0.66, 0.60), (0.78, 0.40), (0.82, 0.36)]), (0.09, [(0.42, 0.98), (0.56, 0.78), (0.78, 0.72), (0.96, 0.58), (1.00, 0.54)])): limb([(x, *q) for q in L_], [0.090, 0.060, 0.040, 0.032, 0.036], white, 8); limb([(x, *L_[-1]), (x, L_[-1][0] * 2 - L_[-2][0], L_[-1][1] * 2 - L_[-2][1])], [0.040, 0.046], gold, 8)
    limb([(0, 0.50, 1.10), (0, 0.66, 1.10), (0, 0.78, 0.94), (0, 0.80, 0.74), (0, 0.74, 0.60)], [0.035, 0.060, 0.070, 0.055, 0.012], mane, 8); [limb([(0.02 * (i % 2 * 2 - 1), -0.52 - 0.020 * i + 0.07, 1.68 - 0.085 * i + 0.0), (0.05 * (i % 2 * 2 - 1), -0.42 - 0.018 * i + 0.07, 1.60 - 0.085 * i), (0.07 * (i % 2 * 2 - 1), -0.40 - 0.010 * i + 0.09, 1.50 - 0.080 * i)], [0.030, 0.036, 0.008], mane, 6) for i in range(5)]
    limb([(0, 0.28, 1.05), (0, 0.10, 1.035), (0, -0.10, 1.025)], [0.215, 0.212, 0.205], saddle, 14, 'saddle'); limb([(0, 0.24, 1.235), (0, 0.16, 1.265), (0, 0.02, 1.225), (0, -0.08, 1.262)], [0.05, 0.075, 0.075, 0.03], gold, 10); A.pipe('rein', [(0.0, -0.94, 1.345), (0.10, -0.66, 1.33), (0.12, -0.30, 1.20), (0.0, -0.08, 1.27), (-0.12, -0.30, 1.20), (-0.10, -0.66, 1.33), (0.0, -0.94, 1.345)], 0.008, gold, 5, 3)
    n = 60; X, F = [], []      # the pole: brass twisted like a rope
    for i in range(n + 1): t = i / n * 26; X += [(0.030 * math.cos(q * L.TAU / 6 + t) * (1.0 if q % 2 else 0.72), 0.030 * math.sin(q * L.TAU / 6 + t) * (1.0 if q % 2 else 0.72), 3.62 * i / n) for q in range(6)]
    F = [(i * 6 + q, i * 6 + (q + 1) % 6, (i + 1) * 6 + (q + 1) % 6, (i + 1) * 6 + q) for i in range(n) for q in range(6)]; A.mesh('pole', X, F, pole, smooth=True, sharp=50); A.turn('foot', [[0.16, 0.0], [0.16, 0.02], [0.05, 0.05], [0.036, 0.09]], 0, 0, 0, pole, 20)


def front(K, T, w, h, gold, velvet, green, black, wine, ivory, moon, r, **_):      # what one sees from the hall: the horse on the left, the billiard table with the tall tower on the right
    n = P.own(K, 'ly_horse', lambda A: horse(A, ivory, gold, wine, K.paint('#8a9aa0', 0.6), gold), solid=[[-0.3, -0.9, 0.3, 0.9, 1.7]]); K.put(n, -3.05, 1.45, h=100, s=1.0)
    cloth = K.mat('wool', tint='#3a3f46')
    def pool(A):
        A.box('bed', -1.02, -0.58, 0.72, 1.02, 0.58, 0.79, cloth, 0.002); [A.box('rail', *q, 0.70, *p, 0.84, black, 0.012) for q, p in (((-1.18, -0.74), (1.18, -0.58)), ((-1.18, 0.58), (1.18, 0.74)), ((-1.18, -0.58), (-1.02, 0.58)), ((1.02, -0.58), (1.18, 0.58)))]; A.box('body', -1.10, -0.66, 0.52, 1.10, 0.66, 0.72, black, 0.01); [A.turn('leg', [[0.055, 0], [0.065, 0.03], [0.045, 0.08], [0.075, 0.30], [0.085, 0.46], [0.09, 0.53]], x, y, 0, black, 12) for x in (-0.92, 0.92) for y in (-0.50, 0.50)]
    t = P.own(K, 'ly_pool', pool, solid=[[-1.18, -0.74, 1.18, 0.74, 0.85]]); K.put(t, 2.95, 1.35, h=180); A = At(K, 2.95, 1.35, 180, 0.791); tower(K, A, 0.25, 0.05, 0, 1.45, 3, r); [A.turn('pool_ball', [[0.0, 0.0], [0.020, 0.009], [0.028, 0.028], [0.020, 0.047], [0.0, 0.057]], x, y, 0, K.paint(c, 0.12, coat=0.6), 12) for x, y, c in ((-0.55, -0.2, '#d8a21f'), (-0.72, 0.12, '#b02a2a'), (-0.4, 0.26, '#274a9a'), (-0.62, -0.02, '#f3efe4'))]
    def tub(A): P.pillow(A, 'seat', -0.33, -0.36, 0.16, 0.33, 0.24, 0.44, velvet, 0.06, (0, 0, 0.02), (4, 4, 2)); n = 14; V, F = [], []; [V.extend([(math.cos(t) * q * 0.42, math.sin(t) * q * 0.36 - 0.02, 0.10), (math.cos(t) * q * 0.43, math.sin(t) * q * 0.38 - 0.02, 0.66 + 0.12 * max(0, math.sin(t)))]) for q in (1.0, 0.80) for t in (math.pi * (-0.12 + 1.24 * i / n) for i in range(n + 1))]; m_ = 2 * (n + 1); [F.extend([(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1), (m_ + 2 * i + 1, m_ + 2 * i + 3, m_ + 2 * i + 2, m_ + 2 * i), (2 * i + 1, 2 * i + 3, m_ + 2 * i + 3, m_ + 2 * i + 1)]) for i in range(n)]; F.extend([(0, 1, m_ + 1, m_), (2 * n + 1, 2 * n, m_ + 2 * n, m_ + 2 * n + 1)]); A.mesh('tub', V, F, velvet, smooth=True, sharp=50); [A.turn('leg', [[0.012, 0], [0.018, 0.12]], x, y, 0, gold, 8) for x in (-0.24, 0.24) for y in (-0.22, 0.18)]
    c = P.own(K, 'ly_tub', tub, solid=[[-0.4, -0.38, 0.4, 0.36, 0.75]])
    for x, y, q in ((-3.75, 3.55, 110), (3.75, 3.55, 250)): K.put(c, x, y, h=q); K.mark('seat', x, y, 0.45, q, sort='chair', at=[x + (0.85 if x < 0 else -0.85), y - 0.25])
    K.put('plant_strelitzia', -4.05, 2.75, h=30, s=0.85); K.put('plant_strelitzia', 4.05, 2.75, h=200, s=0.85); n = P.own(K, 'ly_moon', lambda A: (A.prism('moon', 1, [(0.17 * math.sin(t), 0.17 * math.cos(t) * -1) for t in (math.pi * (-0.62 + 1.24 * i / 16) for i in range(17))] + [(0.14 * math.sin(t), 0.055 + 0.13 * math.cos(t) * -1) for t in (math.pi * (0.55 - 1.10 * i / 14) for i in range(15))], -0.10, -0.03, gold, 0.004), A.turn('dome', [[0.10, -0.10], [0.10, -0.03]], 0, 0, 0, moon, 14, 1), A.face('glow', -0.10, -0.03, 0.10, 0.03, -0.028, moon)))
    for q, x in ((90, -w), (270, w)):
        A = At(K, x, 0, q)
        for a in (0.95, 2.25): e = a if q == 90 else -a; A.put(n, e, 0, 1.95, solid=False); A.lamp('bulb', e, -0.22, 2.02, lm=780, k=2650, r=0.08)


def rear(K, T, w, d, wine, gold, globe, feather, green, trim, black, marble, **_):      # the back wall: a field of dark red with rows of moons, white globes before it, on a low cabinet two lamps like bunches of feathers
    A = At(K, 0, d - 0.02); A.box('field', -1.75, -0.05, 0, 1.75, 0, 3.25, wine, 0.004); A.pic('name', 0, 2.62, 2.1, 0.52, -0.054, glow=0.4); [A.prism('moon', 1, [(x + 0.24 * math.sin(t), 1.95 - 0.24 * math.cos(t)) for t in (math.pi * (-0.55 + 1.10 * i / 16) for i in range(17))] + [(x + 0.20 * math.sin(t), 2.02 - 0.17 * math.cos(t)) for t in (math.pi * (0.5 - 1.0 * i / 14) for i in range(15))], -0.075, -0.052, feather, 0.003) for x in (-1.15, 0.0, 1.15)]
    P.cabinet(A, -1.7, 1.7, 0, 0.92, 0.46, green, gold, [(1, 'pair')] * 4, b=-0.46 - 0.05, pull='knob'); A.box('slab', -1.73, -0.54, 0.92, 1.73, -0.04, 0.95, marble, 0.003, 0); K.block(-1.73, d - 0.56, 1.73, d, 0.95); rnd = random.Random(4)
    def plume(B):
        B.turn('foot', [[0.07, 0], [0.07, 0.015], [0.012, 0.03], [0.010, 0.42]], 0, 0, 0, gold, 14)
        for i in range(34): t = i * 2.4; r_ = 0.05 + 0.16 * math.sqrt((i % 12) / 12); z = 0.62 - 0.35 * r_ + rnd.uniform(-0.02, 0.02); c, q = math.cos(t), math.sin(t); B.quad('plume', [(0.01 * -q, 0.01 * c, 0.40), (r_ * 0.7 * c + 0.05 * -q, r_ * 0.7 * q + 0.05 * c, z), (r_ * 1.35 * c, r_ * 1.35 * q, z - 0.10), (r_ * 0.7 * c - 0.05 * -q, r_ * 0.7 * q - 0.05 * c, z)], K.mat('silk', tint='#eeb0a4', two=1))
    n = P.own(K, 'ly_plume', plume); [(A.put(n, x, -0.28, 0.951, solid=False), A.lamp('bulb', x, -0.28, 1.42, lm=570, k=2700, r=0.10)) for x in (-1.25, 1.25)]; L.goods(A, 'R0', -0.8, 0.8, -0.48, 0.951, 0.36, 0.5, 'gifts')
    for x in (-3.0, -2.35, 2.35, 3.0): K.put('pendant_globe', x, d - 0.9, K.h, solid=False); K.lamp('bulb', x, d - 0.9, K.h - 0.78, lm=670, k=3000, r=0.13)
    K.put('plant_strelitzia', -2.6, d - 0.55, h=10, s=0.9)
    K.put('plant_strelitzia', 2.65, d - 0.55, h=160, s=0.9)


def lamps(K, w, d, h, bulb, black, gold, silver, **_):
    def wavy(A):      # a lamp of cane like a hat with a wavy brim
        n, k = 40, 5; V = [((0.06 + 0.29 * j / k) * math.cos(L.TAU * i / n), (0.06 + 0.29 * j / k) * math.sin(L.TAU * i / n), -0.70 - 0.05 * (j / k) ** 0.5 + 0.055 * (j / k) ** 2 * math.sin(5 * L.TAU * i / n)) for j in range(k + 1) for i in range(n)]; A.mesh('hat', V, [(j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n) for j in range(k) for i in range(n)], K.mat('cane', tint='#d8b98a', two=1), smooth=True, sharp=80); A.pipe('rod', [(0, 0, -0.72), (0, 0, 0)], 0.007, gold, 6, 1); A.turn('neck', [[0.03, -0.78], [0.03, -0.70]], 0, 0, 0, gold, 10); A.turn('bulb', [[0.0, -0.92], [0.030, -0.90], [0.040, -0.86], [0.020, -0.78]], 0, 0, 0, bulb, 10)
    n = P.own(K, 'ly_hat', wavy); [(K.put(n, x, 3.75, h - 0.35, solid=False), K.lamp('spot', x, 3.75, h - 1.22, lm=1600, k=2700, deg=140, soft=0.9, r=0.06)) for x in (-2.1, 2.1)]
    L.cans(K, [(x, y) for y in (1.0, 2.6) for x in (-3.0, -1.0, 1.0, 3.0)], h - 0.35, lm=1950, k=2900); [K.lamp('spot', 2.35 * math.sin(t), CY + 2.35 * math.cos(t), 3.0, lm=1600, k=2850, deg=74, soft=0.8, r=0.05, aim=(1.75 * math.sin(t), CY + 1.75 * math.cos(t), 0.9)) for t in (L.TAU * (i + 0.5) / 9 for i in range(9))]; [K.lamp('bulb', 1.9 * math.sin(t), CY + 1.9 * math.cos(t), 2.62, lm=850, k=2650, r=0.10) for t in (L.TAU * i / 6 for i in range(6))]
    A = At(K, -1.0, CY - 2.22); A.turn('stand', [[0.15, 0], [0.15, 0.03], [0.07, 0.07], [0.05, 0.14], [0.085, 0.26], [0.050, 0.36], [0.040, 0.44], [0.075, 0.58], [0.045, 0.70], [0.040, 0.90], [0.10, 0.97], [0.17, 0.99], [0.17, 1.01], [0.0, 1.01]], 0, 0, 0, silver, 22); K.block(-1.15, CY - 2.37, -0.85, CY - 2.07, 1.0)
