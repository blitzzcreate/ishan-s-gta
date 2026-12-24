// One of the bronze stones of West Main, where the plaza meets the green bed, a drop: a low round knob in its fat end, hardly higher than the rim, a deep ring round it like a moat, and a smooth slope down to the tip: place, size and polished bronze are those of the eight that lie there in life; its plan and what swells and sinks on it are our own.
work('bel_groves_stones_4', { own: 1, at: [-39.5, -438.8, 70], title: 'Groves and Stones', by: 'Julian Watts, 2023', plate: 0, place: 'West Main, where the plaza meets the green bed', was: 'art 17', round: [[-0.46, -0.20, 0.46, 0.66, 0.5], [-0.22, -0.68, 0.30, -0.20, 0.3]], lamps: [[0.6, 0.25, 1.6, '#ffd6a0', 0.8, 5]] }, s => {
  const G = require('./works/bellevue/_groves.js')(s, { body, noise, loop, line }), { ridge, step, bump } = G;
  const K = [0.00, 0.22], r = (x, z) => Math.hypot(x - K[0], z - K[1]);
  G({ spine: [[0.00, 0.20, 0.55], [0.01, -0.08, 0.46], [0.05, -0.38, 0.29], [0.12, -0.60, 0.15], [0.14, -0.68, 0.08]], high: (x, z) => 0.150 + 0.300 * step(-0.74, 0.04, z) + 0.010 * bump(r(x, z) - 0.43, 0.09) - 0.130 * bump(r(x, z) - 0.280, 0.080), rim: 0.24, cell: 0.054, fine: 2, seed: 33,
    knobs: [{ c: [K[0], 0.335, K[1]], r: [0.205, 0.165, 0.195], turn: [6, 0, -5], k: 0.040 }] });
});
