# The dial, the name on the roof, and what hangs in the cases: a faded sheet with gray photographs of streets (all made up, no readable text besides the name of the tower).
import math
PARTS, PX, SEED = {'dial': (0.82, 0.82), 'name': (3.5, 0.26), 'case': (2.2, 1.34)}, 150, 7
def paint(p, part):
    r = p.r
    if part == 'dial':
        p.fill('#f1efe9'); c = 0.41; p.arc(c, c, 0.222, 0, 360, 0.012, '#8c2f2a')
        for i in range(60): a = math.radians(i * 6); p.line([(c + math.sin(a) * 0.375, c + math.cos(a) * 0.375), (c + math.sin(a) * 0.392, c + math.cos(a) * 0.392)], 0.010 if i % 5 == 0 else 0.004, '#1d1d1f')
        for i in range(1, 13): a = math.radians(i * 30); p.words(str(i), c + math.sin(a) * 0.302, c + math.cos(a) * 0.302, 0.082, '#19191b', face='slab')
        for a, l, w in ((math.radians(304), 0.20, 0.030), (math.radians(54), 0.315, 0.020)): p.line([(c - math.sin(a) * 0.06, c - math.cos(a) * 0.06), (c + math.sin(a) * l, c + math.cos(a) * l)], (w * 1.1, w * 0.45), '#121214')
        p.disk(c, c, 0.024, '#121214')
    elif part == 'name':
        p.fill('#1d4440'); p.words('NAOMI HARDY CLOCK TOWER', 1.757, 0.122, 0.165, '#0f2324', face='playfair_700'); p.words('NAOMI HARDY CLOCK TOWER', 1.75, 0.13, 0.165, '#eef0ec', face='playfair_700')
    else:
        p.fade('#c9b48a', '#b89f74', 90); p.words('Welcome to Downtown', 1.1, 1.22, 0.075, '#7d6644', face='playfair_700')
        for x, y, w, h in [(0.12, 0.72, 0.42, 0.30), (0.62, 0.78, 0.30, 0.24), (1.02, 0.70, 0.52, 0.34), (1.64, 0.76, 0.42, 0.26), (0.12, 0.30, 0.52, 0.32), (0.76, 0.34, 0.40, 0.26), (1.28, 0.26, 0.36, 0.34), (1.74, 0.32, 0.34, 0.30)]:
            p.rect(x - 0.012, y - 0.012, x + w + 0.012, y + h + 0.012, '#e9e0c9'); p.rect(x, y, x + w, y + h, '#8f8a7e')
            with p.inside([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]):
                p.rect(x, y + h * 0.55, x + w, y + h, '#cfcabd'); p.rect(x, y, x + w, y + h * 0.22, '#77736a')
                for k in range(5): a = x + w * k / 5 + r.uniform(0, 0.03); b = h * r.uniform(0.42, 0.80); p.rect(a, y + h * 0.2, a + w * 0.18, y + b, r.choice(['#5d5a53', '#6f6b62', '#a5a094', '#4a4842'])); p.rect(a + w * 0.05, y + h * 0.3, a + w * 0.08, y + h * 0.42, '#2f2d2a')
        for y in (0.20, 0.17, 0.14, 0.11): p.line([(0.14, y), (r.uniform(0.9, 1.0), y)], 0.007, '#8a7450'); p.line([(1.24, y), (r.uniform(1.9, 2.05), y)], 0.007, '#8a7450')
