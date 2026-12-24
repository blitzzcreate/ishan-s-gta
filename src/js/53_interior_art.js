// =====================================================================================
// Pictures on the walls of rooms, painted when a room is opened: prints, ink drawings, cloths, murals. A room says where one hangs (K.slot in its script), a look (LOOKS) which one it is.
//   INTERIOR.art[name] = (g, w, h, look, rnd) => ...      g: a 2D context, w x h dots, to be filled from edge to edge; look: the colors of the place; rnd: its own stream of random numbers
// =====================================================================================
(() => {
  if (!INTERIOR.on) return; const A = INTERIOR.art, TAU = Math.PI * 2, { sin, cos, min, max, abs, sqrt, floor, hypot } = Math;
  // ---- what they are painted with
  const mix = (a, b, k) => { const p = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), q = p(a), r = p(b); return '#' + q.map((v, i) => Math.round(v + (r[i] - v) * k).toString(16).padStart(2, '0')).join(''); }, rgba = (c, a) => c + Math.round(clamp(a, 0, 1) * 255).toString(16).padStart(2, '0');
  const fill = (g, c, f) => { g.fillStyle = c; g.beginPath(); f(); g.fill(); }, line = (g, c, lw, f) => { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); f(); g.stroke(); }, disc = (g, c, x, y, r) => fill(g, c, () => g.arc(x, y, max(0, r), 0, TAU)), poly = (g, P) => P.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y));
  const color = (look, slot, or) => { const v = look && look[slot]; return typeof v === 'string' && v[0] === '#' ? v : v && v.tint ? v.tint : or; };
  const wander = r => { const p = [...Array(6)].map(() => [r() * TAU, 0.6 + r() * 0.8]); return x => p.reduce((s, [a, k], i) => s + sin(x * k * (1 << i) + a) / (1 << i), 0) / 1.97; };      // a smooth line up and down, -1..1
  // paper or cloth: the ground, clouds in it, and a fine grain over everything (at the very end)
  function ground(g, w, h, c, r, k = 0.05) { g.fillStyle = c; g.fillRect(0, 0, w, h); for (let i = 0; i < 26; i++) { const x = r() * w, y = r() * h, q = (0.2 + r() * 0.5) * max(w, h), G = g.createRadialGradient(x, y, 0, x, y, q), d = r() < 0.5 ? '#000000' : '#ffffff'; G.addColorStop(0, rgba(d, k * r())); G.addColorStop(1, rgba(d, 0)); g.fillStyle = G; g.fillRect(0, 0, w, h); } }
  function grain(g, w, h, r, k = 0.06, s = 1) { const n = 128, c = mkCanvas(n, n), q = c.getContext('2d'), I = q.createImageData(n, n); for (let i = 0; i < n * n; i++) { const v = r(); I.data[i * 4] = I.data[i * 4 + 1] = I.data[i * 4 + 2] = v < 0.5 ? 0 : 255; I.data[i * 4 + 3] = abs(v - 0.5) * 2 * k * 255; } q.putImageData(I, 0, 0); g.save(); g.scale(s, s); g.fillStyle = g.createPattern(c, 'repeat'); g.fillRect(0, 0, w / s, h / s); g.restore(); }
  function weave(g, w, h, r, k = 0.1) { const d = max(1.5, h / 260); for (let y = 0; y < h; y += d) { g.fillStyle = rgba(r() < 0.5 ? '#000000' : '#ffffff', r() * k); g.fillRect(0, y, w, d * 0.7); } for (let x = 0; x < w; x += d) { g.fillStyle = rgba(r() < 0.5 ? '#000000' : '#ffffff', r() * k); g.fillRect(x, 0, d * 0.7, h); } }
  // a stroke of a wide brush along f(0..1) -> [x, y]: many hairs side by side, that run dry toward the end
  function brush(g, f, wide, c, r, o = {}) {
    const n = o.hairs || 46, m = o.steps || 60; g.lineCap = 'round';
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1) - 0.5, end = 1 - (o.dry === undefined ? 0.35 : o.dry) * r() * r(), a = 0.35 + 0.6 * r(), wob = (r() - 0.5) * wide * 0.05; g.strokeStyle = rgba(c, a); g.lineWidth = wide / n * (1.1 + r() * 1.6); g.beginPath(); let on = false;
      for (let k = 0; k <= m; k++) { const t = k / m; if (t > end || (t > 0.5 && r() < (o.gap === undefined ? 0.03 : o.gap))) { on = false; continue; } const [x, y] = f(t), [x1, y1] = f(min(1, t + 0.01)), [x0, y0] = f(max(0, t - 0.01)), l = hypot(x1 - x0, y1 - y0) || 1, p = (o.press ? o.press(t) : 1) * wide * u + wob, X = x - (y1 - y0) / l * p, Y = y + (x1 - x0) / l * p; if (on) g.lineTo(X, Y); else g.moveTo(X, Y); on = true; }
      g.stroke();
    }
  }
  const leaf = (g, c, x, y, a, l, b, bend = 0) => fill(g, c, () => { const X = (u, v) => x + cos(a) * u - sin(a) * v, Y = (u, v) => y + sin(a) * u + cos(a) * v; g.moveTo(x, y); g.quadraticCurveTo(X(l * 0.45, b + bend), Y(l * 0.45, b + bend), X(l, bend * 1.6), Y(l, bend * 1.6)); g.quadraticCurveTo(X(l * 0.45, -b + bend), Y(l * 0.45, -b + bend), x, y); });

  // ---- Japan, Korea
  A.wave = (g, w, h, L, r) => {      // rows of overlapping rings, as on old cloth, that swell and fall like water; a low sun
    ground(g, w, h, '#ece2cd', r); disc(g, '#c8452f', w * 0.7, h * 0.24, min(w, h) * 0.15); const s = min(w, h) / 5.2, f = wander(r), ink = ['#1f3658', '#27486f', '#2f5a80', '#1a2c48'];
    for (let j = 0, y = h * 0.34; y < h + s; y += s * 0.36, j++) for (let i = -1; i * s * 0.98 < w + s; i++) { const x = (i + (j % 2) * 0.5) * s * 0.98, yy = y + f(x / w * 4 + j * 0.25) * h * 0.085 * (1 - (y - h * 0.34) / h * 0.7), c = ink[(j * 7 + i * 3 + 40) % 4]; for (let k = 0; k < 5; k++) disc(g, k % 2 ? '#ece2cd' : c, x, yy, s * 0.5 * (1 - k * 0.19)); }
    grain(g, w, h, r, 0.10);
  };
  A.koi = (g, w, h, L, r) => {      // carp from above, rings on the water
    ground(g, w, h, '#dfe3da', r); const s = min(w, h); for (let i = 0; i < 7; i++) { const x = r() * w, y = r() * h; for (let k = 1; k < 4; k++) line(g, rgba('#6f8d92', 0.35 / k), s * 0.004, () => g.ellipse(x, y, s * 0.07 * k, s * 0.06 * k, 0, 0, TAU)); }
    const fish = (x, y, a, l, c) => {
      const bend = (r() - 0.5) * 1.5, P = t => [x + cos(a + bend * t * 0.6) * l * t, y + sin(a + bend * t * 0.6) * l * t], half = t => l * 0.115 * sqrt(max(0, sin(Math.PI * min(1, t * 1.02 + 0.03)))) * (1 - t * 0.55), N = t => { const p = P(t), q = P(t + 0.02), d = hypot(q[0] - p[0], q[1] - p[1]); return [-(q[1] - p[1]) / d, (q[0] - p[0]) / d]; };
      const [ex, ey] = P(0.97), ea = a + bend * 0.9; for (const k of [-1, 1]) { leaf(g, rgba(c, 0.55), ex, ey, ea + k * 0.35, l * 0.3, l * 0.05, k * l * 0.02); const [fx, fy] = P(0.27), fa = a + bend * 0.2; leaf(g, rgba('#f3ece0', 0.75), fx, fy, fa + k * 1.05, l * 0.2, l * 0.045); }
      g.save(); fill(g, '#f6f0e6', () => { const U = [], D = []; for (let i = 0; i <= 30; i++) { const t = i / 30, p = P(t), n = N(t), q = half(t); U.push([p[0] + n[0] * q, p[1] + n[1] * q]); D.unshift([p[0] - n[0] * q, p[1] - n[1] * q]); } poly(g, U.concat(D)); }); g.clip();
      for (let i = 0; i < 5; i++) { const p = P(0.08 + i * 0.19 + r() * 0.08); fill(g, c, () => g.ellipse(p[0] + (r() - 0.5) * l * 0.1, p[1] + (r() - 0.5) * l * 0.1, l * (0.05 + r() * 0.06), l * (0.04 + r() * 0.04), a, 0, TAU)); } g.restore();
    };
    [['#d2472a', 0.2, 0.25, 0.5], ['#e07a2f', 0.75, 0.62, 3.6], ['#2d3038', 0.3, 0.8, -0.5], ['#cf3f28', 0.8, 0.18, 2.4]].forEach(([c, x, y, a]) => fish(w * x, h * y, a + (r() - 0.5) * 0.5, s * 0.46, c)); grain(g, w, h, r, 0.08);
  };
  A.circle = (g, w, h, L, r) => { ground(g, w, h, '#efe9dc', r); const s = min(w, h), a = 1.9 + r() * 0.6; brush(g, t => [w / 2 + cos(a + t * 5.9) * s * 0.33 * (1 + t * 0.05), h * 0.47 + sin(a + t * 5.9) * s * 0.33], s * 0.085, '#17171a', r, { hairs: 70, steps: 90, dry: 0.5, gap: 0.05, press: t => 1.1 - 0.5 * t }); fill(g, '#b23a2c', () => g.rect(w * 0.77, h * 0.83, s * 0.06, s * 0.06)); grain(g, w, h, r, 0.08); };      // one ring, one breath
  A.inkhills = (g, w, h, L, r) => {      // mountains in ink, one behind the other, mist between them
    ground(g, w, h, '#ebe4d4', r); const n = 6;
    for (let i = 0; i < n; i++) { const y0 = h * (0.26 + i * 0.115), f = wander(r), q = wander(r), amp = h * (0.13 - i * 0.008), c = mix('#93a0a2', '#1d2427', i / (n - 1)), G = g.createLinearGradient(0, y0 - amp, 0, y0 + h * 0.26); G.addColorStop(0, rgba(c, 0.88)); G.addColorStop(0.4, rgba(c, 0.5)); G.addColorStop(1, rgba(c, 0)); fill(g, G, () => { g.moveTo(0, h); for (let x = 0; x <= w; x += 2) { const u = x / w * 3.2 * max(1, w / h * 0.7) + i * 3; g.lineTo(x, y0 - amp * (0.75 * f(u) + 0.35 * abs(q(u * 2.3)))); } g.lineTo(w, h); }); }
    disc(g, rgba('#c4553a', 0.85), w * (0.3 + 0.4 * r()), h * 0.15, min(w, h) * 0.05); grain(g, w, h, r, 0.09);
  };
  A.bamboo = (g, w, h, L, r) => {
    ground(g, w, h, '#e9e5d6', r); const s = min(w, h);
    for (let i = 0; i < 4; i++) { const x = w * (0.14 + i * 0.24 + r() * 0.06), lean = (r() - 0.5) * 0.16, c = rgba('#1e2a24', 0.35 + 0.18 * i), b = s * (0.02 + 0.009 * i); let y = h * 1.02; while (y > -h * 0.1) { const l = h * (0.17 + r() * 0.05), y1 = y - l, a = y; brush(g, t => [x + (h - a + l * t) * lean, a - l * t * 0.97], b, '#1e2a24', r, { hairs: 16, steps: 8, dry: 0.05, gap: 0 }); if (r() < 0.75) for (let k = 0; k < 4; k++) leaf(g, c, x + (h - y1) * lean, y1, (r() < 0.5 ? 0.35 : 2.5) + r() * 0.7, s * (0.13 + r() * 0.11), s * 0.014); y = y1; } }
    grain(g, w, h, r, 0.09);
  };
  A.patches = (g, w, h, L, r) => {      // scraps of thin cloth sewn together
    const P = ['#efe9da', '#e4dcc6', '#c9d4c2', '#a9bdb4', '#d98c5f', '#f3eee2', '#8fa3ad', '#e9c98f', '#ddd3bd', '#b7533c']; g.fillStyle = '#efe9da'; g.fillRect(0, 0, w, h);
    const cut = (x, y, a, b, n) => { if (n && (a > w * 0.12 || b > h * 0.12)) { const k = 0.3 + r() * 0.4; if (a * (0.7 + r() * 0.6) > b) { cut(x, y, a * k, b, n - 1); cut(x + a * k, y, a * (1 - k), b, n - 1); } else { cut(x, y, a, b * k, n - 1); cut(x, y + b * k, a, b * (1 - k), n - 1); } return; } g.fillStyle = rgba(P[floor(r() * r() * 10)], 0.92); g.fillRect(x, y, a, b); line(g, 'rgba(70,60,45,0.55)', max(1, h / 190), () => g.rect(x, y, a, b)); line(g, 'rgba(255,255,255,0.35)', max(1, h / 300), () => g.rect(x + h / 130, y + h / 130, a - h / 65, b - h / 65)); };
    cut(0, 0, w, h, 6); weave(g, w, h, r, 0.05);
  };
  A.jar = (g, w, h, L, r) => {      // a round white jar on a table
    const G = g.createLinearGradient(0, 0, w, h); G.addColorStop(0, '#8d9aa0'); G.addColorStop(1, '#6b767c'); g.fillStyle = G; g.fillRect(0, 0, w, h); g.fillStyle = '#4d4640'; g.fillRect(0, h * 0.78, w, h * 0.22); const s = min(w, h) * 0.3, x = w * 0.5, y = h * 0.53; fill(g, 'rgba(20,18,16,0.35)', () => g.ellipse(x + s * 0.35, h * 0.81, s * 1.15, s * 0.14, 0, 0, TAU));
    const B = g.createRadialGradient(x - s * 0.4, y - s * 0.45, s * 0.1, x, y, s * 1.2); B.addColorStop(0, '#fbf9f3'); B.addColorStop(0.55, '#e4e0d6'); B.addColorStop(1, '#a39d92'); fill(g, B, () => { g.moveTo(x - s * 0.42, y - s * 0.93); g.bezierCurveTo(x - s * 1.28, y - s * 0.7, x - s * 1.2, y + s * 0.62, x - s * 0.36, y + s * 0.94); g.lineTo(x + s * 0.37, y + s * 0.94); g.bezierCurveTo(x + s * 1.24, y + s * 0.6, x + s * 1.22, y - s * 0.74, x + s * 0.42, y - s * 0.93); }); fill(g, '#8b857b', () => g.ellipse(x, y - s * 0.93, s * 0.4, s * 0.055, 0, 0, TAU)); grain(g, w, h, r, 0.12);
  };
  // short curtains for a doorway: dyed cloth with one white mark on it
  const curtain = mark => (g, w, h, L, r) => { const c = color(L, 'cloth', '#2b3a57'); ground(g, w, h, c, r, 0.10); g.save(); g.translate(w / 2, h * 0.52); mark(g, min(w, h) * 0.34, '#eee8da', r, c); g.restore(); g.fillStyle = 'rgba(0,0,0,0.22)'; g.fillRect(0, h * 0.075, w, h * 0.006); weave(g, w, h, r, 0.09); };
  A.noren = curtain(() => { }); A.noren_ring = curtain((g, s, c, r) => brush(g, t => [cos(2 + t * 6.1) * s * 0.8, sin(2 + t * 6.1) * s * 0.8], s * 0.2, c, r, { hairs: 40, dry: 0.25, gap: 0.01 }));
  A.noren_wave = curtain((g, s, c) => { for (let j = 0; j < 3; j++) for (let i = -2; i <= 2; i++) { const x = (i + (j % 2) * 0.5) * s * 0.62, y = (j - 0.6) * s * 0.33; if (abs(x) > s * (0.45 + j * 0.42)) continue; g.save(); g.beginPath(); g.rect(x - s * 0.31, y - s * 0.32, s * 0.62, s * 0.32); g.clip(); for (let k = 0; k < 3; k++) line(g, c, s * 0.045, () => g.arc(x, y, s * (0.29 - k * 0.095), Math.PI, 0)); g.restore(); } });
  A.noren_fish = curtain((g, s, c, r, bg) => { fill(g, c, () => { g.moveTo(-s, 0); g.quadraticCurveTo(-s * 0.4, -s * 0.52, s * 0.45, -s * 0.05); g.lineTo(s, -s * 0.36); g.quadraticCurveTo(s * 0.8, 0, s, s * 0.36); g.lineTo(s * 0.45, s * 0.05); g.quadraticCurveTo(-s * 0.4, s * 0.52, -s, 0); }); disc(g, bg, -s * 0.62, -s * 0.07, s * 0.055); for (let i = 0; i < 4; i++) line(g, bg, s * 0.03, () => g.arc(-s * 0.5 + i * s * 0.22, 0, s * (0.24 - i * 0.045), -0.9, 0.9)); });
  A.noren_bowl = curtain((g, s, c) => { fill(g, c, () => { g.moveTo(-s * 0.82, 0); g.lineTo(s * 0.82, 0); g.quadraticCurveTo(s * 0.74, s * 0.62, s * 0.3, s * 0.72); g.lineTo(s * 0.3, s * 0.84); g.lineTo(-s * 0.3, s * 0.84); g.lineTo(-s * 0.3, s * 0.72); g.quadraticCurveTo(-s * 0.74, s * 0.62, -s * 0.82, 0); }); g.lineCap = 'round'; for (const x of [-0.36, 0, 0.36]) line(g, c, s * 0.07, () => { g.moveTo(x * s, -s * 0.16); g.bezierCurveTo((x - 0.16) * s, -s * 0.36, (x + 0.16) * s, -s * 0.52, x * s, -s * 0.76); }); });

  // ---- China, Taiwan, Vietnam, Thailand
  A.ginkgo = (g, w, h, L, r) => {
    ground(g, w, h, color(L, 'wall2', '#1f3b35'), r, 0.10); const s = min(w, h);
    for (let i = 0; i < 42 * max(1, w / h * 0.7); i++) {
      const l = s * (0.09 + r() * 0.08), c = ['#d9a93f', '#e7c266', '#b98a2c', '#efd694'][floor(r() * 4)]; g.save(); g.translate(r() * w, r() * h); g.rotate(r() * TAU);
      fill(g, c, () => { g.moveTo(0, 0); g.quadraticCurveTo(-l * 0.25, -l * 0.35, -l * 0.62, -l * 0.62); g.quadraticCurveTo(-l * 0.35, -l * 1.02, -l * 0.04, -l * 0.96); g.lineTo(0, -l * 0.6); g.lineTo(l * 0.05, -l * 0.96); g.quadraticCurveTo(l * 0.4, -l * 1.0, l * 0.62, -l * 0.58); g.quadraticCurveTo(l * 0.25, -l * 0.35, 0, 0); });
      for (let k = -4; k <= 4; k++) line(g, 'rgba(60,40,5,0.25)', s * 0.0016, () => { g.moveTo(0, 0); g.lineTo(sin(k * 0.16) * l * 0.85, -cos(k * 0.16) * l * 0.85); }); line(g, c, s * 0.006, () => { g.moveTo(0, 0); g.quadraticCurveTo(l * 0.05, l * 0.3, -l * 0.08, l * 0.55); }); g.restore();
    }
    grain(g, w, h, r, 0.08);
  };
  A.pond = (g, w, h, L, r) => {      // round leaves on tall stems, a bud here and there
    ground(g, w, h, '#e7e0cb', r); const s = min(w, h);
    for (let i = 0; i < 9 * max(1, w / h * 0.8); i++) {
      const x = w * r(), y = h * (0.18 + 0.66 * r()), q = s * (0.11 + r() * 0.15), c = ['#2f5a4a', '#48745a', '#6d9170', '#24473d'][floor(r() * 4)], k = 0.5 + r() * 0.35; line(g, rgba(c, 0.9), s * 0.007, () => { g.moveTo(x, y); g.quadraticCurveTo(x + (r() - 0.5) * s * 0.1, (y + h) / 2, x + (r() - 0.5) * s * 0.12, h); });
      fill(g, c, () => { for (let a = 0; a <= 60; a++) { const t = a / 60 * TAU, z = q * (1 + 0.05 * sin(t * 7) + 0.03 * sin(t * 13)); g.lineTo(x + cos(t) * z, y + sin(t) * z * k); } }); for (let a = 0; a < 16; a++) line(g, 'rgba(240,235,210,0.35)', s * 0.0025, () => { g.moveTo(x, y); g.lineTo(x + cos(a / 16 * TAU) * q * 0.9, y + sin(a / 16 * TAU) * q * 0.9 * k); });
    }
    for (let i = 0; i < 4; i++) { const x = w * (0.14 + 0.24 * i + 0.08 * r()), y = h * (0.12 + 0.26 * r()), q = s * 0.075; line(g, '#48745a', s * 0.006, () => { g.moveTo(x, y); g.lineTo(x + s * 0.02, h); }); for (const [a, c] of [[-2.35, '#e6a3a0'], [-0.8, '#e6a3a0'], [-1.95, '#d9777a'], [-1.2, '#d9777a'], [-1.57, '#c95c64']]) leaf(g, c, x, y + q * 0.5, a, q * 1.7, q * 0.42); } grain(g, w, h, r, 0.09);
  };
  A.terraces = (g, w, h, L, r) => {      // fields that climb a hill
    const P = ['#e9d9a0', '#cfc06a', '#9fae58', '#6f9153', '#48754b', '#2f5a44', '#23463b']; ground(g, w, h, '#f0e5c8', r); disc(g, '#d9693f', w * 0.72, h * 0.13, min(w, h) * 0.07); const f = wander(r), q = wander(r), n = 15;
    for (let i = 0; i < n; i++) { const y = h * (0.2 + 0.8 * Math.pow(i / n, 1.25)), Y = x => { const u = x / h * 1.7; return y + h * 0.10 * f(u + i * 0.16) * (1 - i / n * 0.35) + h * 0.018 * q(u * 3 + i); }; fill(g, P[min(6, floor(i / n * 7 + r() * 0.8))], () => { g.moveTo(0, h); for (let x = 0; x <= w + 2; x += 2) g.lineTo(x, Y(x)); g.lineTo(w, h); }); line(g, 'rgba(250,244,220,0.55)', h * 0.005, () => { for (let x = 0; x <= w + 2; x += 2) g.lineTo(x, Y(x)); }); }
    grain(g, w, h, r, 0.10);
  };
  A.palms = (g, w, h, L, r) => {      // big leaves over each other, from edge to edge
    const s = min(w, h), P = ['#173c31', '#1f5240', '#2e6b4f', '#4a8560', '#7aa777', '#0f2c26'], N = 34 * max(1, w / h * 0.75); g.fillStyle = '#0d2620'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < N; i++) {
      const l = s * (0.4 + r() * 0.35), b = l * 0.17, c = P[min(5, floor(i / N * 4 + r() * 2.2))]; g.save(); g.translate(r() * w, r() * h); g.rotate(r() * TAU);
      if (i % 3) { fill(g, c, () => { g.moveTo(0, 0); g.bezierCurveTo(l * 0.2, -b * 1.5, l * 0.75, -b * 1.4, l, 0); g.bezierCurveTo(l * 0.75, b * 1.4, l * 0.2, b * 1.5, 0, 0); }); for (let k = 1; k < 12; k++) for (const q of [-1, 1]) line(g, 'rgba(0,0,0,0.16)', s * 0.003, () => { g.moveTo(l * k / 12.5, 0); g.lineTo(l * (k / 12.5 + 0.1), q * b * 1.05 * sin(Math.PI * min(1, k / 12 + 0.06))); }); line(g, 'rgba(220,235,190,0.4)', s * 0.005, () => { g.moveTo(0, 0); g.lineTo(l * 0.98, 0); }); }
      else for (let k = 0; k < 13; k++) for (const q of [-1, 1]) leaf(g, c, l * k / 13, 0, q * (1.15 - k * 0.055), l * 0.33 * sin(0.5 + k * 0.2), l * 0.022);
      g.restore();
    }
    grain(g, w, h, r, 0.08);
  };
  A.steam = (g, w, h, L, r) => {      // bowls in a row, steam over them
    const c = color(L, 'panel', '#b0382c'); ground(g, w, h, '#efe6d4', r); const n = max(3, Math.round(w / h * 2.4)), s = w / n;
    for (let i = 0; i < n; i++) { const x = (i + 0.5) * s, y = h * 0.72; fill(g, c, () => { g.moveTo(x - s * 0.36, y); g.lineTo(x + s * 0.36, y); g.quadraticCurveTo(x + s * 0.3, y + s * 0.34, x + s * 0.13, y + s * 0.38); g.lineTo(x - s * 0.13, y + s * 0.38); g.quadraticCurveTo(x - s * 0.3, y + s * 0.34, x - s * 0.36, y); }); g.lineCap = 'round'; for (let k = -1; k < 2; k++) line(g, rgba('#26262a', 0.8), s * 0.028, () => { const X = x + k * s * 0.17, a = s * 0.09 * (i % 2 ? 1 : -1); g.moveTo(X, y - s * 0.12); g.bezierCurveTo(X - a, y - s * 0.4, X + a, y - s * 0.62, X, y - s * (0.95 + 0.2 * r())); }); }
    grain(g, w, h, r, 0.10);
  };

  // ---- India, Persia, the Levant, Mexico
  A.stars = (g, w, h, L, r) => {      // eight-pointed stars and the crosses between them, glazed
    const c = color(L, 'panel', '#1f6f78'), n = 4, s = h / n, P = [c, mix(c, '#0b2740', 0.35), mix(c, '#ffffff', 0.22), mix(c, '#113a5c', 0.5)]; g.fillStyle = '#efe8d8'; g.fillRect(0, 0, w, h);
    for (let j = -1; j <= n; j++) for (let i = -1; i * s < w + s; i++) {
      const x = (i + 0.5) * s, y = (j + 0.5) * s, q = s * 0.5; fill(g, P[floor(r() * 4)], () => { for (let k = 0; k < 16; k++) { const a = k / 16 * TAU, z = k % 2 ? q * 0.765 : q * 0.985; g.lineTo(x + cos(a) * z, y + sin(a) * z); } });
      line(g, 'rgba(239,232,216,0.8)', s * 0.014, () => { for (let k = 0; k <= 8; k++) { const a = k * 3 / 8 * TAU; g.lineTo(x + cos(a) * q * 0.7, y + sin(a) * q * 0.7); } }); disc(g, '#e2b450', x, y, q * 0.16); fill(g, r() < 0.8 ? '#e9dcc0' : '#d8a23e', () => { for (let k = 0; k < 4; k++) { const a = k / 4 * TAU; g.lineTo(x + q + cos(a) * q * 0.24, y + q + sin(a) * q * 0.24); } });
    }
    grain(g, w, h, r, 0.05);
  };
  A.blocks = (g, w, h, L, r) => {      // cloth printed by hand from wooden blocks: a sprig, over and over, never quite in line
    const c = color(L, 'cloth', '#a63a2e'); ground(g, w, h, '#f1e7d3', r); const s = min(w, h) / 5;
    for (let j = -1; j * s * 0.9 < h + s; j++) for (let i = -1; i * s < w + s; i++) {
      const x = (i + (j & 1) * 0.5) * s + (r() - 0.5) * s * 0.05, y = j * s * 0.9 + (r() - 0.5) * s * 0.05; g.globalAlpha = 0.7 + r() * 0.3; line(g, '#2f5d50', s * 0.03, () => { g.moveTo(x, y + s * 0.4); g.quadraticCurveTo(x + s * 0.07, y + s * 0.1, x, y - s * 0.05); });
      for (const k of [-1, 1]) { leaf(g, '#2f5d50', x + s * 0.025, y + s * 0.24, -Math.PI / 2 + k * 1.05, s * 0.24, s * 0.05); leaf(g, '#2f5d50', x + s * 0.03, y + s * 0.1, -Math.PI / 2 + k * 0.9, s * 0.16, s * 0.035); } for (let k = 0; k < 7; k++) leaf(g, c, x, y - s * 0.12, k / 7 * TAU, s * 0.19, s * 0.05); disc(g, '#e0a93e', x, y - s * 0.12, s * 0.045); g.globalAlpha = 1;
    }
    weave(g, w, h, r, 0.05);
  };
  A.arches = (g, w, h, L, r) => {
    const c = color(L, 'panel', '#7c2f4a'), P = [mix(c, '#000000', 0.45), c, '#c5603d', '#e09a4c', '#f0c877', '#f7e6bd'], n = max(1, Math.round(w / h * 1.15)), s = w / n; g.fillStyle = P[0]; g.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) for (let k = 1; k < 6; k++) { const q = s * 0.5 * (1.0 - k * 0.15), x = (i + 0.5) * s, y = h * (0.42 + k * 0.035); fill(g, P[k], () => { g.moveTo(x - q, h); g.lineTo(x - q, y); g.quadraticCurveTo(x - q, y - q * 0.75, x, y - q * 1.25); g.quadraticCurveTo(x + q, y - q * 0.75, x + q, y); g.lineTo(x + q, h); }); }
    for (let i = 0; i < n; i++) disc(g, i % 2 ? '#c5603d' : P[1], (i + 0.5) * s, h * 0.66, s * 0.075); grain(g, w, h, r, 0.10);
  };
  A.agave = (g, w, h, L, r) => {      // a big agave, as if printed from cut linoleum
    const c = color(L, 'panel', '#1f5a52'); ground(g, w, h, '#f0e4cf', r); const s = min(w, h), n = 17; disc(g, '#d9693f', w * 0.68, h * 0.3, s * 0.2);
    for (const k of [...Array(n).keys()].sort((a, b) => abs(b - n / 2 + 0.5) - abs(a - n / 2 + 0.5))) {
      const a = -Math.PI * (0.04 + 0.92 * k / (n - 1)), l = s * (0.52 + 0.18 * sin(k * 2.1)), b = s * 0.05; g.save(); g.translate(w / 2 + cos(a) * s * 0.03, h * 0.84); g.rotate(a); fill(g, '#f0e4cf', () => { g.moveTo(0, -b * 1.15); g.quadraticCurveTo(l * 0.55, -b * 1.9, l * 1.03, 0); g.quadraticCurveTo(l * 0.55, b * 1.9, 0, b * 1.15); }); fill(g, k % 2 ? c : mix(c, '#000000', 0.25), () => { g.moveTo(0, -b); g.quadraticCurveTo(l * 0.55, -b * 1.7, l, 0); g.quadraticCurveTo(l * 0.55, b * 1.7, 0, b); });
      for (let i = -2; i <= 2; i++) line(g, 'rgba(240,228,207,0.75)', s * 0.0035, () => { g.moveTo(l * (0.12 + r() * 0.1), i * b * 0.3); g.lineTo(l * (0.62 + r() * 0.2), i * b * 0.2); }); g.restore();
    }
    fill(g, mix(c, '#000000', 0.35), () => g.rect(0, h * 0.84, w, h * 0.16)); for (let i = 0; i < 60; i++) line(g, 'rgba(240,228,207,0.5)', s * 0.003, () => { const x = r() * w, y = h * (0.86 + r() * 0.13); g.moveTo(x, y); g.lineTo(x + s * 0.05 * r(), y); }); grain(g, w, h, r, 0.12);
  };
  A.dunes = (g, w, h, L, r) => {
    ground(g, w, h, '#f6e8cb', r); disc(g, '#e2703a', w * 0.32, h * 0.3, min(w, h) * 0.13); ['#f3d9ae', '#eab67c', '#d98a55', '#b9583c', '#8a3a37', '#552a35'].forEach((c, i) => { const f = wander(r), y = h * (0.36 + i * 0.115); fill(g, c, () => { g.moveTo(0, h); for (let x = 0; x <= w + 2; x += 2) g.lineTo(x, y + h * 0.075 * f(x / h * 1.1 + i * 2)); g.lineTo(w, h); }); });
    const X = w * 0.74, Y = h * 0.86, s = h * 0.12; g.lineCap = 'round'; for (const [x, k] of [[X, 1], [X + s * 1.6, 0.62]]) { line(g, '#2f3a30', s * 0.3 * k, () => { g.moveTo(x, Y); g.lineTo(x, Y - s * 2.6 * k); }); line(g, '#2f3a30', s * 0.2 * k, () => { g.moveTo(x, Y - s * 1.1 * k); g.quadraticCurveTo(x - s * 0.7 * k, Y - s * 1.1 * k, x - s * 0.65 * k, Y - s * 1.9 * k); g.moveTo(x, Y - s * 0.8 * k); g.quadraticCurveTo(x + s * 0.7 * k, Y - s * 0.8 * k, x + s * 0.65 * k, Y - s * 1.5 * k); }); } grain(g, w, h, r, 0.10);
  };

  // ---- things to eat, flat and bold, for long walls: each is drawn round 0, 0, about 2 wide
  const RR = (g, x, y, w, h, q) => { q = min(q, w / 2, h / 2); g.moveTo(x + q, y); g.arcTo(x + w, y, x + w, y + h, q); g.arcTo(x + w, y + h, x, y + h, q); g.arcTo(x, y + h, x, y, q); g.arcTo(x, y, x + w, y, q); g.closePath(); };
  const F = {
    burger(g) { fill(g, '#d8893b', () => { g.moveTo(-0.9, -0.12); g.bezierCurveTo(-0.9, -0.95, 0.9, -0.95, 0.9, -0.12); g.closePath(); }); for (const [x, y] of [[-0.45, -0.45], [-0.1, -0.58], [0.3, -0.5], [0.05, -0.32], [0.52, -0.3], [-0.6, -0.25]]) fill(g, '#f8e7bf', () => g.ellipse(x, y, 0.055, 0.032, x, 0, TAU)); fill(g, '#6d9a3c', () => { g.moveTo(-0.98, -0.1); for (let i = 0; i <= 14; i++) g.lineTo(-0.98 + i * 0.14, i % 2 ? 0.08 : -0.02); g.lineTo(0.98, -0.1); }); fill(g, '#c9392c', () => RR(g, -0.86, -0.04, 1.72, 0.1, 0.05)); fill(g, '#5b2d1c', () => RR(g, -0.93, 0.08, 1.86, 0.25, 0.12)); fill(g, '#f2b62f', () => { g.moveTo(-0.9, 0.07); g.lineTo(0.9, 0.07); g.lineTo(0.55, 0.13); g.lineTo(0.3, 0.3); g.lineTo(0.05, 0.13); g.lineTo(-0.5, 0.12); }); fill(g, '#d8893b', () => RR(g, -0.88, 0.35, 1.76, 0.28, 0.13)); },
    fries(g) { for (let i = 0; i < 9; i++) { g.save(); g.translate(-0.48 + i * 0.12, 0.1); g.rotate((i - 4) * 0.055); fill(g, i % 2 ? '#f0b93a' : '#f7cf63', () => g.rect(-0.055, -0.9 - (i * 7 % 4) * 0.07, 0.11, 1.1)); g.restore(); } fill(g, '#d23b2d', () => { g.moveTo(-0.62, -0.12); g.quadraticCurveTo(0, 0.2, 0.62, -0.12); g.lineTo(0.46, 0.85); g.lineTo(-0.46, 0.85); }); fill(g, '#f7efe0', () => g.rect(-0.1, 0.14, 0.2, 0.7)); },
    drumstick(g) { g.rotate(-0.6); fill(g, '#f3e9d6', () => RR(g, 0.35, -0.09, 0.6, 0.18, 0.08)); disc(g, '#f3e9d6', 0.95, -0.1, 0.12); disc(g, '#f3e9d6', 0.95, 0.1, 0.12); fill(g, '#b5571f', () => { g.moveTo(0.5, -0.1); g.bezierCurveTo(0.1, -0.2, -0.1, -0.66, -0.55, -0.5); g.bezierCurveTo(-1.1, -0.28, -1.05, 0.42, -0.5, 0.5); g.bezierCurveTo(-0.05, 0.56, 0.1, 0.18, 0.5, 0.1); }); fill(g, '#d97e33', () => g.ellipse(-0.55, -0.15, 0.3, 0.2, -0.3, 0, TAU)); for (const [x, y] of [[-0.2, 0.1], [-0.6, 0.3], [-0.85, 0.05], [-0.3, -0.25]]) disc(g, '#8f3f14', x, y, 0.035); },
    sub(g) { fill(g, '#cf8f45', () => RR(g, -1, -0.38, 2, 0.4, 0.2)); for (let i = 0; i < 4; i++) line(g, '#a96a2b', 0.035, () => { g.moveTo(-0.6 + i * 0.38, -0.33); g.lineTo(-0.48 + i * 0.38, -0.12); }); fill(g, '#6d9a3c', () => { g.moveTo(-1, 0); for (let i = 0; i <= 16; i++) g.lineTo(-1 + i * 0.125, i % 2 ? 0.14 : 0.04); g.lineTo(1, 0); }); for (let i = 0; i < 6; i++) disc(g, '#c9392c', -0.75 + i * 0.3, 0.09, 0.1); fill(g, '#e9a7a0', () => RR(g, -0.96, 0.1, 1.92, 0.09, 0.04)); fill(g, '#f2c14a', () => RR(g, -0.9, 0.17, 1.8, 0.05, 0.02)); fill(g, '#cf8f45', () => RR(g, -1, 0.2, 2, 0.26, 0.13)); },
    slice(g) { fill(g, '#c98138', () => { g.moveTo(-0.85, -0.62); g.quadraticCurveTo(0, -1.05, 0.85, -0.62); g.lineTo(0.72, -0.38); g.quadraticCurveTo(0, -0.75, -0.72, -0.38); }); fill(g, '#f1b23c', () => { g.moveTo(-0.74, -0.42); g.quadraticCurveTo(0, -0.78, 0.74, -0.42); g.lineTo(0, 0.95); }); for (const [x, y] of [[-0.25, -0.3], [0.28, -0.22], [0.0, 0.18], [-0.05, 0.52]]) { disc(g, '#b8322a', x, y, 0.15 - y * 0.03); disc(g, '#cf5140', x - 0.03, y - 0.03, 0.09); } leaf(g, '#4d7f3a', 0.05, -0.1, 0.4, 0.25, 0.07); leaf(g, '#4d7f3a', -0.3, 0.05, 2.2, 0.2, 0.06); },
    taco(g) { for (let i = 0; i < 7; i++) disc(g, ['#6d9a3c', '#c9392c', '#f3ead2', '#7a3b1f'][i % 4], -0.66 + i * 0.22, -0.3 - 0.28 * sin((i + 0.5) / 7 * Math.PI), 0.19); fill(g, '#e8b44d', () => { g.moveTo(-0.98, 0.42); g.bezierCurveTo(-0.95, -0.72, 0.95, -0.72, 0.98, 0.42); g.closePath(); }); fill(g, '#d79a34', () => { g.moveTo(-0.98, 0.42); g.bezierCurveTo(-0.9, -0.45, 0.9, -0.45, 0.98, 0.42); g.closePath(); }); for (const [x, y] of [[-0.5, 0.1], [0.1, -0.1], [0.5, 0.2], [-0.1, 0.25]]) disc(g, '#c07f22', x, y, 0.045); },
    bowl(g) { for (const [c, x, y] of [['#ef7d57', -0.55, -0.2], ['#f4c95d', -0.2, -0.36], ['#8fb558', 0.18, -0.36], ['#f5efe0', 0.52, -0.2], ['#ef7d57', 0.3, -0.12], ['#b8d17a', -0.25, -0.1]]) disc(g, c, x, y, 0.27); for (let i = 0; i < 9; i++) disc(g, '#26302b', -0.6 + i * 0.15, -0.28 - (i * 5 % 3) * 0.05, 0.022); fill(g, '#2d5e6b', () => { g.moveTo(-0.95, -0.12); g.lineTo(0.95, -0.12); g.bezierCurveTo(0.9, 0.55, 0.5, 0.72, 0.3, 0.74); g.lineTo(-0.3, 0.74); g.bezierCurveTo(-0.5, 0.72, -0.9, 0.55, -0.95, -0.12); }); fill(g, '#f5efe0', () => RR(g, -0.9, 0.05, 1.8, 0.06, 0.03)); },
    avocado(g) { g.rotate(0.35); const s = k => { g.moveTo(0, -0.95 * k); g.bezierCurveTo(0.55 * k, -0.9 * k, 0.45 * k, -0.2 * k, 0.66 * k, 0.2 * k); g.bezierCurveTo(0.85 * k, 0.95 * k, -0.85 * k, 0.95 * k, -0.66 * k, 0.2 * k); g.bezierCurveTo(-0.45 * k, -0.2 * k, -0.55 * k, -0.9 * k, 0, -0.95 * k); }; fill(g, '#2e4a2a', () => s(1)); fill(g, '#a9c25a', () => s(0.9)); fill(g, '#e6e09a', () => s(0.76)); disc(g, '#7a4a26', 0, 0.28, 0.3); disc(g, '#96633a', -0.08, 0.2, 0.1); },
    tomato(g) { disc(g, '#c93a2b', 0, 0, 0.85); disc(g, '#e2654a', 0, 0, 0.74); for (let i = 0; i < 5; i++) { g.save(); g.rotate(i / 5 * TAU); fill(g, '#c93a2b', () => g.ellipse(0.42, 0, 0.24, 0.2, 0, 0, TAU)); for (const y of [-0.08, 0.08]) fill(g, '#f4d58a', () => g.ellipse(0.44, y, 0.05, 0.03, 0, 0, TAU)); g.restore(); } },
    greens(g) { for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * 0.36; leaf(g, i % 2 ? '#5f8f3e' : '#83ad54', 0, 0.7, a, 1.5 - abs(i - 4) * 0.12, 0.3); line(g, 'rgba(245,240,215,0.6)', 0.025, () => { g.moveTo(0, 0.7); g.lineTo(cos(a) * 1.2, 0.7 + sin(a) * 1.2); }); } },
    citrus(g, c = '#f0a02e') { disc(g, c, 0, 0, 0.9); disc(g, '#fbf0d6', 0, 0, 0.8); for (let i = 0; i < 9; i++) { g.save(); g.rotate(i / 9 * TAU); fill(g, mix(c, '#ffffff', 0.18), () => { g.moveTo(0.08, 0); g.lineTo(0.7, -0.2); g.quadraticCurveTo(0.78, 0, 0.7, 0.2); }); g.restore(); } },
    cone(g) { fill(g, '#d99a4e', () => { g.moveTo(-0.46, 0.0); g.lineTo(0.46, 0.0); g.lineTo(0, 1); }); for (let i = -1; i < 2; i++) line(g, '#b87a34', 0.022, () => { g.moveTo(-0.24 + i * 0.2, 0.02); g.lineTo(i * 0.1 + 0.1, 0.6); g.moveTo(0.24 + i * 0.2, 0.02); g.lineTo(i * 0.1 - 0.1, 0.6); }); disc(g, '#f3b6c0', -0.24, -0.12, 0.38); disc(g, '#f7ead2', 0.24, -0.12, 0.38); disc(g, '#a8d5c2', 0, -0.52, 0.4); disc(g, '#c9392c', 0.05, -0.95, 0.11); },
    cup(g) { fill(g, '#f5efe4', () => { g.moveTo(-0.5, -0.5); g.lineTo(0.5, -0.5); g.lineTo(0.36, 0.95); g.lineTo(-0.36, 0.95); }); fill(g, '#d9b48a', () => { g.moveTo(-0.45, -0.28); g.lineTo(0.45, -0.28); g.lineTo(0.33, 0.9); g.lineTo(-0.33, 0.9); }); for (let i = 0; i < 14; i++) disc(g, '#2d1b14', -0.26 + (i % 5) * 0.13 + (floor(i / 5) % 2) * 0.05, 0.8 - floor(i / 5) * 0.13, 0.062); fill(g, '#ffffff', () => RR(g, -0.56, -0.6, 1.12, 0.12, 0.05)); g.save(); g.rotate(0.14); fill(g, '#e2574c', () => g.rect(-0.03, -1.05, 0.11, 0.5)); g.restore(); },
    berry(g) { fill(g, '#d43a3f', () => { g.moveTo(-0.6, -0.35); g.bezierCurveTo(-0.7, 0.3, -0.25, 0.8, 0, 0.92); g.bezierCurveTo(0.25, 0.8, 0.7, 0.3, 0.6, -0.35); g.bezierCurveTo(0.4, -0.6, -0.4, -0.6, -0.6, -0.35); }); for (let i = 0; i < 13; i++) fill(g, '#f6d98c', () => g.ellipse(-0.4 + (i * 0.27) % 0.85, -0.25 + floor(i / 3.2) * 0.24, 0.028, 0.045, 0, 0, TAU)); for (let i = 0; i < 6; i++) leaf(g, '#4d7f3a', 0, -0.45, -Math.PI / 2 + (i - 2.5) * 0.62, 0.36, 0.1); },
  };
  // a long wall of them, large, turned this way and that, some cut off by the edge; behind them two flat colors
  const mural = (list, k = 1) => (g, w, h, L, r) => {
    const a = color(L, 'panel', '#d2452f'), b = mix(a, '#ffffff', 0.12), s = h * 0.27 * k, st = s * 2.35, q = wander(r); let n = floor(r() * list.length); ground(g, w, h, a, r, 0.05); fill(g, b, () => { g.moveTo(0, h); for (let x = 0; x <= w + 3; x += 3) g.lineTo(x, h * (0.55 + 0.22 * q(x / h * 0.8))); g.lineTo(w, h); });
    for (let j = 0; j * st * 0.8 < h + s; j++) for (let i = -1; i * st < w + st; i++) { const f = list[n++ % list.length]; g.save(); g.translate((i + (j % 2) * 0.5 + 0.35 + (r() - 0.5) * 0.12) * st, h * 0.16 + j * st * 0.8 + (r() - 0.5) * s * 0.2); g.rotate((r() - 0.5) * 0.7); g.scale(s, s); F[f](g); g.restore(); }
    grain(g, w, h, r, 0.07);
  };
  // paper for the back of a cupboard: small cones and bars on sticks in rows (the picture is 1.2 m high)
  A.conepaper = (g, w, h, L, r) => {
    ground(g, w, h, '#f3f2ed', r, 0.02); const u = h / 1.2, c = color(L, 'accent', '#7f8f55');
    for (let j = 0; j < 6; j++) for (let i = -1; i * 0.3 * u < w + u; i++) {
      const x = (i + (j % 2) * 0.5 + 0.2) * 0.3 * u, y = (j + 0.32) * 0.235 * u, s = 0.045 * u;
      if ((i + j) % 2) { fill(g, c, () => poly(g, [[x - s * 0.62, y], [x + s * 0.62, y], [x, y + s * 1.25]])); for (const k of [-0.28, 0.12, 0.52]) line(g, '#f3f2ed', s * 0.07, () => { g.moveTo(x + s * (k - 0.5), y + s * 0.02); g.lineTo(x + s * (k + 0.16), y + s * 0.95); g.moveTo(x - s * (k - 0.5), y + s * 0.02); g.lineTo(x - s * (k + 0.16), y + s * 0.95); }); disc(g, c, x - s * 0.3, y - s * 0.22, s * 0.36); disc(g, c, x + s * 0.3, y - s * 0.22, s * 0.36); disc(g, c, x, y - s * 0.62, s * 0.36); }
      else { fill(g, c, () => { g.moveTo(x - s * 0.42, y + s * 0.6); g.lineTo(x - s * 0.42, y - s * 0.5); g.arc(x, y - s * 0.5, s * 0.42, Math.PI, 0); g.lineTo(x + s * 0.42, y + s * 0.6); }); g.fillRect(x - s * 0.11, y + s * 0.6, s * 0.22, s * 0.55); }
    }
  };
  Object.assign(A, { wall_burger: mural(['burger', 'fries', 'tomato']), wall_chicken: mural(['drumstick', 'fries', 'drumstick']), wall_bowls: mural(['bowl', 'avocado', 'citrus']), wall_greens: mural(['greens', 'tomato', 'avocado', 'citrus']), wall_subs: mural(['sub', 'tomato', 'greens'], 1.05), wall_slices: mural(['slice', 'tomato', 'slice']), wall_tacos: mural(['taco', 'citrus', 'avocado']), wall_cones: mural(['cone', 'berry', 'cone', 'citrus']), wall_cups: mural(['cup', 'citrus', 'cup', 'berry']), wall_fruit: mural(['citrus', 'berry', 'avocado', 'citrus']) });
  for (const k in F) A['one_' + k] = (g, w, h, L, r) => { ground(g, w, h, color(L, 'wall2', '#f3ead6'), r); g.save(); g.translate(w / 2, h * 0.5); const s = min(w, h) * 0.36; g.scale(s, s); F[k](g); g.restore(); grain(g, w, h, r, 0.08); };      // one of them alone, as a poster
  A.drips = (g, w, h, L, r) => {      // ice cream that runs down in bands
    const P = ['#f7ead2', color(L, 'panel', '#f0a9b4'), '#a8d5c2', '#f6d27a', '#8c5a3c']; g.fillStyle = '#f3efe6'; g.fillRect(0, 0, w, h);
    for (let i = 4; i >= 0; i--) { const y = h * (0.17 + i * 0.165), n = Math.round(w / h * 5), s = w / n; g.fillStyle = P[i]; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, y); for (let k = 0; k < n; k++) { const x = k * s, l = h * (0.03 + r() * r() * 0.15); g.lineTo(x + s * 0.12, y); g.lineTo(x + s * 0.12, y + l); g.arc(x + s * 0.34, y + l, s * 0.22, Math.PI, 0, true); g.lineTo(x + s * 0.56, y); g.arc(x + s * 0.8, y, s * 0.2, Math.PI, 0); } g.lineTo(w, y); g.lineTo(w, 0); g.fill(); }
    grain(g, w, h, r, 0.05);
  };
  A.pearls = (g, w, h, L, r) => { const G = g.createLinearGradient(0, 0, 0, h); G.addColorStop(0, '#f2e3cd'); G.addColorStop(0.5, '#dcb88e'); G.addColorStop(1, '#a8734a'); g.fillStyle = G; g.fillRect(0, 0, w, h); const s = h * 0.075; for (let i = 0; i < 90 * w / h; i++) { const y = h * (1 - r() * r() * 0.95), x = r() * w, q = s * (0.6 + r() * 0.5), B = g.createRadialGradient(x - q * 0.35, y - q * 0.4, q * 0.05, x, y, q); B.addColorStop(0, '#8a5a40'); B.addColorStop(0.35, '#3d2218'); B.addColorStop(1, '#1d0f0a'); disc(g, B, x, y, q); } grain(g, w, h, r, 0.05); };
  // a small plate beside a door: two people
  A.restroom = (g, w, h) => { g.fillStyle = '#23211f'; g.fillRect(0, 0, w, h); const s = min(w, h), c = '#e9e2d2'; for (const k of [-1, 1]) { const x = w / 2 + k * s * 0.21; disc(g, c, x, h * 0.24, s * 0.075); if (k < 0) fill(g, c, () => RR(g, x - s * 0.1, h * 0.35, s * 0.2, s * 0.28, s * 0.03)); else fill(g, c, () => { g.moveTo(x - s * 0.05, h * 0.35); g.lineTo(x + s * 0.05, h * 0.35); g.lineTo(x + s * 0.14, h * 0.67); g.lineTo(x - s * 0.14, h * 0.67); }); g.fillStyle = c; g.fillRect(x - s * 0.06, h * 0.6, s * 0.05, s * 0.24); g.fillRect(x + s * 0.01, h * 0.6, s * 0.05, s * 0.24); } g.fillRect(w / 2 - s * 0.006, h * 0.2, s * 0.012, h * 0.62); };
})();
