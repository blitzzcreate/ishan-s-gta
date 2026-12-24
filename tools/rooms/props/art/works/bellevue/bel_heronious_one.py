# the bark of the heron's legs and neck: long gray brown fibers, ridges that catch the light, dark clefts, a few knots; the picture runs along the branch
import math
PARTS, PX, SEED = {'bark': (0.42, 1.10)}, 170, 12
T = ['#5f4f42', '#6b5a4b', '#54443b', '#75655a', '#4c3d34', '#655547']
def paint(p, part):
    R = p.r; p.fill('#4e3c30')
    for i in range(300):
        x, y, l, w = R.uniform(-0.02, 0.44), R.uniform(-0.2, 1.1), R.uniform(0.12, 0.45), R.uniform(0.006, 0.018); f = R.uniform(0, 6); c = R.choice(T); Q = [(x + 0.006 * math.sin(k * 0.9 + f), y + l * k / 6) for k in range(7)]
        p.line([(a + w * 0.5, b) for a, b in Q], w * 1.25, '#241a13', thin=1, much=0.60); p.line(Q, w, c, thin=1); p.line([(a - w * 0.25, b) for a, b in Q], w * 0.30, '#9c8a76', thin=1, much=0.38)
    for i in range(5):
        x, y = R.uniform(0.05, 0.37), R.uniform(0.1, 1.0); p.oval(x, y, 0.022, 0.034, '#33251c'); p.oval(x - 0.003, y + 0.004, 0.014, 0.022, '#7b6350'); p.oval(x, y, 0.006, 0.009, '#2a1e17')
    p.grain(0.04)
