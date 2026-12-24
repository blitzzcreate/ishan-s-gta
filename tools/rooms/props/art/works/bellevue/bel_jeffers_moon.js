// A small ball painted like old paper, on a stand like a teacher's globe, as high as one can reach, 57 m from its Earth. (Our own version: same place, size, colors and idea. Form and arrangement are ours: the ball turns in a whole ring held by a second one, on three thin legs that wind round each other and open like fingers, with a crank to turn it; its axis leans far over; the writing runs once round it on a slant, in small letters and in our own words.)
const { ball, band, legs, frame, add, crs, nor, dot } = require('./works/bellevue/_tellurion.js');
work('bel_jeffers_moon', { at: [306.0, 111.0, 0], title: 'The Moon, the Earth and Us (the Moon)', by: 'Oliver Jeffers, 2026', place: 'The Meadow, 110th Avenue NE', round: [[-0.30, -0.30, 0.30, 0.30, 1.0]] }, s => {
  const C = [0, 2.20, 0], R = 0.26, A = nor([0.60, 0.70, 0.42]), M = nor(add(frame(A)[0].map(v => v * 0.62), frame(A)[1], 0.78)), H = nor([-0.20, 1, 0.14]), Rm = 0.292, Rh = 0.325, steel = () => s.paint('#83858a', { r: 0.46, k: 0.7, skin: 'cast' });
  s.picture({ r: 0.75 }); ball(s, C, R, A, 0, 30, 16);
  steel(); band(s, C, M, Rm, 0.030, 0.010, 40); band(s, C, H, Rh, 0.012, 0.032, 40);
  const d = nor(crs(M, H)); for (const k of [1, -1]) { s.rod([add(C, d, k * (Rm - 0.004)), add(C, d, k * (Rh + 0.026))], 0.010, 6); s.rod([add(C, A, k * R * 0.97), add(C, A, k * (Rm + 0.034))], [0.015, 0.011], 6); s.rod([add(C, A, k * (R + 0.006)), add(C, A, k * (R + 0.018))], 0.027, 8); }
  // three legs: apart on the ground, together at the height of a hand, open again round the ball
  const [e, f] = frame(H), ends = [0, 1, 2].map(k => { const a0 = (90 + 120 * k + 265) * Math.PI / 180, g = [Math.cos(a0), 0, Math.sin(a0)], q = nor(add(e.map(v => v * dot(g, e)), f, dot(g, f))); return add(add(C, q, Rh), H, -0.006); });
  legs(s, [[0.335, 0.012, 0], [0.20, 0.30, 6], [0.075, 0.72, 25], [0.030, 1.02, 70], [0.027, 1.32, 165], [0.034, 1.60, 235], [0.125, 1.80, 258], [0.262, 1.965, 264]], ends, [0.017, 0.0165, 0.016, 0.015, 0.015, 0.015, 0.014, 0.013, 0.011], 5, 3, 90);
  for (let k = 0; k < 3; k++) { const a = (90 + 120 * k) * Math.PI / 180; s.lathe([[0.050, 0], [0.050, 0.012], [0, 0.014]], 10, { x: Math.cos(a) * 0.335, z: Math.sin(a) * 0.335 }); }
  s.lathe([[0.040, 1.16], [0.048, 1.165], [0.048, 1.195], [0.040, 1.20]], 9);      // the clamp that holds them together
  // the shaft from the lower end of the axis down to the crank, the crank with its worn wooden knob
  const p = add(C, A, -(Rm + 0.034)); s.rod([p, add(p, [0.010, -0.055, 0.010]), [-0.120, 1.66, -0.080], [-0.070, 1.215, -0.045]], 0.0070, 5, false, 3); s.box(-0.092, 1.155, -0.071, -0.048, 1.215, -0.019, 0.005); s.rod([[-0.090, 1.185, -0.045], [-0.140, 1.185, -0.045], [-0.142, 1.118, 0.050], [-0.158, 1.118, 0.050]], [0.010, 0.010, 0.009, 0.007], 5);
  s.paint('#a5652a', { r: 0.42, skin: 'wood' }); s.at(-0.156, 1.118, 0.050, 0, s => s.lathe([[0, 0], [0.013, 0.002], [0.018, 0.020], [0.017, 0.048], [0.010, 0.062], [0, 0.065]], 8), 0, 90);
});
