# What the stores for beauty and bath in the mall have in common (rooms/m_sephora.py, m_sukoshi.py, m_lush.py ...): outlines with round corners and what stands on them (islands, tops, steps, fluted sides), shelves with a cabinet below,
# lowered pieces of ceiling with a line of light, columns, lamps let into the ceiling, mirrors with bulbs, signs, and shelves stocked the way a store does it: a few of one product side by side, then the next.
# The true outline of a store, its shell and the marks of what is for sale come from stores.py. Places are At (parts.py): a to the right as one stands before a thing, b away from one into it, c up.
import math
import parts as P, dining as D
from parts import At
TAU = math.tau


# ------------------------------------------------------------------------- outlines on the plan, counterclockwise
def rr(w, d, r, n=5, x=0.0, y=0.0):      # a rectangle with round corners, its middle at x, y. r: one radius or four (front left, front right, back right, back left)
    q = r if isinstance(r, (tuple, list)) else (r,) * 4; O = []
    for sx, sy, t, c in ((1, -1, -90, q[1]), (1, 1, 0, q[2]), (-1, 1, 90, q[3]), (-1, -1, 180, q[0])):
        c = min(c, w / 2, d / 2); m = n if c > 1e-3 else 0
        for i in range(m + 1): a = math.radians(t + 90 * i / max(1, n)); O.append((x + sx * (w / 2 - c) + c * math.cos(a) * (m > 0), y + sy * (d / 2 - c) + c * math.sin(a) * (m > 0)))
    return [p for i, p in enumerate(O) if math.dist(p, O[i - 1]) > 1e-5]


def ring(r, n=32, x=0.0, y=0.0, part=1.0, turn=0.0): return [(x + r * math.cos(turn + TAU * part * i / n), y + r * math.sin(turn + TAU * part * i / n)) for i in range(n + (part < 1))]


def normals(Q, closed=True):      # the way out at each point, longer where the outline bends
    n = len(Q); N = []
    for i in range(n):
        a, b, c = Q[i - 1] if closed or i else None, Q[i], Q[(i + 1) % n] if closed or i < n - 1 else None; U = [((q[0] - p[0]) / math.dist(p, q), (q[1] - p[1]) / math.dist(p, q)) for p, q in ((a, b), (b, c)) if p and q]; e = [(u[1], -u[0]) for u in U]; s = (sum(v[0] for v in e), sum(v[1] for v in e)); l = math.hypot(*s) or 1; s = (s[0] / l, s[1] / l); k = 1 / max(0.5, s[0] * e[0][0] + s[1] * e[0][1]); N.append((s[0] * k, s[1] * k))
    return N
def grow(Q, o, closed=True): return [(p[0] + v[0] * o, p[1] + v[1] * o) for p, v in zip(Q, normals(Q, closed))]      # the same outline o farther out


def along(Q, closed=True):      # -> its length, and f(s): the point s meters along it and the way out there
    n = len(Q); S = [0.0]; m = n if closed else n - 1
    for i in range(m): S.append(S[-1] + math.dist(Q[i], Q[(i + 1) % n]))
    def f(s):
        s = s % S[-1] if closed else min(max(s, 0), S[-1]); i = max(0, min(m - 1, next((k for k in range(m) if S[k + 1] >= s), m - 1))); p, q = Q[i], Q[(i + 1) % n]; l = S[i + 1] - S[i]; t = (s - S[i]) / l; return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), ((q[1] - p[1]) / l, -(q[0] - p[0]) / l)
    return S[-1], f


# ------------------------------------------------------------------------- what stands on an outline
def skin(A, name, Q, z0, z1, mat, closed=True, sharp=40, inside=False):      # its side, from z0 up to z1 (or z1(i): a wavy upper edge). inside: seen from within
    n = len(Q); m = n + 1 if closed else n; top = z1 if callable(z1) else lambda i: z1; s, U = 0.0, []
    for i in range(m): s += math.dist(Q[i % n], Q[(i - 1) % n]) if i else 0; U.append(s)
    V = [(*Q[i % n], z0) for i in range(m)] + [(*Q[i % n], top(i % n)) for i in range(m)]; F = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]; return A.mesh(name, V, [f[::-1] for f in F] if inside else F, mat, smooth=True, sharp=sharp, uv=[(U[i % m], v[2]) for i, v in enumerate(V)])


def plate(A, name, Q, z0, z1, mat, e=0.004, under=False, sharp=50):      # a slab, its upper edge taken off. under: it has an underside too
    n = len(Q); R = [(Q, z0), (Q, z1 - e), (grow(Q, -e * 0.3), z1 - e * 0.3), (grow(Q, -e), z1)] if e else [(Q, z0), (Q, z1)]; m = len(R); V = [(*p, z) for q, z in R for p in q]
    return A.mesh(name, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range((m - 1) * n, m * n))] + ([tuple(reversed(range(n)))] if under else []), mat, smooth=True, sharp=sharp)


def flutes(A, name, Q, z0, z1, mat, pitch=0.045, out=0.012, k=3, closed=True):      # half round ribs side by side all round it. z0 may be a function of how far along (0 to 1): ribs that end in a wave
    L, f = along(Q, closed); m = max(3, round(L / pitch)); low = z0 if callable(z0) else lambda t: z0; V, F = [], []
    for i in range(m):
        o = len(V)
        for j in range(k + 1): (x, y), (u, v) = f((i + j / k) * L / m - (1e-6 if i == m - 1 and j == k else 0)); q = out * math.sin(math.pi * j / k) ** 0.7 if 0 < j < k else 0; V += [(x + u * q, y + v * q, low((i + 0.5) / m)), (x + u * q, y + v * q, z1)]
        F += [(o + 2 * j, o + 2 * j + 2, o + 2 * j + 3, o + 2 * j + 1) for j in range(k)]
    return A.mesh(name, V, F, mat, smooth=True, sharp=75)


def isle(K, name, w, d, h, front, top, r=0.25, toe=0.09, dark=None, over=0.012, thick=0.03, ribs=0, seams=0.0, glow=None, base=None, n=6, Q=None):
    # an island as a prop, w along x and d along y, its corners round (r). ribs: how far apart the ribs of a fluted front are; seams: how wide its panels are; glow: a line of light over the floor; base: a band of metal at its foot; Q: another outline
    def f(A):
        q = grow(Q, -over) if Q else rr(w - 2 * over, d - 2 * over, max(0, r - over) if not isinstance(r, (tuple, list)) else r, n); skin(A, 'toe', grow(q, -0.045), 0, toe, dark or front)
        if glow: skin(A, 'line', grow(q, -0.036), toe - 0.014, toe - 0.002, glow)
        if base: skin(A, 'base', grow(q, 0.003), toe, toe + 0.05, base)
        flutes(A, 'front', q, toe + (0.05 if base else 0), h - thick, front, ribs, ribs * 0.28) if ribs else skin(A, 'front', q, toe, h - thick, front); plate(A, 'under', grow(q, -0.001), toe, toe + 0.001, dark or front, 0, True); plate(A, 'top', grow(q, over), h - thick, h, top)
        if seams:
            L, g = along(q); m = round(L / seams)
            for i in range(m): (x, y), (u, v) = g((i + 0.5) * L / m); a, b = -v * 0.0011, u * 0.0011; A.quad('seam', [(x - a + u * 0.0008, y - b + v * 0.0008, toe + 0.004), (x + a + u * 0.0008, y + b + v * 0.0008, toe + 0.004), (x + a + u * 0.0008, y + b + v * 0.0008, h - thick - 0.002), (x - a + u * 0.0008, y - b + v * 0.0008, h - thick - 0.002)], dark or front)
    P.own(K, name, f, solid=[[-w / 2, -d / 2, w / 2, d / 2, h]]); return name


def sentry(K, *at, h=180, mat=None):      # what stands at both sides of the door of a store and cries out when something is carried off: a slim frame with a clear pane
    frame, pane = mat or K.paint('#e9eaea', 0.35), K.glass('#eef5f6', 0.05); P.own(K, 'sentry', lambda A: (A.box('foot', -0.20, -0.09, 0, 0.20, 0.09, 0.03, frame, 0.004), [A.box('post', a - 0.016, -0.018, 0.03, a + 0.016, 0.018, 1.55, frame, 0.004, 2) for a in (-0.17, 0.17)], A.box('top', -0.186, -0.018, 1.55, 0.186, 0.018, 1.585, frame, 0.004), A.box('rail', -0.154, -0.012, 0.66, 0.154, 0.012, 0.69, frame, 0.002), A.quad('pane', [(-0.154, 0, 0.03), (0.154, 0, 0.03), (0.154, 0, 1.55), (-0.154, 0, 1.55)], pane)), solid=[[-0.20, -0.09, 0.20, 0.09, 1.58]]); [K.put('sentry', x, y, h=h) for x, y in at]


def perch(K, name, frame, pad):      # a light chair with a low back, as customers sit on where they are made up; it looks toward -y
    def f(A): [A.box('leg', a - 0.009, b - 0.009, 0, a + 0.009, b + 0.009, 0.44 if b < 0 else 0.84, frame, 0, 2, (0, b > 0)) for a in (-0.19, 0.19) for b in (-0.18, 0.18)]; A.box('seat', -0.215, -0.21, 0.435, 0.215, 0.20, 0.48, pad, 0.010); A.box('back', -0.205, 0.165, 0.62, 0.205, 0.195, 0.85, pad, 0.008)
    P.own(K, name, f, solid=[[-0.21, -0.20, 0.21, 0.20, 0.48]]); return name


def step(A, w, d, z, h, mat, r=0.02, x=0.0, y=0.0, top=None): q = rr(w, d, r, 3, x, y); skin(A, 'step', q, z, z + h - 0.012, mat); return plate(A, 'step', grow(q, 0.002), z + h - 0.012, z + h, top or mat, 0.002)      # a block on a table that lifts what stands on it


def case(K, name, w, h, zs, frame, back, board=None, deep=0.34, side=0.022, thick=0.022, base=None, led=None, lip=None, top=True, foot=0.0, clear=False):
    # a bay of a wall of shelves as a prop: w wide (its middle at 0), its back at y = 0, its boards at the heights zs. base: dict(h, deep, mat, top, doors, pull, toe): a cabinet under it that stands farther out; led: a line of light under every board; foot: where it begins if there is no cabinet; clear: boards of glass
    def f(A):
        a = w / 2; z0 = base['h'] if base else foot
        if base:
            H, G = base['h'], base.get('deep', 0.45); t = base.get('toe', 0.08); m = base.get('doors', 2); A.box('toe', -a, -G + 0.05, 0, a, 0, t, base.get('dark', frame), 0, caps=(0, 0)); A.box('body', -a, -G + 0.018, t, a, 0, H - 0.025, base['mat'], 0, caps=(1, 0)); A.box('counter', -a, -G - 0.012, H - 0.025, a, 0, H, base.get('top', base['mat']), 0.002, 0); u = w / m; R = base.get('rows', 1); hh = (H - 0.03 - t) / R
            for i in range(m):
                for j in range(R):
                    x0, x1, c0, c1 = -a + i * u + 0.0015, -a + (i + 1) * u - 0.0015, t + j * hh + 0.0015, t + (j + 1) * hh - 0.0015; A.box('door', x0, -G, c0, x1, -G + 0.018, c1, base['mat'], 0.0015, 2)
                    if base.get('pull'): (A.box('pull', x0 + 0.03, -G - 0.012, c1 - 0.030, x1 - 0.03, -G, c1 - 0.022, base['pull'], 0) if R > 1 or m == 1 else A.box('pull', *((x1 - 0.030, -G - 0.014) if i % 2 == 0 else (x0 + 0.020, -G - 0.014)), c1 - 0.26, *((x1 - 0.020, -G) if i % 2 == 0 else (x0 + 0.030, -G)), c1 - 0.06, base['pull'], 0))
        [A.box('side', x, -deep, z0, x + side, 0, h, frame, 0.0015, 2) for x in (-a, a - side)] if side else None; A.face('back', -a + side, z0, a - side, h, -0.004, back)
        if top: A.box('head', -a + side, -deep, h - 0.03, a - side, 0, h, frame, 0.0015, 0)
        for z in zs:
            if z <= z0 + 0.02: continue
            A.box('board', -a + side, -deep + 0.006, z - thick, a - side, -0.004, z, board or frame, 0.0015, 0); lip and A.box('lip', -a + side, -deep + 0.001, z - thick, a - side, -deep + 0.006, z + (0.030 if clear else 0.002), lip, 0)
        if led: [A.box('led', -a + side + 0.01, -deep + 0.03, z - 0.006, a - side - 0.01, -deep + 0.045, z - 0.0005, led, 0) for z in [*[z - thick for z in zs if z > z0 + 0.02], *([h - 0.03] if top else [])]]
    P.own(K, name, f, solid=[[-w / 2, -max(deep, base.get('deep', 0.45) if base else 0), w / 2, 0, h]]); return name


# ------------------------------------------------------------------------- ceilings, columns, lamps, mirrors, signs
def raft(K, name, Q, z, up, mat, glow=None, lm=0, k=3000, holes=()):      # a piece of ceiling that hangs lower: outline Q in the room, its underside at z, up thick. glow: a line of light that lies on its edge and shines up at the ceiling (lm in all)
    A = At(K); D.sheet(K, name, Q, list(holes), lambda u, v: (u, v, z), mat, (0, 0, -1)); skin(A, name, Q, z, z + up, mat)
    if glow: skin(A, 'line', grow(Q, -0.02), z + up, z + up + 0.012, glow)
    if lm:
        L, f = along(Q); m = max(4, round(L / 1.6))
        for i in range(m): (x, y), (u, v) = f((i + 0.5) * L / m); K.lamp('panel', x + u * 0.03, y + v * 0.03, z + up + 0.02, lm=lm / m, k=k, w=0.05 if abs(u) > abs(v) else L / m * 0.8, d=L / m * 0.8 if abs(u) > abs(v) else 0.05, aim=(x + u * 0.5, y + v * 0.5, z + up + 0.6))


def cans(K, pts, z, lm=900, k=3000, deg=60, trim=None, square=False, every=1, soft=0.8, glow=10, r=0.05, at=None):      # lamps let into the ceiling. every: only each n-th throws light of its own (n times as much): where there are many it makes no difference to the eye
    trim = trim or K.paint('#f0eee8', 0.5); n = 'can_sq' if square else 'can_rd'
    P.own(K, n, lambda A: ((A.box('rim', -0.085, -0.085, -0.006, 0.085, 0.085, 0, trim, 0.001), A.quad('lens', [(-0.055, 0.055, -0.0066), (0.055, 0.055, -0.0066), (0.055, -0.055, -0.0066), (-0.055, -0.055, -0.0066)], K.glow('#fff1de', glow))) if square else (A.turn('rim_', [[0.0, -0.004], [0.052, -0.004], [0.066, -0.006], [0.074, 0]], 0, 0, 0, trim, 16), A.quad('lens', [(0.047 * math.cos(-TAU * i / 14), 0.047 * math.sin(-TAU * i / 14), -0.0046) for i in range(14)], K.glow('#fff1de', glow)))))
    for i, (x, y) in enumerate(pts): K.put(n, x, y, z, solid=False); i % every == every // 2 and K.lamp('spot', x, y, z - 0.02, lm=lm * every, k=k, deg=deg, soft=soft, r=r, aim=at(x, y) if at else (x, y + 0.01, 0))


def brighter(K, k, up=0, kelvin=3700, z=None):      # all lamps of a room k times as strong: a store is lighter than the hall it is seen from. up: so many lumens for each square meter that shine at the ceiling from below, for lamps let into it leave it dark
    for l in K.lamps: l['lm'] = round(l['lm'] * k, 1)
    for o in getattr(K.col.get('lamps') if hasattr(K.col, 'get') else None, 'objects', ()): o.data.energy *= k
    if up:
        O = K.outline or [[-K.w / 2, 0], [K.w / 2, 0], [K.w / 2, K.d], [-K.w / 2, K.d]]; xs, ys = [p[0] for p in O], [p[1] for p in O]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); nx, ny = max(1, round((x1 - x0) / 5)), max(1, round((y1 - y0) / 5)); u, v = (x1 - x0) / nx, (y1 - y0) / ny
        inside = lambda x, y: sum((O[i][1] > y) != (O[i - 1][1] > y) and x < (O[i - 1][0] - O[i][0]) * (y - O[i][1]) / (O[i - 1][1] - O[i][1]) + O[i][0] for i in range(len(O))) % 2 == 1
        for x, y in [(x0 + (i + 0.5) * u, y0 + (j + 0.5) * v) for i in range(nx) for j in range(ny)]: inside(x, y) and K.lamp('panel', x, y, z or K.h - 0.75, lm=up * u * v, k=kelvin, w=u * 0.7, d=v * 0.7, aim=(x, y + 0.001, K.h + 1))


def grid(x0, y0, x1, y1, nx, ny): return [(x0 + (x1 - x0) * (i / (nx - 1) if nx > 1 else 0.5), y0 + (y1 - y0) * (j / (ny - 1) if ny > 1 else 0.5)) for j in range(ny) for i in range(nx)]


def column(K, x, y, w, d, h, mats, band=0.0, r=0.0, z=0.0):      # a column; with two stuffs it is striped, a band of each
    A = At(K, x, y); q = rr(w, d, r, 5); K.block(x - w / 2, y - d / 2, x + w / 2, y + d / 2, h)
    if band:
        n = round((h - z) / band); e = (h - z) / n; [skin(A, 'band', q, z + i * e, z + (i + 1) * e, mats[i % len(mats)]) for i in range(n)]
    else: skin(A, 'column', q, z, h, mats[0] if isinstance(mats, (list, tuple)) else mats)


def pill(w, h, n=8): return [(sx * (w / 2 - h / 2) + h / 2 * math.cos(math.radians(t + 180 * i / n)), h / 2 * math.sin(math.radians(t + 180 * i / n))) for sx, t in ((1, -90), (-1, 90)) for i in range(n + 1)]
def sign(A, key, a, c, w, h, b=0.0, glow=0, edge=None, deep=0.02, form=None):      # words the game writes (a look says which: key = dict(text=, face=, ink=, back=)). edge: it is a flat box with sides of that stuff; form: another outline, points round its middle
    q = form or [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; b -= 0.003      # (3 mm before what it hangs on: a pack knows places only to half a millimeter, and what lies closer shows through)
    if edge: n = len(q); A.mesh('edge', [(a + x, b - (deep if t else 0), c + z) for t in (0, 1) for x, z in q], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], edge, smooth=True, sharp=40); b -= deep
    return A.mesh('slot_' + key, [(a + x, b, c + z) for x, z in q], [tuple(range(len(q)))], A.K.slot(key, w, h, 0.5, glow), uv=[(x / w + 0.5, z / h + 0.5) for x, z in q])


def looking(A, a, c, w, h, b=0.0, frame=None, out=0.02, mark=True, form=None):      # a mirror on a wall: the game draws what is in it. form: another outline (points round its middle)
    m = A.K.paint('#eef0f0', 0.02, 1.0, name='mirror'); q = form or [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; A.quad('mirror', [(a + x, b - out * 0.7, c + z) for x, z in q], m)
    if frame: A.mold('frame', [(a + x, b, c + z) for x, z in q][::-1], (0, -1, 0), [[-0.002, 0], [-0.002, out], [0.012, out], [0.012, 0]], frame, closed=True)
    if mark: A.mark('mirror', a, b - out * 0.7, c, w=round(w, 3), hh=round(h, 3))


def bulbs(A, pts, r=0.032, k=3000, lm=0, glow=5.0):      # opal bulbs beside a mirror: pts: (a, b, c)
    n = P.own(A.K, 'bulb_%d' % round(r * 1000), lambda B: (B.turn('bulb', [[r * math.sin(math.pi * i / 7), -r * math.cos(math.pi * i / 7)] for i in range(8)], 0, 0, 0, A.K.glow('#ffe9cc', glow), 12, axis=1), B.turn('cup', [[r * 0.55, -r * 1.25], [r * 0.6, -r * 0.7]], 0, 0, 0, A.K.paint('#c9c9c6', 0.3, 1.0), 10, axis=1)))
    for a, b, c in pts: A.put(n, a, b, c, solid=False); lm and A.lamp('bulb', a, b - r - 0.03, c, lm=lm, k=k, r=r)


def line(K, x0, y0, x1, y1, z, lm, k=3000, w=0.04, aim=None, down=True):      # the light of a long thin lamp from one point to another, looking down or at a point
    L = math.dist((x0, y0), (x1, y1)); n = max(1, round(L / 3.0)); u = abs(x1 - x0) > abs(y1 - y0)
    for i in range(n): t = (i + 0.5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; K.lamp('panel', x, y, z, lm=lm / n, k=k, w=L / n * 0.96 if u else w, d=w if u else L / n * 0.96, aim=(x + aim[0], y + aim[1], z + aim[2]) if aim else None)


# ------------------------------------------------------------------------- goods. menu: [(prop, how wide it is, [colors], what it is called, its price), ...]; one that is named twice comes twice as often
def stock(K, a, h, z, w, menu, rack=None, back=0.055, rep=(1, 3), gap=(0.006, 0.03), full=1.0):      # a shelf that begins at a ([x, y], its left end as one stands before it); whoever looks at it looks toward h
    r = K.rnd; u = r.uniform(0, 0.02)
    while True:
        fit = [m for m in menu if u + m[1] <= w + 0.004]
        if not fit: return
        n, q, tints, *say = r.choice(fit); c = r.choice(tints) if tints else None
        for _ in range(r.randint(*rep)):
            if u + q > w + 0.004: break
            if r.random() < full:
                x, y = D.to(a[0], a[1], h, back, u + q / 2); g = (h + 180) % 360
                rack.put(n, x, y, z, g, say[0], say[1], c) if rack and say else K.put(n, x, y, z, h=g, solid=False, **(dict(tint=c) if c else {}))
            u += q + 0.004
        u += r.uniform(*gap)


def till(K, x, y, z, h, off=0.62, clerk=0.62, queue=0, prop='till'):      # a place to pay on a counter: x, y on its top, whoever pays looks toward h and stands off before it, the clerk behind it
    K.put(prop, *D.to(x, y, h, 0.05), z, h=h, solid=False); K.put('card_reader', *D.to(x, y, h, -0.16, 0.16), z, h=(h + 180) % 360, solid=False); p, q, s = D.to(x, y, h, -off), D.to(x, y, h, -0.10), D.to(x, y, h, clerk); K.mark('order', *p, z, h, at=[round(v, 3) for v in q]); K.mark('stand', *s, 0, (h + 180) % 360, role='clerk', counter=round(z, 2))
    for i in range(queue): K.mark('idle', *D.to(x, y, h, -off - 0.1 - 0.75 * i), 0, h, role='queue', n=i + 1)


def run(K, name, a, h, n, w, zs, menu, deep=0.34, out=0.0, rack=None, skip=(), every=1, inner=0.03, back=0.055, gap=(0.006, 0.03)):
    # n bays (props `name`, w wide, boards at zs) side by side along a wall that begins at a ([x, y], its left end as one stands before it), whoever looks at them looks toward h. menu(i, j): what is on board j of bay i (None: nothing).
    # out: how far the cabinet below stands out; rack: a letter: each bay (or each so many: every) is a rack of that name one can take things from
    for i in range(n):
        if i in skip: continue
        x, y = D.to(a[0], a[1], h, 0, (i + 0.5) * w); K.put(name, x, y, h=(h + 180) % 360); R = __import__('stores').Rack(K, '%s%d' % (rack, i), 'shelf', *D.to(x, y, h, -max(deep, out) - 0.02), h, 1.25, round(w, 2)) if rack and i % every == 0 else None
        for j in sorted(range(len(zs)), key=lambda j: abs(zs[j] - 1.25)):      # (what lies before one's eyes is named first)
            m = menu(i, j)
            if m: stock(K, D.to(a[0], a[1], h, -deep, i * w + inner), h, zs[j], w - 2 * inner, m, R, back, gap=gap)
        if R: R.done()


def lintel(K, Q, opened, H, mat, head=None):      # the wall over the glass of the open sides, as one sees it from within
    n = len(Q); z = head or K.front.get('head', 3.2)
    for i in opened:
        a, b = Q[i], Q[(i + 1) % n]; L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); D.sheet(K, 'lintel%d' % i, [[0, z], [L, z], [L, H], [0, H]], [], lambda u, v, a=a, d=d: (a[0] + d[0] * u, a[1] + d[1] * u, v), mat, (-d[1], d[0], 0))


def hall(K, Q, floor, wall, ceil, skirt=None, skirt_h=0.10, joint=None, slab=None, closed=None, H=None):      # floor, ceiling and walls of a store on the outline Q (stores.store), open where its front is. wall: a stuff, or one for some of its sides: { number: stuff, 'all': stuff }
    S = __import__('stores'); n = len(Q); plain = n == 4 and closed == [1, 2, 3]
    S.shell(K, Q, floor, wall, ceil, closed or [i for i in range(1, n)], H, skirt, skirt_h, slab, joint)
    lintel(K, Q, [i for i in range(n) if i not in (closed or [i for i in range(1, n)])], H or K.h, wall if not isinstance(wall, dict) else wall.get('all'))
    if plain:      # (one sheet, so that it can be worn where people walk: P.wear)
        import bpy
        for o in [o for o in K.col['shell'].objects if o.name.split('.')[0] == 'floor']: bpy.data.objects.remove(o)
        P.sheet(K, 'floor', min(p[0] for p in Q), 0, max(p[0] for p in Q), max(p[1] for p in Q), 0, floor)


# ------------------------------------------------------------------------- the ground floor of a department store: squares of glass counters with a clerk inside, a lit tower of shelves in the middle of each, stools and mirrors outside
HALLS = dict(nordstrom=dict(front='#f4f1ea', frame='#c9b089', top='#ffffff', tower='#fbf8f1', back='#fff6e6', signs=('fragrance', 'makeup', 'skin care', 'beauty services')), macys=dict(front='#fbfaf8', frame='#1c1c1e', top='#ffffff', tower='#17171a', back='#ffffff', signs=('FRAGRANCE', 'MAKEUP', 'SKIN CARE', 'GIFTS')))
def hall_counters(K, x0, y0, x1, y1, look='nordstrom', lm=1.0, H=None, id='Z'):
    # fills the field with as many squares as it has room for, 1.6 m between them and round them; marks for goods, seats, clerks and ways. -> the corners of the walk round them (join your ways to one of them). A look gives the words: LOOKS[0].update(beauty.hall_words(look))
    import stores as S; L = HALLS[look]; H = H or K.h; front, frame, top, tower = K.paint(L['front'], 0.35, coat=0.2), K.paint(L['frame'], 0.28, 1.0 if look == 'nordstrom' else 0.0), K.paint(L['top'], 0.25, coat=0.3), K.paint(L['tower'], 0.35); pane, dark, glass, led = K.glow(L['back'], 1.1), K.paint('#2a2724', 0.7), K.glass('#eef6f4'), K.glow('#fff4e2', 5.0)
    g = 1.6; W_, D_ = x1 - x0, y1 - y0; gy = 2.2; nx, ny = max(1, int((W_ - g) / (2.4 + g))), max(1, int((D_ - 2 * g + gy) / (2.9 + gy))); w, d = (W_ - g) / nx - g, (D_ - 2 * g - (ny - 1) * gy) / ny; c, h = 0.52, 0.96; r = K.rnd      # (more room between two rows: stools stand there back to back)
    GOLD, ROSE_, SKIN_, PALE_, NIGHT_ = ['#e6cf9f', '#c9a15e', '#f1e3cf'], ['#f0c4c8', '#e6a9b0', '#c9536a'], ['#e8c8aa', '#d3a27a', '#b57d55'], ['#ffffff', '#f4efe6', '#e2ecf0'], ['#17171a', '#1d2a4a', '#3a1c28']
    KINDS_ = [[('flacon_a', 0.25, GOLD + ROSE_[:1], 'Eau de parfum, amber', 128), ('flacon_b', 0.28, ROSE_ + GOLD, 'Eau de parfum, rose', 98), ('flacon_c', 0.25, NIGHT_ + GOLD, 'Eau de toilette', 84)], [('lip_tray', 0.27, None, 'Lipstick', 34), ('jar_low', 0.25, SKIN_ + NIGHT_[:1], 'Powder', 46), ('flacon_c', 0.25, SKIN_, 'Foundation', 48), ('box_low', 0.27, NIGHT_ + ROSE_, 'Eye palette', 58)], [('jar_low', 0.25, PALE_ + SKIN_[:1], 'Night cream', 95), ('bt_drop', 0.25, PALE_ + GOLD, 'Face serum', 88), ('bt_pump', 0.25, PALE_, 'Cleanser', 38), ('box_up', 0.26, PALE_ + GOLD[2:], 'Eye cream', 72)], [('box_low', 0.27, ROSE_ + GOLD + NIGHT_, 'Gift set', 65), ('candle_big', 0.33, PALE_ + NIGHT_, 'Scented candle', 48), ('flacon_a', 0.25, GOLD, 'Eau de parfum, amber', 128)]]
    def side(name, l):      # one side of a square: a cabinet, a glass case on it with a lit floor, a frame round the glass
        def f(A):
            a = l / 2; A.box('toe', -a + 0.03, 0.05, 0, a - 0.03, c - 0.03, 0.08, dark, 0, caps=(0, 0)); A.box('body', -a, 0.0, 0.08, a, c, 0.62, front, 0.003, caps=(1, 0)); A.box('floor', -a + 0.01, 0.01, 0.62, a - 0.01, c, 0.635, top, 0.001); A.box('back', -a, c - 0.02, 0.635, a, c, h - 0.03, front, 0.001); A.box('top', -a - 0.01, -0.01, h - 0.012, a + 0.01, c + 0.01, h, K.paint('#e4efed', 0.04, coat=1.0), 0.002)
            A.quad('pane', [(-a + 0.012, 0.012, 0.635), (a - 0.012, 0.012, 0.635), (a - 0.012, 0.012, h - 0.012), (-a + 0.012, 0.012, h - 0.012)], glass); n = max(2, round(l / 1.2)); [A.box('post', -a + (l - 0.014) * i / n, 0.0, 0.62, -a + (l - 0.014) * i / n + 0.014, 0.014, h - 0.012, frame, 0.001, 2) for i in range(n + 1)]; [A.box('rail', -a, 0.0, z, a, 0.014, z + 0.012, frame, 0.001, 0) for z in (0.62, h - 0.024)]; A.box('led', -a + 0.03, 0.02, h - 0.030, a - 0.03, 0.030, h - 0.024, led, 0)
        P.own(K, name, f); return name
    long_, short = side(id + '_long', w), side(id + '_short', d - 2 * c - 0.9); ways_ = []; k = 0
    def tw(A):      # the tower: shelves on its two long sides, lit from behind, a name on top
        a, b = w * 0.27, 0.24; A.box('base', -a, -b, 0, a, b, 0.92, tower, 0.003); A.box('head', -a, -b, 2.02, a, b, 2.42, tower, 0.003); [A.box('end', s * a - (0.03 if s > 0 else 0), -b, 0.92, s * a + (0.03 if s < 0 else 0), b, 2.02, tower, 0.002, 2) for s in (-1, 1)]
        for q in (0, 180):
            C = A.at(0, 0, 180 - q); C.face('pane', -a + 0.03, 0.92, a - 0.03, 2.02, -0.015, pane); [C.box('board', -a + 0.03, -b + 0.01, z - 0.012, a - 0.03, -0.016, z, K.paint('#e6efee', 0.05, coat=0.8), 0.001, 0) for z in (1.28, 1.64)]
    P.own(K, id + '_tower', tw)
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + g + w / 2 + i * (w + g), y0 + g + d / 2 + j * (d + gy); M = KINDS_[k % 4]; k += 1; K.put(id + '_tower', x, y)
            for q in (0, 180): K.put(long_, x, y + (-d / 2 if q == 0 else d / 2), h=180 - q); K.block(x - w / 2, *((y - d / 2, x + w / 2, y - d / 2 + c) if q == 0 else (y + d / 2 - c, x + w / 2, y + d / 2)), h)
            for s in (-1, 1):      # (the short sides leave a gap at the back through which whoever works there comes in)
                yy = y - 0.45; K.put(short, x + s * w / 2, yy, h=90 * s % 360); K.block(*sorted((x + s * w / 2, x + s * (w / 2 - c)))[:1], yy - (d - 2 * c - 0.9) / 2, max(x + s * w / 2, x + s * (w / 2 - c)), yy + (d - 2 * c - 0.9) / 2, h)
            K.block(x - w * 0.27, y - 0.24, x + w * 0.27, y + 0.24, 2.4)
            for n, (q, l, off) in enumerate(((0, w, d / 2), (180, w, d / 2), (90, d - 2 * c - 0.9, w / 2), (270, d - 2 * c - 0.9, w / 2))):
                cy = y - (0.45 if n > 1 else 0); f = lambda b, a: D.to(x, cy, q, -off + b, a); R = S.Rack(K, '%s%d%d' % (id, k - 1, n), 'case', *f(-0.03, 0), q, h, round(min(l, 1.4), 2)); stock(K, f(0, -l / 2 + 0.06), q, 0.636, l - 0.12, [m for m in M if m[0] not in ('candle_big', 'bt_pump')], R, 0.16, (1, 2), (0.02, 0.08)); R.done()
                if l > 1.3: stock(K, f(0, -l / 2 + 0.30), q, h, l * 0.42, M, None, 0.17, (1, 2), (0.03, 0.10)); K.put('test_face' if k % 2 else 'test_color', *f(0.22, l * 0.24), h, h=(q + 180) % 360, solid=False)
                if n < 2:
                    a = -l * 0.30 if n else l * 0.42; K.put('mirror_table', *f(0.24, a), h, h=(q + 180) % 360, solid=False); p = f(-0.42, a - 0.02); K.put('stool_counter', *p, h=q); K.mark('seat', *p, 0.66, q, sort='stool', role='client', at=[round(v, 3) for v in f(-0.95, a - 0.02)], id='%sS%d%d' % (id, k, n)); K.mark('stand', *D.to(x, y, q, -d / 2 + c + 0.38, a * 0.7), 0, (q + 180) % 360, role='clerk', counter=h)
                    T_ = At(K, x, y, 180 - q); [stock(K, D.to(x, y, q, -0.23, -w * 0.27 + 0.05), q, z, w * 0.54 - 0.10, M, None, 0.08, (2, 3), (0.01, 0.04)) for z in (0.92, 1.28, 1.64)]; sign(T_, 'hallword%d' % ((k - 1) % 4 + 1), 0, 2.22, w * 0.46, 0.22, -0.2405); K.lamp('panel', *D.to(x, y, q, -0.05), 1.45, lm=700 * lm, k=3500, w=w * 0.5, d=1.0, aim=(*D.to(x, y, q, -2), 1.3)); K.lamp('panel', *f(0.10, 0), h - 0.035, lm=420 * lm, k=3600, w=l * 0.95, d=0.03)
            [K.lamp('spot', x + a * w * 0.38, y + b * (d / 2 - 0.1), H - 0.05, lm=1500 * lm, k=3400, deg=50, soft=0.7, aim=(x + a * w * 0.38, y + b * (d / 2 - 0.2), h)) for a in (-1, 0, 1) for b in (-1, 1)]
    three = lambda L: [round(v, 3) for v in L]; X, Y = three(x0 + g / 2 + i * (w + g) for i in range(nx + 1)), three([y0 + 0.40] + [y0 + g + d + gy / 2 + j * (d + gy) for j in range(ny - 1)] + [y1 - 0.40]); back = three(y0 + g + d + j * (d + gy) - c - 0.45 for j in range(ny)); W2 = S.way(K); [W2(*[(a, b) for b in sorted(Y + back)]) for a in X]; [W2(*[(a, b) for a in X]) for b in Y]
    for b in back:      # whoever works there comes in through the gap, and round the tower to the front
        for i in range(nx): a, q, e = three([X[i] + g / 2 + c + 0.30, b - d + 2 * c + 0.80, X[i] + g / 2 + w - c - 0.30]); K.mark('way', 0, 0, pts=[[X[i], b], [a, b], [a, q], [e, q]], staff=1); K.mark('way', 0, 0, pts=[[a, b], [e, b]], staff=1)
    return [(a, b) for a in (X[0], X[-1]) for b in (Y[0], Y[-1])]


def hall_words(look='nordstrom'): L = HALLS[look]; return {'hallword%d' % (i + 1): dict(text=t, face='josefin' if look == 'nordstrom' else 'mont', ink='#4a3f30' if look == 'nordstrom' else '#ffffff', back=L['tower'], space=0.06) for i, t in enumerate(L['signs'])}
