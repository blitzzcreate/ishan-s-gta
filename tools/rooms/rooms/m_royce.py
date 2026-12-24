# A small store for chocolate in boxes, after its photograph: white portal, dark brown floor, a ceiling of white tiles that ends in a black gap, and a back wall of white relief like ripples in sand with the name before it, lit from behind. A black counter with two tills, before it a white one with a pile of
# red and pink boxes; on the left a low cold case, on the right boards with boxes and tins, a corner that stands out with cards. What lies on the boards is put there by the page (87_stocked_home.js).
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('royce', deep=8.6, h=3.6, seed=67, door=(-1.6, 1.6))
LOOKS = [dict(id='own', suits=['royce'], nameInk='#1f2f6b', letters=1)]


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('wood_floor_dark', tint='#a08f86', rough=0.55), wall=K.paint('#f3ece4', 0.7), white=K.paint('#f7f5f1', 0.4), tile=K.mat('ceiling_tile'), black=K.paint('#121214', 0.45), relief=K.paint('#efe6da', 0.55), steel=K.paint('#c9ccd0', 0.25, 1.0), glow=K.glow('#dfe8ff', 5.0), line=K.glow('#fff3e2', 6.0), pane=K.glass('#eef6f8'))
    for part in (shell, wave, counters, cold, boards, lamps): part(**m)
    L.ways(K, [(0, 0), (-0.55, 1.6), (-0.55, 3.6), (0.75, 3.7), (0.75, 1.9), (0, 0)], [(-0.55, 3.6), (-0.62, 4.4)], staff=[(0.75, 3.7), (1.06, 4.3), (1.06, 5.6), (1.45, 6.1), (1.45, 7.2), (-1.2, 7.2)]); L.about(K, (-0.6, 2.7, 270)); K.mark('staff', 0, 0, 0, 0, top='#1f2f6b', legs='#1c1c20', apron='#f2efe9'); P.tidy(K); P.wear(K, much=0.06)
    K.cam('a', (0.3, 0.3, 1.60), (-0.2, 7.0, 1.35), 17); K.cam('b', (-0.8, 3.4, 1.60), (2.2, 2.8, 1.2), 18); K.cam('c', (0.8, 3.5, 1.60), (-1.6, 1.6, 0.9), 18)


def shell(K, T, w, d, h, f, floor, wall, white, tile, black, **_):
    L.shell(K, s, floor, wall, black, skirt=white, skirt_h=0.10); P.sheet(K, 'tiles', -w, 0, w, 5.15, h - 0.42, tile, False); T.box('edge', -w, 5.15, h - 0.46, w, 5.20, h, white, 0.002); T.box('beam', -w, 6.35, 2.62, w, 6.62, 2.98, white, 0.004); L.back_door(At(K, 0, d), f, 1.62, white, white, sign=False); P.exit_sign(At(K, 0, 5.15), f, 0.1, 2.93); P.smoke(K, f, 0.4, 2.6, h - 0.42); P.camera(K, f, -1.2, 0.7, h - 0.42)
    for a in (0.6 * i - 1.8 for i in range(7)): T.box('grid', a - 0.008, 0, h - 0.424, a + 0.008, 5.15, h - 0.419, white, 0)
    for y in (0.6 * i + 0.3 for i in range(9)): T.box('grid', -w, y - 0.008, h - 0.4245, w, y + 0.008, h - 0.4195, white, 0)


def wave(K, w, d, relief, white, glow, black, **_):      # the wall behind the tills: row over row of long shallow ripples, each row shifted by half a ripple
    A = At(K, 0, d - 0.55); a0, a1, c0, c1 = -w, 1.08, 0.0, 2.62; n, k, rows = 28, 4, 24; V, F = [], []; dz = (c1 - c0) / rows
    for j in range(rows):
        b = len(V)
        for i in range(n + 1):
            u = i / n * 5.0 + (0.5 if j % 2 else 0.0); q = 0.5 + 0.5 * math.cos(u * L.TAU); x = a0 + (a1 - a0) * i / n; V += [(x, -0.004, c0 + dz * j), (x, -0.012 - 0.030 * q, c0 + dz * (j + 0.38)), (x, -0.006, c0 + dz * (j + 1))]
        F += [(b + 3 * i + e, b + 3 * i + 3 + e, b + 3 * i + 4 + e, b + 3 * i + 1 + e) for i in range(n) for e in (0, 1)]
    A.mesh('ripples', V, F, relief, smooth=True, sharp=80); A.box('top', a0, -0.04, c1, a1, 0.02, c1 + 0.03, white, 0.002); A.box('side', a1, -0.04, 0, a1 + 0.05, 0.55, c1 + 0.03, white, 0.003); K.block(a0, d - 0.6, a1 + 0.05, d, 2.65)
    A.box('halo', -1.62, -0.075, 1.90, 0.42, -0.060, 2.22, glow, 0); A.box('board', -1.66, -0.10, 1.86, 0.46, -0.080, 2.26, white, 0.006); A.pic('name', -0.60, 2.06, 1.95, 0.34, -0.1015); A.lamp('panel', -0.6, -0.16, 2.06, lm=720, k=5500, w=1.9, d=0.3, aim=(-0.6, 0.4, 2.06)); P.strip_light(A, a0 + 0.2, a1 - 0.1, -0.42, 2.58, lm=900, k=3300, aim=16)


def counters(K, T, white, black, steel, **_):
    A = At(K, 0, 5.65); A.box('body', -1.70, 0.02, 0.08, 0.70, 0.62, 0.92, black, 0.004); A.box('gap', -1.68, 0.012, 0.56, 0.68, 0.021, 0.572, steel, 0); A.box('top', -1.72, 0.0, 0.92, 0.72, 0.64, 0.95, black, 0.004, 0); K.block(-1.72, 5.65, 0.72, 6.29, 0.96); K.wall([(-2.25, 6.0), (-1.7, 6.0)], 0, 0.95)
    A.put('till_shop', -1.05, 0.36, 0.951, 0, solid=False); A.put('till_shop', 0.32, 0.36, 0.951, 0, solid=False); A.put('card_reader', -0.72, 0.14, 0.951, 172, solid=False); A.mark('order', -0.9, -0.50, 0.95, 0, at=[-0.9, 0.14]); A.mark('stand', -0.9, 1.02, 0, 180, role='clerk', counter=0.95); L.queue(K, -0.9, 5.15, 0, 1)
    B = At(K, 0, 4.75); B.box('front', -0.58, 0.0, 0.0, 0.70, 0.48, 1.08, white, 0.005); B.box('joint', 0.055, -0.0012, 0.02, 0.061, 0.002, 1.06, steel, 0); K.block(-0.58, 4.75, 0.70, 5.23, 1.1); L.goods(B, 'G0', -0.54, 0.66, 0.03, 1.081, 0.42, 0.62, 'pile'); L.rack(B, 'G0', 0.06, -0.02, 1.1, 1.28, 'table', (0.06, 0.24))


def cold(K, w, white, steel, pane, line, black, **_):      # along the left wall, as low as a chest: what must stay cool lies in it under glass
    A = At(K, -w, 0, 90); a0, a1 = 1.45, 4.25; A.box('body', a0, -0.62, 0.06, a1, 0, 0.74, white, 0.008); A.box('toe', a0 + 0.03, -0.57, 0, a1 - 0.03, 0, 0.06, black, 0); A.box('rim', a0, -0.64, 0.74, a1, 0, 0.78, steel, 0.004, 0); A.block(a0, -0.64, a1, 0, 1.05); [A.box('end', a, -0.62, 0.78, a + 0.02, 0, 1.02, white, 0.003) for a in (a0, a1 - 0.02)]; A.quad('pane', [(a0 + 0.02, -0.62, 0.79), (a1 - 0.02, -0.62, 0.79), (a1 - 0.02, -0.40, 1.02), (a0 + 0.02, -0.40, 1.02)], pane); A.box('back', a0, -0.40, 1.01, a1, 0, 1.04, white, 0.003); A.box('line', a0 + 0.04, -0.41, 1.00, a1 - 0.04, -0.39, 1.01, line, 0)
    for i in range(2): u = (a1 - a0) / 2; L.goods(A, 'C%d' % i, a0 + u * i + 0.05, a0 + u * (i + 1) - 0.05, -0.56, 0.782, 0.50, 0.16, 'cold'); L.rack(A, 'C%d' % i, a0 + u * (i + 0.5), -0.66, 0.9, 1.3, 'case')
    A.lamp('panel', (a0 + a1) / 2, -0.30, 0.99, lm=450, k=4500, w=2.5, d=0.05)


def boards(K, w, white, line, wall, steel, **_):      # on the right: boards with nothing under them but a line of light, a drawer below; then the wall comes forward
    A = At(K, w, 0, 270); n, u = 2, 1.38; a0 = -4.05; A.box('box', a0, -0.42, 0.30, a0 + n * u, 0, 0.72, white, 0.005); A.block(a0, -0.42, a0 + n * u, 0, 2.3)
    for z in (0.721, 1.18, 1.62, 2.06, 2.50):
        if z > 1: A.box('board', a0, -0.32, z - 0.03, a0 + n * u, 0, z, white, 0.003, 0); A.box('line', a0 + 0.03, -0.30, z - 0.036, a0 + n * u - 0.03, -0.288, z - 0.030, line, 0)
        for i in range(n): L.goods(A, 'A%d' % i, a0 + u * i + 0.03, a0 + u * (i + 1) - 0.03, -0.31 if z > 1 else -0.40, z + 0.001, 0.29 if z > 1 else 0.36, 0.38 if z < 2.4 else 0.5, 'high' if z > 2.4 else None)
    for i in range(n): L.rack(A, 'A%d' % i, a0 + u * (i + 0.5), -0.44, 1.25, u)
    B = At(K, 1.42, 0, 270); T = At(K); T.box('corner', 1.42, 4.35, 0, w + 0.01, 5.62, 3.2, wall, 0.004, caps=(0, 0)); K.block(1.42, 4.35, w, 5.62, 3.2)
    for z in (1.22, 1.62): B.box('board', -5.45, -0.14, z - 0.025, -4.55, 0, z, white, 0.003, 0); L.goods(B, 'A2', -5.42, -4.58, -0.13, z + 0.001, 0.12, 0.3, 'cards')
    P.strip_light(A, a0 + 0.1, a0 + n * u - 0.1, -0.62, 3.0, lm=1070, k=3350, aim=24)


def lamps(K, h, **_):
    L.cans(K, [(x, y) for y in (0.9, 2.1, 3.3, 4.5) for x in (-1.2, 0.0, 1.2)], h - 0.42, lm=970, k=3350); S.spots(K, [(-1.2, 5.6), (0.3, 5.6), (-0.6, 7.2)], h, K.paint('#1a1a1c', 0.5), lm=1070, k=3300, deg=64); K.lamp('panel', 0, 2.8, h - 0.6, lm=1220, k=3400, w=3.0, d=3.6)
