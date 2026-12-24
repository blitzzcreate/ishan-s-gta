"""What the walls of the towns are made of, out of photographs (Poly Haven, CC0: tools/rooms/props/ph.py fetches them) into the library, as surfaces named out_*. tools/rooms/pack.py packs them into the page, 13_skins.js puts them on the graphics card, 42_facade.js lays them.

    python3 tools/walls/skins.py            all of them
    python3 tools/walls/skins.py brick      one

A wall gets its color from the map, so what is kept here is only how a surface differs from its own mean: near mid-gray, 'color' divided by that mean. How bricks, boards and slabs are laid is worked out in the page: the
picture holds single bricks (four across, twelve up) each in a cell of its own with half the joint around it, and every brick of a wall takes one of them.
"""
import json, os, sys
import numpy as np
from pathlib import Path
from PIL import Image

LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[2] / 'lib'); SRC, OUT = LIB / 'src' / 'polyhaven', LIB / 'mats'
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
load = lambda n, k, m='RGB': np.asarray(Image.open(next(p for e in ('png', 'jpg') if (p := SRC / n / f'{k}.{e}').exists())).convert(m)).astype('f4') / 255
LUM = np.array([0.2126, 0.7152, 0.0722], 'f4'); MID = 0.36      # MID: how bright (in light) the mean of a surface is in its picture: there is room for what is 2.7 times brighter


def blur(a, r):      # soft all round the edge: these pictures repeat
    F = np.fft.rfft2(a, axes=(0, 1)); y = np.fft.fftfreq(a.shape[0])[:, None]; x = np.fft.rfftfreq(a.shape[1])[None]; g = np.exp(-2 * (np.pi * r) ** 2 * (x * x + y * y)); return np.fft.irfft2(F * (g[..., None] if a.ndim > 2 else g), a.shape[:2], axes=(0, 1)).astype('f4')


def resize(a, w, h): return np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((w, h), Image.Resampling.LANCZOS)) for c in range(a.shape[2])], 2) if a.ndim > 2 else np.asarray(Image.fromarray(a.astype('f4')).resize((w, h), Image.Resampling.LANCZOS))


def calm(rel, chroma=1.0, power=1.0):      # less difference in hue, less in brightness; the mean stays 1
    l = np.maximum(rel @ LUM, 1e-4)[..., None]; c = 1 + (rel / l - 1) * chroma; r = c * l ** power; return r / r.mean((0, 1))


def save(name, rel, nor, rough, size, source, what, q=76, qn=72, **more):      # rel: 1 = as the mean; nor: x, y from -1 to 1 (y up); rough: 0 to 1 (or whatever this surface keeps there)
    d = OUT / ('out_' + name); d.mkdir(parents=True, exist_ok=True); Image.fromarray((srgb(np.clip(rel * MID, 0, 1)) * 255 + 0.5).astype('u1')).save(d / 'color.png'); n = np.clip(nor, -1, 1); z = np.sqrt(np.maximum(0, 1 - (n * n).sum(2)))
    Image.fromarray((np.dstack([n, z]) * 127.5 + 128).clip(0, 255).astype('u1')).save(d / 'normal.png'); Image.fromarray((np.clip(rough, 0, 1) * 255 + 0.5).astype('u1')).save(d / 'rough.png')
    (d / 'meta.json').write_text(json.dumps(dict(size=size, what=what, metal=0, dots=rel.shape[1], pics=dict(color=[rel.shape[1], q], nr=[rel.shape[1], qn]), source=' '.join('ph:' + s for s in source.split()), **more))); print('out_' + name, rel.shape, 'relief', round(float(np.abs(n).mean()), 3))


# ---- brick: each brick of the photograph is cut out along the middle of the joints around it, and laid straight into its cell
def brick(src='brick_wall_10', NX=4, NY=12, W=1024):
    c, n, h = lin(load(src, 'color')).astype('f4'), load(src, 'normal') * 2 - 1, load(src, 'height', 'L'); S = c.shape[0]; hs = blur(h, 2.0)
    row = hs.mean(1); row = row - blur(row[:, None].repeat(2, 1), 60)[:, 0]; J = [i for i in range(S) if row[i] == row[max(0, i - 22):i + 23].min() and row[i] < -0.6 * row.std()]; J = [j for k, j in enumerate(J) if not k or j - J[k - 1] > 60]
    X = np.arange(S); beds = []      # the middle of each bed joint, all along the wall
    for j in J: r = np.arange(max(0, j - 13), min(S, j + 14)); w = np.exp(-(hs[r] - hs[r].min(0)) * 40); y = (w * r[:, None]).sum(0) / w.sum(0); k = np.exp(-0.5 * (np.arange(-60, 61) / 25) ** 2); beds.append(np.convolve(np.r_[y[-60:], y, y[:60]], k / k.sum(), 'valid'))
    cells = []
    for a, b in zip(beds, beds[1:]):
        t = np.linspace(0.25, 0.75, 24)[:, None]; yy = np.clip(a + (b - a) * t, 0, S - 1).astype(int); p = hs[yy, X].mean(0); p = p - blur(p[:, None].repeat(2, 1), 80)[:, 0]; H = [i for i in range(8, S - 8) if p[i] == p[max(0, i - 60):i + 61].min() and p[i] < -1.0 * p.std()]
        for u, v in zip(H, H[1:]):
            if 215 < v - u < 290: cells.append((u, v, a, b))
    w, hh = W // NX, W / NY; out = np.zeros((W, W, 6), 'f4'); A = np.concatenate([c, n[..., :2], h[..., None]], 2)
    lum = c @ LUM; mort = np.median(lum[np.clip(np.array(beds).astype(int), 0, S - 1), X]); face = np.median(lum); T = np.sqrt(mort * face)

    def grab(u, v, a, b, y0, y1):
        m = y1 - y0; q = (np.arange(m) + 0.5) / m; xi = np.clip(u + (v - u) * (np.arange(w) + 0.5) / w, 0, S - 1.001); ya, yb = np.interp(xi, X, a), np.interp(xi, X, b); gy = np.clip(ya + (yb - ya) * q[:, None], 0, S - 1.001); x0, y_ = np.floor(xi).astype(int), np.floor(gy).astype(int); fx, fy = (xi - x0)[None, :, None], (gy - y_)[..., None]
        g = lambda i, k: A[np.minimum(y_ + i, S - 1), np.minimum(x0 + k, S - 1)]; return (g(0, 0) * (1 - fx) + g(0, 1) * fx) * (1 - fy) + (g(1, 0) * (1 - fx) + g(1, 1) * fx) * fy
    # the ones that differ least from the usual brick come first, so that none stands out wherever it comes up again
    mean = [np.log((grab(*q, 0, 85)[20:65, 30:-30, :3] @ LUM).mean()) for q in cells]; mid = np.median(mean); order = np.argsort(np.abs(np.array(mean) - mid)); pick = [cells[i] for i in order[:NX * NY]]; print(len(cells), 'bricks found, brightness from', round(float(np.exp(min(mean) - mid)), 2), 'to', round(float(np.exp(max(mean) - mid)), 2)); np.random.default_rng(3).shuffle(pick)
    for k, q in enumerate(pick): i, j = k % NX, k // NX; y0, y1 = round(j * hh), round((j + 1) * hh); out[y0:y1, i * w:(i + 1) * w] = grab(*q, y0, y1)
    # what is brick and what is joint: by brightness (the joints of this wall are pale), and by how near the edge it is
    L = blur(out[..., :3] @ LUM, 0.8); yy, xx = np.mgrid[0:W, 0:W]; ex = np.minimum(xx % w, w - 1 - xx % w) / w * 0.2032; ey = (0.5 - np.abs(((yy + 0.5) / hh) % 1 - 0.5)) * 0.0677; e = np.minimum(ex, ey)      # e: meters to the edge of the cell
    dark = 1 / (1 + np.exp((np.log(np.maximum(L, 1e-4)) - np.log(T)) * 6)); mask = np.clip(dark * 1.25 - 0.12, 0, 1) * np.clip((e - 0.0025) / 0.0055, 0, 1); mask = blur(np.maximum(mask, np.clip((e - 0.011) / 0.003, 0, 1)), 0.7)
    rel = out[..., :3]; b, m = mask > 0.85, mask < 0.15; full = calm(rel / rel[b].mean(0), 0.55, 0.62); full = full / full[b].mean(0); mm = calm(rel / rel[m].mean(0), 0.3, 0.7); mm = mm / mm[m].mean(0); mm = 1 + (mm - 1) * np.clip(e / 0.0012, 0, 1)[..., None]
    save('brick', full * mask[..., None] + mm * (1 - mask[..., None]), out[..., 3:5] * (0.3 + 0.7 * np.clip(e / 0.0015, 0, 1))[..., None], mask, 0.8128, src, 'single bricks, four across and twelve up, each in its cell with half the joint; rough: what is brick (1) and what is joint (0)', 78, 78)


def tileable(A, k=0.18):      # the edges are laid over each other, softly
    h, w = A.shape[:2]; m = round(w * k); f = np.linspace(0, 1, m, dtype='f4'); f = f * f * (3 - 2 * f); s = lambda t: np.sqrt(t * t + (1 - t) * (1 - t))      # (s: two pictures of noise laid over each other are flatter than one: that is given back)
    B = A[:, :w - m].copy(); mu = A.mean((0, 1)); g = f[None, :, None]; B[:, :m] = ((A[:, :m] - mu) * g + (A[:, w - m:] - mu) * (1 - g)) / s(g) + mu; C = B[:h - m].copy(); g = f[:, None, None]; C[:m] = ((B[:m] - mu) * g + (B[h - m:] - mu) * (1 - g)) / s(g) + mu; return C


def grain(name, src, m, dots=512, at=(0, 0), chroma=0.5, power=1.0, soft=40, bump=1.0, what='', q=70, qn=70, rough=None, keep=0.25):      # a piece of a photograph m meters wide whose slow changes are taken out, so that it does not show where it repeats
    c, n, r = lin(load(src, 'color')), (load(src, 'normal') * 2 - 1)[..., :2], load(src, 'rough', 'L'); full = json.loads((SRC / 'textures.json').read_text())[src]['dimensions'][0] / 1000; px = c.shape[1] / full; w = round(m * px / 0.82); A = np.concatenate([c, n, r[..., None]], 2).astype('f4'); x, y = at
    if w < c.shape[1]: A = tileable(A[y:y + w, x:x + w])
    A = resize(A, dots, dots); rel = A[..., :3] / A[..., :3].mean((0, 1)); slow = blur(rel, soft); rel = rel / slow * (1 + (slow - 1) * keep); rel = calm(rel / rel.mean((0, 1)), chroma, power); nn = A[..., 3:5]; nn = (nn - blur(nn, soft * 2)) * bump; R = A[..., 5]; R = R - R.mean() + (R.mean() if rough is None else rough); save(name, rel, nn, R, m, src, what, q, qn)


def stucco(): grain('stucco', 'white_stucco', 0.55, at=(300, 300), chroma=0.2, power=1.6, bump=1.7, what='stucco with a fine sand finish, near white', rough=0.9)
def float_(): grain('float', 'plastered_wall', 1.2, at=(200, 200), chroma=0.3, power=1.0, bump=1.5, what='stucco rubbed with a float: short crossed strokes', rough=0.9)
def granite(): grain('granite', 'granite_tile_03', 0.42, at=(690, 40), chroma=1.0, power=0.9, bump=0.6, what='granite, polished: speckles', q=74, qn=60, rough=0.35)
def concrete(): grain('concrete', 'concrete_wall_008', 2.71, dots=1024, chroma=0.6, power=1.15, soft=140, bump=1.8, keep=0.7, what='concrete cast in smooth forms: the seams between the sheets, the holes of the ties, pits', q=66, qn=60, rough=0.84)


def ledge():      # (the library has it already, for rooms)
    d = LIB / 'mats' / 'stone_wall'; c, n, r = (np.asarray(Image.open(d / f).convert(m)).astype('f4') / 255 for f, m in (('color.jpg', 'RGB'), ('normal.png', 'RGB'), ('rough.jpg', 'L'))); rel = lin(c); save('ledge', calm(rel / rel.mean((0, 1)), 0.75, 0.9), n[..., :2] * 2 - 1, r, 1.5, 'rustic_stone_wall_02', 'stacked ledge stone', 74, 72)


def lime(src='stone_tile_wall', NX=5, NY=10, W=1024):      # slabs in cells of their own, like the bricks: every second row moved by half a slab
    c, n, r = lin(load(src, 'color')).astype('f4'), (load(src, 'normal') * 2 - 1)[..., :2], load(src, 'rough', 'L'); A = np.concatenate([c, n, r[..., None]], 2); S = A.shape[0]; L = c @ LUM; row = blur(L, 1.5).mean(1); y0 = int(np.argmin(sum(np.roll(row, -round(j * S / NY)) for j in range(NY))[:round(S / NY)])); A = np.roll(A, -y0, 0); h, w = S / NY, S / NX
    for j in range(NY): b = slice(round(j * h), round((j + 1) * h)); col = (A[b, :, :3] @ LUM)[12:-12].mean(0); x0 = int(np.argmin(sum(np.roll(col, -round(i * w)) for i in range(NX))[:round(w)])); A[b] = np.roll(A[b], -x0, 1)
    A = resize(A, W, W); yy, xx = np.mgrid[0:W, 0:W]; w, h = W / NX, W / NY; e = np.minimum((0.5 - np.abs(((xx + 0.5) / w) % 1 - 0.5)) * w, (0.5 - np.abs(((yy + 0.5) / h) % 1 - 0.5)) * h); f = e > 5; rel = A[..., :3] / A[f][:, :3].mean(0); slab = calm(rel, 0.7, 1.5); slab /= slab[f].mean(0); save('lime', np.where(f[..., None], slab, np.clip(rel, 0.35, 1.2)), A[..., 3:5] * 1.3, A[..., 5], 2.0, src, 'limestone slabs, five across and ten up, each in its cell with half the joint', 66, 58)


def cedar(src='japanese_cedar_planks', W=1024):      # upright boards, each in a cell of its own
    c, n, r = lin(load(src, 'color')).astype('f4'), (load(src, 'normal') * 2 - 1)[..., :2], load(src, 'rough', 'L'); A = np.concatenate([c, n, r[..., None]], 2); S = A.shape[0]; col = blur(c @ LUM, 1.2).mean(0); col = col / blur(col[None].repeat(2, 0), 40)[0]; J = [i for i in range(S) if col[i] == col[max(0, i - 45):i + 46].min() and col[i] < 0.93]; print('joints of the cedar boards', J, np.diff(J)); pairs = sorted(zip(J, J[1:]), key=lambda q: abs(q[1] - q[0] - np.median(np.diff(J))))[:10]; out = np.zeros((W, W, 6), 'f4')
    B = resize(A, S, W)
    for i in range(10): u, v = pairs[i % len(pairs)]; a, b = round(i * W / 10), round((i + 1) * W / 10); x = np.clip(u + (v - u) * (np.arange(b - a) + 0.5) / (b - a), 0, S - 1).astype(int); out[:, a:b] = B[:, x]
    for i in range(10): a, b = round(i * W / 10), round((i + 1) * W / 10); out[:, a:b, :3] /= out[:, a + 8:b - 8, :3].mean((0, 1)) ** 0.75      # (boards that differ less)
    rel = out[..., :3]; save('cedar', calm(rel / rel.mean((0, 1)), 0.6, 1.0), out[..., 3:5] * 1.5, out[..., 5], 1.13, src, 'cedar boards, ten across, each in its cell', 70, 62)


def painted(src='ash_veneer', W=512):      # the grain of a board that shows through paint, along x: no color to speak of, only relief
    L = lin(load(src, 'color')) @ LUM; L = resize(L[:W * 2, :W * 2], W, W); L = tileable(np.dstack([L, L])).astype('f4'); L = resize(L, W, W)[..., 0]; h = L / blur(L, 24); h = np.clip((h - 1) / h.std() / 3, -1, 1); g = lambda a, k: np.roll(a, -1, k) - np.roll(a, 1, k); h2 = blur(h, 0.7); nor = np.dstack([-g(h2, 1), g(h2, 0)]) * 0.42; rel = (1 + 0.05 * h)[..., None].repeat(3, 2); save('grain', rel, nor, 0.62 - 0.1 * h, 0.6, src, 'the grain of a painted board, along x', 60, 66)


def weather(W=512):      # what years of rain leave, each color a picture of its own: r: runs of dirt down a wall, g: patches, b: specks. 1: clean
    def one(src, soft, power): L = resize(lin(load(src, 'color')) @ LUM, W, W); L = L / blur(L, soft) if soft else L; return np.clip(L / np.percentile(L, 80), 0.02, 1.15) ** power
    a = one('concrete_wall_006', 90, 1.0); F = np.fft.rfft2(a); y = np.fft.fftfreq(W)[:, None]; runs = np.fft.irfft2(F * np.exp(-2 * (np.pi * 7 * y) ** 2), (W, W)); b = blur(one('white_plaster_02', 0, 1.6).astype('f4'), 2.5); c = one('worn_mossy_plasterwall', 60, 0.8); rel = np.dstack([runs / np.percentile(runs, 85), b / np.percentile(b, 90), c / np.percentile(c, 85)]).clip(0, 1.2); d = OUT / 'out_weather'
    d.mkdir(parents=True, exist_ok=True); Image.fromarray((rel / 1.2 * 255).astype('u1')).save(d / 'color.png'); Image.new('RGB', (W, W), (128, 128, 255)).save(d / 'normal.png'); Image.new('L', (W, W), 220).save(d / 'rough.png'); (d / 'meta.json').write_text(json.dumps(dict(size=5.0, what='runs, patches, specks', metal=0, dots=W, pics=dict(color=[W, 62], nr=[64, 40]), source=['ph:concrete_wall_006', 'ph:white_plaster_02', 'ph:worn_mossy_plasterwall']))); print('out_weather', rel.mean((0, 1)), rel.std((0, 1)))


TODO = dict(brick=brick, ledge=ledge, stucco=stucco, float=float_, concrete=concrete, granite=granite, lime=lime, cedar=cedar, grain=painted, weather=weather)
if __name__ == '__main__':
    for k in sys.argv[1:] or TODO: TODO[k]()
