# The phone store on the upper floor beside the shoe store, after a photograph of it: large tiles of a brown gray, walls the color of slate, an open ceiling with white ducts and long thin lamps on wires. Low oak counters with tablets under three black cones, black shelves on feet of oak in between; on the wall behind them nine framed pictures;
# at the back on the right a tall wall of its own, gray with oak doors, where one picks up what one has ordered, and beside it shelves lit red. A few things are bright red, nothing else is.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S, phones as T
from dining import to

DEEP, H = 17.3, 4.1; Q = S.store('verizon', DEEP, door=(1.54, 4.14)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=67, front=Q['front'], panes=[], outline=Q['P'])
LOOKS = [dict(id='slate', suits=['tech'], art1='ad_red', art2='ad_red_b', art3='ad_watch', art4='mountain', art5='lake', art6='boat', art7='gull', art8='village', art9='hills', letters=0, nameInk='#f4f4f4', st_words=dict(art='st_words', text=''), word=dict(ink='#ffffff', face='mont', size=0.66, up=False))]


def build(K):
    f = P.fixtures(K); m = dict(floor=K.mat('tile_gray', tint='#8f8580', size=2.4, rough=0.9), wall=K.mat('plaster_smooth', tint='#77777c'), pale=K.mat('plaster_smooth', tint='#ecebe8'), open=K.paint('#d9d9d7', 0.75, name='open'), slate=K.paint('#66666b', 0.5, name='slate'), white=K.paint('#f1f0ee', 0.45, name='white'), black=K.paint('#19191b', 0.45), oak=K.mat('wood_oak', tint='#d2a06a', rough=0.95), red=K.paint('#d4211c', 0.35, coat=0.3), white_lit=K.glow('#fffdf8', 3.4), led=K.glow('#fffaf0', 3.0), red_lit=K.glow('#ff4a3a', 1.1), metal=K.paint('#c9cacd', 0.3, 0.8))
    S.shell(K, Q['P'], m['floor'], {1: m['wall'], 2: m['pale'], 3: m['wall']}, m['open'], Q['closed'], H=H, skirt=m['black'], skirt_h=0.12, over=3.4); counters(K, m); left(K, m); right(K, m); back(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.06); P.tidy(K)
    K.cam('a', (0.0, -5.6, 1.62), (0.0, 8.0, 1.6), 24); K.cam('b', (1.2, 1.2, 1.6), (-6.5, 8.0, 1.4), 21); K.cam('c', (-2.0, 6.4, 1.6), (6.0, 14.0, 1.4), 22); K.cam('d', (-3.0, 3.4, 1.5), (-4.0, 6.2, 0.95), 28); K.cam('e', (5.6, 15.8, 1.62), (-4.0, 2.0, 1.4), 21)


def counters(K, m):      # oak tops on white bodies set back, tablets that lean, stools; black cones over the first
    def c(K, w=2.9, d=0.86, h=0.92): D.plank(K, 'top', -w / 2, -d / 2, h - 0.045, w / 2, d / 2, h, m['oak'], 0.004, 2, axis=0); K.box('body', -w / 2 + 0.35, -d / 2 + 0.16, 0.08, w / 2 - 0.35, d / 2 - 0.16, h - 0.045, m['white'], 0.004); K.box('toe', -w / 2 + 0.40, -d / 2 + 0.21, 0, w / 2 - 0.40, d / 2 - 0.21, 0.08, m['black']); [K.box('leg', x - 0.02, -d / 2 + 0.05, 0, x + 0.02, d / 2 - 0.05, h - 0.045, m['black'], 0.003, 1) for x in (-w / 2 + 0.08, w / 2 - 0.08)]
    K.own('vz_counter', c, solid=[[-1.45, -0.43, 1.45, 0.43, 0.92]])
    for i, (x, y) in enumerate(((-4.0, 4.6), (-4.0, 7.9), (0.2, 5.6), (0.2, 9.0))): K.put('vz_counter', x, y); T.laid_out(K, 'T%d' % i, x, y, 2.9, 0.86, 0.92, (['eb_tablet_a', 'eb_phone_a', 'eb_phone_b'], ['eb_phone_c', 'eb_tablet_b', 'eb_phone_a'], ['eb_phone_b', 'eb_phone_a', 'eb_phone_c'], ['eb_watch_a', 'eb_watch_b', 'eb_phone_a'])[i], heads=(0, 180))
    for x in (-5.0, -4.0, -3.0): D.pendant(K, 'pendant_cone' if D.have('pendant_cone') else 'eb_cone', x, 7.9, 2.05, top=H, lm=520, k=3000) if D.have('pendant_cone') or D.have('eb_cone') else K.lamp('spot', x, 7.9, 2.2, lm=520, k=3000, deg=100)
    # black shelves on a foot of oak: cases hang and stand on all four sides
    def tower(K):
        K.box('foot', -0.46, -0.46, 0.0, 0.46, 0.46, 0.20, m['oak'], 0.005); K.box('core', -0.05, -0.38, 0.20, 0.05, 0.38, 1.22, m['black']); K.box('core', -0.38, -0.05, 0.20, 0.38, 0.05, 1.22, m['black']); [K.box('shelf', -0.40, -0.40, z - 0.02, 0.40, 0.40, z, m['black'], 0.003, 1) for z in (0.42, 0.72, 1.02)]; K.box('lid', -0.42, -0.42, 1.22, 0.42, 0.42, 1.26, m['oak'], 0.004)
    K.own('vz_tower', tower, solid=[[-0.46, -0.46, 0.46, 0.46, 1.26]])
    for i, (x, y) in enumerate(((-1.75, 3.1), (2.9, 7.2))): K.put('vz_tower', x, y); [K.put('eb_cartons_' + 'abcdefgh'[(i * 3 + j * 2 + q) % 8], *to(x, y, h, -0.28), z, h=(h + 180) % 360, solid=False) for q, h in enumerate((0, 90, 180, 270)) for j, z in enumerate((0.42, 0.72, 1.02))]; K.put('speaker_home', x - 0.12, y, 1.26, solid=False); K.put('eb_buds', x + 0.16, y - 0.12, 1.26, h=170, solid=False)


def left(K, m):      # pale shelves with cartons, a wide picture, nine small ones in black frames
    zs = (0.24, 0.50, 0.76, 1.02, 1.28, 1.54, 1.80); T.bay(K, 'vz_bay', 1.30, 2.55, zs, m['slate'], m['white'], m['white'], m['led']); T.wall_of(K, 'vz_bay', (-W, 1.6), 270, 3, 1.30, zs, ['Accessories', 'Cases', 'Audio'], 'L', 2.55); T.wall_of(K, 'vz_bay', (-W, 11.2), 270, 4, 1.30, zs, ['Power', 'Tablets', 'Watches', 'Accessories'], 'M', 2.55); T.wall_of(K, 'vz_bay', (3.75, DEEP), 0, 2, 1.30, zs, ['Home internet', 'Support'], 'B', 2.55)
    for i in range(3):
        for j in range(3): D.picture(K, 'frame', 'art%d' % (4 + (i + j * 2) % 6), (-W, 6.35 + i * 0.82), (-W, 6.35 + i * 0.82 + 0.58), 1.10 + j * 0.60, 1.10 + j * 0.60 + 0.42, out=0.012, frame=m['black'], wide=0.02)
    S.lit_picture(K, 'art1', -W, 9.95, 270, 1.10, 2.10, 2.0, m['black'], out=0.05, glow=1.2, lm=600)


def right(K, m):      # the tall wall where orders wait: oak doors in gray, a screen; beside it shelves with a red back
    x = W; y0, y1 = 8.2, 13.6; K.box('block', x - 0.62, y0, 0, x, y1, 3.05, m['slate'], 0.005); K.block(x - 0.62, y0, x, y1, 3.05); face = x - 0.62
    for i in range(3):
        for j in range(5): a, z = y0 + 0.35 + i * 0.62, 0.42 + j * 0.40; D.plank(K, 'door', face - 0.018, a + 0.003, z + 0.003, face, a + 0.617, z + 0.397, m['oak'], 0.002, axis=1)
    K.box('screen_frame', face - 0.03, y0 + 2.42, 1.0, face, y0 + 3.0, 1.95, m['black'], 0.004); K.add('screen', [(face - 0.031, y0 + 2.98, 1.02), (face - 0.031, y0 + 2.44, 1.02), (face - 0.031, y0 + 2.44, 1.93), (face - 0.031, y0 + 2.98, 1.93)], [(0, 1, 2, 3)], K.slot('art2', 0.54, 0.91, 0.2, 1.2)); S.heading(K, 'Pick up here', face, y0 + 1.7, 90, 2.60, 0.26, out=0.003); S.heading(K, 'Deals', face, y0 + 4.25, 90, 2.60, 0.26, out=0.003)
    a0, a1 = y0 + 3.35, y1 - 0.25; K.box('red', face - 0.004, a0, 0.42, face, a1, 2.42, m['red_lit']); [K.box('red_side', face - 0.30, a - 0.012, 0.42, face, a + 0.012, 2.42, m['red'], 0.002, 1) for a in (a0, a1)]
    for j, z in enumerate((0.44, 0.88, 1.32, 1.76, 2.20)):
        K.box('red_shelf', face - 0.30, a0, z - 0.018, face - 0.005, a1, z, m['white'], 0.002, 1)
        if j < 4: S.fill(K, (face - 0.18, a1 - 0.06), 90, z, a1 - a0 - 0.1, T.CARTONS[j * 2:] + T.CARTONS[:j * 2])
    K.lamp('panel', face - 0.32, (a0 + a1) / 2, 2.30, lm=520, k=3000, w=0.04, d=a1 - a0 - 0.2, aim=(face, (a0 + a1) / 2, 0.8)); S.lit_picture(K, 'art3', W, 4.9, 90, 1.0, 2.4, 2.5, m['black'], out=0.05, glow=1.3, lm=900)
    K.box('bench', W - 0.52, 2.0, 0.10, W, 7.6, 0.42, m['oak'], 0.005); K.box('bench_soft', W - 0.52, 2.0, 0.42, W, 7.6, 0.48, m['slate'], 0.02, 3); K.block(W - 0.52, 2.0, W, 7.6, 0.5); [K.mark('seat', W - 0.28, y, 0.48, 270, sort='bench', at=[round(W - 0.88, 3), y]) for y in (2.7, 4.2, 5.8)]


def back(K, m):      # a white wall: the counter before it, a wide red word over the shelves
    y0 = 14.0; S.desk(K, -4.4, y0, 0.6, y0 + 0.62, 0, m['white'], m['oak'], m['black'], tills=(-3.4, -0.6), high=0.97); K.put('eb_tablet_a', -2.0, y0 + 0.36, 0.97, h=0, solid=False); S.lit_picture(K, 'art1', -1.9, DEEP, 0, 1.15, 2.60, 3.7, m['black'], out=0.05, glow=1.3, lm=1200); K.box('low', -4.6, DEEP - 0.42, 0.08, 0.9, DEEP, 0.90, m['white'], 0.004); K.box('low_top', -4.62, DEEP - 0.44, 0.90, 0.92, DEEP, 0.93, m['oak'], 0.004); K.block(-4.6, DEEP - 0.42, 0.9, DEEP, 0.93)
    [K.put('bag_paper', -4.1 + 0.42 * i, DEEP - 0.22, 0.93, h=176 + 6 * i, solid=False) for i in range(2)]; K.put('plant_leaves', 1.55, DEEP - 0.42, h=20) if D.have('plant_leaves') else None; P.door(P.At(K, 2.75, DEEP, 180), -0.46, 0.46, 2.12, m['slate'], m['metal'], frame=m['black'])


def overhead(K, m, f):
    A = P.At(K, 0, 0, 180, 0); [P.duct(A, [(-x, -0.6, z), (-x, -DEEP + 0.4, z)], r, m['open'], m['open'], hang=H) for x, z, r in ((-2.2, 3.62, 0.20), (4.6, 3.70, 0.15))]; [K.pipe('pipe', [(x, 0.3, H - 0.14), (x, DEEP - 0.2, H - 0.14)], r, m['open'], 10, res=1) for x, r in ((-5.9, 0.025), (-5.75, 0.016), (1.2, 0.03), (6.6, 0.02))]; [K.box('joist', -W, y - 0.04, H - 0.12, W, y + 0.04, H, m['open']) for y in [1.0 + i * 1.62 for i in range(10)]]
    for x0, y0, x1, y1 in ((-6.2, 2.6, -2.6, 2.6), (-1.4, 2.6, 2.2, 2.6), (3.0, 3.4, 6.6, 3.4), (-6.2, 5.6, -2.6, 5.6), (-1.6, 6.6, 2.0, 6.6), (3.0, 6.6, 6.2, 6.6), (-6.2, 10.2, -2.6, 10.2), (-1.6, 10.2, 2.0, 10.2), (2.6, 10.2, 6.0, 10.2), (-4.0, 12.9, -0.4, 12.9), (1.6, 13.2, 5.2, 13.2)): T.line(K, x0, y0, x1, y1, 3.05, m['white_lit'], m['white'], H, lm=7600, k=3850)
    lens = K.glow('#fff4e6', 12); P.track(K, (-5.6, 1.2), (-5.6, 16.4), 3.40, [((i + 0.5) / 10, (-W + 0.2, 1.9 + i * 1.5, 1.4), 0.9, 40) for i in range(10)], m['white'], lens, lm=2100, k=3700, deg=40, top=H); P.track(K, (4.2, 1.4), (4.2, 13.4), 3.40, [((i + 0.5) / 7, (W - 0.4, 2.2 + i * 1.8, 1.4), 0.9, 40) for i in range(7)], m['white'], lens, lm=2100, k=3700, deg=40, top=H)
    [P.sprinkler(K, f, x, y, H - 0.15) for x, y in ((-3.0, 3.6), (2.6, 4.8), (-3.0, 11.4), (3.4, 11.8))]; P.camera(K, f, 1.9, 13.8, H - 0.15); P.exit_sign(P.At(K, 2.75, DEEP, 180), f, 0, 2.34)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#1c1c1e', legs='#2a2b2f')
    W_ = S.way(K); W_((2.84, 0), (2.8, 1.6), (0.0, 1.6), (-0.3, 4.0), (-1.9, 4.6), (-1.95, 6.6), (-1.95, 9.6), (-1.95, 11.6), (-2.0, 13.1)); W_((0, 1.6), (-2.9, 1.7), (-5.7, 2.6), (-6.1, 5.4), (-6.2, 8.0), (-6.0, 10.6), (-6.0, 14.6)); W_((-6.0, 10.6), (-1.95, 11.6)); W_((-5.7, 2.6), (-4.0, 3.4), (-1.9, 4.6)); W_((-6.1, 6.25), (-4.0, 6.25), (-1.95, 6.25)); W_((-0.3, 4.0), (2.2, 4.2), (4.4, 4.4), (4.7, 7.2), (4.8, 10.4), (4.6, 13.0), (3.2, 14.6)); W_((2.2, 4.2), (2.05, 7.3), (2.1, 10.6), (1.6, 11.6), (-1.95, 11.6)); W_((2.05, 7.3), (0.2, 7.3), (-1.95, 7.3)); W_((2.1, 10.6), (4.8, 10.4)); W_((2.8, 1.6), (3.6, 2.2), (4.4, 4.4)); W_((-4.8, 15.65), (1.0, 15.65), staff=1)
    for x, y, h in ((-6.2, 3.4, 270), (-6.2, 12.9, 270), (-4.6, 3.75, 0), (-3.4, 8.75, 180), (0.6, 4.75, 0), (0.0, 9.85, 180), (4.7, 9.4, 90), (4.7, 12.4, 90), (-2.75, 3.1, 90)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', -3.4, 12.7, 0, 0, role='queue', n=1); K.mark('idle', -3.3, 11.9, 0, 0, role='queue', n=2); K.mark('stand', 1.3, 2.5, 0, 200, role='clerk'); K.mark('stand', 3.2, 9.2, 0, 230, role='clerk')
