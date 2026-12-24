# What the jewelers and opticians of the mall are built of (rooms/m_*.py): glass cases one stands or sits before, walls of shelves with rows of glasses, framed niches, plinths, lit pictures, small lamps. The true outline of each store comes from stores.py (store, shell).
# A thing stands at a place of its own (At of parts.py): a to the right as one stands before it, b away from one into it, c up. What lies in the cases are the small props of props/shows.py; what one can take in hand has a Rack (stores.py, 87_wares.js).
# There is no daylight in there: whatever shines is a lamp. A long case has one long lamp, not a row of small ones: every lamp costs in the page.
import math, random, json
from mathutils import Vector, Matrix
import parts as P, stores as ST
from parts import At
TAU, D2R = math.pi * 2, math.pi / 180
GOLD, ROSE, SILVER = '#e6b860', '#dfa58c', '#d9dcdf'
# how wide and how deep each of the small props is, so that they can be laid side by side
WIDE = dict(show_rings=(0.178, 0.116), show_bands=(0.204, 0.116), show_ringline=(0.176, 0.052), show_cones=(0.120, 0.05), show_box=(0.058, 0.07), show_ring=(0.04, 0.034), show_ring_gem=(0.04, 0.034), show_ring_halo=(0.04, 0.034), show_bust=(0.20, 0.09), show_bust_tear=(0.20, 0.09), show_bust_layers=(0.20, 0.09), show_bust_stones=(0.20, 0.09), show_bust_pearls=(0.20, 0.09), show_bust_low=(0.128, 0.06), show_bangles=(0.21, 0.08), show_cuffs=(0.14, 0.08), show_bracelet=(0.086, 0.086),
    show_bangle=(0.086, 0.086), show_watches=(0.25, 0.08), show_watches_b=(0.25, 0.08), show_ears=(0.132, 0.07), show_hoops=(0.132, 0.07), show_charms=(0.19, 0.15), show_crystals=(0.18, 0.08), ware_ear_stud=(0.03, 0.02), ware_ear_gem=(0.03, 0.02), ware_ear_pearl=(0.03, 0.02), ware_ear_hoop=(0.03, 0.02), ware_ear_hoops=(0.03, 0.02), ware_ear_drop=(0.03, 0.02), ware_chain=(0.11, 0.12), ware_pendant=(0.11, 0.12), ware_watch_classic=(0.07, 0.07), ware_watch_diver=(0.07, 0.07), ware_watch_digital=(0.07, 0.07), ware_watch_smart=(0.07, 0.07))
TALL = {'show_bust': 0.26, 'show_bust_tear': 0.26, 'show_bust_layers': 0.26, 'show_bust_stones': 0.26, 'show_bust_pearls': 0.26, 'show_bust_low': 0.165, 'show_bangles': 0.135, 'show_cuffs': 0.135, 'show_ears': 0.125, 'show_hoops': 0.125}
FRAMES = ('frames_a', 'frames_b', 'frames_c', 'frames_d'); SUNS = ('frames_sun_a', 'frames_sun_b')
KIND = ('round', 'square', 'rect', 'aviator', 'cat', 'oval', 'big', 'half', 'sport'); DYE = ('#141416', '#4a2a16', '#9a6a3a', '#1f2a40', '#5e2230', '#d8d4cc', '#141416', '#4a2a16'); DYE_METAL = ('#c9a25a', '#b9bcc0', '#d0a08a', '#141416')      # (the colors they are sold in: 87_wares.js)
def hue(kind, i): return (DYE_METAL if kind in ('round', 'aviator') else DYE)[i % (4 if kind in ('round', 'aviator') else 8)]


# ----------------------------------------------------------------------------- the store
def begin(id, deep=None, h=3.4, seed=7, door=None, filled=1, sides=None, **more):      # -> ROOM for the kit, and its outline with the numbers of its open and closed sides. filled: what stands behind the glass is in this room, the store front adds nothing. sides: the glass there really is, [(end on the left as seen from inside, end on the right, up to), ...], where the plan has more of it than the store
    Q = ST.store(id, deep); f = dict(Q['front'], **(dict(door=door) if door else {}), **(dict(filled=1) if filled else {}), head=min(3.2, h - 0.05), **(dict(sides=[dict(a=[Q['front']['glass'][1], 0], b=[Q['front']['glass'][0], 0], z0=0, z1=3.2)] + [dict(a=list(a), b=list(b), z0=0, z1=z) for a, b, z in sides]) if sides is not None else {})); return dict(w=Q['w'], d=round(Q['d'], 3), h=h, seed=seed, front=f, panes=Q['panes'], outline=Q['P'], **more), Q


def side(K, Q, i, inset=0.0): p, q = Q['P'][(i + 1) % len(Q['P'])], Q['P'][i]; d = Vector((q[0] - p[0], q[1] - p[1])); A = At(K, p[0], p[1], 180 - math.degrees(math.atan2(d.y, d.x))); A.long = d.length; B = A.at(0, -inset); B.long = d.length; return B      # one of its walls as one stands before it in the room: a runs from its left end to its right one
def look(A): return A.deg(0)      # which way one looks who stands before it


def turned(Q, i, x0=None):      # the same store as one sees it who stands before another of its sides: that side lies along y = 0 then and begins at x0 (its middle at 0, if nothing is said). A store at a corner is easiest built along its long glass, though its door is in the cut corner: at the end settle() turns everything back
    a, b = (Vector(Q['P'][k % len(Q['P'])]) for k in (i, i + 1)); u = (b - a).normalized(); o = a - u * (-(b - a).length / 2 if x0 is None else x0); t = math.atan2(u.y, u.x); M = Matrix.Translation((o.x, o.y, 0)) @ Matrix.Rotation(t, 4, 'Z'); N = M.inverted(); return dict(Q, P=[[round(v.x, 3), round(v.y, 3)] for v in (N @ Vector((*p, 0)) for p in Q['P'])], back=(M, t / D2R))
def settle(K, Q):
    M, t = Q['back']; f = lambda x, y: [round(v, 3) for v in (M @ Vector((x, y, 0)))[:2]]
    for o in K.sc.objects: o.matrix_basis = M @ o.matrix_basis
    for l in K.lamps: l['at'] = list(M @ Vector(l['at'])); l['aim'] = tuple(M @ Vector(l['aim'])) if l['aim'] else None
    for k in K.marks:
        k['x'], k['y'] = f(k['x'], k['y']); k['h'] = round((k['h'] - t) % 360, 1)
        if 'pts' in k: k['pts'] = [f(*p) for p in k['pts']]
        if 'at' in k and isinstance(k['at'], (list, tuple)): k['at'] = f(*k['at'][:2]) + list(k['at'][2:])
        if 'holds' in k: k['holds'] = [[e[0], *f(e[1], e[2]), *e[3:]] for e in k['holds']]
    for q in K.solid:
        if 'wall' in q: q['wall'] = [f(*p) for p in q['wall']]
        else: q['x'], q['y'] = f(q['x'], q['y']); q['h'] = (q['h'] - t) % 360
    for c in K.cams.values(): c['at'], c['look'] = list(M @ Vector(c['at'])), list(M @ Vector(c['look']))


def checker(K, Q, s, m1, m2, turn=45.0, z=0.0, at=(0.0, 0.0), name='floor_tiles'):      # a floor of square tiles in two colors, their edges s long, turned by so many degrees, cut off where the room ends. One sheet, so that its light is one piece
    c, n = math.cos(turn * D2R), math.sin(turn * D2R); O = [Vector((p[0], p[1])) for p in Q['P']]; L = [((p[0] - at[0]) * c + (p[1] - at[1]) * n, -(p[0] - at[0]) * n + (p[1] - at[1]) * c) for p in Q['P']]; V, F, M, key = [], [], [], {}
    def cut(T):      # the part of a tile inside the outline: the outline is cut by the four sides of the tile, since it need not be convex but a tile is
        R = [Vector(p) for p in O]
        for i in range(4):
            a, b = T[i], T[(i + 1) % 4]; e = b - a; N, S = [], lambda p: e.x * (p.y - a.y) - e.y * (p.x - a.x)
            for j in range(len(R)):
                p, q = R[j - 1], R[j]; sp, sq = S(p), S(q)
                if (sp >= -1e-9) != (sq >= -1e-9): N.append(p + (q - p) * (sp / (sp - sq)))
                if sq >= -1e-9: N.append(q)
            R = N
            if len(R) < 3: return []
        return R
    def pt(p):
        k = (round(p.x, 4), round(p.y, 4))
        if k not in key: key[k] = len(V); V.append((k[0], k[1], z))
        return key[k]
    for i in range(math.floor(min(p[0] for p in L) / s), math.ceil(max(p[0] for p in L) / s)):
        for j in range(math.floor(min(p[1] for p in L) / s), math.ceil(max(p[1] for p in L) / s)):
            T = [Vector((at[0] + u * s * c - v * s * n, at[1] + u * s * n + v * s * c)) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; R = cut(T); f = []
            for p in R:
                k = pt(p)
                if k not in f: f.append(k)
            if len(f) > 2 and abs(sum(V[f[q - 1]][0] * V[f[q]][1] - V[f[q]][0] * V[f[q - 1]][1] for q in range(len(f)))) > 2e-5: F.append(tuple(f)); M.append((i + j) % 2)
    o = K.add(name, V, F, [m1, m2]); [setattr(f, 'material_index', M[k]) for k, f in enumerate(o.data.polygons)] if len(o.data.polygons) == len(M) else None; return o


def dye(K, lib, want, **over):      # a surface of the library in the color one wants to see. Where that is lighter than its picture, as light as the picture allows (fronts.dyed would give up the picture there)
    import fronts as S, kit, numpy as np
    if not (kit.LIB / 'mats' / lib / 'meta.json').exists(): return K.mat(lib, tint=want, **over)
    if lib not in S.MEANS: S.dyed(K, lib, '#000000')
    if lib not in S.MEANS: return K.mat(lib, tint=want, **over)
    t = np.array(kit.srgb(want)) / S.MEANS[lib]; t = t / max(1.0, float(t.max())); f = lambda x: 12.92 * x if x < 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055; return K.mat(lib, tint='#%02x%02x%02x' % tuple(int(255 * min(1, f(v)) + 0.5) for v in t), **over)


def mats(K, **c):      # the surfaces all of them need; a store gives its own by name
    m = dict(glass=K.glass('#eef7f4', 0.0), dark=K.paint('#141416', 0.55, name='dark'), black=K.paint('#19191b', 0.42, name='black'), white=K.paint('#f3f1ec', 0.45, name='white'), brass=K.paint('#c39a55', 0.26, 1.0, name='brass'), steel=K.paint('#bcbfc1', 0.27, 1.0, name='steel'), led=K.glow('#fff1dc', 5.0), shine=K.glow('#ffffff', 1.05), cloth=dye(K, 'plush', '#e8e2d7'), mirror=K.paint('#eef0f0', 0.02, 1.0, name='mirror'), lens=K.glow('#fff0dc', 9.0)); m.update(c); m.setdefault('trim', m['black']); m.setdefault('body', m['white']); m.setdefault('deck', m['cloth']); return m


# ----------------------------------------------------------------------------- light
def cans(K, pts, z, m, lm=900, k=3300, deg=62, soft=0.7, r=0.045, only=1):      # round lamps let into the ceiling: a ring and a bright glass. Only every `only`-th throws light of its own (as much as they all)
    ring = P.own(K, 'cs_can', lambda A: (A.turn('rim', [[r, 0.0], [r + 0.002, -0.006], [r + 0.013, -0.004], [r + 0.012, 0.0]], 0, 0, 0, m['white'], 16), A.turn('dome', [[0.0, -0.001], [r, -0.001]], 0, 0, 0, m['lens'], 14)))
    for i, (x, y) in enumerate(pts):
        K.put(ring, x, y, z, solid=False)
        if i % only == 0: K.lamp('spot', x, y, z - 0.02, lm=lm * only, k=k, deg=deg, soft=soft, r=0.05)
def heads(K, p, q, z, aims, m, lm=1300, k=3200, deg=36, top=None): P.track(K, p, q, z, aims, m.get('track', m['black']), m['lens'], lm, k, deg, top=top)
def globes(K, pts, z, top, m, r=0.15, lm=420, k=3000, cord=None, name='cs_globe'):      # white glass balls on thin cords
    g = K.glow('#fff4e4', 1.7); g = P.own(K, name, lambda A: (A.turn('dome', [[0.0, -r]] + [[r * math.sin(a), -r * math.cos(a)] for a in (math.pi * i / 9 for i in range(1, 9))] + [[0.0, r]], 0, 0, 0, g, 18), A.turn('cap', [[0.0, r + 0.016], [0.022, r + 0.014], [0.026, r - 0.004]][::-1], 0, 0, 0, cord or m['white'], 12)))
    for x, y in pts: K.put(g, x, y, z, solid=False); K.pipe('cord', [(x, y, z + r), (x, y, top)], 0.0022, cord or m['white'], 4, res=1); K.lamp('bulb', x, y, z, lm=lm, k=k, r=r * 0.9)


# ----------------------------------------------------------------------------- what lies in a case
def lay(A, names, a0, a1, b, c, tint=GOLD, gap=0.045, h=180.0, rnd=None, fit=None):      # small props side by side from a0 to a1, evenly spread; b: how far back their middle is. tint: one color or one for each. fit: how high they may be
    r = rnd or A.K.rnd; L = [n for n in names if fit is None or TALL.get(n, 0.1) < fit]; W = sum(WIDE.get(n, (0.15, 0.1))[0] for n in L); out = []
    while len(L) > 1 and W + gap * (len(L) - 1) > a1 - a0: W -= WIDE.get(L[-1], (0.15, 0.1))[0]; L = L[:-1]
    g = (a1 - a0 - W) / len(L); a = a0 + g / 2
    for i, n in enumerate(L): w = WIDE.get(n, (0.15, 0.1))[0]; A.put(n, a + w / 2, b + r.uniform(-0.008, 0.008), c, h + r.uniform(-4, 4), solid=False, tint=tint if isinstance(tint, str) else tint[i % len(tint)]); out.append(a + w / 2); a += w + g
    return out


def box_of_glass(A, a0, a1, c0, c1, deep, m, b=0.0, t=0.009, ends=(1, 1), back='panel', top=1, bars=True, led=1, lm=260, k=3500):      # the glass part of a case: sheets with thin metal along their edges, its bottom open (the deck is somebody else's). back: 'panel' (sliding doors, dark), 'glass', None
    G, M = m['glass'], m['trim']; A.quad('pane', [(a0, b, c0), (a1, b, c0), (a1, b, c1), (a0, b, c1)], G)
    if ends[0]: A.quad('pane', [(a0, b + deep, c0), (a0, b, c0), (a0, b, c1), (a0, b + deep, c1)], G)
    if ends[1]: A.quad('pane', [(a1, b, c0), (a1, b + deep, c0), (a1, b + deep, c1), (a1, b, c1)], G)
    if top: A.quad('pane', [(a0, b, c1), (a1, b, c1), (a1, b + deep, c1), (a0, b + deep, c1)], G)
    if back == 'panel': A.box('slide', a0 + t, b + deep - 0.012, c0, a1 - t, b + deep, c1 - t, m.get('slide', m['dark']), 0.001)
    if back == 'glass': A.quad('pane', [(a1, b + deep, c0), (a0, b + deep, c0), (a0, b + deep, c1), (a1, b + deep, c1)], G)
    if bars:
        [A.box('bar', x, y, c0, x + t, y + t, c1, M, 0.001) for x in (a0, a1 - t) for y in (b, b + deep - t)]; [A.box('bar', a0 + t, y, c1 - t, a1 - t, y + t, c1, M, 0.001, 0) for y in (b, b + deep - t)]; [A.box('bar', x, b + t, c1 - t, x + t, b + deep - t, c1, M, 0.001, 1) for x in (a0, a1 - t)]
    if led: A.box('led', a0 + 0.03, b + t, c1 - t - 0.008, a1 - 0.03, b + t + 0.008, c1 - t, m['led'], 0); L = a1 - a0; lm and A.lamp('panel', (a0 + a1) / 2, b + 0.03, c1 - 0.02, aim=((a0 + a1) / 2, b + deep * 0.62, c0), lm=lm * L, k=k, w=L - 0.08, d=0.014)      # (its long side lies along the case whichever way that stands: it looks down into it, not straight down)


def case(A, a0, a1, m, show=(), z=0.96, deep=0.55, glass=0.22, body='panel', tint=GOLD, toe=0.09, ends=(1, 1), legs=0.024, drawers=0, rows=1, lm=260, solid=True, foot=None, shoe=None, back='panel', led=1, k=3500):
    # a glass case along a, its front at b = 0. body: 'panel' (closed down to the floor), 'legs' (four thin ones and a frame), 'desk' (a thick top on stout legs, open below), 'none'. drawers: how many side by side in the body's front. shoe: a foot of stone, a little farther out than the body, instead of one that stands back. show: what lies in it, rows deep
    B, T, zb = m['body'], m['trim'], z - glass; L = a1 - a0; box_of_glass(A, a0, a1, zb, z, deep, m, ends=ends, lm=lm, back=back, led=led, k=k); A.box('deck', a0 + 0.004, 0.004, zb - 0.022, a1 - 0.004, deep - 0.004, zb, m['deck'], 0.002, 0)
    if body == 'panel':
        A.box('body', a0 + 0.004, 0.010, toe, a1 - 0.004, deep - 0.004, zb - 0.022, B, 0.003, 2 if L < 1.4 else 0); A.box('toe', a0 + 0.03, 0.05, 0, a1 - 0.03, deep - 0.03, toe, foot or m['dark'], 0) if not shoe else A.box('shoe', a0, -0.006, 0, a1, deep, toe, shoe, 0.004, 0)
        if drawers:
            w = L / drawers
            for i in range(1, drawers): A.box('gap', a0 + w * i - 0.0015, 0.0085, toe + 0.02, a0 + w * i + 0.0015, 0.011, zb - 0.04, m['dark'], 0)
            n = max(1, round((zb - toe - 0.04) / 0.22)); [A.box('gap', a0 + 0.01, 0.0085, toe + (zb - 0.022 - toe) * j / n - 0.0015, a1 - 0.01, 0.011, toe + (zb - 0.022 - toe) * j / n + 0.0015, m['dark'], 0) for j in range(1, n)]
            knob = P.own(A.K, 'cs_knob', lambda B: B.turn('knob', [[0.006, 0.0], [0.005, 0.008], [0.011, 0.014], [0.009, 0.019], [0.0, 0.020]], 0, 0, 0, m.get('pull', T), 10, 1)); [A.put(knob, a0 + w * (i + 0.5), 0.010, toe + (zb - 0.022 - toe) * (j + 0.62) / n, solid=False) for i in range(drawers) for j in range(n)]
    if body in ('legs', 'desk'):
        t = legs; [A.box('leg', x, y, 0, x + t, y + t, zb - 0.022, T if body == 'legs' else B, 0.002, 2) for x in (a0, a1 - t) for y in (0, deep - t)]
        if body == 'legs': [A.box('rail', a0 + t, y, 0.0, a1 - t, y + t, t, T, 0.001, 0) for y in (0, deep - t)]; [A.box('rail', x, t, 0.0, x + t, deep - t, t, T, 0.001, 1) for x in (a0, a1 - t)]; A.box('tray', a0, 0, zb - 0.07, a1, deep, zb - 0.022, T, 0.002, 0)
        else: A.box('apron', a0 + t, 0.02, zb - 0.12, a1 - t, deep - 0.02, zb - 0.022, B, 0.002, 0)
    if show:
        n = max(1, rows)
        for q in range(n): lay(A, show[q % len(show)] if isinstance(show[0], (list, tuple)) else show, a0 + 0.05, a1 - 0.05, 0.075 + (deep - 0.17) * ((q + 0.5) / n if n > 1 else 0.42), zb + 0.001, tint, fit=glass)
    if solid: A.block(a0, 0, a1, deep, z)
    return zb


def cube(A, a, b, w, d, c0, c1, m, top=True, lm=0):      # a glass cube over something, all four sides clear: its middle at a, b
    B = A.at(a, b); box_of_glass(B, -w / 2, w / 2, c0, c1, d, m, b=-d / 2, back='glass', top=top, led=1 if lm else 0, lm=lm)


def goods(A, id, a0, a1, b, c, L, sort='case', stand=0.42, h=180.0, name=None, wide=None, gap=0.02):      # what one can take in hand, side by side from a0 to a1 at depth b on height c. L: [(prop, what it is called or None, its price or None, its color or None), ...]; things of the wardrobe have neither name nor price
    n = len(L); w = (a1 - a0) / n; x, y = A.xy((a0 + a1) / 2, -stand); H = []
    for i, (q, what, price, dye) in enumerate(L):
        a = a0 + w * (i + 0.5); v = A.p(a, b, c); A.put(q, a, b, c, h, solid=False, id='%s_%d_0' % (id, i), **(dict(tint=dye) if dye else {})); k = q[5:] if q.startswith('ware_') else q; e = [k, round(v.x, 3), round(v.y, 3), round(v.z, 3), dye]; H.append(e + [what, price] if what else e)
    A.K.mark('rack', x, y, c, look(A), id=id, sort=sort, w=round(wide or a1 - a0, 2), holds=H)


RINGS = [('show_ring', 'Plain gold band', 640, GOLD), ('show_ring_gem', 'Solitaire ring, half a carat', 2950, SILVER), ('show_ring_halo', 'Halo ring', 3400, SILVER), ('show_bracelet', 'Fine tennis bracelet', 2100, SILVER), ('show_bangle', 'Gold bangle', 1250, GOLD)]
def ears(*k, c=GOLD): return [('ware_ear_' + q, None, None, c) for q in k]
def clocks(*k, c='#d9dcdf'): return [('ware_watch_' + q, None, None, c) for q in k]
def specs(r, n, sun=False, only=KIND): only = [k for k in only if sun or k != 'sport'] or ['rect']; return [('ware_%s_%s' % ('sun' if sun else 'glasses', k), None, None, hue(k, r * 3 + i)) for i, k in enumerate(only[(r + i * 2) % len(only)] for i in range(n))]


POOL = [('ware_ear_gem', None, None, SILVER), ('show_ring_gem', 'Solitaire ring', 2950, SILVER), ('ware_chain', None, None, GOLD), ('show_bracelet', 'Tennis bracelet', 2100, SILVER), ('ware_ear_pearl', None, None, GOLD), ('show_ring', 'Plain gold band', 640, GOLD), ('ware_ear_hoop', None, None, GOLD), ('show_bangle', 'Gold bangle', 1250, GOLD), ('show_ring_halo', 'Halo ring', 3400, SILVER), ('ware_ear_drop', None, None, SILVER), ('ware_watch_classic', None, None, None), ('ware_ear_stud', None, None, GOLD)]
def trinkets(i, n=5, price=1.0, tint=None, pool=POOL): return [(q, w, v and max(9, int(round(v * price, -1)) if v * price >= 100 else int(round(v * price))), tint or c) for q, w, v, c in (pool[(i * 5 + j) % len(pool)] for j in range(n))]


BACK = [['show_bust', 'show_bangles', 'show_bust_stones', 'show_ears'], ['show_rings', 'show_cones', 'show_bands', 'show_box'], ['show_bust_tear', 'show_hoops', 'show_bust_pearls', 'show_cuffs'], ['show_watches', 'show_cones', 'show_watches_b', 'show_box'], ['show_bust_layers', 'show_ears', 'show_bust_low', 'show_bangles'], ['show_ringline', 'show_bands', 'show_rings', 'show_cones']]
LOW = [['show_rings', 'show_ringline', 'show_bands', 'show_cones'], ['show_box', 'show_rings', 'show_bracelet', 'show_ringline', 'show_bangle'], ['show_bangles', 'show_ears', 'show_cuffs', 'show_hoops'], ['show_watches', 'show_ringline', 'show_watches_b'], ['show_bust_low', 'show_rings', 'show_bust_low', 'show_cones'], ['show_charms', 'show_bracelet', 'show_charms', 'show_bangle']]
def full(names, room, gap=0.085):      # these things over and over, until a case that wide is as full as a jeweler has it
    L, W = [], 0.0
    for i in range(24):
        w = WIDE.get(names[i % len(names)], (0.15, 0.1))[0]
        if W + w + gap * (len(L) + 1) > room: break
        L.append(names[i % len(names)]); W += w
    return L or names
def run(A, a0, a1, m, id=None, long=1.7, first=0, price=1.0, tint=GOLD, clerk_at=None, every=1, pool=POOL, sets=None, dye=None, **k):      # cases end to end from a0 to a1, each some 1.7 m long; in every one lies something at the back, and before it what one can ask to see. clerk_at: how far behind the front the one stands who serves there
    n = max(1, round((a1 - a0) / long)); w = (a1 - a0) / n; g = k.get('glass', 0.22); sets = sets or (BACK if g > 0.27 else LOW)
    for i in range(n):
        u, v = a0 + w * i, a0 + w * (i + 1); B = A.at(0, 0); real = id and i % every == 0; zb = case(A, u, v, m, None, ends=(i == 0, i == n - 1), **k); d = k.get('deep', 0.55); S = [n for n in [*sets[(first + i) % len(sets)], *sets[(first + i + 2) % len(sets)]] if TALL.get(n, 0.1) < g]; lay(A, full(S or sets[0], v - u - 0.1), u + 0.05, v - 0.05, d * (0.60 if real else 0.45), zb + 0.001, tint)
        if real: goods(A, '%s%d' % (id, i), u + 0.10, v - 0.10, d * 0.24, zb + 0.001, trinkets(first + i, 5 if w > 1.3 else 3, price, dye, pool))
    if clerk_at: K = A.K; [clerk(K, *A.xy(a0 + (a1 - a0) * t, clerk_at), A.deg(180), k.get('z', 0.96)) for t in ((0.3, 0.75) if a1 - a0 > 4.5 else (0.5,))]


# ----------------------------------------------------------------------------- walls
def rows_of(A, a0, a1, zs, m, deep=0.11, b=0.0, kinds=FRAMES, first=0, t=0.010, real=None, id=None, sun=False, lip=0.0, led=0, only=KIND):      # thin shelves one over the other with rows of glasses on them, 1.1 m of props to a row. real: which of the rows (by number) one can take in hand
    n = max(1, int((a1 - a0 + 0.04) / 1.105)); w = (a1 - a0) / n
    for j, z in enumerate(zs):
        A.box('shelf', a0, b - deep, z - t, a1, b, z, m.get('shelf', m['white']), 0.001, 0)
        if led: A.box('led', a0 + 0.02, b - deep + 0.006, z - t - 0.004, a1 - 0.02, b - deep + 0.014, z - t, m['led'], 0)
        for i in range(n):
            if real is not None and j == real: goods(A, '%s%d' % (id, i), a0 + w * i + 0.03, a0 + w * (i + 1) - 0.03, b - deep * 0.72, z + 0.0005, specs(first + i * 3 + j, max(3, min(7, int(w / 0.158))), sun, only), sort='shelf', stand=deep + 0.16)
            elif w > 1.03: A.put(kinds[(first + i + j * 3) % len(kinds)], a0 + w * (i + 0.5), b - deep * 0.72, z + 0.0005, solid=False)
            elif w > 0.61: A.put(('frames_half_sun' if sun else ('frames_half', 'frames_half_b')[(first + j) % 2]), a0 + w * (i + 0.5), b - deep * 0.72, z + 0.0005, solid=False)
            else: [A.put(k, a0 + (a1 - a0) * (q + 0.5) / max(1, int(w / 0.165)), b - deep * 0.72, z + 0.0005, solid=False, tint=t) for q, (k, _, _, t) in enumerate(specs(first + j, max(1, int(w / 0.165)), sun, only))]


def lit_field(A, a0, a1, z0, z1, m, rows=9, id=None, first=0, sun=False, b=0.0, deep=0.11, edge=None, lm=420, k=4200, real=None, only=KIND, kinds=None, led=0):      # a field of the wall that shines, with thin shelves full of glasses before it. Its light into the room is one broad lamp
    A.face('light', a0, z0, a1, z1, b - 0.012, m['shine']); zs = [z0 + (z1 - z0) * (i + 0.14) / rows for i in range(rows)]; rows_of(A, a0 + 0.01, a1 - 0.01, zs, m, deep, b - 0.013, kinds or (SUNS if sun else FRAMES), first, real=(rows // 2 if real is None else real) if id else None, id=id, sun=sun, only=only, led=led)
    if edge: t = 0.022; [A.box('edge', *q, edge, 0.002) for q in ((a0 - t, b - deep - 0.03, z0 - t, a0, b, z1 + t), (a1, b - deep - 0.03, z0 - t, a1 + t, b, z1 + t), (a0, b - deep - 0.03, z0 - t, a1, b, z0), (a0, b - deep - 0.03, z1, a1, b, z1 + t))]
    lm and A.lamp('panel', (a0 + a1) / 2, b - deep - 0.10, (z0 + z1) / 2, aim=((a0 + a1) / 2, b - 2.6, (z0 + z1) / 2 - 0.5), lm=lm * (a1 - a0), k=k, w=a1 - a0 - 0.1, d=z1 - z0 - 0.2)


CARDS = ('cards_studs', 'cards_hoops', 'cards_drops', 'cards_chains')
def card_rows(A, a0, a1, zs, m, b=0.0, first=0, tints=(GOLD, SILVER, ROSE), kinds=CARDS, skip=(), rail=True):      # rows of cards with earrings and chains on thin rails, one over the other: zs are the heights of their upper edges. Below the knees and above one's head hang flat ones
    n = max(1, round((a1 - a0) / 0.60)); w = (a1 - a0) / n
    for j, z in enumerate(zs):
        if rail: A.box('rail', a0, b - 0.018, z - 0.006, a1, b - 0.006, z + 0.006, m['trim'], 0.001, 0)
        for i in range(n):
            if (i, j) not in skip: A.put(('cards_far_a', 'cards_far_b', 'cards_far_c')[(first + i + j) % 3] if z < 1.0 or z > 1.8 else kinds[(first + i + j // 2) % len(kinds)], a0 + w * (i + 0.5), b - 0.012, z, solid=False, tint=tints[(first + i * 2 + j) % len(tints)])
def tower(K, x, y, h, m, body, z1=1.72, w=0.64, rows=8, first=0, tints=(GOLD, SILVER, ROSE), head=None, id=None, pool=None, kinds=CARDS, foot=None):      # a post with cards on its four sides that one walks round, a head on top
    A = At(K, x, y, h); A.box('core', -w / 2 + 0.03, -w / 2 + 0.03, 0.10, w / 2 - 0.03, w / 2 - 0.03, z1, body, 0.004, 2); A.box('foot', -w / 2, -w / 2, 0.03, w / 2, w / 2, 0.12, foot or body, 0.006, 0); A.box('lid', -w / 2, -w / 2, z1 - 0.02, w / 2, w / 2, z1, body, 0.004, 0); zs = [0.36 + (z1 - 0.44) * i / (rows - 1) for i in range(rows)]
    for q in range(4): B = A.at(0, 0, (180, 90, 0, 270)[q]); card_rows(B, -w / 2 + 0.02, w / 2 - 0.02, zs, m, -w / 2 + 0.028, first + q * 2, tints, kinds)
    if head: [A.at(0, 0, q).pic(head, 0, z1 + 0.16, w - 0.02, 0.27, -0.022, 0.5, 0.25) for q in (180, 0)]; A.box('head', -w / 2, -0.02, z1, w / 2, 0.02, z1 + 0.32, body, 0.004, 0)
    if id: B = A.at(0, -w / 2 - 0.09); B.box('ledge', -w / 2 + 0.02, 0.0, 0.985, w / 2 - 0.02, 0.09, 1.0, m['trim'], 0.002, 0); goods(B, id, -w / 2 + 0.05, w / 2 - 0.05, 0.045, 1.0, pool, sort='rail', stand=0.36)
    A.block(-w / 2, -w / 2, w / 2, w / 2, z1); return A


def drawers(A, a0, a1, c0, c1, b, m, mat, n=3, cols=1, pull=None, gap=0.003):      # the front of a chest of drawers, flush
    w, h = (a1 - a0) / cols, (c1 - c0) / n; knob = P.own(A.K, 'cs_pull', lambda B: B.turn('knob', [[0.006, 0.0], [0.005, 0.009], [0.0125, 0.015], [0.010, 0.021], [0.0, 0.022]], 0, 0, 0, pull or m['brass'], 10, 1))
    for i in range(cols):
        for j in range(n): A.box('drawer', a0 + w * i + gap / 2, b - 0.018, c0 + h * j + gap / 2, a0 + w * (i + 1) - gap / 2, b, c0 + h * (j + 1) - gap / 2, mat, 0.002, 0); A.put(knob, a0 + w * (i + 0.5), b - 0.018, c0 + h * (j + 0.60), solid=False)


# Pictures as jewelers and opticians hang them: their own goods, large. Two sheets of nine each, taken with Blender from the small props (props/ads.py). 'ad:rings' in framed() and screen()
ADS = {n: (s, i) for s, L in (('ads_jewel', 'rings pearls hoops bracelets chains watch stones box layers'), ('ads_optic', 'glasses tortoise sun beach round sport pile case red')) for i, n in enumerate(L.split())}
def ad(K, name, w, h, glow=0.0, rough=0.35):      # -> its material and the corners of the picture, cut to the shape w : h
    s, i = ADS[name]; u, v = (i % 3) / 3, 1 - (i // 3 + 1) / 3; a, b = (1.0, h / w) if w >= h else (w / h, 1.0); t = 1 / 3; e = 0.004; x0, y0 = u + t * (1 - a) / 2 + e, v + t * (1 - b) / 2 + e; x1, y1 = u + t * (1 + a) / 2 - e, v + t * (1 + b) / 2 - e; return shining(K, s, rough, glow), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def shining(K, lib, rough, glow):      # a picture of the library that is lit from behind: it shines in its own colors on top of the light that falls on it
    if not glow: return K.mat(lib, rough=rough)
    m = K.mat(lib, rough=rough, id='%s_lit%d' % (lib, round(glow * 10))); q = json.loads(m.get('room') or '{}')
    if getattr(m, 'node_tree', None) and q and 'glow' not in q:
        N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = next((n for n in N if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('color')), None)
        if t: L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
        m['room'] = json.dumps(dict(q, glow=glow))
    return m


def framed(A, a, c, w, h, m, frame, b=0.0, wide=0.045, deep=0.05, pic=None, glow=0, uv=None):      # a picture or a mirror in a frame: its middle at a, c
    A.mold('frame', [(a + w / 2, b, c - h / 2), (a + w / 2, b, c + h / 2), (a - w / 2, b, c + h / 2), (a - w / 2, b, c - h / 2)], (0, -1, 0), [[0.0, 0.0], [0.0, deep], [-wide, deep], [-wide, 0.0]], frame, closed=True)
    if pic == 'mirror': A.face('mirror', a - w / 2, c - h / 2, a + w / 2, c + h / 2, b - 0.006, m['mirror']); v = A.p(a, b - 0.008, c); A.K.mark('mirror', v.x, v.y, v.z, A.deg(180), w=round(w, 3), hh=round(h, 3))
    elif isinstance(pic, str) and pic[:3] == 'ad:': q, t = ad(A.K, pic[3:], w, h, glow); A.face('ad', a - w / 2, c - h / 2, a + w / 2, c + h / 2, b - 0.006, q, t)
    elif isinstance(pic, str): A.pic(pic, a, c, w, h, b - 0.006, 0.4, glow)
    elif pic is not None: A.face('sheet', a - w / 2, c - h / 2, a + w / 2, c + h / 2, b - 0.006, pic, uv)


def niche(A, a, c, w, h, m, frame, inside=None, b=0.0, deep=0.16, out=0.05, wide=0.04, shelves=(), show=(), tint=GOLD, lm=60, glass=True, k=3500):      # a lit box in a thick frame that stands out from the wall; its middle at a, c
    I = inside or m['white']; x0, x1, z0, z1 = a - w / 2, a + w / 2, c - h / 2, c + h / 2; q = b - deep; A.mold('frame', [(x1, q, z0), (x1, q, z1), (x0, q, z1), (x0, q, z0)], (0, -1, 0), [[0.0, 0.0], [0.0, 0.014], [-wide, 0.014], [-wide, -deep]], frame, closed=True)
    A.quad('back', [(x0, b - 0.002, z0), (x1, b - 0.002, z0), (x1, b - 0.002, z1), (x0, b - 0.002, z1)], I); A.quad('in', [(x0, q, z0), (x1, q, z0), (x1, b, z0), (x0, b, z0)], I); A.quad('in', [(x0, b, z1), (x1, b, z1), (x1, q, z1), (x0, q, z1)], I); A.quad('in', [(x0, q, z0), (x0, b, z0), (x0, b, z1), (x0, q, z1)], I); A.quad('in', [(x1, b, z0), (x1, q, z0), (x1, q, z1), (x1, b, z1)], I)
    A.box('led', x0 + 0.02, q + 0.004, z1 - 0.006, x1 - 0.02, q + 0.014, z1, m['led'], 0); lm and A.lamp('panel', a, q + 0.02, z1 - 0.015, aim=(a, b - 0.03, z0 + h * 0.3), lm=lm * max(1, w / 0.5), k=k, w=0.03, d=0.03)
    if glass: A.quad('pane', [(x0, q + 0.002, z0), (x1, q + 0.002, z0), (x1, q + 0.002, z1), (x0, q + 0.002, z1)], m['glass'])
    for z in shelves: A.box('plate', x0, q + 0.02, z0 + z - 0.008, x1, b, z0 + z, m.get('plate', m['glass']), 0.001)
    for z, L in zip((0.0, *shelves), show): lay(A, L, x0 + 0.02, x1 - 0.02, b - deep * 0.48, z0 + z + 0.001, tint, gap=0.02, fit=h)


def eight(a, c, w, h, k, foot=1): x0, x1, z0, z1 = a - w / 2, a + w / 2, c - h / 2, c + h / 2; return ([(x0 + k, z0), (x1 - k, z0), (x1, z0 + k)] if foot else [(x0, z0), (x1, z0)]) + [(x1, z1 - k), (x1 - k, z1), (x0 + k, z1), (x0, z1 - k)] + ([(x0, z0 + k)] if foot else [])      # a box with its corners cut off (foot=0: only the upper ones), counterclockwise as seen from the front
def shrine(A, O, I, b0, b1, skin, cheek, inside, behind=None, glass=None):      # a deep box of any such shape: O its outer line, I that of its opening
    n = len(O); q = lambda P, b: [(x, b, z) for x, z in P]; A.mesh('rim', q(O, b0) + q(I, b0), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], skin); A.mesh('cheeks', q(O, b0) + q(O, b1), [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)], cheek); A.mesh('in', q(I, b0) + q(I, b1 - 0.012), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], inside); A.quad('back', q(I, b1 - 0.012), inside)
    if behind: A.quad('behind', q(O, b1)[::-1], behind)
    if glass: A.quad('pane', q(I, b0 + 0.004), glass)


def screen(A, a, c, w, h, m, b=0.0, pic='ad:rings', frame=None, glow=0.9, deep=0.045, wide=0.012, uv=None): framed(A, a, c, w, h, m, frame or m['black'], b, wide, deep, pic, glow, uv)      # a lit picture


def name(A, a, c, w, h, b=-0.012): A.pic('name', a, c, w, h, b)      # the name of the place, in its letters


# ----------------------------------------------------------------------------- what stands on the floor
def plinth(A, a, b, w, d, h, mat, e=0.004, solid=True): A.box('plinth', a - w / 2, b - d / 2, 0, a + w / 2, b + d / 2, h, mat, e); solid and A.block(a - w / 2, b - d / 2, a + w / 2, b + d / 2, h)
def table(A, a, b, w, d, h, top, leg, t=0.045, s=0.06, foot=None, rail=None, apron=0.09, solid=True):      # a table: a slab on four square legs; foot: their lowest 8 cm; rail: a thin bar between them
    x0, x1, y0, y1 = a - w / 2, a + w / 2, b - d / 2, b + d / 2; A.box('top', x0, y0, h - t, x1, y1, h, top, 0.004, 0 if w > d else 1)
    for x in (x0 + 0.03, x1 - 0.03 - s):
        for y in (y0 + 0.03, y1 - 0.03 - s):
            A.box('leg', x, y, 0.08 if foot else 0, x + s, y + s, h - t, leg, 0.003, 2)
            if foot: A.box('foot', x - 0.001, y - 0.001, 0, x + s + 0.001, y + s + 0.001, 0.08, foot, 0.002)
    if apron: A.box('apron', x0 + 0.05, y0 + 0.045, h - t - apron, x1 - 0.05, y1 - 0.045, h - t, leg, 0.003, 0 if w > d else 1)
    if rail: [A.box('rail', x0 + 0.05, y - 0.008, 0.30, x1 - 0.05, y + 0.008, 0.316, rail, 0.002, 0) for y in (y0 + 0.03 + s / 2, y1 - 0.03 - s / 2)]; [A.box('rail', x - 0.008, y0 + 0.05, 0.30, x + 0.008, y1 - 0.05, 0.316, rail, 0.002, 1) for x in (x0 + 0.03 + s / 2, x1 - 0.03 - s / 2)]
    if solid: A.block(x0, y0, x1, y1, h)


def again(K, name, new, **colors):      # a thing of the library in other colors than a look can give it, because the same room has it (or its slot) in two: slot=color or a material. It becomes one of the room's own things, so it costs its shape once more
    if 'prop:' + new in K.kept: return new
    o = K.put(name, 0, 0, 0, 180, solid=False); meta = (K.kept.get('prop:' + name) or (0, {}))[1]
    if not hasattr(o.data, 'copy') or not hasattr(o.data, 'polygons') or not isinstance(meta, dict): K.kept['prop:' + new] = K.kept.get('prop:' + name); return new
    try: o.data = o.data.copy()
    except AttributeError: K.kept['prop:' + new] = K.kept.get('prop:' + name); return new      # (a trial without Blender: nothing to dye)
    for i, q in enumerate(o.data.materials):
        s = json.loads(q['room']).get('slot') if q and 'room' in q else None
        if s in colors: c = colors[s]; o.data.materials[i] = K.paint(c, 0.3 if s == 'metal' else 0.7, 1.0 if s == 'metal' else 0.0, name=new + '_' + s) if isinstance(c, str) else c
    K.own(new, [o], solid=meta.get('solid', []), seat=meta.get('seat')); return new


def column(K, x, y, w, d, h, mat, solid=True): K.box('column', x - w / 2, y - d / 2, 0, x + w / 2, y + d / 2, h, mat, 0.012, 2); solid and K.block(x - w / 2, y - d / 2, x + w / 2, y + d / 2, h)
def ways(K, *L):      # where one walks
    for w in L: K.mark('way', 0, 0, pts=[[round(float(x), 2), round(float(y), 2)] for x, y in w])
def staff_way(K, *L):
    for w in L: K.mark('way', 0, 0, pts=[[round(float(x), 2), round(float(y), 2)] for x, y in w], staff=1)
def clerk(K, x, y, h, counter=None): K.mark('stand', x, y, 0, h % 360, role='clerk', **(dict(counter=counter) if counter else {}))
def pay(K, A, a, z, back, front=0.42, till='tablet_stand'):      # where one pays at a counter: a along it, its top at z; the clerk stands `back` behind its front
    x, y = A.xy(a, -front); at = A.xy(a, 0.16); K.mark('order', x, y, z, look(A), at=at); A.put(till, a, 0.30, z, 0, solid=False); A.put('card_reader', a + 0.22, 0.16, z, 176, solid=False); x, y = A.xy(a, back); clerk(K, x, y, A.deg(180), z); [K.mark('idle', *A.xy(a + 0.05 * i, -front - 0.75 * i), 0, look(A), role='queue', n=i) for i in (1, 2)]


def inner(K, Q, i, mat, holes=(), H=None, z=0.0, skirt=None):      # a side that the plan calls open but that is a wall in truth, with small windows in it. holes: [(from, to, from below, up to), ...] along it as seen from the room
    A = side(K, Q, i); H = H or K.h; X = sorted({0.0, A.long, *[v for h in holes for v in h[:2]]})
    for a0, a1 in zip(X, X[1:]):
        L = sorted((h[2], h[3]) for h in holes if h[0] <= a0 + 1e-6 and h[1] >= a1 - 1e-6); z0 = z
        for u, v in L + [(H, H)]:
            if u - z0 > 0.004: A.face('inner', a0, z0, a1, u, 0, mat)
            z0 = v
    for a0, a1, u, v in holes: A.quad('jamb', [(a0, 0, u), (a1, 0, u), (a1, 0.2, u), (a0, 0.2, u)], mat); A.quad('jamb', [(a0, 0.2, v), (a1, 0.2, v), (a1, 0, v), (a0, 0, v)], mat); A.quad('jamb', [(a0, 0, u), (a0, 0.2, u), (a0, 0.2, v), (a0, 0, v)], mat); A.quad('jamb', [(a1, 0.2, u), (a1, 0, u), (a1, 0, v), (a1, 0.2, v)], mat)
    if skirt: A.box('skirt', 0, -0.012, 0, A.long, 0, 0.10, skirt, 0.002, 0)
    K.wall([A.xy(0, 0), A.xy(A.long, 0)]); return A


def finish(K, much=0.05, Q=None, staff=None, light=1.0):      # Q: a store that was built along another side than its front: now it is turned back. staff: what they wear who work there (top, legs, apron). light: all lamps so many times brighter. Last of all the ways are tied together round whatever stands there (stores.knit)
    P.wear(K, much); P.tidy(K)
    if staff: K.mark('staff', 0, 0, 0, 0, **dict(zip(('top', 'legs', 'apron'), staff)))
    if light != 1:
        for l in K.lamps: l['lm'] = round(l['lm'] * light)
        for o in getattr(K.col.get('lamps'), 'objects', ()):
            if isinstance(getattr(getattr(o, 'data', None), 'energy', None), (int, float)): o.data.energy *= light
    if Q and 'back' in Q: settle(K, Q)
    ST.knit(K)
