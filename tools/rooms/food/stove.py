# What the dishes are cooked with: noise, shapes, surfaces, falling noodles and grains, the way from millions of triangles down to a few thousand with pictures of their own, and a table to look at them on.
#
# A dish is a script (dishes/<name>.py) that builds it in full, grain by grain, in Blender. Then a light mesh is laid over it, and what the full one looks like is baked into three pictures: color (with the soft
# shade between things and the light that wanders about under the surface: the game has neither), normal, roughness. All stages of a dish (whole, half eaten, finished, the bite) share one set of pictures.
# Space as in the kit of the rooms: meters, z up, origin on the table in the middle of the plate, the eater sits at -y. In here lengths are mostly thought of in millimeters: MM.
import bpy, bmesh, math, os, json, sys, time, warnings
import numpy as np
from mathutils import Vector, Matrix
from pathlib import Path
warnings.filterwarnings('ignore', category=DeprecationWarning)

HERE = Path(__file__).resolve().parent
LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[3] / 'lib')
MM = 0.001; D2R = math.pi / 180; TAU = 2 * math.pi
THREADS = int(os.environ.get('BL_THREADS', 2)); T0 = time.time()
def say(*a): print('[%5.1f]' % (time.time() - T0), *a, flush=True)


def lin(c):      # '#rrggbb' or three numbers as on a screen -> linear
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


# ------------------------------------------------------------------------------------------------ numbers
def rng(seed): return np.random.default_rng(seed)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def smin(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return mix(b, a, h) - k * h * (1 - h)      # the smaller of two, rounded where they meet (k: over how much)
def smax(a, b, k): return -smin(-a, -b, k)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

_g = np.random.default_rng(77).normal(size=(1024, 3)).astype(np.float32); _g /= np.linalg.norm(_g, axis=1, keepdims=True)
def _hash(i, j, k, seed):
    h = (i.astype(np.uint32) * np.uint32(0x8da6b343) + j.astype(np.uint32) * np.uint32(0xd8163841) + k.astype(np.uint32) * np.uint32(0xcb1ab31f) + np.uint32((seed * 0x9e3779b1) & 0xffffffff))
    h ^= h >> np.uint32(15); h *= np.uint32(0x2c1b3c6d); h ^= h >> np.uint32(12); h *= np.uint32(0x297a2d39); h ^= h >> np.uint32(15); return h

def _chunks(f, p, n=120000):
    if len(p) <= n: return f(p)
    q = [f(p[i:i + n]) for i in range(0, len(p), n)]
    return tuple(np.concatenate(z) for z in zip(*q)) if isinstance(q[0], tuple) else np.concatenate(q)

def noise(p, size=1.0, seed=0):      # smooth noise, about -1..1; size: how big its lumps are, in the unit of p
    def f(p):
        q = p / size; i = np.floor(q); d = (q - i).astype(np.float32); i = i.astype(np.int64); u = d * d * d * (d * (d * 6 - 15) + 10); r = np.zeros(len(p), np.float32)
        for c in range(8):
            a, b, e = c & 1, c >> 1 & 1, c >> 2 & 1; g = _g[_hash(i[:, 0] + a, i[:, 1] + b, i[:, 2] + e, seed) & np.uint32(1023)]
            r += (g[:, 0] * (d[:, 0] - a) + g[:, 1] * (d[:, 1] - b) + g[:, 2] * (d[:, 2] - e)) * (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if e else 1 - u[:, 2])
        return r * 1.7
    return _chunks(f, np.asarray(p, np.float32))

def fbm(p, size=1.0, octaves=4, gain=0.5, seed=0, ridge=False):      # noise upon noise; ridge: with creases instead of round valleys
    r = 0; a = 1; s = 0
    for o in range(octaves):
        n = noise(p, size / 2 ** o, seed + o * 17); r = r + a * (1 - 2 * np.abs(n) if ridge else n); s += a; a *= gain
    return r / s

def cells(p, size=1.0, seed=0, jitter=1.0):      # distance to the nearest and to the second nearest of scattered points (in the unit of p), and a random number 0..1 of the nearest
    def f(p):
        q = p / size; i = np.floor(q).astype(np.int64); d = (q - i).astype(np.float32); a = np.full(len(p), 9, np.float32); b = a.copy(); w = np.zeros(len(p), np.float32)
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    h = _hash(i[:, 0] + x, i[:, 1] + y, i[:, 2] + z, seed); r0 = (h & np.uint32(1023)).astype(np.float32) / 1023; r1 = (h >> np.uint32(10) & np.uint32(1023)).astype(np.float32) / 1023; r2 = (h >> np.uint32(20) & np.uint32(1023)).astype(np.float32) / 1023
                    e = np.sqrt((x + 0.5 + (r0 - 0.5) * jitter - d[:, 0]) ** 2 + (y + 0.5 + (r1 - 0.5) * jitter - d[:, 1]) ** 2 + (z + 0.5 + (r2 - 0.5) * jitter - d[:, 2]) ** 2)
                    n = e < a; b = np.where(n, a, np.minimum(b, e)); w = np.where(n, (r0 * 7 + r1 * 3 + r2) % 1, w); a = np.where(n, e, a)
        return a * size, b * size, w
    return _chunks(f, np.asarray(p, np.float32), 60000)

def xyz(x, y, z=0.0): x, y, z = np.broadcast_arrays(x, y, z); return np.stack([x.ravel(), y.ravel(), z.ravel()], 1)

def turnmat(ax, a):      # rotation matrices for many axes and angles
    ax = unit(np.asarray(ax, float)); a = np.asarray(a, float); c, s = np.cos(a), np.sin(a); x, y, z = ax[..., 0], ax[..., 1], ax[..., 2]; t = 1 - c
    return np.stack([np.stack([t * x * x + c, t * x * y - s * z, t * x * z + s * y], -1), np.stack([t * x * y + s * z, t * y * y + c, t * y * z - s * x], -1), np.stack([t * x * z - s * y, t * y * z + s * x, t * z * z + c], -1)], -2)
def euler(rx, ry, rz): return turnmat([0, 0, 1], rz) @ turnmat([0, 1, 0], ry) @ turnmat([1, 0, 0], rx)      # x first, then y, then z


# ------------------------------------------------------------------------------------------------ shapes: a shape is (V, F): points n x 3 in meters, faces m x 4 (a triangle has its last corner twice)
def grid(nu, nv, cu=False, cv=False):      # faces of a sheet of nu x nv points (cu, cv: closed round)
    i, j = np.meshgrid(np.arange(nu if cu else nu - 1), np.arange(nv if cv else nv - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); a = i * nv + j; b = ((i + 1) % nu) * nv + j; c = ((i + 1) % nu) * nv + (j + 1) % nv; d = i * nv + (j + 1) % nv
    return np.stack([a, b, c, d], 1)

def ball(n=24):      # a round one of even squares: six faces of n x n
    t = np.tan(np.linspace(-1, 1, n + 1) * math.pi / 4); V, F = [], []; k = 0; u, v = np.meshgrid(t, t, indexing='ij'); o = np.ones_like(u)
    for q in ((o, u, v), (-o, v, u), (v, o, u), (u, -o, v), (u, v, o), (v, u, -o)): V.append(np.stack([w.ravel() for w in q], 1)); F.append(grid(n + 1, n + 1) + k); k += (n + 1) ** 2
    return weld(unit(np.concatenate(V)), np.concatenate(F))

def weld(V, F, eps=1e-6):
    q = np.round(V / eps).astype(np.int64); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); return V[first], inv.ravel()[F]

def lathe(prof, n=64, closed=False):      # turned round z: profile [[r, z], ...] from the middle of the underside outward and up (a point with r 0 closes it). closed: the profile is a ring
    P = np.asarray(prof, float); a = np.arange(n) / n * TAU; V = np.stack([P[:, None, 0] * np.cos(a), P[:, None, 0] * np.sin(a), np.repeat(P[:, None, 1], n, 1)], -1).reshape(-1, 3); m = len(P)
    f = grid(m, n, closed, True)[:, [0, 3, 2, 1]]; V, f = weld(V, f, 1e-7); return V, tidy(f)

def tidy(F):      # squares with a corner twice become triangles written our way (last corner twice); what has fewer corners goes
    a, b, c, d = F.T; F = np.where((a == b)[:, None], np.stack([b, c, d, d], 1), np.where((b == c)[:, None], np.stack([a, b, d, d], 1), np.where((a == d)[:, None], np.stack([a, b, c, c], 1), F))); a, b, c, d = F.T
    return F[(a != b) & (b != c) & (a != c) & (a != d)]

def rounded(w, h, R, n):      # points round a rectangle with round corners, evenly by angle of the way round, starting at the middle of the right side; the same place for every size
    R = min(R, w / 2 - 1e-6, h / 2 - 1e-6); t = np.arange(n) / n; k = n // 4; P = []
    for c, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        a = np.linspace(0, math.pi / 2, k, endpoint=False) + c * math.pi / 2; P.append(np.stack([sx * (w / 2 - R) + R * np.cos(a), sy * (h / 2 - R) + R * np.sin(a)], 1))
    return np.concatenate(P)

def arc(pts, res=6, closed=False):      # a smooth line through points (Catmull-Rom), res steps between two of them
    P = np.asarray(pts, float); n = len(P)
    if closed: Q = np.concatenate([P[-1:], P, P[:2]])
    else: Q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); n -= 1
    t = np.linspace(0, 1, res, endpoint=False)[:, None]; r = []
    for i in range(n): a, b, c, d = Q[i:i + 4]; r.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(r + ([] if closed else [P[-1:]]))

def even(P, step):      # the same line with points at even distances
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(2, int(round(d[-1] / step)) + 1); t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, P[:, k]) for k in range(P.shape[1])], 1)

def frames(P, up=(0, 0, 1), closed=False):      # along a line: which way it goes, and two directions across it that do not twist
    T = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0); T = unit(T); n = np.empty_like(P); u = np.asarray(up, float); u = u if abs(u @ T[0]) < 0.95 else np.array([1.0, 0, 0]); q = unit(u - T[0] * (u @ T[0])); n[0] = q
    for i in range(1, len(P)): q = q - T[i] * (q @ T[i]); q = q / max(1e-9, math.sqrt(q @ q)); n[i] = q
    if closed: e = math.atan2(np.cross(n[-1], n[0]) @ T[0], n[-1] @ n[0]); n = np.einsum('nij,nj->ni', turnmat(T, np.linspace(0, e, len(P))), n)
    return T, n, np.cross(T, n)

def tube(P, r, n=10, sect=None, up=(0, 0, 1), closed=False, cap=True, twist=None):      # a tube along the line P; r: a number, one per point, or points x n; sect: its cross-section [[a, b], ...] instead of a circle; twist: an angle per point
    P = np.asarray(P, float); T, N, B = frames(P, up, closed); m = len(P); r = np.asarray(r, float); r = r[:, None] if r.ndim == 1 else r if r.ndim == 2 else np.full((m, 1), float(r))
    if sect is None: a = np.arange(n) / n * TAU; S = np.stack([np.cos(a), np.sin(a)], 1)
    else: S = np.asarray(sect, float); n = len(S)
    if twist is not None: c, s = np.cos(twist)[:, None], np.sin(twist)[:, None]; N, B = N * c + B * s, B * c - N * s
    V = (P[:, None] + (N[:, None] * S[None, :, :1] + B[:, None] * S[None, :, 1:]) * r[..., None]).reshape(-1, 3); F = grid(m, n, closed, True)[:, ::-1]
    if cap and not closed: a, b = len(V), len(V) + 1; V = np.concatenate([V, P[:1], P[-1:]]); j = np.arange(n); k = (j + 1) % n; F = np.concatenate([F, np.stack([np.full(n, a), k, j, j], 1), np.stack([np.full(n, b), (m - 1) * n + j, (m - 1) * n + k, (m - 1) * n + k], 1)])
    return V, F

def merge(*S):      # several shapes into one; also gives which part each point is of
    V, F, I = [], [], []; k = 0
    for i, (v, f) in enumerate(S): V.append(v); F.append(np.asarray(f) + k); I.append(np.full(len(v), i)); k += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(I)

def many(shape, R, t, s=1.0):      # one shape many times over: turned by R (k x 3 x 3), moved by t (k x 3), sized by s (number, k, or k x 3). Gives (V, F) and which copy each point is of
    v, f = shape; t = np.asarray(t, float); k = len(t); s = np.asarray(s, float); s = np.broadcast_to(s[:, None] if s.ndim == 1 else s, (k, 3)); V = np.einsum('kij,kvj->kvi', R, v[None] * s[:, None]) + t[:, None]
    return V.reshape(-1, 3), (f[None] + (np.arange(k) * len(v))[:, None, None]).reshape(-1, f.shape[1]), np.repeat(np.arange(k), len(v))

def normals(V, F):      # of the points
    n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); return unit(np.stack([sum(np.bincount(F[:, i], n[:, k], len(V)) for i in range(4)) for k in range(3)], 1))

def swell(V, F, d): return V + normals(V, F) * (d[:, None] if np.ndim(d) else d)      # pushes the points out along their normals

def flow(V, F, x, n=1):      # evens out numbers (or points) over the mesh, n times
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); e = np.sort(e[e[:, 0] != e[:, 1]], 1); k = np.unique(e[:, 0] * len(V) + e[:, 1]); a, b = k // len(V), k % len(V); w = np.maximum(1, np.bincount(a, minlength=len(V)) + np.bincount(b, minlength=len(V))).astype(float)
    one = lambda y: (np.bincount(a, y[b], len(V)) + np.bincount(b, y[a], len(V))) / w
    for _ in range(n): x = np.stack([one(x[:, i]) for i in range(x.shape[1])], 1) if x.ndim == 2 else one(x)
    return x

def nets(D, org, h):      # the surface where the field D (nx x ny x nz, negative inside) is zero, as even squares (surface nets). org: where D[0,0,0] is, h: the distance of its points
    D = np.asarray(D, np.float32); S = D < 0; nx, ny, nz = D.shape; c = np.zeros((nx - 1, ny - 1, nz - 1), np.int8); C = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for i, j, k in C: c += S[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k]
    A = np.argwhere((c > 0) & (c < 8)); idx = np.full(c.shape, -1, np.int64); idx[tuple(A.T)] = np.arange(len(A)); P = np.zeros((len(A), 3)); W = np.zeros(len(A)); val = {q: D[A[:, 0] + q[0], A[:, 1] + q[1], A[:, 2] + q[2]] for q in C}
    for a in C:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; va, vb = val[a], val[tuple(b)]; m = (va < 0) != (vb < 0); q = np.tile(np.array(a, float), (len(A), 1)); q[:, ax] = np.where(m, va / np.where(m, va - vb, 1), 0); P += q * m[:, None]; W += m
    V = (A + P / W[:, None]) * h + np.asarray(org); F = []
    for ax in range(3):      # each edge of the raster that goes through the surface gives a square of the four cells round it
        u, v = [(1, 2), (2, 0), (0, 1)][ax]; s0 = S[tuple(slice(None, -1) if i == ax else slice(1, -1) for i in range(3))]; s1 = S[tuple(slice(1, None) if i == ax else slice(1, -1) for i in range(3))]; E = np.argwhere(s0 != s1); flip = s0[tuple(E.T)]; E[:, u] += 1; E[:, v] += 1
        def at(du, dv): q = E.copy(); q[:, u] -= du; q[:, v] -= dv; return idx[tuple(q.T)]
        f = np.stack([at(1, 1), at(0, 1), at(0, 0), at(1, 0)], 1); F.append(np.where(flip[:, None], f, f[:, ::-1]))
    return V, np.concatenate(F)

def space(lo, hi, h): lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1; return np.meshgrid(*[(lo[i] + np.arange(n[i]) * h).astype(np.float32) for i in range(3)], indexing='ij', copy=False), lo      # a raster to fill with a field: (X, Y, Z), org
def infield(f, X, Y, Z): return f(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)).reshape(X.shape)      # noise(...) and the like on a raster


# a floor of heights that things are laid on one after the other: noodles, leaves, sauce, melting cheese. x, y in [-half, half]
class Floor:
    def __init__(s, half, n, z=0.0): s.half, s.n = half, n; s.H = np.full((n, n), float(z)); s.h = 2 * half / (n - 1); s.x = np.linspace(-half, half, n); s.X, s.Y = np.meshgrid(s.x, s.x, indexing='ij')
    def at(s, x, y, H=None):
        H = s.H if H is None else H; u = np.clip((np.asarray(x) + s.half) / s.h, 0, s.n - 1.001); v = np.clip((np.asarray(y) + s.half) / s.h, 0, s.n - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
        return (H[i, j] * (1 - a) + H[i + 1, j] * a) * (1 - b) + (H[i, j + 1] * (1 - a) + H[i + 1, j + 1] * a) * b
    def blur(s, r, H=None):      # r in meters, about a gaussian
        H = s.H if H is None else H; k = max(1, int(round(r / s.h)))
        for _ in range(3): H = _box(_box(H, k, 0), k, 1)
        return H
    def lay(s, V):      # raises the floor to the points of a shape that has just been put down (its points must be denser than the raster)
        i = np.round((V[:, 0] + s.half) / s.h).astype(int); j = np.round((V[:, 1] + s.half) / s.h).astype(int); m = (i >= 0) & (j >= 0) & (i < s.n) & (j < s.n); np.maximum.at(s.H, (i[m], j[m]), V[m, 2])
    def under(s, x, y, r, m=8):      # the highest of the floor under a round foot of radius r
        q = s.at(x, y); a = np.arange(m) / m * TAU
        for k in (0.55, 0.95):
            for t in a: q = np.maximum(q, s.at(x + math.cos(t) * r * k, y + math.sin(t) * r * k) - r * (1 - math.sqrt(1 - k * k)))
        return q
    def sheet(s, H=None, keep=None, base=None):      # the floor itself as a shape; keep: a mask of the points that belong to it; base: a height the rim goes down to
        H = s.H if H is None else H; V = np.stack([s.X.ravel(), s.Y.ravel(), H.ravel()], 1); F = grid(s.n, s.n)
        if keep is not None: V, F = part(V, F, keep.ravel())
        return skirt(V, F, base) if base is not None else (V, F)

def part(V, F, k, more=None):      # only the faces all of whose points are in the mask k
    F = F[k[F].all(1)]; u = np.unique(F); m = np.full(len(V), -1); m[u] = np.arange(len(u)); return (V[u], m[F]) if more is None else (V[u], m[F], u)

def _box(H, k, ax):
    H = np.moveaxis(H, ax, 0); P = np.concatenate([np.repeat(H[:1], k + 1, 0), H, np.repeat(H[-1:], k, 0)]); c = np.cumsum(P, 0, dtype=np.float64); return np.moveaxis((c[2 * k + 1:] - c[:-2 * k - 1]) / (2 * k + 1), 0, ax)

def rimof(V, F): e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); e = e[e[:, 0] != e[:, 1]]; return e[~np.isin(e[:, 0] * len(V) + e[:, 1], e[:, 1] * len(V) + e[:, 0])]      # the open edges of a sheet

def skirt(V, F, base):      # closes an open sheet downward to the height base
    rim = rimof(V, F); u = np.unique(rim); m = np.full(len(V), -1); m[u] = len(V) + np.arange(len(u)); W = V[u].copy(); W[:, 2] = base; return np.concatenate([V, W]), np.concatenate([F, np.stack([rim[:, 1], rim[:, 0], m[rim[:, 0]], m[rim[:, 1]]], 1)])

def thick(V, F, d):      # gives a sheet a thickness d (a number or one per point): the sheet stays where it is, its other side lies below it
    n = normals(V, F); W = V - n * (d[:, None] if np.ndim(d) else d); rim = rimof(V, F); k = len(V); return np.concatenate([V, W]), np.concatenate([F, np.where((F[:, 2] == F[:, 3])[:, None], F[:, [2, 1, 0, 0]], F[:, ::-1]) + k, np.stack([rim[:, 1], rim[:, 0], rim[:, 0] + k, rim[:, 1] + k], 1)])

def drape(floor, P, r, stiff=6, lift=0.0):      # lays a rope of radius r along the line P (x, y counts) on the floor: it rests on what is highest under it and bridges the gaps, as stiff as it is. Gives the line with its height
    z = floor.under(P[:, 0], P[:, 1], r) + r * 0.94 + lift; q = z.copy()
    for _ in range(stiff * 4): m = q.copy(); m[1:-1] = 0.5 * (q[:-2] + q[2:]) - r * 0.02; q = np.maximum(z, m)
    for _ in range(3): q[1:-1] = 0.25 * q[:-2] + 0.5 * q[1:-1] + 0.25 * q[2:]
    return np.stack([P[:, 0], P[:, 1], np.maximum(q, z - r * 0.25)], 1)


# ------------------------------------------------------------------------------------------------ what it is made of: a surface is written down as a sum: s = Surf('crust'); n = s.noise(3); s.out(color=s.ramp(n, ...), rough=0.4 + n * 0.1, bump=n * 0.2)
# Each sum exists twice: as nodes of Blender, for photographs, and as plain arithmetic on many points at once, for the baking (oven.py), which so needs no renderer
SURF = {}      # name of the surface in Blender -> Surf
class Q:      # a number, a color or a place that comes out of a node; f(c) works it out for the points in c
    def __init__(q, s, o, kind='f', f=None): q.s, q.o, q.kind, q.f = s, o, kind, f
    def at(q, c):
        k = id(q)
        if k not in c.memo: c.memo[k] = q.f(c)
        return c.memo[k]
    def _m(a, op, b=None, c=None, clamp=False): return a.s.math(op, a, b, c, clamp)
    def __add__(a, b): return a._m('ADD', b)
    __radd__ = __add__
    def __sub__(a, b): return a._m('SUBTRACT', b)
    def __rsub__(a, b): return a.s.math('SUBTRACT', b, a)
    def __mul__(a, b): return a._m('MULTIPLY', b)
    __rmul__ = __mul__
    def __truediv__(a, b): return a._m('DIVIDE', b)
    def __rtruediv__(a, b): return a.s.math('DIVIDE', b, a)
    def __pow__(a, b): return a._m('POWER', b)
    def __neg__(a): return a._m('MULTIPLY', -1.0)
    def abs(a): return a._m('ABSOLUTE')
    def min(a, b): return a._m('MINIMUM', b)
    def max(a, b): return a._m('MAXIMUM', b)
    def sin(a): return a._m('SINE')
    def clip(a): return a._m('ADD', 0.0, clamp=True)
    def step(a, lo, hi, to0=0.0, to1=1.0):      # 0 below lo, 1 above hi, smooth between (hi < lo: the other way round)
        if hi < lo: lo, hi, to0, to1 = hi, lo, to1, to0
        n = a.s.N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [a.s.put(n.inputs[i], v) for i, v in enumerate((a, lo, hi, to0, to1))]; return Q(a.s, n.outputs[0], 'f', lambda c: to0 + (to1 - to0) * smooth(lo, hi, a.at(c)))

def val(x, c):      # a number, a color as text or numbers, or a sum
    return x.at(c) if isinstance(x, Q) else np.array(lin(x), np.float32) if isinstance(x, str) else np.array(x, np.float32) if isinstance(x, (tuple, list)) else x
def rgb(x, n): x = np.asarray(x, np.float32); return np.broadcast_to(x[None], (n, 3)) if x.ndim == 1 and x.shape == (3,) and n != 3 else np.repeat(x[:, None], 3, 1) if x.ndim == 1 else np.full((n, 3), x) if x.ndim == 0 else x

class Points:      # where a surface is asked for: p: places in mm on the thing itself (n x 3), attr: name -> numbers there, nor, w: normals and places in space; fine: the smallest form that can still be shown, mm
    def __init__(c, p, attr, nor=None, w=None, fine=0.25): c.p, c.attr, c.nor, c.w, c.fine, c.memo, c.n = np.asarray(p, np.float32), attr, nor, w, fine, {}, len(p)

OPS = dict(ADD=lambda a, b: a + b, SUBTRACT=lambda a, b: a - b, MULTIPLY=lambda a, b: a * b, DIVIDE=lambda a, b: a / np.where(np.abs(b) < 1e-9, 1e-9, b), POWER=lambda a, b: np.maximum(a, 0) ** b, ABSOLUTE=lambda a: np.abs(a), FLOOR=np.floor, FRACT=lambda a: a - np.floor(a), MINIMUM=np.minimum, MAXIMUM=np.maximum, SINE=np.sin, EXPONENT=lambda a: np.exp(np.minimum(a, 50)), MULTIPLY_ADD=lambda a, b, c: a * b + c)
def cloudy(p, size, detail, rough, seed, fine):      # as Blender's noise: 0..1, 0.5 in the middle
    r = 0; a = 1.0; s = 0.0
    for o in range(int(detail) + 1):
        k = size / 2 ** o
        if o and k < fine: break
        r = r + a * noise(p + (seed * 17.31 + o * 5.17) * size, k, 100 + seed * 13 + o) * 0.83; s += a; a *= rough
    return 0.5 + 0.5 * r / s

def cells_soft(p, size, seed, k=9.0):      # distances that run into each other
    q = np.asarray(p, np.float32) / size; i = np.floor(q).astype(np.int64); d = (q - i).astype(np.float32); t = np.zeros(len(q), np.float32)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                h = _hash(i[:, 0] + x, i[:, 1] + y, i[:, 2] + z, seed); m = np.uint32(1023); r = [(h >> np.uint32(10 * j) & m).astype(np.float32) / 1023 for j in range(3)]; t += np.exp(-k * np.sqrt((x + r[0] - d[:, 0]) ** 2 + (y + r[1] - d[:, 1]) ** 2 + (z + r[2] - d[:, 2]) ** 2))
    return np.maximum(0, -np.log(t + 1e-12) / k + 0.08)

class Surf:
    def __init__(s, name): m = bpy.data.materials.new(name); m.use_nodes = True; s.m = m; s.N, s.L = m.node_tree.nodes, m.node_tree.links; s.b = s.N['Principled BSDF']; s._p = None; s._g = None; SURF[m.name] = s; s.rec = {}
    def put(s, inp, v):
        if isinstance(v, Q): s.L.new(v.o, inp)
        elif isinstance(v, str): inp.default_value = (*lin(v), 1)
        elif isinstance(v, (tuple, list)) and inp.type == 'RGBA' and len(v) == 3: inp.default_value = (*v, 1)
        else: inp.default_value = v
    def math(s, op, a, b=None, c=None, clamp=False):
        n = s.N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp; A = [v for v in (a, b, c) if v is not None]; [s.put(n.inputs[i], v) for i, v in enumerate(A)]
        def f(q): x = [val(v, q) for v in A]; r = OPS[op](*x); return np.clip(r, 0, 1) if clamp else r
        return Q(s, n.outputs[0], 'f', f)
    @property
    def geo(s):
        if not s._g: s._g = s.N.new('ShaderNodeNewGeometry')
        return s._g
    @property
    def p(s):      # where: in millimeters, on the thing itself
        if not s._p: t = s.N.new('ShaderNodeTexCoord'); q = s.N.new('ShaderNodeVectorMath'); q.operation = 'SCALE'; q.inputs['Scale'].default_value = 1000; s.L.new(t.outputs['Object'], q.inputs[0]); s._p = Q(s, q.outputs[0], 'v', lambda c: c.p)
        return s._p
    def scaled(s, x, y, z, p=None): p = p or s.p; n = s.N.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; s.put(n.inputs[0], p); n.inputs[1].default_value = (x, y, z); return Q(s, n.outputs[0], 'v', lambda c: p.at(c) * np.array([x, y, z], np.float32))
    def warp(s, by, size, p=None, detail=2):      # the place, pushed about by noise
        p = p or s.p; n = s.N.new('ShaderNodeTexNoise'); s.put(n.inputs['Vector'], p); n.inputs['Scale'].default_value = 1 / size; n.inputs['Detail'].default_value = detail; a = s.N.new('ShaderNodeVectorMath'); a.operation = 'SUBTRACT'; s.L.new(n.outputs['Color'], a.inputs[0]); a.inputs[1].default_value = (0.5, 0.5, 0.5)
        b = s.N.new('ShaderNodeVectorMath'); b.operation = 'MULTIPLY_ADD'; s.L.new(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = (by * 2,) * 3; s.put(b.inputs[2], p); return Q(s, b.outputs[0], 'v', lambda c: p.at(c) + by * 2 * np.stack([cloudy(p.at(c), size, detail, 0.5, 41 + k, c.fine) - 0.5 for k in range(3)], 1).astype(np.float32))
    def xyz(s, p=None): p = p or s.p; n = s.N.new('ShaderNodeSeparateXYZ'); s.put(n.inputs[0], p); return [Q(s, o, 'f', lambda c, i=i: p.at(c)[:, i]) for i, o in enumerate(n.outputs)]
    def vec(s, x, y, z): n = s.N.new('ShaderNodeCombineXYZ'); [s.put(i, v) for i, v in zip(n.inputs, (x, y, z))]; return Q(s, n.outputs[0], 'v', lambda c: np.stack([np.broadcast_to(np.asarray(val(v, c), np.float32), (c.n,)) for v in (x, y, z)], 1))
    def noise(s, size, detail=4, rough=0.5, p=None, seed=0, dist=0.0, kind='FBM'):      # 0..1, its lumps so many millimeters big
        p = p or s.p; n = s.N.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.noise_type = kind; s.put(n.inputs['Vector'], p); n.inputs['W'].default_value = seed * 7.3 + 1.7; n.inputs['Scale'].default_value = 1 / size; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist
        def f(c): q = p.at(c); q = q + dist * size * np.stack([noise(q, size, 61 + seed + k) for k in range(3)], 1) if dist else q; return cloudy(q, size, detail, rough, seed, c.fine)
        return Q(s, n.outputs[0], 'f', f)
    def cells(s, size, feature='F1', p=None, rnd=1.0, seed=0, out='Distance'):      # out: 'Distance' (in cells), 'Color' (a random color of each cell). feature: F1, SMOOTH_F1, DISTANCE_TO_EDGE
        p = p or s.p; n = s.N.new('ShaderNodeTexVoronoi'); n.voronoi_dimensions = '4D' if seed else '3D'; n.feature = feature; s.put(n.inputs['Vector'], p); n.inputs['Scale'].default_value = 1 / size; n.inputs['Randomness'].default_value = rnd
        if seed: n.inputs['W'].default_value = seed * 3.1
        def f(c):
            if feature == 'SMOOTH_F1': return cells_soft(p.at(c), size, seed + 5)
            a, b, w = cells(p.at(c), size, seed + 5, rnd); return np.stack([w, w * 7.13 % 1, w * 13.7 % 1], 1) if out == 'Color' else (b - a) / size * 0.5 if feature == 'DISTANCE_TO_EDGE' else a / size
        return Q(s, n.outputs[out], 'c' if out == 'Color' else 'f', f)
    def attr(s, name, kind='f'): n = s.N.new('ShaderNodeAttribute'); n.attribute_name = name; return Q(s, n.outputs['Fac' if kind == 'f' else 'Color' if kind == 'c' else 'Vector'], kind, lambda c: c.attr.get(name, np.zeros(c.n, np.float32) if kind == 'f' else np.zeros((c.n, 3), np.float32)))
    def up(s): n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(s.geo.outputs['Normal'], n.inputs[0]); return Q(s, n.outputs[2], 'f', lambda c: c.nor[:, 2])      # 1 where the surface looks up
    def world(s): n = s.N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; n.inputs['Scale'].default_value = 1000; s.L.new(s.geo.outputs['Position'], n.inputs[0]); return Q(s, n.outputs[0], 'v', lambda c: c.w)
    def image(s, img, uv='uv', data=False): n = s.N.new('ShaderNodeTexImage'); n.image = img; n.extension = 'EXTEND'; img.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; u = s.N.new('ShaderNodeUVMap'); u.uv_map = uv; s.L.new(u.outputs[0], n.inputs[0]); return Q(s, n.outputs[0], 'c')
    def ramp(s, f, *stops, mode='LINEAR'):      # ramp(f, (0, '#...'), (0.4, '#...'), ...): a color for each number
        n = s.N.new('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = mode; s.put(n.inputs[0], f); stops = sorted(stops, key=lambda q: q[0])
        while len(r.elements) < len(stops): r.elements.new(0.5)
        for i, (x, c) in enumerate(stops): r.elements[i].position = x if i == 0 else max(x, r.elements[i - 1].position)
        for e, (x, c) in zip(r.elements, stops): e.color = (*lin(c), 1)
        X = [x for x, _ in stops]; C = np.array([lin(c) for _, c in stops]); return Q(s, n.outputs[0], 'c', lambda c: np.stack([np.interp(val(f, c), X, C[:, k]) for k in range(3)], 1).astype(np.float32))
    def mix(s, a, b, f, mode='MIX'):
        n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True; s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b)
        def g(c): A, B, t = rgb(val(a, c), c.n), rgb(val(b, c), c.n), np.clip(np.broadcast_to(np.asarray(val(f, c), np.float32), (c.n,)), 0, 1)[:, None]; return A * (1 - t) + (A * B if mode == 'MULTIPLY' else A + B if mode == 'ADD' else 1 - (1 - A) * (1 - B) if mode == 'SCREEN' else B) * t
        return Q(s, n.outputs[2], 'c', g)
    def mix_f(s, a, b, f): return s.math('MULTIPLY_ADD', s.math('SUBTRACT', b, a), f, a)      # between two numbers
    def tone(s, c, hue=0.5, sat=1.0, val_=1.0):
        n = s.N.new('ShaderNodeHueSaturation'); [s.put(n.inputs[k], v) for k, v in (('Hue', hue), ('Saturation', sat), ('Value', val_), ('Color', c))]
        def g(q): C = rgb(val(c, q), q.n); m = C.max(1, keepdims=True); k = lambda x: np.asarray(val(x, q), np.float32).reshape(-1, 1); return np.maximum(0, m - (m - C) * k(sat)) * k(val_)
        return Q(s, n.outputs[0], 'c', g)
    # color, rough 0..1, bump: how high the small forms are, in millimeters; sss: how much light goes in (0..1), depth: how far, in mm, tint: how much farther red goes than blue; coat: a wet film; clear: how much one sees through
    def out(s, color='#808080', rough=0.5, bump=None, sss=0.0, depth=2.0, tint=(1.0, 0.6, 0.35), coat=0.0, coat_rough=0.08, spec=0.5, metal=0.0, clear=0.0, ior=1.45, sheen=0.0, glow=None):
        s.rec = dict(color=color, rough=rough, bump=bump, sss=sss, depth=depth, tint=tint, coat=coat, coat_rough=coat_rough, metal=metal)
        b = s.b.inputs; s.put(b['Base Color'], color); s.put(b['Roughness'], rough); s.put(b['Subsurface Weight'], sss); b['Subsurface Radius'].default_value = tint; b['Subsurface Scale'].default_value = depth * MM; s.put(b['Coat Weight'], coat); s.put(b['Coat Roughness'], coat_rough); s.put(b['Specular IOR Level'], spec); s.put(b['Metallic'], metal); s.put(b['Transmission Weight'], clear); b['IOR'].default_value = ior; s.put(b['Sheen Weight'], sheen)
        if bump is not None: n = s.N.new('ShaderNodeBump'); n.inputs['Distance'].default_value = MM; n.inputs['Strength'].default_value = 1; s.put(n.inputs['Height'], bump); s.L.new(n.outputs[0], b['Normal']); s.L.new(n.outputs[0], b['Coat Normal'])
        if glow is not None: s.put(b['Emission Color'], glow); b['Emission Strength'].default_value = 1
        return s.m
    def look(s, c):      # what it is like at the points c: color (linear), roughness, height of the small forms in mm, how wet
        k = s.rec; a = lambda x, d=0.0: np.broadcast_to(np.asarray(d if x is None else val(x, c), np.float32), (c.n,)); w = np.clip(a(k['coat']), 0, 1) * 0.75; return rgb(val(k['color'], c), c.n).astype(np.float32), np.clip(a(k['rough']), 0.02, 1) * (1 - w) + a(k['coat_rough']) * w, a(k['bump']), np.clip(a(k['sss']), 0, 1)
