# the skin of the bronze plate: satin, with upright streaks where years of rain have run down
import math
SIZE, PX, SEED = (4.2, 4.1), 64, 9
def paint(p):
    R = p.r; p.fade('#40463a', '#5a6151', 90)
    for i in range(520): x, y, l = R.uniform(0, 4.2), R.uniform(0.3, 4.1), R.uniform(0.3, 2.2); p.line([(x + 0.01 * math.sin(k + i), y - l * k / 4) for k in range(5)], (R.uniform(0.01, 0.07), 0.004), R.choice(['#6d7462', '#3a4034', '#2c3128', '#7b8270', '#4d5445']), soft=1, thin=1, much=R.uniform(0.10, 0.34))
    for i in range(16): x, y, r = R.uniform(0, 4.2), R.uniform(0, 4.1), R.uniform(0.3, 0.8); p.spray(x, y, r, R.choice(['#737a68', '#30362b']), much=0.28)
    for i in range(40): x = R.uniform(0, 4.2); p.line([(x, 4.1), (x + R.uniform(-0.02, 0.02), 4.1 - R.uniform(0.2, 1.2))], (0.02, 0.003), '#23271f', much=0.4)
    for i in range(30): x, y = R.uniform(0, 4.2), R.uniform(0, 2.0); p.line([(x, y), (x + R.uniform(-0.12, 0.12), y + R.uniform(-0.05, 0.05))], 0.004, '#8a917e', much=0.4)
    p.fade('#262a22', '#5c6353', 90, much=0.18); p.grain(0.05)
