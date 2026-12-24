// A traffic signal cabinet wrapped in printed film: brown trout larger than life in thick scratched paint, turquoise and deep blue. (Our own version: same place, size, subject, kind of paint and colors. Picture and division are ours: one looks down from a bridge into clear water; three trout chase each other's tails in a ring round the whole box, over a bed of pebbles with a net of light on it, a fourth leaps on the lid. See bel_box_9.py.)
// Its concrete block is 0.30 m high, as its photograph shows.
const { large, block } = require('./works/bellevue/_cabinet.js');
work('bel_box_9', { own: 1, at: [194.6, -135.3, 90], title: 'Three Brown Trout', by: 'Gail Baker, 2022', place: '108th Ave NE, west sidewalk, south of the corner with NE 4th St', round: [[-0.775, -0.525, 0.775, 0.525, 0.30], [-0.61, -0.37, 0.61, 0.37, 1.95]] }, s => {
  block(s, 1.55, 1.05, 0.30, 0.10); large(s, 'big', 0, 0.30, 0, { eyes: ['#4a8f94', '#8a9294'], eyeAt: [-0.06, -0.16] });
});
