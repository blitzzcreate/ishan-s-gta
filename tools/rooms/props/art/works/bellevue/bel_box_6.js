// Two cabinets of the traffic signals wrapped in printed film: two abstract pictures in thin transparent colors on white, violet, green, turquoise, lemon, magenta, navy. (Our own version: same place, size, mood and colors. Pictures and division are ours: on the large one broad ribbons of a cloth one can see through fall from the lid, turn, cross each other and gather at the foot; on the small one the same cloth from near, hung in deep swags from two corners. See bel_box_6.py.)
// They stand on the straight curb of a planter: the block has nearly upright sides here.
const { large, small, block } = require('./works/bellevue/_cabinet.js');
work('bel_box_6', { own: 1, at: [-188.7, 157.5, 180], title: 'Praise for You, Dive with Me', by: 'Soo Hong, 2022', place: 'NE 7th St and Bellevue Way NE, northeast corner', round: [[-1.375, -0.525, 1.375, 0.525, 0.45], [-1.15, -0.34, 1.05, 0.34, 2.1]] }, s => {
  block(s, 2.75, 1.05, 0.45, 0.02); large(s, 'big', -0.575, 0.45, 0, { eyes: [null, '#6a4aa8'], eyeAt: [0, -0.20] }); small(s, 'small', 0.735, 0.45, 0, { vent: 'right' });
});
