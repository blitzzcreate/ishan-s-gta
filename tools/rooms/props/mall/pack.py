# pack.py <folder that export.js wrote> [out.bin]: the shapes of the hall's things and their surfaces as one pack, src/data/rooms/pic_mall.bin. Plain python3; $ROOMLIB: the library
#   numbers: P (place, 2900 to the meter), N (which way, octahedral), U (in the picture, 2048 to the meter), Q (surface, open sky, tone), I (triangles, each corner told by how far below the highest so far); as many lumps of them as there are
#   pictures: all surfaces 256 x 256, one over the other: their colors (with what is cut out), and their relief (which way, which way, how rough)
import sys, json, struct, zlib, io, os, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[4]; D = sys.argv[1].rstrip('/') + '/'; LIB = str(Path(os.environ.get('ROOMLIB') or ROOT.parent / 'lib') / 'mats') + '/'; GREEN = ROOT / 'src/data/rooms/pic_green.bin'; OUT = sys.argv[2] if len(sys.argv) > 2 else ROOT / 'src/data/rooms/pic_mall.bin'; J = json.load(open(D + 'say.json')); num, at = [], 0
def put(t, z, n, per):
    global at
    b = z.tobytes() if z.dtype.itemsize == 1 else (z & 255).astype('u1').tobytes() + (z >> 8).astype('u1').tobytes(); num.append(b); r = [t, at, int(n), per]; at += len(b); return r
def run(t, a, per):
    a = a.reshape(-1, per); wide = t[1] != '8'; u, s, k = ('u2', 'i2', 15) if wide else ('u1', 'i1', 7); q = a.view(u); d = np.diff(q, axis=0, prepend=np.zeros((1, per), u)).view(s); return put(t, ((d << 1) ^ (d >> k)).view(u).T.ravel(), len(a), per)
def tri(I):
    out = np.empty(len(I), 'u2'); hi = 0
    for k, i in enumerate(I.tolist()):
        c = hi - i; out[k] = c
        if c == 0: hi += 1
    return put('tri', out, len(I) // 3, 3)
nums = {}
for l in range(J['lumps']):
    for k, t, per in (('P', 'i16', 3), ('N', 'i8', 2), ('U', 'i16', 2), ('Q', 'u8', 3)): nums[k + str(l)] = run(t, np.fromfile(D + f'{k}{l}.{t}', dict(i16='i2', i8='i1', u8='u1')[t]), per)
    nums['I' + str(l)] = tri(np.fromfile(D + f'I{l}.u32', 'u4'))
# ---- surfaces
W = 256; b = open(GREEN, 'rb').read(); z = struct.unpack('<I', b[4:8])[0]; r = zlib.decompress(b[8:8 + z], -15); G = json.loads(r[4:4 + struct.unpack('<I', r[:4])[0]]); sheet = [np.asarray(Image.open(io.BytesIO(b[8 + z + q[1]:8 + z + q[1] + q[2]])).convert('RGBA' if i == 0 else 'RGB')) for i, q in enumerate(G['pics'][:2])]; CELL = dict(oval2=(7, 4, 1), fir=(2, 2, 2))
fit = lambda im: im.resize((W, W), Image.Resampling.LANCZOS)
def lib(n):      # first row: the foot of the picture
    f = lambda k: next((Image.open(LIB + n + '/' + k + e) for e in ('.png', '.jpg', '.jpeg', '.webp') if os.path.exists(LIB + n + '/' + k + e)), None); c, nm, ro = f('color'), f('normal'), f('rough'); c = np.asarray(fit(c.convert('RGB')))[::-1]; q = np.asarray(fit(nm.convert('RGB')))[::-1].copy() if nm else np.full((W, W, 3), 128, 'u1'); q[..., 2] = np.asarray(fit(ro.convert('L')))[::-1] if ro else 150; return np.dstack([c, np.full((W, W), 255, 'u1')]), q
def field(n):
    x, y, w = CELL[n]; out = []
    for a in sheet: h, k = a.shape[0] / 5, a.shape[1] / 8; y0 = int(a.shape[0] - (y + w) * h); p = a[y0:int(y0 + w * h), int(x * k):int((x + w) * k)]; out.append(p)
    c = Image.fromarray(out[0]); al = np.asarray(fit(c.getchannel('A'))); pre = (out[0][..., :3].astype('f4') * (out[0][..., 3:] / 255)); sm = np.dstack([np.asarray(Image.fromarray(pre[..., i]).resize((W, W), Image.Resampling.BOX)) for i in range(3)]); wa = np.asarray(Image.fromarray(out[0][..., 3].astype('f4') / 255).resize((W, W), Image.Resampling.BOX)); mean = (pre.sum((0, 1)) / max(1, (out[0][..., 3] / 255).sum())); col = np.where(wa[..., None] > 0.02, sm / np.maximum(wa[..., None], 0.02), mean); n3 = np.asarray(fit(Image.fromarray(out[1]))).copy(); n3[..., 2] = 120
    return np.dstack([col.clip(0, 255).astype('u1'), al]), n3
def roll():      # what a garland is from afar, and the heart of a fir: twigs thick over each other, balls and small lamps among them; it goes on over its edges
    c, r, P = field('fir')[0], np.random.default_rng(12), Image.new('RGB', (W, W), (26, 37, 22)); tw = Image.fromarray(c, 'RGBA')
    for i in range(110):
        k = 0.5 + 0.55 * i / 110; q = np.asarray(tw.resize((int(W * r.uniform(0.34, 0.55)),) * 2, Image.Resampling.LANCZOS)).astype('f4').copy(); q[..., :3] = np.clip(q[..., :3] * k * np.array([0.60, 0.72, 0.52]), 0, 255); q = Image.fromarray(q.astype('u1'), 'RGBA').rotate(float(r.uniform(0, 360)), expand=True, resample=Image.Resampling.BICUBIC); x, y = r.integers(0, W, 2)
        [P.paste(q, (int(x) + a, int(y) + b), q) for a in (-W, 0) for b in (-W, 0)]
    P = np.asarray(P).astype('f4').copy(); y, x = np.mgrid[0:W, 0:W]; far = lambda a, b: ((x - a + W / 2) % W - W / 2, (y - b + W / 2) % W - W / 2); lie = lambda a, b, L, d: all(np.hypot((a - p + W / 2) % W - W / 2, (b - q + W / 2) % W - W / 2) > d for p, q, *_ in L); B, A = [], []
    while len(B) < 6: a, b = r.uniform(0, W, 2); lie(a, b, B, 84) and B.append((a, b, r.uniform(14, 18)))
    for (a, b, q), f in zip(B, ((168, 16, 22), (214, 164, 62), (236, 230, 218), (168, 16, 22), (205, 208, 212), (168, 16, 22))): u, v = far(a, b); d = np.hypot(u, v); P *= (1 - 0.5 * np.clip((q + 7 - d) / 7, 0, 1))[..., None]; n = np.sqrt(np.clip(1 - (d / q) ** 2, 0, 1)); s = np.clip(0.35 + 0.75 * (0.62 * n - 0.35 * u / q + 0.55 * v / q), 0.2, 1.1) + 0.9 * np.exp(-((u + 0.35 * q) ** 2 + (v - 0.4 * q) ** 2) / (0.16 * q) ** 2); m = np.clip(q + 0.5 - d, 0, 1)[..., None]; P = P * (1 - m) + np.array(f) * s[..., None] * m
    for _ in range(4000):
        a, b = r.uniform(0, W, 2)
        if lie(a, b, A, 105) and lie(a, b, B, 22): A.append((a, b))
    m = np.max([np.clip(1.7 * np.exp(-sum(t ** 2 for t in far(a, b)) / 2.6 ** 2), 0, 1) for a, b in A], 0); P += (np.array([255, 190, 110]) - P) * m[..., None] * 0.9; return np.dstack([P.clip(0, 255).astype('u1'), np.full((W, W), 255, 'u1')]), np.dstack([np.full((W, W), 128, 'u1')] * 2 + [(m * 255).astype('u1')])
paint = lambda n: (np.fromfile(D + f'{n}.c', 'u1').reshape(W, W, 4), np.fromfile(D + f'{n}.n', 'u1').reshape(W, W, 4)[..., :3])
layers, C, N, mats = ['plain'], [np.full((W, W, 4), 255, 'u1')], [np.dstack([np.full((W, W), 128, 'u1')] * 2 + [np.full((W, W), 255, 'u1')])], []
for m in J['mats']:
    k = m.get('paint') or m.get('lib') or m.get('sheet'); g = lambda h: [round(float(((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92), 4) for i in (1, 3, 5)]
    if k and m['used'] and k not in layers: layers.append(k); c, n = paint(k) if m.get('paint') else lib(k) if m.get('lib') else roll() if k == 'firroll' else field(k); C.append(c); N.append(n)
    mats.append([*(round(v * u, 4) for v, u in zip(g(m['c']), m.get('up', (1, 1, 1)))), (100 if m.get('art') == 1 else 101 if m.get('art') == 2 else layers.index(k) if k and m['used'] else 0), round(1 / m.get('m', 1), 4), m.get('r', 0.5), m.get('k', 0), m.get('glow', 0), m.get('own', 0), m.get('glass', 0), m.get('cut', 0)])
C, N = np.concatenate(C), np.concatenate(N); pics, blob = [], []
def pic(im, kind, **o):      # (writing them takes the longest; one that has not changed is kept beside the numbers)
    k = Path(D) / (hashlib.sha1(im.tobytes() + repr((kind, sorted(o.items()))).encode()).hexdigest() + '.pic')
    if not k.exists(): f = io.BytesIO(); im.save(f, kind, **o); k.write_bytes(f.getvalue())
    f = k.read_bytes(); pics.append([kind.lower(), sum(map(len, blob)), len(f), im.width, im.height]); blob.append(f)
pic(Image.fromarray(C, 'RGBA'), 'WEBP', quality=84, method=6, exact=True, alpha_quality=88); pic(Image.fromarray(N, 'RGB'), 'AVIF', quality=66, subsampling='4:4:4', speed=4)
O = dict(v=1, kind='pic', name='mall', need=[], pics=pics, nums=nums, lumps=J['lumps'], kinds=J['kinds'], parts=[[[*p] for p in J['parts'][k]] for k in J['kinds']], box=[J['box'][k] for k in J['kinds']], mats=mats, stuff=[m['name'] for m in J['mats']], layers=layers); j = json.dumps(O, separators=(',', ':')).encode(); c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); z = c.compress(struct.pack('<I', len(j)) + j + b''.join(num)) + c.flush(); open(OUT, 'wb').write(b'RP01' + struct.pack('<I', len(z)) + z + b''.join(blob))
print(f'{os.path.getsize(OUT) // 1024} KB: numbers {len(z) // 1024}, colors {pics[0][2] // 1024}, relief {pics[1][2] // 1024}; {len(layers)} surfaces: {" ".join(layers)}')
