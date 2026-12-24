// Folds, worked into the cloth as a sculptor does: they gather where a limb is bent, run round it, and fall lengthwise where cloth hangs. Told where a point was at rest, on which limb, and how the figure is posed -> how far the skin is moved out there, in meters
const hash3 = (i, j, k) => { let h = Math.imul(i * 374761393 ^ j * 668265263 ^ k * 1274126177, 1103515245); h = Math.imul(h ^ h >>> 13, 1597334677); return ((h ^ h >>> 16) >>> 0) / 4294967296; }, sm = t => t * t * (3 - 2 * t), noise = (x, y, z) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), a = sm(x - i), b = sm(y - j), c = sm(z - k), l = (p, q, t) => p + (q - p) * t; return l(l(l(hash3(i, j, k), hash3(i + 1, j, k), a), l(hash3(i, j + 1, k), hash3(i + 1, j + 1, k), a), b), l(l(hash3(i, j, k + 1), hash3(i + 1, j, k + 1), a), l(hash3(i, j + 1, k + 1), hash3(i + 1, j + 1, k + 1), a), b), c) * 2 - 1; };
const { smooth, clamp, len } = require('./human.js'), wave = f => { const s = Math.sin(f); return s > 0 ? Math.pow(s, 0.75) : -0.55 * Math.pow(-s, 1.2); };      // (round on top, narrow below)
// D: { deep: how deep all of it is (1), waist, skirt: 'tight' | 'full', legs: 'wide' | '', seed }
function folds(x, y, z, limb, B, D = {}) {
  const k = D.deep === undefined ? 1 : D.deep, o = (D.seed || 1) * 7.3, n = noise(x * 9 + o, y * 7, z * 9), n2 = noise(x * 21, y * 17 + o, z * 21); let d = 0;
  if (limb > 2.5 && limb < 4.5) { const A = B.arms[limb < 3.5 ? 1 : 0], u = y - 1.122, az = Math.atan2(x - A.e[0], z + 0.01), inner = 0.5 + 0.5 * Math.cos(az), th = len(A.second), up = len(A.first);
    d += 0.0095 * Math.min(1, th / 1.5) * Math.exp(-Math.pow(u / 0.075, 2)) * (0.35 + 0.75 * inner) * wave((u + 0.012 * Math.sin(az * 2 + o)) * 6.283 / 0.040 + 1.6 * n);
    d += 0.0048 * smooth(0.86, 0.95, y) * wave(y * 6.283 / 0.062 + az * 1.3 + 2.4 * n + o) * (0.45 + 0.55 * n2); d += 0.0070 * Math.min(1, up / 1.4) * smooth(1.26, 1.36, y) * wave((y * 0.9 + 0.35 * z) * 6.283 / 0.050 + 1.8 * n); }
  else if (limb > 0.5 && limb < 2.5) { const L = B.legs[limb < 1.5 ? 1 : 0], u = y - 0.475, az = Math.atan2(x - L.e[0], z), inner = 0.5 - 0.5 * Math.cos(az), th = len(L.second), up = len(L.first);
    d += 0.011 * Math.min(1, th / 1.5) * Math.exp(-Math.pow(u / 0.10, 2)) * (0.35 + 0.75 * inner) * wave((u + 0.015 * Math.sin(az * 2 + o)) * 6.283 / 0.050 + 1.7 * n); d += 0.0075 * Math.min(1, up / 1.3) * smooth(0.74, 0.84, y) * smooth(0.97, 0.88, y) * wave(y * 6.283 / 0.050 + 1.4 * n + az);
    d += D.legs === 'wide' ? (0.003 + 0.010 * smooth(0.70, 0.12, y)) * wave(az * 4 + y * 7 + 2.6 * n + o) : 0.0042 * wave(y * 6.283 / 0.085 + az * 1.2 + 2.8 * n + o) * (0.5 + 0.5 * n2); d += 0.006 * smooth(0.26, 0.12, y) * wave(y * 6.283 / 0.055 + az + 2 * n); }
  else if (limb > 4.5 || y < 0.98) { const az = Math.atan2(x, z); d += D.skirt === 'full' ? (0.002 + 0.013 * smooth(1.00, 0.62, y)) * wave(az * 8 + y * 5 + 2.2 * n + o) : 0.0055 * wave((y * 0.8 + 0.55 * Math.abs(x)) * 6.283 / 0.075 + 2.4 * n + o) * (0.55 + 0.45 * n2) * smooth(0.50, 0.58, y); }
  else { const env = smooth(0.96, 1.02, y) * smooth(1.26, 1.12, y); d += (0.0022 + 0.0062 * env) * wave(y * 6.283 / 0.060 + 5 * x + 2.6 * n + o) * (0.55 + 0.45 * n2); d += 0.0045 * smooth(1.18, 1.28, y) * smooth(0.07, 0.15, Math.abs(x)) * wave((y - Math.abs(x) * 1.2) * 6.283 / 0.055 + 1.5 * n); }
  return d * k;
}
// hair: locks two fingers wide that run down from the crown
function locks(x, y, z, D = {}) { const o = (D.seed || 1) * 3.1, az = Math.atan2(x, z + 0.012), n = noise(x * 16 + o, y * 10, z * 16), down = smooth(1.765, 1.70, y); return 0.0036 * wave(az * 11 + 2.6 * n + (1.7 - y) * 5) * down + 0.0016 * wave(az * 27 + 3 * n) * down + 0.0020 * n * (1 - down); }
module.exports = { folds, locks, noise };
