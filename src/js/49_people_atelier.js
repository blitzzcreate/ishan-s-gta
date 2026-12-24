// =====================================================================================
// The tailor's shop. What people in the streets wear, their heads and their hair (the pieces of 49_people_cast.js) takes seconds to make, all together. That is done next door, in a worker, while
// this page builds the towns: it runs the same text as the page does, from 49_human.js to 49_people_cast.js, and sends every piece ready to be laid on the shelves (PDRAW.Shelf.pack), with what was
// painted for it. If there is no worker to be had, or it falls silent, the page makes the pieces itself, as it does with any that are asked for later.
//   ATELIER.want(names)     these will be needed: first come, first served
//   ATELIER.take(name)      a piece that has come (once), or null
//   ATELIER.on, late()      whether the shop is open; whether nothing has been heard from it for too long
//   ATELIER.close()         that was all (49_people_cast.js: work). What is left of the sheet of cloth goes back to the page
// =====================================================================================
const ATELIER = (() => {
  const page = document.currentScript, ROOM = 2352, got = new Map(), asked = new Set(), T = { on: false, want, take(name) { const p = got.get(name) || null; got.delete(name); return p; }, late, close, stock: () => got.size, failed: new Set(), made: 0, first: 0, last: 0 }; let heard = 0, doubt = 0, told = false;
  // From four cores on there are two of them. Every piece has its shop: all sizes of a garment go to the same one, as they share their place on the sheet; each has its own part of that (u3: dealt out so that both have as much cloth to paint and as much to do)
  const N = (navigator.hardwareConcurrency || 2) > 3 ? 2 : 1, shops = [], free = [], DEEP = ROOM / N, whose = (name, n) => { const w = name.split(' '); return Math.min(n - 1, Math.floor(MAN.luck('u3' + w[0] + ' ' + w[2] + (w[0] === 'thing' ? w[3] : '')) * n)); };      // ROOM: so much of the sheet of cloth is the shop's, the strip below is the page's own
  if (!PEOPLE.on || TEST.notailor || typeof Worker === 'undefined' || typeof OffscreenCanvas === 'undefined' || (navigator.hardwareConcurrency || 2) < 2 || !page) return T;
  function want(names) { const L = names.filter(n => !asked.has(n) && !got.has(n)); if (!L.length || !shops.length) return; tell(); for (const n of L) asked.add(n); shops.forEach((s, i) => { const M = L.filter(n => whose(n, N) === i); if (M.length) s.postMessage(M); }); }
  function tell() { if (told || !shops.length) return; let S = null; try { S = SAGA; } catch (e) { return; } told = true; const cast = {}; for (const k in S.CAST) cast[k] = { look: S.CAST[k].look, me: S.CAST[k].me }; for (const s of shops) s.postMessage({ cast }); }      // (who the people of the story are is told further down in the page: as soon as it has been read)
  function close() { if (!T.on) return; T.on = false; for (const s of shops.splice(0)) s.terminate(); const R = PEOPLE.RACK; for (let i = 0; i < N; i++) R.free = R.free.concat(free[i] || [[0, i * DEEP, R.W, DEEP]]); }
  function late() { const t = Date.now(); if (t - heard < 7000) { doubt = 0; return false; } if (!doubt) doubt = t; return t - doubt > 1500; }      // (asked twice, some time apart: while the page itself is busy for long, what has come lies there unread)
  // what the shop does all day
  function work() {
    PDRAW.Shelf.prototype.put = function (at, lists) { return Object.assign(this.pack(at, lists), { shelf: this.id }); }; const R = PEOPLE.RACK, todo = [], stock = [], made = new Set(), bell = new MessageChannel(), room = () => { let a = 0; for (const p of R.known.values()) a += (p.w * p.S + 12) * ((p.y1 - p.y0) * p.S + 12); return a < 0.9 * R.W * DEEP; }; let busy = true;      // (room: when the sheet is nearly full, the rest of it is kept for what somebody asks for: without room a garment is painted ever coarser)
    R.free = [[0, PART * DEEP, R.W, DEEP]];
    bell.port1.onmessage = () => {      // one piece, then a look whether somebody has come in
      const name = todo.shift() || (room() ? stock.shift() : undefined); if (name === undefined) { busy = false; return; } if (made.has(name)) { bell.port2.postMessage(0); return; } made.add(name); R.fresh = []; const p = PEOPLE.piece(name), o = { name, eye: p.eye, sole: p.sole, low: p.low, room: p.room, wide: p.wide, pouch: p.pouch, lots: p.lots, free: R.free }, move = []; PEOPLE.DONE.delete(name);
      for (const l of o.lots) { for (const k in l.at) move.push(l.at[k].buffer); for (const L of l.lists) move.push(L.buffer); }
      o.cloth = R.fresh.map(q => { const c = R.cut(q); move.push(c.px, c.re); return c; }); self.postMessage(o, move); bell.port2.postMessage(0);
    };
    self.onmessage = e => { if (e.data.cast) { SAGA.CAST = e.data.cast; return; } todo.push(...e.data); if (!busy) { busy = true; bell.port2.postMessage(0); } };
    for (let i = 0; i < 260; i++) for (const p of PEOPLE.anyone('stock' + i).parts) if (!stock.includes(p) && whose(p, PARTS) === PART) stock.push(p); bell.port2.postMessage(0);      // (as long as nobody asks for anything: what every street needs sooner or later)
  }
  function open() {
    try {
      const t = page.textContent, a = t.indexOf('const HUMAN = ' + '(() =>'), b = t.indexOf('const ATELIER' + ' = ', a), lib = [...document.scripts].find(s => /three/.test(s.src)); if (a < 0 || b < 0 || !lib) return close();
      const say = f => { const s = String(f); return /^(function|\(|\w+ =>)/.test(s) ? s : 'function ' + s; }, tools = { lerp, clamp, smooth01, pchip, plin, mulberry, hashStr, C };
      const head = `importScripts( ${JSON.stringify(lib.src)} ); self.window = self; if ( ! self.Image ) self.Image = class { };
const NONE = new Proxy( function () { }, { get: ( t, k ) => k === Symbol.toPrimitive ? () => 0 : k === Symbol.iterator ? function* () { } : NONE, set: () => true, apply: () => NONE, construct: () => NONE } );      // (all that has to do with drawing: it is spoken of, but nothing comes of it)
const renderer = new Proxy( { capabilities: { isWebGL2: true, maxVertexTextures: 16, maxTextures: 16, maxTextureSize: 8192, getMaxAnisotropy: () => 1 } }, { get: ( t, k ) => k in t ? t[ k ] : NONE } ), camera = NONE, POST = NONE, TX = NONE, FSQ = NONE, std = NONE, withGU = NONE, carFlat = NONE, _cv = NONE, mtx = NONE, coverMat = NONE, SHADE_ONLY = NONE, texFrom = NONE;
const TEST = {}, MAXANISO = 1, HDR_OK = false, D2R = Math.PI / 180, SKIN_DATA = {}, NOISE_GLSL = ${JSON.stringify(NOISE_GLSL)}, SAGA = { CAST: {} }, DEEP = ${DEEP}, PARTS = ${N}, whose = ${whose};
const mkCanvas = ( w, h ) => { const c = new OffscreenCanvas( w, h ); c.getContext( '2d', { willReadFrequently: true } ); return c; };
${Object.entries(tools).map(([k, f]) => `const ${k} = ${say(f)};`).join('\n')}
const V3 = { ${Object.entries(V3).map(([k, f]) => `${k}: ${say(f)}`).join(',\n')} };
const HUMAN_DATA = "`;
      const u = t.indexOf('const UNPACK = ' + '(() =>'), text = t.slice(u, t.indexOf('\n})();', u) + 6) + '\n' + t.slice(a, b); heard = Date.now(); for (let i = 0; i < N; i++) { const url = URL.createObjectURL(new Blob([`const PART = ${i};\n`, head, HUMAN_DATA, '";\n', text, `\n( ${work} )();`], { type: 'text/javascript' })), shop = new Worker(url); shops.push(shop); URL.revokeObjectURL(url);
      shop.onmessage = e => { heard = Date.now(); const o = e.data; free[i] = o.free; if (!o.lots.length) { T.failed.add(o.name); return; } got.set(o.name, o); T.made++; T.last = performance.now(); if (!T.first) T.first = T.last; }; shop.onerror = e => { if (window.TEST) console.error('tailor: ' + e.message + ' ' + e.lineno); close(); }; }
    } catch (e) { if (window.TEST) console.error(e); close(); }
  }
  T.on = true; heard = Date.now(); PEOPLE.RACK.free = [[0, ROOM, PEOPLE.RACK.W, PEOPLE.RACK.H - ROOM]]; open(); setTimeout(() => { tell(); heard = Date.now(); }, 0); return T;      // (it opens its doors only when the page has been read to its end)
})();
