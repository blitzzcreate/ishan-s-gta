// =====================================================================================
// What walls are made of. A building is still plain rectangles, one for each bay of each floor (40_buildings.js); everything on them
// is worked out per dot of the picture: brick, boards, panels or plaster in their real sizes; windows set back into the wall, with
// sills, frames and glazing bars; glass that mirrors the street; and behind the glass a room, traced to its walls, floor and ceiling,
// with furniture, curtains, blinds and people, dark by day and lit by night. FACADE.kinds names the sorts of bay there are.
// =====================================================================================
const ROOMS = (() => {              // pictures for the rooms: 16 back walls, and 16 things that stand halfway into the room (with holes round them)
  const S = 256, K = BAKE < 1 ? 1 : 2, c = mkCanvas(2048 * K, 1024 * K), g = c.getContext('2d'), r = mulberry(4242), f = Math.floor; g.scale(K, K);      // (drawn in 256ths of a cell; K: how much finer the sheet is)
  const R = (x, y, w, h, col) => { g.fillStyle = col; g.fillRect(x, y, w, h); }, O = (x, y, a, b, col) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, a, b, 0, 0, 7); g.fill(); };
  const grad = (x, y, w, h, a, b, side) => { const q = side ? g.createLinearGradient(x, 0, x + w, 0) : g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, a); q.addColorStop(1, b); g.fillStyle = q; g.fillRect(x, y, w, h); };
  const hue = (h, s, l) => `hsl(${h},${s}%,${l}%)`, any = a => a[f(r() * a.length)];
  const cell = (i, fn) => { g.save(); g.beginPath(); g.rect((i % 8) * S, f(i / 8) * S, S, S); g.clip(); g.translate((i % 8) * S, f(i / 8) * S); fn(); g.restore(); };
  const shadow = (x, y, w, h, a = 0.18) => { g.fillStyle = `rgba(0,0,0,${a})`; g.fillRect(x, y, w, h); };
  const wall = (a, b) => { grad(0, 0, S, S, a, b); shadow(0, 236, S, 20, 0.12); R(0, 240, S, 8, 'rgba(255,255,255,0.35)'); };
  const picture = (x, y, w, h) => { shadow(x + 3, y + 4, w, h); R(x, y, w, h, any(['#2a2622', '#d9cfba', '#5a4a38', '#f2efe8'])); const k = f(r() * 360); grad(x + 4, y + 4, w - 8, h - 8, hue(k, 40, 62), hue(k + 60, 45, 38)); for (let i = 0; i < 4; i++) O(x + 6 + r() * (w - 12), y + h * 0.6 + r() * h * 0.25, 3 + r() * w * 0.2, 2 + r() * h * 0.12, hue(k + r() * 120, 35, 30 + r() * 40)); };
  const books = (x, y, w, h) => { for (let q = x; q < x + w - 3;) { const bw = 3 + r() * 5, bh = h * (0.65 + r() * 0.33); R(q, y + h - bh, Math.min(bw, x + w - q) - 0.7, bh, hue(r() * 360, 30 + r() * 35, 25 + r() * 40)); q += bw; } };
  const shelf = (x, y, w, h, n, fill, col = '#6b4a2f') => { R(x, y, w, h, col); for (let i = 0; i < n; i++) { const yy = y + 4 + i * (h - 4) / n, hh = (h - 4) / n - 4; grad(x + 4, yy, w - 8, hh, 'rgba(0,0,0,0.55)', 'rgba(0,0,0,0.25)'); fill(x + 6, yy + 2, w - 12, hh - 2); } };
  const goods = (x, y, w, h) => { const k = r() * 360; for (let q = x; q < x + w - 5;) { const bw = 6 + r() * 9, bh = h * (0.5 + r() * 0.45); R(q, y + h - bh, bw - 1, bh, hue(k + r() * 90, 55, 40 + r() * 30)); R(q + 1, y + h - bh * 0.65, bw - 3, bh * 0.25, 'rgba(255,255,255,0.65)'); q += bw + 0.5; } };
  const lamp = (x, y, s = 1) => { R(x - 1.2, y, 2.4, 256 - y - 14, '#3a332c'); g.fillStyle = '#fff2d2'; g.beginPath(); g.moveTo(x - 9 * s, y); g.lineTo(x + 9 * s, y); g.lineTo(x + 14 * s, y + 20 * s); g.lineTo(x - 14 * s, y + 20 * s); g.fill(); };
  const plant = (x, y, s) => { R(x - 9 * s, y - 18 * s, 18 * s, 18 * s, '#c9bfae'); for (let i = 0; i < 26; i++) { const a = -1.57 + (r() - 0.5) * 2.4, l = (26 + r() * 34) * s; g.strokeStyle = hue(95 + r() * 40, 35, 18 + r() * 24); g.lineWidth = (3 + r() * 4) * s; g.beginPath(); g.moveTo(x, y - 18 * s); g.quadraticCurveTo(x + Math.cos(a) * l * 0.5, y - 18 * s + Math.sin(a) * l * 0.9, x + Math.cos(a) * l, y - 18 * s + Math.sin(a) * l * 0.8); g.stroke(); } };
  const person = (x, foot, h, o = {}) => { const top = any(['#2e3a4c', '#8a3b34', '#d8d4ca', '#3f5a48', '#b78a3e', '#1f1f22', '#5a4a6a']), leg = any(['#22262e', '#39404c', '#6a5a48']), skin = any(['#e0b596', '#c68f68', '#8a5a3c', '#f0cbb0']), w = h * 0.135, hd = h * 0.068, y = foot - h;
    if (!o.sit) { R(x - w * 0.62, foot - h * 0.48, w * 0.54, h * 0.48, leg); R(x + w * 0.08, foot - h * 0.48, w * 0.54, h * 0.48, leg); } g.fillStyle = top; g.beginPath(); g.moveTo(x - w, y + h * 0.2); g.quadraticCurveTo(x, y + h * 0.13, x + w, y + h * 0.2); g.lineTo(x + w * 0.78, y + h * 0.54); g.lineTo(x - w * 0.78, y + h * 0.54); g.fill();
    g.strokeStyle = top; g.lineWidth = w * 0.42; g.lineCap = 'round'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x + s * w * 0.9, y + h * 0.23); g.lineTo(x + s * w * 1.12, y + h * 0.38); g.lineTo(x + s * w * (o.arms ? 0.3 : 1.0), y + h * (o.arms ? 0.42 : 0.5)); g.stroke(); }
    O(x, y + hd * 1.25, hd * 0.82, hd * 1.08, skin); g.fillStyle = any(['#2a1d14', '#5a3c22', '#111', '#a87c48', '#8a8a88']); g.beginPath(); g.ellipse(x, y + hd * 0.95, hd * 0.92, hd * 0.95, 0, Math.PI * 1.02, Math.PI * 1.98); g.fill(); };
  const pend = (x, y, w, h) => { R(x - 0.8, 0, 1.6, y, '#222'); g.fillStyle = '#ffeec4'; g.beginPath(); g.moveTo(x - w * 0.3, y); g.lineTo(x + w * 0.3, y); g.lineTo(x + w / 2, y + h); g.lineTo(x - w / 2, y + h); g.fill(); };
  const table = (x, y, w, h, col) => { R(x, y, w, 5, col); R(x + w * 0.1, y + 5, 4, h - 5, '#4a4038'); R(x + w * 0.9 - 4, y + 5, 4, h - 5, '#4a4038'); }, chair = (x, y, col) => { R(x, y - 34, 4, 60, col); R(x, y, 24, 5, col); R(x + 20, y + 4, 4, 34, col); R(x, y - 34, 4, 26, col); };
  // back walls: 0-4 homes, 5-7 offices, 8-14 shops, 15 a lobby
  cell(0, () => { wall('#d9cdb6', '#c9bba0'); shelf(14, 70, 78, 176, 5, books); picture(116, 78, 58, 42); picture(182, 70, 44, 58); R(110, 176, 130, 62, '#7a5f45'); R(114, 180, 60, 54, '#8c6e52'); R(178, 180, 58, 54, '#8c6e52'); });
  cell(1, () => { wall('#e6e2d6', '#d8d2c2'); R(0, 40, 176, 62, '#f3f0e8'); for (let x = 0; x < 176; x += 44) { R(x + 2, 43, 40, 56, '#e4dfd2'); R(x + 36, 84, 3, 10, '#8a8a88'); } R(0, 102, 176, 42, '#cfd6d2'); for (let y = 104; y < 144; y += 10) R(0, y, 176, 1, '#b5bdb8'); R(0, 144, 176, 7, '#3b3a38'); R(0, 151, 176, 96, '#e9e4d8'); for (let x = 0; x < 176; x += 44) R(x + 2, 156, 40, 88, '#dcd6c8'); R(180, 44, 66, 204, '#c6cacc'); R(180, 118, 66, 2, '#888'); R(236, 70, 3, 40, '#777'); R(236, 128, 3, 50, '#777'); R(66, 88, 48, 56, '#a6abad'); });
  cell(2, () => { wall('#b9c3c9', '#a5b0b6'); R(60, 120, 136, 90, '#7a5a44'); R(66, 126, 124, 78, '#8d6a50'); picture(98, 50, 60, 44); R(18, 176, 34, 60, '#6b4d3a'); R(204, 176, 34, 60, '#6b4d3a'); lamp(35, 140, 0.8); lamp(221, 140, 0.8); });
  cell(3, () => { wall('#e8e0d0', '#d6cbb6'); R(36, 80, 132, 78, '#0e1114'); grad(40, 84, 124, 70, '#1c2a3a', '#0e1520'); R(20, 188, 168, 44, '#4a3a2c'); for (let i = 0; i < 3; i++) R(24 + i * 55, 192, 50, 36, '#5a4736'); picture(192, 72, 46, 70); });
  cell(4, () => { wall('#d5d8d2', '#c2c6be'); R(150, 74, 74, 172, '#f0ede4'); R(156, 80, 62, 166, '#c9c2b2'); R(164, 90, 46, 60, '#bdb5a3'); R(164, 160, 46, 74, '#bdb5a3'); O(212, 168, 3, 3, '#b08d3c'); picture(24, 70, 40, 50); picture(76, 82, 48, 36); R(20, 180, 96, 60, '#8a6b4d'); });
  cell(5, () => { wall('#d8dbdc', '#c6cacc'); R(30, 74, 130, 70, '#f8f9f9'); g.strokeStyle = '#3a6ea5'; g.lineWidth = 2; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(40, 86 + i * 11); g.lineTo(60 + r() * 80, 86 + i * 11 + r() * 5); g.stroke(); } shelf(176, 80, 66, 164, 4, books, '#a8a49a'); R(20, 176, 140, 66, '#b9b3a6'); for (let i = 0; i < 4; i++) R(24 + i * 34, 180, 30, 58, '#a9a396'); });
  cell(6, () => { wall('#c9d0d3', '#b4bcc0'); for (let i = 0; i < 4; i++) { grad(6 + i * 62, 40, 58, 204, '#dfe9ec', '#9fb0b6'); R(4 + i * 62, 36, 3, 212, '#3a4045'); R(6 + i * 62, 138, 58, 16, 'rgba(255,255,255,0.45)'); } R(0, 36, S, 4, '#3a4045'); });
  cell(7, () => { wall('#b0a898', '#978e7e'); for (let x = 0; x < S; x += 16) shadow(x, 0, 2, S, 0.12); R(60, 86, 136, 34, '#e8ecee'); R(70, 97, 116, 12, '#5a7d9a'); R(24, 190, 208, 54, '#5b4a3a'); });
  const rack = (x, y, w) => { R(x, y, w, 2.5, '#8d9094'); for (let q = x + 3; q < x + w - 4; q += 5 + r() * 2) { const h = 40 + r() * 14; R(q, y + 3, 5.5, h, hue(any([210, 20, 350, 140, 40, 0]), 12 + r() * 40, 22 + r() * 52)); } };
  cell(8, () => { wall('#f0ede6', '#dedad0'); for (const y of [56, 144]) { rack(10, y, 108); rack(138, y, 108); } R(122, 40, 12, 210, '#d4cfc4'); });
  cell(9, () => { wall('#5a4334', '#4a372b'); for (let y = 0; y < 256; y += 16) shadow(0, y, 256, 1.5, 0.25); for (let i = 0; i < 3; i++) { R(16 + i * 78, 44, 68, 52, '#15171a'); g.fillStyle = '#e9e2cf'; for (let k = 0; k < 6; k++) R(24 + i * 78, 54 + k * 6.5, 20 + r() * 28, 2, '#d8d0ba'); } R(8, 110, 240, 5, '#a88458'); for (let i = 0; i < 24; i++) R(14 + i * 9.6, 110 - 10 - r() * 6, 6, 14, any(['#e8e4da', '#b33a2c', '#2b2b2b', '#c9a25a'])); R(0, 160, S, 86, '#8a6b48'); R(0, 154, S, 8, '#e4e0d6'); R(30, 122, 54, 32, '#b9bdc0'); R(150, 124, 70, 30, 'rgba(210,230,235,0.8)'); for (let i = 0; i < 6; i++) O(160 + i * 10, 147, 4, 3, '#c99a55'); });
  cell(10, () => { wall('#e6dfd0', '#d2c8b4'); shelf(4, 44, 80, 204, 6, goods, '#e9e4d8'); shelf(88, 44, 80, 204, 6, books, '#c9b48c'); shelf(172, 44, 80, 204, 6, goods, '#e9e4d8'); });
  cell(11, () => { wall('#7a4a38', '#653b2d'); for (let y = 0; y < 256; y += 9) for (let x = -10 + (y / 9 % 2) * 10; x < 256; x += 20) { R(x, y, 19, 8, hue(14 + r() * 6, 38, 26 + r() * 12)); } R(28, 60, 200, 5, '#3a2a1c'); R(28, 96, 200, 5, '#3a2a1c'); for (let i = 0; i < 34; i++) { const y = i < 17 ? 60 : 96, x = 32 + (i % 17) * 11.6, h = 20 + r() * 9; R(x, y - h, 6, h, any(['#2f5a3a', '#6a3a1a', '#c9b070', '#1f2f45', '#9a2a20'])); R(x + 2, y - h - 6, 2, 6, '#2a2a2a'); } R(10, 160, 236, 86, '#4a3222'); R(4, 152, 248, 9, '#6b4a30'); });
  cell(12, () => { wall('#eae6e2', '#d6d0ca'); for (let i = 0; i < 3; i++) { R(14 + i * 82, 60, 62, 92, '#2a2a2c'); grad(17 + i * 82, 63, 56, 86, '#cfdadd', '#8fa0a6'); R(14 + i * 82, 162, 62, 10, '#a88a68'); for (let k = 0; k < 6; k++) R(20 + i * 82 + k * 9, 150, 5, 12, hue(r() * 360, 40, 55)); } });
  cell(13, () => { wall('#dfe4e8', '#c8cfd5'); R(40, 54, 176, 56, '#1f4e79'); R(60, 74, 136, 14, '#e8f0f6'); R(16, 176, 224, 70, '#b7a88c'); R(10, 170, 236, 8, '#ece8de'); R(56, 146, 26, 20, '#22272c'); R(170, 146, 26, 20, '#22272c'); });
  cell(14, () => { wall('#eef0ee', '#dde0dc'); R(0, 20, S, 22, '#2f7d5a'); for (let i = 0; i < 3; i++) shelf(2 + i * 85, 50, 82, 198, 6, goods, '#f4f4f0'); });
  cell(15, () => { wall('#8a7a64', '#75664f'); for (let x = 0; x < S; x += 32) shadow(x, 0, 1.5, S, 0.3); for (const x of [40, 142]) { R(x - 5, 74, 84, 174, '#3a3a3a'); grad(x, 80, 36, 168, '#c9ccce', '#94999c'); grad(x + 38, 80, 36, 168, '#b9bdc0', '#8a8f92'); } R(122, 150, 10, 14, '#e8d9a8'); });
  // what stands in the room: 16-20 homes, 21-23 offices, 24-30 shops, 31 a lobby
  cell(16, () => { R(40, 196, 150, 50, '#6a7580'); R(30, 176, 170, 34, '#7a8691'); R(28, 180, 18, 66, '#626d78'); R(186, 180, 18, 66, '#626d78'); R(60, 170, 30, 24, '#c98f4a'); R(140, 172, 28, 22, '#e6e0d2'); lamp(228, 104, 1.1); });
  cell(17, () => { pend(128, 74, 44, 22); table(60, 178, 136, 68, '#8a6442'); chair(28, 200, '#3f342a'); g.save(); g.translate(256, 0); g.scale(-1, 1); chair(28, 200, '#3f342a'); g.restore(); O(128, 172, 12, 6, '#d9d4c6'); });
  cell(18, () => { plant(44, 246, 1.5); R(150, 180, 76, 66, '#a35f3c'); R(142, 160, 92, 36, '#b06a45'); R(136, 176, 16, 70, '#96552f'); R(222, 176, 16, 70, '#96552f'); });
  cell(19, () => { person(96, 250, 142, { arms: 1 }); R(120, 190, 130, 60, '#d9d4c8'); R(114, 184, 142, 8, '#4a4744'); O(200, 178, 14, 7, '#c0503a'); });
  cell(20, () => { R(20, 200, 216, 48, '#8898a8'); R(20, 188, 216, 22, '#dfe3e6'); R(34, 174, 60, 22, '#f2f2ee'); R(150, 174, 60, 22, '#f2f2ee'); });
  const desk = x => { table(x, 190, 92, 56, '#b99b74'); R(x + 24, 154, 44, 28, '#15181b'); grad(x + 26, 156, 40, 24, '#5f86ab', '#3d5c7c'); R(x + 43, 182, 6, 8, '#15181b'); };
  cell(21, () => { desk(14); desk(146); }); cell(22, () => { desk(20); person(150, 236, 118, { sit: 1, arms: 1 }); R(130, 196, 44, 50, '#2a2e33'); }); cell(23, () => { plant(36, 246, 1.35); person(196, 250, 140); desk(76); });
  cell(24, () => { for (const [x, k] of [[56, 0], [196, 1]]) { g.save(); person(x, 246, 150); g.restore(); R(x - 14, 244, 28, 8, '#9a9a98'); } rack(84, 150, 84); R(84, 150, 3, 98, '#8d9094'); R(165, 150, 3, 98, '#8d9094'); });
  cell(25, () => { pend(60, 60, 26, 18); pend(190, 60, 26, 18); person(44, 246, 118, { arms: 1, sit: 1 }); table(56, 196, 60, 50, '#6a4a32'); person(212, 246, 118, { arms: 1, sit: 1 }); table(146, 196, 60, 50, '#6a4a32'); O(86, 191, 5, 6, '#f2efe6'); O(170, 191, 5, 6, '#f2efe6'); });
  cell(26, () => { table(24, 184, 208, 62, '#c9b48c'); for (let i = 0; i < 9; i++) { const h = 14 + r() * 22; R(34 + i * 21, 184 - h, 16, h, hue(r() * 360, 45, 45 + r() * 25)); } });
  cell(27, () => { for (const x of [50, 128, 206]) pend(x, 70, 30, 16); for (const x of [34, 150]) { table(x, 192, 70, 54, '#5a3a26'); person(x + 6, 248, 116, { arms: 1, sit: 1 }); person(x + 66, 248, 112, { arms: 1, sit: 1 }); O(x + 36, 188, 4, 5, '#fff1c4'); } });
  cell(28, () => { for (const x of [50, 160]) { R(x, 170, 44, 12, '#22262a'); R(x + 34, 118, 12, 60, '#22262a'); R(x + 18, 182, 8, 60, '#9a9fa3'); O(x + 22, 244, 22, 5, '#7a7f83'); } person(130, 250, 146, { arms: 1 }); });
  cell(29, () => { R(60, 180, 140, 68, '#d6cdb8'); R(54, 172, 152, 10, '#5a4a38'); person(128, 236, 130, { arms: 1 }); R(60, 184, 140, 64, '#d6cdb8'); R(84, 150, 34, 22, '#1c2024'); });
  cell(30, () => { for (const x of [10, 136]) { R(x, 136, 110, 112, '#e6e6e0'); for (let i = 0; i < 4; i++) { shadow(x + 4, 140 + i * 27, 102, 22, 0.35); goods(x + 6, 142 + i * 27, 98, 20); } } });
  cell(31, () => { plant(40, 248, 1.6); plant(220, 248, 1.6); R(80, 206, 100, 40, '#5c5148'); R(74, 188, 112, 26, '#6a5e53'); });
  // The people painted here are paper figures. In place of these pictures, 16 to 31, come photographs of real ones at real furniture, taken once for everybody (86_rooms.js says how): four to a row, 512 dots each
  const t = hold(texFrom(c, { aniso: 4 })); if (PRESS) PRESS.LIST.push(t); t.premultiplyAlpha = true; t.dots = S * K; SHOTS.get('rooms', im => { g.setTransform(1, 0, 0, 1, 0, 0); const D = t.dots; for (let i = 16; i < 32; i++) { const x = (i % 8) * D, y = f(i / 8) * D; g.clearRect(x, y, D, D); g.drawImage(im, (i % 4) * 512, f(i / 4 - 4) * 512, 512, 512, x, y, D, D); } t.needsUpdate = true; }); return t;
})();

const FACADE = (() => {      // (until the photographed surfaces are there, 13_skins.js, walls are drawn plainly: wallAt)
  // ---- the kinds of bay. r: the opening, in parts of the bay (left, bottom, right, top); d: how far it is set back (m); f: frame (width m, color); pn: panes across, up; mw: glazing bar (m);
  // room: 1 home, 2 office, 3 shop, 4 lobby, 5 parking deck; lit: whether somebody is in; bl: blinds down so far, cu: curtains; tr: a bar across at this height; bulk: solid panel at the foot (m); door: [left, right, top m, leaves]; sp: a band at the bottom that hides the floor (m)
  const W = { stucco: 0, brick: 1, boards: 2, conc: 3, panel: 4, dark: 5, front: 6 }, FILL = { glass: 1, louver: 2, door: 3, open: 4 }, names = {}, rows = [], N = 9;
  const DK = 0x23262a, WHITE = 0xe9e7e0, BRZ = 0x3a332c, ST = 0xc9c4b8;
  function kind(name, o = {}) {
    const c = C(o.f ? o.f[1] : DK), g = o.g || [0.062, 0.066, 0.07], d = o.door || [0, 0, 0, 0], r = o.r || [0, 0, 0, 0]; names[name] = rows.length;
    rows.push([W[o.wall || 'stucco'], o.r ? 1 : 0, FILL[o.fill || 'glass'], o.d === undefined ? 0.12 : o.d, ...r, o.f ? o.f[0] : 0.05, ...(o.pn || [1, 1]), o.mw || 0.04, c.r, c.g, c.b, o.trim || 0, o.sill || 0, o.lin || 0, o.room || 0, o.bulk || 0, o.bl || 0, o.cu || 0, o.lit || 0, o.tr || 0, ...d, ...(o.tg ? [-1, 0, 0] : g), o.sp || 0, o.x0 || 0, o.head || 0, 0, 0]);
  }
  const V4 = [{ pn: [2, 1] }, { pn: [2, 1], lit: 1, bl: 0.4 }, { pn: [1, 1], lit: 1, cu: 1 }, { pn: [2, 1], bl: 0.78 }], K = (a, b) => Object.assign({}, a, b);
  kind('plain'); kind('brickBlank', { wall: 'brick' }); kind('sidingBlank', { wall: 'boards' }); kind('concBlank', { wall: 'conc' }); kind('panelBlank', { wall: 'panel' }); kind('coping', { wall: 'dark' });
  V4.forEach((v, k) => kind('st_w' + k, K({ r: [0.22, 0.25, 0.78, 0.78], d: 0.13, f: [0.055, k === 2 ? BRZ : WHITE], sill: 1, room: 1 }, v)));
  V4.forEach((v, k) => kind('br_w' + k, K({ wall: 'brick', r: [0.25, 0.22, 0.75, 0.80], d: 0.16, f: [0.06, k % 2 ? 0x2f3a36 : WHITE], sill: 1, lin: 1, room: 1 }, K(v, { pn: [v.pn[0], 2] }))));
  V4.forEach((v, k) => kind('sd_w' + k, K({ wall: 'boards', r: [0.30, 0.25, 0.70, 0.78], d: 0.07, f: [0.05, 0xf2f1ec], trim: 0.11, sill: 2, room: 1 }, K(v, { pn: [1, 2] }))));
  kind('co_louver', { wall: 'conc', r: [0.24, 0.28, 0.76, 0.68], fill: 'louver', d: 0.05, f: [0.05, 0x7c8185] }); kind('co_door', { wall: 'conc', r: [0.32, 0.0, 0.68, 0.58], fill: 'door', d: 0.12, f: [0.06, 0x5c6165] });
  [{}, { lit: 2 }, { lit: 2, bl: 0.3 }, { lit: 1 }].forEach((v, k) => kind('of_r' + k, K({ wall: 'panel', r: [0, 0.26, 1, 0.80], d: 0.10, f: [0.05, 0x2c3136], pn: [2, 1], mw: 0.055, room: 2, g: [0.11, 0.135, 0.15] }, v)));
  const shop = { r: [0.035, 0.0, 0.965, 0.80], d: 0.17, f: [0.06, DK], pn: [2, 1], mw: 0.05, tr: 0.76, bulk: 0.42, room: 3 };
  kind('sf_0', K(shop, { lit: 1 })); kind('sf_1', K(shop, { lit: 1, door: [0.33, 0.67, 2.25, 1] })); kind('sf_2', K(shop, { lit: 1, f: [0.07, 0x4a3324], pn: [3, 1] })); kind('sf_3', K(shop, { f: [0.06, 0x3a3e42] }));
  kind('cg_lobby', { r: [0.22, 0.0, 0.78, 0.70], d: 0.32, f: [0.07, 0x3a3026], room: 4, lit: 1, door: [0.26, 0.74, 2.3, 2], pn: [2, 1], tr: 0.8 }); kind('cg_vent', { r: [0.18, 0.12, 0.82, 0.42], fill: 'louver', d: 0.05, f: [0.05, 0x8a8e90] }); kind('cg_win', { r: [0.24, 0.24, 0.76, 0.66], pn: [2, 1], bl: 0.6, sill: 1, f: [0.055, WHITE], room: 1 });
  kind('hs_door', { wall: 'boards', r: [0.35, 0.03, 0.65, 0.66], fill: 'door', d: 0.08, f: [0.05, 0x7f2d22], trim: 0.12 }); kind('hs_win', { wall: 'boards', r: [0.24, 0.26, 0.76, 0.76], pn: [2, 2], trim: 0.11, sill: 2, d: 0.07, f: [0.05, 0xf2f1ec], lit: 1, room: 1 });
  [{}, { lit: 1 }, { lit: 1, cu: 1 }, { bl: 0.7 }].forEach((v, k) => kind('bal_' + k, K({ r: [0.16, 0.03, 0.84, 0.76], pn: [2, 1], f: [0.06, 0x3b3f44], d: 0.14, room: 1 }, v)));
  const og = { wall: 'panel', r: [0, 0, 1, 0.84], d: 0.12, f: [0.05, 0x2e3338], pn: [2, 1], mw: 0.06, tr: 0.70, bulk: 0.10, room: 4, lit: 2, g: [0.11, 0.13, 0.145] }; kind('og_glass', og); kind('og_door', K(og, { door: [0.27, 0.73, 2.4, 2] }));
  kind('hall_win', { wall: 'boards', r: [0.33, 0.16, 0.67, 0.86], pn: [3, 6], mw: 0.03, trim: 0.13, sill: 2, d: 0.09, f: [0.06, 0xf4f3ef], lit: 1, room: 1 }); kind('hall_door', { wall: 'boards', r: [0.29, 0.02, 0.71, 0.80], fill: 'door', d: 0.12, f: [0.05, 0x5b2f22], trim: 0.16, pn: [2, 1] });
  [{}, { lit: 1 }, { bl: 0.5 }, { lit: 2, bl: 0.3 }].forEach((v, k) => kind('ap_w' + k, K({ wall: 'panel', r: [0.19, 0.20, 0.81, 0.79], d: 0.13, f: [0.05, DK], pn: [2, 1], room: 1 }, v)));
  [{}, { lit: 1 }].forEach((v, k) => { kind('ap_d' + k, K({ wall: 'panel', r: [0.13, 0.03, 0.87, 0.82], d: 0.16, f: [0.055, DK], pn: [2, 1], tr: 0.80, room: 1 }, v)); kind('ap_b' + k, K({ wall: 'panel', r: [0.13, 0.03, 0.87, 0.82], d: 0.16, f: [0.055, DK], pn: [2, 1], tr: 0.80, room: 1 }, v)); });
  [{}, { lit: 1 }].forEach((v, k) => kind('ap_s' + k, K({ wall: 'panel', r: [0.15, 0, 0.85, 1], d: 0.14, f: [0.05, 0x23262a], pn: [2, 1], sp: 0.95, room: 1 }, v)));
  kind('ap_blank', { wall: 'panel' });
  const as = { wall: 'dark', r: [0.012, 0, 0.988, 0.84], d: 0.12, f: [0.05, 0x1b1e21], pn: [2, 1], mw: 0.05, bulk: 0.12, room: 3 }; kind('ap_sf0', K(as, { lit: 1 })); kind('ap_sf1', as); kind('ap_sfd', K(as, { lit: 1, door: [0.30, 0.70, 2.5, 2] }));
  kind('gar_0', { wall: 'conc', r: [0.09, 0.40, 1, 0.985], fill: 'open', d: 0.30, f: [0, DK], room: 5, lit: 2 });
  [{}, { lit: 2 }, { lit: 2, bl: 0.3 }].forEach((v, k) => kind('tw_g' + k, K({ wall: 'panel', r: [0, 0, 1, 1], d: 0.0, f: [0.03, 0x8a9197], pn: [2, 1], mw: 0.06, sp: 0.95, room: 2, tg: 1 }, v)));
  [{}, { lit: 1 }, {}, { lit: 1 }].forEach((v, k) => kind('tw_v' + k, K({ wall: 'panel', r: [0, 0.105, 1, 1], d: k > 1 ? 1.1 : 0.10, f: [0.04, 0x5c6268], pn: [3, 1], mw: 0.05, room: 1, tg: 1, lin: k > 1 ? 2 : 0, cu: k === 1 ? 1 : 0 }, v)));
  kind('tw_x', { wall: 'panel', r: [0, 0, 1, 1], fill: 'louver', d: 0.02, f: [0.04, 0x9ba2a7], pn: [2, 1], tg: 1 });
  // Bellevue Square (36_square.js): panes in a square grid of white bars, dark windows of an upper floor, a small window by itself, a show window of a department store, its doors
  for (const c of [2, 3, 4, 5]) for (let r = 1; r < 8; r++) kind('sq_g' + c + r, { wall: 'panel', r: [0.015, 0.012, 0.985, 0.988], d: 0.16, f: [0.08, 0xd9d6cd], pn: [c, r], mw: 0.055, room: 4, lit: 2, g: [0.10, 0.115, 0.12] }); for (const [c, r] of [[3, 5], [5, 5], [2, 1], [3, 1]]) kind('sq_k' + c + r, { wall: 'panel', r: [0.015, 0.012, 0.985, 0.988], d: 0.12, f: [0.08, 0xd9d6cd], pn: [c, r], mw: 0.055, room: 0, g: [0.035, 0.045, 0.075] }); kind('sq_dark', { wall: 'panel', r: [0.05, 0, 0.95, 1], d: 0.14, f: [0.07, 0x3a3f42], pn: [2, 2], room: 2, lit: 2, bl: 0.25 }); kind('sq_pane', { wall: 'panel', r: [0.06, 0.06, 0.94, 0.94], d: 0.10, f: [0.08, 0xe4e1d9], pn: [2, 2], room: 4, lit: 2 });
  kind('sq_show', { wall: 'panel', r: [0.03, 0, 0.97, 1], d: 0.22, f: [0.09, 0x2a2c2e], pn: [1, 1], room: 3, lit: 3 }); kind('sq_door', { wall: 'panel', r: [0.02, 0, 0.98, 1], d: 0.22, f: [0.08, 0x9ea3a5], pn: [2, 1], mw: 0.06, tr: 0.60, door: [0.14, 0.86, 2.4, 2], room: 4, lit: 2 });
  kind('sq_louver', { wall: 'brick', r: [0.0, 0.0, 1.0, 1.0], fill: 'louver', d: 0.10, f: [0.07, 0x3b3d3f] }); kind('sq_tall', { wall: 'stucco', r: [0.10, 0.02, 0.90, 0.98], d: 0.2, f: [0.07, 0x4a2c28], pn: [2, 3], mw: 0.05, room: 2, lit: 2, lin: 1 }); kind('sq_strip', { wall: 'panel', r: [0.0, 0.02, 1.0, 0.98], d: 0.10, f: [0.06, 0xc9ccca], pn: [3, 2], mw: 0.05, room: 2, lit: 2, g: [0.08, 0.13, 0.13] });
  kind('sq_night', { wall: 'panel', r: [0.01, 0.01, 0.99, 0.99], d: 0.16, f: [0.07, 0x2b2c2d], pn: [3, 3], mw: 0.05, room: 4, lit: 1, g: [0.05, 0.055, 0.06] }); kind('sq_blind', { wall: 'brick', r: [0.06, 0.0, 0.94, 0.985], d: 0.25, f: [0.05, 0x2f2b33], pn: [1, 2], mw: 0.05, room: 0, g: [0.07, 0.06, 0.085] }); kind('sq_teal', { wall: 'brick', r: [0.02, 0.02, 0.98, 0.98], d: 0.12, f: [0.07, 0x2b2d2f], pn: [2, 1], mw: 0.05, room: 0, g: [0.03, 0.26, 0.27] }); kind('sq_crate', { wall: 'panel', r: [0.0, 0.0, 1.0, 1.0], d: 0.08, f: [0.05, 0xe9e7e0], pn: [2, 3], mw: 0.05, room: 3, lit: 3 }); kind('sq_lodge', { wall: 'panel', r: [0.0, 0.0, 1.0, 1.0], d: 0.10, f: [0.08, 0x23282c], pn: [2, 5], mw: 0.06, room: 4, lit: 2 });
  kind('sq_deck', { wall: 'conc', r: [0.03, 0.44, 0.97, 0.985], fill: 'open', d: 0.32, f: [0, DK], room: 5, lit: 2 }); kind('sq_deck0', { wall: 'conc', r: [0.03, 0.0, 0.97, 0.985], fill: 'open', d: 0.32, f: [0, DK], room: 5, lit: 2 }); kind('sq_shaft', { wall: 'panel', r: [0.02, 0.01, 0.98, 0.99], d: 0.06, f: [0.07, 0x9fb5ab], pn: [3, 3], mw: 0.05, room: 4, lit: 2, g: [0.10, 0.17, 0.15] });
  // the front of a place that can be entered, as a flat picture: what is seen of it from farther off than somebody could go in (37_places.js). lit: 2: tables and people behind it, 3: clothes. x0: where its left edge is, from the middle of the room. The last of the three ways is glass and nothing else, for fronts whose frames stand there as things (o.bars)
  PLACES.FRONTS.forEach((f, i) => { for (const m of PLACES.PANES) { const w = f.glass[1] - f.glass[0], q = x => (x - f.glass[0]) / w; kind('in_' + i + '_' + m, { wall: 'front', r: [0, 0, 1, 1], d: 0.10, f: [0.06, DK], pn: f.posts ? [f.posts.length + 1, 1 + (f.rails || []).length] : m === 'grid' ? [Math.round(w / 0.72), 3] : [Math.round(w / (m === 'tall' ? 1.0 : 1.45)), 1], mw: m === 'grid' ? 0.03 : m === 'tall' ? 0.04 : 0.055, tr: m === 'wide' && !f.posts ? 2.2 / (f.head + 0.1) : 0, bulk: f.sill, room: 3, lit: f.sill < 0.3 ? 3 : 2, door: [q(f.door[0]), q(f.door[1]), 2.25, f.leaves || 1], x0: f.glass[0], head: f.head }); } for (const [k, x0] of [['', f.glass[0]], ['_l', 0.9], ['_r', -3.4]]) kind('in_' + i + k, { wall: 'front', r: [0, 0, 1, 1], d: 0, f: [0, DK], pn: [1, 1], mw: 0.0001, room: 3, lit: f.sill < 0.3 ? 3 : 2, x0, head: f.head, g: [0.14, 0.145, 0.14] });      // (_l and _r: side windows, which show another piece of the same room)
  });
  for (const [k, room, lit] of [['shop', 3, 3], ['office', 2, 2], ['lobby', 4, 2]]) kind('nl_' + k, { wall: 'front', r: [0, 0, 1, 1], d: 0, f: [0, DK], pn: [1, 1], mw: 0.0001, room, lit });      // the same for a front nobody can go in by (NAMELESS, 40_buildings.js)
  const H = rows.length, data = new Float32Array(N * 4 * H); rows.forEach((q, i) => data.set(q, i * N * 4));
  const tKind = new THREE.DataTexture(data, N, H, THREE.RGBAFormat, THREE.FloatType); tKind.minFilter = tKind.magFilter = THREE.NearestFilter; tKind.generateMipmaps = false; tKind.needsUpdate = true;

  // uRoom: how bright lit homes, offices and shops are; w: daylight indoors. uOpen: how many of them somebody is in
  // The rooms behind those fronts, as they are seen from the street: photographs of our own (tools/rooms/windows.js, windows.py: src/data/shot_windows.webp), one row for each room (WINDOWS: its number, how wide, deep and high it is): from a few directions by day (tau: how far sideways sight goes for each meter inward), and from the same by night.
  // tWinR: for each of them [width, height, depth, 1 when there is a picture], [-, -, how much of the picture by day and of that by night there is at sunset]
  const WN = 64, VN = Math.max(2, (WINDOWS.tau || []).length), winR = new Float32Array(WN * 8); for (const k in WINDOWS.rooms || {}) { const w = WINDOWS.rooms[k]; winR.set([w.w, w.h, w.d, 1, 0, 0, ...w.dusk], w.row * 8); }
  const tWinR = new THREE.DataTexture(winR, 2, WN, THREE.RGBAFormat, THREE.FloatType); tWinR.minFilter = tWinR.magFilter = THREE.NearestFilter; tWinR.generateMipmaps = false; tWinR.needsUpdate = true;
  const tWin = { value: null }, uWin = { value: new THREE.Vector4(0, 0, 1.6, 0) }, uShops = { value: new THREE.Vector4(...['boutique', 'street', WINDOWS.rooms && WINDOWS.rooms.boutique2 ? 'boutique2' : 'cafe', 'scoop'].map(n => (WINDOWS.rooms && WINDOWS.rooms[n] ? WINDOWS.rooms[n].row : 63))) };      // uWin: whether the pictures are there; day 0, sunset 1, night 2; how much brighter than they are they show by day, when the eye is used to the street; how many rows. uShops: which of them stand in for the shops nobody can go into
  if (WINDOWS.rooms) SHOTS.get('windows', im => { const t = new THREE.Texture(im); t.encoding = THREE.LinearEncoding; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; if (PRESS) PRESS.LIST.push(t); tWin.value = t; uWin.value.x = 1; uWin.value.w = Math.round(im.height / WINDOWS.tile[1]); });
  const U = { tKind: { value: tKind }, tRoom: { value: ROOMS }, tWin, tWinR: { value: tWinR }, uWin, uShops, tNoise: { value: TX.noise }, uRoom: { value: new THREE.Vector4(0, 0, 0, 1) }, uOpen: { value: new THREE.Vector4(1, 1, 1, 0) } };
  // (the panes of the copied houses, which are no part of the walls, show the same: 87_twin.js)
  const BEHIND = `// ---- the room behind the front of a place. q: where sight goes through the glass, from the middle of the room and up from its floor; par: how far sideways and up it goes for each meter inward; way: the same, but sideways only and as seen from the middle of the front; row: which room; w: how large a dot is there
// It is a photograph on a plane some way behind the glass, taken from the direction nearest to that one sees it from: the same over the whole front. From one direction to the next it changes over within a few steps
float viewAt( float i ) { return ${(WINDOWS.tau || [0, 0]).slice(0, -1).map((v, i) => 'i < ' + i + '.5 ? ' + v.toFixed(3) + ' : ').join('') + (WINDOWS.tau || [0, 0]).slice(-1)[0].toFixed(3)}; }
// past its edges the picture runs on as in a mirror, but at once so blurred and a little darker that it is only the color of the wall, the ceiling or the floor there (soft: 0 to 1)
vec2 onSheet( float col, float row, vec2 at, vec2 wh, float soft ) { float m = 0.025 + 0.95 * ( 1.0 - abs( mod( ( at.x / wh.x + 0.475 ) / 0.95, 2.0 ) - 1.0 ) ); vec2 e = mix( vec2( 0.006, 0.012 ), vec2( 0.05, 0.11 ), soft ), u = clamp( vec2( m, at.y / wh.y ), e, 1.0 - e ); return vec2( ( col + u.x ) / ${2 * VN}.0, 1.0 - ( row + 1.0 - u.y ) / uWin.w ); }
vec3 behind( vec2 q, vec2 par, float way, float row, float w ) {
 vec4 R = texture2D( tWinR, vec2( 0.25, ( row + 0.5 ) / ${WN}.0 ) ); vec2 how = uWin.y < 0.5 ? vec2( uWin.z, 0.0 ) : uWin.y > 1.5 ? vec2( 0.0, 1.0 ) : max( texture2D( tWinR, vec2( 0.75, ( row + 0.5 ) / ${WN}.0 ) ).zw, 0.0 ); float lod = clamp( log2( w * 2.0 / ( R.x / ${WINDOWS.tile ? WINDOWS.tile[0] : 256}.0 ) ), 0.0, 3.5 ), a = 0.0, s = 0.0; vec3 o = vec3( 0.0 );
 for ( int i = 1; i < ${VN - 1}; i ++ ) if ( way > viewAt( float( i ) ) ) a = float( i ); float k = clamp( ( ( way - viewAt( a ) ) / ( viewAt( a + 1.0 ) - viewAt( a ) ) - 0.42 ) / 0.16, 0.0, 1.0 );
 for ( int i = 0; i < 2; i ++ ) {
  float v = a + float( i ), e = i == 0 ? 1.0 - k : k; if ( e < 0.01 ) continue; vec2 at = q + ( par - vec2( viewAt( v ) + q.x / 60.0, ( q.y - 1.6 ) / 60.0 ) ) * min( 4.2, R.z * 0.4 ); vec2 ov = max( vec2( abs( at.x ) - R.x * 0.475, max( at.y - R.y * 0.985, 0.02 - at.y ) ), 0.0 ); float soft = smoothstep( 0.0, 0.45, ov.x + ov.y ), l1 = mix( lod, max( lod, 4.2 ), soft ), dk = 4.0 * e * ( 1.0 - 0.3 * soft );
  if ( how.x > 0.0 ) { vec3 c1 = textureLod( tWin, onSheet( v, row, at, R.xy, soft ), l1 ).rgb; o += dk * how.x * c1 * c1; } if ( how.y > 0.0 ) { vec3 c2 = textureLod( tWin, onSheet( ${VN}.0 + v, row, at, R.xy, soft ), l1 ).rgb; o += dk * how.y * c2 * c2; }
 }
 return o;
}`;
  const PARS = `
#if __VERSION__ >= 300
 flat varying vec4 vBay; flat varying vec4 vBTint;
#else
 varying vec4 vBay; varying vec4 vBTint;
 #define textureLod( a, b, c ) texture2D( a, b )
#endif
varying vec2 vFp; varying vec3 vFW; varying vec3 vFT;
`;
  const mat = std({ roughness: 0.85, metalness: 0, emissive: 0xffffff, envMapIntensity: 1.0 });
  mat.onBeforeCompile = sh => {
    withGU(sh, true); Object.assign(sh.uniforms, U, WALL.U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 fp; attribute vec4 bay; attribute vec4 tint;\n' + PARS).replace('#include <begin_vertex>', `#include <begin_vertex>
 vFp = fp; vBay = vec4( bay.xy * 64.0, bay.z, floor( bay.w * 65535.0 + 0.5 ) ); vBTint = vec4( tint.rgb * tint.rgb, tint.a ); vFW = ( modelMatrix * vec4( position, 0.0 ) ).xyz; vFT = ( modelViewMatrix * vec4( - normal.z, 0.0, normal.x, 0.0 ) ).xyz;`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n#define SUN_K\n' + PARS).replace('#include <lights_physical_pars_fragment>', `
float gSunK = 1.0;
#include <lights_physical_pars_fragment>
uniform sampler2D tKind, tRoom, tNoise, tWin, tWinR; uniform vec4 uRoom, uOpen, uWin, uShops; uniform float uTime;
float gGl = 0.0; vec3 gN = vec3( 0.0, 0.0, 1.0 ), gEm = vec3( 0.0 ); float gRo = 0.85, gMe = 0.0, gTh = 0.0;
float h1( float a, float b ) { vec3 q = fract( vec3( a, b, a ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float cov( float x, float a, float b, float w ) { return clamp( ( min( x + w, b ) - max( x - w, a ) ) / ( 2.0 * w ), 0.0, 1.0 ); }          // how much of a dot of half width w lies between a and b
vec4 kd( float i ) { return texture2D( tKind, vec2( ( i + 0.5 ) / ${N}.0, ( mod( vBay.w, 256.0 ) + 0.5 ) / ${H}.0 ) ); }      // (the upper half of that number: what the wall is made of, WALL.of; 0: as its kind says)
${WALL.GLSL}
#if __VERSION__ >= 300
vec2 wA0, wB0; float wSun = 1.0;
// A thing that stands out from the wall, from a to b on it, h meters thick: its front, its edges as far as they are seen, and its shadow. po: how far sight goes along the wall for each meter inward; E: how far the wall lies behind the plane of the bay; w: half a dot
void boss( inout vec3 c, inout vec3 n, inout float ro, vec2 p, vec2 po, float E, float h, vec2 a, vec2 b, vec3 col, float r, vec2 w, vec3 L ) {
 vec2 q = p + po * ( E - h ), m = p + po * ( E - h * 0.5 ), s = p + po * E, d = po * h; float shade = 0.0;
 if ( L.z > 0.02 ) { vec2 l = L.xy / L.z * h; float t = l.y > 1e-3 ? clamp( ( a.y - s.y ) / l.y, 0.0, 1.0 ) : 0.5; shade = cov( s.y, a.y - max( l.y, 0.0 ), b.y - min( l.y, 0.0 ), w.y + 0.003 ) * cov( s.x + l.x * t, a.x, b.x, w.x + 0.003 ); }
 vec2 far = max( max( a - s, s - b ), 0.0 ); c *= 1.0 - 0.34 * exp( - length( far ) * 26.0 ); wSun *= 1.0 - shade;      // (it is darker in the corner between the two)
 float x1 = cov( m.x, a.x, b.x, w.x ), y1 = cov( m.y, a.y, b.y, w.y ), up = cov( p.y + po.y * E, b.y + min( d.y, 0.0 ), b.y, w.y ) * step( d.y, 0.0 ) * x1, dn = cov( q.y + d.y, a.y, a.y + max( d.y, 0.0 ), w.y ) * step( 0.0, d.y ) * x1, lf = cov( s.x, a.x, a.x + max( d.x, 0.0 ), w.x ) * step( 0.0, d.x ) * y1, rt = cov( s.x, b.x + min( d.x, 0.0 ), b.x, w.x ) * step( d.x, 0.0 ) * y1, fr = cov( q.x, a.x, b.x, w.x ) * cov( q.y, a.y, b.y, w.y );
 float e = max( max( up, dn ), max( lf, rt ) ); if ( e > 0.0 ) { vec3 en = up >= e ? vec3( 0.0, 1.0, 0.15 ) : dn >= e ? vec3( 0.0, - 1.0, 0.15 ) : lf >= e ? vec3( - 1.0, 0.0, 0.15 ) : vec3( 1.0, 0.0, 0.15 ); c = mix( c, col * ( dn >= e ? 0.55 : 0.92 ), e ); n = normalize( mix( n, en, e ) ); ro = mix( ro, r, e ); wSun = mix( wSun, 1.0, e ); }
 if ( fr > 0.0 ) { c = mix( c, col, fr ); n = normalize( mix( n, vec3( 0.0, 0.0, 1.0 ), fr ) ); ro = mix( ro, r, fr ); wSun = mix( wSun, 1.0, fr ); }
}
#else
float wSun = 1.0;
#endif
// ---- the wall itself. m: meters along it and up from the ground
void wallAt( float ty, vec2 m, vec2 p, vec2 sz, vec3 tint, float w, out vec3 c, out vec3 n, out float ro ) {
 vec4 big = texture2D( tNoise, m * 0.021 ); float dirt = texture2D( tNoise, vec2( m.x * 0.19, m.y * 0.017 ) ).g; n = vec3( 0.0, 0.0, 1.0 ); ro = 0.86; c = tint;
 if ( ty < 0.5 ) { vec4 a = texture2D( tNoise, m * 1.7 ); n.xy = ( a.gb - 0.5 ) * 0.10; c *= 0.96 + 0.08 * a.r; ro = 0.90; }
 else if ( ty < 1.5 ) { vec2 u = m / vec2( 0.2032, 0.0677 ); u.x += mod( floor( u.y ), 2.0 ) * 0.5; vec2 e = min( fract( u ), 1.0 - fract( u ) ) * vec2( 0.2032, 0.0677 ); float k = clamp( 0.012 / w, 0.0, 1.0 ); c = mix( tint * 0.95, mix( vec3( 0.36, 0.34, 0.31 ), tint * ( 0.84 + 0.32 * h1( floor( u.x ), floor( u.y ) ) ), smoothstep( 0.003, 0.007, min( e.x, e.y ) ) ), k ); }
 else if ( ty < 2.5 ) { float b = m.y / 0.165, f = fract( b ), id = floor( b ), k = clamp( w / 0.05, 0.0, 1.0 ); float g = texture2D( tNoise, vec2( m.x * 0.16 + id * 0.37, m.y * 2.4 ) ).g;
  float line = smoothstep( 0.10, 0.02, f ), lip = smoothstep( 0.88, 0.97, f ); c *= mix( ( 1.0 - 0.62 * line ) * ( 0.94 + 0.10 * g ) * ( 1.0 + 0.05 * lip ) * ( 0.97 + 0.05 * h1( id, 3.0 ) ), 0.93, k ); n.y = mix( 0.09 + line * 0.55, 0.09, k ); n.x = ( g - 0.5 ) * 0.10 * ( 1.0 - k ); ro = 0.66; }
 else if ( ty < 3.5 ) { c *= 0.90 + 0.18 * texture2D( tNoise, m * 0.6 ).g; ro = 0.88; vec2 j = abs( fract( m / vec2( 2.4, 1.2 ) + 0.5 ) - 0.5 ) * vec2( 2.4, 1.2 ); float l = 1.0 - smoothstep( 0.006, 0.014 + w, min( j.x, j.y ) ); c *= 1.0 - 0.38 * l * clamp( 0.03 / w, 0.0, 1.0 );
  vec2 h = abs( fract( m / vec2( 1.2, 0.6 ) ) - 0.5 ) * vec2( 1.2, 0.6 ); float ho = 1.0 - smoothstep( 0.012, 0.022 + w, length( h ) ); c *= 1.0 - 0.55 * ho * clamp( 0.03 / w, 0.0, 1.0 ); }
 else if ( ty < 4.5 ) { vec2 e = min( p, sz - p ); float mid = abs( p.x - sz.x * 0.5 ), d = min( e.x, e.y ), l = 1.0 - smoothstep( 0.005, 0.012 + w, d ); float s = clamp( 0.03 / w, 0.0, 1.0 ); c *= ( 1.0 - 0.55 * l * s ) * ( 0.965 + 0.07 * h1( floor( vBay.z * 977.0 ), p.x > sz.x * 0.5 ? 1.0 : 2.0 ) ); ro = 0.58; }
 else { c *= 0.9; ro = 0.45; }
 c *= 0.90 + 0.20 * big.r; if ( ty < 4.5 ) c *= 1.0 - 0.16 * smoothstep( 0.42, 0.72, dirt ) * smoothstep( 0.0, 3.0, m.y );      // broad stains, and runs of dirt down the wall
 float foot = exp( - max( m.y - 0.1, 0.0 ) * 3.2 ); c *= 1.0 - 0.42 * foot * ( 0.6 + 0.7 * big.g );                              // splashed and dark along the pavement
}
// (three.js has macros called r0, r1, v0, m0 and so on: those names cannot be used here)
// ---- a room behind the glass at q (z: how far in the glass is). par: how far sideways and up sight goes for each meter inward. X: meters along the street, for rooms that run on behind several bays
vec3 roomAt( vec2 q, vec2 par, float X, float ty, vec2 sz, vec2 wA, vec2 wB, float lit, float bl, float cu, float w, float sd, float fl, vec3 L ) {
 float home = step( ty, 1.5 ), D = ty < 1.5 ? 3.6 + 1.6 * sd : ty < 2.5 ? 8.5 : ty < 3.5 ? 6.5 : ty < 4.5 ? 7.5 : 16.0, CW = ty < 1.5 ? sz.x : ty < 2.5 ? 5.2 : ty < 4.5 ? 4.6 : 5.4, H = ty > 4.5 ? sz.y : sz.y - ( ty > 1.5 ? 0.35 : 0.2 ), F = ty > 1.5 && ty < 4.5 ? 0.02 : 0.0;
 float tY = par.y > 0.0 ? ( H - q.y ) / par.y : par.y < 0.0 ? ( F - q.y ) / par.y : 1e3, tX = home > 0.5 ? ( par.x > 0.0 ? ( sz.x - q.x ) / par.x : par.x < 0.0 ? - q.x / par.x : 1e3 ) : 1e3, t = max( min( D, min( tX, tY ) ), 0.0 );
 vec3 h = vec3( q + par * t, t ); float XX = X + par.x * t, ci = home > 0.5 ? 0.0 : floor( XX / CW ), id = home > 0.5 ? sd : h1( ci + 3.0, fl * 255.0 + 7.0 ), fx = home > 0.5 ? h.x / sz.x : fract( XX / CW );
 float px = w * ( 1.0 + t * 0.35 ), lod = log2( max( px * 2.0 / ( CW / ${ROOMS.dots}.0 ), 0.01 ) );                    // (how many dots of the picture one dot of the screen covers)
 float k0 = ty < 1.5 ? 0.0 : ty < 2.5 ? 5.0 : ty < 3.5 ? 8.0 : 15.0, kn = ty < 1.5 ? 5.0 : ty < 2.5 ? 3.0 : ty < 3.5 ? 7.0 : 1.0, ck = k0 + floor( fract( id * 7.31 ) * kn ); if ( ty > 2.5 && ty < 3.5 ) ck = gTh > 2.5 ? ( mod( ci, 2.0 ) < 0.5 ? 8.0 : 12.0 ) : gTh > 1.5 ? ( fract( ci * 0.5 + id * 0.3 ) < 0.5 ? 9.0 : 11.0 ) : 8.0 + mod( ci * 3.0 + floor( h1( 5.0, fl * 255.0 + 7.0 ) * 6.99 ), 7.0 );      // (shops: never the same twice next to one another)
 if ( ty > 3.5 && ty < 4.5 ) { float e = fract( id * 7.31 ); ck = e < 0.48 ? 15.0 : e < 0.68 ? 7.0 : e < 0.86 ? 6.0 : 13.0; }
 vec3 c, warm = ty < 1.5 ? mix( vec3( 1.0, 0.66, 0.36 ), vec3( 1.0, 0.80, 0.58 ), fract( sd * 13.7 ) ) : ty < 2.5 ? mix( vec3( 1.0, 0.90, 0.76 ), vec3( 0.86, 0.94, 1.0 ), fract( id * 5.3 ) ) : ty < 3.5 ? mix( vec3( 1.0, 0.78, 0.54 ), vec3( 1.0, 0.92, 0.80 ), fract( id * 3.7 ) ) : vec3( 1.0, 0.80, 0.56 ); float gl = 0.0;
 vec3 paint = mix( vec3( 0.62, 0.55, 0.43 ), mix( vec3( 0.48, 0.55, 0.58 ), vec3( 0.66, 0.64, 0.60 ), fract( id * 17.0 ) ), fract( id * 29.0 ) ); if ( ty > 1.5 ) paint = vec3( 0.55, 0.55, 0.54 );
 if ( ty > 4.5 ) { c = vec3( 0.20, 0.20, 0.195 ); float col = step( 0.86, fract( XX / 7.5 ) ) * step( 4.0, t ); if ( t >= D ) c *= 0.5; if ( tY <= t && par.y > 0.0 ) { vec2 u = vec2( XX / 6.0, t / 5.0 ); gl = step( abs( fract( u.x ) - 0.5 ), 0.10 ) * step( abs( fract( u.y ) - 0.5 ), 0.03 ); } c = mix( c, vec3( 0.24 ), col ); }
 else if ( t >= D - 0.001 ) c = textureLod( tRoom, ( vec2( mod( ck, 8.0 ), 3.0 - floor( ck / 8.0 ) ) + clamp( vec2( fx, h.y / H ), 0.004, 0.996 ) ) / vec2( 8.0, 4.0 ), lod ).rgb, c *= 0.25 + 0.85 * c;
 else if ( tX <= tY ) c = paint * 0.86;
 else if ( par.y > 0.0 ) { c = vec3( 0.72 ); if ( ty > 1.5 ) { vec2 u = ty < 2.5 ? vec2( XX / 2.4, t / 2.4 ) : vec2( XX / 1.7, t / 1.7 ); vec2 a = abs( fract( u ) - 0.5 ); gl = ty < 2.5 ? step( a.x, 0.26 ) * step( a.y, 0.10 ) : step( length( a ), 0.075 ); c *= ty < 2.5 ? 0.9 : 0.55; } else gl = step( length( vec2( h.x - sz.x * 0.5, t - D * 0.5 ) ), 0.20 ); }
 else { c = ty < 1.5 ? mix( vec3( 0.30, 0.19, 0.11 ), vec3( 0.42, 0.38, 0.33 ), step( 0.55, fract( id * 41.0 ) ) ) : ty < 2.5 ? vec3( 0.17, 0.18, 0.20 ) : mix( vec3( 0.32, 0.22, 0.14 ), vec3( 0.42, 0.41, 0.39 ), step( 0.5, fract( id * 19.0 ) ) ); }
 // what stands in the room
 float tm = D * ( ty < 1.5 ? 0.62 : ty < 2.5 ? 0.30 : 0.42 ); if ( ty < 4.5 && tm < t ) { vec2 mq = q + par * tm; float XM = X + par.x * tm, cm = home > 0.5 ? sd : h1( floor( XM / CW ) + 3.0, fl * 255.0 + 7.0 ), xm = home > 0.5 ? mq.x - sz.x * 0.5 : ( fract( XM / CW ) - 0.5 ) * CW, mk = 16.0 + k0 + floor( fract( cm * 11.9 ) * kn ), no = 0.0; if ( ty > 2.5 && ty < 3.5 ) mk = gTh > 2.5 ? 24.0 : gTh > 1.5 ? ( mod( floor( XM / CW ), 2.0 ) < 0.5 ? 27.0 : 25.0 ) : 24.0 + mod( floor( XM / CW ) * 3.0 + floor( h1( 5.0, fl * 255.0 + 7.0 ) * 6.99 ), 7.0 );      // (in a shop it goes with the wall behind it)
  if ( ty > 3.5 ) { float e = fract( cm * 11.9 ); mk = e < 0.32 ? 31.0 : e < 0.50 ? 16.0 : e < 0.64 ? 18.0 : 23.0; no = step( 0.80, e ); }      // (a lobby: plants, a sofa, an armchair, somebody waiting, or nothing)
  // so wide and so high these pictures are (m: 86_rooms.js), turned round in half of the rooms; and what hangs in one hangs from the ceiling, however high that is
  vec2 st = mk < 20.5 ? vec2( 3.2, 2.6 ) : mk < 23.5 ? vec2( 5.2, 3.0 ) : vec2( 4.6, 3.3 ), u = vec2( ( fract( cm * 23.7 ) > 0.5 ? - xm : xm ) / st.x + 0.5, min( mq.y / st.y, 0.996 ) ); float lm = log2( max( w * ( 1.0 + tm * 0.35 ) * 2.0 / ( st.x / ${ROOMS.dots}.0 ), 1.0 ) );
  vec4 s = textureLod( tRoom, ( vec2( mod( mk, 8.0 ), 3.0 - floor( mk / 8.0 ) ) + clamp( u, 0.004, 0.996 ) ) / vec2( 8.0, 4.0 ), lm ); if ( par.y < 0.0 && tY <= t ) c *= 1.0 - 0.42 * exp( - abs( t - tm ) * 1.6 ) * ( 1.0 - no );      // (the floor is darker about it)
  if ( no < 0.5 && s.a > 0.5 && u.x > 0.0 && u.x < 1.0 && mq.y < H && mq.y > 0.0 ) { c = s.rgb / s.a; c *= 0.25 + 0.85 * c; t = tm; h = vec3( mq, tm ); gl = 0.0; } }
 vec3 lp = vec3( sz.x * 0.5, H - 0.35, D * 0.5 ), dl = home > 0.5 ? h - lp : vec3( 0.0, h.y - H, 1.0 ); float fall = home > 0.5 ? 0.30 + 1.15 / ( 1.0 + dot( dl, dl ) * 0.30 ) : 0.62 + 0.40 * h.y / H;
 vec3 li = warm * lit * fall * 1.7, o = c * li + gl * warm * lit * ( ty > 4.5 ? 5.0 : 7.0 );
 float tv = home * step( 0.93, fract( sd * 91.7 ) ) * uOpen.w; o += c * vec3( 0.20, 0.34, 0.62 ) * tv * ( 0.55 + 0.45 * sin( uTime * 7.0 + sd * 90.0 ) * sin( uTime * 2.3 ) ) * ( 1.0 - lit );
 float deep = exp( - t * 0.42 ); o += c * uRoom.w * ( 0.03 + 0.17 * deep );                                    // what daylight comes in
 #if NUM_DIR_LIGHTS > 0
 if ( L.z > 0.02 ) { vec2 s = h.xy + L.xy / L.z * h.z; float in1 = smoothstep( wA.x, wA.x + 0.06, s.x ) * smoothstep( wB.x, wB.x - 0.06, s.x ) * smoothstep( wA.y, wA.y + 0.06, s.y ) * smoothstep( wB.y, wB.y - 0.06, s.y ); o += c * directionalLights[ 0 ].color * in1 * ( t >= D - 0.001 ? L.z : 0.4 ) * 0.42; }      // and where the sun falls into the room
 #endif
 // curtains and blinds hang just behind the glass
 vec2 g = ( q + par * 0.07 - wA ) / max( wB - wA, 0.01 ); vec3 cl = mix( vec3( 0.66, 0.60, 0.49 ), mix( vec3( 0.40, 0.46, 0.52 ), vec3( 0.74, 0.71, 0.66 ), fract( sd * 23.0 ) ), fract( sd * 37.0 ) );
 vec3 through = li * 0.55 + uRoom.w * 0.42; if ( cu > 0.5 ) { float e = 0.13 + 0.16 * fract( sd * 51.0 ), in1 = 1.0 - smoothstep( e - 0.01, e + 0.01, min( g.x, 1.0 - g.x ) ); float fold = 0.72 + 0.28 * sin( ( g.x + 0.03 * sin( g.y * 5.0 ) ) * 150.0 ) * clamp( 0.012 / w, 0.0, 1.0 ); o = mix( o, cl * fold * through, in1 ); }
 if ( bl > 0.0 ) { float dn = bl * ( 0.5 + 0.9 * fract( sd * 61.0 ) ), in1 = smoothstep( 1.0 - dn - 0.004, 1.0 - dn + 0.004, g.y ); float s = fract( q.y / 0.05 ), sl = mix( 0.62 + 0.55 * s, 0.86, clamp( w / 0.03, 0.0, 1.0 ) ), gap = step( 0.86, s ) * clamp( 0.012 / w, 0.0, 1.0 ); o = mix( o, mix( vec3( 0.78, 0.76, 0.70 ) * sl * through, o, gap * 0.7 ), in1 * ( 1.0 - 0.0 ) ); }
 return o;
}
${BEHIND}`).replace('#include <map_fragment>', `
 {
  vec4 k0 = kd( 0.0 ), k1 = kd( 1.0 ), k2 = kd( 2.0 ), k3 = kd( 3.0 ), k4 = kd( 4.0 ), k5 = kd( 5.0 ), k6 = kd( 6.0 ), k7 = kd( 7.0 ); vec2 sz = vBay.xy, p = vFp, w = fwidth( p ) * 0.5 + 2e-4; float foot = max( w.x, w.y ), sd = floor( vBay.z * 65535.0 + 0.5 ), hue = floor( sd / 8192.0 ); sd = ( sd - hue * 8192.0 ) / 8191.0;
  vec3 tint = vBTint.rgb, NN = normalize( vNormal ), TT = normalize( vFT ), BB = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ), VV = normalize( vViewPosition ), v = vec3( dot( VV, TT ), dot( VV, BB ), dot( VV, NN ) ), L = vec3( 0.0 );
  #if NUM_DIR_LIGHTS > 0
  L = vec3( dot( directionalLights[ 0 ].direction, TT ), dot( directionalLights[ 0 ].direction, BB ), dot( directionalLights[ 0 ].direction, NN ) );
  #endif
  vec3 wn = inverseTransformDirection( TT, viewMatrix ); float X = dot( vFW, wn ); vec3 wc, nn; float wr; bool tg = k7.x < 0.0; vec3 wt = tg ? mix( tint, vec3( 0.72, 0.73, 0.73 ), 0.75 ) : tint;
  float wm = 0.0, fresh = 1.0;
  #if __VERSION__ >= 300
  fresh = 1.0 - uSkinK; vec2 mw = vec2( X, vFW.y ), mx = dFdx( mw ), my = dFdy( mw ), po = - v.xy / max( v.z, 0.08 );
  // Sills and the boards round a window stand out from the wall. So the wall lies a little behind the plane its bay is drawn on (E: how far, m), and what stands out reaches up to that plane: what one sees of its edges, and the shade it throws, goes by where one looks from and where the sun is
  float E = uSkinK * clamp( 1.5 - foot * 40.0, 0.0, 1.0 ) * ( k0.y < 0.5 || k0.x > 5.5 ? 0.0 : k4.x > 0.5 ? 0.055 : k3.w > 0.0 ? 0.03 : 0.0 ); vec2 pw = p + po * E; mw += po * E; wA0 = k1.xy * sz; wB0 = k1.zw * sz;
  if ( uSkinK > 0.0 ) {
   float ks = floor( k0.x + 0.5 ), sk = floor( vBay.w / 256.0 ), hb = seedOf( vBTint.rgb ); if ( sk < 0.5 ) sk = ks < 0.5 ? ( fract( hb * 77.7 ) < 0.5 ? 5.0 : 6.0 ) : ks < 1.5 ? 1.0 : ks < 2.5 ? 11.0 : ks < 3.5 ? 18.0 : ks < 4.5 ? 15.0 : 16.0;
   bool br = sk > 0.5 && sk < 3.5, win1 = k0.y > 0.5 && k0.x < 5.5; float dk = sk > 14.5 && sk < 17.5 || sk > 7.5 && sk < 10.5 ? 0.45 : 0.9, sill = k4.x > 0.5 ? br ? 0.1016 : 0.085 : 0.0, over = win1 ? wA0.y - sill - pw.y : 9.0, near1 = win1 ? smoothstep( - 0.16, 0.10, min( pw.x - wA0.x, wB0.x - pw.x ) ) * smoothstep( 0.0, 0.5, pw.y ) : 0.0;
   // bricks stand on end over a window (soldiers), and lie on edge under it (a rowlock)
   float sol = br && win1 && k4.x > 0.5 ? step( wA0.x - 0.1016, pw.x ) * step( pw.x, wB0.x + 0.1016 ) * step( wB0.y, pw.y ) * step( pw.y, wB0.y + 0.2032 ) : 0.0;
   float th = br ? 0.032 : 0.05; vec2 pf = p + po * max( E - th, 0.0 ), sa = vec2( wA0.x - ( br ? 0.0 : 0.07 + k3.w ), wA0.y - sill ), sb = vec2( wB0.x + ( br ? 0.0 : 0.07 + k3.w ), wA0.y ); float lie = br && sill > 0.0 && E > 0.0 ? step( sa.x, pf.x ) * step( pf.x, sb.x ) * step( sa.y, pf.y ) * step( pf.y, sb.y ) : 0.0, end = max( sol, lie );
   vec2 ms = lie > 0.5 ? vec2( ( pf.y - sa.y ) * 2.0, mw.x ) : sol > 0.5 ? vec2( pw.y - wB0.y, mw.x ) : mw; float mk = lie > 0.5 ? 2.0 : 1.0; gBond = 1.0 - end; skinAt( sk, ms, end > 0.5 ? mx.yx * mk : mx, end > 0.5 ? my.yx * mk : my, foot, wt * ( 1.0 - 0.04 * end ), hb, wc, nn, wr, wm ); if ( end > 0.5 ) nn.xy = nn.yx;      // (asked once only: it is long)
   wc = wearAt( wc, mw, mx, my, vFW.y, over > 0.0 ? over + 2.5 * ( 1.0 - near1 ) * ( 1.0 - near1 ) + ( near1 > 0.0 ? 0.0 : 9.0 ) : 9.0, dk );
   if ( k0.y < 0.5 && sz.x > 3.0 && sz.y > 1.0 ) { vec2 h = wh2( vec2( sd * 91.0, sz.x + 3.0 ) ), z = vec2( min( 0.7 + 0.8 * h.y, sz.x * 0.36 ), 0.2 + 0.18 * fract( h.y * 7.0 ) ), q = p - vec2( sz.x * 0.5, sz.y * ( 0.40 + 0.2 * fract( h.y * 13.0 ) ) );      // where a sign hung once, or somebody painted over something: a little cleaner or not quite the same color, and dirt along its edge
    if ( h.x < 0.3 ) { float a = wcov( q.x, - z.x, z.x, w.x + 0.004 ) * wcov( q.y, - z.y, z.y, w.y + 0.004 ), b = wcov( q.x, - z.x - 0.02, z.x + 0.02, w.x + 0.015 ) * wcov( q.y, - z.y - 0.02, z.y + 0.02, w.y + 0.015 ); wc *= ( 1.0 + a * ( h.x < 0.15 ? 0.08 : - 0.06 ) ) * ( 1.0 - 0.12 * ( b - a ) ); } }
   if ( E > 0.0 ) {
    if ( k3.w > 0.0 ) boss( wc, nn, wr, p, po, E, 0.028, wA0 - vec2( k3.w, k3.w * step( 0.1, wA0.y ) ), wB0 + vec2( k3.w, k3.w * 1.15 ), hue > 0.5 && hue < 1.5 || hue < 0.5 ? vec3( 0.78, 0.77, 0.74 ) : wt * 1.05, 0.5, w, L );
    if ( sill > 0.0 ) { vec3 sc = br ? lie > 0.5 ? wc : wt * 0.9 : k4.x > 1.5 ? vec3( 0.78, 0.77, 0.74 ) : vec3( 0.50, 0.48, 0.44 ) * ( 0.85 + 0.3 * texture2D( tNoise, mw * 0.9 ).g ), bn = lie > 0.5 ? nn : vec3( 0.0, 0.0, 1.0 ); float b0 = br ? 0.8 : 0.6;
     boss( wc, nn, wr, p, po, E, th, sa, sb, sc, b0, w, L ); float in1 = cov( pf.x, sa.x, sb.x, w.x ) * cov( pf.y, sa.y, sb.y, w.y ); nn = normalize( mix( nn, normalize( bn + vec3( 0.0, 0.18, 0.0 ) ), in1 ) ); }
   }
   p = pw;                                   // (from here on, windows and doors: they are cut into the wall itself)
  }
  #endif
  if ( fresh > 0.0 ) { vec3 c0, n0; float r0_; wallAt( k0.x, vec2( X, vFW.y ), p, sz, wt, foot, c0, n0, r0_ ); wc = mix( wc, c0, fresh ); nn = normalize( mix( nn, n0, fresh ) ); wr = mix( wr, r0_, fresh ); wm *= 1.0 - fresh; }
  vec3 c = wc; gN = nn; gRo = wr; gMe = wm; float drawn = 1.0 - fresh;
  if ( k0.x > 4.5 && k0.y > 0.5 ) c = mix( vec3( 0.020, 0.022, 0.025 ), tint * 0.5, 0.06 );
  if ( k0.y > 0.5 ) {
   vec2 wA = k1.xy * sz, wB = k1.zw * sz, S = wB - wA; float rec = k0.w, fil = k0.z;
   // on the wall round the opening: a painted board, a stone over it, a sill that throws a little shadow
   if ( k3.w > 0.0 && fresh > 0.0 ) { float tr = fresh * cov( p.x, wA.x - k3.w, wB.x + k3.w, w.x ) * cov( p.y, wA.y - k3.w * step( 0.1, wA.y ), wB.y + k3.w * 1.15, w.y ); c = mix( c, vec3( 0.80, 0.79, 0.76 ), tr ); gN = mix( gN, vec3( 0.0, 0.0, 1.0 ), tr ); gRo = mix( gRo, 0.5, tr ); float u = cov( p.x, wA.x - k3.w, wB.x + k3.w, w.x ) * cov( p.y, wA.y - k3.w - 0.05, wA.y - k3.w, w.y ); c *= 1.0 - 0.45 * u; }
   if ( k4.y > 0.5 && k4.y < 1.5 && fresh > 0.0 ) { float li = fresh * cov( p.x, wA.x - 0.14, wB.x + 0.14, w.x ) * cov( p.y, wB.y, wB.y + 0.21, w.y ); vec3 st = vec3( 0.50, 0.47, 0.41 ) * ( 0.8 + 0.4 * texture2D( tNoise, vec2( X, vFW.y ) * 0.7 ).g ); c = mix( c, st, li ); gN = mix( gN, vec3( 0.0, 0.0, 1.0 ), li ); }
   if ( k4.x > 0.5 && fresh > 0.0 ) { float in1 = fresh * cov( p.x, wA.x - 0.07 - k3.w, wB.x + 0.07 + k3.w, w.x ), si = in1 * cov( p.y, wA.y - 0.085, wA.y, w.y ), un = in1 * smoothstep( wA.y - 0.36, wA.y - 0.085, p.y ) * step( p.y, wA.y - 0.085 ); c *= 1.0 - 0.42 * un * un; c = mix( c, k4.x > 1.5 ? vec3( 0.80, 0.79, 0.76 ) : vec3( 0.55, 0.53, 0.48 ), si ); gN = mix( gN, normalize( vec3( 0.0, 0.5, 1.0 ) ), si * smoothstep( wA.y - 0.04, wA.y, p.y ) ); }
   float inW = cov( p.x, wA.x, wB.x, w.x ) * cov( p.y, wA.y, wB.y, w.y );
   if ( inW > 0.0 ) {
    vec2 par = - v.xy / max( v.z, 0.05 ), q = p + par * rec, qc = clamp( q, wA, wB ), ov = q - qc; float inQ = rec > 0.0 ? cov( q.x, wA.x, wB.x, w.x ) * cov( q.y, wA.y, wB.y, w.y ) : 1.0;
    // the side of the opening, where sight meets that before it gets to the window
    vec3 rN = abs( ov.x ) * step( 1e-4, abs( ov.x ) ) / max( abs( par.x ), 1e-3 ) > abs( ov.y ) / max( abs( par.y ), 1e-3 ) ? vec3( - sign( ov.x ), 0.0, 0.25 ) : vec3( 0.0, - sign( ov.y ), 0.25 ), rC = ( k3.w > 0.0 ? vec3( 0.72 ) : wc ) * ( ov.y > 0.0 ? 0.45 : 0.72 );
    // the frame and its bars
    vec2 pn = k2.yz, g = ( qc - wA ) / S * pn, gi = floor( min( g, pn - 0.001 ) ), pa = S / pn, m = ( g - gi ) * pa, lo = mix( vec2( k2.w * 0.5 ), vec2( k2.x ), step( gi, vec2( 0.5 ) ) ), hi = mix( vec2( k2.w * 0.5 ), vec2( k2.x ), step( pn - 1.5, gi ) );
    float glass = cov( m.x, lo.x, pa.x - hi.x, w.x ) * cov( m.y, lo.y, pa.y - hi.y, w.y ), solid = 0.0, metal = 0.0; vec3 fC = k0.x > 5.5 ? tint : hue < 0.5 ? k3.rgb : hue < 1.5 ? vec3( 0.80, 0.79, 0.75 ) : hue < 2.5 ? vec3( 0.021, 0.022, 0.024 ) : hue < 3.5 ? vec3( 0.050, 0.036, 0.026 ) : hue < 4.5 ? vec3( 0.16, 0.085, 0.042 ) : vec3( 0.40, 0.41, 0.42 );
    if ( k5.w > 0.0 ) { float ty = wA.y + k5.w * S.y; glass *= 1.0 - cov( qc.y, ty - k2.w * 0.5, ty + k2.w * 0.5, w.y ); if ( qc.y > ty ) gi.y += 1.0; }
    if ( k4.w > 0.0 ) solid = cov( qc.y, wA.y, wA.y + k4.w, w.y );
    if ( k6.w > 0.5 ) {                    // a door in it, of one leaf or two, with a bar to pull
     float a = k6.x * sz.x, b = k6.y * sz.x, in1 = cov( qc.x, a, b, w.x ) * cov( qc.y, wA.y, k6.z, w.y ), lw = ( b - a ) / k6.w, lx = mod( qc.x - a, lw ), gd = cov( lx, 0.075, lw - 0.075, w.x ) * cov( qc.y, wA.y + 0.24, k6.z - 0.09, w.y ), side = k6.w > 1.5 && qc.x - a > lw ? 0.11 : lw - 0.11;
     float bar = cov( lx, side - 0.016, side + 0.016, w.x ) * cov( qc.y, 0.85, 1.35, w.y ); glass = mix( glass * ( 1.0 - cov( qc.x, a - 0.05, a, w.x ) * step( qc.y, k6.z ) ) * ( 1.0 - cov( qc.x, b, b + 0.05, w.x ) * step( qc.y, k6.z ) ) * ( 1.0 - cov( qc.x, a, b, w.x ) * cov( qc.y, k6.z, k6.z + 0.07, w.y ) ), gd * ( 1.0 - bar ), in1 ); solid *= 1.0 - in1; metal = bar * in1; gi += in1 * 7.0;
    }
    float ed = min( min( qc.x - wA.x, wB.x - qc.x ), min( ( qc.y - wA.y ) + 0.05, wB.y - qc.y ) ), nook = rec > 0.0 ? mix( 0.42, 1.0, smoothstep( 0.0, rec * 1.6, ed ) ) : 1.0, sunIn = 1.0;
    if ( rec > 0.0 && L.z > 0.0 ) { vec2 s = qc + L.xy / max( L.z, 0.02 ) * rec, e = w + 0.012; sunIn = cov( s.x, wA.x, wB.x, e.x ) * cov( s.y, wA.y, wB.y, e.y ); }
    vec3 fN = vec3( 0.0, 0.0, 1.0 ), gC = vec3( 0.09 ), gE = vec3( 0.0 ); float gR = 0.05, gM = 1.0;
    float isL = 0.0;
    if ( fil < 1.5 || fil > 3.5 ) {
     float ty = k4.z, open = step( 3.5, fil ), who = sd, lit = 0.0, lv = ty < 1.5 ? uRoom.x : ty < 2.5 ? uRoom.y : uRoom.z, frac = ty < 1.5 ? uOpen.x : ty < 2.5 ? uOpen.y : uOpen.z;
     if ( ty > 1.5 && ty < 2.5 ) { float fh = h1( vBTint.a * 255.0, 5.0 ); lit = step( h1( floor( X / 9.3 ), vBTint.a * 255.0 + 1.0 ), fh * fh * 0.85 + 0.08 ); } else lit = k5.z > 0.5 ? step( fract( sd * 7.77 ), frac ) : 0.0;
     { float f = 0.5 + 0.5 * sin( vFW.x * 0.043 + 2.0 * sin( vFW.z * 0.029 ) ) * cos( vFW.z * 0.047 + 1.7 * sin( vFW.x * 0.021 ) ) + 0.6 * fract( sd * 3.3 ); lit *= smoothstep( 0.0, 18.0, uLitG.z - distance( ( cameraPosition - vViewPosition * mat3( viewMatrix ) ).xz, uLitG.xy ) - uLitG.w * f ); }      // (in the opening flight rooms come on a few at a time)
     lit *= lv * ( 0.65 + 0.7 * fract( sd * 19.3 ) );
     vec3 vto = vec3( dot( vViewPosition, TT ), 0.0, dot( vViewPosition, NN ) );      // (from here to the eye, along the wall and out from it)
     gTh = k5.z; vec4 k8 = kd( 8.0 ), wr1 = k0.x > 5.5 && uWin.x > 0.5 ? texture2D( tWinR, vec2( 0.25, ( mod( floor( vBTint.a * 255.0 + 0.5 ), 64.0 ) + 0.5 ) / ${WN}.0 ) ) : vec4( 0.0 );
     if ( wr1.w > 0.5 ) gE = behind( vec2( qc.x + k8.x, qc.y - 0.02 ), par, - ( vto.x + p.x + k8.x ) / max( vto.z, 0.1 ), mod( floor( vBTint.a * 255.0 + 0.5 ), 64.0 ), foot ) * ( k2.x > 0.0 ? vec3( 1.0 ) : tint * 2.5 ); else if ( k0.x < 5.5 && ty > 2.5 && ty < 3.5 && lit > 0.01 && uWin.x > 0.5 && uShops.x < 62.5 ) {      // (a shop: one of our rooms after the other runs on behind its bays, each in a tint of its own)
      float ci = floor( X / 9.0 ), e = h1( ci + 3.0, vBTint.a * 255.0 + 7.0 ), g = fract( e * 4.0 ) * 0.999, row = e < 0.25 ? uShops.x : e < 0.5 ? uShops.y : e < 0.75 ? uShops.z : uShops.w; if ( row > 62.5 ) row = uShops.x; gE = behind( vec2( X - ( ci + 0.5 ) * 9.0, qc.y ), par, - ( vto.x + X - ( ci + 0.5 ) * 9.0 ) / max( vto.z, 0.1 ), row, foot ) * mix( vec3( 1.12, 0.96, 0.82 ), vec3( 0.86, 1.0, 1.12 ), g ) * ( 0.7 + 0.6 * fract( e * 29.0 ) );
     } else if ( foot < 0.45 ) gE = roomAt( qc, par, X + par.x * rec, ty, sz, wA, wB, lit, k5.x, k5.y, foot, sd, vBTint.a, L ); else gE = vec3( 0.62, 0.48, 0.34 ) * lit * 0.8 + vec3( 0.05 ) * uRoom.w;
     if ( k7.w > 0.0 ) { float sp = cov( qc.y, 0.0, k7.w, w.y ), ln = cov( qc.y, k7.w - 0.03, k7.w + 0.03, w.y ); gE *= 1.0 - sp; gE += sp * vec3( 0.012 ); glass *= 1.0 - ln; }          // the band of glass in front of the floor
     gC = tg ? mix( tint, vec3( dot( tint, vec3( 0.333 ) ) ), 0.35 ) * 0.62 + 0.03 : k7.rgb; gE *= tg ? mix( vec3( 1.0 ), tint / max( max( tint.r, tint.g ), max( tint.b, 0.05 ) ), 0.45 ) * 0.72 : vec3( 0.86 ); float fr = pow( 1.0 - clamp( v.z, 0.0, 1.0 ), 5.0 ); gE *= ( 1.0 - max( gC.g, 0.04 ) ) * ( 1.0 - fr );
     vec2 ti = vec2( h1( gi.x + sd * 91.0, gi.y + 3.0 ), h1( gi.y + sd * 57.0, gi.x + 8.0 ) ) - 0.5; fN = normalize( vec3( ti * ( tg ? 0.0055 : 0.012 ) + ( texture2D( tNoise, vec2( X, vFW.y ) * 0.045 + sd ).rg - 0.5 ) * 0.011, 1.0 ) );      // no two panes hang quite true
     isL = 1.0 - open; if ( open > 0.5 ) { gC = vec3( 0.0 ); gR = 1.0; gM = 0.0; }
    } else if ( fil < 2.5 ) { float s = fract( qc.y / 0.075 ), k = clamp( foot / 0.03, 0.0, 1.0 ); gC = ( tg ? mix( tint, vec3( 0.5 ), 0.5 ) * 0.5 : fC * 0.8 ) * mix( 0.25 + 0.95 * smoothstep( 0.0, 0.8, s ), 0.62, k ); fN = normalize( vec3( 0.0, mix( 0.5, 0.25, k ), 1.0 ) ); gR = 0.5; gM = 0.4; }
    else {                                 // a solid door with panels pressed into it
     vec2 u = vec2( abs( fract( ( qc.x - wA.x ) / S.x * pn.x ) - 0.5 ) * S.x / pn.x, qc.y - wA.y ); float a = cov( u.x, -1.0, S.x / pn.x * 0.5 - 0.14, w.x ), pl = a * ( cov( u.y, 0.18, S.y * 0.42, w.y ) + cov( u.y, S.y * 0.50, S.y - 0.16, w.y ) ), e = a * ( cov( u.y, 0.21, S.y * 0.42 - 0.03, w.y ) + cov( u.y, S.y * 0.50 + 0.03, S.y - 0.19, w.y ) ) * cov( u.x, -1.0, S.x / pn.x * 0.5 - 0.17, w.x );
     gC = fC * ( 1.0 - 0.45 * ( pl - e ) ); gR = 0.42; gM = 0.0; float hx = pn.x > 1.5 ? S.x * 0.5 - 0.09 : S.x - 0.10; float kn = 1.0 - smoothstep( 0.022, 0.026 + foot, distance( qc - wA, vec2( hx, 1.02 ) ) ); gC = mix( gC, vec3( 0.75, 0.62, 0.36 ), kn ); gM = kn; }
    vec3 iC = mix( fC, gC, glass ), iE = gE * glass; float iR = mix( 0.42, gR, glass ), iM = mix( 0.0, gM, glass ); vec3 iN = mix( vec3( 0.0, 0.0, 1.0 ), fN, glass ); isL *= glass;
    if ( solid > 0.0 ) { vec3 bk = mix( fC, fC * 0.7, 0.4 ); iC = mix( iC, bk, solid ); iE *= 1.0 - solid; iR = mix( iR, 0.5, solid ); iM *= 1.0 - solid; iN = mix( iN, vec3( 0.0, 0.0, 1.0 ), solid ); isL *= 1.0 - solid; }
    if ( metal > 0.0 ) { iC = mix( iC, vec3( 0.72 ), metal ); iM = mix( iM, 1.0, metal ); iR = mix( iR, 0.25, metal ); iE *= 1.0 - metal; isL *= 1.0 - metal; }
    float a = inW * inQ, b = inW * ( 1.0 - inQ ); iC *= mix( nook, 1.0, isL ); c = c * ( 1.0 - inW ) + rC * b + iC * a; gEm = iE * a; gRo = gRo * ( 1.0 - inW ) + 0.85 * b + iR * a; gMe = iM * a; gN = normalize( gN * ( 1.0 - inW ) + rN * b + iN * a + 1e-5 ); gSunK = ( 1.0 - inW ) * wSun + b * 0.5 + a * sunIn; gGl = isL * a;
   } else gSunK = wSun;
  }
  if ( k4.y > 1.5 ) {                       // a glass rail along the edge of a balcony
   float y0 = k1.y * sz.y, in1 = cov( p.y, y0 + 0.05, y0 + 1.02, w.y ), top = cov( p.y, y0 + 1.02, y0 + 1.07, w.y ); vec3 rc = mix( tint, vec3( 0.4 ), 0.5 ) * 0.42; c = mix( c, rc, in1 * 0.55 ); gEm *= 1.0 - in1 * 0.45; gN = normalize( mix( gN, vec3( 0.0, 0.0, 1.0 ), in1 ) ); gMe = mix( gMe, 1.0, in1 * 0.7 ); gRo = mix( gRo, 0.06, in1 ); gSunK = mix( gSunK, 1.0, in1 * 0.5 ); gGl = mix( gGl, 1.0, in1 );
   c = mix( c, vec3( 0.62 ), top ); gEm *= 1.0 - top; gRo = mix( gRo, 0.35, top ); gMe = mix( gMe, 0.8, top ); gGl *= 1.0 - top;
  }
  diffuseColor.rgb = c;
 }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gRo;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = gMe;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize( normalize( vFT ) * gN.x + normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ) * gN.y + normal * gN.z );')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = gEm;')
      // glass low in a street mirrors the houses opposite, not the sky: how high they stand is told by how much sky is open there
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
 if ( gGl > 0.0 ) { vec3 R = inverseTransformDirection( reflect( - geometry.viewDir, geometry.normal ), viewMatrix ); float az = atan( R.x, R.z ) * 6.0, top = sqrt( max( 1.0 - gOpen, 0.0 ) ) * 1.25 * exp( - max( vFW.y - 3.0, 0.0 ) * 0.045 ) + 0.10 * ( h1( floor( az * 1.7 ), 4.0 ) - 0.35 ), k = smoothstep( top + 0.02, top - 0.02, R.y ) * step( 0.0, R.y );
  vec2 wq = vec2( az * 7.0, R.y * 34.0 ), wi = floor( wq ), wf = fract( wq ); float win = step( 0.25, wf.x ) * step( wf.x, 0.75 ) * step( 0.25, wf.y ) * step( wf.y, 0.8 ) * step( 0.55, h1( wi.x, wi.y + 9.0 ) ); vec3 hs = irradiance * RECIPROCAL_PI * 0.16 + win * min( uRoom.x, 0.30 ) * vec3( 0.30, 0.20, 0.11 ); float made = 1.0;
 #ifdef AROUND
  made -= gAr;      // (the real street, where there is a picture of it: 21_around.js)
 #endif
  radiance = mix( radiance, hs + iblIrradiance * 0.05, k * 0.85 * gGl * made ); }`);
  };
  mat.customProgramCacheKey = () => 'facade';
  // (by day a room is ten times darker than the street: one sees its lamps, and little else)
  NIGHT.hooks.push(t => { const n = t.night; U.uRoom.value.set(n >= 1 ? 0.80 : n > 0 ? 0.60 : 0.13, n >= 1 ? 0.62 : n > 0 ? 0.52 : 0.17, n >= 1 ? 0.66 : n > 0 ? 0.50 : 0.18, n >= 1 ? 0.012 : n > 0 ? 0.26 : 0.55); U.uOpen.value.set(n >= 1 ? 1 : n > 0 ? 0.72 : 0.12, 1, 1, n >= 1 ? 1 : 0); uWin.value.y = n >= 1 ? 2 : n > 0 ? 1 : 0; });

  const mix3 = (a, b, c) => { let h = Math.imul(Math.round(a), 374761393) ^ Math.imul(Math.round(b), 668265263) ^ Math.imul(Math.round(c), 1103515245); h = Math.imul(h ^ h >>> 15, 1274126177); h = Math.imul(h ^ h >>> 13, 1911520717); return (h ^ h >>> 16) >>> 0; };     // a number that belongs to a place
  // ---- a batch of bays, kept in map squares so that what is out of sight costs nothing
  class Walls {
    constructor(cell = 110) { this.skin = 0; this.frame = 0; this.n = 0; this.cap = 0; this.cell = cell; this.sq = new Map(); this.grow(4096); }
    grow(cap) { const to = (T, k, old) => { const a = new T(cap * k); if (old) a.set(old); return a; }; this.pos = to(Float32Array, 12, this.pos); this.nor = to(Int8Array, 16, this.nor); this.fp = to(Float32Array, 8, this.fp); this.bay = to(Uint16Array, 16, this.bay); this.tint = to(Uint8Array, 16, this.tint); this.cap = cap; }
    quad(a, b, y0, y1, kind, tint, skin = this.skin, tag) {      // from a to b seen from outside, y0 to y1. skin: what the wall is made of (WALL.of; 0: as the kind says); this.frame: what color the frames of its windows are (0: as the kind says); tag: a number of one's own (0 to 255) in place of that of the floor
      if (this.n >= this.cap) this.grow(this.cap * 2); const i = this.n++, dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1, nx = dz / L, nz = -dx / L, h = y1 - y0, sd = mix3(a[0] * 10, a[1] * 10, y0 * 10) & 8191 | this.frame << 13, fl = tag === undefined ? mix3((a[0] * nx + a[1] * nz) * 0.5, Math.atan2(nx, nz) * 20, y0 * 10) & 255 : tag;
      const yb = y0 > 0.5 ? y0 - 0.004 : y0, q = [[a[0], yb, a[1], 0, 0], [b[0], yb, b[1], L, 0], [b[0], y1, b[1], L, h], [a[0], y1, a[1], 0, h]], t = [Math.sqrt(clamp(tint.r, 0, 1)) * 255, Math.sqrt(clamp(tint.g, 0, 1)) * 255, Math.sqrt(clamp(tint.b, 0, 1)) * 255];
      for (let k = 0; k < 4; k++) { const j = i * 4 + k; this.pos.set([q[k][0], q[k][1], q[k][2]], j * 3); this.nor.set([nx * 127, 0, nz * 127, 0], j * 4); this.fp.set([q[k][3], q[k][4]], j * 2); this.bay.set([L / 64 * 65535, h / 64 * 65535, sd, kind | skin << 8], j * 4); this.tint.set([t[0], t[1], t[2], fl], j * 4); }
      const key = Math.floor((a[0] + b[0]) / 2 / this.cell) + ',' + Math.floor((a[1] + b[1]) / 2 / this.cell); let s = this.sq.get(key); if (!s) this.sq.set(key, s = []); s.push(i);
    }
    gable(a, b, y0, top, kind, tint) {    // the pointed piece of wall under a pitched roof: a rectangle whose upper corners meet
      const i = this.n; this.quad(a, b, y0, top, kind, tint); for (const k of [2, 3]) { const j = i * 4 + k; this.pos[j * 3] = (a[0] + b[0]) / 2; this.pos[j * 3 + 2] = (a[1] + b[1]) / 2; this.fp[j * 2] = Math.hypot(b[0] - a[0], b[1] - a[1]) / 2; }
    }
    mesh(parent) {
      const n = this.n * 4, A = (arr, k, nrm) => new THREE.BufferAttribute(arr.subarray(0, n * k).slice(), k, nrm), at = { position: A(this.pos, 3), normal: A(this.nor, 4, true), fp: A(this.fp, 2), bay: A(this.bay, 4, true), tint: A(this.tint, 4, true) }; this.pos = this.nor = this.fp = this.bay = this.tint = null; const out = [];
      for (const list of this.sq.values()) {
        const ix = new Uint32Array(list.length * 6), box = new THREE.Box3(), v = new THREE.Vector3(); list.forEach((i, k) => { const o = i * 4; ix.set([o, o + 2, o + 1, o, o + 3, o + 2], k * 6); for (let q = 0; q < 4; q++) box.expandByPoint(v.fromArray(at.position.array, (o + q) * 3)); });
        const g = new THREE.BufferGeometry(); for (const k in at) g.setAttribute(k, at[k]); g.setIndex(new THREE.BufferAttribute(ix, 1)); g.boundingBox = box; g.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
        const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; parent.add(m); out.push(m); if (this.told) list.forEach((i, k) => { const f = this.told.get(i); if (f) f(m, k); });
      }
      return out;
    }
  }
  // one piece of a wall that has been made into a mesh, taken out of it or put back (k: the number it has there)
  function show(m, k, on) { const I = m.geometry.index, o = k * 6, keep = m.kept || (m.kept = new Map()); if (on === !keep.has(k)) return; if (on) { I.array.set(keep.get(k), o); keep.delete(k); } else { keep.set(k, I.array.slice(o, o + 6)); I.array.fill(I.array[o], o, o + 6); } const R = I.updateRange, e = Math.max(o + 6, R.count < 0 ? 0 : R.offset + R.count); R.offset = R.count < 0 ? o : Math.min(o, R.offset); R.count = e - R.offset; I.needsUpdate = true; }      // (more than one may be changed before the next picture)
  // the same piece as a mesh of its own that can be seen through (opacity): it is drawn over what has taken its place, until it has faded. solid: as it was in the wall (for the mirrors of the street, 21_around.js)
  function one(m, k, solid) {
    const g = new THREE.BufferGeometry(), A = m.geometry.attributes, I = (m.kept && m.kept.get(k)) || m.geometry.index.array.slice(k * 6, k * 6 + 6), P = [...new Set(I)]; for (const n in A) { const a = A[n], b = new a.array.constructor(P.length * a.itemSize); P.forEach((v, i) => { for (let c = 0; c < a.itemSize; c++) b[i * a.itemSize + c] = a.array[v * a.itemSize + c]; }); g.setAttribute(n, new THREE.BufferAttribute(b, a.itemSize, a.normalized)); }
    g.setIndex([...I].map(v => P.indexOf(v))); if (solid) { g.computeBoundingSphere(); const o = new THREE.Mesh(g, mat); m.parent.add(o); return o; } const q = mat.clone(); q.onBeforeCompile = mat.onBeforeCompile; q.customProgramCacheKey = mat.customProgramCacheKey; Object.assign(q, { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }); const o = new THREE.Mesh(g, q); o.receiveShadow = true; o.renderOrder = 9; m.parent.add(o); return o;
  }
  return { names, mat, Walls, U, BEHIND, show, one, name: Object.keys(names), half: k => (rows[k][6] - rows[k][4]) / 2 };      // (half: how much of a bay to either side of its middle its window takes up)
})();
