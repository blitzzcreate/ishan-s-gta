# The garments themselves: each a function that cuts, sews and hangs one, and gives back one object. 0, 0, 0 is the middle of the rail it hangs on; its front looks to -y, its width runs along x.
# side=True: as it is seen from the side among thirty others: pressed flat, with few triangles, without what nobody sees there.
from cloth import *
RAIL = 0.0125      # half the thickness of the rail
TOP = -0.088       # how far under it a hanger's neck is
CALM = dict(silk=1, jersey=1, cotton=1, nylon=1)      # how often the smallest crumples of each cloth are evened out: thin cloth keeps more of them


def wooden(K, w=0.215, drop=0.060, thick=0.0165, top=TOP, bar=False, wood=None, steel=None, bow=0.010, hook=True, clips=None, few=False):      # a hanger: -> (what the cloth lies on, everything there is of it)
    wood = wood or K.paint('#7d5a3a', 0.42, coat=0.35, slot='wood'); steel = steel or K.paint('#c9c6bf', 0.24, 1.0); V, F = [], []; n, m = (7, 4) if few else (19, 8) if hook else (25, 10)      # (the form under the cloth stays as it is, or all the cloth would have to fall again)
   
    for i in range(n):
        t = -1 + 2 * i / (n - 1); a = abs(t); x = t * w; z = top - drop * a ** 1.35; r = 0.0075 + (thick - 0.0075) * a ** 1.6; e = min(1, (1 - a) / 0.05) ** 0.5; r *= max(0.25, e)
        for j in range(m): q = j / m * 2 * math.pi; V.append((x, r * math.cos(q) - bow * a ** 2, z - 0.011 + 0.011 * math.sin(q) * max(0.35, e)))
    for i in range(n - 1): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(range(m)), tuple((n - 1) * m + j for j in reversed(range(m)))]; h = K.smooth(K.add('hanger', V, F, wood))
    if not hook: return h, [h]
    r = RAIL + 0.0018; q = [(0, 0, top - 0.006), (0, 0, top + 0.022), (0.004, 0, -0.030)] + [(r * math.sin(a), 0, r * math.cos(a)) for a in (math.radians(v) for v in range(150, -100, -80 if few else -30))]
    out = [h, K.pipe('hook', q, 0.0017, steel, 3 if few else 6, res=1 if few else 2)]
    if bar: z = top - drop - 0.046; out.append(K.pipe('bar', [(-w * 0.86, 0, z + 0.034), (-w * 0.84, 0, z + 0.012), (-w * 0.80, 0, z), (w * 0.80, 0, z), (w * 0.84, 0, z + 0.012), (w * 0.86, 0, z + 0.034)], 0.0042, wood, 6 if few else 8, res=2))
    return h, out


def clipped(K, w=0.19, z=-0.115, at=0.145, steel=None, few=False):      # a hanger of steel wire with two clips
    steel = steel or K.paint('#c9c6bf', 0.24, 1.0); r = RAIL + 0.0018; n = 3 if few else 6
    out = [K.pipe('hook', [(0, 0, z), (0, 0, z + 0.05), (0.004, 0, -0.030)] + [(r * math.sin(a), 0, r * math.cos(a)) for a in (math.radians(v) for v in range(150, -100, -80 if few else -30))], 0.0017, steel, n, res=1 if few else 2), K.pipe('bar', [(-w, 0, z), (w, 0, z)], 0.0026, steel, n, res=1)]
    for s in (-1, 1): x = s * at; out += [K.box('clip', x - 0.011, -0.0062, z - 0.030, x + 0.011, 0.0062, z + 0.006, steel, 0.0025, 1)] + ([] if few else [K.box('pad', x - 0.0125, -0.0078, z - 0.036, x + 0.0125, 0.0078, z - 0.026, K.paint('#2b2a29', 0.7), 0.002, 1)])
    return out


def under(K, w, thick=0.0165, bow=0.010, drop=0.060):      # what the cloth really lies on: a little fuller than the hanger one sees, so that thin cloth does not fall through it
    q = wooden(K, w - 0.003, drop=drop, thick=thick, bow=bow, hook=False)[0]; q.name = 'form'; q.hide_render = True; collider(q, 0.004); return q


def loop(C, o):      # the points round the neck, from the middle of the front to the wearer's left, round the back, and to the middle again
    f, b = [C.new[i] for i in C.at['front.neck']], [C.new[i] for i in C.at['back.neck']]; m = len(f) // 2; L = f[m::-1] + b[1:] + f[-2:m - 1:-1]; return [C.coarse[i].copy() for i in L], m, len(b)


def button(K, S, panel, u, v, r=0.0056, mat=None, lift=0.0030):
    p, n = S.at(panel, u, v, lift); q = n.to_track_quat('Z', 'Y'); V, F = [], []; prof = [(r * 0.93, -0.0022), (r, -0.0006), (r * 0.94, 0.0006), (r * 0.72, 0.0008), (r * 0.62, 0.0002), (0.0002, 0.0002)]; m = 12
    for a, h in prof: V += [p + q @ Vector((a * math.cos(t), a * math.sin(t), h)) for t in (j / m * 2 * math.pi for j in range(m))]
    for i in range(len(prof) - 1): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    return solid('button', V, F, [(0, 0)] * len(V), mat or K.paint('#efeae0', 0.3, coat=0.6))


def body(C, wn, ws, sd, wb, ah, L, wh, nf, nb, tail=0.0, round_hem=0.0, vee=False, hollow=0.012):      # front and back of whatever is worn on top; half widths of neck, shoulders, chest and hem, how far the shoulders drop, how deep the armhole, how long, how deep the neck is cut in front and behind
    hem = curve((-wh, -L + round_hem), (-wh * 0.55, -L), (0, -L), (wh * 0.55, -L), (wh, -L + round_hem)) if round_hem else spaced([(-wh, -L), (wh, -L)], 12)
    def half(n, L2=0): return [('hem', [(x, y - L2 * (1 - (x / wh) ** 2)) for x, y in hem]), ('side_r', [(wh, -L + round_hem), (wb, -ah)]), ('arm_r', curve((wb, -ah), (ws - hollow, -ah + 0.095), (ws - hollow - 0.002, -sd - 0.07), (ws, -sd))), ('sh_r', [(ws, -sd), (wn, 0)]), ('neck', n), ('sh_l', [(-wn, 0), (-ws, -sd)]), ('arm_l', curve((-ws, -sd), (-ws + hollow + 0.002, -sd - 0.07), (-ws + hollow, -ah + 0.095), (-wb, -ah))), ('side_l', [(-wb, -ah), (-wh, -L + round_hem)])]
    ring = lambda d: curve((wn, 0), (wn * 0.86, -d * 0.62), (0, -d), (-wn * 0.86, -d * 0.62), (-wn, 0)); V = lambda d: curve((wn, 0), (wn * 0.62, -d * 0.45), (0, -d)) + curve((0, -d), (-wn * 0.62, -d * 0.45), (-wn, 0))[1:]
    return half(V(nf) if vee else ring(nf)), half(ring(nb), tail)


def sleeves(C, ws, sd, arm, b, cap, Ls, wc, gap=0.014, z=TOP, out=0.0):      # two sleeves, each a tube beside the body: arm: how long the armhole's edge is, b: half the width of the sleeve at the top, cap: how high its round head, wc: half the width at the wrist
    for _ in range(30):      # its head is made to fit the armhole, a little fuller
        head = curve((b, -cap), (b * 0.66, -cap * 0.66), (b * 0.34, -cap * 0.14), (0, 0)); d = arm * 1.02 - length(head); cap = max(0.02, cap + d * 0.7)
    r = b / math.pi; S = [('cuff', [(-wc, -Ls), (wc, -Ls)]), ('un_f', [(wc, -Ls), (b, -cap)]), ('cap_f', head), ('cap_b', [(-u, v) for u, v in reversed(head)]), ('un_b', [(-b, -cap), (-wc, -Ls)])]
    for s, n in ((1, 'r'), (-1, 'l')):
        C.panel('slv_' + n, S, lambda u, v, s=s: (lambda k: (s * (ws + 0.004 + (gap + r * math.cos(u / r)) * k + out * -v), -r * math.sin(u / r) * (0.35 + 0.65 * k), v - sd - 0.002 + z))(min(1, max(0, -v / cap)) ** 0.6), (2.4 if s > 0 else 3.2, 0), -s)
        C.sew(f'slv_{n}.un_f', f'slv_{n}.un_b', True); C.sew(f'slv_{n}.cap_f', 'front.arm_' + n, s < 0); C.sew(f'slv_{n}.cap_b', 'back.arm_' + n, s > 0)
    return cap


def drop(first=0.10, at=14, wait=16):      # while it is being sewn it hardly weighs anything; then it falls
    def each(f): bpy.context.scene.gravity = (0, 0, -9.81 * min(1, max(first, (f - at) / wait)))
    return each


def hung_badly(me, C, w):      # how far from hanging straight: its hem off to one side, turned or aslant, its sleeves not alike
    P = lambda k: [me.vertices[i].co for i in C.at[k]] if k in C.at else []; mid = lambda L: sum(L, Vector()) / len(L); H = P('front.hem') + P('back.hem'); m = mid(H); sx = sum((v.x - m.x) ** 2 for v in H) + 1e-9; bad = abs(m.x) + 0.10 * abs(sum((v.x - m.x) * (v.y - m.y) for v in H) / sx) + 0.16 * abs(sum((v.x - m.x) * (v.z - m.z) for v in H) / sx) + 0.3 * max(0, abs(m.y) - 0.03)
    if 'slv_r.cuff' in C.at: a, b = mid(P('slv_r.cuff')), mid(P('slv_l.cuff')); bad += 0.25 * abs(a.x + b.x) + 0.2 * abs(a.z - b.z) + 0.25 * (max(0, abs(a.y) - 0.07) + max(0, abs(b.y) - 0.07)) + 0.5 * max(0, w - 0.02 - a.x) + 0.5 * max(0, w - 0.02 + b.x)
    return bad


class Top:      # cut, sewn and hung up: what all tops and coats have in common
    def __init__(T, K, name, cloth, kind, seed, e, frames, m, sleeve=None, w=0.205, drop_=0.060, y=0.05, extra=None, thick=0.0165, bow=0.010, side=False, air=3.5, wood=None, wire=None):      # (what of the shoulder seams lies on the hanger stays where it was put)
        w = min(w, m['ws'] - 0.030); T.K, T.cloth, T.seed, T.side, T.m = K, cloth, seed, side, m; keep = {k: v for k, v in m.items() if k not in ('Ls', 'wc', 'b', 'cap')}; T.F, T.B = body(None, **keep)
        # it lies over the hanger from the start: the shoulder seams closed on top of it, front and back hanging down from there round a bend
        wn, ws, sd = m['wn'], m['ws'], m['sd']; seam = lambda u: -sd * min(1.3, max(0, (abs(u) - wn) / (ws - wn))); z0 = TOP + 0.007 + max(-drop_ * (x / w) ** 1.35 - seam(x) for x in (wn + (min(ws, w) - wn) * i / 9 for i in range(10))); T.z0 = z0
        def over(s):
            def place(u, v): a = max(0, seam(u) - v); q = min(a / y, math.pi / 2); return (u, s * y * math.sin(q), z0 + seam(u) - y * (1 - math.cos(q)) - max(0, a - y * math.pi / 2))
            return place
        form = under(K, w, thick, bow, drop_); T.h, T.parts = wooden(K, w - 0.016, thick=0.009 if side else thick - 0.003, bow=0 if side else bow, drop=drop_ * ((w - 0.016) / w) ** 1.35, few=side, wood=wood, steel=wire); best = None
        for go in range(5):      # (some slip to one side as they fall, or twist: then another one, cut a little differently, is hung up)
            C = Cut(e, seed + 50 * go); C.panel('front', T.F, over(-1)); C.panel('back', T.B, over(1), (1.2, 0), -1)
            for q in ('side_r', 'side_l', 'sh_r', 'sh_l'): C.sew('front.' + q, 'back.' + q)
            if 'Ls' in m: sleeves(C, m['ws'], m['sd'], length(T.F[2][1]), m['b'], m.get('cap', 0.12), m['Ls'], m['wc'], z=z0)
            if extra: extra(C)
            o = C.mesh(); end = w * (0.92 if kind == 'silk' else 1.0); firm = {}
            for p in ('front', 'back'):      # (toward the ends of the hanger the seam is let go little by little, so that the shoulder rounds off by itself)
                for i in (i for q in ('sh_r', 'sh_l') for i in C.at[p + '.' + q]): x = abs(o.data.vertices[i].co.x); k = min(1.0, max(0.0, (end + 0.010 - x) / 0.055)); firm.update({i: round(k * k * (3 - 2 * k), 3)} if k > 0 else {})
            hold = {i for i, k in firm.items() if k > 0.6}; me = settle(o, frames, kind, pins=firm, each=drop(), air=air); bpy.data.objects.remove(o); bad = hung_badly(me, C, w)
            if best is None or bad < best[0]: best = (bad, C, me, hold)
            if bad < 0.030: break
        lean, T.C, me, hold = best; C = T.C; print('%s: %.0f, %d. time' % (name, lean * 1000, go + 1), flush=True); T.g = clear(finish(C, me, name, cloth, calm=CALM.get(kind, 2), still=hold), T.h); T.S = Skin(C, T.g); T.add, T.under = [], []; bpy.data.objects.remove(form)

    def lay(T, *a, **k): o = T.S.patch(*a, seed=T.seed, **k); T.add.append(o); return o

    def band(T, panel, u0, u1, v0, v1, mat, lift=0.0016, **k): return T.lay(panel, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat, lift, **k)

    def ribs(T, mat, deep=0.055, lift=0.0014, hem=True, cuff=True):      # ribbing at the hem and the wrists
        m = T.m; wh, L = m['wh'], m['L'] - m.get('round_hem', 0)
        if hem: [T.band(p, -wh - 0.001, wh + 0.001, -L - 0.002, -L + deep, mat, lift, name='rib', off=(6, 0)) for p in ('front', 'back')]
        if cuff and 'Ls' in m: [T.band('slv_' + q, -m['wc'] - 0.001, m['wc'] + 0.001, -m['Ls'] - 0.002, -m['Ls'] + deep, mat, lift, name='rib', off=(6, 0.3)) for q in 'rl']

    def ring(T, mat, high=0.020, thick=0.0028, lean=0.25, rows=6):      # a band round the neck: it goes on where the cloth ends, and turns upward a little
        N, _m, _b = loop(T.C, T.g); N = N[:-1]; n = len(N); go = [Vector() for _ in N]; ix = {tuple(p): i for i, p in enumerate(N)}; at = [ix.get(tuple(p)) for p in T.C.coarse]
        for t in T.C.flatfaces:
            t = [T.C.new[i] for i in t]
            for a, b in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2)):
                if at[t[a]] is not None and at[t[b]] is None: go[at[t[a]]] += (T.C.coarse[t[a]] - T.C.coarse[t[b]]).normalized()
        for _ in range(6): N = [N[i] * 0.5 + (N[i - 1] + N[(i + 1) % n]) * 0.25 for i in range(n)]; go = [go[i] * 0.4 + (go[i - 1] + go[(i + 1) % n]) * 0.3 for i in range(n)]
        mid = sum(N, Vector()) / n; V, uv, F = [], [], []; prof = [(-0.3, -0.006), (1.0, -0.004), (1.15, 0.45), (0.9, 0.92), (0.2, 1.0), (-0.5, 0.88), (-0.9, 0.2)][:rows + 1]; r = len(prof)
        for i, p in enumerate(N):
            on = (go[i].normalized() + Vector((0, 0, lean))).normalized(); t = (N[(i + 1) % n] - N[i - 1]).normalized(); out = t.cross(on).normalized(); out = out if out.dot(p - mid + Vector((0, 0, 0.05))) > 0 else -out
            for k, (a, b) in enumerate(prof): V.append(p + out * thick * a + on * high * b); uv.append((i / n * 0.46, 8 + b * high))
        for i in range(n): F += [(i * r + k, i * r + k + 1, ((i + 1) % n) * r + k + 1, ((i + 1) % n) * r + k) for k in range(r - 1)]
        o = solid('ring', V, F, uv, mat); s = sum(1 if p.normal.dot(p.center - mid) > 0 else -1 for p in o.data.polygons if p.index % (r - 1) in (1, 2)); T.add.append(o)
        if s < 0: o.data.flip_normals()

    def collar(T, mat, tip, over, stand=0.036, front=0.019, back=0.040, far=0.040, fall=0.004, roll=0.0055, start=None, dip=0.050):      # up from the neck, over, and down on the shoulders, with its two points in front
        N, m, nbk = loop(T.C, T.g); n = len(N); mid = sum(N, Vector()) / n; S, wn, nb = T.S, T.m['wn'], T.m['nb']; outer = curve(tip, over, (wn + far, -0.018), n=16); behind = curve((wn + far, -0.018), (wn * 0.7, -dip), (0, -nb - back), (-wn * 0.7, -dip), (-wn - far, -0.018), n=16); a = spaced(outer, m)
        E = [S.at('front', u, v, fall)[0] for u, v in a] + [S.at('back', u, v, fall)[0] for u, v in spaced(behind, nbk - 1)[1:]] + [S.at('front', -u, v, fall)[0] for u, v in reversed(a[:-1])]; V, uv, F = [], [], []; r = 8; lo = start or 0
        for i, (p, q) in enumerate(zip(N, E)):
            s = i / (n - 1); f = min(s, 1 - s) * 2; out = Vector((p.x - mid.x, p.y - mid.y, 0)).normalized(); high = front + (stand - front) * min(1, f * 3); inn = -out * 0.003; t = p + Vector((0, 0, high)) + inn; o = t + out * roll + Vector((0, 0, -0.0012))
            for k, w in enumerate((p - out * 0.001, p + Vector((0, 0, high * 0.5)) + inn * 0.7, t, o, o.lerp(q, 0.35) + out * 0.004, o.lerp(q, 0.72) + out * 0.003, q, q - Vector((0, 0, 0.003)) - out * 0.002)): V.append(w); uv.append((s * 0.42, 7 + k * 0.012))
        for i in range(lo, n - 1 - lo): F += [(i * r + k, i * r + k + 1, (i + 1) * r + k + 1, (i + 1) * r + k) for k in range(r - 1)]
        o = solid('collar', V, F, uv, mat); s = sum(1 if p.normal.dot(p.center - mid) > 0 else -1 for p in o.data.polygons if p.index % (r - 1) in (3, 4, 5)); T.add.append(o)
        if s < 0: o.data.flip_normals()

    def label(T, mat=None):      # sewn in at the back of the neck
        nb = T.m['nb']; o = T.S.patch('back', [(-0.022, -nb - 0.030), (0.022, -nb - 0.030), (0.022, -nb - 0.010), (-0.022, -nb - 0.010)], mat or T.K.paint('#e9e4d8', 0.6), -0.0045, name='label', rim=False, off=(9, 0)); T.add.append(o)

    def ready(T, tris, few=440, thick=0.0022, deep=0.014, half=0.030, soft=0.045, wave=0.004, hem=None):
        g = T.g; thin(g, 250 if T.side == 2 else few if T.side else tris); hems(g, hem, thick, 0 if T.side else deep); hasattr(T, 'h') and clear(g, T.h, 0.0035); above(g, T.add, 0.0010)
        if T.side: [thin(o, max(8, int(len(o.data.polygons) * (0.045 if T.side == 2 else 0.07)))) for o in T.add if len(o.data.polygons) > 20]
        o = join('prop', [g] + T.add + getattr(T, 'under', []) + T.parts)
        if T.side: flatten(o, half, soft, wave, T.seed)
        return join('prop', [o] + tag(T, o))


def tag(T, o):      # what it costs, on a card that hangs from the wrist or the waistband (on the side that looks into the room)
    if not hasattr(T, 'm') and 'waist' not in ' '.join(T.C.at): return []
    K, r = T.K, random.Random(T.seed * 7 + 1); p = T.S.at('slv_r', 0, -T.m['Ls'] + 0.055, 0.002)[0] if hasattr(T, 'm') and T.m.get('Ls', 0) > 0.3 else T.S.at('front', (T.m['wh'] if hasattr(T, 'm') else 0.17) - 0.02, (-T.m['ah'] - 0.05) if hasattr(T, 'm') else -0.03, 0.002)[0]
    if T.side: p.x = max(v.co.x for v in o.data.vertices if abs(v.co.z - p.z) < 0.03) + 0.001; p.y *= 0.3
    a = math.radians(r.uniform(18, 62)); X, Y = Vector((math.sin(a), -math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0)); down = (Vector((0.10, 0, -1)) if not T.side else Vector((0.05, 0, -1))).normalized(); q = p + Vector((0.007, -0.004, -0.050)); V, F = [], []; w, h = 0.0185, 0.064
    for s in (0.0004, -0.0004): V += [q + X * u + down * v + Y * s for u, v in ((-w + 0.007, 0), (w - 0.007, 0), (w, 0.008), (w, h), (-w, h), (-w, 0.008))]
    F = [(5, 4, 3, 2, 1, 0), (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)]; card = K.smooth(K.add('tag', V, F, K.paint('#efe7d8', 0.62)), 20); return [K.pipe('cord', [p, p.lerp(q, 0.5) + Vector((0.004, 0, 0.003)), q + down * 0.006], 0.0006, K.paint('#4a4038', 0.8), 3, res=1), card]


def shirt(K, kind='cotton', seed=1, side=False, tris=2600, cloth=None, trim=None, frames=130, e=0.0255, pocket=True, L=0.76, wide=1.0, band=False):
    cloth = cloth or K.mat('cotton', slot='tint'); m = dict(wn=0.074, ws=0.222 * wide, sd=0.046, wb=0.268 * wide, ah=0.245, L=L, wh=0.262 * wide, nf=0.080, nb=0.018, tail=0.03, round_hem=0.05, Ls=0.605, wc=0.112, b=0.180); T = Top(K, 'shirt', cloth, kind, seed, e, frames, m, side=side); nf = 0.080
    T.collar(cloth, (0.058, -nf - 0.058), (0.104, -0.070)); w = 0.0165; yt = -nf - 0.004; T.band('front', -w, w, -L + 0.004, yt, cloth, 0.0016, name='strip', off=(4.0, 0)); bt = trim or K.paint('#f1ece2', 0.28, coat=0.6)
    if not side: T.add += [button(K, T.S, 'front', 0, yt - 0.055 - i * 0.092, mat=bt, lift=0.0036) for i in range(7)]; T.label()
    for q in 'rl':
        T.band('slv_' + q, -0.113, 0.113, -0.607, -0.543, cloth, 0.0018, name='cuff', off=(4.2, 0))
        if not side: T.add.append(button(K, T.S, 'slv_' + q, -0.09, -0.575, mat=bt))
    if pocket and not side: x0, x1, y0, y1 = 0.075, 0.190, -0.335, -0.205; T.lay('front', [(x0, y0 + 0.012), ((x0 + x1) / 2, y0), (x1, y0 + 0.012), (x1, y1), (x0, y1)], cloth, 0.0016, name='pocket', off=(4.4, 0))
    return T.ready(tris, thick=0.002)


def blouse(K, seed=3, side=False, tris=2600, cloth=None, frames=140, e=0.0205):      # silk, wide sleeves gathered at the wrist, a V at the neck
    cloth = cloth or K.mat('silk', slot='tint'); m = dict(wn=0.082, ws=0.205, sd=0.044, wb=0.275, ah=0.255, L=0.68, wh=0.285, nf=0.155, nb=0.016, vee=True, round_hem=0.02, Ls=0.60, wc=0.125, b=0.205); T = Top(K, 'blouse', cloth, 'silk', seed, e, frames, m, side=side, w=0.195)
    T.ring(cloth, 0.010, 0.0016, 0.1); [T.band('slv_' + q, -0.126, 0.126, -0.602, -0.560, cloth, 0.0022, name='cuff', off=(4.2, 0)) for q in 'rl']
    if not side: T.label()
    return T.ready(tris, thick=0.0014)


def tee(K, seed=2, side=False, tris=2600, cloth=None, frames=120, e=0.0255, wide=1.0, L=0.70, kind='jersey'):
    cloth = cloth or K.mat('jersey', slot='tint'); m = dict(wn=0.088, ws=0.225 * wide, sd=0.040, wb=0.272 * wide, ah=0.225, L=L, wh=0.268 * wide, nf=0.095, nb=0.020, Ls=0.225, wc=0.178, b=0.190); T = Top(K, 'tee', cloth, kind, seed, e, frames, m, side=side)
    T.ring(cloth, 0.018, 0.0018, 0.3)
    if not side: T.label(); [T.band(p, -0.268 * wide, 0.268 * wide, -L - 0.001, -L + 0.020, cloth, 0.0007, name='hem', off=(4, 0)) for p in ('front', 'back')]
    return T.ready(tris, thick=0.0016)


def sweater(K, seed=4, side=False, tris=2600, cloth=None, rib=None, frames=140, e=0.027, wide=1.0, L=0.66, neck='crew'):
    cloth = cloth or K.mat('knit', slot='tint'); rib = rib or K.mat('rib', slot='tint'); m = dict(wn=0.088, ws=0.245 * wide, sd=0.050, wb=0.285 * wide, ah=0.245, L=L, wh=0.262 * wide, nf=0.090, nb=0.022, Ls=0.585, wc=0.100, b=0.185); T = Top(K, 'sweater', cloth, 'knit', seed, e, frames, m, side=side)
    T.ribs(rib, 0.060, 0.0018); T.ring(rib, 0.085 if neck == 'turtle' else 0.026, 0.0046, 0.12 if neck == 'turtle' else 0.3)
    if not side: T.label()
    return T.ready(tris, thick=0.0045, half=0.034)


def coat(K, seed=5, side=False, tris=2900, cloth=None, frames=130, e=0.030, L=1.10, kind='wool', lining=None, buttons=2, vee=0.42, short=False, trim=None, wide=1.0):      # a coat or a jacket with lapels: vee: how far down it is open, L: how long
    cloth = cloth or K.mat('coating', slot='tint'); lining = lining or K.paint('#3a3230', 0.32); m = dict(wn=0.078, ws=0.228 * wide, sd=0.042, wb=0.278 * wide, ah=0.260, L=L, wh=(0.300 if L > 0.9 else 0.272) * wide, nf=vee, nb=0.018, vee=True, Ls=0.615, wc=0.142 if L > 0.9 else 0.130, b=0.205)
    T = Top(K, 'coat', cloth, kind, seed, e, frames, m, side=side, w=0.200, thick=0.020, bow=0.012, y=0.06); S = T.S; edge = lambda v: m['wn'] * max(0, 1 + v / vee) ** 0.9; SM = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
    # its one front lies over the other: an edge from the lapels down to the hem
    x1 = -0.055; T.lay('front', [(x1, -L + 0.003), (0.030, -L + 0.003), (0.030, -vee - 0.005), (0.004, -vee + 0.012), (x1 * 0.5, -vee - 0.012), (x1, -vee - 0.050)], cloth, lambda u, v: 0.0040 * SM(0.028, -0.01, u) + 0.0006, name='edge', off=(4.0, 0))
    # lapels: turned back from the edge, with a notch where the collar meets them
    y0, w = -0.075, 0.088
    for s in (1, -1):
        P = [(s * 0.002, -vee + 0.004), (s * (edge(-vee * 0.55) + 0.050), -vee * 0.60), (s * (edge(y0 - 0.03) + w), y0 - 0.036), (s * (edge(y0) + w * 0.62), y0 - 0.006), (s * (edge(y0) + 0.010), y0 + 0.020), (s * edge(-vee * 0.42), -vee * 0.42), (s * edge(-vee * 0.72), -vee * 0.72)]
        T.lay('front', P if s > 0 else P[::-1], cloth, 0.0048, name='lapel', off=(4.6, 0.3 * s), puff=0.0022)
    T.collar(cloth, (edge(y0) + 0.066, y0 + 0.012), (0.128, -0.046), stand=0.034, front=0.016, back=0.056, far=0.056, fall=0.0060, roll=0.0085, start=max(1, round(len(T.C.at['front.neck']) * 0.34)), dip=0.066)
    bt = trim or K.paint('#2a211b', 0.32, coat=0.5)
    if not side:
        T.add += [button(K, S, 'front', 0.0, -vee - 0.030 - i * 0.115, r=0.0125 if L > 0.9 else 0.0095, mat=bt, lift=0.0068) for i in range(buttons)]
        for q in 'rl': T.add += [button(K, S, 'slv_' + q, -m['wc'] + 0.030, -m['Ls'] + 0.030 + i * 0.020, r=0.0070, mat=bt) for i in range(3)]
        T.label()
    yp = -L * 0.60 if L > 0.9 else -L * 0.70      # pockets with flaps
    for s in (1, -1): x0 = 0.105; P = [(s * x0, yp - 0.052), (s * (x0 + 0.150), yp - 0.044), (s * (x0 + 0.150), yp + 0.008), (s * x0, yp)]; T.lay('front', P if s > 0 else P[::-1], cloth, 0.0034, name='flap', off=(4.8, 0.2 * s))
    if L < 0.9: T.lay('front', [(0.085, -0.300), (0.180, -0.292), (0.180, -0.270), (0.085, -0.278)], cloth, 0.0030, name='welt', off=(4.9, 0))
    # the lining, seen through the neck: a second back, a little inside the first
    o = T.S.patch('back', [(-0.20, -0.42), (0.20, -0.42), (0.185, -0.07), (0.082, -0.020), (-0.082, -0.020), (-0.185, -0.07)], lining, -0.011, e=0.03, name='lining', rim=False, off=(8, 0)); o.data.flip_normals(); T.under.append(o)
    return T.ready(tris, 440, thick=0.0034, half=0.036, soft=0.05)


def blazer(K, **k): return coat(K, **dict(dict(L=0.75, vee=0.36, buttons=2, seed=6, cloth=K.mat('suiting', slot='tint'), tris=2700), **k))


def slip(K, seed=7, side=False, tris=2600, cloth=None, frames=130, e=0.028, L=1.02, kind='silk'):      # a slip dress: narrow above, cut on the bias, wide and full of folds below, on two thin straps
    cloth = cloth or K.mat('silk', slot='tint'); top = TOP - 0.215; xs, half, wh, w = 0.108, 0.205, 0.395, 0.195
    def outline(dip, up): return [('hem', curve((-wh, -L + 0.05), (-wh * 0.5, -L), (0, -L - 0.01), (wh * 0.5, -L), (wh, -L + 0.05))), ('s_r', curve((wh, -L + 0.05), (0.245, -0.42), (0.200, -0.17), (half, -0.030))), ('top_r', curve((half, -0.030), (0.155, -0.006), (xs, up))), ('neck', curve((xs, up), (xs * 0.5, up - dip * 0.55), (0, up - dip), (-xs * 0.5, up - dip * 0.55), (-xs, up))), ('top_l', curve((-xs, up), (-0.155, -0.006), (-half, -0.030))), ('s_l', curve((-half, -0.030), (-0.200, -0.17), (-0.245, -0.42), (-wh, -L + 0.05)))]
    C = Cut(e, seed); C.panel('front', outline(0.055, 0.022), lambda u, v: (u, -0.030, v + top)); C.panel('back', outline(0.020, -0.012), lambda u, v: (u, 0.030, v + top), (1.2, 0), -1); [C.sew('front.' + q, 'back.' + q) for q in ('s_r', 's_l')]
    o = C.mesh(); pins = {C.at[p + '.' + q][k] for p in ('front', 'back') for q, k in (('neck', 0), ('neck', -1))}; me = settle(o, frames, kind, pins=pins, each=drop(0.3, 8, 12), air=3.0); g = finish(C, me, 'slip', cloth, calm=1); bpy.data.objects.remove(o)
    T = Top.__new__(Top); T.K, T.C, T.g, T.S, T.add, T.seed, T.side, T.cloth = K, C, g, Skin(C, g), [], seed, side, cloth; h, T.parts = wooden(K, w, thick=0.010, bow=0, few=side); at = lambda p, k: C.coarse[C.new[C.at[p + '.neck'][k]]].copy()
    for k in (0, -1):      # the straps go up over the hanger, a little inside of its ends
        a, b = at('front', k), at('back', k); s = 1 if a.x > 0 else -1; x = s * 0.128; z = TOP - 0.060 * (0.128 / w) ** 1.35 + 0.0125; T.add.append(K.pipe('strap', [a, (a.x * 0.6 + x * 0.4, -0.022, (a.z + z) / 2), (x, -0.012, z - 0.012), (x, 0, z), (x, 0.012, z - 0.012), (b.x * 0.6 + x * 0.4, 0.022, (b.z + z) / 2), b], 0.0026, cloth, 4 if side else 6, res=2 if side else 4))
    for p in ('front', 'back'): T.add.append(K.pipe('edge', T.S.line(p, C.panels[p]['edges'][3][1], 0.0004, 0.02), 0.0016, cloth, 4, res=1))
    return T.ready(tris, 440, thick=0.0014, half=0.032)


def dress(K, seed=7, side=False, tris=2600, cloth=None, frames=130, e=0.028, L=1.08, kind='jersey'):      # a day dress with sleeves, narrow at the waist
    cloth = cloth or K.mat('cotton', slot='tint'); m = dict(wn=0.088, ws=0.205, sd=0.040, wb=0.250, ah=0.235, L=L, wh=0.370, nf=0.150, nb=0.018, vee=True, round_hem=0.03, Ls=0.40, wc=0.140, b=0.180); T = Top(K, 'dress', cloth, kind, seed, e, frames, m, side=side, w=0.195); T.ring(cloth, 0.009, 0.0016, 0.1, rows=4); [T.band('slv_' + q, -0.141, 0.141, -0.402, -0.375, cloth, 0.0016, name='cuff', off=(4.2, 0)) for q in 'rl']
    T.add.append(T.S.patch('front', [(-0.262, -0.440), (0.262, -0.440), (0.262, -0.412), (-0.262, -0.412)], cloth, 0.0020, name='belt', off=(4.4, 0))); T.add.append(T.S.patch('back', [(-0.262, -0.440), (0.262, -0.440), (0.262, -0.412), (-0.262, -0.412)], cloth, 0.0020, name='belt', off=(4.4, 0)))
    if not side: T.label()
    return T.ready(tris, 440, thick=0.0016, half=0.032)


def below(K, name, cloth, kind, seed, frames, e, outline, y=0.022, side=False, hold=0.17, z=-0.128, few=False, press=None):      # what hangs from its waistband, held by two clips: outline(sign) -> edges of a panel
    C = Cut(e, seed); C.panel('front', outline(1), lambda u, v: (u, -y * min(1, -v / 0.05), v + z)); C.panel('back', outline(-1), lambda u, v: (u, y * min(1, -v / 0.05), v + z), (1.3, 0), -1)
    for q in [n for n, _p in outline(1) if n.startswith('s_')]: C.sew('front.' + q, 'back.' + q)
    o = C.mesh(); pins = {i for p in ('front', 'back') for i in C.at[p + '.waist'] if abs(abs(o.data.vertices[i].co.x) - hold) < 0.016}
    me = settle(o, frames, kind, pins=pins, each=drop(0.3, 6, 10), air=2.0)
    if press:      # (put into it before it is made finer: how far out of the cloth)
        me.update()
        for i, v in enumerate(me.vertices): p = C.of[i]; h = press(p, C.uv[i][0] - C.panels[p]['off'][0], C.uv[i][1]); v.co += v.normal * h
    g = finish(C, me, name, cloth, calm=CALM.get(kind, 1 if press else 2)); bpy.data.objects.remove(o); T = Top.__new__(Top); T.K, T.C, T.g, T.S, T.add, T.seed, T.side, T.cloth = K, C, g, Skin(C, g), [], seed, side, cloth; T.parts = clipped(K, 0.19, z + 0.012, hold, few=side); return T


def trousers(K, seed=8, side=False, tris=2300, cloth=None, kind='wool', frames=100, e=0.029, L=1.04, waist=0.205, hip=0.262, knee=0.150, foot=0.128, jeans=False):
    cloth = cloth or K.mat('suiting', slot='tint'); cr = 0.285      # cr: how deep the crotch is
    def outline(s): c = 0.055 if s > 0 else 0.075; return [('hem_l', [(-0.012 - foot * 2 + 0.03, -L), (-0.012, -L)]), ('s_in_l', curve((-0.012, -L), (-0.006, -0.62), (0, -cr), n=16)), ('s_in_r', curve((0, -cr), (0.006, -0.62), (0.012, -L), n=16)), ('hem_r', [(0.012, -L), (0.012 + foot * 2 - 0.03, -L)]), ('s_out_r', curve((0.012 + foot * 2 - 0.03, -L), (knee * 1.72, -0.60), (hip, -0.22), (waist, 0), n=12)), ('waist', [(waist, 0), (-waist, 0)]), ('s_out_l', curve((-waist, 0), (-hip, -0.22), (-knee * 1.72, -0.60), (0.012 - foot * 2 + 0.006, -L), n=12))]
    def crease(p, u, v): a = abs(u) - (0.012 + foot - 0.015); return 0.0 if jeans or v > -0.10 else 0.0085 * max(0, 1 - abs(a) / 0.055) ** 1.3 * min(1, (-0.10 - v) / 0.15)
    T = below(K, 'trousers', cloth, kind, seed, frames, e, outline, side=side, hold=0.15, press=crease); w = waist + 0.004
    for p in ('front', 'back'): T.band(p, -w, w, -0.040, 0.002, cloth, 0.0020, name='waistband', off=(4.0, 0))
    if not side:
        T.lay('front', [(-0.004, -0.165), (0.016, -0.150), (0.024, -0.042), (-0.004, -0.042)], cloth, 0.0016, name='fly', off=(4.3, 0)); T.add.append(button(K, T.S, 'front', 0.008, -0.020, r=0.0085 if jeans else 0.007, mat=K.paint('#a8794a', 0.35, 1.0) if jeans else K.paint('#2a2522', 0.35, coat=0.5), lift=0.0042))
        for p, xs in (('front', (-0.12, 0.12)), ('back', (-0.13, 0, 0.13))): [T.band(p, x - 0.006, x + 0.006, -0.046, 0.006, cloth, 0.0040, name='loop', off=(4.4, x)) for x in xs]
        if jeans:
            for s in (1, -1): P = [(s * 0.055, -0.225), (s * 0.120, -0.245), (s * 0.185, -0.225), (s * 0.190, -0.095), (s * 0.050, -0.095)]; T.lay('back', P if s > 0 else P[::-1], cloth, 0.0020, name='pocket', off=(4.6, s * 0.3))
    return T.ready(tris, 440, thick=0.0026, deep=0.02, half=0.030, soft=0.04)


def skirt(K, seed=9, side=False, tris=2100, cloth=None, kind='silk', frames=120, e=0.028, L=0.74, waist=0.180, wide=0.42, pleats=0):
    cloth = cloth or K.mat('silk', slot='tint')
    def outline(s): return [('hem', curve((-wide, -L + 0.05), (-wide * 0.5, -L), (0, -L - 0.012), (wide * 0.5, -L), (wide, -L + 0.05))), ('s_r', curve((wide, -L + 0.05), (waist + 0.075, -0.20), (waist, 0))), ('waist', [(waist, 0), (-waist, 0)]), ('s_l', curve((-waist, 0), (-waist - 0.075, -0.20), (-wide, -L + 0.05)))]
    T = below(K, 'skirt', cloth, kind, seed, frames, e, outline, side=side, hold=0.145); w = waist + 0.004; [T.band(p, -w, w, -0.036, 0.002, cloth, 0.0018, name='waistband', off=(4.0, 0)) for p in ('front', 'back')]; return T.ready(tris, 440, thick=0.0016, half=0.030)


def folded(K, seed=11, side=False, cloth=None, rib=None, w=0.285, d=0.335, high=0.056, parts=2, roll=True, neck=0.024, kind=None, jeans=False):      # folded as in a store: the sides behind, then over once (or twice): its round fold looks to -y, its neck lies on top at the back; 0, 0, 0 is the middle of its foot. parts: how many layers one sees at the sides; roll: in front they are one round edge
    from mathutils import noise
    cloth = cloth or K.mat('knit', slot='tint'); r = random.Random(seed); t = high / parts; wob = lambda p, s, k: noise.noise(Vector((p[0] * s + seed, p[1] * s, p[2] * s * 1.6))) * k; ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
    ns, nt, ny, nb = (parts * 3 + 1, 3, 2, 1) if side else (parts * 5 + 1, 8, 6, 3); R = high * 0.46; lean = [r.uniform(-0.0035, 0.0035) for _ in range(parts)]
    def edge(z, c):      # how far a side is drawn in at that height: two (three) round edges with a crease between them, or one
        k = min(parts - 1, int(z / t)); q = min(1, abs((z - (k + 0.5) * t) / (t / 2))); lobes = t * 0.52 * (1 - math.sqrt(1 - q ** 2.6)) + lean[k] * (1 - q); q = min(1, abs((z - high / 2) / (high / 2))); return lobes * c + (1 - c) * high * 0.42 * (1 - math.sqrt(1 - q ** 2.4))
    ys = [(-d / 2 + R * (1 - math.cos(a)), math.sin(a)) for a in (math.radians(v) for v in ((6, 40, 90) if side else (4, 20, 38, 58, 90)))] + [(-d / 2 + R + (d - R - 0.012) * (i + 1) / ny, 1.0) for i in range(ny)] + [(d / 2 - 0.004, 0.94), (d / 2, 0.80)]
    V, F, uv = [], [], []; go = 0; last = None
    for y, s in ys:
        c = ease((y + d / 2 - 0.004) / 0.11) if roll else 0.35 + 0.65 * ease((y + d / 2) / 0.05); half = w / 2 - (1 - s) * 0.010; loop = []
        side_ = [high * (0.5 - 0.5 * math.cos(math.pi * k / (ns - 1))) if parts == 1 else high * k / (ns - 1) for k in range(ns)]
        loop += [(half - edge(z, c), z) for z in side_]; top = half - edge(high, c); loop += [(top - 2 * top * k / (nt + 1), high) for k in range(1, nt + 1)]; loop += [(-(half - edge(z, c)), z) for z in reversed(side_)]; low = half - edge(0, c); loop += [(-low + 2 * low * k / (nb + 1), 0.0) for k in range(1, nb + 1)]
        go += math.dist((y, s * high / 2), last) if last else 0; last = (y, s * high / 2); u = 0; before = None
        for x, z in loop:
            z = high / 2 + (z - high / 2) * s; dome = 0.0032 * (1 - (2 * x / w) ** 2) * (1 - (2 * y / d) ** 2) * (z / high) - 0.0026 * ease((-y - d * 0.30) / (d * 0.2)) * (z / high); p = (x + wob((x, y, z), 14, 0.0040), y + wob((x + 3, y, z), 13, 0.0036), max(0.0, z + dome + wob((x, y + 5, z), 17, 0.0034) * min(1, z / 0.01) + (0 if side else wob((x, y, z + 7), 48, 0.0011)) * min(1, z / 0.01)))
            u += math.dist(p, before) if before and abs(p[1] - before[1]) < 0.02 else 0; before = p; V.append(p); uv.append((u, go))
    m = 2 * ns + nt + nb; F = [(a * m + k, a * m + (k + 1) % m, (a + 1) * m + (k + 1) % m, (a + 1) * m + k) for a in range(len(ys) - 1) for k in range(m) if k < m - nb - 1 or a < (3 if side else 5)] + [tuple(range(m))[::-1], tuple((len(ys) - 1) * m + k for k in range(m))]
    g = solid('folded', V, F, uv, cloth); me = g.data
    if sum(p.normal.z * p.area for p in me.polygons if p.center.z > high * 0.8) < 0: me.flip_normals()
    K.smooth(g, 70); add = []; up = lambda x, y: high + 0.0032 * (1 - (2 * x / w) ** 2) * (1 - (2 * y / d) ** 2)
    if neck and not side:      # the neck: a band round a hollow in which one sees the inside of the back, with its label
        cy, a, b = d / 2 + 0.004, 0.088, 0.066; n = 22; A = [(math.pi * (1 + i / (n - 1))) for i in range(n)]; prof = [(-0.5, 0.0006), (-0.42, 0.0036), (0, 0.0050), (0.42, 0.0038), (0.5, 0.0004)]; V, F, uv = [], [], []; q = len(prof)
        for i, x in enumerate(A):
            c, s = math.cos(x), math.sin(x); no = Vector((c * b, s * a, 0)).normalized()
            for k, (o, h) in enumerate(prof): px, py = a * c + no.x * o * neck, cy + b * s + no.y * o * neck; V.append((px, py, up(px, py) + h + wob((px, py, 0), 20, 0.0012))); uv.append((i / (n - 1) * 0.40, 7 + (o + 0.5) * neck))
        F = [(i * q + k, i * q + k + 1, (i + 1) * q + k + 1, (i + 1) * q + k) for i in range(n - 1) for k in range(q - 1)]; o = solid('band', V, F, uv, rib or K.mat('rib', slot='tint')); add.append(o)
        if sum(p.normal.z for p in o.data.polygons) < 0: o.data.flip_normals()
        deep = K.mat(json_lib(cloth), slot='tint', tint='#9c9c9c'); m = 9; V = [(a * 0.90 * c * f, cy + b * 0.88 * s * f - 0.0005, high + 0.0044 - 0.0008 * (1 - f)) for f in (1, 0.5) for c, s in ((math.cos(x), math.sin(x)) for x in (math.pi * (1 + i / (m - 1)) for i in range(m)))]; F = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)] + [tuple(range(m, 2 * m))]; o = solid('inside', V, F, [(x, y + 3) for x, y, _z in V], deep); add.append(o)
        if sum(p.normal.z for p in o.data.polygons) < 0: o.data.flip_normals()
        add.append(K.box('label', -0.021, cy - 0.034, high + 0.0046, 0.021, cy - 0.015, high + 0.0058, K.paint('#efe9dd', 0.6)))
    if jeans and not side:      # a back pocket and the patch of leather on the waistband
        z = high + 0.0016; P = [(0.030, -0.075), (0.105, -0.092), (0.180, -0.075), (0.186, 0.062), (0.024, 0.062)]; P = [(x - 0.075, y) for x, y in P]; n = len(P); V = [(x, y, up(x, y) + 0.0002 + h) for h in (0.0, 0.0024) for x, y in P]; o = solid('pocket', V, [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [(x, y + 5) for x, y in P] * 2, cloth); add.append(o); o.data.polygons[0].normal.z < 0 and o.data.flip_normals()
        add += [K.box('patch', -0.128, 0.096, up(-0.09, 0.11) + 0.0002, -0.058, 0.140, up(-0.09, 0.11) + 0.0030, K.mat('leather', tint='#a0713f')), K.box('seam', -w / 2 + 0.012, 0.084, up(0, 0.084) - 0.0004, w / 2 - 0.012, 0.0875, up(0, 0.084) + 0.0010, K.paint('#b98a4a', 0.7))]
    o = join('prop', [g] + add); lo = min(v.co.z for v in o.data.vertices); [setattr(v.co, 'z', v.co.z - lo) for v in o.data.vertices]; return o


def json_lib(m):      # which surface of the library a material is
    import json
    return json.loads(m['room']).get('lib', 'jersey')


def hoodie(K, seed=13, side=False, tris=2900, cloth=None, rib=None, frames=150, e=0.027, L=0.68):      # a sweatshirt with a hood that falls down behind the hanger
    cloth = cloth or K.mat('jersey', slot='tint'); rib = rib or K.mat('rib', slot='tint'); m = dict(wn=0.092, ws=0.245, sd=0.050, wb=0.290, ah=0.250, L=L, wh=0.265, nf=0.080, nb=0.022, Ls=0.590, wc=0.102, b=0.190)
    def hood(C):
        S = [('base', curve((0.0, 0.0), (0.12, -0.012), (0.235, 0.010))), ('back', curve((0.235, 0.010), (0.275, 0.130), (0.255, 0.270), (0.160, 0.350), (0.0, 0.345))), ('open', [(0.0, 0.345), (0.0, 0.0)])]
        for s, n in ((1, 'r'), (-1, 'l')): C.panel('hood_' + n, S, lambda u, v, s=s: (s * (0.085 * math.sin(min(1.0, u / 0.235) * math.pi) ** 0.5 + 0.004), -0.075 + u * 0.75 + v * 0.62, TOP + 0.004 + v * 0.55), (4.2 if s > 0 else 4.8, 0), -s)
        C.sew('hood_r.back', 'hood_l.back'); C.chain([('front.neck', 0.5, 0.0), ('back.neck', 0.0, 0.5)], ['hood_r.base']); C.chain([('front.neck', 0.5, 1.0), ('back.neck', 1.0, 0.5)], ['hood_l.base'])
    T = Top(K, 'hoodie', cloth, 'knit', seed, e, frames, m, side=side, extra=hood); T.ribs(rib, 0.060, 0.0018)
    if not side: P = [(-0.165, -L + 0.062), (0.165, -L + 0.062), (0.165, -L + 0.120), (0.108, -L + 0.250), (-0.108, -L + 0.250), (-0.165, -L + 0.120)]; T.lay('front', P, cloth, 0.0030, name='pouch', off=(5.4, 0)); T.add += [K.pipe('cord', T.S.line('front', [(s * 0.034, -0.078), (s * 0.040, -0.160), (s * 0.036, -0.255 - 0.02 * s)], 0.0044, 0.02), 0.0024, K.paint('#e9e5db', 0.8), 6, res=2) for s in (1, -1)]
    return T.ready(tris, 440, thick=0.0036, half=0.036)


def trucker(K, seed=14, side=False, tris=3400, cloth=None):      # a denim jacket: it hangs as the zipped one does (the same cut, so it need not fall again), with a collar that lies down, buttons of copper, two pockets with flaps, and the seams that run down from them
    cloth = cloth or K.mat('denim_raw', slot='tint'); m = dict(wn=0.084, ws=0.238, sd=0.046, wb=0.290, ah=0.255, L=0.68, wh=0.280, nf=0.070, nb=0.020, Ls=0.600, wc=0.108, b=0.198); T = Top(K, 'jacket', cloth, 'nylon', seed, 0.027, 130, m, side=side, w=0.205); L, wh = 0.68, 0.280
    thread, copper = K.paint('#b87f3e', 0.75), K.paint('#a8683c', 0.34, 1.0); seam = lambda a, b, w=0.0011: T.lay('front', [(a[0] - w, a[1]), (b[0] - w, b[1]), (b[0] + w, b[1]), (a[0] + w, a[1])], thread, 0.0013, name='seam', off=(5.4, a[0]))
    T.collar(cloth, (0.066, -0.070 - 0.066), (0.116, -0.074)); [T.band(p, -wh - 0.001, wh + 0.001, -L - 0.002, -L + 0.044, cloth, 0.0024, name='waist', off=(4.4, 0)) for p in ('front', 'back')]; [T.band('slv_' + q, -0.109, 0.109, -0.602, -0.548, cloth, 0.0022, name='cuff', off=(4.2, 0)) for q in 'rl']
    T.band('front', -0.019, 0.019, -L + 0.004, -0.074, cloth, 0.0020, name='strip', off=(4.0, 0))
    if not side:
        T.add += [button(K, T.S, 'front', 0, -0.105 - i * 0.107, r=0.0085, mat=copper, lift=0.0044) for i in range(6)] + [button(K, T.S, 'slv_' + q, -0.09, -0.575, r=0.0075, mat=copper, lift=0.0040) for q in 'rl']; T.label()
        for s in (1, -1):
            x0, x1, y = 0.052, 0.172, -0.246; T.lay('front', [(s * x0, y - 0.030), (s * (x0 + x1) / 2, y - 0.048), (s * x1, y - 0.030), (s * x1, y), (s * x0, y)][::s], cloth, 0.0026, name='flap', off=(4.6, s * 0.2)); T.add.append(button(K, T.S, 'front', s * (x0 + x1) / 2, y - 0.034, r=0.0075, mat=copper, lift=0.0046))
            seam((s * 0.060, y - 0.034), (s * 0.046, -L + 0.044)); seam((s * 0.164, y - 0.034), (s * 0.122, -L + 0.044)); T.band('front', *sorted((s * 0.022, s * 0.236)), y + 0.0010, y + 0.0034, thread, 0.0014, name='seam', off=(5.6, 0))
        [T.band('front', x - 0.0009, x + 0.0009, -L + 0.046, -0.080, thread, 0.0029, name='seam', off=(5.7, 0)) for x in (-0.0165, 0.0165)]; T.band('back', -0.236, 0.236, -0.1500, -0.1476, thread, 0.0014, name='seam', off=(5.8, 0))
    return T.ready(tris, 460, thick=0.0030, half=0.034, soft=0.045)


def jacket(K, seed=14, side=False, tris=2800, cloth=None, rib=None, frames=130, e=0.027, L=0.68, down=False, kind='nylon', dark=None, metal=None):      # a zipped jacket with a stand-up collar. down: quilted and filled
    cloth = cloth or K.mat('nylon', slot='tint'); rib = rib or K.mat('rib', slot='tint'); dark = dark or K.paint('#1c1d20', 0.6); m = dict(wn=0.084, ws=0.238, sd=0.046, wb=0.290, ah=0.255, L=L, wh=0.280, nf=0.070, nb=0.020, Ls=0.600, wc=0.108, b=0.198); T = Top(K, 'jacket', cloth, kind, seed, e, frames, m, side=side, w=0.205)
    if down:      # every quilted row bulges between its seams
        me = T.g.data; me.update(); uv, of = me.uv_layers['uv'].data, {}
        for p in me.polygons:
            for li in p.loop_indices: of[me.loops[li].vertex_index] = uv[li].uv[1]
        no = [v.normal.copy() for v in me.vertices]
        for v in me.vertices: q = (of.get(v.index, 0) / 0.082) % 1; v.co += no[v.index] * (0.0165 * (4 * q * (1 - q)) ** 0.6 - 0.002)
        T.S = Skin(T.C, T.g); T.ring(cloth, 0.070, 0.012, 0.05)
    else: T.ribs(rib, 0.055, 0.0018); T.ring(rib, 0.055, 0.0040, 0.10)
    z = 0.0105 if down else 0.0016; T.band('front', -0.0085, 0.0085, -L + 0.004, -0.070, dark, z, name='tape', off=(5.0, 0)); T.band('front', -0.0024, 0.0024, -L + 0.004, -0.070, metal or K.paint('#b9bcc0', 0.3, 1.0), z + 0.0016, name='zip', off=(5.1, 0))
    if not side: [T.lay('front', [(s * 0.150 - 0.004, -L + 0.110), (s * 0.150 + 0.004, -L + 0.110), (s * 0.120 + 0.004, -L + 0.270), (s * 0.120 - 0.004, -L + 0.270)], dark, z + 0.0004, name='pocket', off=(5.2, s * 0.2)) for s in (1, -1)]
    return T.ready(tris, 620 if down else 460, thick=0.0030, half=0.042 if down else 0.034, soft=0.06 if down else 0.045)


def puffer(K, **k): return jacket(K, **dict(dict(down=True, seed=15, L=0.70, e=0.024, tris=4600), **k))
