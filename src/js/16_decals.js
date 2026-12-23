// =====================================================================================
// What is painted on or let into the street: arrows, bike and parking symbols, covers, drains, patches, stains, tactile strips, tree
// grates. One sheet for all the towns, 4 x 4 cells, in three pictures: color, height (made into a normal map) and roughness/metal.
// =====================================================================================
const DECAL = (() => {
  const S = 2048, T = 512, cs = [0, 1, 2].map(() => mkCanvas(S, S)), [g, h, m] = cs.map(c => c.getContext('2d')), r = mulberry(31), white = '#efefe9';
  h.fillStyle = '#808080'; h.fillRect(0, 0, S, S); m.fillStyle = 'rgb(0,205,0)'; m.fillRect(0, 0, S, S);
  const cell = (i, fn) => { for (const c of [g, h, m]) { c.save(); c.translate((i % 4) * T, Math.floor(i / 4) * T); c.beginPath(); c.rect(0, 0, T, T); c.clip(); c.scale(2, 2); } fn(); for (const c of [g, h, m]) c.restore(); };   // (drawn on a grid of 256 to a cell)
  const both = (fn, hv = '#8c8c8c') => { fn(g); h.strokeStyle = h.fillStyle = hv; const s = h.globalAlpha; fn(h, true); h.globalAlpha = s; };
  function arrow(i, kinds) {
    cell(i, () => {
      const thr = kinds.includes('t'), L = kinds.includes('l'), R = kinds.includes('r');
      both((c, dark) => {
        if (!dark) c.strokeStyle = c.fillStyle = white; c.save(); c.translate(128, 0); c.lineWidth = 20; c.lineCap = 'butt'; c.lineJoin = 'round';
        c.beginPath(); c.moveTo(0, 250); c.lineTo(0, thr ? 78 : 150); c.stroke();
        if (thr) { c.beginPath(); c.moveTo(-34, 84); c.lineTo(0, 6); c.lineTo(34, 84); c.closePath(); c.fill(); }
        for (const s of [L ? -1 : 0, R ? 1 : 0]) if (s) { c.beginPath(); c.moveTo(0, 190); c.quadraticCurveTo(0, 130, s * 26, 130); c.stroke(); c.beginPath(); c.moveTo(s * 22, 96); c.lineTo(s * 62, 130); c.lineTo(s * 22, 164); c.closePath(); c.fill(); }
        c.restore();
      });
    });
  }
  ['t', 'l', 'r', 'lt', 'tr', 'lr'].forEach((k, i) => arrow(i, k));
  const bike = (cx, cy) => both((c, dark) => {
    if (!dark) c.strokeStyle = white; c.save(); c.translate(cx, cy); c.lineWidth = 6; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); c.arc(-30, 0, 22, 0, 6.283); c.stroke(); c.beginPath(); c.arc(32, 0, 22, 0, 6.283); c.stroke();
    c.beginPath(); c.moveTo(-30, 0); c.lineTo(-4, 0); c.lineTo(-14, -36); c.lineTo(20, -36); c.lineTo(-4, 0); c.moveTo(-30, 0); c.lineTo(-14, -36); c.moveTo(20, -36); c.lineTo(32, 0); c.moveTo(20, -36); c.lineTo(16, -48); c.lineTo(28, -50); c.moveTo(-22, -40); c.lineTo(-6, -40); c.stroke(); c.restore();
  });
  cell(6, () => { bike(128, 196); both((c, dark) => { if (!dark) c.fillStyle = c.strokeStyle = white; c.lineWidth = 16; c.beginPath(); c.moveTo(128, 128); c.lineTo(128, 62); c.stroke(); c.beginPath(); c.moveTo(100, 66); c.lineTo(128, 8); c.lineTo(156, 66); c.closePath(); c.fill(); }); });
  cell(7, () => { bike(128, 200); both((c, dark) => { if (!dark) c.strokeStyle = white; c.lineWidth = 15; c.lineJoin = 'miter'; for (const yy of [112, 62]) { c.beginPath(); c.moveTo(84, yy + 22); c.lineTo(128, yy - 22); c.lineTo(172, yy + 22); c.stroke(); } }); });
  cell(8, () => {                  // accessible parking
    g.fillStyle = '#0d4c9a'; g.fillRect(10, 10, 236, 236); g.strokeStyle = white; g.lineWidth = 8; g.strokeRect(14, 14, 228, 228); g.fillStyle = white; g.beginPath(); g.arc(118, 62, 17, 0, 6.283); g.fill(); g.lineWidth = 15; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(116, 88); g.lineTo(122, 142); g.lineTo(166, 142); g.lineTo(186, 190); g.stroke(); g.beginPath(); g.moveTo(118, 108); g.lineTo(158, 110); g.stroke(); g.beginPath(); g.arc(112, 162, 44, 0.5, 4.35); g.stroke(); h.fillStyle = '#8a8a8a'; h.fillRect(10, 10, 236, 236);
  });
  cell(9, () => { g.fillStyle = '#2f7f3c'; g.fillRect(8, 40, 240, 176); g.strokeStyle = white; g.lineWidth = 6; g.strokeRect(14, 46, 228, 164); g.fillStyle = white; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = 'bold 92px system-ui,sans-serif'; g.fillText('EV', 128, 108); g.font = 'bold 30px system-ui,sans-serif'; g.fillText('CHARGING ONLY', 128, 176); h.fillStyle = '#8a8a8a'; h.fillRect(8, 40, 240, 176); });
  const iron = (c, v) => { const k = v + Math.floor((r() - 0.5) * 6); return `rgb(${k + 3},${k},${k - 3})`; };
  cell(10, () => {                 // a manhole: iron cover in an iron ring, its raised squares worn bright by tires
    const disc = (c, rad, f) => { c.fillStyle = f; c.beginPath(); c.arc(128, 128, rad, 0, 6.283); c.fill(); };
    disc(g, 124, '#4a4744'); disc(h, 124, '#8e8e8e'); disc(m, 124, 'rgb(0,120,210)'); disc(g, 109, '#0d0d0d'); disc(h, 109, '#101010'); disc(g, 105, '#33312f'); disc(h, 105, '#747474');
    for (let y = -7; y <= 7; y++) for (let x = -7; x <= 7; x++) { const X = 128 + x * 13.4, Y = 128 + y * 13.4, d = Math.hypot(X - 128, Y - 128); if (d > 95 || (Math.abs(y) <= 1 && Math.abs(x) <= 4)) continue; g.fillStyle = iron(g, 92 - d * 0.18); g.fillRect(X - 4.4, Y - 4.4, 8.8, 8.8); h.fillStyle = '#b4b4b4'; h.fillRect(X - 4.4, Y - 4.4, 8.8, 8.8); m.fillStyle = 'rgb(0,82,225)'; m.fillRect(X - 4.4, Y - 4.4, 8.8, 8.8); }
    for (const [c, f] of [[g, '#8b867f'], [h, '#c2c2c2']]) { c.fillStyle = f; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = 'bold 25px system-ui,sans-serif'; c.fillText('SEWER', 128, 129); }
    for (const a of [0.4, 3.54]) for (const [c, f] of [[g, '#050505'], [h, '#000']]) { c.fillStyle = f; c.beginPath(); c.arc(128 + Math.cos(a) * 82, 128 + Math.sin(a) * 82, 5, 0, 6.283); c.fill(); }
  });
  cell(11, () => {                 // a storm drain at the curb
    g.fillStyle = '#55524e'; g.fillRect(4, 60, 248, 136); h.fillStyle = '#969696'; h.fillRect(4, 60, 248, 136); m.fillStyle = 'rgb(0,125,205)'; m.fillRect(4, 60, 248, 136);
    g.fillStyle = '#070707'; g.fillRect(14, 70, 228, 116); h.fillStyle = '#000'; h.fillRect(14, 70, 228, 116);
    for (let k = 0; k < 13; k++) { const x = 15 + k * 17.6; g.fillStyle = iron(g, 100); g.save(); g.transform(1, 0, -0.10, 1, 12, 0); g.fillRect(x, 70, 8, 116); g.restore(); h.save(); h.transform(1, 0, -0.10, 1, 12, 0); h.fillStyle = '#a0a0a0'; h.fillRect(x, 70, 8, 116); h.restore(); }
    for (const yy of [104, 144]) { g.fillStyle = '#6a665f'; g.fillRect(14, yy, 228, 7); h.fillStyle = '#9c9c9c'; h.fillRect(14, yy, 228, 7); }
  });
  cell(12, () => {                 // asphalt cut out and filled again: darker, its edge sealed with tar
    const pts = [[20, 30], [236, 22], [240, 232], [16, 236]].map(p => [p[0] + (r() - 0.5) * 14, p[1] + (r() - 0.5) * 14]), path = c => { c.beginPath(); pts.forEach((p, k) => k ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath(); };
    g.fillStyle = 'rgba(17,17,19,0.55)'; path(g); g.fill(); g.strokeStyle = 'rgba(9,9,10,0.85)'; g.lineWidth = 7; g.lineJoin = 'round'; path(g); g.stroke(); m.strokeStyle = 'rgb(0,95,0)'; m.lineWidth = 7; path(m); m.stroke(); h.strokeStyle = '#8e8e8e'; h.lineWidth = 8; path(h); h.stroke();
  });
  cell(13, () => { for (let k = 0; k < 16; k++) { const x = 128 + (r() - 0.5) * 110, y = 128 + (r() - 0.5) * 110, rad = 12 + r() * 46, gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, 'rgba(10,9,9,0.40)'); gr.addColorStop(0.7, 'rgba(10,9,9,0.20)'); gr.addColorStop(1, 'rgba(10,9,9,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); } m.fillStyle = 'rgb(0,140,0)'; m.fillRect(30, 30, 196, 196); });
  cell(14, () => {                 // the warning strip at a ramp: rows of low domes
    g.fillStyle = '#cf9f16'; g.fillRect(0, 0, 256, 256); h.fillStyle = '#6c6c6c'; h.fillRect(0, 0, 256, 256); m.fillStyle = 'rgb(0,175,0)'; m.fillRect(0, 0, 256, 256);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 16; x++) { const X = 8 + x * 16, Y = 16 + y * 32, gh = h.createRadialGradient(X, Y, 1, X, Y, 6.2); gh.addColorStop(0, '#fff'); gh.addColorStop(0.55, '#e8e8e8'); gh.addColorStop(1, 'rgba(108,108,108,0)'); h.fillStyle = gh; h.save(); h.translate(X, Y); h.scale(1, 1.9); h.translate(-X, -Y); h.fillRect(X - 7, Y - 7, 14, 14); h.restore(); g.fillStyle = 'rgba(255,214,84,0.8)'; g.beginPath(); g.ellipse(X, Y, 4.2, 8, 0, 0, 6.283); g.fill(); }
    for (let k = 0; k < 60; k++) { g.fillStyle = 'rgba(40,34,24,0.10)'; g.beginPath(); g.ellipse(r() * 256, r() * 256, 6 + r() * 20, 4 + r() * 12, r() * 3, 0, 6.283); g.fill(); }
    g.strokeStyle = 'rgba(40,30,10,0.55)'; g.lineWidth = 2.5; for (const x of [0, 128, 256]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); }
  });
  cell(15, () => {                 // a tree grate: iron rays round a ring of soil
    g.fillStyle = '#3b3632'; g.fillRect(4, 4, 248, 248); h.fillStyle = '#a4a4a4'; h.fillRect(4, 4, 248, 248); m.fillStyle = 'rgb(0,150,170)'; m.fillRect(4, 4, 248, 248);
    for (const [c, f] of [[g, '#0b0a09'], [h, '#0c0c0c']]) { c.strokeStyle = f; c.lineCap = 'round'; for (let k = 0; k < 44; k++) { const a = k / 44 * 6.2832, x = Math.cos(a), y = Math.sin(a), q = Math.min(112 / Math.max(Math.abs(x), Math.abs(y)), 150); for (const [p, e, w] of [[54, 84, 4], [92, q, 6]]) { if (e - p < 6) continue; c.lineWidth = w; c.beginPath(); c.moveTo(128 + x * p, 128 + y * p); c.lineTo(128 + x * e, 128 + y * e); c.stroke(); } } c.lineWidth = 2.5; for (const x of [[128, 4, 128, 252]]) { c.beginPath(); c.moveTo(x[0], x[1]); c.lineTo(x[2], x[3]); c.stroke(); } }
    g.fillStyle = '#31261b'; g.beginPath(); g.arc(128, 128, 45, 0, 6.283); g.fill(); h.fillStyle = '#5a5a5a'; h.beginPath(); h.arc(128, 128, 45, 0, 6.283); h.fill(); m.fillStyle = 'rgb(0,245,0)'; m.beginPath(); m.arc(128, 128, 45, 0, 6.283); m.fill(); for (let k = 0; k < 260; k++) { const a = r() * 6.283, q = Math.sqrt(r()) * 43; g.fillStyle = ['#4c3b28', '#241b12', '#5b4a35', '#6a7040'][k % 4]; g.fillRect(128 + Math.cos(a) * q, 128 + Math.sin(a) * q, 1.5 + r() * 3, 1.5 + r() * 3); }
  });
  // paint wears off in specks, most where tires run
  g.globalCompositeOperation = 'destination-out'; for (let k = 0; k < 15000; k++) { const i = Math.floor(r() * 10), ox = (i % 4) * T, oy = Math.floor(i / 4) * T, s = 1.5 + r() * r() * 9; g.fillStyle = 'rgba(0,0,0,' + (0.35 + r() * 0.65) + ')'; g.fillRect(ox + r() * T, oy + r() * T, s, s * (0.5 + r())); } g.globalCompositeOperation = 'source-over';
  const map = texFrom(cs[0], { aniso: 16 }), orm = texFrom(cs[2], { srgb: false, aniso: 4 }), hT = texFrom(cs[1], { srgb: false }); hT.generateMipmaps = false; hT.minFilter = THREE.LinearFilter;
  const nT = new THREE.WebGLRenderTarget(S, S, { minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, depthBuffer: false, anisotropy: Math.min(8, MAXANISO) });
  const mN = FSQ.mat(`uniform sampler2D tH; void main() { float e = 1.0 / ${S}.0; vec2 d = vec2( texture2D( tH, vU - vec2( e, 0.0 ) ).r - texture2D( tH, vU + vec2( e, 0.0 ) ).r, texture2D( tH, vU - vec2( 0.0, e ) ).r - texture2D( tH, vU + vec2( 0.0, e ) ).r ); gl_FragColor = vec4( normalize( vec3( d * 2.6, 1.0 ) ) * 0.5 + 0.5, 1.0 ); }`, { tH: { value: hT } }); FSQ.draw(mN, nT); mN.dispose(); hT.dispose();
  const uv = (i, fx0 = 0, fy0 = 0, fx1 = 1, fy1 = 1) => { const ox = (i % 4) * T, oy = Math.floor(i / 4) * T; return [(ox + fx0 * T + 2) / S, 1 - (oy + fy1 * T - 2) / S, (ox + fx1 * T - 2) / S, 1 - (oy + fy0 * T + 2) / S]; };
  return { map, orm, nrm: nT.texture, uv };
})();
