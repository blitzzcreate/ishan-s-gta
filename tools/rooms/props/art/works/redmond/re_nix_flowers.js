// Spray paint on smooth charcoal boards of cement: a bunch of flowers that falls down the corner of a slim tower, over a waving cloth of dark wine. (Our own version: same wall, size, kind, subject and colors; which flowers fall there, how large, in which order, and the edge of the dark ground are ours, see re_nix_flowers.py.)
work('re_nix_flowers', { at: [27.42, 143.3, 270], title: 'Flowers on 162TEN', by: 'Joe Nix, by 2023', place: 'NE 80th Street at 162nd Avenue NE', wall: '533397114', own: 1 }, s => {
  const w = 2.35, z = [0.02, 0.05, 0.10][s.l];      // (farther off it stands out a little more, or paint and wall could not be told apart)
  s.picture({ r: 0.62 }).face([-w, 6.2, z], [w, 6.2, z], [w, 16.8, z], [-w, 16.8, z]);
  // the same charcoal boards go on below, down to the foot of the tower, and up to the eaves
  s.paint('#454954', { r: 0.7 }).face([-w, 4.25, z], [w, 4.25, z], [w, 6.2, z], [-w, 6.2, z]); s.face([-w, 16.8, z], [w, 16.8, z], [w, 17.0, z], [-w, 17.0, z]);
  if (!s.l) { s.paint('#23252b', { r: 0.9 }); for (const y of [4.80, 6.2]) s.face([-w, y - 0.006, z + 0.001], [w, y - 0.006, z + 0.001], [w, y + 0.006, z + 0.001], [-w, y + 0.006, z + 0.001]); for (const x of [-1.13, 0.09, 1.31]) s.face([x - 0.005, 4.25, z + 0.001], [x + 0.005, 4.25, z + 0.001], [x + 0.005, 6.2, z + 0.001], [x - 0.005, 6.2, z + 0.001]); }
});
