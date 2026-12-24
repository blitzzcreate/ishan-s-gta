# The store for things from the state, on the lower floor, after a photograph of it: wide open to the concourse. A polished brown floor, everything overhead black, with rails of spots and clusters of flat white lamps like water lilies; on the left a wall of white shelves in bays, lit inside, under a deep white cornice, on the right wooden ones;
# salmon in tins, jam, honey, coffee, chocolate in rows; in the middle old tables, a cart with two wheels, barrels, glass blown into flames on a dark block. At the back a dark red wall over the counter.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S, toys as T
from dining import to

DEEP, H = 16.5, 3.9; Q = S.store('made_in_washington', DEEP, door=(-2.95, 2.05)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=101, front=Q['front'], panes=[], outline=Q['P'])
LOOKS = [dict(id='state', suits=['gifts'], art1='mountain', art2='harbor', art3='map', art4='ad_flame', letters=0, nameInk='#f4ead6', st_words=dict(art='st_words', text=''), word=dict(ink='#f0dcb6', face='mont', size=0.60))]
BW, ZS = 1.36, (0.42, 0.80, 1.18, 1.56, 1.94)
FOOD = [('eb_tins_a', 0.30, 'Smoked salmon in a tin', 14), ('eb_tins_b', 0.30, 'Cherry jam', 9), ('eb_tins_c', 0.30, 'Coffee, dark roast', 17), ('eb_tins_d', 0.30, 'Sea salt caramels', 15), ('eb_tins_e', 0.30, 'Huckleberry tea', 11), ('eb_tins_f', 0.30, 'Apple cider mix', 10), ('eb_tins_g', 0.30, 'Wildflower honey', 13), ('eb_tins_h', 0.30, 'Shortbread', 12)]
GLAZE = ('#3f6f78', '#e5dcc8', '#8a5a3a', '#6d8a5e', '#b98a4a', '#2f4858'); CRAFT = [q for i in range(6) for q in (('eb_pot_bowl', 0.27, 'Bowl, stoneware', 48, GLAZE[i]), ('plush_orca', 0.26, 'Orca, soft', 26, '#22262e'), ('eb_pot_vase', 0.16, 'Small vase', 36, GLAZE[(i + 2) % 6]), ('eb_pot_cup', 0.15, 'Cup, stoneware', 26, GLAZE[(i + 4) % 6]), ('eb_pot_candle', 0.11, 'Candle, cedar', 24, GLAZE[(i + 1) % 6]), ('plush_salmon', 0.26, 'Salmon, soft', 19, '#e58a72'), ('eb_pot_plate', 0.27, 'Plate, stoneware', 36, GLAZE[(i + 3) % 6]))]


def build(K):
    f = P.fixtures(K); m = dict(floor=K.mat('wood_floor', tint='#b08a66', rough=0.55), night=K.paint('#161517', 0.8, name='night'), white=K.paint('#f4f0e6', 0.5, name='white'), glow=K.paint('#fbf3e0', 0.6), wood=K.mat('wood_oak', tint='#b98550', rough=1.0), old=K.mat('wood_slab', tint='#a87b52', rough=1.1), dark=K.paint('#26221f', 0.5), red=K.paint('#3a1716', 0.6, name='red'), led=K.glow('#ffeccb', 3.0), metal=K.paint('#5a5550', 0.45, 0.7), lily=K.glow('#fff0d8', 2.6), brass=K.mat('brass', tint='#c9a25c'))
    S.shell(K, Q['P'], m['floor'], {1: m['white'], 2: m['red'], 3: m['white']}, m['night'], Q['closed'], H=H); K.box('band', -W, 0, 2.95, -W + 0.02, DEEP, H, m['night']); K.box('band', W - 0.02, 0, 2.95, W, DEEP, H, m['night'])
    left(K, m); right(K, m); middle(K, m); desk(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.06); P.tidy(K)
    K.cam('a', (0.0, -4.8, 1.6), (0.0, 8.0, 1.45), 25); K.cam('b', (0.9, 1.0, 1.58), (-4.4, 5.6, 1.3), 21); K.cam('c', (-1.6, 5.6, 1.55), (4.0, 9.6, 1.15), 23); K.cam('d', (-2.2, 6.0, 1.5), (-4.4, 6.1, 1.25), 28); K.cam('e', (2.0, 13.6, 1.6), (-1.0, 1.0, 1.15), 22)


def left(K, m):      # white bays, a cupboard below, a cornice above; light comes from under the cornice
    def bay(K):
        a, d = BW / 2, 0.40; [K.box('side', x0, -d, 0, x0 + 0.05, 0, 2.62, m['white'], 0.003, 1) for x0 in (-a, a - 0.05)]; K.box('back', -a + 0.05, -0.012, 0.40, a - 0.05, 0, 2.62, m['glow']); K.box('low', -a + 0.05, -d + 0.02, 0.08, a - 0.05, 0, 0.40, m['white'], 0.003, 1); K.box('toe', -a, -d + 0.06, 0, a, 0, 0.08, m['dark']); [K.box('board', -a + 0.05, -d + 0.02, z - 0.03, a - 0.05, -0.012, z, m['white'], 0.002, 1) for z in ZS]
        K.box('cornice', -a, -d - 0.05, 2.46, a, 0, 2.70, m['white'], 0.012, 3); [K.box('led', -a + 0.08, -d + 0.06, z - 0.035, a - 0.08, -d + 0.075, z - 0.0305, m['led']) for z in ZS[1:]]; K.box('led', -a + 0.08, -d + 0.06, 2.452, a - 0.08, -d + 0.08, 2.4595, m['led'])
    K.own('mw_bay', bay, solid=[[-BW / 2, -0.42, BW / 2, 0, 2.7]]); T.wall_of(K, 'mw_bay', (-W, 1.35), 270, 10, BW, ZS, lambda i, j: FOOD[(i + j) % 8:] + FOOD[:(i + j) % 8] if (i + j) % 4 else T.turn(CRAFT, i * 4 + j), 'L', 0.40, back=0.12, lm=1500, k=3200, high=2.44, pile=0.85)


def right(K, m):      # wooden shelves between posts, two pictures of the state
    S.bay(K, 'mw_wood', BW, 2.30, (0.14, 0.56, 0.98, 1.38, 1.76), m['wood'], m['dark'], deep=0.36, side=0.04, top=0.05, foot=0.10, toe=m['dark'], board=0.034); T.wall_of(K, 'mw_wood', (W, 4.2 + 6 * BW), 90, 6, BW, (0.14, 0.56, 0.98, 1.38, 1.76), lambda i, j: T.turn(CRAFT, i * 5 + j * 3) if (i + j) % 2 else FOOD, 'R', 0.36, lm=950, k=3100, high=2.6, pile=0.85)
    D.picture(K, 'print', 'art1', (W, 3.9), (W, 2.3), 1.15, 2.25, out=0.02, frame=m['wood'], wide=0.05); D.picture(K, 'print', 'art3', (W, 14.6), (W, 13.0), 1.15, 2.25, out=0.02, frame=m['wood'], wide=0.05)


def middle(K, m):
    def t(K, w=1.7, d=0.82, h=0.77): D.plank(K, 'top', -w / 2, -d / 2, h - 0.05, w / 2, d / 2, h, m['old'], 0.010, 2, axis=0); [K.turn('leg', [[0.028, 0], [0.034, 0.03], [0.026, 0.08], [0.038, 0.30], [0.040, 0.44], [0.028, 0.52], [0.042, 0.56], [0.042, h - 0.05]], x, y, 0, m['old'], 14) for x in (-w / 2 + 0.09, w / 2 - 0.09) for y in (-d / 2 + 0.09, d / 2 - 0.09)]; K.box('apron', -w / 2 + 0.08, -d / 2 + 0.08, h - 0.15, w / 2 - 0.08, d / 2 - 0.08, h - 0.05, m['old'], 0.002, 1)
    K.own('mw_table', t, solid=[[-0.85, -0.41, 0.85, 0.41, 0.77]]); small = [q for q in FOOD + CRAFT if q[1] < 0.2 or 'tins' in q[0]]
    def crate(K): [D.plank(K, 'slat', *q, m['old'], 0.003, axis=a) for q, a in [((-0.32, s * 0.20 - 0.008, z, 0.32, s * 0.20 + 0.008, z + 0.09), 0) for s in (-1, 1) for z in (0.0, 0.105)] + [((s * 0.32 - 0.008, -0.20, z, s * 0.32 + 0.008, 0.20, z + 0.09), 1) for s in (-1, 1) for z in (0.0, 0.105)] + [((-0.31, -0.195, 0.10, 0.31, 0.195, 0.115), 0)]]
    K.own('mw_crate', crate)
    def table(i, x, y, h=90):      # a crate or two on it with the tall things in them, small ones laid out before
        K.put('mw_table', x, y, h=180 + h)
        for s in (-0.42, 0.42): c = to(x, y, h, 0.0, s); K.put('mw_crate', *c, 0.77, h=h + 180, solid=False); T.heap(K, *c, 0.885, 0.62, 0.30, T.turn([CRAFT, FOOD, CRAFT + FOOD][(i + (s > 0)) % 3], i * 3 + (s > 0)), None, h, 1)
        for s in (0, 180): g = (h + s) % 360; T.heap(K, *to(x, y, g, -0.31), 0.77, 1.56, 0.17, T.turn(small, i * 5 + s // 90), 'T%d%s' % (i, 'ab'[s > 0]), g, 1)
    A = 2.18; [table(i, x, y) for i, (x, y) in enumerate(((-A, 4.7), (0.0, 5.0), (A, 6.0), (-A, 7.2), (0.0, 7.6), (A, 8.6), (-A, 9.8), (0.0, 10.2), (A, 11.2)))]
    # tongues of glass that lick up from a dark block on a white stage, in the corner of the window
    def flames(K, n=19):
        import random; q = random.Random(7); V, F, U, k, M = [], [], [], 7, 16
        for i in range(n):
            a, d = i * 2.39996, 0.035 + 0.17 * math.sqrt(i / n); x, y = d * math.cos(a), d * 0.8 * math.sin(a); h = q.uniform(0.62, 1.16) * (1.0 - 0.9 * d); ph, sw, out = q.uniform(0, 6.28), q.uniform(0.05, 0.10), q.uniform(0.10, 0.30); c, s = math.cos(ph), math.sin(ph); j0 = len(V)
            for j in range(M + 1): t = j / M; rr = 0.024 * (1 - t) ** 0.62 * (0.72 + 0.42 * math.sin(math.pi * min(1, t * 1.6))) + 0.0012; w = sw * (0.25 + t) * math.sin(5.6 * t + ph); o = out * t ** 1.7; hook = 0.10 * max(0.0, t - 0.80) / 0.2; u, v = x + o * math.cos(a) + w * c + hook * math.cos(a), y + o * math.sin(a) + w * s + hook * math.sin(a); z = h * (t - 0.35 * max(0.0, t - 0.88)); V += [(u + rr * math.cos(b / k * 6.2832), v + rr * 0.7 * math.sin(b / k * 6.2832), z) for b in range(k)]; U += [((i * 0.37 + b / k * 0.12) % 0.88 + 0.01, min(0.995, 0.03 + 0.95 * t)) for b in range(k)]
            F += [(j0 + j * k + b, j0 + j * k + (b + 1) % k, j0 + (j + 1) * k + (b + 1) % k, j0 + (j + 1) * k + b) for j in range(M) for b in range(k)]
        o = K.add('flame', V, F, K.slot('art4', 0.25, 1.0, 0.06, 0.55), uv=False); L = o.data.uv_layers.new(name='UVMap'); [setattr(L.data[l.index], 'uv', U[l.vertex_index]) for l in o.data.loops]; K.smooth(o, 80)
    K.own('mw_flames', flames); x, y = 3.38, 0.80; K.box('stage', x - 0.82, y - 0.52, 0, x + 0.80, y + 0.46, 0.17, m['white'], 0.006, 2); K.box('stage_block', x - 0.10, y - 0.27, 0.17, x + 0.46, y + 0.27, 0.72, K.paint('#4a4d52', 0.45, coat=0.2, name='block'), 0.006, 2); K.put('mw_flames', x + 0.18, y, 0.72, h=20, solid=False); K.box('stage_low', x - 0.66, y - 0.22, 0.17, x - 0.30, y + 0.14, 0.45, m['white'], 0.005, 2); K.put('eb_pot_vase', x - 0.48, y - 0.04, 0.45, h=180, s=1.7, solid=False, tint='#c8432c'); K.block(x - 0.82, y - 0.52, x + 0.8, y + 0.46, 1.7)
    for i, (x, y) in enumerate(((2.75, 2.05), (3.50, 2.55), (2.35, 3.05))):      # barrels with a round of tins on each
        K.put('barrel_old', x, y, h=40 * i); z = 0.92; [K.put('eb_tins_' + 'cgae'[(i + q) % 4], x + (q - 0.5) * 0.02, y + (q - 0.5) * 0.26, z, h=180 + 12 * i, solid=False) for q in range(2)]
    for x, y, h in ((-3.35, 0.95, 0),): K.put('rack_cards', x, y)
    ball = [[0.001, 0.0]] + [[0.17 * math.sin(q), 0.17 - 0.17 * math.cos(q)] for q in [math.pi * i / 14 for i in range(1, 14)]] + [[0.001, 0.34]]; K.own('mw_ball', lambda K: (K.turn('ball', ball, 0, 0, 0, K.paint('#e4e8ea', 0.03, 1.0, name='mirror'), 28), K.pipe('wire', [(0, 0, 0.34), (0, 0, 1.3)], 0.002, m['metal'], 5, res=1)))      # balls like mirrors on wires over the windows
    for x, y, z in ((2.55, 0.75, 2.60), (3.85, 0.55, 2.48), (-3.70, 0.60, 2.55)): K.put('mw_ball', x, y, z, solid=False)
    x, y = -1.35, 2.35      # a cart: two spoked wheels, a tray, two handles; apples of glass and boxes in it
    D.plank(K, 'cart', x - 0.52, y - 0.34, 0.66, x + 0.52, y + 0.34, 0.70, m['old'], 0.004, axis=0); [D.plank(K, 'cart_rim', *q, m['old'], 0.004, axis=a) for q, a in (((x - 0.52, y - 0.36, 0.66, x + 0.52, y - 0.33, 0.84), 0), ((x - 0.52, y + 0.33, 0.66, x + 0.52, y + 0.36, 0.84), 0), ((x - 0.54, y - 0.36, 0.66, x - 0.51, y + 0.36, 0.84), 1), ((x + 0.51, y - 0.36, 0.66, x + 0.54, y + 0.36, 0.84), 1))]; K.block(x - 0.56, y - 0.45, x + 0.56, y + 0.45, 0.85)
    for s in (-1, 1): r = 0.33; K.pipe('wheel', [(x + r * math.cos(a), y + s * 0.42, r + 0.012 + r * math.sin(a)) for a in [i / 24 * 2 * math.pi for i in range(24)]], 0.016, m['old'], 8, cyclic=True, res=1); [K.pipe('spoke', [(x, y + s * 0.42, r + 0.012), (x + r * math.cos(a), y + s * 0.42, r + 0.012 + r * math.sin(a))], 0.009, m['old'], 6, res=1) for a in [i / 10 * 2 * math.pi for i in range(10)]]; K.pipe('shaft', [(x + 0.5, y + s * 0.30, 0.70), (x + 1.05, y + s * 0.30, 0.78)], 0.018, m['old'], 8, res=1); D.plank(K, 'cart_leg', x + 0.44, y + s * 0.28 - 0.02, 0, x + 0.48, y + s * 0.28 + 0.02, 0.66, m['old'], 0.003, axis=2)
    K.pipe('axle', [(x, y - 0.44, 0.342), (x, y + 0.44, 0.342)], 0.012, m['metal'], 8, res=1); T.heap(K, x, y, 0.70, 0.96, 0.58, FOOD[1:], 'K', 0, 2)


def desk(K, m):
    S.desk(K, -1.7, 13.2, 1.9, 13.85, 0, m['wood'], m['old'], m['dark'], tills=(-0.8, 1.0), high=0.98); [K.box('groove', -1.7 + 0.3 * i, 13.196, 0.10, -1.694 + 0.3 * i, 13.2, 0.92, m['dark']) for i in range(1, 12)]; S.heading(K, 'Made here', 0.0, DEEP, 0, 2.30, 0.34, out=0.004); S.fill(K, (-2.1, DEEP - 0.2), 0, 0.94, 4.2, FOOD); K.box('low', -2.3, DEEP - 0.42, 0.08, 2.3, DEEP, 0.90, m['wood'], 0.004); K.box('low_top', -2.32, DEEP - 0.44, 0.90, 2.32, DEEP, 0.94, m['old'], 0.005, 2); K.block(-2.3, DEEP - 0.42, 2.3, DEEP, 0.94); [D.plank(K, 'shelf', -2.3, DEEP - 0.26, z - 0.035, 2.3, DEEP, z, m['wood'], 0.003, axis=0) for z in (1.50, 1.95)]; [S.fill(K, (-2.1, DEEP - 0.13), 0, z, 4.2, L) for z, L in ((1.50, CRAFT), (1.95, FOOD[3:] + FOOD[:3]))]; P.door(P.At(K, 3.35, DEEP, 180), -0.45, 0.45, 2.10, m['red'], m['metal'], frame=m['dark'])


def overhead(K, m, f):      # rails with spots, ducts one hardly sees, and flat white lamps in clusters of five
    lens = K.glow('#ffe2b6', 13)
    def lily(K):
        K.pipe('rod', [(0, 0, 0.10), (0, 0, 1.30)], 0.008, m['brass'], 8, res=1); K.turn('hub', [[0.001, 0.04], [0.05, 0.05], [0.05, 0.09], [0.012, 0.12]], 0, 0, 0, m['brass'], 20)
        for i in range(5): a = i / 5 * 2 * math.pi; r = (0.34, 0.27, 0.36, 0.25, 0.31)[i]; x, y, z = r * math.cos(a), r * math.sin(a), (0.0, -0.07, 0.05, -0.03, 0.09)[i]; K.pipe('arm', [(0, 0, 0.07), (x, y, z + 0.055)], 0.006, m['brass'], 6, res=1); K.turn('pad', [[0.001, z - 0.035], [0.07, z - 0.032], [0.125, z - 0.018], [0.142, z], [0.125, z + 0.020], [0.07, z + 0.034], [0.012, z + 0.045]], x, y, 0, m['lily'], 22)
    K.own('mw_lily', lily)
    for x, y in ((1.1, 3.4), (-1.1, 5.9), (1.1, 7.9), (-1.1, 9.9), (0.4, 12.2)): K.put('mw_lily', x, y, H - 1.30, solid=False); K.lamp('bulb', x, y, H - 1.32, lm=4200, k=3150, r=0.22)
    lay = lambda x, L: P.track(K, (x, 0.8), (x, 15.4), H - 0.25, [((y - 0.8) / 14.6, (a, b, z), 1.0, d) for y, a, b, z, d in L], m['night'], lens, lm=4600, k=3250, deg=42, top=H)
    lay(-2.3, [(1.8 + i * 1.36, -W + 0.3, 2.0 + i * 1.36, (1.3, 0.9, 1.6)[i % 3], 46) for i in range(10)]); lay(2.6, [(1.0, 3.5, 0.80, 1.2, 34), (1.4, 3.2, 0.80, 0.6, 34), (2.2, 3.1, 2.4, 0.9, 42), (3.1, W, 3.1, 1.7, 40), *[(4.8 + i * 1.36, W - 0.3, 4.9 + i * 1.36, (1.2, 0.8, 1.5)[i % 3], 46) for i in range(6)], (13.8, W, 13.8, 1.7, 40)]); lay(0.2, [(1.4, -1.35, 2.35, 0.8, 42), (2.2, 0.6, 2.6, 0.0, 54), (3.9, 0.0, 4.6, 0.8, 42), (5.4, 0.0, 5.4, 0.8, 42), (6.5, 0.0, 7.2, 0.8, 42), (8.0, 0.0, 8.0, 0.8, 42), (9.2, 0.0, 9.8, 0.8, 42), (10.8, 0.0, 10.6, 0.8, 42), (12.4, -0.8, 13.4, 0.9, 42), (12.9, 1.0, 13.4, 0.9, 42), (14.4, -0.9, 16.4, 1.5, 48), (14.9, 1.0, 16.4, 1.5, 48)])
    lay(-1.1, [(y + s, -2.18, y, 0.8, 44) for y in (4.7, 7.2, 9.8) for s in (-0.6, 0.6)]); lay(1.3, [(y + s, 2.18, y, 0.8, 44) for y in (6.0, 8.6, 11.2) for s in (-0.6, 0.6)])
    A = P.At(K, 0, 0, 180, 0); P.duct(A, [(-1.1, -0.5, 3.62), (-1.1, -16.0, 3.62)], 0.18, m['night'], m['night'], hang=H); [K.pipe('pipe', [(x, 0.3, H - 0.10), (x, DEEP - 0.2, H - 0.10)], 0.022, m['night'], 8, res=1) for x in (-3.4, 3.5)]; [P.sprinkler(K, f, x, y, H - 0.1) for x, y in ((-3.4, 4.0), (3.5, 7.0), (-3.4, 10.0))]; P.camera(K, f, -2.0, 12.8, H - 0.1); P.exit_sign(P.At(K, 3.35, DEEP, 180), f, 0, 2.32)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#efe9dc', legs='#34363c', apron='#4a2a22')
    W_ = S.way(K); X, Y = (-3.35, -1.09, 1.09, 3.35), (3.4, 6.3, 8.9, 12.25); W_((-0.45, 0), (-0.2, 1.4), (0.2, 2.6), (1.09, 3.4)); W_((-0.45, 0), (-2.4, 1.2), (-2.8, 2.4), (-3.35, 3.4)); W_((0.2, 2.6), (0.0, 3.6), (-1.09, 3.4)); [W_(*[(x, y) for y in Y]) for x in X[:3]]; W_((3.35, 4.0), *[(3.35, y) for y in Y[1:]]); [W_(*[(x, y) for x in X]) for y in Y[1:]]; W_((-1.09, 3.4), (-3.35, 3.4)); W_((1.09, 3.4), (1.6, 4.0), (3.35, 4.0)); W_((-2.0, 14.9), (2.4, 14.9), staff=1)
    for x, y, h in ((-3.4, 3.9, 270), (-3.4, 6.8, 270), (-3.4, 10.4, 270), (3.4, 5.8, 90), (3.4, 9.6, 90), (-1.05, 7.9, 90), (1.1, 5.2, 270), (1.1, 11.0, 90)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', -0.8, 11.7, 0, 0, role='queue', n=1); K.mark('stand', 1.35, 1.7, 0, 200, role='clerk')
