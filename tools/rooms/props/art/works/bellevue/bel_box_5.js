// A traffic signal cabinet wrapped in printed film: pure flat colors, bands and rings, birds built of circles and wedges. (Our own version: same place, size, subject, colors and sharp edges. The picture and its division are ours: instead of level stripes broad arcs that spread like ripples from several middles and run round the edges; over them two birds with spread wings that turn round each other and share one ring as their eye. See bel_box_5.py.)
// Its concrete block is low, as its photograph shows (0.16 m).
const { large, block } = require('./works/bellevue/_cabinet.js');
work('bel_box_5', { own: 1, at: [415.4, 276.4, 180], title: 'Spectrum', by: 'Shima Bhamra, 2022', place: 'NE 8th St and 110th Ave NE, southeast corner', round: [[-0.76, -0.51, 0.76, 0.51, 0.16], [-0.61, -0.37, 0.61, 0.37, 1.81]] }, s => {
  block(s, 1.52, 1.02, 0.16, 0.055); large(s, 'big', 0, 0.16, 0, { eyes: ['#2f9aa4', '#8a9294'], eyeAt: [0.02, -0.12] });
});
