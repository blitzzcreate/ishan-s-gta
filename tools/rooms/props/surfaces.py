# surfaces.py [name ...]: makes the surfaces of the library (lib/mats/<name>/: color.jpg normal.png rough.jpg meta.json) out of photographed ones and by calculation. Runs in plain Python with numpy, scipy and Pillow.
# Every wood has its grain along v. What a room is to tint is made light and gray: its mean color is brought to a light neutral, its own play of color stays.
import sys, json, os, math, zlib
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[3] / 'lib'); PH = LIB / 'src' / 'polyhaven'; BI = LIB / 'src' / 'bistro' / 'textures' / 'shared' / 'tiling'
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srg = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
hexc = lambda h: lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]))
load = lambda p, n=None: (lambda im: np.asarray(im if n is None or im.size == (n, n) else im.resize((n, n), Image.LANCZOS), np.float32) / 255)(Image.open(p).convert('RGB'))
def pic(d, k): return next(iter(sorted(Path(d).glob(k + '.*'))))
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a + 1e-9), 0, 1))
mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(a) == 3 and np.ndim(t) == 2 else t)


CLOTH = 'linen cloth canvas hessian wool velvet corduroy terry denim jacquard gingham tweed felt carpet'.split()
def save(name, color, normal, rough, size, what, source, metal=0, dots=None, holes=None, **more):      # color linear 0..1, normal as vectors (y up), rough 0..1; holes: where there is something (above 0.5) and where one looks through
    d = LIB / 'mats' / name; d.mkdir(parents=True, exist_ok=True); n = color.shape[0]
    for f in d.glob('*.*'): f.unlink()
    im = Image.fromarray((srg(np.clip(color, 0, 1)) * 255 + 0.5).astype(np.uint8))
    if holes is None: im.save(d / 'color.jpg', quality=94, subsampling=0)
    else: im.putalpha(Image.fromarray(((holes > 0.5) * 255).astype(np.uint8))); im.save(d / 'color.png')
    if normal is not None: q = normal / np.maximum(1e-6, np.linalg.norm(normal, axis=2, keepdims=True)); Image.fromarray((np.clip(q * 0.5 + 0.5, 0, 1) * 255 + 0.5).astype(np.uint8)).save(d / 'normal.png')
    r = np.clip(rough if np.ndim(rough) == 2 else np.full((n, n), rough), 0.02, 1); Image.fromarray((r * 255 + 0.5).astype(np.uint8)).save(d / 'rough.jpg', quality=93)
    more.update(sort='cloth') if name in CLOTH else None      # (how light goes along it)
    m = srg(color.reshape(-1, 3).mean(0)); (d / 'meta.json').write_text(json.dumps(dict(size=round(size, 3), what=what, metal=metal, mean='#%02x%02x%02x' % tuple(int(round(float(v) * 255)) for v in np.clip(m, 0, 1)), rough=round(float(r.mean()), 2), dots=dots or n, source=source, **more)))
    print('%-18s %.2f m, mean %s, rough %.2f (%.2f to %.2f)' % (name, size, '#%02x%02x%02x' % tuple(int(round(float(v) * 255)) for v in np.clip(m, 0, 1)), r.mean(), np.percentile(r, 3), np.percentile(r, 97)))


def turned(c, n, r):      # a quarter turn: what ran along u runs along v
    n = np.rot90(n).copy(); return np.rot90(c), np.stack([-n[..., 1], n[..., 0], n[..., 2]], 2), np.rot90(r)


# a photographed surface of Poly Haven. to: the mean color it is brought to ('#...'; None: as photographed); hue: how much of its play of color is left; con: contrast; rough: (from, to): what the 5th and 95th of a hundred become; bump: times the relief
def photo(name, id, what, size=None, turn=0, to=None, hue=1.0, con=1.0, rough=None, bump=1.0, n=1024, flat=0.0, dots=None, clean=0.0):
    d = PH / id; T = json.loads((PH / 'textures.json').read_text())[id]; size = size or T['dimensions'][0] / 1000; c, q, r = lin(load(pic(d, 'color'), n)), load(pic(d, 'normal'), n) * 2 - 1, load(pic(d, 'rough'), n)[..., 0]
    if turn: c, q, r = turned(c, q, r)
    if flat:      # large clouds and stains taken out, so that nobody sees it repeat
        g = np.stack([nd.gaussian_filter(c[..., i], n * 0.09, mode='wrap') for i in range(3)], 2); c = c * (1 + flat * (c.mean((0, 1)) / np.maximum(g, 1e-4) - 1))
    if clean: g = c.mean(2); lo = np.percentile(g, 50) * (1 - clean); c = c * (np.maximum(g, lo + (g - lo) * 0.3) / np.maximum(g, 1e-4))[..., None]
    m = c.mean((0, 1)); L = c @ np.array([0.2126, 0.7152, 0.0722]); 
    if con != 1: k = (np.maximum(L, 1e-4) / L.mean()) ** (con - 1); c = c * k[..., None]; m = c.mean((0, 1)); L = c @ np.array([0.2126, 0.7152, 0.0722])
    if to: t = hexc(to); full = c / m; gray = (L / L.mean())[..., None] * np.ones(3); c = (gray + (full - gray) * hue) * t; top = 0.92; c = np.where(c > top - 0.15, top - 0.15 * np.exp(-(c - top + 0.15) / 0.15), c)
    if rough: a, b = np.percentile(r, 5), np.percentile(r, 95); r = rough[0] + (rough[1] - rough[0]) * np.clip((r - a) / max(1e-3, b - a), -0.3, 1.4)
    q = q * np.array([bump, bump, 1]); save(name, c, q, r, size, what, 'ph:' + id, dots=dots)


# ------------------------------------------------------------------------- calculated ones
class Tile:      # noise and shapes that come round to where they began: x, y run 0..1 over the picture
    def __init__(t, n=1024, seed=1): t.n = n; t.r = np.random.default_rng(seed); t.y, t.x = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n, indexing='ij'); t.y = 1 - t.y
    def noise(t, fx, fy=None, oct=4, gain=0.5, seed=0):      # fx, fy: how many waves over the picture (whole numbers); mean 0, about -1..1
        fy = fy or fx; out = np.zeros((t.n, t.n), np.float32); a = 1.0; r = np.random.default_rng(zlib.crc32(b'%d %d %d %d' % (fx * 100, fy * 100, seed, int(t.r.bit_generator.state['state']['state'] % 99991))))
        for o in range(oct):
            gx, gy = max(1, int(fx * 2 ** o)), max(1, int(fy * 2 ** o))
            if gx > t.n // 2 and gy > t.n // 2: break
            g = r.standard_normal((min(gy, t.n), min(gx, t.n))).astype(np.float32); out += a * t.up(g); a *= gain
        return out / max(1e-6, out.std()) * 0.5
    def up(t, g):      # a small grid drawn smoothly over the whole picture, round the edges
        ny, nx = g.shape; v, u = (np.arange(t.n) + 0.5) / t.n * ny - 0.5, (np.arange(t.n) + 0.5) / t.n * nx - 0.5; return nd.map_coordinates(nd.spline_filter(g, 3, mode='grid-wrap'), np.meshgrid(v, u, indexing='ij'), order=3, prefilter=False, mode='grid-wrap').astype(np.float32)
    def look(t, img, x, y):      # the picture img (which tiles) read at x, y (0..1, y up)
        h, w = img.shape[:2]; X, Y = (x % 1) * w - 0.5, ((1 - y) % 1) * h - 0.5
        if img.ndim == 2: return nd.map_coordinates(img, [Y, X], order=1, mode='grid-wrap')
        return np.stack([nd.map_coordinates(img[..., i], [Y, X], order=1, mode='grid-wrap') for i in range(img.shape[2])], 2)
    def cells(t, k, jitter=1.0, seed=0, warp=0.0):      # cells round k random points: distance to the nearest, to the border, number of the cell
        from scipy.spatial import cKDTree
        r = np.random.default_rng(seed + 77); m = int(round(math.sqrt(k))); q = np.stack(np.meshgrid(np.arange(m), np.arange(m)), -1).reshape(-1, 2) + 0.5 + (r.random((m * m, 2)) - 0.5) * jitter; q = (q / m) % 1; x, y = t.x, t.y
        if warp: x, y = x + warp * t.noise(m // 2 or 1, seed=seed + 5), y + warp * t.noise(m // 2 or 1, seed=seed + 6)
        d, i = cKDTree(q, boxsize=1).query(np.stack([x % 1, y % 1], -1).reshape(-1, 2), k=2); d = d.reshape(t.n, t.n, 2) * m; return d[..., 0].astype(np.float32), ((d[..., 1] - d[..., 0]) * 0.5).astype(np.float32), i[:, 0].reshape(t.n, t.n)
    def normal(t, h, size):      # relief h in meters over a picture of so many meters
        px = size / t.n; return np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px), np.ones_like(h)], 2)
blur = lambda a, s: nd.gaussian_filter(a, s, mode='wrap')
def seamless(a, w=0.18, seed=3):      # a cut-out photograph made to tile: its far edges melt into its near ones along a wandering line
    h, W = a.shape[:2]; k = int(min(h, W) * w); t = np.random.default_rng(seed)
    for ax in (0, 1):
        a = np.moveaxis(a, ax, 0); L = a.shape[0]; ramp = np.linspace(0, 1, k)[:, None]; wob = nd.gaussian_filter1d(t.standard_normal(a.shape[1]), a.shape[1] * 0.03, mode='wrap'); wob = wob / wob.std() * 0.18; f = smooth(0.32, 0.68, ramp + wob[None] * (1 - abs(ramp * 2 - 1))); f = f.reshape(k, a.shape[1], *([1] * (a.ndim - 2))); b = a[:L - k].copy(); b[:k] = a[L - k:] * (1 - f) + a[:k] * f; a = np.moveaxis(b, 0, ax)
    return a


S = {}
def surf(f): S[f.__name__] = f; return f
def P(name, *a, **k): S[name] = lambda: photo(name, *a, **k)

LIGHT = '#d9d6d0'      # what a wood or cloth to be tinted has for its mean
P('wood_floor', 'laminate_floor_02', 'oak planks 21 cm wide, matt; light, tint me', turn=1, to='#d6d2cb', hue=0.8, rough=(0.36, 0.56))
P('wood_floor_dark', 'wood_floor', 'smoked oak planks 20 cm wide', to='#6d543f', con=1.1, rough=(0.30, 0.52))
P('wood_floor_old', 'old_wooden_floor_02', 'narrow old floor boards, dark, lacquer worn', turn=1, to='#5e432b', hue=0.8, con=0.85, flat=0.5, rough=(0.28, 0.55))
P('wood_herringbone', 'herringbone_parquet', 'oak herringbone parquet; light, tint me', to='#d2cec6', hue=0.8, flat=0.3, rough=(0.34, 0.54))
P('wood_oak', 'oak_veneer_03', 'oak for furniture, no joints; light, tint me', turn=1, to='#dad6cf', hue=0.8, con=1.5, rough=(0.38, 0.56))
P('wood_ash', 'ash_veneer', 'pale plain wood without much figure; tint me', turn=1, to='#dedad3', hue=0.8, rough=(0.42, 0.58))
P('wood_walnut', 'black_walnut_veneer_02', 'walnut, warm brown', turn=1, to='#7d5a41', con=1.25, rough=(0.34, 0.52))
P('wood_mahogany', 'dark_wood', 'dark red-brown wood of an old bar', turn=1, to='#5a3220', hue=0.8, con=0.8, rough=(0.22, 0.42))
P('wood_black', 'japanese_wooden_wall', 'charred black boards', turn=1, to='#2b2927', hue=0.5, rough=(0.45, 0.75))
P('wood_hinoki', 'hinoki_planks', 'pale hinoki boards', turn=1, to='#c9ab84', hue=0.9, con=0.75, rough=(0.45, 0.65))
P('wood_ply', 'plywood', 'plywood face; light, tint me', turn=1, to='#d9d3c8', hue=0.8, con=0.8, rough=(0.45, 0.62))
P('bamboo', 'bamboo_veneer', 'bamboo veneer; light, tint me', turn=1, to='#dcd8cf', hue=0.9, con=1.4, rough=(0.36, 0.52))
P('planks_white', 'white_planks_clean', 'boards painted white; tint me', to='#dfdcd7', hue=0.5, rough=(0.35, 0.55))
P('wood_floor_worn', 'wood_floor_worn', 'old pine boards, worn', turn=1, to='#94693f', hue=0.9, rough=(0.35, 0.6))
P('plaster', 'white_plaster_02', 'trowelled wall, painted; near white, tint me', size=1.6, to='#e2dfd9', hue=0.4, con=0.45, flat=0.4, rough=(0.62, 0.85), bump=0.8)
P('plaster_smooth', 'beige_wall_002', 'rolled wall paint, fine grain; near white, tint me', to='#e4e2dd', hue=0.2, con=0.7, flat=0.9, rough=(0.55, 0.72))
P('plaster_lime', 'clay_plaster', 'lime or clay plaster, soft clouds and trowel marks; near white, tint me', to='#dcd8d0', hue=0.5, con=1.6, rough=(0.65, 0.88))
P('brick', 'medieval_red_brick', 'old red brick, sandy mortar', to='#8f6353', hue=0.9, flat=0.4, rough=(0.7, 0.92))
P('brick_old', 'brick_wall_001', 'reclaimed brick, every one different, some burnt', to='#77584b', hue=0.85, con=0.85, rough=(0.65, 0.92))
P('brick_white', 'brick_wall_13', 'brick painted in thick coats; near white, tint me', to='#dddad4', hue=0.3, rough=(0.42, 0.62))
P('brick_painted_old', 'painted_brick', 'brick painted long ago, the paint chipped in the joints; near white, tint me', to='#d6d3cc', hue=0.0, con=0.8, rough=(0.5, 0.75))
P('tile_finger', 'long_white_tiles', 'narrow upright glazed tiles 2 x 14 cm; near white, tint me', to='#dedbd4', hue=0.6, rough=(0.12, 0.55))
P('tile_cotto', 'terracotta_floor_tiles', 'terracotta floor tile 23 cm, waxed', to='#8c5340', hue=0.8, con=0.8, rough=(0.38, 0.65))
P('tile_slate', 'granite_tile', 'dark slate floor tile 46 cm', to='#4a4b4c', hue=0.7, rough=(0.38, 0.62))
P('tile_check', 'floor_tiles_06', 'checkered marble floor, gray and white', rough=(0.22, 0.5), con=1.1)
P('stone_blocks', 'stone_tile_wall', 'pale sawn stone in courses', to='#bdb7ad', rough=(0.6, 0.85))
P('concrete_floor', 'concrete_floor_worn_001', 'polished concrete floor, fine scratches', to='#8f8d89', hue=0.5, con=0.8, rough=(0.24, 0.48))
P('concrete_wall', 'concrete_wall_007', 'poured concrete wall', to='#9b9893', hue=0.4, con=0.8, rough=(0.6, 0.85))
P('leather', 'brown_leather', 'leather with fine grain; light, tint me: brown #7a4a2c, cognac #a5633a, black #26231f, green #38463a, oxblood #5c2422', to='#d3cfc9', hue=0.5, con=0.8, rough=(0.36, 0.58), dots=512)
P('leather_worn', 'leather_red_03', 'soft old leather, cloudy; light, tint me', to='#cfcac3', hue=0.5, con=1.2, rough=(0.38, 0.62), dots=512)
P('vinyl', 'leather_red_02', 'embossed booth vinyl; light, tint me', size=0.26, to='#d2cec9', hue=0.3, con=0.5, rough=(0.26, 0.40), bump=0.45, dots=512)
P('linen', 'rough_linen', 'coarse plain weave; near white, tint me', to='#dcd9d2', hue=0.4, con=1.6, rough=(0.8, 0.95), dots=512)
P('cloth', 'poly_wool_herringbone', 'upholstery wool, small herringbone; light, tint me', to='#d2cfca', hue=0.6, rough=(0.8, 0.95), dots=512)
P('canvas', 'caban', 'plain tight cloth; light, tint me', to='#d6d3cd', hue=0.3, con=1.4, rough=(0.78, 0.92), dots=512)
P('hessian', 'hessian_230', 'sackcloth', to='#a48a63', rough=(0.82, 0.95), dots=512)
P('wool', 'curly_teddy_natural', 'boucle; light, tint me', to='#ddd9d2', hue=0.5, rough=(0.85, 0.97), dots=512)
P('velvet', 'velour_velvet', 'velvet; light, tint me', to='#cfccc7', hue=0.3, con=1.3, rough=(0.62, 0.85), dots=512)
P('corduroy', 'ribbed_corduroy', 'fine corduroy; light, tint me', to='#d2cfc9', hue=0.3, rough=(0.75, 0.92), dots=512)
P('terry', 'terry_cloth', 'terry cloth of towels; near white, tint me', to='#dedbd6', hue=0.2, rough=(0.88, 0.97), dots=512)
P('denim', 'denim_fabric', 'denim', size=0.3, rough=(0.8, 0.95), dots=512)
P('jacquard', 'floral_jacquard', 'floral upholstery; gray, tint me', to='#c4c1bb', hue=0.4, con=1.3, rough=(0.6, 0.85), dots=512)
P('gingham', 'gingham_check', 'gingham check, green and white', rough=(0.8, 0.95), dots=512)
P('linoleum', 'linoleum_brown', 'linoleum; light, tint me', to='#cdc8bf', hue=0.6, con=1.2, rough=(0.3, 0.5), dots=512)
P('wallpaper_old', 'decrepit_wallpaper', 'stained old wallpaper', to='#a39a87', con=0.7)
P('tatami', 'tatami_mat_borderless', 'tatami mat', to='#a99b6c', con=1.1, rough=(0.6, 0.8), dots=512)

# ------------------------------------------------------------------------- metals
def streaks(t, long, fine, seed):      # lines along v, as a brush leaves them
    r = np.random.default_rng(seed); g = nd.gaussian_filter1d(r.standard_normal((t.n, t.n)).astype(np.float32), long, axis=0, mode='wrap'); g = nd.gaussian_filter1d(g, fine, axis=1, mode='wrap'); return g / g.std()

@surf
def steel_brushed():
    t = Tile(1024, 5); s = streaks(t, 90, 0.5, 1) * 0.6 + streaks(t, 220, 1.6, 2) * 0.5; smear = t.noise(3, 4, 5, seed=3); c = np.array([0.52, 0.525, 0.53]) * (1 + 0.035 * s + 0.03 * smear)[..., None]
    save('steel_brushed', c, t.normal(s * 2.2e-6, 0.6), 0.31 + 0.035 * s + 0.05 * smear, 0.6, 'brushed stainless steel, lines along v', 'own', metal=1, dots=512)

@surf
def steel_black():
    t = Tile(512, 6); g = t.noise(64, oct=3, seed=1); h = t.noise(4, oct=4, seed=2); save('steel_black', np.array([0.0125, 0.0125, 0.013]) * (1 + 0.12 * h + 0.1 * g)[..., None], t.normal(g * 9e-6, 0.25), 0.47 + 0.04 * g + 0.05 * h, 0.25, 'black powder-coated steel, very fine grain', 'own', dots=256)

def old_metal(name, base, dark, what, seed):
    t = Tile(1024, seed); s = streaks(t, 70, 0.6, seed) * 0.5 + streaks(t, 160, 1.8, seed + 1) * 0.4; cl = t.noise(3, oct=6, gain=0.6, seed=2); sp = smooth(0.55, 1.3, t.noise(20, oct=4, seed=4)); k = (smooth(-0.2, 1.2, cl) * 0.65 + sp * 0.35) * 0.7
    c = mix(np.broadcast_to(np.array(base), (t.n, t.n, 3)), np.array(dark), k) * (1 + 0.03 * s)[..., None]; save(name, c, t.normal(s * 1.6e-6 + sp * 2e-6, 0.5), 0.27 + 0.03 * s + 0.2 * k, 0.5, what, 'own', metal=1, dots=512)

S['brass'] = lambda: old_metal('brass', (0.62, 0.42, 0.17), (0.32, 0.20, 0.075), 'aged brass, faintly brushed', 11)
S['copper'] = lambda: old_metal('copper', (0.66, 0.33, 0.20), (0.30, 0.13, 0.075), 'aged copper', 12)
S['bronze'] = lambda: old_metal('bronze', (0.20, 0.135, 0.075), (0.085, 0.055, 0.032), 'dark bronze of old fittings', 13)

# ------------------------------------------------------------------------- tiles laid in rows: nx x ny over the picture; off: every second row pushed by half a tile
def laid(name, what, size, nx, ny, off, joint, color, grout, tilt, wave, rough, var, seed=1, edge=0.0016, n=1024, dots=None, body=None, grough=0.85, depth=0.0012, clouds=0.0, hue=0.0):
    t = Tile(n, seed); X, Y = t.x * nx, t.y * ny; row = np.floor(Y).astype(int); X = X + (0.5 * (row % 2) if off else 0); col = np.floor(X).astype(int) % nx; fx, fy = X % 1, Y % 1; w, h = size / nx, size / ny; dx, dy = np.minimum(fx, 1 - fx) * w, np.minimum(fy, 1 - fy) * h
    jw = joint / 2 * (1 + 0.25 * t.noise(16, oct=3, seed=9)); e = np.minimum(dx, dy) - jw; corner = np.hypot(np.maximum(0, 0.003 - (dx - jw)), np.maximum(0, 0.003 - (dy - jw))); e = np.where((dx - jw < 0.003) & (dy - jw < 0.003), 0.003 - corner, e)
    on = smooth(0, 0.0005, e); rise = smooth(0, edge, e); r = np.random.default_rng(seed); id_ = (row % ny) * nx + col; R = lambda s=1.0: (r.standard_normal(nx * ny) * s)[id_]
    hgt = rise * depth + rise * (R(tilt) * (fx - 0.5) * w + R(tilt) * (fy - 0.5) * h) + rise * wave * t.noise(max(2, nx), oct=3, seed=4) + (1 - on) * 0.00012 * t.noise(128, oct=2, seed=5)
    v = 1 + R(var) + clouds * t.noise(nx, oct=5, seed=6) * 0.5 + (R(var * 0.0)); c = hexc(color) * v[..., None] * np.stack([1 + R(hue), np.ones_like(v), 1 + R(hue)], 2)
    if body is not None: c = c * body(t, id_, fx, fy)[..., None]
    g = hexc(grout) * (1 + 0.12 * t.noise(24, oct=4, seed=7) + 0.05 * t.noise(200, oct=1, seed=8))[..., None]; c = mix(g, c, on) * (1 - 0.35 * (1 - rise) * on)[..., None]; rr = mix(np.full((n, n), grough), rough + R(0.02) + 0.03 * t.noise(8, oct=4, seed=10), on)
    save(name, c, t.normal(hgt, size), rr, size, what, 'own', dots=dots)
S['tile_white'] = lambda: laid('tile_white', 'square glazed tile 10 cm, light joints; near white, tint me', 0.8, 8, 8, 0, 0.0025, '#e6e5e1', '#b9b6af', 0.004, 0.00002, 0.09, 0.02, 21)
S['tile_subway'] = lambda: laid('tile_subway', 'glazed tile 7.5 x 15 cm in running bond; near white, tint me', 0.9, 6, 12, 1, 0.0022, '#e5e3de', '#aeaaa3', 0.005, 0.00003, 0.10, 0.025, 22)
S['tile_subway_dark'] = lambda: laid('tile_subway_dark', 'glazed tile 7.5 x 15 cm, deep green; tint me', 0.9, 6, 12, 1, 0.0022, '#2f4a40', '#8d8a82', 0.007, 0.00004, 0.10, 0.12, 23, clouds=0.12, hue=0.05)
S['tile_quarry'] = lambda: laid('tile_quarry', 'red-brown kitchen floor tile 15 cm, rough', 0.9, 6, 6, 0, 0.005, '#8a4d3a', '#6f6a63', 0.001, 0.00001, 0.62, 0.09, 24, clouds=0.12, hue=0.04, depth=0.0015, dots=512)
S['tile_gray'] = lambda: laid('tile_gray', 'matt porcelain floor tile 60 cm, warm gray', 1.2, 2, 2, 0, 0.002, '#a7a39c', '#7d7a74', 0.0002, 0.0, 0.42, 0.02, 25, clouds=0.09, dots=512)

# ------------------------------------------------------------------------- made of photographed veneer
def veneer(id, n=1024, turn=1):
    d = PH / id; c, q, r = lin(load(pic(d, 'color'), n)), load(pic(d, 'normal'), n) * 2 - 1, load(pic(d, 'rough'), n)[..., 0]; return turned(c, q, r) if turn else (c, q, r)

@surf
def wood_slats():      # slats 27 mm wide, 11 mm apart, 20 mm deep, before black felt
    t = Tile(1024, 31); c, q, r = veneer('oak_veneer_03'); m = 26; X = t.x * m; k = np.floor(X).astype(int); f = X % 1; g = np.random.default_rng(31); u0, v0, b = g.random(m)[k], g.random(m)[k], (1 + 0.09 * g.standard_normal(m))[k]; x, y = (k / m + f / m + u0) % 1, (t.y + v0) % 1
    col = t.look(c, x, y); col = col / c.mean((0, 1)) * hexc('#cfc8bc'); col = (col.mean(2, keepdims=True) + (col - col.mean(2, keepdims=True)) * 0.8) * b[..., None]; s = 27 / 38.46; a = abs(f - 0.5) * 2; on = 1 - smooth(s - 0.02, s + 0.005, a); deep = smooth(s, 1.0, a)
    fuzz = 1 + 0.35 * t.noise(200, oct=1, seed=2); dark = np.array([0.006, 0.006, 0.0062]) * fuzz[..., None] * (1 - 0.6 * (1 - deep))[..., None]; col = mix(dark, col * (1 - 0.25 * smooth(s - 0.09, s, a))[..., None], on); nx = np.where(on > 0.5, np.sign(f - 0.5) * smooth(s - 0.09, s, a) * 0.9, 0); N = t.look(q, x, y); N = N + np.stack([nx, 0 * nx, 0 * nx], 2)
    save('wood_slats', col, N, mix(np.full((1024, 1024), 0.95), 0.46 + 0.05 * (t.look(r, x, y) - r.mean()) / r.std(), on), 1.0, 'white oak slats 27 mm wide on black felt, upright; light, tint me', 'ph:oak_veneer_03')

@surf
def butcher_block():      # maple staves 4 cm wide, 25 to 60 cm long, glued
    t = Tile(1024, 32); A = [veneer('white_maple_veneer'), veneer('oak_veneer_03')]; m = 25; X = t.x * m; k = np.floor(X).astype(int); f = X % 1; g = np.random.default_rng(32); cuts = [np.sort((g.random(3) * 0.18 + np.array([0, 0.33, 0.66]) + g.random()) % 1) for _ in range(m)]; seg = np.zeros((1024, 1024), int); joint = np.ones((1024, 1024), np.float32)
    for i in range(m): w = k == i; y = t.y[w]; seg[w] = i * 4 + np.searchsorted(cuts[i], y) % 3; joint[w] = np.min([np.abs((y - q + 0.5) % 1 - 0.5) for q in cuts[i]], 0)
    u0, v0, b, hu = g.random(m * 4)[seg], g.random(m * 4)[seg], (1 + 0.10 * g.standard_normal(m * 4))[seg], (0.05 * g.standard_normal(m * 4))[seg]; which = (g.random(m * 4) < 0.35)[seg]; x, y = (t.x + u0) % 1, (t.y + v0) % 1; C = [t.look(c / c.mean((0, 1)), x, y) for c, _, _ in A]; c = np.where(which[..., None], C[1], C[0]); c = c * hexc('#c9a577') * b[..., None] * np.stack([1 + hu, np.ones_like(hu), 1 - hu], 2)
    e = np.minimum(np.minimum(f, 1 - f) / m, joint); line = 1 - 0.45 * np.exp(-(e / 0.0009) ** 2); save('butcher_block', c * line[..., None], t.normal(-np.exp(-(e / 0.0008) ** 2) * 0.00006, 1.0), 0.44 + 0.04 * t.noise(6, oct=5, seed=3), 1.0, 'maple staves 4 cm wide, glued and oiled, for work tops', 'ph:white_maple_veneer')

# ------------------------------------------------------------------------- stone, carpet, boards
def slab(name, id, box, m, what, to=None, hue=1.0, con=1.0, rough=0.10, turn=0, w=0.2, n=1024, seed=3):      # polished stone cut out of a photographed table top (box: x0, y0, x1, y1 in its picture, m: how many meters that is wide), made to tile
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import gl
    g = gl.GL(LIB / 'src' / 'abo' / 'glb' / (id + '.glb')); im = g.image(g.j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB').crop(box); c = lin(np.asarray(im, np.float32) / 255); c = np.rot90(c) if turn else c; k0 = c.shape[1]; c = seamless(c, w, seed); size = m * c.shape[1] / k0; c = np.stack([np.asarray(Image.fromarray(c[..., i]).resize((n, n), Image.LANCZOS)) for i in range(3)], 2); c = np.clip(c, 0.001, 1); L = c.mean(2); me = c.mean((0, 1))
    if to: c = ((L / L.mean())[..., None] + (c / me - (L / L.mean())[..., None]) * hue); c = np.clip(c, 1e-3, None) ** con; c = c / c.mean((0, 1)) * hexc(to); c = np.where(c > 0.8, 0.95 - 0.15 * np.exp(-(c - 0.8) / 0.15), c)
    t = Tile(n, 3); save(name, c, None, rough + 0.025 * t.noise(5, oct=5, seed=1), size, what, 'abo:' + id)
S['marble_white'] = lambda: slab('marble_white', 'B07DBB1NJ1', (8, 8, 1000, 1000), 0.6, 'white marble with slanting gray veins, polished', '#e3e1dd', hue=0.6, con=1.15)
S['marble_gray'] = lambda: slab('marble_gray', 'B07QVRRMLK', (20, 2010, 2030, 4080), 0.8, 'white marble, clouded, with dark gray veins, polished', '#d3d4d2', hue=0.25)
S['marble_dark'] = lambda: slab('marble_dark', 'B07QNWN1NZ', (20, 2010, 2030, 4080), 0.8, 'black marble with white veins, polished', '#2a2a2c', hue=0.3, con=1.1, rough=0.08)
S['marble_gold'] = lambda: slab('marble_gold', 'B07QC85ZKD', (1010, 40, 2240, 1650), 0.43, 'black marble with gold veins, polished', '#2b241d', hue=0.9, con=1.0, rough=0.07)

@surf
def terrazzo_dark():
    t = Tile(1024, 51); c = np.broadcast_to(hexc('#4a4a4b'), (1024, 1024, 3)) * (1 + 0.05 * t.noise(8, oct=6, seed=1) + 0.05 * t.noise(256, oct=1, seed=2))[..., None]; pal = [hexc(h) for h in ('#d9d5cc', '#a89f90', '#8b6f55', '#c9b18f', '#6c7371', '#2b2b2d', '#efece4')]
    for k, cut, s in ((900, 0.30, 3), (3600, 0.27, 4), (14400, 0.25, 5)):
        d, e, i = t.cells(k, 1.0, seed=s, warp=0.004); g = np.random.default_rng(s); m = i.max() + 1; pick = g.random(m) < 0.26; sz = g.random(m) * 0.12 + 0.02; on = smooth(0, 0.03, e - sz[i]) * pick[i] * smooth(cut + 0.16, cut + 0.12, d); col = np.array(pal)[g.integers(0, len(pal), m)] * (1 + 0.12 * g.standard_normal(m))[:, None]; c = mix(c, col[i] * (1 + 0.08 * t.noise(64, oct=3, seed=s))[..., None], on)
    save('terrazzo_dark', c, None, 0.16 + 0.03 * t.noise(6, oct=5, seed=6), 1.0, 'terrazzo on dark gray cement, polished', 'own')

@surf
def carpet():
    t = Tile(1024, 61); d, e, i = t.cells(128 * 128, 0.75, seed=1); g = np.random.default_rng(61); b = 1 + 0.10 * g.standard_normal(i.max() + 1)[i]; dome = np.sqrt(np.clip(1 - (d / 0.75) ** 2, 0, 1)); fib = t.noise(256, oct=2, seed=2); c = hexc('#cfccc6') * (b * (0.45 + 0.6 * dome) * (1 + 0.12 * fib) * (1 + 0.05 * t.noise(3, oct=4, seed=3)))[..., None]
    save('carpet', c, t.normal(dome * 0.0016 + fib * 0.0001, 0.5), 0.94, 0.5, 'short loop carpet; light, tint me', 'own', dots=512)

@surf
def felt():      # grooves every 6 cm
    t = Tile(1024, 62); f = (t.x * 10) % 1; a = np.minimum(f, 1 - f) * 0.06; gr = np.exp(-(a / 0.0022) ** 2); r = np.random.default_rng(3); fib = sum(nd.gaussian_filter(r.standard_normal((1024, 1024)).astype(np.float32), s, mode='wrap') / k for s, k in (((0.6, 5), 0.16), ((5, 0.6), 0.16), ((1, 1), 0.28))); fib = fib / fib.std()
    save('felt', hexc('#c6c3bd') * ((1 + 0.10 * fib + 0.04 * t.noise(4, oct=4, seed=1)) * (1 - 0.6 * gr))[..., None], t.normal(-gr * 0.003 + fib * 0.00006, 0.6), 0.95, 0.6, 'acoustic felt panel with pressed grooves every 6 cm, upright; light, tint me', 'own', dots=512)

@surf
def cork():
    t = Tile(1024, 63); c = np.ones((1024, 1024, 3)) * hexc('#b78a58'); h = np.zeros((1024, 1024), np.float32); pal = [hexc(q) for q in ('#c79b66', '#a87a49', '#d0a672', '#8f6338', '#bb8d5a')]; g = np.random.default_rng(63)
    d, e, i = t.cells(4900, 1.0, seed=1, warp=0.004); m = i.max() + 1; c = np.array(pal)[g.integers(0, 5, m)][i] * (1 + 0.10 * g.standard_normal(m)[i] + 0.10 * t.noise(120, oct=2, seed=2))[..., None]; c = c * (1 - 0.3 * np.exp(-(e / 0.04) ** 2))[..., None]; h += smooth(0, 0.1, e) * 0.0003; d, e, i = t.cells(900, 1.0, seed=5, warp=0.01); m = i.max() + 1; on = smooth(0.18, 0.12, d) * (g.random(m) < 0.45)[i]; c = mix(c, hexc('#4a2f1a'), on * 0.85); h -= on * 0.0004
    save('cork', c, t.normal(h, 0.5), 0.86, 0.5, 'cork board', 'own', dots=512)

@surf
def ceiling_tile():      # two by two tiles of 60 cm in their white bars
    t = Tile(1024, 64); X, Y = t.x * 2, t.y * 2; fx, fy = X % 1, Y % 1; a = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * 0.6; bar = 1 - smooth(0.0115, 0.0125, a); edge = np.exp(-((a - 0.0135) / 0.0016) ** 2); g = np.random.default_rng(64); worm = smooth(0.95, 1.25, t.noise(40, oct=3, seed=1)) * 0.9; d, e, i = t.cells(6400, 1.0, seed=2); pin = smooth(0.20, 0.10, d) * (g.random(i.max() + 1) < 0.6)[i]; hole = np.maximum(worm, pin) * (1 - bar); k = (np.floor(X) + 2 * np.floor(Y)).astype(int) % 4; b = (1 + 0.012 * g.standard_normal(4))[k]
    c = hexc('#e6e4de') * (b * (1 - 0.55 * hole) * (1 + 0.025 * t.noise(200, oct=1, seed=3)))[..., None]; c = mix(c, hexc('#eeedea'), bar) * (1 - 0.45 * edge * (1 - bar))[..., None]; save('ceiling_tile', c, t.normal(-hole * 0.0009 + bar * 0.003, 1.2), mix(np.full((1024, 1024), 0.92), np.full((1024, 1024), 0.45), bar), 1.2, 'mineral fiber ceiling tiles 60 cm in their white bars', 'own')

@surf
def chalkboard():
    t = Tile(1024, 65); w = 0.02 * t.noise(3, oct=3, seed=1); wipe = sum(t.look(nd.gaussian_filter(np.random.default_rng(q).standard_normal((512, 512)).astype(np.float32), (1.0, 60), mode='wrap'), t.x + q * 0.3, t.y + w + 0.05 * q * np.sin(2 * np.pi * t.x)) for q in (1, 2, 3)); wipe = wipe / wipe.std(); cl = smooth(-0.5, 1.5, t.noise(3, oct=5, seed=4)); k = np.clip(0.30 * cl + 0.10 * wipe * cl + 0.05 * t.noise(150, oct=2, seed=5), 0, 1)
    save('chalkboard', mix(np.ones((1024, 1024, 3)) * hexc('#232625'), hexc('#8b8d8a'), k * 0.42), None, 0.80 + 0.1 * k, 1.5, 'wiped blackboard', 'own', dots=512)

@surf
def rubber():
    t = Tile(512, 66); g = t.noise(100, oct=2, seed=1); save('rubber', np.array([0.018, 0.018, 0.0185]) * (1 + 0.25 * g + 0.2 * t.noise(5, oct=4, seed=2))[..., None], t.normal(g * 0.00005, 0.3), 0.72 + 0.05 * g, 0.3, 'black rubber', 'own', dots=256)

@surf
def paper_washi():
    n = 1024; t = Tile(n, 67); r = np.random.default_rng(67); a = np.zeros((n, n), np.float32)
    for q in range(1500):
        L = int(r.integers(60, 260)); th = r.random() * 6.28; cu = r.standard_normal() * 0.012; x, y = r.random(2) * n; s = np.arange(L); ang = th + cu * s; px, py = (x + np.cumsum(np.cos(ang))) % n, (y + np.cumsum(np.sin(ang))) % n; np.add.at(a, (py.astype(int) % n, px.astype(int) % n), r.random() * 0.8 + 0.2)
    a = nd.gaussian_filter(a, 0.8, mode='wrap'); a = np.clip(a / 0.6, 0, 1); cl = t.noise(6, oct=6, gain=0.6, seed=1); c = hexc('#efe6d3') * (1 + 0.05 * cl)[..., None]; c = c * (1 - 0.22 * a)[..., None]; save('paper_washi', c, t.normal(a * 0.00012 + cl * 0.0001, 0.6), 0.85, 0.6, 'handmade lamp paper with fibers', 'own', dots=512)

P('stone_wall', 'rustic_stone_wall_02', 'stacked ledge stone', to='#8d7b68', hue=0.8, con=0.95, rough=(0.7, 0.92))

def cement(name, what, cols, draw, seed, size=0.8, nt=4, rough=(0.42, 0.62)):      # cement tiles 20 cm with a drawn pattern: draw(x, y, r, a) -> number of the color for every spot of a tile, x and y from -1 to 1
    n = 1024; k = 3; t = Tile(n, seed); g = np.random.default_rng(seed); u = (np.arange(n * k // nt * nt) + 0.5) / (n * k) * nt; q = n * k // nt; v = (np.arange(q) + 0.5) / q * 2 - 1; X, Y = np.meshgrid(v, -v); one = draw(X, Y, np.hypot(X, Y), np.arctan2(Y, X)); pal = np.array([hexc(c) for c in cols]); im = pal[one].astype(np.float32); im = np.tile(im, (nt, nt, 1)); im = im.reshape(n, k, n, k, 3).mean((1, 3)); fx, fy = (t.x * nt) % 1, (t.y * nt) % 1; e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * size / nt; on = smooth(0.0006, 0.0013, e); id_ = (np.floor(t.x * nt) + nt * np.floor(t.y * nt)).astype(int); b = (1 + 0.05 * g.standard_normal(nt * nt))[id_]; wear = 0.10 * t.noise(5, oct=6, gain=0.6, seed=1) + 0.05 * t.noise(120, oct=2, seed=2)
    c = im * (b * (1 + wear))[..., None]; c = mix(c, c.mean(2, keepdims=True) * 0.6 + 0.28, smooth(0.9, 2.2, t.noise(9, oct=5, seed=3)) * 0.35); c = mix(hexc('#8b857a') * np.ones((n, n, 3)), c, on); h = on * 0.0006 + 0.00003 * t.noise(60, oct=3, seed=4); save(name, c, t.normal(h, size), mix(np.full((n, n), 0.85), rough[0] + (rough[1] - rough[0]) * smooth(-1, 1.4, t.noise(6, oct=5, seed=5)), on), size, what, 'own')
def _blue(x, y, r, a):
    ax, ay = abs(x), abs(y); o = np.zeros(x.shape, int); cr = np.hypot(1 - ax, 1 - ay); star = (np.maximum(ax, ay) < 0.42) | (ax + ay < 0.594); o[(cr < 0.62) & (cr > 0.50)] = 1; o[cr < 0.40] = 2; o[cr < 0.22] = 1; o[(cr < 0.10)] = 3; s2 = (np.maximum(ax, ay) < 0.52) | (ax + ay < 0.735); o[s2] = 1; o[star] = 0; o[(r < 0.36) & (r < 0.24 + 0.12 * np.cos(4 * a) ** 2)] = 2; o[r < 0.12] = 3; o[(np.minimum(ax, ay) < 0.035) & (np.maximum(ax, ay) > 0.60)] = 1; return o
S['tile_pattern_blue'] = lambda: cement('tile_pattern_blue', 'cement tile 20 cm, stars in blue and white with ochre', ('#e3ddcf', '#2f5277', '#86a8bb', '#c08a35'), _blue, 71)
def _green(x, y, r, a):
    ax, ay = abs(x), abs(y); o = np.zeros(x.shape, int); d = ax + ay; o[(d > 0.92) & (d < 1.08)] = 1; o[d >= 1.08] = 2; cr = np.hypot(1 - ax, 1 - ay); o[(cr < 0.52)] = 0; o[(cr < 0.44)] = 1; o[cr < 0.20] = 3; p_ = 0.62 * abs(np.cos(2 * a)) ** 0.8; o[r < p_] = 1; o[r < p_ - 0.10] = 3; o[(r < 0.16)] = 0; return o
S['tile_pattern_green'] = lambda: cement('tile_pattern_green', 'cement tile 20 cm, flowers in green, terracotta and cream', ('#e6dcc4', '#2f5a48', '#b35a3a', '#d3a24a'), _green, 73)

@surf
def tweed():      # herringbone: every thread goes over two and under two, and turns back after twelve
    n, N, size = 1024, 96, 0.115; t = Tile(n, 81); g = np.random.default_rng(81); u, v = t.x * N, t.y * N; i, j = np.floor(u).astype(int) % N, np.floor(v).astype(int) % N; fx, fy = u % 1 - 0.5, v % 1 - 0.5; ph = np.where((i // 12) % 2 == 1, i % 12, 11 - i % 12); q = (ph + j) % 4; over = q < 2; pos = np.where(over, q + np.where(True, fy, 0) - 0.5, (q - 2) + (np.where((i // 12) % 2 == 1, 1, -1) * fx) - 0.5)
    across = np.sqrt(np.clip(1 - (1.86 * np.where(over, fx, fy)) ** 2, 0, 1)); along = 0.62 + 0.38 * np.cos(np.clip(pos, -1, 1) * math.pi / 2); twist = 0.10 * np.sin((np.where(over, fy * 2 + fx * 1.6, fx * 2 + fy * 1.6)) * 2 * math.pi * 1.5); fuzz = t.noise(190, oct=2, seed=4); h = across * along * (1 + twist) + 0.10 * fuzz
    yarn = np.where(over, (0.05 * g.standard_normal(N))[i], (0.05 * g.standard_normal(N))[j]) + 0.07 * np.where(over, t.noise(96, 7, oct=2, seed=1), t.noise(7, 96, oct=2, seed=2)); a, b = hexc('#e9e6df'), hexc('#aaa59c'); c = np.where(over[..., None], a, b) * (1 + yarn)[..., None] * (0.45 + 0.55 * np.clip(across * along, 0, 1))[..., None]
    for k, col in enumerate(('#8a5a3c', '#5f6f7d', '#c9b27a')): f = smooth(1.95, 2.5, t.noise(70, oct=2, seed=20 + k)); c = mix(c, hexc(col) * (0.5 + 0.5 * across)[..., None], f * 0.75)      # the flecks of other wool in it
    save('tweed', c, t.normal(h * 0.00026, size), np.clip(0.86 + 0.06 * fuzz, 0, 1), size, 'woolen herringbone with flecks; light, tint me', 'own')

@surf
def cane():      # woven cane webbing: pairs of strands up and across, single ones aslant over them, eight-cornered holes between. 12.7 mm from pair to pair
    n, k, N = 256, 4, 4; m = n * k; y, x = np.mgrid[0:m, 0:m]; u, v = (x + 0.5) / m * N, (1 - (y + 0.5) / m) * N; d1 = lambda t: abs((t + 0.5) % 1 - 0.5); g = Tile(m, 91); lay = []
    def strand(d, w, z, run, over):      # d: distance from its middle (in repeats), run: along it, over: how it rises and dips
        e = d / w; on = e < 1; h = np.sqrt(np.clip(1 - e * e * 0.8, 0, 1)) * 0.5 + z + 0.22 * over; c = 0.80 + 0.20 * np.sqrt(np.clip(1 - e * e, 0, 1)); return on, h, c, run
    for s in (-1, 1): lay.append(strand(abs((u % 1) - 0.5 - s * 0.105), 0.062, 0.30, v, np.sin(2 * math.pi * v) * s)); lay.append(strand(abs((v % 1) - 0.5 - s * 0.105), 0.062, 0.30, u, -np.sin(2 * math.pi * u) * s))
    up = 0.9 * (np.cos(2 * math.pi * (u - 0.5)) - np.cos(2 * math.pi * (v - 0.5))); lay.append(strand(d1(u + v + 0.5) / math.sqrt(2), 0.066, 0.40, u - v, up)); lay.append(strand(d1(u - v + 0.5) / math.sqrt(2), 0.066, 0.40, u + v, -up))      # the aslant ones cut the corners of the holes: over the pairs that go up and under those across, and the other way round
    H = np.full((m, m), -9.0); C = np.zeros((m, m)); 
    for i, (on, h, c, run) in enumerate(lay): w = on & (h > H); H[w] = h[w]; C[w] = (c * (0.93 + 0.07 * np.sin(run * 2 * math.pi + i)))[w]
    on = H > -5; H = np.where(on, H, 0.2); sh = np.clip(1 - 0.55 * np.clip(ndimage_max(H, 9) - H, 0, 1), 0.45, 1); q = lambda a: a.reshape(n, k, n, k).mean((1, 3)); c = np.where(on, C * sh, 0); w = q(on * 1.0); c = q(c) / np.maximum(w, 1e-3); c = np.where(w > 0.02, c, 0.8); nz = Tile(n, 92).noise(24, oct=3, seed=1); col = hexc('#c9a066') * (c * (1 + 0.06 * nz))[..., None]
    save('cane', col, Tile(n, 93).normal(q(H) * 0.0011, 0.0508), np.full((n, n), 0.42) + 0.04 * nz, 0.0508, 'woven cane webbing with holes to look through (say alpha=1, two=1)', 'own', holes=w)
def ndimage_max(a, k): from scipy import ndimage; return ndimage.maximum_filter(a, k, mode='wrap')

if __name__ == '__main__':
    for k in sys.argv[1:] or S:
        try: S[k]()
        except Exception as e: print(k, 'FAILED', type(e).__name__, e)
