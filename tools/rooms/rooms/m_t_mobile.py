# The phone store beside the department store on the lower floor, after a photograph of it: pale gray planks, a ceiling as dark as slate with thin white lines of light, and one color: magenta, as glass on the left wall, as light behind the counters, in a box that hangs over them. A white ribbed pillar stands just inside the door;
# on the right cartons on lit shelves in black frames with white words over them, before them a dark round table with gray chairs; in the middle long oak tables with phones.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S, phones as T
from dining import to

DEEP, H = 14.6, 3.95; Q = S.store('t_mobile', DEEP, door=(-1.1, 0.9)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=61, front=Q['front'], panes=[], outline=Q['P'])
LOOKS = [dict(id='magenta', suits=['tech'], art1='ad_pink', art2='ad_pink_b', art3='ad_phone', letters=0, nameInk='#ffffff', st_words=dict(art='st_words', text=''), word=dict(ink='#ffffff', face='mont', size=0.72, up=False))]


def build(K):
    f = P.fixtures(K); m = dict(floor=K.mat('wood_floor', tint='#dcd9d5', rough=1.05), white=K.paint('#f2f1f0', 0.45, name='white'), wall=K.mat('plaster_smooth', tint='#eceaea'), slate=K.paint('#2b2b30', 0.75, name='slate'), black=K.paint('#1b1a1e', 0.42), glass=K.paint('#a8004b', 0.10, coat=0.8), pink=K.paint('#d5006a', 0.28, coat=0.4), lit=K.glow('#ff2f95', 1.35), white_lit=K.glow('#fffdf8', 3.4), led=K.glow('#fffaf0', 3.0), oak=K.mat('wood_oak', tint='#d9b283', rough=0.95), metal=K.paint('#c9cacd', 0.3, 0.8), gray=K.paint('#8d8c92', 0.6), mat=K.mat('carpet', tint='#6a686e'))
    S.shell(K, Q['P'], m['floor'], m['wall'], m['slate'], Q['closed'], H=H, skirt=m['black'], skirt_h=0.14, over=3.4); T.fluted(K, 1.95, 2.55, 0.86, H, m['white'], m['black']); K.box('mat', -6.3, 0.5, 0.0005, -3.9, 1.9, 0.006, m['mat'], 0.002, 1)
    left(K, m); back(K, m); right(K, m); middle(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.05); P.tidy(K)
    K.cam('a', (0.0, -5.6, 1.62), (0.0, 8.0, 1.6), 24); K.cam('b', (0.4, 1.0, 1.6), (-5.5, 11.5, 1.6), 21); K.cam('c', (-2.4, 4.4, 1.6), (7.0, 8.0, 1.4), 21); K.cam('d', (-1.4, 5.4, 1.5), (-2.6, 7.6, 0.95), 28); K.cam('e', (5.4, 11.8, 1.62), (-4.0, 1.5, 1.4), 21)


def left(K, m):      # panes of magenta glass before the wall, joint beside joint; farther back a wide screen
    x = -W; K.box('glass_wall', x, 0.25, 0.14, x + 0.035, 8.2, 3.15, m['glass'], 0.002, 1); [K.box('glass_joint', x + 0.034, y - 0.0025, 0.14, x + 0.0362, y + 0.0025, 3.15, m['black']) for y in [0.25 + 1.325 * i for i in range(1, 6)]]; K.box('glass_top', x, 0.25, 3.15, x + 0.05, 8.2, 3.19, m['metal']); S.lit_picture(K, 'art1', x + 0.035, 3.6, 270, 1.05, 2.65, 2.85, m['black'], out=0.05, glow=1.6, lm=900, tint='#ff2f98'); S.lit_picture(K, 'art3', x, 10.6, 270, 1.0, 2.6, 2.85, m['black'], out=0.05, glow=1.4, lm=1000, k=4600)
    K.box('bench', x + 0.02, 5.6, 0.10, x + 0.50, 7.9, 0.44, m['oak'], 0.005); K.box('bench_soft', x + 0.02, 5.6, 0.44, x + 0.50, 7.9, 0.50, m['gray'], 0.02, 3); K.block(x, 5.6, x + 0.5, 7.9, 0.5); [K.mark('seat', x + 0.28, y, 0.50, 90, sort='bench', at=[round(x + 0.85, 3), y]) for y in (6.1, 7.3)]


def back(K, m):      # the wall behind the counters is one field of light; before it three counters, black on magenta; over them the lit box
    x0, x1 = -6.2, 1.4; K.box('field_frame', x0 - 0.05, DEEP - 0.09, 0.62, x1 + 0.05, DEEP, 3.38, m['black'], 0.003); K.add('field', [(x0, DEEP - 0.091, 0.67), (x1, DEEP - 0.091, 0.67), (x1, DEEP - 0.091, 3.33), (x0, DEEP - 0.091, 3.33)], [(0, 1, 2, 3)], m['lit']); S.tinted(K.lamp('panel', (x0 + x1) / 2, DEEP - 0.3, 2.0, lm=2600, w=7.0, d=2.2, aim=(-2.4, 8.0, 1.0)), '#ff2f98'); K.box('low', x0, DEEP - 0.50, 0.08, x1, DEEP - 0.1, 0.62, m['black'], 0.004); K.block(x0, DEEP - 0.5, x1, DEEP, 0.7)
    for i, x in enumerate((-4.9, -2.4, 0.1)):
        a, y0, y1, z = 0.78, 10.9, 11.55, 1.03; K.box('counter', x - a, y0, 0.0, x + a, y0 + 0.05, z - 0.05, m['pink'], 0.004); [K.box('counter', x + s * a - 0.025 * (1 + s), y0, 0, x + s * a + 0.025 * (1 - s), y1, z - 0.05, m['pink'], 0.004) for s in (-1, 1)]; K.box('counter_top', x - a - 0.02, y0 - 0.02, z - 0.05, x + a + 0.02, y1 + 0.02, z, m['black'], 0.006, 2); K.block(x - a, y0, x + a, y1, z)
        K.put('till', x + 0.35, 11.3, z, h=0, solid=False); K.put('card_reader', x + 0.30, 11.02, z, h=180, solid=False); K.put('eb_tablet_a', x - 0.32, 11.24, z, h=0, solid=False); K.mark('order', x, y0 - 0.5, z, 0, at=[x, round(y0 + 0.14, 3)]); K.mark('stand', x, y1 + 0.42, 0, 180, role='clerk', counter=z)
    a, b = (-3.9, 10.1), (-0.9, 11.1); K.box('box_frame', a[0], a[1], 2.82, b[0], b[1], 3.40, m['black'], 0.004); [K.add('box_lit', q, [(0, 1, 2, 3)], m['lit']) for q in ([(a[0] + 0.03, a[1] - 0.002, 2.85), (b[0] - 0.03, a[1] - 0.002, 2.85), (b[0] - 0.03, a[1] - 0.002, 3.37), (a[0] + 0.03, a[1] - 0.002, 3.37)], [(b[0] + 0.002, a[1] + 0.03, 2.85), (b[0] + 0.002, b[1] - 0.03, 2.85), (b[0] + 0.002, b[1] - 0.03, 3.37), (b[0] + 0.002, a[1] + 0.03, 3.37)], [(a[0] - 0.002, b[1] - 0.03, 2.85), (a[0] - 0.002, a[1] + 0.03, 2.85), (a[0] - 0.002, a[1] + 0.03, 3.37), (a[0] - 0.002, b[1] - 0.03, 3.37)])]; [K.pipe('rod', [(x, y, 3.40), (x, y, H)], 0.008, m['black'], 8, res=1) for x in (a[0] + 0.3, b[0] - 0.3) for y in (a[1] + 0.2, b[1] - 0.2)]
    S.tinted(K.lamp('panel', (a[0] + b[0]) / 2, a[1] - 0.08, 3.1, lm=700, w=2.8, d=0.5, aim=((a[0] + b[0]) / 2, 5.0, 1.0)), '#ff2f98')      # (the magenta falls on the planks and on whoever stands there)
    A = P.At(K, 2.35, DEEP, 180); P.door(A, -0.45, 0.45, 2.10, m['white'], m['metal'], frame=m['black'])


def right(K, m):      # cartons on lit shelves in black frames, a white word over each second one; screens between them
    zs = (0.24, 0.50, 0.76, 1.02, 1.28, 1.54, 1.80); T.bay(K, 'tm_bay', 1.30, 2.62, zs, m['black'], m['white'], m['white'], m['led']); T.wall_of(K, 'tm_bay', (W, 1.7 + 5 * 1.30), 90, 5, 1.30, zs, ['Audio', 'Power', 'Accessories', 'Cases', 'New'], 'R', 2.62); T.wall_of(K, 'tm_bay', (3.5, DEEP), 0, 3, 1.30, zs, ['Watches', 'Accessories', 'Deals'], 'B', 2.62)
    S.lit_picture(K, 'art2', W, 10.3, 90, 0.72, 2.62, 1.06, m['black'], out=0.06, glow=1.6, lm=600, tint='#ff5aae'); S.lit_picture(K, 'art2', W, 12.4, 90, 0.72, 2.62, 1.06, m['black'], out=0.06, glow=1.6, lm=600, tint='#ff5aae')
    x, y = 4.55, 2.95; K.turn('table_foot', [[0.30, 0], [0.31, 0.01], [0.10, 0.03], [0.045, 0.06], [0.040, 0.70], [0.14, 0.715]], x, y, 0, m['black'], 28); K.turn('table_top', [[0.001, 0.715], [0.42, 0.715], [0.435, 0.722], [0.435, 0.738], [0.42, 0.745], [0.001, 0.745]], x, y, 0, m['black'], 40); K.block(x - 0.40, y - 0.40, x + 0.40, y + 0.40, 0.75); K.mark('table', x, y, 0.745, 0, id='A', r=0.43)
    for i, h in enumerate((80, 200, 318)): a, b = to(x, y, h, -0.80); K.put('chair_shell', a, b, h=h + 6 - 5 * i); K.mark('seat', a, b, 0.46, h, sort='chair', table='A', at=[round(v, 3) for v in to(x, y, h, -1.30)], plate=[round(v, 3) for v in to(x, y, h, -0.24)])
    K.put('eb_tablet_b', x + 0.05, y + 0.12, 0.745, h=190, solid=False); K.put('phone', x - 0.18, y - 0.16, 0.745, h=30, solid=False)


def middle(K, m):      # oak tables on white frames: phones on both sides, a low step in the middle with watches
    def t(K, w=1.05, d=2.7, h=0.94): D.plank(K, 'top', -w / 2, -d / 2, h - 0.05, w / 2, d / 2, h, m['oak'], 0.004, 2, axis=1); [K.box('leg', x - 0.03, y - 0.03, 0, x + 0.03, y + 0.03, h - 0.05, m['white'], 0.004, 1) for x in (-w / 2 + 0.06, w / 2 - 0.06) for y in (-d / 2 + 0.08, d / 2 - 0.08)]; K.box('step', -0.13, -d / 2 + 0.25, h, 0.13, d / 2 - 0.25, h + 0.09, m['white'], 0.004, 2)
    K.own('tm_table', t, solid=[[-0.53, -1.35, 0.53, 1.35, 0.95]])
    for i, (x, y) in enumerate(((-4.6, 5.0), (-1.75, 6.6), (1.55, 6.9))): K.put('tm_table', x, y); T.laid_out(K, 'T%d' % i, x, y, 1.05, 2.7, 0.94, (['eb_phone_a', 'eb_phone_b', 'eb_phone_c'], ['eb_phone_c', 'eb_tablet_b', 'eb_phone_a'], ['eb_watch_a', 'eb_phone_b', 'eb_watch_b'])[i]); [K.put(('eb_buds', 'headphones', 'speaker_home', 'eb_buds')[(q + i) % 4], x, y - 0.75 + q * 0.5, 1.03, h=90 + 180 * (q % 2), solid=False) for q in range(4)]


def overhead(K, m, f):
    z = 3.36
    for x0, y0, x1, y1 in ((-7.0, 1.6, -3.4, 1.6), (-2.6, 1.6, 1.0, 1.6), (3.0, 1.6, 6.6, 1.6), (-6.2, 4.3, -2.6, 4.3), (-1.8, 4.3, 1.8, 4.3), (2.6, 4.3, 6.2, 4.3), (-7.0, 7.0, -3.4, 7.0), (-2.6, 7.0, 1.0, 7.0), (2.4, 7.0, 6.0, 7.0), (-6.4, 9.4, -4.4, 9.4), (0.4, 9.7, 4.0, 9.7), (3.0, 12.2, 6.6, 12.2)): T.line(K, x0, y0, x1, y1, z, m['white_lit'], m['white'], H, lm=5400, k=3950)
    lens = K.glow('#fff4e6', 12); P.track(K, (5.6, 1.4), (5.6, 8.4), H - 0.03, [((i + 0.5) / 6, (W - 0.2, 2.2 + i * 1.05, 1.2), 0.9, 40) for i in range(6)], m['black'], lens, lm=1700, k=3800, deg=40); P.track(K, (-5.9, 9.9), (1.1, 9.9), H - 0.03, [((i + 0.5) / 6, (-4.9 + i * 1.05, 11.2, 1.0), 1.0, 36) for i in range(6)], m['black'], lens, lm=1800, k=3800, deg=36)
    A = P.At(K, 0, 0, 180, 0); P.duct(A, [(-5.9, -0.8, 3.70), (-5.9, -14.0, 3.70)], 0.16, m['slate'], m['slate'], hang=H); [P.sprinkler(K, f, x, y, H) for x, y in ((-3.0, 3.0), (3.2, 5.6), (-2.6, 8.4), (4.4, 10.8))]; P.camera(K, f, -6.9, 9.2, H); P.exit_sign(P.At(K, 2.35, DEEP, 180), f, 0, 2.32)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#e20074', legs='#1c1c1e')
    W_ = S.way(K); W_((0, 0), (0, 1.5), (-0.2, 3.2), (-0.1, 5.2), (-0.1, 8.2), (0.1, 9.4), (-2.4, 9.4), (-4.9, 9.4), (-6.2, 8.6), (-6.3, 5.2), (-5.9, 2.6), (-3.0, 2.4), (0, 1.5)); W_((-3.0, 2.4), (-3.15, 5.0), (-3.2, 8.4), (-4.9, 9.4)); W_((0, 1.5), (3.0, 1.35), (5.7, 1.4), (6.0, 4.4), (5.9, 6.4), (5.8, 9.2), (3.2, 9.4), (0.1, 9.4)); W_((3.0, 1.35), (3.1, 4.4), (3.0, 6.9), (3.2, 9.4)); W_((3.1, 4.4), (6.0, 4.4)); W_((-0.2, 3.2), (3.1, 4.4)); W_((3.2, 9.4), (3.6, 13.4), (5.6, 13.4)); W_((5.8, 9.2), (6.0, 11.6), (5.6, 13.4)); W_((-5.8, 12.6), (1.0, 12.6), staff=1)
    for x, y, h in ((-3.4, 4.6, 270), (-0.75, 6.2, 270), (0.55, 7.3, 90), (2.55, 6.6, 270), (6.4, 3.4, 90), (6.4, 6.2, 90), (4.4, 13.5, 0), (6.4, 10.3, 90)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', -2.4, 9.55, 0, 0, role='queue', n=1); K.mark('idle', -2.3, 8.8, 0, 0, role='queue', n=2); K.mark('stand', -1.6, 1.9, 0, 180, role='clerk'); K.mark('stand', 3.3, 8.3, 0, 210, role='clerk')
