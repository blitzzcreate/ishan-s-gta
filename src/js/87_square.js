// =====================================================================================
// Somebody on foot walks round what stands before Bellevue Square: posts and piers of its porches, tubs and beds of stone, the stair up to a bridge (what and where: 36_square.js).
// =====================================================================================
if (!TEST.nogate) for (const [ax, ay, bx, by, top] of BELSQ.standing()) FOOT.wall({ town: 'bellevue', a: BELSQ.at(ax, ay), b: BELSQ.at(bx, by), y0: 0, y1: top });
