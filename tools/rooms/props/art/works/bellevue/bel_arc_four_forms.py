# Arc with Four Forms, burnished stainless steel: hundreds of short curved strokes of a grinding wheel, one over the other, some light, some dark
import math
PARTS, PX, SEED = {'steel': (1.0, 1.0)}, 210, 12
def paint(p, part):
    R = p.r; p.fill('#c2c5c6')
    for i in range(24): p.spray(R.uniform(0, 1), R.uniform(0, 1), R.uniform(0.1, 0.3), R.choice(['#b0b4b6', '#d2d5d6', '#babec0']), much=0.4)
    for i in range(1500):
        x, y, r, a = R.uniform(-0.05, 1.05), R.uniform(-0.05, 1.05), R.uniform(0.025, 0.075), R.uniform(0, 360); p.line([(x + r * math.cos(math.radians(a + k * 14)), y + r * math.sin(math.radians(a + k * 14))) for k in range(R.randint(4, 8))], R.uniform(0.004, 0.010), R.choice(['#e4e6e7', '#a0a5a7', '#d2d5d6', '#aeb2b4', '#eef0f0', '#979c9f']), thin=1, much=R.uniform(0.2, 0.5))
    for i in range(12): x = R.uniform(0, 1); y = R.uniform(0.3, 1); p.line([(x, y), (x + R.uniform(-0.02, 0.02), y - R.uniform(0.1, 0.3))], 0.012, '#8a8f8f', soft=1, thin=1, much=0.25)
    p.grain(0.03)
