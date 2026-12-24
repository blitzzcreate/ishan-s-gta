# twin_tiles.py [name ...]      surfaces that only true copies need (rooms/x_*.py), made from numbers alone like those of tiles.py: into $ROOMLIB/mats/<name>/
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import numpy as np
from scipy import ndimage as nd
from tiles import noise, blur, step, grid, save


def streaks(n, sx, sy, seed):      # clouds that are longer one way than the other
    r = np.random.default_rng(seed).standard_normal((n, n)); fx, fy = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)); q = np.fft.ifft2(np.fft.fft2(r) * np.exp(-((fx * sx) ** 2 + (fy * sy) ** 2) * 6)).real; return (q - q.mean()) / q.std()


def slate(n=1024, size=2.44, k=8, m=4):      # large tiles of split slate, one foot by two, no two alike: gold, rust and plum beside charcoal and blue-gray, laid half over half, long side along v
    x, y = grid(n); r = np.random.default_rng(21); u = x * k; i = np.floor(u).astype(int) % k; v = y * m + (i % 2) * 0.5 + 0.07 * np.sin(i * 2.4); j = np.floor(v).astype(int) % m; a, b = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
    X, Y = np.meshgrid(np.arange(n), np.arange(n)); pull = lambda f, dx, dy: nd.map_coordinates(f, [Y + dy, X + dx], order=1, mode='grid-wrap'); T = lambda lo, hi: r.uniform(lo, hi, (m, k))[j, i]
    # each tile is a piece of its own out of the same stone, some of them turned round
    sx, sy, fx, fy = [r.integers(0, n, (m, k))[j, i] for _ in range(2)] + [r.choice([-1, 1], (m, k))[j, i] for _ in range(2)]; P, Q = (fx * X + sx) % n, (fy * Y + sy) % n; at_ = lambda f: f[Q, P]
    # the stone: a hill country bent by finer and finer clouds and cut into steps: each step is a layer that has split off, its edge sharp and ragged
    w = [(noise(n, s, q), noise(n, s, q + 1)) for s, q in ((34, 50), (12, 60), (4, 70))]; bend = lambda f, *K: pull(f, sum(p * d[0] for p, d in zip(K, w)), sum(p * d[1] for p, d in zip(K, w)))
    hill = bend(noise(n, 60, 3) + 0.42 * noise(n, 24, 4), 20, 7, 2.6); hill /= hill.std(); lv = hill / 0.62; layer = np.floor(lv); gy, gx = np.gradient(lv); far = (lv - layer) / np.maximum(np.hypot(gx, gy), 0.004)      # (far: how many dots from the edge of its layer)
    key = np.random.default_rng(5).uniform(-1, 1, 64)[(layer.astype(int) + 32) % 64]; warm = bend(noise(n, 85, 12), 26, 8, 2); hue = bend(noise(n, 46, 13), 22, 8, 3); g = 0.55 * noise(n, 1.2, 7) + 0.60 * noise(n, 2.6, 8) + 0.40 * noise(n, 6, 9)
    W, H, G, KY, F = at_(warm) * 0.85 + T(-0.95, 0.75), at_(hue) + T(-0.6, 0.6), at_(g), at_(key), at_(far)
    mix = lambda t, L: np.stack([np.interp(t, [q[0] for q in L], [q[1][c] for q in L]) for c in range(3)], -1)
    warmth = step(W + 0.42 * KY + 0.10 * G, -0.42, -0.02)[..., None]
    c0 = mix(H + 0.5 * KY, [(-1.6, (0.180, 0.193, 0.193)), (-0.4, (0.243, 0.262, 0.258)), (0.6, (0.318, 0.338, 0.325)), (1.8, (0.430, 0.440, 0.405))]); c1 = mix(H + 0.45 * KY + 0.16 * G, [(-1.8, (0.262, 0.216, 0.205)), (-0.7, (0.385, 0.297, 0.268)), (0.2, (0.478, 0.362, 0.287)), (1.0, (0.585, 0.455, 0.335)), (2.2, (0.700, 0.585, 0.445))])
    c = c0 * (1 - warmth) + c1 * warmth; c = c * (1 + 0.115 * G * (0.6 + 0.6 * warmth[..., 0]) + 0.10 * KY)[..., None]
    c = c * (1 - 0.22 * np.exp(-F / 1.5))[..., None] * (1 + 0.11 * np.exp(-((F - 4.5) / 2.2) ** 2))[..., None] * T(0.90, 1.10)[..., None]
    e = np.minimum((0.5 - np.abs(a)) / k, (0.5 - np.abs(b)) / m) * size; on = step(e, 0.0002, 0.0015); c = c * on[..., None] + np.array([0.15, 0.135, 0.125]) * (1 - on[..., None])
    high = (at_(layer) * 0.00034 * step(e, 0.002, 0.010) + G * 0.00012) * on + on * 0.0004; save('tile_slate_rust', size, c, blur(high, 0.8), np.clip(on * (0.27 + 0.03 * G - 0.04 * warmth[..., 0]) + (1 - on) * 0.75, 0, 1), 'split slate tiles 30 x 60 cm, rust, gold, plum and blue-gray, sealed; long side along v')


def slab(n=1024, size=2.4):      # the top of a slab sawn out of a big old maple: pale, its rings drawn out into long flames that run round knots and eyes, gray where the weather got in. Grain along v
    x, y = grid(n); warp = 0.030 * streaks(n, 60, 190, 31) + 0.013 * streaks(n, 24, 90, 32) + 0.0045 * streaks(n, 9, 30, 33); r = np.random.default_rng(8); eye = np.zeros((n, n))
    for _ in range(15):      # knots: the rings bend round them
        cx, cy, s, d = r.uniform(0, 1), r.uniform(0, 1), r.uniform(0.012, 0.045), r.choice([-1, 1]); dx, dy = (x - cx + 0.5) % 1 - 0.5, ((y - cy + 0.5) % 1 - 0.5) * 0.45; q = np.exp(-(dx ** 2 + dy ** 2) / (2 * s * s)); warp += d * q * s * 0.55; eye += np.exp(-(dx ** 2 + dy ** 2) / (2 * (s * 0.22) ** 2))
    u = x + warp; ring = 0.5 + 0.5 * np.sin(2 * np.pi * (u * 13 + 0.35 * np.sin(2 * np.pi * u * 3))); fine = 0.5 + 0.5 * np.sin(2 * np.pi * u * 61 + streaks(n, 6, 40, 34)); fib = streaks(n, 1.3, 26, 35); cloud = streaks(n, 70, 130, 36); gray = step(streaks(n, 16, 120, 37) + 0.5 * streaks(n, 5, 46, 38), 0.9, 2.3)
    c = np.array([0.880, 0.812, 0.722]) * (1 + 0.040 * cloud - 0.085 * ring ** 3 - 0.030 * fine + 0.022 * fib)[..., None]; c = c * (1 - 0.34 * gray)[..., None] + np.array([0.57, 0.55, 0.52]) * (0.34 * gray)[..., None]; e = np.clip(eye, 0, 1)[..., None]; c = c * (1 - 0.55 * e) + np.array([0.33, 0.24, 0.17]) * 0.55 * e
    pore = step(streaks(n, 1.0, 9, 39), 1.7, 2.6); c *= (1 - 0.16 * pore)[..., None]; save('wood_slab', size, np.clip(c, 0, 1), blur(-0.00022 * pore - 0.0001 * ring + 0.00005 * fib, 0.7), np.clip(0.36 + 0.05 * gray + 0.03 * fib + 0.12 * e[..., 0], 0, 1), 'a slab of maple, oiled: pale, flamed, with knots and gray streaks; grain along v')


def stained(n=1024, size=3.0):      # a concrete floor stained with acid and sealed long ago: brown in clouds, darker where the stain lay in pools with a sharp rim, worn paler where everybody walks, a few hair cracks. Near white, so that a room can dye it
    x, y = grid(n); X, Y = np.meshgrid(np.arange(n), np.arange(n)); pull = lambda f, dx, dy: nd.map_coordinates(f, [Y + dy, X + dx], order=1, mode='grid-wrap'); w = [(noise(n, s, q), noise(n, s, q + 1)) for s, q in ((40, 150), (13, 160), (4, 170))]; bend = lambda f, *K: pull(f, sum(p * d[0] for p, d in zip(K, w)), sum(p * d[1] for p, d in zip(K, w)))
    pool = bend(noise(n, 46, 101) + 0.8 * noise(n, 17, 102), 14, 8, 3); pool /= pool.std(); warm = bend(noise(n, 95, 103), 24, 8, 2); worn = noise(n, 120, 104) + 0.5 * noise(n, 30, 105); worn /= worn.std(); g = 0.5 * noise(n, 1.1, 106) + 0.6 * noise(n, 2.6, 107) + 0.5 * noise(n, 6, 108)
    dark = step(pool, 0.10, 0.75) * 0.6 + step(pool, 0.9, 1.3) * 0.4; rim = np.exp(-((pool - 0.42) / 0.10) ** 2); light = step(worn, 0.4, 1.8); scuff = step(bend(streaks(n, 9, 26, 112), 10, 5, 2) + 0.5 * noise(n, 8, 113), 1.3, 2.4)
    t = 0.78 - 0.15 * dark - 0.03 * rim + 0.09 * light + 0.12 * scuff + 0.040 * g + 0.03 * warm; crack = np.abs(bend(noise(n, 55, 109), 30, 12, 4)); crack = np.exp(-(crack / 0.012) ** 2) * step(noise(n, 60, 110), 0.5, 1.0); t = t * (1 - 0.45 * crack); fleck = step(noise(n, 1.6, 111), 2.5, 3.1); t = t + 0.10 * fleck
    c = np.clip(t, 0.2, 1)[..., None] * np.stack([1 + 0.012 * warm + 0.01 * dark, np.ones((n, n)) - 0.002 * warm - 0.015 * dark, 0.95 - 0.020 * warm - 0.05 * dark + 0.03 * light], -1); save('concrete_stained', size, np.clip(c, 0, 1), blur(-0.0004 * crack + 0.00006 * g, 0.7), np.clip(0.34 + 0.16 * light + 0.05 * g + 0.10 * crack - 0.05 * dark, 0.1, 1), 'an old concrete floor, stained in brown clouds and sealed')


def travertine(n=1024, size=2.0, k=4, m=2):      # travertine cut along its layers and laid in long slabs: fine stripes of cream, sand and honey that run along v, here and there a row of small filled pores, hair joints
    x, y = grid(n); r = np.random.default_rng(9); X, Y = np.meshgrid(np.arange(n), np.arange(n)); u = x * k; i = np.floor(u).astype(int) % k; v = y * m + (i % 2) * 0.5; j = np.floor(v).astype(int) % m; a, b = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5; T = lambda lo, hi: r.uniform(lo, hi, (m, k))[j, i]
    sx = r.integers(0, n, (m, k))[j, i]; sy = r.integers(0, n, (m, k))[j, i]; wave = noise(n, 90, 31) * 5 + noise(n, 34, 32) * 2; at_ = lambda f: nd.map_coordinates(f, [(Y + sy) % n, X + sx + wave], order=1, mode='grid-wrap')      # each slab its own piece of the same rock, its layers a little bent
    broad, fine, hair = at_(streaks(n, 14, 420, 33)), at_(streaks(n, 4.5, 260, 34)), at_(streaks(n, 1.5, 120, 35)); t = 0.55 * broad + 0.50 * fine + 0.28 * hair; pores = step(at_(streaks(n, 1.3, 9, 36)) + 0.9 * at_(streaks(n, 5, 300, 37)), 2.5, 3.1); g = noise(n, 1.4, 38)
    c = np.stack([np.interp(t, [-2.2, -0.9, 0.0, 0.9, 2.0], q) for q in ((0.760, 0.845, 0.892, 0.930, 0.958), (0.665, 0.770, 0.832, 0.888, 0.930), (0.525, 0.655, 0.742, 0.820, 0.880))], -1) * (1 + 0.012 * g)[..., None] * T(0.965, 1.03)[..., None]; c = c * (1 - 0.22 * pores)[..., None]
    e = np.minimum((0.5 - np.abs(a)) / k, (0.5 - np.abs(b)) / m) * size; on = step(e, 0.0004, 0.0016); c = c * on[..., None] + np.array([0.66, 0.60, 0.50]) * (1 - on[..., None]); save('travertine', size, np.clip(c, 0, 1), blur((-0.00012 * pores + 0.00002 * fine) * on + 0.0002 * on, 0.8), np.clip(on * (0.26 + 0.05 * pores + 0.02 * g) + (1 - on) * 0.7, 0, 1), 'travertine cut along its layers, honed, long slabs 50 x 100 cm, stripes along v')


ALL = dict(travertine=travertine, tile_slate_rust=slate, wood_slab=slab, concrete_stained=stained)
if __name__ == '__main__': [ALL[q]() for q in (sys.argv[1:] or ALL)]
