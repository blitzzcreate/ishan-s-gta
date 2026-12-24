// A traffic signal cabinet wrapped in printed film: a pond seen from above, round lily leaves in unreal colors on navy blue, and an open white water lily with its mirror picture. (Our own version: same place, size, subject and colors; number, places and colors of the leaves and every vein are our own, see bel_box_3.py.)
const { large, block } = require('./works/bellevue/_cabinet.js');
work('bel_box_3', { own: 1, at: [-223, 307.5, 330], title: 'Water Lilly', by: 'George Tuton, 2022', place: 'NE 8th St and Bellevue Way NE, northwest corner', round: [[-0.775, -0.525, 0.775, 0.525, 0.45], [-0.61, -0.37, 0.61, 0.37, 2.1]] }, s => {
  block(s, 1.55, 1.05, 0.45); large(s, 'big', 0, 0.45, 0, { eyes: ['#5a62b0', '#20264e'], eyeAt: [0.10, -0.12] });
});
