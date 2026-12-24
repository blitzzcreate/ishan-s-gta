# Crepes folded round an egg: a dark ceiling, black and light wood, three round griddles behind glass where one watches them being made, a narrow ledge with stools on the right
import math
import counters as C, dining as D, parts as P
from parts import At, own

W, DEEP, H = 5.4, 6.0, 3.1; x0, x1 = -2.6, 2.8
ROOM = dict(panes=[], air=(1.0, 0.8), w=5.6, d=DEEP, h=H, seed=59, outline=[[x0, 0], [x1, 0], [x1, DEEP], [x0, DEEP]], front=dict(glass=[-2.6, 2.6], sill=0.0, head=2.9, door=[-1.1, 1.1], hinge='l', leaves=0, wall=0.24))
LOOKS = [dict(id='crepe', metal='#17181a', lamps=0.65)]

def build(K):
    M = C.Stuff(K, floor=('concrete_floor', dict(tint='#b9b4ab')), ceil=('#26262a', 0.9), dark=('#232326', 0.75), ash=('wood_ash', dict(tint='#e6c390')), batter=('#e3b865', 0.55), egg=('#f3cf5e', 0.4), green=('#5f9440', 0.7), seed=('#1a1712', 0.6), shellegg=('#e2b48a', 0.6), tile=('tile_black', {}), white=('#efece4', 0.6))
    C.shell(K, K.outline, [0], M.floor, M.ceil, {None: M.dark, 2: [(2.02, M.tile), (H, M.dark)], 3: M.ash}, head=2.9)

    # ---- the counter: light boards, black stone; glass before the griddles
    Y = 2.6; C.counter(K, [[x0, Y], [1.42, Y]], M, ('boards', M.ash, 0.11), M.black, z=1.05, deep=0.74, end=M.ash); K.box('gate', 1.46, Y + 0.08, 0.12, x1, Y + 0.12, 0.95, M.ash, 0); K.block(1.42, Y + 0.04, x1, Y + 0.16, 1.0); A = At(K, 0, Y); C.guard(K, [[x0 + 0.02, Y], [0.02, Y]], M, 1.05, 1.52, out=0.05, every=0.87, post=M.black, lid=0.20)
    plate, on = C.hotplate(K, M), C.hotplate(K, M, M.batter); q = At(K, 0, Y, 180, 0.90)
    for a, n in ((-2.10, on), (-1.42, plate), (-0.74, on)):
        A.box('well', a - 0.27, 0.10, 1.051, a + 0.27, 0.66, 1.056, M.steel, 0); A.put(n, a, 0.38, 0.93, 180, solid=False)
    B = At(K, -2.10, Y + 0.38, 180, 0.93 + 0.1845); B.mesh('egg', [((0.13 + 0.022 * math.sin(3 * t)) * math.cos(t), (0.13 + 0.022 * math.sin(3 * t)) * math.sin(t), 0) for t in [math.tau * i / 26 for i in range(26)]], [tuple(range(26))], M.egg)
    for i in range(36): t, r = i * 2.4, 0.115 * math.sqrt((i + 0.5) / 36); u, v = r * math.cos(t), r * math.sin(t); m = M.green if i % 3 else M.seed; s = 0.006 if i % 3 else 0.0035; B.mesh('bit', [(u - s, v, 0), (u, v - s, 0.0028), (u + s, v, 0), (u, v + s, 0.0028)], [(0, 1, 2, 3)], m)
    # beside them: batter, eggs in a tray, sauces, herbs in steel
    [A.put(n, a, b, 1.05, h, solid=False) for n, a, b, h in (('jug_metal', -0.30, 0.54, 180), ('squeeze_row', -0.24, 0.22, 180), ('till_shop', 0.72, 0.46, 0), ('card_reader', 0.50, 0.16, 190), ('menu_stand', 0.24, 0.20, 180), ('napkin_dispenser', 1.14, 0.42, 180))]
    egg = own(K, 'me_egg', lambda Q: Q.turn('egg', [[0.0, 0.0], [0.013, 0.004], [0.0215, 0.018], [0.0195, 0.036], [0.011, 0.050], [0.0, 0.055]], 0, 0, 0, M.shellegg, 9)); K.box('tray', -2.38, Y + 0.745 + 0.42, 0.92, -1.92, Y + 0.745 + 0.88, 0.935, M.kraft, 0) if False else None; T = At(K, 0, DEEP)
    # ---- behind: a bench, shelves of light wood with jars, a black board as long as the wall and two screens over it
    C.bar(K, (x0, DEEP), (1.55, DEEP), M, front=M.steel, top=M.steel, fronts='plain', things=[('mixer', 0.45), ('containers', 1.05), ('griddle', 1.9), ('sink_hand', 2.75), ('stack_paper_cups', 3.3), ('stack_lids', 3.6), ('jar_beans', 3.9)]); T.box('eggs', -1.72, -0.42, 0.92, -1.36, -0.12, 0.93, M.kraft, 0); [T.put(egg, -1.69 + 0.06 * i, -0.39 + 0.06 * j, 0.93, 0, solid=False) for i in range(6) for j in range(5)]
    K.put('fridge_steel', 2.12, DEEP - 0.42, h=180); C.screens(K, (-2.45, DEEP), (-0.2, DEEP), 2.12, M, 2, w=1.05, h=0.60, gap=0.08); D.picture(K, 'board', 'board0', (0.02, DEEP), (2.55, DEEP), 2.14, 2.76, 0.02, frame=M.ash, wide=0.03, deep=0.025)
    D.plank(K, 'shelf', x0, DEEP - 0.22, 1.50, 1.40, DEEP, 1.53, M.ash, 0); C.rows(T, ['jar_beans', 'jar_cookies', 'bowl_stack', 'jar_beans', 'stack_paper_cups'], x0 + 0.1, 1.3, -0.11, 1.53, 10)
    # ---- the ledge with stools at the right wall, a drawing of a folded crepe over it in one line of light
    R = At(K, x1, 2.7, 270); R.box('ledge', 0.35, -0.36, 1.01, 2.35, 0, 1.05, M.ash, 0); [R.box('brace', a, -0.30, 0.86, a + 0.03, 0, 1.01, M.black, 0) for a in (0.5, 1.33, 2.16)]; R.block(0.35, -0.36, 2.35, 0, 1.05); K.mark('table', x1 - 0.18, 1.35, 1.05, id='bar', w=0.36, d=2.0); [D.seat(K, 'stool_metal', x1 - 0.36, y, 90, 'bar', 0.24, plate=0.17, sort='stool', at=(1.62, y)) for y in (0.70, 1.35, 2.0)]
    C.line(R, 'neon', C.smooth([(0.75, 1.72), (1.05, 2.18), (1.62, 2.36), (2.05, 2.12), (1.72, 1.82), (1.15, 1.62)], 6, True), 0.008, K.glow('#ffe7bd', 6), -0.02, True); C.line(R, 'neon', C.smooth([(1.05, 2.18), (1.32, 1.98), (1.72, 1.82)], 6), 0.006, K.glow('#ffe7bd', 6), -0.02)
    lamp = C.dome(K, 'me_dome', M.black, M.brass, 0.14, 0.15); [C.drop(K, lamp, a, Y + 0.38, 2.02, lm=460, k=3300) for a in (-2.10, -1.42, -0.74, 0.72)]; [C.drop(K, lamp, x1 - 0.3, y, 2.02, lm=360, k=3300) for y in (0.9, 1.8)]
    C.cans(K, C.grid(-2.5, 2.7, 0.2, 2.4, 3, 2) + C.grid(-2.4, 2.4, 3.6, 5.4, 3, 1), lm=1100, k=3300); C.small(K, -2.4, 2.4, 0.3, 5.6, 1); C.gain(K, 1.7); C.hall(K, -2.5, 2.5)
    C.serve(K, (0.66, Y - 0.62, 0), (0.98, Y + 0.17), (0.72, Y + 1.12, 180), [(-1.42, Y + 1.12, 180, 'cook')], (-0.16, Y - 0.66, 90, 3), [[(2.1, 3.1), (2.1, 4.2), (0.72, Y + 1.15), (-1.42, Y + 1.15), (-2.2, Y + 1.2)]], [[(0, 0), (0.1, 1.0), (0.66, 1.9)], [(0.1, 1.0), (1.6, 1.35)], [(0.1, 1.0), (-1.7, 1.7)]]); K.mark('idle', -1.9, 1.85, h=0, role='look', n=2)
    K.cam('a', (0.6, -2.4, 1.62), (-0.3, 3.4, 1.4), 22); K.cam('b', (0.9, 0.9, 1.62), (-1.5, 3.2, 1.05), 22)
