# What the stores of a mall are built from: walls full of rails and shelves in ten manners, ceilings, tills, fitting rooms, tables and racks. A script for one store says which of it stands where (rooms/m_*.py).
# The goods are not in here. A room only says where there is room for them (marks `goods`); what lies and hangs there, in which kinds and colors, the page puts there store by store (87_stocked.js), out of the things it has anyway. So a room is a small
# file. For the shade that goods throw on the wall behind them plain boxes stand in while the light is worked out (stand_in): they are not packed.
#   rack    { id, x, y, z, h, w, sort }      one piece of furniture one stands before (87_wares.js); h: the way one looks at it (0: into the room)
#   goods   { id: of its rack, x, y, z, h, w, sort, ... }      x, y: the middle, z: how high, h: the way one looks at it, w: how wide along it
#           sort shelf: x, y is the middle of its front edge; `deep` into it, `up` m of room over it. `of`: 'fold' 'shoes' 'bags' (else whatever the store has there)
#           sort rail: `low` m of room under it. arm: an arm that comes out toward one, `deep` long. ring: a round rail, `r`. doll: a mannequin stands (`sit`: sits) there and looks h
#           `lot`: only this belongs there
import math, random, json
from pathlib import Path
from mathutils import Vector, Matrix
import parts as P, stores as M
from parts import At
from kit import LIB


def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m      # (it is seen from both sides)


def slim(A, name, a0, b0, c0, a1, b1, c1, mat, grain=None):      # a box with sharp edges: a quarter of the corners of At.box. For what there is a lot of, or what one does not come near
    (a0, a1), (b0, b1), (c0, c1) = sorted((a0, a1)), sorted((b0, b1)), sorted((c0, c1)); V = [(x, y, z) for x in (a0, a1) for y in (b0, b1) for z in (c0, c1)]
    return A.mesh(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, grain=grain)


def ground(K, color, rough=0.5, slot='floor', kinds=('concrete_floor', 'linoleum', 'plaster_smooth')):      # a floor of poured or honed stone in just this color: a tint can only darken, so the lighter the floor is, the lighter is the surface it is taken from. rough: beside polished concrete (1)
    want = [((int(color[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if color[i:i + 2] > '0a' else 0.001 for i in (1, 3, 5)]
    for n in kinds:
        f = LIB / 'mats' / n / 'meta.json'; me = json.loads(f.read_text()) if f.exists() else {}; c = me.get('mean', '#ffffff'); t = [a / max(0.001, ((int(c[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4) for a, i in zip(want, (1, 3, 5))]
        if max(t) <= 1.04 or n == kinds[-1]: return K.mat(n, tint='#' + ''.join('%02x' % round(255 * (1.055 * min(1, v) ** (1 / 2.4) - 0.055)) for v in t), rough=round(0.33 * rough / me.get('rough', 0.33), 3), slot=slot)


def room(id, deep, h=None, seed=1, way=3.0, at=0.0, x0=None, x1=None, gate=None, cut=False, **more):      # ROOM of a store as the plan of the mall has it (stores.py), as far back as `deep`: open toward the hall, the way in `way` wide, its middle at `at`. No daylight: what the hall sends in comes from shell()
    # x0, x1: a store that spreads behind its neighbors ends there. What it has on this side of its main front is left out
    # gate: (how far its middle is from the left end as seen from the hall, how wide): the way in stands in the corner that is cut off, not in the main front
    # cut: its front turns the corner by a step or two only; the rest of that side is wall (stores.py)
    Q = M.store(id, deep, cut=cut); L = [(p, i in Q['opened']) for i, p in enumerate(Q['P'])]; n = len(L); seen = [p[0] for i in Q['opened'] for p in (Q['P'][i], Q['P'][(i + 1) % n]) if Q['P'][i][1] > -0.6 or Q['P'][(i + 1) % n][1] > -0.6] + [v + s for v, s in zip(Q['front']['glass'], (-0.2, 0.2))]
    if x0 is None and min(p[0] for p, _ in L) < min(seen) - 0.4: x0 = round(min(seen), 2)      # (what lies behind its neighbors to the left or right, no pane looks into)
    if x1 is None and max(p[0] for p, _ in L) > max(seen) + 0.4: x1 = round(max(seen), 2)
    for ax, lim, up in ((0, x0, 1), (0, x1, -1), (1, 0.0 if min(q[1] for q in Q['P']) < -1 else None, 1)):
        if lim is None: continue
        R = []
        for i, (a, o) in enumerate(L):
            b = L[(i + 1) % len(L)][0]; ia, ib = (a[ax] - lim) * up >= -1e-6, (b[ax] - lim) * up >= -1e-6
            if ia: R.append((a, o))
            if ia != ib: t = (lim - a[ax]) / (b[ax] - a[ax]); q = [round(a[k] + (b[k] - a[k]) * t, 3) for k in (0, 1)]; R.append((q, o if ib else False))
        L = R
    L = [q for i, q in enumerate(L) if math.dist(q[0], L[(i + 1) % len(L)][0]) > 0.02]; k = min(range(len(L)), key=lambda i: (not L[i][1], round(abs(L[i][0][1]) + abs(L[(i + 1) % len(L)][0][1]), 1), abs(L[i][0][0] + L[(i + 1) % len(L)][0][0]))); L = L[k:] + L[:k]
    Q = dict(Q, P=[q[0] for q in L], opened=[i for i, q in enumerate(L) if q[1]], closed=[i for i, q in enumerate(L) if not q[1]], w=round(2 * max(abs(q[0][0]) for q in L), 3), d=max(q[0][1] for q in L)); Q['plain'] = len(L) == 4 and Q['opened'] == [0] and abs(L[0][0][0] + L[1][0][0]) < 0.12; OF[id] = Q
    ways = DOORS.get(more.pop('same', id)) or [[round(at - way / 2, 2), round(at + way / 2, 2)]]; door = max(ways, key=lambda q: q[1] - q[0] - 0.01 * abs(q[0] + q[1]))
    slant = {}
    if gate:
        P = Q['P'] + Q['P'][:1]; a, b = max(((P[i], P[i + 1]) for i in Q['opened'] if min(abs(P[i][0] - P[i + 1][0]), abs(P[i][1] - P[i + 1][1])) > 0.5), key=lambda s: math.dist(*s)); l = math.dist(a, b); post = lambda q: [round(a[k] + (b[k] - a[k]) * q / l, 3) for k in (0, 1)]; slant = dict(gate=dict(a=post(gate[0] - gate[1] / 2), b=post(gate[0] + gate[1] / 2)))
    return dict(w=Q['w'], d=round(Q['d'], 3), h=h or Q['h'], seed=seed, panes=[], air=(1.0, 0.8), front=dict(Q['front'], head=min(3.2, (h or Q['h']) - 0.05), door=door, hinge='l', **slant, **(dict(doors=ways) if len(ways) > 1 else {})), **({} if Q['plain'] else dict(outline=Q['P'])), **more)


def inside(front, far=0.45):      # a place just inside the way in
    g = front.get('gate') or dict(a=[front['door'][0], 0], b=[front['door'][1], 0]); (ax, ay), (bx, by) = g['a'], g['b']; l = math.dist(g['a'], g['b']); return ((ax + bx) / 2 - (by - ay) / l * far, (ay + by) / 2 + (bx - ax) / l * far)


def size(w, d, h, seed=1, way=3.0, at=0.0, **more):      # and of one that many stores share, in no true place: a plain box
    return dict(w=w, d=d, h=h, seed=seed, panes=[], air=(1.0, 0.8), front=dict(glass=[round(-w / 2, 2), round(w / 2, 2)], sill=0.0, head=min(3.2, h - 0.05), door=[round(at - way / 2, 2), round(at + way / 2, 2)], hinge='l', leaves=0, wall=M.WALL), **more)


OF = {}
DOORS = json.loads((Path(__file__).parent / 'doors.json').read_text())      # where the ways into each store are, seen from the hall: [[x0, x1], ...] from the middle of its main front (as its front has them, src/data/mall_stores.jsonl)


class Shop:      # the room, its measures and surfaces; what every part below needs
    def __init__(S, K, **mats):
        S.K, S.w, S.d, S.h, S.r, S.f, S.T, S.n = K, K.w / 2, K.d, K.h, K.rnd, P.fixtures(K), At(K), 0; S.lights = []; made = K.lamp      # (every lamp is noted: at the end it is reckoned how strong they are, expose())
        def lamp(*a, **k): o = made(*a, **k); S.lights.append([K.lamps[-1], o, 0]); return o
        K.lamp = lamp
        S.m = dict(wall=K.paint('#efece6', 0.88, slot='wall'), wall2=K.paint('#cfc8bc', 0.86, slot='wall2'), ceil=K.paint('#f3f1ec', 0.9, slot='ceiling'), floor=K.mat('wood_floor', tint='#e6d3b6', slot='floor'), wood=K.mat('wood_oak', tint='#d2b48c', slot='wood'), panel=K.paint('#8d7b66', 0.6, slot='panel'), metal=K.paint('#1d1e20', 0.4, 0.7, slot='metal'), stone=K.mat('terrazzo', tint='#ddd2c1', slot='tile', rough=0.85), cloth=two(K.mat('canvas', tint='#8a8f96', slot='cloth')), light=K.glow('#fff4e4', 7.0, slot='lamp'), lens=K.glow('#ffffff', 9.0), black=K.paint('#17181a', 0.55), white=K.paint('#f2f1ed', 0.7), mirror=K.paint('#eef0f0', 0.02, 1.0), zinc=K.paint('#a9adb0', 0.42, 1.0), skirt=K.paint('#e9e6df', 0.6, slot='wall'))
        S.m.update({k: two(v) if k == 'cloth' else v for k, v in mats.items() if v is not None}); S.gray = K.paint('#8f8b86', 0.9, name='stand_in')

    def run(S, x0, y0, x1, y1): return Run(S, At(S.K, x0, y0, math.degrees(math.atan2(y1 - y0, x0 - x1)) % 360), math.hypot(x1 - x0, y1 - y0))      # a stretch of wall from its left end to its right one, as one stands before it
    def free(S, x, y, h, L): return Run(S, At(S.K, x, y, h), L)      # one that stands by itself, its left end at x, y; h: which way its front looks
    def side(S, i, u0=0.0, u1=0.0): (bx, by), (ax, ay) = S.O[i], S.O[(i + 1) % len(S.O)]; L = math.hypot(bx - ax, by - ay); u, v = (bx - ax) / L, (by - ay) / L; e = u1 if u1 > 0 else L + u1; return S.run(ax + u * u0, ay + v * u0, ax + u * e, ay + v * e)      # a side of the outline, from its left end; u0, u1: where the stretch begins and ends (0 or below: so far before the end)
    def left(S, y0, y1, x=None): x = -S.w if x is None else x; return S.run(x, y0, x, y1)
    def right(S, y0, y1, x=None): x = S.w if x is None else x; return S.run(x, y1, x, y0)
    def rear(S, x0, x1, y=None): y = S.d if y is None else y; return S.run(x0, y, x1, y)

    def shelves(S, R, id, zs, n, deep=0.34, high=2.9, back=None, of='bags', lot=None, lm=150, k=3100, foot=0.0):      # open shelves between slender black posts, from the floor nearly to the ceiling, each board lit from below the next
        w = R.L / n; [R.slim('post', max(0.012, min(R.L - 0.012, i * w)) - 0.012, b, 0, max(0.012, min(R.L - 0.012, i * w)) + 0.012, b + 0.024, high, S.m['metal']) for i in range(n + 1) for b in (0.03, deep - 0.024)]; ledges(R, id, zs, wide=w, deep=deep, back=back, foot=foot, of=of, lot=lot, lm=lm, k=k, skin=S.m['wood'])

    def shell(S, Q=None, floor=None, skirt=0.096, walls=None, hall=70, tone=3400, ceil=True):      # floor, walls and what runs along their feet. Q: the outline out of the plan (stores.py); walls: { number of a side: its material }; side 1 is the right one, 2 the rear one, 3 the left one of a plain box
        # hall: how much light the hall sends in (lumens for each square meter of an opening)
        K, w, d, h, m = S.K, S.w, S.d, S.h, S.m; O = Q['P'] if Q and not Q['plain'] else [[-w, 0], [w, 0], [w, d], [-w, d]]; n = len(O); shut = Q['closed'] if Q else [1, 2, 3]; box = n == 4 and 0 not in shut; walls = walls or {}; S.O = O; inward = lambda i: (O[(i + 1) % n][0] - O[i][0], O[(i + 1) % n][1] - O[i][1])
        f = K.add('floor', [(x, y, 0) for x, y in O], [tuple(range(n))], floor or m['floor']); e = K.front['head']; P.front_wall(K, m['wall']) if box else None
        for i in range(n):
            (ax, ay), (bx, by) = O[i], O[(i + 1) % n]; u, v = inward(i); L = math.hypot(u, v); h_ = math.degrees(math.atan2(-v, u)) % 360; A = At(K, bx, by, h_)      # (h_: the way this side looks into the room; its left end is the next corner)
            if i in shut: A.face('wall%d' % i, 0, 0, L, h, 0, walls.get(i, m['wall2'] if i == 2 and box else m['wall'])); K.wall([(ax, ay), (bx, by)]); skirt and slim(A, 'skirt', 0, -0.014, 0, L, 0, skirt, m['skirt'])
            else:
                x, y = A.xy(L / 2, -0.05); q = A.p(L / 2, -3, e / 2); K.lamp('panel', x, y, e / 2, lm=hall * L * e, k=tone, w=L, d=e, aim=(q.x, q.y, q.z)); S.lights[-1][2] = 1; (box and i == 0) or A.face('over%d' % i, 0, e, L, h, 0, m['wall'])
                if i: K.mark('open', *A.xy(L / 2, 0), 0, h_, w=round(L, 2), head=e); K.wall([(ax, ay), (bx, by)])

    def stand_in(S, A, a0, b0, z0, a1, b1, z1): o = slim(A, 'stand_in', a0, b0, z0, a1, b1, z1, S.gray); o['shade'] = 1; return o


class Run:
    def __init__(R, S, A, L): R.S, R.K, R.A, R.L, R.r, R.m = S, S.K, A, L, S.r, S.m

    def bays(R, n=None, wide=1.25, end=0.0): n = n or max(1, round((R.L - 2 * end) / wide)); s = (R.L - 2 * end) / n; return [(end + i * s, end + (i + 1) * s) for i in range(n)]
    def box(R, n, a0, b0, z0, a1, b1, z1, m, e=0.002, g=None): return R.A.box(n, a0, -b0, z0, a1, -b1, z1, m, e, g)      # (here b is how far from the wall)
    def slim(R, n, a0, b0, z0, a1, b1, z1, m, g=None): return slim(R.A, n, a0, -b0, z0, a1, -b1, z1, m, g)
    def block(R, a0, a1, deep, z): R.A.block(round(a0, 3), -deep, round(a1, 3), 0, z)
    def lamp(R, a, b, z, to, kind='panel', **k): p, q = R.A.p(a, -b, z), R.A.p(to[0], -to[1], to[2]); return R.K.lamp(kind, p.x, p.y, p.z, aim=(q.x, q.y, q.z), **k)
    def line(R, a0, a1, b, z, lm, down=0.5, k=3600, wide=0.03): return R.lamp((a0 + a1) / 2, b, z, ((a0 + a1) / 2, b * 0.4, z - down), lm=lm, k=k, w=a1 - a0, d=wide)      # the light of a glowing line that runs along the wall
    def put(R, name, a, b, z, turn=0.0, **k): p = R.A.p(a, -b, z); return R.K.put(name, p.x, p.y, p.z, (R.A.h + turn) % 360, solid=False, **k)

    # ---- where goods go. a: along the wall, b: how far from it
    def rack(R, id, a, out, z, w, sort='rail', **k): p = R.A.p(a, -out); R.K.mark('rack', p.x, p.y, z, R.A.deg(0), id=id, sort=sort, w=round(w, 2), **k)
    def goods(R, id, sort, a, b, z, w, **k): p = R.A.p(a, -b); R.K.mark('goods', p.x, p.y, z, R.A.deg(0), id=id, sort=sort, w=round(w, 2), **{i: round(v, 2) if isinstance(v, float) else v for i, v in k.items() if v is not None})
    def rail(R, id, a0, a1, b, z, low, lot=None, bar=True):
        if bar: R.A.pipe('rail', [(a0, -b, z), (a1, -b, z)], 0.0125, R.m['metal'], 8, res=1)
        R.goods(id, 'rail', (a0 + a1) / 2, b, z, a1 - a0, low=low, lot=lot); R.S.stand_in(R.A, a0 + 0.06, -b - 0.20, z - min(low - 0.05, 0.86), a1 - 0.10, -b + 0.20, z - 0.10)
    def shelf(R, id, a0, a1, front, z, deep, up, of='fold', lot=None, shade=0.55):      # front: how far its front edge is from the wall
        R.goods(id, 'shelf', (a0 + a1) / 2, front, z, a1 - a0, deep=deep, up=up, of=of, lot=lot)
        if shade: R.S.stand_in(R.A, a0 + 0.05, -front + 0.03, z, a1 - 0.05, -front + deep - 0.03, z + min(up * shade, 0.26))
    def arm(R, id, a, z, deep=0.40, low=0.9, lot=None): R.A.pipe('arm', [(a, 0, z), (a, -deep - 0.02, z), (a, -deep - 0.035, z + 0.020)], 0.0075, R.m['metal'], 6, res=1); R.goods(id, 'arm', a, deep, z, 0.5, deep=deep, low=low, lot=lot); R.S.stand_in(R.A, a - 0.20, -deep, z - min(low, 0.72), a + 0.20, -0.06, z - 0.10)

    # what one bay between a0 and a1 is for, some 0.55 deep and 2.2 high:
    #   r one rail   rr one over the other   s shelves of folded things   x two shelves over a rail   y a rail over two shelves   f arms, each first thing looks at one   g boards for shoes   b boards for bags   m mirror   p:slot a picture   -: nothing. After r rr s x y f: ':name' of the lot that belongs there
    def fill(R, id, spec, a0, a1, b=0.29, wood=None, z0=0.10, front=0.52, tall=2.02):
        kind, _, word = spec.partition(':'); word = word or None; m = R.m; w = a1 - a0; mid = (a0 + a1) / 2; wood = wood or m['wood']; sort, z = 'rail', 1.3; board = lambda z, d=0.44: R.slim('shelf', a0 + 0.003, 0.012, z - 0.022, a1 - 0.003, d, z, wood, 0)
        if kind == 'r': R.rail(id, a0, a1, b, 1.74, 1.74 - z0 - 0.05, word)
        elif kind == 'rr': R.rail(id, a0, a1, b, tall, 0.98, word); R.rail(id, a0, a1, b, tall - 1.02, tall - 1.02 - z0, word)
        elif kind == 's':
            sort = 'shelf'
            for z1 in (0.16, 0.48, 0.80, 1.12, 1.44, 1.76, 2.08):
                if z1 < tall + 0.1: board(z1); R.shelf(id, a0, a1, 0.43, z1 + 0.001, 0.40, 0.28, lot=word)
        elif kind == 'x':
            for z1 in (1.72, 2.06): board(z1); R.shelf(id, a0, a1, 0.43, z1 + 0.001, 0.40, 0.28)
            R.rail(id, a0, a1, b, 1.52, 1.52 - z0, word)
        elif kind == 'y':
            for z1 in (0.24, 0.62): board(z1); R.shelf(id, a0, a1, 0.43, z1 + 0.001, 0.40, 0.32)
            R.rail(id, a0, a1, b, tall - 0.08, 1.02, word)
        elif kind == 'f':
            for zz, low in ((tall - 0.04, 0.98), (tall - 1.06, 0.86)): k = max(1, round(w / 0.62)); [R.arm(id, a0 + w * (i + 0.5) / k, zz, low=low, lot=word) for i in range(k)]
        elif kind in ('g', 'b'):
            sort = 'shoes' if kind == 'g' else 'shelf'
            for z1 in (0.40, 0.84, 1.28, 1.72):
                if z1 < tall: board(z1, 0.36); R.slim('strip', a0 + 0.03, 0.020, z1 - 0.030, a1 - 0.03, 0.034, z1 - 0.022, m['light']); R.line(a0, a1, 0.03, z1 - 0.034, lm=230 * w, down=0.4); R.shelf(id, a0, a1, 0.35, z1 + 0.001, 0.32, 0.40, 'shoes' if kind == 'g' else 'bags', word, 0)
        elif kind == 'm':
            sort = ''; R.A.face('mirror', a0 + 0.10, 0.10, a1 - 0.10, 2.20, -0.05, m['mirror']); R.A.mold('frame', [(a1 - 0.10, -0.03, 0.10), (a1 - 0.10, -0.03, 2.20), (a0 + 0.10, -0.03, 2.20), (a0 + 0.10, -0.03, 0.10)], (0, -1, 0), [[0, 0], [0, 0.030], [0.016, 0.030], [0.018, 0.016]], m['metal'], closed=True); p = R.A.p(mid, -0.05); R.K.mark('mirror', p.x, p.y, 1.15, R.A.h, w=round(w - 0.2, 2), hh=2.1)
        elif kind == 'p': sort = ''; R.A.pic(word or 'art1', mid, 1.55, w - 0.06, 2.0, -0.03, glow=2 if (word or '').startswith('screen') else 0)
        else: sort = ''
        if sort: R.rack(id, mid, front, z, w, sort)


# ----------------------------------------------------------------------------- walls. Each fills a stretch from end to end; bays: what every bay is for (Run.fill); id: the first letters of their racks
def frames(R, id, bays, deep=0.50, high=2.24, top=True, lm=620):      # upright frames of steel tube, a board along their tops with a line of light under it
    m, L = R.m, R.bays(len(bays)); t = 0.030
    for a in [q[0] for q in L] + [L[-1][1]]: [R.slim('post', a - t / 2, b0, 0, a + t / 2, b0 + t, high, m['metal']) for b0 in (0.006, deep - t)]; [R.slim('tie', a - 0.011, 0.03, z, a + 0.011, deep - t, z + 0.022, m['metal']) for z in (0.05, high - 0.03)]
    R.slim('beam', L[0][0], deep - t, high - t, L[-1][1], deep, high, m['metal'])
    if top: R.box('top', L[0][0], 0.01, high, L[-1][1], deep + 0.012, high + 0.040, m['wood'], 0.003, 0)
    R.slim('strip', L[0][0] + 0.04, deep - 0.10, high - 0.008, L[-1][1] - 0.04, deep - 0.07, high - 0.001, m['light']); R.line(L[0][0], L[-1][1], deep - 0.08, high - 0.02, lm=lm * R.L / 1.25, down=0.9)
    for i, ((a0, a1), q) in enumerate(zip(L, bays)): R.slim('foot', a0 + t / 2, 0.01, 0.085, a1 - t / 2, deep - 0.02, 0.108, m['wood'], 0); R.fill(f'{id}{i}', q, a0 + t / 2 + 0.004, a1 - t / 2 - 0.004, front=deep + 0.02, z0=0.109, tall=high - 0.16)
    R.block(0, R.L, deep, 2.3)


def niches(R, id, bays, deep=0.60, high=2.55, fin=0.10, back=None, head=True, glow=1.0, skin=None, foot=None, k=3600):      # deep boxes side by side in a thickened wall, each with a light of its own above
    m, L = R.m, R.bays(len(bays)); h = R.S.h; skin = skin or m['wall']
    for a in [q[0] for q in L] + [L[-1][1]]: a0, a1 = max(0, a - fin / 2), min(R.L, a + fin / 2); R.box('fin', a0, 0, 0, a1, deep, high, skin, 0.004, 2)
    if head: R.box('head', 0, 0, high, R.L, deep, h if head is True else high + head, skin, 0.004, 0)
    R.box('foot', 0, 0, 0, R.L, deep - 0.02, 0.10, foot or m['panel'], 0.003)
    for i, ((a0, a1), q) in enumerate(zip(L, bays)):
        a0, a1 = a0 + fin / 2, a1 - fin / 2; R.A.face('back', a0, 0.10, a1, high, -0.004, back or m['wall2']); R.slim('strip', a0 + 0.03, deep - 0.12, high - 0.012, a1 - 0.03, deep - 0.08, high - 0.002, m['light']); R.line(a0, a1, deep - 0.10, high - 0.02, lm=780 * glow, down=0.8, k=k); R.fill(f'{id}{i}', q, a0 + 0.004, a1 - 0.004, b=0.30, front=deep + 0.02, z0=0.101, tall=min(2.10, high - 0.30))
    R.block(0, R.L, deep, high)


def rods(R, id, bays, deep=0.32, over=2.12, things=()):      # rails on brackets, a long board over them with bags, hats and plants on it: nothing touches the floor
    m, L, r = R.m, R.bays(len(bays)), R.r
    for i, ((a0, a1), q) in enumerate(zip(L, bays)):
        a0, a1 = a0 + 0.07, a1 - 0.07; [R.A.pipe('arm', [(a, 0, 1.96), (a, -deep, 1.96), (a, -deep, 1.74)], 0.008, m['metal'], 6, res=1) for a in (a0 + 0.06, a1 - 0.06) if q[0] in 'rx']; R.fill(f'{id}{i}', q, a0, a1, b=deep, front=0.56, z0=0.02, tall=1.96)
        if over:
            R.box('board', a0 - 0.03, 0.004, over, a1 + 0.03, 0.30, over + 0.032, m['wood'], 0.003, 0); [R.slim('leg', a - 0.012, 0.004, over - 0.14, a + 0.012, 0.20, over, m['metal']) for a in (a0 + 0.10, a1 - 0.10)]
            if things: [R.put(r.choice(things), a0 + (a1 - a0) * u, 0.15, over + 0.033, r.uniform(-16, 16)) for u in (0.16, 0.50, 0.84) if r.random() < 0.6]
            elif q[0] not in '-mp': R.shelf(f'{id}{i}', a0, a1, 0.29, over + 0.033, 0.27, 0.42, 'bags', shade=0)
    R.block(0, R.L, 0.45, 1.9)


def panels(R, id, bays, deep=0.50, high=2.52, pil=0.17, inlay=True, k=3100):      # as in an old tailor's: pilasters, a cornice over them, paneling behind
    m, L = R.m, R.bays(len(bays), end=pil / 2)
    for a in [q[0] for q in L] + [L[-1][1]]:
        a0, a1 = a - pil / 2, a + pil / 2; R.box('pilaster', a0, 0, 0.16, a1, deep, high - 0.10, m['panel'], 0.004, 2); R.box('foot', a0 - 0.012, 0, 0, a1 + 0.012, deep + 0.016, 0.16, m['panel'], 0.004); R.box('cap', a0 - 0.012, 0, high - 0.10, a1 + 0.012, deep + 0.016, high - 0.05, m['panel'], 0.004)
        if inlay: R.slim('inlay', a0 + 0.035, deep, 0.34, a1 - 0.035, deep + 0.004, high - 0.28, m['wood'], 2)
    R.A.mold('cornice', [(R.L, -deep, high - 0.05), (0, -deep, high - 0.05)], (0, -1, 0), [[0, 0], [0.004, 0.020], [0.020, 0.036], [0.030, 0.060], [0.056, 0.074], [0.060, 0.11], [0.0, 0.11]], m['panel']); R.box('lid', 0, 0, high - 0.05, R.L, deep, high + 0.06, m['panel'], 0.003)
    for i, ((a0, a1), q) in enumerate(zip(L, bays)):
        a0, a1 = a0 + pil / 2, a1 - pil / 2; P.panels(R.A, a0, a1, 0.10, high - 0.05, m['panel'], 1, rows=((0.05, 0.30), (0.34, 0.95)), b=-0.004); R.slim('strip', a0 + 0.02, deep - 0.10, high - 0.062, a1 - 0.02, deep - 0.07, high - 0.052, m['light']); R.line(a0, a1, deep - 0.08, high - 0.07, lm=620, down=0.8, k=k); R.fill(f'{id}{i}', q, a0 + 0.004, a1 - 0.004, b=0.28, front=deep + 0.03, z0=0.101, tall=2.06)
    R.block(0, R.L, deep, high)


def cubby(R, id, cols, rows, of='fold', lot=None, z0=0.10, high=2.62, deep=0.40, group=3, ladder=True, skin=None):      # a wall of pigeonholes to the ceiling, with a ladder on a rail before it
    m = R.m; skin = skin or m['wood']; w = R.L / cols; s = (high - z0) / rows; t = 0.020
    for i in range(cols + 1): R.slim('side', i * w - t / 2 if 0 < i < cols else (0 if i == 0 else R.L - t), 0.004, z0, i * w + t / 2 if 0 < i < cols else (t if i == 0 else R.L), deep, high, skin, 2)
    for j in range(rows + 1): R.slim('board', 0, 0.004, z0 + j * s - (t if j == rows else 0), R.L, deep, z0 + j * s + (0 if j == rows else t), skin, 0)
    R.slim('foot', 0, 0.004, 0, R.L, deep - 0.03, z0, m['panel'])
    for g in range(math.ceil(cols / group)):
        n = min(cols, (g + 1) * group) - g * group; a0 = g * group * w; R.rack(f'{id}{g}', a0 + n * w / 2, deep + 0.03, 1.2, n * w, 'shoes' if of == 'shoes' else 'shelf'); [R.shelf(f'{id}{g}', a0 + i * w + t, a0 + (i + 1) * w - t, deep - 0.01, z0 + j * s + t + 0.001, deep - 0.03, s - t - 0.02, of, lot, 0.6 if of == 'fold' else 0) for i in range(n) for j in range(rows)]
    if ladder: R.A.pipe('track', [(0.05, -deep - 0.05, high - 0.06), (R.L - 0.05, -deep - 0.05, high - 0.06)], 0.012, m['metal'], 8, res=1); a = R.L * (0.62 if ladder is True else ladder); [R.A.pipe('stile', [(a + q, -deep - 0.575, 0.0), (a + q, -deep - 0.07, high - 0.04)], 0.016, m['wood'], 6, res=1) for q in (-0.21, 0.21)]; [R.A.pipe('rung', [(a - 0.21, -deep - 0.575 + 0.505 * u, (high - 0.04) * u), (a + 0.21, -deep - 0.575 + 0.505 * u, (high - 0.04) * u)], 0.011, m['wood'], 6, res=1) for u in (q / 8 for q in range(1, 8))]
    R.block(0, R.L, deep, high)


def glow(R, id, bays, high=2.50, post=0.022, soft=1.25):      # sheets of milky glass lit from behind, with a slender rail before them
    m, L = R.m, R.bays(len(bays)); lit = R.K.glow('#f6f3ec', soft, slot='lamp'); R.box('base', 0, 0, 0, R.L, 0.10, 0.14, m['white'], 0.003); R.box('head', 0, 0, high, R.L, 0.10, high + 0.06, m['white'], 0.003)
    for i, ((a0, a1), q) in enumerate(zip(L, bays)):
        R.A.face('sheet', a0 + 0.012, 0.14, a1 - 0.012, high, -0.085, lit); R.lamp((a0 + a1) / 2, 0.10, 1.35, ((a0 + a1) / 2, 1.2, 1.1), lm=900, k=3900, w=a1 - a0 - 0.05, d=2.2); R.slim('post', a0 - (post / 2 if i else 0), 0.10, 0, a0 + (post / 2 if i else post), 0.10 + post, high, m['metal'])
        [R.slim('hold', a - 0.008, 0.10, 1.90, a + 0.008, 0.40, 1.916, m['metal']) for a in (a0 + 0.10, a1 - 0.10)]; R.fill(f'{id}{i}', q, a0 + 0.05, a1 - 0.05, b=0.40, front=0.70, z0=0.02, tall=1.92)
    R.slim('post', R.L - post, 0.10, 0, R.L, 0.10 + post, high, m['metal']); R.block(0, R.L, 0.55, 2.4)


def slatwall(R, id, bays, high=2.90, step=0.15):      # boards with grooves that arms are hooked into wherever one likes: full to the top
    m, L = R.m, R.bays(len(bays)); R.A.face('boards', 0, 0.10, R.L, high, -0.020, m['wood']); R.slim('foot', 0, 0, 0, R.L, 0.03, 0.10, m['black']); R.slim('cap', 0, 0, high, R.L, 0.03, high + 0.02, m['metal']); z = 0.10 + step
    while z < high - 0.02: R.A.face('groove', 0, z - 0.010, R.L, z, -0.0205, m['black']); z += step
    for i, ((a0, a1), q) in enumerate(zip(L, bays)):
        R.fill(f'{id}{i}', q, a0 + 0.02, a1 - 0.02, b=0.32, front=0.60, z0=0.02, tall=2.28)
        if i: R.slim('joint', a0 - 0.006, 0.0205, 0.10, a0 + 0.006, 0.024, high, m['metal'])
    R.block(0, R.L, 0.40, 2.6)


def pipes(R, id, bays, deep=0.44, high=None):      # iron pipe from the floor to the ceiling, thick boards laid across it
    m, L = R.m, R.bays(len(bays)); high = high or R.S.h
    for a in [q[0] for q in L] + [L[-1][1]]:
        a = min(R.L - 0.03, max(0.03, a)); R.A.pipe('pipe', [(a, -deep, 0), (a, -deep, high)], 0.017, m['metal'], 8, res=1); R.A.turn('flange', [[0.0, 0.0], [0.045, 0.0], [0.045, 0.006], [0.024, 0.010], [0.020, 0.024], [0.0, 0.024]], a, -deep, 0, m['metal'], 12); [R.A.pipe('stay', [(a, -deep, z), (a, 0, z)], 0.013, m['metal'], 6, res=1) for z in (0.40, 2.16)]
    R.box('board', 0, 0.02, 2.18, R.L, deep + 0.05, 2.225, m['wood'], 0.004, 0)
    for i, ((a0, a1), q) in enumerate(zip(L, bays)): R.fill(f'{id}{i}', q, a0 + 0.03, a1 - 0.03, b=deep - 0.08, front=deep + 0.06, z0=0.02, tall=2.02); q[0] not in '-mp' and R.shelf(f'{id}{i}', a0 + 0.03, a1 - 0.03, deep, 2.226, 0.36, 0.45, 'bags', shade=0)
    R.block(0, R.L, deep, 2.3)


def ledges(R, id, zs, wide=1.35, deep=0.30, back=None, strip=True, foot=True, of='shoes', lot=None, lm=150, skin=None, k=3700):      # long thin shelves one over the other, each lit by the one above: shoes one by one, or bags. wide: how much one rack takes
    m = R.m; high = zs[-1] + 0.42; skin = skin or m['metal']; n = max(1, round(R.L / wide)); w = R.L / n
    if back: R.A.face('back', 0, 0.0, R.L, high, -0.006, back)
    if foot: R.box('foot', 0, 0, 0, R.L, deep, 0.10, m['black'], 0.003)
    for z in zs:
        R.slim('ledge', 0.004, 0.008, z - 0.016, R.L - 0.004, deep, z, skin, 0)
        if strip: R.slim('strip', 0.03, 0.012, z - 0.026, R.L - 0.03, 0.026, z - 0.017, m['light']); R.line(0, R.L, 0.03, z - 0.03, lm=lm * R.L, down=0.40, k=k)
    for g in range(n): R.rack(f'{id}{g}', (g + 0.5) * w, deep + 0.03, 1.3, w, 'shoes' if of == 'shoes' else 'shelf'); [R.shelf(f'{id}{g}', g * w, (g + 1) * w, deep - 0.01, z + 0.001, deep - 0.03, (zs[1] - zs[0] if len(zs) > 1 else 0.5) - 0.03, of, lot, 0) for z in zs]
    R.block(0, R.L, deep, high)


def posters(R, slots, z0=2.45, z1=3.35, frame=None, glow=0, gap=0.05):      # pictures in a row high on a wall
    n = len(slots); w = R.L / n; [(R.box('case', i * w + gap / 2, 0, z0, (i + 1) * w - gap / 2, 0.05, z1, frame or R.m['black'], 0.003), R.A.pic(q, (i + 0.5) * w, (z0 + z1) / 2, w - gap - 0.03, z1 - z0 - 0.03, -0.052, glow=glow)) for i, q in enumerate(slots) if q]


# ----------------------------------------------------------------------------- ceilings
def can(S, x, y, z, to=None, lm=900, k=3500, deg=60, r=0.045, hole=True):      # a lamp let into the ceiling
    if hole: S.T.turn('rim', [[0.046, -0.002], [0.058, -0.002], [0.060, 0.0]], x, y, z, S.m['white'], 12); S.T.turn('lens', [[0.0, -0.0012], [0.046, -0.0012]], x, y, z, S.m['lens'], 10)
    S.K.lamp('spot', x, y, z - 0.03, lm=lm, k=k, deg=deg, soft=0.75, r=r, aim=to or (x, y, 0))


def lid(S, x0=None, y0=0, x1=None, y1=None, z=None, mat=None):      # the ceiling: all of it, whatever shape the room has, or a piece
    if x0 is None and x1 is None and y1 is None and not y0 and hasattr(S, 'O'): S.K.add('ceil', [(x, y, z or S.h) for x, y in S.O], [tuple(range(len(S.O)))[::-1]], mat or S.m['ceil']); return
    P.sheet(S.K, 'ceil', -S.w if x0 is None else x0, y0, S.w if x1 is None else x1, S.d if y1 is None else y1, z or S.h, mat or S.m['ceil'], False)


def ceil_cans(S, xs, ys, lm=1000, k=3500, z=None, sheet=True):      # a flat ceiling with small round lamps in rows; those near a wall look at the goods
    z = z or S.h; sheet and lid(S, z=z); [can(S, x, y, z, None if abs(x) < S.w - 1.9 else (math.copysign(S.w - 0.25, x), y, 1.15), lm=lm, k=k, deg=50 if abs(x) < S.w - 1.9 else 44) for x in xs for y in ys]


def band(S, x0, y0, x1, y1, z, lm, k=3800, wide=0.09, drop=0.0):      # a line of light in the ceiling (drop: a bar that hangs so much lower)
    L = math.hypot(x1 - x0, y1 - y0); A = At(S.K, x0, y0, 180 - math.degrees(math.atan2(y1 - y0, x1 - x0)), z - drop)
    if drop: A.box('bar', 0, -wide / 2 - 0.006, 0.004, L, wide / 2 + 0.006, 0.06, S.m['metal'], 0.002); [A.pipe('wire', [(q, 0, 0.06), (q, 0, drop)], 0.0016, S.m['black'], 4, 1) for q in (0.2, L - 0.2)]
    A.mesh('band', [(0, wide / 2, -0.002), (L, wide / 2, -0.002), (L, -wide / 2, -0.002), (0, -wide / 2, -0.002)], [(0, 1, 2, 3)], S.m['light']); n = max(1, round(L / 2.6))
    for i in range(n): p = A.p(L * (i + 0.5) / n, 0, -0.03); lt = S.K.lamp('panel', p.x, p.y, p.z, lm=lm / n, k=k, w=L / n, d=wide, aim=(p.x, p.y, 0)); lt.rotation_euler = (0, 0, math.atan2(y1 - y0, x1 - x0))


def ceil_open(S, duct=0.19, side=1, joists=2.4, pipes=True):      # everything one usually hides, painted in one color
    K, w, d, h, m = S.K, S.w, S.d, S.h, S.m; lid(S)
    if duct: x = side * (w - 1.5); P.duct(At(K), [(x, 0.35, h - 0.36), (x, d - 2.6, h - 0.36), (-x, d - 2.6, h - 0.36)], duct, m['zinc'], m['metal'], hang=h, grilles=((1.6, 'r'), (4.4, 'r'), (7.2, 'r')))
    if pipes: [K.pipe('pipe', [(w * u, 0.05, h - 0.14), (w * u, d - 0.05, h - 0.14)], q, m['metal'], 6, res=1) for u, q in ((-0.86, 0.030), (-0.83, 0.018), (0.88, 0.022), (-0.2, 0.016))]
    if joists: [slim(S.T, 'joist', -w, 1.2 + i * joists - 0.05, h - 0.20, w, 1.2 + i * joists + 0.05, h, m['ceil']) for i in range(int(d / joists))]


def beams(S, ys, xs=(), high=0.24, wide=0.18, mat=None): [S.T.box('beam', -S.w, y - wide / 2, S.h - high, S.w, y + wide / 2, S.h, mat or S.m['wood'], 0.008, 0) for y in ys]; [S.T.box('beam', x - wide / 2, 0.012, S.h - high * 0.6, x + wide / 2, S.d, S.h, mat or S.m['wood'], 0.008, 1) for x in xs]


def laths(S, x0, x1, y0, y1, z, every=0.16, high=0.13, thick=0.032, across=False, mat=None):      # upright laths side by side under the ceiling (across: they run from side to side)
    n = int(((y1 - y0) if across else (x1 - x0)) / every); mat = mat or S.m['wood']
    for i in range(n + 1): u = i / n; slim(S.T, 'lath', x0, y0 + (y1 - y0) * u - thick / 2, z, x1, y0 + (y1 - y0) * u + thick / 2, z + high, mat, 0) if across else slim(S.T, 'lath', x0 + (x1 - x0) * u - thick / 2, y0, z, x0 + (x1 - x0) * u + thick / 2, y1, z + high, mat, 1)
    for u in (0.08, 0.5, 0.92): slim(S.T, 'hang', x0 + (x1 - x0) * u - 0.02, y0, z + high, x0 + (x1 - x0) * u + 0.02, y1, z + high + 0.03, S.m['metal']) if across else slim(S.T, 'hang', x0, y0 + (y1 - y0) * u - 0.02, z + high, x1, y0 + (y1 - y0) * u + 0.02, z + high + 0.03, S.m['metal'])


def tray(S, x0, y0, x1, y1, up=0.30, lm=6000, k=3100, mat=None, around=True, base=None):      # the middle of the ceiling lies higher, with light hidden all round its edge. around: the lower part round it is made too. base: how high the lower part is (else the ceiling itself is the upper one)
    K, m = S.K, S.m; z = base or S.h - up; H = z + up; q = 0.12; P.sheet(K, 'tray', x0 - q, y0 - q, x1 + q, y1 + q, H, mat or m['ceil'], False)
    if around: [lid(S, a, b, c, e, z) for a, b, c, e in ((-S.w, 0, S.w, y0), (-S.w, y1, S.w, S.d), (-S.w, y0, x0, y1), (x1, y0, S.w, y1)) if c - a > 0.01 and e - b > 0.01]
    L = 2 * (x1 - x0 + y1 - y0)
    for (ax, ay), (bx, by), (ox, oy) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
        K.add('lip', [(ax, ay, z), (bx, by, z), (bx, by, z + 0.10), (ax, ay, z + 0.10)], [(3, 2, 1, 0)], m['ceil']); K.add('up', [(ax + ox * q, ay + oy * q, z + 0.05), (bx + ox * q, by + oy * q, z + 0.05), (bx + ox * q, by + oy * q, H), (ax + ox * q, ay + oy * q, H)], [(3, 2, 1, 0)], m['ceil'])
        K.add('cove', [(ax, ay, z + 0.055), (bx, by, z + 0.055), (bx + ox * q, by + oy * q, z + 0.055), (ax + ox * q, ay + oy * q, z + 0.055)], [(3, 2, 1, 0)], m['light']); e = math.hypot(bx - ax, by - ay); n = max(2, round(e / 1.2)); [K.lamp('bulb', ax + (bx - ax) * (i + 0.5) / n + ox * 0.05, ay + (by - ay) * (i + 0.5) / n + oy * 0.05, z + 0.12, lm=lm * e / L / n, k=k, r=0.05) for i in range(n)]


def track(S, p, q, aims, z=None, lm=1700, k=3500, deg=40): n = len(aims); P.track(S.K, p, q, z or S.h - 0.30, [((i + 0.5) / n, a[:3], *(a[3:] or (1.0,))) for i, a in enumerate(aims)], S.m.get('track', S.m['black']), S.m['lens'], lm, k, deg, top=S.h)
def washes(S, side, y0, y1, n, z=1.25, off=2.0, **k): x = side * (S.w - off); track(S, (x, y0), (x, y1), [(side * (S.w - 0.25), y0 + (y1 - y0) * (i + 0.5) / n, z - 0.15 * (i % 2)) for i in range(n)], **k)      # a track before a side wall, its heads turned to the goods


# ----------------------------------------------------------------------------- at the back
def fit_stool(S):      # what stands in a fitting room: a cushion on four legs (there are up to twelve of them in a store, and hardly anybody sees them)
    def f(K): B = At(K); B.box('seat', -0.19, -0.16, 0.37, 0.19, 0.16, 0.46, S.m['cloth'], 0.018, 0); [slim(B, 'leg', a * 0.155 - 0.011, b * 0.125 - 0.011, 0, a * 0.155 + 0.011, b * 0.125 + 0.011, 0.37, S.m['metal']) for a in (-1, 1) for b in (-1, 1)]
    if 'prop:fit_stool' not in S.K.kept: S.K.own('fit_stool', f, solid=[[-0.19, -0.16, 0.19, 0.16, 0.46]])
    return 'fit_stool'


def cabins(S, x0, x1, n, deep=1.62, top=2.45, wall=None, head=None, k=3500, door=1.05, y1=None):      # fitting rooms side by side against the rear wall: a curtain before each, in it a mirror between two lines of light, hooks, a stool. -> how far they come forward
    K, T, m, f = S.K, S.T, S.m, S.f; d = y1 or S.d; y0 = d - deep; W = (x1 - x0) / n; wall = wall or m['wall']; head = head or m['panel']; high = min(S.h, top + 0.42)
    P.sheet(K, 'lid', x0, y0, x1, d, high - 0.02, m['white'], False); T.box('head', x0, y0 - 0.02, top, x1, y0 + 0.10, high, head, 0.004, 0); K.add('top', [(x0, y0, high), (x1, y0, high), (x1, d, high), (x0, d, high)], [(0, 1, 2, 3)], m['white'])
    for i in range(n + 1): x = x0 + i * W; a, b = max(-S.w, x - 0.05), min(S.w, x + 0.05); T.box('between', a, y0, 0, b, d, high, wall, 0.003); K.wall([(x, y0 - 0.02), (x, d)])
    for i in range(n):
        x = x0 + (i + 0.5) * W; e = min(door, W - 0.16) / 2; A = At(K, x, d); A.face('mirror', -0.42, 0.08, 0.42, 2.16, -0.010, m['mirror']); A.mold('frame', [(0.42, 0, 0.08), (0.42, 0, 2.16), (-0.42, 0, 2.16), (-0.42, 0, 0.08)], (0, -1, 0), [[0, 0], [0, 0.024], [0.014, 0.024], [0.016, 0.010]], m['metal'], closed=True); K.mark('mirror', x, d - 0.010, 1.12, 180, w=0.84, hh=2.08)
        for s in (-1, 1): slim(A, 'tube', s * 0.52 - 0.012, -0.045, 0.40, s * 0.52 + 0.012, -0.020, 2.10, m['lens']); K.lamp('panel', x + s * 0.52, d - 0.07, 1.25, lm=560, k=k, w=0.04, d=1.6, aim=(x + s * 0.2, d - 1.0, 1.2))
        can(S, x, y0 + 0.75, high - 0.02, lm=620, k=k, deg=85); side = At(K, x0 + i * W + 0.05, 0, 90); slim(side, 'pegs', y0 + 0.34, -0.014, 1.68, y0 + 0.84, 0, 1.74, m['wood']); [slim(side, 'peg', y0 + 0.42 + j * 0.17 - 0.008, -0.075, 1.70, y0 + 0.42 + j * 0.17 + 0.008, -0.014, 1.716, m['metal']) for j in range(3)]; K.put(fit_stool(S), x + W / 2 - 0.30, d - 0.28, h=190)
        for u, v in ((x - W / 2 + 0.05, x - e), (x + e, x + W / 2 - 0.05)):
            if v - u > 0.03: slim(T, 'jamb', u, y0, 0, v, y0 + 0.05, top, wall); K.wall([(u, y0 + 0.03), (v, y0 + 0.03)])
        c0 = x - e; g = At(K, c0, y0 + 0.13); K.pipe('rod', [(x - e, y0 + 0.13, top + 0.02), (x + e, y0 + 0.13, top + 0.02)], 0.011, m['metal'], 8, res=1); q_, fold = 36, 6; wide = 2 * e * 0.30; V = []; rr = random.Random(31 + i); ph = [rr.uniform(0.75, 1.25) for _ in range(fold + 1)]
        for q in (1.0, 0.98, 0.9, 0.62, 0.32, 0.03, 0.0):
            for j in range(q_ + 1): u = j / q_ * fold; b = int(min(u, fold - 1e-6)); t = u * math.tau; V.append((wide * j / q_ + math.cos(t) * 0.006 * (1 - q), -math.sin(t) * (0.034 + 0.016 * (1 - q)) * ph[b] + 0.012 * math.sin(u * 0.7 + q * 2) * (1 - q), 0.02 + (top - 0.01) * q))
        o = g.mesh('curtain', V, [(j * (q_ + 1) + i_ + 1, j * (q_ + 1) + i_, (j + 1) * (q_ + 1) + i_, (j + 1) * (q_ + 1) + i_ + 1) for j in range(6) for i_ in range(q_)], m['cloth'], smooth=True, sharp=80); o['part'] = 'curtain%d' % (i + 1); o.data.transform(Matrix.Translation((-c0, -(y0 + 0.13), 0))); o.location = (c0, y0 + 0.13, 0)
        K.mark('fit', x, y0 + deep * 0.52, 0, 0, id='F%d' % (i + 1), w=round(W - 0.1, 2), d=round(deep, 2), curtain='curtain%d' % (i + 1), shut=3.35)
    return y0


def desk(S, x0, x1, y, deep=0.70, style='stone', high=0.92, back=None, name=None, z=2.62, shelves=(), slot='name'):      # the till: y: its front side. back: where the wall behind it is; name: how wide the store's name on it is; shelves: how high boards for bags and boxes are
    K, T, m, r = S.K, S.T, S.m, S.r; y1 = y + deep; mid = (x0 + x1) / 2
    if style == 'stone': T.box('counter', x0, y, 0, x1, y1, high, m['stone'], 0.008)
    elif style == 'laths': T.box('counter', x0, y + 0.03, 0.06, x1, y1, high - 0.03, m['panel'], 0.003, 2); n = int((x1 - x0) / 0.055); [slim(T, 'lath', x0 + (x1 - x0) * (i + 0.2) / n, y, 0.06, x0 + (x1 - x0) * (i + 0.75) / n, y + 0.032, high - 0.04, m['wood'], 2) for i in range(n)]; slim(T, 'foot', x0 + 0.03, y + 0.06, 0, x1 - 0.03, y1 - 0.03, 0.06, m['black']); T.box('top', x0 - 0.015, y - 0.015, high - 0.04, x1 + 0.015, y1 + 0.015, high, m['stone'], 0.004, 0)
    elif style == 'panel': T.box('counter', x0, y, 0.10, x1, y1, high - 0.04, m['panel'], 0.004, 2); P.panels(At(K, 0, y), x0 + 0.06, x1 - 0.06, 0.12, high - 0.06, m['panel'], max(2, round((x1 - x0) / 0.7)), rows=((0.06, 0.94),)); T.box('foot', x0 - 0.01, y - 0.01, 0, x1 + 0.01, y1, 0.10, m['panel'], 0.004); T.box('top', x0 - 0.03, y - 0.03, high - 0.04, x1 + 0.03, y1 + 0.02, high, m['stone'], 0.006, 0)
    elif style == 'wood': T.box('counter', x0, y, 0.06, x1, y1, high, m['wood'], 0.004, 0); slim(T, 'foot', x0 + 0.03, y + 0.03, 0, x1 - 0.03, y1 - 0.03, 0.06, m['black'])
    else: T.box('counter', x0, y, 0.05, x1, y1, high - 0.03, m['metal'], 0.003); slim(T, 'foot', x0 + 0.04, y + 0.04, 0, x1 - 0.04, y1 - 0.04, 0.05, m['black']); slim(T, 'line', x0 + 0.02, y + 0.02, 0.02, x1 - 0.02, y + 0.035, 0.048, m['light']); T.box('top', x0 - 0.01, y - 0.01, high - 0.03, x1 + 0.01, y1 + 0.01, high, m['wood'], 0.003, 0)
    K.block(x0, y, x1, y1, high); K.put('till_shop', mid + 0.35, y + 0.36, high, h=5, solid=False); K.put('card_reader', mid - 0.05, y + 0.17, high, h=172, solid=False); K.put('bag_paper', x0 + 0.30, y + 0.40, high, h=166, s=0.86, solid=False)
    if x1 - x0 > 2.8: K.put('till_shop', x1 - 0.55, y + 0.36, high, h=-6, solid=False); K.mark('stand', x1 - 0.6, y1 + 0.42, 0, 180, role='clerk')
    K.mark('order', mid + 0.1, y - 0.48, high, 0, at=[round(mid + 0.1, 2), round(y + 0.2, 2)]); K.mark('stand', mid + 0.35, y1 + 0.42, 0, 180, role='clerk'); K.mark('idle', mid + 0.1, y - 0.62, 0, 0, role='queue', n=1); K.mark('idle', mid + 0.15, y - 1.45, 0, 0, role='queue', n=2)
    if back is not None:
        A = At(K, 0, back)
        if name: A.pic(slot, mid, z, name, name * 0.22, -0.012); K.lamp('panel', mid, back - 0.55, min(S.h - 0.1, z + 0.85), lm=900, k=3300, w=name, d=0.06, aim=(mid, back, z - 0.3))
        for q in shelves: A.box('shelf', x0, -0.26, q, x1, 0, q + 0.03, m['wood'], 0.002, 0); Run(S, At(K, x0, back), x1 - x0).goods('N', 'shelf', (x1 - x0) / 2, 0.25, q + 0.031, x1 - x0, deep=0.24, up=0.38, of='bags')


# ----------------------------------------------------------------------------- in the middle. x, y: the middle of it; h: the way one looks at it who stands before it (0: its long side from left to right; 90: from front to back). They are things of the library (fixtures.py), in the store's own wood and metal
TABLES = dict(table=(1.80, 0.85, 0.78), low=(1.50, 0.70, 0.52), round=(1.30, 1.30, 0.76), block=(1.60, 0.80, 0.80), block_low=(1.60, 0.80, 0.45), gondola=(1.50, 0.78, 1.38), bin=(1.50, 0.80, 0.86))      # wide, deep, high


def table(S, id, x, y, h=0, kind='table', of='fold', lot=None, under=True, s=1.0, up=0.30):      # of: what lies on it ('fold' 'shoes' 'bags', 'thing': whatever the lot says, '': nothing)
    K = S.K; w, d, z = [q * s for q in TABLES[kind]]; A = At(K, x, y, (h + 180) % 360); K.put('fx_' + kind, x, y, 0, (h + 180) % 360, s=s, solid=False); u, v = (d, w) if h % 180 == 90 else (w, d); K.block(round(x - u / 2, 2), round(y - v / 2, 2), round(x + u / 2, 2), round(y + v / 2, 2), z)
    if not of: return
    K.mark('rack', x, round(y - v / 2 - 0.02, 2), z + 0.2, 0, id=id, sort='shoes' if of == 'shoes' else 'table', w=round(max(u, v), 2), mid=[round(x, 2), round(y, 2)]); R = Run(S, At(K, x, y, (h + 180) % 360), w)
    lie = 0.64 * s if kind == 'bin' else z      # (in a bin they lie on its floor)
    for q in (0, 1): B = Run(S, At(K, x, y, (h + 180 + 180 * q) % 360), w); B.goods(id, 'shelf', 0, d / 2 - 0.03, lie + 0.001, w * (0.94 if kind != 'round' else 0.72), deep=d / 2 - 0.04, up=up, of=of, lot=lot); of == 'fold' and S.stand_in(B.A, -w * 0.42, -d / 2 + 0.06, lie, w * 0.42, -0.04, lie + 0.13)
    if under and kind in ('table', 'gondola'): [R.goods(id, 'shelf', 0, d / 2 - 0.12, z1 * s, w * 0.90, deep=d - 0.24, up=0.30, of='fold', lot=lot, back=1) for z1 in ((0.14,) if kind == 'table' else (0.14, 0.56, 0.98))]


def rail(S, id, x, y, h=90, s=1.0, lot=None):      # a rail 1.5 m long and 1.42 high that stands by itself, free on both sides
    K = S.K; L, z = 1.5 * s, 1.42 * s; A = At(K, x, y, (h + 180) % 360); K.put('fx_rail', x, y, 0, (h + 180) % 360, s=s, solid=False); K.mark('rack', x, y, z, h, id=id, sort='rail', w=round(L, 2), both=1); Run(S, A, L).goods(id, 'rail', 0, 0, z, L - 0.06, low=z - 0.14, lot=lot, both=1)
    S.stand_in(A, -L / 2 + 0.08, -0.20, z - 0.80, L / 2 - 0.12, 0.20, z - 0.10); u, v = (0.26, L / 2) if h % 180 == 90 else (L / 2, 0.26); K.block(round(x - u, 2), round(y - v, 2), round(x + u, 2), round(y + v, 2), z)


def four(S, id, x, y, h=0, lot=None):      # a rack with four arms, one to each side
    K = S.K; K.put('fx_four', x, y, 0, h, solid=False); K.mark('rack', x, y - 0.55, 1.35, 0, id=id, sort='table', w=1.1, mid=[round(x, 2), round(y, 2)]); K.block(round(x - 0.5, 2), round(y - 0.5, 2), round(x + 0.5, 2), round(y + 0.5, 2), 1.4)
    for i in range(4): A = At(K, x, y, h + 90 * i); Run(S, A, 1).goods(id, 'arm', 0, 0.50, 1.36 - 0.08 * (i % 2), 0.5, deep=0.36, low=1.15, lot=lot); S.stand_in(A, -0.20, -0.48, 0.62, 0.20, -0.14, 1.26)


def ring(S, id, x, y, lot=None):      # a round rail, full all round
    K = S.K; K.put('fx_ring', x, y, 0, 0, solid=False); K.mark('rack', x, y - 0.78, 1.30, 0, id=id, sort='table', w=1.4, mid=[round(x, 2), round(y, 2)]); K.block(round(x - 0.62, 2), round(y - 0.62, 2), round(x + 0.62, 2), round(y + 0.62, 2), 1.35); K.mark('goods', x, y, 1.30, 0, id=id, sort='ring', w=0.92, r=0.46, low=1.1, **({'lot': lot} if lot else {})); [S.stand_in(At(K, x, y, a), -0.35, -0.68, 0.55, 0.35, -0.26, 1.20) for a in (0, 90, 180, 270)]


def dolls(S, id, places, dais=None, mat=None):      # mannequins: (x, y, z, h: where they look[, 'sit']); dais: x0, y0, x1, y1, z of a platform under them
    K = S.K
    if dais: x0, y0, x1, y1, z = dais; S.T.box('dais', x0, y0, 0, x1, y1, z, mat or S.m['stone'], 0.006); K.block(x0, y0, x1, y1, z)
    for i, (x, y, z, h, *sit) in enumerate(places): K.mark('goods', x, y, z, h, id=f'{id}{i}', sort='doll', w=0.5, **({'sit': 1} if sit else {})); K.mark('rack', x, y, z, 180, id=f'{id}{i}', sort='mannequin', mid=[round(x, 3), round(y, 3)], face=h, w=0.7); K.block(round(x - 0.24, 2), round(y - 0.18, 2), round(x + 0.24, 2), round(y + 0.18, 2), 1.8); S.stand_in(At(K, x, y, h), -0.18, -0.13, z + 0.1, 0.18, 0.13, z + 1.5)


# what stands in the middle right behind the door: the first thing one sees from the hall
def big_table(S, id, x, y, wide=2.4, deep=1.1, high=0.80, lot=None, of='fold', baskets=2, mat=None, leg=0.10):      # one large table of wood, goods in two rows on it, baskets under it
    K, T = S.K, S.T; m = mat or S.m['wood']; u, v = wide / 2, deep / 2; T.box('top', x - u, y - v, high - 0.055, x + u, y + v, high, m, 0.006, 0); T.box('apron', x - u + 0.05, y - v + 0.05, high - 0.15, x + u - 0.05, y + v - 0.05, high - 0.055, m, 0.003, 0); [T.box('leg', x + a * (u - 0.05 - leg / 2) - leg / 2, y + b * (v - 0.05 - leg / 2) - leg / 2, 0, x + a * (u - 0.05 - leg / 2) + leg / 2, y + b * (v - 0.05 - leg / 2) + leg / 2, high - 0.055, m, 0.003, 2) for a in (-1, 1) for b in (-1, 1)]
    K.block(round(x - u, 2), round(y - v, 2), round(x + u, 2), round(y + v, 2), high); K.mark('rack', x, round(y - v - 0.02, 2), high + 0.2, 0, id=id, sort='shoes' if of == 'shoes' else 'table', w=round(wide, 2), mid=[round(x, 2), round(y, 2)]); [K.put('basket_big', x + (i - (baskets - 1) / 2) * 0.86, y, 0, 20 * i, solid=False) for i in range(baskets)]
    for q in (0, 180): B = Run(S, At(K, x, y, q), wide); B.goods(id, 'shelf', 0, v - 0.04, high + 0.001, wide - 0.12, deep=v - 0.06, up=0.34, of=of, lot=lot); of == 'fold' and S.stand_in(B.A, -u + 0.1, -v + 0.07, high, u - 0.1, -0.04, high + 0.13)
    if not baskets: T.box('shelf', x - u + 0.08, y - v + 0.08, 0.20, x + u - 0.08, y + v - 0.08, 0.235, m, 0.003, 0); Run(S, At(K, x, y, 0), wide).goods(id, 'shelf', 0, v - 0.12, 0.236, wide - 0.4, deep=deep - 0.24, up=0.36, of='fold', lot=lot if of == 'fold' else None, back=1)      # (or a board with more of it)


def stage(S, id, x, y, figures=((0, 0, 180),), wide=1.3, deep=1.3, high=0.16, round_=False, mat=None, lit=True, k=3200):      # a low stage with mannequins, a line of light under its edge. figures: (x, y, h) from its middle
    K, T = S.K, S.T; m = mat or K.paint('#f4f1ea', 0.5); f = 0.05 if lit else 0.0; u, v = wide / 2, deep / 2
    if round_: T.turn('stage', [[0.0, f], [u - 0.02, f], [u, f + 0.01], [u, high - 0.012], [u - 0.012, high], [0.0, high]], x, y, 0, m, 40); lit and T.turn('glow', [[u - 0.09, 0.0], [u - 0.09, f]], x, y, 0, K.glow('#fff0d8', 3.0), 28)
    else: T.box('stage', x - u, y - v, f, x + u, y + v, high, m, 0.006); lit and T.box('glow', x - u + 0.08, y - v + 0.08, 0, x + u - 0.08, y + v - 0.08, f, K.glow('#fff0d8', 3.0), 0.0)
    K.block(round(x - u, 2), round(y - v, 2), round(x + u, 2), round(y + v, 2), high); lit and [K.lamp('panel', x + a * (u + 0.05), y + b * (v + 0.05), 0.045, lm=70 * (wide if b else deep), k=k, w=(2 * u if b else 2 * v) * 0.9, d=0.04, aim=(x + a * (u + 0.6), y + b * (v + 0.6), 0.0)) for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0))]
    dolls(S, id, [(x + a, y + b, high, h) for a, b, h in figures])


POTS = dict(plant_olive=(0.205, 0.35), plant_ficus=(0.20, 0.35), plant_strelitzia=(0.265, 0.30), plant_rubber=(0.17, 0.25), plant_palm=(0.195, 0.35))
def tree(S, x, y, plant='plant_olive', s=1.25, pot=None, r=0.24, high=0.38):      # a plant in a tub of the store's own, large enough to hide the pot that the plant itself brings along (POTS: how wide and high that is)
    m = pot or S.m['black']; a, b = POTS.get(plant, (0.2, 0.35)); r = max(r, a * s / 0.88 + 0.008); high = max(high, b * s + 0.09); S.T.turn('pot', [[r * 0.90, 0.0], [r, high - 0.03], [r, high], [r * 0.92, high], [r * 0.90, high - 0.06], [0.0, high - 0.06]], x, y, 0, m, 22); S.K.put(plant, x, y, 0.01, S.r.uniform(0, 360), s=s, solid=False); S.K.block(round(x - r, 2), round(y - r, 2), round(x + r, 2), round(y + r, 2), 1.7)
def banner(S, x, y, w=0.95, z0=1.55, z1=3.2, colors=('#22335a', '#f4f1ea')):      # a long cloth that hangs from the ceiling, printed on both sides
    K, T = S.K, S.T; a, b = [K.paint(c, 0.8) for c in colors]; T.box('cloth', x - w / 2, y - 0.004, z0, x + w / 2, y + 0.004, z1, a, 0.0); [T.box('print', x - w / 2 + q[0] * w, y - 0.006, z0 + q[1] * (z1 - z0), x - w / 2 + q[2] * w, y + 0.006, z0 + q[3] * (z1 - z0), b, 0.0) for q in ((0.10, 0.08, 0.90, 0.10), (0.10, 0.90, 0.90, 0.92), (0.22, 0.42, 0.78, 0.66), (0.22, 0.24, 0.60, 0.28), (0.22, 0.32, 0.70, 0.35))]; T.pipe('rod', [(x - w / 2 - 0.03, y, z1), (x + w / 2 + 0.03, y, z1)], 0.011, S.m['metal'], 6, res=1); [T.pipe('wire', [(x + s * w / 2, y, z1), (x + s * w / 2, y, S.h)], 0.003, S.m['metal'], 4, res=1) for s in (-1, 1)]


def seats(S, x, y, h, prop='bench_shoes', n=2, wide=1.6, s=1.0):      # a bench to try shoes on; whoever sits looks h
    K = S.K; K.put(prop, x, y, 0, h, s=s); A = At(K, x, y, h); wide *= s; [K.mark('seat', *A.xy(-wide / 2 + wide * (i + 0.5) / n, 0), 0.44, h, sort='bench', at=A.xy(-wide / 2 + wide * (i + 0.5) / n, -0.62), role='shoes') for i in range(n)]


# ----------------------------------------------------------------------------- the ways, and what hangs in every store because it has to
def paths(S, looks=(), step=0.25, room=0.30):      # where people walk: from the door to everything one can stand before, in the middle of the aisles, round whatever stands there. Worked out from what is in the way, so that no way ever leads through a table. looks: (x, y, h) where people stop to look
    # (the shortest ways from the door to every rack, seat, till and cabin, where being close to things costs extra; then links where two ends lie near each other, so that one can walk round)
    import heapq, numpy as np
    K = S.K; O = getattr(S, 'O', None) or [[-S.w, 0], [S.w, 0], [S.w, S.d], [-S.w, S.d]]; x0, y0 = min(p[0] for p in O), min(p[1] for p in O); nx, ny = int((max(p[0] for p in O) - x0) / step) + 1, int((max(p[1] for p in O) - y0) / step) + 1; X, Y = np.meshgrid(x0 + (np.arange(nx) + 0.5) * step, y0 + (np.arange(ny) + 0.5) * step)
    def clear(X, Y):      # how far it is from there to the nearest thing one cannot walk through
        c = np.full(np.shape(X), 9.0); walls = [(p, q) for s in K.solid if 'wall' in s for p, q in zip(s['wall'], s['wall'][1:])] + [(O[i], O[(i + 1) % len(O)]) for i in range(len(O))]
        for (ax, ay), (bx, by) in walls: u, v = bx - ax, by - ay; t = np.clip(((X - ax) * u + (Y - ay) * v) / (u * u + v * v or 1), 0, 1); c = np.minimum(c, np.hypot(X - ax - t * u, Y - ay - t * v))
        for s in K.solid:
            if 'box' not in s or s.get('z', 0) > 1.7: continue
            a = (180 - s['h']) * math.pi / 180; co, si = math.cos(a), math.sin(a); dx, dy = X - s['x'], Y - s['y']; U, V = dx * co + dy * si, dy * co - dx * si; b = s['box']; ox, oy = np.maximum(np.maximum(b[0] - U, U - b[2]), 0), np.maximum(np.maximum(b[1] - V, V - b[3]), 0); c = np.minimum(c, np.hypot(ox, oy))
        return c
    door, step_in = inside(K.front, 0.0), inside(K.front); nx_, ny_ = (step_in[0] - door[0]) / 0.45, (step_in[1] - door[1]) / 0.45; g_ = K.front.get('gate'); wide = math.dist(g_['a'], g_['b']) if g_ else K.front['door'][1] - K.front['door'][0]; C = clear(X, Y); ins = np.zeros(X.shape, bool)
    for i in range(len(O)): (ax, ay), (bx, by) = O[i], O[(i + 1) % len(O)]; ins ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / ((by - ay) or 1e-9) + ax)
    way = ((X - door[0]) * nx_ + (Y - door[1]) * ny_ < 0.7) & (np.abs((X - door[0]) * ny_ - (Y - door[1]) * nx_) < wide / 2 - 0.2); C = np.where(way, np.maximum(C, 0.6), C); free = ins & (C > room); D = lambda h: (math.sin(math.radians(h)), math.cos(math.radians(h))); cell = lambda x, y: (int((y - y0) / step), int((x - x0) / step)); at = lambda q: (float(X[q]), float(Y[q]))
    start = min(zip(*np.nonzero(free)), key=lambda q: math.dist(at(q), step_in)); far, back, L = {start: 0.0}, {}, [(0.0, start)]; cost = 1 + 5 * np.maximum(0, 0.80 - C) ** 1.5
    while L:      # (the cheapest way from the door to every free spot)
        f, q = heapq.heappop(L)
        if f > far[q]: continue
        for i, j, l in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            n = (q[0] + i, q[1] + j)
            if 0 <= n[0] < ny and 0 <= n[1] < nx and free[n] and (e := f + l * step * cost[n]) < far.get(n, 1e9): far[n] = e; back[n] = q; heapq.heappush(L, (e, n))
    near = lambda x, y, most=0.75: min((q for q in ((i, j) for r in [cell(x, y)] for c in [max(3, int(most / step) + 1)] for i in range(r[0] - c, r[0] + c + 1) for j in range(r[1] - c, r[1] + c + 1)) if q in far and math.dist(at(q), (x, y)) < most), key=lambda q: math.dist(at(q), (x, y)) + 0.1 * far[q] / 30, default=None); goals = []
    for x, y, h in looks:      # (where something stands, whoever looks stands beside it)
        q = near(x, y, 1.8)
        if q: x, y = (x, y) if math.dist(at(q), (x, y)) < 0.2 else at(q); K.mark('idle', x, y, 0, h, role='browse')
    for m in [m for m in K.marks if m['kind'] == 'seat' and 'at' in m and not near(*m['at'], 0.6)]: K.marks.remove(m)      # (a seat nobody gets to is only to look at)
    for m in K.marks:
        k = m['kind']; f = D(m['h']); p = []
        if k == 'rack': p = [(m['mid'][0] + u * r, m['mid'][1] + v * r) for r in ((0.75, 1.0) if m['sort'] == 'mannequin' else (m.get('w', 1) / 2 + 0.55,)) for u, v in ((0, -1), (0, 1), (1, 0), (-1, 0), (0.7, -0.7), (-0.7, -0.7), (0.7, 0.7), (-0.7, 0.7))] if 'mid' in m else [(m['x'] - f[0] * r, m['y'] - f[1] * r) for r in ((0.60, -0.60) if m.get('both') else (0.60,))]
        elif k == 'idle' or k == 'order': p = [(m['x'], m['y'])]
        elif k == 'fit': p = [(m['x'] - f[0] * 1.45, m['y'] - f[1] * 1.45)]
        elif k == 'seat' and 'at' in m: p = [tuple(m['at'])]
        c = [q for q in (near(*r, 1.0 if k == 'seat' else 0.75) for r in p) if q]; c and goals.extend([min(c, key=lambda q: far[q])] if k == 'rack' and 'mid' in m else c)
    joins = []      # (ways that came with something else that was put in, round a field of counters: they are joined to these where they come nearest)
    for w in [m for m in K.marks if m['kind'] == 'way' and not m.get('staff')]:
        p, q = min(((p, near(*p, 1.6)) for p in w['pts']), key=lambda e: math.dist(e[0], at(e[1])) if e[1] else 99)
        if q: goals.append(q); joins.append((q, p))
    net = {}      # cell -> its neighbors on the ways
    link = lambda p, q: (net.setdefault(p, set()).add(q), net.setdefault(q, set()).add(p))
    for q in goals:
        while q in back and not (q in net and back[q] in net[q]): link(q, back[q]); q = back[q]
    def sees(p, q): n = max(2, int(math.dist(p, q) / 0.10)); t = np.linspace(0, 1, n); return bool((clear(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) > room - 0.02).all())
    ends = [q for q in net if len(net[q]) != 2]; tips = {q for q in net if len(net[q]) == 1}      # (tips: where one stands before something. They stay corners of the ways, whatever is joined to them)
    for i, p in enumerate(ends):      # round trips: two places near each other that are far apart along the ways are joined
        d, L = {p: 0}, [p]
        for q in L:
            if d[q] < 40: [(d.__setitem__(n, d[q] + 1), L.append(n)) for n in net[q] if n not in d]
        for q in ends[i + 1:]:
            if 0.6 < math.dist(at(p), at(q)) < 4.2 and d.get(q, 99) * step > 3 * math.dist(at(p), at(q)) and sees(at(p), at(q)): link(p, q); break
    staff = []      # and how those who work there get behind the counter: where their way leaves the others there has to be a knot
    for m in [m for m in K.marks if m['kind'] == 'stand' and m.get('role') == 'clerk']:
        q = near(m['x'], m['y'], 0.9); c = []
        while q and q in back and q not in net: c.append(q); q = back[q]
        if q: staff.append(((m['x'], m['y']), c + [q]))
    knots = {q for q in net if len(net[q]) != 2} | {start} | tips | {c[-1] for _, c in staff if c[-1] in net} | {q for q, _ in joins}; done = set()
    for p in sorted(knots):
        for n in sorted(net.get(p, ())):
            if (p, n) in done: continue
            c, a_, b_ = [p, n], p, n
            while b_ not in knots: a_, b_ = b_, next(q for q in net[b_] if q != a_); c.append(b_)
            done |= {(c[0], c[1]), (c[-1], c[-2])}; pts = [at(q) for q in c]; out = [pts[0]]; i = 0
            while i < len(pts) - 1: j = next((j for j in range(len(pts) - 1, i, -1) if j == i + 1 or sees(pts[i], pts[j])), i + 1); out.append(pts[j]); i = j
            K.mark('way', 0, 0, pts=[[round(x, 2), round(y, 2)] for x, y in out])
    K.mark('way', 0, 0, pts=[[round(door[0], 2), round(door[1], 2)], [round(v, 2) for v in at(start)]])
    [K.mark('way', 0, 0, pts=[[round(v, 2) for v in at(q)], list(p)]) for q, p in joins if math.dist(at(q), p) > 0.02]
    for p, c in staff:
        pts = [p] + [at(q) for q in c]; out = [p]; i = 0
        while i < len(pts) - 1: j = next((j for j in range(len(pts) - 1, i, -1) if j == i + 1 or sees(pts[i], pts[j])), i + 1); out.append(pts[j]); i = j
        K.mark('way', 0, 0, pts=[[round(x, 2), round(y, 2)] for x, y in out], staff=1)


def right_of(S, y):      # where the wall to the right stands at that depth (None: it runs askew there)
    O = getattr(S, 'O', None) or [[-S.w, 0], [S.w, 0], [S.w, S.d], [-S.w, S.d]]; L = [(ax + (bx - ax) * (y - ay) / (by - ay), abs(bx - ax)) for (ax, ay), (bx, by) in ((O[i], O[(i + 1) % len(O)]) for i in range(len(O))) if (ay > y) != (by > y)]
    return max(L)[0] if L and max(L)[1] < 0.02 else None


# How bright a store is. The lamps of a script say where light is and how it is shared out; how strong all of it is gets reckoned here, so that no store washes out and none drowns. What is worked out later as the light in the air (bake.py) goes
# with the lumens for each square meter, and with how much the walls, the floor and the ceiling give back. AIR: what a store should come to (else 4.0 a white one, 3.4 one of wood and plaster, 2.8 a dark one); GAIN: the measured share of some
AIR = dict(nordstrom=3.3, nordstrom_2=3.9, macys=4.0, macys_2=4.0, nike=3.3, lululemon=3.5, uniqlo=4.2, coach=3.0, suitsupply=3.0, zara=2.2, abercrombie_fitch=3.0, anthropologie=3.0, tory_burch=2.8, burberry=3.1, zumiez=2.3, vans=2.9, max_mara=3.6, tumi=3.6, boss=3.4, canada_goose=3.0, reformation=3.2, mango=3.0, free_people=3.0, banana_republic=3.3, american_eagle=4.0, aerie=4.0, victorias_secret=3.6, foot_locker=3.4, champs_sports=3.0, the_north_face=3.2, levis=3.6)
GAIN = dict(abercrombie_fitch=0.0163, ablaj=0.0123, aerie=0.0170, allen_edmonds=0.0123, alo=0.0216, american_eagle=0.0140, ann_taylor=0.0124, anthropologie=0.0199, aritzia=0.0176, athleta=0.0155, banana_republic=0.0123, beyond_yoga=0.0213, boss=0.0137, buckle=0.0079, burberry=0.0187, canada_goose=0.0131, champs_sports=0.0114, chicos=0.0123, coach=0.0135, cos=0.0295, domino=0.0206, ecco=0.0155, eileen_fisher=0.0148, escape_outdoors=0.0149, everything_but_water=0.0172, express=0.0198, fabletics=0.0193, foot_locker=0.0197, fp_movement=0.0116, frankie4=0.0249, free_people=0.0168, gap_gap_kids=0.0123, garage=0.0114, h_m=0.0264, icebreaker=0.0081, indochino=0.0069, j_crew=0.0173, j_jill=0.0151, janie_and_jack=0.0149, levis=0.0188, loft=0.0125, lululemon=0.0233, macys=0.0268, macys_2=0.0292, madewell=0.0116, mango=0.0150, marine_layer=0.0098, max_mara=0.0201, nike=0.0124, nordstrom=0.0358, nordstrom_2=0.0330, oak_fort=0.0286, offline=0.0158, pacsun=0.0180, pro_image_sports=0.0084, psycho_bunny=0.0109, reformation=0.0128, rhone=0.0188, rodd_gunn=0.0092, seattle_team_shop=0.0123, soma=0.0184, splendid=0.0174, state_liberty=0.0116, suitsupply=0.0134, talbots=0.0148, the_north_face=0.0168, tommy_bahama=0.0082, tory_burch=0.0105, travismathew=0.0131, tumi=0.0282, uniqlo=0.0271, urban_outfitters=0.0188, vans=0.0066, vessi=0.0202, victorias_secret=0.0243, vuori=0.0135, white_house_black_market=0.0139, zara=0.0084, zumiez=0.0122)


def shine(m):      # how much of the light that falls on it a surface gives back
    try: q = json.loads(m['room'])
    except (KeyError, TypeError): return 0.5
    lin = lambda c: [((int(c[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (1, 3, 5)]; f = LIB / 'mats' / str(q.get('lib')) / 'meta.json'; a = lin(json.loads(f.read_text()).get('mean', '#cccccc')) if 'lib' in q and f.exists() else [1, 1, 1]; b = lin(q.get('tint') or q.get('color') or '#ffffff'); return sum(x * y * k for x, y, k in zip(a, b, (0.2126, 0.7152, 0.0722)))


def expose(S):
    K, m, O = S.K, S.m, S.O; n = len(O); id = K.name[2:]; area = max(1.0, abs(sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(n))) / 2); W = sum(math.dist(O[i], O[(i + 1) % n]) for i in range(n)) * S.h * 0.8; real = lambda l: l['lm'] * (2 * (1 - math.cos(math.radians(min(170, l.get('deg', 60)) / 2))) if l['kind'] == 'spot' else 1)
    back = (area * shine(m['ceil']) + 0.8 * area * shine(m['floor']) + 0.85 * W * (0.6 * shine(m['wall']) + 0.2 * shine(m['wall2']))) / (2 * area + W); gain = GAIN.get(id, 0.0072 / max(0.2, 1 - back)); want = AIR.get(id, 4.0 if back > 0.5 else 3.4 if back > 0.36 else 2.8) / gain
    hall, spots, rest = [sum(real(l) for l, _, h in S.lights if (0 if h else 1 if l['kind'] == 'spot' else 2) == q) / area for q in (0, 1, 2)]; want = max(20.0, want - hall); k = min(2.2, max(1.0, 0.8 * rest / spots)) if spots > 1 else 1.0; g = want / max(1.0, rest + k * spots)      # (the lamps that are turned to the goods get more of it than the lines of light within the shelves: so there is shade)
    for l, o, h in S.lights:
        if h: continue      # (what the hall sends in)
        f = g * (k if l['kind'] == 'spot' else 1.0); l['lm'] = round(l['lm'] * f, 1); d = getattr(o, 'data', None)
        if d is not None and hasattr(d, 'energy'): d.energy *= f
    return back, gain, want, k, g


def finish(S, cams=True):
    expose(S)
    K, f, w, d, h = S.K, S.f, S.w, S.d, S.h; [P.sprinkler(K, f, x, y, h - 0.01) for x in (-w * 0.45, w * 0.45) for y in (d * 0.25, d * 0.62)]; P.camera(K, f, w - 0.5, 0.6, h); P.camera(K, f, -w + 0.5, d - 2.2, h); x1, y1 = right_of(S, d - 2.0), d - 2.0; x1 is not None and K.put('extinguisher', x1 - 0.10, y1, 0.35, h=270, solid=False)
    if cams: K.cam('street', (0.2, -5.5, 1.62), (0, 2, 1.55), 20); K.cam('a', (0.3, 0.4, 1.62), (-0.2, d * 0.62, 1.30), 19); K.cam('b', (0.2, d - 2.4, 1.62), (0, 0.5, 1.3), 19); K.cam('c', (w * 0.35, d * 0.40, 1.6), (-w, d * 0.45, 1.3), 21); K.cam('e', (-w * 0.35, d * 0.40, 1.6), (w, d * 0.45, 1.3), 21)


# ----------------------------------------------------------------------------- the large stores
def escalator(S, x, y0, h=180, rise=5.4, wide=1.0, under=None):      # scenery: from its lower landing at x, y0 it climbs through an opening in the ceiling (hole). h: 180 away from the hall, 270 to the right, 90 to the left. under: what closes it below
    K, m = S.K, S.m; T = At(K, x, y0, h); t = math.tan(math.radians(30)); L = rise / t; n = int(rise / 0.21); steel = K.mat('steel_brushed'); a = wide / 2; tread = K.paint('#5c5e60', 0.5, 0.7); V, F = [], []
    for i in range(n): z, y = i * rise / n, 0.4 + i * L / n; k = len(V); V += [(-a, y, z), (a, y, z), (a, y, z + rise / n), (-a, y, z + rise / n), (a, y + L / n, z + rise / n), (-a, y + L / n, z + rise / n)]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4, k + 5)]
    T.mesh('steps', V, F, tread); T.box('plate', -a - 0.18, -0.8, 0, a + 0.18, 0.4, 0.012, steel, 0.002)
    for s in (-1, 1):
        x0, x1 = s * (a + 0.02), s * (a + 0.20); lo, hi = sorted((x0, x1)); P5 = [(0.0, 0.0), (0.0, 0.32), (0.5, 0.40), (0.4 + L, rise + 0.36), (0.4 + L, rise - 0.75), (1.75, 0.0)]; k = len(P5); T.mesh('skirt', [(lo, y, z) for y, z in P5] + [(hi, y, z) for y, z in P5], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [((i + 1) % k, i, i + k, (i + 1) % k + k) for i in range(k)], steel)
        xm = s * (a + 0.11); E = [(-0.35, 0.05), (-0.35, 0.86), (0.4, 1.02), (0.4 + L, rise + 1.0), (0.4 + L, rise + 0.36), (0.5, 0.40), (0.0, 0.32)]; T.mesh('glass', [(xm, y, z) for y, z in E], [tuple(range(len(E)))], two(K.glass('#dfeae6'))); T.pipe('hand', [(xm, 0.3, 0.42), (xm, -0.30, 0.44), (xm, -0.46, 0.66), (xm, -0.30, 0.92), (xm, 0.4, 1.05), (xm, 0.4 + L, rise + 1.03)], 0.032, K.paint('#17181a', 0.5), 6, res=2)
    e = 0.4 + L
    if under: [T.mesh('cheek', [(s * (a + 0.19), 1.75, 0), (s * (a + 0.19), e, 0), (s * (a + 0.19), e, rise - 0.75)], [(0, 1, 2)[::s]], under) for s in (-1, 1)]; T.mesh('end', [(-a - 0.19, e, 0), (a + 0.19, e, 0), (a + 0.19, e, rise - 0.75), (-a - 0.19, e, rise - 0.75)], [(3, 2, 1, 0)], under)
    else: T.mesh('under', [(-a - 0.2, 1.75, 0), (a + 0.2, 1.75, 0), (a + 0.2, e, rise - 0.75), (-a - 0.2, e, rise - 0.75)], [(3, 2, 1, 0)], m['panel'])
    K.wall([T.xy(-a - 0.2, -0.35), T.xy(a + 0.2, -0.35), T.xy(a + 0.2, L), T.xy(-a - 0.2, L), T.xy(-a - 0.2, -0.35)]); return L


def lid_with(S, holes, mat=None):      # the ceiling with rectangles left out of it: [(x0, y0, x1, y1), ...]
    xs = [p[0] for p in S.O]; ys = [p[1] for p in S.O]; a, c = min(xs), max(xs); Y = sorted({min(ys), max(ys)} | {v for h in holes for v in (h[1], h[3])})
    for y0, y1 in zip(Y, Y[1:]):
        x = a
        for h in sorted(h for h in holes if h[1] < y1 - 1e-6 and h[3] > y0 + 1e-6): h[0] > x + 1e-6 and lid(S, x, y0, h[0], y1, mat=mat); x = max(x, h[2])
        c > x + 1e-6 and lid(S, x, y0, c, y1, mat=mat)


def hole(S, x0, y0, x1, y1, top=7.4, k=3300, lm=15000, others=()):      # the ceiling with an opening in it, a bright shaft over that: the floor above. others: what else is left out of the ceiling
    K, m, h = S.K, S.m, S.h; lid_with(S, [(x0, y0, x1, y1), *others])
    for i, (p, q) in enumerate((((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))): K.add('shaft%d' % i, [(*p, h), (*q, h), (*q, top), (*p, top)], [(3, 2, 1, 0)], m['wall'])
    K.add('sky', [(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], [(3, 2, 1, 0)], K.glow('#fff6e8', 2.4)); K.lamp('panel', (x0 + x1) / 2, (y0 + y1) / 2, top - 0.05, lm=lm, k=k, w=x1 - x0 - 0.2, d=y1 - y0 - 0.2)


def column(S, x, y, w=0.62, mat=None, band=None, high=None):
    K, T, m = S.K, S.T, S.m; a = w / 2; h = high or S.h; T.box('column', x - a, y - a, 0, x + a, y + a, h, mat or m['wall'], 0.01); slim(T, 'foot', x - a - 0.012, y - a - 0.012, 0, x + a + 0.012, y + a + 0.012, 0.12, band or m['panel']); K.block(round(x - a, 2), round(y - a, 2), round(x + a, 2), round(y + a, 2), h)


def carpet(S, x0, y0, x1, y1, mat, edge=None): S.K.add('carpet', [(x0, y0, 0.004), (x1, y0, 0.004), (x1, y1, 0.004), (x0, y1, 0.004)], [(0, 1, 2, 3)], mat); edge and [slim(S.T, 'edge', *q, edge) for q in ((x0 - 0.03, y0 - 0.03, 0, x1 + 0.03, y0, 0.006), (x0 - 0.03, y1, 0, x1 + 0.03, y1 + 0.03, 0.006), (x0 - 0.03, y0, 0, x0, y1, 0.006), (x1, y0, 0, x1 + 0.03, y1, 0.006))]


def disc(S, x, y, r, mat, z=0.004, n=36): S.K.add('disc', [(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), z) for i in range(n)], [tuple(range(n))], mat)      # a round carpet


def joints(S, w, d, mat, x0=None, y0=0.0, x1=None, y1=None, z=0.0008, q=0.0022):      # the joints of large tiles, w by d, over the whole floor or a piece of it: one mesh of thin lines
    x0, x1, y1 = -S.w if x0 is None else x0, S.w if x1 is None else x1, S.d if y1 is None else y1; V, F = [], []
    def line(a, b, c, e): k = len(V); V.extend(((a, b, z), (c, b, z), (c, e, z), (a, e, z))); F.append((k, k + 1, k + 2, k + 3))
    [line(x0 + i * w - q, y0, x0 + i * w + q, y1) for i in range(1, int((x1 - x0) / w) + 1) if x0 + i * w < x1]; [line(x0, y0 + i * d - q, x1, y0 + i * d + q) for i in range(1, int((y1 - y0) / d) + 1) if y0 + i * d < y1]; S.K.add('joints', V, F, mat)


def diamonds(S, x0, y0, x1, y1, step, mats, z=0.0012, size=1.0):      # tiles laid askew on a floor, corner to corner, in several stones by turns
    n, m = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step)); a, b = (x1 - x0) / n, (y1 - y0) / m; R = [([], []) for _ in mats]
    for i in range(2 * n + 1):
        for j in range(2 * m + 1):
            if (i + j) % 2: continue
            k = (i * 3 + j * 5 + (i * j) % 7) % (len(mats) + 1)
            if k == len(mats): continue      # (the floor itself)
            x, y = x0 + i * a / 2, y0 + j * b / 2; h, v = a / 2 * size, b / 2 * size; P4 = [(max(x0, min(x1, p)), max(y0, min(y1, q_)), z) for p, q_ in ((x, y - v), (x + h, y), (x, y + v), (x - h, y))]; V, F = R[k]
            if len({(round(p[0], 3), round(p[1], 3)) for p in P4}) > 2: V.extend(P4); F.append(tuple(range(len(V) - 4, len(V))))
    [S.K.add('diamonds', V, F, m_) for (V, F), m_ in zip(R, mats) if F]


def round_column(S, x, y, r=0.33, mat=None, foot=None): S.T.turn('column', [[r, 0.0], [r, S.h]], x, y, 0, mat or S.m['wall'], 24); S.T.turn('foot', [[r + 0.015, 0.0], [r + 0.015, 0.10], [r, 0.105]], x, y, 0, foot or S.m['panel'], 24); S.K.block(round(x - r, 2), round(y - r, 2), round(x + r, 2), round(y + r, 2), S.h)


def tub(S, x, y, h, cloth, wide=1.0, name='tub_chair'):      # an armchair (or a sofa, wide) in one curve, back and arms all of one height, upholstered in upright channels
    K = S.K; name = '%s_%d' % (name, round(wide * 10))
    def f(K):
        n = 40; e = (wide - 1.0) / 2; o, i = 0.50, 0.29; V, F = [], []
        for k in range(n + 1):
            t = math.radians(-138 + 276 * k / n) + math.pi / 2; c, s = math.cos(t), math.sin(t); sh = e if c > 0 else -e; w_ = 0.012 * abs(math.sin(k * math.pi / 1.0 * 0.5)); ro = o + w_
            for r_, z in ((ro - 0.02, 0.03), (ro, 0.10), (ro, 0.68), (ro - 0.05, 0.735), (i + 0.05, 0.735), (i, 0.68), (i, 0.36)): V.append((c * r_ + sh * min(1, abs(c) * 2), s * r_ * 0.94, z))
        m = 7; [F.append((k * m + j, (k + 1) * m + j, (k + 1) * m + j + 1, k * m + j + 1)) for k in range(n) for j in range(m - 1)]; F += [tuple(range(m)), tuple(n * m + j for j in range(m))[::-1]]; K.add('tub', V, F, cloth, smooth=True)
        a = 0.31 + e; K.add('seat', [(-a, -0.42, 0.10), (a, -0.42, 0.10), (a, 0.28, 0.10), (-a, 0.28, 0.10), (-a, -0.42, 0.40), (a, -0.42, 0.40), (a, 0.28, 0.42), (-a, 0.28, 0.42)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (2, 3, 7, 6)], cloth)
    if 'prop:' + name not in K.kept: K.own(name, f, solid=[[-0.5 - (wide - 1) / 2, -0.47, 0.5 + (wide - 1) / 2, 0.47, 0.73]])
    K.put(name, x, y, 0, h); A = At(K, x, y, h); n = max(1, round(wide / 0.7) - (wide > 1)); [K.mark('seat', *A.xy((q - (n - 1) / 2) * 0.7, -0.05), 0.42, h, sort='sofa' if wide > 1.3 else 'chair', at=A.xy((q - (n - 1) / 2) * 0.7, -0.85), role='shoes') for q in range(n)]


def lit_panels(S, xs, ys, lm=3300, k=4000, size=0.58, mat=None):      # square panels of light in the ceiling
    lit = mat or S.K.glow('#fffdf6', 3.4); a = size / 2; V, F = [], []
    for x in xs:
        for y in ys: n = len(V); V += [(x - a, y - a, S.h - 0.012), (x + a, y - a, S.h - 0.012), (x + a, y + a, S.h - 0.012), (x - a, y + a, S.h - 0.012)]; F.append((n + 3, n + 2, n + 1, n)); S.K.lamp('panel', x, y, S.h - 0.03, lm=lm, k=k, w=size - 0.02, d=size - 0.02)
    S.K.add('panels', V, F, lit)
