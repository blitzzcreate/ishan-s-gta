# photos.py <folder with panoramas> [--sheet out.png] [name ...]      crops the photographs that hang on the walls out of free panoramas (Poly Haven, CC0), prints them in black and white, a few in faded color,
# and packs them into src/data/rooms/pic_photos.bin (one webp each; 53_interior_art.js hangs them up). A folder has <panorama>/environment_4k.hdr.
# Runs with a plain Python that has numpy and PIL
import sys, json, io, struct, zlib, argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
ROOT = Path(__file__).resolve().parent.parent.parent
# name: panorama, which way it looks (degrees to the right of its middle), up, how wide (degrees), width : height, how it is printed, brightness
SHOTS = dict(
    pines=('misty_pines', -6, 9, 60, 1.4, 'bw', 1.0), lake=('small_harbor_01', 62, 5, 58, 1.5, 'bw', 1.7), summit=('champagne_castle_1', -92, 7, 60, 1.5, 'bw', 2.0), grove=('bergen', 74, 9, 62, 1.4, 'bw', 0.9), quay=('simons_town_harbour', 60, 5, 58, 1.5, 'bw', 1.25), boats=('vignaioli', 2, -2, 40, 0.75, 'bw', 1.4), canal=('san_giuseppe_bridge', -66, 4, 46, 0.75, 'bw', 1.15), square=('piazza_san_marco', 26, 13, 66, 1.3, 'bw', 1.7),
    arena=('colosseum', 116, 12, 72, 1.35, 'bw', 1.0), sicily=('palermo_square', -130, 8, 62, 1.45, 'bw', 1.0), rome=('colosseum', -118, 6, 50, 1.6, 'bw', 1.0), fields=('straw_rolls_field_01', 40, 8, 66, 1.6, 'bw', 1.8), market=('leadenhall_market', -1, 0, 40, 0.8, 'bw', 1.0), stadium=('stadium_01', 90, 5, 78, 1.7, 'bw', 1.0), wharf=('hamburg_canal', -13, 7, 58, 1.35, 'bw', 1.3), alley=('stone_alley_02', 2, 9, 56, 0.72, 'bw', 1.0))


def rgbe(p):      # a Radiance picture as linear light, h x w x 3
    b = Path(p).read_bytes(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); q = b[i:j].split(); assert q[0] == b'-Y' and q[2] == b'+X', q; h, w = int(q[1]), int(q[3]); a = np.frombuffer(b, np.uint8); k = j + 1; out = np.empty((h, 4, w), np.uint8)
    for y in range(h):
        assert a[k] == 2 and a[k + 1] == 2 and (int(a[k + 2]) << 8 | int(a[k + 3])) == w, 'not the usual packing'; k += 4
        for c in range(4):
            x = 0; row = out[y, c]
            while x < w:
                n = int(a[k])
                if n > 128: n -= 128; row[x:x + n] = a[k + 1]; k += 2
                else: row[x:x + n] = a[k + 1:k + 1 + n]; k += 1 + n
                x += n
    e = out[:, 3].astype(np.int32); f = np.where(e > 0, np.ldexp(1.0, e - 136), 0).astype(np.float32); return out[:, :3].transpose(0, 2, 1).astype(np.float32) * f[..., None]


def view(im, yaw, up, fov, w, h):      # what a camera sees there
    H, W = im.shape[:2]; f = w / 2 / np.tan(np.radians(fov / 2)); x, y = np.meshgrid(np.arange(w) - w / 2 + 0.5, h / 2 - np.arange(h) - 0.5); d = np.stack([x, y, np.full_like(x, f)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); a = np.radians(up); dy, dz = d[..., 1] * np.cos(a) + d[..., 2] * np.sin(a), d[..., 2] * np.cos(a) - d[..., 1] * np.sin(a)
    u = (np.arctan2(d[..., 0], dz) / (2 * np.pi) + 0.5 + yaw / 360) % 1 * W - 0.5; v = np.clip((0.5 - np.arcsin(dy) / np.pi) * H - 0.5, 0, H - 1.001); u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int); a, b = (u - u0)[..., None], (v - v0)[..., None]; g = lambda i, j: im[np.minimum(j, H - 1), i % W]; return (g(u0, v0) * (1 - a) + g(u0 + 1, v0) * a) * (1 - b) + (g(u0, v0 + 1) * (1 - a) + g(u0 + 1, v0 + 1) * a) * b


def develop(a, how, gain, seed):      # exposed for the middle, a soft shoulder, paper white and black, grain
    L = a @ np.array([0.30, 0.59, 0.11], np.float32); k = 0.16 / np.exp(np.log(L + 1e-5).mean()) * gain; r = np.random.default_rng(seed); h, w = L.shape; x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); vig = 1 - 0.16 * (x * x + y * y)
    film = lambda v: np.clip((v * (2.51 * v + 0.03)) / (v * (2.43 * v + 0.59) + 0.14), 0, 1) ** (1 / 2.2)
    if how == 'bw': t = film(L * k * 0.62) * vig; t = np.clip((t - 0.04) * 1.10, 0, 1); t = t * t * (3 - 2 * t) * 0.5 + t * 0.5; return np.clip(np.stack([0.055 + t * 0.885, 0.05 + t * 0.87, 0.048 + t * 0.835], -1), 0, 1)
    t = film(a * k * 0.62) * vig[..., None]; m = t.mean(-1, keepdims=True); t = m + (t - m) * 0.62; return np.clip(0.07 + t * np.array([0.90, 0.86, 0.78]) + r.normal(0, 0.010, t.shape), 0, 1)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('folder'); p.add_argument('names', nargs='*'); p.add_argument('--sheet'); p.add_argument('--round', action='store_true'); p.add_argument('--px', type=int, default=520); q = p.parse_args(); F = Path(q.folder); kept = {}
    if q.round:      # where to look: every panorama all round, a mark every 30 degrees
        from PIL import ImageDraw; L = [n for n in sorted({s[0] for s in SHOTS.values()}) if (F / n / 'environment_4k.hdr').exists() and (not q.names or n in q.names)]; S = Image.new('RGB', (1600, 330 * len(L)))
        for i, n in enumerate(L):
            im = rgbe(F / n / 'environment_4k.hdr')[::2, ::2]; im = im[230:800]; g = develop(im, 'color', 1, 1); o = Image.fromarray((g * 255).astype(np.uint8)).resize((1600, 316), Image.LANCZOS); S.paste(o, (0, 330 * i)); d = ImageDraw.Draw(S); d.text((4, 330 * i + 4), n, fill='yellow'); [d.text((800 + a / 360 * 1600, 330 * i + 316), str(a), fill='white') for a in range(-180, 180, 30)]
        S.save(q.sheet); sys.exit()
    pics, names = [], []
    for i, (n, (pan, yaw, up, fov, ar, how, gain)) in enumerate(SHOTS.items()):
        if q.names and n not in q.names or not (F / pan / 'environment_4k.hdr').exists(): continue
        if pan not in kept: kept[pan] = rgbe(F / pan / 'environment_4k.hdr')
        big = q.px; w, h = (big, round(big / ar)) if ar >= 1 else (round(big * ar), big); a = develop(view(kept[pan], yaw, up, fov, w * 2, h * 2), how, gain, i); im = Image.fromarray((a * 255 + 0.5).astype(np.uint8)).resize((w, h), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'webp', quality=58, method=6); pics.append((im, b.getvalue())); names.append(n); print(n, im.size, len(b.getvalue()), flush=True); len(kept) > 2 and kept.pop(next(iter(kept)))
    if q.sheet: S = Image.new('RGB', (4 * 420, 420 * ((len(pics) + 3) // 4)), '#777'); [S.paste(im.copy().resize((round(im.width * 410 / max(im.size)), round(im.height * 410 / max(im.size)))), (i % 4 * 420, i // 4 * 420)) for i, (im, _) in enumerate(pics)]; S.save(q.sheet)
    elif len(names) == len(SHOTS):      # the same file as the other packs (53_pack.js)
        at, L = 0, []
        for im, b in pics: L.append(['webp', at, len(b), *im.size]); at += len(b)
        j = json.dumps(dict(v=1, kind='pic', name='photos', need=[], pics=L, names=names), separators=(',', ':')).encode(); c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(struct.pack('<I', len(j)) + j) + c.flush(); o = ROOT / 'src' / 'data' / 'rooms' / 'pic_photos.bin'; o.write_bytes(b'RP01' + struct.pack('<I', len(z)) + z + b''.join(b for _, b in pics)); print(o, o.stat().st_size)
