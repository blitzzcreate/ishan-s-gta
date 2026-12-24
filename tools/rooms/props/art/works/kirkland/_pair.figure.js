// a sailor who has gone down on one knee with open arms (the boy who runs into them is built by the work), and his wife behind the boy: one hand on his shoulder, the other at her heart (folk's figures; this pose by Kirkland's art agent)
// Each is told as one stands before it: x to the right, y up, z toward one; put() sets it down at x, z and turns it (degrees: 0 to the front, 90 to the right)
const put = (x, z, turn, q) => { const a = turn * Math.PI / 180, c = Math.cos(a), n = Math.sin(a), d = p => [+(p[0] * c + p[2] * n).toFixed(4), p[1], +(p[2] * c - p[0] * n).toFixed(4)], at = p => { const v = d(p); return [+(v[0] + x).toFixed(4), v[1], +(v[2] + z).toFixed(4)]; }; return Object.assign({}, q, { turn, hip: at(q.hip), neck: at(q.neck), face: Object.assign({}, q.face, { look: d(q.face.look) }), arms: q.arms.map(l => l.map(at)), legs: q.legs.map(l => l.map(at)), hands: q.hands.map(h => Object.assign({}, h, { to: d(h.to), palm: d(h.palm) })) }); };
module.exports = { figures: [
  put(-0.160, -0.020, 72, { tall: 1.80, look: { frame: 1, build: 0.42, age: 0.25, hair: 'short', top: 'longtee', legs: 'wide', shoes: 'dress', hat: 'none' }, folds: { legs: 'wide', deep: 1.3, seed: 5 },
    hip: [0, 0.515, -0.060], neck: [0, 1.030, 0.070], sits: 0.25, face: { look: [0.05, -0.28, 0.95], tilt: 6, shut: 1, smile: 0.7 },
    arms: [[[-0.190, 0.955, 0.050], [-0.370, 0.850, 0.240], [-0.220, 0.840, 0.470]], [[0.190, 0.955, 0.050], [0.360, 0.830, 0.250], [0.200, 0.760, 0.470]]],
    hands: [{ to: [0.35, 0.10, 0.93], palm: [0.93, 0, -0.35], curl: 0.22, spread: 0.3 }, { to: [-0.35, 0.05, 0.93], palm: [-0.93, 0, -0.35], curl: 0.22, spread: 0.3 }],
    legs: [[[-0.110, 0.065, 0.020], [-0.030, 0.085, -0.340], [-0.010, 0.054, -0.426]], [[0.140, 0.495, 0.350], [0.130, 0.090, 0.310], [0.140, 0.035, 0.430]]] }),
  put(0.330, -0.300, -75, { tall: 1.62, look: { frame: 0, build: 0.38, age: 0.2, hair: 'bun', top: 'dress', legs: 'shorts', socks: 'none', shoes: 'heels', hat: 'none' }, folds: { skirt: 'full', deep: 1.3, seed: 9 },
    hip: [0, 0.875, 0], neck: [0, 1.315, 0.055], sits: 0.6, face: { look: [0.234, -0.25, 0.477], tilt: -8, smile: 0.7 },
    arms: [[[-0.155, 1.235, 0.030], [-0.190, 1.090, 0.230], [-0.040, 1.105, 0.425]], [[0.155, 1.235, 0.030], [0.215, 1.000, 0.090], [0.055, 1.135, 0.175]]],
    hands: [{ to: [0.05, -0.18, 0.98], palm: [0.05, -0.98, -0.18], curl: 0.24, spread: 0.25 }, { to: [-0.55, 0.75, 0.20], palm: [-0.10, -0.10, -1], curl: 0.30, spread: 0.3 }],
    legs: [[[-0.060, 0.460, 0.050], [-0.070, 0.110, 0.000], [-0.080, 0.035, 0.110]], [[0.060, 0.455, 0.100], [0.055, 0.190, -0.070], [0.055, 0.055, 0.030]]] }) ] };
