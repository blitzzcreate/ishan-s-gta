# Sushi, Japanese, ramen, Korean. A dark room with a warm wooden one built into it: charcoal above, pale timber below. On the right a long counter under a canopy of thin slats, with staggered shelves of bottles and bowls behind it;
# on the left four booths in a timber frame against a wall of black boards; paper lamps low over one long table in the middle; at the end the kitchen behind its pass, and a short curtain in the doorway.
import math
import dining as D

ROOM = dict(w=9.2, d=13.0, h=3.45, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'))
LOOKS = [
    dict(id='ash', tile='#7f9a9b', suits=['sushi', 'japanese', 'seafood'], wall='#ddd5c8', wood='#dfc297', seat='#3a4a66', tiles='#3f7478', panel='#2a2a2d', cloth='#2b3a57', accent='#d2aa62', floor='#cfcac2', art6='noren_wave', art1='wave', art2='koi', art5='restroom', letters=1, nameInk='#e9d6ae'),
    dict(id='cedar', front={'lib': 'wood_walnut', 'tint': '#b0917a'}, tile='#4a5654', suits=['sushi', 'japanese', 'steak_house', 'omakase'], wall='#a9aca2', wall2={'lib': 'plaster_lime', 'tint': '#454c46'}, wood={'lib': 'wood_walnut', 'tint': '#c4a78c'}, seat={'lib': 'leather', 'tint': '#8a5a38'}, tiles='#2c3836', panel='#202422', cloth='#dfd6c2', accent='#c79a56', floor={'lib': 'wood_floor', 'tint': '#6e5644'}, art6='noren_ring', art1='circle', art2='inkhills', art5='restroom', letters=3, nameInk='#e6dcc6', swap={'stool_wood': 'stool_leather', 'chair_curve': 'chair_leather'}),
    dict(id='noodle', tile='#e6e0d2', suits=['ramen', 'noodle', 'japanese', 'udon'], wall='#d9cfbd', wall2={'lib': 'planks_white', 'tint': '#8e3829'}, wood='#c4955f', seat='#2b2d32', tiles='#ebe6da', panel='#26231f', cloth='#b0402c', accent='#a8a9a8', floor='#aaa49b', art6='noren_bowl', art1='steam', art2='wave', art5='restroom', letters=1, nameInk='#f0dcb4', swap={'stool_wood': 'stool_metal', 'chair_curve': 'stool_metal_low'}),
    dict(id='harbor', ceil='#ece6d9', tile='#e9e4d8', suits=['sushi', 'teriyaki', 'asian', 'japanese', 'seafood'], wall='#f1ece0', wall2={'lib': 'planks_white', 'tint': '#dfe3dc'}, wood='#ecd5ad', seat='#c65535', tiles='#d4694a', panel='#cfcbc1', cloth='#c65535', accent='#c9a25c', floor={'lib': 'wood_floor', 'tint': '#d4b083'}, art6='noren_fish', art1='koi', art2='one_bowl', art5='restroom', letters=1, nameInk='#fff3dc'),
    dict(id='stone', front={'lib': 'wood_black', 'tint': '#cdbfb2'}, tile='#bccabf', suits=['korean', 'chicken', 'korean_bbq', 'asian'], wall={'lib': 'concrete_wall', 'tint': '#e6e3dd'}, wall2={'lib': 'concrete_wall', 'tint': '#8f8d89'}, wood='#a98d6d', seat='#74332f', tiles='#93b5a6', panel='#303133', cloth='#e6e0d2', accent='#b4b6b6', floor='#dedbd5', art6='noren', art1='jar', art2='patches', art5='restroom', letters=3, nameInk='#efe9dc', swap={'stool_wood': 'stool_wire', 'chair_curve': 'chair_metal'}),
]
D.looks(LOOKS, ceil='panel', front='tiles', top='wood', table='wood')

def build(K):
    L = LOOKS[0]
    W, H, r = K.w / 2, K.h, K.rnd; P_ = D.plank
    ash = K.mat('wood_ash', tint=L['wood'], slot='wood'); boards = K.mat('wood_black', slot='wall2', tint='#e6ddd4'); clay = K.mat('plaster_lime', tint=L['wall'], slot='wall'); char = K.paint(L['panel'], 0.85, slot='panel'); ceil = K.paint(L['ceil'], 0.86, slot='ceil'); top = K.mat('wood_ash', tint=L['top'], slot='top'); tab = K.mat('wood_ash', tint=L['table'], slot='table'); front = K.mat('tile_glazed', tint=L['front'], slot='front')
    floor = K.mat('concrete_floor', tint=L['floor'], slot='floor'); slate = K.mat('tile_slate', tint='#dedcd8'); quarry = K.mat('tile_quarry'); subway = K.mat('tile_glazed', tint='#f1efe8'); tile = K.mat('tile_glazed', tint=L['tiles'], slot='tiles')
    black = K.mat('steel_black'); steel = K.mat('steel_brushed'); brass = K.mat('brass', tint=L['accent'], slot='accent'); seat = K.mat('cloth', tint=L['seat'], slot='seat'); dark = K.mat('wood_black', tint='#8f8780')
    Y0, P, BX, KY = 2.95, 1.74, -3.2, 10.5      # the first post of the booths and how far apart they are; the line of the posts; where the kitchen begins

    # ---- the shell
    K.room(floor, clay, ceil, None, rear=subway, front=clay, left=clay, right=clay)
    K.box('entry', 0.62, 0.001, 0, W, 3.0, 0.005, slate); K.box('entry_edge', 0.61, 0.001, 0, 0.62, 3.0, 0.0055, brass); K.box('kfloor', -W, KY + 0.06, 0, W, K.d, 0.005, quarry)
    D.floor(K, floor, y1=KY + 0.1, lanes=[([[1.8, 0], [1.4, 2.8], [0.75, 4.2], [0.75, 9.9]], 0.34), ([[0.75, 9.8], [-2.62, 9.95], [-2.62, 2.4], [1.4, 1.9]], 0.3)], rough=[(-0.85 + s * 0.75, 4.4 + i * 0.68, 0.3) for s in (-1, 1) for i in range(5)], slabs=3.1)
    K.box('deckb', 1.40, 3.0, 0, 2.42, 9.05, 0.006, K.mat('wood_black', tint='#b7aca2')); K.box('deck_e', 1.388, 3.0, 0, 1.40, 9.05, 0.0065, brass)      # black boards under the stools
    D.partition(K, 'pass', (-W, KY + 0.06), (W, KY + 0.06), 0.12, [(2.0, 4.9, 1.02, 2.06), (5.55, 6.55, 0, 2.2)], clay, subway, black)
    for a, b in (((-W, Y0 - 0.1), (-W, 0)), ((-W, 0), (-2.9, 0)), ((2.9, 0), (W, 0)), ((W, 0), (W, 2.9))): K.sweep('skirt', [a, b], [[0.012, 0], [0.012, 0.085], [0.004, 0.095], [0, 0.095]], char)
    K.box('band', W - 0.02, 2.95, 2.5, W, KY, H, char)

    # ---- booths: a timber frame with a low ceiling of its own; benches back to back, slats above them; light runs down the boards from a groove, and up the wall from the top of the frame
    def bench(K):
        K.box('toe', -0.62, -0.36, 0, 0.62, 0.02, 0.07, black); P_(K, 'base', -0.64, -0.43, 0.07, 0.64, 0.03, 0.35, ash, 0.004); D.soft(K, 'pad', -0.635, -0.47, 0.35, 0.635, 0.0, 0.455, seat, 0.028, (0.0, 0.008, 0.016), [(0, 0.0, 0.010)], n=6, wob=0.004)
        D.soft(K, 'back', -0.635, -0.035, 0.50, 0.635, 0.035, 0.97, seat, 0.028, (0, 0.012, 0.004), [(0, -0.32, 0.010), (0, 0.0, 0.010), (0, 0.32, 0.010)], n=6); P_(K, 'cap', -0.65, -0.05, 0.975, 0.65, 0.045, 1.01, ash, 0.004)
    K.own('iz_bench', bench, solid=[[-0.65, -0.46, 0.65, 0.05, 1.0]]); D.slats(K, 'iz_screen', 1.3, 1.0, 2.16, ash, 0.062)
    def btable(K): P_(K, 'top', -0.61, -0.36, 0.70, 0.61, 0.36, 0.742, tab, 0.007, 3); K.box('foot', -0.12, -0.24, 0, 0.12, 0.24, 0.015, black, 0.003); K.box('leg', -0.03, -0.03, 0.015, 0.03, 0.03, 0.69, black, 0.004); K.box('head', -0.3, -0.2, 0.69, 0.3, 0.2, 0.70, black)
    K.own('iz_table_booth', btable, solid=[[-0.61, -0.36, 0.61, 0.36, 0.74]])
    for i in range(5):
        y = Y0 + i * P; P_(K, 'post', BX - 0.045, y - 0.045, 0, BX + 0.045, y + 0.045, 2.5, ash, 0.004); P_(K, 'joist', -W, y - 0.03, 2.42, BX - 0.045, y + 0.03, 2.5, ash, 0.003); K.block(BX - 0.05, y - 0.05, BX + 0.05, y + 0.05, 2.5)
        if i < 4: K.put('iz_bench', -3.92, y + 0.085, h=0)
        if i: K.put('iz_bench', -3.92, y - 0.085, h=180)
        K.put('iz_screen', -3.92, y, h=180, solid=False)
        if i in (0, 4): P_(K, 'end', -W, y - 0.035, 0, BX - 0.045, y + 0.035, 1.0, ash, 0.003); K.block(-W, y - 0.05, BX, y + 0.05, 1.05)
    Y4 = Y0 + 4 * P; P_(K, 'beam', BX - 0.05, Y0 - 0.12, 2.5, BX + 0.05, Y4 + 0.12, 2.64, ash, 0.004); P_(K, 'soffit', -W + 0.16, Y0 - 0.06, 2.5, BX - 0.05, Y4 + 0.06, 2.54, ash, 0); P_(K, 'groove', -W, Y0 - 0.06, 2.56, -W + 0.16, Y4 + 0.06, 2.58, ash, 0); K.box('wall_b', -W, Y0, 0, -W + 0.018, Y4, 2.56, boards)
    K.box('strip', -W + 0.09, Y0, 2.545, -W + 0.12, Y4, 2.559, K.glow('#ffc98c', 6)); K.lamp('panel', -W + 0.10, (Y0 + Y4) / 2, 2.54, lm=3200, k=2900, w=0.03, d=Y4 - Y0 - 0.1, aim=(-W + 0.02, (Y0 + Y4) / 2, 0.9))
    K.lamp('panel', -W + 0.25, (Y0 + Y4) / 2, 2.62, lm=2600, k=2900, w=0.04, d=Y4 - Y0 - 0.2, aim=(-W, (Y0 + Y4) / 2, 3.35))
    for i in range(4):
        y = Y0 + (i + 0.5) * P; t = 'b%d' % i; K.put('iz_table_booth', -3.95, y); K.mark('table', -3.95, y, 0.742, id=t, w=1.22, d=0.72)
        for h, s in ((0, -1), (180, 1)):
            for x in (-4.24, -3.66): K.mark('seat', x, y + s * 0.6, 0.46, h, table=t, sort='booth', at=[-2.86, round(y + s * 0.34, 3)], plate=[x, round(y + s * 0.17, 3)])
        K.lamp('spot', -3.9, y, 2.49, lm=700, k=3000, deg=62, soft=0.7, r=0.025, aim=(-3.92, y, 0.74)); K.put('downlight', -3.9, y, 2.5, solid=False)

    # ---- the counter: tile in front, a thick board on top, cold cases for the fish, a cook's bench behind. Its end by the door is where one is greeted and pays
    B0, B1 = 3.0, 9.0
    P_(K, 'bartop', 2.18, B0 - 0.02, 1.0, 2.70, B1, 1.062, top, 0.012, 3); K.box('barfront', 2.42, B0 + 0.06, 0.10, 2.47, B1, 1.0, front); K.box('bartoe', 2.47, B0 + 0.04, 0, 2.5, B1, 0.10, black); K.box('barback', 3.16, B0 + 0.4, 0, 3.2, B1, 0.88, steel); K.box('barend', 2.42, B1 - 0.03, 0, 3.2, B1, 0.88, ash)
    K.box('bench', 2.70, B0 + 0.4, 0.88, 3.22, B1, 0.905, steel, 0.003); P_(K, 'curb', 2.66, B0 + 0.4, 1.0, 2.74, B1, 1.10, ash, 0.004); K.block(2.2, B0, 3.22, B1, 1.1)
    P_(K, 'endtop', 2.70, B0 - 0.02, 1.0, W, B0 + 0.42, 1.062, top, 0.012, 3); K.box('endfront', 2.42, B0 + 0.03, 0.10, W, B0 + 0.08, 1.0, front); K.box('endtoe', 2.47, B0 + 0.08, 0, W, B0 + 0.11, 0.10, black); K.box('endback', 3.22, B0 + 0.36, 0, 4.02, B0 + 0.4, 1.0, ash); K.block(2.2, B0, W, B0 + 0.42, 1.1)
    K.pipe('rail', [(2.22, B0 + 0.3, 0.2), (2.22, B1 - 0.1, 0.2)], 0.019, brass, 14, res=1)
    for i in range(6): y = B0 + 0.5 + i * (B1 - B0 - 0.9) / 5; K.pipe('bracket', [(2.22, y, 0.2), (2.42, y, 0.2)], 0.009, brass, 8, res=1)
    K.lamp('panel', 2.46, (B0 + B1) / 2, 0.09, lm=700, k=2900, w=0.02, d=B1 - B0 - 0.3, aim=(2.1, (B0 + B1) / 2, 0)); K.lamp('panel', 2.35, (B0 + B1) / 2, 0.985, lm=900, k=3000, w=0.02, d=B1 - B0 - 0.3, aim=(2.43, (B0 + B1) / 2, 0.4)); K.box('noseled', 2.335, B0 + 0.12, 0.992, 2.36, B1 - 0.05, 0.9995, K.glow('#ffd9a8', 5)); K.box('toeglow', 2.462, B0 + 0.12, 0.085, 2.472, B1 - 0.05, 0.098, K.glow('#ffc98c', 4))
    glass = K.glass()
    def case(K):      # a steel tray, a pane bent over it, open toward the cook
        K.box('tray', -0.7, -0.13, 0, 0.7, 0.13, 0.03, steel, 0.003); arc = [(-0.13, 0.03), (-0.13, 0.17), (-0.118, 0.215), (-0.085, 0.24), (0.02, 0.25)]; V = [(x, a, b) for x in (-0.7, 0.7) for a, b in arc]; n = len(arc); K.add('pane', V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], glass, smooth=True)
        K.box('lid', -0.7, 0.02, 0.244, 0.7, 0.13, 0.256, steel, 0.002); K.box('led', -0.68, 0.03, 0.238, 0.68, 0.045, 0.244, K.glow('#fff1dc', 7))
        for s in (-1, 1): K.add('cheek', [(s * 0.7, a, b) for a, b in arc + [(0.13, 0.25), (0.13, 0.03)]], [tuple(range(7))[::-s]], glass); K.box('edge', s * 0.7 - 0.004, 0.122, 0.03, s * 0.7 + 0.004, 0.13, 0.25, steel)
        if D.have('case_sushi'): return
        wet = lambda c: K.paint(c, 0.30, coat=0.5); K.box('leaf', -0.68, -0.11, 0.031, 0.68, 0.1, 0.035, K.paint('#34502f', 0.55))
        def cut(x, w, h, c, c2=None, f=None, n=(12, 4, 2), deep=0.085):      # a block of fish, its fat in a second color
            o = D.soft(K, 'fish', x - w / 2, -0.095, 0.036, x + w / 2, -0.095 + deep * 2, 0.036 + h, wet(c), 0.011, (0.002, 0.002, 0.005), n=n, s=1, wob=0.004); c2 and D.stripes(o, wet(c2), f); return o
        cut(-0.58, 0.13, 0.042, '#d9713c', '#f3bd96', lambda x, y, z: ((x + 0.45 * y) / 0.021) % 1 < 0.24); cut(-0.42, 0.13, 0.038, '#e07a45', '#f5c4a0', lambda x, y, z: ((x - 0.5 * y) / 0.019) % 1 < 0.22); cut(-0.255, 0.12, 0.045, '#8e2320', '#a63a33', lambda x, y, z: ((x + 0.2 * y) / 0.03) % 1 < 0.2)
        cut(-0.10, 0.12, 0.04, '#9d2a26', '#c9635a', lambda x, y, z: ((x + 0.7 * y) / 0.024) % 1 < 0.25); cut(0.055, 0.115, 0.036, '#e6b7a6', '#b8463a', lambda x, y, z: y > 0.03); cut(0.205, 0.11, 0.034, '#ecdccd', '#e39a8c', lambda x, y, z: y < -0.06); cut(0.345, 0.10, 0.05, '#e6b93e', '#c98f2a', lambda x, y, z: (z / 0.0125) % 1 < 0.3, (2, 2, 7))
        for i in range(5):      # shrimps side by side
            y = -0.075 + i * 0.035; P = [(0.435 + 0.026 * k, y + 0.004 * math.sin(k * 1.3 + i), 0.046 + 0.012 * math.sin(math.pi * k / 5)) for k in range(6)]; D.stripes(K.pipe('ebi', P, 0.0115, wet('#e8764a'), 8, res=2), wet('#f6e6d8'), lambda x, y, z: ((x - 0.43) / 0.021) % 1 < 0.45)
        K.box('ikura', 0.60, -0.09, 0.036, 0.68, 0.03, 0.058, K.paint('#1c1a19', 0.3), 0.003, 1); D.soft(K, 'roe', 0.606, -0.084, 0.05, 0.674, 0.024, 0.066, wet('#d8501f'), 0.006, (0, 0, 0.004), n=(5, 7, 1), s=1, wob=0.014)
    K.own('iz_case', case)
    for i, y in enumerate((4.45, 6.05, 7.65)): K.put('iz_case', 2.88, y, 1.10, h=270, solid=False); D.have('case_sushi') and K.put('case_sushi_b' if i == 1 and D.have('case_sushi_b') else 'case_sushi', 2.88, y, 1.131, h=270, solid=False); K.lamp('panel', 2.92, y, 1.33, lm=130, k=4000, w=0.02, d=1.3)
    for i in range(8): y = B0 + 0.78 + i * 0.69; D.seat(K, 'stool_wood', 2.18, y, 90, 'bar', 0.24, 0.75, 'stool', at=[1.36, y], by=0.04, deg=12, plate=0.22, out={2: (0.17, 24), 5: (0.11, -35), 6: (0.05, 60)}.get(i))
    K.mark('table', 2.43, (B0 + B1) / 2, 1.062, id='bar', w=0.5, d=B1 - B0)
    # the canopy over it, hung from the ceiling; the name of the place on the end one sees on coming in
    def canopy(K):
        for i in range(10): y = -0.475 + i * 0.105; P_(K, 'slat', -0.6, y - 0.012, 0.0, 0.6, y + 0.012, 0.06, ash, 0.0015)
    K.own('iz_canopy', canopy)
    for i in range(6): K.put('iz_canopy', 2.68, B0 + 0.42 + i * 1.05, 2.43, h=180, solid=False)
    for x in (2.05, 3.27): P_(K, 'fascia', x, B0 - 0.12, 2.38, x + 0.035, B1 + 0.36, 2.54, ash, 0.004)
    for y in (B0 - 0.12, B1 + 0.325): P_(K, 'fascia', 2.05, y, 2.38, 3.305, y + 0.035, 2.54, ash, 0.004)
    K.add('name', [(2.09, B0 - 0.1215, 2.395), (3.265, B0 - 0.1215, 2.395), (3.265, B0 - 0.1215, 2.525), (2.09, B0 - 0.1215, 2.525)], [(0, 1, 2, 3)], K.slot('name', 1.175, 0.13, glow=1.4))
    for i in range(4):
        for x in (2.1, 3.25): K.pipe('rod', [(x, B0 + 0.3 + i * 1.83, 2.52), (x, B0 + 0.3 + i * 1.83, H)], 0.006, black, 6, res=1)
    can = lambda K: (K.turn('can', [[0.024, 0], [0.026, 0], [0.026, 0.05], [0.001, 0.05]], 0, 0, 0, black, 16), K.turn('lens', [[0.001, 0.008], [0.023, 0.008]], 0, 0, 0, K.glow('#ffe2bd', 14), 16)); K.own('iz_can', can)
    for i in range(8): y = B0 + 0.78 + i * 0.69; K.lamp('spot', 2.5, y, 2.40, lm=560, k=3000, deg=50, soft=0.6, r=0.02, aim=(2.46, y, 1.0)); K.put('iz_can', 2.5, y, 2.40, solid=False)

    # ---- behind the counter: cupboards, a steel top, and shelves that jump up and down from bay to bay
    S0, S1 = 3.42, 9.0; P_(K, 'cupboard', 4.06, S0, 0.1, W, S1, 0.88, ash, 0.0); K.box('cuptoe', 4.12, S0, 0, W, S1, 0.1, black); K.box('cuptop', 4.02, S0, 0.88, W, S1, 0.915, steel, 0.003); K.box('splash', W - 0.012, S0 - 0.4, 0.915, W, S1, 1.25, tile); K.block(4.02, S0, W, S1, 0.92)
    for i in range(1, 9): K.box('gap', 4.056, S0 + i * 0.62 - 0.002, 0.11, 4.062, S0 + i * 0.62 + 0.002, 0.87, black)
    bays = [(0.98, 1.62, 2.06), (0.62, 1.44, 1.90), (1.12, 1.74, None), (0.70, 1.52, 2.02), (1.10, 1.66, 2.10), (0.66, 1.40, 1.82), (0.80, 1.70, 2.08)]; y = S1 - sum(q[0] for q in bays); x0 = 4.33; SY = y; K.box('backing', W - 0.02, SY, 1.25, W, S1, 2.5, boards)
    for z in (1.25, 2.47): P_(K, 'board', x0, SY, z, W, S1, z + 0.03, ash, 0.002)
    led = K.glow('#ffd09a', 7); low = []
    for i, (w, a, b) in enumerate(bays):
        P_(K, 'upright', x0, y - 0.014, 1.28, W, y + 0.014, 2.47, ash, 0.002); low.append((y, w, [1.28] + [z + 0.026 for z in (a, b) if z]))
        for z in (a, b):
            if z: P_(K, 'shelf', x0 + 0.01, y + 0.014, z, W, y + w - 0.014, z + 0.026, ash, 0.002)
        for z in {a if i % 2 else (b or 2.47), 2.47}: K.lamp('panel', x0 + 0.05, y + w / 2, z - 0.012, lm=230, k=2900, w=0.02, d=w - 0.1); K.box('led', x0 + 0.04, y + 0.05, z - 0.008, x0 + 0.055, y + w - 0.05, z - 0.0005, led)
        y += w
    P_(K, 'upright', x0, S1 - 0.014, 1.28, W, S1 + 0.014, 2.47, ash, 0.002)
    D.crockery(K); things = [(n, *dict(iz_sake=(0.6, 0.39), dn_bowls=(0.16, 0.17), dn_bowls_b=(0.18, 0.16), dn_plates=(0.24, 0.1), dn_plates_b=(0.2, 0.08), tea_pot=(0.2, 0.18), vase_a=(0.21, 0.4), sake_set=(0.16, 0.14), liquor_row=(0.97, 0.335), wine_row=(0.78, 0.33), liquor_a=(0.1, 0.315), liquor_f=(0.13, 0.24), liquor_k=(0.12, 0.235), wine_bottle_b=(0.1, 0.3), vase_b=(0.23, 0.32))[n]) for n in
              ('iz_sake', 'dn_bowls', 'tea_pot', 'liquor_row', 'vase_a', 'dn_plates_b', 'liquor_a', 'liquor_f', 'liquor_a', 'dn_bowls_b', 'wine_row', 'dn_bowls', 'sake_set', 'iz_sake', 'dn_plates', 'liquor_k', 'liquor_k', 'liquor_a', 'dn_bowls', 'dn_bowls_b', 'dn_plates', 'dn_bowls', 'liquor_row', 'dn_bowls_b', 'dn_plates_b', 'wine_bottle_b', 'wine_bottle_b', 'liquor_f', 'dn_bowls', 'iz_sake', 'dn_bowls_b', 'vase_b', 'sake_set', 'dn_plates', 'wine_row', 'dn_bowls')]
    def sake(K):      # big sake bottles side by side, each with its paper label, nothing written on it
        for i in range(5):
            c = ('#1c3a2a', '#3b2413', '#16293f', '#2a4a35', '#d9ddd6')[i]; x = -0.24 + i * 0.12; s = (1, 0.96, 1, 0.8, 0.9)[i]; g = K.paint(c, 0.08, coat=1.0); K.turn('b', [[0.001, 0], [0.047, 0], [0.051, 0.008], [0.0515, 0.2 * s], [0.046, 0.245 * s], [0.02, 0.3 * s], [0.0155, 0.335 * s], [0.0155, 0.372 * s]], x, 0, 0, g, 18)
            K.turn('cap', [[0.017, 0.352 * s], [0.0185, 0.356 * s], [0.0185, 0.385 * s], [0.001, 0.388 * s]], x, 0, 0, K.paint(('#c9a24a', '#8e1f1f', '#1b1b1d', '#c9a24a', '#e8e4da')[i], 0.35), 14)
            if i != 3:      # what is on it: a red sun, a dark stroke of the brush, a band
                q = 0.0531; B = lambda a0, a1, z0, z1, m: K.add('mark', [(x + q * math.sin(a), -q * math.cos(a), z) for a in (a0, (a0 + a1) / 2, a1) for z in (z0 * s, z1 * s)], [(0, 2, 3, 1), (2, 4, 5, 3)], m)
                if i in (0, 4): B(-0.3, 0.3, 0.115, 0.143, K.paint('#a92d22', 0.7)); B(-0.09, 0.09, 0.066, 0.108, K.paint('#1c1b1a', 0.7))
                if i == 1: B(-0.14, 0.14, 0.066, 0.158, K.paint('#1c1b1a', 0.7)); B(0.3, 0.42, 0.07, 0.11, K.paint('#a92d22', 0.7))
                if i == 2: B(-0.98, 0.98, 0.060, 0.074, K.paint('#27406b', 0.7)); B(-0.98, 0.98, 0.150, 0.164, K.paint('#27406b', 0.7)); B(-0.16, 0.16, 0.085, 0.14, K.paint('#27406b', 0.7))
            V, F, m = [], [], 9; L = [V.extend([(x + 0.0523 * math.sin(a), -0.0523 * math.cos(a), z) for z in (0.055 * s, 0.17 * s)]) for a in [(-0.5 + k / (m - 1)) * 2.0 for k in range(m)]]; K.add('label', V, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(m - 1)], K.paint(('#efe7d6', '#e4d6b8', '#f1ede4', '#d8c7a2', '#efe7d6')[i], 0.8), smooth=True)
    K.own('iz_sake', sake)
    for y, w, zs in low:
        for k, z in enumerate(zs): D.shelf_of(K, 4.47, y + 0.05, y + w - 0.03, z, 270, things, (zs + [2.47])[k + 1] - z - 0.03, (0.015, 0.07), 0.01)

    # ---- the long table, its lamps, and black battens over the middle of the room that catch their light
    def longtable(K):
        P_(K, 'top', -0.43, -1.7, 0.69, 0.43, 1.7, 0.745, tab, 0.008, 3)
        for s in (-1, 1): P_(K, 'leg', -0.34, s * 1.15 - 0.035, 0, 0.34, s * 1.15 + 0.035, 0.69, ash, 0.005, axis=2)
        P_(K, 'tie', -0.03, -1.12, 0.2, 0.03, 1.12, 0.3, ash, 0.004)
    K.own('iz_table_long', longtable, solid=[[-0.43, -1.7, 0.43, 1.7, 0.75]])
    TX, TY = -0.85, 5.75; K.put('iz_table_long', TX, TY); K.mark('table', TX, TY, 0.745, id='long', w=0.86, d=3.4)
    for s, h in ((-1, 90), (1, 270)):
        for i in range(5): y = TY - 1.36 + i * 0.68; D.seat(K, 'chair_curve', TX + s * 0.43, y, h, 'long', 0.2, at=[TX + s * 1.14, y], by=0.035, deg=8, out={(-1, 1): (0.10, 14), (1, 0): (0.17, 26), (1, 3): (0.12, -17)}.get((s, i)))
    for i in range(22): x = -2.72 + i * 0.19; P_(K, 'batten', x - 0.017, 3.55, 2.93, x + 0.017, 9.85, 3.02, dark, 0.002)
    for y in (3.9, 6.7, 9.5): P_(K, 'bearer', -2.8, y - 0.02, 3.02, 1.35, y + 0.02, 3.09, dark, 0.002); [K.pipe('rod', [(x, y, 3.08), (x, y, H)], 0.005, black, 6, res=1) for x in (-2.6, 1.15)]
    D.paper(K, 'iz_lamp_flat', 0.46, 0.40, 13, 2.4, 0.13); D.paper(K, 'iz_lamp_ball', 0.33, 0.62, 17, 2.0, 0.10); D.paper(K, 'iz_lamp_egg', 0.20, 0.52, 15, 2.6, 0.08)
    for n_, x, y, z, u, lm in (('iz_lamp_flat', -0.72, 4.6, 2.05, 0.2, 2000), ('iz_lamp_egg', -1.14, 5.3, 2.42, 0.26, 900), ('iz_lamp_ball', -0.66, 6.0, 2.18, 0.31, 1700), ('iz_lamp_flat', -1.05, 6.95, 2.48, 0.2, 1500), ('iz_lamp_egg', -0.6, 7.45, 2.12, 0.26, 900), ('iz_lamp_ball', -0.9, 8.95, 2.24, 0.31, 1700)): D.hang(K, n_, x, y, z, u, lm, k=2900)

    # ---- a table for four behind it, three for two along the window with a bench under the panes
    K.put('table_long', -0.9, 8.85, h=90); K.mark('table', -0.9, 8.85, 0.74, id='four', w=0.75, d=1.5)
    for s, h in ((-1, 90), (1, 270)):
        for k in (-0.36, 0.36): D.seat(K, 'chair_curve', -0.9 + s * 0.375, 8.85 + k, h, 'four', 0.2, at=[-0.9 + s * 1.1, 8.85 + k], by=0.04, deg=9, out=(0.14, -22) if s > 0 and k < 0 else None)
    P_(K, 'wbench', -2.87, 0.03, 0.07, 0.42, 0.46, 0.35, ash, 0.004); K.box('wtoe', -2.8, 0.06, 0, 0.36, 0.4, 0.07, black); K.block(-2.87, 0, 0.42, 0.48, 0.46)
    for i in range(3): D.soft(K, 'wpad', -2.86 + i * 1.093, 0.03, 0.35, -2.86 + i * 1.093 + 1.085, 0.48, 0.455, seat, 0.028, (0, 0.008, 0.018), [], n=6, wob=0.005)
    K.pipe('wrail', [(-2.84, 0.075, 0.80), (0.4, 0.075, 0.80)], 0.014, black, 10, res=1); [K.pipe('wpost', [(x, 0.075, 0.44), (x, 0.075, 0.80)], 0.009, black, 8, res=1) for x in (-2.8, -1.75, -0.7, 0.36)]
    for i, x in enumerate((-2.36, -1.22, -0.08)):
        t = 'w%d' % i; K.put('table_square', x, 0.92); K.mark('table', x, 0.92, 0.74, id=t, w=0.7, d=0.7); K.mark('seat', x, 0.27, 0.46, 0, table=t, sort='bench', at=[round(x + 0.57, 3), 1.62], plate=[x, 0.74]); D.seat(K, 'chair_curve', x, 1.27, 180, t, 0.22, at=[x + 0.5, 1.75], deg=9)
        K.lamp('spot', x, 1.85, H - 0.16, lm=480, k=3000, deg=44, soft=0.7, r=0.025, aim=(x, 0.95, 0.74)); K.put('track_lamp', x, 1.85, H - 0.003, h=180, solid=False)

    # ---- what stands on the tables
    for i in range(4): D.on(K, -4.42, Y0 + (i + 0.5) * P, 0.742, 270, ('chopstick_jar', 0.20, 0.0), *([('sauce_bottles', -0.02, 0.02, 90)] if i % 2 else [('napkin_holder', -0.1, 0.0, 90)])); D.on(K, -4.3, Y0 + (i + 0.5) * P + 0.05, 0.742, 270, ('menu', 0.05, -0.08, 80 + 20 * i)) if i in (0, 3) else None
    for y in (TY - 0.95, TY + 1.05): D.on(K, TX, y, 0.745, 0, ('chopstick_jar', 0.03, 0.12), *([('sauce_bottles', -0.02, -0.02)] if y < TY else [('napkin_holder', 0.02, -0.12)]))
    D.on(K, TX, TY + 0.1, 0.745, 0, ('vase_small', 0.0, 0.0), ('tea_pot', -0.05, 0.42), ('tea_cups', 0.12, 0.36)); D.on(K, TX - 0.2, TY - 0.32, 0.745, 90, ('menu', 0.0, 0.0, 12)); D.on(K, TX + 0.21, TY + 1.36, 0.745, 270, ('menu', 0.0, 0.0, -20)); D.on(K, TX + 0.2, TY - 1.3, 0.745, 270, ('sake_set', 0.05, 0.02), ('dn_plates_b', -0.16, 0.08), ('napkin_crumpled', 0.2, 0.0, 40))
    D.on(K, -0.9, 8.85, 0.74, 90, ('chopstick_jar', 0.0, 0.08), ('sauce_bottles', 0.05, -0.06), ('menu', -0.42, 0.05, 30)); [D.on(K, x, 0.92, 0.74, 90, ('chopstick_jar', 0.12, 0.02), *q) for x, *q in ((-2.36, ('sauce_bottles', -0.05, 0.0)), (-1.22, ('candle_votive', -0.05, 0.05)), (-0.08, ('napkin_holder', -0.06, 0.0)))]
    for i in range(8): D.on(K, 2.40, B0 + 0.78 + i * 0.69, 1.062, 90, ('tw_chopsticks', 0.16, -0.05)); D.on(K, 2.52, B0 + 0.45 + i * 0.69, 1.062, 90, ('sauce_bottles', 0.0, 0.05)) if i in (1, 5) else None

    # ---- pictures: two in the booths, a large one by the window with a plant under it
    for i, s, w, h in ((0, 'art2', 0.56, 0.72), (2, 'art1', 0.62, 0.62)): y = Y0 + (i + 0.5) * P + (0.12 if i else -0.1); D.picture(K, s, s, (-W + 0.018, y - w / 2), (-W + 0.018, y + w / 2), 1.28, 1.28 + h, 0.012, frame=ash, wide=0.018)
    D.picture(K, 'art1b', 'art1', (-W, 1.05), (-W, 2.15), 1.12, 2.62, 0.02, frame=black, wide=0.022, deep=0.035); K.lamp('spot', -2.9, 1.6, H - 0.12, lm=620, k=3000, deg=40, soft=0.7, r=0.025, aim=(-W, 1.6, 1.85)); K.put('track_lamp', -2.9, 1.6, H - 0.003, h=270, solid=False); K.put('plant_rubber', -4.15, 0.45); K.put('umbrella_stand', 2.78, 0.3); K.put('hung_coat', W - 0.15, 2.47, 1.70, h=268, solid=False, tint='#6a5a48'); K.put('backpack', -1.62, 1.78, h=150, solid=False); K.put('ware_handbag', 0.12, 0.30, 0.455, h=175, solid=False)

    # ---- by the door: the host in front of a screen, a bench to wait on, the name on the wall
    D.slats(K, 'iz_fence', 1.3, 0.05, 2.25, ash, 0.08, 0.02, 0.045, solid=[[-0.65, -0.04, 0.65, 0.04, 2.2]]); K.put('iz_fence', -0.52, 3.5, h=180); [P_(K, 'fpost', x - 0.03, 3.47, 0, x + 0.03, 3.53, 2.93, ash, 0.003) for x in (-1.2, 0.16)]
    
    def host(K):      # a slim desk of slats, a light under the edge of its top
        P_(K, 'htop', -0.3, -0.24, 1.06, 0.3, 0.22, 1.095, ash, 0.005, 2); K.box('hbox', -0.26, -0.17, 0.05, 0.26, 0.18, 1.06, dark, 0.002, 1); K.box('htoe', -0.24, -0.14, 0, 0.24, 0.16, 0.05, black); K.box('hled', -0.27, -0.222, 1.052, 0.27, -0.205, 1.06, K.glow('#ffd9a8', 6))
        for i in range(13): x = -0.252 + i * 0.042; P_(K, 'hslat', x - 0.012, -0.192, 0.05, x + 0.012, -0.17, 1.05, ash, 0.002)
        K.box('book', -0.17, -0.1, 1.095, 0.1, 0.12, 1.112, K.paint('#1c2230', 0.6), 0.002, 1); K.box('page', -0.16, -0.094, 1.112, 0.094, 0.114, 1.116, K.paint('#ece6d8', 0.8))
    K.own('iz_host', host, solid=[[-0.3, -0.24, 0.3, 0.22, 1.1]]); K.put('iz_host', -0.12, 2.72, h=155); D_ = D.to(-0.12, 2.72, 155, 0.215); K.lamp('panel', D_[0], D_[1], 1.05, lm=130, k=2900, w=0.5, d=0.02, aim=(D_[0], D_[1] - 0.0, 0)); D.on(K, 0.02, 2.80, 1.095, 0, ('candle_lamp', 0, 0)); K.mark('stand', -0.3, 3.1, h=155, role='host')
    P_(K, 'bwait', 4.12, 0.45, 0.36, W, 2.2, 0.42, ash, 0.005, 2); [K.box('bleg', 4.16, y, 0, W, y + 0.05, 0.36, black, 0.002) for y in (0.57, 2.03)]; K.block(4.12, 0.45, W, 2.2, 0.44); D.soft(K, 'bpad', 4.13, 0.47, 0.42, W - 0.03, 1.55, 0.475, seat, 0.02, (0, 0, 0.012), n=5, wob=0.004)
    P_(K, 'signboard', W - 0.03, 0.55, 1.74, W, 2.15, 2.12, dark, 0.004); K.add('sign', [(W - 0.032, 2.05, 1.77), (W - 0.032, 0.65, 1.77), (W - 0.032, 0.65, 2.09), (W - 0.032, 2.05, 2.09)], [(0, 1, 2, 3)], K.slot('name', 1.4, 0.32, glow=0.7)); K.lamp('spot', 3.1, 1.35, H - 0.12, lm=800, k=3000, deg=50, soft=0.7, r=0.03, aim=(W, 1.35, 1.9)); K.put('track_lamp', 3.1, 1.35, H - 0.003, h=90, solid=False)
    K.lamp('panel', 3.5, B0 - 0.005, 0.985, lm=420, k=3000, w=2.0, d=0.02, aim=(3.5, B0 + 0.03, 0.4)); K.box('endled', 2.5, B0 - 0.018, 0.992, W - 0.02, B0 + 0.006, 0.9995, K.glow('#ffd9a8', 5)); K.lamp('spot', 3.4, 2.1, H - 0.12, lm=620, k=3000, deg=50, soft=0.7, r=0.03, aim=(3.5, 3.15, 1.06)); K.put('till', 3.45, 3.2, 1.062, h=0, solid=False); K.put('menu_stack', 2.75, 3.18, 1.062, h=170, solid=False); K.put('vase_branch', 4.3, 3.2, 1.062, solid=False); D.on(K, 2.42, 3.2, 1.062, 0, ('candle_lamp', 0, 0)); K.lamp('spot', 2.35, 9.7, H - 0.1, lm=700, k=3000, deg=60, soft=0.8, r=0.03, aim=(2.6, KY, 1.4)); K.lamp('spot', 1.7, 1.3, H - 0.1, lm=900, k=3000, deg=70, soft=0.8, r=0.03)

    # ---- the pass and the kitchen
    P_(K, 'ledge', -2.62, KY - 0.18, 1.0, 0.32, KY + 0.2, 1.03, ash, 0.004); K.add('board', [(-2.5, KY - 0.012, 2.28), (0.2, KY - 0.012, 2.28), (0.2, KY - 0.012, 2.86), (-2.5, KY - 0.012, 2.86)], [(0, 1, 2, 3)], K.slot('board', 2.7, 0.58)); K.lamp('panel', -1.15, 9.55, 2.9, lm=1300, k=3000, w=2.4, d=0.05, aim=(-1.15, KY, 2.5))
    noren = K.slot('art6', 0.99, 0.78, rough=0.95)
    def curtain(K):      # (one picture goes across all three cloths)
        for i in range(3):
            o = D.cloth(K, 'noren', 0.325, 0.78, noren, 1.2, 0.022, 10, 7, phase=i * 1.7 + 0.4); u = o.data.uv_layers['uv'].data; o.location.x = (i - 1) * 0.33
            for p in o.data.polygons:
                for li in p.loop_indices: v = o.data.vertices[o.data.loops[li].vertex_index].co; u[li].uv = ((i + 0.5 + v.x / 0.33) / 3, 1 + v.z / 0.78)
    K.own('iz_noren', curtain); K.put('iz_noren', 1.45, KY - 0.03, 2.1, h=180, solid=False)
    K.pipe('nrod', [(0.92, KY - 0.03, 2.115), (1.98, KY - 0.03, 2.115)], 0.013, ash, 10, res=1)
    for x, y, lm in ((-1.3, 11.9, 2700), (1.8, 11.8, 2000)): K.lamp('panel', x, y, 2.95, lm=lm, k=3900, w=1.2, d=0.3); K.box('klight', x - 0.6, y - 0.15, 2.96, x + 0.6, y + 0.15, 2.985, K.glow('#f4f6ff', 7))
    K.box('kceil', -W, KY + 0.12, 2.985, W, K.d, 3.03, K.paint('#d9d9d6', 0.8))
    D.line(K, K.d, [('stove_wok', -2.45), ('stove_range', -1.25), ('fryer', -0.55), ('fridge_steel', 2.6), ('prep_table', 0.75), ('range_hood_long', -1.75, 2.72), ('shelf_wall_steel', 0.75, 1.55), ('pans_hanging', -3.75, 1.95), ('range_hood', 0.0, 2.72)]); K.put('prep_table', -1.95, 11.02, h=0); K.put('prep_table', -0.4, 11.02, h=0)
    D.on(K, -1.95, 11.0, 0.9, 0, ('cutting_board', -0.35, 0.0), ('dn_plates', 0.1, 0.1), ('dn_plates', 0.38, 0.08), ('containers', 0.55, -0.1)); D.on(K, -0.4, 11.0, 0.9, 0, ('dn_bowls', -0.5, 0.1), ('dn_bowls', -0.3, 0.12), ('dn_bowls_b', -0.08, 0.05), ('cutting_board', 0.35, -0.05)); D.on(K, 0.75, 12.6, 0.9, 180, ('pot_stock', 0.4, 0.0), ('containers', -0.2, 0.0))
    K.put('fridge_glass', 4.15, 10.13, h=180); D.door(K, -3.9, KY, 180, leaf=dark, frame=black, sign=K.slot('art5', 0.15, 0.15))
    for i in range(3): K.put('heat_lamp', -2.0 + i * 0.85, KY + 0.34, 2.56, h=180, solid=False); K.lamp('spot', -2.0 + i * 0.85, KY + 0.1, 1.7, lm=260, k=2600, deg=80, soft=0.6, r=0.03)

    # ---- the small things
    D.fittings(K, [('switch', 0.62, KY, 180, 1.14, 3), ('thermostat', 0.62, KY, 180, 1.5), ('exit', 1.45, KY, 180, 2.44), ('exit', 1.95, 0.0, 0, 3.03), ('outlet', -W, 1.1, 90), ('outlet', -W, 2.5, 90), ('outlet', 3.3, 0.0, 0), ('switch', 3.05, 0.0, 0, 1.14, 2), ('notice', 3.55, 0.0, 0, 1.35, 0.21, 0.28), ('notice', 3.82, 0.0, 0, 1.42, 0.15, 0.21), ('extinguisher', W, 2.83, 270, 0.95), ('hooks', W, 2.45, 270, 1.66, 3), ('vent', -W, 1.6, 90, 3.05, 0.6, 0.2), ('outlet', -3.05, KY, 180), ('vent', 2.9, KY, 180, 2.75, 0.6, 0.2), ('speaker', -W, 0.35, 90, 2.75), ('speaker', W, 10.2, 270, 2.75)],
        [('sprinkler', -2.0, 1.7), ('sprinkler', 1.0, 1.8), ('sprinkler', 3.6, 1.2), ('sprinkler', 1.5, 5.2), ('sprinkler', 1.5, 8.4), ('sprinkler', -3.6, 5.6, 2.5), ('sprinkler', -3.6, 9.0, 2.5), ('smoke', 0.4, 2.4), ('smoke', 1.6, 6.9), ('camera', 1.2, 2.9), ('vent', -3.6, 1.6), ('vent', 1.55, 3.9), ('vent', 1.55, 9.3), ('speaker', 0.2, 1.2)])

    # ---- who stands and walks where
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((1.95, 0), (1.66, 1.35), (1.3, 2.75), (0.75, 4.2), (0.75, 9.75), (1.45, 9.95), (1.45, 11.5), (-0.4, 11.75), (-3.0, 11.75)); way((0.75, 9.75), (-0.6, 9.95), (-2.62, 9.95), (-2.62, 2.35), (-1.0, 2.12), (0.55, 1.98), (1.66, 1.35)); way((1.45, 9.95), (2.7, 9.5), (3.62, 9.3), (3.62, 3.8), staff=1); way((1.66, 1.35), (3.45, 1.5), (3.45, 2.35)); way((0.75, 4.2), (0.62, 3.3), (0.2, 3.1), staff=1)
    for y in (5.2, 7.2): K.mark('stand', 3.62, y, h=270, role='cook')
    K.mark('stand', -1.5, 11.75, h=180, role='cook'); K.mark('stand', -2.2, 11.85, h=0, role='cook'); K.mark('stand', 0.85, 9.95, h=180, role='server'); K.mark('stand', 3.55, 3.8, h=180, role='cashier')
    K.mark('steam', -2.6, 12.45, 1.15); K.mark('steam', -1.2, 12.45, 1.12); K.mark('steam', 0.35, 12.6, 1.25)
    K.mark('order', 3.45, 2.5, 1.062, 0, at=[3.3, 3.2]); K.mark('idle', 3.4, 1.7, h=20, role='queue', n=3); K.mark('idle', 1.4, 9.2, h=90, role='bar')

    K.cam('a', (1.72, 0.45, 1.6), (0.25, 8.0, 1.25), 20); K.cam('b', (0.75, 10.1, 1.6), (0.3, 1.0, 1.2), 20); K.cam('c', (-4.2, 8.55, 1.15), (1.5, 5.6, 1.3), 24); K.cam('d', (1.0, 3.9, 1.5), (3.7, 6.6, 1.35), 32)

    # what the heat lamps and the coat hang from. Built last: every piece draws from the row of numbers that also moves the chairs a little, and those are to stay where they are
    K.box('lamp_rail', -2.38, KY + 0.322, 2.56, 0.08, KY + 0.358, 2.596, black, 0.002); [K.pipe('lamp_rod', [(x, KY + 0.34, 2.59), (x, KY + 0.34, 2.986)], 0.007, black, 8, res=1) for x in (-2.28, -1.15, -0.02)]
    K.pipe('peg', [(W, 2.47, 1.696), (W - 0.15, 2.47, 1.702), (W - 0.165, 2.47, 1.722)], 0.006, black, 8, res=2)
