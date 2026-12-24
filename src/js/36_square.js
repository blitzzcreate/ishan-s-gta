// =====================================================================================
// Bellevue Square from outside, side by side as photographs show it: what each wall of its outline is made of and how high it goes, the roof with its glass gables, what stands before the walls, the bridges to its garages, and those garages. All of it is only to be
// looked at: what one runs into is the outline on the map, as with every house. Built by 40_square.js.
// Where: in the hall's own meters (data/mall.json): x to the right (east), y to the north, from the middle of the opening over the center court. at(x, y) is that spot in the town. How high: walls and what stands before them from the sidewalk; the roofs with glass
// in them (z) from the floor of the center court like everything in the hall: `up` more than from the sidewalk.
// The corners of the outline have numbers, 0 to 72, round against the clock from Nordstrom's corner on NE 8th St; wall n goes from corner n to the next. (guess): no photograph has told it yet, only the plan and what stands beside it.
// =====================================================================================
const BELSQ = {
  id: '29234887', x: -369.0, z: 90.13, h: -0.019458, up: -0.43,
  at(x, y) { const c = Math.cos(this.h), s = Math.sin(this.h); return [this.x + x * c + y * s, this.z - x * s + y * c]; },
  // what of it stops somebody on foot (87_square.js), as lines [x, y, x, y, up to what height]: the posts of the porches, a stair, steel posts along a curb, tubs and beds of stone, piers, the foot of a mast. Cars pass it, as they do the posts of every awning
  standing() {
    const L = [], post = (x, y, r = 0.1, top = 3) => L.push([x - r, y, x + r, y, top], [x, y - r, x, y + r, top]), rect = (x0, x1, y0, y1, top = 3) => L.push([x0, y0, x1, y0, top], [x1, y0, x1, y1, top], [x1, y1, x0, y1, top], [x0, y1, x0, y0, top]);
    for (const p of this.porches) {
      const [x, y0, y1] = p.at, xf = x - p.out; if (p.doors) L.push([xf + 0.3, y0, xf + 0.3, y1, 3], [xf, y0 + 0.3, x, y0 + 0.3, 3], [xf, y1 - 0.3, x, y1 - 0.3, 3]); if (p.foot) continue;
      if (p.box) { const d = p.box.door, e = xf + 0.12; L.push([e, y0, e, d - 1.1, 3], [e, d + 1.1, e, y1, 3], [e, y0 + 0.1, x, y0 + 0.1, 3], [e, y1 - 0.1, p.box.side, y1 - 0.1, 3]); } else for (const y of [y0 + 0.28, y1 - 0.28]) { post(xf + 0.27, y, 0.28); if (p.out > 5) post(x - 0.45, y, 0.25); } if (p.floor) for (const t of [0.3, 0.68]) post(xf + 0.72, p.floor[0] + (p.floor[1] - p.floor[0]) * t, 0.22);
      if (p.stair) rect(x - 9.6, x - 0.4, ...p.stair); if (p.lean) post(x - 2.75, p.lean[1] - 0.25, 0.15); if (p.posts) for (let i = 0; i < p.posts; i++) post(-107, 51.6 + i * 2, 0.13, 0.93);
    }
    const w = this.way, n = Math.round((w.y[1] - w.y[0]) / 3.2); for (let i = 0; i <= n; i++) for (const x of [w.x[0] + 0.1, w.x[1] - 0.1]) post(x, w.y[0] + (w.y[1] - w.y[0]) * i / n, 0.06); L.push([w.sign[0], w.sign[1] - 0.75, w.sign[0], w.sign[1] + 0.75, 2.5]);
    for (const [x, y] of this.corner.posts) post(x, y, 0.4); for (const b of this.court.beds) rect(...b, 0.62); for (const [x, y] of [...this.court.tubs, [-97.2, 63.2], [-97, 58.4], [-96.2, 68.4]]) post(x, y, 0.4, 0.8);
    const q = this.lodge.timber, m = (q.y[0] + q.y[1]) / 2; for (const y of [m - 1.75, m + 1.75]) rect(q.x, q.x + 1.1, y - 0.55, y + 0.55); post(155.5, 121.85, 0.45); rect(...this.valet.at); const s = this.stair; rect(s.x[0], s.x[2], s.y[3], s.y[0]); for (const [x, y] of this.trees) post(x, y, 0.12); return L;
  },
  // ----------------------------------------------------------------------------- its parts, each as high as it is. ring: corners of the outline (numbers) and others inside it ([x, y]). edge: what stands on each side of the ring, one after the other (*3: three of
  // them): o the outer wall (o46: a piece of that one), n nothing, because the neighbor is higher, a number: a wall on the lower roof beside it, from that height up (made as told after the colon). top: of the wall; roof: of the roof behind it
  parts: [
    { n: 'nordstrom', ring: [0, 1, 2, 3, 4, 5, [-45.9, 136.6], [-45.9, 127.6], 71, 72], edge: 'o*5 10.9*3 o*2', top: 17.6, roof: 16.2, wall: 'tan', cap: '#a08d74', roofc: 'mid' },
    { n: 'mall', ring: [5, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 27, 28, 29, 32, 33, [45.4, -40.2], 47, [45.3, -12], [83.8, -12], [87, -12], [87, 43], 66, 67, 68, 69, 70, 71, [-45.9, 127.6], [-45.9, 136.6]], edge: '5.4:red o*11 4.2:white o*2 4.6:white o 10.0:curb o46 n*5 o*5 n*3', top: 11.7, roof: 11.0, wall: 'red', cap: '#3c3a39' },
    { n: 'south', ring: [33, 34, 35, 41, 42, 43, 44, 45, 46, [45.4, -40.2]], edge: 'o*2 n o*5 o46 n', top: 11.1, roof: 10.1, wall: 'red', cap: '#5a4038' },
    { n: 'ochre', ring: [35, 36, 37, 38, 39, 40, 41], edge: 'o*6 9.9:ochre', top: 10.9, roof: 10.3, wall: 'ochre', cap: '#6d5a44' },
    { n: 'low', ring: [47, 48, 49, 50, [83.8, -12], [45.3, -12]], edge: 'o*3 n 10.9*2', top: 13.0, roof: 12.3, wall: 'low', cap: '#5a4038' },
    { n: 'macys', ring: [50, 51, 52, 53, 54, [129, -14.1], [129, 14.4], 59, 60, 61, 62, 63, 64, 65, 66, [87, 43], [87, -12], [83.8, -12]], edge: 'o*4 n*3 o*7 10.9*3 12.2', top: 15.4, roof: 14.7, wall: 'macys', cap: '#5a4038' },
    { n: 'entry', ring: [54, 55, 56, 57, 58, 59, [129, 14.4], [129, -14.1]], edge: 'o*5 n*3', top: 15.4, roof: 14.7, wall: 'frame', cap: '#8f8b80' },
    { n: 'lane', ring: [23, 24, [-102.67, 3.0], [-99.78, 3.0]], edge: 'o o24 0:white n', top: 4.5, roof: 4.2, wall: 'base', cap: '#8d8a86', roofc: 'mid' },      // (a lower strip before the white wall on the west drive, one on the south side, and the foot of the northwest entrance)
    { n: 'shed', ring: [29, 30, 31, 32], edge: 'o*3 n', top: 4.9, roof: 4.6, wall: 'base', cap: '#8d8a86', roofc: 'mid' },
    { n: 'stair', ring: [5, 6, 7, 8, 9, 10, 11, 12], edge: 'o*7 n', top: 5.6, roof: 5.45, wall: 'pale', cap: '#8d8a86', roofc: 'mid' }
  ],
  // small dark lamps on the walls along the drive in the west and on NE 8th St, where no street lamp stands: they shine down the wall and onto the sidewalk. [wall, from, to, about how far apart (m), how high, the color of the wall, how far out from it the light falls: where ivy grows]
  lamps: [[0, 5, 110, 13, 5.0, '#bfa78f'], [1, 4.2, 4.2, 1, 5.0, '#bfa78f'], [3, 4.2, 4.2, 1, 5.0, '#bfa78f'], [4, 3, 33.6, 7.6, 5.0, '#bfa78f'], [9, 3.1, 3.1, 1, 4.7, '#cdc6ba'], [13, 3, 46.6, 8.7, 5.4, '#cdc6ba', 0.32], [20, 3, 15.4, 6.2, 5.0, '#7c5546'], [22, 3.7, 3.7, 1, 5.0, '#7c5546'], [24, 3, 30, 9, 3.7, '#7c5546'], [27, 3, 33, 7.5, 5.2, '#7c5546'], [28, 5, 34, 9.7, 5.2, '#7c5546'], [34, 4, 49, 9, 5.0, '#8d5b48'], [36, 5, 58, 10.6, 5.0, '#c4914f']],
  // walls from the ground up. w: [to this height, made of (17_walls.js), color]; line: ledges [height, how high, how far out, color]; band: courses of lighter brick [color, the first, every, how high]
  walls: {
    tan: { w: [[1.35, 'conc', '#4b463f'], [99, 'long', '#bfa78f']], groove: ['#6d5d4e', 2.75, 1.4, 0.10] },
    pale: { w: [[10.5, 'painted', '#cdc6ba'], [99, 'ribs', '#56473f']], line: [[0.0, 0.4, 0.05, '#7d756b'], [10.42, 0.12, 0.10, '#3f3530']] },
    red: { w: [[99, 'brick', '#8d4d3e']], line: [[0.0, 0.5, 0.05, '#7d756b']], band: ['#9b6250', 2.6, 2.7, 0.2] },
    white: { w: [[6.9, 'brick', '#74443a'], [99, 'stucco', '#e8e3d9']], line: [[6.85, 0.34, 0.09, '#d5cab8'], [2.9, 0.2, 0.03, '#9b6a5a']] },
    ribbed: { w: [[6.9, 'brick', '#74443a'], [99, 'ribs', '#e3dfd6']], line: [[6.85, 0.34, 0.09, '#d5cab8']] },
    base: { w: [[99, 'brick', '#74443a']], line: [[2.9, 0.2, 0.03, '#9b6a5a']] },
    ochre: { w: [[3.7, 'stucco', '#efeae0'], [99, 'brick', '#c4914f']], line: [[3.6, 0.5, 0.10, '#f3efe6']] },
    low: { w: [[99, 'brick', '#8a4c3d']], band: ['#9b6250', 2.6, 2.7, 0.2] },
    macys: { w: [[99, 'brick', '#86523f']], band: ['#ae8a72', 0.95, 1.18, 0.07] }, frame: { w: [[99, 'conc', '#b7b3a6']] },
    curb: { w: [[99, 'stucco', '#b9b4ac']] }, peach: { w: [[99, 'stucco', '#dcae86']] },
    cream: { w: [[8.4, 'brick', '#8d5140'], [10.7, 'stucco', '#d3aa62'], [99, 'stucco', '#c2b1a2']], line: [[8.3, 0.2, 0.07, '#b9a184'], [13.2, 0.4, 0.16, '#d0a75e'], [13.6, 0.5, 0.36, '#d0a75e']] }, lodge: { w: [[99, 'brick', '#9c5840']], line: [[13.4, 0.12, 0.05, '#6e3f33'], [13.7, 0.12, 0.09, '#6e3f33']] },
    green: { w: [[99, 'brick', '#875041']], line: [[11.2, 0.75, 0.08, '#7e898c']] }, crate: { w: [[99, 'float', '#e9e4da']] }, orange: { w: [[99, 'brick', '#ac6442']], line: [[9.6, 0.16, 0.05, '#8d5038'], [4.2, 0.16, 0.05, '#c08a68']] }
  },
  made: { 13: 'pale', 21: 'white', 22: 'white', 23: 'white', 27: 'white', 28: 'white', 32: 'ribbed' },      // walls that are not made as their part is
  // windows and the like: { wall: [[from, to (m along it), lowest, highest, which kind of bay (42_facade.js), how many side by side], ...] }
  windows: {
    13: [[21.4, 27.2, 4.4, 9.4, 'sq_blind', 3]], 4: [[24.4, 29.4, 0.0, 3.4, 'sq_door', 2]], 71: [[20.0, 24.6, 0.0, 3.4, 'sq_door', 2]], 62: [[13.6, 18.6, 0.0, 3.4, 'sq_door', 2]],
    52: [[3.2, 5.7, 11.4, 13.2, 'sq_louver', 1], [12.2, 14.7, 11.4, 13.2, 'sq_louver', 1], [16.0, 18.5, 11.4, 13.2, 'sq_louver', 1], [19.8, 22.3, 11.4, 13.2, 'sq_louver', 1], [23.6, 26.1, 11.4, 13.2, 'sq_louver', 1], [16.2, 29.4, 5.2, 10.3, 'grid', 4]],
    53: [[0.5, 7.6, 5.2, 10.3, 'grid', 2], [8.5, 16.0, 9.6, 13.9, 'grid', 2], [8.5, 16.0, 4.4, 8.9, 'grid', 2], [8.5, 16.0, 0.4, 3.3, 'sq_night', 2]], 54: [[0.5, 6.1, 9.3, 13.6, 'grid', 2], [0.5, 6.1, 4.3, 8.5, 'grid', 2], [0.5, 6.1, 0.4, 3.1, 'sq_night', 2]], 56: [[0.4, 14.2, 0, 3.06, '', 0]], 58: [[0.5, 6.7, 9.3, 13.6, 'grid', 2], [0.5, 6.7, 4.3, 8.5, 'grid', 2], [0.5, 6.7, 0.4, 3.1, 'sq_night', 2]],
    59: [[0.7, 8.1, 9.6, 13.9, 'grid', 2], [0.7, 8.1, 4.4, 8.9, 'grid', 2], [0.7, 8.1, 0.4, 3.3, 'sq_night', 2], [9.2, 16.3, 4.7, 8.38, 'grid', 2], [9.2, 16.2, 0.4, 4.5, 'sq_night', 2]],
    60: [[0.6, 13.6, 4.7, 8.38, 'grid', 3], [14.2, 21.0, 4.7, 8.38, 'grid', 2], [0.8, 13.6, 0.4, 4.5, 'sq_night', 4], [2.6, 5.0, 10.6, 12.6, 'sq_louver', 1], [6.2, 8.6, 10.6, 12.6, 'sq_louver', 1], [9.8, 12.2, 10.6, 12.6, 'sq_louver', 1], [25.6, 28.4, 6.4, 10.0, 'sq_tall', 1], [30.6, 33.4, 6.4, 10.0, 'sq_tall', 1], [35.6, 38.4, 6.4, 10.0, 'sq_tall', 1]]
  },
  // what lies back in a wall: [wall, from, to (m along it), lowest, highest, how deep, which kind of bay at its back, how many, round posts before it: [how many, how thick, color]]
  recess: [
    [72, 9.5, 28.5, 11.35, 12.75, 0.9, 'sq_strip', 6, [2, 0.5, '#d6cfc2', 1]], [4, 4.6, 17.6, 11.35, 12.75, 0.9, 'sq_strip', 4, [2, 0.36, '#d8d2c6']], [4, 1.5, 35.0, 5.5, 8.5, 2.6, 'sq_show', 9, [5, 0.40, '#cfc9bc']],
    [52, 0.6, 15.4, 0.0, 3.7, 1.6, 'sq_show', 4, [3, 0.36, '#b9b5a8', 1]]
  ],
  // bands of bare concrete where one floor of glass ends and the next begins: [wall, from, to, height, how high, how far out]
  concrete: [[52, 0, 29.8, 3.7, 0.9, 0.12], [52, 15.4, 29.8, 10.3, 0.5, 0.10], [52, 15.4, 16.2, 4.6, 5.7, 0.10], [53, 0, 7.9, 10.3, 0.5, 0.10], [53, 0, 7.9, 4.6, 0.6, 0.10], ...[[3.1, 1.2], [8.5, 0.8], [13.6, 0.9]].flatMap(([y, h]) => [[54, 0, 6.6, y, h, 0.08], [58, 0, 7.2, y, h, 0.08]]), ...[[3.3, 1.1], [8.9, 0.7], [13.9, 1.4]].flatMap(([y, h]) => [[53, 7.9, 16.6, y, h, 0.10], [59, 0, 8.6, y, h, 0.10]]), ...[[53, 7.9, 8.5], [53, 16.0, 16.6], [59, 0, 0.7], [59, 8.1, 8.6]].map(([n, a, b]) => [n, a, b, 0, 15.3, 0.10]), [59, 8.6, 16.8, 4.4, 0.3, 0.12], [60, 0, 24, 4.4, 0.3, 0.12]],
  // the head of the entrance on Bellevue Way: a frame of concrete with floors of glass in it, and over the roof a wall with a gable that stands free: in it a window that goes up in steps, and on both sides of that a hole through which one sees the sky. pane, rows: how
  // wide its panes are, how many side by side ([3, 5, 3]: as three pieces) and one over the other; hole: from and up to what height
  front: { x: 135.4, y: [-7.5, 7.1], post: 0.44, pane: 0.915, floors: [[4.13, 7.64], [9.38, 12.89]], beams: [[8.08, 9.38], [13.33, 14.38]], bands: [[3.06, 4.13, 0.42], [7.64, 8.08, 0.34], [12.89, 13.33, 0.34]], hole: [15.32, 17.71], eave: 18.9, top: 22.4, steps: [[[3, 5, 3], 14.38, 18.77, 5], [[2, 3, 2], 18.77, 19.65, 1], [[3], 19.65, 20.52, 1]],
    c: '#b7b3a6', green: '#1f5a4a', gold: [0.92, 0.55, 0.20], names: [['Bellevue', 0, 0.14, 17.42, 0.97, 5.3, 'slab', '#efece4'], ['Square', 0, 0.14, 16.14, 1.0, 4.4, 'slab', '#efece4'], ["macy's", 0, 0.34, 8.76, 0.9, 3.0, 'round', '#1b1b1d'], ["macy's", 1.5, -1.45, 2.78, 0.34, 1.6, 'round', '#2a2826']] },
  // ----------------------------------------------------------------------------- what stands on the roofs, z from the floor of the center court. A roof with a ridge: along x or y from one end (of a) to the other, its ridge over mid, prof: its cut, [beside the
  // ridge, z] from the one foot to the other; foot: from what height up there is wall under its eaves; ends: what closes it at either end (wall, win: with windows in it, 0: it runs into something), set: how far that stands back under the roof; glass: fields of it [from, to, beside the ridge from, to]
  // from Thanksgiving to January 6: strings of warm bulbs along the edges of the roofs [house, wall, height], a wreath on the gable, and lamps on the parapet that throw colored light down the brick [house, wall, from, to, down to what height, from what height]
  fest: { colors: [[0.74, 0.05, 0.42], [0.82, 0.37, 0.09], [0.20, 0.05, 0.18]], beams: [['macys', 60, 0.6, 23.6, 9.05, 15.3], ['macys', 60, 23.8, 43.4, 0.6, 15.3], ['macys', 59, 8.8, 16.5, 9.05, 15.3], ['macys', 53, 0.4, 7.7, 10.85, 15.3], ['macys', 52, 15.6, 29.4, 10.85, 15.3], ['macys', 52, 0.6, 15.4, 4.7, 15.3], ['macys', 51, 0.8, 66, 0.8, 15.3]],
    trees: [[140, 182, -176, 192, ['#ffe9c0', '#e9efff']], [-135, -88, -60, 150, ['#ffcf6a', '#ffd98c']], [-112, 48, 188, 200, null]],      // which street trees stand bare and full of bulbs [from x, to x, from y, to y, most of the bulbs, the others]: white on Bellevue Way between NE 4th and NE 8th St, warm on the drive in the west; without bulbs before Nordstrom's north side
    edges: [...[50, 51, 52, 53, 59, 60, 61].map(n => ['macys', n, 15.52]), ...[54, 58].map(n => ['macys', n, 15.52]), ...[0, 1].map(n => ['lodge', n, 14.52]), ['lodge', 2, 12.32], ...[3, 4, 6].map(n => ['lodge', n, 15.72])], wreath: [136.0, -0.2, 12.2, 1.95] },
  bow: { wall: 52, r: [3.5, 1.5], z: [3.55, 4.75], c: '#56595e' },      // the round gray porch over the door beside the court, where that has its front (its middle: the door's)
corner: { posts: [[151.6, 15.0], [151.7, 21.4], [151.7, 27.7], [151.7, 35.2], [145.6, 13.0]], x: [134, 152.6], y: [12.2, 36.0], top: 9.0, c: '#d6cfc0', brick: '#a4553c', pale: '#ddd8ca', line: '#b0552f', name: [148.6, 11.75, 5.45, 1.35] },      // the restaurants' corner: a beam of concrete on piers of brick with pale panels, under it a wall of panes, and a canopy hung from the piers
  court: { x: [135.8, 152.4], y: [-13.8, 13.9], beds: [[141, 148.5, -5.7, -2.5], [141, 148.5, 2.2, 5.4]], tubs: [[136.4, -6.8], [136.4, 6.3], [150.6, -5.6]] },      // brick between the two houses, with bands of stone; two beds of field stone and tubs of flowers beside the way to the doors
  // where the hall reaches up into the roof ([x0, x1, y0, y1]; its own zones: data/mall.json, roof): nothing of the flat roofs, and none of the walls that stand on them, runs through there
  open: [[-13.73, 36, -9.3, 9.3], [-13.7, 5.04, 9.3, 111.9], [-18.9, 3.7, 111.9, 126.87], [-4.52, 14.32, -38.3, -9.3], [-4.52, 14.32, -40.2, -38.3], [-4.52, 14.32, -107, -40.2], [-4.4, 14.63, -113, -107], [-4.4, 14.63, -150.89, -113], [-34.9, -13.73, -9.3, 9.3], [36, 59.85, -9.31, 9.07], [59.85, 86.5, -6.35, 15.65], [14.32, 37.7, -31.3, -9.4],
    [-77.4, -62.8, -3, 17], [-70.2, -67.2, 28, 42], [-70.9, -67.9, 77, 97], [-70.9, -67.9, 97.3, 119], [-42, -20, 59.5, 62.5], [-69.3, -59.5, 55.2, 65], [-37.6, -29.4, -63.5, -60.5], [-28.6, -9.5, -63.5, -60.5], [-62.3, -40, -4.5, 1.5], [-87.47, -80.6, 56.5, 65.5]],
  peach: '#dcae86', sheet: '#dcd8d3', glass: '#2c4a4c',
  roofs: [
    { n: 'court', along: 'x', a: [-16.4, 36.3], set: [2.1, 0], mid: 0, prof: [[-9.5, 16.0], [0, 21.55], [9.5, 16.0]], foot: 11.4, ends: ['wall', 'wall'], glass: [[-4.57, 4.57, -4.6, 4.6]], joints: [4.8, 15.4, 27.0],
      // (its rows of windows step down beside the roofs that meet it. [side: w e the ends, s n under the eaves, from, to, lowest, highest])
      win: [['s', -13.45, -4.85, 12.25, 15.6], ['s', -4.3, -1.5, 13.3, 15.6], ['s', -1.5, 0.9, 14.95, 15.6], ['s', 11.2, 13.45, 11.3, 15.6], ['n', -13.45, -11.2, 12.1, 15.6], ['n', -11.2, -9, 13.3, 15.6], ['n', -9, -6.9, 14.4, 15.6], ['n', 2.55, 4.3, 12.1, 15.6], ['n', 0.4, 2.35, 13.3, 15.6], ['n', -1.7, 0.2, 14.4, 15.6], ['w', -9.1, -6.6, 12.3, 15.4], ['w', 6.6, 9.1, 12.3, 15.4], ['w', -0.5, 0.5, 16.5, 17.5]] },
    { n: 'north', along: 'y', a: [9.3, 113], mid: -4.3, prof: [[-9.7, 11.7], [0, 15.95], [9.7, 11.7]], foot: 11.35, ends: [0, 0], glass: [[9.6, 111.7, -1.15, 1.15], [64.5, 67.6, -4.4, -1.15]], joints: [42.8] },
    { n: 'north court', along: 'y', a: [111.9, 127.5], mid: -7.6, prof: [[-11.6, 11.81], [0, 17.4], [11.6, 11.81]], foot: 11.35, ends: ['wall', 0], row: 6, glass: [[112.4, 121.5, -5.2, 5.2]] },
    { n: 'west', along: 'x', a: [-34.9, -14.0], mid: 0, prof: [[-9.6, 11.3], [0, 16.0], [9.6, 11.3]], ends: ['wall', 0], glass: [[-34.4, -14.4, -1.15, 1.15]] },
    { n: 'west lane', along: 'x', a: [-63, -36.4], mid: -1.5, prof: [[-5.7, 11.4], [0, 14.25], [5.7, 11.4]], ends: [0, 'wall'], glass: [[-62.6, -42.5, -1.2, 1.2]] },
    { n: 'west court', along: 'y', a: [-3.2, 17.4], mid: -70.1, prof: [[-7.6, 12.25], [0, 15.95], [7.6, 12.25]], foot: 11.3, ends: ['wall', 'wall'], shut: [[-4.4, -1.2, 12.6, 13.4], [0.6, 4.2, 12.6, 13.4], [-1.3, 1.3, 13.8, 14.6]], glass: [[-2.7, 16.9, -1.7, 1.7], [4, 10.5, -4.2, -1.7]] },
    { n: 'west porch', along: 'x', a: [-86, -76], mid: 6.6, prof: [[-4.1, 11.4], [0, 13.8], [4.1, 11.4]], ends: ['wall', 0], glass: [[-85.6, -77, -1.7, 1.7]] },
    { n: 'lantern', along: 'x', a: [-69.6, -59.2], mid: 60.1, prof: [[-5.1, 12.7], [0, 14.8], [5.1, 12.7]], foot: 11.3, ends: ['wall', 'wall'], glass: [[-69.2, -59.6, -4.9, 4.9]] },
    ...[[28, 42, -68.7], [77, 97, -69.4], [97.6, 119, -69.4]].map(a => ({ n: 'west light', along: 'y', a: a.slice(0, 2), mid: a[2], prof: [[-1.6, 11.5], [0, 12.25], [1.6, 11.5]], ends: ['wall', 'wall'], glass: [[a[0] + 0.15, a[1] - 0.15, -1.5, 1.5]] })),
    { n: 'link light', along: 'x', a: [-42, -15], mid: 61, prof: [[-1.7, 11.5], [0, 12.5], [1.7, 11.5]], ends: ['wall', 0], glass: [[-41.8, -15, -1.6, 1.6]] },
    ...[[-36.6, -29.2], [-28.4, -9.3]].map(a => ({ n: 'southwest light', along: 'x', a, mid: -62.0, prof: [[-1.7, 10.6], [0, 11.95], [1.7, 10.6]], ends: ['wall', 'wall'], glass: [[a[0] + 0.15, a[1] - 0.15, -1.6, 1.6]] })),
    { n: 'east', along: 'x', a: [36.3, 59.6], mid: -0.1, prof: [[-9.5, 11.71], [0, 15.95], [9.5, 11.71]], foot: 11.35, ends: [0, 0], glass: [[36.6, 59.3, -1.15, 1.15]] },
    { n: 'macys court', along: 'x', a: [59.5, 86.9], mid: 4.65, prof: [[-11.3, 11.81], [0, 17.1], [11.3, 11.81]], foot: 11.35, ends: ['wall', 'wall'], glass: [[60, 83.6, -2.3, 2.3], [66, 77, -4.7, -2.3], [66, 77, 2.3, 4.7]] },
    { n: 'south', along: 'y', a: [-35.6, -9.3], mid: 4.95, prof: [[-9.7, 11.15], [0, 15.9], [9.7, 11.15]], ends: [0, 0], glass: [[-35.3, -9.6, -1.15, 1.15]] },
    { n: 'south lane', along: 'y', a: [-107, -35.6], mid: 4.95, prof: [[-9.75, 10.81], [0, 15.05], [9.75, 10.81]], foot: 10.45, ends: [0, 0], glass: [[-80.4, -36, -1.15, 1.15]], joints: [-35.8] },
    { n: 'south light', along: 'y', a: [-107, -80.5], mid: 4.95, prof: [[-2.4, 14.75], [0, 15.95], [2.4, 14.75]], foot: 13.7, ends: [0, 'wall'], glass: [[-106.7, -80.7, -2.3, 2.3]] },
    { n: 'south court', along: 'y', a: [-151.2, -107], mid: 4.95, prof: [[-15.3, 12.15], [-7.6, 12.55], [0, 15.95], [6.7, 12.6], [14.6, 12.25]], foot: 10.7, fan: 11.35, ends: ['fan', 'gray'], w: 1, wall: '#6f6661', side: 'posts', sheet: '#cfcac6', glass: [[-145, -112.5, -2.2, 2.2], [-136, -115, -4.5, -2.35], [-136, -115, 2.35, 4.5]], joints: [-107.2] }
  ],
  // boxes on the roofs: [x0, x1, y0, y1], from and up to what z; windows: [side, from, to, lowest, highest, how many]
  boxes: [
    { n: 'kids', at: [14.5, 37.9, -31.5, -9.4], z: [10.3, 15.9], wall: 'stucco', c: '#dcae86', win: [['s', 13, 31.5, 12.3, 13.9, 6]], cap: '#6d5a50' },
    { n: 'machines', at: [-36, -22.9, -146, -119.2], z: [10.75, 15.5], wall: 'panel', c: '#7a6b66', top: '#56616d', wells: [[-33.6, -26, -126.5, -121.5], [-32, -25.5, -144, -138.5]] },
    { n: 'plant', at: [125, 137, 41, 57], z: [14.6, 17.6], wall: 'ribs', c: '#2f5a4c', top: '#38584d' }      // (guess: how high)
  ],
  // the glasshouse over Macy's door on Bellevue Way
  glasshouse: { at: [122.9, 135.2, -7.3, 6.9], z: 15.1, eave: 19.1, ridge: 22.55 },
  pads: { y: [-117, -134, -136.2, -151.5, -154.3, -171.3], x: [-43.3, -40.4, -22.5, -4, 14.3, 32.4, 35.3], c: '#cdb0ae' },      // the walks laid on the southern roof
  // ----------------------------------------------------------------------------- the entrances. at: [x of the wall, from y, to y] of what is built before it, out: how far it stands out, eave, beam, ridge: how high (from the sidewalk), deck: the floor of level 2 in it.
  // box: it is closed, with panes all round (door: the middle of the doors in front, gap: where the bridge comes in, side: how far the northern side reaches back below). above: the panes of level 2, where they do not stand over those of level 1: [from y, to y, how high], over: in which walls
  // up: from y to y the hall reaches up into the gable, so that the wall is open there right through its top, and the roof goes back over it (back: how far behind the wall)
  // line: where the hall ends and its doors stand. cut: what of the outer wall is left out for the way in: { wall: [from, to] (x or y, whichever runs along it) or 1 for all of it }; glass: panes over the doors: [from y, to y, lowest, highest]
  porches: [
    { id: 'west_main', line: -99.62, at: [-99.7, -5.9, 3.0], out: 3.75, eave: 8.9, beam: 0.85, ridge: 12.6, cut: { 27: [-5.9, -4.5] }, glass: [-5.87, 2.86], deck: 5.42, steel: '#979086', box: { door: -1.51, gap: [-2.75, 1.95], side: -102.7 } },
    { id: 'west_middle', line: -87.47, at: [-87.8, 55.0, 67.0], out: 7.35, eave: 10.8, beam: 0.95, ridge: 14.9, cut: { 19: [58.8, 67.01], 20: [54.75, 58.9] }, glass: [54.75, 67.01], deck: 5.87, floor: [57.2, 67.0], stair: [54.9, 56.9], posts: 10, up: [56.5, 65.5], back: 7.4 },
    { id: 'southwest', line: -37.98, at: [-37.0, -62.4, -52.2], out: 6.6, eave: 10.1, beam: 0.95, ridge: 13.4, cut: { 33: [-58.12, -48.79] }, glass: [-58.12, -48.79], deck: 4.07, floor: [-62.4, -52.2], lean: [-52.2, -48.4], above: [-62.4, -58.1, 7.77], over: [33, 34] },
    { id: 'northwest', line: -98.42, at: [-98.4, 126.9, 136.5], out: 6.55, eave: 10.8, beam: 0.95, ridge: 14.7, foot: 5.6, cut: {}, glass: [131.2, 136.4], deck: 5.87, floor: [126.9, 136.5] },
    { id: 'shed', at: [-61.4, -44.5, -39.9], out: 4.2, eave: 6.3, beam: 0.6, ridge: 9.1, cut: {}, glass: [-43.9, -40.4], doors: 1 }
  ],
  low: { northwest: { cut: { 13: [112.44, 118.44] }, hood: [111.6, 119.3, 2.6] }, south: { cut: { 47: [66.85, 67.9], 48: [-33.0, -31.3] }, hood: 0 } },      // the two that are only a door under a canopy (guess: the canopy)
  // over the doors of Nordstrom and Macy's to the drives: a flat canopy [wall, from, to, height, how far out]
  hoods: [[4, 23.6, 30.2, 3.7, 2.4], [71, 19.2, 25.2, 3.7, 1.8], [62, 12.8, 19.4, 3.7, 1.8]],      // (guess: the last two)
  // the drive in the west: its middle, on which lies a double yellow line, and curbs painted red as far as [x, x, y, y], blue before the main entrance
  drive: { mid: [[-112.4, 189], [-112.6, 186.4], [-112.1, 131], [-111.7, 86.8], [-111.5, 55.2], [-111.3, 24.3], [-111, -18.3], [-110.9, -31.8], [-110.5, -35.2], [-109.7, -37.9], [-108.7, -40.6], [-107.2, -42.8], [-105.4, -45], [-102.8, -46.8], [-100.5, -47.7], [-97.7, -48.7], [-72.4, -48.9], [-68.4, -49.6], [-66.6, -50.4], [-64.9, -51.7], [-63.5, -53.4], [-62.9, -55.1], [-62.6, -57.3], [-62.7, -60.9], [-63.2, -85.1], [-63.5, -97.4], [-63.8, -113.1], [-65.4, -172]],
    curb: [-119, -97, -51, 141], red: '#85352e', blue: '#3d5a7c', until: [-6.5, 4.5] },
  // the covered way along the white wall beside the main entrance: panes of green glass on posts, and a blue board with the plan of the mall
  way: { x: [-105.4, -102.9], y: [6.5, 29], c: '#9fd8b8', sign: [-105.0, 4.6, '#1d4a63'] },
  // two ways of the passersby on the map lead into what stands here: [the spot, where they go now]
  ways: [[-101.3, -4.4, -103.75, -9.0], [-101.2, -12.2, -103.8, -12.6], [-91.9, 56.9, -91.9, 57.6]],
  // the winding stair of concrete beside the main entrance, up to the bridge: two flights side by side, a landing at the far end and one at the porch. x: the outer edge, the middle, the wall; y: the porch, where the flights begin, where they turn, the far end
  stair: { x: [-103.1, -101.5, -99.8], y: [-6.05, -7.9, -12.1, -13.6], turn: 2.72, top: 5.42, c: '#a19b8f' },
  // the valets' small house of gray block at the foot of the garage: [from x, to, from y, to], how high its walls and its ridge are
  valet: { at: [-121.3, -118.5, 7.6, 11.6], wall: 2.7, ridge: 4.1, c: '#a7a49c', roof: '#4b5054', text: 'VALET PARKING' },
  // trees between those of the map, so that they stand as close as in life: along the curb before Nordstrom's north side
  trees: [[17.1, 193], [4.6, 193], [-7.9, 193], [-20.6, 193], [-26.4, 193.1], [-49.5, 194.6], [-55.8, 194.6], [-68.3, 194.7], [-80.8, 194.9], [-93.3, 195.2]],
  // what grows there: rows [kind, from x, y, to x, y, how many, how high]; poplars in a long tub between Macy's and the northeast garage, bushes at the foot of the bare walls
  rows: [['spire', 70, 71.5, 114, 71.5, 13, 8.5], ['shrub', -100.7, -39, -100.7, -14.6, 13, 1.0], ['shrub', -98, -41.5, -70, -41.5, 14, 1.1], ['bloom', 86, -45.4, 148, -45.4, 26, 0.9], ['shrub', 88, -46.6, 146, -46.6, 22, 0.8], ['shrub', -38.2, -68, -38.2, -108, 18, 1.0], ['fern', -101, 73, -101, 110, 20, 1.0], ['bloom', -52, -177.4, -46, -177.4, 4, 0.8], ['shrub', 37, -177.4, 45, -177.4, 5, 0.9], ['shrub', -103.4, 8, -103.4, 28, 11, 0.9], ['shrub', -80, 190.2, -55, 190.2, 12, 0.9]],
  steel: '#d3d0c8', tin: '#aaa49a',
  // the blue awnings on NE 4th St, set on white frames: x of the left edge of each; and the flat brown roof before the door of the bridge
  awnings: { y: -175.9, at: [-43.7, -34.5, -25.3, -16.2, -7.1, 11.2, 20.3, 29.5], w: 5.9, high: 5.3, low: 2.75, out: 2.4, c: '#1d5f94' },
  door4th: { at: [2.2, 8.4], c: '#c9b9a0' },      // (guess: how the frame of the door on NE 4th St looks)
  blade: { x: 30.0, y: 188.75, z: [6.2, 14.5], out: 1.3, text: 'NORDSTROM', c: '#3a2a22', edge: '#2f6f72' },      // the upright sign at Nordstrom's corner: letters one under the other on both sides of a board
  panel: { wall: 36, y: [-168.9, -152.8], c: '#dfa648', lamps: [-154.9, -158.8, -162.6, -166.4], roof: [3.4, 7.7, '#7d6f66'] },
  names: [{ wall: 51, x: 144.4, up: 12.4, tall: 1.55, text: "macy's", face: 'round', c: '#1b1b1d' }, { wall: 72, y: 181.3, up: 13.85, tall: 1.05, text: 'NORDSTROM', face: 'josefinB', k: 0.10, c: '#2b2e32' }, { wall: 4, y: 162, up: 14.3, tall: 1.25, text: 'NORDSTROM', face: 'josefinB', k: 0.10, c: '#2b2e32' }, { wall: 37, x: 5.3, up: 7.4, tall: 1.5, text: 'H&M', face: 'mont', c: '#c8161d' }, { wall: 36, y: -164.7, up: 9.3, tall: 1.05, text: 'ZARA', face: 'didone', c: '#17171a' }],
  // the bridges on the map (their numbers there): how high the floor is at the first of their points and at the last, and what they look like. truss: posts and slanting bars of white steel under a flat roof, open at the sides; lane: a gray roof over panes of
  // green glass; mast: the one over Bellevue Way, hung from a mast on a forked foot, high enough for a bus
  bridges: { 0: { look: 'truss', h: [5.42, 5.6], c: '#8f897e' }, 1: { h: 5.87 }, 3: { look: 'mast', h: 6.35 }, 4: { look: 'truss', h: 5.87 }, 5: { h: 5.87 }, 7: { h: 4.05 }, 8: { h: 5.0 }, 9: { h: 5.0 }, 10: { look: 'truss', h: [5.5, 4.07] }, 11: { look: 'truss', h: [5.87, 5.7] } },
  // ----------------------------------------------------------------------------- the garages round it, of bare concrete: rings as above. deck: how high (from the sidewalk) the uppermost floor lies: a number, or [along x or y, from, height there, to, height there] where
  // it slopes. edge: s: where it drops to the neighbor's lower floor (told after it): a beam, dark gaps and posts under it
  garages: {
    '30758875': { c: '#b7ab99', parts: [
      { ring: [[-187.45, -115.5], 40, 41, 42, 0, 1, 2, 3, 4, [-72.73, -82], [-107, -82], [-107, -115.5]], edge: 'o39 o*7 o4 n*3', deck: 5.6 },
      { ring: [[-187.45, -82], [-187.45, -115.5], [-107, -115.5], [-107, -82]], edge: 'o39 s0 n*2', deck: ['x', -187.45, 8.6, -107, 5.6] },
      { ring: [[-107, -82], [-72.73, -82], 5, 6, 7, 8, [-107, -58.45]], edge: 'n o4 o*3 o8 n', deck: ['y', -82, 5.6, -58.45, 8.6] },
      { ring: [[-187.45, -82], [-107, -82], [-107, -58.45], 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39], edge: 's1 s2 o8 o*30 o39', deck: 8.6 }],
      lamps: [[-163, -148], [-135, -149], [-112.7, -150], [-90, -150], [-160, -99], [-133, -99], [-150, -70], [-115, -68], [-165, -30], [-165, 10], [-165, 50], [-165, 90], [-150, 140], [-150, 170], [-135, -30], [-135, 10], [-135, 50], [-135, 90]],
      rows: [['y', -160.5, -180, -80, 1], ['y', -143, -176, -84, 1], ['y', -124.5, -180, -90, 1], ['y', -98.7, -180, -112, 0.4], ['y', -70, -180, -112, 0.6], ['x', -196, -44, 98, 0.5], ['x', -178, -50, 118, 0.7], ['x', -160.5, -50, 180, 0.8], ['x', -143, -50, 180, 0.8], ['x', -128, -50, 60, 0.8]] },
    '161929522': { c: '#bdb09b', storeys: 4, parts: [
      { ring: [0, 1, 2, 3, 4, [66, 76.4], [66, 166.3]], edge: 'o*4 o4 n o11', deck: 14.6 },
      { ring: [[66, 76.4], 5, 6, 7, 8, 9, 10, 11, [66, 166.3]], edge: 'o4 o*6 o11 s0', deck: ['y', 76.4, 14.6, 166.4, 18.2] }],
      lamps: [[80, 95], [100, 95], [80, 120], [100, 120], [80, 145], [100, 145]], rows: [['y', 88, 70, 114, 0.4], ['y', 105, 70, 118, 0.6], ['y', 122, 70, 118, 0.7], ['y', 139, 70, 118, 0.6]] },
    '34040306': { c: '#b8b0a0', storeys: 1, parts: [{ ring: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], edge: 'o*15', deck: 3.5 }], lamps: [[75, -75], [108, -75], [75, -110], [108, -110], [75, -142], [108, -142]], rows: [['x', 66, -150, -62, 0.7], ['x', 82, -150, -62, 0.8], ['x', 99, -150, -62, 0.6], ['x', 116, -150, -62, 0.8]] }
  },
  towers: [[49.6, 53.8, 149.6, 154.4, 20.8, 22.6], [115.9, 120.7, 76.6, 80.9, 19.4, 21.4], [121, 124, 148.4, 154.8, 21.8, 24.0]],      // of glass, with a green roof: where the elevators of the northeast garage are: [x0, x1, y0, y1, eaves, top]
  // ----------------------------------------------------------------------------- The Lodge, on the corner of Bellevue Way and NE 8th St: a row of houses in one outline, told as the house above (its corners have numbers of their own, 0 to 40, from the one next to Macy's on)
  lodge: {
    id: '33106348',
    parts: [
      { n: 'tavern', ring: [0, 1, [151.1, 90.8], [123.93, 90.8], 39, 40], edge: 'o o1 n o38 o*2', top: 14.4, roof: 13.6, wall: 'cream', cap: '#5b3a33' },
      { n: 'red', ring: [[151.1, 90.8], [151.05, 98.8], [123.95, 98.8], [123.93, 90.8]], edge: 'o1 13.5 o38 13.5', top: 15.9, roof: 15.0, wall: 'lodge', cap: '#5b3a33' },
      { n: 'cream', ring: [[151.05, 98.8], [150.97, 110.3], [123.97, 110.3], [123.95, 98.8]], edge: 'o1 n o38 n', top: 14.4, roof: 13.6, wall: 'cream', cap: '#5b3a33' },
      { n: 'gabled', ring: [[150.97, 110.3], 2, [124.0, 118.5], [123.97, 110.3]], edge: 'o1 11.3 o38 13.5', top: 14.6, roof: 13.8, wall: 'lodge', cap: '#8d9293' },
      { n: 'green', ring: [2, 3, [124.08, 145.4], [124.0, 118.5]], edge: 'o2 n o38 n', top: 12.2, roof: 11.4, wall: 'green', cap: '#70797c' },
      { n: 'timber', ring: [3, [150.87, 155.6], [123.71, 155.6], 35, 36, 37, 38, [124.08, 145.4]], edge: 'o3 n o34 o*3 o38 n', top: 12.2, roof: 11.4, wall: 'green', cap: '#70797c' },
      { n: 'crate', ring: [[150.87, 155.6], 4, 5, 6, 7, 8, [88.1, 166.35], 32, 33, 34, [123.71, 155.6]], edge: 'o3 o*4 9.8 o31 o*2 o34 11.3', top: 15.6, roof: 14.7, wall: 'crate', cap: '#d9d5cc' },
      { n: 'orange', ring: [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, [88.1, 166.35]], edge: 'o*23 o31 n', top: 10.6, roof: 9.9, wall: 'orange', cap: '#7f4a34' }
    ],
    made: {},
    windows: {
      0: [[9.8, 11.0, 8.8, 12.2, 'sq_tall', 1], [12.2, 13.4, 8.8, 12.2, 'sq_tall', 1], [14.6, 15.8, 8.8, 12.2, 'sq_tall', 1], [9.6, 16.0, 4.9, 7.1, 'sq_teal', 2]],
      1: [[2.0, 4.8, 8.8, 12.6, 'sq_tall', 1], [7.0, 9.0, 8.8, 12.2, 'sq_tall', 1], [11.2, 13.4, 8.8, 12.2, 'sq_tall', 1], [2.0, 13.2, 4.9, 7.1, 'sq_teal', 4], [15.3, 21.7, 8.8, 12.8, 'sq_dark', 3], [15.3, 21.7, 5.0, 8.0, 'sq_dark', 3], [23.8, 25.8, 8.8, 12.2, 'sq_tall', 1], [27.3, 29.3, 8.8, 12.2, 'sq_tall', 1], [30.8, 32.8, 8.8, 12.2, 'sq_tall', 1], [23.6, 33.0, 4.9, 7.1, 'sq_teal', 3], [35.3, 37.3, 7.6, 11.0, 'sq_tall', 1], [38.9, 40.9, 7.6, 11.0, 'sq_tall', 1]],
      2: [0, 1, 2, 3].flatMap(k => [[1.4 + 6.4 * k, 5.8 + 6.4 * k, 6.2, 9.2, 'sq_dark', 2], [1.4 + 6.4 * k, 5.8 + 6.4 * k, 0.4, 3.4, 'sq_show', 2]]),
      3: [[10.6, 17.4, 11.3, 13.1, 'sq_strip', 3], [17.8, 19.8, 6.1, 8.7, 'sq_dark', 1], [22.8, 23.4, 5.4, 8.7, 'sq_pane', 1]],
      6: [...[0, 1, 2, 3, 4].map(k => [5.0 + 5.6 * k, 9.2 + 5.6 * k, 5.9, 8.8, 'sq_strip', 2]), [12.6, 33, 2.4, 4.2, 'sq_strip', 7], [37.0, 40.4, 11.4, 12.8, 'sq_strip', 1], [45.4, 46.0, 10.6, 12.8, 'sq_pane', 1], [45.4, 46.0, 6.6, 8.8, 'sq_pane', 1], [45.4, 46.0, 2.6, 4.8, 'sq_pane', 1]],
      10: [[1.0, 3.2, 5.6, 8.0, 'sq_tall', 1], [5.0, 7.2, 5.6, 8.0, 'sq_tall', 1], [1.0, 7.2, 0.6, 3.5, 'sq_show', 2]], 14: [[1.2, 3.4, 5.6, 8.0, 'sq_tall', 1], [5.2, 7.4, 5.6, 8.0, 'sq_tall', 1], [1.2, 7.4, 0.6, 3.5, 'sq_show', 2]], 18: [[1.4, 3.6, 5.6, 8.0, 'sq_tall', 1], [5.7, 7.9, 5.6, 8.0, 'sq_tall', 1], [1.4, 7.9, 0.6, 3.5, 'sq_show', 2]],
      8: [[0.6, 2.7, 0, 3.4, 'sq_door', 1]], 12: [[0.4, 2.6, 5.4, 8.2, 'sq_tall', 1]], 16: [[0.4, 2.5, 5.4, 8.2, 'sq_tall', 1]]
    },
    recess: [
      ...[[3, 26.2, 41.4, 5], [4, 0.5, 11.8, 4]].flatMap(([w, a, b, n]) => [[w, a, b, 0.1, 4.4, 1.5, 'sq_crate', n, [w === 3 ? 3 : 2, 0.4, '#eeeae1']], [w, a, b, 5.7, 9.0, 1.5, 'sq_crate', n, [w === 3 ? 3 : 2, 0.4, '#eeeae1']], [w, a, b, 11.1, 13.1, 1.7, 'sq_strip', n, [w === 3 ? 3 : 2, 0.4, '#eeeae1']]]),
      [6, 0.5, 11.8, 0.1, 4.2, 0.9, 'sq_crate', 4, [2, 0.4, '#eeeae1']], [6, 0.5, 34.6, 11.1, 13.1, 1.2, 'sq_strip', 11, [6, 0.38, '#eeeae1']]
    ],
    // (the white band the name is on, the dark edge of the balcony, and the brown panels that lie round the windows on NE 8th St)
    concrete: [[3, 25.4, 41.9, 9.0, 2.05, 0.75, '#ebe7de', 'w_float'], [4, 0, 12.2, 9.0, 2.05, 0.75, '#ebe7de', 'w_float'], [3, 25.0, 41.9, 4.45, 1.0, 1.15, '#5b5d64', 'pmetal'], [4, 0, 12.2, 4.45, 1.0, 1.15, '#5b5d64', 'pmetal'], [6, 0, 12.0, 4.45, 0.9, 0.95, '#5b5d64', 'pmetal'], [6, 3.2, 35.2, 8.8, 2.0, 0.26, '#85685a', 'w_boards'], [6, 12.0, 34.4, 4.5, 1.4, 0.22, '#85685a', 'w_boards'], ...[0, 1, 2, 3, 4, 5].map(k => [6, k ? 9.2 + 5.6 * (k - 1) : 3.2, k < 5 ? 5.0 + 5.6 * k : 34.8, 5.9, 2.9, 0.2, '#85685a', 'w_boards'])],
    rails: [[[152.0, 170.6], [152.0, 188.6], 5.45], [[138.8, 188.75], [151.9, 188.75], 5.45], [[151.55, 171.4], [151.55, 188.0], 11.05], [[139, 188.3], [151.5, 188.3], 11.05]],
    boxes: [{ n: 'screen', at: [129, 143, 166, 181], z: [15.0, 17.6], wall: 'ribs', c: '#dcdfe1', top: '#85878a', wells: [[131, 141, 168, 179]] }, { n: 'screen', at: [92, 112, 168, 178], z: [15.0, 17.2], wall: 'ribs', c: '#dcdfe1', top: '#85878a', wells: [[94, 110, 170, 176]] }],
    names: [{ wall: 3, y: 179.5, up: 10.02, tall: 1.25, out: 0.8, text: 'Crate&Barrel', face: 'mont', c: '#1b2230' }, { wall: 4, x: 145, up: 10.02, tall: 1.25, out: 0.8, text: 'Crate&Barrel', face: 'mont', c: '#1b2230' }],
    awnings: [...[0, 1, 2, 3].flatMap(k => [[2, 1.2 + 6.4 * k, 6.0 + 6.4 * k, 10.0, 1.0, '#9c4a44'], [2, 1.2 + 6.4 * k, 6.0 + 6.4 * k, 4.25, 1.25, '#25262a']]), [1, 35.0, 37.6, 12.6, 1.2, '#8b9091'], [1, 38.6, 41.2, 12.6, 1.2, '#8b9091'], ...[10, 14, 18].flatMap(w => [[w, w === 18 ? 1.3 : w === 14 ? 1.1 : 0.9, w === 18 ? 3.7 : w === 14 ? 3.5 : 3.3, 8.6, 0.7, '#4a4a40'], [w, w === 18 ? 5.6 : w === 14 ? 5.1 : 4.9, w === 18 ? 8.0 : w === 14 ? 7.5 : 7.3, 8.6, 0.7, '#4a4a40']])],      // [wall, from, to, height, how far out, color]
    canopies: [[1, 0.6, 14.0, 4.15, 1.9], [0, 8.6, 17.0, 4.15, 1.9], [1, 22.8, 33.6, 4.15, 1.9]],
    gable: { wall: 1, s: [34.05, 42.15], top: 16.7, c: '#a0573d' },
    timber: { y: [145.9, 155.1], x: 150.9, out: 3.4, eave: 11.6, ridge: 15.6, c: '#4b2e22', stone: '#8b7b6a' },
    ivy: [[1, 0, 1.9, 8.4, 0.95], [1, 13.4, 15.2, 9.0, 0.9], [1, 2, 13.2, 8.6, 0.95, 7.0], [1, 22.4, 23.6, 8.6, 0.9], [1, 23.6, 33, 8.4, 0.9, 7.0], [1, 33.0, 35.2, 11.0, 0.8], [0, 0.5, 9.4, 8.6, 0.8], [2, 0, 1.2, 11.0, 0.95], [2, 5.8, 7.8, 11.4, 0.9], [2, 12.2, 14.2, 11.4, 0.9], [2, 18.6, 20.6, 11.4, 0.9], [2, 25.0, 26.8, 11.0, 0.95], [2, 1.2, 25, 6.1, 0.8, 4.5]]
  },
  ivy: [[13, 9.9, 21.2, 10.3, 0.95], [13, 21.2, 49, 10.4, 0.8, 8.6], [13, 27.4, 34, 7.0, 0.7], [13, 36, 49, 9.8, 0.85], [14, 0, 2, 5.2], [16, 0, 2.2, 5.0], [18, 0, 7, 5.2], [51, 6, 8.2, 9.5], [51, 14.5, 16.8, 10.5], [51, 27, 29.2, 9.8], [51, 41, 43.2, 10.6], [51, 54, 56.2, 9.6], [34, 6, 14, 4.0], [34, 40, 52, 4.4], [60, 24, 27, 5.8]]      // [wall, from, to (m along it), up to]
};
