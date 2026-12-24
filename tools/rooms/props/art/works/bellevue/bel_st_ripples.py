# the floor, 14 by 14 m, gray terrazzo: three drops, an old wide one, a younger one that lies over it, a small new one; bands that go wide, narrow, narrow, wide; sickles of light on the crests toward the door; a strip of ribbed plates for the blind
import math
SIZE, PX, SEED = (14, 14), 40, 33
def paint(p):
    R = p.r; p.fill('#454544')
    def ring(c, r, a0=0, a1=360, k=0.0, w=0.010, n=96):      # a ring that breathes a little; k: which breath
        out = []
        for i in range(n + 1): t = math.radians(a0 + (a1 - a0) * i / n); q = r * (1 + w * math.sin(3 * t + k) + w * 0.7 * math.sin(5 * t + 2 * k) + w * 0.3 * math.sin(19 * t + 3 * k)); out.append((c[0] + q * math.cos(t), c[1] + q * math.sin(t) * 0.96))
        return out
    def drop(c, bands, tones, k):      # bands from the outside in, each a whole disc over the one before
        for i, r in enumerate(bands):
            t = tones[i % len(tones)]; p.shape(ring(c, r, k=k + i * 0.7)[:-1], t)
            for j in range(3 if r > 1 else 1): a = R.uniform(0, 360); p.line(ring(c, r - R.uniform(0.02, 0.07), a, a + R.uniform(40, 130), k + i * 0.7, n=30), R.uniform(0.03, 0.09), t, thin=1, much=0.6)      # the stone runs over its own edge here and there
    def light(c, r, a, span, w, much=0.85, k=0.0):      # a sickle on a crest: thick in its middle, gone at both ends
        O, I = [], []
        for i in range(25): t = math.radians(a - span / 2 + span * i / 24); q = r * (1 + 0.010 * math.sin(3 * t + k)); h = w * math.sin(math.pi * i / 24) ** 0.8; O.append((c[0] + (q + h / 2) * math.cos(t), c[1] + (q + h / 2) * math.sin(t) * 0.96)); I.append((c[0] + (q - h / 2) * math.cos(t), c[1] + (q - h / 2) * math.sin(t) * 0.96))
        p.shape(O + I[::-1], '#a9a8a3', much=much)
    A, B, C = (4.1, 9.9), (9.9, 4.4), (11.3, 10.9); T = ['#343433', '#4f4f4e', '#414140', '#626260', '#3a3a3a', '#565654']; U = ['#2f2f2e', '#525250', '#676764', '#3e3e3d', '#5c5c5a']
    # the wide old one, and the light on it; then the younger one over it, then the new one: what is younger hides what was there
    drop(A, [12.2, 11.0, 10.5, 10.0, 8.7, 8.2, 7.7, 6.3, 5.8, 5.3, 4.0, 3.55, 3.1, 2.0, 1.65, 1.3, 0.62], T, 0.4)
    for r, a, s, w in ((0.62, 214, 80, 0.07), (1.3, 236, 62, 0.10), (2.0, 206, 44, 0.12), (3.1, 228, 40, 0.13), (3.55, 262, 26, 0.09), (4.0, 214, 34, 0.12), (5.3, 252, 24, 0.13), (5.8, 226, 24, 0.12), (6.3, 262, 20, 0.12), (7.7, 246, 18, 0.14), (8.7, 262, 14, 0.12), (10.0, 254, 13, 0.13), (3.1, 24, 30, 0.10), (5.3, 12, 20, 0.10), (4.0, 60, 28, 0.09), (6.3, 20, 16, 0.10)): light(A, r, a, s, w, k=0.4)
    drop(B, [5.1, 4.35, 4.0, 3.65, 2.8, 2.45, 2.1, 1.3, 1.0, 0.45], U, 2.1)
    for r, a, s, w in ((0.45, 210, 110, 0.07), (1.3, 236, 58, 0.11), (2.1, 206, 44, 0.12), (2.8, 250, 38, 0.13), (3.65, 222, 30, 0.13), (4.35, 262, 26, 0.11), (5.1, 216, 22, 0.13), (2.1, 40, 40, 0.09), (3.65, 66, 26, 0.10), (5.1, 110, 20, 0.10)): light(B, r, a, s, w, k=2.1)
    drop(C, [2.05, 1.62, 1.35, 1.08, 0.62, 0.30], T[1:] + T[:1], 4.0)
    for r, a, s, w in ((0.30, 220, 120, 0.05), (0.62, 200, 70, 0.07), (1.08, 238, 56, 0.09), (1.62, 214, 40, 0.09), (2.05, 250, 34, 0.10), (1.35, 50, 44, 0.07)): light(C, r, a, s, w, k=4.0)
    for i in range(620): x, y = R.uniform(0, 14), R.uniform(0, 14); p.oval(x, y, R.uniform(0.016, 0.042), R.uniform(0.012, 0.026), R.choice(['#2a2a29', '#8b8a87', '#6d6d6a', '#1f1f1f', '#9c9b97']), R.uniform(0, 180), much=R.uniform(0.35, 0.8))      # chips in the terrazzo, scattered, no two alike
    p.rect(0, 8.55, 14, 8.85, '#63625d'); [p.rect(0, 8.575 + 0.05 * k, 14, 8.592 + 0.05 * k, '#7f7e78') for k in range(6)]; [p.rect(x, 8.55, x + 0.012, 8.85, '#42413e') for x in (0.3 * k for k in range(47))]
