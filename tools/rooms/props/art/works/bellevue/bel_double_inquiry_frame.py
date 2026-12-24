# the skin of the bronze plate: satin, with upright streaks where years of rain have run down
import math
SIZE, PX, SEED = (4.2, 4.1), 64, 5
def paint(p):
    R = p.r; p.fade('#5e5c55', '#8a8880', 90)
    for i in range(520): x, y, l = R.uniform(0, 4.2), R.uniform(0.3, 4.1), R.uniform(0.3, 2.2); p.line([(x + 0.01 * math.sin(k + i), y - l * k / 4) for k in range(5)], (R.uniform(0.01, 0.07), 0.004), R.choice(['#a3a199', '#6b6962', '#4c4a44', '#8e8b82', '#75726a']), soft=1, thin=1, much=R.uniform(0.10, 0.34))
    for i in range(16): x, y, r = R.uniform(0, 4.2), R.uniform(0, 4.1), R.uniform(0.3, 0.8); p.spray(x, y, r, R.choice(['#9a978e', '#56544d']), much=0.28)
    for i in range(40): x = R.uniform(0, 4.2); p.line([(x, 4.1), (x + R.uniform(-0.02, 0.02), 4.1 - R.uniform(0.2, 1.2))], (0.02, 0.003), '#3f3d38', much=0.4)
    for i in range(30): x, y = R.uniform(0, 4.2), R.uniform(0, 2.0); p.line([(x, y), (x + R.uniform(-0.12, 0.12), y + R.uniform(-0.05, 0.05))], 0.004, '#b0ada4', much=0.4)
    p.fade('#3b3a34', '#8f8d85', 90, much=0.18); p.grain(0.05)
