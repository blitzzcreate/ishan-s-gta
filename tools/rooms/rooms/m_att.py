# The phone store beside the department store on the east side, after a photograph of it: a strip of pale tile, then carpet squares in gray and brown stripes; white walls that turn dark gray below only at the back, white ceiling panels with round flat lamps as wide as a table. On the right low white cabinets with lit shelves under racks of cartons,
# on the left round white tables on feet like stacked bowls, at the back a gray door and a large bright picture over the counter.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S, phones as T
from dining import to

DEEP, H = 16.2, 3.7; Q = S.store('att', DEEP, door=(-0.95, 0.95)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=71, front=Q['front'], panes=[], outline=Q['P'])
LOOKS = [dict(id='blue', suits=['tech'], art1='ad_blue', art2='ad_phone', art3='ad_watch', letters=0, nameInk='#ffffff', st_words=dict(art='st_words', text=''), word=dict(ink='#ffffff', face='mont', size=0.66, up=False))]


def build(K):
    f = P.fixtures(K); m = dict(tile=K.mat('tile_gray', tint='#f3e7d3', size=1.2), carpet=K.mat('carpet', tint='#7d746a', rough=1.0), carpet_b=K.mat('carpet', tint='#625a53', rough=1.0), wall=K.mat('plaster_smooth', tint='#f6f2ea'), gray=K.paint('#4b4c50', 0.6, name='gray'), ceil=K.mat('ceiling_tile', rough=1.0), white=K.paint('#f3f2ef', 0.40, coat=0.15, name='white'), black=K.paint('#1c1c1f', 0.45), lit=K.glow('#fff6e4', 2.9), led=K.glow('#fff8ec', 3.0), metal=K.paint('#c9cacd', 0.3, 0.8), blue=K.paint('#0a8fd0', 0.35, coat=0.3), slat=K.paint('#e9e7e2', 0.45))
    S.shell(K, Q['P'], m['tile'], m['wall'], m['ceil'], Q['closed'], H=H, skirt=m['black'], skirt_h=0.10, over=3.35); n = 0
    for j in range(24):      # carpet squares, every other one turned: that is what makes the stripes
        y = 1.5 + j * 0.6135; [K.box('square', -W + i * 0.6264, y, 0.0005, -W + (i + 1) * 0.6264, y + 0.6135, 0.005, m['carpet' if (i + j) % 2 else 'carpet_b']) for i in range(14)]
    for a, b in (((-W, 11.2), (-W, DEEP)), ((-W, DEEP), (W, DEEP))): K.sweep('dado', [a, b][::-1], [[0.0, 0.10], [0.010, 0.10], [0.010, 2.34], [0.0, 2.36]], m['gray'])
    right(K, m); left(K, m); back(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.05); P.tidy(K)
    K.cam('a', (0.0, -4.8, 1.62), (0.1, 9.0, 1.55), 25); K.cam('b', (-1.2, 1.2, 1.6), (4.0, 9.0, 1.25), 21); K.cam('c', (0.8, 4.0, 1.6), (-3.6, 9.4, 1.15), 23); K.cam('d', (0.6, 7.2, 1.55), (3.9, 8.0, 1.1), 26); K.cam('e', (-1.4, 14.0, 1.62), (1.0, 1.0, 1.35), 21)


def right(K, m):      # cabinets as low as a table with a lit gap, over them racks for cartons between dark posts, two screens
    x = W; n, w = 7, 1.62; y0 = 1.9
    for i in range(n):
        a, b = y0 + i * w, y0 + (i + 1) * w; K.box('cab', x - 0.56, a + 0.004, 0.10, x, b - 0.004, 0.44, m['white'], 0.004); K.box('cab_gap', x - 0.50, a + 0.02, 0.44, x, b - 0.02, 0.70, m['slat']); K.box('cab_led', x - 0.49, a + 0.05, 0.692, x - 0.475, b - 0.05, 0.6985, m['led']); K.box('cab_top', x - 0.58, a, 0.70, x, b, 0.78, m['white'], 0.005, 2); K.box('cab_toe', x - 0.50, a, 0, x, b, 0.10, m['black']); K.box('post', x - 0.05, a - 0.03, 0.78, x, a + 0.03, 2.40, m['black'], 0.003)
        R = S.Rack(K, 'R%d' % i, 'shelf', x - 0.62, (a + b) / 2, 90, 1.25, w - 0.1); c = T.CARTONS[i % 8:] + T.CARTONS[:i % 8]
        if i in (2, 5): S.lit_picture(K, ('art2', 'art3')[i == 5], x, (a + b) / 2, 90, 1.12, 2.02, 1.46, m['black'], out=0.05, glow=1.4, lm=420, k=4300); [R.put(p, x - 0.30, a + 0.35 + q * 0.42, 0.78, 270, T.LABEL[p], T.PRICE[p], tint='#33404f' if 'watch' in p else None) for q, p in enumerate((['eb_phone_a', 'eb_phone_b', 'eb_phone_c'], ['eb_watch_a', 'eb_watch_b', 'eb_watch_c'])[i == 5])]
        else: K.box('slat_wall', x - 0.03, a + 0.04, 0.80, x, b - 0.04, 2.34, m['slat']); [(K.box('ledge', x - 0.20, a + 0.05, z - 0.014, x - 0.03, b - 0.05, z, m['slat'], 0.002, 1), S.fill(K, (x - 0.095, b - 0.19), 90, z, 1.25, c[j:] + c[:j], every=0.98)) for j, z in enumerate((0.98, 1.22, 1.46, 1.70, 1.94))]; R.put('eb_buds', x - 0.32, a + 0.55, 0.78, 270, 'Earbuds in their case', 129); R.put('eb_watch_d', x - 0.30, a + 0.95, 0.78, 270, 'Watch band, sport', 49, tint='#e4572e')
        R.done(); S.fill(K, (x - 0.30, b - 0.20), 90, 0.44, 1.25, c, every=0.8); K.lamp('panel', x - 0.40, (a + b) / 2, 2.62, lm=620, k=3850, w=0.05, d=w - 0.2, aim=(x, (a + b) / 2, 1.0)); i % 2 == 0 and S.heading(K, ('Accessories', 'Cases', 'Power', 'Audio')[i // 2], x, (a + b) / 2, 90, 2.12, 0.17, out=0.012)
    K.block(x - 0.58, y0, x, y0 + n * w, 0.78)


def left(K, m):      # round tables, their foot like bowls set on each other
    def t(K): K.turn('foot', [[0.29, 0], [0.30, 0.012], [0.22, 0.10], [0.13, 0.19], [0.11, 0.24], [0.14, 0.30], [0.22, 0.38], [0.24, 0.42], [0.22, 0.46], [0.14, 0.54], [0.11, 0.60], [0.13, 0.65], [0.24, 0.76], [0.36, 0.84]], 0, 0, 0, m['white'], 36); K.turn('top', [[0.001, 0.84], [0.50, 0.84], [0.52, 0.85], [0.52, 0.872], [0.50, 0.885], [0.001, 0.885]], 0, 0, 0, m['white'], 44)
    K.own('at_table', t, solid=[[-0.42, -0.42, 0.42, 0.42, 0.885]])
    for i, (x, y) in enumerate(((-2.75, 3.4), (-2.75, 6.3), (-2.75, 9.2))):
        K.put('at_table', x, y); R = S.Rack(K, 'T%d' % i, 'table', x + 0.58, y, 270, 0.885, 0.9, mid=(x, y)); [R.put(p, x + 0.30 * math.cos(a), y + 0.30 * math.sin(a), 0.885, 90 - math.degrees(a) + 0, T.LABEL.get(p, 'Phone'), T.PRICE.get(p)) for a, p in ((0.0, 'eb_phone_a'), (1.57, 'eb_phone_b'), (3.14, 'eb_phone_c'), (4.71, 'eb_phone_a'))]; R.done()
    S.lit_picture(K, 'art1', -W + 0.01, 3.55, 270, 1.22, 2.52, 2.05, m['white'], out=0.05, glow=1.4, lm=900, k=4300)
    x, y0, y1 = -W, 1.95, 5.15; K.box('shelf_l', x, y0, 0.84, x + 0.42, y1, 0.90, m['white'], 0.005, 2); K.box('shelf_l_back', x, y0 + 0.02, 0.10, x + 0.10, y1 - 0.02, 0.84, m['white'], 0.003, 1); K.box('shelf_l_led', x + 0.12, y0 + 0.05, 0.834, x + 0.135, y1 - 0.05, 0.8395, m['led']); K.block(x, y0, x + 0.42, y1, 0.9); R = S.Rack(K, 'LS', 'table', x + 0.47, 3.55, 270, 0.90, 2.6); [R.put(p, x + 0.20, y0 + 0.35 + q * 0.50, 0.90, 90 + (-1) ** q * 2, T.LABEL[p], T.PRICE[p], tint='#33404f' if 'watch' in p else None) for q, p in enumerate(('eb_phone_a', 'eb_phone_b', 'eb_tablet_a', 'eb_phone_c', 'eb_watch_a', 'eb_phone_a'))]; [K.put('eb_tag', x + 0.33, y0 + 0.47 + q * 0.50, 0.90, h=90, solid=False) for q in range(6)]; R.done(); S.lit_picture(K, 'art2', -W + 0.01, 7.75, 270, 1.05, 2.15, 1.95, m['black'], out=0.05, glow=1.4, lm=600, k=4300)
    x, y = -2.9, 12.0; K.box('desk_top', x - 0.80, y - 0.38, 0.71, x + 0.80, y + 0.38, 0.745, m['white'], 0.005, 2); [K.box('desk_leg', x + s * 0.74 - 0.02, y - 0.34, 0, x + s * 0.74 + 0.02, y + 0.34, 0.71, m['metal'], 0.003) for s in (-1, 1)]; K.block(x - 0.8, y - 0.38, x + 0.8, y + 0.38, 0.75); K.mark('table', x, y, 0.745, 0, id='D', w=1.6, d=0.76); K.put('eb_laptop_a', x - 0.2, y + 0.16, 0.745, h=0, solid=False)
    for dx in (-0.42, 0.40): K.put('chair_shell', x + dx, y - 0.72, h=4 * dx); K.mark('seat', x + dx, y - 0.72, 0.46, 0, sort='chair', table='D', at=[round(x + dx, 3), round(y - 1.25, 3)], plate=[round(x + dx, 3), round(y - 0.2, 3)])
    K.mark('stand', x, y + 0.85, 0, 180, role='clerk', counter=0.745)


def back(K, m):
    S.desk(K, -0.6, 13.4, 2.3, 14.0, 0, m['white'], m['white'], m['black'], tills=(0.1, 1.5), high=0.98); K.box('stripe', -0.602, 13.396, 0.70, 2.302, 13.4, 0.76, m['blue']); S.lit_picture(K, 'art1', 0.85, DEEP, 0, 1.15, 2.72, 2.45, m['black'], out=0.05, glow=1.5, lm=900, k=4300); P.door(P.At(K, -2.75, DEEP, 180), -0.46, 0.46, 2.12, m['gray'], m['metal'], frame=m['black']); K.box('low', -0.5, DEEP - 0.40, 0.08, 2.4, DEEP, 0.90, m['white'], 0.004); K.block(-0.5, DEEP - 0.4, 2.4, DEEP, 0.9); K.put('bag_paper', 0.0, DEEP - 0.2, 0.90, h=176, solid=False); S.fill(K, (0.5, DEEP - 0.2), 0, 0.90, 1.9, T.CARTONS)


def overhead(K, m, f):      # round lamps as wide as a table, flat under the ceiling; a rail of spots on each side
    def lamp(K): S.lathe(K, 'lit', [[0.001, -0.062], [0.60, -0.062], [0.615, -0.055]], 0, 0, 0, m['lit'], 48); S.lathe(K, 'ring', [[0.615, -0.055], [0.63, -0.05], [0.63, -0.012], [0.60, 0.0]], 0, 0, 0, m['white'], 48)
    K.own('at_lamp', lamp)
    for y in (2.9, 5.6, 8.3, 11.0, 13.7): K.put('at_lamp', 0.15, y, H, solid=False); K.lamp('panel', 0.15, y, H - 0.075, lm=8800, k=3850, w=1.05, d=1.05)
    lens = K.glow('#fff0da', 12); [P.track(K, (x, 1.3), (x, 14.6), H - 0.03, [((i + 0.5) / 8, (s * (W - 0.3), 2.2 + i * 1.6, 1.2), 0.9, 42) for i in range(8)], m['white'], lens, lm=1700, k=3700, deg=42) for x, s in ((2.35, 1), (-2.05, -1))]; [P.sprinkler(K, f, x, y, H) for x, y in ((-1.2, 4.2), (1.5, 7.0), (-1.2, 9.7), (1.5, 12.4))]; P.camera(K, f, -3.8, 14.8, H); P.exit_sign(P.At(K, -2.75, DEEP, 180), f, 0, 2.34); P.smoke(K, f, 1.4, 4.3, H)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#1f5b9c', legs='#2b2d33')
    W_ = S.way(K); W_((0, 0), (0.1, 1.6), (0.4, 4.8), (0.5, 7.8), (0.5, 10.6), (0.6, 12.4), (1.5, 12.7)); W_((0.4, 4.8), (-1.3, 4.85), (-3.6, 4.85)); W_((0.5, 7.8), (-1.3, 7.75), (-3.6, 7.75)); W_((0.1, 1.6), (-1.3, 2.1), (-1.35, 4.85), (-1.35, 7.75), (-1.3, 10.4), (0.5, 10.6)); W_((-1.35, 10.4), (-3.3, 10.45)); W_((-1.4, 14.7), (2.6, 14.7), staff=1)
    for x, y, h in ((2.9, 3.0, 90), (2.9, 6.4, 90), (2.9, 9.6, 90), (-1.75, 3.4, 270), (-1.75, 9.3, 270)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', 0.1, 12.05, 0, 0, role='queue', n=1); K.mark('idle', 0.15, 11.25, 0, 0, role='queue', n=2); K.mark('stand', 1.35, 2.2, 0, 190, role='clerk')
