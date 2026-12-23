// =====================================================================================
// The body of the player's character (49_avatar.js): what can be chosen about it, and what is seen of it where nothing is worn.
// =====================================================================================
{
  const slide = (key, name, ends, o = {}) => AVATAR.field(key, Object.assign({ tab: 'body', name, kind: 'slide', def: 0, ends }, o));
  slide('muscle', 'Muscle', ['Soft', 'Athletic']); slide('chest', 'Chest', ['Flat', 'Full']); slide('waist', 'Waist', ['Narrow', 'Wide']); slide('hips', 'Hips', ['Narrow', 'Wide']); slide('belly', 'Belly', ['Flat', 'Round'], { lo: 0 });
  slide('armsize', 'Arms', ['Thin', 'Strong']); slide('legsize', 'Legs', ['Thin', 'Strong'], { see: 'legs' }); slide('necksize', 'Neck', ['Slim', 'Strong'], { see: 'chest' }); slide('handsize', 'Hands', ['Small', 'Large'], { see: 'hands' });
  AVATAR.field('skin', { tab: 'body', name: 'Skin', kind: 'color', def: 0xd9a47e, swatches: [['Porcelain', 0xf4d6bd], ['Fair', 0xf0c9a8], ['Light', 0xe3b48e], ['Warm', 0xd9a47e], ['Tan', 0xc68e63], ['Olive', 0xb97f57], ['Brown', 0x8d5a3b], ['Deep', 0x6b432b], ['Dark', 0x4a2e20], ['Ebony', 0x33211a]] });
  // which axes of the body each of them moves. What goes together in people goes together here: somebody heavy has a rounder belly and a fuller neck, somebody strong wider shoulders
  AVATAR.axes(c => {
    const f = c.frame * 2 - 1, g = c.frame, b = c.build, m = c.muscle, s = c.shoulders, fat = Math.max(0, b), thin = Math.min(0, b), fit = Math.max(0, m), soft = Math.min(0, m), arm = c.armsize, leg = c.legsize, k = c.necksize, w = c.waist;
    return { frame: f, weight: 1.6 * fat + 1.05 * thin, muscle: 1.15 * fit + 0.9 * soft, shouldersW: 0.95 * s + 0.25 * fit, vShape: 0.55 * s + 0.45 * fit, chest: 0.95 * c.chest * (0.30 + 0.70 * g), pecs: 0.95 * c.chest * (1 - g) + 0.55 * fit * (1 - 0.6 * g), torsoD: 0.35 * c.chest * (1 - g) + 0.15 * fat, waist: 1.7 * w + 0.60 * fat + 0.25 * thin, hips: 1.05 * c.hips + 0.15 * fat, seat: 0.60 * c.hips, belly: 0.60 * c.belly + 0.16 * fat * (1 - 0.4 * g),
      armThick: 0.55 * arm + 0.35 * fat + 0.40 * thin, armMuscle: 0.75 * arm + 0.70 * fit, legMuscle: 0.55 * leg + 0.45 * fit, thigh: 0.65 * leg + 0.30 * fat + 0.40 * thin, calf: 0.40 * leg + 0.20 * fat, neckW: 1.1 * k + 0.25 * fit, neckD: 1.1 * k + 0.20 * fit, neckFat: 0.75 * fat, faceFat: 0.55 * fat + 0.25 * thin, handSize: 0.85 * c.handsize, wristThick: 0.35 * arm + 0.25 * fat };
  });
  AVATAR.part((K, c) => {
    const H = K.cover, T = H.torso, under = 0.022, [low, top] = Array.isArray(T) ? T : [0, T ? null : 1.40], line = typeof top === 'function' ? top : top === null ? (x, z) => 1.486 - 0.046 * smooth01(-0.02, 0.10, z) : () => top;      // (line: how high a top reaches at the neck; without a word about it, that of a round collar)
    const L = [[['head', 'lids', 'lips']], [H.arm < 1.40 ? ['neck', 'trunk', 'arm'] : ['neck', 'trunk'], { see: (x, y, z) => y > Math.max(line(x, z) - under, 1.30) || Math.abs(x) < 0.17 && y > 1.0 && y < Math.min(low + under, 1.17) }]];      // (the neckline, and the waist under a short top)
    if (H.arm > 0.88) L.push(['arm', { to: H.arm + under }]); if (!H.hand) L.push(['hand']); if (H.leg > 0.06) L.push(['leg', { from: (H.calf || 0) - under, to: H.leg + under }]); if (!H.foot) L.push(['foot']); K.flesh(L);
  });
}
