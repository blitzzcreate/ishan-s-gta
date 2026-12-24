# Baking and looking without a renderer. The light mesh sends a ray inward from each dot of its picture; where that meets the dish built in full, the surface there is worked out by plain arithmetic (stove.Surf.look).
# Shade: a dozen rays from that spot into the open. Then a small painter of its own shows the light mesh in the light of a real restaurant, through the film curve of the game.
from oven import *; from stove import _box

def rays(T, O, D, far):      # many rays at once: T a tree, O, D n x 3, far a number or n. -> distance (inf: nothing), face, whether the face was seen from behind
    n = len(O); d = np.full(n, np.inf, np.float32); f = np.full(n, -1, np.int64); b = np.zeros(n, bool); cast = T.ray_cast; far = np.broadcast_to(np.asarray(far, float), (n,))
    for s in range(0, n, 20000):
        o, v, m = O[s:s + 20000].tolist(), D[s:s + 20000].tolist(), far[s:s + 20000].tolist()
        for i, (p, q, l) in enumerate(zip(o, v, m), s):
            c, nn, k, t = cast(p, q, l)
            if k is not None: d[i] = t; f[i] = k; b[i] = nn[0] * q[0] + nn[1] * q[1] + nn[2] * q[2] > 0
    return d, f, b

def blocked(T, O, D, far):      # only whether something is there
    cast = T.ray_cast; r = np.empty(len(O), bool)
    for s in range(0, len(O), 20000): r[s:s + 20000] = [cast(p, q, far)[2] is not None for p, q in zip(O[s:s + 20000].tolist(), D[s:s + 20000].tolist())]
    return r

def tree(V, F): me = shape('tree', V, F); o = bpy.data.objects.new('tree', me); bpy.context.scene.collection.objects.link(o); T = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return T

def corners(me):      # a mesh of Blender as triangles: points, for each triangle its three points, normals and picture coordinates, its surface
    me.calc_loop_triangles(); m = len(me.loop_triangles); L = np.empty(m * 3, np.int32); me.loop_triangles.foreach_get('loops', L); V = np.empty(m * 3, np.int32); me.loop_triangles.foreach_get('vertices', V); P = np.empty(m, np.int32); me.loop_triangles.foreach_get('polygon_index', P); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); no = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', no); uv = np.zeros(len(me.loops) * 2, np.float32)
    if me.uv_layers: (me.uv_layers.get('uv') or me.uv_layers[0]).data.foreach_get('uv', uv)
    mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); L, V = L.reshape(-1, 3), V.reshape(-1, 3); return dict(P=co.reshape(-1, 3)[V].astype(np.float32), N=no.reshape(-1, 3)[L], U=uv.reshape(-1, 2)[L], V=V, face=P, mat=mi[P])

def raster(U, w, h, Z=None, eps=0.35):      # the dots (w x h) that triangles cover: U m x 3 x 2 in dots. -> y, x, which triangle, its three weights (m x 3). With Z (m x 3: 1 / distance): only the nearest
    X, Y, I, B = [], [], [], []; zb = np.zeros((h, w), np.float32) if Z is not None else None; at = np.full((h, w), -1, np.int64) if Z is not None else None; W = np.zeros((h, w, 3), np.float32) if Z is not None else None
    lo = np.maximum(0, np.floor(U.min(1) - 0.5 - eps)).astype(int); hi = np.ceil(U.max(1) - 0.5 + eps).astype(int); a, b, c = U[:, 0], U[:, 1], U[:, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); L = np.sqrt(np.maximum(((b - a) ** 2).sum(1), np.maximum(((c - a) ** 2).sum(1), ((c - b) ** 2).sum(1))))
    for i in range(len(U)):
        if abs(D[i]) < 1e-9 or (Z is not None and D[i] > 0): continue      # (seen from behind: left out, in the painting)
        x0, y0, x1, y1 = lo[i, 0], lo[i, 1], min(hi[i, 0], w - 1), min(hi[i, 1], h - 1)
        if x1 < x0 or y1 < y0: continue
        gx = np.arange(x0, x1 + 1) + 0.5; gy = (np.arange(y0, y1 + 1) + 0.5)[:, None]; k = 1 / D[i]; w1 = ((gx - a[i, 0]) * (c[i, 1] - a[i, 1]) - (gy - a[i, 1]) * (c[i, 0] - a[i, 0])) * k; w2 = ((b[i, 0] - a[i, 0]) * (gy - a[i, 1]) - (b[i, 1] - a[i, 1]) * (gx - a[i, 0])) * k; w0 = 1 - w1 - w2; e = eps * L[i] * abs(k); m = (w0 >= -e) & (w1 >= -e) & (w2 >= -e)
        if not m.any(): continue
        if Z is None: y, x = np.nonzero(m); X.append(x + x0); Y.append(y + y0); I.append(np.full(len(x), i)); B.append(np.stack([w0[m], w1[m], w2[m]], 1))
        else: z = w0 * Z[i, 0] + w1 * Z[i, 1] + w2 * Z[i, 2]; s = zb[y0:y1 + 1, x0:x1 + 1]; m &= z > s; s[m] = z[m]; at[y0:y1 + 1, x0:x1 + 1][m] = i; q = W[y0:y1 + 1, x0:x1 + 1]; q[m] = np.stack([w0[m], w1[m], w2[m]], 1)
    if Z is not None: return zb, at, W
    return (np.concatenate(Y), np.concatenate(X), np.concatenate(I), np.concatenate(B)) if X else (np.zeros(0, int), np.zeros(0, int), np.zeros(0, int), np.zeros((0, 3)))

def pic(path, data=False):      # a picture from a file: rows from below up, linear unless data
    from PIL import Image; a = np.asarray(Image.open(path).convert('RGB'))[::-1].astype(np.float32) / 255; return a if data else np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).astype(np.float32)
def tap(a, u, v, wrap=True):      # reads a picture between its dots
    h, w = a.shape[:2]; x, y = u * w - 0.5, v * h - 0.5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); s, t = (x - i)[:, None], (y - j)[:, None]; W = (lambda k, n: k % n) if wrap else (lambda k, n: np.clip(k, 0, n - 1)); g = lambda jj, ii: a[W(jj, h), W(ii, w)].reshape(len(u), -1); return (g(j, i) * (1 - s) + g(j, i + 1) * s) * (1 - t) + (g(j + 1, i) * (1 - s) + g(j + 1, i + 1) * s) * t

class Scanned:      # a photographed thing: its surface is in pictures of its own
    def __init__(s, m):
        s.col = s.nor = s.arm = None
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image: p = bpy.path.abspath(n.image.filepath); k = 'nor' if '_nor' in p else 'arm' if '_arm' in p or '_rough' in p else 'col'; setattr(s, k, pic(p, k != 'col')); s.single = '_rough' in p
        s.mul = np.array(m['mul'][:], np.float32) if 'mul' in m else 1.0      # (a photographed roll baked a little darker)
    def look(s, c): a = tap(s.arm, *c.uv.T)[:, 0 if s.single else 1] if s.arm is not None else np.full(c.n, 0.5, np.float32); return tap(s.col, *c.uv.T) * s.mul, a, np.zeros(c.n, np.float32), np.full(c.n, 0.3, np.float32)

class Plain:
    def __init__(s, m): q = json.loads(m['room']) if 'room' in m else {}; s.c, s.r = np.array(lin(q.get('color', '#808080')), np.float32), q.get('rough', 0.5)
    def look(s, c): return np.broadcast_to(s.c, (c.n, 3)), np.full(c.n, s.r, np.float32), np.zeros(c.n, np.float32), np.zeros(c.n, np.float32)

class Full:      # things in full, joined for the rays: which face is of which thing, and all that is known at its points
    def __init__(g, obs):
        g.O, V, F, k = [], [], [], 0; g.start = [0]
        for o in obs:
            me = o.data; W = np.array(o.matrix_world, np.float32); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); f = faces(me); w = co @ W[:3, :3].T + W[:3, 3]; no = np.empty(len(me.vertices) * 3, np.float32); me.vertex_normals.foreach_get('vector', no); mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); g.O.append(dict(o=o, me=me, co=co, no=no.reshape(-1, 3) @ W[:3, :3].T, f=f, mi=mi)); V.append(w); F.append(f + k); k += len(w); g.start.append(g.start[-1] + len(f))
        g.V, g.F = np.concatenate(V), np.concatenate(F); g.T = tree(g.V, g.F)
    def at(g, i, j, P):      # thing i, its faces j, the places P in space: weights of the four corners of the face
        f = g.F[g.start[i] + j]; a, b, c, d = (g.V[f[:, k]] for k in range(4))
        def w3(a, b, c): e, h, q = b - a, c - a, P - a; ee, eh, hh, qe, qh = (e * e).sum(1), (e * h).sum(1), (h * h).sum(1), (q * e).sum(1), (q * h).sum(1); D = ee * hh - eh * eh; D = np.where(np.abs(D) < 1e-24, 1e-24, D); v, w = (hh * qe - eh * qh) / D, (ee * qh - eh * qe) / D; return np.stack([1 - v - w, v, w], 1)
        x, y = w3(a, b, c), w3(a, c, d); s = (x.min(1) >= y.min(1)) | (f[:, 2] == f[:, 3]); W = np.where(s[:, None], np.stack([x[:, 0], x[:, 1], x[:, 2], 0 * x[:, 0]], 1), np.stack([y[:, 0], 0 * y[:, 0], y[:, 1], y[:, 2]], 1)); W = np.clip(W, 0, 1); return W / W.sum(1, keepdims=True)

def surface(m, S={}):
    if m.name not in S: S[m.name] = SURF[m.name] if m.name in SURF and SURF[m.name].rec else Scanned(m) if any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) else Plain(m)
    return S[m.name]

def slivers(U, n, y, x, tri, w):      # triangles so narrow that no dot of the picture has its middle in them get a few dots all the same, along their longest side, where nobody else has one: or they would show the color of whatever lies beside them
    m = np.setdiff1d(np.arange(len(U)), tri)
    if not len(m): return y, x, tri, w
    q = U[m]; e = np.argmax(np.stack([np.linalg.norm(q[:, (i + 1) % 3] - q[:, i], axis=1) for i in range(3)], 1), 1); t = np.linspace(0.04, 0.96, 12); W = np.zeros((len(m), 12, 3), np.float32); k = np.arange(len(m)); W[k, :, e] = 0.92 * (1 - t); W[k, :, (e + 1) % 3] = 0.92 * t; W[k, :, (e + 2) % 3] = 0.08; p = np.einsum('ijk,ikl->ijl', W, q).reshape(-1, 2); X, Y = np.clip(p[:, 0].astype(int), 0, n - 1), np.clip(p[:, 1].astype(int), 0, n - 1); y, x, tri, w = np.concatenate([y, Y]), np.concatenate([x, X]), np.concatenate([tri, np.repeat(m, 12)]), np.concatenate([w, W.reshape(-1, 3)]); first = np.sort(np.unique(y.astype(np.int64) * n + x, return_index=True)[1]); return y[first], x[first], tri[first], w[first]

def bake(d, n_rays=12, far=45, shade=0.8, gain=1.0, only=None, where=None):      # only: these stages (while one tries things out); where: a folder for the pictures, if they are not for the library yet
    t0 = time.time()
    if not d.L: return      # (nothing but plain things)
    if not getattr(d, 'wrapped', False): d.cull(); d.wrap()
    n = d.size; col = np.zeros((n, n, 3), np.float32); nor = np.zeros((n, n, 3), np.float32); rgh = np.zeros((n, n), np.float32); hgt = np.zeros((n, n), np.float32); ids = np.full((n, n), -1, np.int64); tsz = np.ones((n, n), np.float32); sss = np.zeros((n, n), np.float32); mask = np.zeros((n, n), bool); m2 = n // 2; aoP = np.zeros((m2, m2, 3), np.float32); aoN = np.zeros((m2, m2, 3), np.float32); aoM = np.zeros((m2, m2), bool); ao = np.ones((m2, m2), np.float32); miss = 0; tot = 0; ident = 0; bpy.context.view_layer.update()
    for st in d.stages:
        L = [q for q in d.L if q['stages'][0] == st and not q['borrow'] and 'of' not in q]
        if not L or (only is not None and st not in only and st != '_x' and not any(z in only for q in L for z in q['stages'])): continue
        hi = [o for o in d.C['hi'].objects if on(o, st)]; full = {}
        for q in L:
            me = d.mesh([q], 'raster'); c = corners(me); bpy.data.meshes.remove(me); fi = 1 if q.get('flat') or getattr(d, 'draft', 0) else int(q.get('aa', 1)); y, x, tri, w = slivers(c['U'] * n * fi, n * fi, *raster(c['U'] * n * fi, n * fi, n * fi)); tot += len(y)      # (fi: so many looks each way for one dot, where a lot happens within it)
            if not len(y): continue
            P = np.einsum('ij,ijk->ik', w, c['P'][tri]); N = unit(np.einsum('ij,ijk->ik', w, c['N'][tri])).astype(np.float32); e1, e2, u1, u2 = c['P'][:, 1] - c['P'][:, 0], c['P'][:, 2] - c['P'][:, 0], c['U'][:, 1] - c['U'][:, 0], c['U'][:, 2] - c['U'][:, 0]; D = u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]; k = (1 / np.where(np.abs(D) < 1e-14, 1e-14, D))[:, None]; Tt, Bt = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) * k, (e2 * u1[:, :1] - e1 * u2[:, :1]) * k; size = np.sqrt(np.linalg.norm(np.cross(e1, e2), axis=1) / np.maximum(np.abs(D), 1e-14)) / n / MM
            T = Tt[tri]; T = unit(T - N * (T * N).sum(1, keepdims=True)); B = np.cross(N, T) * np.sign((np.cross(N, T) * Bt[tri]).sum(1, keepdims=True) + 1e-12)
            if q.get('flat'): cc, rr = q['flat']; col[y, x] = lin(cc); rgh[y, x] = rr; nor[y, x] = (0, 0, 1); mask[y, x] = True; ids[y, x] = -2; Ph, Nh, ok = P, N, np.ones(len(y), bool)
            else:
                key = tuple(sorted(o.name for o in q['src'])) if q['src'] else None
                if key not in full: full[key] = Full(q['src'] or hi)
                g = full[key]; dist, f, back = rays(g.T, P + N * q['out'] * MM, -N, (q['out'] + q['deep']) * MM); Ph = P + N * (q['out'] * MM - np.where(f >= 0, dist, 0)[:, None])
                for i in np.where(f < 0)[0]:      # (a dot that meets nothing takes the nearest place there is)
                    c0, _, k0, _ = g.T.find_nearest(P[i].tolist(), (q['deep'] + 4) * MM)
                    if k0 is not None: Ph[i] = c0; f[i] = k0; miss += 1
                ok = f >= 0; y, x, tri, P, N, T, B, f, back, Ph = (z[ok] for z in (y, x, tri, P, N, T, B, f, back, Ph)); Nh = np.zeros_like(N); which = np.searchsorted(g.start, f, 'right') - 1; cq, rq, hq, sq, iq = np.zeros((len(y), 3), np.float32), np.zeros(len(y), np.float32), np.zeros(len(y), np.float32), np.zeros(len(y), np.float32), np.zeros(len(y), np.int64)
                for i in np.unique(which):
                    O = g.O[i]; a = np.where(which == i)[0]; j = f[a] - g.start[i]; W = g.at(i, j, Ph[a]); V4 = O['f'][j]; nh = unit(np.einsum('ij,ijk->ik', W, O['no'][V4])).astype(np.float32); nh = np.where(back[a][:, None], -nh, nh); Nh[a] = nh; loc = np.einsum('ij,ijk->ik', W, O['co'][V4]) / MM; attr = {}
                    for z in O['me'].attributes:
                        if z.domain != 'POINT' or z.name in ('position', 'tone') or z.name.startswith('.'): continue
                        if z.data_type == 'FLOAT': b = np.empty(len(O['co']), np.float32); z.data.foreach_get('value', b); attr[z.name] = (W * b[V4]).sum(1)
                        elif z.data_type == 'FLOAT_COLOR': b = np.empty(len(O['co']) * 4, np.float32); z.data.foreach_get('color', b); attr[z.name] = np.einsum('ij,ijk->ik', W, b.reshape(-1, 4)[:, :3][V4])
                    for mi in np.unique(O['mi'][j]):
                        s = O['mi'][j] == mi; m = O['me'].materials[mi]; fine = float(np.median(size[tri[a[s]]])); S = surface(m); c_ = Points(loc[s], {k: v[s] for k, v in attr.items()}, nh[s], Ph[a[s]] / MM, fine * 1.5 / fi)
                        if isinstance(S, Scanned):      # (its picture coordinates are at the corners of its faces, and its relief is a picture as well)
                            uvl = np.empty(len(O['me'].loops) * 2, np.float32); O['me'].uv_layers[0].data.foreach_get('uv', uvl); uvl = uvl.reshape(-1, 2); ls = np.empty(len(O['me'].polygons), np.int32); O['me'].polygons.foreach_get('loop_start', ls); lt = np.empty(len(O['me'].polygons), np.int32); O['me'].polygons.foreach_get('loop_total', lt); jj = j[s]; li = ls[jj][:, None] + np.minimum(np.arange(4)[None], lt[jj][:, None] - 1); Uc = uvl[li]; c_.uv = np.einsum('ij,ijk->ik', W[s], Uc)
                            if S.nor is not None: Vc = O['co'][V4[s]]; R3 = np.array(O['o'].matrix_world, np.float32)[:3, :3]; e, h_ = (Vc[:, 1] - Vc[:, 0]) @ R3.T, (Vc[:, 2] - Vc[:, 0]) @ R3.T; ua, ub = Uc[:, 1] - Uc[:, 0], Uc[:, 2] - Uc[:, 0]; D_ = ua[:, 0] * ub[:, 1] - ua[:, 1] * ub[:, 0]; kk = np.sign(D_ + 1e-20)[:, None]; t_ = unit((e * ub[:, 1:] - h_ * ua[:, 1:]) * kk); n0 = nh[s]; t_ = unit(t_ - n0 * (t_ * n0).sum(1, keepdims=True)); b_ = np.cross(n0, t_) * np.sign((np.cross(n0, t_) * ((h_ * ua[:, :1] - e * ub[:, :1]) * kk)).sum(1, keepdims=True) + 1e-20); q3 = tap(S.nor, *c_.uv.T) * 2 - 1; Nh[a[s]] = unit(t_ * q3[:, :1] + b_ * q3[:, 1:2] + n0 * q3[:, 2:3]).astype(np.float32)
                        cc, rr, hh, ss = S.look(c_); ill = ~(np.isfinite(cc).all(1) & np.isfinite(rr) & np.isfinite(hh) & np.isfinite(Nh[a[s]]).all(1))
                        if ill.any(): say('!! no number for %d dots of %s (%s): color %d, rough %d, relief %d, normal %d' % (ill.sum(), O['o'].name, m.name, (~np.isfinite(cc)).any(1).sum(), (~np.isfinite(rr)).sum(), (~np.isfinite(hh)).sum(), (~np.isfinite(Nh[a[s]])).any(1).sum())); cc, rr, hh = np.nan_to_num(cc, nan=0.5), np.nan_to_num(rr, nan=0.5), np.nan_to_num(hh); Nh[a[s][ill]] = N[a[s][ill]]
                        cq[a[s]], rq[a[s]], hq[a[s]], sq[a[s]] = cc, rr, hh, ss; iq[a[s]] = ident; ident += 1
                nq = np.stack([(Nh * T).sum(1), (Nh * B).sum(1), (Nh * N).sum(1)], 1)
                if fi > 1:      # the mean of what the looks found; of the relief only what belongs to one thing
                    _, first, inv = np.unique((y // fi) * n + x // fi, return_index=True, return_inverse=True); inv = inv.ravel(); cnt = np.bincount(inv).astype(np.float32); av = lambda a: np.stack([np.bincount(inv, a[:, k]) for k in range(a.shape[1])], 1) / cnt[:, None] if a.ndim == 2 else np.bincount(inv, a) / cnt; same = iq == iq[first][inv]; hq = np.bincount(inv, hq * same) / np.maximum(1, np.bincount(inv, same)); cq, rq, sq, nq = av(cq), av(rq), av(sq), av(nq); y, x, tri, Ph, Nh, N, iq = y[first] // fi, x[first] // fi, tri[first], Ph[first], Nh[first], N[first], iq[first]
                col[y, x], rgh[y, x], hgt[y, x], sss[y, x], ids[y, x], nor[y, x] = cq, rq, hq, sq, iq, nq; mask[y, x] = True
            tsz[y, x] = np.clip(np.nan_to_num(size[tri], nan=0.3), 0.03, 20); yy, xx = y // 2, x // 2; aoP[yy, xx] = Ph; aoN[yy, xx] = unit(Nh * 0.7 + N * 0.5); aoM[yy, xx] = True; ident += 1
        # shade: rays from half as many dots, a dozen each, more of them straight up from the surface
        yy, xx = np.nonzero(aoM); O = aoP[yy, xx]; Nn = aoN[yy, xx]; sc = [o for o in d.W if on(o, st) and o.data.materials[0].get('solid', 1)]; V, F, _ = merge(*[(points(o.data) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3], faces(o.data)) for o in hi + sc]); T = tree(V, F); r = rng(9); lit = np.zeros(len(yy), np.float32); up = np.where(np.abs(Nn[:, 2:3]) < 0.9, np.array([[0, 0, 1.0]]), np.array([[1.0, 0, 0]])); t = unit(np.cross(up, Nn)); b = np.cross(Nn, t); ph = r.random(len(yy)) * TAU
        for k in range(n_rays): z2 = (k + r.random(len(yy))) / n_rays; s = np.sqrt(z2); a = ph + k * 2.39996; D = (t * (s * np.cos(a))[:, None] + b * (s * np.sin(a))[:, None] + Nn * np.sqrt(1 - z2)[:, None]).astype(np.float32); h, _, _ = rays(T, O + Nn * 0.0003, D, far * MM); lit += np.where(np.isinf(h), 1.0, 0.75 * np.clip(h / (far * MM), 0, 1) ** 1.5)
        lit = lit / n_rays; fl_ = ids[np.minimum(yy * 2, n - 1), np.minimum(xx * 2, n - 1)] == -2
        if fl_.any():
            O, Nn, t, b = O[fl_], Nn[fl_], t[fl_], b[fl_]; more = np.zeros(fl_.sum(), np.float32)
            for k in range(48): z2 = (k + r.random(len(O))) / 48; s = np.sqrt(z2); a = r.random(len(O)) * TAU; D = (t * (s * np.cos(a))[:, None] + b * (s * np.sin(a))[:, None] + Nn * np.sqrt(1 - z2)[:, None]).astype(np.float32); h, _, _ = rays(T, O + Nn * 0.0011, D, far * MM); more += np.where(np.isinf(h), 1.0, 0.75 * np.clip(h / (far * MM), 0, 1) ** 1.5)
            lit[fl_] = more / 48
        ao[yy, xx] = lit; aoM[yy, xx] = False; say('baked', st or 'whole', '%d dots, %.0f s' % (len(yy) * 4, time.time() - t0))
    # small forms: the relief of the surface leans the normals, within one and the same surface
    def slope(ax): a, b = np.roll(hgt, -1, ax), np.roll(hgt, 1, ax); ia, ib = np.roll(ids, -1, ax) == ids, np.roll(ids, 1, ax) == ids; return np.where(ia & ib, (a - b) / 2, np.where(ia, a - hgt, np.where(ib, hgt - b, 0))) / tsz
    sx, sy = np.clip(slope(1), -2.5, 2.5), np.clip(slope(0), -2.5, 2.5); nz = np.maximum(nor[..., 2], 0.12); soft_ = 1 - 0.42 * sss; N3 = np.stack([(nor[..., 0] - sx * nz) * soft_, (nor[..., 1] - sy * nz) * soft_, nz], 2); N3 = unit(N3); N3[~mask] = (0, 0, 1); cav = hgt - sum(np.where(np.roll(ids, s, (0, 1)) == ids, np.roll(hgt, s, (0, 1)), hgt) for s in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, -2), (2, -2), (-2, 2))) / 8
    half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4; m4 = half(mask.astype(np.float32)); hm = m4 > 0.1; w = np.maximum(m4, 1e-3)[..., None]; al2, nm2 = half(col * mask[..., None]) / w, half((N3 * 0.5 + 0.5) * mask[..., None]) / w; A = np.repeat(ao[..., None], 3, 2).astype(np.float32); A = spread(np.where(hm[..., None], A, 0), hm, 4); A = calm(A, [(spread(nm2, hm, 4).astype(np.float32), 0.22), (np.sqrt(np.maximum(0, spread(al2, hm, 4))).astype(np.float32), 0.25)]); r2 = np.repeat(np.repeat(A, 2, 0), 2, 1); A = (r2 * 4 + sum(np.roll(r2, q, (0, 1)) for q in ((0, 1), (0, -1), (1, 0), (-1, 0)))) / 8; A = A * np.clip(1 + cav / tsz * 0.55, 0.55, 1.12)[..., None]; A = np.clip(A, 0.02, 1.12) ** (1 - 0.5 * sss)[..., None]      # (what light goes into is lit from within: less shade, softer forms)
    al = np.maximum(col, 1e-4); sm = np.clip(np.clip(al, 0, 0.9) * (1 + 0.35 * sss[..., None]), 0, 0.95); many_ = np.maximum(A, ((A * (2.0404 * sm - 0.3324) + (-4.7951 * sm + 0.6417)) * A + (2.7552 * sm + 0.6903)) * A)      # light goes to and fro between things, so shade between light ones is lighter, and it takes on their color
    c = al * np.clip(many_, 0.14, 1.1) ** (shade * (1 + sss[..., None] * np.array([-0.30, 0.0, 0.25], np.float32))) * gain;      # (the shade in dough, bread, rice is warm: what light is left has gone through them)
    g = max(8, n // 64); tints = {}
    for q in d.L:
        if q.get('lift', 1) != 1 and 'of' not in q and not q['borrow']: k = fill(q['U'], q['S'][1], n); c[k] = np.minimum(c[k] * q['lift'], 0.92)
        if q['tint'] and 'of' not in q and not q['borrow']: k = fill(q['U'], q['S'][1], n); c[k] = c[k] / np.array(lin(q['tint'][1])); tints[q['tint'][0]] = q['tint'][1]
    d.pics = dict(color=srgb8(spread(c.astype(np.float32), mask, g)), normal=(np.clip(spread((N3 * 0.5 + 0.5).astype(np.float32), mask, g), 0, 1) * 255 + 0.5).astype(np.uint8), rough=(np.clip(spread(np.repeat(rgh[..., None], 3, 2), mask, g), 0.03, 1) * 255 + 0.5).astype(np.uint8)[..., 0]); f = Path(where) if where else LIB / 'props' / d.base; f.mkdir(parents=True, exist_ok=True); d.dir_ = f
    for k, a in d.pics.items(): save8(a, f / f'food_{k}.png')
    d.tones(); d.borrow(np.asarray(d.pics['color']).astype(np.float32).mean(-1)); d.mats = {None: own(f, d.base), **{k: own(f, d.base, k, v) for k, v in tints.items()}}
    for st in d.stages:
        L = [q for q in d.L if st in q['stages']]
        if L and st != '_x': d.C['lo'].objects.link(bpy.data.objects.new('lo' + st, d.mesh(L, 'lo' + st, d.mats)))
    say('pictures done, %.0f s, %.2f %% of the dots looked elsewhere' % (time.time() - t0, 100 * miss / max(1, tot)))


# ------------------------------------------------------------------------------------------------ the painter
def film(c, con=1.12, sat=1.08):      # the film curve of the game (12_render.js)
    M = lambda m, c: c @ np.array(m, np.float32).reshape(3, 3); c = M((0.6274, 0.0691, 0.0164, 0.3293, 0.9195, 0.0880, 0.0433, 0.0113, 0.8956), c); c = M((0.856627153315983, 0.137318972929847, 0.11189821299995, 0.0951212405381588, 0.761241990602591, 0.0767994186031903, 0.0482516061458583, 0.101439036467562, 0.811302368396859), c); c = np.clip((np.log2(np.maximum(c, 1e-10)) + 12.47393) / 16.5, 0, 1); x2 = c * c; x4 = x2 * x2; c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + 0.4298 * x2 + 0.1191 * c - 0.00232; c = np.maximum(c, 0) ** con; l = (c @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]; c = np.maximum(l + (c - l) * sat, 0)
    c = M((1.1271005818144368, -0.1413297634984383, -0.14132976349843826, -0.11060664309660323, 1.157823702216272, -0.11060664309660294, -0.016493938717834573, -0.016493938717834257, 1.2519364065950405), c); c = np.maximum(c, 0) ** 2.2; return np.clip(M((1.6605, -0.1246, -0.0182, -0.5876, 1.1329, -0.1006, -0.0728, -0.0083, 1.1187), c), 0, 1)

class Room:      # the light of a real restaurant (a panorama): what comes from each side, sharp and ever softer
    def __init__(r, name='warm_restaurant'):
        i = bpy.data.images.load(str(LIB / 'src' / 'ph' / name / (name + '.hdr')), check_existing=True); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]; k = h // 128; a = a[:128 * k, :256 * k].reshape(128, k, 256, k, 3).mean((1, 3)); a = np.minimum(a, 40); r.lv = [a]; th = (np.arange(128) + 0.5) / 128 * math.pi - math.pi / 2; ph = (np.arange(256) + 0.5) / 256 * TAU - math.pi; Y, X = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.cos(Y) * np.cos(X), np.cos(Y) * np.sin(X), np.sin(Y)], 2); wt = np.cos(Y); s = lambda a: a[::2, ::2] * 0.25 + a[1::2, ::2] * 0.25 + a[::2, 1::2] * 0.25 + a[1::2, 1::2] * 0.25; sm = s(s(a * wt[..., None])) / s(s(wt[..., None])); Ds, ws = unit(s(s(D))), s(s(wt[..., None]))[..., 0]; Df, wf, af = Ds.reshape(-1, 3), ws.ravel(), sm.reshape(-1, 3); r.soft = []
        for rough in (0.12, 0.25, 0.4, 0.6, 0.85): e = 2 / max(1e-3, rough ** 4) - 2; e = min(e / 4, 900); K = np.maximum(Df @ Df.T, 0) ** max(1, e) * wf[None]; r.soft.append(((K @ af) / K.sum(1, keepdims=True)).reshape(32, 64, 3).astype(np.float32))
        K = np.maximum(Df @ Df.T, 0) * wf[None]; r.diff = ((K @ af) / K.sum(1, keepdims=True)).reshape(32, 64, 3).astype(np.float32)
    def uv(r, D): return (np.arctan2(D[:, 1], D[:, 0]) + math.pi) / TAU, (np.arcsin(np.clip(D[:, 2], -1, 1)) + math.pi / 2) / math.pi
    def gloss(r, D, rough): u, v = r.uv(D); L = [tap(a, u, np.clip(v, 0.01, 0.99)) for a in [r.lv[0]] + r.soft]; x = np.interp(rough, (0.03, 0.12, 0.25, 0.4, 0.6, 0.85), np.arange(6)); i = np.minimum(x.astype(int), 4); t = (x - i)[:, None]; S = np.stack(L); k = np.arange(len(D)); return S[i, k] * (1 - t) + S[i + 1, k] * t
    def even(r, N): return tap(r.diff, *r.uv(N))

ROOM = {}
def paint_it(d, st='', dist=0.45, down=40, side=0, lens=48, aim=(0, 0, 0.015), res=(640, 480), light='table', expo=0.0, over=1.3, ground=None, shine=None):      # -> a picture (rows from below up). ground: no table: that much light comes from everywhere behind the thing, and what comes back is the light itself, not a picture (boards.py). shine: only the surfaces with that slot are bright, all others black
    if 'r' not in ROOM: ROOM['r'] = Room()
    R = ROOM['r']; W, H = int(res[0] * over), int(res[1] * over); a = np.asarray(aim, float); s, c = math.sin(side * D2R), math.cos(side * D2R); e = a + dist * np.array([s * math.cos(down * D2R), -c * math.cos(down * D2R), math.sin(down * D2R)]); f = unit(a - e); rt = unit(np.cross(f, [0, 0, 1])); up = np.cross(rt, f); foc = lens / 36 * W; parts = []
    deep_ = -0.14 if st == '_bite' else -0.0002 - getattr(d, 'sunk', 0);      # (where the table is: what is in the hand floats, what stands in a tub reaches below its rim)
    lo = bpy.data.objects.get('lo' + st); obs = ([lo] if lo else []) + [o for o in d.W if on(o, st)]; mats = []
    for o in obs: q = corners(o.data); W4 = np.array(o.matrix_basis, np.float32); q['P'] = q['P'] @ W4[:3, :3].T + W4[:3, 3]; q['N'] = q['N'] @ W4[:3, :3].T; q['m'] = len(mats) + q['mat']; mats += [json.loads(m['room']) for m in o.data.materials]; to = o.data.attributes.get('tone'); q['tone'] = np.ones(q['V'].shape, np.float32) if not to else (lambda b: (to.data.foreach_get('value', b), b)[1])(np.empty(len(o.data.vertices), np.float32))[q['V']]; parts.append(q)
    k = len(mats); mats.append(dict(table=1)); gx, gy = np.meshgrid(np.linspace(-1.2, 1.2, 49), np.linspace(-0.7, 0.9, 33), indexing='ij'); g = xyz(gx, gy, deep_).astype(np.float32); G = grid(49, 33); G = np.concatenate([G[:, [0, 1, 2]], G[:, [0, 2, 3]]]); parts.append(dict(P=g[G], N=np.broadcast_to(np.array([0, 0, 1], np.float32), (len(G), 3, 3)), U=(g[:, :2] / 1.6 + 0.4)[G].astype(np.float32), m=np.full(len(G), k), tone=np.ones((len(G), 3), np.float32))); P, N, U, M, TN = (np.concatenate([q[z] for q in parts]) for z in ('P', 'N', 'U', 'm', 'tone')); clear = np.array(['glass' in m for m in mats])[M]
    def proj(P): v = P - e; z = v @ f; return np.stack([W / 2 + (v @ rt) / np.maximum(z, 1e-3) * foc, H / 2 + (v @ up) / np.maximum(z, 1e-3) * foc], -1), 1 / np.maximum(z, 1e-3)
    X, Z = proj(P); ok = (Z < 1 / 0.02).all(1); d2 = (X[:, 1, 0] - X[:, 0, 0]) * (X[:, 2, 1] - X[:, 0, 1]) - (X[:, 1, 1] - X[:, 0, 1]) * (X[:, 2, 0] - X[:, 0, 0]); two = np.array([bool(m.get('two')) for m in mats])[M] & (d2 < 0); o3 = np.where(two[:, None], np.array([[0, 2, 1]]), np.array([[0, 1, 2]])); take = lambda A: np.take_along_axis(A, o3.reshape(o3.shape + (1,) * (A.ndim - 2)), 1); P, N, U, TN, X, Z = take(P), take(N) * np.where(two, -1, 1)[:, None, None], take(U), take(TN), take(X), take(Z)      # what is seen from both sides is turned to the eye
    def view(sel): i = np.where(sel & ok)[0]; zb, at, w = raster(X[i][:, [0, 2, 1]], W, H, Z[i][:, [0, 2, 1]], 0.02); return zb, np.where(at >= 0, i[at], -1), w[..., [0, 2, 1]]
    V = P[~clear & (M != k)].reshape(-1, 3); T = BVHTree.FromPolygons(V.tolist(), [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(V) // 3)]) if len(V) else None; ph = LIB / 'src' / 'ph' / 'walnut_veneer'; wood = [pic(ph / 'color.jpg'), pic(ph / 'rough.jpg', True)]; food = [pic(d.dir_ / f'food_{z}.png', z != 'color') for z in ('color', 'normal', 'rough')] if lo else None      # (things of plain paint have none)
    lamps = [((-1.7, 0.5, 0.95), 0.45, np.array([0.80, 0.90, 1.0]) * 5.2), ((0.12, 0.22, 0.85), 0.09, np.array([1.0, 0.74, 0.48]) * 0.85)]; r = rng(3); out = np.full((H, W, 3), ground or 0.0, np.float32); bare = np.array(['table' in m for m in mats]); lit_ = np.array([shine is not None and m.get('slot') == shine for m in mats])
    def shade(sel, base):
        zb, at, w = view(sel); y, x = np.nonzero(at >= 0); t = at[y, x]; w = w[y, x] * Z[t] / np.maximum(zb[y, x], 1e-9)[:, None]; p = np.einsum('ij,ijk->ik', w, P[t]); n = unit(np.einsum('ij,ijk->ik', w, N[t])).astype(np.float32); u = np.einsum('ij,ijk->ik', w, U[t]); tn = (w * TN[t]).sum(1); m = M[t]; al = np.zeros_like(p, np.float32); ro = np.full(len(y), 0.5, np.float32); met = np.zeros(len(y), np.float32); base_n = n.copy()
        for j in np.unique(m):
            q, s = mats[j], m == j
            if 'table' in q: al[s] = tap(wood[0], *u[s].T); ro[s] = tap(wood[1], *u[s].T)[:, 0] * 0.75
            elif 'own' in q:
                al[s] = tap(food[0], *u[s].T, False) * tn[s][:, None] * (np.array(lin(q['tint']), np.float32) if 'tint' in q else 1); ro[s] = tap(food[2], *u[s].T, False)[:, 0]; nt = tap(food[1], *u[s].T, False) * 2 - 1; ts = t[s]; e1, e2, u1, u2 = P[ts, 1] - P[ts, 0], P[ts, 2] - P[ts, 0], U[ts, 1] - U[ts, 0], U[ts, 2] - U[ts, 0]; D = np.sign(u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0] + 1e-20)[:, None]; n0 = n[s]; T_ = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) * D; T_ = unit(T_ - n0 * (T_ * n0).sum(1, keepdims=True)); B_ = np.cross(n0, T_); B_ = B_ * np.sign((B_ * ((e2 * u1[:, :1] - e1 * u2[:, :1]) * D)).sum(1, keepdims=True) + 1e-20); n[s] = unit(T_ * nt[:, :1] + B_ * nt[:, 1:2] + n0 * nt[:, 2:3])
            else: al[s] = np.array(lin(q.get('color', '#808080')), np.float32) * tn[s][:, None]; ro[s] = q.get('rough', 0.5); met[s] = q.get('metal', 0)
        v = unit(e - p); nv = np.clip((n * v).sum(1), 0.02, 1); rf = unit(2 * (n * v).sum(1, keepdims=True) * n - v); f0 = (0.04 * (1 - met))[:, None] + al * met[:, None]; fr = f0 + (np.maximum(1 - ro, 0.04)[:, None] - f0).clip(0) * ((1 - nv) ** 5)[:, None]; open_ = np.ones(len(y), np.float32)
        if T:      # how open the place is to the room (a few rays), and whether the lamps see it
            nr = np.hypot(p[:, 0], p[:, 1]) < 0.26
            for z in range(3): dr = unit(base_n + unit(r.normal(size=p.shape)) * 0.98).astype(np.float32); open_[nr] -= blocked(T, (p + base_n * 0.0008)[nr], dr[nr], 0.16) / 3
        o2 = np.zeros((H, W), np.float32); o2[y, x] = open_; cnt = np.zeros((H, W), np.float32); cnt[y, x] = 1
        def blur(a, k=5): z, c_ = a, cnt.copy(); z = _box(_box(z, k, 0), k, 1); c_ = _box(_box(c_, k, 0), k, 1); return z / np.maximum(c_, 1e-6)
        open_ = blur(o2)[y, x]; ownd = np.array(['own' in q for q in mats])[m]; open_ = np.where(ownd, 0.5 + 0.5 * open_, open_); L = R.even(n) * open_[:, None] * 0.62; G = R.gloss(rf, np.clip(ro, 0.03, 0.85)) * np.minimum(1, open_ * 1.2)[:, None] * 0.62; c = al * (1 - met)[:, None] * L + G * fr
        for at_, size, I in lamps:
            l = np.asarray(at_) - p; dd = np.linalg.norm(l, axis=1, keepdims=True); l = l / dd; vis = np.zeros(len(y), np.float32)
            if T:
                for z in range(2): j = np.asarray(at_) + r.normal(size=p.shape) * size * 0.55 - p; b_ = np.zeros(len(p), bool); nr = np.hypot(p[:, 0], p[:, 1]) < 0.42; b_[nr] = blocked(T, (p + base_n * 0.0008)[nr], unit(j).astype(np.float32)[nr], 1.0); vis += 0.5 * ~b_
            else: vis += 1
            o2[:] = 0; o2[y, x] = vis; vis = blur(o2, 3)[y, x]; nl = np.clip((n * l).sum(1), 0, 1) * np.clip((base_n * l).sum(1) * 6 + 0.4, 0, 1); h = unit(l + v); nh = np.clip((n * h).sum(1), 0, 1); a2 = np.clip(ro ** 2 + size / dd[:, 0] * 0.35, 0.02, 1) ** 2; dg = a2 / (math.pi * (nh * nh * (a2 - 1) + 1) ** 2) * np.clip(ro ** 4 / a2, 0, 1) ** 0.5; vh = np.clip((v * h).sum(1), 0, 1); fl = f0 + (1 - f0) * ((1 - vh) ** 5)[:, None]; g1 = 0.25 / np.maximum(0.1, nl * nv) * np.minimum(1, nl * nv * 4 / np.maximum(nl + nv, 0.1)); c = c + (al * (1 - met)[:, None] + fl * np.minimum(dg * g1 * math.pi, 60)[:, None]) * I * (nl * vis / dd[:, 0] ** 2)[:, None]
        if shine is not None: c = np.where(lit_[m][:, None], 1.0, 0.0).astype(np.float32) * np.ones(3, np.float32)
        if ground is not None: c = np.where(bare[m][:, None], ground, c)
        base[y, x] = c
    shade(~clear, out)
    if clear.any():      # glass: what is behind it goes through, the room shows in it
        wet = np.array(['glass' in m and m.get('slot') == 'liquid' for m in mats])[M]; dye = np.array([np.array(lin(m.get('color', '#ffffff')), np.float32) ** 0.30 if m.get('slot') == 'liquid' else np.ones(3, np.float32) for m in mats]); solid = view(~clear)[0]
        for back, sel in ((True, wet), (False, wet), (True, clear & ~wet), (False, clear & ~wet)):      # (a clear drink first, then its glass)
            i = np.where(sel & ok)[0]
            if not len(i): continue
            j = i[(d2[i] < 0) == back]; o_ = [0, 1, 2] if back else [0, 2, 1]; zb, at, w = raster(X[j][:, o_], W, H, Z[j][:, o_], 0.02); w = w[..., o_]; y, x = np.nonzero((at >= 0) & (zb > solid * 0.9998)); t = j[at[y, x]]; w = w[y, x] * Z[t] / np.maximum(zb[y, x], 1e-9)[:, None]; p = np.einsum('ij,ijk->ik', w, P[t]); n = unit(np.einsum('ij,ijk->ik', w, N[t])) * (-1 if back else 1); v = unit(e - p); nv = np.clip((n * v).sum(1), 0.02, 1); fr = (0.04 + 0.96 * (1 - nv) ** 5)[:, None]; out[y, x] = out[y, x] * (1 - fr) * 0.97 * dye[M[t]] + R.gloss(unit(2 * (n * v).sum(1, keepdims=True) * n - v), np.full(len(y), 0.04)) * fr * (0.62 if shine is None else 0)
    if ground is not None: return out
    c = film(out * 0.85 * 2 ** expo); a = srgb8(c); from PIL import Image; return np.asarray(Image.fromarray(a).resize(res, Image.LANCZOS)) if over != 1 else a
