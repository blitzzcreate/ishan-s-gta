// Colored sheets melted onto the roadway from curb to curb: a sun that stands off the middle, zones of bent arms wheeling round it in ever wider arcs across the whole street. (Our own version: same crossing, size, kind and colors; the picture is ours, see re_let_the_sunshine_in.py.)
// The front looks south. The field is as long as our roadway is wide; dark studded plates lie on the sidewalks at both ends.
work('re_let_the_sunshine_in', { at: [-40.02, 12.50, 199.8], title: 'Let the Sunshine In', by: 'Jing Jing Wang, 2023', place: 'Cleveland Street', flat: 1, road: 1, own: 1 }, s => {
  const w = 2.45, l = 3.755, y = 0.012, n = [4, 2, 1][s.l]; s.picture({ r: 0.62 }); for (let i = 0; i < n; i++) { const a = -l + 2 * l * i / n, b = -l + 2 * l * (i + 1) / n; s.face([-w, y, l - (i / n) * 2 * l], [w, y, l - (i / n) * 2 * l], [w, y, l - ((i + 1) / n) * 2 * l], [-w, y, l - ((i + 1) / n) * 2 * l], 0, i / n, 1, (i + 1) / n); }
  if (s.l > 1) return;
  // the plates: cast, a field of small studs, eight on either side with a joint between
  for (const [z0, z1] of [[l + 0.17, l + 0.78], [-l - 0.79, -l - 0.18]]) for (let i = 0; i < 8; i++) { const x0 = -w + i * w / 4 + 0.004, x1 = -w + (i + 1) * w / 4 - 0.004; s.tone = 0.42 + 0.05 * (i * 5 % 4); s.paint('#54585c', { r: 0.7, skin: 'mosaic', m: 0.72, c2: '#3f4347' }).box(x0, 0.13, z0, x1, 0.149, z1, 0, 0, '-y'); s.tone = 0.5; }
  // raised buttons along the middle of the street, two and two, yellow, leading up to the crossing from both sides
  if (!s.l) for (const m of [-1, 1]) for (let k = 0; k < 5; k++) for (const z of [-0.09, 0.09]) s.paint(k === 4 ? '#c9c4b2' : '#d2a93a', { r: 0.35 }).lathe([[0.051, 0], [0.047, 0.010], [0.030, 0.017], [0, 0.019]], 8, { x: m * (w + 0.75 + k * 0.92), z });
});
