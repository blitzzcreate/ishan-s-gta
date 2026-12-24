# The hall of Bellevue Square: everything in it that belongs to nobody's store. Floors of three levels, ceilings, the walls between the stores, galleries with their railings, stairs, the bodies of escalators and lifts, the
# roof with its skylights, the ways in from inside. The stores themselves are places of their own: where one is, the wall is open from pier to pier and as high as the bulkhead, and nothing stands behind it.
# All lines come from src/data/mall.json (floor plan, front lines, holes, heights of the floors, stairs, roof: measured), nothing of the plan is written down here a second time. A corrected number there moves everything that hangs on it.
#
# What one remembers of it: cream painted frames that carry a gabled roof of white corrugated sheet, a skylight along the whole ridge, much wider over the south court; the center court under a gable of its own that stands across all the
# others, with windows high in its walls, a ring of gray concrete beams and fat white air ducts on them; galleries with a band of warm wood on their edge and glass above it; floors of cream stone with bands of tan. West of the court and
# along the west concourse the ceiling is flat and white, with low skylights cut into it, and the columns are painted.
#
# The space: x to the east, y along the long concourse to the north, z up; 0, 0, 0 is the middle of the center court, on the floor of level 1. The floors go up and down from there by up to 0.90, level 2 always 5.40 above level 1.
# The hall is cut into arms, rectangles that cover all of it and do not overlap. Every thing belongs to a cell, `<arm>.<level>`: so only what can be seen needs to be drawn, and places keep to a millimeter although the whole is 300 m long.
import json, math, os
from pathlib import Path
import kit, parts as P
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

DATA = json.loads(Path(os.environ.get('MALL') or Path(__file__).resolve().parents[3] / 'src' / 'data' / 'mall.json').read_text()); ROOF = json.loads(Path(os.environ['MALLROOF']).read_text()) if 'MALLROOF' in os.environ else DATA['roof']; ARMS = DATA['arms']
STAIRS = [s for s in DATA['stairs'] if 'flights' in s]; TOWER = next(e for e in DATA['elevators'] if 'poly' in e)      # stairs whose flights and landings were measured one by one; the lift of glass in the center court
Z = {1: 0.0, 2: 5.4, 3: 10.4}      # the floors in the center court
HEAD = {1: 4.2, 2: 4.0, 3: 2.6}      # how high a store's opening is, from its own floor
SLAB = 0.60      # from the floor of level 2 down to the ceiling of level 1
FLAT = {2: ROOF['flat'], 3: 2.9}      # the flat ceiling over a floor
COVER = 9.36      # the ceiling of level 2 where level 3 lies over it
DEEP = 0.30      # how far a pier reaches back beside a store's opening
GATE = 3.2      # how high the glass at the entrances is
BAND, BEAM = 0.565, 0.70      # an open edge of a gallery: so far down goes the band of wood, so high is the beam of concrete under it
UP, DOWN = Vector((0, 0, 1)), Vector((0, 0, -1))


# ------------------------------------------------------------------------- plane geometry
def signed(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
def ccw(p): p = [(float(a[0]), float(a[1])) for a in p]; return p if signed(p) > 0 else p[::-1]
def sides(p): return list(zip(p, p[1:] + p[:1]))
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def mid(p): return tuple(sum(q[i] for q in p) / len(p) for i in (0, 1))
def mix(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
def within(x, y, p):      # is a point inside an outline (asked a million times: written to be quick)
    if not p: return False
    c = False; ax, ay = p[-1][0], p[-1][1]
    for q in p:
        bx, by = q[0], q[1]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: c = not c
        ax, ay = bx, by
    return c
def cross(a, b, lines):      # where a line from a to b meets others -> how far along it (0 to 1), with its two ends
    t = {0.0, 1.0}; ux, uy = b[0] - a[0], b[1] - a[1]
    for (px, py), (qx, qy) in lines:
        vx, vy = qx - px, qy - py; d = ux * vy - uy * vx
        if abs(d) < 1e-9: continue
        s, r = ((px - a[0]) * vy - (py - a[1]) * vx) / d, ((px - a[0]) * uy - (py - a[1]) * ux) / d
        if 1e-4 < s < 1 - 1e-4 and -1e-6 < r < 1 + 1e-6: t.add(round(s, 6))
    return sorted(t)
def arm_of(x, y): return next((n for n, (x0, y0, x1, y1) in ARMS.items() if x0 <= x < x1 and y0 <= y < y1), None) or min(ARMS, key=lambda n: max(ARMS[n][0] - x, x - ARMS[n][2], 0) + max(ARMS[n][1] - y, y - ARMS[n][3], 0))
EDGES = sorted({(a, b) for r in ARMS.values() for a, b in sides(rect(*map(float, r)))})


class Ground:      # how high the floor of a level lies: boxes (the first one that holds a point counts), in them flights of a few steps and ramps
    def __init__(G, n):
        G.n = n; G.boxes = [(f['box'], float(f['z'])) for f in DATA['floors'][str(n)] if f.get('id') != 'n1_corner']; G.steps = [dict(s, k=1 if s['axis'] == 'y' else 0) for s in DATA['steps'] if s['level'] == n]; G.ramps = []
        for s in G.steps: a, b = s['lane']; lo, hi = sorted((s['low'], s['high'])); s['poly'] = rect(a, lo, b, hi) if s['k'] else rect(lo, a, hi, b)
        for r in DATA['ramps']:      # (one that stands askew lies between two openings, and its ends are their edges, x = const: so it is level along those)
            if r['level'] != n: continue
            (ax, ay, _), (bx, by, _) = r['low'], r['high']; dx, dy = bx - ax, by - ay; l = math.hypot(dx, dy); w = r['w'] / 2; askew = min(abs(dx), abs(dy)) > 0.05 * l; e = (w + 0.6) * l / abs(dx) if askew else 0; ox, oy = (0, e) if askew else (-dy / l * w, dx / l * w); G.ramps.append(dict(r, askew=askew, k=0 if askew or abs(dx) > abs(dy) else 1, poly=ccw([(ax - ox, ay - oy), (bx - ox, by - oy), (bx + ox, by + oy), (ax + ox, ay + oy)]), on=[] if askew else ccw([(bx - ox + dx / l * e_, by - oy + dy / l * e_) for e_ in (0, 1.2)] + [(bx + ox + dx / l * e_, by + oy + dy / l * e_) for e_ in (1.2, 0)])))      # (on: the 1.2 m beyond its upper end, where it goes on level if the floor there still lies lower)
        G.lines = [e for b, _ in G.boxes for e in sides(rect(*b))] + [e for q in G.steps + G.ramps for e in sides(q['poly']) + sides(q.get('on', []))]
    def piece(G, x, y):      # what one stands on there
        for i, s in enumerate(G.steps):
            if within(x, y, s['poly']): return ('s', i)
        for i, r in enumerate(G.ramps):
            if within(x, y, r['poly']) or within(x, y, r['on']) and G.box(x, y) < r['high'][2] - 0.05: return ('r', i)
        return ('b', next((i for i, (b, _) in enumerate(G.boxes) if b[0] <= x <= b[2] and b[1] <= y <= b[3]), len(G.boxes) - 1))
    def high(G, p, x, y):      # the height of a piece there. On steps: of the line over their front edges
        k, i = p
        if k == 'b': return G.boxes[i][1]
        q = G.steps[i] if k == 's' else G.ramps[i]; (a, za), (b, zb) = ((q['low'], q['z'][0]), (q['high'], q['z'][1])) if k == 's' else ((q['low'][q['k']], q['low'][2]), (q['high'][q['k']], q['high'][2])); return za + (zb - za) * min(1, max(0, ((x, y)[q['k']] - a) / (b - a)))
    def box(G, x, y): return next((z for b, z in G.boxes if b[0] <= x <= b[2] and b[1] <= y <= b[3]), G.boxes[-1][1])
    def __call__(G, x, y): return G.high(G.piece(x, y), x, y)
G1, G2, G3 = Ground(1), Ground(2), Ground(3); GR = {1: G1, 2: G2, 3: G3}


class Level:      # one floor: where one can walk (its outline without what stands in it), the openings in it, what is in its walls
    def __init__(L, d):
        L.n = d['level']; L.g = GR[L.n]; L.outer = [ccw(c['outer']) for c in d['concourse']]; L.holes = [ccw(h['poly']) for h in d['holes']]; L.islands = [q for c in d['concourse'] for h in c.get('holes', []) for q in [ccw(h)] if not any(abs(signed(q) - signed(p)) < 1 and math.dist(mid(q), mid(p)) < 0.5 for p in L.holes)]; L.fronts, L.rooms, L.doors, L.stores = d['fronts'], d['rooms'], [e for e in d['entrances'] if e.get('into') == 'concourse'], d['stores']
        L.solids, L.gaps = [[(min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q), q) for q in M] for M in (L.islands, L.holes)]
    def floor(L, x, y): return any(within(x, y, p) for p in L.outer) and not L.on(L.solids, x, y)
    def hole(L, x, y): return L.on(L.gaps, x, y)
    def on(L, M, x, y): return any(a <= x <= c and b <= y <= d and within(x, y, p) for a, b, c, d, p in M)
    def edges(L): return [(b, a) for p in L.outer for a, b in sides(p)] + [(a, b) for p in L.islands for a, b in sides(p)]      # the walls around it, each from left to right as one stands before it


class Zone:      # one stretch of the roof. u: across the ridge, from it; v: along it
    def __init__(Q, d): Q.__dict__.update(d); Q.k = 1 if d['along'] == 'x' else 0; Q.lo, Q.hi = ((d['y0'], d['y1']) if Q.k else (d['x0'], d['x1'])); Q.v0, Q.v1 = ((d['x0'], d['x1']) if Q.k else (d['y0'], d['y1'])); Q.panel = Q.panel or 99.0; Q.half = max(Q.hi - Q.mid, Q.mid - Q.lo); Q.glass = min(Q.glass, Q.half); Q.spans = d.get('spans') or [[Q.v0, Q.v1]]; Q.well = d.get('well', 0)
    def has(Q, x, y): return Q.x0 <= x <= Q.x1 and Q.y0 <= y <= Q.y1
    def uv(Q, x, y): return (y - Q.mid, x) if Q.k else (x - Q.mid, y)
    def at(Q, u, v, z): return (v, Q.mid + u, z) if Q.k else (Q.mid + u, v, z)
    def deck(Q, u): return Q.ridge - Q.slope * abs(u)
    def low(Q, u): a, b = Q.under; return a + (b - a) * min(1.0, abs(u) / Q.half)      # the lower edge of a frame
    def sort(Q, x, y): u, v = Q.uv(x, y); return 'sky' if abs(u) < Q.glass and any(a < v < b for a, b in Q.spans) else 'panel' if abs(u) > Q.panel else 'deck'      # what one sees over a place
    def high(Q, w, x, y): return Q.deck(Q.uv(x, y)[0]) + (0.14 if w == 'sky' else -0.30 if w == 'panel' else 0)
    def lines(Q): bends = [Q.mid + s * w for w in {0.0, Q.glass, Q.panel} if w < 90 for s in (1, -1) if Q.lo < Q.mid + s * w < Q.hi]; ends = [e for s in Q.spans for e in s if Q.v0 < e < Q.v1]; return sides(rect(Q.x0, Q.y0, Q.x1, Q.y1)) + [(Q.at(b - Q.mid, Q.v0, 0)[:2], Q.at(b - Q.mid, Q.v1, 0)[:2]) for b in bends] + [(Q.at(Q.lo - Q.mid, e, 0)[:2], Q.at(Q.hi - Q.mid, e, 0)[:2]) for e in ends]
ZONES = [Zone(d) for d in ROOF['zones']]; COURT = next(q for q in ZONES if q.id == 'court')
def zone_at(x, y): return next((q for q in ZONES if q.has(x, y)), None)


def panes():      # the skylights, as the light of the day comes in: one long one for each side of a ridge and each stretch within an arm
    out = []
    for q in ZONES:
        for a, b in q.spans if q.glass > 0.1 else []:
            stops = sorted({a, b, *[r[i] for r in ARMS.values() for i in ((0, 2) if q.k else (1, 3)) if a < r[i] < b]})
            for v0, v1 in zip(stops, stops[1:]):
                if v1 - v0 > 1: out += [dict(quad=[[round(c, 3) for c in q.at(u, v, q.deck(u) + 0.10)] for u, v in ((s * 0.03, v0 + 0.1), (s * 0.03, v1 - 0.1), (s * q.glass, v1 - 0.1), (s * q.glass, v0 + 0.1))], sky=1) for s in (1, -1)]
    return out
XS, YS = [[p[i] for l in DATA['levels'] for c in l['concourse'] for p in c['outer']] for i in (0, 1)]
ROOM = dict(w=202.0, d=290.0, h=21.5, front=False, box=(min(XS) - 0.6, min(YS) - 0.6, max(XS) + 0.6, max(YS) + 0.6), air=(2.2, 1.35), panes=panes(), suns=[[223.1, 44]])      # suns: the glass overhead is clear, the sun of the day falls through it


class Shell:      # Collects what is built by cell, surface and name, and makes one mesh of each at the end: ten thousand small things of their own would take Blender minutes
    def __init__(S, K): S.K, S.B, S.moving = K, {}, []
    def add(S, cell, name, mat, V, F, uv, nor=None):      # uv: in meters, one for each point; nor: one for each point, where edges are to look round
        b = S.B.setdefault((cell, name, mat.name, bool(nor)), [mat, [], [], [], []]); n = len(b[1]); b[1] += [tuple(v) for v in V]; b[2] += [tuple(n + i for i in f) for f in F]; b[3] += uv; b[4] += nor or []
    def face(S, cell, name, mat, q, toward, uv=None):      # a flat piece that is seen from the side `toward` points to
        q = [Vector(p) for p in q]; n = sum(((q[i] - q[0]).cross(q[i + 1] - q[0]) for i in range(1, len(q) - 1)), Vector((0, 0, 0)))
        if n.length < 1e-7: return
        if n.dot(Vector(toward)) < 0: q = q[::-1]; uv = uv and uv[::-1]; n = -n
        S.add(cell, name, mat, q, [tuple(range(len(q)))], uv or S.lie(q, n))
    def lie(S, q, n): k = max(range(3), key=lambda i: abs(n[i])); return [((p[1] if n.x > 0 else -p[1]), p[2]) if k == 0 else ((-p[0] if n.y > 0 else p[0]), p[2]) if k == 1 else (p[0], p[1] if n.z > 0 else -p[1]) for p in q]      # how a picture lies on it: upright on walls, along x and y on what lies
    def bar(S, cell, name, mat, a, b, w, h, up=UP, ends=(0, 0), skip=''):      # a straight piece from a to b, w wide and h high (up: which way is up for it); skip: sides nobody sees: t top, b bottom, l, r; ends: which of its ends are closed
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        if L < 1e-4: return
        d.normalize(); s = d.cross(Vector(up)).normalized(); u = s.cross(d); w, h = w / 2, h / 2; V, F, T = [], [], []
        for k, n, e in (('t', u, s), ('r', s, -u), ('b', -u, -s), ('l', -s, u)):      # (n: which way it looks, e: across it)
            if k in skip: continue
            o, i = (h, w) if k in 'tb' else (w, h); m = len(V); V += [a + n * o - e * i, a + n * o + e * i, b + n * o + e * i, b + n * o - e * i]; F.append((m, m + 1, m + 2, m + 3)); T += [(0, 0), (2 * i, 0), (2 * i, L), (0, L)]
        for p, on, e in ((a, ends[0], -s), (b, ends[1], s)):
            if on: m = len(V); V += [p - e * w - u * h, p + e * w - u * h, p + e * w + u * h, p - e * w + u * h]; F.append((m, m + 1, m + 2, m + 3)); T += [(0, 0), (2 * w, 0), (2 * w, 2 * h), (0, 2 * h)]
        for j, f in enumerate(F): i = V[f[0]] + V[f[2]] - a - b; n = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]]); F[j] = f if n.dot(i) > 0 else f[::-1]      # (each side looks away from the middle)
        S.add(cell, name, mat, V, F, T)
    def block(S, cell, name, mat, x0, y0, z0, x1, y1, z1, skip='', ends=(1, 1)): S.bar(cell, name, mat, ((x0 + x1) / 2, (y0 + y1) / 2, z0), ((x0 + x1) / 2, (y0 + y1) / 2, z1), abs(x1 - x0), abs(y1 - y0), (0, 1, 0), ends, skip)
    def tube(S, cell, name, mat, pts, r, n=6):      # a round bar along a line of points
        pts = [Vector(p) for p in pts]; V, N, T = [], [], []; t = 0; m = n + 1
        for i, p in enumerate(pts):
            d = ((pts[min(i + 1, len(pts) - 1)] - p).normalized() + (p - pts[max(i - 1, 0)]).normalized()).normalized(); s = d.cross(UP if abs(d.z) < 0.95 else Vector((1, 0, 0))).normalized(); u = s.cross(d); t += (p - pts[i - 1]).length if i else 0
            for j in range(m): a = 2 * math.pi * j / n; q = s * math.cos(a) + u * math.sin(a); V.append(p + q * r); N.append(tuple(q)); T.append((r * a, t))
        F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(pts) - 1) for j in range(n)]; a, b, c = (V[i] for i in F[0][:3]); S.add(cell, name, mat, V, F if (b - a).cross(c - a).dot(Vector(N[F[0][0]])) > 0 else [f[::-1] for f in F], T, N)
    def area(S, level, key, look, z, outlines, more=(), up=True, jump=None, lay=None):      # Everything flat or sloping that covers a floor plan, in one go. key(x, y): which piece lies there (None: none); look(key): its name and surface; z(key, x, y): its height; outlines, more: all lines that bound something; jump(lower, higher, at the lower, at the higher): name and surface of the upright piece between two of different height (from what height on; what windows are in it at a place); lay(key, arm, x, y): where in its picture a point lies, in meters
        V, E = [], []
        for p in outlines: n = len(V); V.extend(Vector(q) for q in p); E.extend((n + i, n + (i + 1) % len(p)) for i in range(len(p)))
        for a, b in [*EDGES, *more]: n = len(V); V.extend((Vector(a), Vector(b))); E.append((n, n + 1))
        W, _, T, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4); by, side = {}, {}
        for t in T:
            a, b, c = (W[i] for i in t); m = (a + b + c) / 3; r = (b - a).cross(c - a)
            if abs(r) < 1e-5: continue
            t = tuple(t) if r > 0 else tuple(t)[::-1]; k = key(m.x, m.y)
            if k is not None: by.setdefault((arm_of(m.x, m.y), k), []).append(t if up else t[::-1])
            if jump: [side.setdefault((min(i, j), max(i, j)), []).append((k, m)) for i, j in sides(t)]
        for (arm, k), L in by.items(): name, mat = look(k); ids = sorted({i for t in L for i in t}); at = {i: j for j, i in enumerate(ids)}; S.add('%s.%d' % (arm, level), name, mat, [(W[i].x, W[i].y, z(k, W[i].x, W[i].y)) for i in ids], [tuple(at[i] for i in t) for t in L], [lay(k, arm, W[i].x, W[i].y) if lay else (W[i].x, W[i].y if up else -W[i].y) for i in ids])
        for (i, j), L in side.items():
            if len(L) != 2 or L[0][0] == L[1][0] or L[0][0] is None or L[1][0] is None: continue
            (k, m), (q, o) = L; p = [[z(e, *W[v]) for v in (i, j)] for e in (k, q)]
            if max(abs(a - b) for a, b in zip(*p)) < 0.004: continue
            if sum(p[0]) > sum(p[1]): k, m, q, o = q, o, k, m; p = p[::-1]
            w = jump(k, q, m, o)
            if not w: continue
            f = W[i] / 2 + W[j] / 2; d = (m - o) if up else (o - m); c = f + d.normalized() * 0.05; lo, hi = [min(a, b) for a, b in zip(*p)], [max(a, b) for a, b in zip(*p)]
            if callable(w[1]): w[1](level, W[i], W[j], lo, hi, d.normalized()); continue      # (somebody else builds it)
            if len(w) > 2: lo = [max(a, w[2]) for a in lo]      # (only from some height on)
            for z0, z1 in ([] if len(w) < 4 else w[3](f.x, f.y)) + [(1e9, 1e9)]:      # (windows in it: what is under each, then over it)
                h = [min(a, z0) for a in hi]
                if max(h[0] - lo[0], h[1] - lo[1]) > 0.004: S.face('%s.%d' % (arm_of(c.x, c.y), level), w[0], w[1], [(*W[i], lo[0]), (*W[j], lo[1]), (*W[j], max(lo[1], h[1])), (*W[i], max(lo[0], h[0]))], (d.x, d.y, 0))
                lo = [max(a, z1) for a in lo]
    def done(S):      # (what has one name in a cell is one thing, even of two colors of stone: the light on it is then worked out in one piece)
        A = P.At(S.K, 0, 0, 180); M = {}; [M.setdefault((cell if cell[-1] != '3' or cell in ('C.3', 'E.3') else 'E.3', name, turned), []).append(v) for (cell, name, _, turned), v in S.B.items()]      # (level 3 has two arms only)
        for (cell, name, _), L in M.items():
            V, F, uv, nor = [], [], [], []
            for _, v, f, u, n in L: k = len(V); V += v; F += [tuple(k + i for i in q) for q in f]; uv += u; nor += n
            o = A.mesh(name, V, F, [q[0] for q in L], nor=nor or None, uv=uv); len(L) > 1 and o.data.polygons.foreach_set('material_index', [i for i, q in enumerate(L) for _ in q[2]]); o['cell'] = cell; o['z0'] = GR[int(cell[-1])].box(sum(v[0] for v in V) / len(V), sum(v[1] for v in V) / len(V)); px = FINE.get(name.rstrip('0123456789'), 1.0) * (1.5 if cell[0] == 'C' else 1.0)
            if px != 1: o['px'] = px
            if len(L) > 1: o['one'] = 1
            if name.startswith('shade'): o['shade'] = 1
        S.B = {}
FINE = dict(sensor=0.05, sticker=0.05, mat=0.5, mat_edge=0.05, portal=0.4, show_frame=0.1, show_foot=0.2, show_box=0.8, pit=0.7, pit_wall=0.7, pit_ceiling=0.6, pit_thing=0.4, pit_ring=0.3, pit_door=0.05, soffit=0.5, slab=0.9, rim=0.05, panel_glass=0.5, panel_joint=0.1, floor=0.8, flat=0.8, over=0.8, reveal=0.6, edge=0.7, bulkhead=0.8, pane=0.02, sky=0.02, window=0.02, light=0.02, button=0.02, clamp=0.02, glazing=0.04, joint=0.04, rail=0.08, handrail=0.08, post=0.08, belt=0.08, mullion=0.08, gate=0.1, bar=0.25, vent=0.2, grille=0.2, skirt=0.2, sill=0.3, cap=0.3, cheek_top=0.2, cheek_in=0.3, deck_=0.3, comb=0.2, plate=0.3, frame=0.5, purlin=0.4, head=0.5, column=0.7, body=0.5, beam=0.7, base=0.3, pipe=0.3)      # how finely the light on a thing is kept, against that on the floor: on glass not at all, on thin bars hardly


def handrail(S, cell, mat, pts, h=0.90):      # two round rails over one another on posts, along a line of points on the floor; at its ends the upper one bends down to the lower one
    pts = [Vector(p) for p in pts]; a, b = pts[0], pts[-1]; d, e = (pts[0] - pts[1]).normalized() * 0.12, (pts[-1] - pts[-2]).normalized() * 0.12; up = lambda p, z: p + Vector((0, 0, z)); S.tube(cell, 'handrail', mat, [up(a, h - 0.28), up(a + d, h - 0.21), up(a + d, h - 0.07), up(a, h), *[up(p, h) for p in pts[1:-1]], up(b, h), up(b + e, h - 0.07), up(b + e, h - 0.21), up(b, h - 0.28), *[up(p, h - 0.28) for p in pts[1:-1]][::-1], up(a, h - 0.28)], 0.021)
    for p, q in zip(pts, pts[1:]):
        n = max(1, math.ceil((q - p).length / 1.7)); [S.tube(cell, 'post', mat, [p + (q - p) * i / n, up(p + (q - p) * i / n, h)], 0.021) for i in range(0 if p is a else 1, n + 1) if q is not b or i < n or (q - p).length > 0.5]


def build(K):
    S = Shell(K); L1, L2, L3 = [Level(d) for d in DATA['levels']]; cell = lambda n, x, y: '%s.%d' % (arm_of(x, y), n)
    # ------------------------------------------------------------------------- surfaces
    cream = K.mat('tile_jura', tint='#f7f6f3', rough=0.4); golden = K.mat('tile_jura', tint='#a48362', rough=0.4); tan = K.mat('tile_jura', tint='#f5ece4', rough=0.4); plaster = K.paint('#f2ebdc', 0.85, name='plaster_'); frame = K.paint('#e9dcbe', 0.6, name='frame_'); lime = K.paint('#b9ad9a', 0.55, name='lime_'); white = K.paint('#f4efe2', 0.7, name='white_'); deck = K.mat('deck_ribs', tint='#f4eddd')
    concrete = K.mat('concrete_wall', tint='#ffffff'); beam_ = K.mat('concrete_wall', tint='#ffffff', turn=90); rim = K.paint('#a9c6ba', 0.55, name='rim_'); sea = K.paint('#5d93a6', 0.85, name='sea_'); sea['back'] = '#90a6ab'; wood = K.mat('wood_oak', tint='#f0c47e'); maple = K.mat('wood_oak', tint='#ebc49d'); cherry = K.mat('wood_oak', tint='#ce8e59'); foot_ = K.paint('#8c8880', 0.7, name='foot_'); redwood = K.mat('ceiling_wood', tint='#bc6c24'); pipe = K.mat('deck_ribs', tint='#fbf7ee', size=0.42); steel = K.paint('#b9b9b6', 0.32, 1.0, name='steel_'); dark = K.paint('#2a2724', 0.5, name='dark_'); tread = K.mat('tile_gray', tint='#bab5ab'); slate = K.paint('#77736c', 0.7, name='tread_'); rubber = K.paint('#151515', 0.6, name='rubber_'); glass = K.glass('#f2faf7'); bulb = K.glow('#ffe9c8', 4.0)

    # ------------------------------------------------------------------------- where what is
    TA, TB, TC, TD = [tuple(p) for p in TOWER['poly']]; tower = ccw([TA, TB, TC, TD]); shaft = ccw([TA, TB, mix(TB, TC, 0.58), mix(TA, TD, 0.58)])      # the lift tower stands in a notch of level 2; before its long side the two cabins go up and down, behind them the floors reach in
    def snug(p):      # Where a side of level 3 runs a hand's breadth beside a wall of level 2, it is taken to that wall (and a little into it): else a strip of its low underside hangs before the fronts there, or a slit goes up to the roof beside it
        q = [list(v) for v in p]
        for i, (a, b) in enumerate(sides(p)):
            for c, d in L2.edges():
                u, v = max(min(a[0], b[0]), min(c[0], d[0])), min(max(a[0], b[0]), max(c[0], d[0]))
                if abs(a[1] - b[1]) < 0.01 and abs(c[1] - d[1]) < 0.01 < abs(c[1] - a[1]) < 0.3 and v - u > 1: q[i][1] = q[(i + 1) % len(p)][1] = c[1] + (-0.05 if L2.floor((u + v) / 2, c[1] + 0.1) else 0.05)
        return [tuple(v) for v in q]
    cove = next((ccw(s['poly']) for s in L3.stores if s['id'] == 'kids_cove'), []); cover = [snug(p) for p in L3.outer + [ccw(s['poly']) for s in L3.stores if s.get('poly') and within(*mid(s['poly']), rect(-20, -40, 60, 40))]]      # level 3 lies over these: its walk, its stores, the playground
    over = lambda x, y: any(within(x + e, y + g, p) for p in cover for e, g in ((0, 0), (0.03, 0.03), (-0.03, -0.03))); lift = lambda x, y: within(x, y, shaft); hole2 = lambda x, y: L2.hole(x, y) or lift(x, y); open3 = lambda x, y: (L3.floor(x, y) or bool(cove) and within(x, y, cove)) and not lift(x, y)      # open3: where one stands on level 3 under the roof
    def lid(x, y):      # what one sees over a place of level 2
        if not L2.floor(x, y) and not open3(x, y): return None
        if over(x, y) and not hole2(x, y): return ('over',) if L2.floor(x, y) else None
        q = zone_at(x, y); return (ZONES.index(q), q.sort(x, y), q.uv(x, y)[0] > 0) if q else ('flat', G2.piece(x, y)[1] if G2.piece(x, y)[0] == 'b' else next((i for i, (b, _) in enumerate(G2.boxes) if b[0] <= x <= b[2] and b[1] <= y <= b[3]), 0))
    def lid3(x, y):      # and over one of level 3
        if not open3(x, y) or hole2(x, y) or not over(x, y): return None
        q = zone_at(x, y); return (ZONES.index(q), q.sort(x, y), q.uv(x, y)[0] > 0) if q else ('flat3',)
    def high(k, x, y): return COVER if k[0] == 'over' else Z[3] + FLAT[3] if k[0] == 'flat3' else G2.boxes[k[1]][1] + FLAT[2] if k[0] == 'flat' else ZONES[k[0]].high(k[1], x, y)
    HOOD = 13.2      # over the playground of level 3 hangs a round white ceiling, lower than the roof
    def ceil(n, x, y):
        if n == 3 and cove and within(x, y, cove): return HOOD
        k = lid(x, y) if n == 2 else lid3(x, y) if n == 3 else None; return G2(x, y) - SLAB if n == 1 else high(k, x, y) if k else COVER if n == 2 else Z[3] + FLAT[3]      # how high the ceiling is there
    roofed = lambda x, y: (lid(x, y) or ('over',))[0] != 'over' or lid3(x, y) is not None      # over these places one looks up at the roof, or a flat ceiling of its own
    BENDS = [e for q in ZONES for e in q.lines()]; COVERS = [e for p in cover + [shaft] for e in sides(p)]; SILLS = [((w['wall'][1] - 0.3, s), (w['wall'][1] + 0.3, s)) if w['wall'][0] == 'x' else ((s, w['wall'][1] - 0.3), (s, w['wall'][1] + 0.3)) for w in ROOF.get('windows', []) for s in (w['a'], w['b'])]; LINES = {1: EDGES + G1.lines + G2.lines, 2: EDGES + G2.lines + BENDS + COVERS + SILLS, 3: EDGES + BENDS + COVERS}
    CUT = {}      # a floor with a long hole in it is made of strips: left of the hole, right of it, and what lies between
    for n, (x0, y0, x1, y1) in ARMS.items():
        k = 0 if y1 - y0 > x1 - x0 else 1; v = sorted({round(p[k], 2) for h in L2.holes if len(h) < 12 for p in h if x0 - 0.1 <= p[0] <= x1 + 0.1 and y0 - 0.1 <= p[1] <= y1 + 0.1}); CUT[n] = (k, [a for i, a in enumerate(v) if not i or a - v[i - 1] > 1.6])
    region = lambda x, y: (lambda arm: sum((x, y)[CUT[arm][0]] > v for v in CUT[arm][1]))(arm_of(x, y)); strip = [((v, r[1]), (v, r[3])) if k == 0 else ((r[0], v), (r[2], v)) for n, (k, L) in CUT.items() for r in [ARMS[n]] for v in L]

    # ------------------------------------------------------------------------- floors: cream limestone in stones 38 cm wide that lie across the way one walks, so what is in it begins and ends at a multiple of that. Along the concourses a weave: golden strips one stone wide across it every 2.1 m, each shifted against the last, and pale tan bands
    # along it every 1.85 m that run through the golden ones. In the courts and before the large stores wide stripes, golden and cream, cut by long seams at which the two change places, with a cream border along the stores
    ROW = 0.38; WIDE = [(1, 'S3', (-20, -152, 34, -112.8), 1), (2, 'S3', (-20, -152, 34, -112.8), 1), (1, 'C', (-19.8, -14.4, 23.4, 20), 0), (1, 'N2', (-24, 106.8, 23.7, 129), 1), (2, 'N2', (-24, 121.4, 23.7, 129), 1), (1, 'E', (60.8, -33, 92, 20), 0), (2, 'E', (60.8, -33, 92, 20), 0), (1, 'S2', (-20, -92.4, 34, -78.8), 1), (2, 'S2', (-20, -94.4, 34, -86), 1)]      # where the stripes are: level, arm, from x, y to x, y, the axis along which they follow each other
    TURN = (2, 1, 2, 2, 2, 1, 1, 2, 2, 2, 1, 1); BORDER = 0.9      # how many stones wide they are, golden and cream by turns
    SEAMS = [[(-6, -126.0), (2.6, -126.1), (5.5, -127.7), (8.0, -129.2), (9.6, -131.2), (10.6, -133.5), (11.2, -137), (11.5, -152)], [(1.0, -112.8), (1.4, -117.4), (4.2, -119.5), (6.3, -122.4), (8.2, -126.0), (8.9, -129.5), (9.6, -131.2)], [(9.0, -112.8), (10.2, -117.4), (11.4, -118.6), (15, -121.6)], [(-19.8, -7.6), (-13, -6), (-6, -3.2), (0, 1.2), (1.8, -0.6), (6, -6), (8, -14.4)], [(-19.8, 5), (-14, 3.2), (-7, 2.2), (-2.8, 2.6), (2, 8), (4, 20)],
        [(1, -14.4), (9, -4), (13.7, 8), (23.4, 12)], [(-24, 108), (-13, 109), (-5, 107.6), (1, 112), (5.5, 121), (6, 129)], [(-10, 129), (-6, 121.5), (0.5, 117), (6, 115)], [(60.8, 3.5), (66, 5.6), (72, 1), (81, -6), (92, -9.5)], [(63, -9.5), (70, -4), (79, 6), (86, 14), (88, 20)], [(-10, -80), (1, -82), (6, -86), (15, -89)]]
    SWAP = []
    for q in SEAMS: a, b = q[0], q[-1]; e = [(a[0] - 60, a[1]), (b[0] - 60, b[1])] if abs(b[1] - a[1]) > abs(b[0] - a[0]) else [(a[0], a[1] - 60), (b[0], b[1] - 60)]; SWAP.append(q + e[::-1])      # (what lies on one side of a seam, as an outline)
    def stripes(lo, hi):      # where each stripe begins, and whether it is cream
        v, i, out = math.ceil(lo / ROW - 1e-6), 0, []
        while v * ROW < hi: out.append((round(v * ROW, 3), i % 2)); v += TURN[i % len(TURN)]; i += 1
        return out
    RUN = [stripes(r[k], r[k + 2]) for _, _, r, k in WIDE]; import bisect, random; rnd = random.Random(7)
    def wide(n, x, y): return next((i for i, (m, a, r, _) in enumerate(WIDE) if m == n and r[0] <= x < r[2] and r[1] <= y < r[3] and arm_of(x, y) == a), None)
    def reach(L, arm):      # how far a level's floor goes within an arm: x from, to, y from, to
        x0, y0, x1, y1 = ARMS[arm]; q = [(x, y) for i in range(int((x1 - x0) / 0.7)) for j in range(int((y1 - y0) / 0.7)) for x, y in [(x0 + 0.7 * i + 0.35, y0 + 0.7 * j + 0.35)] if L.floor(x, y)]; return [f(p[i] for p in q) + e for i in (0, 1) for f, e in ((min, -0.35), (max, 0.35))] if q else None
    ALONG = [(-57, -41, -20, 15), (-101, -11, -79, 21), (23.7, -33, 60.8, 20), (-60, 51.5, -20, 72)]      # here one walks east and west: everything lies turned by a quarter
    def turned(n, x, y): w = wide(n, x, y); return WIDE[w][3] == 0 if w is not None else any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in ALONG)
    weave = []      # level, x0, y0, x1, y1, which stone (1 golden, 2 pale tan)
    def reach(L, arm):      # how far a level's floor goes within an arm: x from, to, y from, to
        x0, y0, x1, y1 = ARMS[arm]; q = [(x, y) for i in range(int((x1 - x0) / 0.7)) for j in range(int((y1 - y0) / 0.7)) for x, y in [(x0 + 0.7 * i + 0.35, y0 + 0.7 * j + 0.35)] if L.floor(x, y)]; return [f(p[i] for p in q) + e for i in (0, 1) for f, e in ((min, -0.35), (max, 0.35))] if q else None
    for n, L in ((1, L1), (2, L2)):
        for arm in ARMS:
            q = reach(L, arm)
            for t in (0, 1) if q else ():      # t: turned; u runs along the golden strips, v from one to the next
                (a0, a1), (b0, b1) = (q[2:], q[:2]) if t else (q[:2], q[2:]); at = (lambda u, v: (v, u)) if t else (lambda u, v: (u, v)); put = lambda u0, v0, u1, v1, k: weave.append((n, *at(u0, v0), *at(u1, v1), k)); mine = lambda u, v: (lambda x, y: L.floor(x, y) and arm_of(x, y) == arm and wide(n, x, y) is None and turned(n, x, y) == bool(t))(*at(u, v)); j = math.ceil(b0 / ROW) + 1; i = 0
                while j * ROW < b1 - 0.5:      # the golden ones, every third place on the grid left out now and then
                    u = a0 + 0.55 * ((i * 7) % 6) - 0.6
                    while u < a1:
                        w = rnd.choice((2.5, 3.0, 3.6, 4.2, 5.0))
                        if mine(u + w / 2, (j + 0.5) * ROW) and rnd.random() < 0.78: put(max(u, a0), j * ROW, min(u + w, a1), (j + 1) * ROW, 1)
                        u += w + rnd.choice((1.2, 1.8, 2.4, 3.2))
                    j += (5, 6, 5, 6, 6)[i % 5]; i += 1
                k, u = 0, a0 + 0.7
                while u < a1 - 0.6:      # the pale ones: one ends some 2.5 m after its neighbor has begun
                    v = b0 - 4 + (k * 5.2) % 10.4
                    while v < b1:
                        w = ROW * rnd.choice((16, 18, 20, 22)); v = round(v / ROW) * ROW; m = int(w / 2.66)
                        for e in range(m): mine(u + 0.19, v + 2.66 * (e + 0.5)) and put(u, v + 2.66 * e, u + 0.38, min(v + 2.66 * (e + 1) if e < m - 1 else v + w, b1), 2)
                        v += w + ROW * rnd.choice((6, 8, 10))
                    k += 1; u += 1.85
    SLATE = []      # round the head and the foot of every escalator the floor is gray slate: level, outline
    for e in DATA['escalators']:
        for p, q in ((e['from'], e['to']), (e['to'], e['from'])):
            if p[2] < -2: continue
            l = math.dist(p[:2], q[:2]); d = ((p[0] - q[0]) / l, (p[1] - q[1]) / l); at = lambda s, o: (p[0] + d[0] * s - d[1] * o, p[1] + d[1] * s + d[0] * o); SLATE.append((2 if p[2] > 4 else 1, ccw([at(-0.4, -1.1), at(1.9, -1.1), at(1.9, 1.1), at(-0.4, 1.1)])))
    def ledge(n, a, b, lo, hi, d):      # where one part of a floor ends high over the next (before the cafe toward Macy's): clad in upright oak, a foot of steel, an edge of cream stone
        c = cell(n, (a.x + b.x) / 2 + d.x * 0.1, (a.y + b.y) / 2 + d.y * 0.1); at = lambda p, z, e: (p.x + d.x * e, p.y + d.y * e, z)
        for name, mat, z0, z1, e in (('curb', steel, 0, 0.12, 0.0), ('band', wood, 0.12, hi[0] - lo[0] - 0.12, 0.03), ('curb', cream, hi[0] - lo[0] - 0.12, hi[0] - lo[0], 0.05)): S.face(c, name, mat, [at(a, lo[0] + z0, e), at(b, lo[1] + z0, e), at(b, lo[1] + z1, e), at(a, lo[0] + z1, e)], (d.x, d.y, 0))
        S.face(c, 'curb', cream, [at(a, hi[0], 0.05), at(b, hi[1], 0.05), at(b, hi[1], 0.0), at(a, hi[0], 0.0)], UP); S.face(c, 'curb', dark, [at(a, hi[0] - 0.12, 0.05), at(b, hi[1] - 0.12, 0.05), at(b, hi[1] - 0.12, 0.02), at(a, hi[0] - 0.12, 0.02)], DOWN)
    for L in (L1, L2):
        W_ = [d for d in weave if d[0] == L.n]; lines = [e for r in ALONG for e in sides(rect(*r))] + [e for n, p in SLATE if n == L.n for e in sides(p)] + list(strip) + L.g.lines + [e for d in W_ for e in sides(rect(*d[1:5]))]; near = []
        for i, (n, arm, r, k) in enumerate(WIDE):
            if n != L.n: continue
            lines += sides(rect(*r)) + [((r[0], v), (r[2], v)) if k else ((v, r[1]), (v, r[3])) for v, _ in RUN[i][1:]]
            for a, b in L.edges():
                l = math.dist(a, b); m = mix(a, b, 0.5)
                if l > 0.3 and r[0] - 1 < m[0] < r[2] + 1 and r[1] - 1 < m[1] < r[3] + 1: d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); near.append((a, b)); lines.append(tuple((c[0] + d[1] * BORDER + d[0] * e, c[1] - d[0] * BORDER + d[1] * e) for c, e in ((a, -BORDER), (b, BORDER))))
        inside = lambda a, b: any(m == L.n and r[0] - 1 <= (a[0] + b[0]) / 2 <= r[2] + 1 and r[1] - 1 <= (a[1] + b[1]) / 2 <= r[3] + 1 for m, _, r, _ in WIDE); lines += [e for q in SEAMS for e in zip(q, q[1:]) if inside(*e)]
        by = {}      # (which lines of the weave lie near a place)
        for d in W_: [by.setdefault((a, b), []).append(d) for a in range(int(d[1] // 4), int(d[3] // 4) + 1) for b in range(int(d[2] // 4), int(d[4] // 4) + 1)]
        def border(x, y, near=near):      # closer to a store than the stripes go
            for a, b in near:
                l2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2; t = min(1, max(0, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / l2))
                if math.hypot(a[0] + (b[0] - a[0]) * t - x, a[1] + (b[1] - a[1]) * t - y) < BORDER - 0.004: return True
            return False
        def key(x, y, L=L, by=by):
            if not L.floor(x, y) or L.hole(x, y) or L.n == 2 and lift(x, y): return None
            p = L.g.piece(x, y)
            if p[0] == 's': return None      # (steps are built one by one)
            if any(n == L.n and within(x, y, q) for n, q in SLATE): return p, 3, region(x, y), turned(L.n, x, y)
            w = wide(L.n, x, y)
            if w is None: t = max([d[5] for d in by.get((int(x // 4), int(y // 4)), []) if d[1] < x < d[3] and d[2] < y < d[4]] or [0]) if p[0] == 'b' or L.n == 2 else 0
            elif border(x, y): t = 0
            else: R_ = RUN[w]; t = R_[max(0, bisect.bisect_right(R_, ((x, y)[WIDE[w][3]], 9)) - 1)][1] == 0; t = int(t != (sum(within(x, y, q) for q in SWAP) % 2 == 1))
            return p, t, region(x, y), turned(L.n, x, y)
        S.area(L.n, key, lambda k: ('ramp', tread) if k[0][0] == 'r' and not L.g.ramps[k[0][1]]['askew'] and L.n == 1 else ('floor%d' % k[2], (cream, golden, tan, slate)[k[1]]), lambda k, x, y, g=L.g: g.high(k[0], x, y), L.outer + L.islands + L.holes + [shaft], lines, lay=lambda k, arm, x, y: (y, -x) if k[3] else (x, y), jump=lambda k, q, m, o, g=L.g: ('ledge', ledge) if L.n == 2 and k[0][0] == q[0][0] == 'b' and g.high(q[0], o.x, o.y) - g.high(k[0], m.x, m.y) > 0.6 else ('curb', tread))
    S.area(3, lambda x, y: 0 if open3(x, y) and L2.hole(x, y) else None, lambda k: ('over', plaster), lambda k, x, y: COVER, L3.outer + ([cove] if cove else []) + [shaft] + L2.holes, up=False)      # (where level 3 reaches out over an opening of level 2)
    S.area(3, lambda x, y: (0 if L3.floor(x, y) else 1) if open3(x, y) else None, lambda k: ('floor', (cream, sea)[k]), lambda k, x, y: Z[3], L3.outer + ([cove] if cove else []) + [shaft])
    def bridge(x, y):      # does level 2 span from one gallery to the other there: an opening before and behind, no more than 9 m away
        k = 1 if arm_of(x, y)[0] in 'NSV' else 0; far = lambda s: any(L2.hole(x + (0 if k else s * d), y + (s * d if k else 0)) for d in (0.6, 1.5, 3, 4.5, 6, 7.5, 9)); return far(1) and far(-1)
    S.area(1, lambda x, y: (G2.piece(x, y), region(x, y), bridge(x, y)) if L1.floor(x, y) and not hole2(x, y) else None, lambda k: ('ceiling%d' % k[1], redwood if k[2] else plaster), lambda k, x, y: G2.high(k[0], x, y) - SLAB, L1.outer + L1.islands + L2.holes + [shaft], strip + G2.lines, up=False, jump=lambda *_: ('ceiling_step', plaster))
    for f in DATA['floors']['1']:      # One small corner of the floor came into the plan when the light had been worked out: it is laid over the gap as a thing of its own, so that the floor beside it keeps its light. (Next time all of it is lit anew, this and its twin in Ground may go)
        if f.get('id') == 'n1_corner': x0, y0, x1, y1 = f['box']; S.face('N1.1', 'patch', cream, [(x1, y0, f['z']), (x1, y1, f['z']), (x0, y1, f['z'])], UP)
    for h in L1.holes:      # where it goes down from level 1: the walls of the shaft, the floor at its foot, and what lies there: under the west walk Macy's store for the home, under the south court the doors to the garage
        x, y = mid(h); c = cell(1, x, y); foot = min([e[k][2] for e in DATA['escalators'] for k in ('from', 'to') if within(*mix(e['from'][:2], e['to'][:2], 0.5), h)] or [-5.0]); S.face(c, 'pit', cream, [(*p, foot) for p in h], UP); x0, x1, y0, y1 = [f(p[k] for p in h) for k in (0, 1) for f in (min, max)]; home = arm_of(x, y)[0] == 'W'; head = foot + 2.9
        for a, b in sides(h):
            low = head if home and max(a[0], b[0]) < x0 + 0.1 else foot; l = math.dist(a, b); o = ((b[1] - a[1]) / l * 0.006, -(b[0] - a[0]) / l * 0.006); T = cross(a, b, G1.lines)      # (o: a hair behind the face of the beam)
            for u, v in zip(T, T[1:]):
                if (v - u) * l > 0.01: p, q = mix(a, b, u), mix(a, b, v); z0, z1 = [G1(*[g + w * 30 for g, w in zip(mix(p, q, e), o)]) - BAND - BEAM + 0.05 for e in (0.01, 0.99)]; p, q = [(g[0] + o[0], g[1] + o[1]) for g in (p, q)]; S.face(c, 'pit_wall', plaster, [(*p, low), (*q, low), (*q, z1), (*p, z0)], (-o[0], -o[1], 0))
        if not home:
            for v, o in ((y0, 1), (y1, -1)):      # dark doors of glass in either end
                at = lambda u, w, e: (x + u, v + o * e, foot + w); S.face(c, 'pit_door', K.paint('#3a4146', 0.1, name='pane_'), [at(-1.8, 0, 0.02), at(1.8, 0, 0.02), at(1.8, 2.4, 0.02), at(-1.8, 2.4, 0.02)], (0, o, 0)); [S.bar(c, 'gate', dark, at(u, 0, 0.03), at(u, 2.4, 0.03), 0.09, 0.08, (0, o, 0)) for u in (-1.8, -0.9, 0, 0.9, 1.8)]; [S.bar(c, 'gate', dark, at(-1.85, w, 0.03), at(1.85, w, 0.03), 0.08, 0.10) for w in (0.06, 1.0, 2.38)]
            continue
        a, b, X, m = y0 - 3.1, y1 + 3.1, x0 - 11.0, (y0 + y1) / 2; F = lambda name, mat, q, to: S.face(c, name, mat, q, to); box = lambda mat, u, v, z, w, d, t: S.block(c, 'pit_thing', mat, u - w / 2, v - d / 2, foot + z, u + w / 2, v + d / 2, foot + z + t)
        F('pit', cream, [(X, a, foot), (x0, a, foot), (x0, b, foot), (X, b, foot)], UP); F('pit_ceiling', white, [(X, a, head), (x0, a, head), (x0, b, head), (X, b, head)], DOWN)
        for q, to in ((((X, a), (X, b)), (1, 0, 0)), (((X, a), (x0, a)), (0, 1, 0)), (((X, b), (x0, b)), (0, -1, 0)), (((x0, a), (x0, y0)), (-1, 0, 0)), (((x0, y1), (x0, b)), (-1, 0, 0))): F('pit_wall', plaster, [(*q[0], foot), (*q[1], foot), (*q[1], head), (*q[0], head)], to)
        for u in (x0 - 2.0, x0 - 5.0, x0 - 8.0):
            for v in (m - 3.6, m, m + 3.6): F('light', bulb, [(u - 0.3, v - 0.3, head - 0.01), (u + 0.3, v - 0.3, head - 0.01), (u + 0.3, v + 0.3, head - 0.01), (u - 0.3, v + 0.3, head - 0.01)], DOWN); K.lamp('spot', u, v, head - 0.03, lm=2600, k=3300, deg=120, soft=0.8)
        ring = lambda r: [(x0 - 3.4 + r * math.cos(t), m + r * math.sin(t), foot + 0.006) for t in [math.pi * i / 16 for i in range(33)]]; R0, R1 = ring(2.1), ring(2.45); [F('pit_ring', tread, [R0[i], R1[i], R1[i + 1], R0[i + 1]], UP) for i in range(32)]
        linen, blue, gray_ = K.paint('#f1efe9', 0.9, name='linen_'), K.paint('#8ea6bd', 0.9, name='blue_'), K.paint('#6d6a66', 0.8, name='gray_')
        for u, v, top in ((x0 - 3.4, m, blue), (x0 - 7.6, m - 3.4, linen), (x0 - 7.6, m + 3.2, gray_)):      # beds, their heads to the west
            box(maple, u, v, 0.0, 2.15, 1.65, 0.28); box(linen, u, v, 0.28, 2.08, 1.60, 0.26); box(top, u + 0.32, v, 0.42, 1.50, 1.72, 0.15); box(maple, u - 1.12, v, 0.0, 0.08, 1.75, 1.25); [box(linen, u - 0.80, v + e, 0.54, 0.42, 0.62, 0.14) for e in (-0.38, 0.38)]
        for e in (-0.86, 0.86): [S.bar(c, 'gate', white, (x0 - 3.4 + g, m + e, foot), (x0 - 3.4 + g, m + e, foot + 2.05), 0.05, 0.05, (1, 0, 0)) for g in (-1.1, 1.1)]; S.bar(c, 'gate', white, (x0 - 4.5, m + e, foot + 2.05), (x0 - 2.3, m + e, foot + 2.05), 0.05, 0.05)
        for v in (m - 3.6, m + 3.6): box(gray_, x0 - 5.0, v, 0.0, 0.55, 0.55, 2.9)      # columns
        for z in (0.5, 1.0, 1.5, 2.0): S.block(c, 'pit_thing', maple, X, a + 0.4, foot + z, X + 0.38, b - 0.4, foot + z + 0.04); [box((linen, blue, gray_, maple)[(i * 7 + round(z * 4)) % 4], X + 0.2, a + 0.8 + i * 0.62, z + 0.04, 0.28, 0.34 + (i * 5 % 3) * 0.06, 0.16 + (i * 3 % 4) * 0.05) for i in range(int((b - a - 1.2) / 0.62))]      # shelves with cushions and boxes
    for G, n in ((G1, 1), (G2, 2)):      # the flights of three or six steps, and a hand rail at each of their ends
        for s in G.steps:
            k = s['k']; (a, b), d = s['lane'], 1 if s['high'] > s['low'] else -1; w = abs(s['high'] - s['low']) / max(1, s['n'] - 1); at = lambda u, v, z: (v, u, z) if k else (u, v, z); c = cell(n, *at(s['low'], (a + b) / 2, 0)[:2]); h = (s['z'][1] - s['z'][0]) / s['n']
            for i in range(s['n']):
                u, z = s['low'] + d * w * i, s['z'][0] + h * i; S.face(c, 'riser', tread, [at(u, a, z), at(u, b, z), at(u, b, z + h), at(u, a, z + h)], at(-d, 0, 0))
                if i < s['n'] - 1: S.face(c, 'step', tread, [at(u, a, z + h), at(u, b, z + h), at(u + d * w, b, z + h), at(u + d * w, a, z + h)], UP); [S.face(c, 'riser', tread, [at(u, v, s['z'][0]), at(u + d * w, v, s['z'][0]), at(u + d * w, v, z + h), at(u, v, z + h)], at(0, e, 0)) for v, e in ((a, -1), (b, 1))]; [S.face(c, 'riser', tread, [at(u, v, z + h), at(u + d * w, v, z + h), at(u + d * w, v, H), at(u, v, H)], at(0, -e, 0)) for v, e in ((a, -1), (b, 1)) for q in [at(u + d * w / 2, v + e * 0.08, 0)[:2]] if (L1, L2)[n - 1].floor(*q) for H in [G(*q)] if H > z + h + 0.01]      # (where the floor beside it is higher already: its side)
            for v in (a + 0.12, b - 0.12): handrail(S, c, steel, [at(s['low'] - d * 0.35, v, s['z'][0]), at(s['low'], v, s['z'][0] + h * 0.5), at(s['high'], v, s['z'][1]), at(s['high'] + d * 0.35, v, s['z'][1])])
        for r in G.ramps:      # beside them a ramp of gray stone between low curbs, steel rails on both sides
            if r['askew']: continue
            (ax, ay, az), (bx, by, bz) = r['low'], r['high']; l = math.hypot(bx - ax, by - ay); d = ((bx - ax) / l, (by - ay) / l); c = cell(n, (ax + bx) / 2, (ay + by) / 2)
            for e in (r['w'] / 2 - 0.07, -r['w'] / 2 + 0.07): p, q = [(x - d[1] * e, y + d[0] * e, z) for x, y, z in ((ax, ay, az), (bx, by, bz))]; S.bar(c, 'curb', tread, (*p[:2], p[2] - 0.19), (*q[:2], q[2] - 0.19), 0.14, 0.62, ends=(1, 1), skip='b'); handrail(S, c, steel, [p, q])

    # ------------------------------------------------------------------------- the ways in from the street and from the bridges: a dark frame and clear panes, seen from both sides. Where the doors are it is open, 2.40 wide and 2.70 high: they move, so the page puts them in
    black_ = K.paint('#1b1a1a', 0.35, name='black_'); bronze_ = K.paint('#a48f74', 0.14, 1.0, name='bronze_'); pale_ = K.paint('#cfccc3', 0.45, name='pale_'); taupe = K.paint('#85806f', 0.45, name='taupe_'); alu = K.paint('#b4b5b1', 0.35, 0.6, name='alu_'); bronze = K.paint('#3b3631', 0.4, 0.5, name='dbronze_'); mat_ = K.paint('#2f2e2c', 0.95, name='mat_'); green = K.glow('#58e08c', 2.5); sticker = K.paint('#ecebe6', 0.6, name='sticker_')
    TOPS = dict(bridge_west_main=2.63, bridge_southwest=3.7)      # how high the glass goes at the bridges; elsewhere up to the beam at 3.98
    def gateway(L, f, p, q, d, n):      # A way in, p, q: its left and right end as seen from inside. On level 1 one or more pairs of sliding doors (the page's own, 2.40 wide, 2.70 high) stand side by side in a portal of gray brown metal, with glass in pale steel bars beside them; what is over the head of the portal is glass that belongs to the outer wall. On level 2, where the bridges to the garage come in, the doors are shut and part of the hall
        l = math.dist(p, q); c = cell(L.n, *[v + w * 0.05 for v, w in zip(mix(p, q, 0.5), n)]); z = f.get('z', L.g(*mix(p, q, 0.5))); at = lambda s, h, e=0.0: (p[0] + d[0] * s + n[0] * e, p[1] + d[1] * s + n[1] * e, z + h); face_ = (*n, 0); wall = lambda s, t: K.solid.append(dict(wall=[[round(v, 3) for v in at(s, 0)[:2]], [round(v, 3) for v in at(t, 0)[:2]]], z0=round(z, 3), z1=round(z + 3.2, 3)))
        post = lambda s, a, b, w=0.06, mat=pale_, e=0.0, h=0.12: S.bar(c, 'post', mat, at(s, a, e), at(s, b, e), w, h, face_); rung = lambda s, t, h, e=0.06, mat=pale_, k=0.0, w=0.12: S.bar(c, 'post', mat, at(s, h, k), at(t, h, k), w, e); pane = lambda s, t, a, b: S.face(c, 'pane', glass, [at(s, a), at(t, a), at(t, b), at(s, b)], face_)
        def grid(s, t, a, b, wide=0.98, high=1.05):      # glass in bars, from s to t, from a to b
            if t - s < 0.06: return
            m = max(1, round((t - s) / wide)); k = max(1, round((b - a) / high)); [post(s + (t - s) * i / m, a, b, 0.07 if i in (0, m) else 0.045) for i in range(m + 1)]; [rung(s, t, a + (b - a) * i / k, 0.07 if i in (0, k) else 0.045) for i in range(k + 1)]; pane(s, t, a, b); wall(s, t)
        if L.n == 1:
            k = 3 if l > 11 else 2 if l > 8 else 1; free = [(max(0.02, m - 1.2), min(l - 0.02, m + 1.2)) for i in range(k) for m in [l / 2 + 3.4 * (i - (k - 1) / 2)]]; P0, P1 = max(0.0, free[0][0] - 0.38), min(l, free[-1][1] + 0.38); H = GATE
            grid(0.0, P0, 0.0, H); grid(P1, l, 0.0, H)
            for s, t in ((P0, free[0][0]), (free[-1][1], P1)): t - s > 0.03 and [S.bar(c, 'portal', taupe, at((s + t) / 2, 0, 0.10), at((s + t) / 2, H, 0.10), t - s, 0.44, face_), wall(s, t)]
            S.bar(c, 'portal', taupe, at(P0, 2.96, 0.10), at(P1, 2.96, 0.10), 0.44, 0.48, ends=(1, 1)); S.bar(c, 'portal', bronze_, at(P0, 2.71, 0.10), at(P1, 2.71, 0.10), 0.40, 0.02)
            for (_, s), (t, _) in zip(free, free[1:]): grid(s, t, 0.0, 2.70, 0.9, 0.95); S.face(c, 'sticker', sticker, [at((s + t) / 2 + u, 1.42 + v, 0.012) for u, v in ((-0.11, 0), (0.11, 0), (0.11, 0.30), (-0.11, 0.30))], face_)
            if f['id'] in ('northwest', 'south'):      # (these two are plain doors under a canopy: over them the wall goes on)
                top = ceil(1, *at(l / 2, 0, 0.1)[:2]) - z; S.face(c, 'wall', plaster, [at(0, H, 0.07), at(l, H, 0.07), at(l, top, 0.07), at(0, top, 0.07)], face_); S.face(c, 'wall', plaster, [at(0, H, -0.12), at(l, H, -0.12), at(l, H, 0.07), at(0, H, 0.07)], DOWN)
            for s, t in free:
                m = (s + t) / 2; S.bar(c, 'sensor', black_, at(m - 0.13, 2.80, 0.37), at(m + 0.13, 2.80, 0.37), 0.06, 0.08, ends=(1, 1)); S.bar(c, 'sill', steel, at(s, 0.004, 0.0), at(t, 0.004, 0.0), 0.30, 0.008)
                if f['id'] != 'southwest': S.face(c, 'mat', mat_, [at(s - 0.1, 0.006, 0.40), at(t + 0.1, 0.006, 0.40), at(t + 0.1, 0.006, 2.80), at(s - 0.1, 0.006, 2.80)], UP); [S.bar(c, 'mat_edge', steel, at(*a), at(*b), 0.04, 0.012) for a, b in (((s - 0.12, 0.004, 0.38), (t + 0.12, 0.004, 0.38)), ((s - 0.12, 0.004, 2.82), (t + 0.12, 0.004, 2.82)), ((s - 0.12, 0.004, 0.38), (s - 0.12, 0.004, 2.82)), ((t + 0.12, 0.004, 0.38), (t + 0.12, 0.004, 2.82)))]
        else:
            plain = f['id'] == 'bridge_west_main'; H = TOPS.get(f['id'], 3.98); m = l / 2; W, h, frame_ = (1.95, 2.30, bronze) if plain else (1.60, 2.62, taupe); s0, s1 = 0.0, l
            if f['id'] == 'bridge_southwest': s0, s1 = sorted(((-62.4 - p[1]) / d[1], (-58.1 - p[1]) / d[1])); m = (s0 + s1) / 2      # (the bridge comes in beside the middle: the rest of this end is wall)
            for s, t in ((s0, m - W), (m + W, s1)): grid(s, t, 0.0, H, 1.25 if plain else 0.98, 1.32 if plain else 1.25)
            grid(m - W, m + W, h, H, 0.98, 1.25); wall(m - W, m + W)
            for s in (m - W + 0.11, m + W - 0.11): S.bar(c, 'portal', frame_, at(s, 0, 0.08), at(s, h, 0.08), 0.22, 0.40, face_)
            S.bar(c, 'portal', frame_, at(m - W, h - 0.11, 0.08), at(m + W, h - 0.11, 0.08), 0.40, 0.22, ends=(1, 1)); leaf_ = bronze if plain else alu
            if plain: S.bar(c, 'portal', wood, at(m - W - 0.03, h + 0.02, 0.09), at(m + W + 0.03, h + 0.02, 0.09), 0.44, 0.05, ends=(1, 1)); [S.bar(c, 'portal', wood, at(s, 0, 0.09), at(s, h, 0.09), 0.05, 0.44, face_) for s in (m - W - 0.02, m + W + 0.02)]
            a, b = m - W + 0.22, m + W - 0.22; w = (b - a) / 4
            for i in range(4):      # four leaves of glass, the two in the middle slide
                s, t, e = a + w * i, a + w * (i + 1), 0.05 if i in (1, 2) else 0.0; [post(u, 0.02, h - 0.22, 0.07, leaf_, e, 0.045) for u in (s + 0.035, t - 0.035)]; [rung(s, t, y, g, leaf_, e, 0.045) for y, g in ((0.11, 0.18), (1.02, 0.07), (h - 0.27, 0.09))]; pane(s, t, 0.1, h - 0.24); S.face(c, 'sticker', sticker, [at((s + t) / 2 + u, 1.40 + v, e + 0.012) for u, v in ((-0.07, 0), (0.07, 0), (0.07, 0.16), (-0.07, 0.16))], face_)
            S.face(c, 'mat', mat_, [at(m - W, 0.006, 0.40), at(m + W, 0.006, 0.40), at(m + W, 0.006, 2.60), at(m - W, 0.006, 2.60)], UP); S.bar(c, 'sensor', black_, at(m - 0.13, h + 0.10, 0.12), at(m + 0.13, h + 0.10, 0.12), 0.06, 0.08, ends=(1, 1))
            top = ceil(2, *at(l / 2, 0, 0.1)[:2]) - z
            if H < top - 0.1 and f['id'] != 'bridge_west_middle': S.face(c, 'wall', plaster, [at(0, H, 0.07), at(l, H, 0.07), at(l, top, 0.07), at(0, top, 0.07)], face_); S.face(c, 'wall', plaster, [at(0, H, -0.05), at(l, H, -0.05), at(l, H, 0.07), at(0, H, 0.07)], DOWN)
            for s, t, r in ((0.0, s0, 1), (s1, l, -1)):
                if t - s > 0.05: S.face(c, 'wall', plaster, [at(s, 0, 0.07), at(t, 0, 0.07), at(t, H, 0.07), at(s, H, 0.07)], face_); S.face(c, 'base', foot_, [at(s, 0, 0.082), at(t, 0, 0.082), at(t, 0.16, 0.082), at(s, 0.16, 0.082)], face_); u = t if r > 0 else s; S.face(c, 'wall', plaster, [at(u, 0, -0.05), at(u, 0, 0.07), at(u, H, 0.07), at(u, H, -0.05)], (d[0] * r, d[1] * r, 0)); wall(s, t)
        # a green sign that says EXIT, hung from the ceiling some meters before the doors, to be read from both sides
        m, e, y = l / 2, 4.2, 2.95 if L.n == 1 else 2.85; top = ceil(L.n, *at(m, 0, e)[:2]) - z
        if l > 4:
            for s in (-0.18, 0.18): S.bar(c, 'post', steel, at(m + s, y + 0.12, e), at(m + s, top, e), 0.012, 0.012)
            S.bar(c, 'sensor', black_, at(m - 0.27, y, e), at(m + 0.27, y, e), 0.035, 0.24, ends=(1, 1))
            for g in (1, -1):
                for x, G_ in enumerate((((0, 0, 0, 6), (0, 6, 4, 6), (0, 3, 3, 3), (0, 0, 4, 0)), ((0, 0, 4, 6), (0, 6, 4, 0)), ((2, 0, 2, 6),), ((0, 6, 4, 6), (2, 0, 2, 6)))):
                    for u0, v0, u1, v1 in G_:
                        a, b = [(m + g * ((x - 1.5) * 0.115 + (u - 2) * 0.018), y + (v - 3) * 0.022, e + g * 0.021) for u, v in ((u0, v0), (u1, v1))]; k = math.hypot(b[0] - a[0], b[1] - a[1]); o = ((b[1] - a[1]) / k * 0.009, -(b[0] - a[0]) / k * 0.009); S.face(c, 'light', green, [at(a[0] + o[0], a[1] + o[1], a[2]), at(b[0] + o[0], b[1] + o[1], b[2]), at(b[0] - o[0], b[1] - o[1], b[2]), at(a[0] - o[0], a[1] - o[1], a[2])], (n[0] * g, n[1] * g, 0))
        K.panes.append(dict(a=[round(v, 3) for v in p], b=[round(v, 3) for v in q], z0=round(z + 0.1, 3), z1=round(z + (4.3 if L.n == 1 else TOPS.get(f['id'], 4.3)), 3), id=f['id']))

    # ------------------------------------------------------------------------- walls
    def upright(n, name, mat, a, b, nx, ny, foot=None, tall=None, top=None):      # a piece of wall between a and b, seen from the side nx, ny, from the floor (or a given height) up to the ceiling (or so tall): cut wherever one of them bends or jumps
        l = math.dist(a, b); d = (nx * 0.03, ny * 0.03); p, q = [(c[0] + d[0], c[1] + d[1]) for c in (a, b)]; T = cross(p, q, LINES[n])
        for s, t in zip(T, T[1:]):
            m = (t - s) * l
            if m < 0.008: continue
            e = min(0.06, m * 0.25); u, v = mix(p, q, s + e / l), mix(p, q, t - e / l); f = [foot if foot is not None else GR[n](*w) for w in (u, v)]; h = [top if top is not None else e_ + tall if tall else ceil(n, *w) for w, e_ in zip((u, v), f)]; f, h = [(a_ - (b_ - a_) * e / (m - 2 * e), b_ + (b_ - a_) * e / (m - 2 * e)) for a_, b_ in (f, h)]      # (looked up a little inside of its ends, where nothing is in doubt, and drawn on from there)
            for w in ROOF.get('windows', []) if n == 2 and top is None and tall is None else []:      # (a window that goes up to the roof: the wall ends under it)
                k = 0 if w['wall'][0] == 'x' else 1; m = mix(u, v, 0.5)
                if w['z1'] is None and abs(m[k] - w['wall'][1]) < 0.1 and w['a'] < m[1 - k] < w['b']: h = [min(e_, w['z0']) for e_ in h]
            if max(h[0] - f[0], h[1] - f[1]) > 0.004: S.face(cell(n, *mix(u, v, 0.5)), name, mat, [(*mix(a, b, s), f[0]), (*mix(a, b, t), f[1]), (*mix(a, b, t), max(f[1], h[1])), (*mix(a, b, s), max(f[0], h[0]))], (nx, ny, 0))
    def head_of(q):      # where a stair comes out on the gallery, how wide: the one side of its highest landing that lies on the edge
        if 'head' in q: return (*q['head']['at'], q['path'][-1][2]), q['head']['w']
        p = max(q['landings'], key=lambda l: l['z']); a, b = max(sides(p['poly']), key=lambda e: math.dist(mix(*e, 0.5), q['flights'][-1]['b'])); return (*mix(a, b, 0.5), p['z']), math.dist(a, b)
    comes = [((p[0] + (p[0] - q[0]) / math.dist(p[:2], q[:2]) * 1.2, p[1] + (p[1] - q[1]) / math.dist(p[:2], q[:2]) * 1.2, p[2]), e.get('w', 1.0)) for e in DATA['escalators'] for p, q in ((e['from'], e['to']), (e['to'], e['from']))] + [(tuple(e[k]), e['w']) for e in DATA['stairs'] if e not in STAIRS for k in ('from', 'to')] + [head_of(q) for q in STAIRS]      # where a stair or the plate before an escalator (1.2 m long) meets the edge of a floor, how wide
    lined = [sorted({round(v, 2) for q in ZONES for v in q.frames if q.k == k}) for k in (0, 1)]      # where the frames stand: y along the long concourse, x along the arms across it
    def masts(a, b, d, l): return [s for x, y, *_ in DATA['masts']['at'] for s in [(x - a[0]) * d[0] + (y - a[1]) * d[1]] if 0.3 < s < l - 0.3 and abs((x - a[0]) * d[1] - (y - a[1]) * d[0]) < 0.3]      # (where a lamp on a mast stands in the railing)
    beside = lambda a, b: min(abs((q[0] - p[0]) * (a[1] - p[1]) - (q[1] - p[1]) * (a[0] - p[0])) + abs((q[0] - p[0]) * (b[1] - p[1]) - (q[1] - p[1]) * (b[0] - p[0])) for p, q in sides(tower)) < 1.5 and min(math.dist(mix(a, b, 0.5), mix(p, q, 0.5)) for p, q in sides(tower)) < 1.2      # does an edge lie on the lift tower's own outline
    MASTS = []      # where a lamp on a mast stands in the railing (the page puts it there; its light goes up to the roof)
    def gallery(n, a, b, i, rail=True, more=0.0, pale=False):      # an open edge from a to b with the floor on the side i: a beam of concrete, a band of wood in sheets over it, a sheet of glass, a rail of steel
        l = math.dist(a, b)
        if l < 0.05: return
        planks = maple if n == 3 else wood; G = GR[n]; d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (-i[0], -i[1]); p, q = [(c[0] + i[0] * 0.06, c[1] + i[1] * 0.06) for c in (a, b)]; T = cross(p, q, EDGES + G.lines); e = 0.004 / l; runs = []
        for s, t in zip(T, T[1:]):
            if (t - s) * l > 0.01: runs.append((s * l, t * l, G(*mix(p, q, s + e)), G(*mix(p, q, t - e))))
        free = []
        for w, r in comes:
            v = (w[0] - a[0], w[1] - a[1]); m = v[0] * d[0] + v[1] * d[1]
            if abs(w[2] - G(*mix(p, q, min(1, max(0, m / l))))) < 0.3 and abs(v[0] * i[0] + v[1] * i[1]) < 0.7 and m + r / 2 > 0.05 and m - r / 2 < l - 0.05: free.append((max(0, m - r / 2 - 0.12), min(l, m + r / 2 + 0.12)))
        poles = [s for s in (masts(a, b, d, l) if n == 2 else []) if not any(f[0] - 0.6 < s < f[1] + 0.6 for f in free)]; MASTS.extend((a[0] + d[0] * s, a[1] + d[1] * s, G(a[0] + d[0] * s + i[0] * 0.1, a[1] + d[1] * s + i[1] * 0.1)) for s in poles); gaps = sorted(free + [(s - 0.17, s + 0.17) for s in poles]); closed, s0 = [], 0.03
        for s, t in gaps + [(l - 0.03, l)]: s - s0 > 0.2 and closed.append((s0, s)); s0 = max(s0, t)
        for s, t, y, z in runs:
            at = lambda u, k, h=0.0: (a[0] + d[0] * u + i[0] * k, a[1] + d[1] * u + i[1] * k, y + (z - y) * (u - s) / (t - s) + h); c = cell(n, *at((s + t) / 2, 0.2)[:2])
            S.bar(c, 'edge', plaster if pale else beam_, at(s - more, 0.24, -BAND - BEAM / 2), at(t + more, 0.24, -BAND - BEAM / 2), 0.48, BEAM, skip='t'); S.face(c, 'cap', planks, [at(s, -0.045, 0.03), at(t, -0.045, 0.03), at(t, 0.0, 0.03), at(s, 0.0, 0.03)], UP); S.face(c, 'cap', tread, [at(s, 0.0, 0.03), at(t, 0.0, 0.03), at(t, 0.10, 0.03), at(s, 0.10, 0.03)], UP); S.face(c, 'cap', tread, [at(s, 0.10), at(t, 0.10), at(t, 0.10, 0.03), at(s, 0.10, 0.03)], (*i, 0)); S.face(c, 'joint', dark, [at(s, -0.03, -0.56), at(t, -0.03, -0.56), at(t, -0.03, 0.03), at(s, -0.03, 0.03)], (*o, 0)); S.face(c, 'joint', dark, [at(s, -0.045, -0.566), at(t, -0.045, -0.566), at(t, 0.0, -0.566), at(s, 0.0, -0.566)], DOWN); k = max(1, round((t - s) / 1.35)); arch = G.piece(*mix(p, q, (s + t) / 2 / l)); arch = arch[0] == 'r' and G.ramps[arch[1]]['askew']; deep = lambda u: BAND + (0.42 * math.sin(math.pi * (u - s) / (t - s)) if arch else 0)
            for j in range(k):
                u, v = s + (t - s) * j / k + (0.003 if j else 0), s + (t - s) * (j + 1) / k - (0.003 if j < k - 1 else 0); g = (j * 7 + round(s * 3)) % 11 * 0.37; S.face(c, 'band', planks, [at(u, -0.045, -deep(u)), at(v, -0.045, -deep(v)), at(v, -0.045, 0.03), at(u, -0.045, 0.03)], (*o, 0), [(g + u, 0), (g + v, 0), (g + v, 0.595), (g + u, 0.595)])
                if arch: S.face(c, 'band', planks, [at(u, -0.045, -deep(u)), at(v, -0.045, -deep(v)), at(v, 0.02, -deep(v)), at(u, 0.02, -deep(u))], DOWN); S.face(c, 'band', planks, [at(u, 0.02, -deep(u)), at(v, 0.02, -deep(v)), at(v, 0.02, -0.5), at(u, 0.02, -0.5)], (*i, 0))
            if rail and not (n > 1 and beside(a, b)):
                for g, h in closed:
                    u, v = max(s, g), min(t, h)
                    if v - u > 0.12: sheet(c, lambda w, k, h_: at(u + w, k, h_), v - u, i)
    def sheet(c, at, w, i, foot=0.03, top=1.08):      # glass in sheets and a rail of steel on it, w long, on round buttons; at(s, k, h): a point s along it, k toward the floor, h above it
        k = max(1, math.ceil(w / 1.6)); u, v = Vector(at(1, 0, 0)) - Vector(at(0, 0, 0)), Vector((0, 0, 1)); u.normalize()
        for j in range(k): s, t = w * j / k + 0.01, w * (j + 1) / k - 0.01; S.face(c, 'pane', glass, [at(s, 0.045, foot), at(t, 0.045, foot), at(t, 0.045, top), at(s, 0.045, top)], (*i, 0)); S.bar(c, 'rim', rim, at(s, 0.045, top), at(t, 0.045, top), 0.013, 0.010, skip='b'); [S.face(c, 'rim', rim, [at(e, 0.045 + g * 0.006, foot), at(e + 0.007, 0.045 + g * 0.006, foot), at(e + 0.007, 0.045 + g * 0.006, top), at(e, 0.045 + g * 0.006, top)], (i[0] * g, i[1] * g, 0)) for e in ((s, t - 0.007) if j < k - 1 else (s,)) for g in (1, -1)]      # (what one sees of clear glass: its pale green edges)
        S.tube(c, 'rail', steel, [at(0, 0.13, 0.87), at(w, 0.13, 0.87)], 0.022, 6)
        for j in range(k + 1):
            s = min(max(w * j / k, 0.08), w - 0.08); o = Vector(at(s, 0.045, 0.80)); e = Vector((*i, 0)); S.bar(c, 'clamp', steel, o, Vector(at(s, 0.13, 0.86)), 0.022, 0.022)
            for h in (1, -1): S.add(c, 'button', steel, [o + e * h * 0.012 + (u * math.cos(a) + v * math.sin(a)) * 0.055 for a in [math.pi * q / 4 for q in range(8)]][::1 if u.cross(v).dot(e * h) > 0 else -1], [tuple(range(8))], [(0, 0)] * 8)
    for L in (L1, L2, L3):
        spots = [((f['x0'], f['y0']), (f['x1'], f['y1']), k, f) for k, g in (('store', L.fronts), ('door', L.doors)) for f in g]
        for a, b in L.edges():
            l = math.dist(a, b)
            if l < 0.01: continue
            d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); nx, ny = d[1], -d[0]; along = lambda p: (p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]; off = lambda p: abs((p[0] - a[0]) * nx + (p[1] - a[1]) * ny); on = []; m = mix(a, b, 0.5); out = (m[0] - nx * 0.4, m[1] - ny * 0.4)
            if L.n == 3 and (hole2(*out) or L2.floor(*out) and not over(*out)): gallery(3, a, b, (nx, ny)); continue      # (level 3 looks down into the court)
            if L.n == 3 and (open3(*out) or within(*out, tower)): continue      # (nor is there a wall between its walk and the playground)
            for p, q, k, f in spots:
                if off(p) < 0.2 and off(q) < 0.2: s, t = sorted((along(p), along(q))); s, t = max(0, s), min(l, t); t - s > 0.3 and on.append((s, t, k, f))
            on.sort(key=lambda v: v[0]); at = lambda s: (a[0] + d[0] * s, a[1] + d[1] * s); s0 = 0.0
            for s, t, k, f in on + [(l, l, None, None)]:
                stone = arm_of(*m) == 'N2' and L.n == 1 and m[1] > 121 and abs(m[0] + 13.73) < 0.1      # (beside Nordstrom's gate the wall is of its stone)
                if s - s0 > 0.004: upright(L.n, 'wall', lime if stone else plaster, at(s0), at(s), nx, ny); upright(L.n, 'base', foot_, *[tuple(g + w * 0.012 for g, w in zip(at(v), (nx, ny))) for v in (s0, s)], nx, ny, tall=0.16)
                if k == 'store':
                    p, q = at(s), at(t); z = f.get('z', L.g(*mix(p, q, 0.5))); h = z + HEAD[L.n]; c = cell(L.n, *[v + w * 0.05 for v, w in zip(mix(p, q, 0.5), (nx, ny))]); P_, Q_ = [(v[0] - nx * DEEP, v[1] - ny * DEEP) for v in (p, q)]; upright(L.n, 'bulkhead', plaster, p, q, nx, ny, foot=h); upright(L.n, 'plinth', dark, p, q, nx, ny, top=z)
                    pier = f.get('ends', ['pier', 'pier'])      # (at a corner the store goes on round it: no pier, nothing that would show its back)
                    if pier[0] == 'pier': S.face(c, 'reveal', plaster, [(*P_, z), (*p, z), (*p, h), (*P_, h)], (*d, 0))
                    if pier[1] == 'pier': S.face(c, 'reveal', plaster, [(*q, z), (*Q_, z), (*Q_, h), (*q, h)], (-d[0], -d[1], 0))
                    S.face(c, 'reveal', plaster, [(*p, h), (*q, h), (*Q_, h), (*P_, h)], DOWN); S.face(c, 'sill', cream, [(*p, z), (*q, z), (*Q_, z), (*P_, z)], UP)
                    if L.n == 1 and c[0] in 'NSE' and t - s > 5:      # (long gray grilles in the white wall over the stores)
                        for v in (0.34, 0.66): e = s + (t - s) * v; S.face(c, 'vent', foot_, [(*[g + w * 0.012 for g, w in zip(at(e + u * 0.60), (nx, ny))], h + 0.22 + w_) for u, w_ in ((-1, 0), (1, 0), (1, 0.17), (-1, 0.17))], (nx, ny, 0)); [S.face(c, 'vent', dark, [(*[g + w * 0.016 for g, w in zip(at(e + u * 0.57), (nx, ny))], h + 0.245 + w_ + 0.032 * i) for u, w_ in ((-1, 0), (1, 0), (1, 0.014), (-1, 0.014))], (nx, ny, 0)) for i in range(4)]
                    if L.n == 2 and c[0] in 'CNSE':      # (dark vents in pairs in the white wall over the stores)
                        for v in [t - s > 5 and 0.36, t - s > 5 and 0.64 or 0.5]:
                            if v: e = s + (t - s) * v; S.face(c, 'vent', dark, [(*[g + w * 0.012 for g, w in zip(at(e + u * 0.45), (nx, ny))], h + 0.32 + w_) for u, w_ in ((-1, 0), (1, 0), (1, 0.40), (-1, 0.40))], (nx, ny, 0))
                elif k == 'door': gateway(L, f, at(s), at(t), d, (nx, ny))
                s0 = max(s0, t)
        for h in L.holes:
            for a, b in sides(h):
                l = math.dist(a, b)
                if l > 0.02: gallery(L.n, a, b, ((b[1] - a[1]) / l, -(b[0] - a[0]) / l), more=0.24 * math.tan(math.pi / len(h)) * 2 if len(h) > 12 else 0.0, pale=arm_of(*mid(h))[0] in 'AVLR' or mid(h)[0] < -36)      # (counterclockwise: the floor lies to the right)

    for k, arms in ((1, 'NS'), (0, 'EC')):      # under the bridges the beam of the gallery's edge goes on from one opening to the next: the wood between lies in a frame of concrete
        rows = {}
        for h in L2.holes:
            if arm_of(*mid(h))[0] not in arms or len(h) > 12 or k == 0 and arm_of(*mid(h))[0] == 'C': continue
            for a, b in sides(h):
                l = math.dist(a, b)
                if l > 2 and abs(b[k] - a[k]) > 0.98 * l: rows.setdefault((round(a[1 - k] / 0.8), b[k] > a[k]), []).append((min(a[k], b[k]), max(a[k], b[k]), (a[1 - k] + b[1 - k]) / 2, ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)))
        for L in rows.values():
            L.sort()
            for (_, p, u, i), (q, _, w, _) in zip(L, L[1:]):
                if 0.4 < q - p < 10: at = lambda v, u: ((u, v) if k else (v, u)); a, b = at(p - 0.05, u), at(q + 0.05, w); T = cross(a, b, EDGES + G2.lines); [S.bar(cell(1, *mix(a, b, (s + t) / 2)), 'edge', beam_, *[(c[0] + i[0] * 0.24, c[1] + i[1] * 0.24, G2(c[0] + i[0] * 0.3, c[1] + i[1] * 0.3) - BAND - BEAM / 2) for c in (mix(a, b, s + 1e-3), mix(a, b, t - 1e-3))], 0.48, BEAM, skip='t') for s, t in zip(T, T[1:])]
    # ------------------------------------------------------------------------- the two large stores at the ends of the long views, on both levels: Nordstrom's gates of limestone, Macy's white arch between tall sheets of glossy gray brown glass. What does not change of them is part of the hall and lit with it; the names on them, what stands in their windows and what lies behind belong to the stores
    slab, slab2, strip_ = K.mat('plaster_lime', tint='#ded5c8', rough=0.5), K.mat('plaster_lime', tint='#efe3cd', rough=0.6), K.mat('plaster_lime', tint='#fff6e6', rough=0.5); gloss = K.paint('#574b41', 0.07, coat=1.0, name='gloss_'); lacquer = K.paint('#f3f0ea', 0.14, coat=0.6, name='lacquer_'); black = black_; cloth = K.paint('#ece4d4', 0.9, name='cloth_'); STRIPS = (1.02, 2.06, 3.10)      # (pale strips of stone run through Nordstrom's walls, 9 cm high)
    def before(n, f, move=0.0):      # a front as one stands before it: at(u, y, e): u to the right of the middle of its gate, y up from its floor, e out toward the hall
        a, b, z = (f['x0'], f['y0']), (f['x1'], f['y1']), f['z']; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (d[1], -d[0]); m = l / 2 + move; at = lambda u, y, e=0.0: (a[0] + d[0] * (m + u) + o[0] * e, a[1] + d[1] * (m + u) + o[1] * e, z + y); return at, d, o, cell(n, *at(0, 0, 0.1)[:2]), -m, l - m
    def shift(n, f):      # the gate of level 2 stands exactly over that of level 1, although the front there is longer to one side: how far from its middle
        m, l = ((f['x0'] + f['x1']) / 2, (f['y0'] + f['y1']) / 2), math.dist((f['x0'], f['y0']), (f['x1'], f['y1'])); d = ((f['x1'] - f['x0']) / l, (f['y1'] - f['y0']) / l); L = [(e['x0'] + e['x1']) / 2 * d[0] + (e['y0'] + e['y1']) / 2 * d[1] - m[0] * d[0] - m[1] * d[1] for e in L1.fronts if n == 2 and e['store'] == f['store'] and e['side'] == f['side']]; v = min(L, key=abs) if L else 0.0; return round(v, 2) if 0.3 < abs(v) < 6 else 0.0
    def slabs(c, g, nor, p0, p1, y0, y1, cols, mat, strips=()):      # a wall of large slabs with fine joints: g(p, y, k): a point p along it, y up, k before it
        S.face(c, 'panel_joint', foot_, [g(p0, y0, -0.006), g(p1, y0, -0.006), g(p1, y1, -0.006), g(p0, y1, -0.006)], nor); Y = [y0]
        for q in strips:
            if y0 < q < y1 - 0.02: Y += [q, min(y1, q + 0.09)]
        Y = sorted({*Y, y1}); n = max(1, round(cols))
        for u, v in zip(Y, Y[1:]):
            pale = any(abs(u - q) < 1e-6 for q in strips); k = 1 if pale else n
            for i in range(k): s, t = p0 + (p1 - p0) * i / k + 0.002, p0 + (p1 - p0) * (i + 1) / k - 0.002; h = (int(s * 7.3 + u * 11.7) * 37 % 19) * 0.11; S.face(c, 'slab', strip_ if pale else mat, [g(s, u + 0.002, 0), g(t, u + 0.002, 0), g(t, v - 0.002, 0), g(s, v - 0.002, 0)], nor, [(s + h, u + h), (t + h, u + h), (t + h, v + h), (s + h, v + h)])
    def showcase(at, d, o, c, u0, u1, y0, y1, frame, deep=0.9):      # a window of its own: a lit box behind glass
        q = lambda u, y, e: at(u, y, e); lo, hi = y0 + 0.08, y1 - 0.08; a, b = u0 + 0.08, u1 - 0.08
        for s in (u0 + 0.04, u1 - 0.04): S.bar(c, 'show_frame', frame, q(s, y0, 0.0), q(s, y1, 0.0), 0.08, 0.10, (*o, 0))
        for y in (y0 + 0.04, y1 - 0.04): S.bar(c, 'show_frame', frame, q(u0, y, 0.0), q(u1, y, 0.0), 0.10, 0.08)
        S.face(c, 'show_box', cloth, [q(a, lo, -deep), q(b, lo, -deep), q(b, hi, -deep), q(a, hi, -deep)], (*o, 0)); S.face(c, 'show_box', cloth, [q(a, lo, -deep), q(b, lo, -deep), q(b, lo, 0), q(a, lo, 0)], UP); S.face(c, 'show_box', white, [q(a, hi, -deep), q(b, hi, -deep), q(b, hi, 0), q(a, hi, 0)], DOWN)
        for s, w in ((a, 1), (b, -1)): S.face(c, 'show_box', cloth, [q(s, lo, -deep), q(s, lo, 0), q(s, hi, 0), q(s, hi, -deep)], (d[0] * w, d[1] * w, 0))
        K.lamp('panel', *q((a + b) / 2, hi - 0.02, -deep * 0.45), lm=1500 * (b - a), k=3300, w=(b - a) * 0.9, d=0.2, aim=q((a + b) / 2, 0, -deep * 0.55))
    def nordstrom(n, f, move, windows):
        at, d, o, c, u0, u1 = before(n, f, move); W, w, h, T, E, back = min(5.5, -u0, u1), 4.2, 3.1, 4.8 if n == 1 else 5.6 if arm_of(*at(0, 0, 1)[:2])[0] == 'N' else 4.55, 0.28, -0.82; H = min(T, 4.8 if n == 1 else 4.95); face_, up_ = (*o, 0), lambda s: (d[0] * s, d[1] * s, 0)
        for s in (-1, 1):      # its two posts, their cheeks and outer sides
            g = lambda p, y, k, s=s: at(p, y, E + k); slabs(c, g, face_, *sorted((s * W, s * w)), 0, h + 0.09, 1, slab, STRIPS); slabs(c, lambda p, y, k, s=s: at(s * w - s * k, y, p), up_(-s), back, E, 0, h, 1, slab, STRIPS)
            if W < abs((u0, u1)[s > 0]) - 0.05: slabs(c, lambda p, y, k, s=s: at(s * W + s * k, y, p), up_(s), 0.02, E, 0, T, 1, slab, STRIPS)
            for e in (-0.05, -0.55): S.face(c, 'light', bulb, [at(s * (w - 0.20) + v * 0.05, h - 0.004, e + y * 0.05) for v, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], DOWN); K.lamp('spot', *at(s * (w - 0.20), h - 0.02, e), lm=900, k=3000, deg=70, soft=0.6)
            K.solid.append(dict(wall=[[round(v, 3) for v in at(s * w, 0, back)[:2]], [round(v, 3) for v in at(s * w, 0, E)[:2]]], z0=round(f['z'], 3), z1=round(f['z'] + h, 3))); K.solid.append(dict(wall=[[round(v, 3) for v in at(s * w, 0, E)[:2]], [round(v, 3) for v in at(s * W, 0, E)[:2]]], z0=round(f['z'], 3), z1=round(f['z'] + h, 3)))
        slabs(c, lambda p, y, k: at(p, y, E + k), face_, -W, W, h + 0.09, T, 5, slab); S.face(c, 'soffit', bronze_, [at(-w, h, back), at(w, h, back), at(w, h, E), at(-w, h, E)], DOWN)
        if n == 2: S.bar(c, 'slab', strip_, at(-W - 0.05, T + 0.05, E / 2 + 0.02), at(W + 0.05, T + 0.05, E / 2 + 0.02), E + 0.12, 0.10, ends=(1, 1))
        for a, b in ((u0, -W), (W, u1)):      # the wall beside it, with its windows
            if b - a < 0.1: continue
            C = sorted({a, b, *[v for q in windows for v in q[:2] if a < v < b]}); wall_ = lambda p, y, k: at(p, y, 0.02 + k)
            for p, q in zip(C, C[1:]):
                box = next((v for v in windows if v[0] - 1e-6 <= p and q <= v[1] + 1e-6), None); k = max(1, round((q - p) / 1.5))
                if box: slabs(c, wall_, face_, p, q, box[3], H, k, slab2); S.face(c, 'show_foot', black, [at(p, 0, 0.02), at(q, 0, 0.02), at(q, box[2], 0.02), at(p, box[2], 0.02)], face_); showcase(at, d, o, c, *box, black)
                else: slabs(c, wall_, face_, p, q, 0, H, k, slab2, (1.65, 3.30) if q - p > 0.5 else ())
            if n == 2: S.bar(c, 'slab', strip_, at(a, H - 0.05, 0.05), at(b, H - 0.05, 0.05), 0.10, 0.10)
    def macys(n, f, move):
        at, d, o, c, u0, u1 = before(n, f, move); w, W, h, E, spring, crown = 2.3, 3.4, 2.9, 0.25, 3.85, 5.5; face_, flat = (*o, 0), n == 1; R = (W * W + (crown - spring) ** 2) / 2 / (crown - spring); arc = [(W * math.cos(t), 4.8) if flat else (R * math.sin(t), crown - R + R * math.cos(t)) for t in ([0, math.pi] if flat else [math.asin(W / R) * (1 - i / 8) for i in range(17)])]
        for s in (-1, 1):
            S.face(c, 'panel_glass', lacquer, [at(s * w, 0, E), at(s * W, 0, E), at(s * W, h, E), at(s * w, h, E)], face_); S.face(c, 'panel_glass', lacquer, [at(s * w, 0, -0.75), at(s * w, 0, E), at(s * w, h, E), at(s * w, h, -0.75)], (-d[0] * s, -d[1] * s, 0)); S.face(c, 'panel_glass', lacquer, [at(s * W, 0, 0.02), at(s * W, 0, E), at(s * W, arc[0][1], E), at(s * W, arc[0][1], 0.02)], (d[0] * s, d[1] * s, 0)); K.solid.append(dict(wall=[[round(v, 3) for v in at(s * w, 0, E)[:2]], [round(v, 3) for v in at(s * W, 0, E)[:2]]], z0=round(f['z'], 3), z1=round(f['z'] + h, 3)))
            slabs(c, lambda p, y, k: at(p, y, 0.03 + k), face_, *sorted((s * W, s * 3.97)), 0, 2.87, 1, slab2); a, b = sorted((s * 3.97, s * 6.58)); showcase(at, d, o, c, a, b, 0.15, 2.80, steel); S.face(c, 'show_foot', gloss, [at(a, 0, 0.02), at(b, 0, 0.02), at(b, 0.15, 0.02), at(a, 0.15, 0.02)], face_); S.face(c, 'panel_joint', white, [at(a, 2.79, 0.03), at(b, 2.79, 0.03), at(b, 2.87, 0.03), at(a, 2.87, 0.03)], face_)
            # the glossy sheets: 1.7 wide, in steps toward the roof; the second from the outside with a slanted foot
            for i, (p, q, t) in enumerate(((0.0, 1.70, 6.95), (1.70, 3.40, 6.95), (3.40, 5.10, 6.0), (5.10, 6.93, 5.05), (6.93, 8.60, 4.25), (8.60, 10.3, 4.1), (10.3, 12.0, 4.1), (12.0, 14.0, 4.1))):
                lim = u1 if s > 0 else -u0; t = 4.8 if flat else t
                if p >= lim - 0.05: break
                q = min(q, lim); foot = 0.0 if p >= 6.9 else 2.87; at_ = lambda u, y, e, s=s: at(s * u, y, e); cut = i == 3 and not flat
                out = [(p + 0.02, foot + 0.02), (6.58 if cut else q - 0.02, foot + 0.02), *([(q - 0.02, 4.1)] if cut else []), (q - 0.02, t - 0.04), (p + 0.02, t - 0.04)]; S.face(c, 'panel_glass', gloss, [at_(u, y, 0.05 if i < 4 else 0.035) for u, y in out], face_); S.face(c, 'panel_joint', white, [at_(u, y, 0.042 if i < 4 else 0.027) for u, y in ((p - 0.02, foot), (6.60 if cut else q + 0.02, foot), *([(q + 0.02, 4.08)] if cut else []), (q + 0.02, t), (p - 0.02, t))], face_)
                if p >= 6.9: [S.face(c, 'panel_joint', white, [at_(p, y - 0.02, 0.04), at_(q, y - 0.02, 0.04), at_(q, y + 0.02, 0.04), at_(p, y + 0.02, 0.04)], face_) for y in (0.73, 2.43)]
                if i == 3: S.face(c, 'panel_glass', gloss, [at_(u, y, 0.03) for u, y in ((6.58, 0.0), (6.95, 0.0), (6.95, 2.87 if flat else 4.12), (6.58, 2.87))], face_)
        S.face(c, 'panel_glass', lacquer, [at(-W, h, E), at(W, h, E), *[at(u, y, E) for u, y in arc]] if not flat else [at(-W, h, E), at(W, h, E), at(W, 4.8, E), at(-W, 4.8, E)], face_); S.face(c, 'soffit', lacquer, [at(-w, h, -0.75), at(w, h, -0.75), at(w, h, E), at(-w, h, E)], DOWN)
        for (p, y), (q, z) in zip(arc, arc[1:]) if not flat else (): S.face(c, 'panel_glass', lacquer, [at(p, y, 0.05), at(q, z, 0.05), at(q, z, E), at(p, y, E)], (d[0] * (p + q), d[1] * (p + q), (y + z) - 2 * (crown - R)))
        for u in (-1.5, 0.0, 1.5): S.face(c, 'light', bulb, [at(u + v * 0.06, h - 0.004, -0.2 + y * 0.06) for v, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], DOWN); K.lamp('spot', *at(u, h - 0.02, -0.2), lm=900, k=3300, deg=80, soft=0.6)
    for L in (L1, L2):
        for f in L.fronts:
            if f['store'] == 'nordstrom': nordstrom(L.n, f, shift(L.n, f), ([(-9.2, -6.5, 0.42, 3.3), (6.6, 9.1, 0.42, 3.3)] if L.n == 2 else []) if arm_of(f['x0'], f['y0'] - 1)[0] == 'N' else [(s * a, s * b, 0.42, 3.3)[::1] if s > 0 else (-b, -a, 0.42, 3.3) for s in (-1, 1) for a, b in ((7.0, 10.4), (12.4, 15.8))])
            elif f['store'] == 'macys': macys(L.n, f, shift(L.n, f))

    # ------------------------------------------------------------------------- doors in the walls that lead nowhere yet: the restrooms, the two small lifts
    def shutter(n, m, o, z, w, h, leaf, two=False):      # one leaf or two in a steel frame, a hand's breadth before the wall; m: its middle on the floor, o: which way it looks
        c = cell(n, m[0] + o[0] * 0.1, m[1] + o[1] * 0.1); d = (-o[1], o[0]); at = lambda s, h_, e: (m[0] + d[0] * s + o[0] * e, m[1] + d[1] * s + o[1] * e, z + h_); H, W = h / 2, w / 2
        for s in (-W - 0.05, W + 0.05): S.bar(c, 'door_frame', steel, at(s, 0, 0.03), at(s, h + 0.10, 0.03), 0.10, 0.07, (*o, 0), (0, 1))
        S.bar(c, 'door_frame', steel, at(-W, h + 0.05, 0.03), at(W, h + 0.05, 0.03), 0.07, 0.10); S.face(c, 'door_leaf', leaf, [at(-W, 0.01, 0.02), at(W, 0.01, 0.02), at(W, h, 0.02), at(-W, h, 0.02)], (*o, 0))
        if two: S.face(c, 'door_leaf', leaf, [at(-W, 0.01, 0.0), at(W, 0.01, 0.0), at(W, h, 0.0), at(-W, h, 0.0)], (-o[0], -o[1], 0)); S.face(c, 'door_gap', dark, [at(-0.006, 0.01, 0.024), at(0.006, 0.01, 0.024), at(0.006, h, 0.024), at(-0.006, h, 0.024)], (*o, 0)); S.face(c, 'door_gap', dark, [at(W + 0.22, 1.0, 0.012), at(W + 0.32, 1.0, 0.012), at(W + 0.32, 1.28, 0.012), at(W + 0.22, 1.28, 0.012)], (*o, 0)); S.face(c, 'light', bulb, [at(W + 0.255, 1.12, 0.016), at(W + 0.285, 1.12, 0.016), at(W + 0.285, 1.15, 0.016), at(W + 0.255, 1.15, 0.016)], (*o, 0))
        else: S.tube(c, 'post', steel, [at(W - 0.10, 0.80, 0.02), at(W - 0.10, 0.80, 0.07), at(W - 0.10, 1.25, 0.07), at(W - 0.10, 1.25, 0.02)], 0.012); S.face(c, 'door_kick', steel, [at(-W + 0.03, 0.03, 0.023), at(W - 0.03, 0.03, 0.023), at(W - 0.03, 0.28, 0.023), at(-W + 0.03, 0.28, 0.023)], (*o, 0))
    for L in (L1, L2, L3):
        for r in L.rooms:
            if r['kind'] != 'restroom': continue
            a, b = (r['x0'], r['y0']), (r['x1'], r['y1']); l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (d[1], -d[0]); m = mix(a, b, 0.5)
            for e in ((-0.95, 0.95) if l > 4 else (0,)): q = (m[0] + d[0] * e, m[1] + d[1] * e); shutter(L.n, q, o, L.g(q[0] + o[0] * 0.2, q[1] + o[1] * 0.2), 0.95, 2.15, redwood)
    for e in [dict(d) for q in DATA['elevators'] for d in q.get('doors', [])]: shutter(e['level'], e['at'], (math.sin(math.radians(e['h'])), math.cos(math.radians(e['h']))), GR[e['level']](e['at'][0] + math.sin(math.radians(e['h'])) * 0.3, e['at'][1] + math.cos(math.radians(e['h'])) * 0.3), 1.12, 2.12, steel, True)
    for e in [q['shaft'] for q in DATA['elevators'] if 'shaft' in q]:      # a lift that stands free on one level: a shaft of clear glass in a frame of gray steel, from the floor to the ceiling
        p = ccw(e['poly']); n = e['level']; z0, z1 = GR[n](*mid(p)), ceil(n, *mid(p)); c = cell(n, *mid(p))
        for a, b in sides(p):
            l = math.dist(a, b); o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l, 0); S.face(c, 'pane', glass, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], o); S.bar(c, 'mullion', steel, (*a, z0), (*a, z1), 0.10, 0.10, o); [S.bar(c, 'mullion', steel, (*a, z), (*b, z), 0.06, 0.08) for z in (z0 + 0.06, z0 + (z1 - z0) * 0.34, z0 + (z1 - z0) * 0.67, z1 - 0.06)]
            K.solid.append(dict(wall=[[round(v, 3) for v in a], [round(v, 3) for v in b]], z0=round(z0, 3), z1=round(z1, 3)))

    # ------------------------------------------------------------------------- the roof
    rings = L2.outer + L2.islands + L2.holes + cover + [shaft]; there = lambda x, y: lid(x, y) is not None and lid(x, y)[0] != 'over' or lid3(x, y) is not None; lv = lambda x, y: 3 if lid3(x, y) is not None else 2; kinds = dict(deck=deck, panel=white, sky=glass, over=plaster, flat=plaster, flat3=plaster)
    def look(k): w = k[0] if k[0] in kinds else k[1]; return (w + (str(int(k[2])) if k[0] not in kinds else ''), kinds[w])
    WINDOWS = [dict(w, k=0 if w['wall'][0] == 'x' else 1, v=w['wall'][1]) for w in ROOF.get('windows', [])]; at_ = lambda w, s, e=0.0: (w['v'] + e, s) if w['k'] == 0 else (s, w['v'] + e)
    holes = lambda x, y: sorted((w['z0'], w['z1'] or 99) for w in WINDOWS if abs((x, y)[w['k']] - w['v']) < 0.05 and w['a'] < (x, y)[1 - w['k']] < w['b'])      # the windows in a wall at a place: from, to what height
    def jump(k, q, m, o):      # what closes the gap where the ceiling jumps
        near = [(m.x + e, m.y + g) for e, g in ((0, 0), (0.12, 0), (-0.12, 0), (0, 0.12), (0, -0.12))]
        if k[0] == 'over' and any(open3(*p) for p in near): return 'gable', plaster, min(ceil(3, *p) for p in near if open3(*p)), holes      # (there level 3 looks out into the court, under its own ceiling: the lowest near by, or a slit stays open at a corner)
        if k[0] == q[0] and k[0] not in ('flat', 'flat3'): return ('curb', white) if 'sky' in (k[1], q[1]) else ('lip', white)
        return 'gable', plaster, -9, holes
    lay = lambda k, arm, x, y: (y, x) if k[0] not in kinds and not ZONES[k[0]].k else (x, y)      # (the ribs of the deck run down the slope)
    S.area(2, lid, look, high, rings, BENDS + G2.lines + SILLS, up=False, jump=jump, lay=lay); S.area(3, lid3, look, high, rings, BENDS, up=False, jump=jump, lay=lay)
    for q in ZONES:
        V = lambda u, v, z: Vector(q.at(u, v, z)); on = lambda u, v: there(*q.at(u, v, 0)[:2]); along = V(0, 1, 0) - V(0, 0, 0); c = lambda u, v: cell(lv(*q.at(u, v, 0)[:2]), *q.at(u, v, 0)[:2]); inner = lambda v: min(max(v, q.v0 + 0.1), q.v1 - 0.1)
        for v in q.frames:      # a frame: a tapered plate from the ridge down to each wall
            for w in (q.lo - q.mid, q.hi - q.mid):
                if not on(w * 0.5, inner(v)): continue
                a = [(0, q.low(0)), (w, q.low(w)), (w, max(q.deck(w), q.low(w) + 0.45)), (0, q.deck(0) + 0.02)]; g = c(w * 0.5, inner(v)); [S.face(g, 'frame', frame, [V(u, v + e * 0.21, z) for u, z in a], along * e) for e in (1, -1)]; S.face(g, 'frame', frame, [V(u, v + e, z) for (u, z), e in ((a[0], -0.21), (a[1], -0.21), (a[1], 0.21), (a[0], 0.21))], DOWN)
        ends = sorted({q.v0, q.v1, *[e for s in q.spans for e in s], *[v for v in q.frames if q.v0 < v < q.v1], *[r[i] for r in ARMS.values() for i in ((0, 2) if q.k else (1, 3)) if q.v0 < r[i] < q.v1]})
        for v0, v1 in zip(ends, ends[1:]):
            m = (v0 + v1) / 2; e0, e1 = v0 + (0.21 if v0 in q.frames else 0), v1 - (0.21 if v1 in q.frames else 0); lit = any(a < m < b for a, b in q.spans)
            for s in (1, -1):
                if not on(s * min(1.0, q.half * 0.5), m) or e1 - e0 < 0.3: continue
                for p in q.purlins: p < q.half and on(s * p, m) and S.bar(c(s * p, m), 'purlin', white, V(s * p, e0, q.deck(p) - 0.10), V(s * p, e1, q.deck(p) - 0.10), 0.15, 0.30, skip='t')
                if q.id == 'court' and v0 in q.frames:      # (between the last of them and the wall short pieces, two in a field)
                    for t in (1, 2): v, p = e0 + (e1 - e0) * t / 3, q.purlins[-1]; on(s * 8, v) and S.bar(c(s * 8, v), 'purlin', white, V(s * p, v, q.deck(p) - 0.10), V(s * 9.25, v, q.deck(9.25) - 0.10), 0.13, 0.26, skip='t')
                if not lit or q.glass < 0.1: continue
                n = max(1, round((e1 - e0) / (0.62 if q.glass < 2 else 0.75))); g = min(q.glass, q.half)
                for i in range(n + 1): v = e0 + (e1 - e0) * i / n; S.bar(c(s * g / 2, m), 'glazing', white, V(0, v, q.deck(0) + 0.09), V(s * g, v, q.deck(g) + 0.09), 0.045, 0.09, skip='t')
                if s > 0: S.bar(c(0.1, m), 'glazing', white, V(0, e0, q.deck(0) + 0.08), V(0, e1, q.deck(0) + 0.08), 0.10, 0.12, skip='t')
    for w in WINDOWS:      # in the openings clear panes between white bars, seen from both sides
        k, v, a, b = w['k'], w['v'], w['a'], w['b']; q = next(z for z in ZONES if z.id == w['zone']); o = 1 if (q.x0 + q.x1 if k == 0 else q.y0 + q.y1) / 2 > v else -1; N = (o, 0, 0) if k == 0 else (0, o, 0); head = lambda s: min(w['z1'] or 99, q.deck(q.uv(*at_(w, s))[0]) - 0.05); marks = sorted({a, b, *([q.mid] if q.k != k and a < q.mid < b else [])}); c = cell(2, *at_(w, (a + b) / 2, o * 0.1)); P_ = lambda s, z, e=0.0: (*at_(w, s, o * e), z)
        for s, t in zip(marks, marks[1:]): S.face(c, 'window', glass, [P_(s, w['z0']), P_(t, w['z0']), P_(t, head(t)), P_(s, head(s))], N); [S.face(c, 'sill', white, [P_(s, z[0], e), P_(t, z[1], e), P_(t, z[1], e - 0.14), P_(s, z[0], e - 0.14)], d) for z, d, e in (((w['z0'],) * 2, UP, 0.02), ((head(s), head(t)), DOWN, 0.02))]
        for i in range(w['cols'] + 1): s = a + (b - a) * i / w['cols']; head(s) - w['z0'] > 0.05 and S.bar(c, 'mullion', white, P_(s, w['z0']), P_(s, head(s)), 0.07 if 0 < i < w['cols'] else 0.10, 0.10, N)
        for i in range(w['rows'] + 1): z = w['z0'] + ((w['z1'] or w['z0']) - w['z0']) * i / w['rows']; (w['z1'] or i == 0) and S.bar(c, 'mullion', white, P_(a, z), P_(b, z), 0.10, 0.07 if 0 < i < w['rows'] else 0.10)
        ends = [at_(w, s) for s in ((a, b) if (k == 1) == (o < 0) else (b, a))]; K.panes.append(dict(a=[round(e, 3) for e in ends[0]], b=[round(e, 3) for e in ends[1]], z0=w['z0'], z1=round(min(head(a), head(b)) if w['z1'] else head(q.mid) - 0.8, 3)))

    for (y, a), (a, b), (b, w), (p, q) in zip(sides(cove)[-1:] + sides(cove)[:-1], sides(cove), sides(cove)[1:] + sides(cove)[:1], sides(snug(cove))) if cove else []:      # the playground of level 3 ends in a wall toward the east arm, seen from both sides
        l = math.dist(a, b)
        if l < 0.1: continue
        d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (d[1], -d[0]); m = mix(a, b, 0.5); out = (m[0] + o[0] * 0.3, m[1] + o[1] * 0.3); up = lambda c: COURT.deck(COURT.uv(*c)[0]); by = lambda c, s, e: (c[0] + d[0] * s + o[0] * e, c[1] + d[1] * s + o[1] * e)
        if L3.floor(*out): continue
        turn = lambda u, v, w: (v[0] - u[0]) * (w[1] - v[1]) - (v[1] - u[1]) * (w[0] - v[0]) < -1e-3; opens = lambda u, v: any(L3.floor((u[0] + v[0]) / 2 + g, (u[1] + v[1]) / 2 + f) for g, f in ((0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3))); ends = [0 if opens(*n_) else -0.04 if t_ else 0.04 for n_, t_ in (((y, a), turn(y, a, b)), ((b, w), turn(a, b, w)))]; i, j = by(a, ends[0], -0.04), by(b, -ends[1], -0.04)      # (inside each piece ends where the next one crosses it: beyond that its light would be that of the hollow behind)
        S.face(cell(3, *mix(m, out, -0.5)), 'wall', plaster, [(*i, Z[3]), (*j, Z[3]), (*j, up(b)), (*i, up(a))], (-o[0], -o[1], 0))
        for c, n_, e in ((a, (y, a), -1), (b, (b, w), 1)):      # (where the playground opens to the walk, its end is closed)
            if opens(*n_): S.face(cell(3, *mix(m, out, -0.5)), 'wall', plaster, [(*c, Z[3]), (*by(c, 0, -0.04), Z[3]), (*by(c, 0, -0.04), up(c)), (*c, up(c))], (d[0] * e, d[1] * e, 0))
        if any(within(*out, ccw(s_['poly'])) for s_ in L3.stores if s_.get('poly')): continue
        p, q = by(p, -0.04 * (not turn(y, a, b)), 0), by(q, 0.04 * (not turn(a, b, w)), 0); c = cell(2, *out); S.face(c, 'wall', plaster, [(*by(p, 0, 0.04), COVER), (*by(q, 0, 0.04), COVER), (*by(q, 0, 0.04), up(q)), (*by(p, 0, 0.04), up(p))], (*o, 0)); S.face(c, 'wall', plaster, [(*p, COVER), (*q, COVER), (*by(q, 0, 0.04), COVER), (*by(p, 0, 0.04), COVER)], DOWN)      # (at an outer corner longer than its line by as much as it stands before it, so that two of them meet; and closed underneath)

    if cove:      # its round white hood, open to the roof above it
        c = cell(3, 26.0, 0.0); S.face(c, 'hood', plaster, [(*p, HOOD) for p in cove], DOWN); S.face(c, 'hood_top', plaster, [(*p, HOOD + 0.75) for p in cove], UP)
        for a, b in sides(cove): l = math.dist(a, b); o = ((b[1] - a[1]) / max(l, 1e-6), -(b[0] - a[0]) / max(l, 1e-6)); m = mix(a, b, 0.5); l > 0.1 and L3.floor(m[0] + o[0] * 0.3, m[1] + o[1] * 0.3) and S.face(cell(3, *m), 'hood', plaster, [(*a, HOOD), (*b, HOOD), (*b, HOOD + 0.75), (*a, HOOD + 0.75)], (*o, 0))

    # ------------------------------------------------------------------------- gray concrete: beams along the walls under the roof, columns on the lines of the frames, the ring around the court
    plinth = K.paint('#9a9995', 0.8, name='concrete_')
    def column(n, x, y, z0, z1, k, w=0.56, head=True, mat=None):      # k: the axis its head reaches out along. Its edges are taken off
        c = cell(n, x, y); mat = mat or concrete; e, f = w / 2, w / 2 - 0.05; Q = [(e, -f), (e, f), (f, e), (-f, e), (-e, f), (-e, -f), (-f, -e), (f, -e)]
        for a, b in zip(Q, Q[1:] + Q[:1]): S.face(c, 'column', mat, [(x + a[0], y + a[1], z0), (x + b[0], y + b[1], z0), (x + b[0], y + b[1], z1), (x + a[0], y + a[1], z1)], (a[0] + b[0], a[1] + b[1], 0))
        if z0 <= GR[n](x, y) + 0.1: S.block(c, 'base', plinth if mat is concrete else mat, x - w / 2 - 0.03, y - w / 2 - 0.03, z0, x + w / 2 + 0.03, y + w / 2 + 0.03, z0 + 0.14, ends=(0, 1)); K.solid.append(dict(box=[-w / 2, -w / 2, w / 2, w / 2, round(z1 - z0, 2)], x=round(x, 3), y=round(y, 3), h=180, z=round(z0, 3)))
        if head:
            q = [(-w / 2, z1 - 0.52), (w / 2, z1 - 0.52), (w / 2 + 0.20, z1 - 0.24), (w / 2 + 0.20, z1), (-w / 2 - 0.20, z1), (-w / 2 - 0.20, z1 - 0.24)]; at = lambda u, z, e: (x + u, y + e, z) if k == 0 else (x + e, y + u, z); t = w / 2 + 0.012
            [S.face(c, 'head', mat, [at(u, z, e * t) for u, z in q], (0, e, 0) if k == 0 else (e, 0, 0)) for e in (1, -1)]
            for (u0, za), (u1, zb) in zip(q[1:3], q[2:4]): [S.face(c, 'head', mat, [at(s * u0, za, -t), at(s * u0, za, t), at(s * u1, zb, t), at(s * u1, zb, -t)], ((s, 0, -0.6) if k == 0 else (0, s, -0.6))) for s in (1, -1)]
    def off(f, x, y): u, v = f['x1'] - f['x0'], f['y1'] - f['y0']; t = min(1, max(0, ((x - f['x0']) * u + (y - f['y0']) * v) / (u * u + v * v))); return math.dist((x, y), (f['x0'] + u * t, f['y0'] + v * t))      # how far a spot is from a store's front
    whole = {f['store'] for f in L2.fronts if f.get('back')} | {'apple'}      # their glass stands back from the front line: the columns before it are seen from the floor up
    for q in ZONES:
        if q.id == 'court' or not q.frames: continue
        gray = white if q.__dict__.get('white') else beam_
        z0, z1 = q.under[1] - 0.40, q.under[1] + 0.28; stops = sorted({q.v0, q.v1, *[r[i] for r in ARMS.values() for i in ((0, 2) if q.k else (1, 3)) if q.v0 < r[i] < q.v1], *[p[1 - q.k] for P_ in L2.outer + L2.islands + cover for p in P_ if q.v0 < p[1 - q.k] < q.v1]})
        for w, i in ((q.lo, 1), (q.hi, -1)):
            at = lambda v, e=0.0: (v, w + i * e) if q.k else (w + i * e, v)
            for a, b in zip(stops, stops[1:]): b - a > 0.05 and there(*at((a + b) / 2, 0.3)) and S.bar(cell(2, *at((a + b) / 2, 0.3)), 'beam', gray, (*at(a, 0.12), (z0 + z1) / 2), (*at(b, 0.12), (z0 + z1) / 2), 0.42, z1 - z0, ends=(1, 1))
            for v in q.frames:
                v = min(max(v, q.v0 + 0.3), q.v1 - 0.3); x, y = at(v, 0.10)
                if there(*at(v, 0.4)) and not over(x, y) and not hole2(x, y):
                    free = there(*at(v, -0.6)) or any(f['store'] in whole and min(f['x0'], f['x1']) - 0.3 < x < max(f['x0'], f['x1']) + 0.3 and min(f['y0'], f['y1']) - 0.3 < y < max(f['y0'], f['y1']) + 0.3 for f in L2.fronts); g = G2(x, y); q.__dict__.get('white') or min(math.dist((x, y), p) for p in DATA['columns']['court']) < 1.3 or column(2, x, y, g if free else g + HEAD[2], z0 + 0.01, 1 - q.k)      # (at the corners of the court its own columns stand already)
    x0, x1, y0, y1 = -13.73, 13.74, COURT.y0, COURT.y1; z0, z1 = COURT.ring; corner = 0.23
    for a, b in (((x0 - corner, y0), (x1 + corner, y0)), ((x0 - corner, y1), (x1 + corner, y1)), ((x0, y0 + corner), (x0, y1 - corner))):      # (on the east side lies the edge of level 3)
        T = cross(a, b, EDGES)
        for s, t in zip(T, T[1:]): p, q = mix(a, b, s), mix(a, b, t); S.bar(cell(2, *mix(p, q, 0.5)), 'ring', beam_, (*p, (z0 + z1) / 2), (*q, (z0 + z1) / 2), 0.46, z1 - z0, ends=(1, 1))
    for x, y in DATA['columns']['court']:
        side = abs(abs(y) - 9.3) > 0.1; k = 1 if side else 0; column(1, x, y, 0, Z[2] - BAND - BEAM, k); column(2, x, y, Z[2], Z[3] - BAND - BEAM if side else z0, k); side or column(2, x, y, z1, COURT.low(9.3), 0, head=False)
    for h in L2.holes:      # under the galleries: a column at every line of frames, a little back from the edge
        for a, b in sides(h):
            l = math.dist(a, b); d = ((b[0] - a[0]) / max(l, 1e-6), (b[1] - a[1]) / max(l, 1e-6)); k = 1 if abs(d[1]) > 0.9 else 0
            if l < 8.5 or abs(d[k]) < 0.98 or k != (arm_of(*mid(h))[0] in 'NS') or arm_of(*mid(h))[0] in 'AVLR' or mid(h)[0] < -36 or max(abs(a[0]), abs(b[0])) < 14 and max(abs(a[1]), abs(b[1])) < 9.6: continue      # (those of the court stand there already, west of it they are white)
            for v in lined[1 - k]:
                s = (v - a[k]) * d[k]
                if -0.4 <= s <= l + 0.4:
                    s = min(max(s, 0.0), l); x, y = a[0] + d[0] * s + d[1] * 0.26, a[1] + d[1] * s - d[0] * 0.26; z = G2(x, y)
                    if not (L1.floor(x, y) and not L1.hole(x, y) and G1.piece(x, y)[0] == 'b'): continue
                    if any(off(f, x, y) < 1.4 for f in L1.fronts): p = (a[0] + d[0] * s - d[1] * 0.012, a[1] + d[1] * s + d[0] * 0.012); S.bar(cell(1, x, y), 'head', concrete, (*p, z - BAND - BEAM + 0.004), (*p, z - BAND), 0.5, 0.05, (-d[1], d[0], 0), skip='b')      # (where a store lies right behind the edge its columns stand in its wall: all one sees is a rib on the beam)
                    else: column(1, x, y, G1(x, y), z - BAND - BEAM, k)
    stood = set()
    for f in L1.fronts:      # along the long concourse they stand in the line of the stores' fronts: one sees those between two stores (the others are behind the glass)
        if abs(f['x1'] - f['x0']) > 0.1 or not (-10.5 < f['x0'] < -0.5 or 0.5 < f['x0'] < 11): continue
        lo, hi = sorted((f['y0'], f['y1'])); o = 1 if f['side'] == 'e' else -1
        if not -113 < lo < 112: continue
        for q in ZONES:
            if q.k or not q.frames or q.arm[0] not in 'NS': continue
            for v in q.frames:
                e, g = min(((lo, -1), (hi, 1)), key=lambda t: abs(t[0] - v)); y = round(e + g * 0.2, 1)
                if abs(v - e) < 1.45 and lo - 0.7 < v < hi + 0.7 and not any(abs(y - b) < 1.5 and a == o * (f['x0'] > 0) for a, b in stood): stood.add((o * (f['x0'] > 0), y)); x = f['x0'] + o * 0.12; column(1, x, y, G1(x + o * 0.3, y), G2(x + o * 0.3, y) - SLAB, 1)
    for x, y in ((68.9, 9.45), (79.6, 9.45)): column(1, x, y, G1(x, y), G2(x, y) - BAND - BEAM, 0)      # two at the inner corners of the opening before Macy's
    x, y = -58.77, 55.08; column(1, x, y, G1(x, y), G2(x, y) - SLAB, 0, 0.36, False, white); column(2, x, y, G2(x, y), ceil(2, x, y), 0, 0.36, False, white)      # a thin white one beside the round opening
    for h in L2.holes:      # west of the court the columns are smooth and white: along the long sides of the openings, from the floor of level 1 up to the flat ceiling
        if arm_of(*mid(h))[0] not in 'WAL' or mid(h)[0] > -36 and arm_of(*mid(h)) == 'W': continue
        for a, b in sides(h):
            l = math.dist(a, b)
            if l < 6.5 or l < max(math.dist(*e) for e in sides(h)) - 0.5: continue      # (not at its short ends: there one walks)
            d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); m = max(1, round(l / 9.2))
            for i in range(m):
                s = l * (i + 0.5) / m; x, y = a[0] + d[0] * s + d[1] * 0.42, a[1] + d[1] * s - d[0] * 0.42
                if L1.floor(x, y) and not L1.hole(x, y) and G1.piece(x, y)[0] == 'b' and G2.piece(x, y)[0] == 'b': column(1, x, y, G1(x, y), G2(x, y) - SLAB, 0, 0.5, False, white); column(2, x, y, G2(x, y), ceil(2, x, y), 0, 0.5, False, white)
    for s in (1, -1):      # the ducts over the ring beam
        y = s * (COURT.y1 - 0.85); n = 14; pts = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; xs = [-12.9 + 25.8 * i / 4 for i in range(5)]
        for a, b in zip(xs, xs[1:]): S.add('C.2', 'duct', pipe, [(x, y + u * 0.52, 11.62 + w * 0.52) for x in (a, b) for u, w in pts], [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)], [(x, i * 0.233) for x in (a, b) for i in range(n + 1)], [(0, u, w) for _ in (a, b) for u, w in pts])
        S.tube('C.2', 'rail', steel, [(-13.2, s * 8.92, 10.92), (13.2, s * 8.92, 10.92)], 0.03, 5)      # (under them a steel track with small spots)
        for i in range(9): x = -12 + 3 * i; S.tube('C.2', 'post', steel, [(x, s * 8.92, 10.92), (x, s * 8.80, 10.78), (x + 0.02, s * 8.55, 10.58)], 0.055, 6)
        for x, e in ((xs[0], -1), (xs[-1], 1)): S.face('C.2', 'duct_end', white, [(x, y + u * 0.52, 11.62 + w * 0.52) for u, w in pts[:-1]], (e, 0, 0))
        for x in xs[1:-1]: S.block('C.2', 'outlet', white, x - 0.45, y - s * 0.62 - 0.28, 11.3, x + 0.45, y - s * 0.62 + 0.28, 11.86); S.face('C.2', 'grille', dark, [(x - 0.38, y - s * 0.91, 11.37), (x + 0.38, y - s * 0.91, 11.37), (x + 0.38, y - s * 0.91, 11.79), (x - 0.38, y - s * 0.91, 11.79)], (0, -s, 0))

    # ------------------------------------------------------------------------- stairs: gray treads between cheeks of wood, glass on them
    def flight(a, b, z0, z1, w, n):      # a, b: the middle of its foot and of its head; n: how many risers
        a, b = Vector((*a, 0)), Vector((*b, 0)); l = (b - a).length; d = (b - a) / l; r = Vector((d.y, -d.x, 0)); h = (z1 - z0) / n; g = l / max(1, n - 1); c = cell(1 if z0 < 5 else 2, *mix(a, b, 0.5)[:2]); at = lambda s, e, z: a + d * s + r * e + Vector((0, 0, z)); W = w / 2; X = W + 0.08
        for i in range(n):
            z = z0 + h * i; S.face(c, 'riser', tread, [at(g * i, -W, z), at(g * i, W, z), at(g * i, W, z + h), at(g * i, -W, z + h)], -d)
            if i < n - 1: S.face(c, 'step', tread, [at(g * i, -W, z + h), at(g * i, W, z + h), at(g * (i + 1), W, z + h), at(g * (i + 1), -W, z + h)], UP)
        line = lambda s: z0 + h + (z1 - z0 - h) * s / l; low = lambda s: max(z0, line(s) - 0.45); S.face(c, 'soffit', cherry, [at(0, -X, low(0)), at(0, X, low(0)), at(l, X, low(l)), at(l, -X, low(l))], Vector((0, 0, -1)) + d * 0.5)
        for e in (1, -1):
            S.face(c, 'cheek', cherry, [at(0, e * X, low(0)), at(l, e * X, low(l)), at(l, e * X, line(l) + 0.12), at(0, e * X, line(0) + 0.12)], r * e); S.face(c, 'cheek_in', steel, [at(0, e * W, z0), at(l, e * W, line(l) - h), at(l, e * W, line(l) + 0.12), at(0, e * W, line(0) + 0.12)], r * -e); S.face(c, 'cheek_top', steel, [at(0, e * W, line(0) + 0.12), at(l, e * W, line(l) + 0.12), at(l, e * X, line(l) + 0.12), at(0, e * X, line(0) + 0.12)], UP); S.face(c, 'cheek_end', cherry, [at(0, e * W, z0), at(0, e * X, z0), at(0, e * X, line(0) + 0.12), at(0, e * W, line(0) + 0.12)], -d)
            sheet(c, lambda s, k, h_: at(s, e * (X + 0.005 - k), line(min(max(s, 0), l)) + 0.09 + h_), l, tuple(r[:2]) if e < 0 else tuple((-r)[:2]), top=0.95); S.tube(c, 'rail', steel, [at(-0.28, e * (W - 0.05), line(0) + 0.92), at(0, e * (W - 0.05), line(0) + 0.96), at(l, e * (W - 0.05), line(l) + 0.96)], 0.021)
    def landing(p, z, bare, n=1, under=0.86):      # a platform (its outline counterclockwise): gray floor, wood underneath and round its open sides, with glass on them
        c = cell(n, *mid(p)); p = [tuple(q) for q in p]; S.face(c, 'landing', tread, [(*q, z) for q in p], UP); S.face(c, 'landing_under', cherry, [(*q, z - under) for q in p], DOWN)
        for j, (a, b) in enumerate(sides(p)):
            l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); i = (-d[1], d[0]); at = lambda s, e, h=0.0: (a[0] + d[0] * s + i[0] * e, a[1] + d[1] * s + i[1] * e, z + h); t = 0.06 if j in bare else 0; S.face(c, 'landing_side', cherry, [at(0, 0, -under), at(l, 0, -under), at(l, 0, t), at(0, 0, t)], (-i[0], -i[1], 0))
            if j in bare: S.bar(c, 'curb', steel, at(0, 0.045, 0.03), at(l, 0.045, 0.03), 0.09, 0.062); sheet(c, at, l, i, foot=0.06); K.solid.append(dict(wall=[[round(v, 3) for v in a], [round(v, 3) for v in b]], z0=round(z - 0.1, 3), z1=round(z + 1.1, 3)))
    for M in STAIRS: [flight(f['a'], f['b'], f['z0'], f['z1'], f['w'], f['n']) for f in M['flights']]; [landing(q['poly'], q['z'], q['open'], 1 if q['z'] < 6 else 2, 0.86 if q['z'] < 6 else 0.5) for q in M['landings']]
    for e in DATA['stairs']:      # straight ones, with a landing half way
        if e in STAIRS: continue
        a, b = e['from'], e['to']; rise = b[2] - a[2]; n = round(rise / 0.169); l = math.dist(a[:2], b[:2]); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n1 = n // 2; g = 0.29; s0 = g * (n1 - 1); s1 = l - g * (n - n1 - 1); at = lambda s, w=0: (a[0] + d[0] * s + d[1] * w, a[1] + d[1] * s - d[0] * w); z = a[2] + rise * n1 / n; w = e['w'] / 2 + 0.08
        flight(at(0), at(s0), a[2], z, e['w'], n1); flight(at(s1), at(l), z, b[2], e['w'], n - n1); landing(ccw([at(s0, w), at(s1, w), at(s1, -w), at(s0, -w)]), z, [0, 2], 2, 0.45)

    # ------------------------------------------------------------------------- escalators: all of them but the steps, which the page draws and moves. Between the two combs: flat, a slope of 30 degrees, flat; plates of steel before them
    enamel = K.paint('#e9e4d8', 0.4, name='enamel_'); BEND = 2.0      # the radius with which slope and landing run into one another
    for e in DATA['escalators']:
        a, b = sorted((e['from'], e['to']), key=lambda p: p[2]); H = b[2] - a[2]; l = math.dist(a[:2], b[:2]); d = Vector(((b[0] - a[0]) / l, (b[1] - a[1]) / l, 0)); r = Vector((d.y, -d.x, 0)); w, X = 0.51, 0.78; c = cell(1, *mix(a[:2], b[:2], 0.5)); end = l + 1.05
        f = (l - H / math.tan(math.radians(30))) / 2; at = lambda s, o, z: Vector((a[0], a[1], 0)) + d * s + r * o + Vector((0, 0, z)); line = lambda s: a[2] + H * min(1, max(0, (s - f) / (l - 2 * f))); foot = lambda s: cell(1 if line(s) < 4 else 2, *at(s, 0, 0)[:2])
        t = BEND * math.tan(math.radians(15)); arc = [(BEND * math.sin(q), BEND * (1 - math.cos(q))) for q in [math.radians(7.5 * i) for i in range(5)]]; U = [(-0.75, a[2])] + [(f - t + u, a[2] + v) for u, v in arc] + [(l - f + t - u, b[2] - v) for u, v in arc[::-1]] + [(end, b[2])]
        for s0, s1, z in ((-1.2, 0.0, a[2]), (l, l + 1.2, b[2])): S.face(foot(s0 + 0.6), 'plate', steel, [at(s0, -0.6, z + 0.006), at(s1, -0.6, z + 0.006), at(s1, 0.6, z + 0.006), at(s0, 0.6, z + 0.006)], UP)
        for s0, s1, z in ((-0.02, 0.28, a[2]), (l - 0.28, l + 0.02, b[2])): S.face(foot(s0), 'comb', dark, [at(s0, -w, z + 0.012), at(s1, -w, z + 0.012), at(s1, w, z + 0.012), at(s0, w, z + 0.012)], UP)
        low = lambda y: max(a[2], y - 0.85); cut = lambda s0, y0, s1, y1: s0 + (s1 - s0) * (a[2] + 0.85 - y0) / (y1 - y0) if y0 - 0.85 < a[2] < y1 - 0.85 else None      # (its lower edge: along the floor first, from `cut` on up with the slope)
        for (s0, y0_), (s1, y1_) in zip(U, U[1:]):
            q = cut(s0, y0_, s1, y1_)
            for o in (1, -1):      # skirt, deck, outside of the body, glass, the hand rail that runs round its two ends
                S.face(c, 'skirt', dark, [at(s0, o * w, y0_ - 0.12), at(s1, o * w, y1_ - 0.12), at(s1, o * w, y1_ + 0.24), at(s0, o * w, y0_ + 0.24)], r * -o); S.face(c, 'deck_', steel, [at(s0, o * w, y0_ + 0.24), at(s1, o * w, y1_ + 0.24), at(s1, o * X, y1_ + 0.24), at(s0, o * X, y0_ + 0.24)], UP + d * -0.3); S.face(c, 'pane', glass, [at(s0, o * 0.64, y0_ + 0.24), at(s1, o * 0.64, y1_ + 0.24), at(s1, o * 0.64, y1_ + 0.93), at(s0, o * 0.64, y0_ + 0.93)], r * -o)
                S.face(c, 'body', steel, [at(s0, o * X, y0_ + 0.17), at(s1, o * X, y1_ + 0.17), at(s1, o * X, y1_ + 0.24), at(s0, o * X, y0_ + 0.24)], r * o); S.face(c, 'body', enamel, [at(s0, o * X, low(y0_)), *([at(q, o * X, a[2])] if q else []), at(s1, o * X, low(y1_)), at(s1, o * X, y1_ + 0.17), at(s0, o * X, y0_ + 0.17)], r * o)
            if y1_ - 0.85 > a[2] + 0.01: q = q or s0; S.face(c, 'body', enamel, [at(q, -X, low(y0_)), at(q, X, low(y0_)), at(s1, X, low(y1_)), at(s1, -X, low(y1_))], (d.x * 0.5, d.y * 0.5, -1))
        for o in (1, -1):
            turn = lambda s, z, q, k=0.33: [at(s + q * k * math.sin(t), o * 0.64, z + 0.62 + k * math.cos(t)) for t in [math.pi * i / 6 for i in range(7)]]; S.tube(c, 'belt', rubber, turn(-0.75, a[2], -1)[::-1] + [at(s, o * 0.64, y + 0.95) for s, y in U[1:-1]] + turn(end, b[2], 1), 0.036, 6)
            for s, z, q in ((-0.75, a[2], -1), (end, b[2], 1)): S.face(c, 'body', steel, [at(s, o * w, z), at(s, o * X, z), at(s, o * X, z + 0.24), at(s, o * w, z + 0.24)], d * q); S.face(c, 'pane', glass, turn(s, z, q, 0.31), r * -o)
        if e['id'].startswith(('macys_home', 'south_lower')):      # nobody goes down there today: a gate across the plates
            for s in (-0.6, 0.6): S.bar(c, 'gate', dark, at(l + 0.95, s, b[2]), at(l + 0.95, s, b[2] + 1.1), 0.05, 0.05, d, (1, 1))
            for z in (0.15, 0.62, 1.08): S.bar(c, 'gate', dark, at(l + 0.95, -0.6, b[2] + z), at(l + 0.95, 0.6, b[2] + z), 0.035, 0.035)

    # ------------------------------------------------------------------------- the lift tower in the center court: clear glass in thin bars of wood, a band of wood at each floor, steel tubes inside. The cabins and the leaves of their doors belong to the page: they move
    zt = TOWER['height']; hub = mid(tower)
    slate_ = K.paint('#3a4144', 0.45, name='slate_'); girder = K.paint('#5f6b6e', 0.5, name='girder_'); smoke = K.glass('#66757a')      # (its glass is gray: by day the tower stands in the bright court as a dark block)
    for a, b, bays in ((TA, TB, [0, 0.18, 0.60, 1]), (TB, TC, [0, 0.5, 1]), (TA, TD, [0, 0.5, 1])):
        l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); m = mix(a, b, 0.5); o = (d[1], -d[0]); o = o if (m[0] - hub[0]) * o[0] + (m[1] - hub[1]) * o[1] > 0 else (-o[0], -o[1]); at = lambda s, z, e=0.0: (a[0] + d[0] * s + o[0] * e, a[1] + d[1] * s + o[1] * e, z)
        for n, (za, zb) in enumerate(((0.0, Z[2] - 0.57), (Z[2] + 0.03, Z[3] - 0.57), (Z[3] + 0.03, zt)), 1):
            c = 'C.%d' % min(n, 2)
            for s, t in zip(bays, bays[1:]): S.face(c, 'pane', smoke, [at(s * l, za), at(t * l, za), at(t * l, zb), at(s * l, zb)], (*o, 0))
            for s in bays: S.bar(c, 'bar', maple, at(s * l, za, 0.02), at(s * l, zb, 0.02), 0.07, 0.09, (*o, 0))
            for z in (Z[n] + 2.4, zb - 0.17): S.bar(c, 'beam', girder, at(0.25, z, -0.32), at(l - 0.25, z, -0.32), 0.14, 0.32, ends=(1, 1))      # (gray blue steel behind the glass: through it one always sees how it is made)
            for z in (za + 0.05, za + (zb - za) * 0.36, za + (zb - za) * 0.72, zb - 0.04): S.bar(c, 'bar', maple, at(0, z, 0.02), at(l, z, 0.02), 0.09, 0.06)
        for z in (Z[2], Z[3]):
            for j in range(3): s, t = l * j / 3 + 0.004, l * (j + 1) / 3 - 0.004; S.face('C.2', 'band', maple, [at(s, z - 0.57, 0.08), at(t, z - 0.57, 0.08), at(t, z + 0.03, 0.08), at(s, z + 0.03, 0.08)], (*o, 0))
            S.face('C.2', 'band', maple, [at(0, z + 0.03, 0.08), at(l, z + 0.03, 0.08), at(l, z + 0.03, -0.05), at(0, z + 0.03, -0.05)], UP); S.face('C.2', 'band', maple, [at(0, z - 0.57, 0.08), at(l, z - 0.57, 0.08), at(l, z - 0.57, -0.05), at(0, z - 0.57, -0.05)], DOWN)
        S.bar('C.2', 'bar', maple, at(0, zt, 0.0), at(l, zt, 0.0), 0.16, 0.14); K.solid.append(dict(wall=[[round(v, 3) for v in a], [round(v, 3) for v in b]], z0=0.0, z1=zt))
    l = math.dist(TA, TB); d = ((TB[0] - TA[0]) / l, (TB[1] - TA[1]) / l); i = ((TD[0] - TA[0]) / math.dist(TA, TD), (TD[1] - TA[1]) / math.dist(TA, TD)); q = lambda s, e: (TA[0] + d[0] * s + i[0] * e, TA[1] + d[1] * s + i[1] * e); deep = 0.58 * math.dist(TA, TD)
    S.face('C.2', 'lid', white, [(*p, zt - 0.02) for p in (TA, TB, TC, TD)], DOWN); S.face('C.2', 'lid', white, [(*p, zt + 0.07) for p in (TA, TB, TC, TD)], UP)
    face, w = l * 0.39, l * 0.21 - 0.06; o = (-i[0], -i[1]); at = lambda s, z, e: (*[TA[k] + d[k] * s + o[k] * e for k in (0, 1)], z); zc = (Z[3] + zt) / 2 + 0.55; S.face('C.2', 'clock', K.paint('#5f7f8e', 0.18, name='clock_'), [at(face - w, zc - 1.12, 0.03), at(face + w, zc - 1.12, 0.03), at(face + w, zc + 1.12, 0.03), at(face - w, zc + 1.12, 0.03)], (*o, 0))      # the clock in its uppermost field toward the stairs: a plate of gray blue glass with twelve white strokes (the hands are the page's)
    for k in range(12): a = math.pi * k / 6; u, v = math.sin(a), math.cos(a); S.bar('C.2', 'clock', white, at(face + u * 0.72, zc + v * 0.72, 0.045), at(face + u * 0.93, zc + v * 0.93, 0.045), 0.045, 0.02, (*o, 0), (1, 1))
    for s in (0.40, l / 2, l - 0.40): S.tube('C.2', 'pipe', steel, [(*q(s, 0.35), 0.0), (*q(s, 0.35), zt - 0.05)], 0.11, 10)
    for n in (1, 2, 3):      # the front of the shaft at each floor: steel, with two doors in it, 1.12 wide and 2.12 high
        c = 'C.%d' % min(n, 2); z = Z[n]; h = 2.9; cut = [0.05] + [v for s in (l * 0.29, l * 0.71) for v in (s - 0.56, s + 0.56)] + [l - 0.05]
        for j, (s, t) in enumerate(zip(cut, cut[1:])): S.bar(c, 'lift_front', slate_, (*q(s, deep), z + (h if j % 2 == 0 else h + 2.12) / 2), (*q(t, deep), z + (h if j % 2 == 0 else h + 2.12) / 2), 0.10, h if j % 2 == 0 else h - 2.12, ends=(1, 1))

    # ------------------------------------------------------------------------- light: sunken spots in every ceiling, twice as close as the lamps that stand for them; white lines in the wood under the bridges; every store throws the light of its window out into the hall. (The day comes in by itself: panes)
    DIM = dict(A=0.5, E=0.62, W=0.7, Q=0.55, L=0.45, R=0.55, V1=0.5, V2=0.5)      # (under the low flat ceilings the same lamps would be twice too bright: measured against photographs)
    MORE = {('N1', 1): 1.25, ('N2', 1): 1.55, ('S1', 1): 1.9, ('S2', 1): 1.4, ('E', 1): 1.6, ('S1', 2): 1.5, ('S2', 2): 1.5, ('S3', 2): 1.5}      # (so that the floors of all arms come out about as bright as that of the court)
    def spot(n, x, y, lm, strip_=None):      # one light, where one sees it; lm: and what it gives, if it is one that counts
        z = ceil(n, x, y); c = cell(n, x, y)
        if strip_ is None: S.add(c, 'light', bulb, [(x + 0.075 * math.cos(t), y - 0.075 * math.sin(t), z - 0.006) for t in [math.pi * j / 4 for j in range(8)]], [tuple(range(8))], [(0, 0)] * 8)
        else: w, d_ = (0.38, 0.055) if strip_ else (0.055, 0.38); S.face(c, 'light', bulb, [(x - w, y - d_, z - 0.006), (x + w, y - d_, z - 0.006), (x + w, y + d_, z - 0.006), (x - w, y + d_, z - 0.006)], DOWN)
        if lm: a = arm_of(x, y); K.lamp('spot', x, y, z - 0.03, lm=lm * DIM.get(a, 1) * MORE.get((a, n), 1), k=3100, deg=90, soft=0.7)
    for n, L in ((1, L1), (2, L2), (3, L3)):
        for arm, (x0, y0, x1, y1) in ARMS.items():
            q = reach(L, arm)
            if not q: continue
            a0, a1, b0, b1 = q; nx, ny = max(1, round((a1 - a0) / 2.4)), max(1, round((b1 - b0) / 2.4))
            for i in range(nx):
                for j in range(ny):
                    x, y = a0 + (a1 - a0) * (i + 0.5) / nx, b0 + (b1 - b0) * (j + 0.5) / ny
                    play = n == 3 and bool(cove) and within(x, y, cove); on = (lambda u, v: within(u, v, cove)) if play else L.floor      # (the playground of level 3: under its hood)
                    if arm_of(x, y) != arm or not on(x, y) or L.hole(x, y) or n < 3 and hole2(x, y) or n == 3 and not open3(x, y) or within(x, y, tower): continue
                    k = lid(x, y) if n == 2 else lid3(x, y) if n == 3 and not play else ('flat',)
                    if k is None or k[0] not in ('flat', 'over') or not all(on(x + e, y + g) for e, g in ((0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3))): continue
                    spot(n, x, y, 1700 if play else 7600 if i % 2 == j % 2 == 0 else 0, (arm[0] in 'NSV') if n == 1 and bridge(x, y) else None)
    for q in ZONES:      # in the smooth panels under the slopes of the roof: three between two frames on each side
        if q.half < q.panel: continue
        for v0, v1 in zip(q.frames, q.frames[1:]):
            for w in (q.lo - q.mid, q.hi - q.mid):
                for t, e in ((0.22, 0.45), (0.5, 0.75), (0.78, 0.45)):
                    s = 1 if w > 0 else -1; x, y = q.at(s * (q.panel + (abs(w) - q.panel) * e), v0 + (v1 - v0) * t, 0)[:2]; k = lid(x, y)
                    if v1 - v0 > 4 and k and k[0] not in kinds and k[1] == 'panel': spot(2, x, y, 9500 if t == 0.5 else 0)
    for x, y in ((17.6, -4.6), (17.6, 0.2), (23.2, -4.6), (23.2, 4.6), (28.8, -4.6), (28.8, 4.6)):      # under level 3, before the cafe: square frames of thin steel on wires, sixteen short glowing rods hanging from each
        z = COVER - 0.42; c = cell(2, x, y)
        for e, g in ((1, 0), (-1, 0), (0, 1), (0, -1)): S.bar(c, 'mullion', steel, (x + e * 0.95 - g * 0.95, y + g * 0.95 - e * 0.95, z), (x + e * 0.95 + g * 0.95, y + g * 0.95 + e * 0.95, z), 0.04, 0.04); S.tube(c, 'post', steel, [(x + (e + g) * 0.93, y + (g - e) * 0.93, z), (x + (e + g) * 0.93, y + (g - e) * 0.93, COVER)], 0.006, 4); [S.tube(c, 'light', bulb, [(x + e * 0.95 + g * u, y + g * 0.95 + e * u, z - 0.03), (x + e * 0.95 + g * u, y + g * 0.95 + e * u, z - 0.30)], 0.022, 5) for u in (-0.66, -0.22, 0.22, 0.66)]
        K.lamp('bulb', x, y, z - 0.35, lm=2600, k=2800, r=0.5)
    for x, y, z in MASTS: K.lamp('spot', x, y, z + 3.25, lm=8000 * min(1.0, max(0.1, (ceil(2, x, y) - z - 3.25) / 3.4) ** 1.5), k=3300, deg=130, soft=0.9, aim=(x, y, z + 6))      # the wings on the masts throw their light at the roof: in the evening it is about as bright as the floor, under dark blue glass (more would make it too bright by day, when the lamps burn as well)
    for i in range(9): [K.lamp('spot', -12 + 3 * i, s * 8.5, 10.5, lm=40000, k=2900, deg=55, soft=0.6, aim=((-12 + 3 * i) * 0.92, s * 2.6, 0.0)) for s in (1, -1)]      # the spots on the track under the ducts light the floor of the court
    for x, y, u, v in [(x, s * 8.95, 0, -s) for x in (-11.4, -6.9, -2.3, 2.3, 6.9, 11.4) for s in (1, -1)] + [(-13.35, y, 1, 0) for y in (-6.2, 0.0, 6.2)]:      # and so do lamps on the ring beam of the court
        K.lamp('spot', x, y, 11.05, lm=25000, k=3300, deg=130, soft=0.9, aim=(x + u * 2.2, y + v * 2.2, 15.0)); [S.bar('C.2', 'post', steel, (x + v * e, y + u * e, 10.86), (x + v * e + u * 0.10, y + u * e + v * 0.10, 11.0), 0.26, 0.20, (u or 1e-3, v, 0), (1, 1)) for e in (-0.2, 0.2)]
    for L in (L1, L2, L3):
        for f in L.fronts:
            a, b = (f['x0'], f['y0']), (f['x1'], f['y1']); l = math.dist(a, b)
            if l < 1.2 or f['kind'] == 'vacant': continue
            d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); nx, ny = d[1], -d[0]; z = f.get('z', L.g(*mix(a, b, 0.5))); m = mix(a, b, 0.5); h = HEAD[L.n] - 0.6
            if f['store'] in ('nordstrom', 'macys'): e = shift(L.n, f); m = (m[0] + d[0] * e, m[1] + d[1] * e); l = 8.0 if f['store'] == 'nordstrom' else 4.4; h = 2.5; z -= 0.15      # (of these two only the gate is open)
            K.lamp('panel', m[0] + nx * 0.02, m[1] + ny * 0.02, z + 0.3 + h / 2, lm=130 * l * h, k=3300, w=l * 0.94, d=h, aim=(m[0] + nx * 3, m[1] + ny * 3, z + 0.3 + h / 2))
    # ------------------------------------------------------------------------- there for the light only (the page never sees it): boards behind the stores' openings, so that no light goes through a store from one arm into the next; the steps of the escalators; simple shapes of what stands in the hall, if somebody gives them (MALLSHADE: a folder with standins.json and spots.json)
    inner = K.paint('#a59a8c', 0.9, name='shade_store'); thing, leaf = K.paint('#5b4a3b', 0.8, name='shade_thing'), K.paint('#4c5a34', 0.9, name='shade_leaf'); soft = K.paint('#a5a8a6', 0.9, name='shade_soft')      # (soft: the padded things of the playground, white, light blue and all colors)
    for L in (L1, L2, L3):
        for f in L.fronts:
            a, b = (f['x0'], f['y0']), (f['x1'], f['y1']); l = math.dist(a, b)
            if l > 0.1: d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (d[1], -d[0]); z = f.get('z', L.g(*mix(a, b, 0.5))); a, b = [(c[0] - n[0] * 0.33, c[1] - n[1] * 0.33) for c in (a, b)]; S.face(cell(L.n, *mix(a, b, 0.5)), 'shade_store', inner, [(*a, z), (*b, z), (*b, z + HEAD[L.n]), (*a, z + HEAD[L.n])], (*n, 0))
    for e in DATA['escalators']:
        a, b = sorted((e['from'], e['to']), key=lambda p: p[2]); l = math.dist(a[:2], b[:2]); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); f = (l - (b[2] - a[2]) / math.tan(math.radians(30))) / 2; at = lambda s, o, z: (a[0] + d[0] * s + d[1] * o, a[1] + d[1] * s - d[0] * o, z); q = [(0, a[2]), (f, a[2]), (l - f, b[2]), (l, b[2])]; [S.face(cell(1, *mix(a[:2], b[:2], 0.5)), 'shade_steps', tread, [at(s, -0.5, y), at(s, 0.5, y), at(t, 0.5, z), at(t, -0.5, z)], UP) for (s, y), (t, z) in zip(q, q[1:])]
    if os.environ.get('MALLSHADE'):
        q = Path(os.environ['MALLSHADE']); shapes = json.loads((q / 'standins.json').read_text())['kinds']
        for t in json.loads((q / 'spots.json').read_text())['things']:
            if t['k'] not in shapes: continue
            g = shapes[t['k']]; r = math.pi - math.radians(t.get('h', 0)); u, w = math.cos(r), math.sin(r); green = any(k in t['k'] for k in ('fig', 'pot', 'trough')); S.add(cell(t.get('n', 1), t['x'], t['y']), 'shade_thing', soft if '_cove_' in t['k'] else leaf if green else thing, [(t['x'] + x * u - y * w, t['y'] + x * w + y * u, t['z'] + z) for x, y, z in g['v']], [tuple(f) for f in g['f']], [(0.0, 0.0)] * len(g['v']))
    S.done()

    # ------------------------------------------------------------------------- what the page has to know of the arms: their boxes, a place in each of them to look from which of the others one sees from there (worked out by rays)
    K.arms = None if os.environ.get('NOARMS') else see(K, (L1, L2, L3), hole2, open3)      # (takes some ten seconds: NOARMS=1 for whoever only wants to look)
    c = lambda n, at, look, lens=17.5: K.cam(n, at, look, lens)
    c('court', (14.86, 0.22, 7.03), (14.86 - 9.57, 0.22 - 2.74, 7.03 + 0.93)); c('south', (5.16, -144.24, 6.15), (5.22, -134.24, 5.86)); c('north', (-3.97, 69.44, 7.99), (-3.97 - 4.43, 69.44 + 8.65, 7.99 - 2.36)); c('zara', (5.1, -18.64, 7.05), (4.96, -28.64, 7.19), 19.8); c('court2', (12.18, -9.84, 7.08), (12.18 - 6.51, -9.84 + 7.59, 7.03), 17.1); c('court3', (-17.73, 10.43, 7.02), (-17.73 + 7.77, 10.43 - 6.25, 6.36), 32.2); c('court1', (-15, -10, 1.65), (6, 4, 5.0)); c('north1', (-7.8, 24, 1.65), (-4.4, 70, 4.4)); c('east', (24, 0, 1.65), (70, 0, 4.4)); c('west', (-22, -1.5, 7.05), (-62, -1.5, 7.2)); c('round', (-82, 60, 2.55), (-60, 60, 3.9)); c('v2', (-69.3, 75, 2.55), (-69.3, 130, 3.9)); c('link', (-52, 60, 7.95), (-15, 60, 8.1)); c('gate', (-84, -1.5, 2.1), (-99.6, -1.5, 2.4)); c('step', (5.0, -22.0, 1.65), (5.0, -45.0, 0.4)); c('macys', (60, 5.0, 7.95), (86, 5.0, 8.3))


def see(K, levels, hole2, open3):      # rays from every place one can stand on in an arm to points all over the others: one that gets through is enough
    from mathutils.bvhtree import BVHTree; import random; V, F, own = [], [], {}; r = random.Random(3)
    for o in K.col['shell'].objects:
        if o.type != 'MESH': continue
        k = len(V); V += [v.co.copy() for v in o.data.vertices]; own.setdefault(o['cell'], []).extend((p.area, p.center + p.normal * 0.03, [o.data.vertices[v].co + p.normal * 0.03 for v in p.vertices]) for p in o.data.polygons if p.area > 0.02 and not o.get('shade'))
        if o.data.materials[0].name.split('.')[0] not in ('glass', 'glow'): F += [[k + i for i in p.vertices] for p in o.data.polygons]
    for L in levels:      # (where a store is, one looks into the store, not through it)
        for f in L.fronts: z = f.get('z', L.g((f['x0'] + f['x1']) / 2, (f['y0'] + f['y1']) / 2)); k = len(V); V += [Vector((f[a], f[b], z + h)) for a, b, h in (('x0', 'y0', -0.1), ('x1', 'y1', -0.1), ('x1', 'y1', HEAD[L.n] + 0.1), ('x0', 'y0', HEAD[L.n] + 0.1))]; F.append([k, k + 1, k + 2, k + 3])
    t = BVHTree.FromPolygons(V, F); stand = {}
    for L in levels:
        lines = [(Vector(a), Vector(b)) for p in L.outer + L.islands + L.holes for a, b in sides(p)]
        for arm, (x0, y0, x1, y1) in ARMS.items():
            for i in range(int((x1 - x0) / 3) + 1):
                for j in range(int((y1 - y0) / 3) + 1):
                    x, y = x0 + 1 + 3 * i, y0 + 1 + 3 * j
                    if arm_of(x, y) == arm and (L.floor(x, y) and not (L.n > 1 and hole2(x, y)) and not L.hole(x, y) if L.n < 3 else open3(x, y)): stand.setdefault('%s.%d' % (arm, L.n), []).append((x, y, L.g(x, y) + 1.6, min((p - Vector((x, y))).length for a, b in lines for w in [max(0, min(1, (Vector((x, y)) - a).dot(b - a) / max(1e-9, (b - a).length_squared)))] for p in [a + (b - a) * w])))
    def points(q):      # where to look at in an arm: at pieces picked by chance, at its largest, and at places spread over all of its area. (By chance alone, most are bits of railing, and an arm one sees only the roof of is missed: then the sky stands in its place)
        big = sorted(q, key=lambda e: -e[0]); pick = r.sample(q, min(len(q), 200)); wide = r.choices(q, [e[0] for e in q], k=320); return [e[1] for e in pick + big[:80]] + [e[1].lerp(r.choice(e[2]), r.random() * 0.9) for e in wide]
    out = []; look = {c: points(q) for c, q in own.items()}; next_ = lambda a, b: all(ARMS[a][i] <= ARMS[b][i + 2] + 0.1 and ARMS[b][i] <= ARMS[a][i + 2] + 0.1 for i in (0, 1))
    for c, q in sorted(stand.items()):
        x0, y0, x1, y1 = ARMS[c[:-2]]; m = Vector(((x0 + x1) / 2, (y0 + y1) / 2)); best = max(q, key=lambda p: min(p[3], 2.2) * 20 - (Vector(p[:2]) - m).length); eyes = [Vector(p[:3]) + Vector((0, 0, h)) for p in r.sample(q, min(len(q), 20)) for h in (0.0, 0.7)]; sees = [c]
        for d, w in sorted(look.items()):
            if d == c: continue
            if d[:-2] == c[:-2] or d[-1] == c[-1] and next_(d[:-2], c[:-2]): sees.append(d); continue      # (what lies beside it is always drawn)
            for e, g in ((e, g) for g in w for e in eyes if (g - e).length < 190):
                v = g - e; p, _, _, l = t.ray_cast(e, v.normalized(), v.length - 0.02)
                if p is None: sees.append(d); break
        n = int(c[-1]); lo = 4.2 if x0 < 34 and y1 <= -43 else 4.8; out.append(dict(id=c, box=[x0, y0, -7.0 if n == 1 else lo if n == 2 else 9.9, x1, y1, lo if n == 1 else 9.9 if n == 2 and '%s.3' % c[:-2] in stand else 22.0], sees=sees, mid=[round(v, 2) for v in best[:3]]))
    for a in out: a['sees'] += [b['id'] for b in out if a['id'] in b['sees'] and b['id'] not in a['sees']]      # (who is seen sees back)
    return out
