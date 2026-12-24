# pack.py                      packs the surfaces and props that the packed rooms (and wanted.txt) need, where the library has changed, and prints what everything costs
# pack.py -c                   and takes away what nobody needs any more
# pack.py prop_x mat_y ...     packs just these, changed or not. A room is packed by bake.py, which has it standing in Blender with its light worked out
# Writes src/data/rooms/room_*.bin, prop_*.bin, mat_*.bin: small files that the page takes apart when the player comes near (53_pack.js). README.md says how they are made up.
# Same input, same output.
import sys, os, json, zlib, io, struct, math, time, hashlib, fnmatch, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import bpy, kit
import numpy as np
from PIL import Image
OUT = HERE.parent.parent / 'src' / 'data' / 'rooms'
AX = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], 'f8')      # the page's axes: x, up, toward the street
R3, R4 = lambda v: [round(float(x), 3) + 0.0 for x in v], lambda v: [round(float(x), 4) + 0.0 for x in v]
SMALL = 0.34      # meters: whatever is smaller has no tile in the light map, but light from six sides
SAME, KNIT = 8, 3      # one more whenever packs come out differently from the same input: then all are made again (KNIT: those with shapes in them)


# ------------------------------------------------------------------------- a file
class File:
    def __init__(F, kind, name): F.J = dict(v=1, kind=kind, name=name, need=[], pics=[]); F.num, F.at, F.pics, F.pat = [], 0, [], 0; F.kind, F.name, F.sets, F.sizes, F.rects, F.table, F.check = kind, name, {}, {}, [], None, None      # (rects: where the pieces of all meshes so far lie in the light map, in the order in which the page meets them)

    def shiny(F, used):      # whether one of these materials mirrors anything
        T = F.table if F.table is not None else F.J['mats']; return any(d.get('metal') or d.get('coat') or d.get('glass') or d.get('liquid') or d.get('rough', 1) * (lib_meta(d['lib']).get('rough') or 0.4 if 'lib' in d else 1) < 0.5 for d in (T[i] for i in used))
    def run(F, t, a, per=1):      # numbers: one component after the other, each as the difference from the one before, low bytes and high bytes apart: like this they pack small
        a = np.asarray(a).reshape(-1, per); wide = t[1] != '8'; u, s, k = ('u2', 'i2', 15) if wide else ('u1', 'i1', 7); q = a.astype({'u8': 'u1', 'i8': 'i1', 'u16': 'u2', 'i16': 'i2'}[t]).view(u) if t != 'f16' else a.astype('f2').view('u2')
        d = np.diff(q, axis=0, prepend=np.zeros((1, per), u)).view(s); z = ((d << 1) ^ (d >> k)).view(u).T.ravel(); return F.put(t, z, len(a), per)
    def near(F, t, a, per=1): a = np.asarray(a, 'i8').reshape(-1, per); s, u, k = ('i1', 'u1', 7) if t == 'i8' else ('i2', 'u2', 15); d = a.astype(s); z = ((d << 1) ^ (d >> k)).view(u).T.ravel(); return z.tobytes() if t == 'i8' else (z & 255).astype('u1').tobytes() + (z >> 8).astype('u1').tobytes(), z, len(a)
    def diff(F, t, a, per=1): _, z, n = F.near(t, a, per); return F.put('d' + t[1:], z, n, per)      # differences from a guess: nothing is added up, whoever reads them knows the guess
    def put(F, t, z, n, per): b = z.tobytes() if z.dtype.itemsize == 1 else (z & 255).astype('u1').tobytes() + (z >> 8).astype('u1').tobytes(); F.num.append(b); at = F.at; F.at += len(b); return [t, at, int(n), per]

    def pic(F, im, q=82, flip=True, top=None, **more):      # a picture; its first row is v = 0. top: how many bytes it may have: first the quality gives way, then the size
        im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if flip else im
        while True:
            b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, **more); b = b.getvalue()
            if not top or len(b) <= top or max(im.size) <= 256: break
            if q > 60: q -= 8
            else: im = im.resize((round(im.width * 0.1875) * 4, round(im.height * 0.1875) * 4), Image.Resampling.LANCZOS); q = 68      # (three quarters)
        F.J['pics'].append(['webp', F.pat, len(b), im.width, im.height]); F.pics.append(b); F.pat += len(b); return len(F.pics) - 1

    def shot(F, im, q=54, top=None, sub='4:2:0', least=42):      # a picture as AVIF: a quarter to a third smaller than WebP where both are equally far from the original, but only for what has grain, not for pictures of light. sub '4:4:4': all three channels as fine as each other (directions). top: how many bytes it may have: first the quality gives way, down to `least`, then the size
        im = im.convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM); kept = kit.LIB.parent / 'pics' / (hashlib.sha1(repr((im.size, q, top, sub, least)).encode() + im.tobytes()).hexdigest()[:20] + '.avif')      # (it takes a while, so what has been written once is kept beside the library)
        if kept.exists(): b = kept.read_bytes(); F.J['pics'].append(['avif', F.pat, len(b), *Image.open(io.BytesIO(b)).size]); F.pics.append(b); F.pat += len(b); return len(F.pics) - 1
        put = lambda i, q, speed: (lambda b: (i.save(b, 'AVIF', quality=q, subsampling=sub, speed=speed, max_threads=1), b.getvalue())[1])(io.BytesIO()); size = im.size; small = im
        for _ in range(7 if top else 0):
            n = len(put(small, q, 8)) * 0.95
            if n <= top or max(small.size) <= 256: break
            if q > least: q = max(least, int(q - max(1, 20 * math.log(n / top))))
            else: k = max(0.6, (top / n) ** 0.5 * 0.98); size = tuple(max(4, round(v * k / 4) * 4) for v in size); small = im.resize(size, Image.Resampling.LANCZOS)
        b = put(small, q, 5); kept.parent.mkdir(exist_ok=True); new = kept.with_suffix(f'.{os.getpid()}'); new.write_bytes(b); new.replace(kept); F.J['pics'].append(['avif', F.pat, len(b), *small.size]); F.pics.append(b); F.pat += len(b); return len(F.pics) - 1

    def write(F, out=OUT):
        F.J['need'] = sorted(set(F.J['need'])); j = json.dumps(F.J, separators=(',', ':'), ensure_ascii=False).encode(); c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); z = c.compress(struct.pack('<I', len(j)) + j + b''.join(F.num)) + c.flush(); b = b'RP01' + struct.pack('<I', len(z)) + z + b''.join(F.pics)
        out.mkdir(parents=True, exist_ok=True); p = out / f'{F.kind}_{F.name}.bin'
        if not p.exists() or p.read_bytes() != b: p.write_bytes(b)
        return p


def runs(num, r):      # a row of numbers read again (run)
    t, at, n, per = r; N = n * per; u = lambda k: np.frombuffer(num, 'u1', N, at + k).astype('i8'); q = u(0) if t[1] == '8' else u(0) | u(N) << 8; d = (q >> 1) ^ -(q & 1); d = d.reshape(per, n).T; return (d if t[0] == 'd' else np.cumsum(d, 0)).astype({'u8': 'u1', 'i8': 'i1', 'u16': 'u2', 'i16': 'i2', 'd8': 'i1', 'd16': 'i2'}[t])
def read(p):      # a pack taken apart again: its JSON, its numbers, its pictures
    b = Path(p).read_bytes(); z = struct.unpack('<I', b[4:8])[0]; h = zlib.decompress(b[8:8 + z], -15); n = struct.unpack('<I', h[:4])[0]; return json.loads(h[4:4 + n]), h[4 + n:], b[8 + z:]


# ------------------------------------------------------------------------- pieces for the light map: every thing is cut into pieces that look one of six ways, each laid flat as it is seen from there
def pieces(a):
    n, v, co = a['n'], a['v'], a['co'].astype('f8'); nf = len(n); f = np.repeat(np.arange(nf), n); s = np.concatenate([[0], np.cumsum(n)[:-1]]).astype('i8'); nxt = np.arange(len(v)) + 1; nxt[s + n - 1] = s
    p = co[v]; c = np.cross(p - p[s][f], p[nxt] - p[s][f]); N = np.add.reduceat(c, s, axis=0) / 2; A = np.linalg.norm(N, axis=1); u = N / np.maximum(A, 1e-12)[:, None]; six = np.stack([-u[:, 0], u[:, 0], -u[:, 1], u[:, 1], -u[:, 2], u[:, 2]], 1); way = six.argmax(1)
    _, w = np.unique(np.round(co * 2e4).astype('i8'), axis=0, return_inverse=True); w = w.ravel()[v].astype('i8'); e = np.sort(np.stack([w, w[nxt]], 1), 1); k = e[:, 0] * (w.max() + 1) + e[:, 1]; o = np.argsort(k, kind='stable'); same = np.nonzero(k[o][1:] == k[o][:-1])[0]; f1, f2 = f[o[same]], f[o[same + 1]]      # sides that share an edge
    for i in range(4):      # what stands askew goes with its bigger neighbors: a bevel with the side it belongs to
        vote = np.zeros((nf, 6)); np.add.at(vote, (f1, way[f2]), A[f2]); np.add.at(vote, (f2, way[f1]), A[f1]); vote[np.arange(nf), way] += A * 1.01; vote[six < 0.42] = 0; way = np.where(vote.max(1) > 0, vote.argmax(1), way)
    lab = np.arange(nf); g = (way[f1] == way[f2]) & (a['mi'][f1] == a['mi'][f2]); f1, f2 = f1[g], f2[g]
    while True:
        old = lab.copy(); m = np.minimum(lab[f1], lab[f2]); np.minimum.at(lab, f1, m); np.minimum.at(lab, f2, m); lab = np.minimum(lab, lab[lab])
        if (lab == old).all(): break
    lab = compact(lab, way, p, f, A, f1, f2); _, ch = np.unique(lab, return_inverse=True); ch = ch.ravel(); nc = ch.max() + 1; cw = np.zeros(nc, 'i8'); cw[ch] = way; ax = cw // 2; q = p * [1, -1, 1]; q = np.where((ax[ch][f] == 0)[:, None], q[:, [1, 2]], np.where((ax[ch][f] == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]])); c = ch[f]      # (laid out along the page's axes)
    lo, hi = np.full((nc, 2), 1e9), np.full((nc, 2), -1e9); np.minimum.at(lo, c, q); np.maximum.at(hi, c, q); size = hi - lo; z = np.zeros(nc); ar = np.zeros(nc); np.add.at(ar, ch, A); np.add.at(z, ch, A * np.add.reduceat(p[:, 2], s) / n)
    mid = np.zeros((nc, 3)); np.add.at(mid, c, p); mid /= np.maximum(1, np.bincount(c, minlength=nc))[:, None]; made = np.zeros(nc, 'i8'); made[ch] = a['mi']; return dict(c=c, rel=(q - lo[c]) / np.maximum(size[c], 1e-9), size=size, way=cw, z=z / np.maximum(ar, 1e-12), area=ar, mid=mid, mi=made)


def compact(lab, way, p, f, A, f1, f2):      # a piece that fills little of its rectangle (the top of a skirting board that runs round the room, a grille) is cut up and put together again only where that wastes little
    nf = len(lab); ax = way // 2; U, V = np.where(ax == 0, 1, 0), np.where(ax == 2, 1, 2); lo, hi = np.full((nf, 2), 1e9), np.full((nf, 2), -1e9); q = np.stack([p[np.arange(len(f)), U[f]], p[np.arange(len(f)), V[f]]], 1); np.minimum.at(lo, f, q); np.maximum.at(hi, f, q)
    L, H = np.full((nf, 2), 1e9), np.full((nf, 2), -1e9); np.minimum.at(L, lab, lo); np.maximum.at(H, lab, hi); full = np.zeros(nf); np.add.at(full, lab, A); box = np.maximum(H - L, 0).prod(1); bad = (box > 0.05) & (full < box * 0.3); cut = bad[lab]
    if not cut.any(): return lab
    lab = np.where(cut, np.arange(nf), lab); top = {i: i for i in np.nonzero(cut)[0].tolist()}; R = {i: (*lo[i].tolist(), *hi[i].tolist()) for i in top}
    def find(i):
        while top[i] != i: top[i] = top[top[i]]; i = top[i]
        return i
    area = lambda r: (r[2] - r[0] + 0.02) * (r[3] - r[1] + 0.02)
    for _ in range(3):
        for a, b in zip(f1[cut[f1]].tolist(), f2[cut[f1]].tolist()):
            a, b = find(a), find(b)
            if a != b:
                r, s = R[a], R[b]; u = (min(r[0], s[0]), min(r[1], s[1]), max(r[2], s[2]), max(r[3], s[3]))
                if area(u) < 1.4 * (area(r) + area(s)): top[b] = a; R[a] = u
    for i in top: lab[i] = find(i)
    return lab


def dense(P):      # how finely the light on a piece is kept: what people look at (floors, table tops, walls at the height of the eyes) finer than undersides and the tops of cupboards
    w, z = P['way'], P['z']; return np.where(w == 4, np.where(z > 2.2, 0.55, 0.3), np.where(w == 5, np.where(z > 1.75, 0.35, 1.0), np.where(z > 2.3, 0.7, 0.9)))


def rects(P, px): return np.maximum(1, np.round(P['size'] * (dense(P) * px)[:, None]).astype('i8') + (P['size'] > 0.012))      # how many dots wide and high each piece is


def share(P, wh):      # crumbs (four dots or less) that look the same way and are near each other share one dot -> of each piece the place it gets, the sizes of these places
    tiny = wh.prod(1) <= 4; key = np.concatenate([np.where(tiny, 0, np.arange(1, len(wh) + 1))[:, None], np.where(tiny[:, None], np.concatenate([P['way'][:, None], P['mi'][:, None], np.floor(P['mid'] / 0.25).astype('i8')], 1), 0)], 1); _, first, slot = np.unique(key, axis=0, return_index=True, return_inverse=True); return slot.ravel(), np.where(tiny[first][:, None], 1, wh[first])


def lay(wh, W):      # puts rectangles into a strip W wide, lowest place first (the edge of what is there is kept as a line of steps) -> places, height
    n = len(wh); at = np.zeros((n, 2), 'i8'); order = sorted(range(n), key=lambda i: (-wh[i][1], -wh[i][0], i)); sk = [[0, 0, W]]; top = 0      # steps: x, y, width
    for i in order:
        w, h = int(wh[i][0]), int(wh[i][1]); best = None
        for j in range(len(sk)):
            x, y, r = sk[j][0], 0, w
            if x + w > W: break
            k = j
            while r > 0:
                y = max(y, sk[k][1]); r -= sk[k][2]; k += 1
                if best and y >= best[0]: break
            else: best = (y, x, j)
        y, x, j = best; at[i] = x, y; top = max(top, y + h); r = w
        while r > 0:
            if sk[j][2] <= r: r -= sk[j][2]; sk.pop(j)
            else: sk[j][0] += r; sk[j][2] -= r; r = 0
        sk.insert(j, [x, y + h, w])
        if j + 1 < len(sk) and sk[j + 1][1] == y + h: sk[j][2] += sk[j + 1][2]; sk.pop(j + 1)
        if j and sk[j - 1][1] == y + h: sk[j - 1][2] += sk[j][2]; sk.pop(j)
    return at, top


def coords(P, wh, at):      # where each corner lies in the bake, in dots. (In the page the edge of a piece lies on the middle of its outermost dots, so that nothing of its neighbors is ever read and no dot is wasted between them: 53_pack.js, lay. In the bake it lies a little further out, so that these dots are inside the thing)
    w = wh[P['c']].astype('f8'); return at[P['c']] + np.where(w > 1, 0.25 + P['rel'] * (w - 0.5), 0.02 + P['rel'] * 0.96)


def lit(a, P, slot, sw, at, W, H): _, f = np.unique(slot, return_index=True); a['pc'], a['pt'], a['dots'] = slot[P['c']], np.concatenate([np.array([0, 2, 1])[P['way'][f] // 2][:, None], at, sw], 1), [int(W), int(H)]      # for the pack: which piece each corner belongs to; of each piece the page's axis along which it is seen, its place and its size in dots


# ------------------------------------------------------------------------- materials
hexa = lambda c: c if isinstance(c, str) else '#%02x%02x%02x' % tuple(int(255 * min(1, max(0, v)) + 0.5) for v in c)
screen = lambda x: 12.92 * x if x < 0.0031308 else 1.055 * max(x, 0) ** (1 / 2.4) - 0.055
says = lambda m: json.loads(m['room']) if m and 'room' in m else {}
def lib_meta(name): p = kit.LIB / 'mats' / str(name) / 'meta.json'; return json.loads(p.read_text()) if name and p.exists() else {}
def info(m, F, extra=(), folder=None):      # -> what the pack says of a material, and a key: all with the same key are drawn at once
    q = says(m)
    if not q:      # (somebody's own shader: at least its color)
        b = m and m.use_nodes and m.node_tree.nodes.get('Principled BSDF'); v = lambda k, d: b.inputs[k].default_value if b else d; q = dict(color=[screen(x) for x in v('Base Color', (0.5, 0.5, 0.5))[:3]], rough=round(v('Roughness', 0.6), 2), metal=round(v('Metallic', 0), 2)); print('(material "%s" of %s says nothing of itself: plain color)' % (m.name if m else 'none', F.name))
    slot = q.get('slot'); d = {}; keep = lambda **k: d.update({a: (round(v, 3) if isinstance(v, float) else v) for a, (v, none) in k.items() if v is not None and v != none}); apart = slot if slot and slot != 'tint' and (extra is True or any(k in extra for k in slot.split('|'))) else None; bare = m.name.split('.')[0] if m else ''
    if bare in ('ice', 'foam', 'steam', 'liquid'): d['name'] = bare
    if (sort := q.get('sort') or lib_meta(q.get('lib')).get('sort')): d['sort'] = sort      # cloth, leaf, shade: how light goes along it or through it
    if 'contact' in q: return dict(contact=1, name='contact'), ('contact', 0)      # the soft shade under a plate or a cup: how dark is in the tone of its points
    if 'glass' in q: d.update(glass=1, color=hexa(q['color'])); keep(rough=(q.get('rough', 0), 0), slot=(slot, None)); return d, ('glass', bare if 'name' in d else 0)
    if 'liquid' in q: d.update(liquid=1, name=bare, color=hexa(q['color']), rough=q.get('rough', 0.03)); keep(slot=(slot, None)); return d, ('liquid', m.name)
    if 'pic' in q: d.update(show=q['pic'], w=round(q['w'], 3), h=round(q['h'], 3), rough=q.get('rough', 0.6)); keep(glow=(q.get('glow', 0), 0)); return d, ('show', q['pic'], d['w'], d['h'], d.get('glow'))
    if 'glow' in q and 'color' in q: d.update(glow=q['glow'], color=hexa(q['color'])); keep(slot=(slot, None)); return d, ('plain', apart, d.get('name'), None)
    if 'own' in q or 'lib' in q and (kit.LIB / 'mats' / q['lib'] / 'meta.json').exists():
        if 'lib' in q: d['lib'] = q['lib']
        elif 'from' in q: d['lib'] = '%s_%s' % (q['from'], q['own'])      # (several props share it: a surface like any other)
        else: d['own'] = own(F, q.get('home') or folder, str(q['own']))
        if 'lib' in d: F.J['need'].append('mat_' + d['lib'])
        keep(color=(hexa(q.get('tint', '#ffffff')), '#ffffff'), size=(q.get('size', 1), 1), rough=(q.get('rough', 1), 1), metal=(q.get('metal', 0), 0), bump=(q.get('bump', 1), 1), coat=(q.get('coat', 0), 0), flat=(q.get('plain', 0), 0), cut=(q.get('alpha', 0), 0), two=(q.get('two', 0), 0), glow=(q.get('glow', 0), 0), slot=(slot, None))      # (glow: the picture shines as well, on top of the light on it)
        return d, ('pic', d.get('lib', d.get('own')), d.get('flat'), d.get('cut'), d.get('two'), d.get('glow'), d.get('sort'), slot if slot != 'tint' else None, d.get('name'))
    if 'lib' in q: q = dict(color=q.get('tint', '#9a958c'), rough=0.6 * q.get('rough', 1), metal=q.get('metal', 0), coat=q.get('coat', 0), two=q.get('two', 0))      # (not in the library yet)
    d.update(color=hexa(q['color'])); keep(rough=(q.get('rough', 0.55), 1), metal=(q.get('metal', 0), 0), coat=(q.get('coat', 0), 0), two=(q.get('two', 0), 0), slot=(slot, None)); return d, ('plain', apart, d.get('name'), d.get('two'), d.get('sort'))


def fine(size): return max(512, min(1024, 2 ** round(math.log2(max(0.05, size) * 1200))))      # how many dots a picture needs that is so many meters wide: about one to a millimeter, nobody gets nearer
def pics(d, name='', top=1024):      # color, and normal with roughness, from a folder: two pictures or None, no more than `top` dots wide
    f = lambda k: next((Image.open(p) for e in ('png', 'jpg', 'jpeg', 'webp') if (p := d / f'{name}{k}.{e}').exists()), None); c, n, r = f('color'), f('normal'), f('rough')
    if c is not None: c = c.convert('RGBA' if c.mode in ('RGBA', 'LA') or 'transparency' in c.info else 'RGB')
    less = lambda im: im if im is None or max(im.size) <= top else im.resize(tuple(max(1, round(v * top / max(im.size))) for v in im.size), Image.Resampling.LANCZOS); c = less(c)
    if n is None and r is None: return c, None
    n, r = less(n and n.convert('RGB')), less(r and r.convert('L')); size = (n or r).size; q = np.array(n.convert('RGB')) if n is not None else np.full((size[1], size[0], 3), 128, 'u1'); q[..., 2] = np.asarray(r.convert('L').resize(size, Image.Resampling.LANCZOS)) if r is not None else 255; return c, Image.fromarray(q)


def color(F, c, q, top=None):      # colors run on under the cut-out parts, so that leaves have no pale rims
    if c.mode != 'RGBA': return F.shot(c, q - 18, top and int(top * 0.58))
    a = np.asarray(c).astype('f4'); w = (a[..., 3:] > 128).astype('f4'); lv = [(a[..., :3] * w, w)]; up = lambda x, s: x.repeat(2, 0).repeat(2, 1)[:s[0], :s[1]]
    while max(lv[-1][0].shape[:2]) > 1: h = lambda x: (lambda y: (y[0::2, 0::2] + y[1::2, 0::2] + y[0::2, 1::2] + y[1::2, 1::2]) / 4)(np.pad(x, ((0, x.shape[0] % 2), (0, x.shape[1] % 2), (0, 0)), 'edge')); lv.append(tuple(h(x) for x in lv[-1]))
    out = lv[-1][0] / np.maximum(lv[-1][1], 1e-6)
    for c1, w1 in reversed(lv[:-1]): out = np.where(w1 > 0, c1 / np.maximum(w1, 1e-6), up(out, w1.shape))
    return F.pic(Image.fromarray(np.concatenate([out.round().clip(0, 255), a[..., 3:]], 2).astype('u1'), 'RGBA'), q, top=top, exact=True, alpha_quality=80)


def both(F, d, s, size=1):      # the pictures of a surface (color, nr) into a pack. A prop's meta.json may say how fine: "pics": {"color": [768, 66], "nr": [512, 64]} (dots, quality)
    say = (json.loads((d / 'meta.json').read_text()) if (d / 'meta.json').exists() else {}).get('pics') if s or d.name.startswith('out_') else None; say = say if isinstance(say, dict) else {}; right = lambda v: isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v); w = {k: say[k] if right(say.get(k)) else [1024 if s else fine(size), None] for k in ('color', 'nr')}; c = pics(d, s, w['color'][0])[0]; nr = pics(d, s, w['nr'][0])[1]; out = {}
    if c is not None: q = w['color'][1]; out['color'] = color(F, c, q or 76, None if q else 45000 if s or size < 0.7 else 90000)
    if nr is not None: q = w['nr'][1]; out['nr'] = F.shot(nr, (q or 72) - 26, None if q else 15500 if s or size < 0.7 else 34000, '4:4:4', 36)
    return out, c


def own(F, home, name):
    if (home, name) in F.sets: return F.sets[home, name]
    d = both(F, kit.LIB / 'props' / str(home), name + '_')[0]
    if not d: print('(no pictures "%s" in props/%s)' % (name, home))
    L = F.J.setdefault('own', []); L.append(d); F.sets[home, name] = len(L) - 1; return len(L) - 1


# ------------------------------------------------------------------------- meshes
def octa(n):
    n = n / np.maximum(1e-9, np.abs(n).sum(1, keepdims=True)); s = np.where(n[:, :2] >= 0, 1, -1); q = np.where(n[:, 2:] < 0, (1 - np.abs(n[:, [1, 0]])) * s, n[:, :2]); return np.round(q * 127).astype('i8')


def whole(me):      # a mesh as arrays (kit.arrays), cut into triangles as well: tri (three corners each) and trif (the side they are from)
    a = kit.arrays(me); me.calc_loop_triangles(); n = len(me.loop_triangles); t, f = np.empty(n * 3, 'i4'), np.empty(n, 'i4'); me.loop_triangles.foreach_get('loops', t); me.loop_triangles.foreach_get('polygon_index', f); a['tri'], a['trif'] = t.reshape(-1, 3), f; return a


def strip(T, W):      # triangles in an order in which each shares a side with the one before wherever it can (T: their points, W: the place of each point): the numbers get small, and the next point can be guessed
    n = len(T); w = W[T].tolist(); E = {}
    for i, (a, b, c) in enumerate(w):
        for e in ((a, b), (b, c), (c, a)): E.setdefault(e, []).append(i)
    done, out, stack, cur, i = [False] * n, [], [], 0, None; free = lambda i: [k for a, b in zip(w[i], w[i][1:] + w[i][:1]) for k in E.get((b, a), ()) if not done[k]]
    while len(out) < n:
        while i is None and stack: k = stack.pop(); i = None if done[k] else k
        while i is None: i = None if done[cur] else cur; cur += 1
        done[i] = True; out.append(i); L = free(i)
        if len(L) > 1: L.sort(key=lambda k: len(free(k))); stack += L[:0:-1]
        i = L[0] if L else None
    return np.array(out, 'i8')


def angle(c): a = abs(c); r = math.sqrt(1 - a) * (1.5707288 + a * (-0.2121144 + a * (0.074261 - 0.0187293 * a))) if a < 1 else 0.0; return 3.14159265 - r if c < 0 else r      # from its cosine: near enough, and the same to the last digit wherever it is worked out
def faces(T, P, dull):      # which way each point looks, going by the triangles around it, written as `octa` does: a first guess. unknit() in 53_pack.js does the same, step by step
    P = [tuple(map(float, p)) for p in P]; S = [[0.0, 0.0, 0.0] for _ in P]; sq = math.sqrt; m, top = (63.5, 63) if dull else (127, 127)
    for t in T:
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = P[t[0]], P[t[1]], P[t[2]]; e = (bx - ax, by - ay, bz - az), (cx - bx, cy - by, cz - bz), (ax - cx, ay - cy, az - cz); u, v = e[0], e[1]; x, y, z = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]; l = sq(x * x + y * y + z * z)
        if not l: continue
        x, y, z = x / l, y / l, z / l; d = [sq(u[0] * u[0] + u[1] * u[1] + u[2] * u[2]) for u in e]
        for j in (0, 1, 2): i = (j + 2) % 3; u, v = e[j], e[i]; w = angle(-(u[0] * v[0] + u[1] * v[1] + u[2] * v[2]) / (d[j] * d[i])); s = S[t[j]]; s[0] += x * w; s[1] += y * w; s[2] += z * w
    out = []; f = lambda v: max(-top, min(top, math.floor(v * m + 0.5)))
    for x, y, z in S:
        l = abs(x) + abs(y) + abs(z); a, b = (x / l, y / l) if l > 1e-9 else (0.0, 0.0)
        if z < 0: a, b = (1 - abs(b)) * (1 if a >= 0 else -1), (1 - abs(a)) * (1 if b >= 0 else -1)
        out.append((f(a), f(b)))
    return out


def knit(F, T, r, bare, lit, many, dull):      # the shape of a mesh in as few bytes as it will go: whatever can be guessed from what went before is written as the difference from that guess, which the reader makes as well (unknit() in 53_pack.js). T: triangles in the order of `strip`, r: a row for each point (place, direction, uv, piece of the light map, material, tone) -> what the pack says, the points in their new order
    num, rows, G, side, third, free, prev = {}, [], [], [], [], [], (-1, -2, -3)
    for t in T.tolist():      # which side it shares with the triangle before (1 to 3; 0: none), then what is not known by that. Points are numbered in the order in which they come up; a corner is written as the distance from the next new number
        a, b, c = t; q = None
        for i in (0, 1, 2):
            x, y = prev[(i + 1) % 3], prev[i]; q = (a, b, c) if x == a and y == b else (b, c, a) if x == b and y == c else (c, a, b) if x == c and y == a else None
            if q: break
        hit = i + 1 if q else 0; h = len(rows)
        if not q: s = [num.get(v, 1 << 30) for v in t]; k = s.index(max(s)); k = k if s[(k + 1) % 3] <= h else (k + 1) % 3 if s[(k + 2) % 3] <= h else k; q = (t[(k + 1) % 3], t[(k + 2) % 3], t[k])      # (new ones last)
        side.append(hit)
        for j, v in enumerate(q):
            if v not in num: num[v] = len(rows); rows.append(v)
            if not hit: free.append(h - num[v]); h = max(h, num[v] + 1)
            elif j == 2: third.append(h - num[v])
        G.append(tuple(num[v] for v in q)); prev = q
    r = r[rows]; P, N, Q, L, mi, tone = r[:, :3].tolist(), r[:, 3:5].tolist(), r[:, 5:7].tolist(), r[:, 7].tolist(), r[:, 8].tolist(), r[:, 9].tolist(); flat = [v for q in G for v in q]; at, part, W, U, E = {}, {}, [], [], {}; again, dp, dn, dq, dt, dl, dm = [], [], [], [], [], [], []; hi = 0
    for i, q in enumerate(G):
        for j in (0, 1, 2):
            v = q[j]
            if v < hi: continue
            x, y = q[(j + 1) % 3], q[(j + 2) % 3]; kx, ky = x < hi, y < hi; hi = v + 1; near = y if ky else x if kx else v - 1; c = -1
            if kx and ky: c = E.get((W[y], W[x]), -1); c = E.get((W[x], W[y]), -1) if c < 0 else c      # (the triangle on the other side of the edge between the two that are known: its third corner)
            n = len(U); k = at.setdefault(tuple(P[v]), n); again.append(n - k); W.append(k)
            if k == n:      # (a place where no point has been yet)
                g = (0, 0, 0) if near < 0 else U[W[near]]; p = P[v]; U.append(p)
                if c >= 0: a, b, o = U[W[x]], U[W[y]], U[W[flat[c]]]; g = (a[0] + b[0] - o[0], a[1] + b[1] - o[1], a[2] + b[2] - o[2])
                dp.append((p[0] - g[0], p[1] - g[1], p[2] - g[2]))
            g = (0, 0) if near < 0 else Q[near]
            if c >= 0:
                k = c - c % 3; a, b = flat[k + (c + 1) % 3], flat[k + (c + 2) % 3]
                if a == y and b == x or a == x and b == y: o = Q[flat[c]]; g = (Q[x][0] + Q[y][0] - o[0], Q[x][1] + Q[y][1] - o[1])
            dq.append((Q[v][0] - g[0], Q[v][1] - g[1])); g = (0, 0) if near < 0 else N[near]; dn.append((N[v][0] - g[0], N[v][1] - g[1])); dt.append(tone[v] - (255 if near < 0 else tone[near]))
            if not (kx or ky): n = len(part); dl.append(n - part.setdefault(L[v], n)); dm.append(mi[v])
        a, b, c = q; E[W[a], W[b]] = i * 3 + 2; E[W[b], W[c]] = i * 3; E[W[c], W[a]] = i * 3 + 1
    tries = [np.array(dn, 'i8'), r[:, 3:5] - np.array(faces(G, P, dull), 'i8')]; size = [len(zlib.compress(F.near('i8', q)[0], 6)) for q in tries]; k = size[1] < size[0]
    M = dict(n=len(r), side=F.put('u8', np.array(side, 'u1'), len(side), 1), third=F.diff('i16', third), free=F.diff('i16', free), again=F.diff('i16', again), dp=F.diff('i16', dp, 3), dn=F.diff('i8', tries[k], 2), by=int(k) + 2 * dull)
    if not bare: M['dq'] = F.diff('i16', dq, 2)
    if lit: M['dl'] = F.diff('i16', dl)
    if many: M['dm'] = F.put('u8', np.array(dm, 'u1'), len(dm), 1)
    if (r[:, 9] < 255).any(): M['dt'] = F.diff('i8', dt)
    return M, r, np.array(G, 'i8'), list(part)


# Where a corner of one surface stands on the side of another (a wall with a window beside one without), the graphics card leaves a dot open here and there, and in the dark corner of a room the bright street shines through. So such a side is cut at that corner: then both have the same points.
def along(V):      # places (whole numbers) -> for each of the three directions all of them, sorted by the line they stand on
    V = np.unique(V, axis=0); return [np.unique(V[:, (k + 1) % 3] << 40 | V[:, (k + 2) % 3] << 20 | V[:, k]) for k in (0, 1, 2)]
def sew(row, piece, S):      # row: three corners to a triangle, each with all that the pack says of it
    t = row.reshape(-1, 3, row.shape[1]); a, b = t[..., :3], t[:, [1, 2, 0], :3]; d = a != b; one = d.sum(2) == 1; lo, n = np.zeros(one.shape, 'i8'), np.zeros(one.shape, 'i8')
    for k in (0, 1, 2): base = a[..., (k + 1) % 3] << 40 | a[..., (k + 2) % 3] << 20; i = np.searchsorted(S[k], base + np.minimum(a[..., k], b[..., k]), 'right'); m = one & d[..., k]; lo = np.where(m, i, lo); n = np.where(m, np.maximum(0, np.searchsorted(S[k], base + np.maximum(a[..., k], b[..., k]), 'left') - i), n)
    hit = np.nonzero(n.any(1))[0]
    if not len(hit): return row, piece
    def cut(A, B, C, ab, bc, ca):      # the corners that stand on each side, from its beginning to its end
        if ab: i = len(ab) // 2; return cut(A, ab[i], C, ab[:i], [], ca) + cut(ab[i], B, C, ab[i + 1:], bc, [])
        return cut(B, C, A, bc, ca, ab) if bc else cut(C, A, B, ca, ab, bc) if ca else [A, B, C]
    new, of = [], []
    for i in hit.tolist():
        c = t[i].tolist(); on = []
        for j in (0, 1, 2):
            p, q, m = c[j], c[(j + 1) % 3], n[i, j]; k = int(d[i, j].argmax()); v = (S[k][lo[i, j]:lo[i, j] + m] & 0xfffff).tolist() if m else []; v = v[::-1] if p[k] > q[k] else v; on.append([[int(math.floor(x + (y - x) * (w - p[k]) / (q[k] - p[k]) + 0.5)) for x, y in zip(p, q)] for w in v])
        r = cut(*c, *on); new += r; of += [i] * (len(r) // 3)
    keep = np.ones(len(t), bool); keep[hit] = False; return np.concatenate([t[keep].reshape(-1, row.shape[1]), np.array(new, row.dtype)]), np.concatenate([piece[keep], piece[of]])


def meshes(F, parts, step, extra=(), folder=None, table=None, tight=False):      # parts: [(arrays, [materials]), ...], each perhaps with its place in the light map (lit) -> the meshes of a pack: one for everything that can be drawn at once. tight: no light may come through where they meet
    T = F.table = table if table is not None else F.J.setdefault('mats', []); G, seen = {}, {}
    for a, ms in parts:
        ms = list(ms) or [None]; mi = np.minimum(a['mi'], len(ms) - 1)[a['trif']]
        for i in np.unique(mi):
            if says(ms[i]).get('flame'): continue      # (drawn only for Blender's pictures: the page lights real ones)
            d, key = info(ms[i], F, extra, folder)
            if d not in T: T.append(d)
            F.sizes[T.index(d)] = d.get('size', 1)
            k, j = key + (a.get('part'),) + ((a['cell'],) if 'cell' in a else ()), T.index(d); s = seen.setdefault(k, {}); G.setdefault((k, s.setdefault(j, len(s)) // 24), []).append((a, mi == i, j, math.radians(says(ms[i]).get('turn', 0))))      # (the page's shader takes 24 materials to a mesh)
    out = []; still = [a['co'][a['v'][a['tri'].ravel()]] @ AX.T for a, _ in parts if not a.get('part') and len(a['tri'])]; net = None
    if still: P = np.concatenate(still); cells = {}; [cells.setdefault(a.get('cell'), []).append(p) for a, p in zip([a for a, _ in parts if not a.get('part') and len(a['tri'])], still)]; st = max(wide(step, np.concatenate(p)) for p in cells.values()) if len(cells) > 1 else wide(step, P); at = np.floor(P.min(0) / st) * st; net = at, st, along(np.round((P - at) / st).astype('i8')) if tight else None      # (all meshes of a thing on the same net of places: where two meet no gap opens between them)
    for (key, _), L in G.items():
        if max(len(L), 1): c = [a['tri'][on].ravel() for a, on, _, _ in L]
        cat = lambda f: np.concatenate([f(a, k, on, i, w) for (a, on, i, w), k in zip(L, c)]); turned = lambda uv, w: uv if not w else np.stack([uv[:, 0] * math.cos(w) - uv[:, 1] * math.sin(w), uv[:, 0] * math.sin(w) + uv[:, 1] * math.cos(w)], 1)
        co, nor, uv = cat(lambda a, k, *_: a['co'][a['v'][k]]).astype('f8'), cat(lambda a, k, *_: a['nor'][k]).astype('f8'), cat(lambda a, k, on, i, w: turned(a['uv'][k].astype('f8'), w)); lm = None
        if all('pt' in a for a, *_ in L): off = np.cumsum([0] + [len(a['pt']) for a, *_ in L]); lm = (np.concatenate([a['pc'][k] + o for (a, *_), k, o in zip(L, c, off)]), np.concatenate([a['pt'] for a, *_ in L]), L[0][0]['dots'])
        tone, m, piece = cat(lambda a, k, *_: a['tone'][a['v'][k]]), cat(lambda a, k, on, i, w: np.full(len(k), i)), cat(lambda a, k, on, *_: a['piece'][a['trif'][on]]); used = list(dict.fromkeys(m.tolist())); mi = np.searchsorted(np.sort(used), m); mi = np.argsort(used)[mi]
        if piece.any(): o = np.argsort(piece, kind='stable'); k = (o[:, None] * 3 + np.arange(3)).ravel(); co, nor, uv, tone, mi, piece = co[k], nor[k], uv[k], tone[k], mi[k], piece[o]; lm = lm and (lm[0][k], *lm[1:])      # a dish: in the order in which it is eaten
        out += mesh(F, co, nor, uv, lm, tone, mi, used, step, key, piece, L[0][0], net)
    return out


def wide(step, P): return math.ceil(max(step, float(np.ptp(P, axis=0).max()) / 65400) * 2e4 - 1e-6) / 2e4
def mesh(F, co, nor, uv, lm, tone, mi, used, step, key, piece, a0, net=None):
    co, nor, uv, tone = [np.nan_to_num(q, nan=v, posinf=v, neginf=v) for q, v in ((co, 0), (nor, 0), (uv, 0), (tone, 1))]
    P, N = co @ AX.T, nor @ AX.T; at, st, seams = net if net and not a0.get('part') else (None, wide(step, P), None); at = np.floor(P.min(0) / st) * st if at is None else at
    p = np.round((P - at) / st).astype('i8'); bare = key[0] in ('plain', 'liquid', 'glass', 'contact'); uv = np.clip(uv, 0, 1) if key[0] == 'show' else uv * 0 if bare else uv - np.floor(uv.min(0))
    u0 = uv.min(0); size = min([F.sizes.get(i, 1) for i in used] or [1]); ust = max(1 / 2048 if key[0] == 'show' or np.abs(uv).max() <= 1.001 else min(0.002, max(0.0004, size / 512)), float((uv.max(0) - u0).max()) / 65500); q = np.round((uv - u0) / ust).astype('i8'); lit = lm is not None and key[0] not in ('glass', 'contact'); l = lm[0] if lit else np.zeros(len(p), 'i8')
    n = octa(N); dull = not F.shiny(used); n = np.floor(n / 2 + 0.5).astype('i8').clip(-63, 63) if dull else n      # (on what is dull nobody sees a direction that is one degree off: half as fine)
    row = np.concatenate([p, n, q, l[:, None], mi[:, None], np.round(tone * 255).astype('i8')[:, None]], 1)
    if seams and key[0] not in ('glass', 'contact'): row, piece = sew(row, piece, seams); p = row[:, :3]; l = row[:, 7]
    if a0.get('cell'): o = row[:, :3].min(0); row = row - np.concatenate([o, np.zeros(row.shape[1] - 3, 'i8')]); p = row[:, :3]; at = at + o * st      # (an arm of a hall begins where it begins, so that its numbers are small enough; the net it lies on is that of the whole)
    _, first, ix = np.unique(row, axis=0, return_index=True, return_inverse=True); ix = ix.reshape(-1, 3); w = np.unique(p, axis=0, return_inverse=True)[1].reshape(-1, 3); ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2])      # (triangles that have no area any more are left out)
    ix, piece = ix[ok], piece[ok]; out = []; todo = [np.arange(len(ix))]
    while todo:      # no more than 65,535 points in one mesh, and every piece of the light map in one of them
        k = todo.pop(0); i = ix[k]; pts, f, inv = np.unique(i.ravel(), return_index=True, return_inverse=True)
        if len(pts) > 65535: o = np.argsort(l[first[i[:, 0]]], kind='stable'); e = l[first[i[o, 0]]]; c = len(k) // 2; c = int(np.searchsorted(e, e[c])) or int(np.searchsorted(e, e[c], 'right')) if lit else c; todo = [k[o[:c]], k[o[c:]]] + todo; continue
        inv = inv.reshape(-1, 3); e = piece[k]; r = row[first[pts]]; place = np.unique(r[:, :3], axis=0, return_inverse=True)[1].ravel(); o = np.concatenate([np.nonzero(e == j)[0][strip(inv[e == j], place)] for j in np.unique(e)]); k = k[o]
        M, r, G, seen = knit(F, inv[o], r, bare, lit, len(used) > 1, dull); M.update(m=used, at=[round(float(v), 6) + 0.0 for v in at], step=round(st, 7))
        if not bare: M.update(uvat=R4(u0), uvstep=round(ust, 7))
        if lit: pt = lm[1][seen]; F.rects.append(pt[:, 1:]); M.update(pt=F.run('u16', pt, 5), dots=lm[2])
        if F.check is not None: F.check.append((M, r, G, lm if lit else None))      # (for tests: what must come out again)
        if a0.get('cell'): M['arm'] = a0['cell']
        if a0.get('part'): M.update(part=a0['part'], pivot=R4(AX @ np.array(a0['pivot'])))
        if piece.any(): e = piece[k]; M['pieces'] = [[int((e < j).sum()) * 3, int((e == j).sum()) * 3] for j in range(int(piece.max()) + 1)]
        out.append(M)
    return out


# ------------------------------------------------------------------------- a prop
PX = 22      # dots of light per meter on props
KEPT = {}
def tile(me, meta=None, px=PX):      # how the light on a prop is laid out: a: its arrays, P: its pieces, wh: their size in dots; slot: the place each gets (crumbs share one), sw, at: size and place of these in a tile of W x H dots. how: 'tile'; what is small has light from six sides instead ('cube'), what is mostly leaves that of the air around it ('grid')
    k = me.name_full
    if k in KEPT: return KEPT[k]
    a = whole(me); size = a['co'].max(0) - a['co'].min(0); two = np.array([bool(says(m).get('alpha') or (says(m).get('sort') or lib_meta(says(m).get('lib')).get('sort')) == 'leaf') for m in me.materials] or [False]); lm = (meta or {}).get('lm')
    if lm == 0 or lm is None and size.max() <= SMALL: r = dict(a=a, how='cube', W=0, H=0)
    elif lm is None and two[np.minimum(a['mi'], len(two) - 1)].mean() > 0.5: r = dict(a=a, how='grid', W=0, H=0)
    else: P = pieces(a); wh = rects(P, px * (lm or 1)); slot, sw = share(P, wh); W = max(int(sw[:, 0].max()), int(math.ceil(math.sqrt(sw.prod(1).sum() * 1.08)))); at, H = lay(sw, W); lit(a, P, slot, sw, at, W, H); r = dict(a=a, how='tile', W=W, H=H, P=P, wh=wh, slot=slot, sw=sw, at=at)
    KEPT[k] = r; return r


OURS = 'v kind name need pics own mats meshes light tile tris src source what box slots at'.split()      # (what a pack says itself; the rest of a prop's meta.json is passed on)
def fit(t): return hashlib.sha1(t['a']['pt'].astype('i4').tobytes() + t['a']['pc'].astype('i4').tobytes()).hexdigest()[:8]      # how its light is laid out: a room baked with another shape of the prop does not fit it (the page then takes the light of the air for its copies, table() says so)
def prop(F, me, meta, table=None, folder=None):      # a prop into a pack
    t = tile(me, meta); a, W, H = t['a'], t['W'], t['H']; size = a['co'].max(0) - a['co'].min(0); d = {k: v for k, v in meta.items() if k not in OURS and v is not None}; d.update(size=R3(meta.get('size') or size), light=t['how'], tris=len(a['tri']), meshes=meshes(F, [(a, me.materials)], min(0.001, max(0.0002, float(size.max()) / 2048)), True, folder, table)); W and d.update(tile=[W, H], fit=fit(t)); return d


def pack_prop(name, out=OUT):
    d = kit.LIB / 'props' / name
    if not (d / 'prop.blend').exists(): print('(no "%s" in the library yet)' % name); return None
    with bpy.data.libraries.load(str(d / 'prop.blend')) as (src, dst): dst.objects = kit.named(src.objects)
    F = File('prop', name); F.J['src'] = stamp(d, more=KNIT); F.J.update(prop(F, dst.objects[0].data, json.loads((d / 'meta.json').read_text()) if (d / 'meta.json').exists() else {}, folder=name)); return F.write(out)


def home(name):      # the folder and the first part of the file names of a surface: mats/<name>/, or a set of pictures that several props share
    if (kit.LIB / 'mats' / name).is_dir(): return kit.LIB / 'mats' / name, ''
    p = name.split('_'); return next(((d, '_'.join(p[i:]) + '_') for i in range(1, len(p)) if (d := kit.LIB / 'props' / '_'.join(p[:i])).is_dir() and list(d.glob('_'.join(p[i:]) + '_*'))), (None, ''))


def pack_mat(name, out=OUT):
    d, s = home(name)
    if not d: print('(no surface "%s" in the library yet)' % name); return None
    meta = json.loads((d / 'meta.json').read_text()) if not s else dict(size=1); F = File('mat', name); F.J.update(src=stamp(d, s), size=meta.get('size', 1), metal=meta.get('metal', 0))
    p, c = both(F, d, s, meta.get('size', 1)); F.J.update(p)
    if c is not None: F.J['avg'] = '#%02x%02x%02x' % tuple(int(v + 0.5) for v in np.asarray(c.convert('RGB')).reshape(-1, 3).mean(0))
    return F.write(out)


def stamp(d, s='', more=''): h = hashlib.sha1((str(SAME) + str(more) + (json.dumps(json.loads((d / 'meta.json').read_text()).get('pics')) if s and (d / 'meta.json').exists() else '')).encode()); [h.update(p.name.encode() + p.read_bytes()) for p in sorted(d.glob(s + '*')) if p.is_file() and p.name not in ('look.png',) and p.suffix != '.blend1']; return h.hexdigest()[:10]


# ------------------------------------------------------------------------- a room, as it stands in the kit
def static(K): bpy.context.view_layer.update(); return [o for o in K.col['shell'].objects if o.type == 'MESH' and len(o.data.polygons)], [o for o in K.col['props'].objects if o.type == 'MESH']      # the shell's things, the copies of props


def together(ms):      # which materials of a thing are drawn in one mesh (info gives them the same key): only these may share a piece of the light map, because the page finds a piece's edges in the mesh it belongs to
    kind = lambda q: ('pic', str(q.get('lib') or [q.get('from'), q.get('own')]), *[q.get(k) for k in ('plain', 'alpha', 'two', 'glow', 'sort', 'slot')]) if 'lib' in q or 'own' in q else ('other', json.dumps({k: v for k, v in q.items() if k not in ('color', 'rough', 'metal', 'coat')}, sort_keys=True)); L = [kind(says(m)) for m in ms] or [0]; return np.array([L.index(k) for k in L])


OUTER = ('front', 'door', 'door_l', 'door_r')      # parts that stand in the street: the light of the town falls on them, they have none of the room's
def layout(K, px=22, wide=1024):      # where everything lies in the room's light map: shell: [things with their pieces], copies: [props with their tiles]; outer: what stands in the street; shade: what only the light meets. o['one']: what lies in one plane is lit in one piece, whatever it is made of (a floor of two colors of stone)
    shell, props = static(K); shade = [dict(o=o, a=kit.shift(whole(o.data), np.array(o.matrix_world))) for o in shell + props if o.get('shade')]; shell, props = [[o for o in L if not o.get('shade')] for L in (shell, props)]; S, X = [], []      # (shade: what is there for the light only)
    for o in shell:
        if o.get('part') in OUTER: M = np.array(o.matrix_world); X.append(dict(o=o, a=dict(kit.shift(whole(o.data), M), part=o['part'], pivot=M[:3, 3].copy()))); continue
        M = np.array(o.matrix_world); a = kit.shift(whole(o.data), M); P = pieces(dict(a, mi=together(o.data.materials)[a['mi']]) if o.get('one') else a); P['z'] = P['z'] - o.get('z0', 0); w = rects(P, px * o.get('px', 1)); slot, sw = share(P, w); S.append(dict(o=o, a=a, P=P, wh=w, slot=slot, sw=sw))
        if o.get('cell'): a['cell'] = o['cell']
        if o.get('part'): a['part'], a['pivot'] = o['part'], M[:3, 3].copy()
    dots = lambda o: min(PX, px * 1.25) if K.panes == [] and K.kept['prop:' + o['prop']][1].get('own') else PX      # (what a store in a hall makes itself comes with its own pack, so it may be lit as finely as the rest of the store)
    C = [dict(o=o, t=dict(a=whole(o.data), W=0, H=0, how='street') if o.get('part') in OUTER else tile(*K.kept['prop:' + o['prop']], dots(o))) for o in props]; a, b = np.concatenate([np.zeros((0, 2), 'i8')] + [s['sw'] for s in S]), np.array([[c['t']['W'], c['t']['H']] for c in C if c['t']['W']], 'i8').reshape(-1, 2); (p, H), (q, G) = lay(a, wide), lay(b, wide); H = (H + 15) // 16 * 16; at = np.concatenate([p, q + [0, H]]); H += (G + 15) // 16 * 16; wh = np.concatenate([a, b]); i = k = 0      # (the room above, the copies below, so that in the packed picture no color of theirs gets into its walls)
    for s in S: s['at'] = at[i:i + len(s['sw'])]; i += len(s['sw']); lit(s['a'], s['P'], s['slot'], s['sw'], s['at'], wide, H)
    for c in C:
        t = c['t']; c['say'] = {}
        if t['W']: c['at'] = at[i]; i += 1; c['say'] = dict(lm=[round(float(v), 6) for v in (c['at'][0] / wide, c['at'][1] / H, t['W'] / wide, t['H'] / H)])
        elif t['how'] == 'cube': c['say'] = dict(cube=k); k += 1
    return dict(shell=S, outer=X, copies=C, shade=shade, cubes=k, w=wide, h=int(H), fill=float(wh.prod(1).sum() / wide / H))


def pack_room(K, LOOKS=(), plan=None, light=None, out=OUT, front=False):      # light: a function that puts the light into the file (bake.py), or None. front: only what stands in the street, as a pack of its own (room_<name>_front), so that it can be there long before the room (and stays when the room comes: a front that is said to be `own` is not in the room's pack as well)
    F = File('room', K.name + '_front' * front); J = F.J; J.update(w=K.w, d=K.d, h=K.h, front=K.front, mats=[]); K.area != [-K.w / 2, 0, K.w / 2, K.d] and J.update(box=R3(K.area)); K.arms and J.update(arms=K.arms); extra = {s for L in LOOKS for s, v in L.items() if isinstance(v, dict) and 'lib' in v}; plan = plan or layout(K); names, made = [], {}; own = not front and bool((K.front or {}).get('own')); copies = [c for c in plan['copies'] if (c['t']['how'] == 'street' if front else not own or c['t']['how'] != 'street')]; props = [c['o'] for c in copies]; K.outline and J.update(outline=[R3(q) for q in K.outline])
    back = [dict(o=o, a=dict(kit.shift(whole(o.data), np.array(o.matrix_world)), part='back', pivot=np.zeros(3))) for o in __import__('fronts').understudy(K)] if front and (K.front or {}).get('own') else []      # (what stands for the room as long as it is not there itself)
    J['meshes'] = meshes(F, [(dict(a, co=a['co'] - a['pivot']) if a.get('part') else a, s['o'].data.materials) for s in ([] if front else plan['shell']) + ([] if own else plan['outer']) + back for a in [s['a']]], 0.0005, extra, tight=True)
    [bpy.data.objects.remove(s['o']) for s in back]
    shell = list(F.rects); [names.append(o['prop']) for o in props if o['prop'] not in names]
    for n in names:
        me, meta = K.kept['prop:' + n]
        if meta.get('own') or not (kit.LIB / 'props' / n / 'prop.blend').exists(): made[n] = dict(mats=[]); made[n].update(prop(F, me, meta, made[n]['mats']))
        else: J['need'].append('prop_' + n)
    F.rects = shell; J.update(props=names, made=made, copies=[], fits=[fit(t) if (t := tile(*K.kept['prop:' + n]))['W'] and n not in made else None for n in names]); plain = lambda v: v.to_list() if hasattr(v, 'to_list') else v
    for o, w in zip(props, copies):
        M = np.array(o.matrix_world); q = M[:3, :3]; s = np.linalg.norm(q, axis=0); rot = q / s; c = dict(p=names.index(o['prop']))
        if abs(rot[2, 2] - 1) < 1e-5 and np.ptp(s) < 1e-4 and np.linalg.det(q) > 0: c.update(at=R3(AX @ M[:3, 3]), h=round((180 - math.degrees(math.atan2(rot[1, 0], rot[0, 0]))) % 360, 2) + 0.0); abs(s[0] - 1) > 1e-4 and c.update(s=round(float(s[0]), 4))
        else: c['m'] = R4(np.hstack([AX @ q @ AX.T, (AX @ M[:3, 3])[:, None]]).ravel())
        c.update(w['say']); c.update({'arm' if k == 'cell' else k: plain(v) for k, v in o.items() if k not in ('prop', 'z0', 'px') and k[0] != '_'}); J['copies'].append(c)
    if front: K.panes is not None and J.update(panes=K.panes); J['need'] = [q for q in J['need']]; return F.write(out)
    if light: light(F)
    J['lamps'] = [{k: v for k, v in dict(l, at=R3(AX @ np.array(l['at'])), aim=R3(AX @ np.array(l['aim'])) if l.get('aim') else None, color=R3(kit.kelvin(l['k']))).items() if v is not None} for l in K.lamps]; J.update(marks=K.marks, solid=K.solid, cams=K.cams, looks=list(LOOKS)); K.panes is not None and J.update(panes=K.panes); K.suns and J.update(suns=K.suns)
    for L in LOOKS: J['need'] += ['mat_' + v['lib'] for v in L.values() if isinstance(v, dict) and 'lib' in v and home(v['lib'])[0]] + ['prop_' + n for n in L.get('swap', {}).values() if (kit.LIB / 'props' / n / 'prop.blend').exists()]
    return F.write(out)


# ------------------------------------------------------------------------- what there is, and what it costs
def listed():      # wanted.txt: what the game itself asks for (dishes, cutlery), whatever stands in the rooms. A * stands for anything; @file: every name of the library that stands in quotes in that file
    L = [w for l in ((HERE / 'wanted.txt').read_text().splitlines() if (HERE / 'wanted.txt').exists() else []) for w in l.split('#')[0].split()]; have = sorted([f'prop_{p.parent.name}' for p in (kit.LIB / 'props').glob('*/prop.blend')] + [f'mat_{p.parent.name}' for p in (kit.LIB / 'mats').glob('*/meta.json')]); quoted = lambda f: (lambda s: [n for n in have if n.split('_', 1)[1] in s])(set(re.findall(r'''['"]([a-z][a-z0-9_]+)['"]''', (HERE.parent.parent / f).read_text(encoding='utf-8')))) if (HERE.parent.parent / f).exists() else []; return [n for w in L for n in (quoted(w[1:]) if w[0] == '@' else fnmatch.filter(have, w) if '*' in w else [w])]


def wanted(out=OUT):      # the names of all packs that some room, or wanted.txt, cannot do without
    todo = [p.stem for p in sorted(out.glob('room_*.bin'))] + listed(); seen = []
    while todo:
        n = todo.pop(0)
        if n not in seen: seen.append(n); p = out / f'{n}.bin'; todo += read(p)[0]['need'] if p.exists() else []
    return seen


def bring(names, out=OUT, force=False):      # packs surfaces and props that have changed, and what they need in turn
    done, todo, new = set(), list(names), []
    while todo:
        n = todo.pop(0)
        if n in done or n.startswith('room_'): continue
        done.add(n); kind, name = n.split('_', 1); p = out / f'{n}.bin'; d, s = (kit.LIB / 'props' / name, '') if kind == 'prop' else home(name)
        if force or not p.exists() or d and d.is_dir() and read(p)[0].get('src') != stamp(d, s, KNIT if kind == 'prop' else ''): p = (pack_prop if kind == 'prop' else pack_mat)(name, out); p and new.append(n)
        if p and p.exists(): todo += read(p)[0]['need']
    return new


def table(out=OUT):
    tot = 0
    for p in sorted(out.glob('*.bin')):
        b = p.stat().st_size; tot += b; k = p.stem.split('_')[0]
        if k not in ('room', 'prop', 'mat'): print('%-26s %7.1f KB' % (p.stem, b / 1000)); continue
        J, num, pic = read(p); top = {'room': 300, 'prop': 45, 'mat': 130}[k]; n = lambda q: sum(m['side'][2] if 'side' in m else m['tri'][2] // 3 for m in q.get('meshes', []))
        if k == 'room':
            draws, tris, old = len(J['meshes']), n(J), []
            for i, name in enumerate(J['props']):
                q = J['made'].get(name) or (read(f)[0] if (f := out / f'prop_{name}.bin').exists() else {}); old += [name] * (name not in J['made'] and J.get('fits', [None] * 999)[i] != q.get('fit')); draws += len(q.get('meshes', [])); tris += n(q) * sum(c['p'] == i for c in J['copies'])
            more = '%d triangles, %d draws, %d copies of %d props, %s' % (tris, draws, len(J['copies']), len(J['props']), 'light %d x %d' % (J['light']['w'], J['light']['h']) if 'light' in J else 'only a front' if p.stem.endswith('_front') else 'NO LIGHT') + '   OVER 450,000 TRIANGLES' * (tris > 450000) + '   OVER 160 DRAWS' * (draws > 160) + ('   BAKE IT AGAIN: other shapes of ' + ' '.join(old) if old and 'light' in J else '')
        elif k == 'prop': more = '%d triangles, %d draws, %s' % (n(J), len(J['meshes']), J['light'] + (' %d x %d' % tuple(J['tile']) if 'tile' in J else '')) + '   MANY TRIANGLES' * (n(J) > 8000)
        else: more = ', '.join('%s %d x %d' % (c, *J['pics'][J[c]][3:]) for c in ('color', 'nr') if c in J)
        print('%-26s %7.1f KB (numbers %.1f, pictures %.1f)  %s%s' % (p.stem, b / 1000, (b - len(pic)) / 1000, len(pic) / 1000, more, '   OVER %d KB' % top if b > top * 1000 else ''))
    s = {k: sum(p.stat().st_size for p in out.glob(k + '_*.bin')) / 1e6 for k in ('room', 'prop', 'mat')}; print('together %.2f of 27 MB (rooms %.2f, props %.2f, surfaces %.2f), %.2f MB as text in the page%s' % (tot / 1e6, *s.values(), tot * 4 / 3e6, '   NEARLY FULL' if tot > 24e6 else ''))


if __name__ == '__main__':
    t = time.time(); a = [x for x in sys.argv[1:] if x[0] != '-']; new = bring(a or wanted(), force=bool(a)); w = set(wanted())
    if '-c' in sys.argv: [(print('nobody needs', p.stem), p.unlink()) for k in ('prop', 'mat') for p in sorted(OUT.glob(k + '_*.bin')) if p.stem not in w]
    '-q' in sys.argv or table(); print('packed: %s. %.1f s' % (', '.join(new) or 'nothing new', time.time() - t))
