// A traffic signal cabinet wrapped in printed film: winter mountains and their reflection in thick paint. (Our own version: same place, size, subject, kind of paint. Picture and division are ours: the blue hour; one looks down into dark water, and the peaks are seen only upside down in it, with the last glow of the sky below their tips; at the foot a skin of ice breaks into floes, from the lid boughs of fir hang in under their snow. See bel_box_4.py.)
// Its concrete block is low, as its photograph shows (0.18 m).
const { large, block } = require('./works/bellevue/_cabinet.js');
work('bel_box_4', { own: 1, at: [209.6, 273.1, 270], title: 'Winter Reflections, Mountain Beauty', by: "Teresa D'Ambrosio, 2022", place: 'NE 8th St and 108th Ave NE, southeast corner', round: [[-0.76, -0.51, 0.76, 0.51, 0.18], [-0.61, -0.37, 0.61, 0.37, 1.83]] }, s => {
  block(s, 1.52, 1.02, 0.18, 0.05); large(s, 'big', 0, 0.18, 0, { eyes: ['#2f4a5a', '#8a9294'], eyeAt: [-0.06, -0.20] });
});
