# The white dial with roman figures and the name of the shops
import math
PARTS, PX = {'dial': (0.70, 0.70)}, 330
WIDE = dict(I=0.42, K=0.86, R=0.84, L=0.72, A=0.88, N=0.94, D=0.92, S=0.68, Q=0.96, U=0.90, E=0.76)
def bow(p, text, cx, cy, r, high, c, face, gap=1.0, below=False):      # letters on a bow: the middle one at the top, or at the bottom and upright there
    w = [WIDE.get(t, 0.8) * high * gap for t in text]; a = -sum(w) / 2
    for t, q in zip(text, w):
        k = (a + q / 2) / r; a += q
        if below: p.words(t, cx + math.sin(k) * r, cy - math.cos(k) * r, high, c, face=face, turn=math.degrees(k))
        else: p.words(t, cx + math.sin(k) * r, cy + math.cos(k) * r, high, c, face=face, turn=-math.degrees(k))
def paint(p, part):
    ink, c = '#191a1f', 0.35; p.fill('#f3f3ef'); thick, thin = 0.0105, 0.0042
    for i in range(60): a = math.radians(i * 6); s, k = math.sin(a), math.cos(a); p.line([(c + s * 0.319, c + k * 0.319), (c + s * 0.339, c + k * 0.339)], 0.0095 if i % 5 == 0 else 0.0060, ink)
    # the figures, foot to the middle: strokes thick and thin with short bars at both ends
    G = {'I': ([(0, 0, 0, 1, 1)], 0.020), 'V': ([(-1, 1, 0, 0, 1), (1, 1, 0, 0, 0)], 0.046), 'X': ([(-1, 1, 1, 0, 1), (1, 1, -1, 0, 0)], 0.050)}; h = 0.082
    for i, t in enumerate(['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):
        W = [G[q][1] for q in t]; x = -(sum(W) + 0.002 * (len(W) - 1)) / 2
        with p.turned(c, c, -i * 30):
            for q, w in zip(t, W):
                m, u = x + w / 2, w / 2 - 0.006
                for x0, y0, x1, y1, fat in G[q][0]: p.line([(m + x0 * u, 0.224 + y0 * h), (m + x1 * u, 0.224 + y1 * h)], thick if fat else thin, ink)
                for y in (0, 1):
                    for e in ([0] if q == 'I' or (q == 'V' and y == 0) else [-1, 1]): p.line([(m + e * u - 0.0085, 0.224 + y * h), (m + e * u + 0.0085, 0.224 + y * h)], 0.0034, ink)
                x += w + 0.002
    bow(p, 'KIRKLAND', c, c - 0.010, 0.158, 0.041, ink, 'bodoni_600', 1.16); bow(p, 'SQUARE', c, c + 0.010, 0.158, 0.041, ink, 'bodoni_600', 1.16, True)
    p.spray(0.60, 0.60, 0.2, '#e2e3df', 0.3)
