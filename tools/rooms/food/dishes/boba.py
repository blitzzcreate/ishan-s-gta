# Milk tea with tapioca pearls, a sealed plastic cup, a wide straw.
from larder import *; from wares import *

def make():
    D = Dish('boba', 256, 73); r = D.r; clear = glass('#f4f7f7', 0.05); C = Cup(D, 'plastic', clear, 128, '#c79a6d', n=32, meniscus=0.4, rough=0.08)
    # pearls: a layer that shows through the wall, some on the bottom
    B = ball(2); T, z = [], 5.5
    while z < 40:
        R = C.r(z + 4.4) - 4.15; k = int(TAU * R / 9.0); a0 = r.uniform(0, TAU); T += [(R * math.cos(a0 + i / k * TAU + r.normal(0, 0.03)), R * math.sin(a0 + i / k * TAU + r.normal(0, 0.03)), z + 4.4 + r.normal(0, 1.1)) for i in range(k) if r.random() < (1.0 if z < 27 else 0.7 if z < 33 else 0.3)]; z += 7.6
    V, F, I = many((B[0] * 4.6 * MM, B[1]), np.stack([euler(*r.uniform(0, 6, 3)) for _ in T]), np.array(T) * MM, r.uniform(0.92, 1.06, len(T))); D.ware('pearls', (V, F), paint('#1a0d08', 0.18), '', sharp=None)
    # the straw goes through the film on top
    lean = 0.10; P = np.array([[-14, 4, 6], [-14 + 176 * lean * 1.4, 4 - 8, 182]]); straw = paint('#2f7f78', 0.35); V, F = tube(P * MM, 5.8 * MM, 14, cap=False); D.ware('straw', (V, F), straw, '', sharp=None); V2, F2 = tube(P[::-1] * MM, 5.3 * MM, 14, cap=False); D.ware('straw_in', (V2, F2[:, ::-1]), straw, '', sharp=None)
    # the film: tight, with a rim that is welded on
    S = lathe(np.array([[46.6, 144.0], [46.2, 144.9], [43.0, 145.0], [30, 144.7], [0, 144.6]]) * MM, 36); D.ware('film', S, paint('#f1efe9', 0.22), '', sharp=60); D.meta.update(eat='drink', grip=0.041, hold=0.075, straw=[round(float(q) * MM, 4) for q in P[1]]); return D
