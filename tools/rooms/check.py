# check.py <room> [--out folder] [-n 16]      builds rooms/<room>.py and says what is wrong with its plan: a seat, an order spot or a stand nobody can get to, a line of the ways that runs through a table, a passage too tight for two.
# It also draws the plan (<room>_plan.png): solid things dark, where the player can walk white, where only one person fits yellow, what cannot be reached red; ways blue, seats green, staff orange, guests' spots violet.
# And it says what the triangles go into: the sum of every prop, the -n greatest first.
# And it looks around from every seat and way for surfaces that show their back: the page does not draw those.
# Run it with the Python that has Blender in it, like make.py
import sys, argparse, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import make
import numpy as np
from PIL import Image, ImageDraw

CELL, WIDE = 0.05, 0.28      # one square of the plan; half the width of the player (WIDE in 86_foot.js)


def away(K, X, Y):      # how far every point is from the nearest solid thing
    D = np.full(X.shape, 9.0)
    for s in K.solid:
        if s.get('z0', s.get('z', 0)) > 1.7 or (s.get('z1') or (s.get('z', 0) + s['box'][4] if 'box' in s else 9)) < 0.3: continue      # overhead, or one steps over it
        if 'wall' in s:
            P = s['wall']
            for (ax, ay), (bx, by) in zip(P, P[1:]): vx, vy = bx - ax, by - ay; u = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy or 1), 0, 1); D = np.minimum(D, np.hypot(X - ax - vx * u, Y - ay - vy * u))
        else:
            x0, y0, x1, y1, _ = s['box']; t = math.radians(180 - s['h']); c, n = math.cos(t), math.sin(t); dx, dy = X - s['x'], Y - s['y']; bx, by = c * dx + n * dy, -n * dx + c * dy
            qx, qy = np.maximum(np.maximum(x0 - bx, bx - x1), 0), np.maximum(np.maximum(y0 - by, by - y1), 0); D = np.minimum(D, np.hypot(qx, qy))
    return D


def flood(free, at):
    seen = np.zeros(free.shape, bool); st = [at] if free[at] else []
    if st: seen[at] = True
    while st:
        i, j = st.pop()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < free.shape[0] and 0 <= b < free.shape[1] and free[a, b] and not seen[a, b]: seen[a, b] = True; st.append((a, b))
    return seen


def within(O, X, Y):      # which points lie in an outline (a store at a corner may reach in front of the line its door stands in)
    c = np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(O, [*O[1:], O[0]]):
        if ay != by: c ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
    return c


def gate_in(a, b): l = math.dist(a, b); return ((a[0] + b[0]) / 2 - (b[1] - a[1]) / l * 0.45, (a[1] + b[1]) / 2 + (b[0] - a[0]) / l * 0.45)      # just inside the middle of a way in that goes from a to b


def look(K, out):
    f = K.front; xs, ys = np.arange(-K.w / 2 - 0.3, K.w / 2 + 0.3, CELL), np.arange(min(0, *(p[1] for p in K.outline or [[0, 0]])) - 0.6, K.d + 0.3, CELL); X, Y = np.meshgrid(xs, ys); D = away(K, X, Y)
    cell = lambda x, y: (min(len(ys) - 1, max(0, round((y - ys[0]) / CELL))), min(len(xs) - 1, max(0, round((x - xs[0]) / CELL)))); out_ = next((m['at'] for m in K.marks if m['kind'] == 'exit' and 'at' in m), None); g = f.get('gate'); door = tuple(out_) if out_ else gate_in(g['a'], g['b']) if g else ((f['door'][0] + f['door'][1]) / 2, 0.45)      # (a home upstairs has its door elsewhere: where one goes out again; a store at a corner may have it in the cut of the corner)
    inside = within(K.outline, X, Y) if K.outline else (Y > 0.02) & (Y < K.d) & (np.abs(X) < K.w / 2); can = flood((D > WIDE) & inside, cell(*door)); two = flood((D > 0.44) & inside, cell(*door)); bad = []
    near = lambda x, y, m, r: bool((m & (np.hypot(X - x, Y - y) < r)).any()); say = bad.append
    M = {}
    for m in K.marks: M.setdefault(m['kind'], []).append(m)
    tables = {t.get('id'): t for t in M.get('table', [])}
    if not can.any(): say('the door cannot be walked through')
    for i, s in enumerate(M.get('seat', [])):
        n = 'seat %d (%s, at %.2f, %.2f)' % (i, s.get('table'), s['x'], s['y'])
        if 'at' not in s: say(n + ': no "at"'); continue
        if not near(*s['at'], can, 0.12): say(n + ': its "at" %s cannot be reached' % (s['at'],))
        if math.hypot(s['at'][0] - s['x'], s['at'][1] - s['y']) > (1.6 if s.get('sort') == 'booth' else 1.3): say(n + ': its "at" is %.1f m away' % math.hypot(s['at'][0] - s['x'], s['at'][1] - s['y']))
        t = tables.get(s.get('table'))
        if s.get('table') and not t: say(n + ': there is no such table')
        if t and 'plate' not in s: say(n + ': no "plate"')
        if t and 'plate' in s:
            a = math.atan2(s['plate'][0] - s['x'], s['plate'][1] - s['y']); d = abs((math.degrees(a) - s['h'] + 180) % 360 - 180)
            if d > 45: say(n + ': looks %d degrees past its plate' % d)
            if math.hypot(s['plate'][0] - s['x'], s['plate'][1] - s['y']) > 0.75: say(n + ': its plate is %.2f m away' % math.hypot(s['plate'][0] - s['x'], s['plate'][1] - s['y']))
    for k in ('order', 'idle', 'mirror', 'rack', 'fridge', 'bed', 'sofa', 'closet', 'desk', 'window'):
        for s in M.get(k, []):
            if 'at' in s and k != 'order':      # (where one stands for it is what counts: a bed is wide. At a counter it is where things are put down)
                if not near(*s['at'], can, 0.15): say('%s: where one stands for it, (%.2f, %.2f), cannot be reached' % (k, *s['at']))
                continue
            if not near(s['x'], s['y'], can, 0.15 if k in ('order', 'idle') else 0.9): say('%s %s (%.2f, %.2f) cannot be reached' % (k, s.get('role', s.get('id', '')), s['x'], s['y']))
    segs = []
    for w in M.get('way', []):
        for p, q in zip(w['pts'], w['pts'][1:]):
            segs.append((p, q))
            if w.get('staff'): continue      # (staff go through gates and doors that are shut to the player)
            n = max(2, int(math.dist(p, q) / 0.05)); worst = min(float(D[cell(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n)]) for i in range(n + 1))
            if worst < 0.2: say('the way from %s to %s comes within %.2f m of something solid' % (p, q, worst))
    if segs:      # do they all hang together, and do they lead to every seat and stand
        P = {tuple(p) for s in segs for p in s}; G = {p: set() for p in P}; [(G[tuple(p)].add(tuple(q)), G[tuple(q)].add(tuple(p))) for p, q in segs]; first = min(P, key=lambda p: math.dist(p, door)); got, st = {first}, [first]
        while st:
            for q in G[st.pop()]:
                if q not in got: got.add(q); st.append(q)
        if P - got: say('ways that do not hang together with the one at the door: %s' % sorted(P - got)[:6])
        if math.dist(first, door) > 0.8: say('no way begins at the door')
        def off(x, y): return min(np.hypot(x - p[0] - (q[0] - p[0]) * u, y - p[1] - (q[1] - p[1]) * u) for p, q in segs for u in [max(0, min(1, ((x - p[0]) * (q[0] - p[0]) + (y - p[1]) * (q[1] - p[1])) / (math.dist(p, q) ** 2 or 1)))])
        for k in ('seat', 'order', 'stand', 'idle'):
            for s in M.get(k, []):
                x, y = s.get('at', (s['x'], s['y'])) if k == 'seat' else (s['x'], s['y'])
                if off(x, y) > (0.5 if k == 'stand' else 0.9): say('%s %s (%.2f, %.2f): the nearest way is %.1f m off' % (k, s.get('role', s.get('table', '')), x, y, off(x, y)))
    else: say('no ways')
    # the plan
    Z = 90; W, H = int((xs[-1] - xs[0]) * Z), int((ys[-1] - ys[0]) * Z); q = np.full((*X.shape, 3), 226, np.uint8); q[inside & (D <= WIDE)] = (196, 196, 190); q[inside & (D <= 0.001)] = (120, 116, 108); q[inside & (D > WIDE) & ~can] = (236, 150, 140); q[can] = (250, 232, 170); q[two] = (255, 255, 255)
    im = Image.fromarray(q[::-1]).resize((W, H), Image.NEAREST); dr = ImageDraw.Draw(im); at = lambda x, y: ((x - xs[0]) * Z, H - (y - ys[0]) * Z)
    for c in ('props', 'shell'):
        for o in K.col[c].objects:
            if o.type != 'MESH' or not len(o.data.vertices): continue
            b = [o.matrix_basis @ __import__('mathutils').Vector(v) for v in o.bound_box]; z0, z1 = min(v.z for v in b), max(v.z for v in b)
            if z0 > 1.5 or z1 < 0.05 or max(v.x for v in b) - min(v.x for v in b) > K.w * 0.9: continue
            dr.polygon([at(b[i].x, b[i].y) for i in (0, 3, 7, 4)], outline=(70, 90, 110) if c == 'props' else (150, 120, 90))
    for p, r in segs: dr.line([at(*p), at(*r)], fill=(40, 90, 220), width=3)
    def dot(x, y, h, col, r=6):
        a, b = at(x, y); dr.ellipse([a - r, b - r, a + r, b + r], fill=col)
        if h is not None: dr.line([a, b, a + math.sin(math.radians(h)) * 22, b - math.cos(math.radians(h)) * 22], fill=col, width=3)
    for t in M.get('table', []): dot(t['x'], t['y'], None, (90, 60, 30), 4); dr.text(at(t['x'] + 0.05, t['y']), str(t.get('id', '')), fill=(90, 60, 30))
    for s in M.get('seat', []):
        dot(s['x'], s['y'], s['h'], (30, 150, 60))
        if 'at' in s: dr.line([at(s['x'], s['y']), at(*s['at'])], fill=(30, 150, 60)); dot(*s['at'], None, (30, 150, 60), 3)
        if 'plate' in s: dot(*s['plate'], None, (200, 40, 40), 3)
    for s in M.get('stand', []): dot(s['x'], s['y'], s['h'], (235, 120, 20)); dr.text(at(s['x'] + 0.08, s['y'] + 0.12), s.get('role', ''), fill=(180, 80, 0))
    for k in ('order', 'idle', 'mirror', 'rack'):
        for s in M.get(k, []): dot(s['x'], s['y'], s['h'], (150, 60, 200)); dr.text(at(s['x'] + 0.08, s['y'] + 0.12), k + ' ' + str(s.get('role', '')), fill=(120, 40, 160))
    for i in range(int(K.d) + 1): dr.text(at(-K.w / 2 - 0.28, i), str(i), fill=(120, 120, 120))
    for i in range(-int(K.w / 2), int(K.w / 2) + 1): dr.text(at(i, -0.3), str(i), fill=(120, 120, 120))
    g = Path(out).resolve(); g.mkdir(parents=True, exist_ok=True); im.save(g / f'{K.name}_plan.png')
    n = len(M.get('seat', [])); print('%s: %d seats at %d tables, %d stands, %d order, %d idle; %.0f%% of the free floor can be walked. %s' % (K.name, n, len(tables), len(M.get('stand', [])), len(M.get('order', [])), len(M.get('idle', [])), 100 * can.sum() / max(1, (inside & (D > WIDE)).sum()), g / f'{K.name}_plan.png'))
    for b in bad: print('  !', b)
    if not bad: print('  nothing wrong with the plan')


TOP = 350000      # what a room may weigh by itself, so that 450,000 are enough with people, food and what they carry


def sums(K, n=16):      # where the triangles go: every prop with all its copies, every piece of the room itself; the greatest first
    T = {}
    for c in ('shell', 'props'):
        for o in K.col[c].objects:
            if o.type != 'MESH' or o.get('shade'): continue
            me = o.data; k = o.get('prop') or '(room) ' + o.name.split('.')[0]; q = T.setdefault(k, [0, 0])
            if not len(me.loop_triangles): me.calc_loop_triangles()
            q[0] += 1; q[1] += len(me.loop_triangles)
    al = sum(b for _, b in T.values()); own = sum(b for k, (_, b) in T.items() if k[0] == '('); L = sorted(T.items(), key=lambda q: -q[1][1])
    print('%d triangles (%d the room itself, %d in copies of %d props), %d lamps%s' % (al, own, al - own, sum(k[0] != '(' for k in T), len(K.lamps), '   TOO MANY: %d OVER %d' % (al - TOP, TOP) if al > TOP else ''))
    print('  ' + ', '.join('%s %d x %d = %.1fk' % (k, a, round(b / a), b / 1000) for k, (a, b) in L[:n]) + ', and %d more with %.1fk' % (max(0, len(L) - n), sum(b for _, (_, b) in L[n:]) / 1000)); return L


def behind(K, rays=2600):      # the page draws one side of every surface only, Blender's pictures show both: what somebody who walks and sits here, or stands in the street before a front of its own, would see from behind is a hole in the page
    from mathutils import Vector; from mathutils.bvhtree import BVHTree; V, F, who = [], [], []
    for c in ('shell', 'props'):
        for o in K.col[c].objects:
            if o.type != 'MESH' or not len(o.data.polygons) or o.get('shade'): continue
            me = o.data; M = o.matrix_basis; k = len(V); V += [M @ v.co for v in me.vertices]; says = [__import__('json').loads(m['room']) if m and 'room' in m else {} for m in me.materials]; clear = [bool(q.get('glass') is not None or q.get('two') or q.get('alpha')) for q in says]; n = o.get('prop') or o.name.split('.')[0]
            for p in me.polygons:
                if clear and clear[min(p.material_index, len(clear) - 1)]: continue
                F.append([k + i for i in p.vertices]); who.append((n, me.materials[min(p.material_index, len(me.materials) - 1)].name.split('.')[0] if me.materials else ''))
    T = BVHTree.FromPolygons(V, F); P = [Vector((x, y, 1.62)) for m in K.marks if m['kind'] == 'way' for x, y in m['pts']] + [Vector((m['x'], m['y'], m['z'] + 0.72)) for m in K.marks if m['kind'] == 'seat']; P = P[:: max(1, len(P) // 44)]
    if K.front.get('own'): P += [Vector((x, y, 1.6)) for y in (-3.5, -7, -13) for x in (-9, -4, 0, 4, 9)]
    seen, back, G = {}, {}, math.pi * (3 - math.sqrt(5))
    for c in P:
        for i in range(rays):
            z = 1 - 2 * (i + 0.5) / rays; r = math.sqrt(1 - z * z); d = Vector((r * math.cos(i * G), r * math.sin(i * G), z)); hit, n, j, t = T.ray_cast(c + d * 0.05, d)
            if hit is None or t < 0.25 or c.y < 0 < hit.y and abs(c.x + d.x * -c.y / d.y) > K.w / 2: continue      # (past the ends of the front stand the walls of the town)
            w = who[j]; seen[w] = seen.get(w, 0) + 1
            if n.dot(d) > 0.02 and not any(m.dot(d) < 0 for _, m, _, _ in T.find_nearest_range(hit, 0.004)): back.setdefault(w, []).append(hit)      # (a thin sheet may have a second one for its other side)
    L = sorted(((len(v), k, v) for k, v in back.items() if len(v) > 5 and len(v) > 0.02 * seen[k]), key=lambda q: -q[0])
    for n, k, v in L[:14]: c = v[len(v) // 2]; print('  ? seen from behind: %s (%s), %d of %d looks, as at %.2f, %.2f, %.2f' % (*k, n, seen[k], *c))
    if not L: print('  nothing is seen from behind')


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('room'); a.add_argument('--out', default='.'); a.add_argument('-n', type=int, default=16); q = a.parse_args(); K = make.build(q.room); sums(K, q.n); look(K, q.out); behind(K)
