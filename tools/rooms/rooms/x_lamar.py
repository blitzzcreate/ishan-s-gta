# La Mar in Bellevue, after photographs of it: a tall room of walnut and stone behind a front of glass. One comes in on a floor of long warm planks; to the right the desk, a wide curve of walnut boards under a white slab with the name standing on it
# and lamps of clear glass on brass rods over it, behind it the open kitchen; to the left a screen of upright red-brown posts and the bar, tiled in dark teal, under a black canopy; at the back the dining room on polished concrete:
# oval tables before gray benches, chairs woven of broad bright blue straps, and on the walnut wall a tangle of colored ropes (ours: ropes laid in waves).
import math, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, fronts as S

W_, H, T, DEEP = 6.5, 3.95, 0.26, 17.6
DX = (0.30, 2.30); SILL, HEAD = 0.42, 3.30; PANE = ((-6.30, -0.30), (2.95, 6.30)); SX, HALF = 16.77, 7.0      # the door of two leaves, the panes, where the middle of the room is along the house
ROOM = dict(w=2 * W_, d=DEEP, h=H, seed=57, front=dict(glass=[PANE[0][0], PANE[1][1]], sill=SILL, head=HEAD, door=[DX[0], DX[1]], hinge='l', leaves=2, wall=T, own=True, at=dict(b='1474759289', wall=2, s=SX), gate=dict(a=[DX[0] + 0.05, 0.0], b=[DX[1] - 0.05, 0.0]), cuts=[[2, SX - HALF, SX + HALF, 4.9]]))
LOOKS = [dict(id='house', suits=['peruvian'], art1='terraces', art2='pond', art5='restroom', letters=0, nameInk='#cfe3e2')]


def build(K):
    W, r = K.w / 2, K.rnd; P_ = D.plank; pi, cs, sn = math.pi, math.cos, math.sin; f = P.fixtures(K)
    def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m
    def B_(name, x0, y0, z0, x1, y1, z1, *a): return K.box(name, min(x0, x1), min(y0, y1), z0, max(x0, x1), max(y0, y1), z1, *a)
    planks = K.mat('wood_floor', tint='#b9824f', slot='floor', rough=0.9); conc = K.mat('concrete_floor', tint='#a9a49b', slot='floor2'); wall = K.mat('plaster_smooth', tint='#d9d0c2', slot='wall'); boards = K.mat('wood_floor_dark', tint='#ffeadb', turn=90, slot='wall2'); ceil = K.paint('#9a9a98', 0.85, slot='ceil'); white = K.mat('plaster_smooth', tint='#eeebe4')
    nut = K.mat('wood_walnut', tint='#c9a68c', slot='wood'); nutd = K.mat('wood_walnut', tint='#8a6a58'); red = K.mat('wood_mahogany', tint='#a87a6c'); marble = K.mat('marble_white', slot='top'); teal = K.mat('tile_glazed', tint='#235a62', slot='front', size=0.7); subway = K.mat('tile_glazed', tint='#eef0ee')
    tweed = K.mat('tweed', tint='#a39a8c'); taupe = K.mat('leather', tint='#9a8874'); hide = K.mat('leather', tint='#2a211d'); jade = K.mat('linen', tint='#3f8a78'); straps = [K.paint(c, 0.5, slot='seat') for c in ('#1f7fc8',)] + [K.paint('#1a6fb2', 0.5)]
    black = K.mat('steel_black'); steel = K.mat('steel_brushed'); brass = K.mat('brass', tint='#d9b06a', slot='accent'); ink = K.paint('#1b1c1e', 0.5); lid = K.paint('#25272a', 0.45); gray = K.paint('#85868a', 0.6, 0.3); glass = K.glass(); warm = K.glow('#ffc98a', 6); milk = K.glow('#ffe9cc', 2.4); fil = K.glow('#ffd49a', 14); china = K.paint('#d9d2c4', 0.3, coat=0.3); smoke = K.glass('#8a7a6c')
    YB = 10.6      # where the planks end and the stone floor of the dining room begins

    # ================================================================= the shell
    K.room(planks, wall, ceil, None, rear=boards, left=boards); K.box('stone', -W, YB, 0, W, K.d, 0.006, conc); K.box('edge', -W, YB - 0.02, 0, W, YB, 0.0065, brass)
    D.floor(K, planks, y1=YB, lanes=[([[1.3, 0], [0.4, 3.5], [-1.4, 8.4], [-1.4, 10.4]], 0.5), ([[0.4, 3.5], [1.9, 9.6]], 0.4)], step=0.26)
    for a, b in (((-W, K.d), (-W, 0)), ((W, K.d), (-W, K.d)), ((W, 0), (W, K.d))): K.sweep('skirt', [a, b], [[0.014, 0], [0.014, 0.13], [0.004, 0.14], [0, 0.14]], ink)
    # overhead: gray ducts and pipes, on the right a lowered white ceiling with small spots
    K.box('low', 1.9, 1.2, 3.20, W, 10.2, 3.24, white); B_('lowe', 1.9, 1.2, 3.20, 1.94, 10.2, H, white); B_('lowf', 1.9, 1.2, 3.20, W, 1.24, H, white); B_('lowg', 1.9, 10.16, 3.20, W, 10.2, H, white)
    K.box('duct', -0.75, 0.6, 3.34, 0.35, 14.2, 3.80, gray, 0.006); [K.box('dj', -0.765, y, 3.325, 0.365, y + 0.03, 3.815, gray, 0.003) for y in [1.6 + i * 1.5 for i in range(9)]]; K.pipe('pipe', [(-1.35, 0.2, 3.70), (-1.35, 17.2, 3.70)], 0.085, gray, 14, res=1); K.pipe('pipe', [(1.05, 0.2, 3.78), (1.05, 17.2, 3.78)], 0.035, ceil, 10, res=1); K.pipe('pipe', [(-5.9, 11.6, 3.72), (5.9, 11.6, 3.72)], 0.05, gray, 12, res=1)
    for y in (2.2, 5.0, 12.6, 15.4): K.box('strut', -3.6, y, 3.52, 1.5, y + 0.04, 3.56, gray)

    # ================================================================= the desk on the right: a curve of walnut boards, a white slab, the name on it, plants; the cooks work behind it
    CX, CY, R = 3.35, 4.55, 1.30; way_ = [[W, CY - R + 0.02]] + [[CX + 0.0 - R * sn(a), CY - R * cs(a)] for a in [pi / 2 * i / 14 for i in range(15)]] + [[CX - R, 9.35]]      # from the right wall round the corner and into the room
    s = [0.0]
    for a, b in zip(way_, way_[1:]): s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def on_way(t):
        i = next((i for i in range(len(s) - 1) if t <= s[i + 1] + 1e-9), len(s) - 2); k = (t - s[i]) / max(1e-9, s[i + 1] - s[i]); a, b = way_[i], way_[i + 1]; d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d); return a[0] + d[0] * k, a[1] + d[1] * k, -d[1] / l, d[0] / l      # (the last two: the way outward, toward the guests)
    out = lambda t, o: (lambda q: (q[0] - q[2] * o * -1, q[1] - q[3] * o * -1))(on_way(t))
    sg = 1 if (lambda q: (q[0] + q[2] * 0.1 - 4.9) ** 2 + (q[1] + q[3] * 0.1 - 6.5) ** 2 > (q[0] - 4.9) ** 2 + (q[1] - 6.5) ** 2)(on_way(s[-1] * 0.4)) else -1; off = lambda t, o: out(t, o * sg)
    n = int(s[-1] / 0.135)
    for i in range(n):      # boards side by side, no two of one color
        t0, t1 = s[-1] * i / n, s[-1] * (i + 1) / n - 0.002; a, b, c, d = off(t0, 0.0), off(t1, 0.0), off(t1, -0.02), off(t0, -0.02); m = K.mat('wood_walnut', tint=('#d9b699', '#b58d74', '#e6c8a8', '#a37c66', '#c9a48a')[(i * 7 + i // 3) % 5]); V = [(*p, z) for z in (0.12, 1.02) for p in (a, b, c, d)]; D.grain(K, K.add('board', V, [(0, 1, 5, 4)[::-1], (4, 5, 6, 7), (1, 2, 6, 5)[::-1], (3, 0, 4, 7)[::-1]] if sg > 0 else [(0, 1, 5, 4), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)], m), 2)
    N = 40; ts = [s[-1] * i / N for i in range(N + 1)]
    def strip(name, o0, z0, o1, z1, m, smooth=True): V = [p for t in ts for p in ((*off(t, o0), z0), (*off(t, o1), z1))]; o = K.add(name, V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N)], m); K.smooth(o, 50); return o
    def face(o, want):      # turns a strip so that it looks the way it should: want: 'up', 'out', 'in', 'down'
        q = 0
        for p in o.data.polygons:
            c = p.center; t = min(ts, key=lambda t: (on_way(t)[0] - c.x) ** 2 + (on_way(t)[1] - c.y) ** 2); w = on_way(t); q += p.normal.z * (1 if want == 'up' else -1) if want in ('up', 'down') else (p.normal.x * w[2] + p.normal.y * w[3]) * sg * (1 if want == 'out' else -1)
        q < 0 and o.data.flip_normals(); return o
    face(strip('backing', -0.024, 0.10, -0.024, 1.04, ink), 'out'); face(strip('kick', -0.05, 0.0, -0.05, 0.12, ink), 'out'); face(strip('slab', 0.05, 1.10, -0.62, 1.10, marble), 'up'); face(strip('slabe', 0.05, 1.04, 0.05, 1.10, marble), 'out'); face(strip('slabu', 0.05, 1.04, -0.62, 1.04, marble), 'down'); face(strip('slabi', -0.62, 1.10, -0.62, 1.04, marble), 'in'); face(strip('inside', -0.55, 1.04, -0.55, 0.0, steel), 'in')
    for t in ts[::3]: x, y = off(t, -0.28); K.block(x - 0.30, y - 0.30, x + 0.30, y + 0.30, 1.1)
    # letters of brushed steel on the slab, a row of plants in gray pots, tins of sauce
    ax, ay = 4.92, CY - R + 0.02 + 0.10; A = P.At(K, ax, ay, 180, 1.10); S.letters(A, 'LA MAR', 0.0, 0.0, 0.17, K.paint('#aebcbb', 0.35, 0.6), 'josefin_600', 0.045, 0.24, b=0.02, side=K.paint('#8fa0a0', 0.4, 0.6), res=3)
    for x, y, q, k in ((3.12, 3.50, 'plant_snake', 0.8), (2.72, 3.78, 'plant_small_c', 1.2), (2.40, 4.25, 'plant_small_d', 1.1), (6.1, 3.5, 'plant_small_a', 1.2)): K.put(q, x, y, 1.10, h=r.uniform(0, 360), s=k, solid=False)
    K.put('till', 3.75, 3.72, 1.10, h=0, solid=False); K.put('menu_stack', 2.28, 5.0, 1.10, h=80, solid=False); K.put('card_reader', 2.24, 5.45, 1.10, h=270, solid=False); K.put('vase_branch', 5.95, 3.55, 1.10, solid=False)
    def bottle(K):      # a capsule of clear glass with a bulb in it, a brass cap, a rod to the ceiling
        K.turn('gl', [[0.001, -0.175], [0.045, -0.165], [0.074, -0.13], [0.078, -0.08], [0.071, -0.03], [0.078, 0.02], [0.076, 0.08], [0.052, 0.125], [0.026, 0.14]], 0, 0, 0, glass, 22); K.turn('bulb', [[0.001, -0.085], [0.020, -0.075], [0.030, -0.045], [0.024, -0.005], [0.012, 0.03], [0.001, 0.03]], 0, 0, 0, fil, 14); K.turn('cap', [[0.012, 0.03], [0.014, 0.10], [0.030, 0.135], [0.030, 0.155], [0.006, 0.165], [0.001, 0.165]], 0, 0, 0, brass, 16)
    K.own('lm_bottle', bottle)
    for t in (0.6, 1.5, 2.4, 3.3, 4.3, 5.4, 6.6): x, y = off(t, -0.22); K.put('lm_bottle', x, y, 2.24, solid=False); K.pipe('rod', [(x, y, 2.4), (x, y, 3.20)], 0.006, brass, 8, res=1); K.turn('rose', [[0.001, 3.182], [0.045, 3.182], [0.05, 3.20]], x, y, 0, brass, 18); K.lamp('bulb', x, y, 2.20, lm=560, k=2700, r=0.04)
    # the kitchen: steel along the right wall, white tile, a hood, shelves under glass; a counter with a raised pass
    K.box('ktile', W - 0.012, 4.4, 0, W, 10.2, 3.2, subway); D_ = lambda n, y, z=0.0: K.put(n, W - (0.40 if z < 1 else 0.012), y, z, h=270, solid=z < 1); [D_(n, y) for n, y in (('stove_range', 5.35), ('griddle', 6.25), ('stove_wok', 7.15), ('fryer', 8.0), ('fridge_steel', 9.45))]; K.put('range_hood_long', W - 0.012, 6.3, 2.35, h=270, solid=False); K.put('shelf_wall_steel', W - 0.012, 8.35, 1.6, h=270, solid=False); K.put('pans_hanging', W - 0.012, 7.75, 2.0, h=270, solid=False)
    K.box('ptop', 2.75, 5.6, 0.88, 3.45, 9.35, 0.92, steel, 0.004); K.box('plow', 2.80, 5.64, 0.08, 3.40, 9.31, 0.88, steel); K.box('pshelf', 2.80, 5.7, 1.42, 3.10, 9.25, 1.45, steel, 0.004); [K.pipe('pp', [(2.95, y, 0.92), (2.95, y, 1.95)], 0.014, steel, 8, res=1) for y in (5.8, 7.5, 9.15)]; K.box('pshelf', 2.80, 5.7, 1.93, 3.10, 9.25, 1.96, steel, 0.004); K.block(2.75, 5.6, 3.45, 9.35, 1.0)
    for n, x, y, z, h in (('dn_plates', 2.95, 6.1, 1.45, 0), ('dn_bowls', 2.95, 6.45, 1.45, 0), ('dn_plates_b', 2.95, 6.8, 1.45, 0), ('dn_bowls_b', 2.95, 7.9, 1.45, 0), ('dn_plates', 2.95, 8.25, 1.45, 0), ('dn_plates_b', 2.95, 8.6, 1.96, 0), ('dn_bowls', 2.95, 7.1, 1.96, 0), ('dn_bowls_b', 2.95, 6.3, 1.96, 0)): 0 if 'prop:' + n in K.kept else D.crockery(K, ('#d9d2c4', '#4f7f86', '#2f4a55', '#c98a5a')); K.put(n, x, y, z, h=h, solid=False)
    D.on(K, 3.1, 6.6, 0.92, 90, ('cutting_board', 0.0, 0.05), ('containers', 0.6, 0.05)); D.on(K, 3.1, 8.3, 0.92, 90, ('containers', -0.3, 0.0), ('cutting_board', 0.4, 0.0)); [K.lamp('panel', 4.9, y, 3.16, lm=760, k=3300, w=0.3, d=1.2) for y in (5.6, 7.4, 9.2)]; [K.box('kg', 4.75, y - 0.6, 3.19, 5.05, y + 0.6, 3.199, K.glow('#fff4e2', 5)) for y in (5.6, 7.4, 9.2)]
    if D.have('case_sushi'): K.box('ice', 2.10, 6.2, 1.10, 2.36, 7.7, 1.13, steel, 0.003); K.put('case_sushi', 2.23, 6.95, 1.131, h=270, solid=False)      # (fish on ice, for the ceviche)
    for i in range(4): D.seat(K, 'stool_leather', 2.02, 6.1 + i * 0.82, 90, 'cev', 0.24, 0.75, 'stool', at=[1.2, 6.1 + i * 0.82], by=0.03, deg=10, plate=0.2, out={1: (0.12, 24)}.get(i))
    K.mark('table', 2.32, 7.35, 1.10, id='cev', w=0.6, d=3.6)
    for y in (1.9, 3.3, 5.2, 8.6): [K.put('downlight', x, y, 3.20, solid=False) or K.lamp('spot', x, y, 3.18, lm=900, k=2900, deg=62, soft=0.7, r=0.03, aim=(x, y + 0.01, 0)) for x in (2.6, 5.6) if not (y > 4 and x > 5)]

    # ================================================================= on the left: a screen of posts, behind it the bar under its black canopy
    for i in range(17): y = 3.55 + i * 0.165; P_(K, 'post', -2.42, y, 0.0, -2.30, y + 0.062, 3.36, red, 0.004, axis=2)
    P_(K, 'rail', -2.46, 3.45, 3.30, -2.26, 6.35, 3.40, red, 0.004); P_(K, 'foot', -2.46, 3.45, 0, -2.26, 6.35, 0.06, red, 0.004); K.block(-2.46, 3.45, -2.26, 6.35, 3.4)
    b0, b1, bx = 6.9, 10.35, -3.35      # the bar: from where to where, its edge toward the room
    K.box('canopy', -W, b0 - 0.75, 2.86, bx + 0.35, b1 + 0.2, 2.90, lid, 0.004); B_('can_e', bx + 0.31, b0 - 0.75, 2.86, bx + 0.35, b1 + 0.2, 3.20, lid); B_('can_s', -W, b0 - 0.75, 2.86, bx + 0.35, b0 - 0.71, 3.20, lid); B_('can_n', -W, b1 + 0.16, 2.86, bx + 0.35, b1 + 0.2, 3.20, lid); K.box('can_l', bx + 0.352, b0 - 0.7, 3.17, bx + 0.366, b1 + 0.15, 3.19, warm); K.box('can_l', -W, b0 - 0.766, 3.17, bx + 0.35, b0 - 0.752, 3.19, warm)
    K.box('btop', bx - 0.62, b0, 1.04, bx, b1, 1.09, marble, 0.006, 2); K.box('btop2', -5.0, b0, 1.04, bx - 0.62, b0 + 0.55, 1.09, marble, 0.006, 2); K.box('bf', bx - 0.32, b0 + 0.28, 0.10, bx - 0.28, b1, 1.04, teal); K.box('bf2', -5.0, b0 + 0.28, 0.10, bx - 0.28, b0 + 0.32, 1.04, teal); K.box('bk', bx - 0.36, b0 + 0.34, 0, bx - 0.32, b1, 0.10, ink); K.box('bk2', -5.0, b0 + 0.34, 0, bx - 0.32, b0 + 0.38, 0.10, ink); K.box('bb', bx - 1.0, b0 + 0.55, 0, bx - 0.62, b1, 0.86, steel); K.box('bn', bx - 0.62, b1 - 0.03, 0, bx - 0.28, b1, 1.04, lid); K.block(bx - 1.0, b0, bx, b1, 1.09); K.block(-5.0, b0, bx - 0.6, b0 + 0.55, 1.09)
    K.pipe('brail', [(bx - 0.12, b0 + 0.1, 0.2), (bx - 0.12, b1 - 0.05, 0.2)], 0.018, brass, 10, res=1); [K.pipe('br', [(bx - 0.12, y, 0.2), (bx - 0.29, y, 0.2)], 0.009, brass, 6, res=1) for y in (b0 + 0.5, b0 + 1.7, b0 + 2.9)]; K.box('bled', bx - 0.05, b0 + 0.05, 1.030, bx - 0.035, b1 - 0.05, 1.038, warm); K.lamp('panel', bx - 0.04, (b0 + b1) / 2, 1.02, lm=700, k=2700, w=0.02, d=b1 - b0 - 0.2, aim=(bx - 0.3, (b0 + b1) / 2, 0.5))
    for i in range(4): y = b0 + 0.62 + i * 0.80; D.seat(K, 'stool_leather', bx, y, 270, 'bar', 0.24, 0.75, 'stool', at=[bx + 0.85, y], by=0.03, deg=10, plate=0.2, out={2: (0.13, -28)}.get(i))
    K.mark('table', bx - 0.3, (b0 + b1) / 2, 1.09, id='bar', w=0.62, d=b1 - b0)
    # the wall of bottles: three lit shelves before pale glass, cupboards under them
    K.box('bwall', -W, b0 - 0.3, 0.95, -W + 0.02, b1 + 0.1, 2.86, K.mat('tile_glazed', tint='#b9c9c6', size=0.7)); K.box('bcab', -W, b0 + 0.0, 0.08, -W + 0.55, b1, 0.92, lid, 0.004); K.box('bcabt', -W, b0 - 0.02, 0.92, -W + 0.58, b1 + 0.02, 0.96, marble, 0.004); K.block(-W, b0, -W + 0.58, b1, 0.96)
    for z in (1.34, 1.76, 2.18): K.box('bsh', -W + 0.02, b0, z, -W + 0.28, b1, z + 0.02, glass); K.box('bsl', -W + 0.02, b0 + 0.02, z - 0.012, -W + 0.034, b1 - 0.02, z - 0.001, warm); K.lamp('panel', -W + 0.08, (b0 + b1) / 2, z - 0.02, lm=620, k=2900, w=0.03, d=b1 - b0 - 0.1, aim=(-W, (b0 + b1) / 2, z - 0.4)); [K.put('liquor_row' if (i + round(z * 10)) % 3 else 'wine_row', -W + 0.15, b0 + 0.56 + i * 1.12, z + 0.02, h=90 + r.uniform(-1, 1), solid=False) for i in range(3)]; [K.box('br', -W, y - 0.01, z - 0.03, -W + 0.27, y + 0.01, z, brass, 0.002) for y in (b0 + 0.01, b0 + 1.15, b0 + 2.3, b1 - 0.01)]
    def cone(K): K.turn('o', [[0.150, 0.0], [0.148, 0.012], [0.045, 0.16], [0.030, 0.20], [0.022, 0.26]], 0, 0, 0, ink, 30); K.turn('i', [[0.147, 0.002], [0.043, 0.158], [0.001, 0.16]], 0, 0, 0, K.paint('#efe6d6', 0.5), 30).data.flip_normals(); K.turn('b', [[0.001, 0.03], [0.026, 0.045], [0.03, 0.07], [0.012, 0.12]], 0, 0, 0, fil, 14)
    K.own('lm_cone', cone)
    for y in (7.3, 8.1, 8.9, 9.7): K.put('lm_cone', bx - 0.30, y, 1.95, solid=False); K.pipe('cc', [(bx - 0.30, y, 2.2), (bx - 0.30, y, 2.86)], 0.004, black, 6, res=1); K.lamp('spot', bx - 0.30, y, 2.02, lm=900, k=2800, deg=110, soft=0.6, r=0.03, aim=(bx - 0.3, y, 0))
    K.put('bar_tools', bx - 0.80, 8.0, 0.86, h=90, solid=False); K.put('till', bx - 0.42, 10.05, 1.09, h=90, solid=False); K.put('fruit_lime', bx - 0.45, 8.6, 1.09, solid=False); K.put('candle_votive', bx - 0.25, 7.75, 1.09, solid=False); K.put('glasses', -W + 0.3, 9.2, 0.96, h=90, solid=False); K.put('glasses', -W + 0.3, 7.6, 0.96, h=90, solid=False); K.put('succulent', -4.4, b0 + 0.25, 1.09, solid=False)

    # ================================================================= at the windows: a bench in green with cushions, palms, a round lamp; to the right small tables
    def ringlamp(K):      # a round lamp: a white glowing band between two rings of thin wooden slats
        q = 0.46; K.turn('band', [[q - 0.02, -0.055], [q, -0.05], [q, 0.05], [q - 0.02, 0.055]], 0, 0, 0, milk, 48); K.turn('bi', [[q - 0.03, 0.05], [q - 0.03, -0.05]], 0, 0, 0, milk, 48)
        for z in (-0.105, -0.085, -0.065, 0.065, 0.085, 0.105, 0.125): K.turn('rib', [[q - 0.02, z - 0.007], [q + 0.012, z - 0.007], [q + 0.012, z + 0.007], [q - 0.02, z + 0.007], [q - 0.02, z - 0.007]], 0, 0, 0, nut, 48)
        for i in range(3): a = 2 * pi * i / 3; K.pipe('w', [(q * cs(a), q * sn(a), 0.13), (0, 0, 0.55)], 0.0022, black, 4, res=1)
        for i in range(2): a = pi * i / 2; K.box('x', -q * cs(a) - 0.01 * sn(a), -q * sn(a) - 0.01 * cs(a), 0.10, q * cs(a) + 0.01 * sn(a), q * sn(a) + 0.01 * cs(a), 0.115, nut)
    K.own('lm_ring', ringlamp)
    for x, y, z in ((-4.6, 1.75, 2.55), (4.6, 1.75, 2.45), (-3.6, 13.0, 2.45), (0.0, 13.2, 2.62), (3.6, 13.0, 2.45)): K.put('lm_ring', x, y, z, solid=False); K.pipe('cord', [(x, y, z + 0.5), (x, y, 3.2 if x > 2 and y < 10 else H)], 0.004, black, 6, res=1); K.lamp('bulb', x, y, z, lm=3400, k=2800, r=0.2)
    P_(K, 'gb', -6.3, 0.10, 0.07, -3.0, 0.62, 0.34, nutd, 0.004); P_(K, 'gb2', -W, 0.62, 0.07, -W + 0.56, 3.1, 0.34, nutd, 0.004); K.block(-W, 0, -3.0, 0.64, 0.46); K.block(-W, 0.6, -W + 0.58, 3.12, 0.46)
    for i in range(2): D.soft(K, 'gp', -6.28 + i * 1.64, 0.08, 0.34, -6.28 + i * 1.64 + 1.63, 0.64, 0.455, jade, 0.03, (0, 0.006, 0.018), [], n=6, wob=0.004); D.soft(K, 'gp2', -W + 0.02, 0.66 + i * 1.22, 0.34, -W + 0.58, 0.66 + i * 1.22 + 1.21, 0.455, jade, 0.03, (0.006, 0, 0.018), [], n=6, wob=0.004); D.soft(K, 'gk', -W + 0.01, 0.66 + i * 1.22, 0.50, -W + 0.13, 0.66 + i * 1.22 + 1.21, 0.90, jade, 0.035, (0.016, 0, 0.004), [], n=6, wob=0.004)
    for x, y, h, c in ((-5.9, 0.30, 190, '#d9a03f'), (-5.35, 0.28, 172, '#c9553f'), (-3.5, 0.28, 186, '#e6dcc4'), (-6.28, 2.6, 96, '#2f6f8a')): o = K.put('pillow' if D.have('pillow') else 'napkin', x, y, 0.47, h=h, solid=False, tint=c)
    for i, (x, y) in enumerate(((-5.55, 1.35), (-3.9, 1.12))):
        t = 'a%d' % i; K.put('table_round', x, y); K.mark('table', x, y, 0.74, id=t, r=0.375); D.on(K, x, y, 0.745, 180, ('candle_votive', 0.0, 0.05), ('menu', -0.1, -0.1, 20))
        if i == 0: K.mark('seat', x, 0.36, 0.46, 0, table=t, sort='bench', at=[round(x + 0.83, 3), 1.25], plate=[x, round(y - 0.2, 3)]); K.mark('seat', -W + 0.30, y, 0.46, 90, table=t, sort='bench', at=[round(x + 0.1, 3), 2.15], plate=[round(x - 0.2, 3), y])
        else: K.mark('seat', x, 0.36, 0.46, 0, table=t, sort='bench', at=[round(x + 0.72, 3), 1.5], plate=[x, round(y - 0.2, 3)])
    K.put('plant_strelitzia' if D.have('plant_strelitzia') else 'plant_big', -2.55, 0.62); K.put('plant_strelitzia' if D.have('plant_strelitzia') else 'plant_big', 6.0, 0.55); K.put('plant_rubber', 3.25, 0.5); K.put('umbrella_stand', 2.62, 0.35)

    def chair(K):      # dark square wood, seat and back woven of broad blue straps: they go over and under each other
        def weave(nx, ny, w, h, at, frame=0.0):      # at(u, v, d): a point of the panel, u and v from -1/2 to 1/2 of its width and height, d out of it
            V, F, M = [], [], []; gu, gv = w / nx, h / ny
            for k, (n, m) in enumerate(((nx, ny), (ny, nx))):
                for i in range(n):
                    c = (i + 0.5) / n - 0.5; q = 0.42 / n; b = len(V); L = 2 * m + 1
                    for j in range(L): t = j / (L - 1) - 0.5; d = 0.0036 * (0 if j in (0, L - 1) else (1 if ((j // 2) + i) % 2 else -1)) * (1 if k else -1) if j % 2 else 0.0; V += [at(c - q, t, d), at(c + q, t, d)] if k == 0 else [at(t, c - q, d), at(t, c + q, d)]
                    F += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(L - 1)]; M += [k] * (L - 1)
            o = K.add('weave', V, F, straps[0]); o.data.materials.append(two(straps[1])); two(straps[0])
            for p, k in zip(o.data.polygons, M): p.material_index = k
        weave(8, 8, 0.44, 0.42, lambda a, b, d: (a * 0.45, b * 0.43 - 0.01, 0.452 + d - 0.012 * (1 - 4 * a * a) * (1 - 4 * b * b))); weave(9, 6, 0.45, 0.30, lambda a, b, d: (a * 0.46, 0.232 + 0.05 * (b + 0.5) + d + 0.014 * (1 - 4 * a * a), 0.70 + b * 0.31))
        for sx in (-1, 1):
            P_(K, 'fl', sx * 0.225 - 0.019, -0.235, 0, sx * 0.225 + 0.019, -0.197, 0.445, nutd, 0.004, axis=2); m, V = 6, []; X = (sx * 0.225 - 0.018, sx * 0.225 + 0.018)
            for i in range(m): z = 0.88 * i / (m - 1); y = 0.195 + max(0, z - 0.45) * 0.16 + max(0, 0.40 - z) * 0.14; V += [(X[0], y, z), (X[1], y, z), (X[1], y + 0.036, z), (X[0], y + 0.036, z)]
            D.grain(K, K.smooth(K.add('bl', V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(m - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(4 * (m - 1) + j for j in range(4))], nutd), 30), 2); P_(K, 'sr', sx * 0.225 - 0.012, -0.2, 0.41, sx * 0.225 + 0.012, 0.2, 0.448, nutd, 0.002); P_(K, 'lr', sx * 0.225 - 0.010, -0.2, 0.17, sx * 0.225 + 0.010, 0.21, 0.20, nutd, 0.002)
        for y, z0, z1 in ((-0.216, 0.41, 0.447), (0.212, 0.41, 0.447), (0.0, 0.175, 0.20)): P_(K, 'cr', -0.21, y - 0.012, z0, 0.21, y + 0.012, z1, nutd, 0.002)
        for z, y in ((0.548, 0.240), (0.852, 0.290)): P_(K, 'br', -0.21, y - 0.010, z - 0.012, 0.21, y + 0.010, z + 0.012, nutd, 0.002)
    K.own('chair_lm', chair, solid=[[-0.24, -0.24, 0.24, 0.28, 0.88]], seat=dict(x=0, y=-0.02, z=0.455, h=180))
    for i, (x, y) in enumerate(((3.9, 1.75), (5.35, 1.85))):
        t = 'w%d' % i; K.put('table_square', x, y); K.mark('table', x, y, 0.74, id=t, w=0.7, d=0.7); D.on(K, x, y, 0.74, 0, ('candle_votive', 0.0, 0.0))
        for h in (90, 270) if i == 0 else (90, 180): e = D.to(x, y, h, -0.35); D.seat(K, 'chair_lm', e[0], e[1], h, t, 0.21, at=D.to(x, y, h, -0.62, (0.62 if i == 0 else -0.62) if h == 90 else -0.62 if h == 270 else 0.6), by=0.03, deg=8, out={(0, 270): (0.09, 18)}.get((i, h)))
    e = D.to(-3.9, 1.12, 180, -0.375); D.seat(K, 'chair_lm', e[0], e[1], 180, 'a1', 0.22, at=D.to(e[0], e[1], 180, -0.78), by=0.02, deg=8)

    # ================================================================= the dining room: against the walnut wall two long oval tables with a gray bench each, the ropes over them; in the middle tables for four
    def oval(K):
        n = 48; a, b = 1.42, 0.58; q = lambda k, z, d=0.0: [((a - d) * math.copysign(abs(cs(2 * pi * i / n)) ** 0.86, cs(2 * pi * i / n)), (b - d) * math.copysign(abs(sn(2 * pi * i / n)) ** 0.86, sn(2 * pi * i / n)), z) for i in range(n)]; L = [q(0, 0.700, 0.05), q(0, 0.728, 0.004), q(0, 0.742, 0.0), q(0, 0.747, 0.005)]
        D.grain(K, K.smooth(K.add('top', [p for l in L for p in l], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n)), tuple(range(n))[::-1]], nut), 40), 0)
        for s_ in (-1, 1): K.box('ft', s_ * 0.72 - 0.28, -0.28, 0, s_ * 0.72 + 0.28, 0.28, 0.014, ink, 0.004); K.box('lg', s_ * 0.72 - 0.045, -0.045, 0.014, s_ * 0.72 + 0.045, 0.045, 0.70, ink, 0.004); K.box('hd', s_ * 0.72 - 0.25, -0.2, 0.69, s_ * 0.72 + 0.25, 0.2, 0.70, ink)
    K.own('lm_oval', oval, solid=[[-1.35, -0.45, 1.35, 0.45, 0.75], [-1.1, -0.58, 1.1, 0.58, 0.75]])
    def lampk(K): K.turn('b', [[0.001, 0.0], [0.055, 0.0], [0.056, 0.006], [0.02, 0.03], [0.005, 0.05], [0.004, 0.285], [0.008, 0.29]], 0, 0, 0, steel, 20); K.turn('l', [[0.008, 0.29], [0.010, 0.305], [0.004, 0.345], [0.001, 0.347]], 0, 0, 0, K.glow('#ffe6bf', 9), 12)
    K.own('lm_lamp', lampk)
    def place(K):      # a stoneware plate, a folded napkin on it, fork, knife and spoon, a smoky glass
        K.turn('pl', [[0.001, 0.004], [0.07, 0.004], [0.075, 0.0], [0.085, 0.001], [0.118, 0.014], [0.120, 0.0165], [0.115, 0.0175], [0.086, 0.0075], [0.001, 0.007]], 0, 0, 0, china, 20); D.soft(K, 'nap', -0.085, -0.035, 0.009, 0.075, 0.04, 0.026, K.mat('linen', tint='#efeae0'), 0.007, (0.002, 0.004, 0.005), n=(4, 2, 1), s=1, wob=0.008); D.soft(K, 'nap', -0.02, -0.045, 0.022, 0.09, 0.022, 0.036, K.mat('linen', tint='#efeae0'), 0.006, (0.002, 0.004, 0.004), n=(3, 2, 1), s=1, wob=0.010)
        for x, w, l in ((-0.158, 0.010, 0.18), (0.150, 0.009, 0.20), (0.172, 0.010, 0.17)): K.box('cut', x - w / 2 * 0.5, -0.09, 0.0, x + w / 2 * 0.5, -0.09 + l * 0.62, 0.003, steel, 0.0008, 0); K.box('cuth', x - w, -0.09 + l * 0.62, 0.0, x + w, -0.09 + l, 0.004, steel, 0.0012, 0)
        K.turn('gl', [[0.001, 0.004], [0.031, 0.002], [0.036, 0.05], [0.038, 0.095], [0.0365, 0.095], [0.0335, 0.05], [0.029, 0.010], [0.001, 0.010]], 0.16, 0.16, 0, smoke, 12)
    K.own('lm_place', place); lay = lambda x, y, z, h, t: K.put('lm_place', x, y, z, h=h + 180 + r.uniform(-5, 5), solid=False, id='set_' + t)
    BY = K.d - 0.02
    for k, cx in enumerate((-3.45, 1.55)):
        P_(K, 'bb', cx - 1.95, BY - 0.62, 0.08, cx + 1.95, BY, 0.34, nut, 0.004); K.box('bt', cx - 1.9, BY - 0.54, 0, cx + 1.9, BY, 0.08, ink); P_(K, 'bc', cx - 1.98, BY - 0.17, 0.985, cx + 1.98, BY, 1.02, nut, 0.004); K.block(cx - 1.95, BY - 0.64, cx + 1.95, BY, 1.0)
        for i in range(3): x0 = cx - 1.93 + i * 1.29; D.soft(K, 'bs', x0, BY - 0.64, 0.34, x0 + 1.28, BY - 0.12, 0.462, taupe, 0.03, (0, 0.008, 0.016), [], n=(6, 3, 1), wob=0.004); D.soft(K, 'bk', x0, BY - 0.19, 0.50, x0 + 1.28, BY - 0.06, 0.985, tweed, 0.03, (0, 0.014, 0.004), [], n=(6, 1, 3), wob=0.003); K.box('pip', x0 + 1.272, BY - 0.205, 0.50, x0 + 1.292, BY - 0.12, 0.99, K.paint(('#2f7a68', '#9a3f35', '#c98a3a')[i], 0.6), 0.003, 1) if i < 3 else None
        ty = BY - 0.62 - 0.44; t = 'o%d' % k; K.put('lm_oval', cx, ty); K.mark('table', cx, ty, 0.747, id=t, w=2.8, d=1.16); [K.put('lm_lamp', cx + q, ty + 0.02, 0.747, solid=False) or K.lamp('bulb', cx + q, ty + 0.02, 1.07, lm=60, k=2700, r=0.02) for q in (-0.45, 0.45)]
        for i, q in enumerate((-0.98, -0.33, 0.33, 0.98)): x = cx + q; K.mark('seat', x, BY - 0.36, 0.46, 180, table=t, sort='bench', at=[round(cx + (2.2 if q > 0 else -2.2), 3), round(ty + 0.05, 3)], plate=[round(x, 3), round(ty + 0.28, 3)]); lay(x, ty + 0.30, 0.747, 180, '%s_b%d' % (t, i))
        for i, (q, h, d) in enumerate(((-1.12, 24, -0.40), (-0.40, 2, -0.55), (0.40, -2, -0.55), (1.12, -24, -0.40))): x = cx + q; D.seat(K, 'chair_lm', x, ty + d, h, t, 0.20, at=D.to(x, ty + d, h, -0.86), by=0.02, deg=4, out={(0, 2): (0.10, 14), (1, 0): (0.08, -12)}.get((k, i))); e = D.to(x, ty + d, h, 0.21); lay(e[0], e[1], 0.747, h, '%s_c%d' % (t, i))
        for q in (-0.9, 0.0, 0.9): K.lamp('spot', cx + q, BY - 2.3, 3.6, lm=3000, k=2900, deg=46, soft=0.7, r=0.03, aim=(cx + q, BY, 1.95)); K.pipe('sp', [(cx + q, BY - 2.32, 3.62), (cx + q, BY - 2.22, 3.50)], 0.036, ink, 12, res=1)
        K.lamp('spot', cx, ty, 3.75, lm=3000, k=2900, deg=56, soft=0.7, r=0.03, aim=(cx, ty, 0.74))
    # ropes: each a long line that rises and falls and loops back on itself, wound with yarn in two colors
    def rope(name, pts, q, cols, z0=1.92, x0=-3.45, every=11):
        P0 = [(x0 + a, BY - 0.035 - 0.02 - d, z0 + c) for a, c, d in pts]; o = K.pipe(name, P0, q, K.paint(cols[0], 0.6), 9, res=7)
        for i, c in enumerate(cols[1:]): n_ = len(cols); D.stripes(o, K.paint(c, 0.6), lambda x, y, z, i=i: int((math.atan2(z - z0, x - x0) / (2 * pi) + 1.0) * every) % n_ == i + 1)
    lis = lambda ax, az, a, b, p, k=34, cx_=0.0, cz=0.0, d=0.0: [(cx_ + ax * sn(a * t + p), cz + az * sn(b * t), d + 0.012 * sn(5 * t)) for t in [2 * pi * i / k for i in range(k + 1)]]
    for x0 in (-3.45,): rope('r1', lis(1.66, 0.40, 1, 2, 0.4), 0.030, ('#2b2523', '#4a3a30', '#c2662c'), x0=x0); rope('r2', lis(1.30, 0.36, 2, 3, 0.9, 46, -0.15, 0.02, 0.03), 0.020, ('#3f7f5f', '#4f9a72'), x0=x0); rope('r3', lis(0.62, 0.34, 1, 1, 1.5, 24, 1.05, 0.04, 0.05), 0.026, ('#d0702f', '#e08a45'), x0=x0); rope('r4', lis(0.80, 0.30, 2, 1, 0.3, 36, 0.55, -0.06, 0.07), 0.018, ('#2747a8', '#3558c0'), x0=x0); rope('r5', lis(0.52, 0.33, 1, 1, 1.2, 24, 0.25, 0.05, 0.02), 0.022, ('#e9e4da', '#cfc7b8'), x0=x0); rope('r6', lis(0.70, 0.22, 1, 2, 0.8, 28, -1.0, 0.03, 0.06), 0.012, ('#3fa0c0', '#58b4d0'), x0=x0)
    D.picture(K, 'art1', 'art1', (0.45, BY + 0.02), (2.65, BY + 0.02), 1.45, 2.65, 0.02, frame=nutd, wide=0.03, deep=0.04)
    K.own('lm_table4', lambda K: (P_(K, 'top', -0.40, -0.60, 0.70, 0.40, 0.60, 0.745, nut, 0.007, 3, axis=1), K.box('ft', -0.26, -0.26, 0, 0.26, 0.26, 0.014, ink, 0.004), K.box('lg', -0.04, -0.04, 0.014, 0.04, 0.04, 0.69, ink, 0.004), K.box('hd', -0.2, -0.28, 0.69, 0.2, 0.28, 0.70, ink)), solid=[[-0.40, -0.60, 0.40, 0.60, 0.745]])
    for i, (x, y) in enumerate(((-4.7, 12.35), (-1.75, 12.35), (1.2, 12.35), (4.15, 12.35), (4.85, 14.95))):
        t = 'q%d' % i; K.put('lm_table4', x, y); K.mark('table', x, y, 0.745, id=t, w=0.8, d=1.2); K.put('lm_lamp', x, y, 0.745, solid=False); K.lamp('bulb', x, y, 1.065, lm=60, k=2700, r=0.02); K.lamp('spot', x, y, 3.7, lm=2300, k=2900, deg=48, soft=0.7, r=0.03, aim=(x, y, 0.74))
        for j, (h, d) in enumerate(((90, -0.29), (90, 0.29), (270, -0.29), (270, 0.29))): e = D.to(x, y + d, h, -0.40); D.seat(K, 'chair_lm', e[0], e[1], h, t, 0.20, at=D.to(e[0], e[1], h, -0.72), by=0.025, deg=6, out={(0, 1): (0.11, 16), (1, 2): (0.07, -14), (2, 0): (0.13, 20), (4, 3): (0.09, -18), (3, 1): (0.06, 12)}.get((i, j))); q = D.to(x, y + d, h, -0.21); lay(q[0], q[1], 0.745, h, '%s_%d' % (t, j)) if (i, j) != (2, 0) else None
    # a low wall with plants between the planks and the stone, a stand for the waiters
    P_(K, 'pw', -5.9, YB + 0.10, 0, -2.6, YB + 0.38, 0.92, nutd, 0.005, 2); K.block(-5.9, YB + 0.1, -2.6, YB + 0.38, 1.4); [K.put(('plant_small_c', 'plant_small_d', 'plant_small_f', 'plant_small_b')[i % 4], -5.6 + i * 0.68, YB + 0.24, 0.92, h=r.uniform(0, 360), s=1.5, solid=False) for i in range(5)]
    P_(K, 'st', 4.1, YB + 0.10, 0.06, 5.6, YB + 0.55, 0.90, nutd, 0.005, 2); K.box('stt', 4.08, YB + 0.08, 0.90, 5.62, YB + 0.57, 0.93, marble, 0.004); K.block(4.08, YB + 0.08, 5.62, YB + 0.57, 0.93); K.put('tw_plates', 4.4, YB + 0.32, 0.93, solid=False); K.put('glasses', 5.1, YB + 0.32, 0.93, solid=False); K.put('plant_strelitzia' if D.have('plant_strelitzia') else 'plant_big', 5.95, 17.0); K.put('ware_handbag', -4.9, BY - 0.36, 0.475, h=170, solid=False)
    D.door(K, W, 13.6, 270, leaf=nutd, frame=ink, sign=K.slot('art5', 0.15, 0.15)); D.picture(K, 'art2', 'art2', (W, 15.9), (W, 14.7), 1.2, 2.5, 0.02, frame=nutd, wide=0.03, deep=0.04)
    for x, y in ((-3.6, 4.2), (-0.2, 1.8), (-0.4, 5.2), (-0.8, 8.2), (0.4, 10.2)): K.lamp('spot', x, y, 3.66, lm=2400, k=2900, deg=70, soft=0.7, r=0.03, aim=(x, y + 0.01, 0)); K.pipe('sp', [(x, y, 3.68), (x, y, 3.54)], 0.036, ink, 12, res=1); K.pipe('spr', [(x, y, 3.68), (x, y, H)], 0.007, ink, 6, res=1)
    for y in (12.4, 15.2): K.lamp('spot', -4.6, y, 3.7, lm=2200, k=2900, deg=58, soft=0.7, r=0.03, aim=(-W, y, 1.8))

    D.fittings(K, [('exit', 1.3, 0.0, 0, 3.44), ('switch', 2.62, 0.0, 0, 1.14, 3), ('thermostat', W, 11.4, 270, 1.5), ('outlet', W, 11.9, 270), ('outlet', -W, 11.5, 90), ('notice', 2.55, 0.0, 0, 1.45, 0.15, 0.21), ('extinguisher', W, 12.75, 270, 0.95), ('speaker', -W, 4.2, 90, 3.2), ('speaker', W, 16.8, 270, 3.2), ('vent', W, 12.2, 270, 3.3, 0.6, 0.2)],
        [('sprinkler', 3.4, 2.4, 3.2), ('sprinkler', 5.4, 8.2, 3.2), ('smoke', 4.2, 2.6, 3.2), ('vent', 3.2, 9.4, 3.2), ('speaker', 2.5, 7.4, 3.2), ('camera', 2.3, 1.6, 3.2)])

    # ================================================================= who stands and walks where
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((1.3, 0), (1.3, 1.6), (0.6, 3.6), (-0.4, 6.75), (-0.9, 8.4), (-0.9, 10.95), (-0.3, 12.3), (-0.3, 14.3), (-3.2, 14.35), (-5.9, 13.9)); way((1.3, 1.6), (-0.8, 1.8), (-2.6, 2.25), (-4.7, 2.45)); way((-0.3, 14.3), (2.6, 14.35), (2.75, 13.0), (2.75, 11.4), (-0.9, 11.3)); way((2.6, 14.35), (3.6, 14.0), (5.7, 13.85), (5.8, 11.9)); way((-3.2, 14.35), (-3.22, 11.5), (-0.9, 11.3)); way((-0.4, 6.75), (-1.8, 6.75), (-3.0, 6.62), (-5.4, 6.5)); way((0.6, 3.6), (1.1, 5.4), (1.1, 9.6), (-0.9, 9.8)); way((1.3, 1.6), (2.7, 2.6), (4.6, 2.75))
    way((-0.9, 10.95), (-2.0, 10.75), (-2.2, 10.45), staff=1); way((-5.4, 6.5), (-5.42, 7.75), (-5.4, 10.2), staff=1); way((1.9, 9.75), (3.9, 9.75), (4.4, 8.0), (4.4, 5.2), (3.9, 4.6), staff=1); way((1.1, 9.6), (1.9, 9.75), staff=1)
    K.mark('stand', 3.75, 4.45, h=200, role='host'); [K.mark('stand', x, y, h=h, role=q) for x, y, h, q in ((-5.35, 8.3, 90, 'bartender'), (-5.35, 9.5, 270, 'bartender'), (4.5, 6.2, 90, 'cook'), (4.3, 7.6, 270, 'cook'), (5.1, 8.7, 90, 'cook'), (2.75, 11.15, 180, 'server'), (-2.0, 11.3, 60, 'server'))]
    K.mark('order', 2.6, 2.75, 1.10, 20, at=[3.0, 3.6]); K.mark('idle', 1.9, 2.3, h=20, role='queue', n=2); K.mark('idle', -1.6, 7.0, h=270, role='bar'); K.mark('steam', 5.95, 5.4, 1.1); K.mark('steam', 5.95, 7.1, 1.1)

    K.cam('a', (0.75, 0.55, 1.62), (0.35, 8.0, 1.55), 19); K.cam('b', (-0.4, 14.4, 1.6), (0.4, 2.0, 1.6), 19); K.cam('c', (-1.2, 13.6, 1.35), (-3.7, 17.4, 1.45), 22); K.cam('d', (-0.6, 5.4, 1.6), (4.6, 5.2, 1.35), 22); K.cam('e', (-0.7, 9.2, 1.6), (-6.4, 8.4, 1.5), 22)
    outside(K, wall)


# ------------------------------------------------------------------------- the front: tall panes between slim dark frames on a metal foot, a canopy of glass with slanting tubes of light, turquoise over the door, the name on its edge and on a box
def outside(K, wall):
    A = S.wall_at(K, (-HALF, -T), (HALF, -T)); I = S.inner(A, T); a = lambda x: x + HALF; metal = K.paint('#3a3d42', 0.42, 0.5, name='lm_metal'); panel = K.paint('#d9d9d6', 0.5, name='lm_panel'); sea = K.paint('#12707a', 0.4, name='lm_teal'); aqua = K.glow('#35c3c9', 3.0); tube = K.glow('#ffb27a', 8)
    S.bay(A, a(PANE[0][0]), a(PANE[0][1]), SILL, HEAD, T, 0.08, 5, 1, metal, metal, metal, wall, frame=0.05, bar=0.055, deep=0.07, case=0.0); S.bay(A, a(PANE[1][0]), a(PANE[1][1]), SILL, HEAD, T, 0.08, 3, 1, metal, metal, metal, wall, frame=0.05, bar=0.055, deep=0.07, case=0.0); S.bay(A, a(DX[0]), a(DX[1]), 2.52, HEAD, T, 0.10, 1, 1, metal, metal, metal, wall, frame=0.05, deep=0.06, case=0.0)
    for x0, x1, z0, z1 in ((PANE[0][1], DX[0], 0, HEAD), (DX[1], PANE[1][0], 0, HEAD), (DX[0], DX[1], 2.40, 2.52)): I.box('mid', -a(x1), 0, z0, -a(x0), T - 0.02, z1, metal, 0.0)
    with S.Out(K):
        P.wall(A, 'house', 0, 2 * HALF, 3.42, metal, [(a(x0), a(x1), SILL, HEAD) for x0, x1 in PANE] + [(a(DX[0]), a(DX[1]), 0, HEAD)], solid=False); n = 5
        for l, h in ((0, a(DX[0])), (a(DX[1]), 2 * HALF)): k = max(1, round((h - l) / 1.3)); [A.box('foot', l + (h - l) * i / k + 0.003, -0.02, -0.17, l + (h - l) * (i + 1) / k - 0.003, 0, 0.40, metal, 0.003, 0) for i in range(k)]
        for i in range(n): x0, x1 = 2 * HALF * i / n, 2 * HALF * (i + 1) / n; A.box('panel', x0 + 0.004, -0.05, 3.72, x1 - 0.004, 0.02, 4.90, panel, 0.004, 0); A.box('grille', x0 + 0.15, -0.055, 3.50, x1 - 0.15, 0.0, 3.68, K.paint('#1c1d20', 0.6, name='lm_grille'), 0.002, 0); [A.box('gs', x0 + 0.17 + j * (x1 - x0 - 0.34) / 26, -0.062, 3.51, x0 + 0.18 + j * (x1 - x0 - 0.34) / 26, -0.054, 3.67, metal, 0.0) for j in range(27)]
        A.box('strip', 0, -0.04, 3.42, 2 * HALF, 0.02, 3.72, metal, 0.003, 0)
        Z, B0 = 3.44, -1.80; A.box('beam', 0.0, B0 - 0.05, Z - 0.02, 2 * HALF, B0 + 0.05, Z + 0.20, metal, 0.005, 0); k = 7
        for i in range(k + 1): p = 0.06 + (2 * HALF - 0.12) * i / k; A.box('rib', p - 0.04, B0 + 0.05, Z + 0.0, p + 0.04, -0.05, Z + 0.16, metal, 0.004, 1)
        for i in range(k): p0, p1 = [0.06 + (2 * HALF - 0.12) * j / k for j in (i, i + 1)]; A.pipe('tube', [(p0 + 0.35, B0 + 0.25, Z + 0.10), (p0 + 1.25, -0.35, Z + 0.10)], 0.022, tube, 8, 1)
        A.quad('cglass', [(0.05, B0 + 0.05, Z + 0.17), (2 * HALF - 0.05, B0 + 0.05, Z + 0.17), (2 * HALF - 0.05, -0.02, Z + 0.175), (0.05, -0.02, Z + 0.175)], K.glass('#d6e6e6', 0.0)); A.quad('aqua', [(a(DX[0]) - 0.5, B0 + 0.06, Z + 0.166), (a(DX[1]) + 1.0, B0 + 0.06, Z + 0.166), (a(DX[1]) + 1.0, -0.05, Z + 0.171), (a(DX[0]) - 0.5, -0.05, Z + 0.171)][::-1], aqua)
        x = a(DX[1]) + 0.55; S.letters(A, 'la', x - 0.62, Z + 0.22, 0.52, sea, 'mont_400', 0.07, 0.03, b=B0 + 0.02, res=4); S.letters(A, 'mar', x + 0.42, Z + 0.22, 0.52, sea, 'mont_700', 0.07, 0.02, b=B0 + 0.02, res=4); S.letters(A, 'cocina peruana', x + 0.1, Z + 0.065, 0.075, K.paint('#e6ecec', 0.5, name='lm_white'), 'mont_400', 0.006, 0.12, b=B0 - 0.052, res=2)
        # the box at right angles: turquoise, the name in white on both sides
        bx = a(DX[1]) + 0.42; A.box('box', bx - 0.07, B0 + 0.10, 2.72, bx + 0.07, B0 + 1.30, 3.24, metal, 0.004)
        for s_ in (-1, 1): Q = A.at(bx + s_ * 0.071, B0 + 0.70, 270 if s_ < 0 else 90, 2.98); Q.box('lit', -0.575, -0.004, -0.235, 0.575, 0.0, 0.235, K.glow('#2bb5bd', 2.6), 0.0); S.letters(Q, 'la', -0.30, -0.10, 0.20, K.glow('#ffffff', 4), 'mont_400', 0.006, 0.02, b=-0.005, res=3); S.letters(Q, 'mar', 0.14, -0.10, 0.20, K.glow('#ffffff', 4), 'mont_700', 0.006, 0.02, b=-0.005, res=3)
        for x0, x1, z0, z1 in ((a(DX[0]), a(DX[0]) + 0.05, 0, 2.44), (a(DX[1]) - 0.05, a(DX[1]), 0, 2.44), (a(DX[0]), a(DX[1]), 2.40, 2.52)): A.box('jamb', x0, 0.02, z0, x1, 0.17, z1, metal, 0.004)
        A.box('saddle', a(DX[0]), -0.02, -0.03, a(DX[1]), T, 0.012, K.paint('#9b9d9e', 0.4, 1.0, name='saddle'), 0.003)
    S.leaves(A, a(DX[0]) + 0.05, a(DX[1]) - 0.05, 2.40, 0.10, metal, metal, K.paint('#c4c6c8', 0.25, 1.0, name='lm_chrome'), True, 0.10, 0.24, 0.10, pull='bar', lock=1.02)
    pots = [q for q in ('plant_small_c', 'plant_rubber', 'plant_big') if D.have(q)]; S.props(K, *[(pots[0], -5.6 + i * 0.75, -T - 2.55 + 0.12 * ((i * 7) % 3), 40 * i, -0.16, 2.4) for i in range(5)]); S.finish(K)
