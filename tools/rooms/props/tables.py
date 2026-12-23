# tables.py [name ...]: tables and their feet, modelled here
from plib import *
OAK, HONEY, WALNUT, DARK = '#c9a27a', '#b98a5a', '#80593c', '#4a3022'


def iron(p): return p.mat('steel_black', slot='metal')

def foot_iron(p, h, r=0.24, m=None):      # cast iron: four arched feet, a turned column, a plate under the top
    m = m or iron(p); p.lathe('col', [[0.0, 0.075], [0.052, 0.075], [0.055, 0.082], [0.047, 0.10], [0.034, 0.118], [0.031, 0.135], [0.036, 0.142], [0.036, 0.152], [0.027, 0.162], [0.0255, h * 0.5], [0.0255, h - 0.075], [0.034, h - 0.066], [0.034, h - 0.056], [0.028, h - 0.05], [0.036, h - 0.022], [0.06, h - 0.012], [0.0, h - 0.012]], m, n=20)
    for i in range(4):
        a = (i * 90 + 45) * D2R; c, s = math.cos(a), math.sin(a); q = lambda d, z: (c * d, s * d, z)
        p.bar('foot', [q(0.02, 0.10), q(0.07, 0.098), q(r * 0.55, 0.072), q(r * 0.85, 0.036), q(r, 0.022)], [[0.030, 0.052], [0.030, 0.050], [0.031, 0.034], [0.034, 0.025], [0.042, 0.022]], m, up=(0, 0, 1), round_=0.45, n=10, res=3)
        p.lathe('pad', [[0.0, 0.0], [0.014, 0.0], [0.016, 0.003], [0.016, 0.009], [0.009, 0.013]], p.paint('#151515', 0.8), at=(*q(r - 0.012, 0)[:2], 0), n=12)
    plate(p, h, m)

def plate(p, h, m, w=0.30):      # the cross that holds the top
    for rz in (45, 135): o = p.box('arm', -w / 2, -0.018, h - 0.012, w / 2, 0.018, h - 0.004, m, 0.0015, 1); p.move(o, rz=rz); p.grain(o)

def foot_disc(p, h, r=0.2, m=None):
    m = m or iron(p); p.lathe('disc', [[0.0, 0.0], [r - 0.004, 0.0], [r, 0.003], [r, 0.007], [r - 0.004, 0.011], [r * 0.5, 0.020], [r * 0.25, 0.030], [0.042, 0.045], [0.034, 0.062], [0.030, 0.075], [0.0285, 0.09], [0.0285, h - 0.04], [0.036, h - 0.03], [0.036, h - 0.012], [0.0, h - 0.012]], m, n=40); plate(p, h, m)

def foot_cross(p, h, r=0.27, m=None):      # flat steel cross, square column
    m = m or iron(p)
    for rz in (45, 135): o = p.box('arm', -r, -0.03, 0.012, r, 0.03, 0.030, m, 0.004, 2); p.move(o, rz=rz); p.grain(o)
    p.slab('col', 0.06, 0.06, h - 0.04, m, r=0.008, n=3, at=(0, 0, 0.028), along='z'); p.slab('cap', 0.10, 0.10, 0.008, m, r=0.01, n=3, at=(0, 0, 0.030))
    for i in range(4): a = (45 + 90 * i) * D2R; p.lathe('pad', [[0, 0], [0.013, 0], [0.016, 0.003], [0.016, 0.008], [0.006, 0.012]], p.paint('#151515', 0.8), at=((r - 0.03) * math.cos(a), (r - 0.03) * math.sin(a), 0), n=12)
    plate(p, h, m)

def foot_T(p, x, h, d=0.56, m=None):
    m = m or iron(p); o = p.slab('t', 0.07, d, 0.016, m, r=0.012, n=3, at=(x, 0, 0.008)); p.slab('c', 0.045, 0.09, h - 0.03, m, r=0.008, n=3, at=(x, 0, 0.02), along='z'); p.box('tp', x - 0.03, -d * 0.42, h - 0.012, x + 0.03, d * 0.42, h - 0.004, m, 0.0015, 1)
    for s in (-1, 1): p.lathe('pad', [[0, 0], [0.013, 0], [0.015, 0.002], [0.015, 0.009]], p.paint('#151515', 0.8), at=(x, s * (d / 2 - 0.035), 0), n=12)


def top_round(p, r, h, m, t=0.028): return p.disk('top', r, t, m, n=72, bevel=0.0035, seg=3, at=(0, 0, h - t))
def rim_marble(p, r, h, t=0.02, m=None): return p.lathe('top', [[0, h - t], [r - 0.006, h - t], [r - 0.0015, h - t + 0.003], [r, h - t + 0.007], [r, h - 0.006], [r - 0.0015, h - 0.0018], [r - 0.006, h], [0, h]], m or p.mat('marble_white', slot='tile'), n=72)

def table_round(n): p = P(n); top_round(p, 0.375, 0.745, p.mat('wood_oak', tint=HONEY, slot='wood')); foot_iron(p, 0.745 - 0.028, 0.25); p.save('round table 0.75, wooden top, cast iron foot', solid=[[-0.34, -0.34, 0.34, 0.34, 0.75]], top=0.745, r=0.375)
def table_round_small(n): p = P(n); top_round(p, 0.30, 0.74, p.mat('wood_oak', tint=HONEY, slot='wood'), 0.024); foot_iron(p, 0.74 - 0.024, 0.22); p.save('round table 0.6, wooden top, cast iron foot', solid=[[-0.27, -0.27, 0.27, 0.27, 0.75]], top=0.74, r=0.30)
def table_marble(n):
    p = P(n); rim_marble(p, 0.30, 0.745); foot_iron(p, 0.745 - 0.02, 0.22); p.save('round table 0.6, marble top, cast iron foot', solid=[[-0.27, -0.27, 0.27, 0.27, 0.75]], top=0.745, r=0.30)
def table_marble_big(n):
    p = P(n); rim_marble(p, 0.45, 0.745, 0.022); foot_disc(p, 0.745 - 0.022, 0.27, p.mat('brass', slot='metal')); p.save('round table 0.9, marble top, brass foot', solid=[[-0.38, -0.38, 0.38, 0.38, 0.75]], top=0.745, r=0.45)
def table_square(n):
    p = P(n); p.slab('top', 0.70, 0.70, 0.030, p.mat('wood_oak', tint=HONEY, slot='wood'), r=0.012, n=4, bevel=0.003, seg=3, at=(0, 0, 0.715)); foot_cross(p, 0.715); p.save('square table 0.7, wooden top, steel foot', solid=[[-0.34, -0.34, 0.34, 0.34, 0.75]], top=0.745, w=0.7, d=0.7)
def table_two(n):
    p = P(n); p.slab('top', 0.60, 0.70, 0.030, p.mat('wood_oak', tint=HONEY, slot='wood'), r=0.012, n=4, bevel=0.003, seg=3, at=(0, 0, 0.715)); foot_cross(p, 0.715, 0.25); p.save('table for two 0.6 x 0.7, wooden top, steel foot', solid=[[-0.29, -0.34, 0.29, 0.34, 0.75]], top=0.745, w=0.6, d=0.7)
def table_long(n):
    p = P(n); p.slab('top', 1.5, 0.75, 0.034, p.mat('wood_oak', tint=HONEY, slot='wood'), r=0.012, n=4, bevel=0.003, seg=3, at=(0, 0, 0.711), along='x')
    for s in (-1, 1): foot_T(p, s * 0.52, 0.711)
    p.save('table 1.5 x 0.75, wooden top, two steel feet', solid=[[-0.74, -0.36, 0.74, 0.36, 0.75]], top=0.745, w=1.5, d=0.75)
def table_farm(n):
    p = P(n); w = p.mat('wood_oak', tint=WALNUT, slot='wood'); g = 0.0015
    for i in range(6): p.slab('board', 1.56, 0.9 / 6 - g, 0.036, w, bevel=0.002, at=(0, -0.45 + 0.075 + i * 0.15, 0.714), along='x')
    for s in (-1, 1): p.slab('end', 0.12 - g, 0.9, 0.036, w, bevel=0.003, at=(s * 0.84, 0, 0.714), along='y')
    for sx in (-1, 1):
        for sy in (-1, 1): p.bar('leg', [(sx * 0.80, sy * 0.35, 0.0), (sx * 0.79, sy * 0.345, 0.36), (sx * 0.785, sy * 0.34, 0.60), (sx * 0.785, sy * 0.34, 0.714)], [[0.052, 0.052], [0.068, 0.068], [0.082, 0.082], [0.082, 0.082]], w, round_=0.12, n=8, res=2)
    for s in (-1, 1): p.box('rail', -0.76, s * 0.355 - 0.012, 0.614, 0.76, s * 0.355 + 0.012, 0.713, w, 0.002); p.box('rail', s * 0.80 - 0.012, -0.31, 0.614, s * 0.80 + 0.012, 0.31, 0.713, w, 0.002)
    for o in p.all():
        if o.name.startswith('rail'): p.grain(o)
    p.save('wooden farm table 1.8 x 0.9', solid=[[-0.88, -0.44, 0.88, 0.44, 0.75]], top=0.75, w=1.8, d=0.9)
def table_big_round(n):
    p = P(n); w = p.mat('wood_oak', tint=DARK, slot='wood'); top_round(p, 0.75, 0.75, w, 0.036); p.lathe('col', [[0, 0.0], [0.33, 0.0], [0.335, 0.004], [0.335, 0.05], [0.33, 0.056], [0.27, 0.066], [0.20, 0.09], [0.165, 0.14], [0.155, 0.22], [0.155, 0.46], [0.175, 0.56], [0.23, 0.64], [0.30, 0.69], [0.31, 0.714], [0, 0.714]], w, n=48); p.save('round table 1.5, wooden foot', solid=[[-0.68, -0.68, 0.68, 0.68, 0.75]], top=0.75, r=0.75)
def table_bar(n): p = P(n); top_round(p, 0.30, 1.06, p.mat('wood_oak', tint=HONEY, slot='wood'), 0.03); foot_disc(p, 1.03, 0.23); p.lathe('ring', [[0.20, 0.30], [0.206, 0.294], [0.212, 0.30], [0.206, 0.306], [0.20, 0.30]], iron(p), n=40); [p.bar('spoke', [(0.02 * math.cos(a), 0.02 * math.sin(a), 0.30), (0.202 * math.cos(a), 0.202 * math.sin(a), 0.30)], 0.009, iron(p), n=6, res=1) for a in (0.5, 2.6, 4.7)]; p.save('high table 0.6, top at 1.06', solid=[[-0.27, -0.27, 0.27, 0.27, 1.06]], top=1.06, r=0.30)
def table_legs_iron(n): p = P(n); foot_iron(p, 0.72, 0.24); p.save('cast iron foot without a top, 0.72 high', solid=None)
def table_legs_x(n): p = P(n); foot_cross(p, 0.72); p.save('steel cross foot without a top, 0.72 high', solid=None)
def table_legs_disc(n): p = P(n); foot_disc(p, 0.72, 0.24); p.save('round iron foot without a top, 0.72 high', solid=None)


def cloth(p, w, d, h, r=None, hang=0.24, mat=None, tris=2700, seed=3):      # a table under a cloth that falls in folds: worked out as cloth
    sc = p.sc; m = p.two(mat or p.mat('linen', tint='#fbfaf6', slot='cloth'))
    keep = LIB / 'src' / 'cloth' / (p.name + '.npz')      # the falling of the cloth takes a minute: worked out once (delete the file to have it done again)
    if keep.exists(): z = np.load(keep); c = p.add('cloth', z['v'].tolist(), z['f'].tolist(), m, uv=False); u = c.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', z['uv'].ravel()); p.subdiv(c, 1); return p.thin(c, tris)
    if r: o = p.disk('hard', r, 0.03, p.paint('#777777'), n=64, bevel=0.006, at=(0, 0, h - 0.03))
    else: o = p.slab('hard', w, d, 0.03, p.paint('#777777'), r=0.02, n=5, bevel=0.006, at=(0, 0, h - 0.03))
    W, D = (2 * r + 2 * hang, 2 * r + 2 * hang) if r else (w + 2 * hang, d + 2 * hang); N = 84; V, F, idx = [], [], {}; rnd = p.rnd
    for i in range(N + 1):
        for j in range(N + 1):
            x, y = (i / N - 0.5) * W, (j / N - 0.5) * D
            if r and math.hypot(x, y) > r + hang: continue
            idx[i, j] = len(V); V.append((x, y, h + 0.006))
    for i in range(N):
        for j in range(N):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(k in idx for k in q): F.append(tuple(idx[k] for k in q))
    c = p.add('cloth', V, F, m, uv=False); used = {v for f in F for v in f}
    if len(used) < len(V): bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(c.data); bm.free()
    u = c.data.uv_layers.new(name='uv'); co = c.data.vertices
    for l in c.data.loops: u.data[l.index].uv = co[l.vertex_index].co.xy
    for v in c.data.vertices: v.co.z += rnd.uniform(-0.0006, 0.0006)
    k = o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = 0.004; o.collision.cloth_friction = 12
    s = c.modifiers.new('s', 'CLOTH'); q = s.settings; q.quality = 7; q.mass = 0.22; q.tension_stiffness = q.compression_stiffness = 18; q.shear_stiffness = 8; q.bending_stiffness = 0.12; q.tension_damping = 6; q.air_damping = 1.2; s.collision_settings.use_self_collision = True; s.collision_settings.self_distance_min = 0.004; s.collision_settings.distance_min = 0.004; s.point_cache.frame_start, s.point_cache.frame_end = 1, 70
    for f in range(1, 71): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); c.modifiers.clear(); c.data = me; keep.parent.mkdir(exist_ok=True); np.savez_compressed(keep, v=np.array([v.co[:] for v in me.vertices], np.float32), f=np.array([f.vertices[:] for f in me.polygons], np.int32), uv=np.array([q.uv[:] for q in me.uv_layers['uv'].data], np.float32)); p.subdiv(c, 1); bpy.data.objects.remove(o); zz = [v.co.z for v in c.data.vertices]; print('cloth from', round(min(zz), 3), 'to', round(max(zz), 3)); p.thin(c, tris); return c

def table_cloth_square(n): p = P(n); cloth(p, 0.9, 0.9, 0.742, hang=0.25); foot_disc(p, 0.71, 0.27); p.save('table 0.9 square under a white cloth', solid=[[-0.43, -0.43, 0.43, 0.43, 0.75]], top=0.748, w=0.9, d=0.9)
def table_cloth_round(n): p = P(n); cloth(p, 0, 0, 0.742, r=0.55, hang=0.28); foot_disc(p, 0.71, 0.30); p.save('round table 1.1 under a white cloth', solid=[[-0.5, -0.5, 0.5, 0.5, 0.75]], top=0.748, r=0.55)
def table_cloth_two(n): p = P(n); cloth(p, 0.65, 0.75, 0.742, hang=0.25); foot_disc(p, 0.71, 0.22); p.save('table for two 0.65 x 0.75 under a white cloth', solid=[[-0.31, -0.36, 0.31, 0.36, 0.75]], top=0.748, w=0.65, d=0.75)

def host_stand(n):
    p = P(n); w, b = p.mat('wood_oak', tint=DARK, slot='wood'), p.mat('brass', slot='metal'); p.box('body', -0.26, -0.19, 0.06, 0.26, 0.19, 1.02, w, 0.004); p.box('foot', -0.28, -0.21, 0, 0.28, 0.21, 0.06, w, 0.004)
    for x0, x1 in ((-0.235, 0.235),):
        for z0, z1 in ((0.10, 0.50), (0.53, 0.99)):      # framed panels on the front
            for a, c in (((x0, z0, x1, z0 + 0.045)), ((x0, z1 - 0.045, x1, z1)), ((x0, z0 + 0.045, x0 + 0.045, z1 - 0.045)), ((x1 - 0.045, z0 + 0.045, x1, z1 - 0.045))) and [((q[0], q[1]), (q[2], q[3])) for q in ((x0, z0, x1, z0 + 0.045), (x0, z1 - 0.045, x1, z1), (x0, z0 + 0.045, x0 + 0.045, z1 - 0.045), (x1 - 0.045, z0 + 0.045, x1, z1 - 0.045))]: p.box('fr', a[0], -0.202, a[1], c[0], -0.188, c[1], w, 0.003)
    t = p.box('top', -0.30, -0.23, 0, 0.30, 0.23, 0.028, w, 0.004); p.move(t, rx=-12); p.move(t, z=1.075); l = p.box('lip', -0.30, 0.205, 0.028, 0.30, 0.23, 0.045, w, 0.003); p.move(l, rx=-12); p.move(l, z=1.075)
    for o in p.all(): p.grain(o)
    bk = p.box('book', -0.17, -0.11, 0.028, 0.17, 0.13, 0.044, p.paint('#efe9dc', 0.8), 0.002); cv = p.box('cov', -0.18, -0.12, 0.0285, 0.18, 0.14, 0.032, p.mat('leather', tint='#4a2a20'), 0.001); ln = [p.box('ln', -0.15 + 0.16 * c, -0.09 + i * 0.022, 0.0441, -0.02 + 0.16 * c - (i * 37 % 5) * 0.012, -0.0885 + i * 0.022, 0.0443, p.paint('#4c5160', 0.8)) for i in range(9) for c in (0, 1)]; gut = p.box('gut', -0.0008, -0.11, 0.0440, 0.0008, 0.13, 0.0443, p.paint('#a9a294', 0.9)); [(p.move(o, rx=-12), p.move(o, z=1.075)) for o in [bk, cv, gut] + ln]
    p.lathe('lf', [[0, 0], [0.035, 0], [0.035, 0.006], [0.01, 0.012], [0.005, 0.02]], b, at=(0.21, 0.13, 1.128), n=20); p.pipe('la', [(0.21, 0.13, 1.14), (0.21, 0.13, 1.33), (0.19, 0.08, 1.40), (0.17, 0.02, 1.385)], 0.0045, b, 8); s = p.lathe('ls', [[0.012, 0.05], [0.03, 0.045], [0.052, 0.0], [0.050, 0.0], [0.028, 0.042], [0.0, 0.046]], b, n=24); p.move(s, x=0.168, y=0.012, z=1.335); g = p.lathe('lb', [[0, 0], [0.014, 0.006], [0.017, 0.018], [0.010, 0.032]], p.glow('#ffd9a8', 8), n=12); p.move(g, x=0.168, y=0.012, z=1.337)
    p.save("host's stand with a small lamp and a book", solid=[[-0.3, -0.23, 0.3, 0.23, 1.15]], view=(150, 24), light=[0.168, 0.012, 1.34])

NAMES = [k for k, v in list(globals().items()) if k.startswith('table_') or k == 'host_stand']
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        try: globals()[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
