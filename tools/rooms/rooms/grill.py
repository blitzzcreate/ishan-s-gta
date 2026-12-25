# Burgers, sandwiches, chicken, bowls and salads, quick pizza and tacos: order at the counter, sit where you like. A plain bright hall with its beams and ducts left open, and at the end of it a box dipped in one color,
# floor, wall and ceiling: that is where one orders. Lit boards over the counter, the kitchen behind a long pass; booths with a painted wall over them, a high table, a bar along the window, drinks and trays on the right.
import math
import dining as D

ROOM = dict(w=9.0, d=12.0, h=3.7, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'))
LOOKS = [      # (panel is the box of color. The script itself paints it gray, so that its light on the walls round it fits every one of them)
    dict(id='diner', suits=['burger', 'hot_dog', 'american', 'fries'], panel='#c4402d', seat='#a33227', wood='#e2c497', tiles='#f6f4ee', wall='#f2efe8', floor='#ece8e1', art1='wall_burger', art5='restroom', letters=1, nameInk='#fff4dc'),
    dict(id='hen', suits=['chicken', 'wings'], panel='#e6a628', seat='#2c2c2e', wood='#d8b078', tiles='#2d2d30', wall={'lib': 'brick_white', 'tint': '#f1eee6'}, floor='#cfcbc4', art1='wall_chicken', art5='restroom', letters=1, nameInk='#1d1b19'),
    dict(id='bowl', front={'lib': 'wood_ash', 'tint': '#e3c79c'}, suits=['hawaiian', 'poke', 'seafood', 'sushi'], panel='#2f7f7c', seat='#dd9a78', wood='#ead2aa', tiles='#e4eeea', wall='#f4f1ea', floor={'lib': 'terrazzo'}, art1='wall_bowls', art5='restroom', letters=3, nameInk='#fdf6e6', swap={'chair_shell': 'chair_curve'}),
    dict(id='leaf', front={'lib': 'wood_oak', 'tint': '#cda673'}, suits=['salad', 'healthy', 'mediterranean', 'lebanese', 'vegetarian', 'greek'], panel='#4b6d43', seat='#c7b18a', wood='#e2c497', tiles='#dfe8da', wall='#f3f1e8', floor='#efebe3', art1='wall_greens', art5='restroom', letters=0, nameInk='#fbf6e4', swap={'chair_shell': 'chair_wood'}),
    dict(id='deli', front={'lib': 'wood_oak', 'tint': '#a87f52'}, suits=['sandwich', 'deli', 'bagel', 'pretzel'], panel='#27435f', seat={'lib': 'leather', 'tint': '#8f5735'}, wood={'lib': 'wood_oak', 'tint': '#c49a66'}, tiles='#f3f0e8', wall={'lib': 'brick', 'tint': '#e8d8cc'}, floor={'lib': 'tile_hex'}, art1='wall_subs', art5='restroom', letters=4, nameInk='#f6e9cf', swap={'chair_shell': 'chair_metal'}),
    dict(id='slice', suits=['pizza', 'italian'], panel='#21493b', seat='#a93528', wood={'lib': 'wood_oak', 'tint': '#b98a56'}, tiles='#f4efe2', wall='#f3ead8', floor={'lib': 'tile_check'}, art1='wall_slices', art5='restroom', letters=5, nameInk='#f7ecd2', swap={'chair_shell': 'chair_cafe'}),
    dict(id='cantina', suits=['mexican', 'tex-mex', 'latin'], panel='#cf6a3d', seat='#2f8a84', wood='#c99a62', tiles={'lib': 'tile_pattern'}, wall='#f7f0e2', floor={'lib': 'tile_cotto', 'tint': '#e9cdbb'}, art1='wall_tacos', art5='restroom', letters=1, nameInk='#fff2da', swap={'chair_shell': 'chair_metal'}),
]
D.looks(LOOKS, front='tiles', top='wood', table='wood', wall2='wood')

def build(K):
    L = LOOKS[0]
    W, H, r = K.w / 2, K.h, K.rnd; P_ = D.plank
    floor = K.mat('concrete_floor', tint=L['floor'], slot='floor'); wall = K.mat('plaster', tint=L['wall'], slot='wall'); ply = K.mat('wood_ash', tint=L['wood'], slot='wood'); tile = K.mat('tile_glazed', tint=L['tiles'], slot='tiles'); dip = K.paint('#a8a39c', 0.6, slot='panel'); deck = K.paint('#e4e2dc', 0.8, slot='ceil'); top = K.mat('wood_ash', tint=L['top'], slot='top'); tab = K.mat('wood_ash', tint=L['table'], slot='table'); wains = K.mat('wood_ash', tint=L['wall2'], slot='wall2'); front = K.mat('tile_glazed', tint=L['front'], slot='front'); quarry = K.mat('tile_quarry')
    black = K.mat('steel_black'); steel = K.mat('steel_brushed'); vinyl = K.mat('leather', tint='#8f8a84', slot='seat'); zinc = K.mat('steel_brushed', tint='#d2d4d4', rough=1.25); white = K.paint('#efeeea', 0.45)
    X0, Y0, RY, Z0 = -1.7, 6.3, 9.7, 2.86      # the box of color: its left side, where it begins, the wall of the kitchen, its ceiling

    # ---- the shell: walls, the wall of the kitchen with its pass, the box
    K.room(floor, wall, deck, None, rear=tile); D.floor(K, floor, y1=RY + 0.1, lanes=[([[1.95, 0], [2.3, 3.2], [2.45, 7.0]], 0.45), ([[2.4, 6.9], [-2.2, 6.7], [-2.45, 1.4], [1.9, 1.4]], 0.3)], rough=[(-1.05 + s * 0.7, 2.75 + i * 0.75, 0.3) for s in (-1, 1) for i in range(3)], slabs=3.0); K.box('kfloor', -W, RY + 0.06, 0, W, K.d, 0.005, quarry); K.box('bfloor', X0, 8.2, 0, W, RY, 0.005, quarry)
    K.box('dipfloor', X0, Y0, 0, W, 8.2, 0.004, dip); K.box('dipright', W - 0.012, Y0, 0, W, RY, Z0, dip); K.box('dipceil', X0, Y0, Z0, W, RY + 0.06, H, dip)
    D.partition(K, 'pass', (-W, RY + 0.06), (W, RY + 0.06), 0.12, [(3.3, 7.6, 1.05, 1.95), (7.95, 8.8, 0, 2.15)], wall, tile, black); K.box('dipback', X0, RY - 0.004, 1.95, W, RY + 0.001, Z0, dip); K.box('diplow', X0, RY - 0.004, 0, 3.45, RY + 0.001, 1.05, tile); K.box('dipend', 4.3, RY - 0.004, 0, W, RY + 0.001, 1.95, dip); K.box('dipm', 3.1, RY - 0.004, 1.05, 3.45, RY + 0.001, 1.95, dip); K.box('dipl', X0, RY - 0.004, 1.05, -1.2, RY + 0.001, 1.95, dip)
    K.box('wing', X0 - 0.12, 7.6, 0, X0, RY, H, dip); K.block(X0 - 0.12, 7.6, X0, RY, H); K.box('wingface', X0 - 0.124, 7.598, 0, X0 - 0.119, RY, H, wall)
    for a, b in (((-W, 6.9), (-W, 0)), ((-W, 0), (-2.9, 0)), ((2.9, 0), (W, 0)), ((W, 0), (W, Y0))): K.sweep('skirt', [a, b], [[0.01, 0], [0.01, 0.095], [0.004, 0.1], [0, 0.1]], black)

    # ---- overhead: steel beams, a round duct with its grilles, sprinkler pipes, lamps on thin cables
    def joist(K):      # a light steel beam, 9 m long: two pairs of angles and a zigzag between
        for z in (0.0, 0.34):
            for s in (-1, 1): K.box('chord', -W, s * 0.006, z, W, s * 0.045, z + 0.006 if z else 0.006, deck); K.box('web', -W, s * 0.006, z - (0.034 if z else 0), W, s * 0.011, z + (0 if z else 0.034), deck)
        n = 22; [K.pipe('rod', [(-W + 9.0 * i / n, 0, 0.02 if i % 2 else 0.33), (-W + 9.0 * (i + 1) / n, 0, 0.33 if i % 2 else 0.02)], 0.008, deck, 5, res=1) for i in range(n)]
    K.own('gr_joist', joist)
    for i in range(5): K.put('gr_joist', 0, 0.75 + i * 1.25, H - 0.35, h=180, solid=False)
    def duct(K):      # a length of round duct with its seams and a grille along its side
        P = []; n = 8
        for i in range(n): y = i * 1.2 / n; P += [[0.2, y], [0.2, y + 1.2 / n - 0.012], [0.204, y + 1.2 / n - 0.009], [0.204, y + 1.2 / n - 0.003]]
        o = K.turn('duct', P + [[0.2, 1.2]], 0, 0, 0, zinc, 28); o.data.transform(D.turnx(-90)); K.box('grille', -0.19, 0.3, -0.12, -0.16, 0.9, -0.02, zinc, 0.003, 1); [K.box('fin', -0.196, 0.31, -0.115 + k * 0.016, -0.188, 0.89, -0.11 + k * 0.016, black) for k in range(6)]
    K.own('gr_duct', duct)
    for i in range(5): K.put('gr_duct', -2.45, 0.3 + i * 1.2, H - 0.62, h=180, solid=False)
    for i in range(3): D.ribbon(K, 'strap', [(-2.45, 1.0 + i * 2.2, H - 0.42), (-2.45, 1.0 + i * 2.2, H)], 0.004, black, 5)
    D.ribbon(K, 'sprk', [(1.35, 0.1, H - 0.42), (1.35, Y0, H - 0.42)], 0.017, white); [D.fittings(K, [], [('sprinkler', 1.35, y, H - 0.43) for y in (1.6, 4.4)])]

    # ---- where one orders: counter, tills, a glass guard over the toppings, boards on a black frame
    CY = 7.62; P_(K, 'ctop', X0 + 0.02, CY - 0.05, 0.94, 3.5, CY + 0.66, 0.985, top, 0.006, 2); K.box('cfront', X0, CY, 0.1, 3.44, CY + 0.05, 0.94, front); K.box('ctoe', X0, CY + 0.05, 0, 3.4, CY + 0.08, 0.1, black); K.box('cback', X0, CY + 0.56, 0, 3.44, CY + 0.6, 0.94, steel); K.box('cend', 3.40, CY, 0.1, 3.45, CY + 0.6, 0.94, front); K.block(X0, CY - 0.05, 3.5, CY + 0.66, 1.0)
    glass = K.glass(); K.box('well', X0 + 0.15, CY + 0.12, 0.94, 0.45, CY + 0.6, 0.99, steel, 0.003)
    for i in range(7):      # the tubs of toppings
        x = X0 + 0.32 + i * 0.27; c = ('#7da044', '#c4412f', '#e8dfc6', '#d99a3a', '#5d7d3a', '#8f3b54', '#e9e3d2')[i]; K.box('tub', x - 0.12, CY + 0.2, 0.955, x + 0.12, CY + 0.55, 0.992, steel, 0.002, 1); t = 'topping_' + ('lettuce', 'tomato', 'onion', 'cheese', 'pickle', 'olive', 'corn')[i]
        if D.have(t): K.put(t, x, CY + 0.375, 0.992, h=180, solid=False)
        else: D.soft(K, 'fill', x - 0.105, CY + 0.215, 0.95, x + 0.105, CY + 0.535, 0.997, K.paint(c, 0.6), 0.015, (0, 0, 0.02), n=5, wob=0.02)
    K.add('guard', [(X0 + 0.1, CY + 0.06, 0.985), (0.5, CY + 0.06, 0.985), (0.5, CY + 0.02, 1.28), (X0 + 0.1, CY + 0.02, 1.28), (0.5, CY + 0.34, 1.36), (X0 + 0.1, CY + 0.34, 1.36)], [(0, 1, 2, 3), (3, 2, 4, 5)], glass)
    for x in (X0 + 0.12, -0.6, 0.48): D.ribbon(K, 'gpost', [(x, CY + 0.07, 0.985), (x, CY + 0.03, 1.28), (x, CY + 0.34, 1.355)], 0.008, steel)
    for x in (1.35, 2.55): K.put('till', x, CY + 0.3, 0.985, h=0, solid=False); K.put('card_reader', x - 0.02, CY + 0.08, 0.985, h=180, solid=False)
    K.put('stack_paper_cups', 1.92, CY + 0.42, 0.985, solid=False); K.put('napkin_dispenser', 0.85, CY + 0.2, 0.985, h=180, solid=False); K.put('tip_jar', 2.12, CY + 0.12, 0.985, solid=False); K.put('menu_clipboards', 2.98, CY + 0.12, 0.985, h=180, solid=False); K.put('bag_paper', 3.02, CY + 0.36, 0.985, h=172, solid=False); K.put('bag_paper', 3.28, CY + 0.3, 0.985, h=196, solid=False)
    K.box('gantry', X0 + 0.1, CY + 0.2, 2.74, 4.3, CY + 0.24, 2.78, black); K.box('gantry', X0 + 0.1, CY + 0.2, 2.02, 4.3, CY + 0.24, 2.05, black)
    for i in range(4):
        x = X0 + 0.16 + i * 1.47; K.box('bback', x, CY + 0.18, 2.06, x + 1.42, CY + 0.215, 2.73, black, 0.003, 1); D.picture(K, 'board', 'board', (x + 0.012, CY + 0.18), (x + 1.408, CY + 0.18), 2.072, 2.718, 0.002, glow=1.6); K.lamp('panel', x + 0.71, CY + 0.15, 2.4, lm=210, k=4600, w=1.3, d=0.55, aim=(x + 0.71, CY - 2, 2.2))
    for i in range(3): D.ribbon(K, 'hang', [(X0 + 0.5 + i * 2.5, CY + 0.22, 2.78), (X0 + 0.5 + i * 2.5, CY + 0.22, Z0)], 0.01, black, 6)
    K.add('name', [(-0.9, Y0 - 0.004, 2.98), (2.6, Y0 - 0.004, 2.98), (2.6, Y0 - 0.004, 3.55), (-0.9, Y0 - 0.004, 3.55)], [(0, 1, 2, 3)], K.slot('name', 3.5, 0.57, glow=1.2))
    for i in range(5): x = -1.0 + i * 1.18; K.lamp('spot', x, 7.0, Z0 - 0.02, lm=900, k=3600, deg=78, soft=0.8, r=0.03, aim=(x, 7.3, 0)); K.put('downlight', x, 7.0, Z0, solid=False)
    K.lamp('panel', 1.2, 8.9, Z0 - 0.02, lm=2400, k=3700, w=4.6, d=0.08); K.box('line', -1.1, 8.86, Z0 - 0.012, 3.5, 8.94, Z0 - 0.002, K.glow('#fff4e2', 8))
    P_(K, 'backbar', X0, 9.32, 0.88, 3.1, RY, 0.92, steel, 0.002); K.box('backlow', X0, 9.36, 0.08, 3.1, RY, 0.88, steel); K.block(X0, 9.32, 3.1, RY, 0.92)

    # ---- booths under the painted wall
    D.bench(K, 'gr_bench', 1.24, vinyl, ply, black, 1.08, 0.155, ply); B0, P = 1.15, 1.72
    def btable(K): P_(K, 'top', -0.6, -0.36, 0.715, 0.6, 0.36, 0.745, tab, 0.004, 2); K.box('foot', -0.13, -0.25, 0, 0.13, 0.25, 0.012, black, 0.003, 1); K.box('leg', -0.03, -0.03, 0.012, 0.03, 0.03, 0.71, black, 0.004, 1); K.box('head', -0.3, -0.2, 0.705, 0.3, 0.2, 0.715, black)
    K.own('gr_table', btable, solid=[[-0.6, -0.36, 0.6, 0.36, 0.74]])
    for i in range(4):
        y = B0 + i * P
        if i < 3: K.put('gr_bench', -3.86, y + 0.085, h=0)
        if i: K.put('gr_bench', -3.86, y - 0.085, h=180)
        P_(K, 'fin', -W, y - 0.03, 0, -3.25, y + 0.03, 1.06 if i % 3 else 1.2, ply, 0.003, axis=2); K.block(-W, y - 0.05, -3.24, y + 0.05, 1.1)
    for i in range(3):
        y = B0 + (i + 0.5) * P; t = 'b%d' % i; K.put('gr_table', -3.88, y); K.mark('table', -3.88, y, 0.745, id=t, w=1.2, d=0.72)
        for h, s in ((0, -1), (180, 1)):
            for x in (-4.16, -3.58): K.mark('seat', x, y + s * 0.6, 0.46, h, table=t, sort='booth', at=[-2.8, round(y + s * 0.34, 3)], plate=[x, round(y + s * 0.17, 3)])
        D.pendant(K, 'pendant_cone', -3.86, y, 1.72, lm=700, k=3100)
    K.box('wains', -W, B0, 0, -W + 0.012, B0 + 3 * P, 1.2, wains); D.picture(K, 'mural', 'art1', (-W, B0), (-W, B0 + 3 * P), 1.35, 3.0, 0.004)
    for i in range(4): y = B0 + 0.65 + i * 1.29; K.lamp('spot', -3.3, y, H - 0.42, lm=900, k=3400, deg=64, soft=0.8, r=0.03, aim=(-W, y, 2.1)); K.put('track_lamp', -3.3, y, H - 0.35, h=270, solid=False)
    D.ribbon(K, 'track', [(-3.3, 0.9, H - 0.345), (-3.3, 6.1, H - 0.345)], 0.014, black, 4)

    # ---- the high table, two small ones, the bar along the window
    def high(K):
        P_(K, 'top', -0.38, -1.2, 1.0, 0.38, 1.2, 1.045, tab, 0.005, 2)
        for s in (-1, 1):
            for x in (-0.33, 0.33): K.box('leg', x - 0.02, s * 1.08 - 0.02, 0, x + 0.02, s * 1.08 + 0.02, 1.0, black, 0.002, 1)
            K.box('cross', -0.33, s * 1.08 - 0.012, 0.24, 0.33, s * 1.08 + 0.012, 0.265, black, 0.002, 1); K.box('cross', -0.33, s * 1.08 - 0.02, 0.96, 0.33, s * 1.08 + 0.02, 1.0, black)
        for x in (-0.33, 0.33): K.box('long', x - 0.012, -1.08, 0.24, x + 0.012, 1.08, 0.265, black, 0.002, 1)
    K.own('gr_high', high, solid=[[-0.38, -1.2, 0.38, 1.2, 1.05]]); K.put('gr_high', -1.05, 3.5); K.mark('table', -1.05, 3.5, 1.045, id='high', w=0.76, d=2.4)
    for s, h in ((-1, 90), (1, 270)):
        for i in range(3): D.seat(K, 'stool_metal', -1.05 + s * 0.38, 2.75 + i * 0.75, h, 'high', 0.17, 0.75, 'stool', at=[-1.05 + s * 1.1, 2.75 + i * 0.75], by=0.05, deg=30, out={(1, 1): (0.16, 20), (-1, 2): (0.10, -30)}.get((s, i)))
    for i, (x, y, a) in enumerate(((0.92, 2.45, 0), (0.95, 4.4, 0), (-1.0, 5.75, 90))):
        t = 's%d' % i; K.put('table_square', x, y, h=180 + a); K.mark('table', x, y, 0.74, id=t, w=0.7, d=0.7)
        for h in ((0, 180) if not a else (90, 270)): q = D.to(x, y, h, -0.35); f = D.to(x, y, h, -0.62, 0.62 if h < 180 else -0.62); D.seat(K, 'chair_shell', q[0], q[1], h, t, 0.24, at=f, by=0.04, deg=10, out={(0, 180): (0.16, 28), (1, 0): (0.10, -16)}.get((i, h)))
    P_(K, 'wbar', -2.86, 0.03, 1.0, 1.3, 0.38, 1.04, tab, 0.005, 2); K.block(-2.86, 0, 1.3, 0.38, 1.05); [K.box('wleg', x - 0.02, 0.05, 0, x + 0.02, 0.09, 1.0, black, 0.002, 1) for x in (-2.7, -0.78, 1.14)]; [K.box('wbr', x - 0.015, 0.05, 0.97, x + 0.015, 0.34, 1.0, black) for x in (-2.7, -0.78, 1.14)]
    K.mark('table', -0.78, 0.2, 1.04, id='win', w=4.1, d=0.35)
    for i in range(6): x = -2.45 + i * 0.68; D.seat(K, 'stool_metal', x, 0.38, 180, 'win', 0.18, 0.75, 'stool', at=[x, 1.12], by=0.05, deg=30, plate=0.17, out={1: (0.12, 40), 4: (0.18, -25)}.get(i))

    # ---- a bench along the wall further back, with two tables; the doors behind it
    P_(K, 'lbase', -W, 6.75, 0.07, -4.1, 9.0, 0.35, ply, 0.004); K.box('ltoe', -W, 6.78, 0, -4.16, 8.97, 0.07, black); K.block(-W, 6.7, -4.05, 9.05, 0.46); D.soft(K, 'lpad', -W + 0.06, 6.76, 0.35, -4.05, 8.99, 0.455, vinyl, 0.028, (0.008, 0, 0.016), [(1, 7.5, 0.01), (1, 8.25, 0.01)], n=9); D.soft(K, 'lback', -W, 6.76, 0.5, -W + 0.08, 8.99, 1.0, vinyl, 0.028, (0.014, 0, 0.004), [(1, 6.76 + 0.159 * k, 0.012) for k in range(1, 14)], n=14)
    for i, y in enumerate((7.25, 8.45)):
        t = 'l%d' % i; K.put('table_square', -3.75, y, h=90); K.mark('table', -3.75, y, 0.74, id=t, w=0.7, d=0.7); K.mark('seat', -4.28, y, 0.46, 90, table=t, sort='bench', at=[-3.0, round(y + (0.6 if i else -0.62), 3)], plate=[-3.95, y]); D.seat(K, 'chair_shell', -3.4, y, 270, t, 0.24, at=[-2.6, y], by=0.04, deg=9)
        D.pendant(K, 'pendant_cone', -3.8, y, 1.78, lm=700, k=3100)
    D.door(K, -2.45, RY, 180, leaf=K.paint('#4a4744', 0.45), frame=black, sign=K.slot('art5', 0.15, 0.15)); K.put('exit_sign', -2.45, RY - 0.01, 2.32, h=180, solid=False)

    # ---- on the right: trays and bins by the door, drinks to pour oneself, cold ones in a fridge
    for y in (0.75, 1.42): K.put('trash_cabinet', W - 0.32, y, h=270)
    P_(K, 'stop', W - 0.68, 2.3, 0.88, W, 4.9, 0.92, steel, 0.004); P_(K, 'sbody', W - 0.64, 2.32, 0.1, W, 4.88, 0.88, ply, 0.002); K.box('stoe', W - 0.58, 2.34, 0, W, 4.86, 0.1, black); K.block(W - 0.68, 2.3, W, 4.9, 0.95); [K.box('sgap', W - 0.643, 2.32 + k * 0.64 - 0.002, 0.11, W - 0.637, 2.32 + k * 0.64 + 0.002, 0.87, black) for k in range(1, 4)]
    K.box('stile', W - 0.014, 2.1, 0, W, 5.1, 2.3, tile); K.put('soda_fountain', W - 0.36, 2.95, 0.92, h=270, solid=False); K.put('stack_paper_cups', W - 0.2, 3.75, 0.92, h=270, solid=False); K.put('stack_lids', W - 0.42, 3.72, 0.92, h=270, solid=False); K.put('straws', W - 0.48, 3.95, 0.92, solid=False); K.put('napkin_dispenser', W - 0.42, 4.2, 0.92, h=270, solid=False); K.put('squeeze_bottles', W - 0.4, 4.5, 0.92, h=270, solid=False); K.put('sauce_hot', W - 0.25, 4.7, 0.92, solid=False)
    P_(K, 'sshelf', W - 0.24, 2.4, 1.75, W, 4.8, 1.785, ply, 0.003); [K.put('shelf_bracket', W, y, 1.75, h=270, solid=False) for y in (2.7, 4.5)]; [K.put(n, W - 0.13, y, 1.785, h=270, solid=False) for n, y in (('plant_small_a', 2.62), ('stack_paper_cups', 3.1), ('jar_cookies', 3.55), ('succulent', 4.5))]
    K.lamp('panel', W - 0.12, 3.6, 1.74, lm=520, k=3300, w=0.02, d=2.3); K.box('sled', W - 0.13, 2.45, 1.742, W - 0.11, 4.75, 1.75, K.glow('#ffe6c4', 6)); K.put('fridge_glass', W - 0.36, 5.72, h=270); K.put('high_chair', 3.95, 0.35, h=200); K.put('tv', W, 1.1, 2.35, h=270, solid=False)

    # ---- lamps over the hall: thin bars at two heights, not all the same way round
    for x, y, a, z in ((-0.95, 2.6, 0, 2.55), (-1.15, 4.1, 0, 2.72), (0.95, 3.4, 90, 2.85), (2.3, 1.9, 0, 2.75), (2.45, 4.9, 0, 2.62), (0.4, 5.5, 90, 2.7)):
        dx, dy = (0, 0.6) if a == 0 else (0.6, 0); K.lamp('panel', x, y, z, lm=2600, k=3500, w=0.05 if a == 0 else 1.2, d=1.2 if a == 0 else 0.05); P_(K, 'bar', x - max(dx, 0.022), y - max(dy, 0.022), z + 0.006, x + max(dx, 0.022), y + max(dy, 0.022), z + 0.06, black, 0.003); K.box('tube', x - max(dx - 0.01, 0.016), y - max(dy - 0.01, 0.016), z, x + max(dx - 0.01, 0.016), y + max(dy - 0.01, 0.016), z + 0.007, K.glow('#fff0da', 9))
        for s in (-0.85, 0.85): D.ribbon(K, 'wire', [(x + dx * s, y + dy * s, z + 0.06), (x + dx * s, y + dy * s, H - 0.01)], 0.0018, black, 4)
    K.lamp('spot', 1.9, 0.9, H - 0.4, lm=700, k=3500, deg=80, soft=0.8, r=0.03)

    # ---- the kitchen
    P_(K, 'ledge', -1.2, RY - 0.22, 1.02, 3.1, RY + 0.3, 1.05, steel, 0.002)
    for x, lm in ((-0.6, 2600), (2.4, 2600)): K.lamp('panel', x, 10.9, 2.95, lm=lm, k=4000, w=1.2, d=0.3); K.box('klight', x - 0.6, 10.75, 2.96, x + 0.6, 11.05, 2.985, K.glow('#f4f6ff', 7))
    K.box('kceil', -W, RY + 0.12, 2.985, W, K.d, 3.03, K.paint('#d9d9d6', 0.8)); D.crockery(K); D.line(K, K.d, [('fridge_steel', -2.6), ('prep_table', -1.0), ('fryer', 0.05), ('fryer', 0.48), ('stove_range', 1.2), ('prep_table', 2.5), ('griddle', -1.0, 0.9), ('range_hood_long', 0.6, 2.72), ('shelf_wall_steel', 2.5, 1.55), ('knife_strip', -1.9, 1.6)]); K.put('prep_table', 0.0, 10.24, h=0); K.put('prep_table', 1.6, 10.24, h=0)
    D.on(K, 0.0, 10.24, 0.9, 0, ('tray_stack', -0.5, 0.0), ('dn_plates', 0.0, 0.1), ('containers', 0.45, 0.0)); D.on(K, 1.6, 10.24, 0.9, 0, ('squeeze_row', -0.4, 0.12), ('cutting_board', 0.15, -0.05), ('napkins', 0.55, 0.0)); D.on(K, 2.5, 11.62, 0.9, 180, ('containers', 0.3, 0.0), ('dn_bowls', -0.35, 0.0), ('dn_bowls', -0.55, 0.05))
    for i in range(4): K.put('heat_lamp', -0.6 + i * 1.05, RY + 0.34, 2.5, h=180, solid=False); K.lamp('spot', -0.6 + i * 1.05, RY + 0.08, 1.7, lm=260, k=2600, deg=80, soft=0.6, r=0.03)
    K.put('order_rail', 0.9, RY + 0.02, 1.927, h=180, solid=False)

    # ---- what stands on the tables
    for i in range(3): y = B0 + (i + 0.5) * P; D.on(K, -4.36, y, 0.745, 270, ('squeeze_bottles', 0.1, 0.0), ('napkin_dispenser', -0.12, 0.0))
    D.on(K, -1.05, 3.1, 1.045, 0, ('squeeze_bottles', 0.05, 0.0), ('napkin_dispenser', -0.05, 0.18)); D.on(K, -1.05, 4.2, 1.045, 0, ('squeeze_bottles', 0.0, 0.0)); D.on(K, 0.92, 2.45, 0.745, 90, ('squeeze_bottles', 0.12, 0.0), ('napkins', -0.1, 0.02)); D.on(K, 0.95, 4.4, 0.745, 90, ('salt_pepper_glass', 0.1, 0.0)); D.on(K, -3.75, 8.45, 0.745, 90, ('squeeze_bottles', 0.2, 0.05)); D.on(K, 0.9, 0.2, 1.04, 180, ('napkin_dispenser', 0.0, 0.05)); D.on(K, -2.1, 0.2, 1.04, 180, ('succulent', 0.0, 0.06))

    D.on(K, 0.95, 4.4, 0.745, 90, ('tray_square', -0.02, -0.02, 8)); D.on(K, 0.95, 4.4, 0.763, 90, ('napkin_crumpled', -0.12, 0.03, 30), ('cup_used', 0.08, 0.06)); D.on(K, -3.88, B0 + 1.5 * P, 0.745, 0, ('tray_square', 0.18, -0.12, -12)); K.put('backpack', -3.42, B0 + 1.5 * P - 0.62, 0.47, h=200, solid=False); K.put('ware_handbag', 0.32, 0.22, 1.04, h=160, solid=False)

    # ---- the small things
    D.fittings(K, [('exit', 1.95, 0.0, 0, 3.05), ('exit', 3.88, RY, 180, 2.4), ('switch', 3.3, 0.0, 0, 1.14, 3), ('thermostat', 3.3, 0.0, 0, 1.5), ('notice', 3.62, 0.0, 0, 1.35, 0.21, 0.28), ('notice', 3.88, 0.0, 0, 1.42, 0.15, 0.21), ('fire_alarm', 4.15, 0.0, 0, 1.2), ('extinguisher', W, 2.0, 270, 0.95), ('outlet', W - 0.014, 3.4, 270, 1.15), ('outlet', W - 0.014, 4.35, 270, 1.15), ('outlet', -W, 0.6, 90), ('outlet', -3.2, 0.0, 0), ('outlet', -3.4, RY, 180), ('vent', -3.9, RY, 180, 2.9, 0.6, 0.25), ('speaker', -W, 0.45, 90, 2.9), ('speaker', W, 5.3, 270, 2.9), ('speaker', -W, 6.6, 90, 2.9), ('hooks', -W, 6.55, 90, 1.6, 3)],
        [('camera', 3.9, 6.9, Z0), ('smoke', -0.9, 8.0, Z0), ('vent', 1.9, 7.35, Z0), ('smoke', 0.4, 3.9, H - 0.02)])

    # ---- who stands and walks where
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((1.95, 0), (1.95, 1.5), (2.3, 3.2), (2.45, 5.6), (2.45, 6.95)); way((2.45, 6.95), (1.3, 6.95), (-0.4, 6.95), (-2.2, 6.6), (-2.45, 5.0), (-2.45, 1.45), (0.0, 1.3), (1.95, 1.4)); way((2.3, 3.2), (3.3, 3.4), (3.3, 5.6), (2.45, 5.6)); way((-2.2, 6.6), (-2.55, 7.8), (-2.5, 9.2)); way((2.45, 5.6), (0.16, 5.7), (0.14, 1.36)); way((3.3, 3.4), (3.35, 1.2), (1.95, 1.5))
    way((2.45, 6.95), (3.9, 7.1), (3.9, 8.8), (3.86, 8.8), staff=1); way((-0.9, 8.8), (1.3, 8.8), (2.55, 8.8), (3.86, 8.8), (3.86, 11.05), (-1.0, 11.1), staff=1)
    K.mark('steam', -1.0, 11.6, 1.25); K.mark('steam', 1.2, 11.5, 1.1)
    K.mark('order', 2.5, 7.1, 0.985, 0, at=[2.2, 7.85]); K.mark('order', 1.3, 7.1, 0.985, 0, at=[1.0, 7.85]); K.mark('idle', 2.5, 6.3, h=0, role='queue', n=4); K.mark('idle', -0.4, 6.7, h=0, role='browse')
    for x, q in ((2.55, 'cashier'), (1.35, 'cashier'), (-0.5, 'server')): K.mark('stand', x, 8.62, h=180, role=q)
    for x, h in ((-0.9, 0), (0.7, 0), (0.6, 180)): K.mark('stand', x + (0.9 if h else 0), 11.08, h=h, role='cook')

    K.cam('a', (1.95, 0.4, 1.6), (0.2, 8.0, 1.45), 20); K.cam('b', (0.6, 6.9, 1.6), (-0.6, 0.0, 1.45), 20); K.cam('c', (-4.0, 5.55, 1.15), (0.6, 2.6, 1.35), 22); K.cam('d', (3.1, 5.3, 1.55), (0.6, 8.6, 1.5), 28)

    # what the heat lamps and the boards hang from. Built last: every piece draws from the row of numbers that also moves the chairs a little, and those are to stay where they are
    K.box('lamp_rail', -0.98, RY + 0.322, 2.5, 2.93, RY + 0.358, 2.536, black, 0.002); [K.pipe('lamp_rod', [(x, RY + 0.34, 2.53), (x, RY + 0.34, 2.986)], 0.007, black, 8, res=1) for x in (-0.88, 0.975, 2.83)]
    [K.box('upright', x - 0.015, CY + 0.205, 2.045, x + 0.015, CY + 0.235, 2.745, black) for x in (X0 + 0.13, (X0 + 4.4) / 2, 4.27)]
