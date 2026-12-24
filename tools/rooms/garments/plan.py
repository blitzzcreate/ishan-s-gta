# A store out of a few lines: true in size and shape (the plan of the mall), its walls, ceiling, floor, colors and furniture as a photograph shows them. mall.py has the lines for each; every store has a file of its own in rooms/ all the same, for that is how a room is found.
#   make(id, deep, ...) -> ROOM, LOOKS, build
#     left, right, back      what runs along a wall: [(manner, bays, how much of the wall it takes, more), ...]. Manners: frames niches rods hanging arches panels cubby glow slat pipes shelves ledges bare. bays: as Run.fill reads them, repeated until the wall is full; for shelves, ledges and cubby: 'shoes' 'bags' or 'fold'
#     rear                   what the back wall has, from left to right: 'c3' three fitting rooms, 'd' the till with the name over it, 'w' the manner of `back`
#     mid                    what stands in the middle, row by row from the front, '/' between rows, repeated as far as there is room: t table, T turned, l low table, o round one, b plinth, v low plinth, g shelves, i bin, r rail, h turned, f four arms, q ring, d a mannequin, D three on a stage, p plant, s bench, c chairs on a rug, - nothing.
#                            After it ':lot' and ':of' (t:knit, l:shoes:shoes, o:bags:bags)
#     ceil                   (manner, lumens for a square meter, kelvin): cans open bands tray laths beams
#     surfaces               'wood_oak#d2b48c~0.5' (a surface of the library, its color, how rough) or '#1c1c1e~0.45~0.6' (paint: rough, metal)
import math, json
from mathutils import Vector
from garments import store as G
from parts import At
import parts as P


def surface(K, s, slot=None):
    a = s.split('#', 1); b = a[1].split('~'); k = [float(v) for v in b[1:]]
    if a[0] == 'concrete_floor': return G.ground(K, '#' + b[0], *(k or [0.6]), slot=slot)
    return K.mat(a[0], tint='#' + b[0], slot=slot, **({'rough': k[0]} if k else {})) if a[0] else K.paint('#' + b[0], *(k or [0.6]), slot=slot)


def hanging(R, id, bays, deep=0.40, z1=1.76):      # rails that hang from the ceiling on slender rods, the wall behind them bare
    m, h = R.m, R.S.h
    for i, ((a0, a1), q) in enumerate(zip(R.bays(len(bays)), bays)):
        a0, a1 = a0 + 0.10, a1 - 0.10
        if q[0] in 'mp-': R.fill(f'{id}{i}', q, a0, a1); continue
        if q[0] == 's':
            for z in (0.45, 0.86, 1.27, 1.68): R.slim('board', a0, 0.004, z - 0.03, a1, 0.40, z, m['wood'], 0); R.shelf(f'{id}{i}', a0, a1, 0.39, z + 0.001, 0.36, 0.36, lot=q[2:] or None)
            R.rack(f'{id}{i}', (a0 + a1) / 2, 0.46, 1.2, a1 - a0, 'shelf'); continue
        two_ = q.startswith('rr'); lot = q.split(':')[1] if ':' in q else None; zs = (2.02, 1.00) if two_ else (z1,); [R.slim('rod', a - 0.006, deep - 0.006, zs[-1], a + 0.006, deep + 0.006, h, m['metal']) for a in (a0, a1)]
        for z in zs: R.rail(f'{id}{i}', a0, a1, deep, z, 0.96 if two_ else z - 0.04, lot)
        R.rack(f'{id}{i}', (a0 + a1) / 2, deep + 0.26, 1.3, a1 - a0)
    R.block(0, R.L, 0.62, 1.9)


def arches(R, id, bays, deep=0.52, high=2.62, skin=None, back=None, k=3100):      # a thick wall with round-topped openings, each lit from within
    m = R.m; L = R.bays(len(bays)); h = R.S.h; skin = skin or m['wall']; A = R.A.at(0, -deep); P.wall(A, 'arches', 0, R.L, h, skin, holes=[(a0 + 0.09, a1 - 0.09, 0.0, high, 'arch') for a0, a1 in L], t=deep, jamb=back or m['wall2'], solid=False)
    [R.slim('cheek', a, 0, 0, a + 0.012, deep, h, skin) for a in (0, R.L - 0.012)]
    for i, ((a0, a1), q) in enumerate(zip(L, bays)): a0, a1 = a0 + 0.09, a1 - 0.09; R.A.face('back', a0, 0, a1, high, -0.004, back or m['wall2']); R.lamp((a0 + a1) / 2, deep - 0.10, high - 0.12, ((a0 + a1) / 2, 0.1, 1.0), lm=760, k=k, w=(a1 - a0) * 0.5, d=0.05); R.fill(f'{id}{i}', q, a0 + 0.02, a1 - 0.02, b=0.27, front=deep + 0.02, z0=0.02, tall=2.0 if q[0] in 'ry' else 1.98)
    R.block(0, R.L, deep, high)


def bare(R, id, bays, **k): pass
def shelves(R, id, bays, high=2.7, zs=(0.44, 0.86, 1.28, 1.70, 2.12), **k): of, _, lot = bays[0].partition(':'); R.S.shelves(R, id, zs, max(1, round(R.L / 1.3)), high=high, of=of, lot=lot or (of if of == 'shoes' else None), **k)
def ledges(R, id, bays, zs=(0.42, 0.80, 1.18, 1.56, 1.94, 2.32), **k): of, _, lot = bays[0].partition(':'); G.ledges(R, id, zs, of=of, lot=lot or (of if of == 'shoes' else None), **k)
def cubby(R, id, bays, **k): of, _, lot = bays[0].partition(':'); G.cubby(R, id, max(3, round(R.L / 0.42)), k.pop('rows', 7), of=of, lot=lot or None, **k)
MANNER = dict(frames=G.frames, niches=G.niches, rods=G.rods, panels=G.panels, glow=G.glow, slat=G.slatwall, pipes=G.pipes, hanging=hanging, arches=arches, shelves=shelves, ledges=ledges, cubby=cubby, bare=bare)
THICK = dict(rods=0.45, hanging=0.62, ledges=0.32, slat=0.40, shelves=0.36, bare=0.0)
OAK = 'wood_oak#d2b48c'


def make(id, deep, left=(), right=(), back=(), rear='c3 d', mid='', ceil=('cans', 330, 3300), h=None, way=3.0, at=0.0, x0=None, x1=None, gate=None, cut=False, seed=None, more=None, hall=70, desk='wood', deskw=3.0, cab=1.26, pitch=2.45, name=1.8, word='women', shelf_n=(), band=None, rear_h=None, first=None,
         wall='#f1ede5~0.86', wall2='#e6dfd2~0.86', top='#f3f1ec~0.9', floor='wood_floor#e6d3b6~0.5', wood=OAK, panel='#8d7b66~0.6', metal='#1d1e20~0.4~0.7', stone='#e4ddd0~0.6', cloth='linen#cdbfa6', skirt=None, seat='#e9e4da', ink='#2b2622', paper='#f3efe6', dolls=True, pics=None):
    ROOM = G.room(id, deep, h=h, seed=seed or sum(map(ord, id)), way=way, at=at, x0=x0, x1=x1, gate=gate, cut=cut); plain = lambda s: s if s[0] == '#' and '~' not in s else '#' + s.split('#')[1].split('~')[0]
    LOOKS = [dict(id='house', wood=surface_look(wood), metal=plain(metal), tile=plain(stone), seat=seat, cloth=plain(cloth), stock=word, nameInk=ink, nameBack=paper, **(pics or {}))]

    def build(K):
        Q = G.OF[id]; S = G.Shop(K, wall=surface(K, wall, 'wall'), wall2=surface(K, wall2, 'wall2'), ceil=surface(K, top, 'ceiling'), floor=surface(K, floor, 'floor'), wood=surface(K, wood, 'wood'), panel=surface(K, panel, 'panel'), metal=surface(K, metal, 'metal'), stone=surface(K, stone, 'tile'), cloth=surface(K, cloth, 'cloth'), skirt=surface(K, skirt or wall)); S.shell(Q, hall=hall); O = S.O; n = len(O); D_ = S.d; H = S.h; m = S.m
        tok = rear.split(); has = any(t[0] in 'cd' for t in tok); xs = [p[0] for p in O]; shut = Q['closed'] if not Q['plain'] else [1, 2, 3]; sides = [(i, O[(i + 1) % n], O[i]) for i in shut]      # (each side with its left end first, as one stands before it)
        rr = max(sides, key=lambda s: (min(s[1][1], s[2][1]) > D_ - 0.6) * abs(s[1][0] - s[2][0])); xl, xr = min(rr[1][0], rr[2][0]), max(rr[1][0], rr[2][0]); yr = rr[1][1]; zone = 2.75 if has else 0.7; seq = {'left': 0, 'right': 0, 'back': 0}; walls = {'left': left, 'right': right or left, 'back': back or left}; LET = dict(left='L', right='R', back='B')
        def along(R, which, u0, u1):      # fills a stretch with the manners of that wall
            L_ = walls[which]; w = sum(q[2] if len(q) > 2 else 1.0 for q in L_) or 1; u = u0
            for q in L_:
                e = u + (u1 - u0) * (q[2] if len(q) > 2 else 1.0) / w; kw = dict(q[3]) if len(q) > 3 else {}; kw = {k: (m[v] if isinstance(v, str) and v in m else v) for k, v in kw.items()}
                if e - u > 0.9:
                    k = G.Run(S, R.A.at(u, 0), e - u); b = q[1].split(); c = max(1, round((e - u) / 1.25)); MANNER[q[0]](k, LET[which] + 'abcdefgh'[seq[which] % 8], [b[(j + seq[which]) % len(b)] for j in range(c)] if q[0] not in ('shelves', 'ledges', 'cubby') else b, **kw); seq[which] += 1
                u = e + 0.06
        for i, a, b in sides:
            L_ = math.dist(a, b); u = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
            if i == rr[0] or L_ < 1.6: continue
            which = 'left' if u[1] > 0.35 else 'right' if u[1] < -0.35 else 'back'; t0, t1 = 0.05, L_ - 0.05
            if which == 'left': t0 = max(t0, (1.35 - a[1]) / u[1] if a[1] < 1.35 else 0.05); t1 = min(t1, (yr - zone - a[1]) / u[1] if b[1] > yr - zone else t1)
            elif which == 'right': t0 = max(t0, (a[1] - (yr - zone)) / -u[1] if a[1] > yr - zone else 0.05); t1 = min(t1, (a[1] - 1.35) / -u[1] if b[1] < 1.35 else t1)
            elif a[1] < 1.3: continue
            if t1 - t0 > 1.0: along(S.run(a[0], a[1], b[0], b[1]), which, t0, t1)
        # the back wall, from left to right
        free = xr - xl - sum(cab * int(t[1:] or 2) for t in tok if t[0] == 'c') - sum(min(deskw + 0.8, (xr - xl) * 0.6) for t in tok if t[0] == 'd'); nw = sum(t[0] == 'w' for t in tok); x = xl; spare = 0 if nw else free / max(1, sum(t[0] == 'd' for t in tok)) if any(t[0] == 'd' for t in tok) else 0
        for t in tok:
            if t[0] == 'c': c = int(t[1:] or 2); w_ = cab * c + (free / sum(q[0] == 'c' for q in tok) if not nw and not any(q[0] == 'd' for q in tok) else 0); y0 = G.cabins(S, x, x + w_, c, deep=1.7, wall=m['wall'], head=m['panel'], k=ceil[2], y1=yr, top=rear_h or 2.45); [K.wall([(q, y0), (q, yr)]) for q in (x, x + w_) if xl + 0.1 < q < xr - 0.1]; x += w_
            elif t[0] == 'd': w_ = min(deskw + 0.8, (xr - xl) * 0.6) + spare; e = max(0.35, (w_ - deskw) / 2); G.desk(S, x + e, x + w_ - e, yr - 2.05, style=desk, back=yr, name=min(name, w_ - 0.6), z=min(2.75, H - 0.5), shelves=shelf_n); x += w_
            elif t[0] == 'w': w_ = free / nw; along(S.run(xl, yr, xr, yr), 'back', x - xl + 0.1, x - xl + w_ - 0.1); x += w_
        # the middle
        lw = max(THICK.get(q[0], 0.5) for q in left) if left else 0; rw = max(THICK.get(q[0], 0.5) for q in (right or left)) if (right or left) else 0; ends = {}; lots = {}
        def span(y):      # how far the free floor goes to both sides at that depth
            c = sorted(ax + (bx - ax) * (y - ay) / (by - ay) for (ax, ay), (bx, by) in ((O[i], O[(i + 1) % n]) for i in range(n)) if (ay > y) != (by > y)); return max(zip(c[::2], c[1::2]), key=lambda q: q[1] - q[0]) if len(c) > 1 else (xl, xr)
        # straight ahead of the door stands one thing, close behind the show windows: it is what one sees from the hall. first: 'table:lot:of' 'stage' (two or three mannequins) 'one' (a single one, lit) 'round', '' for nothing, or a function
        fa, fb = K.front['door']; fx = min(max((fa + fb) / 2, xl + 2.3), xr - 2.3); F = first if first is not None else ('table', 'stage', 'table', 'one')[sum(map(ord, id)) % 4]; half = 0.0; fy = 2.35
        if callable(F): half = F(S, K, fx, fy) or 1.2
        elif F:
            k, lot, of = (F.split(':') + ['', ''])[:3]; half = dict(table=1.2, stage=1.1, one=0.7, round=0.75).get(k, 1.0); wide_ = min(2.4, max(1.5, (xr - xl) - 5.2)); half = wide_ / 2 if k == 'table' else half
            if k == 'table': G.big_table(S, 'A0', fx, fy, wide=wide_, lot=lot or None, of=of or 'fold', baskets=(2 if wide_ > 1.9 else 1) if len(id) % 3 == 0 and word != 'sport' else 0)
            elif k == 'stage': G.stage(S, 'A', fx, fy, ((-0.62, 0.05, 172), (0.05, 0.24, 180), (0.66, 0.02, 190))[: 3 if xr - xl > 8.5 else 2], wide=2.1, deep=1.1, mat=m['stone'])
            elif k == 'one': G.stage(S, 'A', fx, fy, ((0, 0, 180),))
            elif k == 'round': G.table(S, 'A0', fx, fy, 0, 'round', of=of or 'fold', lot=lot or None)
        rows = [r.split() for r in mid.split('/') if r.strip()]; y, j, c = 2.45, 0, {}; last = max(yr - (4.6 if has else 2.2), 2.96 if yr > 6.4 else 0)
        while rows and y <= last + 0.01:
            a, b = span(y); a, b = a + lw + 1.75, b - rw - 1.75; T = rows[j % len(rows)]
            if b - a < 0.4: a = b = (a + b) / 2
            elif (b - a) / max(1, len(T) - 1) > 3.7: k_ = round((b - a) / 3.1) + 1; T = [T[(i + j) % len(T)] if i >= len(T) else T[i] for i in range(k_)]      # (a wide store has more of the same)
            used = []
            for i, t in enumerate(T):
                k, lot, of = (t.split(':') + ['', ''])[:3]; X = (a + b) / 2 if len(T) == 1 else a + (b - a) * i / (len(T) - 1); Y = y + (0.18 if (i + j) % 2 else -0.05)
                if half and Y < fy + 1.5 and abs(X - fx) < half + 1.55:      # (beside what stands before the door, or not at all)
                    X = fx + math.copysign(half + 1.6, X - fx or (1 if i % 2 else -1))
                    if not a - 0.75 < X < b + 0.75: continue
                if any(abs(X - q) < 1.7 for q in used) or gate and math.dist((X, Y), G.inside(K.front, 1.4)) < 2.0: continue      # (nothing stands in the way in)
                used.append(X); c[k.lower()] = c.get(k.lower(), -1) + 1; num = c[k.lower()]; q = dict(lot=lot or None)
                if k in 'tToblvgi': G.table(S, 'Mt%d' % (sum(c.get(z, -1) + 1 for z in 'toblvgi') - 1), X, Y, 90 if k == 'T' else 0, dict(t='table', T='table', o='round', b='block', l='low', v='block_low', g='gondola', i='bin')[k], of=of or ('shoes' if lot == 'shoes' else 'bags' if lot == 'bags' else 'fold'), **q)
                elif k in 'rh': G.rail(S, 'Mr%d' % (c.get('r', -1) + c.get('h', -1) + 1), X, Y, 90 if k == 'r' else 0, **q)
                elif k == 'f': G.four(S, 'Mf%d' % num, X, Y, 45 * (num % 2), **q)
                elif k == 'q': G.ring(S, 'Mo%d' % num, X, Y, **q)
                elif k == 'd': G.dolls(S, 'D%d' % sum(z['sort'] == 'mannequin' for z in K.marks if z['kind'] == 'rack'), [(X, Y, 0.02, 180 + 12 * (1 if X < 0 else -1))])
                elif k == 'D': G.dolls(S, 'E%d' % num, [(X - 0.72, Y - 0.05, 0.14, 172), (X, Y + 0.12, 0.14, 180), (X + 0.72, Y - 0.05, 0.14, 190)], dais=(X - 1.15, Y - 0.45, X + 1.15, Y + 0.5, 0.14))
                elif k == 'p': pot(S, X, Y, ('plant_ficus', 'plant_olive', 'plant_strelitzia', 'plant_rubber')[(num + len(id)) % 4])
                elif k == 's': G.seats(S, X, Y, 180 if num % 2 else 0)
                elif k == 'c': K.put(('rug_wool', 'rug_plain', 'rug_gray')[len(id) % 3], X, Y, 0.002, 0, solid=False); [(K.put(chair, X + s * 0.85, Y, 0, 90 if s < 0 else 270), K.mark('seat', X + s * 0.85, Y, 0.43, 90 if s < 0 else 270, sort='chair', at=[round(X + s * 0.85, 2), round(Y - 0.72, 2)], role='shoes')) for s in (-1, 1) for chair in [('armchair', 'chair_lounge', 'armchair_leather')[len(id) % 3]]]
            y += pitch; j += 1
        # the ceiling and its light
        kind, lux, tone = ceil[:3]; area = abs(sum(O[i][0] * O[(i + 1) % n][1] - O[(i + 1) % n][0] * O[i][1] for i in range(n))) / 2; ins = lambda x, y: span(y)[0] + 0.5 < x < span(y)[1] - 0.5; x_0, x_1 = min(xs), max(xs); nx, ny = max(3, round((x_1 - x_0) / 2.3)), max(3, round(D_ / 2.35)); grid = [(x_0 + (x_1 - x_0) * (i + 0.5) / nx, D_ * (k + 0.42) / ny) for i in range(nx) for k in range(ny)]; grid = [q for q in grid if ins(*q)]
        def wash(x, y): a, b = span(y); return (a + 0.3, y, 1.15) if x - a < 1.7 else (b - 0.3, y, 1.15) if b - x < 1.7 else (x, y, 0)
        if kind == 'open': G.ceil_open(S, duct=ceil[3] if len(ceil) > 3 else 0.2, side=1 if len(id) % 2 else -1)
        else: G.lid(S)
        lm = lux * area / max(1, len(grid))
        if kind in ('cans', 'beams', 'laths', 'tray'): [G.can(S, x, y, H, wash(x, y), lm=lm, k=tone, deg=46) for x, y in grid]      # (narrow enough for the goods to stand in pools of light, with shade between them)
        if kind == 'beams': G.beams(S, [1.4 + 2.6 * i for i in range(int(D_ / 2.6))], high=0.22, wide=0.16)
        if kind == 'laths': G.laths(S, x_0 + 1.2, x_1 - 1.2, 1.2, yr - 2.4, H - 0.32, every=0.20, across=len(id) % 2 == 0)
        if kind == 'open' or kind == 'tracks':
            cols = [span(D_ * 0.4)[0] + (span(D_ * 0.4)[1] - span(D_ * 0.4)[0]) * u for u in ((0.24, 0.76) if S.w < 5.5 else (0.14, 0.38, 0.62, 0.86) if S.w < 10 else (0.10, 0.26, 0.42, 0.58, 0.74, 0.90))]; seg = max(1, round((yr - 1.6) / 5.4)); lg = (yr - 1.8) / seg; cnt = 5; lm = lux * area / (len(cols) * seg * cnt)
            for x in cols:
                for s_ in range(seg):
                    y0 = 1.0 + s_ * lg
                    if ins(x, y0) and ins(x, y0 + lg - 0.4): G.track(S, (x, y0), (x, y0 + lg - 0.4), [(wash(x, y0 + (lg - 0.4) * (i + 0.5) / cnt) if (i % 5 < 3 and wash(x, y0)[2] > 1) else (x + (0.5 if i % 2 else -0.5), y0 + (lg - 0.4) * (i + 0.5) / cnt, 0.4)) for i in range(cnt)], lm=lm, k=tone, deg=36)
        if kind == 'bands': bn = ceil[3] if len(ceil) > 3 else 3; [G.band(S, x_0 + (x_1 - x_0) * (i + 0.5) / bn, 1.0, x_0 + (x_1 - x_0) * (i + 0.5) / bn, yr - 2.4, H, lux * area * 0.6 / bn, k=tone, drop=ceil[4] if len(ceil) > 4 else 0) for i in range(bn)]; [G.can(S, x, y, H, wash(x, y), lm=lm * 0.62, k=tone) for x, y in grid if wash(x, y)[2] > 1]
        if more: more(S, K)
        G.paths(S, looks=[(span(D_ * u)[s] + (1.5 if s == 0 else -1.5), D_ * u, 270 if s == 0 else 90) for s, u in ((0, 0.3), (1, 0.42), (0, 0.55)) if D_ * u < last]); G.finish(S)
    return ROOM, LOOKS, build


def surface_look(s): a = s.split('#', 1); t = '#' + a[1].split('~')[0]; return dict(lib=a[0], size=1.0, tint=t) if a[0] else t


def pot(S, x, y, plant='plant_ficus', s=1.0, clay=None, r=0.24, high=0.38): G.tree(S, x, y, plant, s, clay or S.m['stone'], r, high)
