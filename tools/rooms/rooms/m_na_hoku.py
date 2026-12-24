# The jeweler from the islands behind a wall of night blue tiles, after a photograph through its arch: a deep narrow store in gold and dark brown, and at its end, as wide as the room, a beach at sunset with palms; dark beams hang from the ceiling before it. Black glass cases with lit white insides on both sides and one across the middle with a round mirror on it, warm walls of golden plaster between posts of dark wood, lamps like torches;
# in the cases gold flowers, pearls and stones the color of the sea. The window to the left of the arch belongs to the store front.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('na_hoku', 10.6, 3.4, 67, [-0.30, 2.05], filled=0); H, W, D = ROOM['h'], 2.93, 10.6; LOOKS = [dict(id='beach', suits=['jeweler'], seat='#5a3a28', metal='#c79c50', nameInk='#f6e2b0')]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), stool_counter=(0.46, 0.48, 0.92), box_gift=(0.09, 0.09, 0.07))
SEA = [('ware_chain', None, None, C.GOLD), ('ware_ear_pearl', None, None, C.GOLD), ('show_ring', 'Gold ring with waves', 780, C.GOLD), ('show_ring_gem', 'Ring with a stone like the sea', 1450, C.GOLD), ('show_bangle', 'Gold bangle with flowers', 1650, C.GOLD), ('ware_ear_drop', None, None, C.ROSE), ('show_bracelet', 'Pearl bracelet', 690, C.SILVER)]


def beach(w=760, h=400):      # a beach at sunset, drawn: a sky from violet to gold, the sun on the water, a dark shore, palms as black shapes
    from PIL import Image, ImageDraw, ImageFilter
    import random, numpy as np
    s = 2; r = random.Random(3); y = np.linspace(0, 1, h * s)[:, None]; x = np.linspace(0, 1, w * s)[None, :]; sky = np.stack([np.interp(y, [0, 0.25, 0.45, 0.60], q) for q in ((0.45, 0.86, 0.99, 1.0), (0.20, 0.42, 0.66, 0.84), (0.24, 0.20, 0.22, 0.42))], -1) * np.ones((1, w * s, 1)); d = np.hypot((x - 0.60) * w / h, y - 0.555); sky += np.exp(-(d / 0.16) ** 2)[..., None] * np.array([0.5, 0.42, 0.25]) + np.exp(-(d / 0.5) ** 2)[..., None] * np.array([0.14, 0.10, 0.02])
    n = lambda k, q: np.asarray(Image.fromarray((np.random.default_rng(q).random((k, max(2, k // 4))) * 255).astype('uint8')).resize((w * s, h * s), Image.BICUBIC)).astype(float) / 255; cl = n(9, 1) * 0.55 + n(21, 2) * 0.3 + n(47, 3) * 0.15; m = np.clip((cl - 0.52) * 5, 0, 1)[..., None] * np.clip((0.52 - y) * 4, 0, 1)[..., None]; sky = sky * (1 - 0.55 * m) + m * 0.55 * np.array([0.52, 0.20, 0.22])
    sea = y > 0.60; wave = np.clip((np.sin(150 * np.sqrt((y - 0.60).clip(0) + 0.002) * 2.2 + 4 * np.sin(x * 7) + 3 * np.sin(x * 19 + 2) + 6 * n(60, 7)) * 0.5 + 0.5) * (0.4 + 1.2 * n(120, 8)), 0, 1); glint = np.exp(-((x - 0.60) / (0.03 + 0.35 * (y - 0.60).clip(0))) ** 2); c = np.array([0.42, 0.20, 0.18]) * (1 - 0.45 * (y - 0.6))[..., None] + (glint * (0.35 + 0.65 * wave))[..., None] * np.array([0.85, 0.60, 0.25]) + (wave * 0.05)[..., None]; a = np.where(sea[..., None], c, sky); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')); g = ImageDraw.Draw(im); q = lambda *p: [(u * s, v * s) for u, v in p]; ink = (28, 14, 14)
    g.polygon(q((0, 300), (70, 306), (190, 326), (330, 350), (520, 372), (760, 380), (760, 400), (0, 400)), fill=(46, 24, 20)); g.polygon(q((640, 240), (690, 226), (730, 214), (760, 210), (760, 242)), fill=(92, 42, 44))
    for bx, by, tx, ty, k in ((58, 320, 118, 78, 1.0), (30, 322, 20, 130, 0.8), (196, 340, 246, 160, 0.72), (706, 390, 652, 96, 0.95), (742, 392, 742, 170, 0.7)):
        P0 = [(bx + (tx - bx) * t + 16 * k * math.sin(t * 2.6), by + (ty - by) * t) for t in (i / 14 for i in range(15))]; [g.line(q(P0[i], P0[i + 1]), fill=ink, width=int(s * k * (10 - 5 * i / 14))) for i in range(14)]
        ex, ey = P0[-1]
        for j in range(10):      # fronds that rise, bend over and hang, with narrow leaves on both sides
            t = math.pi * (-0.10 + 1.20 * j / 9) + r.uniform(-0.10, 0.10); L = k * r.uniform(62, 84); F = [(ex + math.cos(t) * L * u, ey - math.sin(t) * L * u * 0.72 + L * 0.62 * u * u) for u in (i / 14 for i in range(15))]; g.line(q(*F), fill=ink, width=max(2, int(2.2 * s * k)), joint='curve')
            for i in range(2, 15):
                (a0, b0), (u, v) = F[i - 1], F[i]; d = math.hypot(u - a0, v - b0) or 1; c, w_ = (u - a0) / d, (v - b0) / d; l = L * 0.24 * math.sin(math.pi * (0.12 + 0.80 * i / 14)); [g.line(q((u, v), (u + l * (0.72 * c + sx * -0.70 * w_), v + l * (0.72 * w_ + sx * 0.70 * c) + l * 0.25)), fill=ink, width=max(1, int(1.5 * s * k))) for sx in (-1, 1)]
    return im.filter(ImageFilter.GaussianBlur(0.7)).resize((w, h), Image.LANCZOS)


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=K.paint('#1d1614', 0.30, name='ebony'), trim=K.paint('#c79c50', 0.26, 1.0, name='brass_warm'), deck=C.dye(K, 'plush', '#efe6d4'), slide=K.paint('#efe6d4', 0.5, name='slide'), wall=C.dye(K, 'plaster_lime', '#d9ae6c'), wood=C.dye(K, 'wood_mahogany', '#4d2518'), floor=C.dye(K, 'wood_floor_dark', '#6b4c33'), top=K.paint('#d8b98a', 0.7, name='ceil'))
    ST.shell(K, Q['P'], m['floor'], m['wall'], m['top'], [1, 2, 3], H, m['wood'], 0.14); cases(K, m); walls(K, m, f); over(K, m, f); marks(K); C.finish(K, 0.05, staff=('#2f6d74', '#c9b893'), light=0.85)
    K.cam('a', (1.2, -4.6, 1.62), (0.2, 7.0, 1.45), 27); K.cam('b', (0.6, 0.9, 1.62), (-0.6, 9.0, 1.3), 19); K.cam('c', (-0.4, 8.2, 1.62), (0.4, 1.0, 1.2), 19); K.cam('d', (0.0, 5.4, 1.6), (-2.9, 3.6, 1.35), 20)


def cases(K, m):
    kw = dict(z=1.00, deep=0.56, glass=0.26, toe=0.10); C.run(At(K, -1.42, 0, 90), 1.9, 8.1, m, 'L', 1.55, 0, 1.0, clerk_at=0.95, pool=SEA, **kw); C.run(At(K, 1.42, 0, 270), -8.1, -3.3, m, 'R', 1.6, 3, 1.2, clerk_at=0.95, pool=SEA, **kw)
    A = At(K, 0.0, 5.05, 180); C.case(A.at(0, -0.36), -0.58, 0.58, m, None, z=1.04, deep=0.72, glass=0.30, toe=0.10, back='glass', lm=320); C.lay(A, ['show_bust_layers', 'show_bangles', 'show_bust_pearls'], -0.52, 0.52, 0.02, 0.741, (C.GOLD, C.GOLD, C.SILVER)); C.goods(A.at(0, -0.36), 'M', -0.45, 0.45, 0.12, 0.741, C.trinkets(2, 4, 1.0, None, SEA)); B = A.at(0.25, 0.05); B.turn('stem', [[0.0, 1.04], [0.075, 1.04], [0.075, 1.052], [0.012, 1.06], [0.010, 1.22], [0.0, 1.22]], 0, 0, 0, m['trim'], 18); B.turn('disc', [[0.0, 0.0], [0.135, 0.0], [0.145, 0.006], [0.145, 0.02], [0.0, 0.02]], 0, -0.004, 1.36, m['trim'], 28, 1); B.quad('mirror', [(0.132 * math.cos(math.tau * i / 28), -0.0255, 1.36 + 0.132 * math.sin(math.tau * i / 28)) for i in range(28)], m['mirror']); v = B.p(0, -0.03, 1.36); K.mark('mirror', v.x, v.y, v.z, B.deg(180), w=0.26, hh=0.26)
    E = At(K, 0.0, 8.35, 180); C.case(E, -0.75, 1.15, m, C.LOW[1], z=1.0, deep=0.56, glass=0.18, tint=C.GOLD); C.pay(K, E, 0.8, 1.0, 1.0); K.put('stool_counter', -1.12, 2.68, h=95); K.put('stool_counter', 1.12, 7.22, h=268)


def walls(K, m, f):      # posts of dark wood, golden fields between them with lit niches, flower pictures, torches; the beach at the end
    for A, s, y0 in ((At(K, -W, 0, 90), 1, 1.6), (At(K, W, 0, 270), -1, 2.9)):
        n = 4 if s > 0 else 3; w = (8.5 - y0) / n
        for i in range(n + 1): a = s * (y0 + w * i); A.box('post', a - 0.09, -0.12, 0, a + 0.09, 0, H - 0.3, m['wood'], 0.006, 2); torch(K, A, a, m) if i % 2 == 0 else None
        for i in range(n):
            a = s * (y0 + w * (i + 0.5))
            if i % 2 == (s < 0): C.niche(A, a, 1.62, 1.05, 0.72, m, m['wood'], K.paint('#fbf3e2', 0.5, name='niche'), deep=0.16, shelves=(0.36,), show=(['show_bust_low', 'show_crystals', 'show_bust_low'], ['show_ears', 'show_cones', 'show_bangles']), tint=C.GOLD, lm=130)
            else: C.framed(A, a, 1.62, 0.62, 0.86, m, m['wood'], pic='ad:' + ('pearls', 'stones')[i // 2 % 2], deep=0.04, wide=0.05)
    B = C.side(K, Q, 2); g = S.picture(K, 'hoku_beach', beach(), 0.6, fine=(640, 56)); B.quad('beach', [(0.02, -0.006, 0.55), (2 * W - 0.02, -0.006, 0.55), (2 * W - 0.02, -0.006, 3.05), (0.02, -0.006, 3.05)], g, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); B.box('dado', 0, -0.03, 0, 2 * W, 0, 0.55, m['wood'], 0.004, 0); B.lamp('panel', W, -0.9, H - 0.12, aim=(W, 0, 1.7), lm=2600, k=3400, w=4.6, d=0.10); P.exit_sign(At(K, 0, 0.02, 0), f, -0.88, 2.9); P.door(At(K, W, 0, 270), -9.95, -9.10, 2.1, m['wood'], m['trim'], frame=m['wood'], rows=((0.04, 0.97),))


def torch(K, A, a, m): A.put(P.own(K, 'nh_torch', lambda B: (B.turn('stick', [[0.008, -0.36], [0.022, 0.0], [0.045, 0.10], [0.050, 0.13], [0.0, 0.12]], 0, -0.10, 0, m['trim'], 12), B.box('arm', -0.012, -0.10, -0.03, 0.012, 0.0, 0.0, m['trim'], 0.002), B.turn('flame', [[0.0, 0.10], [0.034, 0.13], [0.040, 0.17], [0.022, 0.24], [0.0, 0.30]], 0, -0.10, 0, K.glow('#ffb35c', 5), 10))), a, -0.12, 2.0, solid=False); A.lamp('bulb', a, -0.30, 2.28, lm=330, k=2300, r=0.05)


def over(K, m, f):
    T = At(K); [T.box('beam', -W, y - 0.09, H - 0.28, W, y + 0.09, H, m['wood'], 0.006, 0) for y in (1.6, 3.35, 5.1, 6.85, 8.6)]; C.cans(K, [(x, y) for y in (2.45, 4.2, 5.95, 7.7, 9.5) for x in (-2.2, -1.1, 0.0, 1.1, 2.2)], H, m, 900, 3200, 60, only=1); C.cans(K, [(-1.4, 0.7), (0.9, 0.7)], H, m, 900, 3200, 70); P.sprinkler(K, f, 0.5, 2.5, H); P.sprinkler(K, f, 0.5, 6.0, H); P.camera(K, f, 0.4, 9.3, H)


def marks(K):
    C.ways(K, [(0.88, 0), (0.7, 1.8), (-0.3, 2.6), (-0.70, 3.8), (-1.0, 5.0), (-0.7, 6.2), (-0.3, 7.6), (0.5, 7.5), (0.7, 6.2), (1.0, 5.0), (0.72, 3.8), (0.7, 1.8)]); C.staff_way(K, [(-2.4, 2.0), (-2.4, 9.3), (0.3, 9.4), (1.9, 9.4), (2.4, 8.6), (2.4, 3.4)]); C.clerk(K, 1.9, 1.7, 260)
    for x, y, h in ((-0.72, 4.3, 270), (0.70, 4.0, 90), (0.0, 7.5, 0)): K.mark('idle', x, y, 0, h, role='stand')
