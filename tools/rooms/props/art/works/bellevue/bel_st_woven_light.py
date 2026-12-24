# Woven Light: one piece of ribbon (fourteen raised lines of glass side by side, all wavy in the same way, each bright on one side and dark on the other), and the whole weave of two panes as one sees it from across the tracks
import numpy as np
PARTS = {'ribbon': (0.262, 0.61), 'weave': (0.35, 0.26)}; PX, SEED = 420, 2
def ribbon(u, v, seed=0.0):      # u across, v along, 0..1 -> how light it is there
    wave = 0.40 * np.sin(v * 2 * np.pi * 5.2 + seed) + 0.09 * np.sin(v * 2 * np.pi * 11.7 + 1.3 + seed) + 0.34 * np.sin(v * 5 + seed); q = u * 14 + wave; i = np.floor(q); f = q - i; soft = lambda a, b: np.clip((f - a) / (b - a), 0, 1)
    line = soft(0.10, 0.22) * (1 - soft(0.50, 0.66)); dark = soft(0.60, 0.70) * (1 - soft(0.80, 0.94)); e = np.clip(np.minimum(u, 1 - u) / 0.035, 0, 1); h = 0.90 + 0.10 * np.sin(i * 2.3 + v * 9); return (0.50 + 0.52 * line * h - 0.42 * dark) * e + 0.50 * (1 - e)
def paint(p, part):
    y, x = np.mgrid[0:p.H, 0:p.W]; u, v = (x + 0.5) / p.W, 1 - (y + 0.5) / p.H
    if part == 'ribbon': l = ribbon(u, v)
    else:
        P, B = 0.435, 0.262; X, Y = u * 3.48, 0.10 + v * 2.60; c, r = np.floor(X / P), np.floor(Y / P); fx, fy = X / P - c - 0.5, Y / P - r - 0.5; up = (c + r) % 2 == 0; b = B / P / 2; inx, iny = np.abs(fx) < b, np.abs(fy) < b; l = np.where(inx | iny, 0.80, 0.22); l = np.where(inx & iny, np.where(up, 0.86, 0.75), l)
    l = np.clip(l, 0, 1)[..., None]; p.put(np.array([246, 251, 252]) * l + np.array([-3, 0, 2]) * (1 - l))
