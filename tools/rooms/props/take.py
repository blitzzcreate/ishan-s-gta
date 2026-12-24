# take.py: brings a model from outside into the library: made lighter, set on its feet, looking toward -y, with small pictures of its own or with the surfaces of the library.
#   from take import *
#   take('sofa_old', 'ph:Sofa_01', 'old sofa', tris=4000)                                   a Poly Haven model (fetched by itself) with its own pictures, 512 dots
#   take('chair_curve', 'abo:B07B83KVGK', 'ash chair', skin={'*': ('wood_ash', dict(tint='#c9a27a', slot='wood'))})      a Berkeley object, covered with a surface of the library
# Before that, look at it: bl.sh take.py ph:Sofa_01 abo:B07B83KVGK ...   -> work/ins_<id>.png: what it looks like, its loose parts in colors, and a list of them (size, color, whether metal)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plib import *
import gl, ph
from PIL import Image, ImageDraw, ImageFilter
SRC = LIB / 'src'


def source(src):
    kind, i = src.split(':', 1)
    if kind == 'ph': ph.model([i]); return gl.GL(ph.SRC / i / 'model.gltf')
    if kind == 'abo':
        f = SRC / 'abo' / 'glb' / (i + '.glb')
        if not f.exists():
            import gzip, csv; row = next(r for r in csv.DictReader(gzip.open(LIB.parents[2] / 'abo' / '3dmodels.csv.gz', 'rt')) if r['3dmodel_id'] == i); return gl.abo(i, row['path'])
        return gl.GL(f)
    if kind == 'bistro': return gl.bistro()
    return gl.GL(i)


class Model:      # points (z up, meters, front toward -y), triangles, picture coordinates per corner, and of each triangle: its surface and its loose part
    def __init__(m, src, node=None, rz=0, s=1.0):
        m.src = src; g = m.g = source(src); kind, i = src.split(':', 1); roots = None
        if kind == 'bistro': roots = [next(k for k, n in enumerate(g.j['nodes']) if n.get('name') == i and ('mesh' in n or n.get('children')))]; roots = [c for q in roots for c in (g.j['nodes'][q].get('children', []) if node and 'mesh' not in g.j['nodes'][q] else [q]) if not node or g.j['nodes'][c].get('name') in (node if isinstance(node, (list, tuple)) else [node])]
        elif node: roots = [k for k, n in enumerate(g.j['nodes']) if n.get('name') and any(n['name'] == q or (q.endswith('*') and n['name'].startswith(q[:-1])) for q in ([node] if isinstance(node, str) else node))]
        pr = [p for r in (roots or [None]) for p in g.prims(r)]; Ps, Ns, Us, Fs, Ms, k = [], [], [], [], [], 0
        for p in pr: Ps.append(p['p']); Ns.append(p['n'] if p['n'] is not None else np.zeros_like(p['p'])); Us.append(p['uv']); Fs.append(p['f'] + k); Ms.append(np.full(len(p['f']), p['mat'])); k += len(p['p'])
        P_, N_, U_, F_ = np.concatenate(Ps), np.concatenate(Ns), np.concatenate(Us), np.concatenate(Fs); m.mat = np.concatenate(Ms)
        if kind == 'bistro': P_ = P_ * 100
        else: P_, N_ = np.stack([P_[:, 0], -P_[:, 2], P_[:, 1]], 1), np.stack([N_[:, 0], -N_[:, 2], N_[:, 1]], 1)
        a = rz * D2R; R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); P_, N_ = P_ @ R.T * s, N_ @ R.T; ext = np.ptp(P_, 0).max(); q = np.round(P_ / ext * 2e5).astype(np.int64); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        m.p, m.f = P_[first], inv[F_]; m.uv, m.n = U_[F_], N_[F_]; ok = (m.f[:, 0] != m.f[:, 1]) & (m.f[:, 1] != m.f[:, 2]) & (m.f[:, 0] != m.f[:, 2]); m.f, m.uv, m.n, m.mat = m.f[ok], m.uv[ok], m.n[ok], m.mat[ok]
        key = np.sort(m.f, 1); _, u = np.unique(key, axis=0, return_index=True); u.sort(); m.f, m.uv, m.n, m.mat = m.f[u], m.uv[u], m.n[u], m.mat[u]; m.loose(); m._c = None

    def loose(m):
        L = np.arange(len(m.p)); e = np.concatenate([m.f[:, :2], m.f[:, 1:]])
        while True:
            k = np.minimum(L[e[:, 0]], L[e[:, 1]]); M = L.copy(); np.minimum.at(M, e[:, 0], k); np.minimum.at(M, e[:, 1], k); M = M[M]; M = M[M]
            if (M == L).all(): break
            L = M
        lab = L[m.f[:, 0]]; ids, inv, cnt = np.unique(lab, return_inverse=True, return_counts=True); order = np.argsort(-cnt); rank = np.empty(len(ids), int); rank[order] = np.arange(len(ids)); m.part = rank[inv.reshape(-1)]; m.nparts = len(ids)

    def pics(m, k, size=1024):      # the pictures of surface k: color, metal/rough, normal, and its factors
        q = m.g.j['materials'][k] if m.g.j.get('materials') else {}; b = q.get('pbrMetallicRoughness', {}); e = q.get('extensions', {}).get('KHR_materials_pbrSpecularGlossiness', {}); im = lambda t: m.g.image(t['index'], size) if t else None
        return dict(name=q.get('name', ''), color=im(b.get('baseColorTexture') or e.get('diffuseTexture')), mr=im(b.get('metallicRoughnessTexture')), normal=im(q.get('normalTexture')), spec=im(e.get('specularGlossinessTexture')), specf=e.get('specularFactor', [0.04] * 3) if e else None, base=b.get('baseColorFactor', e.get('diffuseFactor', [1, 1, 1, 1])), metal=b.get('metallicFactor', 1 if not e else 0), rough=b.get('roughnessFactor', 1 - e.get('glossinessFactor', 0) if e else 1), alpha=q.get('alphaMode', 'OPAQUE'), glow=q.get('emissiveFactor', [0, 0, 0]), glowpic=q.get('emissiveTexture'), two=q.get('doubleSided', False), trans=q.get('extensions', {}).get('KHR_materials_transmission', {}).get('transmissionFactor', 0))

    # of every triangle: its color (0..1 as on a screen), how metallic, how rough. Only worked out when asked for: the pictures are large
    col = property(lambda m: m.colors()[0]); met = property(lambda m: m.colors()[1]); rou = property(lambda m: m.colors()[2])
    def colors(m):
        if m._c: return m._c
        col = np.ones((len(m.f), 3)) * 0.5; met = np.zeros(len(m.f)); rou = np.full(len(m.f), 0.5)
        for k in np.unique(m.mat):
            w = m.mat == k; q = m.pics(k, 512); W = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float); W /= W.sum(1, keepdims=True); uv = np.einsum('sk,fkc->fsc', W, m.uv[w])
            def at(im): a = np.asarray(im.convert('RGB'), float) / 255; h, wd = a.shape[:2]; return a[np.clip(((1 - uv[..., 1] % 1) * h).astype(int), 0, h - 1), np.clip((uv[..., 0] % 1 * wd).astype(int), 0, wd - 1)].mean(1)
            if q['color']: col[w] = at(q['color'])
            else: col[w] = np.clip(np.array(q['base'][:3]), 0, 1) ** (1 / 2.2)
            if q['mr']: a = at(q['mr']); met[w], rou[w] = a[:, 2] * q['metal'], a[:, 1] * q['rough']
            elif q['specf'] is not None: met[w] = ((at(q['spec']).max(1) if q['spec'] else 1) * max(q['specf']) > 0.36) * 1.0; rou[w] = q['rough']      # (told by how it mirrors: metal is what mirrors much)
            else: met[w] = q['metal']; rou[w] = q['rough']
        m._c = (col, met, rou); return m._c

    def table(m, top=26):
        for i in range(min(top, m.nparts)):
            w = m.part == i; v = m.p[np.unique(m.f[w])]; a, b = v.min(0), v.max(0); c = m.col[w].mean(0); print('  %2d: %6d tri  at %5.2f %5.2f %5.2f  size %.3f %.3f %.3f  color #%02x%02x%02x  metal %.2f rough %.2f  mat %s' % (i, w.sum(), *((a + b) / 2), *(b - a), *[int(x * 255) for x in c], m.met[w].mean(), m.rou[w].mean(), sorted(set(m.mat[w].tolist()))))

    def mesh(m, pick=None, name='part', uv=True):      # the chosen triangles as a mesh of Blender
        w = np.arange(len(m.f)) if pick is None else np.flatnonzero(pick); vi, inv = np.unique(m.f[w], return_inverse=True); f = inv.reshape(-1, 3); me = bpy.data.meshes.new(name); me.vertices.add(len(vi)); me.vertices.foreach_set('co', m.p[vi].ravel()); me.loops.add(len(f) * 3); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, len(f) * 3, 3, dtype=np.int32)); me.update(calc_edges=True)
        if uv: u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', m.uv[w].reshape(-1, 2).ravel())
        n = m.n[w].reshape(-1, 3); me.polygons.foreach_set('use_smooth', [True] * len(f))
        if abs(n).sum() > 0: l = np.linalg.norm(n, axis=1, keepdims=True); me.normals_split_custom_set((n / np.maximum(l, 1e-9)).tolist())
        me.validate(clean_customdata=False); return me


def share(p, m, k, tag):      # the name of a set of pictures; several pieces of one model that use the same surface use the same pictures
    key = (m.src, int(k)); p.sets = getattr(p, 'sets', {}); 
    if key not in p.sets: p.sets[key] = 'abcdefghijklmnopqrstuvwxyz'[len(p.sets)]
    return p.sets[key]

def own_material(p, m, k, sett, size, metal, tint='#ffffff', slot=None, nsize=None, rough=1.0):      # surface k of the model as pictures of the thing's own
    q = m.pics(k, 4096); fit = lambda im, s: None if im is None else im.resize((min(s, im.width), min(s, im.height)), Image.LANCZOS); c = q['color']; al = q['alpha'] != 'OPAQUE'
    if c is None: c = Image.new('RGB', (8, 8), tuple(int(255 * max(0, min(1, v)) ** (1 / 2.2)) for v in q['base'][:3]))
    c = c.convert('RGBA' if al else 'RGB'); n = q['normal'].convert('RGB') if q['normal'] and getattr(p, 'relief', True) else None; r = None
    for x0, y0, x1, y1 in getattr(p, 'clean', ()): W_, H_ = c.size; bx = (int(x0 * W_), int(y0 * H_), int(x1 * W_), int(y1 * H_)); c.paste(c.getpixel((bx[0], bx[1])), bx)      # (writing that should not be there)
    if q['specf'] is not None and not al:      # the color of metal stands in the other picture
        s_ = np.asarray((q['spec'] or Image.new('RGB', c.size, (255, 255, 255))).convert('RGB').resize(c.size), float) / 255 * np.array(q['specf']); d_ = np.asarray(c, float) / 255 * np.clip(np.array(q['base'][:3]), 0, 1) ** (1 / 2.2); k_ = np.clip((s_.max(2, keepdims=True) - 0.28) / 0.14, 0, 1) * np.clip((0.55 - d_.max(2, keepdims=True)) / 0.2, 0, 1); c = Image.fromarray((np.clip(d_ * (1 - k_) + s_ * k_, 0, 1) * 255).astype(np.uint8))
    if q['mr']: a = np.asarray(fit(q['mr'], size).convert('RGB'), float)[..., 1] * q['rough'] * rough; r = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if n is not None: a = np.asarray(fit(n, nsize or size), float) / 127.5 - 1; a /= np.maximum(1e-6, np.linalg.norm(a, axis=2, keepdims=True)); n = Image.fromarray(np.clip(a * 127.5 + 128, 0, 255).astype(np.uint8))
    new = sett not in p.own; p.own[sett] = 1; c = fit(c, size); c = c.filter(ImageFilter.GaussianBlur(p.soft)) if getattr(p, 'soft', 0) else c
    return p.pics(sett, c if new else None, n if new else None, r if new else None, tint=tint, metal=metal, k=1.0 if r is not None else q['rough'] * rough, alpha=int(al), two=int(al), slot=slot)


# relief=False: without the model's relief picture (some only make up for normals that lean; with fewer triangles that no longer fits). clean: places on its color picture, as parts of it, that get the color of their upper left corner
# how wide the pictures of a thing's own are and how many triangles it may have, so that it weighs 20 to 60 KB in the page (what is not named here: as the call says); a third number: its picture made so much softer first (the pile of a rug costs more than all the rest)
SIZES = dict(plant_pot_a=(384, 2800), plant_pot_b=(384, 3600), plant_pot_c=(384, 3600), candelabra=(256, 3000), candelabra_big=(256, 4000), candle_brass=(256, 1400), basket_wicker=(384, 2600), basket_wicker_b=(384, 2600), basket_big=(384, 2600), basket_bread=(256, 1200), sofa_leather=(768, 3800), pillows=(384, 3000), sideboard_dark=(512, 3000), sideboard=(512, 3000), dartboard=(384, 1600), pendant_industrial=(256, 2400), armchair_old=(512, 2900), chair_old=(512, 2500), stove_old=(512, 3400), mirror_ornate=(512, 3000), wine_barrel=(384, 2000), dresser_old=(512, 2600), bust=(384, 3000), ukulele=(384, 1900), chair_tufted=(512, 1900), fan_ceiling=(256, 2800), sconce_factory=(256, 1800), chair_chinese=(512, 2200), broom=(256, 1200), nightstand_old=(384, 1700), nightstand=(384, 1700), picture_frame_gold=(384, 938), coat_stand=(384, 2600), tv_old=(384, 1600), table_side=(384, 1400), fire_alarm=(256, 900), elephant_wood=(256, 1500), pan_copper=(256, 1000), clock_b=(384, 2000), jug_metal=(256, 1100), pot_brass=(256, 1000), pot_brass_b=(256, 1000), pot_enamel=(256, 1000),
             beer_tap_old=(384, 2800), cabinet_chinese=(512, 3300), console_chinese=(384, 3000), chandelier_crystal=(256, 4200), chandelier_iron=(256, 4400), bookshelf_worn=(512, 2600), lantern_iron=(256, 3000), chandelier_old=(256, 4000), desk_lamp_b=(256, 2800), commode_chinese=(512, 2700), hand_truck=(256, 2400), cabinet_modern=(512, 3000), chair_gothic=(512, 3000), duct_square=(256, 1200), duct_square_long=(256, 1800), duct_square_bend=(256, 1500), bin_metal=(384, 1600), cat_statue=(256, 1800), cabinet_mango=(512, 2400), coffee_table_drum=(512, 1800), ladder_wood=(256, 1400), lantern_cafe=(256, 1500), barrel_old=(384, 1800), chest=(384, 1700), chest_b=(384, 1700), chalkboard_easel=(512, 1300), bull_head=(384, 2800), horse_head=(384, 2200), bowl_wood=(256, 1000), bowl_wood_b=(256, 1000), box_card=(256, 1200), bar_cart=(256, 3000), kettle_old=(256, 1800), chair_bistro=(384, 2200), oil_lamp=(256, 1900), microwave=(512, 1800), bucket_wood=(256, 1100), coat_rack=(256, 2400), camera_wall=(256, 1500), ceiling_lamp=(256, 2000), candlestick_wood=(256, 1000), bench_painted=(384, 600), coffee_table_round=(384, 2000), chalkboard_stand=(384, 1300), board_wood=(256, 700), game_pad=(256, 1000), clipboard=(256, 700), light_tube=(256, 900), painting_a=(384, 170), ottoman_big=(384, 3000), ottoman_button=(384, 2800), bench_brass=(384, 2200), tea_set=(256, 3400), chair_cane=(512, 3000), chair_lounge=(512, 2600), till_vintage=(384, 3400), till_old=(384, 3400), table_low=(384, 1800), bar_trolley=(384, 2200), fan_ceiling_b=(256, 3000), chandelier_globes=(256, 3200), stool_tavern=(384, 2000), chair_tavern=(384, 2000), pendant_cluster=(256, 3000), bed_iron=(512, 5000), wet_floor_sign=(384, 228),
             plant_strelitzia=(512, 3000), plant_leaves=(512, 2400), screen_chinese=(768, 784), pendant_caged=(256, 2600), stool_round=(384, 2300), stool_old=(384, 2000), stool_old_b=(384, 2000), sconce_caged=(256, 2200), sideboard_cane=(512, 3000), shelf_steel=(256, 2600), shelf_steel_b=(256, 2600), shelf_steel_c=(256, 2600), suitcase=(384, 2000), **{'painting_' + k: (384, 900) for k in 'bcdefgh'},
             vase_a=(256, 1200), vase_b=(256, 1200), vase_c=(256, 1200), vase_d=(256, 1200), vase_e=(256, 1200), **{'rug_' + n: (768, t, 0.75) for n, t in dict(persian=700, persian_big=700, kilim=700, wool=900, plain=700, stripe=700, round=500, runner=700, runner_b=700, blue=700, gray=700).items()})
SHEETS = 'sconce_cafe basket_wicker basket_wicker_b basket_big basket_bread plant_pot_a plant_pot_b plant_pot_c jug_metal barrel_old chair_metal vase_a vase_b vase_c vase_d vase_e pot_enamel bucket_wood'.split()      # made of sheets with one side only, and one looks at both
# writing that must not be there (names of makers, made up or not): places on the pictures of a thing, as parts of their width and height from the upper left; each gets the color of its own corner
CLEAN = dict(till_vintage=[(0.758, 0.418, 0.786, 0.524)], camera_wall=[(0.010, 0.956, 0.148, 0.997)], clock_b=[(0.243, 0.593, 0.307, 0.649)], sconce_industrial=[(0.619, 0.24, 0.641, 0.97)], ukulele=[(0.527, 0.213, 0.623, 0.293)], broom=[(0.700, 0.79, 0.768, 0.91)], bar_cart=[(0.160, 0.036, 0.226, 0.084), (0.160, 0.150, 0.234, 0.236), (0.374, 0.305, 0.468, 0.378)])
# skin: None: its own pictures. Or a dict: which triangles get which surface of the library: keys: '*' (the rest), a number or (numbers) of loose parts, 'metal' (what is metal), 'dark' 'light' (by color), or a function (model) -> which triangles;
#   values: (surface, dict(tint=..., slot=..., ...)), or 'own' (its own pictures), or 'gone' (left out), or a function (p) -> a material.  along: the grain ('x' 'y' 'z'); by itself along the length of every part
def take(name, src, what, tris=4000, skin=None, pic=512, npic=None, rz=0, s=1.0, height=None, node=None, seat=None, solid='box', at='floor', drop=None, tint='#ffffff', slot=None, along=None, rough=1.0, fix=None, center=True, view=None, look=True, sharp=None, save=True, sz=1.0, crumbs=0.011, into=None, tag='', relief=True, clean=(), two=False, **more):
    q = SIZES.get(name)
    if q: pic, tris = q[0], q[1] if into is None else tris
    npic = (None if q else npic) or max(128, pic // 2 if name[:4] != 'rug_' else 256); p = into or P(name); p.relief, p.clean, p.soft = relief, clean or CLEAN.get(name, ()), q[2] if q and len(q) > 2 else 0; p.srcs = getattr(p, 'srcs', []) + ([src] if into else []); m = Model(src, node, rz, s); keep = np.ones(len(m.f), bool)
    if drop is not None: keep &= ~(np.isin(m.part, drop) if not callable(drop) else drop(m))
    m.p[:, 2] *= sz
    if crumbs and m.nparts > 1:      # screws and the like that nobody sees cost more triangles than the chair
        for i in range(m.nparts):
            w = m.part == i
            if np.ptp(m.p[np.unique(m.f[w])], 0).max() < crumbs: keep &= ~w
    v = m.p[np.unique(m.f[keep])]; a, b = v.min(0), v.max(0)
    if height: k = height / (b[2] - a[2]); m.p *= k; a, b = a * k, b * k
    if center: m.p -= np.array([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 if at != 'wall' else b[1], a[2] if at in ('floor', 'table') else b[2] if at == 'ceiling' else (a[2] + b[2]) / 2])
    left = keep.copy(); groups = []
    def which(k):
        if k == '*': return left.copy()
        if k == 'metal': return m.met > 0.5
        if k == 'dark': return m.col.mean(1) < 0.33
        if k == 'light': return m.col.mean(1) > 0.6
        if callable(k): return k(m)
        return np.isin(m.part, k)
    for k, val in sorted((skin or {'*': 'own'}).items(), key=lambda kv: kv[0] == '*'):
        w = which(k) & left; left &= ~w
        if w.any() and val != 'gone': groups.append((w, val))
    # thinned all at once, so that every part gets its share by its shape, not by its number of triangles
    allw = np.zeros(len(m.f), bool); gid = np.full(len(m.f), -1)
    for i, (w, _) in enumerate(groups): allw |= w; gid[w] = i
    me = m.mesh(allw); o = bpy.data.objects.new('t', me); p.col['shell'].objects.link(o); mats = []; idx = np.zeros(allw.sum(), int); g = gid[allw]; mk = m.mat[allw]; met = m.met[allw] > 0.5 if any(v == 'own' for _, v in groups) else np.zeros(allw.sum(), bool); lone = {}
    for i, (w, val) in enumerate(groups):
        if val == 'own':
            for k in np.unique(mk[g == i]):
                q = m.pics(k, 256); nm = (q['name'] or '').lower(); w_ = (g == i) & (mk == k); lit = max(q['glow']) > 0
                if 'glass' in nm and not lit and (q['alpha'] == 'BLEND' or q['trans'] > 0): idx[w_] = len(mats); mats.append(p.glass()); lone[len(mats) - 1] = False; continue      # true glass
                if lit or 'flame' in nm or 'bulb' in nm:      # what shines: all of it, or where its picture of light is bright
                    shine = w_.copy()
                    if q['glowpic'] and 'flame' not in nm: a = np.asarray(m.g.image(q['glowpic']['index'], 256).convert('RGB'), float) / 255; h_, wd_ = a.shape[:2]; u_ = m.uv[allw][w_].mean(1); shine[w_] = a[np.clip(((1 - u_[:, 1] % 1) * h_).astype(int), 0, h_ - 1), np.clip((u_[:, 0] % 1 * wd_).astype(int), 0, wd_ - 1)].max(1) > 0.35
                    if shine.any(): idx[shine] = len(mats); mats.append(p.glow('#ffb04e' if 'flame' in nm else '#ffd9a8', 14 if 'flame' in nm else 7)); lone[len(mats) - 1] = False; mk[shine] = -1
                    if not (w_ & ~shine).any(): continue
                for f in (0, 1):
                    q = (g == i) & (mk == k) & (met == bool(f))
                    if q.sum() > 0: idx[q] = len(mats); mats.append(own_material(p, m, k, share(p, m, k, tag), pic, float(f), tint, slot, npic, rough)); lone[len(mats) - 1] = False
        else: idx[g == i] = len(mats); mats.append(p.mat(val[0], **(val[1] if len(val) > 1 else {})) if isinstance(val, tuple) else val(p)); lone[len(mats) - 1] = True
    for q in mats: me.materials.append(q)
    me.polygons.foreach_set('material_index', idx.astype(np.int32))
    if tris < allw.sum(): p.thin(o, tris)
    if any(lone.values()): regrain(p, o, [i for i, v in lone.items() if v], along)
    p.level(o)
    if sharp: p.smooth(o, sharp)
    if two or name in SHEETS: [p.two(q) for q in o.data.materials]      # (thin sheets with one side only)
    if fix: fix(p, o)
    if seat == 'auto' or isinstance(seat, (int, float)):      # the middle of the seat, found by looking down on it (a number: so far from the middle, along y)
        y = seat if seat != 'auto' else -0.03; bpy.context.view_layer.update(); z = 1.3
        for _ in range(6):
            hit, q, n, _i = o.ray_cast(Vector((0, y, z)), Vector((0, 0, -1)))
            if hit and q.z > 0.95: z = q.z - 0.01; continue
            break
        seat = (0, round(y, 3), round(q.z, 3) if hit else 0.45)
    if save: p.save(what, solid=solid, seat=seat, source=src, at=at, look=look, view=view, **more)
    return p, o


def pieces(name, what, parts, tris=4000, build=None, pic=512, seat=None, solid='box', at='floor', look=True, view=None, **more):      # one thing put together out of several: parts: [(src, node, x, y, z, turned, scale), ...]; each keeps its own pictures. build(p, objs): what is made to go with it
    p = P(name); objs = []; tris = SIZES.get(name, (0, tris))[1]
    for i, (src, node, x, y, z, rz, s) in enumerate(parts):
        q, o = take(name, src, what, tris // len(parts), pic=pic, node=node, rz=rz, s=s, save=False, into=p, tag='%d' % i, at='floor'); o.data.transform(Matrix.Translation((x, y, z))); objs.append(o)
    if build: build(p, objs)
    p.save(what, solid=solid, seat=seat, source=sorted({q[0] for q in parts}) if len({q[0] for q in parts}) > 1 else parts[0][0], at=at, look=look, view=view, **more); return p


def regrain(p, o, which, along=None):      # picture coordinates in meters, for each loose part of the given surfaces along its own length
    me = o.data; nf = len(me.polygons); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt); mi = np.empty(nf, np.int32); me.polygons.foreach_get('material_index', mi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); fn = np.empty(nf * 3); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3); fl = np.repeat(np.arange(nf), lt)
    L = np.arange(len(co)); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    while True:
        k = np.minimum(L[e[:, 0]], L[e[:, 1]]); M = L.copy(); np.minimum.at(M, e[:, 0], k); np.minimum.at(M, e[:, 1], k); M = M[M]; M = M[M]
        if (M == L).all(): break
        L = M
    lab = L[vi]; u = me.uv_layers.get('uv') or me.uv_layers.new(name='uv'); uv = np.empty(len(vi) * 2); u.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); ok = np.isin(mi[fl], which); r = p.rnd
    for c in np.unique(lab[ok]):
        w = np.flatnonzero((lab == c) & ok); q = co[vi[w]]; d = q - q.mean(0)
        if along: a = np.array({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[along], float)
        else: ev, V = np.linalg.eigh(d.T @ d); a = V[:, 2]
        t = np.eye(3)[int(np.argmin(abs(a)))]; b = np.cross(a, t); b /= np.linalg.norm(b); cc = np.cross(a, b); ln = fn[fl[w]]; db, dc, da = abs(ln @ b), abs(ln @ cc), abs(ln @ a); A, B, C = q @ a, q @ b, q @ cc; end = (da > db) & (da > dc); uv[w] = np.stack([np.where(end, B, np.where(db > dc, C, B)) + r.random() * 5, np.where(end, C, A) + r.random() * 5], 1)
    u.data.foreach_set('uv', uv.ravel())


PAL = ('#d33d3d', '#3d7fd3', '#4fb04a', '#e0b13a', '#a05ad0', '#3dbdb5', '#e07a2e', '#d65aa0', '#7a5230', '#9aa83a', '#5560d0', '#b0b0b0')      # part 0 red, 1 blue, 2 green, 3 yellow, 4 violet, 5 teal, 6 orange, 7 pink, 8 brown, 9 olive, 10 indigo, 11 gray, and round again
def inspect(src, node=None, rz=0):
    p = P('_ins'); m = Model(src, node, rz); i = src.split(':')[1]; v = m.p; a, b = v.min(0), v.max(0); print('%s: %d triangles, %d parts, %d surfaces, size %.2f %.2f %.2f' % (src, len(m.f), m.nparts, len(np.unique(m.mat)), *(b - a))); S = {k: m.pics(k, 8) for k in np.unique(m.mat)}; print('   surfaces:', ', '.join('%d %s %s%s' % (k, q['name'], q['alpha'], ' pics' if q['color'] else '') for k, q in S.items())); m.table()
    me = m.mesh(); o = bpy.data.objects.new('t', me); p.col['shell'].objects.link(o); o.location.z = -a[2]
    if os.environ.get('NOLOOK'):      # without Blender's renderer: the parts in colors for preview.py, as ins_<id>
        [me.materials.append(p.paint(c, 0.6)) for c in PAL]; me.polygons.foreach_set('material_index', (m.part % 12).astype(np.int32)); me.calc_loop_triangles(); p.name = 'ins_' + i; p.draft(o, dict(at='floor')); return
    for k in np.unique(m.mat): me.materials.append(own_material(p, m, k, 's%d' % k, 1024, float(m.met[m.mat == k].mean() > 0.5)))
    me.polygons.foreach_set('material_index', np.searchsorted(np.unique(m.mat), m.mat).astype(np.int32)); bpy.context.view_layer.update(); f = WORK / ('ins_%s_%%s.png' % i); p.look(o, str(f) % 'a', spp=16)
    pal = [p.paint(c, 0.7) for c in PAL]; me.materials.clear(); [me.materials.append(q) for q in pal]; me.polygons.foreach_set('material_index', (m.part % 12).astype(np.int32)); p.look(o, str(f) % 'b', spp=8)
    A = [Image.open(str(f) % k).convert('RGB') for k in 'ab']; W = Image.new('RGB', (800, 400)); [W.paste(q, (400 * j, 0)) for j, q in enumerate(A)]; d = ImageDraw.Draw(W); d.text((4, 4), src, fill=(255, 255, 0)); W.save(WORK / ('ins_%s.png' % i)); [os.unlink(str(f) % k) for k in 'ab']


if __name__ == '__main__':
    for s in sys.argv[1:]: inspect(s)
