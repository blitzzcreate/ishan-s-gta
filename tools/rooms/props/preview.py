# preview.py out.png cols size name ...: rough pictures of things that were just made, drawn without Blender (shape, surfaces, where the light falls; no shadows, no true glass). For quick checks only; look.png is the real one
import sys, json, os, math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[3] / 'lib'); PREV = Path(os.environ.get('PROPWORK', Path(__file__).resolve().parents[3] / 'work')) / 'prev'
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4); srg = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
hexc = lambda h: lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])) if isinstance(h, str) else np.array(h, float)
_t = {}
def tex(f, s=512):
    if f not in _t: _t[f] = np.asarray(Image.open(f).convert('RGBA').resize((s, s), Image.BILINEAR), np.float32) / 255
    return _t[f]
def env(d):      # the studio: light from above, a bright window left, a strip right
    z = d[..., 2]; e = 0.25 + 0.55 * np.clip(z * 0.5 + 0.5, 0, 1); e = e + 2.2 * np.exp(-(((d[..., 0] + 0.62) / 0.24) ** 2 + ((z - 0.42) / 0.28) ** 2)) * (d[..., 1] < 0.35) + 1.0 * np.exp(-(((d[..., 0] - 0.8) / 0.10) ** 2 + ((z - 0.25) / 0.5) ** 2)); return e
def draw(name, S=360, ss=2, view=None):
    z = np.load(PREV / (name + '.npz'), allow_pickle=False); P, N, U, M = z['p'].astype(float), z['n'].astype(float), z['uv'].astype(float), z['m']; mats = json.loads(str(z['mats'])); at = str(z['at']); v = view or json.loads(str(z['view'])) or {'floor': (-32, 16), 'table': (-28, 30), 'wall': (-30, 8), 'ceiling': (-30, -14)}[at]; az, el = math.radians(v[0]), math.radians(v[1])
    D = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); X = np.cross([0, 0, 1], D); X /= np.linalg.norm(X); Y = np.cross(D, X); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); mid = (lo + hi) / 2; Q = P - mid; sx, sy, sz = Q @ X, Q @ Y, Q @ D; half = max(np.ptp(sx), np.ptp(sy)) / 2 * 1.12; cx, cy = (sx.max() + sx.min()) / 2, (sy.max() + sy.min()) / 2; W = S * ss; f = 5.0 * half / np.maximum(1e-6, 5.0 * half - sz); a, b = ((sx - cx) * f / half * 0.5 + 0.5) * W, (0.5 - (sy - cy) * f / half * 0.5) * W
    zb = np.full((W, W), -1e9); tid = np.full((W, W), -1, np.int32); BA = np.zeros((W, W, 3), np.float32); GL = np.zeros((W, W), np.float32); isg = np.array(['glass' in q for q in mats] or [False]); glass = isg[np.minimum(M, len(isg) - 1)]; order = np.argsort(glass, kind='stable'); fnn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fnn /= np.linalg.norm(fnn, axis=1, keepdims=True) + 1e-12
    cut = {k: q for k, q in enumerate(mats) if q.get('alpha')}; al = {k: tex(next(iter((LIB / 'props' / q.get('from', name)).glob(q['own'] + '_color.*'))))[..., 3] for k, q in cut.items() if 'own' in q}; al.update({k: tex(next(iter((LIB / 'mats' / q['lib']).glob('color.*'))))[..., 3] for k, q in cut.items() if 'lib' in q})
    for t in order:
        x0, x1, x2 = a[t]; y0, y1, y2 = b[t]; ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-9: continue
        l, r, u, d = max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1), max(0, int(min(y0, y1, y2))), min(W - 1, int(max(y0, y1, y2)) + 1)
        if r < l or d < u: continue
        gx, gy = np.arange(l, r + 1) + 0.5, (np.arange(u, d + 1) + 0.5)[:, None]; w1 = ((gx - x0) * (y2 - y0) - (x2 - x0) * (gy - y0)) / ar; w2 = ((x1 - x0) * (gy - y0) - (gx - x0) * (y1 - y0)) / ar; w0 = 1 - w1 - w2; q0, q1, q2 = w0 * f[t, 0], w1 * f[t, 1], w2 * f[t, 2]; zz = q0 + q1 + q2; ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (zz > zb[u:d + 1, l:r + 1]); w0, w1, w2 = q0 / zz, q1 / zz, q2 / zz      # (as far away things are smaller, so their parts)
        if M[t] in al: h = 512; uu = w0 * U[t, 0, 0] + w1 * U[t, 1, 0] + w2 * U[t, 2, 0]; vv = w0 * U[t, 0, 1] + w1 * U[t, 1, 1] + w2 * U[t, 2, 1]; z_ = mats[M[t]].get('size', 1) if 'lib' in mats[M[t]] else 1; ok &= al[M[t]][((1 - vv / z_) % 1 * h).astype(int) % h, (uu / z_ % 1 * h).astype(int) % h] > 0.5
        if not ok.any(): continue
        if glass[t]: g = GL[u:d + 1, l:r + 1]; g[ok] = np.minimum(1, g[ok] + 0.10 + 0.45 * (1 - abs(fnn[t] @ D)) ** 2); continue
        zb[u:d + 1, l:r + 1][ok] = zz[ok]; tid[u:d + 1, l:r + 1][ok] = t; BA[u:d + 1, l:r + 1][ok] = np.stack([w0, w1, w2], 2)[ok]
    img = np.ones((W, W, 3)) * 0.40; hit = tid >= 0; T = tid[hit]; B = BA[hit]; n = np.einsum('ij,ijk->ik', B, N[T]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; back = (fnn[T] @ D) < -0.02; draw.back = float((back & ~np.array([bool(q.get('two') or q.get('alpha')) for q in mats] or [False])[np.minimum(M[T], max(0, len(mats) - 1))]).mean()) if len(T) else 0.0; uv = np.einsum('ij,ijk->ik', B, U[T]); mi = M[T]; C = np.ones((len(T), 3)) * 0.5; R = np.full(len(T), 0.5); Me = np.zeros(len(T)); G = np.zeros((len(T), 3))
    for k, q in enumerate(mats):
        w = mi == k
        if not w.any(): continue
        c = hexc(q.get('color', q.get('tint', '#ffffff')))
        if 'lib' in q or 'own' in q:
            if 'lib' in q: d_, s = LIB / 'mats' / q['lib'], q.get('size', 1); fc, fr = next(iter(d_.glob('color.*')), d_ / 'color.jpg'), next(iter(d_.glob('rough.*')), d_ / 'rough.jpg'); Me[w] = q.get('metal', json.loads((d_ / 'meta.json').read_text()).get('metal', 0) if (d_ / 'meta.json').exists() else 0)
            else: d_ = LIB / 'props' / q.get('from', name); s = 1; fc = next(iter(d_.glob(q['own'] + '_color.*')), None); fr = d_ / (q['own'] + '_rough.jpg'); Me[w] = q.get('metal', 0)
            def at_(f): t = tex(f); h = t.shape[0]; return t[((1 - uv[w, 1] / s) % 1 * h).astype(int) % h, (uv[w, 0] / s % 1 * h).astype(int) % h]
            C[w] = lin(at_(fc)[:, :3]) * c if fc and Path(fc).exists() else c * 0.5
            if fr.exists(): R[w] = np.clip(at_(fr)[:, 0] * q.get('rough', 1), 0, 1)
        elif 'glow' in q: C[w] = 0; G[w] = c * min(1.2, 0.55 + q['glow'] * 0.1)
        elif 'pic' in q: C[w] = 0.45 + 0.1 * ((uv[w] * 6).astype(int).sum(1) % 2)[:, None]
        else: C[w] = c; R[w] = q.get('rough', 0.5); Me[w] = q.get('metal', 0)
    n = np.where(back[:, None], -n, n); key = np.array([-0.62, -0.5, 0.6]); key /= np.linalg.norm(key); fil = np.array([0.8, -0.45, 0.25]); fil /= np.linalg.norm(fil); df = np.clip(n @ key, 0, 1) * 1.15 + np.clip(n @ fil, 0, 1) * 0.28 + 0.16 + 0.24 * np.clip(n[:, 2] * 0.5 + 0.5, 0, 1); nv = np.clip(n @ D, 0, 1); rf = 2 * (n @ D)[:, None] * n - D; F0 = np.where(Me[:, None] > 0.5, C, 0.04); fr_ = F0 + (np.maximum(1 - R[:, None], F0) - F0) * (1 - nv[:, None]) ** 5; e = env(rf); e = e * (1 - R) ** 1.5 + (0.45 + 0.35 * np.clip(rf[:, 2] * 0.5 + 0.5, 0, 1) + 0.6 * np.clip(rf @ key, 0, 1) ** 2) * (1 - (1 - R) ** 1.5); c = C * (1 - Me[:, None]) * df[:, None] * 0.85 + fr_ * e[:, None] + G; c = np.where((back & (Me < 2))[:, None], c * np.array([1.0, 0.72, 0.72]), c)      # (what is seen from behind is drawn reddish: a wall turned the wrong way)
    img[hit] = c; img = img * (1 - GL[..., None] * 0.55) + GL[..., None] * 0.5; img = np.clip(srg(np.clip(img / (1 + 0.18 * img), 0, 1)), 0, 1); return Image.fromarray((img * 255).astype(np.uint8)).resize((S, S), Image.LANCZOS)
if __name__ == '__main__':
    out, cols, S = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = [n for n in sys.argv[4:] if (PREV / (n + '.npz')).exists()]; miss = [n for n in sys.argv[4:] if n not in L]; W = Image.new('RGB', (cols * S, ((len(L) + cols - 1) // cols) * S)); d = ImageDraw.Draw(W)
    for i, n in enumerate(L): W.paste(draw(n, S), (i % cols * S, i // cols * S)); d.text((i % cols * S + 4, i // cols * S + 3), n, fill=(255, 245, 120))
    W.save(out); print('missing:', miss) if miss else None
