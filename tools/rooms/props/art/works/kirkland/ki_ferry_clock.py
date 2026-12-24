# The enamel dial and the timetable of the ferry (plain facts of an old timetable, free)
import math
PARTS, PX = {'dial': (0.52, 0.52), 'board': (0.60, 0.63)}, 400
WIDE = dict(I=0.42, J=0.55, L=0.72, E=0.74, F=0.70, S=0.66, T=0.76, W=1.18, M=1.05, N=0.94, G=0.88, O=0.90, H=0.92, A=0.86, K=0.84, R=0.82, D=0.88)
def bow(p, text, cx, cy, r, high, c, face, gap=1.0):      # letters on a bow, the middle one at the top
    w = [(WIDE.get(t, 0.8) if t != ' ' else 0.45) * high * gap for t in text]; a = -sum(w) / 2
    for t, q in zip(text, w):
        k = (a + q / 2) / r; a += q
        if t != ' ': p.words(t, cx + math.sin(k) * r, cy + math.cos(k) * r, high, c, face=face, turn=-math.degrees(k))
def paint(p, part):
    ink = '#17181a'
    if part == 'dial':
        p.fill('#efede4'); c = 0.26; p.disk(c, c, 0.252, '#f4f3ec')
        for i in range(60):
            a = math.radians(i * 6); s, k = math.sin(a), math.cos(a); at = lambda r, d=0: (c + s * r + k * d, c + k * r - s * d)
            if i % 5 == 0: p.shape([at(0.2475), at(0.240, 0.0042), at(0.2325), at(0.240, -0.0042)], ink)
            else: p.line([at(0.2355), at(0.2445)], 0.0028, ink)
        for i in range(1, 13): a = math.radians(i * 30); x, y = c + math.sin(a) * 0.194, c + math.cos(a) * 0.194; p.words(str(i), x, y, 0.063, ink, face='bodoni_600'); p.words(str(i), x + 0.0014, y, 0.063, ink, face='bodoni_600')
        bow(p, 'LAKE WASHINGTON', c, c - 0.050, 0.139, 0.0285, ink, 'playfair_700', 1.10)
        p.words('FERRIES', c, c - 0.088, 0.0310, ink, face='playfair_700')
        p.dots(26, 0.0006, 0.0018, ['#c9c2ae', '#b8ad94'], (0.03, 0.03, 0.49, 0.49)); p.spray(0.10, 0.42, 0.10, '#cfc6ad', 0.10)
    else:
        p.fill('#f0efeb')
        with p.turned(0, -0.012, 0, 1.2): table(p, ink)
def table(p, ink):
        p.words('LEAVES KIRKLAND DAILY', 0.25, 0.497, 0.0275, ink, face='nunito_800')
        A, B = ['*6:45 A.M.', '7:45 A.M.', '8:45 A.M.', '9:40 A.M.', '10:30 A.M.', '11:30 A.M.', '1:00 P.M.', '2:00 P.M.'], ['3:00 P.M.', '4:45 P.M.', '5:40 P.M.', '6:30 P.M.', '7:30 P.M.', '8:30 P.M.', '9:30 P.M.', '11:30 P.M.']
        for i in range(8): y = 0.440 - i * 0.0452; p.words(A[i], 0.212, y, 0.0255, ink, face='nunito_800', at='r'); p.words(B[i], 0.425, y, 0.0255, ink, face='nunito_800', at='r')
        p.words('*OMITTED SUNDAY & HOLIDAYS', 0.25, 0.062, 0.0150, ink, face='nunito_800'); p.spray(0.05, 0.03, 0.12, '#d2cdbf', 0.4)
