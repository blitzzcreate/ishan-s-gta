# 'stone': pale gray granite, hammered: fine flecks of black mica four to eight millimeters large on a light ground, some brown, soft clouds; 'belt': the band round the gourd's waist, upright strokes of the chisel
import math
PARTS, PX, SEED = {'stone': (0.70, 0.62), 'belt': (0.42, 0.20)}, 230, 9
def paint(p, part):
    R = p.r; W, H = PARTS[part]; p.fill('#b9b6ae')
    for i in range(90): p.spray(R.uniform(0, W), R.uniform(0, H), R.uniform(0.05, 0.14), R.choice(['#c9c6bf', '#a9a69f', '#bfbab0', '#aeb0b0']), much=0.35)
    n = int(W * H * 10500)
    for i in range(n): x, y = R.uniform(0, W), R.uniform(0, H); r = R.uniform(0.0014, 0.0034); p.oval(x, y, r, r * R.uniform(0.6, 1.3), R.choice(['#5a5a5c', '#6e6d6b', '#4a4a4e', '#7d7a74', '#8c8880', '#dedbd4', '#d2cfc8']), much=R.uniform(0.45, 0.9))
    if part == 'belt':
        for i in range(74): x = (i + R.random()) / 74 * W; y = R.uniform(0.012, 0.030); h = R.uniform(0.145, 0.175); p.line([(x, y), (x + R.uniform(-0.003, 0.003), y + h)], R.uniform(0.0028, 0.0050), '#5f5d59', thin=1, much=0.75); p.line([(x + 0.004, y), (x + 0.004, y + h)], 0.0024, '#dcd9d2', thin=1, much=0.55)
    p.grain(0.03)
