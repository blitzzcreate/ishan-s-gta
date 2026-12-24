# python3 -I pack.py <folder> <out folder>: what pack.js worked out, as packs: the numbers of a town, packed tight (pic_art_<town>.bin); its pictures on one sheet (pic_artpics_<town>.bin); or the fine relief of the materials, painted here (pic_art.bin)
import sys, json, struct, zlib, io, hashlib, math
from pathlib import Path
import numpy as np
from PIL import Image
D, OUT = Path(sys.argv[1]), Path(sys.argv[2]); J = json.loads((D / 'say.json').read_text())
def pack(name, O, num=(), images=()):
    pics, blob = [], []
    for a, o in images:
        k = D / (hashlib.sha1(a.tobytes() + repr((a.shape, sorted(o.items()))).encode()).hexdigest() + '.webp')
        if not k.exists():
            f = io.BytesIO(); Image.fromarray(a).save(f, 'WEBP', method=6, **o)
            for q in D.glob('*.webp'): q.unlink()
            k.write_bytes(f.getvalue())
        b = k.read_bytes(); pics.append(['webp', sum(map(len, blob)), len(b), a.shape[1], a.shape[0]]); blob.append(b)
    j = json.dumps(dict(v=1, kind='pic', name=name, need=[], pics=pics, **O), separators=(',', ':')).encode(); c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); z = c.compress(struct.pack('<I', len(j)) + j + b''.join(num)) + c.flush(); f = OUT / f'pic_{name}.bin'; f.write_bytes(b'RP01' + struct.pack('<I', len(z)) + z + b''.join(blob)); return f.stat().st_size
if 'town' not in J:
    S = 256; yy, xx = np.mgrid[0:S, 0:S] / S      # the relief: which way it leans (red, green), and how high it is there (blue: 0 a hollow). One picture for each material, one under the other, each wide as one length of it
    def field(seed, beta, lo, hi, sx=1.0, sy=1.0):
        g = np.random.default_rng(seed); f = np.fft.fftfreq(S) * S; k = np.hypot(f[:, None] * sy, f[None] * sx); a = np.where((k >= lo) & (k <= hi), np.maximum(k, 1e-3) ** -beta, 0); z = np.fft.ifft2(a * np.exp(2j * np.pi * g.random((S, S)))).real; a, b = np.percentile(z, (1, 99)); return np.clip((z - a) / (b - a), 0, 1)
    def cells(seed, n, sx=1.0, sy=1.0):
        g = np.random.default_rng(seed); q = g.random((n, 2)); d1 = np.full((S, S), 9.0); d2 = d1.copy(); who = np.zeros((S, S), int)
        for i, (a, b) in enumerate(q): d = np.hypot(((xx - a + 0.5) % 1 - 0.5) * sx, ((yy - b + 0.5) % 1 - 0.5) * sy); d2 = np.where(d < d1, d1, np.minimum(d2, d)); who = np.where(d < d1, i, who); d1 = np.minimum(d1, d)
        return d1, d2, who, g.random(n)
    def skin(n):      # -> how high it is (0..1), and how deep all of it (in lengths of the picture)
        if n == 'cast': return 0.55 * field(1, 1.3, 3, 40) + 0.45 * field(2, 0.6, 20, 90), 0.010
        if n == 'hammer': d = cells(3, 90)[0]; return np.clip(d / d.max() * 1.5, 0, 1) ** 1.6, 0.020
        if n == 'brushed': return 0.75 * field(4, 0.3, 6, 128, 20.0, 1.0) + 0.25 * field(5, 0.6, 2, 60), 0.0016
        if n == 'granite': d, e, w, h = cells(6, 700); return 0.75 * h[w] + 0.25 * field(7, 0.5, 20, 120), 0.003
        if n == 'concrete': d = cells(8, 60)[0]; return np.clip(0.75 * field(9, 1.4, 2, 60) + 0.35 - 0.5 * np.exp(-(d / 0.012) ** 2), 0, 1), 0.007
        if n == 'rust': return 0.5 * field(10, 1.6, 2, 30) + 0.5 * field(11, 0.7, 14, 110), 0.006
        if n == 'wood': return 0.8 * field(12, 0.9, 3, 80, 1.0, 9.0) + 0.2 * field(13, 0.5, 20, 120, 1.0, 5.0), 0.005
        if n == 'carved': d, e, w, h = cells(14, 110, 1.0, 0.32); return np.clip((e - d) / 0.05, 0, 1) ** 0.6 * (0.6 + 0.4 * h[w]) * 0.8 + 0.2 * field(15, 0.8, 4, 80, 1.0, 5.0), 0.016
        if n == 'mosaic': k = 12; j = np.floor(yy * k); f, g = (xx * k + j * 5 / k) % 1, yy * k % 1; i = np.floor(xx * k + j * 5 / k) % k; h = (np.sin(i * 127.1 + j * 311.7) * 43758.5) % 1; e = np.minimum(np.minimum(f, 1 - f), np.minimum(g, 1 - g)); return np.clip(e / 0.10, 0, 1) * (0.72 + 0.28 * h), 0.012
        if n == 'brick': r = 12; j = np.floor(yy * r); f, g = (xx * 4 + (j % 2) * 0.5) % 1, yy * r % 1; i = np.floor(xx * 4 + (j % 2) * 0.5) % 4; h = (np.sin(i * 127.1 + j * 311.7) * 43758.5) % 1; e = np.minimum(np.minimum(f, 1 - f) * 3, np.minimum(g, 1 - g)); return np.clip((e - 0.05) / 0.06, 0, 1) * (0.55 + 0.35 * h + 0.10 * field(16, 0.8, 8, 100)), 0.012
        if n == 'plaster':      # laid on by hand: strokes one over the other, each a flat ridge with an edge
            g = np.random.default_rng(19); z = 0.45 * field(20, 1.0, 3, 26); X, Y = xx + 0.030 * (field(21, 1.5, 2, 12) - 0.5), yy + 0.030 * (field(22, 1.5, 2, 12) - 0.5)
            for i in range(520): a, b, t, l, w, h = g.random(), g.random(), g.normal(0.9, 0.9), g.uniform(0.030, 0.075), g.uniform(0.014, 0.030), g.uniform(0.30, 1.0); dx, dy = (X - a + 0.5) % 1 - 0.5, (Y - b + 0.5) % 1 - 0.5; u, v = (dx * math.cos(t) + dy * math.sin(t)) / l, (dy * math.cos(t) - dx * math.sin(t)) / w; r = (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6); k = np.clip((1 - r) / 0.45, 0, 1); k = k * k * (3 - 2 * k); z = z * (1 - 0.88 * k) + k * h * (0.70 + 0.16 * (1 - v ** 2).clip(0, 1) + 0.10 * u + 0.04 * np.cos(v * 7 + i)) * 0.9
            z = z + 0.10 * field(23, 0.7, 20, 110); return (z - z.min()) / np.ptp(z), 0.022
        if n == 'wax': return 0.7 * field(17, 1.8, 1, 14) + 0.3 * field(18, 0.6, 20, 100, 0.3, 1.6), 0.002
        return np.full((S, S), 0.5), 0.0
    L = []
    for n in J['skins']: z, deep = skin(n); k = deep * S / 2; gx, gy = (np.roll(z, 1, 1) - np.roll(z, -1, 1)) * k, (np.roll(z, 1, 0) - np.roll(z, -1, 0)) * k; l = np.sqrt(1 + gx ** 2 + gy ** 2); L.append(np.dstack([gx / l * 0.5 + 0.5, gy / l * 0.5 + 0.5, z]))
    RIM = 16; R = (np.concatenate([np.pad(t, ((RIM, RIM), (RIM, RIM), (0, 0)), 'wrap') for t in L]).clip(0, 1) * 255).round().astype('u1')      # (each with a rim of its own other side round it: packing blurs what lies side by side, and without the rim one would see where a picture begins again)
    print(f'  relief of the materials: {pack("art", dict(skins=J["skins"], rim=RIM), images=[(R, dict(quality=70))]) // 1024} KB'); Image.fromarray(R).save(D / 'relief.png'); sys.exit()
num, at = [], 0
def put(t, z, n, per):
    global at
    b = z.tobytes() if z.dtype.itemsize == 1 else (z & 255).astype('u1').tobytes() + (z >> 8).astype('u1').tobytes(); num.append(b); r = [t, at, int(n), per]; at += len(b); return r
def row(k, per):      # differences as they are (53_pack.js: d8, d16): one byte each where all of them fit
    a = np.fromfile(D / f'{k}.num', 'i4').reshape(-1, per); a = a - 256 * (a > 127) if k == 'T' else a; t, u, s = ('d8', 'u1', 7) if not len(a) or (a.min() >= -128 and a.max() <= 127) else ('d16', 'u2', 15); q = a.astype('i1' if s == 7 else 'i2'); assert (q == a).all(), k; return put(t, ((q << 1) ^ (q >> s)).astype(u).T.ravel(), len(a), per)
nums = {k: row(k, per) for k, per in (('T', 1), ('X', 1), ('R', 3), ('K', 1), ('G', 2), ('W', 2), ('H', 3))}
# the pictures, side by side on one sheet, each with a rim of its own edge round it. Where each lies (from the lower left corner: x, y, wide, high), its mean color, for as long as the sheet is not there, and how many meters it is wide and high
PAD, rects, im = 6, [], None
def raw(n):
    f = Path(J['from']) / (n + '.raw')
    if not f.exists(): print('  NO PICTURE yet: ' + n); return np.full((16, 16, 3), 150, 'u1')
    b = f.read_bytes(); w, h = struct.unpack('<2I', b[:8]); return np.frombuffer(b[8:], 'u1').reshape(h, w, 4)[..., :3]
def size(n, w, h): f = Path(J['from']) / (n + '.size'); return [round(float(v), 3) for v in f.read_text().split()] if f.exists() else [round(w / 110, 3), round(h / 110, 3)]      # (how large it is in meters)
P = [raw(n) for n in J['pics']]
if P:
    need = sum((p.shape[0] + 2 * PAD) * (p.shape[1] + 2 * PAD) for p in P); W = max(512, *(p.shape[1] + 2 * PAD for p in P), 1 << math.ceil(math.log2(math.sqrt(need)) - 0.2)); W = (W + 3) // 4 * 4; spot, x, y, high = {}, 0, 0, 0
    for i in sorted(range(len(P)), key=lambda i: (-P[i].shape[0], -P[i].shape[1])):
        h, w = P[i].shape[0] + 2 * PAD, P[i].shape[1] + 2 * PAD
        if x + w > W: x, y, high = 0, y + high, 0
        spot[i] = (x, y); x += w; high = max(high, h)
    H = (y + high + 3) // 4 * 4; im = np.full((H, W, 3), 128, 'u1')
    for i, p in enumerate(P): x, y = spot[i]; h, w = p.shape[:2]; im[y:y + h + 2 * PAD, x:x + w + 2 * PAD] = np.pad(p, ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); rects.append([round((x + PAD) / W, 6), round(1 - (y + PAD + h) / H, 6), round(w / W, 6), round(h / H, 6), *(round(float(v), 4) for v in ((p / 255.0) ** 2.2).mean((0, 1))), *size(J['pics'][i], w, h)])
    if max(W, H) > 8192: print(f'  TOO LARGE a sheet: {W} x {H}')
a = pack('art_' + J['town'], dict(nums=nums, works=J['works'], shapes=J['shapes'], mats=J['mats'], rects=rects, skins=J['skins']), num); b = pack('artpics_' + J['town'], dict(), images=[(im, dict(quality=74))]) if P else 0
if not P: (OUT / f'pic_artpics_{J["town"]}.bin').unlink(missing_ok=True)
print(f'  {(a + b) // 1024} KB: shapes {a // 1024}' + (f', pictures {b // 1024} ({im.shape[1]} x {im.shape[0]} dots)' if P else ''))
