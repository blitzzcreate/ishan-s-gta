# Three Graces. 'stone': split granite, pale greenish gray with fine dark and white grains, strokes of the point chisel that run a little slanting, stains where rain runs down. 'bark': the dark mulch they stand in, one patch of it, laid down again and again, turned over
import math
PARTS, PX, SEED = {'stone': (0.60, 1.40), 'bark': (0.60, 0.60)}, 190, 6
def paint(p, part):
    R = p.r
    if part == 'bark':
        p.fill('#1d140e')
        for i in range(620): x, y, a, L = R.uniform(-0.02, 0.62), R.uniform(-0.02, 0.62), R.uniform(0, 180), R.uniform(0.012, 0.055); c = R.choice(['#33241a', '#433023', '#281b13', '#523d2d', '#1a110b', '#392819', '#120c08']); p.shape([(x + math.cos(math.radians(a)) * L * t - math.sin(math.radians(a)) * w, y + math.sin(math.radians(a)) * L * t + math.cos(math.radians(a)) * w) for t, w in ((-0.5, 0.002), (0.2, 0.005), (0.5, 0.001), (0.3, -0.005), (-0.4, -0.004))], c, much=0.9)
        p.grain(0.08); return
    p.fill('#7f837d'); p.fade('#747872', '#898d87', 90, much=0.6)
    for i in range(34): p.spray(R.uniform(0, 0.6), R.uniform(0, 1.4), R.uniform(0.04, 0.15), R.choice(['#666a65', '#9b9f9a', '#71756f', '#92968f', '#7d7a70', '#5f635d']), much=0.45)
    for i in range(1500):      # the marks of the point chisel, side by side in rows
        x, y = R.uniform(-0.02, 0.62), R.uniform(-0.02, 1.42); a = math.radians(R.gauss(60 + 30 * math.sin(x * 9 + y * 4), 38)); L = R.uniform(0.006, 0.024); c = R.choice(['#565a54', '#b0b4ae', '#646862', '#c0c4bf', '#484c46', '#777b75']); p.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], R.uniform(0.0030, 0.0055), c, thin=1, much=R.uniform(0.3, 0.75))
    for c, n, r in (('#3a3f35', 1300, 0.0024), ('#4f5449', 1000, 0.0028), ('#d3d6d1', 1000, 0.0026), ('#262a22', 420, 0.0019)):
        for i in range(n): p.oval(R.uniform(0, 0.6), R.uniform(0, 1.4), r * R.uniform(0.6, 1.2), r * R.uniform(0.5, 0.9), c, R.uniform(0, 180), much=R.uniform(0.3, 0.7))
    for i in range(4):      # a crack that ran while it was split
        x, y = R.uniform(0.05, 0.55), R.uniform(0, 1.2); p.line([(x + 0.012 * math.sin(k * 1.9 + i), y + 0.055 * k) for k in range(R.randint(3, 7))], 0.0050, '#33382e', soft=1, thin=1, much=0.8)
    for i in range(18): x = R.uniform(0, 0.6); y = R.uniform(0.5, 1.4); p.line([(x, y), (x + R.uniform(-0.01, 0.01), y - R.uniform(0.15, 0.5))], R.uniform(0.010, 0.03), '#4a4e48', soft=1, thin=1, much=0.16)
    for i in range(22):      # lichen: pale rounds, a few of them ochre
        x, y, k = R.uniform(0, 0.6), R.uniform(0, 1.4), R.uniform(0.006, 0.022); c = R.choice(['#a3a992', '#9aa08c', '#8c8f6a', '#a89a5c']); [p.disk(x + R.gauss(0, k * 0.6), y + R.gauss(0, k * 0.6), k * R.uniform(0.2, 0.5), c, much=0.5) for _ in range(5)]
    p.grain(0.07)
