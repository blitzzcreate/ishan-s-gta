# The flag of the country on the pole: thirteen stripes, fifty stars
SIZE, PX = (1.52, 0.94), 170
def paint(p):
    w, h = SIZE; s = h / 13; u, v = 0.40 * w, 7 * s
    p.fill('#e9e6df')
    for i in range(0, 13, 2): p.rect(0, i * s, w, (i + 1) * s, '#a3202e')
    p.rect(0, h - v, u, h, '#28305a')
    for j in range(9):
        n = 6 if j % 2 == 0 else 5
        for i in range(n): p.star(u * ((2 * i + (1 if n == 6 else 2)) / 12), h - v * (j + 1) / 10, 0.030, 5, '#f2f0ea', inner=0.40)
    p.grain(0.03)
