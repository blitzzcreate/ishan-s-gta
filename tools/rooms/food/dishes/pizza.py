# Pizza, cut in six: a blistered rim, tomato, pools of mozzarella with brown spots, basil; the other one with cheese all over and pepperoni that curls up into cups.
from larder import *; from wares import *

RAD = 0.150      # to the outside of the rim

class Pie:      # the whole of it as fields, so that a slice, a bite and a gnawed rim can be cut out of the same pizza
    def __init__(p, seed=5, z0=0.0052, cheese=None, over=0.0):      # over: how much cheese lies between the pools
        p.r = r = rng(seed); p.z0 = z0; p.seed = seed; n = 640; p.f = f = Floor(0.162, n, 0); X, Y = f.X, f.Y; q = np.hypot(X, Y); a = np.arctan2(Y, X); flat = np.stack([X.ravel(), Y.ravel(), X.ravel() * 0], 1); N = lambda s, sd, o=3: fbm(flat, s * MM, o, seed=sd).reshape(X.shape); ring_ = lambda k, sd: noise(xyz(np.cos(a) * k, np.sin(a) * k, 0), 1, sd).reshape(X.shape)
        p.out = lambda x, y: RAD * (1 + 0.022 * noise(xyz(np.cos(np.arctan2(y, x)) * 1.7, np.sin(np.arctan2(y, x)) * 1.7, 0), 1, seed).reshape(np.shape(x)) + 0.012 * noise(xyz(np.cos(np.arctan2(y, x)) * 5, np.sin(np.arctan2(y, x)) * 5, 0), 1, seed + 1).reshape(np.shape(x)))
        ro = p.out(X, Y); inn = ro - 0.0215 * (1 + 0.30 * ring_(3.1, 4) + 0.12 * ring_(9, 5)); p.inn = inn; base = z0 + (2.6 + 0.5 * N(24, 6)) * MM
        # tomato: to the rim, thin, crushed; it dries at the edge
        sm = smooth(inn + 0.002, inn - 0.006, q); lum = 1.0 * smooth(0.1, 0.7, N(5.5, 11)) + 0.7 * N(2.2, 12); p.sauce = base + sm * (0.9 + 0.7 * lum) * MM; p.insauce = sm
        # mozzarella: torn pieces that ran
        C = cheese or [(-0.052, 0.062, 27), (0.030, 0.080, 25), (0.080, 0.036, 23), (0.006, 0.030, 24), (-0.080, 0.004, 24), (-0.036, -0.036, 27), (0.046, -0.018, 26), (0.014, -0.080, 26), (0.086, -0.056, 18), (-0.082, -0.060, 21), (-0.014, 0.104, 15), (-0.100, 0.046, 14), (-0.046, -0.100, 16), (0.070, 0.088, 13), (-0.018, 0.000, 12), (0.112, -0.010, 11), (0.056, -0.098, 12)]; fld = np.zeros(X.shape); wx, wy = X + 6 * MM * N(28, 14), Y + 6 * MM * N(28, 15)
        for i, (x, y, R) in enumerate(C): e = r.uniform(0.82, 1.22); h = r.uniform(0, 3.1); u, v = (wx - x) * math.cos(h) + (wy - y) * math.sin(h), -(wx - x) * math.sin(h) + (wy - y) * math.cos(h); fld += np.exp(-((u / (R * MM * e)) ** 2 + (v / (R * MM / e)) ** 2) * 1.25)
        fld += over * smooth(inn + 0.001, inn - 0.010, q); web = fld - 0.40 + 0.16 * N(13, 21) + 0.07 * N(4.5, 22); p.cheese = np.clip(web * 2.2, -1, 1.5); thick_ = np.where(web > 0, 3.4 * smooth(0, 0.55, web) ** 0.6, web * 2.0) * MM
        bl = np.zeros(X.shape); spots = np.zeros(X.shape)      # bubbles in the cheese, brown on top
        for i in range(230):
            x, y = r.uniform(-0.125, 0.125, 2); R = (1.4 + 6.0 * r.random() ** 2) * MM
            if np.hypot(x, y) < 0.122 and f.at(x, y, p.cheese) > 0.35: d = np.hypot(X - x, Y - y) / R; k = np.clip(1 - d * d, 0, 1); bl = np.maximum(bl, k ** 0.6 * R * 0.30); spots = np.maximum(spots, k * r.uniform(0.25, 1.15))
        p.top = np.maximum(p.sauce, p.sauce * 0.4 + f.blur(2.5 * MM, p.sauce) * 0.6 + thick_ + np.where(web > 0.1, bl, 0) + np.where(web > 0, 0.22 * N(2.4, 25) * MM, 0)); p.spots = np.where(web > 0.03, spots + 0.55 * smooth(0.15, 0.6, N(17, 26)) * smooth(0.12, 0.5, web), 0); p.isch = smooth(-0.03, 0.20, web); p.base = base
        k = r.uniform(size=(64, 5)); p.bub = [(t * TAU, (0.35 + 0.65 * u), 3.0 + 12.5 * v ** 2.6, w, z) for t, u, v, w, z in k]      # blisters of the rim: where round, where across, how big, how high, how dark

    def crust(p, X, Y, Z):      # below 0 inside the dough
        q = np.hypot(X, Y); a = np.arctan2(Y, X); ro = p.out(X, Y); P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); h = 0.0086 * (1 + 0.36 * noise(xyz(np.cos(a) * 2.3, np.sin(a) * 2.3, 0), 1, 41).reshape(X.shape) + 0.10 * noise(xyz(np.cos(a) * 8, np.sin(a) * 8, 0), 1, 42).reshape(X.shape)); w = 0.0118
        d = np.sqrt(((q - (ro - w)) / w) ** 2 + ((Z - p.z0 - h) / h) ** 2); D = (d - 1) * h
        for t, u, R, up, _ in p.bub: R = R * MM; c = ro - w + math.cos(u * math.pi) * w * 0.75; D = smin(D, np.sqrt((X - np.cos(t) * c) ** 2 + (Y - np.sin(t) * c) ** 2 + ((Z - p.z0 - h - math.sin(u * math.pi) * h * 0.55 * (0.4 + up)) * 1.15) ** 2) - R * 0.92, 2.2 * MM)
        D = smin(D, np.maximum(np.maximum(Z - p.f.at(X, Y, p.sauce) + 0.5 * MM, p.z0 - Z), q - ro + w), 3.0 * MM); D = smax(D, p.z0 - Z, 1.0 * MM); return D + (0.5 * fbm(P, 9 * MM, 3, seed=43) + 0.12 * noise(P, 1.6 * MM, 44)).reshape(X.shape) * MM

    def char(p, V, N):      # how brown the crust is: 0 pale, 0.5 golden, 1 black
        q = np.hypot(V[:, 0], V[:, 1]); a = np.arctan2(V[:, 1], V[:, 0]); hi = smooth(0.004, 0.018, V[:, 2] - p.z0); c = 0.17 + 0.27 * hi * np.clip(N[:, 2] + 0.45, 0, 1) + 0.24 * fbm(V, 17 * MM, 3, seed=51) + 0.10 * noise(V, 4 * MM, 52)
        for t, u, R, up, k in p.bub:
            if k > 0.30: R = R * MM; ro = RAD - 0.0118 + math.cos(u * math.pi) * 0.009; d = np.sqrt((V[:, 0] - math.cos(t) * ro) ** 2 + (V[:, 1] - math.sin(t) * ro) ** 2 + (V[:, 2] - p.z0 - 0.009 - math.sin(u * math.pi) * 0.012 * (0.4 + up)) ** 2) / (R * 0.95 * (1 + 0.45 * noise(V, 3.5 * MM, 53))); c = c + 0.62 * k * smooth(1.05, 0.25, d)
        s = fbm(V, 6.5 * MM, 3, seed=54); f1, _, rn = cells(V, 11 * MM, 55); lp = smooth(1.0, 0.55, f1 / (0.6 * MM + 3.4 * MM * rn ** 2) + 0.35 * noise(V, 2.5 * MM, 56)) * (rn > 0.35); return np.clip(c + (0.5 * smooth(0.42, 0.72, s) + 0.55 * lp) * smooth(0.25, 0.8, hi), 0, 1)

def surfaces():
    s = Surf('crust'); c = s.attr('char'); n = s.noise(2.2, 4); k = c + (n - 0.5) * 0.14; col = s.ramp(k, (0.10, '#efd6a6'), (0.30, '#dfb06c'), (0.46, '#c5843c'), (0.62, '#8f5222'), (0.78, '#472611'), (0.95, '#1d120b')); fl = s.noise(3.4, 5, 0.7, seed=4).step(0.56, 0.72) * k.step(0.55, 0.3) * 0.55; ins = s.attr('ins'); cr = s.mix(s.mix(col, '#f4ead6', fl), s.ramp(s.noise(3, 3, seed=9), (0.35, '#e8d3a4'), (0.65, '#f6e8c8')), ins); red = s.attr('red'); cr = s.mix(cr, '#b8451a', red * 0.75)
    A = s.out(cr, 0.55 + n * 0.2 - red * 0.2, bump=s.noise(0.9, 3) * 0.16 + n * 0.12, sss=0.35, depth=1.2, tint=(1, 0.65, 0.35))
    s = Surf('topping'); ch, sp, dry = s.attr('ch'), s.attr('sp'), s.attr('dry'); a, b = s.noise(6, 5, 0.6), s.noise(1.3, 3, seed=3); red = s.ramp(a * 0.65 + b * 0.35, (0.32, '#8a1a08'), (0.5, '#b93010'), (0.68, '#d2541c')); red = s.mix(red, '#7a2009', dry * 0.7); red = s.mix(red, '#d97a2a', s.noise(10, 3, seed=7).step(0.55, 0.7) * 0.55)
    w = s.mix(s.ramp(s.noise(7, 4, seed=5), (0.3, '#f0dfb4'), (0.55, '#f7ecce'), (0.75, '#fbf4e0')), '#e8b46a', s.noise(9, 3, seed=8).step(0.55, 0.75) * 0.45); w = s.mix(w, s.ramp((sp + (s.noise(1.6, 3, seed=6) - 0.5) * 0.35), (0.25, '#e2a853'), (0.55, '#b9702b'), (0.85, '#7a3f17'), (1.0, '#4a2410')), (sp + (s.noise(2.2, 3, seed=11) - 0.5) * 0.3).step(0.16, 0.5)); thin_ = ch.step(0.75, 0.2) ; w = s.mix(w, '#e39a55', thin_ * 0.55)
    B = s.out(s.mix(red, w, ch.step(0.25, 0.6)), s.mix_f(0.30 + b * 0.14, 0.24 + s.noise(4, 3, seed=12) * 0.16, ch), bump=s.mix_f(a * 0.8 + b * 0.35, s.noise(2.8, 3, seed=13) * 0.18, ch), sss=0.45, depth=2.2, tint=(1, 0.62, 0.34), coat=0.55, coat_rough=0.14); return A, B

def coins():      # a slice of pepperoni out of a hot oven: its rim up and nearly black, fat standing in the hollow. -> [(V, F, dict), light], ...
    R = []
    for i, (rad, up) in enumerate([(17.5, 5.2), (16.5, 6.6), (18.0, 4.2)]):
        V, F, q, a = disc(rad * MM, 110, 0.03, 5 + i); P = V / MM; e = up * smooth(0.55, 1.0, q) ** 1.4 * (0.75 + 0.45 * noise(xyz(np.cos(a) * 1.6 + i * 5, np.sin(a) * 1.6, 0), 1, 7 + i)); n = fbm(P + i * 60, 3.4, 4, seed=8 + i); V[:, :2] *= (1 - 0.10 * smooth(0.6, 1, q))[:, None]; pool = smooth(0.62, 0.40, q + 0.10 * noise(P, 8, 9 + i)); V[:, 2] = (np.maximum(e + 0.35 * n * (1 - pool), 0.9 * pool) + 1.0) * MM; b = np.arange(12) / 12 * TAU; lo = lathe(np.array([[0, 1.7], [rad * 0.55, 1.6], [rad * 0.80, 2.4], [rad * 0.91, up * 0.95 + 1.0], [rad * 0.94, up * 0.6], [rad * 0.88, 0.0]])[::-1] * MM, 12); R.append(((*thick(V, F, 1.3 * MM), dict(q=np.concatenate([q, np.ones(len(q)) * 0.97]), pool=np.concatenate([pool, 0 * pool]))), lo))
    return R
def cured(name='pepperoni'):
    s = Surf(name); q, p = s.attr('q'), s.attr('pool'); n, m = s.noise(3.2, 5, 0.65), s.noise(1.0, 3, seed=2); k = s.cells(2.6, p=s.warp(0.8, 3), seed=4); c = s.mix(s.ramp(n, (0.3, '#8e1f0c'), (0.5, '#b23314'), (0.7, '#c94c22')), '#e39a62', k.step(0.26, 0.14) * 0.7); c = s.mix(c, '#3a0e06', (q + (n - 0.5) * 0.35).step(0.74, 1.0) * 0.92); c = s.mix(c, '#d2681e', p * 0.45); return s.out(c, s.mix_f(0.26 + m * 0.12, 0.05, p), bump=(n * 0.35 + m * 0.2) * (1 - p), sss=0.35, depth=1.4, tint=(1, 0.45, 0.25), coat=0.5, coat_rough=0.07)

def pepperoni(): return make('pepperoni')

def make(name='pizza'):
    more = name == 'pepperoni'; D = Dish(name, 1024, 5); r = D.r; P = Vessel(D, 'pizza', '#efece4', weight={'': 0.08, '_b': 0.16, '_c': 0.22}); p = Pie(9 if more else 5, P.z(0), over=0.62 * more); A, B = surfaces(); f = p.f; turn0 = 12 * D2R; box = lambda V, m=0.002: (np.append(V.min(0) - m, 0), V.max(0) + m)
    h = 1.15 * MM; (X, Y, Z), o = space([-0.158, -0.158, p.z0 - 0.002], [0.158, 0.158, p.z0 + 0.031], h); whole = p.crust(X, Y, Z); full = {}
    tilt_ = lambda i: turn0 + (i + 0.5) * TAU / 6
    def slab(name, st, more, i, gap, nib=None, pose=None, n_=520, piece=0, keep_rim=None):      # one slice: crust and topping in full, one light mesh over both. nib(x, y): above 0 where it is bitten off; pose: where it goes (points -> points); keep_rim: only what is so far out
        a0, a1 = turn0 + i * TAU / 6, turn0 + (i + 1) * TAU / 6; am = (a0 + a1) / 2; jag = lambda x, y, s: 0.9 * MM * noise(np.stack([np.ravel(x), np.ravel(y), np.ravel(x) * 0 + s], 1), 13 * MM, 61).reshape(np.shape(x))
        def cut(x, y): c = np.maximum(-(np.cos(a0) * y - np.sin(a0) * x) + gap * MM + jag(x, y, 0), (np.cos(a1) * y - np.sin(a1) * x) + gap * MM + jag(x, y, 1)); return np.maximum(c, nib(x, y)) if nib else c
        c2 = cut(X[:, :, 0], Y[:, :, 0]); k = c2 < 0.004; ix, iy = np.where(k.any(1))[0], np.where(k.any(0))[0]; sl = (slice(max(0, ix[0] - 2), ix[-1] + 3), slice(max(0, iy[0] - 2), iy[-1] + 3)); Dn = smax(whole[sl], np.repeat(c2[sl][:, :, None], X.shape[2], 2), 0.8 * MM); V, F = nets(Dn, [X[sl][0, 0, 0], Y[sl][0, 0, 0], Z[0, 0, 0]], h); V = flow(V, F, V, 1); N = normals(V, F); cc = cut(V[:, 0], V[:, 1]); q = np.hypot(V[:, 0], V[:, 1]); ins = smooth(-0.9 * MM, -0.2 * MM, cc) * (N[:, 2] < 0.75); red = smooth(0.004, 0.0, q - f.at(V[:, 0], V[:, 1], p.inn) + 0.002) * smooth(0.2, 0.8, N[:, 2]); bubbles = cells(V, 3.4 * MM, 71)[0]; char = p.char(V, N); V = V - N * (ins * smooth(1.3 * MM, 0.5 * MM, bubbles) * 0.7 * MM * smooth(0.004, 0.010, V[:, 2] - p.z0))[:, None]
        pose = pose or (lambda W, push=r.uniform(0.0, 1.6) * MM * np.array([math.cos(am), math.sin(am), 0]), tw=r.normal(0, 0.006): (W @ euler(0, 0, tw).T) + push); st_ = [st, *more]; hi = [D.hi('crust_' + name, (pose(V), F), A, stages=st_, char=char, ins=ins, red=red)]; S = (V, F)
        kp = (cut(f.X, f.Y) < -0.3 * MM) & (np.hypot(f.X, f.Y) < p.inn + 0.0045)
        if kp.sum() > 50: u = f.sheet(p.top, kp); at = lambda M: f.at(u[0][:, 0], u[0][:, 1], M); rim = np.clip(-cut(u[0][:, 0], u[0][:, 1]) / (1.6 * MM), 0, 1); q2 = np.hypot(u[0][:, 0], u[0][:, 1]) - at(p.inn); tz = u[0].copy(); tz[:, 2] -= (1 - rim) ** 2 * 1.6 * MM + smooth(0.0, 0.0045, q2) * 1.2 * MM; hi.append(D.hi('top_' + name, (pose(tz), u[1]), B, stages=st_, ch=at(p.isch), sp=at(p.spots), dry=smooth(-0.007, 0.0, q2))); S = merge(S, thick(tz, u[1], 2.0 * MM))[:2]
        low = melt(S, 0.0017, 2, n_); D.lo(name, (pose(low[0]), low[1]), src=hi, stages=st_, piece=piece, out=2.0, deep=6, up=1.8, back=st == '_bite'); return pose
    order = [1, 2, 6, 5, 4, 3]; poses = [slab('slice%d' % i, '', ['_b'] if order[i] > 3 else [], i, 0.55, piece=order[i]) for i in range(6)]
    # basil, laid on as it came out of the oven
    M = green('basil', '#4b7a22', '#2a4f14', '#86a84e', coat=0.4); Lf = [(38, 24, 3), (31, 20, 7), (35, 21, 12)]; U = [D.unit('basil%d' % i, [(leaf('basil', l, w, s)[:2], M, leaf('basil', l, w, s)[2])], leaf('basil', l, w, s, (6, 4), 0)[:2], out=1.8, deep=3.5, weight=1.25) for i, (l, w, s) in enumerate(Lf)]
    if more:      # (they lie clear of the cuts, two on the slice in the hand)
        CO = cured(); UP = [D.unit('coin%d' % i, [(c[:2], CO, c[2])], lo, out=1.8, deep=4, weight=0.9) for i, (c, lo) in enumerate(coins())]; k_ = 0
        for j in range(6):
            am = tilt_(j)
            for q_, da in ((0.040, 0.0), (0.078, -0.23), (0.080, 0.235), (0.112, -0.335), (0.113, 0.0), (0.111, 0.335)):
                q_ = q_ + r.normal(0, 0.0014); da = da + r.normal(0, 0.012); x, y = q_ * math.cos(am + da), q_ * math.sin(am + da); D.again(UP[k_ % 3], [(euler(r.normal(0, 0.05), r.normal(0, 0.05), r.uniform(0, 6)), poses[j](np.array([[x, y, float(f.at(x, y, f.blur(8 * MM, p.top))) - 0.0006]]))[0], r.uniform(0.9, 1.04))], ['', '_b'] if order[j] > 3 else '', order[j]); k_ += 1
    for i, (x, y, h_) in enumerate([] if more else [(-0.022, 0.040, 40), (0.056, 0.020, 200), (0.030, -0.052, 300), (-0.064, -0.028, 110), (0.000, 0.004, 250), (-0.050, 0.084, 320), (0.058, 0.076, 80)]): j = int(((math.atan2(y, x) - turn0) / TAU * 6) % 6); q = poses[j](np.array([[x, y, float(f.at(x, y, f.blur(6 * MM, p.top))) + 2.0 * MM]]))[0]; D.again(U[i % 3], [(euler(r.normal(0, 0.12), r.normal(0, 0.12), h_ * D2R), q, r.uniform(0.85, 1.05))], ['', '_b'] if order[j] > 3 else '', order[j])
    # finished: gnawed ends of the rim, crumbs, red marks
    for k_, (i, rz, x, y) in enumerate([(1, 150, -0.02, 0.045), (4, 40, 0.035, -0.030), (3, -65, -0.055, -0.045)]):
        am = tilt_(i); m0 = np.array([math.cos(am), math.sin(am), 0]) * 0.138; nib = lambda x, y, i=i: f.at(x, y, p.inn) - 0.0065 + 0.0045 * noise(np.stack([np.ravel(x), np.ravel(y), np.ravel(x) * 0 + i], 1), 11 * MM, 77).reshape(np.shape(x)) - np.hypot(x, y); lean = euler(0, 0, rz * D2R); slab('end%d' % k_, '_c', [], i, 0.55, nib, lambda W, m0=m0, lean=lean, x=x, y=y: (W - m0) @ lean.T + [x, y, 0], 210)
    film_ = filmy('film', '#a8330f', '#d8743c'); V, F, a = smear(P, 0.115, 5, (60, 9), 0.36, 0.3, half=0.15, n=420); P.film(D.hi('film_c', (V, F), film_, stages='_c', **a), '_c'); V, F, a = smear(P, 0.080, 8, (50, 9), 0.34, 0.3, (0.05, 0.03), 0.15, 420); P.film(D.hi('film_b', (V, F), film_, stages='_b', **a), '_b')
    fl_ = Surf('crumb'); n = fl_.noise(2.0, 3); cm = fl_.out(fl_.ramp(n, (0.35, '#a86a2c'), (0.6, '#dcab63')), 0.6)
    for st, k_ in (('_b', 16), ('_c', 44)): c = scatter(r, k_, ring(0.0, 0.135), 0.004); c[:, 2] = P.z(c[:, 0], c[:, 1]); s0 = r.bit_generator.state; D.hi('crumbs' + st, crumbs(r, c, (0.8, 3.4), n=4), cm, stages=st); r.bit_generator.state = s0; D.lo('crumbs' + st, crumbs(r, c, (0.8, 3.4), n=1)[:2], stages=st, borrow=next(q for q in D.L if q['name'] == 'end0'))
    # in the hand: a slice, bitten once, its tip hanging down
    i = 0; am = tilt_(i); bx, by = math.cos(am) * 0.016, math.sin(am) * 0.016; ang = lambda x, y: np.arctan2(y - by, x - bx); nib = lambda x, y: 0.030 + 0.0022 * np.cos(ang(x, y) * 9) + 0.0012 * noise(np.stack([np.ravel(x), np.ravel(y), np.ravel(x) * 0], 1), 5 * MM, 78).reshape(np.shape(x)) - np.hypot(x - bx, y - by); Rz = euler(0, 0, math.pi * 1.5 - am)
    def hand(W): Q_ = W @ Rz.T; y = Q_[:, 1] + 0.138; b_ = 0.36 / 0.115; return np.stack([Q_[:, 0], np.where(y > 0, np.sin(np.clip(y, 0, 1) * b_ * 1.6) / (b_ * 1.6), y) + 0 * y, Q_[:, 2] - p.z0 - 0.004 - np.where(y > 0, (1 - np.cos(np.clip(y, 0, 1) * b_ * 1.6)) / (b_ * 1.6), 0) - (Q_[:, 0] ** 2) * 2.2 * (y > -1)], 1)
    slab('bitten', '_bite', [], i, 0.55, nib, hand, 620)
    if more:
        for q_, da in ((0.079, -0.20), (0.082, 0.215), (0.113, 0.0)): x, y = q_ * math.cos(am + da), q_ * math.sin(am + da); z_ = float(f.at(x, y, f.blur(8 * MM, p.top))) - 0.0006; W = hand(np.array([[x, y, z_], [x + 1e-3, y, z_], [x, y + 1e-3, z_]])); e1, e2 = unit(W[1] - W[0]), unit(W[2] - W[0]); D.again(UP[int(q_ * 1e3) % 3], [(np.stack([e1, np.cross(unit(np.cross(e1, e2)), e1), unit(np.cross(e1, e2))], 1), W[0], 0.98)], '_bite')
    D.meta = dict(eat='hand', plate=0.165, steam=[0, 0, 0.03]); return D
