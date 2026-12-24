# What the stores in the mall have in common that sell neither clothes nor food (tech, toys, books, x_apple): a shell that is open toward the concourse, ceilings of light, walls of shelves in bays, islands of shelves,
# tables with things laid out in rows, a desk to pay at. As in dining.py every function takes the kit K first; lengths in meters, headings as in the kit (0 into the room, 90 to the right, 180 to the street, which here is the concourse).
# What lies on the shelves are props of the library (tools/rooms/props/mall_things.py), each as wide as a piece of shelf: fill() sets them side by side, so that a look can swap one sort for another.
import json, math, os
from pathlib import Path
import dining as D, kit, printed
from dining import to, D2R

FREE = 1.25      # so deep behind the glass nothing stands higher than 0.9: there the store front has its show window
WALL = 0.24      # so far behind the line of the front the room begins
OUT = dict(n=0.0, e=90.0, s=180.0, w=270.0)
PLAN = Path(os.environ.get('MALL') or Path(__file__).resolve().parents[2] / 'src/data/mall.json')


# ------------------------------------------------------------------------- the true size and shape of a store, out of the plan of the mall
def store(id, deep=None, inset=0.05, main=None, door=(-1.5, 1.5), cut=False):
    # door: from where to where the way in reaches along the main front (the front that is drawn opens there as well). main: which part of its front has the way in, if that is not the one the plan says. deep: how far back customers get; what lies behind that is the store's back room and is not built. -> P: the outline of the room (counterclockwise, y = 0 along its main front, x = 0 the middle of that), the numbers of its sides that are glass (opened) and that are walls (closed),
    # cut: a front that turns the corner by a step or two only (a side of 19 m with 1.6 m of front on it): that side is cut where the front ends, and the rest of it is wall. Without it all of the side counts as open
    # w, d: how big it is all in all, h: up to its ceiling, front: what the kit and the game want to know of its open sides (sides: the glass of each, if there are several), panes: none, for no daylight gets into a store in the mall
    J = json.loads(PLAN.read_text()); lv, s = next((l, s) for l in J['levels'] for s in l['stores'] if s['id'] == id); F = [q for q in lv['fronts'] if q['store'] == id]; m = next(q for q in F if (q['main'] if not main else (q.get('part') or [1])[0] == main)); level = lv.get('level') or J['levels'].index(lv) + 1
    a = OUT.get(m['side'], m['side']); f, r = (-math.sin(a * D2R), -math.cos(a * D2R)), (-math.cos(a * D2R), math.sin(a * D2R)); mx, my = (m['x0'] + m['x1']) / 2, (m['y0'] + m['y1']) / 2      # f: the way into the store, r: to the right of it
    def here(x, y): x, y = x - mx, y - my; return [x * r[0] + y * r[1], x * f[0] + y * f[1]]
    Q = [here(*p) for p in s['poly']]; n = len(Q)
    if sum(Q[i - 1][0] * Q[i][1] - Q[i][0] * Q[i - 1][1] for i in range(n)) < 0: Q.reverse()
    fr = [(here(q['x0'], q['y0']), here(q['x1'], q['y1']), q) for q in F]
    def way(a, b): l = math.hypot(b[0] - a[0], b[1] - a[1]); return l, ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
    def on(a, b):      # is this side of the outline a front, and which?
        l, u = way(a, b); off = lambda c: abs((c[0] - a[0]) * u[1] - (c[1] - a[1]) * u[0]); al = lambda c: (c[0] - a[0]) * u[0] + (c[1] - a[1]) * u[1]
        return next((v for p, q, v in fr if off(p) < 0.06 and off(q) < 0.06 and min(al(p), al(q)) > -0.3 and max(al(p), al(q)) < l + 0.3), None)
    even = [False] * n      # (the wall that is left of such a side goes on in the line of its front, without a step)
    if cut:
        R, even = [], []
        for i in range(n):
            a, b = Q[i], Q[(i + 1) % n]; v = on(a, b); R.append(a); l, u = way(a, b)
            t = [e for e in sorted((c[0] - a[0]) * u[0] + (c[1] - a[1]) * u[1] for c in (here(v['x0'], v['y0']), here(v['x1'], v['y1']))) if 0.6 < e < l - 0.6] if v and v is not m else []      # (beside the main front the wall belongs to the store front)
            R += [[a[0] + u[0] * e, a[1] + u[1] * e] for e in t]; even += [bool(t)] * (len(t) + 1)
        Q = R; n = len(Q)
    side = [on(Q[i], Q[(i + 1) % n]) for i in range(n)]; lines = []
    for i in range(n):      # every side moved inward: the fronts by the thickness of a front, the walls by a hand
        a, b = Q[i], Q[(i + 1) % n]; u = way(a, b)[1]; o = WALL if side[i] or even[i] else inset; lines.append((a[0] - u[1] * o, a[1] + u[0] * o, u))
    P = []
    for i in range(n):
        (ax, ay, u), (bx, by, v) = lines[i - 1], lines[i]; k = u[0] * v[1] - u[1] * v[0]
        if abs(k) < 1e-6: P.append([bx, by]); continue
        t = ((bx - ax) * v[1] - (by - ay) * v[0]) / k; P.append([ax + u[0] * t, ay + u[1] * t])
    P = [[x, y - WALL] for x, y in P]      # (y = 0: the inner face of the main front)
    if deep:      # cut off at the back
        R, S = [], []
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; ia, ib = a[1] <= deep, b[1] <= deep
            if ia: R.append(a); S.append(side[i])
            if ia != ib: t = (deep - a[1]) / (b[1] - a[1]); R.append([a[0] + (b[0] - a[0]) * t, deep]); S.append(side[i] if ib else None)
        P, side = R, S
    n = len(P); k = next(i for i in range(n) if side[i] is m); P, side = [[round(v, 3) for v in P[(i + k) % n]] for i in range(n)], [side[(i + k) % n] for i in range(n)]; x0, x1 = round(m['w'] / -2, 3), round(m['w'] / 2, 3)
    opened, closed = [i for i in range(n) if side[i]], [i for i in range(n) if not side[i]]; glass = [dict(a=P[(i + 1) % n] if i else [x1, 0], b=P[i] if i else [x0, 0], z0=0, z1=3.2) for i in opened]      # (a, b: left and right as seen from inside)
    return dict(id=id, P=P, w=round(2 * max(abs(p[0]) for p in P), 3), d=max(p[1] for p in P), h=J['heights']['bulkhead'].get(str(level), 4.0), level=level, opened=opened, closed=closed, front=dict(glass=[x0, x1], sill=0, head=3.2, door=[*door], leaves=0, wall=WALL, **(dict(sides=glass) if len(glass) > 1 else {})), panes=[], plain=len(opened) == 1 and n == 4)


# ------------------------------------------------------------------------- the shell
def shell(K, P, floor, wall, ceil, closed, H=None, skirt=None, skirt_h=0.10, slab=None, joint=None, name='', z=0.0, over=None):
    # P: the outline of the room on the plan, counterclockwise from the left end of the front: [[x, y], ...]. closed: the numbers of those of its sides that are walls (side i goes from P[i] to P[i + 1]); the others are open, the glass there belongs to the store front.
    # wall: a material, or one for some of the sides: { number: material, 'all': material }. slab: (wide, deep): joints in the floor, thin lines of the material joint. over: from this height up there is wall over the glass of the open sides as well (where the ceiling lies higher than the front that is drawn, one would look out over it)
    H = H or K.h; n = len(P); D.sheet(K, 'floor' + name, P, [], lambda u, v: (u, v, z), floor, (0, 0, 1)); D.sheet(K, 'ceil' + name, P, [], lambda u, v: (u, v, H), ceil, (0, 0, -1)); of = (lambda i: wall.get(i, wall.get('all'))) if isinstance(wall, dict) else (lambda i: wall)
    for i in range(n) if over else ():
        a, b = P[i], P[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        if i not in closed: D.sheet(K, 'over%d%s' % (i, name), [[0, over], [L, over], [L, H], [0, H]], [], lambda u, v, a=a, d=d: (a[0] + d[0] * u, a[1] + d[1] * u, v), of(i) or of(closed[0]), (-d[1], d[0], 0))
    for i in closed:
        a, b = P[i], P[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)      # (counterclockwise: the room lies to the left of each side)
        D.sheet(K, 'wall%d%s' % (i, name), [[0, 0], [L, 0], [L, H], [0, H]], [], lambda u, v, a=a, d=d: (a[0] + d[0] * u, a[1] + d[1] * u, v), of(i), (-d[1], d[0], 0)); K.wall([a, b], z1=H)
        if skirt: K.sweep('skirt', [a, b], [[0.0, 0], [0.012, 0], [0.012, skirt_h - 0.008], [0.004, skirt_h], [0, skirt_h]], skirt)
    if slab and joint:
        q = 0.0018
        def pieces(f, lo, hi):      # of a line: where it lies inside of the outline
            c = []
            for i in range(n):
                (ax, ay), (bx, by) = P[i], P[(i + 1) % n]
                if f == 'x':      # an upright line at x = lo
                    if (ax > lo) != (bx > lo): c.append(ay + (by - ay) * (lo - ax) / (bx - ax))
                elif (ay > lo) != (by > lo): c.append(ax + (bx - ax) * (lo - ay) / (by - ay))
            c.sort(); return list(zip(c[::2], c[1::2]))
        x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); w, h = slab
        for i in range(math.ceil((x0 + 0.05) / w), math.floor((x1 - 0.05) / w) + 1): [K.box('joint', i * w - q, a + 0.01, z, i * w + q, b - 0.01, z + 0.0006, joint) for a, b in pieces('x', i * w + 1e-5, 0)]
        for i in range(1, math.floor((y1 - y0 - 0.05) / h) + 1): [K.box('joint', a + 0.01, y0 + i * h - q, z, b - 0.01, y0 + i * h + q, z + 0.0006, joint) for a, b in pieces('y', y0 + i * h + 1e-5, 0)]


def ashlar(K, a, b, z0, z1, joint, w=1.2, h=0.6, out=0.0, shift=0.5):      # joints of large stone slabs on a wall from a to b ([x, y], left to right as one looks at it); every other row is moved by half a slab
    L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (d[1], -d[0]); q = 0.0015; V, F = [], []      # (n: toward the room)
    def line(u0, v0, u1, v1): k = len(V); V.extend((a[0] + d[0] * u + n[0] * (0.0008 + out), a[1] + d[1] * u + n[1] * (0.0008 + out), v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))); F.append((k, k + 1, k + 2, k + 3))
    z, k = z0, 0
    while z < z1 - 0.01:
        top = min(z1, z + h); z > z0 + 0.01 and line(0, z - q, L, z + q); u = w * (shift if k % 2 else 1.0)
        while u < L - 0.05: line(u - q, z, u + q, top); u += w
        z += h; k += 1
    K.add('joints', V, F, joint)


def lathe(K, name, profile, x, y, z, mat, n=32, down=False, sharp=40):      # turned like K.turn, but open at both ends: rings, rims, flat lamps (K.turn closes its ends with a disc, which would lie over whatever the ring goes round). It looks outward where the profile goes up; down: the other way
    k = len(profile); V = [(x + r * math.cos(i / n * 2 * math.pi), y + r * math.sin(i / n * 2 * math.pi), z + h) for r, h in profile for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]; return K.smooth(K.add(name, V, [f[::-1] for f in F] if down else F, mat), sharp)


# ------------------------------------------------------------------------- light
def lightbox(K, x, y, w, d, z, glow, trim, lm=4000, k=4300, deep=0.03, lamp=True):      # a panel of the ceiling that shines all over, w along x and d along y, in a thin frame; z: the ceiling
    a, b, t = w / 2, d / 2, 0.02; [K.box('lbt', x + x0, y + y0, z - deep, x + x1, y + y1, z - 0.0005, trim) for x0, y0, x1, y1 in ((-a - t, -b - t, a + t, -b), (-a - t, b, a + t, b + t), (-a - t, -b, -a, b), (a, -b, a + t, b))]
    q = z - deep * 0.6; K.add('lb', [(x - a, y - b, q), (x + a, y - b, q), (x + a, y + b, q), (x - a, y + b, q)], [(3, 2, 1, 0)], glow); lamp and K.lamp('panel', x, y, z - deep - 0.01, lm=lm, k=k, w=w * 0.96, d=d * 0.96)


def spots(K, pts, z, black, lm=900, k=3200, deg=44, at=None):      # small cans that hang from the ceiling and look down, or at a place: at(x, y) -> where
    if 'prop:st_can' not in K.kept: K.own('st_can', lambda K: (K.pipe('c', [(0, 0, 0.0), (0, 0, 0.13)], 0.034, black, 16, res=1), K.turn('l', [[0.001, 0.004], [0.030, 0.004]], 0, 0, 0, K.glow('#fff0dc', 12), 16), K.pipe('s', [(0, 0, 0.13), (0, 0, 0.17)], 0.007, black, 6, res=1)))
    for x, y in pts: K.put('st_can', x, y, z - 0.17, solid=False); K.lamp('spot', x, y, z - 0.175, lm=lm, k=k, deg=deg, soft=0.7, r=0.03, aim=(at(x, y) if at else (x, y + 0.01, 0)))


# ------------------------------------------------------------------------- what one can take in hand and buy (87_wares.js): a mark `rack` and the names of the copies that belong to it
class Rack:
    def __init__(R, K, id, sort, x, y, h, z, w, mid=None): R.K, R.id, R.sort, R.at, R.h, R.z, R.w, R.mid, R.L, R.n = K, id, sort, (x, y), h, z, w, mid, [], {}      # x, y: where one stands, h: the way one looks at it from there
    def name(R, prop, x, y, z, label, price=None, tint=None):      # -> the name of this copy, or None when the rack is full (12 entries, 12 copies of each)
        key = (prop, label, tint)
        if key not in R.n:
            if len(R.L) >= 12: return None
            R.n[key] = [len(R.L), 0]; e = [prop, round(x, 3), round(y, 3), round(z, 3), tint, label]; R.L.append(e + [price] if price is not None else e)
        q = R.n[key]
        if q[1] >= 12: return None
        q[1] += 1; return '%s_%d_%d' % (R.id, q[0], q[1] - 1)
    def put(R, prop, x, y, z, h, label=None, price=None, tint=None, **k):
        i = R.name(prop, x, y, z, label, price, tint) if label else None; return R.K.put(prop, x, y, z, h=h, solid=False, **(dict(id=i) if i else {}), **(dict(tint=tint) if tint else {}), **k)
    def done(R):
        if len(R.L) >= 2: R.K.mark('rack', R.at[0], R.at[1], R.z, R.h, id=R.id, sort=R.sort, w=R.w, holds=R.L, **(dict(mid=[round(v, 3) for v in R.mid]) if R.mid else {}))


# ------------------------------------------------------------------------- shelves
def tall(name):      # how high a thing of the library is
    if name not in TALL: p = kit.LIB / 'props' / name / 'meta.json'; TALL[name] = json.loads(p.read_text())['size'][2] if p.exists() else 0.25
    return TALL[name]
TALL = {}


def fill(K, a, h, z, w, things, pick=None, gap=0.0, back=0.0, every=1.0, rack=None, pile=0.0):
    # things on a shelf that begins at a ([x, y], its left end as one stands before it), whoever looks at them looks toward h; w: how long it is. things: [(prop, how wide it is), ...] or, if it is for sale, (prop, wide, what it is called, its price, its color),
    # taken in turn; pick(i): the number of the one that comes i-th. pile: how likely another of the same stands on it (only things that can carry one: tins, boxes)
    r = K.rnd; u, i, misses = 0.0, 0, 0
    while misses < 4:
        t = things[(pick(i) if pick else i) % len(things)]; n, q = t[:2]; i += 1
        if u + q > w + 0.012: misses += 1; continue
        x, y = to(a[0], a[1], h, back, u + q / 2)
        if r.random() < every:
            rack.put(n, x, y, z, (h + 180) % 360, *t[2:]) if rack and len(t) > 2 else K.put(n, x, y, z, h=(h + 180) % 360, solid=False, **(dict(tint=t[4]) if len(t) > 4 and t[4] else {}))
            if pile and r.random() < pile and any(q in n for q in ('tins', 'pile', 'games', 'sets', 'puzzles')): K.put(n, x, y, z + tall(n), h=(h + 180) % 360 + r.uniform(-1.5, 1.5), solid=False)
        u += q + gap


def bay(K, name, w, h, zs, wood, back, deep=0.36, side=0.03, top=0.05, foot=0.10, led=None, toe=None, board=0.028, lip=None):
    # a bay of a wall of shelves as a prop, w wide (its middle at 0), its back at y = 0, whoever stands before it looks toward +y: two sides, a back, boards at the heights zs, a head. led: a line of light under each board and the head
    def f(K):
        a, P_ = w / 2, D.plank; [P_(K, 'side', x0, -deep, 0, x0 + side, 0, h, wood, 0.002, axis=2) for x0 in (-a, a - side)]; K.box('back', -a + side, -0.012, foot, a - side, 0, h - top, back); P_(K, 'top', -a, -deep, h - top, a, 0, h, wood, 0.002, axis=0); K.box('toe', -a + side, -deep + 0.05, 0, a - side, 0, foot, toe or wood)
        for z in zs:
            P_(K, 'board', -a + side, -deep + 0.01, z - board, a - side, -0.012, z, wood, 0.0015, axis=0); lip and K.box('lip', -a + side, -deep + 0.004, z - board, a - side, -deep + 0.010, z + 0.012, lip)
            if led and z > zs[0] + 0.01: K.box('led', -a + side + 0.02, -deep + 0.035, z - board - 0.005, a - side - 0.02, -deep + 0.050, z - board - 0.0005, led)
        if led: K.box('led', -a + side + 0.02, -deep + 0.035, h - top - 0.005, a - side - 0.02, -deep + 0.050, h - top - 0.0005, led)
    K.own(name, f, solid=[[-w / 2, -deep, w / 2, 0, h]])


def wall_of(K, name, a, h, n, w, zs, rows, things, deep=0.36, lm=0, k=3300, high=None, back=0.055, every=0.97, rack=None, sort='shelf', skip=()):
    # n of these bays side by side along a wall that begins at a ([x, y], the left end as one stands before it, on the face of the wall); whoever looks at them looks toward h. rows(i, j): which of the things (lists for fill) go on board j of bay i.
    # rack: a letter: every bay then is a rack of that name one can take things from. skip: bays that stay empty
    for i in range(n):
        if i in skip: continue
        x, y = to(a[0], a[1], h, 0.0, (i + 0.5) * w); K.put(name, x, y, h=(h + 180) % 360); q = to(a[0], a[1], h, -deep + back, i * w + 0.04); R = Rack(K, '%s%d' % (rack, i), sort, *to(x, y, h, -deep - 0.02), h, 1.2, round(w, 2)) if rack else None
        for j in sorted(range(len(zs)), key=lambda j: abs(zs[j] - 1.25)):      # (what lies before one's eyes is named first)
            t = rows(i, j) if callable(rows) else rows[(j + i) % len(rows)]
            if t is not None: fill(K, q, h, zs[j], w - 0.08, things[t], lambda m, i=i, j=j: m + i * 2 + j, every=every, rack=R)
        if R: R.done()
        if lm: p = to(x, y, h, -deep - 0.02); u = h % 180 == 0; K.lamp('panel', p[0], p[1], high or zs[-1] + 0.45, lm=lm, k=k, w=w - 0.1 if u else 0.04, d=0.04 if u else w - 0.1, aim=(x, y, 1.1))


def island(K, name, w, h, zs, wood, back, deep=0.32, toe=None, top=None):      # shelves in the middle of the room, open to both sides, w wide along x, both faces alike
    def f(K):
        a, P_ = w / 2, D.plank; [P_(K, 'side', x0, -deep - 0.01, 0, x0 + 0.03, deep + 0.01, h, wood, 0.003, axis=2) for x0 in (-a, a - 0.03)]; K.box('back', -a + 0.03, -0.01, 0.1, a - 0.03, 0.01, h - 0.03, back); K.box('toe', -a + 0.03, -deep + 0.05, 0, a - 0.03, deep - 0.05, 0.1, toe or wood); P_(K, 'top', -a - 0.005, -deep - 0.02, h - 0.03, a + 0.005, deep + 0.02, h, top or wood, 0.004, axis=0)
        for z in zs: P_(K, 'board', -a + 0.03, -deep, z - 0.025, a - 0.03, -0.01, z, wood, 0.0015, axis=0); P_(K, 'board', -a + 0.03, 0.01, z - 0.025, a - 0.03, deep, z, wood, 0.0015, axis=0)
    K.own(name, f, solid=[[-w / 2, -deep - 0.02, w / 2, deep + 0.02, h]])


def put_island(K, name, x, y, h, w, zs, things, rows, deep=0.32, rack=None):      # one of them with both sides filled; h: whoever stands before its front looks toward h
    K.put(name, x, y, h=(h + 180) % 360)
    for s, g in enumerate((h, (h + 180) % 360)):
        a = to(x, y, g, -deep + 0.045, -w / 2 + 0.04); R = Rack(K, '%s%d' % (rack, s), 'shelf', *to(x, y, g, -deep - 0.04), g, 1.0, round(w, 2)) if rack else None
        for j in reversed(range(len(zs))):
            t = rows(s, j) if callable(rows) else rows[(j + s) % len(rows)]
            if t is not None: fill(K, a, g, zs[j], w - 0.08, things[t], lambda m, s=s, j=j: m + s * 3 + j, rack=R)
        if R: R.done()


# ------------------------------------------------------------------------- tables with things laid out in rows
def parsons(K, name, w, d, h, wood, top=0.065, leg=0.13):      # a plain long table: a thick top, four square legs flush with its corners; long along y
    def f(K):
        a, b = w / 2, d / 2; [D.plank(K, 'top', x0, -b, h - top, x1, b, h, wood, 0.004, 2, axis=1) for x0, x1 in ((-a, -0.0012), (0.0012, a))]
        for x0 in (-a, a - leg):
            for y0 in (-b, b - leg): D.plank(K, 'leg', x0, y0, 0, x0 + leg, y0 + leg, h - top, wood, 0.004, 2, axis=2)
    K.own(name, f, solid=[[-w / 2, -d / 2, w / 2, d / 2, h]])


def laid(K, x, y, z, what, rack=None):      # things on a table whose middle is at x, y: what: [(prop, dx, dy, the way whoever uses it looks), or besides what it is called, its price, its color], ...]
    for n, dx, dy, h, *t in what:
        g = (h + 180) % 360 + K.rnd.uniform(-1.2, 1.2)
        if rack: rack.put(n, x + dx, y + dy, z, g, *t)
        else: K.put(n, x + dx, y + dy, z, h=g, solid=False, **(dict(tint=t[2]) if len(t) > 2 and t[2] else {}))


def sides(K, x, y, w, d, off=0.55, n=2, role='browse', heads=(90, 270)):      # where people stand at a long table: n on each long side
    for h in heads:
        for i in range(n): p = to(x, y, h, -w / 2 - off); K.mark('idle', p[0], p[1] + (i - (n - 1) / 2) * d / n, 0, h, role=role)


# ------------------------------------------------------------------------- headings, cases, pictures
HEADS = ['New fiction', 'New & noteworthy', 'Fiction', 'Mystery', 'Kids', 'Cooking', 'Travel & nature', 'History', 'Comics & manga', 'Games & puzzles', 'Bestsellers', 'Magazines', 'Gifts', 'Our staff loves', 'Cashier', 'Pick up here', 'Accessories', 'Cases', 'Power', 'Audio', 'Watches', 'Tablets', 'Phones', 'Support', 'Deals', 'Home internet', 'Build your own', 'Pick your bricks', 'New', 'Calendars', 'Plush', 'Made here']      # (the same row as in 53_interior_goods.js)
def printed_on(K, name, pts, uv, mat):      # a flat piece of one of the sheets of printed.py: pts: lower left, lower right, upper right, upper left as one looks at it
    o = K.add(name, pts, [(0, 1, 2, 3)], mat, uv=False); u = o.data.uv_layers.new(name='uv'); c = ((uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3]))
    for l in o.data.loops: u.data[l.index].uv = c[l.vertex_index]
    return o
def heading(K, word, x, y, h, z, high, out=0.003, glow=0):      # words over shelves, eight times as wide as high: x, y: a point of the wall under its middle; whoever reads it looks toward h; z: its lower edge. What the letters look like the look says (word: { ink, face, size, up }); with st_words: { art: 'st_words', text: '' } in it only the letters are drawn, otherwise there is a ground behind them (word.back)
    a, b = to(x, y, h, -out, -high * 4), to(x, y, h, -out, high * 4); return printed_on(K, 'heading', [(*a, z), (*b, z), (*b, z + high), (*a, z + high)], printed.cells('st_words')['word'][HEADS.index(word)], printed.slot(K, 'st_words', 0.5, glow))
def tinted(o, c):      # a lamp (what K.lamp gives back) in a color of its own, as bright as it was
    q = getattr(o, 'data', None)
    if getattr(q, 'energy', None) is not None: lum = lambda v: 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; c = [max(0.004, v) for v in kit.srgb(c)][:3]; q.energy *= lum(q.color) / lum(c); q.color = c
    return o


def lit_picture(K, art, x, y, h, z0, z1, w, frame, out=0.03, glow=1.2, lm=700, k=4800, tint=None):      # a picture in a flat box, lit from behind; x, y: the middle of its foot on the wall; tint: the color its light has
    a, b = to(x, y, h, 0, -w / 2 - 0.012), to(x, y, h, -out, w / 2 + 0.012); K.box('lp_box', *a, z0 - 0.012, *b, z1 + 0.012, frame, 0.002, 1); a, b = to(x, y, h, -out - 0.001, -w / 2), to(x, y, h, -out - 0.001, w / 2); K.add('lp', [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2, 3)], K.slot(art, w, z1 - z0, 0.3, glow)); q = h % 180 == 0
    if lm: o = K.lamp('panel', *to(x, y, h, -out - 0.06), (z0 + z1) / 2, lm=lm, k=k, w=w * 0.9 if q else (z1 - z0) * 0.9, d=(z1 - z0) * 0.9 if q else w * 0.9, aim=(*to(x, y, h, -3.0), (z0 + z1) / 2 - 0.5)); tint and tinted(o, tint)

def glass_box(K, x, y, z, w, d, h, edge, t=0.006):      # a case of glass that stands on something: four sides and a lid, thin bright edges
    g = K.glass('#f4fbf9'); a, b = w / 2, d / 2; V = [(x + p, y + q, r) for r in (z, z + h) for p, q in ((-a, -b), (a, -b), (a, b), (-a, b))]; K.add('case', V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], g); [K.box('case_edge', x + p - t / 2, y + q - t / 2, z, x + p + t / 2, y + q + t / 2, z + h, edge) for p in (-a, a) for q in (-b, b)]


# ------------------------------------------------------------------------- the desk where one pays
def desk(K, x0, y0, x1, y1, h, front, top, dark, tills=(), high=0.96, bag='bag_paper', role='clerk'):      # a counter from x0 to x1; whoever pays looks toward +y (h = 0) or the other way (180). tills: where along x they stand
    K.box('desk', x0, y0, 0.08, x1, y1, high - 0.04, front, 0.004); K.box('desk_t', x0 + 0.03, y0 + 0.04, 0, x1 - 0.03, y1 - 0.04, 0.08, dark); K.box('desk_top', x0 - 0.015, y0 - 0.02, high - 0.04, x1 + 0.015, y1 + 0.02, high, top, 0.005, 2); K.block(x0, y0, x1, y1, high); m = (y0 + y1) / 2; s = 1 if h == 0 else -1; near, far = (y0, y1) if s > 0 else (y1, y0)
    for i, x in enumerate(tills):
        K.put('till', x, m + s * 0.06, high, h=h, solid=False); K.put('card_reader', x + 0.02, near + s * 0.10, high, h=(h + 180) % 360, solid=False); K.mark('order', x, near - s * 0.50, high, h, at=[round(x, 3), round(near + s * 0.16, 3)]); K.mark('stand', x, far + s * 0.42, 0, (h + 180) % 360, role=role, counter=high)
        if i == 0 and bag: K.put(bag, x + 0.55, m + s * 0.12, high, h=(h + 172) % 360, solid=False)


def way(K): return lambda *p, **k: K.mark('way', 0, 0, pts=[[round(a, 3), round(b, 3)] for a, b in p], **k)


# ------------------------------------------------------------------------- ways that hold together: called last, when everything stands
def knit(K, clear=0.30, step=0.10, far=0.45):
    # The ways of a room are drawn by hand, roughly. This makes them good: points that ended up in furniture step out of it, a line that would run through something goes round it, ends that hang loose are tied to the rest, and every seat, stand, till and spot of a guest farther than `far` from a way gets a short one of its own
    import heapq, numpy as np
    from check import away
    P = K.outline or [[-K.w / 2, 0], [K.w / 2, 0], [K.w / 2, K.d], [-K.w / 2, K.d]]; x0, y0 = min(p[0] for p in P), min(p[1] for p in P); nx, ny = int((max(p[0] for p in P) - x0) / step) + 1, int((max(p[1] for p in P) - y0) / step) + 1; X, Y = np.meshgrid(x0 + np.arange(nx) * step, y0 + np.arange(ny) * step); C = away(K, X, Y); inn = np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(P, [*P[1:], P[0]]):
        if ay != by: inn ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
    C = np.where(inn, C, 0.0); door = sum(K.front['door']) / 2 if K.front else 0.0; C[(Y < 0.45) & (np.abs(X - door) < 0.6)] = 0.6; cell = lambda p: (min(ny - 1, max(0, round((p[1] - y0) / step))), min(nx - 1, max(0, round((p[0] - x0) / step)))); spot = lambda c: (round(x0 + c[1] * step, 3), round(y0 + c[0] * step, 3)); cost = 1 + 3 * np.clip((0.55 - C) / 0.55, 0, 1); NB = [(a, b, math.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    def field(S, goal=None, lim=clear):      # how far every place is from the places S, round whatever stands there, and the way back
        far_, prev, H = {}, {}, []
        for c in S: far_[c] = 0.0; H.append((0.0, c))
        heapq.heapify(H)
        while H:
            d, c = heapq.heappop(H)
            if d > far_[c]: continue
            if c == goal: break
            for a, b, l in NB:
                q = (c[0] + a, c[1] + b)
                if 0 <= q[0] < ny and 0 <= q[1] < nx and (C[q] >= lim or q == goal):
                    e = d + l * cost[q]
                    if e < far_.get(q, 1e9): far_[q] = e; prev[q] = c; heapq.heappush(H, (e, q))
        return far_, prev
    def low(p, q): n = max(2, int(math.dist(p, q) / 0.05)); return min(float(C[cell((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n))]) for i in range(n + 1))
    def trace(prev, c):      # from c back to where the field began, with as few corners as one can walk
        L = [c]
        while L[-1] in prev: L.append(prev[L[-1]])
        L = [spot(q) for q in L]; R = [L[0]]; i = 0
        while i < len(L) - 1: j = next((j for j in range(len(L) - 1, i + 1, -1) if low(L[i], L[j]) >= min(clear, *(float(C[cell(q)]) for q in L[i:j + 1]))), i + 1); R.append(L[j]); i = j
        return R
    def out(p):      # the nearest place that is free, or p itself
        c = cell(p)
        if C[c] >= clear: return tuple(p)
        B = [(math.dist(p, spot((i, j))), (i, j)) for i in range(max(0, c[0] - 9), min(ny, c[0] + 10)) for j in range(max(0, c[1] - 9), min(nx, c[1] + 10)) if C[i, j] >= clear]; return spot(min(B)[1]) if B else tuple(p)
    W = [(m, bool(m.get('staff'))) for m in K.marks if m['kind'] == 'way']; K.marks[:] = [m for m in K.marks if m['kind'] != 'way']; seg = []; moved = {}
    for m, st in W:
        Q = [tuple(p) for p in m['pts']]; Q = Q if st else [moved.setdefault(p, out(p)) for p in Q]
        for p, q in zip(Q, Q[1:]):
            if p == q: continue
            if st or low(p, q) >= 0.21: seg.append((p, q, st)); continue
            f, prev = field([cell(p)], cell(q)); L = trace(prev, cell(q)) if cell(q) in prev else None
            if L is None: print('   (no way from %s to %s)' % (p, q)); continue
            L[0], L[-1] = q, p; seg += [(a, b, st) for a, b in zip(L, L[1:]) if a != b]
    def cut(p):      # makes the point p of a line one of its ends
        for i, (a, b, st) in enumerate(seg):
            if p in (a, b): return
        i = min(range(len(seg)), key=lambda i: D_(p, seg[i])); a, b, st = seg[i]; seg[i] = (a, p, st); seg.append((p, b, st))
    def D_(p, s): (a, b, _) = s; l = math.dist(a, b) ** 2 or 1; u = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l)); return math.dist(p, (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    def foot(p, L):      # the nearest point on the lines L, on an end of one if that is close
        i = min(L, key=lambda i: D_(p, seg[i])); a, b, _ = seg[i]; l = math.dist(a, b) ** 2 or 1; u = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l)); q = (round(a[0] + (b[0] - a[0]) * u, 3), round(a[1] + (b[1] - a[1]) * u, 3)); return next((e for e in (a, b) if math.dist(e, q) < 0.18), q)
    def parts():      # which points hang together
        G = {}; [(G.setdefault(a, set()).add(b), G.setdefault(b, set()).add(a)) for a, b, _ in seg]; R = []
        while G:
            st = [next(iter(G))]; S = set(st)
            while st:
                for q in G[st.pop()]:
                    if q not in S: S.add(q); st.append(q)
            R.append(S); [G.pop(p) for p in S]
        return R
    for a, b, _ in list(seg):      # where two lines cross or touch they have a point in common
        for c, d, _ in list(seg):
            k = (b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0])
            if abs(k) < 1e-6 or {a, b} & {c, d}: continue
            t, u = ((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) / k, ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / k
            if 0 <= t <= 1 and 0 <= u <= 1: p = (round(a[0] + (b[0] - a[0]) * t, 3), round(a[1] + (b[1] - a[1]) * t, 3)); [seg.append((p, y, st)) or seg.append((x, p, st)) or seg.remove((x, y, st)) for x, y, st in [s for s in seg if D_(p, s) < 0.004 and min(math.dist(p, s[0]), math.dist(p, s[1])) > 0.004]]
    for _ in range(60):      # what still hangs apart is tied to the part with the door
        Z = parts(); main = min(Z, key=lambda S: min(math.dist(p, (door, 0.3)) for p in S))
        if len(Z) == 1: break
        L = [i for i, s in enumerate(seg) if s[0] in main]; o = min((S for S in Z if S is not main), key=lambda S: min(D_(p, seg[i]) for p in S for i in L)); st = all(s[2] for s in seg if s[0] in o); p = min(o, key=lambda p: min(D_(p, seg[i]) for i in L)); q = foot(p, L); cut(q)
        if low(p, q) >= 0.21 or math.dist(p, q) < 0.05: seg.append((p, q, st)); continue
        f, prev = field([cell(q)], cell(p), 0.20 if st else clear); T = trace(prev, cell(p)) if cell(p) in prev else [p, q]; T[0], T[-1] = p, q; seg += [(a, b, st or cell(p) not in prev) for a, b in zip(T, T[1:]) if a != b]
    for m in K.marks:      # (where one stands before sitting down, and where guests look around, is free floor)
        if m['kind'] == 'seat' and 'at' in m: m['at'] = list(out(tuple(m['at'])))
        if m['kind'] == 'idle': m['x'], m['y'] = out((m['x'], m['y']))
    for k in ('order', 'idle', 'seat', 'stand'):
        for m in [m for m in K.marks if m['kind'] == k]:
            p = tuple(m.get('at', (m['x'], m['y'])) if k == 'seat' else (m['x'], m['y'])); st = k == 'stand'; L = [i for i, s in enumerate(seg) if st or not s[2]]
            if min(D_(p, seg[i]) for i in L) <= far: continue
            q = foot(p, L)
            if low(p, q) >= (0.12 if st else 0.21): cut(q); seg.append((q, p, st and any(s[2] for s in seg if q in s[:2]))); continue
            S = {}
            for i in L: a, b, _ = seg[i]; n = max(1, int(math.dist(a, b) / step)); [S.setdefault(cell((a[0] + (b[0] - a[0]) * e / n, a[1] + (b[1] - a[1]) * e / n)), 1) for e in range(n + 1)]
            f, prev = field(list(S), cell(p), 0.20 if st else clear)
            if cell(p) not in prev: print('   (no way to %s %s at %s)' % (k, m.get('role', ''), p)); continue
            T = trace(prev, cell(p)); T[0] = p; q = foot(T[-1], L); cut(q); T[-1] = q; seg += [(a, b, False) for a, b in zip(T, T[1:]) if a != b]
    E = set((min(a, b), max(a, b), st) for a, b, st in seg if a != b); at = {}; [at.setdefault(p, []).append(s) for s in sorted(E) for p in s[:2]]
    while E:      # pieces that follow each other are one line again
        s = min(E, key=lambda s: (min(len([q for q in at[p] if q in E]) for p in s[:2]), s)); E.discard(s); L = [s[0], s[1]]
        for _ in (0, 1):
            while True:
                n = [q for q in at[L[-1]] if q in E and q[2] == s[2]]
                if len(n) != 1 or len(at[L[-1]]) != 2: break
                E.discard(n[0]); L.append(n[0][1] if n[0][0] == L[-1] else n[0][0])
            L.reverse()
        K.mark('way', 0, 0, pts=[list(p) for p in L], **(dict(staff=1) if s[2] else {}))
