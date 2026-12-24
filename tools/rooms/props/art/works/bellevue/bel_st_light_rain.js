// Paul Marioni's Light Rain: the glass wall at the back of the south platform, milky, with a skin like hammered ice; all over it stand out drops of clear glass, long ones with a thin tail and round ones, never in rows. Ours has the same place,
// length, frames and kinds of drops; where each drop sits is our own. The platform climbs toward the east (here: to the left), and all of it climbs along (its middle is 0, 0; the two houses of the station stand in the gap).
work('bel_st_light_rain', { at: [530.6, 43.235, 0.4], own: 1, y: 4.27, title: 'Light Rain', by: 'Paul Marioni, 2023', place: 'Bellevue Downtown Station, south platform', car: 0, plate: 0 }, s => {
  const UP = -0.04907, W = 1.74, PARTS = [[57.5 - 54 * 1.74, 36], [-57.18, 2]], ROWS = [[0.17, 1.30], [1.42, 2.50]], near = !s.l, far = s.l > 1, lift = x => UP * x;
  // a bar along the wall between two heights, and an upright one
  const along = (x0, x1, y0, y1, z, all) => { const n = Math.max(1, Math.round((x1 - x0) / [2 * W, 4 * W, 40][s.l])); for (let i = 0; i < n; i++) { const a = x0 + (x1 - x0) * i / n, b = x0 + (x1 - x0) * (i + 1) / n, p = (x, y, z) => [x, y + lift(x), z]; s.face(p(a, y0, z), p(b, y0, z), p(b, y1, z), p(a, y1, z)).face(p(b, y0, -z), p(a, y0, -z), p(a, y1, -z), p(b, y1, -z)); if (all) s.face(p(a, y1, z), p(b, y1, z), p(b, y1, -z), p(a, y1, -z)).face(p(a, y0, -z), p(b, y0, -z), p(b, y0, z), p(a, y0, z)); } };
  const post = (x, w, z, all) => { const y0 = lift(x) - 0.02, y1 = lift(x) + 2.62; s.face([x - w, y0, z], [x + w, y0, z], [x + w, y1, z], [x - w, y1, z]).face([x + w, y0, -z], [x - w, y0, -z], [x - w, y1, -z], [x + w, y1, -z]); if (all) s.face([x + w, y0, z], [x + w, y0, -z], [x + w, y1, -z], [x + w, y1, z]).face([x - w, y0, -z], [x - w, y0, z], [x - w, y1, z], [x - w, y1, -z]).face([x - w, y1, z], [x + w, y1, z], [x + w, y1, -z], [x - w, y1, -z]); };
  for (const [x0, n] of PARTS) {
    const x1 = x0 + n * W, bars = [[0.05, 0.17], [1.30, 1.42], [2.50, 2.62]]; s.paint('#a3abb6', { r: 0.42, k: 0.25 }); for (const [a, b] of bars) along(x0, x1, a, b, 0.045, !far); for (let i = 0; i <= n; i += far ? 6 : 1) post(x0 + i * W, 0.06, 0.05, !far); if (near) { s.paint('#15171a', { r: 0.6 }); for (const [a, b] of bars) along(x0, x1, a - 0.014, b + 0.014, 0.030); for (let i = 0; i <= n; i++) post(x0 + i * W, 0.074, 0.032); }
    // the panes: each shows a window of its own of the same sheet of rain
    for (const [r, [ya, yb]] of ROWS.entries()) {
      if (far) { s.paint('#e6eaeb', { r: 0.35, glass: 0.88, glow: 0.22 }); const p = (x, y) => [x, y + lift(x), 0]; s.face(p(x0, ya), p(x1, ya), p(x1, yb), p(x0, yb)); continue; }
      s.picture({ part: 'rain', r: 0.20, glass: 0.88, glow: 0.24 }); s.ao = 1; for (let i = 0; i < n; i++) {
        const a = x0 + i * W + 0.06, b = a + W - 0.12, k = (i * 2 + r * 3) % 8, U0 = 0.005 + (k % 4) * 0.085, V0 = 0.005 + ((k * 3) % 5) * 0.058, U1 = U0 + 1.62 / 2.2, V1 = V0 + (yb - ya) / 1.5, m = k > 3, q = [[a, ya], [b, ya], [b, yb], [a, yb]].map(([x, y], j) => s.v([x, y + lift(x), 0], [0, 0, 1], (j === 1 || j === 2) !== m ? U1 : U0, j > 1 ? V1 : V0)); s.quad(...q);
      }
      s.ao = -1;
    }
  }
});
