// =====================================================================================
// Buildings: procedural facade atlas (colour + roughness/metal/tint-mask + night glow),
// walls split into bays and floors, roofs, rooftop units, awnings, shop signs, landmarks
// =====================================================================================
const PAINT = new PB(), METAL = new PB(), GLOW = new PB();
const FAC = (() => {
  const S = 2048, T = 256, cC = mkCanvas(S, S), cO = mkCanvas(S, S), cE = mkCanvas(S, S);
  const gC = cC.getContext('2d'), gO = cO.getContext('2d'), gE = cE.getContext('2d');
  gC.fillStyle = '#d2d2d2'; gC.fillRect(0, 0, S, S); gO.fillStyle = 'rgb(255,235,0)'; gO.fillRect(0, 0, S, S); gE.fillStyle = '#000'; gE.fillRect(0, 0, S, S);
  const r = mulberry(808), names = {}; let cur = 0;
  const P = {
    wall(x, y, w, h, s) { gC.fillStyle = `rgb(${s},${s},${s})`; gC.fillRect(x, y, w, h); gO.fillStyle = 'rgb(255,235,0)'; gO.fillRect(x, y, w, h); },
    trim(x, y, w, h, c, rough = 205) { gC.fillStyle = c; gC.fillRect(x, y, w, h); gO.fillStyle = `rgb(0,${rough},0)`; gO.fillRect(x, y, w, h); },
    metal(x, y, w, h, c) { gC.fillStyle = c; gC.fillRect(x, y, w, h); gO.fillStyle = 'rgb(0,100,180)'; gO.fillRect(x, y, w, h); },
    glass(x, y, w, h, o = {}) {
      const gr = gC.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, o.top || '#6d8aa5'); gr.addColorStop(1, o.bot || '#9ab3c7'); gC.fillStyle = gr; gC.fillRect(x, y, w, h);
      gC.save(); gC.beginPath(); gC.rect(x, y, w, h); gC.clip(); gC.fillStyle = 'rgba(255,255,255,0.10)'; gC.beginPath(); gC.moveTo(x + w * 0.12, y + h); gC.lineTo(x + w * 0.5, y); gC.lineTo(x + w * 0.72, y); gC.lineTo(x + w * 0.34, y + h); gC.fill(); gC.restore();
      gO.fillStyle = 'rgb(0,24,235)'; gO.fillRect(x, y, w, h);
      if (o.lit) { const ge = gE.createLinearGradient(0, y, 0, y + h); ge.addColorStop(0, o.lit); ge.addColorStop(1, o.lit2 || o.lit); gE.fillStyle = ge; gE.fillRect(x, y, w, h); }
    },
    shade(x, y, w, h, a) { gC.fillStyle = `rgba(0,0,0,${a})`; gC.fillRect(x, y, w, h); },
    emi(x, y, w, h, c) { gE.fillStyle = c; gE.fillRect(x, y, w, h); },
    speck(n, a) { for (let k = 0; k < n; k++) { gC.fillStyle = r() < 0.5 ? `rgba(0,0,0,${a})` : `rgba(255,255,255,${a})`; gC.fillRect(r() * T, r() * T, 1 + r() * 2, 1 + r() * 2); } }
  };
  function tile(name, fn) { const i = cur++; names[name] = i; const ox = (i % 8) * T, oy = Math.floor(i / 8) * T; for (const g of [gC, gO, gE]) { g.save(); g.beginPath(); g.rect(ox, oy, T, T); g.clip(); g.translate(ox, oy); } fn(); for (const g of [gC, gO, gE]) g.restore(); }
  const WARM = 'rgb(255,214,150)', WARM2 = 'rgb(214,160,96)', COOL = 'rgb(214,228,255)', DIM = 'rgb(120,96,64)';
  const bgStucco = () => { P.wall(0, 0, T, T, 214); P.speck(240, 0.045); P.shade(0, 0, T, 2, 0.12); };
  const bgBrick = () => { P.wall(0, 0, T, T, 206); for (let row = 0; row < 16; row++) { const off = (row % 2) * 20; for (let k = -1; k < 7; k++) P.wall(k * 40 + off + 1, row * 16 + 1, 38, 14, 138 + Math.floor(r() * 56)); } };
  const bgSiding = () => { P.wall(0, 0, T, T, 218); for (let y = 0; y < T; y += 13) { P.shade(0, y + 11, T, 2, 0.24); P.shade(0, y, T, 1, 0.05); } };
  const bgConc = () => { P.wall(0, 0, T, T, 202); P.speck(300, 0.05); P.shade(0, 0, T, 2, 0.22); P.shade(0, 0, 2, T, 0.2); P.shade(127, 0, 2, T, 0.1); P.shade(0, 127, T, 2, 0.1); for (const [x, y] of [[32, 32], [96, 32], [160, 32], [224, 32], [32, 160], [96, 160], [160, 160], [224, 160]]) P.shade(x, y, 4, 4, 0.3); };
  const bgPanel = () => { P.wall(0, 0, T, T, 208); P.shade(0, 0, T, 2, 0.2); for (let x = 0; x < T; x += 64) P.shade(x, 0, 2, T, 0.14); };
  function win(x, y, w, h, o = {}) {
    const fr = o.frame || '#f1eee6';
    P.shade(x - 9, y - 9, w + 18, h + 22, 0.09); P.trim(x - 6, y - 6, w + 12, h + 12, fr); P.glass(x, y, w, h, o);
    if (o.curtain) { P.trim(x, y, w * 0.22, h, o.curtain, 240); P.trim(x + w * 0.78, y, w * 0.22, h, o.curtain, 240); if (o.lit) { P.emi(x, y, w * 0.22, h, DIM); P.emi(x + w * 0.78, y, w * 0.22, h, DIM); } }
    if (o.blinds) { const bh = h * o.blinds; for (let yy = y; yy < y + bh; yy += 5) P.trim(x, yy, w, 3, '#e8e5db', 240); if (o.lit) P.emi(x, y, w, bh, 'rgb(170,132,84)'); }
    if (o.mull) for (let k = 1; k <= o.mull; k++) P.trim(x + w * k / (o.mull + 1) - 2, y, 4, h, fr);
    if (o.transom) P.trim(x, y + h * o.transom - 2, w, 4, fr);
    if (o.sill !== false) { P.trim(x - 11, y + h + 6, w + 22, 7, '#e3dfd5'); P.shade(x - 11, y + h + 13, w + 22, 4, 0.2); }
  }
  tile('plain', bgStucco); tile('brickBlank', bgBrick); tile('sidingBlank', bgSiding); tile('concBlank', bgConc); tile('panelBlank', bgPanel);
  tile('coping', () => { P.trim(0, 0, T, T, '#d9d6cd'); P.shade(0, 200, T, 56, 0.25); });
  const V = [{ mull: 1 }, { mull: 1, lit: WARM, lit2: WARM2, blinds: 0.45 }, { lit: WARM, lit2: WARM2, curtain: '#b8a88c' }, { blinds: 0.8 }];
  V.forEach((v, k) => tile('st_w' + k, () => { bgStucco(); win(58, 70, 140, 128, v); }));
  V.forEach((v, k) => tile('br_w' + k, () => { bgBrick(); P.trim(52, 50, 152, 12, '#d6d0c2'); win(64, 70, 128, 132, Object.assign({ frame: '#ece8dd' }, v)); }));
  V.forEach((v, k) => tile('sd_w' + k, () => { bgSiding(); if (k === 3) { P.trim(52, 60, 22, 148, '#2f4a3c'); P.trim(182, 60, 22, 148, '#2f4a3c'); } P.trim(70, 56, 116, 156, '#ffffff'); win(78, 64, 100, 136, Object.assign({ frame: '#ffffff', transom: 0.5, sill: false }, v, { mull: 0 })); P.trim(64, 208, 128, 8, '#ffffff'); }));
  tile('co_louver', () => { bgConc(); P.metal(66, 86, 124, 96, '#7c8185'); for (let y = 90; y < 180; y += 8) P.shade(66, y, 124, 3, 0.35); });
  tile('co_door', () => { bgConc(); P.metal(78, 106, 100, 150, '#6c7175'); P.shade(127, 106, 2, 150, 0.4); P.trim(92, 84, 72, 10, '#3a3d40'); P.emi(92, 84, 72, 10, 'rgb(255,226,170)'); P.shade(78, 250, 100, 6, 0.3); });
  [{}, { lit: COOL }, { lit: COOL, blinds: 0.3 }, { lit: 'rgb(255,236,200)' }].forEach((v, k) => tile('of_r' + k, () => { bgPanel(); P.trim(0, 54, T, 144, '#353b41'); P.glass(0, 60, T, 132, Object.assign({ top: '#5e7b96', bot: '#8fa9bf' }, v)); if (v.blinds) { for (let yy = 60; yy < 100; yy += 5) P.trim(0, yy, T, 3, '#dfe1e2', 240); P.emi(0, 60, T, 40, 'rgb(150,160,190)'); } for (let x = 0; x <= T; x += 64) P.trim(x - 2, 54, 4, 144, '#2c3136'); P.trim(0, 150, T, 3, '#2c3136'); }));
  function storefront(o) {
    bgStucco(); P.shade(0, 46, T, 8, 0.18); P.trim(0, 54, T, 202, '#2a2e32');
    const g1 = { top: '#5f7c96', bot: '#93adc2' }; if (o.lit) { g1.lit = o.lit; g1.lit2 = o.lit2 || o.lit; }
    for (const [x, w] of (o.door ? [[6, 76], [174, 76]] : [[6, 78], [89, 78], [172, 78]])) { P.glass(x, 60, w, 30, g1); P.glass(x, 96, w, 120, g1); }
    P.trim(0, 220, T, 36, o.base || '#3d4145'); P.shade(0, 220, T, 3, 0.3);
    if (o.door) { P.trim(86, 60, 84, 196, '#22262a'); P.glass(92, 66, 72, 24, g1); P.glass(92, 98, 72, 152, g1); P.metal(152, 150, 5, 44, '#c9ccd0'); }
    if (o.posters) { P.trim(16, 120, 34, 46, '#c94f3a', 230); P.trim(184, 110, 42, 30, '#e7c24a', 230); P.trim(100, 104, 40, 22, '#1b1b1b'); P.emi(100, 104, 40, 22, 'rgb(255,40,40)'); gC.fillStyle = '#ff5a4a'; gC.font = 'bold 15px system-ui,sans-serif'; gC.textAlign = 'center'; gC.fillText('OPEN', 120, 120); gE.fillStyle = '#ff7060'; gE.font = 'bold 15px system-ui,sans-serif'; gE.textAlign = 'center'; gE.fillText('OPEN', 120, 120); }
    if (o.lit) { P.emi(12, 150, 60, 4, 'rgb(120,90,60)'); P.emi(180, 170, 50, 4, 'rgb(120,90,60)'); }
  }
  tile('sf_0', () => storefront({ lit: 'rgb(255,232,196)', lit2: 'rgb(226,180,120)' })); tile('sf_1', () => storefront({ door: 1, lit: 'rgb(255,232,196)', lit2: 'rgb(226,180,120)' }));
  tile('sf_2', () => storefront({ posters: 1, lit: 'rgb(255,226,186)', lit2: 'rgb(210,160,110)', base: '#5a3b2a' })); tile('sf_3', () => storefront({ base: '#33373b' }));
  tile('cg_lobby', () => { bgStucco(); P.trim(56, 78, 144, 12, '#c9c5bb'); P.shade(56, 90, 144, 5, 0.25); P.trim(72, 94, 112, 162, '#3a3026'); P.glass(78, 100, 48, 156, { lit: WARM, lit2: WARM2 }); P.glass(130, 100, 48, 156, { lit: WARM, lit2: WARM2 }); P.metal(122, 170, 4, 40, '#d0c7a8'); P.metal(130, 170, 4, 40, '#d0c7a8'); });
  tile('cg_vent', () => { bgStucco(); P.metal(40, 146, 176, 74, '#8a8e90'); for (let y = 150; y < 218; y += 7) P.shade(40, y, 176, 3, 0.35); });
  tile('cg_win', () => { bgStucco(); win(64, 96, 128, 100, { mull: 1, blinds: 0.6 }); });
  tile('hs_door', () => { bgSiding(); P.trim(88, 92, 80, 164, '#ffffff'); P.trim(96, 100, 64, 156, '#7f2d22', 170); P.shade(104, 110, 48, 60, 0.12); P.shade(104, 180, 48, 62, 0.12); P.metal(148, 180, 6, 6, '#d8c890'); P.trim(176, 108, 10, 16, '#222'); P.emi(176, 108, 10, 16, 'rgb(255,220,160)'); P.trim(70, 246, 116, 10, '#b9b6ae'); });
  tile('hs_win', () => { bgSiding(); P.trim(56, 76, 144, 126, '#ffffff'); win(64, 84, 128, 110, { frame: '#ffffff', mull: 1, transom: 0.5, lit: WARM, lit2: WARM2, sill: false }); });
  [{}, { lit: WARM, lit2: WARM2 }, { lit: WARM, lit2: WARM2, curtain: '#c9bda6' }, { blinds: 0.7 }].forEach((v, k) => tile('bal_' + k, () => {
    bgStucco(); P.trim(46, 58, 164, 162, '#3b3f44'); P.glass(52, 64, 74, 150, v); P.glass(130, 64, 74, 150, v);
    if (v.curtain) { P.trim(52, 64, 20, 150, v.curtain, 240); P.emi(52, 64, 20, 150, DIM); } if (v.blinds) { for (let yy = 64; yy < 64 + 150 * v.blinds; yy += 5) P.trim(52, yy, 152, 3, '#e8e5db', 240); }
    P.trim(18, 214, 220, 12, '#c7c3b9'); P.shade(18, 226, 220, 8, 0.28); P.metal(18, 148, 220, 4, '#3a3d40'); for (let x = 20; x < 238; x += 11) P.metal(x, 152, 2, 62, '#3a3d40');
  }));
  const og = door => { bgPanel(); P.trim(0, 50, T, 206, '#2e3338'); for (const x of [4, 68, 132, 196]) P.glass(x, 56, 58, 174, { top: '#5e7b96', bot: '#8fa9bf', lit: COOL, lit2: 'rgb(170,186,220)' }); P.trim(0, 232, T, 24, '#3a3e42'); if (door) { P.trim(86, 86, 84, 170, '#1f2327'); P.glass(92, 92, 34, 164, { lit: COOL }); P.glass(130, 92, 34, 164, { lit: COOL }); P.metal(122, 160, 3, 46, '#cfd3d6'); P.metal(131, 160, 3, 46, '#cfd3d6'); } };
  tile('og_glass', () => og(false)); tile('og_door', () => og(true));
  tile('hall_win', () => { bgSiding(); P.trim(86, 30, 84, 190, '#ffffff'); P.glass(94, 38, 68, 174, { lit: WARM, lit2: WARM2 }); for (let k = 1; k < 3; k++) P.trim(94 + k * 68 / 3 - 1.5, 38, 3, 174, '#fff'); for (let k = 1; k < 6; k++) P.trim(94, 38 + k * 29 - 1.5, 68, 3, '#fff'); P.trim(80, 220, 96, 8, '#fff'); });
  tile('hall_door', () => { bgSiding(); P.trim(70, 40, 116, 216, '#ffffff'); P.glass(80, 50, 96, 40, { lit: WARM }); P.trim(80, 98, 46, 158, '#5b2f22', 170); P.trim(130, 98, 46, 158, '#5b2f22', 170); P.metal(122, 176, 4, 8, '#d8c890'); P.metal(130, 176, 4, 8, '#d8c890'); });
  // ---- the newer blocks of flats: smooth panels with fine joints, big dark-framed windows, glass shop fronts, and the open decks of a parking garage
  const DK = '#202327', bgPan = () => { P.wall(0, 0, T, T, 228); P.shade(0, 0, T, 1, 0.18); P.shade(0, 0, 1, T, 0.1); P.shade(127, 0, 1, T, 0.06); P.speck(80, 0.018); };
  const apWin = (x, y, w, h, o = {}) => {
    P.shade(x - 7, y - 5, w + 14, h + 12, 0.07); P.trim(x - 4, y - 4, w + 8, h + 8, DK, 120); P.glass(x, y, w, h, Object.assign({ top: '#4a657d', bot: '#7d95a9' }, o));
    if (o.blinds) { const bh = h * o.blinds; for (let yy = y; yy < y + bh; yy += 5) P.trim(x, yy, w, 3, '#dcdad2', 240); if (o.lit) P.emi(x, y, w, bh, 'rgb(170,132,84)'); }
    P.trim(x + w * (o.split || 0.5) - 1.5, y, 3, h, DK, 120); if (o.tr) P.trim(x, y + h * o.tr - 1.5, w, 3, DK, 120);
  };
  [{}, { lit: WARM, lit2: WARM2 }, { blinds: 0.5 }, { lit: COOL, blinds: 0.3 }].forEach((v, k) => tile('ap_w' + k, () => { bgPan(); apWin(52, 68, 152, 138, v); }));
  [{}, { lit: WARM, lit2: WARM2 }].forEach((v, k) => tile('ap_d' + k, () => { bgPan(); apWin(34, 50, 188, 200, Object.assign({ split: 0.42, tr: 0.2 }, v)); }));       // a glazed door to a balcony that is built in front of it
  [{}, { lit: WARM, lit2: WARM2 }].forEach((v, k) => tile('ap_b' + k, () => { bgPan(); apWin(34, 50, 188, 178, Object.assign({ split: 0.42, tr: 0.2 }, v)); P.trim(12, 228, 232, 10, '#2c2f33', 150); P.shade(12, 238, 232, 6, 0.3); P.metal(12, 148, 232, 4, '#2c2f33'); for (let x = 14; x < 244; x += 12) P.metal(x, 152, 2, 76, '#2c2f33'); }));   // the same with its balcony painted on (walls nobody drives past)
  [{}, { lit: WARM, lit2: WARM2 }].forEach((v, k) => tile('ap_s' + k, () => { bgPan(); P.trim(38, 0, 180, T, '#23262a', 110); P.glass(46, 58, 164, 140, Object.assign({ top: '#435c73', bot: '#6c8397' }, v)); P.trim(126, 58, 3, 140, '#23262a', 110); P.shade(38, 50, 180, 2, 0.5); P.shade(38, 204, 180, 2, 0.5); }));   // a window in a dark strip that runs the height of the building
  tile('ap_blank', bgPan);
  const apShop = o => { bgPan(); P.trim(0, 40, T, 216, '#1b1e21', 120); P.trim(0, 0, T, 40, '#2b2e32', 150); P.shade(0, 40, T, 4, 0.5); const g1 = { top: '#48627a', bot: '#8097aa', lit: o.lit, lit2: o.lit2 }; for (const [x, w] of (o.door ? [[5, 76], [175, 76]] : [[5, 121], [130, 121]])) P.glass(x, 50, w, 194, g1); if (o.door) { P.glass(87, 72, 39, 172, g1); P.glass(130, 72, 39, 172, g1); P.metal(121, 150, 3, 48, '#c9ccd0'); P.metal(132, 150, 3, 48, '#c9ccd0'); } P.trim(0, 246, T, 10, '#3a3d41'); if (o.lit) { P.emi(18, 128, 70, 4, 'rgb(120,90,60)'); P.emi(150, 150, 60, 4, 'rgb(120,90,60)'); } };
  tile('ap_sf0', () => apShop({ lit: 'rgb(255,236,204)', lit2: 'rgb(230,190,130)' })); tile('ap_sf1', () => apShop({})); tile('ap_sfd', () => apShop({ door: 1, lit: 'rgb(255,236,204)', lit2: 'rgb(230,190,130)' }));
  tile('gar_0', () => { P.trim(0, 0, T, 122, '#15171a', 245); P.wall(0, 122, T, 134, 206); P.speck(160, 0.04); P.shade(0, 122, T, 3, 0.3); P.shade(0, 249, T, 7, 0.28); P.wall(0, 0, 30, 122, 192); P.shade(30, 0, 3, 122, 0.4); P.emi(60, 8, 60, 5, 'rgb(190,200,215)'); P.emi(170, 8, 60, 5, 'rgb(190,200,215)'); });
  // ---- towers: glass that takes the colour of its building (the tint reaches it, unlike the glass of the windows above), in a grid of light metal
  const glT = (x, y, w, h, o = {}) => {
    const gr = gC.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, o.top || '#aebdc9'); gr.addColorStop(1, o.bot || '#dfe7ec'); gC.fillStyle = gr; gC.fillRect(x, y, w, h);
    gC.save(); gC.beginPath(); gC.rect(x, y, w, h); gC.clip(); gC.fillStyle = 'rgba(255,255,255,0.09)'; gC.beginPath(); gC.moveTo(x + w * 0.1, y + h); gC.lineTo(x + w * 0.5, y); gC.lineTo(x + w * 0.74, y); gC.lineTo(x + w * 0.34, y + h); gC.fill(); gC.restore();
    gO.fillStyle = 'rgb(255,' + (o.rough || 24) + ',235)'; gO.fillRect(x, y, w, h);
    if (o.lit) { const ge = gE.createLinearGradient(0, y, 0, y + h); ge.addColorStop(0, o.lit); ge.addColorStop(1, o.lit2 || o.lit); gE.fillStyle = ge; gE.fillRect(x, y, w, h); }
  };
  const MUL = '#9ba2a7', mull = (xs, ys) => { for (const x of xs) P.metal(x, 0, 4, T, MUL); for (const y of ys) P.metal(0, y, T, 4, MUL); };
  [{}, { lit: 'rgb(196,212,240)' }, { lit: 'rgb(214,228,255)', blinds: 0.3 }].forEach((v, k) => tile('tw_g' + k, () => {      // a bay of curtain wall, one storey of it: clear glass above a band of darker glass that hides the floor
    glT(0, 0, T, 196, v); glT(0, 196, T, 60, { top: '#8c9aa6', bot: '#9fadb8', rough: 60 }); P.emi(0, 196, T, 60, '#000');
    if (v.blinds) { for (let yy = 4; yy < 196 * v.blinds; yy += 6) { gC.fillStyle = 'rgba(235,238,240,0.55)'; gC.fillRect(0, yy, T, 3); } }
    if (v.lit) { P.emi(0, 150, T, 46, 'rgb(60,60,70)'); P.emi(30, 120, 70, 30, 'rgb(40,44,52)'); P.emi(150, 110, 60, 40, 'rgb(40,44,52)'); }      /* desks and people against the light */
    mull([0, 126, 252], [0, 194]);
  }));
  [{}, { lit: WARM, lit2: WARM2 }, { bal: 1 }, { bal: 1, lit: WARM, lit2: WARM2 }].forEach((v, k) => tile('tw_v' + k, () => {      // a bay of flats in a tower: glass from floor to ceiling between the white edges of the floors; with a balcony, its glass rail
    glT(0, 0, T, 214, v); P.trim(0, 214, T, 42, '#e4e4e0', 190); P.shade(0, 214, T, 3, 0.25); P.emi(0, 214, T, 42, '#000');
    P.metal(0, 0, 3, 214, '#5c6268'); P.metal(84, 0, 3, 214, '#5c6268'); P.metal(170, 0, 3, 214, '#5c6268'); P.metal(253, 0, 3, 214, '#5c6268');
    if (v.lit) { P.emi(0, 0, 84, 214, DIM); gC.fillStyle = 'rgba(200,190,170,0.5)'; gC.fillRect(3, 0, 26, 214); }      /* a drawn curtain */
    if (v.bal) { gC.fillStyle = 'rgba(225,235,240,0.5)'; gC.fillRect(0, 128, T, 86); gO.fillStyle = 'rgb(255,40,200)'; gO.fillRect(0, 128, T, 86); P.metal(0, 126, T, 4, '#c9ced2'); P.trim(0, 208, T, 10, '#d6d6d2', 190); P.emi(0, 128, T, 86, 'rgba(0,0,0,0.55)'); }
  }));
  tile('tw_x', () => { glT(0, 0, T, T, { top: '#8794a0', bot: '#9aa7b2', rough: 90 }); for (let y = 10; y < T; y += 12) P.shade(0, y, T, 4, 0.22); mull([0, 126, 252], [0]); });      // a plant floor: louvres behind the same grid
  const map = texFrom(cC, { aniso: 8 }), orm = texFrom(cO, { srgb: false, aniso: 4 }), emi = texFrom(cE, { aniso: 4 });
  const mat = new THREE.MeshStandardMaterial({ map, roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 1, emissiveMap: emi, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: 0, envMapIntensity: 1.15 });
  mat.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 tint;\nvarying vec3 vTint;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvTint = tint;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTint;').replace('#include <map_fragment>',
      '#ifdef USE_MAP\n vec4 texelColor = texture2D( map, vUv );\n texelColor = mapTexelToLinear( texelColor );\n float tm = texture2D( roughnessMap, vUv ).r;\n diffuseColor.rgb *= texelColor.rgb * mix( vec3( 1.0 ), vTint, tm );\n#endif');
  };
  const uv = (i, fy0 = 0, fy1 = 1) => { const ox = (i % 8) * T, oy = Math.floor(i / 8) * T; return [(ox + 1.5) / S, 1 - (oy + fy1 * T - 1.5) / S, (ox + T - 1.5) / S, 1 - (oy + fy0 * T + 1.5) / S]; };
  return { names, uv, mat };
})();
NIGHT.hooks.push(t => { FAC.mat.emissiveIntensity = t.night >= 1 ? 1.25 : t.night > 0 ? 0.55 : 0; });
litWave(FAC.mat, { cells: 0.6 });      // rooms come on a few at a time

// ----------------------------------------------------------------------------- sign atlas (all text in the scene)
const SGN = (() => {
  const W = 4096, H = 2048, c = mkCanvas(W, H), g = c.getContext('2d'); let x = 0, y = 0, rowH = 0;
  function alloc(w, h) { if (x + w > W) { x = 0; y += rowH + 3; rowH = 0; } if (y + h > H) return null; const rc = [x, y, w, h]; x += w + 3; rowH = Math.max(rowH, h); return rc; }
  function rr_(X, Y, w, h, r) { g.beginPath(); g.moveTo(X + r, Y); g.arcTo(X + w, Y, X + w, Y + h, r); g.arcTo(X + w, Y + h, X, Y + h, r); g.arcTo(X, Y + h, X, Y, r); g.arcTo(X, Y, X + w, Y, r); g.closePath(); }
  function text(lines, o = {}) {
    if (!Array.isArray(lines)) lines = [lines]; const px = o.px || 54, fonts = lines.map((l, i) => `${o.weight || 'bold'} ${Math.round(px * (i ? (o.sub || 0.5) : 1))}px ${o.font || 'system-ui,-apple-system,Segoe UI,sans-serif'}`);
    let tw = 0; lines.forEach((l, i) => { g.font = fonts[i]; tw = Math.max(tw, g.measureText(l).width); });
    const pad = o.pad !== undefined ? o.pad : Math.round(px * 0.5), w = Math.min(o.maxPx || 1200, Math.ceil(tw) + pad * 2), h = Math.round(px * (1.5 + (lines.length - 1) * (o.sub || 0.5) * 1.25));
    const rc = alloc(w, h); if (!rc) return null;
    g.save(); g.translate(rc[0], rc[1]);
    if (o.bg) { g.fillStyle = o.bg; rr_(0, 0, w, h, o.round !== undefined ? o.round : 8); g.fill(); }
    if (o.border) { g.strokeStyle = o.border; g.lineWidth = o.bw || 4; rr_(4, 4, w - 8, h - 8, Math.max(2, (o.round !== undefined ? o.round : 8) - 3)); g.stroke(); }
    g.fillStyle = o.fg || '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; let yy = lines.length > 1 ? px * 0.78 : h / 2 + px * 0.04;
    lines.forEach((l, i) => { g.font = fonts[i]; g.fillText(l, w / 2, yy, w - pad * 1.2); yy += px * (i ? (o.sub || 0.5) * 1.2 : 0.62 + (o.sub || 0.5) * 0.62); });
    g.restore();
    return { uv: [(rc[0] + 0.5) / W, 1 - (rc[1] + h - 0.5) / H, (rc[0] + w - 0.5) / W, 1 - (rc[1] + 0.5) / H], aspect: w / h };
  }
  return { c, g, text, alloc, W, H, qb: new QB(), lit: new QB() };
})();
const STY = [['#1d2a3a', '#f4efe2', 'bold', 'Georgia,serif'], ['#f3efe6', '#22313f', 'bold', ''], ['#262626', '#f0c75e', 'bold', 'Georgia,serif'], ['#7a1f1f', '#fff4e0', 'bold', ''], ['#1f4d3a', '#f6f1e4', '600', '"Trebuchet MS",system-ui,sans-serif'],
['#ffffff', '#b3261e', 'bold', ''], ['#0f3d5c', '#ffffff', '600', ''], ['#3b2a20', '#f2e3c6', 'italic bold', 'Georgia,serif'], ['#e9e1cf', '#5a2d0c', 'bold', 'Georgia,serif'], ['#141414', '#ffffff', '500', ''], ['#4a2a55', '#f7eefc', 'bold', ''], ['#e8b923', '#1d1d1d', 'bold', '']];
const placedSigns = [];
function wallSign(x, z, h, y, label, o = {}) {
  const hs = hashStr(label + (o.salt || '')), st = o.sty || STY[Math.floor(hs * STY.length)];
  const t = SGN.text(label, { px: o.px || 54, bg: st[0], fg: st[1], weight: st[2], font: st[3] || undefined, border: o.border, round: o.round }); if (!t) return null;
  let hh = o.hh || 0.6, w = hh * t.aspect; if (w > (o.maxW || 4.4)) { w = o.maxW || 4.4; hh = w / t.aspect; }
  for (let k = 0; k < 4; k++) { if (!placedSigns.some(s => angDiff(s.h, h) < 30 && Math.hypot(s.x - x, s.z - z) < (s.w + w) / 2 + 0.25 && Math.abs(s.y - y) < (s.hh + hh) / 2 + 0.08)) break; y += 0.72; }
  placedSigns.push({ x, z, h, y, w, hh });
  (o.lit === false ? SGN.qb : SGN.lit).sign(x, y - hh / 2, z, h, w, hh, t.uv, o.push || 0.08);
  return { y, w, hh };
}

// ----------------------------------------------------------------------------- walls
const PAL = {
  store: [0xd8c9a8, 0xb9b2a6, 0xc8b8a0, 0xa9b39c, 0x9fb0bd, 0xe6e2d8, 0xc89f86, 0xd4b77a, 0x8e9aa3], brick: [0x9a5a44, 0x7d5a47, 0xb08a66, 0x6d4c41, 0xa8674c],
  mixed: [0xd9d2c2, 0xb7b0a2, 0xc2a98a, 0x9aa7ad, 0xe3ded2, 0xa58f7a, 0x8d9a8a], condo: [0xdccfb4, 0xc4b8a4, 0xe5e0d4, 0xa9b4b0, 0xc9a98c, 0xb3a58f],
  office: [0xb8bcc0, 0xa8b0b5, 0xc9c4b8, 0x9aa4ab], concrete: [0x9c9c98, 0x8a8d8f], house: [0xe8e6df, 0x8fa3b3, 0x9dab8e, 0xcdbf9f, 0x6f7479, 0xd9c77e, 0x9b5448, 0xb9c3c9],
  stucco: [0xd8cdb8, 0xc9bca4, 0xe2ddd0, 0xb0b8b4, 0xbfa48a], hall: [0xf3f1ea],
  apt: [0xdedfe0, 0xe6e4de, 0xcfd3d6], hotel: [0xe2e0da], apt_old: [0xcdbf9f, 0xbfb49c], mall: [0xd8c7a4], garage: [0xbdb8ae], wood: [0x8f9296],
  tower: [0x6f93b4, 0x7fa5a3, 0x8b9aa6, 0x5f7f9f, 0x9db4c2, 0x6d8a7f, 0x7a8fa8], rtower: [0x86a6bd, 0x9bb5c4, 0x7d9cae, 0x8fb0a8]
};
const TWALL = [0xd8dadb, 0xb9bcbf, 0xe6e2d8, 0x8d9296, 0xcfd3d6];      // what a tower nobody has looked at is clad in besides its glass
const STYLE = { store: ['plain', 3.6], brick: ['brickBlank', 3.4], mixed: ['plain', 3.5], condo: ['plain', 3.6], office: ['panelBlank', 3.2], concrete: ['concBlank', 4.0], house: ['sidingBlank', 3.0], stucco: ['plain', 3.4], hall: ['sidingBlank', 3.2], apt: ['ap_blank', 3.5], hotel: ['ap_blank', 3.5], apt_old: ['plain', 3.6], mall: ['plain', 4.4], garage: ['concBlank', 4.2], wood: ['sidingBlank', 3.4], tower: ['panelBlank', 3.2], rtower: ['ap_blank', 3.4] };
const MODERN = { apt: 1, hotel: 1, garage: 1 }, TOWER = { tower: 1, rtower: 1 }, APT3 = [0xdcdcda, 0x8c9198, 0x3c4046];     // the newer blocks are built another way (see modernWalls); the three colours of one nobody noted
// roofs by colour, where the colour is known: a white membrane, pale or dark gravel, brown and green-grey shingles, a paved deck
const GABC = { dark: 0x6a6c70, brown: 0x9a7a5e, sage: 0x93a596, teal: 0x6fae8f, mid: 0x8c8a88, gray: 0xa9aaac, white: 0xc9c9c6, tan: 0xb39a7c };      // pitched roofs: shingle and standing-seam metal
const ROOFC = { white: [0xe7e7e3, 0], gray: [0xffffff, 1], mid: [0xb4b4b6, 1], dark: [0x6a6d72, 1], tan: [0xd9c8a6, 1], brown: [0xb48c6c, 1], deck: [0xcfcbc2, 1], plaza: [0xe2d8c2, 1], green: [0x8fae5e, 1], sage: [0xa4b4a6, 1] };
const facB = { p: [], u: [], n: [], t: [] };
function fq(a, b, y0, y1, uv, tint) {
  const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1, nx = dz / L, nz = -dx / L, [u0, v0, u1, v1] = uv;
  for (const q of [[a[0], y0, a[1], u0, v0], [b[0], y1, b[1], u1, v1], [b[0], y0, b[1], u1, v0], [a[0], y0, a[1], u0, v0], [a[0], y1, a[1], u0, v1], [b[0], y1, b[1], u1, v1]]) { facB.p.push(q[0], q[1], q[2]); facB.u.push(q[3], q[4]); facB.n.push(nx, 0, nz); facB.t.push(tint.r, tint.g, tint.b); }
}
function polyArea(P) { let a = 0; for (let i = 0, j = P.length - 1; i < P.length; j = i++) a += (P[j][0] + P[i][0]) * (P[j][1] - P[i][1]); return Math.abs(a / 2); }
function facesStreet(mx, mz, nx, nz) { for (let t = 1.5; t <= 15; t += 1.5) if (onRoad(mx + nx * t, mz + nz * t)) return true; return false; }
const roofPolys = [], roofYs = [], gableQB = new QB(), roofBy = {}, gableBy = {};
// A newer block: every bay keeps its colour and its kind (window, balcony, dark strip) from the first floor to the roof, the colours change
// from one pair of bays to the next, shops or a brick base at street level, real balconies and a canopy over the pavement where a street runs past.
function modernWalls(b, r) {
  const N = FAC.names, P = b.P, n = P.length, C3 = (b.c || APT3).map(col), c0 = C3[0], c1 = C3[1] || c0, c2 = C3[2] || c1, white = col(0xffffff), dark = col(0x2a2d31);
  const base = b.y0 || 0, gf = Math.min(b.gf, b.h - base), lv = Math.max(1, b.lv), up = lv > 1 ? (b.h - base - gf) / (lv - 1) : 0, pat = b.pat || 'bays', bal = b.bal === undefined ? 2 : b.bal, hotel = b.style === 'hotel', garage = b.style === 'garage';
  const topC = b.top !== undefined ? col(b.top) : null, baseC = (b.base === 'brick' || b.base === 'pier') ? col(b.cb || 0x8f4a3c) : col(0xb9b6ae), railC = b.rail === 'w' ? col(0xe4e4e0) : b.rail === 'g' ? col(0x86aac6) : dark, awC = b.aw !== undefined ? col(b.aw) : null; let mod = 0;
  const seed0 = Math.floor(hashStr(b.id) * 1e9);
  for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 0.35) continue;
    const blank = L < 2.6, nb = blank ? 1 : Math.max(1, Math.round(L / 3.5)), nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L, ry = Math.atan2(nx, nz), bw = L / nb;
    const street = !blank && facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, nx, nz), isFront = i === b.front;
    for (let j = 0; j < nb; j++, mod++) {
      const pa = [lerp(a[0], c[0], j / nb), lerp(a[1], c[1], j / nb)], pb = [lerp(a[0], c[0], (j + 1) / nb), lerp(a[1], c[1], (j + 1) / nb)], mx = (pa[0] + pb[0]) / 2, mz = (pa[1] + pb[1]) / 2;
      const g = Math.floor(mod / (pat === 'halves' ? 8 : 2)), hsh = mulberry(seed0 + g * 7919)(), strip = pat === 'strips' && mod % 3 === 1;
      const bc = (pat === 'solid' || pat === 'strips' || pat === 'bands') ? c0 : pat === 'halves' ? (g % 2 ? c1 : c0) : hsh < 0.5 ? c0 : hsh < 0.82 ? c1 : c2;
      const balc = !hotel && !garage && !strip && !blank && (bal >= 3 || (bal === 2 && mod % 2 === 0) || (bal === 1 && mod % 4 === 0));
      for (let f = 0; f < lv; f++) {
        const y0 = base + (f === 0 ? 0 : gf + up * (f - 1)), y1 = base + (f === 0 ? gf : gf + up * f); let name, tc = bc;
        if (garage) { name = 'gar_0'; tc = c0; }
        else if (blank) name = 'ap_blank';
        else if (f === 0 && !base) {
          if (b.base === 'retail' && street) { name = (isFront && j === Math.floor(nb / 2)) ? 'ap_sfd' : r() < 0.72 ? 'ap_sf0' : 'ap_sf1'; tc = c0; }
          else if (b.base === 'pier') { name = !street ? (r() < 0.2 ? 'co_door' : 'brickBlank') : (isFront && j === Math.floor(nb / 2)) ? 'sf_1' : r() < 0.75 ? 'sf_0' : 'sf_3'; tc = baseC; }      /* brick piers and tall glass */
          else if (b.base === 'brick') { name = street ? (r() < 0.5 ? 'br_w0' : 'br_w3') : 'brickBlank'; tc = baseC; }
          else if (b.base === 'conc' || (b.base === 'retail' && !street)) { name = r() < 0.25 ? 'co_louver' : r() < 0.12 ? 'co_door' : 'concBlank'; tc = baseC; }
          else name = (isFront && j === Math.floor(nb / 2)) ? 'ap_sfd' : r() < 0.2 ? 'ap_blank' : 'ap_w' + (r() < 0.5 ? 0 : 2);
        } else {
          if (pat === 'bands' && f % 2 === 0) tc = c1;
          if (topC && f === lv - 1) tc = topC;
          const lit = r() < 0.45 ? 1 : 0, real = balc && street;
          name = strip ? 'ap_s' + lit : balc ? (real ? 'ap_d' : 'ap_b') + lit : (!street && r() < 0.14) ? 'ap_blank' : 'ap_w' + Math.floor(r() * 4);
          if (real) { const sc = (b.tintK || (b.tintK = {}))[tc.getHex()] || (b.tintK[tc.getHex()] = tc.clone().multiplyScalar(0.72)), w2 = Math.min(bw - 0.9, 2.5); PAINT.box(mx + nx * 0.52, y0 + 0.07, mz + nz * 0.52, w2, 0.14, 1.04, ry, sc); METAL.box(mx + nx * 1.02, y0 + 0.62, mz + nz * 1.02, w2, 0.96, 0.05, ry, railC); }      /* the slab takes the colour of its wall, a shade darker, so that from above the wall still reads as its own colour */
        }
        fq(pa, pb, y0, y1, FAC.uv(N[name]), tc);
      }
      fq(pa, pb, b.h, b.h + 0.75, FAC.uv(N.ap_blank, 0, 0.2), garage ? c0 : topC || bc); fq(pa, pb, b.h + 0.75, b.h + 0.86, FAC.uv(N.coping), white);
    }
    if (street && awC && L > 5) { for (let j = 0; j < nb; j++) if (j % 2 === 0 || nb < 3) awning(lerp(a[0], c[0], (j + 0.5) / nb), lerp(a[1], c[1], (j + 0.5) / nb), nx, nz, Math.min(bw - 0.5, 3.4), gf - 1.15, awC); }
    else if (street && b.base === 'retail' && L > 6) METAL.box((a[0] + c[0]) / 2 + nx * 0.75, gf - 0.82, (a[1] + c[1]) / 2 + nz * 0.75, L - 1.2, 0.16, 1.5, ry, dark);     // the canopy over the shop fronts
  }
}
// A tower: bays of one kind from the lobby to the roof, and a plant floor under the roof of a tall one. What it is clad in (b.pat): 'curtain', all glass in a
// grid of metal, the glass taking the building's colour; 'ribbon', bands of window between bands of wall; 'punched', windows set in a wall; 'fins', piers
// with strips of dark glass between them; 'resi',
// flats: glass between the white edges of the floors, with balconies on two bays in three. b.c is [the glass, the wall]. A part that stands on a lower
// block (b.y0) starts at its roof and has no ground floor of its own.
function towerWalls(b, r) {
  const N = FAC.names, P = b.P, n = P.length, base = b.y0 || 0, home = b.style === 'rtower', pat = b.pat || (home ? 'resi' : 'curtain'), pr = mulberry(Math.floor(hashStr(b.part || b.id) * 1e9));      // (the towers of one building are of one glass)
  const glass = col(b.c ? b.c[0] : PAL[b.style][Math.floor(pr() * PAL[b.style].length)]), wall = col(b.c && b.c[1] !== undefined ? b.c[1] : TWALL[Math.floor(pr() * TWALL.length)]), white = col(0xffffff);
  const lv = Math.max(1, b.lv), gf = Math.min(b.gf, b.h - base), up = lv > 1 ? (b.h - base - gf) / (lv - 1) : 0, plant = lv >= 12, bw0 = pat === 'punched' ? 3.5 : pat === 'resi' ? 3.4 : 3.1, litP = home ? 0.42 : 0.3;
  b.wallC = wall;
  for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 0.35) continue;
    const blank = L < 2.2, nb = blank ? 1 : Math.max(1, Math.round(L / bw0)), nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L, street = !blank && !base && facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, nx, nz);
    for (let j = 0; j < nb; j++) {
      const pa = [lerp(a[0], c[0], j / nb), lerp(a[1], c[1], j / nb)], pb = [lerp(a[0], c[0], (j + 1) / nb), lerp(a[1], c[1], (j + 1) / nb)], balc = (i + j) % 3 !== 1;
      for (let f = 0; f < lv; f++) {
        const y0 = base + (f === 0 ? 0 : gf + up * (f - 1)), y1 = base + (f === 0 ? gf : gf + up * f); let name, tc = glass;
        if (f === 0 && !base) { tc = wall; name = blank ? 'panelBlank' : (b.base === 'retail' && street) ? (r() < 0.7 ? 'ap_sf0' : 'ap_sf1') : (street && j === Math.floor(nb / 2)) ? 'og_door' : 'og_glass'; }      /* the lobby, or shops */
        else if (plant && f === lv - 1) name = 'tw_x';
        else if (blank) { if (pat === 'curtain' || pat === 'resi') name = 'tw_x'; else { name = 'panelBlank'; tc = wall; } }
        else if (pat === 'ribbon') { name = 'of_r' + (r() < litP ? 1 + Math.floor(r() * 3) : 0); tc = wall; }
        else if (pat === 'punched') { name = 'ap_w' + (r() < litP ? (r() < 0.5 ? 1 : 3) : (r() < 0.5 ? 0 : 2)); tc = wall; }
        else if (pat === 'fins') { name = 'ap_s' + (r() < litP ? 1 : 0); tc = wall; }      /* piers of the wall colour, a strip of dark glass between each pair */
        else if (pat === 'resi') name = 'tw_v' + ((balc ? 2 : 0) + (r() < litP ? 1 : 0));
        else name = 'tw_g' + (r() < litP ? (r() < 0.6 ? 1 : 2) : 0);
        fq(pa, pb, y0, y1, FAC.uv(N[name]), tc);
      }
      fq(pa, pb, b.h, b.h + 1.1, FAC.uv(N.panelBlank, 0, 0.3), wall); fq(pa, pb, b.h + 1.1, b.h + 1.22, FAC.uv(N.coping), white);
    }
  }
  if (b.eave !== undefined) { const ec = col(b.eave); for (let i = 0; i < n; i++) { const a = P[i], q = P[(i + 1) % n], L = Math.hypot(q[0] - a[0], q[1] - a[1]); if (L < 1.2) continue; const nx = (q[1] - a[1]) / L, nz = -(q[0] - a[0]) / L; PAINT.box((a[0] + q[0]) / 2 + nx * 0.7, b.h + 1.05, (a[1] + q[1]) / 2 + nz * 0.7, L + 1.4, 0.34, 1.4, Math.atan2(nx, nz), ec); } }      // a deep flat roof slab oversailing the walls
  if (b.crown !== 'none' && b.area > 350 && b.h - base > 24) { const [cx, cz, lng, sht, ang] = b.rect, hh = b.crown === 'tall' ? 9 : 4.6; METAL.box(cx, b.h + hh / 2, cz, sht * 0.52, hh, lng * 0.52, ang * D2R, wall); }      // the plant on the roof, behind a screen set in from the edge
}
function awning(x, z, nx, nz, w, yT, c, dp = 1.15) {      // a cloth awning over a shop window: a sloping top, a valance, two cheeks
  const rx = nz, rz = -nx, yB = yT - 0.42, WL = [x - rx * w / 2 + nx * 0.05, yT, z - rz * w / 2 + nz * 0.05], WR = [x + rx * w / 2 + nx * 0.05, yT, z + rz * w / 2 + nz * 0.05], OL = [WL[0] + nx * dp, yB, WL[2] + nz * dp], OR = [WR[0] + nx * dp, yB, WR[2] + nz * dp];
  PAINT.quad(WL, WR, OR, OL, c); PAINT.quad(OL, OR, [OR[0], yB - 0.24, OR[2]], [OL[0], yB - 0.24, OL[2]], c); PAINT.tri(WL, OL, [WL[0], yB, WL[2]], c); PAINT.tri(WR, [WR[0], yB, WR[2]], OR, c);
}
// What was noted of an older building from the street: a band of metal or shingle round its top, a cornice, a deep flat eave, a gabled false front,
// a cupola, cloth awnings over its windows.
function dress(b, tint) {
  const P = b.P, n = P.length, gf = Math.min(b.gf, b.h), flat = b.roof !== 'gable';
  const band = (hex, hh, out, yTop, B) => { const c = col(hex); for (let i = 0; i < n; i++) { const a = P[i], q = P[(i + 1) % n], L = Math.hypot(q[0] - a[0], q[1] - a[1]); if (L < 1.2) continue; const nx = (q[1] - a[1]) / L, nz = -(q[0] - a[0]) / L; B.box((a[0] + q[0]) / 2 + nx * out / 2, yTop - hh / 2, (a[1] + q[1]) / 2 + nz * out / 2, L + out, hh, out, Math.atan2(nx, nz), c); } };
  if (b.mans !== undefined && flat) band(b.mans, b.mh || 1.5, 0.5, b.h + 0.66, METAL);
  if (b.corn !== undefined && flat) band(b.corn, 0.5, 0.42, b.h + 0.68, PAINT);
  if (b.eave !== undefined && flat) band(b.eave, 0.3, 1.15, b.h + 0.7, PAINT);
  if (b.cb !== undefined && !MODERN[b.style]) band(b.cb, 0.95, 0.07, 0.95, PAINT);      /* a brick skirt under the siding */
  if (b.ff) { const a = P[b.front], q = P[(b.front + 1) % n], L = Math.hypot(q[0] - a[0], q[1] - a[1]), nx = (q[1] - a[1]) / L, nz = -(q[0] - a[0]) / L, mx = (a[0] + q[0]) / 2 + nx * 0.06, mz = (a[1] + q[1]) / 2 + nz * 0.06, ry = Math.atan2(nx, nz), wt = col(0xf2f0ea), y = b.h + 0.6;
    PAINT.box(mx, y + 0.5, mz, L, 1.0, 0.24, ry, tint); PAINT.box(mx, y + 1.06, mz, L + 0.3, 0.14, 0.4, ry, wt);
    const e0 = [a[0] + nx * 0.18 + (q[0] - a[0]) * 0.25, y + 1.12, a[1] + nz * 0.18 + (q[1] - a[1]) * 0.25], e1 = [a[0] + nx * 0.18 + (q[0] - a[0]) * 0.75, y + 1.12, a[1] + nz * 0.18 + (q[1] - a[1]) * 0.75]; PAINT.tri(e0, e1, [mx + nx * 0.12, y + 1.12 + L * 0.16, mz + nz * 0.12], wt); }
  if (b.cup) { const [cx, cz, , sht, ang] = b.rect, y = b.h + sht * 0.3; PAINT.box(cx, y + 0.7, cz, 2.0, 1.8, 2.0, ang * D2R, col(0xeeebe2)); PAINT.box(cx, y + 1.75, cz, 2.6, 0.3, 2.6, ang * D2R, col(0x6a6c70)); }
  if (b.aw !== undefined) { const c = col(b.aw); for (let i = 0; i < n; i++) { const a = P[i], q = P[(i + 1) % n], L = Math.hypot(q[0] - a[0], q[1] - a[1]); if (L < 3.4) continue; const nx = (q[1] - a[1]) / L, nz = -(q[0] - a[0]) / L;
      const front = b.style === 'mall' && b.fascia !== undefined ? angDiff((Math.atan2(nx, nz) / D2R + 360) % 360, b.fascia) <= 55 : facesStreet((a[0] + q[0]) / 2, (a[1] + q[1]) / 2, nx, nz); if (!front) continue;
      const nb = Math.max(1, Math.round(L / 4.2)); for (let j = 0; j < nb; j++) awning(lerp(a[0], q[0], (j + 0.5) / nb), lerp(a[1], q[1], (j + 0.5) / nb), nx, nz, Math.min(L / nb - 0.6, 3.6), Math.min(gf, 4.2) - 1.0, c); } }
}
// A shopping centre: its shops look out one way, over the car park, under a band of coloured metal, with a gabled porch at the big store's doors.
function mallFront(b, tint) {
  const P = b.P, n = P.length, band = col((b.c && b.c[1]) || 0x2f6fb5), gf = b.h; let best = null;
  for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 4) continue; const nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L, hd = (Math.atan2(nx, nz) / D2R + 360) % 360;
    if (angDiff(hd, b.fascia) > 55) continue; const ry = Math.atan2(nx, nz), mx = (a[0] + c[0]) / 2, mz = (a[1] + c[1]) / 2;
    METAL.box(mx + nx * 0.5, gf - 0.25, mz + nz * 0.5, L + 0.6, 1.5, 1.0, ry, band); PAINT.box(mx + nx * 1.6, 3.25, mz + nz * 1.6, L, 0.18, 2.6, ry, col(0xe6e2d6));      // the band, and the walk under cover along the shop fronts
    for (let s = 3; s < L - 2; s += 7) { const t = s / L, px = lerp(a[0], c[0], t) + nx * 2.7, pz = lerp(a[1], c[1], t) + nz * 2.7; PAINT.box(px, 1.6, pz, 0.36, 3.2, 0.36, ry, tint); }
    if (!best || L > best.L) best = { L, mx, mz, nx, nz, ry, dx: (c[0] - a[0]) / L, dz: (c[1] - a[1]) / L };
  }
  if (best && b.area > 1400) {      // the porch: two piers and a gable of the same metal
    const { mx, mz, nx, nz, ry, dx, dz } = best, w = 13, top = gf + 2.4, ox = mx + nx * 3.0, oz = mz + nz * 3.0;
    for (const sd of [-1, 1]) PAINT.box(ox + dx * sd * (w / 2 - 0.6), gf / 2, oz + dz * sd * (w / 2 - 0.6), 1.2, gf, 1.2, ry, tint);
    METAL.box(mx + nx * 1.5, gf + 0.2, mz + nz * 1.5, w, 0.5, 3.6, ry, band);
    const e0 = [ox - dx * w / 2, gf + 0.45, oz - dz * w / 2], e1 = [ox + dx * w / 2, gf + 0.45, oz + dz * w / 2], ap = [ox, top, oz], k0 = [e0[0] - nx * 3.4, e0[1], e0[2] - nz * 3.4], k1 = [e1[0] - nx * 3.4, e1[1], e1[2] - nz * 3.4], kp = [ap[0] - nx * 3.4, ap[1], ap[2] - nz * 3.4];
    METAL.tri(e0, e1, ap, band); METAL.quad(e0, ap, kp, k0, band); METAL.quad(ap, e1, k1, kp, band);
  }
}
for (const b of BLD) {
  if (b.shell) { b.tint = col(0x9a9a98); b.area = polyArea(b.P); continue; }      // a building that is all parts: its outline is only where things stand, the parts are what is seen
  const N = FAC.names, P = b.P, n = P.length, st = STYLE[b.style], r = mulberry(Math.floor(hashStr(b.id) * 1e9)), pal = PAL[b.style];
  const tint = b.c ? col(b.c[0]) : col(pal[Math.floor(r() * pal.length)]), white = col(0xffffff), mall = b.style === 'mall' && b.fascia !== undefined;
  const base = b.y0 || 0, gf = Math.min(b.gf, b.h - base), lv = Math.max(1, b.lv), up = lv > 1 ? (b.h - base - gf) / (lv - 1) : 0, flat = b.roof !== 'gable';
  b.tint = tint; b.area = polyArea(P);
  const gSet = { store: ['sf_0', 'sf_0', 'sf_2', 'sf_3'], brick: ['sf_0', 'sf_2', 'sf_0', 'sf_3'], mixed: ['sf_0', 'sf_2', 'sf_0', 'cg_win'], condo: ['cg_win', 'cg_win', 'cg_vent', 'st_w3'], office: ['og_glass'], concrete: ['concBlank', 'concBlank', 'co_louver'], house: ['hs_win', 'sd_w0', 'sd_w3', 'sidingBlank'], stucco: ['st_w0', 'st_w3', 'cg_win', 'plain'], hall: ['hall_win'], apt_old: ['cg_win', 'st_w0', 'cg_vent', 'st_w3'], mall: ['sf_0', 'sf_0', 'sf_3', 'sf_2'], wood: ['sf_0', 'sf_3', 'sd_w0', 'sf_0'] }[b.style];
  const gDoor = { store: 'sf_1', brick: 'sf_1', mixed: 'sf_1', condo: 'cg_lobby', office: 'og_door', concrete: 'co_door', house: 'hs_door', stucco: 'cg_lobby', hall: 'hall_door', apt_old: 'cg_lobby', mall: 'sf_1', wood: 'sf_1' }[b.style];
  const uSet = { store: ['st_w0', 'st_w1', 'st_w2', 'st_w3'], brick: ['br_w0', 'br_w1', 'br_w2', 'br_w3'], mixed: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w0', 'st_w1', 'st_w2'], condo: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w1', 'st_w3'], office: ['of_r0', 'of_r1', 'of_r2', 'of_r3', 'of_r0'], concrete: ['concBlank', 'concBlank', 'concBlank', 'co_louver'], house: ['sd_w0', 'sd_w1', 'sd_w2', 'sd_w3'], stucco: ['st_w0', 'st_w1', 'st_w2', 'st_w3'], hall: ['hall_win'], apt_old: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w1', 'st_w3'], mall: ['st_w0', 'plain'], wood: ['sd_w0', 'sd_w1', 'sd_w2', 'sd_w3'] }[b.style];
  const backSet = { wood: ['sidingBlank', 'sidingBlank', 'sd_w3'], mall: ['plain', 'plain', 'plain', 'co_door'], store: ['plain', 'plain', 'st_w3', 'co_door'], brick: ['brickBlank', 'brickBlank', 'br_w3'], mixed: ['plain', 'cg_vent', 'st_w3'], office: ['og_glass', 'panelBlank'] }[b.style];
  if (TOWER[b.style]) towerWalls(b, r);
  else if (MODERN[b.style]) modernWalls(b, r);
  else for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 0.35) continue;
    const blank = L < 2.3, nb = blank ? 1 : Math.max(1, Math.round(L / st[1])), nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L;
    const shopSide = mall && angDiff((Math.atan2(nx, nz) / D2R + 360) % 360, b.fascia) <= 55;      /* a shopping centre's shops look over its car park, whichever way the street is */
    const street = !blank && (mall ? shopSide : facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, nx, nz)), isFront = mall ? false : i === b.front;
    for (let j = 0; j < nb; j++) {
      const pa = [lerp(a[0], c[0], j / nb), lerp(a[1], c[1], j / nb)], pb = [lerp(a[0], c[0], (j + 1) / nb), lerp(a[1], c[1], (j + 1) / nb)];
      for (let f = 0; f < lv; f++) {
        const y0 = base + (f === 0 ? 0 : gf + up * (f - 1)), y1 = base + (f === 0 ? gf : gf + up * f); let name;
        if (blank) name = st[0];
        else if (f === 0 && !base) name = (isFront && j === Math.floor(nb / 2)) ? gDoor : (!street && backSet) ? backSet[Math.floor(r() * backSet.length)] : gSet[Math.floor(r() * gSet.length)];
        else name = (!street && r() < 0.35) ? st[0] : uSet[Math.floor(r() * uSet.length)];
        fq(pa, pb, y0, y1, FAC.uv(N[name]), tint);
      }
      if (b.c && lv === 1 && b.h > base + gf + 0.3) fq(pa, pb, base + gf, b.h, FAC.uv(N[st[0]]), tint);      /* a tall single storey: plain wall above the shop fronts */
      if (flat) { fq(pa, pb, b.h, b.h + 0.5, FAC.uv(N[st[0]], 0, 0.16), tint); fq(pa, pb, b.h + 0.5, b.h + 0.62, FAC.uv(N.coping), white); }
    }
  }
  if (TOWER[b.style]) b.tint = b.wallC;      /* (what is built on its roof is of its wall, not its glass) */
  if (mall) mallFront(b, tint);
  if (!MODERN[b.style] && (b.mans !== undefined || b.corn !== undefined || b.eave !== undefined || b.ff || b.cup || b.aw !== undefined || b.cb !== undefined)) dress(b, tint);
  if (flat) {
    if (b.roofc && ROOFC[b.roofc]) { const q = roofBy[b.roofc] || (roofBy[b.roofc] = { p: [], y: [] }); q.p.push([b.pts]); q.y.push(b.h + 0.02); }
    else { roofPolys.push([b.pts]); roofYs.push(b.h + 0.02); }
    // rooftop mechanical units
    if (b.area > 260) {
      const want = clamp(Math.floor(b.area / 520) + 1, 1, 6); let got = 0;
      for (let k = 0; k < 60 && got < want; k++) {
        const x = lerp(b.x0, b.x1, r()), z = lerp(b.z0, b.z1, r()); let ok = inPoly(x, z, P); for (let q = 0; ok && q < 8; q++) ok = inPoly(x + Math.cos(q * 0.785) * 3, z + Math.sin(q * 0.785) * 3, P);
        if (!ok) continue; got++; const w = 1.6 + r() * 1.8, d = 1.2 + r() * 1.4, hh = 1.0 + r() * 0.8, ry = b.rect[4] * D2R;
        METAL.box(x, b.h + hh / 2 + 0.1, z, w, hh, d, ry, col(r() < 0.5 ? 0xa9adaf : 0x8f9496)); METAL.box(x, b.h + hh + 0.14, z, w * 0.5, 0.1, d * 0.5, ry, col(0x4a4d50));
        if (got === 1 && lv >= 4) PAINT.box(x + 4 * Math.cos(ry), b.h + 1.5, z - 4 * Math.sin(ry), 4.2, 3.0, 3.4, ry, tint);
      }
    }
  } else {
    // gable roof over the bounding rectangle
    const [cx, cz, lng, sht, ang] = b.rect, u = fwd(ang), v = rightOf(ang), ha = lng / 2 + 0.45, hw = sht / 2 + 0.45, ey = b.h, ry = b.h + sht * 0.3;
    const pt = (su, sv, y) => [cx + u[0] * ha * su + v[0] * hw * sv, y, cz + u[1] * ha * su + v[1] * hw * sv];
    const gq = b.roofc && GABC[b.roofc] ? (gableBy[b.roofc] || (gableBy[b.roofc] = new QB())) : gableQB;
    for (const sv of [1, -1]) gq.quadUp(pt(-1, sv, ey - 0.12), pt(1, sv, ey - 0.12), pt(1, 0, ry), pt(-1, 0, ry), [0, 0, lng / 3, Math.hypot(hw, ry - ey) / 3]);
    for (const su of [1, -1]) PAINT.tri([cx + u[0] * (ha - 0.45) * su + v[0] * (hw - 0.45), ey, cz + u[1] * (ha - 0.45) * su + v[1] * (hw - 0.45)], [cx + u[0] * (ha - 0.45) * su - v[0] * (hw - 0.45), ey, cz + u[1] * (ha - 0.45) * su - v[1] * (hw - 0.45)], [cx + u[0] * (ha - 0.45) * su, ry - 0.14, cz + u[1] * (ha - 0.45) * su], tint);
    if (r() < 0.6) PAINT.box(cx + u[0] * lng * 0.2, ry + 0.2, cz + u[1] * lng * 0.2, 0.7, 1.3, 0.7, ang * D2R, col(0x8a5a48));   // chimney
  }
  if (b.style === 'hall') {
    // Heritage Hall: white portico on the front (approximate form)
    const a = P[b.front], c = P[(b.front + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]), dx = (c[0] - a[0]) / L, dz = (c[1] - a[1]) / L, nx = dz, nz = -dx, mx = (a[0] + c[0]) / 2, mz = (a[1] + c[1]) / 2, w = Math.min(L * 0.7, 9), hh = b.h - 0.2, wc = col(0xf4f2ec);
    for (let k = 0; k < 4; k++) { const t = (k / 3 - 0.5) * w; PAINT.cyl(mx + dx * t + nx * 2.0, 0.3, mz + dz * t + nz * 2.0, 0.24, hh - 0.3, wc); }
    const hd = Math.atan2(dx, dz); PAINT.box(mx + nx * 1.1, hh + 0.2, mz + nz * 1.1, 2.6, 0.4, w + 0.8, hd, wc); PAINT.box(mx + nx * 1.1, 0.15, mz + nz * 1.1, 2.8, 0.3, w + 1.2, hd, col(0xbdb9b0));
    const e0 = [mx - dx * (w / 2 + 0.4) + nx * 2.4, hh + 0.4, mz - dz * (w / 2 + 0.4) + nz * 2.4], e1 = [mx + dx * (w / 2 + 0.4) + nx * 2.4, hh + 0.4, mz + dz * (w / 2 + 0.4) + nz * 2.4], ap = [mx + nx * 2.4, hh + 2.0, mz + nz * 2.4];
    PAINT.tri(e0, e1, ap, wc); const b0 = [e0[0] - nx * 2.4, e0[1], e0[2] - nz * 2.4], b1 = [e1[0] - nx * 2.4, e1[1], e1[2] - nz * 2.4], bp = [ap[0] - nx * 2.4, ap[1], ap[2] - nz * 2.4];
    PAINT.quad(e0, ap, bp, b0, col(0x5a5f63)); PAINT.quad(ap, e1, b1, bp, col(0x5a5f63));
  }
}
{
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(facB.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(facB.u, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(facB.n, 3)); g.setAttribute('tint', new THREE.Float32BufferAttribute(facB.t, 3));
  const m = new THREE.Mesh(g, FAC.mat); m.castShadow = true; m.receiveShadow = true; world.add(m);
  const rm = new THREE.Mesh(flatGeom(roofPolys, roofYs, 1 / 5), std({ map: TX.roof, color: 0x9a9a98, roughness: 0.95, side: DS })); rm.castShadow = true; rm.receiveShadow = true; world.add(rm);
  gableQB.mesh(std({ map: TX.shingle, color: 0x8c8a88, roughness: 0.9, side: DS }), { cast: true });
  for (const k in roofBy) { const [hex, tex] = ROOFC[k], q = roofBy[k], m2 = new THREE.Mesh(flatGeom(q.p, q.y, 1 / 5), std(tex ? { map: TX.roof, color: hex, roughness: 0.95, side: DS } : { color: hex, roughness: 0.88, side: DS })); m2.castShadow = true; m2.receiveShadow = true; world.add(m2); }
  for (const k in gableBy) gableBy[k].mesh(std({ map: TX.shingle, color: GABC[k], roughness: 0.9, side: DS }), { cast: true });
}

// ----------------------------------------------------------------------------- shop signs, awnings, names, numbers
{
  const byId = {}; for (const b of BLD) byId[b.id] = b;
  const AW = [0x1f3a5f, 0x7b1e1e, 0x1f4d3a, 0x222222, 0xc9b38a, 0x0f5c5c, 0x8c4a1e, 0x4a2a55];
  // What stands on the pavement outside a place, by the kind of place the map says it is (plain things, nobody's trade mark): tables and chairs
  // under umbrellas where there is seating outdoors, a folding board by the door, a cash machine in the wall of a bank.
  const UMB = [0xb3261e, 0xe0b23a, 0x1f4d3a, 0x22313f, 0xe9e2d0, 0xc8642a], woodC = col(0x8a6a48), steelC = col(0x3a3d41), boardC = col(0x26282b), paperC = col(0xe9e6dc);
  function outside(p) {
    const n = fwd(p.h), rv = [n[1], -n[0]], hs = hashStr(p.name), ry = p.h * D2R, free = (x, z) => !onRoad(x, z) && !buildingAt(x, z);
    if (p.os) {
      const uc = col(UMB[Math.floor(hs * 977) % UMB.length]); let placed = 0;
      for (const [al, out] of [[-2.4, 1.7], [0.3, 2.0], [2.7, 1.7], [-1.1, 3.5], [1.6, 3.6]]) {
        if (placed >= 3) break; const x = p.x + rv[0] * al + n[0] * out, z = p.z + rv[1] * al + n[1] * out; if (!free(x, z) || !free(x + n[0] * 1.0, z + n[1] * 1.0) || !free(x + rv[0] * 0.9, z + rv[1] * 0.9) || !free(x - rv[0] * 0.9, z - rv[1] * 0.9)) continue; placed++;
        PAINT.cyl(x, CURB, z, 0.04, 0.72, steelC); PAINT.cyl(x, CURB + 0.72, z, 0.4, 0.04, woodC);
        for (const sd of [-1, 1]) { const cx = x + rv[0] * sd * 0.62, cz = z + rv[1] * sd * 0.62; PAINT.cyl(cx, CURB, cz, 0.03, 0.44, steelC); PAINT.box(cx, CURB + 0.46, cz, 0.4, 0.05, 0.4, ry, steelC); PAINT.box(cx + rv[0] * sd * 0.19, CURB + 0.7, cz + rv[1] * sd * 0.19, 0.05, 0.46, 0.4, ry, steelC); }
        if (placed !== 2) { PAINT.cyl(x, CURB + 0.76, z, 0.025, 1.5, steelC); PAINT.cyl(x, CURB + 2.02, z, 1.25, 0.42, uc, 0.03); }
      }
    }
    if (p.k === 'bank') { const x = p.x + rv[0] * 1.9 + n[0] * 0.12, z = p.z + rv[1] * 1.9 + n[1] * 0.12; PAINT.box(x, CURB + 1.2, z, 0.8, 1.5, 0.24, ry, steelC); GLOW.box(x + n[0] * 0.13, CURB + 1.5, z + n[1] * 0.13, 0.42, 0.3, 0.02, ry, col(0x9fd0ff)); }
    else if (hs > 0.45) {      // a folding board on the pavement: a poster on each face, nothing written on it
      const sd = hs > 0.72 ? 1 : -1, x = p.x + rv[0] * sd * 1.5 + n[0] * 1.15, z = p.z + rv[1] * sd * 1.5 + n[1] * 1.15; if (!free(x, z)) return;
      for (const f of [-1, 1]) { const bx = x + n[0] * f * 0.24, bz = z + n[1] * f * 0.24, q = (w, y0, y1, k) => [[bx - rv[0] * w + n[0] * f * k, CURB + y0, bz - rv[1] * w + n[1] * f * k], [bx + rv[0] * w + n[0] * f * k, CURB + y0, bz + rv[1] * w + n[1] * f * k], [x + rv[0] * w + n[0] * f * (0.24 * (1 - y1 / 0.95) + k), CURB + y1, z + rv[1] * w + n[1] * f * (0.24 * (1 - y1 / 0.95) + k)], [x - rv[0] * w + n[0] * f * (0.24 * (1 - y1 / 0.95) + k), CURB + y1, z - rv[1] * w + n[1] * f * (0.24 * (1 - y1 / 0.95) + k)]];
        PAINT.quad(...q(0.3, 0, 0.95, 0), boardC); const g = q(0.23, 0.22, 0.8, 0.012); g[0][0] += 0; PAINT.quad(...g, paperC); }
    }
  }
  for (const p of D.pois) {
    const b = byId[p.b]; if (!b) continue; const gf = Math.min(b.gf, b.h), up = b.lv > 1 ? (b.h - gf) / (b.lv - 1) : 3.1;
    if (p.lv >= 1) { wallSign(p.x, p.z, p.h, Math.min(b.h - 0.4, gf + (p.lv - 1) * up + 0.42), p.name, { hh: 0.42, maxW: 3.2 }); continue; }
    if (TOWN_ID !== 'kirkland') outside(p);
    const hs = hashStr(p.name), awn = b.aw === undefined && (b.style === 'store' || b.style === 'brick' || b.style === 'mixed') && hs < 0.58 && gf >= 3.8;
    const sty = p.k === 'bank' ? ['#0f3d5c', '#ffffff', 'bold', ''] : undefined;
    const s = wallSign(p.x, p.z, p.h, gf - 0.52, p.name, { hh: 0.62, sty }); if (!s || !awn || s.y > gf) continue;
    const n = fwd(p.h), rv = [-Math.cos(p.h * D2R), Math.sin(p.h * D2R)], aw = clamp(s.w + 0.7, 2.4, 4.6), c = col(AW[Math.floor(hs * 97) % AW.length]), yT = gf - 1.0, yB = yT - 0.42, dp = 1.15;
    const WL = [p.x - rv[0] * aw / 2 + n[0] * 0.05, yT, p.z - rv[1] * aw / 2 + n[1] * 0.05], WR = [p.x + rv[0] * aw / 2 + n[0] * 0.05, yT, p.z + rv[1] * aw / 2 + n[1] * 0.05], OL = [WL[0] + n[0] * dp, yB, WL[2] + n[1] * dp], OR = [WR[0] + n[0] * dp, yB, WR[2] + n[1] * dp];
    PAINT.quad(WL, WR, OR, OL, c); PAINT.quad(OL, OR, [OR[0], yB - 0.24, OR[2]], [OL[0], yB - 0.24, OL[2]], c); PAINT.tri(WL, OL, [WL[0], yB, WL[2]], c); PAINT.tri(WR, [WR[0], yB, WR[2]], OR, c);
  }
  for (const s of D.bsigns) wallSign(s.x, s.z, s.h, s.y, s.name, { hh: 0.85, maxW: 7.5, sty: ['#39322a', '#efe6d2', 'bold', 'Georgia,serif'], px: 64, push: 0.1 });
  for (const s of D.nums) wallSign(s.x, s.z, s.h, 2.25, s.txt, { hh: 0.26, maxW: 1.2, sty: ['#26282b', '#f5f5f0', 'bold', ''], px: 46, lit: false, salt: s.x });
  for (const s of D.freesigns) { PAINT.box(s.x, 1.1, s.z, 0.1, 2.2, 0.1, 0, col(0x4a4d50)); wallSign(s.x, s.z, s.h, 2.3, s.name, { hh: 0.5, maxW: 2.6 }); }
}
