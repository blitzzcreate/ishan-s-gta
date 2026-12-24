# Moving: a bank of little square mirrors with thin white joints, six kinds of eight by eight: plain silver, then the colored glass of which the fish are set: deep blue, blue, turquoise, pale and gold. Nothing is painted on the silver: what it shows is the street itself.
# Where which one sits says bel_st_moving.js
import numpy as np
SIZE, PX, SEED = (4.8, 0.8), 100, 6
KINDS = [[('#e9ecee', 46), ('#dde3e6', 26), ('#f4f6f7', 16), ('#c8d1d6', 8), ('#aab4ba', 4)], [('#173f7e', 4), ('#1f55a0', 4), ('#122f66', 2)], [('#2f86b4', 4), ('#2a74b8', 4), ('#3a96c6', 2)], [('#2aa6b2', 4), ('#1f93a6', 3), ('#46bcc0', 3)], [('#9fd8dc', 4), ('#bde6e4', 3), ('#84c6d2', 3)], [('#d8a63a', 4), ('#c48a28', 3), ('#e8c062', 3)]]
def paint(p):
    g = np.random.default_rng(6); h = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f4'); a = np.zeros((p.H, p.W, 3), 'f4'); T = p.W // 48
    for k, K in enumerate(KINDS):
        w = np.array([q[1] for q in K], 'f4'); w /= w.sum()
        for j in range(8):
            for i in range(8):
                c = h(K[g.choice(len(K), p=w)][0]) * (1 + g.normal(0, 0.03)); x0, y0 = (k * 8 + i) * T, j * T; yy, xx = np.mgrid[0:T, 0:T] / T; q = np.broadcast_to(c, (T, T, 3)).copy()
                lit, dark, rim = (xx < 0.06) | (yy < 0.06), (xx > 0.84) | (yy > 0.84), (xx > 0.90) | (yy > 0.90); q[lit] = q[lit] * 0.6 + 255 * 0.4; q[dark] *= 0.70; q[rim] = (222, 222, 218); a[y0:y0 + T, x0:x0 + T] = q
    p.put(a)
