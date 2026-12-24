# The store of charms and beads at the corner, after a photograph: all of it blush and white behind glass without frames, its door in the cut corner. A floor of pale oak; behind the panes a row of glass boxes on thin gray legs; in the middle an L of blush counters with white cases let into them, its corner toward the door;
# the long wall full of lit niches of many sizes in frames of pale wood, as if one had hung pictures close together; on the right a large screen of light in a frame, a round white pillar behind the glass, two lamps of pink glass. It is built along its long glass and turned at the end.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('pandora', None, 3.5, 29, [-0.75, 0.75]); Q = C.turned(Q, 1, -5.126); H = ROOM['h']; W, D = 5.375, 5.83; LOOKS = [dict(id='blush', suits=['jeweler'], nameInk='#3a2c2c')]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), orchid=(0.3, 0.3, 0.6), box_gift=(0.09, 0.09, 0.07), bag_gift=(0.18, 0.1, 0.22))


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=K.paint('#ead9cd', 0.42, name='blush'), trim=K.paint('#8f979c', 0.30, 0.9, name='gray_metal'), deck=C.dye(K, 'plush', '#fdfaf6'), wall=K.paint('#ecdace', 0.66, name='wall'), wood=C.dye(K, 'wood_oak', '#e2c3a2', rough=0.9), slide=K.paint('#fbf6f0', 0.4), oak=C.dye(K, 'wood_floor', '#e6c79c', rough=0.75), cream=K.paint('#f6efe8', 0.7))
    ST.shell(K, Q['P'], m['oak'], m['wall'], m['cream'], Q['closed'], H, m['white'], 0.10); boxes(K, m); counters(K, m); wall(K, m, f); over(K, m, f); marks(K)
    K.cam('a', (-10.2, -2.6, 1.62), (-1.6, 3.6, 1.35), 27); K.cam('b', (4.4, 1.3, 1.62), (-3.4, 4.6, 1.2), 20); K.cam('c', (-4.7, 1.5, 1.62), (-0.6, 5.8, 1.5), 22); K.cam('d', (-6.0, 5.0, 1.62), (3.6, 1.6, 1.1), 21); C.finish(K, 0.05, Q, staff=('#1b1b1d', '#1b1b1d'), light=0.7)


def boxes(K, m):      # the glass boxes on thin legs behind the panes: four in a row along the long glass, one on each side of the door, two on the left
    sets = [['show_bust_low', 'show_charms'], ['show_cuffs', 'show_bangles'], ['show_charms', 'show_cones'], ['show_bust_low', 'show_ringline'], ['show_bangles', 'show_ears'], ['show_charms', 'show_bracelet']]; A = At(K, 0, 0.32, 180); kw = dict(z=1.08, deep=0.46, glass=0.24, body='legs', lm=360, back='glass')
    for i in range(4): x = -2.75 + 1.06 * i; C.case(A, x, x + 1.02, m, sets[i], tint=C.SILVER if i % 2 else C.ROSE, **kw)
    B = S.wall_at(K, (-7.005, 1.86), (-5.126, 0.0)); [C.case(B.at(0, 0.30), a, a + 0.62, m, sets[4 + i], tint=C.ROSE if i else C.SILVER, **kw) for i, a in enumerate((-0.42, 2.45))]; A = At(K, -6.68, 0, 270); [C.case(A, -a - 0.98, -a, m, sets[i], tint=C.ROSE, **kw) for i, a in ((2, 2.62), (3, 3.66))]


def counters(K, m):      # an L of blush counters in the middle, those who serve stand inside it
    kw = dict(z=1.00, deep=0.62, glass=0.16, toe=0.07); A = At(K, 0, 2.55, 180); pool = [('show_charms', 'Silver charm, any of the tray', 65, C.SILVER), ('show_bracelet', 'Snake chain bracelet', 80, C.SILVER), ('ware_ear_stud', None, None, C.SILVER), ('show_ring', 'Stacking ring', 55, C.ROSE), ('ware_ear_hoop', None, None, C.ROSE), ('show_bangle', 'Open bangle', 95, C.ROSE), ('ware_chain', None, None, C.SILVER), ('show_ring_gem', 'Ring with a clear stone', 75, C.SILVER), ('ware_ear_pearl', None, None, C.ROSE)]
    C.run(A, -3.6, 1.7, m, 'C', 1.35, 5, 1.0, C.SILVER, pool=pool, sets=[['show_charms'], ['show_bracelet', 'show_charms'], ['show_rings'], ['show_charms', 'show_bangle']], **kw); B = At(K, -3.6, 0, 270); C.run(B, -4.75, -3.17, m, 'D', 1.6, 3, 1.0, C.ROSE, pool=pool, sets=[['show_charms', 'show_rings']], **kw)
    A = At(K, 0, 3.55, 180); A.box('pay', 2.15, 0.0, 0.07, 3.95, 0.60, 0.98, m['body'], 0.004, 0); A.box('top', 2.13, -0.02, 0.98, 3.97, 0.62, 1.0, m['white'], 0.003, 0); A.box('toe', 2.2, 0.04, 0, 3.9, 0.56, 0.07, m['dark'], 0); A.block(2.15, 0, 3.95, 0.6, 1.0); C.pay(K, A, 2.85, 1.0, 1.05); A.put('orchid', 3.72, 0.40, 1.0, solid=False); A.put('box_gift', 2.38, 0.34, 1.0, 172, 1.3, solid=False); A.put('mirror_table', -0.02, -0.72, 1.002, solid=False)


def wall(K, m, f):      # the niches: rows of frames of all sizes, close together
    B = C.side(K, Q, 3); at = lambda x: x + 7.005; I = K.paint('#f8f4ef', 0.5); S1, S2, S3 = ['show_bust_low', 'show_cones'], ['show_charms', 'show_ears'], ['show_bangles']; N = [(-4.75, 1.30, 0.52, 0.66, S3), (-4.08, 1.42, 0.62, 0.42, S1), (-4.08, 0.92, 0.62, 0.38, S2), (-3.30, 1.62, 0.74, 0.40, S2), (-3.45, 1.12, 0.44, 0.44, ['show_bust_low']), (-2.83, 1.05, 0.54, 0.56, S3), (-2.50, 1.68, 0.60, 0.46, S1), (-1.76, 1.72, 0.66, 0.40, S2), (-2.00, 1.16, 0.90, 0.46, ['show_bust_low', 'show_charms', 'show_cones']), (-1.02, 1.30, 0.62, 0.66, S3), (-0.30, 1.62, 0.56, 0.40, S1), (-0.36, 1.10, 0.44, 0.44, ['show_cuffs']), (0.30, 1.12, 0.62, 0.52, S1)]
    for i, (x, z, w, h, L) in enumerate(N): C.niche(B, at(x), z, w - 0.08, h - 0.08, m, m['wood'], I, deep=0.15, wide=0.038, show=(L,), tint=(C.SILVER, C.ROSE, C.GOLD)[i % 3], lm=110)
    [C.framed(B, at(x), z, w, h, m, m['wood'], pic=p, deep=0.03) for x, z, w, h, p in ((-5.55, 1.55, 0.86, 1.05, 'ad:bracelets'), (-1.10, 2.02, 0.34, 0.42, 'ad:pearls'), (1.02, 1.42, 0.36, 0.46, 'ad:hoops'))]; C.screen(B, at(0.32), 1.86, 0.92, 0.66, m, 0, 'ad:rings', m['black'], 0.8);
    A = C.side(K, Q, 2); L = A.long; C.screen(A, L * 0.40, 1.90, 2.30, 1.56, m, -0.01, m['shine'], m['wood'], wide=0.09, deep=0.05); A.lamp('panel', L * 0.40, -0.25, 1.90, lm=2600, k=4600, w=2.2, d=1.5, aim=(L * 0.40, -4.0, 1.1)); P.door(A, L * 0.80 - 0.42, L * 0.80 + 0.42, 2.15, m['wall'], m['trim'], frame=m['wall'], rows=((0.02, 0.98),)); P.exit_sign(A, f, L * 0.80, 2.5)
    C.framed(B, at(2.10), 1.30, 0.74, 1.70, m, m['wood'], pic='mirror', deep=0.03)


def over(K, m, f):
    K.turn('column', [[0.235, 0], [0.235, H]], -3.55, 0.62, 0, m['white'], 28); K.turn('foot', [[0.25, 0], [0.25, 0.09], [0.235, 0.10]], -3.55, 0.62, 0, m['white'], 28); K.block(-3.80, 0.37, -3.30, 0.87, H)
    pink = K.glow('#ffb8a4', 1.6); g = P.own(K, 'pa_lamp', lambda A: (A.turn('dome', [[0.0, -0.10], [0.05, -0.10], [0.085, -0.06], [0.092, 0.0], [0.07, 0.07], [0.035, 0.11], [0.03, 0.14]], 0, 0, 0, pink, 18), A.turn('cap', [[0.032, 0.13], [0.032, 0.17], [0.0, 0.17]], 0, 0, 0, m['trim'], 12)))
    for x, y, z in ((-4.70, 1.95, 2.42), (-3.30, 1.75, 2.18)): K.put(g, x, y, z, solid=False); K.pipe('cord', [(x, y, z + 0.16), (x, y, H)], 0.002, m['trim'], 4, res=1); K.lamp('bulb', x, y, z, lm=380, k=2700, r=0.08)
    C.cans(K, [(x, y) for x in (-5.8, -4.0, -2.2, -0.4, 1.2, 2.9, 4.5) for y in (1.1, 3.1, 4.9) if x > -5.0 or y > 2.5], H, m, 900, 3500, 74); C.heads(K, (-4.6, 4.3), (1.2, 4.3), H - 0.04, [(0.08, (-4.4, D, 1.4), 1), (0.36, (-2.6, D, 1.4), 1), (0.64, (-0.9, D, 1.4), 1), (0.92, (0.6, D, 1.4), 1)], m, 1200, 3500, 44); [P.sprinkler(K, f, x, y, H) for x, y in ((-3.2, 2.0), (0.4, 2.1), (3.6, 2.3))]; P.camera(K, f, 0.2, 0.5, H)


def marks(K):
    C.ways(K, [(-6.07, 0.93), (-5.2, 1.8), (-4.55, 1.75), (-2.2, 1.70), (1.3, 1.70), (2.75, 2.35), (4.55, 2.1)], [(-5.2, 1.8), (-4.7, 2.9), (-4.7, 4.9)], [(4.55, 2.1), (4.75, 3.2)]); C.staff_way(K, [(-2.7, 3.6), (-2.7, 4.6), (0.4, 4.6), (1.95, 4.75), (3.0, 4.85), (4.6, 5.0)], [(-2.7, 3.6), (1.4, 3.6), (1.95, 4.75)]); C.clerk(K, -1.0, 3.62, 180, 1.0); C.clerk(K, -5.6, 2.9, 135)
    for x, y, h in ((-4.6, 3.6, 60), (0.5, 1.6, 0), (4.7, 3.0, 90)): K.mark('idle', x, y, 0, h, role='stand')
