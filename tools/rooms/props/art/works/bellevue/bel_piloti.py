# Piloti, the skin of white sheet, pierced like lace: 'skin': one panel of a bell from its crown (below) to the tip of its tongue (above): slanting rows of holes that grow toward the hem, seams with rivets across, a double seam along both edges. It is narrow at the crown, so what is round lies flat there.
# 'roof': the same seen from below, where the holes are bright. 'column': once round a leg, slanting strips, upright pairs of holes
import math
PARTS, PX, SEED = {'skin': (0.90, 4.6), 'roof': (0.90, 4.6), 'column': (1.1, 2.6)}, 150, 3
def paint(p, part):
    R = p.r
    if part != 'column':
        roof = part == 'roof'; B, H = PARTS[part]; W = lambda y: 0.10 + 0.90 * math.sin(min(1, max(0, y) / H * 1.9) * math.pi / 2)
        p.fill('#e9e8e3' if roof else '#f6f5f1'); y = 0.0
        while y < H:      # the strips it is made of, each a trace lighter or darker
            h = R.uniform(0.42, 0.60); p.rect(0, y, B, y + h, R.choice(['#ebeae5', '#e5e4de', '#e8e7e2'] if roof else ['#f8f7f3', '#f2f1ec', '#f5f4ef'])); p.line([(0, y), (B, y)], 0.006, '#c0beb7'); [p.oval(0.02 + k * 0.045, y + 0.02, 0.0048 / max(0.3, W(y)), 0.0052, '#8f95a2', much=0.8) for k in range(20)]; y += h
        y = 0.12; n = 0
        while y < H - 0.05:
            w = W(y); g = y / H; r = 0.0065 + 0.0165 * g ** 1.5; q = max(1, round(B * w / 0.098))
            for i in range(q):
                x = (i + (0.5 if n % 2 else 0.0) + 0.25) / q * B; c = '#ffffff' if roof else '#76818f'
                if 0.05 < x / B < 0.95: p.oval(x, y + 0.03 * math.sin(x * 7), min(0.2, r / max(0.12, w)), r * 1.05, c); roof or p.oval(x + r * 0.15, y + 0.03 * math.sin(x * 7) - r * 0.25, min(0.2, r / max(0.12, w)) * 0.65, r * 0.6, '#4f5a66', much=0.7)
            y += 0.080; n += 1
        for x in (0.008, B - 0.008): p.line([(x, 0), (x, H)], 0.012, '#d3d1ca' if roof else '#dedcd6'); [p.oval(x + (0.016 if x < 0.1 else -0.016), 0.03 + k * 0.05, 0.0045, 0.0048, '#9299a5', much=0.8) for k in range(int(H / 0.05))]
        p.grain(0.010)
    else:
        p.fill('#f5f4f0')
        for i in range(-3, 9):      # strips that wind up round it
            for sgn, c in ((1, '#e8e6df'), (-1, '#e0ddd6')): p.line([(i * 0.275, 0), (i * 0.275 + sgn * 0.62, 2.6)], 0.006, c)
        for j in range(17):
            y = 0.08 + j * 0.152
            for i in range(8):
                x = (i + (0.5 if j % 2 else 0)) * 0.1375 + 0.03; p.oval(x, y, 0.0075, 0.019, '#474d55'); p.oval(x + 0.030, y + 0.004, 0.0055, 0.012, '#6b737d' if (i + j) % 3 else '#c9ccd0')
                for k in range(3): p.disk(x + 0.055 + 0.004 * k, y + 0.045 * k - 0.03, 0.0038, '#8f959f')
        for j in range(5): y = 0.42 + j * 0.52; p.line([(0, y), (1.1, y)], 0.005, '#cbc9c2', much=0.8); [p.disk(0.02 + k * 0.034, y + 0.013, 0.0036, '#9a9fa8') for k in range(33)]
        for i in range(30): x = R.uniform(0, 1.1); p.line([(x, 0), (x + R.uniform(-0.01, 0.01), R.uniform(0.05, 0.25))], 0.012, '#b7b0a2', much=0.22, thin=1)
        p.grain(0.010)
