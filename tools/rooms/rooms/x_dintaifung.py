# Din Tai Fung in Bellevue as it was built anew in 2024, after photographs of it. One comes through a gate of dark bronze with round corners, between bundles of upright oak bars, into a hall under a vault of oak panels:
# a slatted bench with light behind it on the left, the desk in beaten bronze on the right, and at its end, between black screens with round-cornered holes, the bar in pale green tile.
# To the right of that the dining room at the windows (oak lattice, green benches, drums of cloth in rings) and, through an opening framed in dark stone, the one under the hanging tree, with the kitchen behind glass where dumplings are folded.
# Its real doors open into a shopping mall. Here they stand in the street, with the windows of the dining room beside them.
import math, json
import dining as D, parts as P, xkit as X
from parts import At, own
from mathutils import Vector, noise

HX = -5.2; HL, HR = HX - 2.7, HX + 2.7; ZS, ZT, VR = 2.78, 3.73, 0.95      # the hall: its middle and its walls; where its vault begins, how high it is, the radius of its flanks
GY, WALL = 0.24, 0.24; WX0, WX1, WZ0, WZ1 = 1.35, 6.75, 0.80, 3.34      # the doors stand this far behind the inner face of the wall; the windows of the dining room
SX = 24.0      # where the middle of the room is along the side of the house (22: the one that looks east), from its left end
ROOM = dict(w=17.0, d=18.8, h=3.95, front=dict(glass=[HX - 2.65, WX1], sill=0.0, head=3.55, door=[HX - 1.35, HX + 1.35], hinge='l', wall=WALL, own=True, leaves=2, stand=84, at=dict(b='161929514', wall=22, s=SX), gate=dict(a=[HX - 1.35, GY + 0.08], b=[HX + 1.35, GY + 0.08]), cuts=[[22, SX - 8.7, SX + 8.7, 5.95]]),
            panes=[dict(a=[WX0 + 1.29 + i * 1.35, 0.0], b=[WX0 + 0.06 + i * 1.35, 0.0], z0=WZ0 + 0.06, z1=WZ1 - 0.06) for i in range(4)] + [dict(a=[HX + 2.6, 0.0], b=[HX - 2.6, 0.0], z0=0.0, z1=3.42)])      # (the last one: the whole gate. It lies before the doors, not behind them, so that daylight falls on these as well)
GAIN = 3.2
LOOKS = [dict(id='house', suits=['taiwanese'])]


def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m      # (a leaf is seen from both sides)


def build(K):
    W, H, r = K.w / 2, K.h, K.rnd; A0 = At(K); K.kept['front'] = 1; cs, sn = math.cos, math.sin; lamp0 = K.lamp
    K.lamp = lambda kind, x, y, z, lm=800, k=2900, **q: lamp0(kind, x, y, z, lm=lm * GAIN, k=2700 + (k - 2300) * 0.6, **q)      # (the numbers below say how the lamps are to each other; how bright all of it is was set by the photographs)
    oak = K.mat('wood_oak', tint='#92582f'); light = K.mat('wood_oak', tint='#b67e50'); nut = K.mat('wood_walnut', tint='#7f6250'); bronze = K.paint('#4a3727', 0.36, 0.9, name='bronze_dark'); brass = K.paint('#a57c46', 0.3, 1.0, name='bronze_light'); black = K.paint('#141312', 0.42, name='black'); stone = K.mat('marble_dark'); marble = K.mat('marble_white', tint='#fbf8f1', size=0.9)
    cream = K.mat('linen', tint='#d8c9b0'); green = K.mat('corduroy', tint='#5f644a'); tan = K.mat('leather', tint='#b59a7a'); teal = K.mat('tweed', tint='#26404a'); tealh = K.mat('leather', tint='#17363c'); hide = K.mat('leather', tint='#1b1a19'); pipeg = K.paint('#2f6a55', 0.5); white = K.paint('#ece6da', 0.8); steel = K.mat('steel_brushed'); tile = K.mat('tile_glazed', tint='#f2f1ec')
    brick, pebble, big = K.mat('mosaic_brick'), K.mat('mosaic_pebble'), K.mat('tile_gray', tint='#a49e94'); warm = K.glow('#ffb765', 5); amber = K.glow('#ff9a3c', 3.2); paper = K.glow('#ffe2ba', 2.6); glass = K.glass(); fx = P.fixtures(K)

    # ============================================================= the outside
    YO = -WALL; lime = K.mat('stone_blocks', tint='#f2dcc0'); slate = K.mat('tile_slate', tint='#94837a', size=0.9); fin = K.mat('wood_oak', tint='#6e4427', glow=1.0); G2, GH = 2.65, 3.5      # (half the width of the gate inside its frame, and its height)
    lamplit = lambda o, k: K.tone(o, lambda *p: k)      # (how much of the hidden lamps falls on it)
    def outside():
        A = At(K, 0, YO); B = At(K, HX, YO)
        # the wall of the house, as far as it is ours: pale stone in courses on a dark foot, a flat band over it all
        P.wall(A, 'house', -8.7, 8.7, 5.72, lime, [(HX - 2.98, HX + 2.98, 0, 5.72), (WX0 - 0.02, WX1 + 0.02, WZ0 - 0.02, WZ1 + 0.02)], solid=False); P.along(A, 'string', -8.7, 8.7, 5.72, [[0, 0], [0, 0.05], [0.03, 0.07], [0.19, 0.07], [0.23, 0.03], [0.23, 0]], lime)
        for a0, a1 in ((-8.7, HX - 2.98), (HX + 2.98, 8.7)): A.box('foot', a0, -0.035, 0, a1, 0, 0.32, slate, 0.006)
        # the gate: a frame of split stone, in it plaster worked like bark and lit from its foot, bundles of oak bars on both sides
        for s in (-1, 1): B.box('split', s * 2.98, -0.10, 0, s * 2.76, 0.02, 5.74, slate, 0.006)
        B.box('split', -2.76, -0.098, 5.5, 2.76, 0.02, 5.74, slate, 0.006)
        n, z0, z1 = 9, 3.55, 5.5      # (the panel gets redder toward the letters: in nine strips)
        for i in range(n):
            u = i / (n - 1); a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; m = K.mat('relief_bark', tint='#%02x%02x%02x' % (int(218 - 12 * u), int(196 - 58 * math.sin(u * 2.6)), int(176 - 66 * math.sin(u * 2.6))), glow=0.75); nx = 12; V = [(-2.76 + 5.52 * k / nx, 0.012, z) for z in (a, b) for k in range(nx + 1)]; f = lambda x, z: min(1.0, 0.34 + 0.75 * math.exp(-(z - z0) / 0.5) + 0.34 * math.exp(-((x / 1.5) ** 2 + ((z - 4.75) / 0.6) ** 2)) + 0.3 * math.exp(-(z1 - z) / 0.25))
            B.mesh('bark', V, [(k, k + 1, k + nx + 2, k + nx + 1) for k in range(nx)], m, uv=[(v[0], v[2]) for v in V], tone=[f(v[0], v[2]) for v in V])
        for s in (-1, 1):
            for k, x in enumerate((1.70, 1.80, 1.94, 2.05, 2.19, 2.33, 2.44, 2.58)): lamplit(B.box('fin', s * x, -0.135 + 0.03 * (k % 3 == 1), 3.57, s * (x + 0.052), 0.0, 5.5, fin, 0.003, 2, (1, 0)), 1.0)
        m0 = K.mat('relief_bark', tint='#c0ad97', glow=0.75); lamplit(X.plate(B, 'bark_c', [(-2.77, 0), (-2.70, 0)] + [(-x, z) for x, z in X.gate(-2.70, 2.70, 3.55, 0.68)[1:-1]] + [(2.70, 0), (2.77, 0), (2.77, 3.58), (-2.77, 3.58)], [], 0.012, m0, uv=lambda u, v: (u, v)), 0.4)      # (what shows of the panel round the corners of the gate)
        out, inn = X.gate(-2.77, 2.77, 3.60, 0.74), X.gate(-G2, G2, GH, 0.63); y0, y1 = -0.14, -YO + GY - 0.02
        B.mesh('arch', [(x, y0, z) for x, z in out] + [(x, y0, z) for x, z in inn], [(i, i + 1, len(out) + i + 1, len(out) + i) for i in range(len(out) - 1)], bronze); X.band(B, 'arch_in', inn, y0, y1, bronze); X.band(B, 'arch_out', out, y0, 0.0, bronze, out=True)
        for s in (-1, 1):      # beside the doors: bars that follow the round of the gate, a rail across them
            for k, x in enumerate((1.66, 1.77, 1.90, 2.00, 2.13, 2.26, 2.36, 2.49, 2.58)): d = max(0.0, x + 0.03 - (G2 - 0.63)); lamplit(B.box('fin', s * x, 0.27 + 0.035 * (k % 2), 0.12, s * (x + 0.05), 0.40, GH - 0.63 + math.sqrt(max(0, 0.63 ** 2 - d * d)) - 0.004, fin, 0.003, 2, (0, 0)), 0.4)
            lamplit(B.box('rail', s * 1.62, 0.255, 0.99, s * 2.64, 0.35, 1.045, fin, 0.003, 0), 0.4); lamplit(B.box('rail', s * 1.62, 0.24, 0.0, s * 2.64, 0.42, 0.12, fin, 0.004, 0), 0.4); lamplit(B.box('jamb', s * 1.62, 0.22, 0, s * 1.352, 0.56, GH, fin, 0.005, 2, (0, 0)), 0.3); B.box('slot', s * 1.50, 0.215, 0.02, s * 1.47, 0.222, 3.22, black, 0)
        B.box('header', -1.62, 0.25, 3.235, 1.62, 0.56, GH, bronze, 0.004); B.box('sill', -2.65, -0.14, -0.05, 2.65, 0.62, 0.0, K.paint('#9c968c', 0.7), 0.004)
        # the name
        B.box('plank', -1.13, -0.27, 4.02, 1.13, -0.09, 4.27, K.mat('wood_oak', tint='#5e3a22', glow=1.0), 0.004, 0); B.box('led', -1.12, -0.262, 4.004, 1.12, -0.10, 4.02, amber, 0); ivory = K.glow('#fff3d6', 3.4); lit = K.glow('#ffd58a', 3.6); red = K.glow('#ff2f16', 2.6)
        for s, x in (('DIN', -0.76), ('TAI', 0.0), ('FUNG', 0.75)): X.letters(B, s, 'eb_garamond_700', 0.215, x, -0.27, 4.078, 0.012, ivory, None, 0, 2)
        for s, x in (('鼎', -0.75), ('泰', 0.0), ('豐', 0.75)): X.letters(B, s, 'yuji_boku', 0.86, x, -0.12, 4.40, 0.05, lit, red, 0.004, fine=1, thin=0.0025); X.letters(B, s, 'yuji_boku', 0.86, x, -0.10, 4.40, 0.004, red, None, 0.014, 1, sides=False, thin=0.005)
        # the long lamp on the wall between the gate and the windows
        L = At(K, -0.75, YO); arc = lambda t: (-0.045 - 0.075 * math.cos(t * 1.15), 1.95 + 0.62 * t); T = [i / 7 * 2 - 1 for i in range(8)]
        for w, d, m in ((0.055, 0.0, bronze), (0.04, 0.008, K.glow('#fff1da', 3.0))): V = [(s * w, arc(t)[0] - d, arc(t)[1] * (1 if d == 0 else 0.985) + (0 if d == 0 else 0.029)) for t in T for s in (-1, 1)]; L.mesh('bow', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(7)], m, smooth=True)
        V = [(s * 0.055, y, z) for t in T for s in (-1, 1) for y, z in ((arc(t)[0], arc(t)[1]), (0.0, arc(t)[1]))]; L.mesh('bow_side', V, [f for i in range(7) for f in ((4 * i, 4 * i + 4, 4 * i + 5, 4 * i + 1), (4 * i + 2, 4 * i + 3, 4 * i + 7, 4 * i + 6))], bronze); L.box('cap', -0.055, -0.08, 2.56, 0.055, 0, 2.58, bronze, 0.001); L.box('cap', -0.055, -0.08, 1.32, 0.055, 0, 1.34, bronze, 0.001)
        # the windows of the dining room: dark frames, a transom, a sill of stone
        A.box('sill', WX0 - 0.10, -0.06, WZ0 - 0.09, WX1 + 0.10, 0.12, WZ0, lime, 0.006); q = [(WX1, WZ0), (WX1, WZ1), (WX0, WZ1), (WX0, WZ0)]; X.band(A, 'reveal', q, 0.0, WALL, lime, True)
        for a, b, z0, z1 in ((WX0, WX0 + 0.06, WZ0, WZ1), (WX1 - 0.06, WX1, WZ0, WZ1), (WX0, WX1, WZ0, WZ0 + 0.06), (WX0, WX1, WZ1 - 0.06, WZ1), (WX0, WX1, 2.50, 2.56)): A.box('frame', a, 0.10, z0, b, 0.20, z1, bronze, 0.004)
        for i in (1, 2, 3): A.box('mullion', WX0 + 1.35 * i - 0.035, 0.085, WZ0, WX0 + 1.35 * i + 0.035, 0.205, WZ1, bronze, 0.004, None, (0, 0))
        for i in range(4):
            a, b = WX0 + 1.35 * i + (0.035 if i else 0.06), WX0 + 1.35 * (i + 1) - (0.035 if i < 3 else 0.06); [A.face('pane', a, z0, b, z1, 0.15, glass) for z0, z1 in ((WZ0 + 0.06, 2.50), (2.56, WZ1 - 0.06))]
        for s in (-1, 1): B.face('pane', min(s * 1.62, s * 2.63), 0.12, max(s * 1.62, s * 2.63), 3.30, 0.43, glass)
    X.front(K, outside)
    weave = K.mat('wood_weave', tint='#7a4c2b', glow=0.22); plain = K.paint('#54341f', 0.55, name='leaf_'); pull = K.paint('#8d9092', 0.35)
    def door(s):      # one of the two tall doors: four by nine carved fields, a river stone to pull it by, a bar to push on its inner side
        def f(A):
            w, h = 1.342, 3.225; x = lambda a: s * a; A.box('leaf', x(0.004), 0, 0.012, x(w), 0.07, h, plain, 0.004, 2)
            for y, back in ((-0.0012, 0), (0.0712, 1)): q = [(0.07, 0.34), (w - 0.07, 0.34), (w - 0.07, 3.10), (0.07, 3.10)]; A.mesh('fields', [(x(a), y, z) for a, z in q], [(0, 1, 2, 3) if (s > 0) != bool(back) else (3, 2, 1, 0)], weave, uv=[((a - 0.07) / (w - 0.14) * 1.0 * (1 if (s > 0) != bool(back) else -1), (z - 0.34) / 2.76 * 2.25) for a, z in q])
            for y in (-0.002, 0.07): A.box('kick', x(0.03), y, 0.03, x(w - 0.03), y + 0.002, 0.30, bronze, 0.0006)
            A.turn('rose', [[0.045, 0.0], [0.045, 0.012], [0.03, 0.02]], x(w - 0.11), 0.0, 1.06, bronze, 14, 1); A.turn('stone', [[0.0, 0.018], [0.03, 0.02], [0.056, 0.034], [0.062, 0.05], [0.052, 0.068], [0.026, 0.08], [0.0, 0.083]], x(w - 0.11), 0.0, 1.06, pull, 14, 1)
            A.box('bar', x(0.12), 0.115, 1.00, x(w - 0.05), 0.14, 1.055, brass, 0.004); [A.box('bracket', x(a), 0.07, 0.985, x(a + 0.06), 0.14, 1.075, brass, 0.004) for a in (0.10, w - 0.13)]
        return f
    X.leaf(K, 'door_l', HX - 1.35, GY - 0.02, 0.0, door(1)); X.leaf(K, 'door_r', HX + 1.35, GY - 0.02, 0.0, door(-1))

    # ============================================================= the shell inside
    q = lambda n, v, m: K.add(n, v, [(0, 1, 2, 3)], m); up = lambda n, x0, y0, x1, y1, z, m: q(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m); dn = lambda n, x0, y0, x1, y1, z, m: q(n, [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], m)
    HE, LE, AX, BY, KY = 7.4, 14.2, 0.5, 8.95, 15.4      # where the hall ends, the wall behind the bar, where the dining rooms begin on the right, the wall between them, the front of the kitchen
    L0 = GY + 0.34; AR = [(math.pi / 2) * i / 9 for i in range(10)]; S = [(HR - VR + VR * cs(t), ZS + VR * sn(t)) for t in AR] + [(HL + VR - VR * cs(t), ZS + VR * sn(t)) for t in reversed(AR)]
    # the hall: its floor in three strips, its vault with ribs
    up('floor_a', HL, L0, HX - 1.55, HE, 0, pebble); up('floor_b', HX - 1.45, L0, HX + 1.45, HE, 0, brick); up('floor_c', HX + 1.55, L0, 0.3, HE, 0, pebble); [up('floor_l', HX + s * 1.5 - 0.05, L0, HX + s * 1.5 + 0.05, HE, 0, stone) for s in (-1, 1)]
    ln = [0.0]; [ln.append(ln[-1] + math.dist(a, b)) for a, b in zip(S, S[1:])]; V = [(x, y, z) for x, z in S for y in (L0, HE)]; A0.mesh('vault', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(S) - 1)], oak, uv=[(l, y) for l in ln for y in (L0, HE)], smooth=True, sharp=50)
    N = []
    for i, (x, z) in enumerate(S): a, b = S[max(0, i - 1)], S[min(len(S) - 1, i + 1)]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized(); N.append((-d.y, d.x))
    def rib(y, w, d, m, T=None):      # a flat rib across the vault
        T = T or S; V = [(x + n[0] * e, y + o, z + n[1] * e) for (x, z), n in zip(T, N) for e, o in ((0, -w / 2), (d, -w / 2), (d, w / 2), (0, w / 2))]; A0.mesh('rib', V, [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(len(T) - 1) for j in range(3)], m, smooth=True, sharp=50, grain=None)
    n = 6; YR = [L0 + 0.06 + (HE - L0 - 0.12) * k / n for k in range(n + 1)]
    for y in YR: [rib(y + o, 0.05, 0.045, oak) for o in (-0.045, 0.045)]
    for x in (HX - 1.75, HX - 0.875, HX, HX + 0.875, HX + 1.75): [A0.box('batten', x + o - 0.025, L0, ZT - 0.045, x + o + 0.025, HE, ZT, oak, 0.003, 1, (1, 0)) for o in (-0.045, 0.045)]
    # its left wall: panels between double strips, a cornice that hides the light of the vault, the bench with light behind it
    AL = At(K, HL, L0, 90); LL = HE - L0; AL.face('panel', 0, 0, LL, ZS, 0.0, oak)
    for y in YR: [AL.box('strip', y - L0 + o - 0.02, -0.02, 0, y - L0 + o + 0.02, 0, ZS - 0.12, oak, 0.002, 2, (0, 0)) for o in (-0.036, 0.036)]
    for z in (0.94, 1.22): AL.box('strip', 0, -0.018, z, LL, 0, z + 0.04, oak, 0.002, 0)
    corn = [[0, 0], [0, 0.03], [0.02, 0.035], [0.05, 0.075], [0.13, 0.075], [0.13, 0.05], [0.14, 0.05], [0.14, 0.0]]; P.along(AL, 'cornice', 0, LL, ZS - 0.12, corn, oak); AL.box('led', 0.02, -0.04, ZS + 0.02, LL - 0.02, -0.025, ZS + 0.026, warm, 0); P.strip_light(AL, 0.05, LL - 0.05, -0.045, ZS + 0.04, 265, 2500, down=False, aim=-28)
    B0, B1 = 1.35, 5.75; BN = At(K, HL, 0, 90)
    for i in range(5): D.plank(K, 'slat', HL + 0.08 + i * 0.112, B0, 0.40, HL + 0.18 + i * 0.112, B1, 0.45, nut, 0.004, 2)
    for y in (B0 + 0.02, 3.5, B1 - 0.10): D.plank(K, 'leg', HL + 0.10, y, 0.0, HL + 0.60, y + 0.08, 0.40, nut, 0.004, 1, axis=0)
    K.block(HL, B0, HL + 0.64, B1, 0.45); BN.box('led', B0 + 0.05, -0.045, 0.375, B1 - 0.05, -0.03, 0.385, amber, 0); P.strip_light(BN, B0 + 0.05, B1 - 0.05, -0.035, 0.40, 215, 2300, down=False)
    K.turn('basin', [[0.30, 0.0], [0.36, 0.02], [0.42, 0.20], [0.43, 0.27], [0.415, 0.29], [0.36, 0.29], [0.34, 0.16], [0.0, 0.14]], HL + 0.50, 6.42, 0, K.mat('concrete_wall', tint='#b7aea2'), 24); K.block(HL, 6.0, HL + 0.92, 6.85, 0.4)
    def rock(n, x, y, z, a, b, c, m, seed):
        o = K.turn(n, [[0.02, 0.0]] + [[math.sin(math.pi * k / 7), 0.5 - 0.5 * math.cos(math.pi * k / 7)] for k in range(1, 7)] + [[0.02, 1.0]], 0, 0, 0, m, 12)
        for v in o.data.vertices: g = 1 + 0.35 * noise.noise(Vector((v.co.x * 1.6 + seed, v.co.y * 1.6, v.co.z * 1.8))); v.co = (x + v.co.x * a * g, y + v.co.y * b * g, z + v.co.z * c)
        return o
    rock('rock', HL + 0.50, 6.44, 0.10, 0.22, 0.17, 0.36, K.mat('concrete_wall', tint='#4e4a47'), 3.3)
    # the lamps on the walls: a lantern of white glass on a bent arm
    def lantern(A):
        A.box('plate', -0.03, -0.015, 0.10, 0.03, 0, 0.30, brass, 0.003); A.pipe('arm', [(0, -0.01, 0.22), (0, -0.10, 0.24), (0, -0.17, 0.235), (0, -0.19, 0.19), (0, -0.19, 0.14)], 0.008, brass, 6, 3); A.turn('glass', [[0.058, -0.13], [0.062, -0.12], [0.062, 0.09], [0.058, 0.10]], 0, -0.19, 0, paper, 16)
        for z in (-0.145, 0.10): A.turn('cap', [[0.0, z], [0.066, z], [0.068, z + 0.006], [0.068, z + 0.026], [0.0, z + 0.034]], 0, -0.19, 0, brass, 16)
        for k in range(4): a = math.pi / 4 + k * math.pi / 2; A.box('bar', 0.066 * cs(a) - 0.003, -0.19 + 0.066 * sn(a) - 0.003, -0.12, 0.066 * cs(a) + 0.003, -0.19 + 0.066 * sn(a) + 0.003, 0.10, brass, 0)
    own(K, 'dt_lantern', lantern)
    def lamp(x, y, h, z=1.95, lm=420): K.put('dt_lantern', x, y, z, h=h, solid=False); e = D.to(x, y, h, 0.19); K.lamp('bulb', e[0], e[1], z - 0.02, lm=lm, k=2700, r=0.05)
    lamp(HL, YR[4] - 0.30, 90, 2.02, 520)
    # the frame at its end, and the wall over the doors at its beginning
    T = [(HR, 0.0)] + S + [(HL, 0.0)]; N = [(-1.0, 0.0)] + N + [(1.0, 0.0)]; rib(HE + 0.05, 0.14, 0.075, oak, T); W0 = [(x + n[0] * 0.075, z + n[1] * 0.075) for (x, z), n in zip(T, N)]
    o_, i_ = X.gate(HX - G2 - 0.04, HX + G2 + 0.04, GH + 0.04, 0.66), X.gate(HX - G2 + 0.06, HX + G2 - 0.06, GH - 0.05, 0.58); n_ = len(o_); At(K, 0, L0 - 0.004).mesh('gate_b', [(x, 0, z) for x, z in o_ + i_], [(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)], oak)      # (what one sees of it from the street, round the opening)
    BK = At(K, 0, L0, 0); X.plate(BK, 'gate_in', [(-x, z) for x, z in T], [[(-HX - x, z) for x, z in X.gate(-G2 + 0.06, G2 - 0.06, GH - 0.05, 0.58)[1:-1]] + [(-HX + G2 - 0.06, 0.02), (-HX - G2 + 0.06, 0.02)]], 0.0, oak)

    # ---- the desk on the right, under a low ceiling of dark wood
    dn('low', HR, L0, 0.3, HE, ZS - 0.12, nut); K.box('beam_h', HR - 0.05, L0, ZS - 0.30, HR + 0.14, HE, ZS, oak, 0.006, 1); AR_ = At(K, HR - 0.05, HE, 270); AR_.box('led', 0.02, -0.03, ZS + 0.004, LL - 0.02, -0.015, ZS + 0.01, warm, 0); P.strip_light(AR_, 0.05, LL - 0.05, 0.02, ZS + 0.03, 265, 2500, down=False, aim=-28)
    dark = K.mat('wood_walnut', tint='#77553f'); E = At(K, HR, HE, 180); P.tambour(E, 0.0, 0.3 - HR, 0, ZS - 0.12, dark, 0.034); K.wall([(HR, HE), (0.3, HE)]); q('alc_r', [(0.3, HE, 0), (0.3, L0, 0), (0.3, L0, ZS), (0.3, HE, ZS)], dark); q('alc_f', [(0.3, L0, 0), (HR, L0, 0), (HR, L0, ZS), (0.3, L0, ZS)], dark)
    R_ = At(K, 0.3, 5.6, 270)      # a niche with shelves behind the desk
    for z in (1.25, 1.62, 1.99): R_.box('shelf', 0, -0.26, z - 0.03, 2.2, 0, z, oak, 0.003, 0); R_.box('led', 0.02, -0.05, z - 0.036, 2.18, -0.035, z - 0.03, warm, 0); P.strip_light(R_, 0.02, 2.18, -0.05, z - 0.04, 170, 2600)
    for a in (0, 1.1, 2.2): R_.box('side', a - 0.015, -0.26, 0.9, a + 0.015, 0, 2.3, oak, 0.003, 2)
    R_.box('low', 0, -0.30, 0, 2.2, 0, 0.9, oak, 0.003, 0); K.block(0.0, 3.4, 0.3, 5.6, 2.3)
    for n_, a, z in (('vase_e', 0.45, 1.62), ('vase_b', 1.62, 1.62), ('vase_d', 1.55, 1.25), ('vase_a', 0.55, 1.25), ('vase_brass_c', 1.9, 1.25)): R_.put(n_, a, -0.14, z, s=0.72, solid=False)
    ham = K.mat('bronze_hammered'); DX0, DX1, DY0, DY1 = -2.34, -1.64, 1.75, 4.45      # its front of beaten bronze toward the hall, its end toward the street round and of upright rods of walnut
    wd = X.way([(DX0, DY1), (DX0, DY0), (-0.35, DY0)], 0.32, n=7); X.along(A0, 'desk', [w for w in wd if w[1] > DY0 + 0.4] + [X.way([(DX0, DY1), (DX0, DY0 + 0.40)])[-1]], [[0.0, 1.03], [0.0, 0.1]], ham); wr = X.way([(DX0, DY0 + 0.40), (DX0, DY0), (-0.35, DY0)], 0.32, n=9, step=0.036); X.along(A0, 'desk_r', wr, [[0.0, 1.03], [0.0, 0.1]], dark); L = wr[-1][4]; m = round(L / 0.036)
    for k in range(m): s = (k + 0.5) * L / m; i = min(range(len(wr)), key=lambda i: abs(wr[i][4] - s)); w = wr[i]; h = math.degrees(math.atan2(-w[2], -w[3])); At(K, w[0], w[1], h).turn('rod', [[0.0155, 0.1], [0.0155, 1.03]], 0, 0, 0, dark, 8, part=1.0)
    X.along(A0, 'toe', wd, [[0.04, 0.1], [0.04, 0.0]], black); pw = X.way([(DX0 - 0.03, DY1 + 0.02), (DX0 - 0.03, DY0 - 0.03), (-0.33, DY0 - 0.03)], 0.35, n=7); top = [(w[0], w[1]) for w in pw] + [(-0.33, DY0 + 0.68), (DX0 + 0.68, DY0 + 0.68), (DX0 + 0.68, DY1 + 0.02)]; X.slab(A0, 'desk_t', 0, 0, 0, 1.06, 1.11, stone, 0.004, P=top); X.along(A0, 'desk_l', X.way([(DX0 + 0.01, DY1), (DX0 + 0.01, DY0 + 0.01), (-0.35, DY0 + 0.01)], 0.31, n=7), [[0.0, 1.058], [0.0, 1.04]], warm)
    for a, b in (((DX0 - 0.06, DY1 - 0.1), (DX0 - 0.06, DY0 + 0.3)), ((DX0 + 0.3, DY0 - 0.06), (-0.4, DY0 - 0.06))): K.lamp('panel', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.05, lm=150 * math.dist(a, b), k=2600, w=max(0.02, abs(a[0] - b[0])), d=max(0.02, abs(a[1] - b[1])))
    K.box('desk_b', DX0 + 0.62, DY0 + 0.62, 0.1, DX0 + 0.64, DY1, 1.06, dark); K.box('desk_e', DX0, DY1 - 0.02, 0.1, DX0 + 0.64, DY1, 1.06, oak); K.block(DX0 - 0.03, DY0 - 0.03, DX0 + 0.68, DY1, 1.1); K.block(DX0, DY0 - 0.03, -0.33, DY0 + 0.68, 1.1)
    D.plank(K, 'low_b', DX0 + 0.05, DY1, 0.08, DX0 + 0.62, DY1 + 0.62, 0.80, oak, 0.004); K.box('low_t', DX0 + 0.02, DY1 - 0.01, 0.80, DX0 + 0.66, DY1 + 0.66, 0.85, stone, 0.006); K.block(DX0, DY1, DX0 + 0.66, DY1 + 0.66, 0.85)
    def globe(A):      # a paper lantern, its ribs upright, on feet of bronze
        prof = [[0.05, 0.05], [0.095, 0.07], [0.135, 0.13], [0.145, 0.19], [0.13, 0.26], [0.09, 0.31], [0.05, 0.325]]; o = A.turn('paper', prof, 0, 0, 0, paper, 18); [A.pipe('rib', [(c * (p[0] + 0.004), s * (p[0] + 0.004), p[1]) for p in prof], 0.0035, brass, 4, 1) for k in range(9) for c, s in [(cs(k * math.tau / 9), sn(k * math.tau / 9))]]; A.turn('foot', [[0.075, 0.0], [0.08, 0.01], [0.055, 0.05], [0.0, 0.055]], 0, 0, 0, brass, 18); A.turn('cap', [[0.055, 0.32], [0.05, 0.345], [0.012, 0.35], [0.01, 0.375], [0.0, 0.38]], 0, 0, 0, brass, 18)
    own(K, 'dt_globe', globe); K.put('dt_globe', DX0 + 0.36, DY1 - 0.30, 1.11, solid=False); K.lamp('bulb', DX0 + 0.36, DY1 - 0.30, 1.30, lm=420, k=2700, r=0.1); [K.put('till', DX0 + 0.38, y, 1.11, h=90, solid=False) for y in (2.55, 3.45)]; K.put('menu_stack', DX0 + 0.35, 3.0, 1.11, h=90, solid=False); K.put('menu_stand', -1.0, DY0 + 0.2, 1.11, h=180, solid=False)

    # ---- screens of black sheet with round-cornered holes: a tall pair behind the frame, a lower one before the seats at the bar
    arch = lambda x, z: z < ZS or max(0.0, abs(x - HX) - (2.7 - VR)) ** 2 + max(0.0, z - ZS) ** 2 < (VR + 0.02) ** 2
    own(K, 'dt_screen', lambda A: (X.perforated(A, 'screen', 6, 18, 0.2, 0.048, 0.04, 0.03, black, -0.6, 0.03, cut=lambda cx, cz: arch(HR - 0.62 + cx, cz - 0.02)), A.box('post', -0.618, -0.012, 0, -0.582, 0.042, ZT, black, 0.002))); own(K, 'dt_screen_b', lambda A: X.perforated(A, 'screen', 7, 12, 0.2, 0.048, 0.04, 0.03, black, -0.7, 0.03, frame=0.03))
    for s in (-1, 1): K.put('dt_screen', HX + s * 2.08, HE + 0.30 + (0.03 if s < 0 else 0), h=180 if s > 0 else 0, solid=False); K.block(HX + min(s * 1.48, s * 2.7), HE + 0.28, HX + max(s * 1.48, s * 2.7), HE + 0.34, 3.6)
    for s in (-1, 1): K.put('dt_screen_b', HX + s * 1.75, 9.32, solid=False); K.block(HX + min(s * 1.05, s * 2.45), 9.3, HX + max(s * 1.05, s * 2.45), 9.37, 2.4)

    # ---- the bar: pale green tile, a dark top, shelves of bottles in a niche with round corners, a row of paper lamps over it
    up('floor_d', -W, HE, AX, LE, 0, big); up('floor_e', -8.35, 10.9, -2.0, 11.75, 0.002, K.mat('tile_pattern', tint='#d8cdb8', size=1.2)); dn('ceil_l', -W, HE + 0.1, AX, LE, ZT, oak)
    for i in range(8): [A0.box('batten', x - 0.025, HE + 0.1, ZT - 0.045, x + 0.025, LE, ZT, oak, 0.003, 1, (1, 0)) for x in (-8.1 + i * 1.16 - 0.045, -8.1 + i * 1.16 + 0.045)]
    for i in range(6): [A0.box('batten', -W, y - 0.025, ZT - 0.045, AX, y + 0.025, ZT, oak, 0.003, 0, (1, 0)) for y in (8.3 + i * 1.16 - 0.045, 8.3 + i * 1.16 + 0.045)]
    ledge = K.mat('stone_wall', tint='#a39685'); q('lounge_l', [(-W, HE, 0), (-W, LE, 0), (-W, LE, ZT), (-W, HE, ZT)], ledge); q('lounge_f', [(HL, HE + 0.12, 0), (-W, HE + 0.12, 0), (-W, HE + 0.12, ZT), (HL, HE + 0.12, ZT)], oak); q('lounge_g', [(AX, HE + 0.12, 0), (HR, HE + 0.12, 0), (HR, HE + 0.12, ZT), (AX, HE + 0.12, ZT)], oak)
    BY0 = 13.45; NB = At(K, HX, BY0); nich = X.gate(-2.35, 2.35, 3.32, 0.62); jade = K.mat('tile_finger', tint='#9fb09a'); X.plate(At(K, 0, BY0), 'bar_wall', [(-W, 0), (HX - 2.35, 0)] + [(HX + x, z) for x, z in reversed(nich[1:-1])] + [(HX + 2.35, 0), (AX, 0), (AX, ZT), (-W, ZT)], [], 0.0, ledge)
    X.band(NB, 'niche', nich, 0.0, 0.72, jade, turn=False); rim = X.gate(-2.42, 2.42, 3.39, 0.69); NB.mesh('rim', [(x, -0.03, z) for x, z in rim] + [(x, -0.03, z) for x, z in nich], [(i, i + 1, len(rim) + i + 1, len(rim) + i) for i in range(len(rim) - 1)], black); X.band(NB, 'rim_o', rim, -0.03, 0.0, black, out=True); X.band(NB, 'rim_i', nich, -0.03, 0.0, black)
    back = K.paint('#4a3526', 0.18, coat=0.6, name='back_'); V = [(-2.35 + 4.7 * i / 16, 0.72, 0.9 + 2.42 * j / 10) for j in range(11) for i in range(17)]; NB.mesh('glow', V, [(j * 17 + i, j * 17 + i + 1, j * 17 + i + 18, j * 17 + i + 17) for j in range(10) for i in range(16)], back, tone=[0.35 + 0.65 * math.exp(-((((v[2] - 0.9) % 0.40) - 0.0) / 0.16) ** 2) for v in V]); NB.box('back_c', -2.35, 0.10, 0.1, 2.35, 0.72, 0.88, nut, 0.003, 0); NB.box('back_t', -2.35, 0.07, 0.88, 2.35, 0.72, 0.92, stone, 0.004)
    sh = [1.32, 1.72, 2.12, 2.52]
    for z in sh: NB.box('shelf', -2.35, 0.40, z - 0.03, 2.35, 0.70, z, oak, 0.003, 0); NB.box('led', -2.3, 0.66, z - 0.036, 2.3, 0.675, z - 0.03, warm, 0); P.strip_light(NB, -2.3, 2.3, 0.64, z - 0.045, 230, 2500, n=2)
    for x in (-1.18, 0.0, 1.18): NB.box('stile', x - 0.02, 0.39, 0.92, x + 0.02, 0.71, 2.52, oak, 0.003, 2)
    P.strip_light(NB, -2.2, 2.2, 0.68, 0.96, 260, 2500, n=2, down=False)
    def bottles(A):      # ten bottles side by side, each of another make: only what one tells apart from three meters off
        R = __import__('random').Random(8); G = [K.glass(c) for c in ('#a87432', '#c08436', '#4a6a40', '#efeadc', '#6a4426', '#e6c070', '#f6f4ee')]; Lb = [K.paint(c, 0.6) for c in ('#e9e2d0', '#d8c9a4', '#2a2624', '#8f2f26', '#f2efe6')]; Cp = [K.paint(c, 0.4) for c in ('#1c1a18', '#a98448', '#5c1e1a')]
        for i in range(10):
            x = -0.45 + i * 0.1 + R.uniform(-.008, .008); q, h = R.uniform(0.034, 0.043), R.uniform(0.25, 0.33); s = h * R.uniform(0.55, 0.68); y = R.uniform(-.02, .02); A.turn('glass', [[q * 0.94, 0.0], [q, 0.008], [q, s], [q * 0.72, s + 0.03], [0.014, s + 0.055], [0.013, h - 0.03]], x, y, 0, R.choice(G), 9, smooth=50); A.turn('label', [[q + 0.0008, s * 0.25], [q + 0.0008, s * R.uniform(0.6, 0.85)]], x, y, 0, R.choice(Lb), 9, smooth=50); A.turn('cap', [[0.015, h - 0.035], [0.0155, h], [0.0, h]], x, y, 0, R.choice(Cp), 7)
    own(K, 'dt_bottles', bottles)
    for z in [0.92] + sh[:3] + [2.52]:      # bottles: rows of the library, and thinner ones of ours between them
        for x in (-1.77, -0.59, 0.59, 1.77):
            if abs(x) < 1 and z == 0.92: continue
            NB.put('liquor_row' if (z in (1.32, 1.72) and r.random() < 0.8) or z == 0.92 else 'dt_bottles', x + r.uniform(-0.04, 0.04), 0.55, z, solid=False)
    NB.put('beer_tap', 0.0, 0.36, 0.92, solid=False); [NB.put('glass_rack', x, 0.33, 1.29, solid=False) for x in (-1.0, 1.0)]
    TX0, TX1, TY0, TY1 = -8.1, -2.2, 11.85, 12.5; bw = X.way([(TX0 + 0.14, TY1), (TX0 + 0.14, TY0 + 0.24), (TX1 - 0.14, TY0 + 0.24), (TX1 - 0.14, TY1)], 0.28, n=6); X.along(A0, 'bar_f', bw, [[0.0, 0.98], [0.0, 0.12]], jade); X.along(A0, 'bar_t', bw, [[0.05, 0.12], [0.05, 0.0]], black); X.along(A0, 'bar_l', bw, [[0.004, 1.03], [0.004, 1.005]], K.glow('#f3ffe2', 1.6)); X.slab(A0, 'bar_top', TX1 - TX0, TY1 - TY0 + 0.03, 0.30, 1.03, 1.075, stone, 0.005, 6, (TX0 + TX1) / 2, (TY0 + TY1) / 2 + 0.015); K.block(TX0, TY0 + 0.1, TX1, TY1, 1.07)
    K.lamp('panel', (TX0 + TX1) / 2, TY0 + 0.205, 1.02, lm=620, k=3000, w=TX1 - TX0 - 0.5, d=0.02, aim=((TX0 + TX1) / 2, TY0 + 0.30, 0.6)); [K.lamp('panel', x, TY1 - 0.2, 1.02, lm=230, k=3000, w=0.02, d=0.4) for x in (TX0 + 0.06, TX1 - 0.06)]; K.box('bar_b', TX0 + 0.16, TY1 - 0.03, 0.0, TX1 - 0.16, TY1 - 0.01, 1.03, steel); K.box('bar_u', TX0 + 0.3, TY1 - 0.02, 0.80, TX1 - 0.3, TY1 + 0.32, 0.84, steel, 0.003, 1)
    def paperbox(A):      # one of the lamps in the row over the bar
        A.box('box', -0.155, -0.11, -0.125, 0.155, 0.11, 0.125, paper, 0.0)
        for x in (-0.158, 0.158): [A.box('edge', x - 0.006, y - 0.006, -0.135, x + 0.006, y + 0.006, 0.135, black, 0) for y in (-0.112, 0.112)]
        for z in (-0.13, 0.13): [A.box('edge', -0.164, y - 0.006, z - 0.006, 0.164, y + 0.006, z + 0.006, black, 0) for y in (-0.112, 0.112)]; [A.box('edge', x - 0.006, -0.112, z - 0.006, x + 0.006, 0.112, z + 0.006, black, 0) for x in (-0.158, 0.158)]
        A.box('cross', -0.158, -0.114, -0.004, 0.158, -0.110, 0.004, black, 0); A.box('cross', -0.004, -0.114, -0.125, 0.004, -0.110, 0.125, black, 0)
    own(K, 'dt_box', paperbox); LY = 12.95
    for i in range(9): x = HX + (i - 4) * 0.37; K.put('dt_box', x, LY, 2.62, solid=False); K.lamp('bulb', x, LY, 2.62, lm=170, k=2750, r=0.09)
    for y in (LY - 0.10, LY + 0.10): K.box('hanger', HX - 1.75, y - 0.008, 2.775, HX + 1.75, y + 0.008, 2.79, black)
    for x in (HX - 1.6, HX - 0.55, HX + 0.55, HX + 1.6): K.pipe('rod', [(x, LY, 2.78), (x, LY, ZT)], 0.006, black, 6, res=1)
    for x in (-8.03, -2.35): Q = At(K, x, BY0); Q.turn('disc', [[0.17, 0.0], [0.17, 0.03], [0.15, 0.045], [0.06, 0.05], [0.0, 0.05]], 0, 0, 1.95, K.glow('#ffd9a0', 1.6), 28, 1); Q.turn('disc_r', [[0.185, 0.0], [0.19, 0.03], [0.175, 0.05], [0.168, 0.045]], 0, 0, 1.95, brass, 28, 1); Q.turn('disc_m', [[0.04, 0.05], [0.04, 0.06], [0.0, 0.064]], 0, 0, 1.95, brass, 14, 1); K.lamp('bulb', x, BY0 - 0.14, 1.95, lm=260, k=2600, r=0.12)
    def stool(A):      # black, a low back bent round, a padded seat
        for sx in (-1, 1): A.pipe('leg', [(sx * 0.215, -0.20, 0), (sx * 0.185, -0.165, 0.735)], [0.012, 0.017], black, 6, 1); A.pipe('leg', [(sx * 0.215, 0.215, 0), (sx * 0.185, 0.17, 0.72), (sx * 0.20, 0.205, 0.97)], [0.012, 0.017, 0.014], black, 6, 3); A.pipe('step', [(sx * 0.203, -0.19, 0.27), (sx * 0.203, 0.20, 0.27)], 0.009, black, 5, 1)
        A.pipe('step', [(-0.205, -0.188, 0.24), (0.205, -0.188, 0.24)], 0.010, brass, 6, 1); X.slab(A, 'frame', 0.42, 0.40, 0.09, 0.71, 0.735, black, 0.004, 3); X.slab(A, 'pad', 0.43, 0.41, 0.10, 0.735, 0.785, hide, 0.018, 4)
        W_ = X.way([(0.22, 0.03), (0.215, 0.235), (-0.215, 0.235), (-0.22, 0.03)], 0.16, n=5); X.along(A, 'rail', W_, [[0.0, 0.93], [0.016, 0.935], [0.02, 0.965], [0.016, 0.995], [0.0, 1.0], [-0.012, 0.99], [-0.012, 0.94], [0.0, 0.93]], black, caps=True)
    own(K, 'dt_stool', stool, solid=[[-0.2, -0.2, 0.2, 0.22, 0.95]], seat=dict(x=0, y=0, z=0.785))
    for i in range(8): x = HX - 2.50 + i * 0.714; a, y, h = K.slack(x, TY0 - 0.27, 0, 0.03, 9); K.put('dt_stool', a, y, h=h); K.mark('table', x, TY0 + 0.17, 1.075, id='b%d' % i, w=0.6, d=0.34); K.mark('seat', x, TY0 - 0.27, 0.785, 0, table='b%d' % i, sort='stool', at=[round(x, 3), round(TY0 - 0.80, 3)], plate=[round(x, 3), round(TY0 + 0.17, 3)])
    for x in (-7.5, -5.9, -4.4, -2.9): K.put('candle_votive', x + r.uniform(-.1, .1), TY0 + 0.22, 1.075, solid=False)
    for i, x in enumerate((-7.0, -5.2, -3.3)): K.put(('bar_tools', 'shaker', 'blender')[i], x, TY1 + 0.12, 0.84, h=0, solid=False)

    # ============================================================= chairs, tables, benches, lamps
    def chair(A):      # dark walnut, its back one bent piece that ends in the arms, seat and back in black leather
        for sx in (-1, 1): A.pipe('leg', [(sx * 0.245, -0.215, 0), (sx * 0.24, -0.195, 0.40), (sx * 0.268, -0.145, 0.67)], [0.010, 0.017, 0.013], nutc, 6, 3); A.pipe('leg', [(sx * 0.205, 0.25, 0), (sx * 0.195, 0.205, 0.40), (sx * 0.205, 0.235, 0.70)], [0.010, 0.017, 0.014], nutc, 6, 3)
        A.pipe('rail', [(-0.272, -0.20, 0.675), (-0.285, -0.06, 0.69), (-0.262, 0.11, 0.705), (-0.155, 0.235, 0.725), (0, 0.272, 0.735), (0.155, 0.235, 0.725), (0.262, 0.11, 0.705), (0.285, -0.06, 0.69), (0.272, -0.20, 0.675)], [0.015, 0.021, 0.021, 0.022, 0.024, 0.022, 0.021, 0.021, 0.015], nutc, 7, 3)
        a = [(0.225, 0.13), (0.15, 0.215), (0.0, 0.248), (-0.15, 0.215), (-0.225, 0.13)]; W_ = X.way(a, 0.16, n=3); X.along(A, 'pad', W_, [[0.0, 0.585], [0.022, 0.592], [0.030, 0.64], [0.028, 0.745], [0.016, 0.768], [0.0, 0.77], [-0.012, 0.74], [-0.012, 0.61], [0.0, 0.585]], hide, caps=True, sharp=70)
        X.slab(A, 'frame', 0.47, 0.43, 0.15, 0.385, 0.42, nutc, 0.006, 3); X.slab(A, 'seat', 0.50, 0.46, 0.17, 0.42, 0.468, hide, 0.02, 4)
    nutc = K.mat('wood_walnut', tint='#96694e'); own(K, 'dt_chair', chair, solid=[[-0.24, -0.22, 0.24, 0.26, 0.74]], seat=dict(x=0, y=0, z=0.468))
    def table(name, w, d, rr, round_=False, foot=1):
        def f(A):
            if round_: q = w / 2; A.turn('top', [[0.0, 0.722], [q - 0.02, 0.722], [q - 0.004, 0.727], [q, 0.735], [q, 0.744], [q - 0.004, 0.75], [0.0, 0.75]], 0, 0, 0, marble, 36, smooth=30); A.turn('edge', [[q - 0.03, 0.70], [q - 0.012, 0.70], [q - 0.012, 0.722]], 0, 0, 0, black, 36)
            else: X.slab(A, 'top', w, d, rr, 0.722, 0.75, marble, 0.004, 4); X.slab(A, 'edge', w - 0.025, d - 0.025, rr, 0.695, 0.722, black, 0.002, 3)
            for x in ((0,) if foot == 1 else (-w * 0.27, w * 0.27)): A.turn('post', [[0.036, 0.012], [0.036, 0.70]], x, 0, 0, black, 10); A.turn('foot', [[0.0, 0.0], [0.23 if foot == 1 and not round_ else 0.21 if not round_ else 0.32, 0.0], [0.23 if foot == 1 and not round_ else 0.21 if not round_ else 0.32, 0.008], [0.05, 0.022], [0.0, 0.022]], x, 0, 0, black, 20)
        q = min(w, d) / 2 - 0.02; own(K, name, f, solid=[[-w / 2, -d / 2, w / 2, d / 2, 0.75]] if not round_ else [[-q * 0.72, -q * 0.72, q * 0.72, q * 0.72, 0.75], [-q, -q * 0.4, q, q * 0.4, 0.75], [-q * 0.4, -q, q * 0.4, q, 0.75]])
    table('dt_t2', 0.68, 0.68, 0.05); table('dt_t4', 1.30, 0.72, 0.07, foot=2); table('dt_big', 1.45, 0.86, 0.10, foot=2); table('dt_r', 1.12, 1.12, 0, True); table('dt_rs', 0.80, 0.80, 0, True); table('dt_low', 0.60, 0.60, 0, True)
    def setting(A):      # what waits for a guest: a square plate with round corners, a napkin folded on it, chopsticks in paper
        X.slab(A, 'plate', 0.205, 0.205, 0.055, 0.0, 0.013, K.paint('#f4f2ec', 0.18, coat=0.4), 0.004, 3); nap = K.mat('cloth', tint='#fffdf6')
        for q_, (w_, d_, z0, z1, dx, dy) in enumerate(((0.200, 0.080, 0.0145, 0.0235, 0.0, 0.004), (0.188, 0.072, 0.0235, 0.0320, 0.004, 0.000), (0.092, 0.070, 0.0320, 0.0395, -0.046, 0.001))): X.slab(A, 'napkin', w_, d_, 0.008, z0, z1, nap, 0.0035, 2, dx, dy)
        A.box('paper', -0.085, -0.079, 0.0135, 0.050, -0.058, 0.0170, K.paint('#fbf7ee', 0.7), 0.001); A.box('sticks', 0.050, -0.073, 0.0140, 0.118, -0.064, 0.0170, K.paint('#1b1614', 0.4), 0)
    own(K, 'dt_set', setting)
    def sit(prop, tx, ty, h, t, **k):      # a chair, its marks, and what waits on the table before it
        D.seat(K, prop, tx, ty, h, t, 0.20, by=0.025, deg=6, plate=0.17, **k); e = D.to(tx, ty, h, 0.17); K.put('dt_set', e[0], e[1], 0.751, h=(h + 180) % 360 + r.uniform(-8, 8), s=1.12, solid=False)
    def bench_seat(x, y, h, t, at, plate): K.mark('seat', x, y, 0.46, h, table=t, sort='bench', at=[round(v, 3) for v in at], plate=[round(v, 3) for v in plate]); K.put('dt_set', plate[0], plate[1], 0.751, h=(h + 180) % 360 + r.uniform(-8, 8), s=1.12, solid=False)
    linen = K.glow('#ffe6c8', 0.95)
    def drums(A):      # three drums of pale cloth, one in the other, between rings of oak; its origin is the ceiling side of the uppermost ring
        def tube(n, q, z0, z1, m, k=30): P_ = [[q, z0 + (z1 - z0) * i / 4] for i in range(5)]; o = A.turn(n, P_, 0, 0, 0, m, k); return o
        def ring(q, z0, z1, m, w=0.02): A.turn('rim', [[q - w, z0], [q, z0], [q, z1], [q - w, z1], [q - w, z0]], 0, 0, 0, m, 30)
        ring(0.215, -0.075, 0.0, light); ring(0.29, -0.245, -0.235, brass, 0.006)
        for q, z0, z1 in ((0.285, -0.24, -0.07), (0.335, -0.50, -0.235), (0.285, -0.615, -0.49)): A.mesh('cloth', *sheet(q, z0, z1), linen, smooth=True)
        ring(0.337, -0.505, -0.495, brass, 0.006); ring(0.337, -0.24, -0.23, brass, 0.006); ring(0.205, -0.71, -0.61, K.mat('wood_oak', tint='#6a452b'), 0.03); A.mesh('lid', [(0.285 * cs(k * math.tau / 30), 0.285 * sn(k * math.tau / 30), -0.612) for k in range(30)], [tuple(reversed(range(30)))], linen); A.turn('rim', [[0.285, -0.4995], [0.335, -0.4995]], 0, 0, 0, linen, 30); A.pipe('rod', [(0, 0, 0.0), (0, 0, 0.55)], 0.007, black, 6, 1); [A.pipe('arm', [(-0.2 * c, -0.2 * s, -0.01), (0.2 * c, 0.2 * s, -0.01)], 0.005, black, 4, 1) for c, s in ((1, 0), (0, 1))]
    def sheet(q, z0, z1, n=30, m=4): return [(q * cs(i * math.tau / n), q * sn(i * math.tau / n), z0 + (z1 - z0) * j / m) for j in range(m + 1) for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    own(K, 'dt_drums', drums)
    def drum(x, y, z, s, lm, top): K.put('dt_drums', x, y, z, s=s, solid=False).visible_shadow = False; K.pipe('rod', [(x, y, z + 0.5 * s), (x, y, top)], 0.006, black, 6, res=1); K.lamp('bulb', x, y, z - 0.36 * s, lm=lm, k=2850, r=0.12 * s)

    # ============================================================= the dining room at the windows
    CZ, CB = 3.55, 3.36; slate2 = K.mat('tile_slate', tint='#fff0e0', size=3.0); up('floor_f', AX, 0, W, BY, 0, slate2); plas = K.mat('plaster_lime', tint='#aaa69e'); dn('ceil_a', 1.3, 1.5, W, 6.5, CZ, plas); plank = K.mat('wood_floor', tint='#a8784e'); dn('ceil_b', AX, 0, W, 1.5, CB, plank); dn('ceil_c', AX, 6.5, W, BY, CB, plank); dn('ceil_d', AX, 1.5, 1.3, 6.5, CB, plank)
    for y0, y1 in ((1.42, 1.64), (6.36, 6.58)): P.beam(K, 1.28, y0, W, y1, CB - 0.20, CZ, oak)
    P.beam(K, 1.20, 0.0, 1.42, BY, CB - 0.20, CZ, oak); [P.beam(K, AX, y - 0.1, 1.3, y + 0.1, CB - 0.14, CB + 0.02, oak) for y in (2.1, 4.35, 6.6)]
    # pillars: panels of cream cloth, dark joints upright, a strip of bronze across, light that comes up from the floor
    def pillar(x0, x1, y0, y1, ztop, sides, foot=True):      # sides: which of its faces one sees: 'l' 'r' 'f' (to the street) 'b'
        for sd in sides:
            a, w = {'f': (At(K, (x0 + x1) / 2, y0, 180), x1 - x0), 'b': (At(K, (x0 + x1) / 2, y1, 0), x1 - x0), 'l': (At(K, x0, (y0 + y1) / 2, 270), y1 - y0), 'r': (At(K, x1, (y0 + y1) / 2, 90), y1 - y0)}[sd]
            a.box('joint', -w / 2 + 0.002, 0.03, 0, w / 2 - 0.002, 0.05, ztop, bronze, 0, None, (0, 0)); g = 0.028; c = [(-w / 2, w / 2)] if w < 0.45 else [(-w / 2, -g), (g, w / 2)]
            for p0, p1 in c:
                for z0, z1 in ((0.0, 0.985), (1.005, 2.10), (2.12, ztop)): a.box('cloth', p0, 0, z0, p1, 0.045, z1, cream, 0.004)
            for z in (0.985, 2.10): a.box('strip', -w / 2, -0.004, z, w / 2, 0.03, z + 0.02, brass, 0)
        K.block(x0, y0, x1, y1, ztop)
    for y in (2.1, 4.35, 6.6): pillar(AX, 1.22, y - 0.36, y + 0.36, CB, 'frb')
    for a, b in ((0.0, 1.74), (2.46, 3.99), (4.71, 6.24), (6.96, 7.55)): q('side', [(AX, a, 0), (AX, b, 0), (AX, b, CB), (AX, a, CB)], cream); K.box('dado', AX, a, 0, AX + 0.03, b, 0.95, oak, 0.003, 1)
    [lamp(AX, y, 90, 1.85, 380) for y in (3.22, 5.47)]
    # its left wall as one comes from the kitchen: a lattice of oak in small squares over paper, light at its foot; it swings round into the room before the windows. In it a mirror in the shape of a flower
    lat = X.way([(8.36, BY), (8.36, 0.98), (6.98, 0.98)], 0.85, n=8, step=0.122); lat0 = X.way([(8.36, BY), (8.36, 0.98), (6.98, 0.98)], 0.85, n=8); wall = [w for w in X.way([(8.47, BY), (8.47, 0.87), (6.98, 0.87)], 0.95, n=8)]; pale = K.mat('plaster_lime', tint='#cfc3ae'); X.along(A0, 'paper', wall, [[0.0, CZ], [0.0, 0.0]], pale); K.wall([(8.3, BY), (8.3, 1.6), (7.7, 0.95), (6.95, 0.95)])
    for w in lat: h = math.degrees(math.atan2(-w[2], -w[3])); At(K, w[0], w[1], h).box('lat_v', -0.010, -0.012, 0.42, 0.010, 0.030, CZ, oak, 0, 2, (0, 0))
    zz = 0.42
    while zz < CZ - 0.02: X.along(A0, 'lat_h', lat0, [[0.026, zz + 0.020], [-0.008, zz + 0.020], [-0.008, zz], [0.026, zz]], oak, turn=True, sharp=30); zz += 0.122
    X.along(A0, 'lat_b', X.way([(8.33, BY), (8.33, 1.01), (6.98, 1.01)], 0.82, n=8), [[0.13, 0.42], [-0.02, 0.42], [-0.02, 0.0]], oak); K.box('lat_e', 6.92, 0.0, 0, 6.98, 1.06, CZ, oak, 0.004, 1); P.strip_light(At(K, 8.44, 8.6, 270), 0.1, 6.6, 0, 0.45, 520, 2500, down=False); [K.lamp('panel', x, y, 0.45, lm=190, k=2300, w=0.05, d=0.5, aim=(x, y, 3)) for x, y in ((8.25, 1.55), (7.85, 1.08), (7.3, 0.93))]
    def flower(A):      # like a leaf of clover: a tall narrow lobe above and below, a wide one between them, all corners round
        def lobes(d):
            q_ = 0.13 - d * 0.5; arc = lambda x, z: [(x - q_ + q_ * cs(a), z - q_ + q_ * sn(a)) for a in [math.pi / 2 * i / 6 for i in range(7)]]; Q = arc(0.40 - d, 0.34 - d) + [(0.255 - d, 0.34 - d)] + arc(0.255 - d, 0.62 - d)
            return Q + [(-x, z) for x, z in reversed(Q)] + [(-x, -z) for x, z in Q] + [(x, -z) for x, z in reversed(Q)]
        O, I = lobes(0.0), lobes(0.045); n = len(O); F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        A.mesh('rim_f', [(x, -0.17, z) for x, z in O] + [(x, -0.17, z) for x, z in I], F, oak); X.band(A, 'rim_o', O, -0.17, 0.0, oak, True, True); X.band(A, 'rim_i', I, -0.17, -0.06, oak, True); A.mesh('pane', [(x, -0.06, z) for x, z in I], [tuple(range(n))], K.paint('#e8ecee', 0.02, 1.0, name='mirror'))
    own(K, 'dt_flower', flower); K.put('dt_flower', 8.33, 4.05, 1.95, h=270, solid=False); K.mark('mirror', 8.268, 4.05, 1.95, 270, w=0.74, hh=1.1)
    # the wall of the windows from inside: oak under them, lattice over them, thin curtains
    IN = At(K, 0, 0, 0); X.plate(IN, 'win_wall', [(-6.95, 0), (-AX, 0), (-AX, CB), (-6.95, CB)], [[(-WX1, WZ0), (-WX0, WZ0), (-WX0, WZ1), (-WX1, WZ1)]], 0.0, oak)
    IN.box('trans', -WX1 - 0.06, -0.10, 2.50, -WX0 + 0.06, 0, 2.60, oak, 0.004, 0)
    for i in range(5): x = -WX1 + 1.35 * i; IN.box('post', x - 0.05, -0.09, 2.5, x + 0.05, 0, CB - 0.0, oak, 0.004, 2, (0, 0))
    for i in range(44): x = -WX1 + (i + 0.5) * 5.4 / 44; IN.box('lat_v', x - 0.008, -0.06, 2.6, x + 0.008, -0.035, WZ1, oak, 0, 2, (0, 0))
    for i in range(6): z = 2.60 + (i + 0.5) * 0.122; IN.box('lat_h', -WX1, -0.055, z - 0.008, -WX0, -0.04, z + 0.008, oak, 0, 0)
    veil = K.glass('#f3f5f7', 0.7); n = 150;      # (thin cloth is a kind of glass that scatters: by day the street shows through it as a pale blue)
    V = [(-WX1 - 0.02 + 5.44 * i / n, -0.13 + 0.028 * math.sin(i * 0.92 + 1.3 * math.sin(i * 0.21)) * (0.6 + 0.4 * (1 - z)), 0.62 + 1.90 * z) for z in (0, 0.5, 1) for i in range(n + 1)]
    for m_, fl in ((veil, 0),): IN.mesh('veil', V, [f for j in range(2) for i in range(n) for f in [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)]], m_, smooth=True, sharp=80)
    K.wall([(AX, 0.06), (6.95, 0.06)])
    # benches: one round the windows, one on the lattice, one before the pillars; tables of white marble before them
    kw = dict(back=green, seat=tan, shell=oak, toe=black); X.bench(A0, [(2.05, 1.05), (2.05, 0.24), (6.75, 0.24), (6.75, 1.05)], 0.5, high=1.08, ends=(True, True), **kw); K.block(2.05, 0.2, 6.75, 0.8, 1.0)
    for i, x in enumerate((3.05, 4.40, 5.75)): t = 'w%d' % i; K.put('dt_t2', x, 1.14, h=180); K.mark('table', x, 1.14, 0.75, id=t, w=0.68, d=0.68); bench_seat(x, 0.62, 0, t, ((3.72, 5.08, 5.08)[i], 1.34), (x, 0.97)); sit('dt_chair', x, 1.48, 180, t)
    X.bench(A0, [(7.55, 2.2), (8.24, 2.2), (8.24, 5.05), (7.55, 5.05)], 0.42, high=1.06, box=0.14, ends=(True, True), **kw); K.block(7.66, 2.15, 8.3, 5.1, 1.0); X.bench(A0, [(7.55, 5.22), (8.24, 5.22), (8.24, 8.55), (7.55, 8.55)], 0.42, high=1.06, box=0.14, ends=(True, True), **kw); K.block(7.66, 5.2, 8.3, 8.6, 1.0)
    for i, y in enumerate((2.98, 4.36, 6.1, 7.6)):
        t = 'r%d' % i; ro = i == 2; K.put('dt_rs' if ro else 'dt_t2', 7.36, y, h=270); K.mark('table', 7.36, y, 0.75, id=t, **(dict(r=0.4) if ro else dict(w=0.68, d=0.68))); bench_seat(7.86, y, 270, t, (7.10, y - 0.62), (7.53, y)); sit('dt_chair', 7.02 - 0.04 * ro, y, 90, t)
    X.bench(A0, [(2.12, 6.95), (1.44, 6.95), (1.44, 2.55), (2.12, 2.55)], 0.42, high=1.06, box=0.14, ends=(True, True), **kw); K.block(1.4, 2.5, 2.02, 7.0, 1.0)
    for i, y in enumerate((3.35, 4.75, 6.15)): t = 'l%d' % i; K.put('dt_t2', 2.33, y, h=90); K.mark('table', 2.33, y, 0.75, id=t, w=0.68, d=0.68); bench_seat(1.84, y, 90, t, (2.6, y + 0.62), (2.16, y)); sit('dt_chair', 2.67, y, 270, t)
    K.put('dt_r', 4.85, 3.50); K.mark('table', 4.85, 3.50, 0.75, id='c0', r=0.56)
    for h in (38, 142, 218, 322): e = D.to(4.85, 3.50, h, -0.56); sit('dt_chair', e[0], e[1], h, 'c0', at=D.to(4.85, 3.50, h, -1.34))
    K.put('dt_t2', 4.85, 5.60, h=90); K.mark('table', 4.85, 5.60, 0.75, id='c1', w=0.68, d=0.68); [sit('dt_chair', 4.85 + s * 0.34, 5.60, 270 if s > 0 else 90, 'c1', at=[4.85 + s * 0.62, 5.05]) for s in (-1, 1)]
    K.put('dt_big', 4.85, 7.35); K.mark('table', 4.85, 7.35, 0.75, id='c2', w=1.45, d=0.86); [sit('dt_chair', 4.85 + x, 7.35 + s * 0.43, 180 if s > 0 else 0, 'c2', at=[4.85 + x * 2.8, 7.35 + s * 0.62]) for s in (-1, 1) for x in (-0.36, 0.36)]
    drum(4.85, 3.50, 3.10, 1.0, 2100, CZ); drum(4.85, 5.75, 3.18, 1.12, 2300, CZ); [drum(x, 1.14, 2.72, 0.5, 620, CB) for x in (3.05, 5.75)]; drum(4.45, 1.9, 2.98, 0.62, 760, CZ)

    # ============================================================= the wall with the opening, and the room under the hanging tree
    rose = K.mat('paper_clouds', tint='#fff4ec'); q3 = [(3.45, 0.0), (6.15, 0.0), (6.15, 2.55), (3.45, 2.55)]
    for y, h, m in ((BY, 0, rose), (BY - 0.25, 180, light)): s = -1 if h == 0 else 1; X.plate(At(K, 0, y, h), 'between', sorted_ccw([(s * AX, 0), (s * 3.45, 0), (s * 3.45, 2.55), (s * 6.15, 2.55), (s * 6.15, 0), (s * W, 0), (s * W, 3.75), (s * AX, 3.75)]), [], 0.0, m)
    FR = At(K, 0, BY - 0.25)
    for a0, a1, z0, z1 in ((3.33, 3.47, 0, 2.67), (6.13, 6.27, 0, 2.67), (3.47, 6.13, 2.53, 2.67)): FR.box('stone', a0, -0.03, z0, a1, 0.28, z1, stone, 0.005)
    K.wall([(AX + 0.02, BY - 0.12), (3.4, BY - 0.12)]); K.wall([(6.2, BY - 0.12), (W, BY - 0.12)]); K.box('dado_b', AX, BY - 0.0, 0, 3.33, BY + 0.03, 0.95, oak, 0.003, 1); K.box('dado_b', 6.27, BY, 0, W, BY + 0.03, 0.95, oak, 0.003, 1)
    TZ, TB = 3.74, 3.44; up('floor_g', AX, BY - 0.25, W, KY, 0, slate2); up('floor_h', 2.0, 10.2, 7.2, 14.9, 0.003, K.mat('wood_floor', tint='#8a6244')); [K.box('floor_i', *a, 0.004, stone) for a in ((1.92, 10.12, 0, 7.28, 10.2), (1.92, 14.9, 0, 7.28, 14.98), (1.92, 10.2, 0, 2.0, 14.9), (7.2, 10.2, 0, 7.28, 14.9))]
    brown = K.mat('linen', tint='#4a3b30'); dn('ceil_t', AX, BY, W, KY, TZ, brown); RX0, RX1, RY0, RY1 = 3.05, 6.15, 10.5, 13.6; hills = K.mat('relief_hills', rough=0.7, coat=0.9); dn('relief', RX0, RY0, RX1, RY1, TZ - 0.05, hills); [K.lamp('bulb', x, y, 3.47, lm=150, k=2800, r=0.04) for x, y in ((RX0 + 0.12, 12.05), (RX1 - 0.12, 12.05), (4.6, RY0 + 0.12), (4.6, RY1 - 0.12))]
    B_ = lambda x0, y0, x1, y1: P.beam(K, x0, y0, x1, y1, TB, TZ, light)
    for y in (RY0 - 0.22, RY1): B_(AX, y, W, y + 0.22)
    for x in (RX0 - 0.22, RX1): B_(x, RY0, x + 0.22, RY1)
    for x0, x1 in ((AX, RX0 - 0.22), (RX1 + 0.22, W)): B_(x0, 12.0, x1, 12.18)
    for x in (AX, W - 0.2): B_(x, BY, x + 0.2, KY)
    for (x0, y0), (x1, y1) in (((RX0 - 0.1, RY0 - 0.1), (1.6, BY + 0.05)), ((RX1 + 0.1, RY0 - 0.1), (7.6, BY + 0.05)), ((RX0 - 0.1, RY1 + 0.1), (1.5, KY - 0.05)), ((RX1 + 0.1, RY1 + 0.1), (7.7, KY - 0.05))): d = Vector((x1 - x0, y1 - y0)); L = d.length; a = At(K, x0, y0, 180 - math.degrees(math.atan2(d.y, d.x)), 0); a.box('beam', 0, -0.10, TB + 0.01, L, 0.10, TZ, light, 0.008, 0)
    # its right wall: pillars and cream cloth between them; on the left pillars that stand free toward the bar
    q('tree_l', [(AX, 13.4, 0), (AX, KY, 0), (AX, KY, TZ), (AX, 13.4, TZ)], cream); K.box('dado_d', AX, 13.4, 0, AX + 0.03, KY, 0.95, oak, 0.003, 1); q('tree_r', [(W, KY, 0), (W, BY, 0), (W, BY, TZ), (W, KY, TZ)], cream); K.box('dado_c', W - 0.03, BY, 0, W, KY, 0.95, oak, 0.003, 1)
    for y in (9.75, 12.1, 14.5): pillar(W - 0.24, W + 0.02, y - 0.34, y + 0.34, TB + 0.05, 'lfb'); lamp(W - 0.24, y, 270, 1.95, 460) if y != 12.1 else None
    lamp(W, 10.95, 270, 1.95, 430); lamp(W, 13.3, 270, 1.95, 430)
    for y in (9.3, 11.75, 14.0): pillar(0.18, 0.82, y - 0.32, y + 0.32, ZT, 'lrfb'); lamp(0.82, y, 90, 1.95, 420); lamp(0.18, y, 270, 1.95, 380)
    P.beam(K, 0.30, BY - 0.2, 0.70, KY, TB - 0.12, ZT + 0.02, oak)
    # the island: benches back to back round a planter of oak with lanterns on its rim
    kw2 = dict(back=teal, seat=tealh, shell=light, toe=black, piping=pipeg); IX0, IX1, IY0, IY1 = 3.0, 6.2, 11.0, 12.75
    X.bench(A0, [(IX0 - 0.06, IY1 + 0.62), (IX0 - 0.06, IY1), (IX1 + 0.06, IY1), (IX1 + 0.06, IY1 + 0.62)], 0.42, high=1.10, every=0.95, **kw2); K.block(IX0, IY1, IX1, IY1 + 0.58, 1.05)
    X.bench(A0, [(IX0, IY0), (IX0, IY1 - 0.05)], 0, high=1.02, every=0.8, **kw2); X.bench(A0, [(IX1, IY1 - 0.05), (IX1, IY0)], 0, high=1.02, every=0.8, **kw2); K.block(IX0 - 0.56, IY0, IX1 + 0.56, IY1, 1.0)
    for a in ((IX0, IY0, IX0 + 0.42, IY1), (IX1 - 0.42, IY0, IX1, IY1), (IX0 + 0.42, IY0, IX1 - 0.42, IY0 + 0.34), (IX0 + 0.42, IY1 - 0.34, IX1 - 0.42, IY1)): K.box('plant_t', a[0], a[1], 0.90, a[2], a[3], 0.955, light, 0.005, 1)
    K.box('plant_f', IX0, IY0 - 0.02, 0, IX1, IY0, 0.90, light, 0.003, 1); [K.add('plant_i', v, [(0, 1, 2, 3)], light) for v in (((IX0 + 0.42, IY1 - 0.34, 0.62), (IX1 - 0.42, IY1 - 0.34, 0.62), (IX1 - 0.42, IY1 - 0.34, 0.9), (IX0 + 0.42, IY1 - 0.34, 0.9)), ((IX1 - 0.42, IY0 + 0.34, 0.62), (IX0 + 0.42, IY0 + 0.34, 0.62), (IX0 + 0.42, IY0 + 0.34, 0.9), (IX1 - 0.42, IY0 + 0.34, 0.9)), ((IX0 + 0.42, IY0 + 0.34, 0.62), (IX0 + 0.42, IY1 - 0.34, 0.62), (IX0 + 0.42, IY1 - 0.34, 0.9), (IX0 + 0.42, IY0 + 0.34, 0.9)), ((IX1 - 0.42, IY1 - 0.34, 0.62), (IX1 - 0.42, IY0 + 0.34, 0.62), (IX1 - 0.42, IY0 + 0.34, 0.9), (IX1 - 0.42, IY1 - 0.34, 0.9)))]; up('plant_b', IX0 + 0.42, IY0 + 0.34, IX1 - 0.42, IY1 - 0.34, 0.62, stone); [K.lamp('panel', (IX0 + IX1) / 2, y, 0.88, lm=420, k=2400, w=2.2, d=0.02, aim=((IX0 + IX1) / 2, y + s, 0.7)) for y, s in ((IY0 + 0.36, 1), (IY1 - 0.36, -1))]
    def tlamp(A): A.box('foot', -0.075, -0.075, 0, 0.075, 0.075, 0.09, bronze, 0.004); A.box('shade', -0.07, -0.07, 0.09, 0.07, 0.07, 0.235, paper, 0); [A.box('bar', x - 0.004, y - 0.004, 0.09, x + 0.004, y + 0.004, 0.27, brass, 0) for x in (-0.072, 0.072) for y in (-0.072, 0.072)]; A.box('lid', -0.078, -0.078, 0.235, 0.078, 0.078, 0.243, brass, 0.002); A.box('grip', -0.072, -0.004, 0.262, 0.072, 0.004, 0.27, brass, 0)
    own(K, 'dt_tlamp', tlamp); [(K.put('dt_tlamp', x, y, 0.955, solid=False), K.lamp('bulb', x, y, 1.13, lm=190, k=2700, r=0.05)) for x in (IX0 + 0.75, IX1 - 0.75) for y in (IY1 - 0.17,)]; [(K.put('dt_tlamp', x, IY0 + 0.17, 0.955, solid=False), K.lamp('bulb', x, IY0 + 0.17, 1.13, lm=150, k=2700, r=0.05)) for x in (IX0 + 0.6, IX1 - 0.6)]
    for i, x in enumerate((3.82, 5.38)):
        t = 'k%d' % i; K.put('dt_t4', x, 13.68); K.mark('table', x, 13.68, 0.75, id=t, w=1.30, d=0.72)
        for s in (-1, 1): bench_seat(x + s * 0.32, 13.14, 0, t, (x + (0.86 if i else -0.86), 13.66), (x + s * 0.32, 13.50)); sit('dt_chair', x + s * 0.33, 14.04, 180, t, at=[x + s * 0.33, 14.94])
    for s, x0, h in ((-1, IX0, 270), (1, IX1, 90)):
        for i, y in enumerate((11.42, 12.38)): t = '%s%d' % ('st'[s > 0], i); x = x0 + s * 0.86; K.put('dt_t2', x, y, h=h, s=0.94); K.mark('table', x, y, 0.705, id=t, w=0.64, d=0.64); K.mark('seat', x0 + s * 0.38, y, 0.46, h, table=t, sort='bench', at=[round(x, 3), (10.74, 13.08)[i]], plate=[round(x - s * 0.16, 3), y]); D.seat(K, 'dt_chair', x + s * 0.32, y, (h + 180) % 360, t, 0.20, by=0.02, deg=6, plate=0.16, at=[round(x + s * 0.50, 3), (10.72, 13.10)[i]]); K.put('dt_set', x - s * 0.16, y, 0.706, h=h + 180, solid=False); K.put('dt_set', x + s * 0.16, y, 0.706, h=h, solid=False)
    for i, (x, sx) in enumerate(((2.0, 1), (7.25, -1))):      # a round booth in each corner beside the opening
        t = 'g%d' % i; X.bench(A0, [(x - 0.80, BY + 1.0), (x - 0.80, BY + 0.10), (x + 0.80, BY + 0.10), (x + 0.80, BY + 1.0)], 0.62, high=1.06, box=0.14, **kw); K.put('dt_rs', x, BY + 1.02); K.mark('table', x, BY + 1.02, 0.75, id=t, r=0.40); K.block(x - 0.8, BY, x + 0.8, BY + 0.66, 1.0); [K.block(x + s * 0.8 - 0.05, BY, x + s * 0.8 + 0.05, BY + 1.0, 1.0) for s in (-1, 1)]
        for a, b, h in ((0.0, 0.46, 0), (-0.42, 0.72, 58), (0.42, 0.72, 302)): p = (x, BY + 1.02 - 0.22) if h == 0 else (x + (0.2 if a > 0 else -0.2), BY + 0.96); K.mark('seat', x + a, BY + b, 0.46, h, table=t, sort='bench', at=[round(x + 0.55 * sx, 3), round(BY + 1.52, 3)], plate=[round(p[0], 3), round(p[1], 3)]); K.put('dt_set', p[0], p[1], 0.751, h=(h + 180) % 360, solid=False)
    # the tree: sprays of leaves on threads, a cloud of them under the dark hills
    lf = [two(K.paint(c, 0.32, 0.25 if i > 1 else 0.0, coat=0.3)) for i, c in enumerate(('#2f8f58', '#1f6b45', '#8fc79b', '#cfc9ae'))]
    def spray(seed):
        def f(A):
            R = __import__('random').Random(seed); up_ = Vector((0, 0, 1))
            for k in range(11):
                d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.5, 0.6))).normalized(); s = d.cross(up_).normalized(); n = s.cross(d); b = d * R.uniform(0.02, 0.085); l, w = R.uniform(0.06, 0.09), R.uniform(0.020, 0.030); m = lf[R.choice((0, 0, 1, 1, 2, 3))]; c = [b, b + d * l * 0.32 + s * w - n * 0.006, b + d * l * 0.62 + s * w * 0.72, b + d * l - n * 0.016, b + d * l * 0.62 - s * w * 0.72, b + d * l * 0.32 - s * w - n * 0.006, b + d * l * 0.45 + n * 0.007]
                A.mesh('leaf', c, [(6, i, (i + 1) % 6) for i in range(6)], m)
            A.pipe('twig', [(-0.09, 0, 0.01), (0.0, 0.01, 0.0), (0.10, -0.02, 0.015)], 0.0022, K.paint('#4a3a28', 0.6), 4, 1)
        return f
    for i in range(4): own(K, 'dt_spray%d' % i, spray(11 + i))
    R = __import__('random').Random(4); thread = K.paint('#b9b4aa', 0.4, 0.6); cx, cy = 4.6, 12.0
    for i in range(64):
        a, d = R.random() * math.tau, R.random() ** 0.6; x, y = cx + cs(a) * d * 1.42, cy + sn(a) * d * 1.28; z = 2.62 + 0.40 * (x - cx) / 1.42 * 0.6 + R.gauss(0, 0.15) + 0.16 * d; z = min(3.40, max(2.35, z + 0.1)); o = K.put('dt_spray%d' % (i % 4), x, y, z, h=R.uniform(0, 360), s=R.uniform(0.75, 1.2), solid=False); K.pipe('thread', [(x, y, z), (x, y, TZ - 0.05)], 0.0009, thread, 3, res=1)
    for x, y in ((3.6, 11.0), (5.6, 11.0), (3.6, 13.1), (5.6, 13.1), (4.6, 12.0)): K.lamp('spot', x, y, TZ - 0.08, lm=620, k=2900, deg=70, soft=0.8, r=0.03, aim=(cx + (x - cx) * 0.6, cy + (y - cy) * 0.8, 1.0)); K.put('downlight', x, y, TZ - 0.05, solid=False)

    # ============================================================= the kitchen behind glass, where dumplings are folded
    KX0, KX1 = 1.85, 8.0; F = At(K, 0, KY); X.plate(F, 'k_wall', [(AX, 0), (0.66, 0), (0.66, 2.12), (1.50, 2.12), (1.50, 0), (W, 0), (W, TZ), (AX, TZ)], [[(KX0, 1.0), (KX1, 1.0), (KX1, 2.52), (KX0, 2.52)]], 0.0, light); X.plate(At(K, 0, KY + 0.16, 0), 'k_back', [(-W, 0), (-1.50, 0), (-1.50, 2.12), (-0.66, 2.12), (-0.66, 0), (-AX, 0), (-AX, TZ), (-W, TZ)], [[(-KX1, 1.0), (-KX0, 1.0), (-KX0, 2.52), (-KX1, 2.52)]], 0.0, tile); X.band(F, 'k_rev', [(KX1, 1.0), (KX1, 2.52), (KX0, 2.52), (KX0, 1.0)], 0.0, 0.16, light, True)
    X.band(F, 'k_door_r', [(1.50, 0), (1.50, 2.12), (0.66, 2.12), (0.66, 0)], 0.0, 0.16, light); P.door(F, 0.66, 1.50, 2.12, light, steel, None, 0.04, glass=0.15, kick=0.25, lever=False, closer=False); P.panels(F, 1.62, W - 0.02, 0.0, 0.94, light, 6, ((0.12, 0.92),), rail=0.07, raised=False); F.box('k_sill', KX0 - 0.1, -0.09, 0.95, KX1 + 0.1, 0.16, 1.0, stone, 0.005); K.wall([(AX, KY + 0.05), (W, KY + 0.05)]); n = 5
    for i in range(n + 1): x = KX0 + (KX1 - KX0) * i / n; F.box('k_mull', x - 0.02, 0.05, 1.0, x + 0.02, 0.10, 2.52, bronze, 0.002, None, (0, 0))
    for i in range(n): a, b = [KX0 + (KX1 - KX0) * k / n for k in (i, i + 1)]; F.face('k_pane', a + 0.02, 1.0, b - 0.02, 2.52, 0.075, glass)
    F.face('k_band', KX0, 2.74, KX1, 3.16, -0.004, K.mat('paper_clouds', tint='#ffe2b4', glow=0.9, id='k_band'));      # (a painted band, lit from behind)
    F.box('k_frame', KX0 - 0.03, -0.02, 2.70, KX1 + 0.03, 0, 2.74, bronze, 0.002); F.box('k_frame', KX0 - 0.03, -0.02, 3.16, KX1 + 0.03, 0, 3.20, bronze, 0.002)
    up('k_floor', AX, KY + 0.16, W, K.d, 0, K.mat('tile_quarry')); dn('k_ceil', AX, KY + 0.16, W, K.d, 3.1, white); q('k_l', [(AX, KY, 0), (AX, K.d, 0), (AX, K.d, 3.1), (AX, KY, 3.1)], tile); q('k_r', [(W, K.d, 0), (W, KY, 0), (W, KY, 3.1), (W, K.d, 3.1)], tile); q('k_e', [(AX, K.d, 0), (W, K.d, 0), (W, K.d, 3.1), (AX, K.d, 3.1)], tile)
    T0, T1 = KY + 0.24, KY + 0.98; K.box('k_top', KX0, T0, 0.86, KX1, T1, 0.90, steel, 0.004, 1); [K.box('k_leg', x, y, 0, x + 0.04, y + 0.04, 0.86, steel) for x in (KX0 + 0.05, 3.9, 6.0, KX1 - 0.09) for y in (T0 + 0.03, T1 - 0.08)]; K.box('k_low', KX0 + 0.05, T0 + 0.05, 0.28, KX1 - 0.05, T1 - 0.05, 0.30, steel); K.block(KX0, KY, KX1, T1, 0.9)
    bam = K.mat('wood_ash', tint='#d9b173'); dough = K.paint('#efe5d2', 0.5)
    def baskets(k):      # round baskets of bamboo, one on the other, a woven lid on the uppermost
        def f(A):
            for i in range(k): z = i * 0.072; A.turn('b', [[0.0, z + 0.012], [0.15, z + 0.004], [0.172, z], [0.176, z + 0.006], [0.176, z + 0.062], [0.170, z + 0.066], [0.156, z + 0.066]], 0, 0, 0, bam, 22)
            z = k * 0.072; A.turn('lid', [[0.176, z], [0.177, z + 0.022], [0.15, z + 0.040], [0.08, z + 0.054], [0.02, z + 0.058], [0.018, z + 0.070], [0.0, z + 0.072]], 0, 0, 0, bam, 22)
        return f
    for k in (3, 5): own(K, 'dt_steam%d' % k, baskets(k))
    def pleats(A):      # dumplings in rows on a tray, their folds drawn together at the top
        A.box('tray', -0.30, -0.20, 0, 0.30, 0.20, 0.012, steel, 0.003)
        for i in range(6):
            for j in range(4):
                x, y, a = -0.25 + i * 0.1 + r.uniform(-.006, .006), -0.15 + j * 0.1 + r.uniform(-.006, .006), r.random() * 6; o = A.turn('d', [[0.026, 0.012], [0.036, 0.022], [0.033, 0.034], [0.016, 0.047], [0.007, 0.053], [0.0, 0.057]], x, y, 0, dough, 12)
                for v in o.data.vertices: v.co += v.normal * 0.0024 * math.sin(math.atan2(v.co.y - y, v.co.x - x) * 6 + a) if v.co.z > 0.03 else Vector()
    own(K, 'dt_tray', pleats)
    for i, x in enumerate((2.12, 2.56, 3.25, 3.92, 4.5, 5.2, 5.88, 6.6, 7.1, 7.58)): K.put(('dt_steam5', 'dt_steam3', 'dt_tray', 'dt_tray', 'cutting_board', 'dt_tray', 'dt_tray', 'dt_steam3', 'dt_steam5', 'dt_steam5')[i], x, T0 + (0.24 if i in (0, 1, 7, 8, 9) else 0.40) + r.uniform(-.02, .02), 0.90, h=180 + r.uniform(-5, 5), solid=False)
    K.put('bowl_stack', 4.75, T0 + 0.2, 0.9, solid=False); D.line(K, K.d - 0.02, [('stove_wok', 2.2), ('prep_table', 3.8), ('prep_table', 5.4), ('fridge_steel', 7.4)]); K.put('range_hood_long', 2.6, K.d - 0.012, 2.35, h=180, solid=False); K.put('shelf_wall_steel', 4.6, K.d - 0.012, 1.5, h=180, solid=False); [K.put('dt_steam5', x, K.d - 0.40, 0.9, solid=False) for x in (3.45, 3.85, 5.0)]; K.put('dt_steam3', 5.5, K.d - 0.40, 0.9, solid=False); K.put('containers', 5.9, K.d - 0.35, 0.9, h=180, solid=False)
    for x in (2.2, 4.5, 6.8): K.lamp('panel', x, KY + 1.1, 3.04, lm=2600, k=3900, w=1.5, d=0.3); K.box('k_light', x - 0.75, KY + 0.95, 3.06, x + 0.75, KY + 1.25, 3.085, K.glow('#f6f4ec', 6))

    K.lamp('panel', HX, BY0 - 0.12, 3.42, lm=1500, k=3000, w=4.2, d=0.05, aim=(HX, BY0 - 1.6, 5.0))      # hidden on the rim of the niche: it lights the ceiling before the bar

    # a little light from nowhere: the photographs were taken long enough to show the wood in the dark corners as well, and so does an eye that has got used to them
    for x, y, z, lm, w, d, aim in ((HX, (L0 + HE) / 2, 2.0, 950, 3.2, 5.0, (HX, (L0 + HE) / 2, 4.0)), (-0.7, 3.3, 2.2, 850, 1.6, 3.2, (0.3, 3.8, 1.0)), (HX, 10.3, 2.3, 850, 5.0, 3.4, (HX, 10.3, 4.0)), (4.9, 4.4, 2.2, 1500, 4.5, 5.0, (4.9, 4.4, 4.0)), (4.9, 4.4, 3.2, 700, 4.5, 5.0, None), (4.6, 12.0, 2.3, 600, 5.0, 4.5, (4.6, 12.0, 4.0))): K.lamp('panel', x, y, z, lm=lm, k=2850, w=w, d=d, aim=aim)

    # ============================================================= seats by the bar
    kw3 = dict(back=K.mat('velvet', tint='#5b6a50'), seat=K.mat('leather', tint='#d3bb9d'), shell=black, toe=black)
    for s in (-1, 1):
        x0, x1 = (HX - 2.95, HX - 0.98) if s < 0 else (HX + 0.98, HX + 2.95); X.bench(A0, [(x0, 9.47), (x1, 9.47)], 0, high=0.98, every=0.66, **kw3); K.block(x0, 9.4, x1, 10.0, 0.95)
        for i, x in enumerate((x0 + 0.5, x1 - 0.5)): t = 'n%d%d' % (s > 0, i); K.put('dt_low', x, 10.34, s=0.92); K.mark('table', x, 10.34, 0.69, id=t, r=0.27); K.mark('seat', x, 9.86, 0.46, 0, table=t, sort='bench', at=[round(x + (0.5 if i else -0.5), 3), 10.40], plate=[round(x, 3), 10.22]); K.put('candle_votive', x + 0.06, 10.40, 0.69, solid=False)

    # ---- lamps in the ceilings
    for x in (HX - 0.44, HX + 0.44): [(K.lamp('spot', x, y, ZT - 0.06, lm=760, k=2900, deg=74, soft=0.8, r=0.025), K.put('downlight', x, y, ZT, solid=False)) for y in (1.7, 4.0, 6.3)]
    for x, y in ((-7.0, 8.5), (-3.4, 8.5), (HX, 8.6), (-7.0, 10.8), (HX, 10.8), (-3.4, 10.8), (-1.0, 9.0), (-1.0, 11.2)): K.lamp('spot', x, y, ZT - 0.06, lm=640, k=2900, deg=72, soft=0.8, r=0.025); K.put('downlight', x, y, ZT, solid=False)
    for x, y in ((-1.5, 2.6), (-1.5, 4.2), (-0.9, 6.2)): K.lamp('spot', x, y, ZS - 0.14, lm=760, k=2800, deg=78, soft=0.8, r=0.025); K.put('downlight', x, y, ZS - 0.12, solid=False)
    for x, y, z in ((2.33, 3.35, CZ), (2.33, 4.75, CZ), (2.33, 6.15, CZ), (7.36, 2.98, CZ), (7.36, 4.36, CZ), (7.36, 6.1, CZ), (7.36, 7.6, CB), (4.85, 7.35, CB), (4.40, 1.14, CB), (3.6, 4.6, CZ), (6.1, 5.3, CZ)): K.lamp('spot', x, y, z - 0.02, lm=600, k=2900, deg=56, soft=0.7, r=0.025); K.put('downlight', x, y, z, solid=False)
    for x, y in ((1.5, 13.8), (7.7, 13.8), (2.0, 9.75), (7.25, 9.75), (1.9, 12.3), (7.3, 12.3), (4.6, 9.7)): K.lamp('spot', x, y, TZ - 0.02, lm=400, k=2900, deg=60, soft=0.7, r=0.025); K.put('downlight', x, y, TZ, solid=False)

    for x in (1.3, 2.8, 6.6, 8.0): K.lamp('spot', x, BY + 0.75, TZ - 0.02, lm=420, k=2900, deg=60, soft=0.8, r=0.03, aim=(x, BY, 1.5))

    # ---- the small things
    D.fittings(K, [('exit', 0.9, BY, 0, 2.95), ('extinguisher', 0.3, 6.6, 270, 0.95), ('switch', AX, 7.75, 90, 1.14, 3), ('thermostat', AX, 8.2, 90, 1.5), ('fire_alarm', W, 9.2, 270, 1.2)],
        [('sprinkler', HX, 2.6, ZT), ('sprinkler', HX, 5.2, ZT), ('sprinkler', -7.0, 9.6, ZT), ('sprinkler', -3.4, 9.6, ZT), ('sprinkler', 3.4, 5.4, CZ), ('sprinkler', 6.2, 2.6, CZ), ('sprinkler', 1.9, 11.2, TZ), ('sprinkler', 7.6, 11.2, TZ), ('smoke', 6.2, 4.4, CZ), ('smoke', -5.9, 9.7, ZT), ('camera', -2.0, 7.0, ZS - 0.12), ('vent', 3.4, 2.4, CZ), ('vent', 6.3, 5.9, CZ), ('vent', 2.2, 14.6, TZ), ('vent', 7.0, 14.6, TZ), ('speaker', 3.5, 6.1, CZ), ('speaker', -4.0, 9.7, ZT)])

    # ---- who stands and walks where, and what nobody walks through
    K.wall([(HX + 1.62, L0), (0.3, L0), (0.3, HE), (HR, HE)]); K.wall([(HL, HE + 0.05), (HL, L0), (HX - 1.62, L0)]); K.wall([(HX - 1.62, 0.2), (HX - 1.35, 0.2), (HX - 1.35, L0), (HX - 1.62, L0)]); K.wall([(HX + 1.62, 0.2), (HX + 1.35, 0.2), (HX + 1.35, L0), (HX + 1.62, L0)]); K.wall([(-W, HE + 0.1), (HL, HE + 0.1)]); K.wall([(HR, HE + 0.1), (AX, HE + 0.1)]); K.wall([(-W, HE), (-W, BY0), (AX, BY0), (AX, KY)]); K.wall([(AX, 0), (AX, HE + 0.1)]); K.wall([(W, BY), (W, KY)]); K.wall([(AX, KY), (AX, K.d), (W, K.d), (W, KY)])
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((HX, 0.45), (HX, 1.4), (HX, 4.0), (HX, 7.0), (HX, 8.5), (HX, 10.6), (HX, 11.0)); way((HX, 8.5), (-1.3, 8.5), (1.2, 8.05), (3.4, 8.45), (4.8, 8.52), (6.2, 8.45), (6.18, 6.7), (6.2, 4.95), (6.2, 2.3), (4.85, 2.15), (3.42, 2.3), (3.42, 4.95), (3.42, 6.7), (3.4, 8.45)); way((3.42, 4.95), (4.85, 4.95), (6.2, 4.95)); way((4.8, 8.52), (4.8, 9.6), (4.8, 10.55), (2.0, 10.6), (1.05, 10.6), (-1.3, 10.6), (-1.3, 8.5)); way((4.8, 10.55), (7.25, 10.6)); way((1.05, 10.6), (1.1, 12.9), (1.4, 14.9), (4.6, 14.98), (7.6, 14.9), (7.55, 13.15)); way((1.05, 10.6), (2.1, 10.74)); way((1.1, 12.9), (2.1, 13.08)); way((1.4, 14.9), (1.08, 15.9), (1.1, 17.2), (2.4, 17.2), (4.6, 17.2), (6.4, 17.2), staff=1); way((HX, 11.0), (-8.0, 11.0)); way((HX, 11.0), (-1.6, 11.0), (-1.3, 10.6)); way((3.42, 2.3), (3.72, 1.5)); way((4.85, 2.15), (5.08, 1.5)); way((6.2, 4.95), (6.75, 5.45)); way((6.18, 6.7), (6.72, 6.9)); way((1.4, 14.9), (2.5, 14.1)); way((7.55, 13.15), (6.6, 13.9)); way((-1.6, 11.0), (-1.55, 12.95), (-2.4, 13.0), (-7.8, 13.0), staff=1); way((HX, 1.4), (-3.0, 1.15)); way((HX, 4.0), (-3.0, 3.4)); way((-3.0, 3.4), (-2.95, 5.4), (-1.2, 5.6), (-1.15, 3.0), staff=1)
    K.mark('stand', -1.35, 2.95, h=270, role='host'); K.mark('stand', -1.35, 3.8, h=270, role='host'); [K.mark('stand', x, 13.0, h=180, role='bartender') for x in (-6.4, -4.1)]; [K.mark('stand', x, KY + 1.32, h=180, role='cook') for x in (3.2, 4.0, 5.2, 6.0)]; K.mark('stand', 2.4, K.d - 1.25, h=0, role='cook'); K.mark('stand', 1.15, 7.95, h=90, role='server'); K.mark('stand', 1.3, 14.9, h=0, role='server')
    for x, y in ((2.12, T0 + 0.24), (7.1, T0 + 0.24), (3.45, K.d - 0.4), (2.0, K.d - 0.5)): K.mark('steam', x, y, 1.34)
    K.mark('order', -2.9, 3.4, 1.11, 90, at=[-2.0, 3.4]); K.mark('idle', HX + 1.9, 1.7, h=90, role='queue', n=3)

    K.cam('door', (HX, -8.2, 1.65), (HX, 0, 2.75), 27); K.cam('street', (4.6, -9.5, 1.7), (-0.6, 0, 2.3), 24); K.cam('hall', (HX, 0.62, 1.58), (HX, 8.0, 1.52), 21); K.cam('win', (4.85, 8.65, 1.50), (4.78, 0.5, 1.40), 22); K.cam('tree', (4.6, 15.30, 1.50), (4.6, 9.0, 1.68), 16); K.cam('bar', (HX, 9.2, 1.6), (HX, 13.0, 1.75), 21); K.cam('kitchen', (4.6, 9.4, 1.6), (4.6, 16.0, 1.5), 24); K.cam('desk', (-6.6, 1.3, 1.6), (-1.6, 3.6, 1.2), 24)


def sorted_ccw(L):      # an outline, counterclockwise as seen from the front
    a = sum(L[i][0] * L[(i + 1) % len(L)][1] - L[(i + 1) % len(L)][0] * L[i][1] for i in range(len(L))); return L if a > 0 else L[::-1]
