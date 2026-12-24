# The Root, the grain of old wood cast in metal: ropes of fibers side by side, dark gaps between them, pale worn ridges, knots round which they part (x: half way round a root, y: along it)
import math
PARTS, PX, SEED = {'grain': (0.50, 1.60), 'cut': (1.0, 1.0)}, 230, 9
def paint(p, part):
    R = p.r
    if part == 'cut':
        p.fill('#4d5256'); [p.line([(0.5 + r * math.cos(t) * (1 + 0.05 * math.sin(3 * t + r * 9)), 0.5 + r * math.sin(t) * (1 + 0.04 * math.sin(2 * t + r * 5))) for t in (k * math.pi / 24 for k in range(49))], R.uniform(0.004, 0.010), R.choice(['#6f767b', '#363a3d', '#596065', '#2a2d30']), much=0.7) for r in [0.03 + 0.021 * i for i in range(23)]]
        for i in range(24): a = R.uniform(0, 6.283); r0, r1 = R.uniform(0.0, 0.3), R.uniform(0.32, 0.5); p.line([(0.5 + r * math.cos(a + 0.05 * math.sin(r * 20)), 0.5 + r * math.sin(a + 0.05 * math.sin(r * 20))) for r in (r0, (r0 + r1) / 2, r1)], R.uniform(0.006, 0.016), '#141618', thin=1, much=0.9)
        for i in range(26): p.spray(R.uniform(0, 1), R.uniform(0, 1), R.uniform(0.04, 0.14), R.choice(['#8d9499', '#2c3033', '#70777c']), much=0.35)
        p.grain(0.06); return
    p.fill('#3f4448'); knots = [(R.uniform(0.05, 0.45), R.uniform(0.1, 1.5), R.uniform(0.02, 0.045)) for _ in range(7)]
    def way(x, y):      # the fibers part round each knot
        for a, b, r in knots: d = math.exp(-((y - b) / (r * 3.2)) ** 2); x += (1 if x >= a else -1) * r * 1.5 * d * math.exp(-abs(x - a) / (r * 2.6))
        return x + 0.020 * math.sin(y * 8 + x * 11) + 0.011 * math.sin(y * 21 + x * 17)
    for i in range(26): p.spray(R.uniform(0, 0.5), R.uniform(0, 1.6), R.uniform(0.05, 0.16), R.choice(['#23272a', '#7b8388', '#2f3437', '#8c949a']), much=0.55)
    for i in range(620):
        x0 = R.uniform(-0.03, 0.53); y0 = R.uniform(-0.3, 1.5); L = R.uniform(0.10, 0.55); n = 7; c = R.choice(['#666d72', '#767e83', '#555b60', '#363b3e', '#848c91', '#5e6569', '#2c3033', '#43494d', '#6e757a']); p.line([(way(x0, y0 + L * k / n), y0 + L * k / n) for k in range(n + 1)], R.uniform(0.005, 0.017), c, soft=1, thin=1, much=R.uniform(0.3, 0.75))
    for i in range(46):      # gaps, almost black, each with a pale edge
        x0 = R.uniform(0, 0.5); y0 = R.uniform(-0.2, 1.4); L = R.uniform(0.10, 0.36); n = 6; Q = [(way(x0, y0 + L * k / n), y0 + L * k / n) for k in range(n + 1)]; p.line([(x + 0.006, y) for x, y in Q], 0.005, '#949ca1', soft=1, thin=1, much=0.6); p.line(Q, R.uniform(0.006, 0.014), '#16191b', soft=1, thin=1)
    for a, b, r in knots: p.oval(a, b, r * 0.7, r, '#24282a', much=0.7); p.oval(a + r * 0.1, b, r * 0.4, r * 0.6, '#474c50', much=0.6)
    p.fade('#2b2f32', '#2b2f32', 90, much=0.16); p.grain(0.07)
