# What the stores for the home and for sweets in the mall (m_pottery_barn, m_laderach, ...) have in common beside stores.py (true outline, bays of shelves, desk) and parts.py: boards and table tops that only say how much room there is
# on them (the goods are put there by the page: src/js/87_stocked_home.js), cases of glass, columns, beams, and big things that several of them sell or stand on. A is always a place (parts.At): a to the right as one looks at its front, b away from whoever looks, c up.
import math
from mathutils import Matrix, Vector
import dining as D, parts as P, stores as S
from parts import At
D2R, TAU = math.pi / 180, math.tau


# ----------------------------------------------------------------------------- the store
def store(id, deep=None, h=None, seed=1, gate=None, door=(-1.5, 1.5)):      # -> its true shape as stores.py reads it out of the plan of the mall, and ROOM for the kit. door: from where to where the way in goes, from the middle of the front. gate: a store at a corner may have it on another side than its main front: (which side of the outline, how far its middle is from the left end as seen from the hall, how wide)
    s = S.store(id, deep); f = s['front']; f['door'] = list(door)
    if gate:
        i, at, w = gate; a, b = s['P'][i], s['P'][(i + 1) % len(s['P'])]; l = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); post = lambda q: [round(a[0] + u[0] * q, 3), round(a[1] + u[1] * q, 3)]; f['gate'] = dict(a=post(at - w / 2), b=post(at + w / 2))
    s['gate'] = f.get('gate') or dict(a=[f['door'][0], 0], b=[f['door'][1], 0]); return s, dict(w=s['w'], d=s['d'], h=h or s['h'], front=f, panes=[], air=(1.0, 0.8), outline=s['P'], seed=seed)      # (panes=[]: a store in a hall has no daylight, and one set of light is enough; air: how far apart its points in the air may be)


def shell(K, s, floor, wall, ceil, skirt=None, skirt_h=0.12, brow=None, **more):      # floor, walls and ceiling, and what of the front is the room's: the wall over the panes and the two ends beside them
    S.shell(K, s['P'], floor, wall, ceil, s['closed'], skirt=skirt, skirt_h=skirt_h, **more); mat = brow or (wall.get('all') if isinstance(wall, dict) else wall); n, H = len(s['P']), K.h; x0, x1 = s['front']['glass']
    for i in s['opened']:
        a, b = s['P'][i], s['P'][(i + 1) % n]; l = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); up = lambda u0, u1, z0, z1, k: u1 - u0 > 0.02 and D.sheet(K, 'brow%d%s' % (i, k), [[u0, z0], [u1, z0], [u1, z1], [u0, z1]], [], lambda u, v: (a[0] + d[0] * u, a[1] + d[1] * u, v), mat, (-d[1], d[0], 0)); up(-0.012, l + 0.012, s['front']['head'], H, 't')
        if i == 0: up(-0.012, x0 - a[0], 0, s['front']['head'], 'l'); up(x1 - a[0], l + 0.012, 0, s['front']['head'], 'r')
        # and the light of the hall that comes in there: about 70 lumens for each square meter of glass
        u0, u1 = (max(0, x0 - a[0]), min(l, x1 - a[0])) if i == 0 else (0, l); c, e = (u0 + u1) / 2, min(2.8, s['front']['head'] - 0.1); m = (a[0] + d[0] * c, a[1] + d[1] * c); K.lamp('panel', m[0] + d[1] * 0.02, m[1] - d[0] * 0.02, 0.08 + e / 2, lm=70 * (u1 - u0) * e, k=3800, w=(u1 - u0) * 0.97, d=e, aim=(m[0] - d[1], m[1] + d[0], 0.08 + e / 2))


def side(K, s, i):      # one side of the outline as a place: its middle, a to the right as one looks at that wall from inside -> the place, how long it is
    a, b = s['P'][i], s['P'][(i + 1) % len(s['P'])]; l = math.hypot(b[0] - a[0], b[1] - a[1]); n = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); return At(K, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(n[0], n[1])) % 360), l


def egg(A, name, c, r, mat, n=22, m=11, lean=0.0, out=0.0):      # an egg: its middle, its three half widths; lean: its top toward -y, out: its top toward +x, in degrees
    a, o = math.radians(lean), math.radians(out); V, F = [], []
    for j in range(m + 1):
        for i in range(n): t, u = TAU * i / n, math.pi * j / m; x, y, z = r[0] * math.sin(u) * math.cos(t), r[1] * math.sin(u) * math.sin(t), -r[2] * math.cos(u); y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a); x, z = x * math.cos(o) + z * math.sin(o), z * math.cos(o) - x * math.sin(o); V.append((c[0] + x, c[1] + y, c[2] + z))
    for j in range(m):
        for i in range(n): k = (i + 1) % n; q = [j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i]; F.append(tuple(q[1:] if j == 0 else q[:3] if j == m - 1 else q))
    A.mesh(name, V, F, mat, smooth=True, sharp=180)


def back_door(A, f, a, mat, frame, w=0.88, z1=2.1, sign=True):      # the door to the rooms behind, in a wall without a hole: its leaf stands a hair before the wall, the frame hides the edge; over it the lit word
    P.door(A, a - w / 2, a + w / 2, z1, mat, f['steel'], b=-0.036, closer=False); P.casing(A, a - w / 2, a + w / 2, z1, frame); sign and P.exit_sign(A, f, a, z1 + 0.36)


# ----------------------------------------------------------------------------- goods
def goods(A, id, a0, a1, b, c, deep, up, lot=None, shade=0.6, tone='#9a8f80'):      # a board from a0 to a1, its front edge at b, its top at c: so much room there is on it for what the page puts down. lot: the only sort of thing that belongs there. shade: how much of its height the goods will fill: a plain box of that size throws their shade and stays out of the pack
    A.mark('goods', (a0 + a1) / 2, b, c, 0, id=id, sort='shelf', w=round(a1 - a0, 3), deep=round(deep, 3), up=round(up, 3), **(dict(lot=lot) if lot else {}))
    if shade and deep > 0.12: o = A.box('shade', a0 + 0.04, b + 0.05, c + 0.002, a1 - 0.04, b + deep - 0.02, c + max(0.03, min(0.30, up * shade)), A.K.paint(tone, 0.8), 0); o['shade'] = 1


def rack(A, id, a, b, c, w, sort='shelf', mid=None): A.mark('rack', a, b, c, 0, id=id, sort=sort, w=round(w, 2), **(dict(mid=A.xy(*mid)) if mid else {}))      # where one stands to take something; the page fills in what there is


def bays(A, name, a0, n, w, zs, h, id, deep=0.36, side=0.04, sort='shelf', lots=None, skip=(), front=0.02):      # n bays of shelves that stores.bay has made under that name, side by side along a wall from a0 on. lots(i, j): the lot of board j in bay i
    for i in range(n):
        if i in skip: continue
        a, k = a0 + (i + 0.5) * w, '%s%d' % (id, i); A.put(name, a, 0, 0); rack(A, k, a, -deep - 0.02, 1.2, w, sort)
        for j, z in enumerate(zs): goods(A, k, a - w / 2 + side, a + w / 2 - side, front - deep, z, deep - front - 0.02, (zs[j + 1] - 0.04 if j + 1 < len(zs) else h - 0.06) - z, lots(i, j) if lots else None)


def top(A, id, w, d, c, up=0.45, lot=None, edge=0.05, both=False, off=0.0):      # a table whose middle is at A: goods all over it. both: one can stand on its other side as well
    goods(A, id + 'f', -w / 2 + edge, w / 2 - edge, -d / 2 + edge, c, (d / 2 if both else d) - (edge if both else 2 * edge), up, lot); rack(A, id + 'f', off, -d / 2 - 0.02, c, min(1.5, w), 'table', (0, 0))
    if both: B = A.at(0, 0, 0); goods(B, id + 'b', -w / 2 + edge, w / 2 - edge, -d / 2 + edge, c, d / 2 - edge, up, lot); rack(B, id + 'b', off, -d / 2 - 0.02, c, min(1.5, w), 'table', (0, 0))


def case(K, name, w, metal, line=None, deep=0.60, high=0.36, lean=0.03, shelf=None, back=True):      # a lid of glass on a counter, w long, its front pane leaning back a little, a glowing line under its edge; its origin: the middle of its front edge on the counter. shelf: a board of glass so high above the counter
    clear = K.glass('#f7fbfa')
    def f(A):
        a = w / 2; A.quad('pane', [(-a, 0, 0), (a, 0, 0), (a, lean, high), (-a, lean, high)], clear); A.quad('lid', [(-a, lean, high + 0.004), (a, lean, high + 0.004), (a, deep, high + 0.004), (-a, deep, high + 0.004)], clear); [A.quad('end', [(x, 0, 0), (x, deep, 0), (x, deep, high), (x, lean, high)], clear) for x in (-a, a)]
        A.box('edge', -a, lean - 0.008, high - 0.004, a, lean + 0.006, high + 0.010, metal, 0.002); A.box('foot', -a, -0.004, 0, a, 0.006, 0.012, metal, 0.001); line and A.box('line', -a + 0.01, lean + 0.008, high - 0.006, a - 0.01, lean + 0.022, high, line, 0)
        if shelf: A.box('glass', -a + 0.01, 0.06, shelf - 0.008, a - 0.01, deep - 0.04, shelf, K.glass('#e6f2ee'), 0)
    return P.own(K, name, f)


# ----------------------------------------------------------------------------- what carries the ceiling
CAPITAL = [[0, 0], [0.012, 0], [0.012, 0.03], [0.022, 0.04], [0.026, 0.08], [0.060, 0.14], [0.072, 0.15], [0.072, 0.19], [0, 0.19]]
PLINTH = [[0, 0], [0.030, 0], [0.030, 0.17], [0.018, 0.20], [0, 0.21]]
def column(K, x, y, w, z1, mat, d=None, cap=True, panel=True, solid=True):      # a square column with a foot, a capital and a sunk panel on each of its sides
    d = d or w; A = At(K, x, y); a, b = w / 2, d / 2; ring = [(-a, -b), (a, -b), (a, b), (-a, b)]; A.box('column', -a, -b, 0, a, b, z1, mat, 0.004, caps=(0, 0)); K.sweep('foot', [(x + p, y + q) for p, q in ring[::-1]], PLINTH, mat, closed=True)
    if cap: o = K.sweep('capital', [(x + p, y + q) for p, q in ring[::-1]], [[u, v + z1 - 0.19] for u, v in CAPITAL], mat, closed=True)
    if panel:
        for h, e, t in ((180, a, b), (0, a, b), (90, b, a), (270, b, a)): B = A.at(0, 0, h); [B.box('strip', p, -t - 0.012, q, r_, -t, s_, mat, 0.003) for p, q, r_, s_ in ((-e + 0.05, 0.34, -e + 0.075, z1 - 0.32), (e - 0.075, 0.34, e - 0.05, z1 - 0.32), (-e + 0.075, 0.34, e - 0.075, 0.365), (-e + 0.075, z1 - 0.345, e - 0.075, z1 - 0.32))]
    solid and K.block(x - a, y - b, x + a, y + b, z1)


def crown(A, a0, a1, h, mat, k=1.0): P.along(A, 'crown', a0, a1, h - 0.17 * k, [[0, 0], [0, 0.015 * k], [0.03 * k, 0.022 * k], [0.10 * k, 0.065 * k], [0.13 * k, 0.09 * k], [0.17 * k, 0.09 * k]], mat)      # where a wall meets the ceiling
def cornice(A, a0, a1, z, deep, mat, high=0.13): P.along(A, 'cornice', a0, a1, z, [[0, 0], [0, deep], [high * 0.22, deep + 0.035], [high * 0.75, deep + 0.065], [high, deep + 0.065], [high, 0]], mat)      # on top of a wall of shelves


def field(K, x0, y0, x1, y1, z, mat, beams=(), wood=None, deep=0.24, wide=0.18, name='field'):      # a field of the ceiling in another material, with beams under it: [('x' or 'y', where), ...]
    P.sheet(K, name, x0, y0, x1, y1, z, mat, False)
    for k, q in beams: P.beam(K, *((x0, q - wide / 2, x1, q + wide / 2) if k == 'x' else (q - wide / 2, y0, q + wide / 2, y1)), z - deep, z + 0.01, wood or mat)


def heads(K, rows, z, mat, lens, aim, lm=900, k=3000, deg=48, every=1.6, top=None, show=1):      # lamp tracks: rows: [(x0, y0, x1, y1), ...]; aim(x, y): the place a lamp at x, y looks at; show: 2: a head to be seen at every second lamp only (many small lights cost nothing, their heads do)
    for x0, y0, x1, y1 in rows:
        l = math.hypot(x1 - x0, y1 - y0); n = max(2, round(l / every)); at = [((i + 0.5) / n, x0 + (x1 - x0) * (i + 0.5) / n, y0 + (y1 - y0) * (i + 0.5) / n) for i in range(n)]; P.track(K, (x0, y0), (x1, y1), z, [(u, aim(x, y)) for u, x, y in at[::show]], mat, lens, lm=lm, k=k, deg=deg, top=top)
        [K.lamp('spot', x, y, z - 0.13, lm=lm, k=k, deg=deg, soft=0.5, r=0.025, aim=tuple(aim(x, y))) for i, (u, x, y) in enumerate(at) if i % show]


def cans(K, pts, z, lm=900, k=3100, deg=76, lens=None):      # flat lamps in the ceiling: a rim, a glowing disc, and their light
    rim, disc = K.paint('#f4f2ec', 0.5), lens or K.glow('#fff1dc', 9.0); P.own(K, 'can_flat', lambda A: (A.turn('rim', [[0.046, -0.002], [0.060, -0.006], [0.064, 0.0]], 0, 0, 0, rim, 14), A.turn('inside', [[0.0, -0.0015], [0.046, -0.0015]], 0, 0, 0, disc, 12))); [(K.put('can_flat', x, y, z, solid=False), K.lamp('spot', x, y, z - 0.02, lm=lm, k=k, deg=deg, soft=0.8, r=0.04)) for x, y in pts]


# ----------------------------------------------------------------------------- big things
def chest(K, name, w, d, h, rows, cols, wood, metal, top=None):      # drawers in a body with a foot and a top that stands out a little: a nightstand, a dresser, a sideboard, by its size. Its back at 0
    def f(A):
        a = w / 2; A.box('body', -a, -d, 0.09, a, 0, h - 0.028, wood, 0.004); A.box('foot', -a + 0.02, -d + 0.025, 0, a - 0.02, 0, 0.09, wood, 0.003, 0); A.box('top', -a - 0.018, -d - 0.020, h - 0.028, a + 0.018, 0, h, top or wood, 0.005, 0); u, v = (w - 0.05) / cols, (h - 0.028 - 0.12) / rows
        for i in range(cols):
            for j in range(rows): x0, z0 = -a + 0.025 + u * i, 0.105 + v * j; A.box('drawer', x0 + 0.008, -d - 0.014, z0 + 0.008, x0 + u - 0.008, -d, z0 + v - 0.008, wood, 0.004, 0); [A.turn('knob', [[0.006, 0.0], [0.006, 0.010], [0.014, 0.018], [0.0, 0.026]], x, -d - 0.013, z0 + v / 2, metal, 8, 1) for x in ((x0 + u * 0.25, x0 + u * 0.75) if u > 0.5 else (x0 + u / 2,))]
    return P.own(K, name, f, solid=[[-w / 2, -d - 0.02, w / 2, 0, h]])


def bed(K, name, w, base, cloth, sheet, head=None, head_h=1.12, z=0.52, l=2.03, legs=None, band=None, pillows=None, flat=False, fold=None):      # a bed as stores show it, its middle at 0, its head at the back: a base, a mattress, pillows; head: what its headboard is made of; band: the side of the mattress; fold: a blanket across its foot
    def f(A):
        a, b = w / 2, l / 2; z0 = 0.13 if legs else 0.03
        if legs: [A.turn('leg', [[0.018, 0.0], [0.026, z0 + 0.01]], x, y, 0, legs, 8) for x in (-a + 0.10, a - 0.10) for y in (-b + 0.10, b - 0.10)]
        A.box('base', -a, -b, z0, a, b, z - 0.22, base, 0.012); P.pillow(A, 'mattress', -a + 0.008, -b + 0.008, z - 0.22, a - 0.008, b - 0.008, z, sheet, 0.045, (0, 0, 0.010), (3, 3, 1))
        if band: A.box('band', -a - 0.001, -b - 0.001, z - 0.135, a + 0.001, b + 0.001, z - 0.075, band, 0.006)
        if head: P.pillow(A, 'head', -a - 0.03, b, z0 + 0.12, a + 0.03, b + 0.075, head_h, head, 0.022, (0, 0.012, 0), (3, 1, 2)) if not flat else A.box('head', -a - 0.03, b, z0 + 0.12, a + 0.03, b + 0.045, head_h, head, 0.008)
        for i, x in enumerate((-a / 2 + 0.02, a / 2 - 0.02)): q = A.at(x, b - 0.27, 180, z + 0.004); P.pillow(q, 'pillow', -0.33, -0.21, 0, 0.33, 0.21, 0.13, pillows or cloth, 0.055, (0, 0, 0.028), (4, 3, 1))
        if fold: P.pillow(A, 'fold', -a - 0.012, -b + 0.14, z - 0.20, a + 0.012, -b + 0.66, z + 0.014, fold, 0.02, (0, 0, 0.004), (1, 1, 1))
    return P.own(K, name, f, solid=[[-w / 2 - 0.03, -l / 2, w / 2 + 0.03, l / 2 + 0.08, z]])


def lie(K, name, x, y, h, w, z=0.52, l=2.03, gap=0.42, by='l', id=None):      # a bed put down, h: the way its foot looks; and where one sits down on its edge to try it
    K.put(name, x, y, h=h); A = At(K, x, y, h); s_ = -1 if by == 'l' else 1; A.mark('seat', s_ * (w / 2 - 0.20), -0.25, z, 270 if by == 'l' else 90, sort='sofa', role='try', at=[s_ * (w / 2 + gap), -0.25], **(dict(id=id) if id else {}))


def tube(K, x0, y0, x1, y1, z, r, mat, h, every=3.0):      # a round duct under the ceiling, hung on thin rods, a joint wherever it hangs
    T = At(K); l = math.hypot(x1 - x0, y1 - y0); n = max(1, round(l / every)); T.pipe('duct', [(x0, y0, z), (x1, y1, z)], r, mat, 16, 1)
    for i in range(n + 1): u = min(0.98, max(0.02, i / n)); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; dx, dy = (x1 - x0) / l * 0.03, (y1 - y0) / l * 0.03; T.pipe('joint', [(x - dx, y - dy, z), (x + dx, y + dy, z)], r + 0.008, mat, 16, 1); T.pipe('rod', [(x, y, z + r), (x, y, h)], 0.004, mat, 4, 1)


def light_over(K, prop, x, y, h, drop=0.0, lm=700, k=2800, up=0.62, cord=None, s=1.0, deg=130):      # a hanging lamp (their origin is the ceiling, 0.9 m over the lower rim), let down by `drop` on a cord, and its light
    if drop: At(K, x, y).pipe('cord', [(0, 0, h - drop - 0.01), (0, 0, h)], 0.004, cord or K.paint('#2a2724', 0.6), 5, 1)
    K.put(prop, x, y, h - drop, s=s, solid=False); K.lamp('spot', x, y, h - drop - up, lm=lm, k=k, deg=deg, soft=0.9, r=0.07); K.lamp('bulb', x, y, h - drop - up + 0.16, lm=lm * 0.25, k=k, r=0.08)


def ways(K, *lines, staff=None): [K.mark('way', 0, 0, pts=[[round(a, 2), round(b, 2)] for a, b in p]) for p in lines]; staff and K.mark('way', 0, 0, pts=[[round(a, 2), round(b, 2)] for a, b in staff], staff=1)
def about(K, *spots, role='stand'): [K.mark('idle', x, y, 0, h, role=role) for x, y, h in spots]
def queue(K, x, y, h, n=2, gap=0.85): f = D.fwd(h); [K.mark('idle', x - f[0] * gap * (i + 1), y - f[1] * gap * (i + 1), 0, h, role='queue', n=i + 1) for i in range(n)]
