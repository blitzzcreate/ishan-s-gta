# What the food places of the mall have in common (rooms/m_*.py): a shell that is open to the hall, counters that follow a way on the plan, glass over them, cases, screens, back bars with their machines, trays, boxes, ropes, lamps in the ceiling.
# A store's own file says only what is its own: its outline, its surfaces, where things stand. Ways on the plan run from left to right as the customer stands before them, so what is behind the counter lies to their left.
import math, random
from mathutils import Vector
import parts as P, dining as D, xkit as X
from parts import At, own, TAU, D2R


class Stuff:      # the surfaces of a store under short names, made when they are first asked for. A store adds its own or puts others in their place: Stuff(K, front=('wood_walnut', dict(tint='#...')))
    PLAIN = dict(white=('#f4f2ec', 0.5), snow=('#fbfaf6', 0.35), black=('#17181a', 0.42), ink=('#0d0e10', 0.25), gray=('#8d8f90', 0.55), quartz=('#efece6', 0.2), slab=('#7e7f7e', 0.3), toe=('#2a2b2c', 0.6), kraft=('#b98f5f', 0.85), paper=('#f3efe4', 0.8), chrome=('#c9ccce', 0.2), rope=('#a88a5c', 0.95), belt=('#16171a', 0.8))
    LIB = dict(steel='steel_brushed', iron='steel_black', brass='brass', oak='wood_oak', ash='wood_ash', walnut='wood_walnut', tile='tile_subway', small='tile_glazed', stone='terrazzo', marble='marble_white', concrete='concrete_floor')
    def __init__(s, K, **more): s.K, s.more, s.kept = K, more, {}
    def __getattr__(s, n):
        if n.startswith('_'): raise AttributeError(n)
        if n not in s.kept:
            q = s.more.get(n) or (n in s.PLAIN and s.PLAIN[n]) or (n in s.LIB and (s.LIB[n], {})) or None; K = s.K
            if n == 'glass': m = K.glass('#f4f9f8', 0.01)
            elif n == 'lit': m = K.glow(s.more.get('lit', '#fff1dc'), 7)
            elif q is None: raise KeyError('no surface "%s"' % n)
            elif isinstance(q, tuple) and isinstance(q[0], str) and q[0].startswith('#'): m = K.paint(q[0], *(q[1:2] or (0.5,)), *(q[2:3] or (0.0,)), coat=0.3 if len(q) > 1 and q[1] < 0.3 and not (len(q) > 2 and q[2]) else 0.0)
            elif isinstance(q, tuple): m = K.mat(q[0], **(q[1] if len(q) > 1 else {}))
            else: m = q
            s.kept[n] = m
        return s.kept[n]


def run(K, p, q, z=0.0, col='shell'): return At(K, p[0], p[1], 180 - math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), z, col)      # a place at p whose x runs toward q
def far(p, q): return math.hypot(q[0] - p[0], q[1] - p[1])
def legs(path): return [(tuple(a), tuple(b)) for a, b in zip(path, path[1:]) if far(a, b) > 0.02]
def pt(p, q, a, b=0.0): l = far(p, q); u = ((q[0] - p[0]) / l, (q[1] - p[1]) / l); return (round(p[0] + u[0] * a - u[1] * b, 3), round(p[1] + u[1] * a + u[0] * b, 3))      # the point a along the way from p to q and b behind it
def faces(p, q): return round(math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0])) % 360, 1)      # which way one looks who stands before that way
def aside(path, by): return [[x + nx * by, y + ny * by] for x, y, nx, ny, _ in X.way(path)]      # the same way so far to its left


# ----------------------------------------------------------------------------- the shell
def shell(K, out, open_, floor, ceil, wall, head=3.2, skirt=None, solid=True):
    # out: the outline, counterclockwise from the left end of the front line. open_: which of its sides look into the hall (their numbers); a header hangs there from the ceiling down to head. wall: a surface, or [(up to what height, surface), ...] from below up; or {number of the side: that}, None for the rest
    n, h = len(out), K.h; D.sheet(K, 'floor', out, [], lambda u, v: (u, v, 0.0), floor, (0, 0, 1)); D.sheet(K, 'ceil', out, [], lambda u, v: (u, v, h), ceil, (0, 0, -1)); lines = []
    for i in range(n):
        a, b = out[i], out[(i + 1) % n]; w = wall.get(i, wall.get(None)) if isinstance(wall, dict) else wall; w = w if isinstance(w, list) else [(h, w)]; z = head if i in open_ else 0.0
        for top, m in w:
            if top > z + 1e-3: K.add('wall', [(*b, z), (*a, z), (*a, min(top, h)), (*b, min(top, h))], [(0, 1, 2, 3)], m); z = top
        if i in open_: continue
        if lines and lines[-1][-1] == tuple(a): lines[-1].append(tuple(b))
        else: lines.append([tuple(a), tuple(b)])
        if skirt: A = run(K, b, a); A.box('skirt', 0, -0.012, 0, far(a, b), 0, 0.09, skirt, 0, 0)
    if len(lines) > 1 and lines[-1][-1] == lines[0][0]: lines[0] = lines.pop() + lines[0][1:]
    if solid: [K.wall(l) for l in lines]

def rolled(K, x0, y0, x1, y1, z, nx, ny, bar, pane=None, w=0.045, h=0.07, rise=0.0):      # a flat grid of steel under the ceiling, like a garage door that has been rolled up: nx by ny fields, panes in them. rise: how much higher its far side hangs
    A = At(K); q = lambda y: z + rise * (y - y0) / max(1e-6, y1 - y0)
    for i in range(nx + 1): x = x0 + (x1 - x0 - w) * i / nx; A.mesh('grid', [(x + dx, y, q(y) + dz) for y in (y0, y1) for dx, dz in ((0, 0), (w, 0), (w, h), (0, h))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)], bar)
    for j in range(ny + 1): y = y0 + (y1 - y0 - w) * j / ny; A.box('grid', x0, y, q(y) + 0.008, x1, y + w, q(y) + h - 0.004, bar, 0)
    if pane: A.quad('panes', [(x0, y1, q(y1) + h * 0.7), (x1, y1, q(y1) + h * 0.7), (x1, y0, q(y0) + h * 0.7), (x0, y0, q(y0) + h * 0.7)], pane)

def patch(K, name, pts, z, mat): return D.sheet(K, name, pts, [], lambda u, v: (u, v, z), mat, (0, 0, 1))      # another surface laid on the floor
def box_on(K, a, b, z0, z1, mat, deep=0.05, e=0.003, grain=None, out=0.0, name='panel'): A = run(K, a, b); return A.box(name, 0, -deep - out, z0, far(a, b), -out, z1, mat, e, grain)      # a board on a wall, from a to b as one looks at it


# ----------------------------------------------------------------------------- counters
def face(A, l, z0, z1, how, b=0.0):      # the front of a counter, l long: a surface; or ('slats', wood, what is behind, how wide, gap), ('panels', wood of the frame, what is in it, how many), ('boards', wood)
    if not isinstance(how, tuple): return A.face('front', 0, z0, l, z1, b, how)
    k = how[0]
    if k == 'slats': return slats(A, 0, l, z0, z1, how[1], how[2], *(how[3:5] or (0.04, 0.02)), b=b)
    if k == 'round': return P.tambour(A, 0, l, z0, z1, how[1], how[2] if len(how) > 2 else 0.03, b)
    if k == 'boards': return P.beads(A, 0, l, z0, z1, how[1], how[2] if len(how) > 2 else 0.12, b)
    if k == 'herring': return herring(A, 0, l, z0, z1, how[1], how[2], *(how[3:5] or (0.20, 0.0667)), b=b)      # (tiles laid in a zigzag, dark joints)
    if k == 'laid': return shiplap(A, 0, l, z0, z1, how[1], how[2] if len(how) > 2 else 0.14, b)      # (boards that lie)
    n = how[3] if len(how) > 3 else max(1, round(l / 0.9)); r = how[4] if len(how) > 4 else 0.07; A.face('front', 0, z0, l, z1, b, how[2])
    for q in ((0, z0, l, z0 + r), (0, z1 - r, l, z1)): A.box('rail', q[0], b - 0.018, q[1], q[2], b - 0.001, q[3], how[1], 0, 0)
    for i in range(n + 1): x = (l - r) * i / n; A.box('stile', x, b - 0.018, z0 + r, x + r, b - 0.001, z1 - r, how[1], 0, 2)


def counter(K, path, M, front, top, z=1.05, deep=0.66, lip=0.03, thick=0.04, toe=0.10, r=0.0, ends=True, inner=None, toe_mat=None, solid=True, end=None, band=()):      # along a way; front: see face, or one for each leg. -> the way of its front, for what stands on it
    W = X.way(path, r, n=5); A = At(K); L = legs([[w[0], w[1]] for w in W]); z1 = z - thick; fs = front if isinstance(front, list) else [front] * len(L); toe_mat = toe_mat or M.toe
    if r and not isinstance(front, (list, tuple)): X.along(A, 'front', W, [[0, z1], [0, toe]], front)      # (round a corner in one piece)
    else:
        for (p, q), f in zip(L, fs): face(run(K, p, q), far(p, q), toe, z1, f)
    X.along(A, 'toe', W, [[0.07, toe], [0.07, 0]], toe_mat); X.along(A, 'inner', W, [[deep, 0], [deep, z1]], inner or M.white)
    for b0, b1, m in band: X.along(A, 'band', W, [[-0.001, b1], [-0.005, b1 - 0.004], [-0.005, b0 + 0.004], [-0.001, b0]], m)      # (a line of another color round it)
    o, i = [[w[0] - w[2] * lip, w[1] - w[3] * lip] for w in W], [[w[0] + w[2] * (deep + 0.01), w[1] + w[3] * (deep + 0.01)] for w in W]
    X.slab(A, 'top', 0, 0, 0, z1, z, top, P=[Vector(p) for p in o + i[::-1]])
    if ends:
        for k, (p, q, s) in enumerate((((W[0][0], W[0][1]), (W[0][0] + W[0][2] * deep, W[0][1] + W[0][3] * deep), -1), ((W[-1][0], W[-1][1]), (W[-1][0] + W[-1][2] * deep, W[-1][1] + W[-1][3] * deep), 1))):
            f = end or fs[0 if k == 0 else -1]; f = f[1] if isinstance(f, tuple) else f; m = (p[0] + (q[0] - p[0]) * 0.07 / deep, p[1] + (q[1] - p[1]) * 0.07 / deep); K.add('end', [(*c, z) for z, u in ((toe, p), (z1, p)) for c in ((u, q) if s > 0 else (q, u))] + [(*c, z) for z in (0, toe) for c in ((m, q) if s > 0 else (q, m))], [(0, 1, 3, 2), (4, 5, 7, 6)], f)
    if solid:
        for p, q in legs(path): run(K, p, q).block(0, -lip, far(p, q), deep, z)
    return W


def line_of_light(K, path, M, o, z, lm=220, k=2800, up=False, w=0.012, show=True):      # a glowing strip along a way, o behind it: so many lumens a meter, down (or up)
    for p, q in legs(path):
        A = run(K, p, q); l = far(p, q); show and A.box('led', 0, o, z, l, o + w, z + 0.008, M.lit, 0); A.lamp('panel', l / 2, o, z + (0.02 if up else -0.012), lm=lm * l, k=k, w=l * 0.96, d=0.02, aim=(l / 2, o - 0.12, z + (1 if up else -1)))

def guard(K, path, M, z0, z1, out=0.05, every=1.25, post=None, frost=0.0, lid=0.0, tint=None):      # glass between the food and the people: panes with thin posts, along a way (out: so far behind the front of the counter). frost: how high from its foot it is frosted; lid: a sheet of glass lying on it, so deep
    post = post or M.steel
    for p, q in legs(aside(path, out)):
        A = run(K, p, q); l = far(p, q); n = max(1, round(l / every)); g = tint or M.glass
        A.face('pane', 0.004, z0 + 0.004, l - 0.004, z1, 0, g); A.box('rail', 0, -0.008, z0, l, 0.008, z0 + 0.012, post, 0, 0)
        if frost: A.face('frost', 0.004, z0 + 0.012, l - 0.004, z0 + frost, 0.004, K.paint('#e4eae9', 0.75))
        if lid: A.quad('lid', [(0, -0.01, z1), (l, -0.01, z1), (l, lid, z1), (0, lid, z1)], g)
        for i in range(n + 1): x = min(max(l * i / n, 0.011), l - 0.011); A.box('post', x - 0.009, 0.004, z0, x + 0.009, 0.026, z1 - (0 if not lid else 0.004), post, 0, 2, caps=(0, 1))


def case(K, p, q, M, z0=0.42, z1=1.30, deep=0.80, shelves=(0.72, 0.98), body=None, kind='round', back=True, light=3000):
    # a case with glass on the floor, from p to q: a dark body, a pane that bends over (round) or stands (square), glass shelves, a line of light. -> (its place, how long, [(height, depth of the middle, how deep), ...]: where things can lie)
    A = run(K, p, q); l = far(p, q); body = body or M.black; e = 0.02
    A.box('base', 0, 0.02, 0.09, l, deep, z0, body, 0); A.box('toe', 0.02, 0.07, 0, l - 0.02, deep, 0.09, M.toe, 0); A.box('back', 0, deep - 0.03, z0, l, deep, z1, body, 0); A.box('lid', 0, deep * 0.42 if kind == 'round' else 0.02, z1 - 0.03, l, deep, z1, body, 0, 0)
    if kind == 'round': c = [(0.02, z0), (0.012, z0 + (z1 - z0) * 0.45), (0.035, z0 + (z1 - z0) * 0.68), (0.10, z0 + (z1 - z0) * 0.86), (0.20, z1 - 0.035), (deep * 0.44, z1 - 0.012)]
    else: c = [(0.02, z0), (0.02, z1 - 0.015)]
    n = len(c); A.mesh('pane', [(x, b, z) for x in (0.012, l - 0.012) for b, z in c], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], M.glass, smooth=True, sharp=60)
    for x in (0.006, l - 0.006): A.mesh('cheek', [(x, b, z) for b, z in c + [(deep - 0.03, z1 - 0.012), (deep - 0.03, z0)]], [tuple(range(n + 2)) if x > l / 2 else tuple(range(n + 2))[::-1]], M.glass); A.box('edge', x - 0.006, 0.014, z0, x + 0.006, 0.03, z0 + (z1 - z0) * (0.45 if kind == 'round' else 1), body, 0, 2)
    A.box('floor', 0.012, 0.03, z0, l - 0.012, deep - 0.03, z0 + 0.012, M.snow, 0)
    lay = [(z0 + 0.012, 0.36 * deep + 0.02, deep - 0.16)]
    for k, z in enumerate(shelves): d0 = 0.10 + 0.07 * k + (0.03 if z > z0 + (z1 - z0) * 0.6 and kind == 'round' else 0); A.box('shelf', 0.014, d0, z - 0.006, l - 0.014, deep - 0.05, z, M.glass, 0); A.box('strip', 0.014, d0 - 0.002, z - 0.007, l - 0.014, d0 + 0.004, z + 0.001, M.chrome, 0); lay.append((z, (d0 + deep - 0.05) / 2, deep - 0.08 - d0))
    A.box('led', 0.03, deep * 0.44, z1 - 0.036, l - 0.03, deep * 0.44 + 0.02, z1 - 0.03, M.lit, 0); A.lamp('panel', l / 2, deep * 0.45, z1 - 0.045, lm=560 * l, k=light, w=l - 0.1, d=0.03, aim=(l / 2, deep * 0.35, z0)); A.block(0, 0, l, deep, z1); return A, l, lay


def rows(A, what, a0, a1, b, z, n, h=180, deep=1, step=0.12, jit=0.006, turn=6, tint=None, s=1.0, r=None):      # things side by side from a0 to a1, in so many rows one behind the other
    K = A.K; r = r or K.rnd; what = what if isinstance(what, (list, tuple)) else [what]; k = 0
    for j in range(deep):
        for i in range(n):
            t = dict(tint=tint[k % len(tint)]) if tint else {}; A.put(what[k % len(what)], a0 + (a1 - a0) * ((i + 0.5) / n) + r.uniform(-jit, jit), b + (j - (deep - 1) / 2) * step + r.uniform(-jit, jit), z, h + r.uniform(-turn, turn), s, solid=False, **t); k += 1

def tray(A, a0, a1, b0, b1, z, mat, high=0.018):      # a shallow tray or a board: a floor and a low rim, no thicker than a sheet
    P_ = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; t = z + 0.005; h = z + high; V = [(*p, t) for p in P_] + [(*p, z) for p in P_] + [(*p, h) for p in P_]; return A.mesh('tray', V, [(0, 1, 2, 3)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [((i + 1) % 4, i, 8 + i, 8 + (i + 1) % 4) for i in range(4)], mat)


# ----------------------------------------------------------------------------- light and what is written in it
def screens(K, p, q, z, M, n, w=1.05, h=0.60, first=0, gap=None, hung=None, slot='screen', glow=0.9, tilt=0):      # n lit boards in one row from p to q as one looks at them, their lower edge at z. hung: the height of the ceiling they hang from; else they are on a wall
    A = run(K, p, q); l = far(p, q); gap = gap if gap is not None else (l - n * w) / max(1, n - 1); a = (l - n * w - (n - 1) * gap) / 2
    for i in range(n):
        x = a + i * (w + gap); A.box('screen', x - 0.012, -0.045, z - 0.012, x + w + 0.012, 0, z + h + 0.012, M.black, 0); A.pic('%s%d' % (slot, first + i), x + w / 2, z + h / 2, w, h, -0.0465, rough=0.3, glow=glow)
        if hung: [A.box('hanger', x + u - 0.012, -0.03, z + h, x + u + 0.012, -0.014, hung, M.black, 0) for u in (w * 0.2, w * 0.8)]

def cans(K, pts, lm=700, k=3200, deg=78, soft=0.7, z=None, prop='downlight'):      # small lamps in the ceiling
    for x, y in pts: K.lamp('spot', x, y, (z or K.h) - 0.02, lm=lm, k=k, deg=deg, soft=soft, r=0.05); K.put(prop, x, y, z or K.h, solid=False)

def colored(K, o, color, much=1.0):      # a lamp in a color that is no white: o as K.lamp gives it back
    if hasattr(getattr(o, 'data', None), 'energy'): import kit; q = kit.srgb(color); m = max(q); o.data.color = [v / m for v in q]; o.data.energy = o.data.energy * much
    return o

def gain(K, f):      # all lamps hung so far so many times as bright: the numbers in a room only say what they are to each other. Set after the first light: the middle of the light on all surfaces is to be near 0.13, in a dark store 0.09, or the hall makes it look bleached
    for l in K.lamps: l['lm'] = round(l['lm'] * f, 1)
    for o in list(getattr(K.col.get('lamps'), 'objects', [])):
        if hasattr(getattr(o, 'data', None), 'energy'): o.data.energy = o.data.energy * f

HALL = dict(over=900, inside=70, k=3800)      # the light of the hall as a store gets it through its open front: lumens for each meter of a front with a counter in it (one sees the face of the counter by it), and for each square meter of an opening one walks through
def hall(K, x0, x1, k=None): hall_at(K, (x0, 0.0), (x1, 0.0), k)
def hall_at(K, p, q, k=None):      # the side that is open from p to q as one stands before it. k: the color of its light, if a store is so golden that the hall's own would look blue on its floor
    l = far(p, q); u = ((q[0] - p[0]) / l, (q[1] - p[1]) / l); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); wide = abs(u[0]) > 0.7
    if K.front.get('counter'): K.lamp('panel', m[0] + u[1] * 1.3, m[1] - u[0] * 1.3, 3.7, lm=HALL['over'] * l, k=k or HALL['k'], w=l * 0.95 if wide else 1.1, d=1.1 if wide else l * 0.95, aim=(m[0] - u[1] * 0.35, m[1] + u[0] * 0.35, 0.8))
    else: h = min(2.8, K.front['head'] - 0.1); K.lamp('panel', m[0] + u[1] * 0.02, m[1] - u[0] * 0.02, 0.08 + h / 2, lm=HALL['inside'] * l * h, k=k or HALL['k'], w=l * 0.97, d=h, aim=(m[0] - u[1], m[1] + u[0], 0.08 + h / 2))

def grid(x0, x1, y0, y1, nx, ny): return [(x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny) for i in range(nx) for j in range(ny)]

def panels_lit(K, pts, w=0.6, d=0.6, lm=2400, k=3800, z=None):      # flat white panels of light
    for x, y in pts: z_ = z or K.h; A = At(K, x, y, 180, z_); A.box('frame', -w / 2 - 0.02, -d / 2 - 0.02, -0.012, w / 2 + 0.02, d / 2 + 0.02, 0, K.paint('#eceae4', 0.5), 0); A.quad('panel', [(-w / 2, d / 2, -0.013), (w / 2, d / 2, -0.013), (w / 2, -d / 2, -0.013), (-w / 2, -d / 2, -0.013)], K.glow('#fff6ea', 3.2)); K.lamp('panel', x, y, z_ - 0.02, lm=lm, k=k, w=w, d=d)

def dome(K, name, mat, inside, r=0.17, high=0.20):      # a lamp of enamel, as a prop: its lower edge at 0
    return own(K, name, lambda A: (A.turn('dome', [[r * 0.985, 0.002], [r, 0], [r * 0.93, high * 0.42], [r * 0.66, high * 0.78], [r * 0.2, high], [0.03, high * 1.3]], 0, 0, 0, mat, 16), A.turn('inside', [[r * 0.985, 0.002], [r * 0.90, high * 0.42], [r * 0.5, high * 0.82], [0.02, high * 0.84]][::-1], 0, 0, 0, inside, 16), A.turn('bulb', [[0.018, 0.03], [0.036, 0.07], [0.018, 0.115]], 0, 0, 0, K.glow('#ffe6bd', 9), 8)))

def drop(K, name, x, y, z, top=None, lm=500, k=3000, deg=110, up=0.06, cord=None):      # hangs one of those at height z
    K.put(name, x, y, z, solid=False); K.pipe('cord', [(x, y, top or K.h), (x, y, z + 0.18)], 0.003, cord or K.paint('#17181a', 0.6), 5, res=1); K.lamp('spot', x, y, z + up, lm=lm, k=k, deg=deg, soft=0.7, r=0.04)


# ----------------------------------------------------------------------------- behind the counter
def slats(A, a0, a1, c0, c1, mat, back, wide=0.04, gap=0.018, deep=0.022, b=0.0):      # upright strips over something dark, only the three sides of each that one sees
    n = max(1, round((a1 - a0 + gap) / (wide + gap))); w = (a1 - a0 - gap * (n - 1)) / n; A.face('behind', a0, c0, a1, c1, b, back); V, F = [], []
    for i in range(n): x = a0 + i * (w + gap); k = len(V); V += [(x + u, b - v, z) for u, v in ((0, 0), (0, deep), (w, deep), (w, 0)) for z in (c0, c1)]; F += [(k + 2 * j, k + 2 * j + 2, k + 2 * j + 3, k + 2 * j + 1) for j in range(3)]
    return A.mesh('slat', V, F, mat)

def cupboard(A, a0, a1, c0, c1, deep, mat, n, line=None, toe=0.09, b=0.0):      # cupboards with plain doors, n of them: a body, the gaps between the doors as thin dark lines
    line = line or A.K.paint('#2a2a2a', 0.8); A.box('body', a0, b, c0 + toe, a1, b + deep, c1, mat, 0); toe and A.box('toe', a0 + 0.02, b + 0.06, c0, a1 - 0.02, b + deep, c0 + toe, line, 0); w = (a1 - a0) / n; V = [(a0 + i * w + u, b - 0.0008, z) for i in range(n + 1) for u, z in ((-0.0018, c0 + toe), (0.0018, c0 + toe), (0.0018, c1), (-0.0018, c1))]; A.mesh('gap', V, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n + 1)], line)

def door(A, a0, a1, z1, mat, metal, frame, glass=0.0, b=0.0):      # a door in a wall: a frame, one flat leaf, a plate at its foot, a handle or (glass: so wide) a round window
    for q in ((a0 - 0.05, 0, a0, z1 + 0.05), (a1, 0, a1 + 0.05, z1 + 0.05), (a0, z1, a1, z1 + 0.05)): A.box('frame', q[0], b - 0.02, q[1], q[2], b, q[3], frame, 0)
    A.face('leaf', a0, 0.008, a1, z1, b - 0.004, mat); A.face('kick', a0 + 0.04, 0.04, a1 - 0.04, 0.24, b - 0.006, metal)
    if glass: spot(A, (a0 + a1) / 2, z1 * 0.72, glass / 2 + 0.05, metal, b - 0.007, 18); spot(A, (a0 + a1) / 2, z1 * 0.72, glass / 2 + 0.02, A.K.paint('#1c2226', 0.12), b - 0.008, 18); A.face('plate', a1 - 0.17, 1.0, a1 - 0.07, 1.3, b - 0.006, metal)
    else: A.pipe('handle', [(a1 - 0.075, b - 0.004, 1.03), (a1 - 0.075, b - 0.05, 1.03), (a1 - 0.17, b - 0.05, 1.03)], 0.009, metal, 6, 1)

def bench(K, name, w, seat, base, toe, high=1.0, channels=0.32, z=0.455, deep=0.47, lean=0.035):      # a bench against a wall as a prop: whoever sits on it looks toward -y, its back stands on y = 0. The back in upright cushions
    def f(A):
        h = w / 2; A.box('toe', -h + 0.03, -deep + 0.10, 0, h - 0.03, 0.02, 0.08, toe, 0); A.box('base', -h, -deep + 0.03, 0.08, h, 0.04, z - 0.10, base, 0); n = max(1, round(w / channels)); c = w / n; m = max(1, n // 2)
        for i in range(m): A.box('pad', -h + i * w / m + 0.003, -deep, z - 0.10, -h + (i + 1) * w / m - 0.003, 0.0, z, seat, 0.02, 0)
        for i in range(n): o = A.box('back', -h + i * c + 0.002, -0.045, z + 0.02, -h + (i + 1) * c - 0.002, 0.035, high, seat, 0.02, 0); [setattr(v.co, 'y', v.co.y + lean * (v.co.z - z) / (high - z)) for v in (o.data.vertices if hasattr(o, 'data') and hasattr(o.data, 'vertices') else ())]
        [A.box('cheek', s * h - 0.012, -deep + 0.05, 0.08, s * h + 0.012, 0.05, z - 0.09, base, 0) for s in (-1, 1)]
    return own(K, name, f, solid=[[-w / 2, -deep, w / 2, 0.05, high]])

def bar(K, p, q, M, z=0.92, deep=0.62, front=None, top=None, fronts=None, things=()):      # a work bench along a wall, from p to q as one looks at it: cupboards, a top, what stands on it: (prop, along, height over the top or 0, heading)
    A = run(K, p, q); l = far(p, q); A.box('body', 0, -deep, 0.09, l, 0, z - 0.03, front or M.steel, 0) or 1 if fronts == 'plain' else cupboard(A, 0, l, 0, z - 0.03, deep, front or M.steel, 2 * (len(fronts) if fronts else max(1, round(l / 0.6))), M.toe, b=-deep); fronts == 'plain' and A.box('toe', 0.02, -deep + 0.06, 0, l - 0.02, 0, 0.09, M.toe, 0)
    A.box('btop', -0.005, -deep - 0.015, z - 0.03, l + 0.005, 0, z, top or M.steel, 0); A.block(0, -deep, l, 0, z); [A.put(t[0], t[1], -deep * 0.5 - (t[4] if len(t) > 4 else 0), z + (t[2] if len(t) > 2 else 0), t[3] if len(t) > 3 else 180, solid=False) for t in things]; return A

def urn(K, M, name='mc_urn'):      # a steel urn for tea, its tap to the front
    return own(K, name, lambda A: (A.turn('urn', [[0.13, 0.0], [0.13, 0.03], [0.105, 0.06], [0.115, 0.09], [0.115, 0.44], [0.10, 0.475], [0.03, 0.49], [0.03, 0.52]], 0, 0, 0, M.steel, 14), A.box('tap', -0.014, -0.17, 0.10, 0.014, -0.10, 0.13, M.black, 0), A.box('tap', -0.01, -0.172, 0.065, 0.01, -0.15, 0.10, M.black, 0), A.box('label', -0.045, -0.1185, 0.24, 0.045, -0.113, 0.33, M.paper, 0)))

def sealer(K, M, name='mc_sealer'):      # presses a sheet of film on a cup
    return own(K, name, lambda A: (A.box('foot', -0.13, -0.20, 0, 0.13, 0.16, 0.10, M.snow, 0), A.box('back', -0.13, 0.02, 0.10, 0.13, 0.16, 0.36, M.snow, 0), A.box('head', -0.13, -0.18, 0.34, 0.13, 0.16, 0.56, M.snow, 0.01), A.box('disc', -0.07, -0.17, 0.30, 0.07, -0.04, 0.34, M.steel, 0), A.turn('roll', [[0.0, -0.09], [0.045, -0.09], [0.045, 0.09], [0.0, 0.09]], 0, 0.04, 0.60, M.paper, 14, 0), A.box('keys', -0.05, -0.183, 0.42, 0.05, -0.18, 0.48, M.ink, 0)))

def hotplate(K, M, crepe=None, name='mc_hotplate'):      # a round griddle for crepes on its low steel stove, with or without one on it
    n = name + ('_on' if crepe else '')
    def f(A):
        A.box('stove', -0.24, -0.24, 0, 0.24, 0.24, 0.15, M.steel, 0); A.turn('plate', [[0.17, 0.15], [0.225, 0.165], [0.225, 0.18]], 0, 0, 0, M.ink, 22); [A.turn('knob', [[0.02, 0], [0.018, 0.022]], x, -0.24, 0.07, M.black, 7, 1) for x in (-0.12, 0.12)]
        if crepe: A.turn('crepe', [[0.2, 0.181], [0.19, 0.184]], 0, 0, 0, crepe, 22)
    return own(K, n, f)

def warmer(K, M, w=0.62, d=0.42, h=0.58, shelves=(0.06, 0.30), name='mc_warmer'):      # a glass box with warm light in it, for the counter; what lies in it is put there by the store (shelves: how high)
    n = '%s_%d' % (name, round(w * 100))
    def f(A):
        A.box('foot', -w / 2, -d / 2, 0, w / 2, d / 2, 0.05, M.steel, 0); A.box('roof', -w / 2, -d / 2, h - 0.05, w / 2, d / 2, h, M.steel, 0); A.box('lamp', -w / 2 + 0.04, -0.03, h - 0.058, w / 2 - 0.04, 0.03, h - 0.05, K.glow('#ffc98a', 8), 0)
        for x in (-w / 2 + 0.008, w / 2 - 0.008):
            for y in (-d / 2 + 0.008, d / 2 - 0.008): A.box('post', x - 0.008, y - 0.008, 0.05, x + 0.008, y + 0.008, h - 0.05, M.steel, 0, 2, caps=(0, 0))
        for s in shelves[1:]: A.box('shelf', -w / 2 + 0.01, -d / 2 + 0.02, s - 0.006, w / 2 - 0.01, d / 2 - 0.02, s, M.chrome, 0)
        A.face('pane', -w / 2 + 0.016, 0.05, w / 2 - 0.016, h - 0.05, -d / 2 + 0.004, M.glass); [A.quad('side', [(x, d / 2 - 0.016, 0.05), (x, -d / 2 + 0.016, 0.05), (x, -d / 2 + 0.016, h - 0.05), (x, d / 2 - 0.016, h - 0.05)], M.glass) for x in (-w / 2 + 0.008, w / 2 - 0.008)]
    return own(K, n, f)

def put_warmer(A, a, b, z, M, w=0.62, h=180, lm=160, **k): q = warmer(A.K, M, w, **k); A.put(q, a, b, z, h, solid=False); A.lamp('panel', a, b, z + 0.51, lm=lm, k=2500, w=w * 0.8, d=0.05)

def boxes(K, name, mat, w=0.26, d=0.19, h=0.075, lid=None):      # a flat box of paper board, shut. (Stacks are made of them)
    return own(K, name, lambda A: (A.box('box', -w / 2, -d / 2, 0, w / 2, d / 2, h - 0.012, mat, 0), A.box('lid', -w / 2 - 0.002, -d / 2 - 0.002, h - 0.022, w / 2 + 0.002, d / 2 + 0.002, h, lid or mat, 0)))

def stack(A, name, a, b, z, n, up, h=180, slip=0.008): [A.put(name, a + A.K.rnd.uniform(-slip, slip), b + A.K.rnd.uniform(-slip, slip), z + i * up, h + A.K.rnd.uniform(-3, 3), solid=False) for i in range(n)]

def pans(K, A, l, M, what, b=0.30, z=1.05, w=0.325, d=0.53, gap=0.02, rim=None):      # a line of steel pans let into the top: what: the thing that lies in each (its origin the middle of the pan's rim), or None
    n = len(what); s = (l - n * w - (n - 1) * gap) / 2; rim = rim or M.steel; A.box('well', s - 0.03, b - d / 2 - 0.03, z, s + n * (w + gap) - gap + 0.03, b + d / 2 + 0.03, z + 0.008, rim, 0)
    for i, q in enumerate(what):
        x = s + i * (w + gap) + w / 2; A.quad('hole', [(x - w / 2, b - d / 2, z + 0.0085), (x + w / 2, b - d / 2, z + 0.0085), (x + w / 2, b + d / 2, z + 0.0085), (x - w / 2, b + d / 2, z + 0.0085)], M.chrome)
        if q and D.have(q): A.put(q, x, b, z + 0.010, 180, solid=False)
        elif q: A.box('pan', x - w / 2 + 0.01, b - d / 2 + 0.01, z + 0.009, x + w / 2 - 0.01, b + d / 2 - 0.01, z + 0.03, K.paint('#a9743c', 0.6), 0.01)

def bottle(A, x, y, z, mat, cap, r=0.032, h=0.20): A.turn('neck', [[r, 0.0], [r, h * 0.62], [r * 0.45, h * 0.84], [r * 0.45, h * 0.93]], x, y, z, mat, 9); A.turn('cap', [[r * 0.5, h * 0.92], [r * 0.5, h]], x, y, z, cap, 6)

def grab(K, M, x, y, h, w=1.2, body=None, goods=('#d9822b', '#c23b2e', '#7fae4a', '#e9d9a0', '#8a3f5c', '#f1efe8')):      # a cooler without doors, to take from: low, its shelves stepping back; bottles and boxes in it
    body = body or M.black; Z = ((0.42, -0.26), (0.80, -0.10), (1.18, 0.02))
    def f(A):
        A.box('base', -w / 2, -0.36, 0.0, w / 2, 0.36, 0.42, body, 0); A.box('back', -w / 2, 0.30, 0.42, w / 2, 0.36, 1.62, body, 0); A.box('roof', -w / 2, -0.04, 1.56, w / 2, 0.36, 1.64, body, 0); A.face('grille', -w / 2 + 0.05, 0.06, w / 2 - 0.05, 0.20, -0.362, M.ink)
        for u in (-w / 2, w / 2 - 0.035): A.prism('cheek', 0, [(-0.36, 0.42), (0.34, 0.42), (0.34, 1.60), (-0.02, 1.60), (-0.30, 0.66)], u, u + 0.035, body, 0)
        A.box('led', -w / 2 + 0.06, -0.02, 1.545, w / 2 - 0.06, 0.0, 1.56, M.lit, 0); [A.box('shelf', -w / 2 + 0.035, y0 - 0.02, z - 0.016, w / 2 - 0.035, 0.30, z, M.chrome, 0) for z, y0 in Z[1:]]
    K.put(own(K, 'mc_grab', f, solid=[[-w / 2, -0.36, w / 2, 0.36, 1.64]]), x, y, h=h); B = At(K, x, y, h); caps = [K.paint(c, 0.4) for c in ('#f4f2ec', '#22242a')]; C_ = [K.paint(c, 0.28, coat=0.4) for c in goods]; r = random.Random(4); m = len(goods)
    flask = lambda i, c: own(K, 'mc_flask_%d%d' % (i, c), lambda A: bottle(A, 0, 0, 0, C_[i], caps[c], 0.033, 0.21)); pack = lambda i: own(K, 'mc_pack_%d' % i, lambda A: A.box('pack', -0.072, -0.065, 0, 0.072, 0.065, 0.11, C_[i], 0)); n = round((w - 0.1) / 0.083)
    for i in (0, 2): [B.put(flask((k // 3 + i * 2) % m, (k // 3) % 2), -w / 2 + 0.09 + (w - 0.18) * k / (n - 1), Z[i][1] + 0.05 + j * 0.10, Z[i][0], 180, solid=False) for j in range(2 if i == 0 else 1) for k in range(n)]
    q = int((w - 0.1) / 0.155); [B.put(pack((k // 2 + 3) % m), -w / 2 + 0.05 + (w - 0.1) * (k + 0.5) / q, Z[1][1] + 0.08, Z[1][0], 180, r.choice((0.82, 1.0)), solid=False) for k in range(q)]

def canned(K, M, name, mat, lid, r=0.045, h=0.13): return own(K, name, lambda A: (A.turn('neck', [[r, 0.0], [r, h]], 0, 0, 0, mat, 12), A.turn('lid', [[r + 0.002, h - 0.02], [r + 0.002, h]], 0, 0, 0, lid, 12)))      # a tin or a jar with its lid

def rough_board(A, w, d, z0, z1, mat, seed=1):      # a thick board with edges as the saw left them
    r = random.Random(seed); n = 11; p = [(-w / 2 + w * i / n + (r.uniform(-0.03, 0.03) if 0 < i < n else 0), -d / 2 + r.uniform(-0.004, 0.022)) for i in range(n + 1)]; q = [(w / 2 - w * i / n + (r.uniform(-0.03, 0.03) if 0 < i < n else 0), d / 2 - r.uniform(-0.004, 0.022)) for i in range(n + 1)]; return A.prism('board', 2, p + q, z0, z1, mat, 0, 0)

def ropes(K, pts, M, kind='belt', post=None):      # posts with a belt or a thick rope between them
    m = post or M.black; n = own(K, 'mc_post_' + kind, lambda A: (A.turn('foot', [[0.16, 0.0], [0.16, 0.012], [0.04, 0.03]], 0, 0, 0, m, 14), A.turn('post', [[0.026, 0.02], [0.026, 0.96], [0.034, 0.965], [0.034, 1.0]], 0, 0, 0, m, 8)))
    for x, y in pts: K.put(n, x, y, solid=False); K.block(x - 0.12, y - 0.12, x + 0.12, y + 0.12, 1.0)
    for p, q in zip(pts, pts[1:]):
        if kind == 'belt': A = run(K, p, q); l = far(p, q); [A.mesh('belt', [(0.03, 0, 0.905), (l - 0.03, 0, 0.905), (l - 0.03, 0, 0.955), (0.03, 0, 0.955)], [(0, 1, 2, 3), (3, 2, 1, 0)], M.belt)]
        else: s = 0.16 + 0.05 * far(p, q); K.pipe('rope', [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 0.93 - s * 4 * t * (1 - t)) for t in [i / 7 for i in range(8)]], 0.017, M.rope, 5, res=1)


# ----------------------------------------------------------------------------- tables
def table(K, id, x, y, prop='table_round_small', r=0.3, z=0.74, turn=0, sit=((90, 'chair_cafe'), (270, 'chair_cafe')), back=0.24, out=None, **k):      # a table with its chairs: sit: (which way one looks who sits there, the chair or None for a bench that is there already)
    if prop: K.put(prop, x, y, h=turn)
    K.mark('table', x, y, z, id=id, r=r)
    for i, (h, c, *o) in enumerate(sit):      # (o: how far to their right one stands when one gets up, less than 0 to the left)
        a = math.radians(h); u = (math.sin(a), math.cos(a)); e = (x - u[0] * r, y - u[1] * r)
        if c: D.seat(K, c, e[0], e[1], h, id, back, plate=min(0.17, r * 0.6), out=out if i == 0 else None, **{'off': o[0] if o else 0.52, **k})
        else: s = (e[0] - u[0] * 0.26, e[1] - u[1] * 0.26); K.mark('seat', round(s[0], 3), round(s[1], 3), 0.46, h, table=id, sort='bench', at=[round(x + u[1] * (r + 0.34) - u[0] * 0.1, 3), round(y - u[0] * (r + 0.34) - u[1] * 0.1, 3)], plate=[round(x - u[0] * r * 0.45, 3), round(y - u[1] * r * 0.45, 3)])

def ledge(K, id, x0, x1, y, M, top, stools, z=1.05, deep=0.36, n=2, prop='stool_metal', h=0, legs_=True):      # a narrow counter to sit at along a window: stools: where they stand along it
    A = At(K, 0, y); A.box('ledge', x0, 0, z - 0.04, x1, deep, z, top, 0); [A.box('leg', x0 + 0.05 + (x1 - x0 - 0.14) * i / max(1, n - 1), deep * 0.5 - 0.02, 0, x0 + 0.09 + (x1 - x0 - 0.14) * i / max(1, n - 1), deep * 0.5 + 0.02, z - 0.04, M.black, 0, 2) for i in range(n) if legs_]; A.block(x0, 0, x1, deep, z); K.mark('table', (x0 + x1) / 2, y + deep / 2, z, id=id, w=x1 - x0, d=deep)

# ----------------------------------------------------------------------------- pictures made of sheet and line
def lobes(R, k=8, out=0.22, n=7): return [((R * (1 - out) + R * out * abs(math.cos(k * t / 2)) ** 0.7) * math.cos(t), (R * (1 - out) + R * out * abs(math.cos(k * t / 2)) ** 0.7) * math.sin(t)) for t in [TAU * i / (k * n) for i in range(k * n)]]      # a flower of so many round leaves: the outline of a ring made of balls

def cut_out(A, name, outline, holes, a, c, b, mat, side=None, thick=0.03):      # a flat shape that stands a little before a wall, its middle at a, c
    P_ = [(a + x, c + z) for x, z in outline]; H = [[(a + x, c + z) for x, z in h] for h in holes]; X.plate(A, name, P_, H, b - thick, mat); [X.band(A, name + '_side', h, b - thick, b, side or mat, closed=True, out=o) for h, o in [(P_, True)] + [(h[::-1], False) for h in H]]

def stroke(A, name, pts, w, mat, b=-0.004, closed=False):      # a line drawn on a wall with a broad brush: flat, w wide (or a width for each point)
    n = len(pts); V, F = [], []; ws = w if isinstance(w, (list, tuple)) else [w] * n; q = [Vector(p) for p in pts]
    for i in range(n): d = (q[(i + 1) % n] - q[i - 1]) if closed or 0 < i < n - 1 else (q[1] - q[0] if i == 0 else q[-1] - q[-2]); d = d.normalized(); V += [(q[i].x + d.y * ws[i] / 2, b, q[i].y - d.x * ws[i] / 2), (q[i].x - d.y * ws[i] / 2, b, q[i].y + d.x * ws[i] / 2)]
    for i in range(n if closed else n - 1): j = (i + 1) % n; F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    return A.mesh(name, V, F, mat)

def smooth(pts, n=6, closed=False):      # a soft line through a few points
    P_ = [Vector(p) for p in pts]; k = len(P_); g = (lambda i: P_[i % k]) if closed else (lambda i: P_[max(0, min(k - 1, i))]); out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n): t = j / n; q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); out.append((q.x, q.y))
    return out + ([] if closed else [tuple(P_[-1])])

def flat(A, pts, m, b=-0.004): return A.mesh('flat', [(x, b, z) for x, z in pts], [tuple(range(len(pts)))], m)      # any flat shape on a wall, counterclockwise

def spot(A, u, v, r, m, b=-0.004, n=24, long=1.0, turn=0.0):      # a round flat patch on a wall, or a long one (long: how many times as long as wide, turn: which way it leans, in degrees from upright)
    c, s = math.cos(turn * D2R), math.sin(turn * D2R); return A.mesh('spot', [(u + x * c + z * s, b, v - x * s + z * c) for x, z in [(r * math.cos(t), r * long * math.sin(t)) for t in [TAU * i / n for i in range(n)]]], [tuple(range(n))], m)

def slice_of(A, u, v, r, rind, pith, flesh, b=-0.004, k=9):      # a slice of an orange or a lemon, r wide
    spot(A, u, v, r, rind, b, 40); spot(A, u, v, r * 0.93, pith, b - 0.0006, 40); q = r * 0.86
    for i in range(k): t = TAU * i / k; w = TAU / k * 0.5 - 0.05; P = [(u + r * 0.07 * math.cos(t), v + r * 0.07 * math.sin(t))] + [(u + q * (1 - 0.08 * abs(x) ** 6) * math.cos(t + w * x), v + q * (1 - 0.08 * abs(x) ** 6) * math.sin(t + w * x)) for x in (-1, -0.94, -0.5, 0, 0.5, 0.94, 1)]; A.mesh('flesh', [(x, b - 0.0012, z) for x, z in P], [tuple(range(len(P)))], flesh)

def wheat(A, u, v, h, m, b=-0.004, lean=0.0):      # an ear of wheat, h high, its foot at u, v
    c, s = math.cos(lean * D2R), math.sin(lean * D2R); at = lambda x, z: (u + x * c + z * s, v - x * s + z * c); stroke(A, 'stalk', [at(0.012 * h * math.sin(3 * i / 8), h * 0.96 * i / 8) for i in range(9)], [0.020 * h] * 9, m, b); g = h * 0.052
    for i in range(7):
        z = h * (0.46 + 0.068 * i); [spot(A, *at(q * g * 1.15, z), g * 0.62 * (1 - 0.05 * i), m, b, 12, 2.1, lean + q * 32) for q in (-1, 1)]; [stroke(A, 'awn', [at(q * g * 1.7, z + g), at(q * g * 3.0, z + g * 4.2)], 0.005 * h, m, b) for q in (-1, 1) if i % 2 == 0]
    spot(A, *at(0, h * 0.97), g * 0.6, m, b, 12, 2.2, lean)

PRETZEL = [(-30, -34), (-20, -6), (6, 22), (40, 40), (74, 14), (66, -34), (26, -60), (-26, -60), (-66, -34), (-74, 14), (-40, 40), (-6, 22), (20, -6), (30, -34)]      # the way its rope goes, in millimeters, as it lies on a plate before one
def pretzel(k=0.001, up=-1): return smooth([(x * k, up * y * k) for x, y in PRETZEL], 7)

def line(A, name, pts, r, mat, b=0.0, cyclic=False): return stroke(A, name, pts, r * 2.2, mat, b - 0.004, cyclic)      # a drawing on a wall in one thin line

def capsule(w, h, n=8): r = w / 2; return [(r * math.cos(t), h / 2 - r + r * math.sin(t)) for t in [math.pi * i / n for i in range(n + 1)]] + [(r * math.cos(t), -h / 2 + r + r * math.sin(t)) for t in [math.pi + math.pi * i / n for i in range(n + 1)]]

def clipped(P, x0, z0, x1, z1):      # a flat shape cut off at the sides of a rectangle
    for f in (lambda p: p[0] - x0, lambda p: x1 - p[0], lambda p: p[1] - z0, lambda p: z1 - p[1]):
        Q = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]; u, v = f(a), f(b)
            if (u >= 0) != (v >= 0): t = u / (u - v); Q.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if v >= 0: Q.append(b)
        P = Q
        if len(P) < 3: return []
    return P

def herring(A, a0, a1, c0, c1, tile, joint, L=0.20, w=0.0667, b=0.0, gap=0.003):      # tiles in a zigzag that stands upright
    A.face('joint', a0, c0, a1, c1, b, joint); s = math.sqrt(0.5); R = math.hypot(a1 - a0, c1 - c0); n = int(R / w) + 3; m = int(R / L) + 2; V, F = [], []
    for i in range(-n, n + 1):
        for j in range(-m, m + 1):
            for x, y, u, v in ((i * w + 2 * L * j, i * w, L, w), (L + i * w + 2 * L * j, (i + 1) * w - L, w, L)):
                P = clipped([(a0 + (p - q) * s, c0 + (p + q) * s) for p, q in ((x + gap, y + gap), (x + u - gap, y + gap), (x + u - gap, y + v - gap), (x + gap, y + v - gap))], a0, c0, a1, c1)
                if P: k = len(V); V += [(p, b - 0.002, q) for p, q in P]; F.append(tuple(range(k, k + len(P))))
    return A.mesh('tiles', V, F, tile)

def shiplap(A, a0, a1, c0, c1, mat, wide=0.145, b=0.0, deep=0.012):      # flat boards that lie one over the other with a thin line of shade between them
    n = max(1, round((c1 - c0) / wide)); w = (c1 - c0) / n; V, F = [], []
    for i in range(n):
        z0, z1 = c0 + i * w, c0 + (i + 1) * w
        for q in (((b - deep, z0), (b - deep, z1 - 0.006)), ((b - deep, z1 - 0.006), (b, z1 - 0.006)), ((b, z1 - 0.006), (b, z1)), ((b, z1), (b - deep, z1))):
            if i == n - 1 and q[1][1] >= z1 and q[0][0] == b and q[0][1] == z1: continue
            k = len(V); V += [(a0, q[0][0], q[0][1]), (a1, q[0][0], q[0][1]), (a1, q[1][0], q[1][1]), (a0, q[1][0], q[1][1])]; F.append((k, k + 1, k + 2, k + 3))
    return A.mesh('shiplap', V, F, mat)


# ----------------------------------------------------------------------------- who stands where
def serve(K, order, at, cashier, others=(), queue=None, staff=(), ways=(), z=1.05, **tag):      # order: (x, y, h); at: the free spot on the counter; cashier: (x, y, h) or None; others: [(x, y, h, role), ...]; queue: (x, y, h, n); staff, ways: lines on which they and the guests walk
    K.mark('order', order[0], order[1], z, order[2], at=[round(v, 3) for v in at], **tag)
    if cashier: K.mark('stand', cashier[0], cashier[1], h=cashier[2], role='cashier', counter=z, **tag)
    for x, y, h, role in others: K.mark('stand', x, y, h=h, role=role, **tag)
    if queue: K.mark('idle', queue[0], queue[1], h=queue[2], role='queue', n=queue[3], **tag)
    for q in staff: K.mark('way', 0, 0, pts=[list(p) for p in q], staff=1)
    for q in ways: K.mark('way', 0, 0, pts=[list(p) for p in q])

def small(K, x0, x1, y0, y1, vents=2):      # what every ceiling has: a vent or two
    v = own(K, 'mc_vent', lambda A: (A.quad('frame', [(-0.30, 0.30, -0.006), (0.30, 0.30, -0.006), (0.30, -0.30, -0.006), (-0.30, -0.30, -0.006)], K.paint('#e6e4de', 0.6)), [A.quad('slit', [(-0.24, y + 0.018, -0.007), (0.24, y + 0.018, -0.007), (0.24, y - 0.018, -0.007), (-0.24, y - 0.018, -0.007)], K.paint('#1c1c1c', 0.8)) for y in (-0.2, -0.1, 0.0, 0.1, 0.2)])); [K.put(v, x0 + (x1 - x0) * (i + 0.5) / vents, y0 + (y1 - y0) * 0.72, K.h, h=180, solid=False) for i in range(vents)]
