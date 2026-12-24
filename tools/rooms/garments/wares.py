# wares.py list | <name> <take.json> [--quick]      shoes, bags and hats for the shelves, and mannequins, out of the game itself (page.js). `list` prints what has to be taken for each: name, tab, the JavaScript that takes it.
# A mannequin is several props that stand on the same spot (doll_a_body, doll_a_0, doll_a_1 ...): every piece it wears can then have its own color.
import sys, json, math, os
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
PLAIN = dict(top='tank', topC=0xf2f2f0, coat='none', legs='sport', legsC=0x23262b, bag='none', hat='none', neck='none', glasses='none', watch='none', gloves='none', socks='none', earring='none', phones='none', print='none', pattern='plain', legsP='plain', hair='bare', beard='none', frame=0.5, height=0, build=0, shoulders=0)
SHOES = dict(loafers='loafers', oxfords='dress', ankle='ankle', flats='flats', heels='heels', chunky='chunky', tall='tall', sneakers='sneakers', hightops='hightops', runners='runners', skate='skate', hikers='hikers', boots='boots', platform='platform')
SECOND = dict(sneakers=0x2f5a44, hightops=0x1f2a40, runners=0xe06a3a, platform=0xe9e4d8, hikers=0x2f343a)
HATS = dict(hat_wide='wide', hat_fedora='fedora', hat_beret='beret', hat_flat='flat', hat_cap='cap', hat_beanie='beanie', hat_bucket='bucket'); NECKS = dict(tie='tie'); BAGS = dict(tote='tote', handbag='handbag', messenger='messenger', backpack='backpack', sling='sling')
from garments.racks import DOLLS, MARK


SIT = ',pose:v=>{const q=v[36];v[0]=1.50;v[4]=1.44;v[1]=1.50;v[5]=1.36;v[2]=v[6]=-q;v[32]=v[33]=0.02;v[3]=0.52;v[7]=0.44;v[8]=v[10]=0.10;v[9]=0.98;v[11]=1.12;v[24]=v[25]=0.35;v[12]=0.02;v[13]=0;v[21]=0}'      # hands on the thighs


def jobs():
    out = []; js = lambda c, o: 'TAKE(%s,%s)' % (json.dumps(c), o); still = '{pose:v=>{const q=v[36];v.fill(0);v[2]=v[6]=-q;v[36]=v[37]=q}}'
    for n, i in SHOES.items(): out.append((n, js(dict(PLAIN, shoes=i, shoesC=MARK, shoes2=SECOND.get(n, 0x1c1a19), laceC=0xf0eee6), still)))
    for n, i in HATS.items(): out.append((n, js(dict(PLAIN, hat=i, hatC=MARK, hat2=0xe9e4d8 if n == 'hat_cap' else 0x2a2623), still)))
    for n, i in NECKS.items(): out.append((n, js(dict(PLAIN, neck=i, neckC=MARK), still)))
    for n, i in BAGS.items(): out.append((n, js(dict(PLAIN, bag=i, bagC=MARK), still)))
    for n, d in DOLLS.items(): c = dict(PLAIN, frame=d['frame'], stance=d['stance'], shoulders=-0.2 if d['frame'] > 0.5 else 0.2); [c.update(w) for _g, w in d['wear']]; out.append((n, js(c, '{coarse:0,seed:%d%s}' % (3 + len(n), SIT if d.get('sits') else ''))))
    return out


if __name__ == '__main__' and sys.argv[1] == 'list': [print('%s\t%s' % j) for j in jobs()]; sys.exit()
import bpy, kit, taken, numpy as np
from mathutils import Vector, Matrix
from kit import LIB
lin = lambda v: kit.srgb('#%06x' % v)


def save(K, name, objs, what, tris=None, **meta):
    from cloth import join, lighter
    import json as J
    [setattr(q, 'name', 'done') for q in bpy.data.objects if q.name == 'prop' and q not in objs]; o = join('prop', objs) if len(objs) > 1 else objs[0]; o.name = 'prop'      # (the packer asks for it by that name)
    if tris: o = lighter(o, tris); o.name = 'prop'
    if not meta.pop('one', 0): taken.cut(o, name)      # (one: whatever is painted on it takes the tint with it)
    me = o.data; me.calc_loop_triangles(); c = [v.co for v in me.vertices]; lo, hi = [min(p[i] for p in c) for i in range(3)], [max(p[i] for p in c) for i in range(3)]; d = LIB / 'props' / name; d.mkdir(parents=True, exist_ok=True)
    for q in list(o.keys()): del o[q]
    bpy.data.libraries.write(str(d / 'prop.blend'), {o}, fake_user=True, compress=True); (d / 'meta.json').write_text(J.dumps(dict(what=what, size=[round(b - a, 3) for a, b in zip(lo, hi)], solid=meta.pop('solid', []), tris=len(me.loop_triangles), source='own', **meta))); print('%s: %d triangles, %s' % (name, len(me.loop_triangles), [round(b - a, 3) for a, b in zip(lo, hi)]), flush=True); return o


def look(K, objs, name, size=0.4, z=0.1, view=(0.8, -1.4, 0.7), res=(420, 420)):
    if '--quick' in sys.argv: return
    K.box('table', -2, -2, -0.03, 2, 2, 0, K.paint('#b9a78f', 0.6)); K.box('wall', -3, 1.2, -1, 3, 1.25, 3, K.paint('#d8d2c6', 0.9)); K.lamp('spot', -0.9, -1.6, z + 1.6, lm=1500, k=3300, deg=60, soft=0.6, r=0.06, aim=(0, 0, z)); K.lamp('panel', 1.8, -1.2, z + 0.9, lm=1000, k=4200, w=1.2, d=1.2, aim=(0, 0, z))
    v = Vector(view).normalized() * size * 2.3; K.cam('v', (v.x, v.y, z + v.z), (0, 0, z), 45); K.shot('v', LIB / 'props' / name / 'look.png', 'night', 14, res)


def main(name, path):
    K = kit.Kit(name, 4, 4, 3); K.front_of_test = lambda: None; T = taken.Taken(path); m = lin(MARK)
    if name in SHOES:
        o = taken.build(K, T, ['shoes:' + SHOES[name]], 'ware_' + name, m, 512)
        for v in o.data.vertices: v.co.x += (-0.034 if v.co.x > 0 else 0.034)      # a little nearer together than feet stand
        low = min(v.co.z for v in o.data.vertices); [setattr(v.co, 'z', v.co.z - low) for v in o.data.vertices]; cy = sum(v.co.y for v in o.data.vertices) / len(o.data.vertices); [setattr(v.co, 'y', v.co.y - cy) for v in o.data.vertices]
        o = save(K, 'ware_' + name, [o], name, 2400); o.color = (*lin(0x4a2a1c if name not in SECOND else 0xf0eee6), 1); look(K, [o], 'ware_' + name, 0.42 if name != 'tall' else 0.6, 0.06 if name != 'tall' else 0.2)
    elif name in HATS or name in NECKS:
        o = taken.build(K, T, ['hat:' + HATS[name] if name in HATS else 'neck:' + NECKS[name]], 'ware_' + name, m, 512); c = [v.co for v in o.data.vertices]; low, mx, my = min(p.z for p in c), sum(p.x for p in c) / len(c), sum(p.y for p in c) / len(c)
        for v in o.data.vertices: v.co -= Vector((mx, my, low))
        o = save(K, 'ware_' + name, [o], name, one=name in NECKS, tris=900 if name in NECKS else 1700); o.color = (*lin(0x8a6a48), 1); look(K, [o], 'ware_' + name, 0.42, 0.07)
    elif name in BAGS:
        a = T.pieces['bag:' + BAGS[name]]; yaw = dict(tote=0.52, handbag=0.46).get(name)
        if yaw is not None:      # it hangs aslant beside the hip: set straight, and without what goes over the shoulder
            for q in a:
                p, n = q['p'], q['n']; c, s = math.cos(yaw), math.sin(yaw); R = np.array([[-c, s, 0], [-s, -c, 0], [0, 0, 1]]) @ np.diag([1, 1, 1.0]); q['p'] = p @ R.T; q['n'] = n @ R.T
            top = T.sole + (1.047 if name == 'tote' else 0.962); body = np.concatenate([q['p'][q['p'][:, 2] < top - 0.02] for q in a]); mid = (body.min(0) + body.max(0)) / 2; keep = (lambda p: p[2] < top) if name == 'tote' else (lambda p: p[2] < top or p[2] < T.sole + 1.036 and abs(p[0] - mid[0]) < 0.080)
        else:      # what is worn across the body hangs on a hook here: its strap goes up to one point
            if name == 'messenger': c, s = math.cos(-0.10), math.sin(-0.10); R = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]); [q.__setitem__('p', q['p'] @ R.T) or q.__setitem__('n', q['n'] @ R.T) for q in a]      # (it hangs a little aslant on whoever wears it)
            top = T.sole + dict(messenger=1.125, sling=1.10, backpack=9).get(name, 9); body = np.concatenate([q['p'][q['p'][:, 2] < top] for q in a]); mid = (body.min(0) + body.max(0)) / 2; peak = max(q['p'][:, 2].max() for q in a); keep = None
            if name == 'messenger': [q.__setitem__('ix', q['ix'][q['on'][q['ix']].all(1)]) for q in a]      # (it stands on a shelf, its strap behind it)
            elif name != 'backpack':
                for q in a: p = q['p']; t = np.clip((p[:, 2] - top + 0.03) / (peak - top), 0, 1); k = (1 - t) ** 0.75; p[:, 0] = mid[0] + (p[:, 0] - mid[0]) * k; p[:, 1] = mid[1] + (p[:, 1] - mid[1]) * k + 0.012 * t * np.sign(p[:, 1] - mid[1])
        o = taken.build(K, T, ['bag:' + BAGS[name]], 'ware_' + name, m, 512, keep=keep, plain=name == 'tote'); low = min(v.co.z for v in o.data.vertices)
        for v in o.data.vertices: v.co -= Vector((mid[0], mid[1], low))
        more = []
        if name == 'tote': m2 = K.mat('leather', tint='#d8d8d8', slot='tint'); more = [K.pipe('handle', [(-0.085, e * 0.017, 0.325), (-0.084, e * 0.019, 0.368), (-0.074, e * (0.024 + 0.010 * (e > 0)), 0.452), (-0.040, e * 0.034, 0.512), (0.004, e * 0.040, 0.528), (0.046, e * 0.034, 0.508), (0.074, e * 0.024, 0.448), (0.081, e * 0.019, 0.366), (0.082, e * 0.017, 0.325)], 0.0058, m2, 8, res=4) for e in (1, -1)]
        o = save(K, 'ware_' + name, [o] + more, name, 2200); o.color = (*lin(0x8a5a34), 1); look(K, [o], 'ware_' + name, 0.46, 0.14)
    else:
        d = DOLLS[name]; skin = K.paint('#e9e4da', 0.55, slot='seat'); objs = []; at = {}
        ids = {'top': 'top:', 'coat': 'coat:', 'legs': 'legs:', 'shoes': 'shoes:', 'bag': 'bag:', 'hat': 'hat:', 'neck': 'neck:'}; half = d.get('half')
        if d.get('sits'):      # (its feet on the ground)
            low = min(q['p'][:, 2].min() for k, L in T.pieces.items() if k.startswith('shoes:') for q in L); [q['p'].__setitem__((slice(None), 2), q['p'][:, 2] - low) for L in T.pieces.values() for q in L]; T.sole -= low
        for i, (g, w) in enumerate(d['wear']):
            key = next(k for k in w if k in ids); o = taken.build(K, T, [ids[key] + w[key]], f'{name}_{i}', m, 768 if key in ('top', 'coat') else 512); o = save(K, f'{name}_{i}', [o], g, one=key == 'neck', tris=dict(top=3200, coat=4200, legs=2500, shoes=2100, bag=1300).get(key, 900)); objs.append(o)
        V, N, F = [], [], []
        for id, L in T.pieces.items():
            for a in L:
                if a['layer'] != 'skin' and not (a['layer'] == 'solid' and id.startswith('part:') and (a['kind'] == 0).mean() > 0.9): continue
                ok = a['p'][:, 2] < T.sole + 1.496; ok &= (a['p'][:, 2] > T.sole + 0.80) & (abs(a['p'][:, 0]) < 0.205) if half else True; b = len(V); V += [tuple(p) for p in a['p']]; F += [tuple(int(i) + b for i in t) for t in a['ix'] if ok[t].all()]
        me = bpy.data.meshes.new('body'); me.from_pydata(V, [], F); o = bpy.data.objects.new('body', me); K.col['props'].objects.link(o); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); ring = [e for e in bm.edges if e.is_boundary and (half or min(v.co.z for v in e.verts) > T.sole + 1.45)]; bmesh.ops.holes_fill(bm, edges=ring, sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(skin); K.smooth(o, 60); steel = K.paint('#c9c6bf', 0.22, 1.0)
        base = [] if d.get('sits') else [K.turn('foot', [[0.150, 0], [0.152, 0.006], [0.146, 0.012], [0.030, 0.022], [0.016, 0.040], [0.013, 0.080], [0.013, 0.80], [0.030, 0.815], [0.030, 0.83]], 0, 0.0, 0, K.paint('#3a2a1e', 0.4, coat=0.4), 32)] if half else [K.turn('plate', [[0.170, 0], [0.172, 0.004], [0.168, 0.008], [0.0002, 0.009]], 0, 0.03, 0, steel, 40), K.pipe('rod', [(0.115, 0.075, 0.008), (0.115, 0.075, 0.33), (0.105, 0.045, 0.36)], 0.0055, steel, 8, res=2)]; o = save(K, name + '_body', [o] + base, 'mannequin', 2800); objs.append(o)
        for q, c in zip(objs, (0x6d2a35, 0x1c1a19, 0x8a5a34, 0x3a2016)): q.color = (*lin(c), 1)
        look(K, objs, name + '_body', 1.75, 0.80, (0.55, -1.5, 0.15), (420, 620))


if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
