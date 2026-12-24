// Paul Marioni's Woven Light: the glass wall at the back of the north platform. On clear panes lie broad ribbons of thin raised lines, upright and level, over and under each other like a basket; one sees the town through them in stripes.
// Ours has the same place, length, frames and weave; how the lines run is our own. The platform climbs toward the east, and all of it climbs along (its middle is 0, 0; the two houses of the station stand in the gap).
work('bel_st_woven_light', { at: [530.6, 59.335, 180.2], own: 1, y: 4.27, title: 'Woven Light', by: 'Paul Marioni, 2023', place: 'Bellevue Downtown Station, north platform', car: 0, plate: 0 }, s => {
  const UP = 0.04907, W = 1.74, PARTS = [[-26.18, 36], [53.7, 2]], ROWS = [[0.17, 1.30], [1.42, 2.50]], near = !s.l, far = s.l > 1, lift = x => UP * x;
  // a bar along the wall between two heights, and an upright one
  const along = (x0, x1, y0, y1, z, all) => { const n = Math.max(1, Math.round((x1 - x0) / [2 * W, 4 * W, 40][s.l])); for (let i = 0; i < n; i++) { const a = x0 + (x1 - x0) * i / n, b = x0 + (x1 - x0) * (i + 1) / n, p = (x, y, z) => [x, y + lift(x), z]; s.face(p(a, y0, z), p(b, y0, z), p(b, y1, z), p(a, y1, z)).face(p(b, y0, -z), p(a, y0, -z), p(a, y1, -z), p(b, y1, -z)); if (all) s.face(p(a, y1, z), p(b, y1, z), p(b, y1, -z), p(a, y1, -z)).face(p(a, y0, -z), p(b, y0, -z), p(b, y0, z), p(a, y0, z)); } };
  const post = (x, w, z, all) => { const y0 = lift(x) - 0.02, y1 = lift(x) + 2.62; s.face([x - w, y0, z], [x + w, y0, z], [x + w, y1, z], [x - w, y1, z]).face([x + w, y0, -z], [x - w, y0, -z], [x - w, y1, -z], [x + w, y1, -z]); if (all) s.face([x + w, y0, z], [x + w, y0, -z], [x + w, y1, -z], [x + w, y1, z]).face([x - w, y0, -z], [x - w, y0, z], [x - w, y1, z], [x - w, y1, -z]).face([x - w, y1, z], [x + w, y1, z], [x + w, y1, -z], [x - w, y1, -z]); };
  for (const [x0, n] of PARTS) {
    const x1 = x0 + n * W, bars = [[0.05, 0.17], [1.30, 1.42], [2.50, 2.62]]; s.paint('#a3abb6', { r: 0.42, k: 0.25 }); for (const [a, b] of bars) along(x0, x1, a, b, 0.045, !far); for (let i = 0; i <= n; i += far ? 6 : 1) post(x0 + i * W, 0.06, 0.05, !far); if (near) { s.paint('#15171a', { r: 0.6 }); for (const [a, b] of bars) along(x0, x1, a - 0.014, b + 0.014, 0.030); for (let i = 0; i <= n; i++) post(x0 + i * W, 0.074, 0.032); }
    // the panes: clear, and on them the weave. At each crossing lies one piece of ribbon, by turns upright and level, as long as it shows between those that go over it
    const P = W / 4, B = 0.262, L = 2 * P - B; for (const [r, [ya, yb]] of ROWS.entries()) {
      if (far) { s.paint('#dde4e6', { r: 0.12, glass: 0.42 }); const p = (x, y) => [x, y + lift(x), 0]; s.face(p(x0, ya), p(x1, ya), p(x1, yb), p(x0, yb)); continue; }
      for (let i = 0; i < n; i++) {
        const a = x0 + i * W + 0.06, b = a + W - 0.12, sq = (x, y, X, Y, z, uv) => { const q = [[x, y], [X, y], [X, Y], [x, Y]].map(([u, v], k) => s.v([u, v + lift(u), z], [0, 0, 1], ...uv[k])); s.quad(...q); };
        if (!near) { s.picture({ part: 'weave', r: 0.10, glass: 0.50 }); const o = i % 2 / 2; sq(a, ya, b, yb, 0, [[o + 0.02, r / 2 + 0.01], [o + 0.48, r / 2 + 0.01], [o + 0.48, r / 2 + 0.49], [o + 0.02, r / 2 + 0.49]]); continue; }
        s.on('glass_clear'); sq(a, ya, b, yb, 0, [[0, 0], [1, 0], [1, 1], [0, 1]]); s.picture({ part: 'ribbon', r: 0.07, glass: 0.58 }); s.ao = 1;
        for (let u = -1; u < 5; u++) for (let v = 0; v < 6; v++) {
          const c = i % 2 * 4 + u, up = (c + v + 16) % 2 === 0, h = (k, m) => (Math.sin((c + 16) % 8 * 12.9 + v * 78.2 + k * 37.7 + r * 5.1) * 43758.5 % 1) * m, mx = a - 0.06 + (u + 0.5) * P + h(1, 0.010), my = 0.10 + (v + 0.5) * P + h(2, 0.010), hx = (up ? B : L) / 2, hy = (up ? L : B) / 2, X0 = Math.max(a, mx - hx), X1 = Math.min(b, mx + hx), Y0 = Math.max(ya, my - hy), Y1 = Math.min(yb, my + hy); if (X1 - X0 < 0.02 || Y1 - Y0 < 0.02) continue;
          const f = (c + v * 3) % 4, uv = (x, y) => { let p = (x - mx) / 2 / hx + 0.5, q = (y - my) / 2 / hy + 0.5; if (!up) [p, q] = [q, p]; if (f & 1) p = 1 - p; if (f & 2) q = 1 - q; return [p, q]; }; sq(X0, Y0, X1, Y1, 0.004, [uv(X0, Y0), uv(X1, Y0), uv(X1, Y1), uv(X0, Y1)]);
        }
        s.ao = -1;
      }
    }
  }
});
