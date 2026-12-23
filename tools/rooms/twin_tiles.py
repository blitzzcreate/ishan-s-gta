# twin_tiles.py [name ...]      surfaces that only true copies need (rooms/x_*.py), made from numbers alone like those of tiles.py: into $ROOMLIB/mats/<name>/
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import numpy as np
from tiles import noise, blur, step, grid, save


def streaks(n, sx, sy, seed):      # clouds that are longer one way than the other
    r = np.random.default_rng(seed).standard_normal((n, n)); fx, fy = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)); q = np.fft.ifft2(np.fft.fft2(r) * np.exp(-((fx * sx) ** 2 + (fy * sy) ** 2) * 6)).real; return (q - q.mean()) / q.std()


def slate(n=1024, size=2.44, k=8, m=4):      # large tiles of split slate, one foot by two, rust and brown and blue-gray, no two alike: each is a piece of its own out of the same stone, laid half over half, long side along v
    x, y = grid(n); r = np.random.default_rng(21); u = x * k; i = np.floor(u).astype(int) % k; v = y * m + (i % 2) * 0.5 + 0.07 * np.sin(i * 2.4); j = np.floor(v).astype(int) % m; a, b = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
    sx, sy, fx, fy = [r.integers(0, n, (m, k))[j, i] for _ in range(2)] + [r.choice([-1, 1], (m, k))[j, i] for _ in range(2)]; X, Y = np.meshgrid(np.arange(n), np.arange(n)); P, Q = (fx * X + sx) % n, (fy * Y + sy) % n; at_ = lambda f: f[Q, P]; T = lambda lo, hi: r.uniform(lo, hi, (m, k))[j, i]
    big = streaks(n, 52, 96, 3) + 0.70 * streaks(n, 16, 40, 4) + 0.42 * streaks(n, 6, 17, 5) + 0.30 * streaks(n, 2.4, 6, 11); big /= big.std(); g = at_(0.75 * streaks(n, 2.2, 5, 6) + 0.55 * noise(n, 1.7, 7) + 0.45 * streaks(n, 5, 22, 8)); f = at_(big) * 0.95 + T(-0.95, 0.85); warm = at_(streaks(n, 34, 60, 9)) * 0.7 + T(-0.8, 0.8)
    gray = np.stack([np.interp(f, [-2.2, -0.5, 0.0], q) for q in ((0.155, 0.225, 0.33), (0.175, 0.250, 0.345), (0.175, 0.250, 0.335))], -1); rust = np.stack([np.interp(warm + 0.35 * g, [-1.6, -0.4, 0.7, 2.0], q) for q in ((0.27, 0.40, 0.49, 0.62), (0.215, 0.285, 0.345, 0.49), (0.185, 0.215, 0.245, 0.36))], -1)
    s = step(f + 0.16 * g, -0.30, -0.08)[..., None]; c = gray * (1 - s) + rust * s; c = c * (1 + 0.13 * g)[..., None]; rim = np.exp(-((f + 0.16 * g + 0.19) / 0.07) ** 2); c = c * (1 - 0.22 * rim)[..., None] + np.array([0.05, 0.045, 0.03]) * (rim * step(warm, 0.0, 1.0))[..., None]; c = np.clip(c * T(0.92, 1.08)[..., None], 0, 1)
    e = np.minimum((0.5 - np.abs(a)) / k, (0.5 - np.abs(b)) / m) * size; on = step(e, 0.0004, 0.0022); c = c * on[..., None] + np.array([0.13, 0.115, 0.105]) * (1 - on[..., None]); high = (np.floor(at_(big) / 0.5) * 0.00030 * step(e, 0.002, 0.012) + s[..., 0] * 0.0005 + g * 0.00013) * on + on * 0.0004
    save('tile_slate_rust', size, c, blur(high, 0.8), np.clip(on * (0.40 + 0.03 * g + 0.07 * (1 - s[..., 0])) + (1 - on) * 0.75, 0, 1), 'split slate tiles 30 x 60 cm, rust, brown and blue-gray, sealed; long side along v')


ALL = dict(tile_slate_rust=slate)
if __name__ == '__main__': [ALL[q]() for q in (sys.argv[1:] or ALL)]
