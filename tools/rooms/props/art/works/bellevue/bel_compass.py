# Compass, the sheet metal: two strips side by side (x 0 the pipe, 0.6 the outer edge), brushed along, seams with rivets, clouds of dull gray where rain has stood, streaks under the seams
PARTS, PX, SEED = {'sheet': (1.2, 5.2)}, 100, 5
def paint(p, part):
    R = p.r; p.fill('#b9bfc3'); p.fade('#a9b0b4', '#c9ced1', 90, much=0.8)
    for i in range(70): p.spray(R.uniform(0, 1.2), R.uniform(0, 5.2), R.uniform(0.08, 0.40), R.choice(['#98a0a5', '#d3d7d9', '#a7aeb2', '#c6cbce', '#8e969b']), much=0.35)
    for i in range(900): x = R.uniform(0, 1.2); y = R.uniform(-0.3, 5.2); p.line([(x, y), (x + R.uniform(-0.004, 0.004), y + R.uniform(0.15, 0.9))], R.uniform(0.004, 0.010), R.choice(['#d9dde0', '#9aa2a7', '#c3c9cd', '#aab1b6', '#8c959a']), thin=1, much=0.22)
    for k in (0, 0.6):
        p.rect(k, 0, k + 0.022, 5.2, '#8b9398', much=0.7); p.rect(k + 0.570, 0, k + 0.6, 5.2, '#9aa2a7', much=0.7)
        for y in (0.85, 1.75, 3.45): p.line([(k, y), (k + 0.6, y)], 0.012, '#6f787d'); p.line([(k, y + 0.012), (k + 0.6, y + 0.012)], 0.007, '#dfe3e5'); [p.disk(k + 0.03 + j * 0.054, y - 0.03, 0.007, '#79828a') for j in range(11)]; [p.line([(x, y), (x + R.uniform(-0.01, 0.01), y - R.uniform(0.15, 0.7))], R.uniform(0.008, 0.022), '#878f94', thin=1, much=0.4) for x in (R.uniform(k, k + 0.6) for _ in range(9))]
        for j in range(60): p.disk(k + 0.585, 0.04 + j * 0.087, 0.006, '#7c858b')
    p.grain(0.03)
