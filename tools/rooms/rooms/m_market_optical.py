# The optician in the glass corner, after a photograph: a box of glass that stands out into the concourse, all along its panes shelves of glass from knee to head with glasses on them and cups in pink, green and lime on top; behind them white walls, a floor of light boards, white tables where glasses are fitted under lamps with red shades, chairs in rose and green;
# through the black gate beside it a white wall with rows of glasses, a dark red chest of drawers, round mirrors. The room lies along the gate and bends round into the glass box.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('market_optical', None, 3.3, 79, [-0.60, 1.30]); H = ROOM['h']; X0, X1, D, XL, YL = -2.535, 2.055, 3.28, -8.205, -4.5; LOOKS = [dict(id='bright', suits=['optician'], seat='#e9e9e6', wood='#c9a578', nameInk='#2a2a2c')]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), glasses_case_row=(0.5, 0.18, 0.08))


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=K.paint('#f1f0ee', 0.40, name='lacquer'), trim=K.paint('#c4c7c9', 0.28, 1.0, name='steel_thin'), wall=K.paint('#f3f2ef', 0.62, name='wall'), floor=C.dye(K, 'wood_floor', '#c9a578', rough=0.75), wine=K.paint('#6d1620', 0.38, name='wine'), red=K.paint('#d8261c', 0.55, name='red'), frost=K.paint('#e6ecec', 0.5, name='frost'))
    ST.shell(K, Q['P'], m['floor'], m['wall'], m['white'], [2, 3], H, m['white'], 0.09); panes(K, m); back(K, m, f); tables(K, m); over(K, m, f); marks(K); C.finish(K, 0.05, staff=('#1c1c1e', '#1c1c1e'), light=0.72)
    K.cam('a', (1.6, -5.6, 1.62), (-2.4, 1.4, 1.35), 22); K.cam('b', (0.9, 0.5, 1.62), (-6.6, 1.0, 1.2), 20); K.cam('c', (-7.4, 2.6, 1.62), (-2.6, -2.6, 1.15), 20); K.cam('d', (-4.6, -0.4, 1.6), (-3.6, 3.2, 1.35), 21)


CUPS = ('#e8559a', '#35b8a6', '#b6d334', '#f0a030', '#5a9ae0')
def shelf_run(K, A, a0, a1, m, k, id=None):      # four shelves of glass behind a pane, on thin steel uprights. One sees them from both sides: outside what lies in front, inside what one can take
    n = max(1, round((a1 - a0) / 1.16)); w = (a1 - a0) / n; [A.box('post', a0 + w * i - 0.012, 0.02, 0.0, a0 + w * i + 0.012, 0.044, 2.05, m['trim'], 0.002, 2) for i in range(n + 1)]
    for j, z in enumerate((0.52, 0.94, 1.36, 1.78)):
        A.box('glass_shelf', a0, 0.05, z - 0.010, a1, 0.36, z, m['glass'], 0.001); A.box('lip', a0, 0.046, z - 0.012, a1, 0.052, z + 0.002, m['trim'], 0.001, 0); A.box('lip', a0, 0.358, z - 0.012, a1, 0.364, z + 0.002, m['trim'], 0.001, 0)
        for i in range(n):
            u = a0 + w * (i + 0.5); q = (i + j * 2 + k) % 5; A.put(('frames_both', 'frames_both_sun')[q % 2], u, 0.13, z + 0.001, solid=False)
            if j == 1 and id: B = At(K, *A.xy(u, 0.36), A.deg(0)); C.goods(B, '%s%d' % (id, i), -w / 2 + 0.08, w / 2 - 0.08, 0.07, z + 0.001, C.specs(i * 2 + k, 5, i % 2), sort='shelf', stand=0.45)
            elif j != 3: A.put(('frames_both', 'frames_both_sun')[(i + j + k) % 2], u, 0.29, z + 0.001, 0, solid=False)
            else: [A.put('ware_glasses_' + C.KIND[(i + p) % 9], u + (p - 1) * 0.32, 0.29, z + 0.001, 0, solid=False, tint=C.DYE[(i + p) % 8]) for p in range(3)]
            if j == 3 and (i + k) % 2 == 0: B = A.at(u + 0.1, 0.22); c = K.paint(CUPS[(i + k) % 5], 0.12, name='cup%d' % ((i + k) % 5)); B.turn('cup', [[0.0, z], [0.040, z], [0.058, z + 0.17], [0.054, z + 0.17], [0.037, z + 0.006], [0.0, z + 0.006]], 0, 0, 0, c, 20)
    A.block(a0, 0.0, a1, 0.37, 1.8)


def panes(K, m):      # along the three sides of the glass box and the short pane beside the gate
    shelf_run(K, At(K, 0, YL + 0.06, 180), XL + 0.45, X0 - 0.50, m, 0, 'A'); shelf_run(K, At(K, X0 - 0.06, 0, 90), YL + 0.50, -0.45, m, 2, 'B'); shelf_run(K, At(K, 0, 0.10, 180), -2.35, -1.15, m, 1); T = At(K); T.box('beam', XL, YL, 2.42, X0, YL + 0.05, 2.62, m['trim'], 0.004, 0); T.box('beam', X0 - 0.05, YL, 2.42, X0, 0, 2.62, m['trim'], 0.004, 1)


def back(K, m, f):      # the long wall opposite the gate: shining fields of glasses, the wine red chest, a round mirror, a chart; the wall at the left end
    B = C.side(K, Q, 2); at = lambda x: x - XL
    for i, x in enumerate((-7.9, -6.3, -3.2, -1.6)): C.lit_field(B, at(x), at(x) + 1.42, 0.92, 2.16, m, 8, 'W%d' % i, i * 3, sun=i == 1, edge=m['white'], lm=430, k=3900)
    A = B.at(0, -0.46); a = at(0.55); A.box('chest', a - 0.55, 0.02, 0.06, a + 0.55, 0.46, 0.86, m['wine'], 0.004, 0); A.box('toe', a - 0.5, 0.05, 0, a + 0.5, 0.44, 0.06, m['dark'], 0); C.drawers(A, a - 0.54, a + 0.54, 0.07, 0.85, 0.02, m, m['wine'], 5, 2, m['steel']); A.block(a - 0.55, 0, a + 0.55, 0.46, 0.86); A.put('vase_flowers', a - 0.3, 0.24, 0.861, 180, 0.8, solid=False); A.put('mirror_table', a + 0.2, 0.22, 0.861, solid=False); K.put('mirror_round', 0.55, D - 0.004, 1.68, 180, solid=False); v = B.p(a, -0.03, 1.68); K.mark('mirror', v.x, v.y, v.z, B.deg(180), w=0.6, hh=0.6); P.door(B, at(1.25), at(1.98), 2.1, m['white'], m['steel'], frame=m['white'], rows=((0.03, 0.97),)); P.exit_sign(B, f, at(1.6), 2.42)
    L = C.side(K, Q, 3); [C.lit_field(L, a0, a0 + 1.5, 0.92, 2.16, m, 8, 'V%d' % i, 4 + i * 3, edge=m['white'], lm=430, k=3900) for i, a0 in enumerate((0.5, 2.3, 4.1))]; C.name(L, L.long / 2, 2.62, 1.9, 0.32); C.framed(L, 6.35, 1.4, 0.75, 1.75, m, m['wine'], pic='mirror', deep=0.03, wide=0.03)


def lamp(K, x, y, z, m): A = At(K, x, y); A.turn('foot', [[0.0, z], [0.075, z], [0.075, z + 0.012], [0.010, z + 0.024], [0.010, z + 0.30], [0.0, z + 0.30]], 0, 0, 0, m['trim'], 18); A.turn('shade', [[0.150, z + 0.26], [0.062, z + 0.42]], 0, 0, 0, m['red'], 22); A.turn('shade_in', [[0.060, z + 0.42], [0.148, z + 0.26]], 0, 0, 0, K.glow('#ffdcb0', 2.2), 22); K.lamp('spot', x, y, z + 0.36, lm=330, k=2700, deg=120, soft=0.9, r=0.04)


def tables(K, m):      # two tables for fitting, chairs on both sides, a frosted screen with colored stripes between them; the desk
    for i, (x, y, c) in enumerate(((-4.35, 0.55, '#d9688f'), (-6.45, -1.35, '#7ab04a'))):
        A = At(K, x, y, 180); C.table(A, 0, 0, 1.30, 0.70, 0.75, m['body'], m['body'], 0.04, 0.05, None, None, 0.0); lamp(K, x - 0.42, y + 0.08, 0.751, m); A.put('mirror_table', 0.40, 0.10, 0.751, 200, solid=False); A.put('tablet_stand', 0.05, 0.16, 0.751, 0, solid=False); [A.put(C.again(K, 'chair_shell', 'mo_chair%d' % i, seat=c), a, -0.62, 0, 4 * a) for a in (-0.32, 0.34)]; A.put('chair_shell', 0.0, 0.62, 0, 182); C.goods(A.at(0, -0.35), 'T%d' % i, -0.22, 0.24, 0.10, 0.751, C.specs(i * 3 + 2, 3), sort='table', stand=0.48)
        for a in (-0.32, 0.34): p = A.xy(a, -0.62); K.mark('seat', *p, 0.43, A.deg(0), sort='chair', role='client', id='S%d%d' % (i, a > 0), at=A.xy(a, -1.18))
        p = A.xy(-0.84, 0.62); K.mark('stand', *p, 0, A.deg(180), role='clerk', at_seat='S%d0' % i)
    G = At(K, -3.35, -0.75, 100); G.box('foot', -0.8, -0.05, 0, 0.8, 0.05, 0.03, m['trim'], 0.002, 0); [G.box('stripe', -0.78 + 0.13 * i, -0.008, 0.03, -0.78 + 0.13 * i + 0.09, 0.008, 1.42, m['frost'] if i % 3 else K.paint(CUPS[i // 3], 0.4, name='stripe%d' % (i // 3)), 0.002, 2) for i in range(12)]; G.block(-0.8, -0.05, 0.8, 0.05, 1.4)
    E = At(K, -1.75, 1.35, 215); E.box('body', -0.75, 0.0, 0.06, 0.75, 0.55, 0.96, m['body'], 0.004, 0); E.box('top', -0.77, -0.02, 0.96, 0.77, 0.57, 1.0, m['wine'], 0.004, 0); E.block(-0.75, 0, 0.75, 0.55, 1.0); C.pay(K, E, 0.2, 1.0, 0.95); E.put('glasses_case_row', -0.42, 0.26, 1.0, solid=False)


def over(K, m, f):
    C.cans(K, [(x, y) for x in (-7.2, -5.6, -4.0) for y in (-3.4, -1.7, 0.1, 1.9)] + [(-2.2, 1.6), (-0.6, 1.9), (1.0, 1.9), (0.4, 0.6), (-1.6, 0.6)], H, m, 950, 3900, 74); C.heads(K, (XL + 0.7, YL + 0.95), (X0 - 0.9, YL + 0.95), H - 0.05, [(t, (XL + 0.7 + 4.0 * t, YL + 0.2, 1.1), 1.0) for t in (0.08, 0.36, 0.64, 0.92)], dict(m, track=m['white']), 1000, 3900, 52); C.heads(K, (X0 - 0.95, YL + 1.2), (X0 - 0.95, -0.5), H - 0.05, [(t, (X0 - 0.2, YL + 1.2 + 2.8 * t, 1.1), 1.0) for t in (0.1, 0.5, 0.9)], dict(m, track=m['white']), 1000, 3900, 52)
    [P.sprinkler(K, f, x, y, H) for x, y in ((-5.0, -0.8), (-0.2, 1.3), (-6.2, 2.4))]; P.camera(K, f, 1.6, 0.4, H)


def marks(K):
    C.ways(K, [(0.35, 0), (0.35, 1.6), (-0.6, 2.35), (-2.6, 2.4), (-4.4, 2.35), (-6.6, 2.35), (-7.2, 0.6), (-5.4, -0.2)], [(-7.2, 0.6), (-7.3, -2.2), (-6.4, -3.4), (-4.4, -3.4), (-3.7, -2.2), (-5.4, -0.2), (-5.5, 1.7), (-6.6, 2.35)]); C.staff_way(K, [(-2.6, 0.6), (-3.2, 1.9), (-2.6, 2.4)]); C.clerk(K, -5.2, 0.75, 120)
    for x, y, h in ((-5.0, -3.5, 180), (-3.75, -2.9, 90), (-5.7, 2.2, 0)): K.mark('idle', x, y, 0, h, role='stand')
