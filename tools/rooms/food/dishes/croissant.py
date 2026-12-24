# A croissant on a side plate. The crust is a photographed one; what one sees inside it once it is torn open is built: a roll of thin sheets of dough, blown up in the oven.
from larder import *; from wares import *

def make():
    D = Dish('croissant', 1024, 4); r = D.r; P = Vessel(D, 'side', '#eeebe3', weight={'': 0.22, '_b': 0.22, '_c': 0.4})
    (V, F, whole), = scan(D, 'croissant'); K = 0.86; tilt = 14 * D2R; R = euler(0, 0, tilt); z0 = P.z(0) - 0.0008; mid = (V.min(0) + V.max(0)) / 2 * [1, 1, 0]
    place = lambda X: ((X - mid) * K) @ R.T + [0, 0.004, z0]; V = place(V); whole.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); whole.data.update()
    s = whole.data.materials[0]; b = s.node_tree.nodes['Principled BSDF'].inputs; b['Subsurface Weight'].default_value = 0.25; b['Subsurface Scale'].default_value = 0.0015; b['Subsurface Radius'].default_value = (1, 0.5, 0.2); b['Coat Weight'].default_value = 0.12; b['Coat Roughness'].default_value = 0.3
    D.lo('croissant', src=whole, tris=1500, voxel=0.002, even=1, stages='', out=2.0, deep=6)

    # torn in two: the right half stays, its open side to the eater and to the left
    skin = Solid(*melt((V, F), 0.0015, 1), h=2 * MM); c = np.array([0.004, 0.006, 0.03]); n = unit(np.array([0.93, 0.36, -0.12])); ax = R @ [1, 0, 0]; e1 = unit(np.cross([0, 0, 1], ax)); e2 = np.cross(ax, e1)
    def torn(Q): return (Q - c) @ n + 9 * MM * noise(Q, 34 * MM, 2) + 4.5 * MM * fbm(Q, 13 * MM, 3, seed=3) + 1.2 * MM * noise(Q, 4 * MM, 9)      # above 0: what is left
    def rolled(Q):      # the sheets: long flat cells wound round the middle, walls between them
        q = Q - c; u, w = q @ e1, q @ e2 + 2 * MM; a = np.arctan2(w, u); q0 = np.hypot(u, w) + 1.3 * MM * noise(Q, 9 * MM, 5); lay = q0 + a / TAU * 4.2 * MM; f1, f2, _ = cells(np.stack([lay, a * np.maximum(q0, 4 * MM) / 2.7 + 10, (q @ ax) / 2.3], 1), 3.6 * MM, 11, 0.9); return (f2 - f1) - (0.42 + 0.25 * noise(Q, 7 * MM, 8)) * MM
    h = 0.42 * MM; (X, Y, Z), o = space([c[0] - 0.026, skin.lo[1], skin.lo[2]], [c[0] + 0.036, skin.hi[1], skin.hi[2]], h); Q = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(float); d0 = skin(*Q.T); t = torn(Q); near = (d0 < 0.001) & (t > -0.003) & (t < 0.014); f = np.full(len(Q), 1.0, np.float32); q = Q[near]; dd, tt = d0[near], t[near]; wall = rolled(q); deep = 11 * MM * smooth(0, 6 * MM, -dd) * (0.75 + 0.35 * noise(q, 12 * MM, 21)); solid = np.minimum(np.maximum(wall, -(dd + 0) - 60), np.where(dd > -0.9 * MM, dd * 0 - 0.3 * MM, 9)); inner = np.where(tt > deep, -1 * MM, smax(solid, (0.3 * MM - (deep - tt)) * 0 + solid, 0.2 * MM)); f[near] = np.maximum(np.maximum(inner, -tt), dd + 0.25 * MM); f = np.where((~near) & (d0 < -0.0003) & (t >= 0.014), -1 * MM, f).reshape(X.shape)
    v, g = nets(f, o, h); t = torn(v); v, g = part(v, g, t < 0.0125); v = flow(v, g, v, 1); dep = -skin(*v.T)
    s = Surf('inside'); a = s.attr('dep'); m1 = s.noise(4, 4); col = s.mix(s.ramp(a, (0.0, '#a8622a'), (0.09, '#d0924c'), (0.19, '#f0c684'), (0.42, '#fbe3b4'), (1.0, '#fdeccb')), '#f0c98c', m1.step(0.5, 0.85) * 0.45); inside = s.out(col, 0.80 + m1 * 0.12, bump=s.noise(0.7, 3) * 0.12, sss=0.95, depth=0.9, tint=(1, 0.8, 0.5)); crumb = D.hi('inside', (v, g), inside, stages=['_b', '_bite'], dep=np.clip(dep / (6 * MM), 0, 1))
    half = whole.copy(); half.data = whole.data.copy(); D.C['hi'].objects.link(half); half['stages'] = '["_b", "_bite"]'; m = half.modifiers.new('s', 'SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = m.render_levels = 3; dg = bpy.context.evaluated_depsgraph_get(); half.data = bpy.data.meshes.new_from_object(half.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); half.modifiers.clear(); half.name = 'half'
    bm = bmesh.new(); bm.from_mesh(half.data); bad = torn(np.array([w.co for w in bm.verts])) < 0.0002; bmesh.ops.delete(bm, geom=[w for w, k in zip(bm.verts, bad) if k], context='VERTS'); bm.to_mesh(half.data); bm.free(); V2 = points(half.data); N2 = normals(V2, faces(half.data)); lift = np.exp(-np.maximum(torn(V2), 0) / (2 * MM)) * (0.6 + 0.8 * noise(V2, 5 * MM, 31)) * MM; half.data.vertices.foreach_set('co', (V2 + N2 * lift[:, None]).astype(np.float32).ravel()); half.data.update()
    (X, Y, Z), o = space(skin.lo - 0.004, skin.hi + 0.004, 1.6 * MM); Q = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(float); f = smax(skin(*Q.T), -torn(Q) + 1.0 * MM, 1.2 * MM).reshape(X.shape); low = thin(nets(f, o, 1.6 * MM), 1500); D.lo('half', low, src=[half, crumb], stages=['_b', '_bite'], out=3.0, deep=12, back=True, weight=1.15)

    a = euler(0, 0, 46 * D2R); q = np.array([0.045, 0.016, 0]); mv = lambda X: (X - q) @ a.T + [0.012, 0.004, 0]
    for o in (half, crumb): o.data.vertices.foreach_set('co', mv(points(o.data)).astype(np.float32).ravel()); o.data.update()
    D.L[-1]['S'] = (mv(D.L[-1]['S'][0]), D.L[-1]['S'][1])

    # what falls off it
    brown = Surf('flake'); a = brown.noise(2.5, 3); fl = brown.out(brown.ramp(a, (0.3, '#a45f24'), (0.5, '#c98740'), (0.7, '#e3b064')), 0.4, bump=brown.noise(0.8, 3) * 0.1, sss=0.3, depth=0.6)
    main = D.L[-2]
    for st, k, w in (('', 9, 0.06), ('_b', 26, 0.075), ('_c', 46, 0.07)):
        p = scatter(r, k, ring(0.028 if st == '' else 0.0, w, (0.01, -0.012)), 0.006); p = p[(np.abs(p @ [math.cos(tilt), math.sin(tilt), 0]) > 0.0) & ((p[:, 1] < -0.03) | (st == '_c') | (p[:, 0] < -0.02))] if len(p) else p; p[:, 2] = P.z(p[:, 0], p[:, 1]); a = r.bit_generator.state; S = flakes(r, p, (2.5, 9 if st else 6), 9, t=0.2); D.hi('flakes' + st, S, fl, stages=st); r.bit_generator.state = a; D.lo('flakes' + st, flakes(r, p, (2.5, 9 if st else 6), 3, t=0.2)[:2], stages=st, borrow=main)
        p = scatter(r, k, ring(0.02 if st == '' else 0, 0.082), 0.003); p = p[(p[:, 1] < -0.028) | (st == '_c')]; p[:, 2] = P.z(p[:, 0], p[:, 1]); a = r.bit_generator.state; D.hi('crumbs' + st, crumbs(r, p, (0.7, 2.4), n=4), fl, stages=st); r.bit_generator.state = a; D.lo('crumbs' + st, crumbs(r, p, (0.7, 2.4), n=1)[:2], stages=st, borrow=main)
    D.meta = dict(eat='hand', plate=0.102, grip=0.02); return D
