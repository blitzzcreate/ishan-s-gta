// =====================================================================================
// HUD: street name, speed limit, speedometer, minimap, hints; input; sound
// =====================================================================================
const miniG = $('mini').getContext('2d');
function drawMini() {              // up is ahead of the car; for somebody on foot, the way the camera looks (whatever is drawn on it goes by P.h, so that is lent to it)
  if (!AFOOT) { miniMap(1.2, 0); return; } const h = P.h; P.h = FOOT.view.a; try { miniMap(HALL.inIt ? 3 : 1.7, h - P.h); } finally { P.h = h; }
}
function miniMap(k, turned) {      // turned: how far round from that they are facing
  const g = miniG, W = 368, cy = W * 0.6;
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#dde2d3'; g.fillRect(0, 0, W, W);
  g.translate(W / 2, cy); g.rotate(-P.h); g.scale(k, k); g.translate(-MAPIMG.X(P.x), -MAPIMG.Y(P.z)); g.drawImage(MAPIMG.c, 0, 0); ROADMAP.mini(g); HALL.map(g); NAV.mini(g);
  g.fillStyle = '#3d4753'; for (const c of TRAF.cars) { g.beginPath(); g.arc(MAPIMG.X(c.x), MAPIMG.Y(c.z), 3.4, 0, 6.283); g.fill(); }
  g.setTransform(1, 0, 0, 1, 0, 0); ROADMAP.pins(g, W, cy, k); NAV.miniPin(g, W, cy, k); HUNT.mini(g, W, cy, k); CHASE.mini(g, W, cy, k); MISSION.mini(g, W, cy, k); CITY.mini(g, W, cy, k); INSIDE.mini(g, W, cy, k); DWELL.mini(g, W, cy, k); FOOT.mini(g, W, cy, k); HALL.names(g, W, cy, k); g.save(); g.translate(W / 2, cy); g.rotate(turned); g.translate(-W / 2, -cy); g.fillStyle = '#ff3d95'; g.strokeStyle = '#fff'; g.lineWidth = 3; g.beginPath(); g.moveTo(W / 2, cy - 17); g.lineTo(W / 2 + 11, cy + 12); g.lineTo(W / 2, cy + 6); g.lineTo(W / 2 - 11, cy + 12); g.closePath(); g.stroke(); g.fill(); g.restore();
  const nx = W / 2 - Math.sin(P.h) * 160, ny = W / 2 - Math.cos(P.h) * 160; g.fillStyle = 'rgba(14,18,24,.8)'; g.beginPath(); g.arc(nx, ny, 15, 0, 6.283); g.fill(); g.fillStyle = '#fff'; g.font = 'bold 19px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('N', nx, ny + 1);
  // a small badge at the rim: clicking the little map opens the full one
  const ex = W / 2 + 113, ey = W / 2 + 113;
  if (Math.hypot(nx - ex, ny - ey) > 42) { g.fillStyle = 'rgba(14,18,24,.8)'; g.beginPath(); g.arc(ex, ey, 15, 0, 6.283); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2.4; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(ex - 6, ey + 6); g.lineTo(ex + 6, ey - 6); g.moveTo(ex + 0.5, ey - 6); g.lineTo(ex + 6, ey - 6); g.lineTo(ex + 6, ey - 0.5); g.moveTo(ex - 0.5, ey + 6); g.lineTo(ex - 6, ey + 6); g.lineTo(ex - 6, ey + 0.5); g.stroke(); }
}
// speedometer: 240 degrees of dial, 0-120 mph in town and on the circuit
function speedoDial(max) {
  const sv = $('speedo'), k = 240 / max; let h = '<circle cx="100" cy="100" r="96" fill="rgba(14,18,24,.78)" stroke="rgba(255,255,255,.5)" stroke-width="2"/>';
  for (let m = 0; m <= max; m += max / 16) { const a = (-120 + m * k) * D2R, big = Math.round(m / (max / 16)) % 2 === 0, r0 = big ? 74 : 80, x0 = 100 + Math.sin(a) * r0, y0 = 100 - Math.cos(a) * r0, x1 = 100 + Math.sin(a) * 88, y1 = 100 - Math.cos(a) * 88; h += `<line x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${x1.toFixed(1)}" y2="${y1.toFixed(1)}" stroke="#fff" stroke-width="${big ? 2.4 : 1.2}" opacity="${big ? 1 : .6}"/>`; if (Math.round(m / (max / 16)) % 4 === 0) h += `<text x="${(100 + Math.sin(a) * 60).toFixed(1)}" y="${(100 - Math.cos(a) * 60 + 5).toFixed(1)}" fill="#fff" font-size="14" font-weight="600" text-anchor="middle" font-family="system-ui,sans-serif">${Math.round(m)}</text>`; }
  h += '<g id="needle"><line x1="100" y1="112" x2="100" y2="24" stroke="#ff5fa8" stroke-width="3.4" stroke-linecap="round"/></g><circle cx="100" cy="100" r="7" fill="#ff5fa8"/>';
  h += '<text id="mph" x="100" y="150" fill="#fff" font-size="30" font-weight="700" text-anchor="middle" font-family="system-ui,sans-serif">0</text><text x="100" y="168" fill="#fff" opacity=".7" font-size="11" text-anchor="middle" font-family="system-ui,sans-serif">mph</text><text id="gear" x="100" y="84" fill="#fff" opacity=".85" font-size="15" font-weight="700" text-anchor="middle" font-family="system-ui,sans-serif">P</text>';
  sv.innerHTML = h;
  HUD.max = max; HUD.needle = document.getElementById('needle'); HUD.mph = document.getElementById('mph'); HUD.gear = document.getElementById('gear'); HUD.last.m = HUD.last.g = null;
}
const HUD = { blade: $('blade'), limit: $('limit'), limB: $('limit').querySelector('b'), note: $('note'), toast: $('toast'), needle: null, mph: null, gear: null, max: 80, toastT: 0, lookT: 0, road: null, last: {} };
speedoDial(120);
TOWN_HOOKS.push(() => { HUD.lookT = 0; });   // another town: look up the street under the car straight away
function toast(msg, colr = '#c62828', secs = 2.4) { HUD.toast.textContent = msg; HUD.toast.style.background = colr; HUD.toast.style.opacity = 1; HUD.toastT = secs; }
// The gearbox: six gears and reverse, as an automatic drives them. In a gear the engine turns at a speed set by the car's (rpm in proportion to road speed, never
// below idle); it shifts up as the revs rise (late with the throttle hard down, early when cruising) and down as they fall (sooner when braking, and at once
// when the throttle goes down hard with the revs low: a kickdown). A shift up cuts the drive for a moment while the revs fall to the next gear; a shift down
// is made with a blip that brings them up. GB.rpm: the revs now; GB.cut: the drive is cut (0..1); GB.ev: what has just happened ('up', 'down', '').
const GB = { g: 1, rpm: 900, t: 0, cut: 0, ev: '', blip: 0, thr: 0, n: 0, dn: 0 };
const GEAR_K = [0, 0.29, 0.44, 0.59, 0.73, 0.86, 1.0];   // the speed each gear runs out of revs at, as a share of the car's top speed (the top gear tops out at the top speed)
function gearbox(dt) {
  const E = ENGINES[hero && hero.tune.engine || 'v6'], T = (MODE === 'race' ? 52 : (hero && hero.tune.top || 27)) * 1.02, sp = Math.abs(P.v);
  const thr = keys.up && P.v >= -0.3 ? 1 : 0, brake = keys.down && P.v > 0.3 ? 1 : 0; GB.thr += (thr - GB.thr) * Math.min(1, dt * 4); GB.t += dt; GB.ev = '';
  const at = g => Math.max(E.idle, E.red * sp / (T * GEAR_K[g]));   // the revs in gear g at this speed
  if (P.v < -0.2) GB.g = 1;
  else if (GB.t > (brake ? 0.22 : 0.45)) {   // (braking hard it drops through the gears quickly, as the speed falls)
    const r = at(GB.g), up = E.red * (0.5 + 0.42 * GB.thr), down = E.red * (brake ? 0.42 : 0.3);
    if (GB.g < 6 && r > up) { GB.g++; GB.t = 0; GB.cut = 1; GB.ev = 'up'; GB.n++; }
    else if (GB.g > 1 && (r < down || (thr && GB.thr > 0.8 && r < E.red * 0.4 && at(GB.g - 1) < E.red * 0.85))) { GB.g--; GB.t = 0; GB.blip = 1; GB.ev = 'down'; GB.n++; GB.dn++; }
  }
  if (sp < 0.4 && !thr) GB.g = 1;
  const want = Math.min(E.red * 1.01, at(GB.g)) + (thr && sp < 4 ? (E.red * 0.35 - E.idle) * Math.max(0, 1 - sp / 4) : 0);   // (pulling away the clutch slips: the revs rise ahead of the car)
  GB.cut = Math.max(0, GB.cut - dt / 0.16); GB.blip = Math.max(0, GB.blip - dt / 0.22);
  GB.rpm += (want + GB.blip * E.red * 0.12 - GB.rpm) * Math.min(1, dt * (GB.cut > 0 ? 14 : 9));
  return GB;
}
function drawCluster(g, m, gear, rev, max) {      // the instruments behind the wheel: the speed between two arcs, how fast it is on the left and how hard the engine turns on the right (rev: 0 to 20), and the gear
  const W = 512, H = 192, cx = 256, cy = 100, text = (s, x, y, size, color, w = 700) => { g.font = w + ' ' + size + 'px Overpass,system-ui,sans-serif'; g.fillStyle = color; g.fillText(s, x, y); }; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#030508'; g.fillRect(0, 0, W, H); const q = g.createRadialGradient(cx, cy + 10, 20, cx, cy + 10, 240); q.addColorStop(0, 'rgba(255,61,149,.16)'); q.addColorStop(1, 'rgba(255,61,149,0)'); g.fillStyle = q; g.fillRect(0, 0, W, H);
  const arc = (side, k, lit) => { for (let i = 0; i < 20; i++) { const a = (side < 0 ? Math.PI - 0.98 : 0.98) + side * -1 * (i + 0.5) / 20 * 1.96, r0 = 108, r1 = i % 5 === 4 ? 130 : 125, c = Math.cos(a), s = Math.sin(a), y = 0.72; g.strokeStyle = i < k ? lit(i) : 'rgba(255,255,255,.13)'; g.lineWidth = 6; g.beginPath(); g.moveTo(cx + c * r0, cy + s * r0 * y); g.lineTo(cx + c * r1, cy + s * r1 * y); g.stroke(); } };
  arc(-1, clamp(m / max, 0, 1) * 20, () => '#ff5fa8'); arc(1, rev, i => i > 16 ? '#ff3b30' : i > 13 ? '#ffb020' : '#7fd4ff');
  text(String(m), cx, cy - 6, 96, '#ffffff', 800); text('MPH', cx, cy + 56, 19, '#8fa0b3');
  text(gear, 424, cy - 8, 58, gear === 'R' ? '#ff6b5e' : '#ffffff', 800); text('GEAR', 424, cy + 36, 17, '#7d8b9a');
  g.lineWidth = 3.5; g.lineCap = 'round'; const on = NIGHT.level > 0, c = on ? '#37d67a' : 'rgba(255,255,255,.12)'; g.strokeStyle = c; g.beginPath(); g.arc(94, cy - 22, 13, -Math.PI / 2, Math.PI / 2); g.closePath(); g.stroke(); for (let i = -1; i < 2; i++) { g.beginPath(); g.moveTo(83, cy - 22 + i * 9); g.lineTo(66, cy - 18 + i * 9); g.stroke(); }      // the headlamps are on
  g.strokeStyle = keys.hand ? '#ff3b30' : 'rgba(255,255,255,.12)'; g.beginPath(); g.arc(86, cy + 28, 15, 0, 6.2832); g.stroke(); text('P', 86, cy + 29.5, 20, g.strokeStyle, 800); g.lineCap = 'butt';      // the handbrake is on
}
function updateDash(dt) {       // speedometer, gear, the dash inside the car, and fading messages: the same in town and on the circuit
  const mph = Math.hypot(P.v, P.kl) * 2.237, h = HUD;
  { const want = RULES === STREET && hero.tune.top * 2.237 > 121 ? 160 : 120; if (h.max !== want) speedoDial(want); }   // (in town, a dial that reaches the car's top speed)
  h.needle.setAttribute('transform', `rotate(${(-120 + Math.min(h.max, mph) * 240 / h.max).toFixed(1)} 100 100)`);
  const m = Math.round(mph); if (m !== h.last.m) { h.mph.textContent = m; h.last.m = m; }
  gearbox(dt); const gear = P.v < -0.2 ? 'R' : (Math.abs(P.v) < 0.05 && !keys.up) ? 'P' : String(GB.g); if (gear !== h.last.g) { h.gear.textContent = gear; h.last.g = gear; }
  if (h.toastT > 0) { h.toastT -= dt; if (h.toastT <= 0) h.toast.style.opacity = 0; }
  if (camMode === 1) { const rev = Math.round(clamp(GB.rpm / (ENGINES[hero.tune.engine] || ENGINES.v6).red, 0, 1) * 20), now = [m, gear, rev, keys.hand, NIGHT.level > 0, h.max].join(); if (now !== h.last.cm || HUD_CLUSTER < 0) { h.last.cm = now; HUD_CLUSTER = m; drawCluster(hero.cgx, m, gear, rev, h.max); hero.clusterTex.needsUpdate = true; } }
  return mph;
}
function streetBy(x, z) {          // the street somebody on the sidewalk is walking along: the nearest that has a name
  for (const r of [0, 4, 8, 12, 17]) for (let a = 0; a < (r ? 8 : 1); a++) { const q = roadAtPoint(x + Math.sin(a * 0.785) * r, z + Math.cos(a * 0.785) * r); if (q && q.r.name) return q.r.name; } return '';
}
function updateHUD(dt, t) {
  const mph = updateDash(dt), h = HUD;
  h.lookT -= dt;
  if (h.lookT <= 0) {
    h.lookT = AFOOT ? 0.5 : 0.2; const ra = roadAtPoint(P.x, P.z); h.road = ra; const by = AFOOT ? (PLATFORM.name && PLATFORM.name()) || streetBy(P.x, P.z) : '';
    const name = by ? by : ra ? (ra.r.name || (ra.r.svc === 'parking_aisle' ? 'Parking lot' : ra.r.svc === 'alley' ? 'Alley' : ra.r.hw === 'service' ? 'Driveway' : 'Unnamed road')) : (onRoad(P.x, P.z) ? 'Parking' : '—');
    if (name !== h.last.name) { h.blade.textContent = name; h.last.name = name; }
    const lim = ra && ra.r.ms ? Math.round(ra.r.ms / 5) * 5 : 0; if (lim !== h.last.lim) { h.limit.className = lim ? '' : 'none'; if (lim) h.limB.textContent = lim; h.last.lim = lim; }
    h.limit.classList.toggle('over', !!lim && mph > lim + 4);
    // hints: next stop line or signal in my lane, wrong-way warning
    let msg = ''; const hd = P.h / D2R; if (AFOOT) { if (h.last.msg) { h.note.style.opacity = 0; h.last.msg = ''; } return; }      // (none of that is for somebody walking)
    for (const s of STOPS) {
      const sf = fwd(s.h), sr = rightOf(s.h), dx = s.x - P.x, dz = s.z - P.z, ahead = dx * sf[0] + dz * sf[1], lat = -(dx * sr[0] + dz * sr[1]);
      if (ahead > -2 && ahead < 45 && lat > s.lat0 - 1 && lat < s.lat1 + 1 && angDiff(hd, s.h) < 50) { msg = s.sig >= 0 ? `Signal ahead: ${({ G: 'green', Y: 'yellow', R: 'red' })[sigState(s.sig, s.grp, t)]}` : `Stop sign in ${Math.max(0, Math.round((ahead - 2.2) * 3.281 / 5) * 5)} ft`; break; }
    }
    if (ra && ra.r.oneway && Math.abs(P.v) > 2 && angDiff(hd + (P.v < 0 ? 180 : 0), ra.h) > 125) { msg = ra.r.link ? 'Wrong way — this side is for traffic coming toward you' : 'Wrong way — this street is one-way'; }
    if (msg !== h.last.msg) { h.note.textContent = msg; h.note.style.opacity = msg ? 1 : 0; h.last.msg = msg; }
  }
  if (AFOOT) return;   // (nobody on foot runs a red light)
  // stop-sign and red-light checks
  const hd = P.h / D2R, fx = P.x + Math.sin(P.h) * 2.2, fz = P.z + Math.cos(P.h) * 2.2;
  for (const s of STOPS) {
    const sf = fwd(s.h), sr = rightOf(s.h), ax = (fx - s.x) * sf[0] + (fz - s.z) * sf[1], lat = (fx - s.x) * sr[0] + (fz - s.z) * sr[1];
    if (Math.abs(ax) > 40) { s.stopped = false; s.done = false; continue; }
    if (lat < s.lat0 - 0.8 || lat > s.lat1 + 0.8 || angDiff(hd, s.h) > 60) continue;
    if (ax < 0 && ax > -14 && Math.abs(P.v) < 0.5) s.stopped = true;
    if (ax >= 0 && ax < 3 && !s.done && P.v > 0.5) { s.done = true; if (s.sig >= 0) { if (sigState(s.sig, s.grp, t) === 'R') { if (CITY.on()) CITY.ranRed(); else toast('You ran a red light'); } } else if (!s.stopped && !CITY.on()) toast('Rolled through a stop sign', '#b26a00'); }   // (on the Eastside nobody is told how to drive: but a patrol car that sees a red light run comes after the car)
  }
}
onEdge = () => { if (HUD.toastT <= 0) toast('That’s the edge of the map you exported', '#39424e', 2.6); };
onPed = () => { if (HUD.toastT <= 0) toast('Yield to people crossing', '#b26a00', 2.0); };

// ----------------------------------------------------------------------------- sound
// Sound is on by default. Browsers only let audio begin after a click or key press, so it
// starts with the first one (choosing a restaurant counts) and every start is wrapped in try/catch.
const AUD = { ctx: null, on: false, want: true };
function audioStart() {
  try {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false; const ctx = AUD.ctx || new AC(); AUD.ctx = ctx;
    if (ctx.state === 'suspended') { const p = ctx.resume(); if (p && p.catch) p.catch(() => { }); }
    if (!AUD.master) {
      const master = ctx.createGain(); master.gain.value = 0; master.connect(ctx.destination); AUD.master = master;
      const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 500; lp.Q.value = 1.2; const eg = ctx.createGain(); eg.gain.value = 0.05; eg.connect(master);   // (lp reaches eg through the grit, below)
      const o1 = ctx.createOscillator(); o1.type = 'sawtooth'; const o2 = ctx.createOscillator(); o2.type = 'square'; const g2 = ctx.createGain(); g2.gain.value = 0.5; o1.connect(lp); o2.connect(g2); g2.connect(lp); o1.start(); o2.start();
      const nb = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate), nd = nb.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;
      const ns = ctx.createBufferSource(); ns.buffer = nb; ns.loop = true; const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 900; bp.Q.value = 0.5; const ng = ctx.createGain(); ng.gain.value = 0; ns.connect(bp); bp.connect(ng); ng.connect(master); ns.start();
      const ss = ctx.createBufferSource(); ss.buffer = nb; ss.loop = true; const sf = ctx.createBiquadFilter(); sf.type = 'bandpass'; sf.frequency.value = 1250; sf.Q.value = 5; const sg = ctx.createGain(); sg.gain.value = 0; ss.connect(sf); sf.connect(sg); sg.connect(master); ss.start(0, 0.7);   // tires sliding sideways: heard while a crash has the car going other than the way it points
      o2.type = 'sine';
      // the engine's other voices: a turbo's whistle, the rasp of the exhaust (a sawtooth at the firing rate through a narrow band), and the roar of the intake
      const tw = ctx.createOscillator(), tg = ctx.createGain(); tw.type = 'sine'; tw.frequency.value = 3000; tg.gain.value = 0; tw.connect(tg); tg.connect(master); tw.start();
      // the growl: a sawtooth at the firing rate through a low, resonant lowpass (the boom of the exhaust pipes)
      const ro = ctx.createOscillator(), rb = ctx.createBiquadFilter(), rg = ctx.createGain(); ro.type = 'sawtooth'; rb.type = 'lowpass'; rb.Q.value = 6; rb.frequency.value = 400; rg.gain.value = 0; ro.connect(rb); rb.connect(rg); ro.start();
      // the rumble: low noise let through in pulses, one for each cylinder that fires (the engine's own waveform beats it, unevenly for a V8)
      const us = ctx.createBufferSource(); us.buffer = nb; us.loop = true; const ul = ctx.createBiquadFilter(), ug = ctx.createGain(), um = ctx.createGain(); ul.type = 'lowpass'; ul.frequency.value = 180; ul.Q.value = 0.9; ug.gain.value = 0; um.gain.value = 0;
      us.connect(ul); ul.connect(ug); o1.connect(um); um.connect(ug.gain); us.start(0, 0.4);
      // grit: the exhaust is driven a little into distortion, which is what turns a hum into a growl
      const sh = ctx.createWaveShaper(), cv = new Float32Array(1024); for (let i = 0; i < 1024; i++) { const x = i / 511.5 - 1; cv[i] = Math.tanh(2.6 * x) / Math.tanh(2.6); } sh.curve = cv; sh.oversample = '2x';
      lp.connect(sh); rg.connect(sh); ug.connect(sh); sh.connect(eg);
      const is = ctx.createBufferSource(); is.buffer = nb; is.loop = true; const ib = ctx.createBiquadFilter(), ig = ctx.createGain(); ib.type = 'lowpass'; ib.frequency.value = 300; ig.gain.value = 0; is.connect(ib); ib.connect(ig); ig.connect(master); is.start(0, 1.3);
      Object.assign(AUD, { lp, eg, o1, o2, g2, ng, nb, sg, sf, tw, tg, ro, rb, rg, ug, um, ul, ib, ig, waves: {}, eng: '', thr0: 0, spool: 0, rpm0: 0, t0: 0 });
    }
    AUD.master.gain.setTargetAtTime(0.55, ctx.currentTime, 0.08); AUD.on = true; return true;
  } catch (e) { return false; }
}
function audioStop() { try { if (AUD.master) AUD.master.gain.setTargetAtTime(0, AUD.ctx.currentTime, 0.05); } catch (e) { } AUD.on = false; }
function audioKick() {          // called from clicks and key presses: start the sound if it is wanted and not yet running
  if (!AUD.want) return;
  if (!AUD.on) audioStart(); else if (AUD.ctx && AUD.ctx.state === 'suspended') { try { const p = AUD.ctx.resume(); if (p && p.catch) p.catch(() => { }); } catch (e) { } }
}
function chime(notes) {
  if (!AUD.on) return;
  try { const ctx = AUD.ctx; notes.forEach((f, i) => { const o = ctx.createOscillator(), g = ctx.createGain(), t0 = ctx.currentTime + i * 0.15; o.type = 'sine'; o.frequency.value = f; g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.3, t0 + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.5); o.connect(g); g.connect(AUD.master); o.start(t0); o.stop(t0 + 0.55); }); } catch (e) { }
}
// The engine. Not a recording: each engine is drawn from what it is, one full turn of its cycle (two turns of the crank) with a pulse of exhaust for each
// cylinder that fires in it. A V4 is four pulses a cycle, a V10 ten; a V8 with a cross-plane crank fires unevenly along each bank, which is its burble.
// The pulse train is turned into a waveform the oscillator plays at the engine's cycle rate (rpm / 120), so pitch and character follow the engine.
function engineWave(k) {
  if (AUD.waves[k]) return AUD.waves[k]; const E = ENGINES[k], M = 512, sig = new Float32Array(M), rnd = mulberry(E.cyl * 31 + 7), H = 72;
  const uneven = E.cross ? 0.16 : E.cyl === 4 ? 0.05 : 0.025;
  for (let c = 0; c < E.cyl; c++) {
    const at = (c + (E.cross ? [0, 0.6, -0.4, 0.9, -0.7, 0.3, -0.9, 0.5][c] * uneven : (rnd() - 0.5) * uneven)) / E.cyl, amp = 1 + (rnd() - 0.5) * (E.cross ? 0.5 : 0.18), w = 0.32 / E.cyl;   // where in the cycle it fires, how hard, how long the pulse
    for (let i = 0; i < M; i++) { let d = i / M - at; d -= Math.floor(d); if (d < w) sig[i] += amp * Math.sin(Math.PI * d / w) * Math.exp(-3 * d / w); }
  }
  let mean = 0; for (const v of sig) mean += v / M; const re = new Float32Array(H), im = new Float32Array(H);
  for (let h = 1; h < H; h++) { let a = 0, b = 0; for (let i = 0; i < M; i++) { const ph = 2 * Math.PI * h * i / M, v = sig[i] - mean; a += v * Math.cos(ph); b += v * Math.sin(ph); } const roll = 1 / (1 + Math.pow(h / (E.cyl * 3), 2)); re[h] = a / M * roll; im[h] = b / M * roll; }
  return AUD.waves[k] = AUD.ctx.createPeriodicWave(re, im);
}
// What each engine sounds like (each after a well-known car of its kind). All of them are exhaust first: a low rumble that pulses with every cylinder that fires,
// a resonant growl from the pipes, a sub-bass under it, and the whole driven a little into distortion. Nothing whistles or whines.
//  V4, a hot hatch's turbo four: a gruff, busy thrum, and a "pssh" from the turbo when the throttle is let go
//  V6, a sports saloon's straight six: smooth and hard-edged, a rising snarl
//  V8, a big saloon's unblown V8: the deepest of them, an uneven burble at idle and a thundering roar flat out, bubbling on the overrun
//  V10, a mid-engined supercar's V10: tighter and higher, a ripping roar near nine thousand, crackling when the throttle comes off
// sub: where the sub-bass sits (times the cycle rate); body: how loud; bright: how open the tone is; vol; bov: the turbo's blow-off; growl: the pipes' boom, its filter from g0 to g1 Hz as the revs rise; rumble: the
// pulsing low noise, from u0 to u1 Hz; roar: the intake, flat out; pops: crackles on the overrun, and how deep (pf)
const ENG_SOUND = {
  v4: { sub: 1, body: 0.3, bright: 1.0, vol: 0.95, turbo: 0, bov: 1, growl: 0.6, g0: 280, g1: 850, rumble: 0.55, u0: 150, u1: 420, roar: 0.35, pops: 0.15, pf: 480 },
  v6: { sub: 1.5, body: 0.3, bright: 1.05, vol: 1, turbo: 0, bov: 0.35, growl: 0.75, g0: 320, g1: 1050, rumble: 0.6, u0: 160, u1: 460, roar: 0.45, pops: 0.3, pf: 560 },
  v8: { sub: 2, body: 0.5, bright: 0.75, vol: 1.15, turbo: 0, bov: 0, growl: 1, g0: 190, g1: 650, rumble: 1, u0: 105, u1: 310, roar: 0.85, pops: 0.6, pf: 250 },
  v10: { sub: 1, body: 0.4, bright: 1.15, vol: 1.05, turbo: 0, bov: 0, growl: 0.85, g0: 380, g1: 1300, rumble: 0.9, u0: 140, u1: 420, roar: 0.6, pops: 1, pf: 620 }
};
function popsAndHiss(k, heat) {   // the throttle let go from high up: a turbo's blow-off, and pops from the exhaust (heat: 0..1, how high it was)
  const S = ENG_SOUND[k]; if (!AUD.on || !S) return;
  try {
    const ctx = AUD.ctx, t = ctx.currentTime, out = AUD.master, burst = (at, type, f, q, g0, dur) => { const s = ctx.createBufferSource(), fl = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = AUD.nb; fl.type = type; fl.frequency.value = f; fl.Q.value = q; g.gain.setValueAtTime(0.0001, t + at); g.gain.exponentialRampToValueAtTime(g0, t + at + 0.004); g.gain.exponentialRampToValueAtTime(0.0005, t + at + dur); s.connect(fl); fl.connect(g); g.connect(out); s.start(t + at, Math.random() * 1.5); s.stop(t + at + dur + 0.02); };
    if (S.bov && AUD.spool > 0.35) { burst(0.02, 'highpass', 1700, 0.7, 0.16 * S.bov * AUD.spool, 0.42); burst(0.02, 'bandpass', 3200, 1.5, 0.06 * S.bov * AUD.spool, 0.25); }   // pssh
    if (S.pops && heat > 0.5) { const n = Math.round(S.pops * (3 + Math.random() * 5) * heat); let at = 0.08; for (let i = 0; i < n; i++) { at += 0.04 + Math.random() * 0.14; burst(at, 'bandpass', S.pf * (0.7 + Math.random() * 0.8), 1.1, (0.12 + Math.random() * 0.2) * S.pops, 0.03 + Math.random() * 0.05); } }
  } catch (e) { }
}
function engineRev(k) {          // a short blip of the throttle: heard in the garage when an engine is picked
  if (!AUD.on || !ENGINES[k]) return;
  try {
    const ctx = AUD.ctx, t = ctx.currentTime, E = ENGINES[k], S = ENG_SOUND[k], o = ctx.createOscillator(), lp = ctx.createBiquadFilter(), g = ctx.createGain(), cyc = r => r / 120;
    o.setPeriodicWave(engineWave(k)); lp.type = 'lowpass'; lp.Q.value = 1.1; o.connect(lp); lp.connect(g); g.connect(AUD.master);
    const top = E.idle + 0.72 * (E.red - E.idle);
    o.frequency.setValueAtTime(cyc(E.idle), t); o.frequency.linearRampToValueAtTime(cyc(top), t + 0.35); o.frequency.setTargetAtTime(cyc(E.idle), t + 0.45, 0.28);
    lp.frequency.setValueAtTime(220 * S.bright, t); lp.frequency.linearRampToValueAtTime(900 * S.bright, t + 0.35); lp.frequency.setTargetAtTime(220 * S.bright, t + 0.45, 0.3);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.16 * S.vol, t + 0.05); g.gain.setTargetAtTime(0.1 * S.vol, t + 0.4, 0.2); g.gain.setTargetAtTime(0.0001, t + 1.3, 0.15);
    o.start(t); o.stop(t + 2);
    { const r = ctx.createOscillator(), rb = ctx.createBiquadFilter(), rg = ctx.createGain(), b = ctx.createOscillator(), bg = ctx.createGain(); r.type = 'sawtooth'; rb.type = 'lowpass'; rb.Q.value = 6; b.type = 'sine';   // the growl of the pipes and the sub-bass, climbing with it
      r.connect(rb); rb.connect(rg); rg.connect(AUD.master); b.connect(bg); bg.connect(AUD.master); const F = rr => rr / 120 * E.cyl / 2;
      for (const [o, k] of [[r, 1], [b, S.sub * 2 / E.cyl]]) { o.frequency.setValueAtTime(F(E.idle) * k, t); o.frequency.linearRampToValueAtTime(F(top) * k, t + 0.35); o.frequency.setTargetAtTime(F(E.idle) * k, t + 0.45, 0.28); }
      rb.frequency.setValueAtTime(S.g0, t); rb.frequency.linearRampToValueAtTime(S.g1, t + 0.35); rb.frequency.setTargetAtTime(S.g0, t + 0.45, 0.3);
      rg.gain.setValueAtTime(0.0001, t); rg.gain.exponentialRampToValueAtTime(0.07 * S.growl, t + 0.06); rg.gain.setTargetAtTime(0.03 * S.growl, t + 0.45, 0.2); rg.gain.setTargetAtTime(0.0001, t + 1.3, 0.15);
      bg.gain.setValueAtTime(0.0001, t); bg.gain.exponentialRampToValueAtTime(0.09 * S.body, t + 0.06); bg.gain.setTargetAtTime(0.0001, t + 1.3, 0.15);
      r.start(t); r.stop(t + 2); b.start(t); b.stop(t + 2); }
    setTimeout(() => { if (MODE !== 'garage') return; AUD.spool = S.turbo ? 0.8 : 0; popsAndHiss(k, 0.9); AUD.spool = 0; }, 420);   // and as the throttle is let go: the pssh, or the crackle
  } catch (e) { }
}
function audioUpdate() {
  if (!AUD.on) return;
  if ((MODE !== 'drive' && MODE !== 'race') || AFOOT || LRT.on()) { const n0 = AUD.ctx.currentTime; AUD.eg.gain.setTargetAtTime(0, n0, 0.12); AUD.ng.gain.setTargetAtTime(0, n0, 0.12); AUD.sg.gain.setTargetAtTime(0, n0, 0.05); AUD.tg.gain.setTargetAtTime(0, n0, 0.05); AUD.rg.gain.setTargetAtTime(0, n0, 0.08); AUD.ug.gain.setTargetAtTime(0, n0, 0.08); AUD.um.gain.setTargetAtTime(0, n0, 0.08); AUD.ig.gain.setTargetAtTime(0, n0, 0.08); AUD.thr0 = 0; return; }   // the engine is only heard while driving
  const sp = Math.abs(P.v), now = AUD.ctx.currentTime, thr = (keys.up && P.v >= -0.3) || (keys.down && P.v <= 0.3) ? 1 : 0;
  const ek = hero && hero.tune.engine || 'v6', E = ENGINES[ek], S = ENG_SOUND[ek];
  if (AUD.eng !== ek) { AUD.eng = ek; try { AUD.o1.setPeriodicWave(engineWave(ek)); AUD.g2.gain.setTargetAtTime(S.body, now, 0.1); } catch (e) { } }   // the engine of the car being driven
  const r = GB.rpm, rpm = clamp((r - E.idle) / (E.red - E.idle), 0, 1), f = r / 120, fire = f * E.cyl / 2, cut = 1 - 0.6 * GB.cut;   // its revs (from the gearbox), its cycle and firing rates; cut: a shift up, the drive gone for a moment
  AUD.o1.frequency.setTargetAtTime(f, now, 0.04); AUD.o2.frequency.setTargetAtTime(f * S.sub, now, 0.04);   // (the sub-bass: sub x the cycle rate, put where it adds to the firing note and does not cancel it)
  AUD.lp.frequency.setTargetAtTime((160 + rpm * 620 + thr * 280) * S.bright, now, 0.06); AUD.eg.gain.setTargetAtTime((0.04 + thr * 0.05 + rpm * 0.025) * S.vol * cut, now, 0.04);
  { const hi = clamp((rpm - 0.3) / 0.7, 0, 1);
    AUD.spool += ((S.bov && thr ? clamp(rpm * 1.3 - 0.25, 0, 1) : 0) - AUD.spool) * 0.08;   // a turbo winds up while the throttle is down (heard only as the blow-off when it is let go)
    if (AUD.thr0 && !thr && sp > 3) popsAndHiss(ek, AUD.rpm0); AUD.thr0 = thr; AUD.rpm0 = rpm;   // the throttle let go
    if (GB.dn !== AUD.dn) { AUD.dn = GB.dn; if (S.pops > 0.5 && !thr) { const sv = AUD.spool; AUD.spool = 0; popsAndHiss(ek, 0.7); AUD.spool = sv; } }   // a shift down, with the blip: a V8 or a V10 burbles
    AUD.tg.gain.setTargetAtTime(0, now, 0.05);
    AUD.ro.frequency.setTargetAtTime(fire, now, 0.04); AUD.rb.frequency.setTargetAtTime(S.g0 + (S.g1 - S.g0) * rpm, now, 0.06); AUD.rg.gain.setTargetAtTime(0.05 * S.growl * (0.35 + 0.65 * thr) * cut, now, 0.04);
    const ub = 0.035 * S.rumble * (0.45 + 0.55 * thr) * (0.7 + 0.3 * rpm) * cut; AUD.ul.frequency.setTargetAtTime(S.u0 + (S.u1 - S.u0) * rpm, now, 0.06); AUD.ug.gain.setTargetAtTime(ub, now, 0.04); AUD.um.gain.setTargetAtTime(ub, now, 0.04);
    AUD.ib.frequency.setTargetAtTime(180 + 450 * hi, now, 0.1); AUD.ig.gain.setTargetAtTime(0.06 * S.roar * thr * hi * cut, now, 0.08); } AUD.ng.gain.setTargetAtTime(Math.min(0.11, sp * 0.0042), now, 0.1);
  const sl = MODE === 'drive' ? Math.max(Math.abs(P.kl), P.lock ? Math.hypot(P.v, P.kl) * 0.3 : 0) : 0; AUD.sg.gain.setTargetAtTime(clamp((sl - 0.8) * 0.05, 0, 0.2), now, 0.04); if (sl > 0.8) AUD.sf.frequency.setTargetAtTime(1100 + 45 * sl, now, 0.08);   // the screech of a slide (sideways, or on locked rear wheels), higher the faster it is
}
// A police siren: one voice whose pitch sweeps up and down, slowly (a wail) or quickly (a yelp, for when it is close). Whoever wants it heard
// says how loud each step: the cars in a Pursuit by how near the nearest is, the player's own car in a Manhunt.
const SIREN = (() => {
  let o = null, g = null, lfo = null, lg = null, mode = -1, last = 0;
  function make() {
    const ctx = AUD.ctx, bp = ctx.createBiquadFilter(); o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = 960; bp.type = 'bandpass'; bp.frequency.value = 1150; bp.Q.value = 0.8;
    g = ctx.createGain(); g.gain.value = 0; lfo = ctx.createOscillator(); lfo.type = 'triangle'; lfo.frequency.value = 0.24; lg = ctx.createGain(); lg.gain.value = 390; lfo.connect(lg); lg.connect(o.frequency);
    o.connect(bp); bp.connect(g); g.connect(AUD.master); o.start(); lfo.start();
  }
  function set(vol, yelp) {       // vol: 0 (silent) to about 0.12
    if (!o) { if (!AUD.on || vol <= 0) return; try { make(); } catch (e) { o = null; return; } }
    if (vol === last && (yelp ? 1 : 0) === mode) return; last = vol;
    try { const now = AUD.ctx.currentTime, m = yelp ? 1 : 0; g.gain.setTargetAtTime(vol, now, 0.12); if (m !== mode) { mode = m; lfo.frequency.setTargetAtTime(yelp ? 3.1 : 0.24, now, 0.08); lg.gain.setTargetAtTime(yelp ? 330 : 390, now, 0.08); } } catch (e) { }
  }
  return { set, state: () => ({ made: !!o, vol: last, yelp: mode === 1 }) };
})();
function thump(strength) {
  if (!AUD.on) return; try { const ctx = AUD.ctx, s = ctx.createBufferSource(); s.buffer = AUD.nb; const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 180; const g = ctx.createGain(); g.gain.setValueAtTime(Math.min(0.9, 0.25 + strength * 0.05), ctx.currentTime); g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.28); s.connect(f); f.connect(g); g.connect(AUD.master); s.start(); s.stop(ctx.currentTime + 0.3); } catch (e) { }
}
onBump = (speed) => thump(speed);
let crashAt = -1, crashVol = 0;
onCrash = (kind, power, dist = 0, px, pz, vx = 0, vz = 0) => {
  if (px !== undefined && kind !== 'ped' && power > 2.4 && dist < 120) DEBRIS.burst(px, pz, power, vx, vz, kind);
  if (px !== undefined && kind === 'car' && power > 5 && dist < 120 && MODE === 'drive') SMOKE.burst(px, pz, vx, vz, clamp((power - 5) / 10, 0, 1));   // something has crashed. kind: 'car' (into another car), 'wall', 'post' (a pole, a tree) or 'ped' (into someone); power: how hard, as the change of speed in m/s it made; dist: how far from the player's car; px, pz: where; vx, vz: how fast the things in it were going, on average
  if (!AUD.on) return; const ctx = AUD.ctx, t = ctx.currentTime, k = clamp(power / 11, 0.06, 1), vol = k / (1 + (dist / 16) * (dist / 16)); if (vol < 0.03 || (t - crashAt < 0.22 + 0.5 * (1 - k) && vol < crashVol * 1.5)) return; crashAt = t; crashVol = vol;   // (one crash is one sound: the small knocks that follow a blow within a moment of it, as when one car shoves another along, are not each heard)
  try {
    const out = AUD.master, noise = (type, f0, f1, q, g0, dur) => { const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = AUD.nb; f.type = type; f.frequency.setValueAtTime(f0, t); if (f1 !== f0) f.frequency.exponentialRampToValueAtTime(f1, t + dur); f.Q.value = q; g.gain.setValueAtTime(g0, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur); s.connect(f); f.connect(g); g.connect(out); s.start(t, Math.random() * 1.5); s.stop(t + dur + 0.02); };
    const tone = (type, f0, f1, g0, dur) => { const o = ctx.createOscillator(), g = ctx.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur * 0.7); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0, t + 0.005); g.gain.exponentialRampToValueAtTime(0.001, t + dur); o.connect(g); g.connect(out); o.start(t); o.stop(t + dur + 0.02); };
    if (kind === 'ped') { tone('sine', 120, 55, 0.5 * vol + 0.12, 0.16); noise('lowpass', 420, 240, 0.7, 0.3 * vol + 0.1, 0.14); return; }   // a dull thump, and no more
    if (kind === 'brush') { noise('highpass', 2300, 3400, 0.7, 0.2 * vol + 0.05, 0.42); noise('bandpass', 950, 520, 0.8, 0.22 * vol + 0.04, 0.2); return; }   // through the crown of a tree that is down: branches along the bodywork, leaves
    if (kind === 'clang') { tone('triangle', 540, 470, 0.2 * vol + 0.06, 0.55); tone('triangle', 811, 760, 0.1 * vol + 0.03, 0.4); noise('bandpass', 2400, 1200, 1.5, 0.35 * vol + 0.05, 0.09); noise('lowpass', 260, 140, 0.7, 0.3 * vol, 0.2); return; }   // a pole coming down on the pavement: it rings
    if (kind === 'timber') { tone('sine', 70, 34, Math.min(0.9, 0.3 + 0.6 * vol), 0.45); noise('lowpass', 300, 110, 0.7, Math.min(0.8, 0.25 + 0.5 * vol), 0.5); noise('highpass', 2600, 2600, 0.7, 0.22 * vol + 0.04, 0.9); return; }   // a tree coming down: the ground takes it with a thud, and its leaves go on hissing
    if (kind === 'tree' || kind === 'wood') {    // into a tree: wood has no ring to it. If the trunk gives (wood), it cracks, twice
      tone('sine', 84, 38, Math.min(0.95, 0.35 + 0.7 * vol), 0.3 + 0.15 * k); noise('lowpass', 240, 120, 0.7, Math.min(0.9, 0.3 + 0.6 * vol), 0.3 + 0.2 * k); noise('bandpass', 1100, 420, 0.9, 0.4 * vol, 0.22);
      if (kind === 'wood') { const crack = (at, g0) => { const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = AUD.nb; f.type = 'bandpass'; f.frequency.setValueAtTime(2300, t + at); f.frequency.exponentialRampToValueAtTime(700, t + at + 0.09); f.Q.value = 2.2; g.gain.setValueAtTime(0.0001, t); g.gain.setValueAtTime(g0, t + at); g.gain.exponentialRampToValueAtTime(0.001, t + at + 0.11); s.connect(f); f.connect(g); g.connect(out); s.start(t, Math.random() * 1.5); s.stop(t + at + 0.14); }; crack(0, 0.7 * vol + 0.15); crack(0.085 + Math.random() * 0.05, 0.5 * vol + 0.1); if (k > 0.45) noise('highpass', 5200, 5200, 0.7, 0.3 * vol * (k - 0.25), 0.42); }
      return;
    }
    tone('sine', 95, 36, Math.min(0.95, 0.35 + 0.7 * vol), 0.3 + 0.15 * k);                                    // the blow itself
    noise('lowpass', 210, 120, 0.7, Math.min(0.9, 0.3 + 0.6 * vol), 0.32 + 0.2 * k);                        // the bodywork booming
    if (kind === 'post' || kind === 'snap') { tone('triangle', 610, 540, 0.22 * vol + 0.05, 0.35); noise('bandpass', 1500, 900, 1.2, 0.3 * vol, 0.12); if (kind === 'snap') { noise('bandpass', 3200, 1500, 1.8, 0.4 * vol + 0.06, 0.07); noise('highpass', 5200, 5200, 0.7, 0.22 * vol + 0.03, 0.35); } return; }   // and a pole ringing (snap: it has broken off, with a crack of metal and its glass going)
    noise('bandpass', kind === 'car' ? 2100 : 1300, 480, 0.8, 0.55 * vol, 0.2 + 0.28 * k);                    // metal and plastic giving way
    if (k > 0.45) noise('highpass', 5200, 5200, 0.7, 0.3 * vol * (k - 0.25), 0.42);                           // at the hardest, glass
  } catch (e) { }
};
let curbAt = -1;
onCurb = (speed, up) => {         // a wheel against a curb: the knock of the body and the slap of the tire on the stone. Two wheels at the same moment make one sound
  if (!AUD.on) return; const ctx = AUD.ctx, t = ctx.currentTime; if (t - curbAt < 0.035) return; curbAt = t; const k = clamp(speed / 12, 0, 1);
  try {
    const o = ctx.createOscillator(), og = ctx.createGain(); o.type = 'sine'; o.frequency.setValueAtTime(up ? 108 : 82, t); o.frequency.exponentialRampToValueAtTime(up ? 44 : 38, t + 0.13);
    og.gain.setValueAtTime(0.0001, t); og.gain.exponentialRampToValueAtTime(0.42 + 0.45 * k, t + 0.006); og.gain.exponentialRampToValueAtTime(0.001, t + 0.21); o.connect(og); og.connect(AUD.master); o.start(t); o.stop(t + 0.23);
    const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = AUD.nb; f.type = 'bandpass'; f.frequency.value = up ? 520 : 300; f.Q.value = 0.8;
    g.gain.setValueAtTime((up ? 0.42 : 0.24) * (0.45 + 0.55 * k), t); g.gain.exponentialRampToValueAtTime(0.001, t + (up ? 0.09 : 0.14)); s.connect(f); f.connect(g); g.connect(AUD.master); s.start(t); s.stop(t + 0.16);
    const s2 = ctx.createBufferSource(), f2 = ctx.createBiquadFilter(), g2 = ctx.createGain(); s2.buffer = AUD.nb; f2.type = 'lowpass'; f2.frequency.value = 170;   // and the whole body booming after it
    g2.gain.setValueAtTime(0.28 + 0.4 * k, t); g2.gain.exponentialRampToValueAtTime(0.001, t + 0.26); s2.connect(f2); f2.connect(g2); g2.connect(AUD.master); s2.start(t); s2.stop(t + 0.28);
  } catch (e) { }
};

// ----------------------------------------------------------------------------- input
const KEYMAP = { ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', Space: 'hand', ShiftLeft: 'run', ShiftRight: 'run' };   // (fire: a weapon, in Grand Thief Auto VII)
const TODORDER = ['day', 'sunset', 'night'];
function camLabel() { $('bCam').firstChild.textContent = 'Camera: ' + (AFOOT ? FOOT.name() : CAM_NAMES[camMode].toLowerCase()); $('bFoot').firstChild.textContent = AFOOT ? 'Your car' : 'Get out'; }
function nextCam() { if (AFOOT) FOOT.nextView(); else { camMode = (camMode + 1) % 3; camInit = false; } camLabel(); }
function nextTod() { if (MISSION.on()) { toast('The time of day is part of the job', '#39424e', 2.2); return; } if (HUNT.on() || CHASE.on()) { toast((CHASE.on() ? 'Pursuit' : 'Manhunt') + ' is played at night', '#39424e', 2.2); return; } const n = TODORDER[(TODORDER.indexOf(todName) + 1) % 3]; setTOD(n); $('bTod').firstChild.textContent = 'Time: ' + n; }
// Traffic: how busy the streets of both towns are. Medium is what they have always had; light is half that, rush hour four times (70_traffic.js: setBusy,
// which also stops at 150 cars in a town).
const TRAFFIC = { light: 0.5, medium: 1, rush: 4 }, TRAFFIC_SAYS = { light: 'light', medium: 'medium', rush: 'rush hour' }; let trafName = 'medium';
TOWN_MADE.push(t => t.x.TRAF.setBusy(TRAFFIC[trafName], true), t => t.x.TRAF.ground.make());      // a town built later gets the traffic that is set, and its map of open ground, straight away
function setTraffic(name, now) {  // now: all at once (the game is starting); otherwise the town in play changes over a few seconds, out of sight of the camera
  if (!TRAFFIC[name]) return; trafName = name; for (const id in TOWNS) TOWNS[id].x.TRAF.setBusy(TRAFFIC[name], now);
  $('bTraf').firstChild.textContent = $('hTraf').firstChild.textContent = 'Traffic: ' + TRAFFIC_SAYS[name];
}
function nextTraffic() {
  if (HUNT.on() || CHASE.on() || MISSION.on()) { toast('Traffic stays as it is until the ' + (MISSION.on() ? 'job' : CHASE.on() ? 'pursuit' : 'hunt') + ' is over', '#39424e', 2.4); return; }
  const names = Object.keys(TRAFFIC), n = names[(names.indexOf(trafName) + 1) % names.length]; setTraffic(n); STORE.d.traffic = n; STORE.save(); if (MODE === 'drive') toast('Traffic: ' + TRAFFIC_SAYS[n], '#39424e', 2);
}
// how fine the picture is (PACE, 12_render.js): a button on the home screen and one in the help, which also says what is being drawn just now
function lookLabels() { const w = PACE.want; $('hLook').textContent = 'Graphics: ' + w; for (const b of document.querySelectorAll('#help .look')) b.textContent = w[0].toUpperCase() + w.slice(1); for (const q of document.querySelectorAll('#help .lookS')) q.textContent = PACE.says(); }
for (const b of [$('hLook'), ...document.querySelectorAll('#help .look')]) b.addEventListener('click', () => { PACE.choose(); lookLabels(); b.blur(); });
if (PACE.soft) { $('hSoft').hidden = false; $('hSoft').previousElementSibling.style.display = 'none'; } lookLabels(); setInterval(() => { if (MODE === 'drive' && !$('help').classList.contains('hide')) lookLabels(); }, 1000);
function toggleSound() { AUD.want = !AUD.want; if (AUD.want) audioStart(); else audioStop(); $('bSnd').firstChild.textContent = 'Sound: ' + (AUD.want ? 'on' : 'off'); }
function toggleHelp(force) { const el = $('help'); el.classList.toggle('hide', force === undefined ? !el.classList.contains('hide') : !force); }
addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if (CITY.mapOpen()) { CITY.mapKey(e); return; }   // the story map, before the streets
  if (NAV.isOpen()) { NAV.key(e); return; }   // the restaurant list has the keyboard while it is open
  if (BIGMAP.isOpen()) { if (e.code === 'Escape' || e.code === 'KeyF' || e.code === 'Tab') { BIGMAP.close(); e.preventDefault(); } return; }
  if (RACE.asking()) { RACE.askKey(e); return; }  // the questions before a race
  if (MODE === 'race') { RACE.key(e); return; }    // the circuit has its own keys
  if (MODE !== 'drive') { HOME.key(e); return; }   // home screen and garage
  if (HUNT.done()) { HUNT.key(e); return; }        // a hunt has just ended: its result has the keyboard
  if (CHASE.done()) { CHASE.key(e); return; }      // and so has a pursuit's
  if (MISSION.done()) { MISSION.key(e); return; }  // and a mission's
  if (CITY.done()) { CITY.cardKey(e); return; }    // and a card of the Eastside (busted, the first word, the last)
  if (DWELL.key(e)) { e.preventDefault(); return; }   // at home: lying down, sitting, at the wardrobe (87_dwell.js)
  if (LRT.key(e)) return;   // on the train, or at a station with a train to take (88_ride.js)
  if (CITY.fading()) { e.preventDefault(); return; }   // (the screen is going black for something the Eastside has begun: no key starts anything else)
  audioKick(); if (SEATED.key(e)) { e.preventDefault(); return; }      // on a chair, at the table: the menu, the fork, the check (87_seated.js, 87_dine.js)
  if (FOOT.key(e)) { e.preventDefault(); return; }      // out of the car and in again, and what can be done close by (86_foot.js)
  if (KEYMAP[e.code]) { keys[KEYMAP[e.code]] = true; e.preventDefault(); if (KEYMAP[e.code] === 'up' && !HUD.drove) { HUD.drove = true; setTimeout(() => toggleHelp(false), 2500); } return; }
  if (e.repeat) return;
  const game = HUNT.on() || CHASE.on() || MISSION.on(), busy = () => toast('Finish the job first, or press Esc to leave it', '#39424e', 2.4);
  if (CITY.roam() && CITY.key(e)) { e.preventDefault(); return; }   // the Eastside has keys of its own (F in and out of cars, E to do things, and so on)
  if (e.code === 'KeyC') nextCam(); else if (e.code === 'KeyR') { if (CHASE.running()) toast('No going back to the start while they are after you', '#39424e', 2.4); else restartHome(); } else if (e.code === 'KeyT') nextTod(); else if (e.code === 'KeyB') nextTraffic(); else if (e.code === 'KeyZ') toggleSound(); else if (e.code === 'KeyM') BIGMAP.half(); else if (e.code === 'KeyH') { if (!game) toggleHelp(); } else if (e.code === 'KeyE') { e.preventDefault(); if (!game) NAV.open(); }      // (or the letter would be typed into the search field)
   else if (e.code === 'KeyN') { if (MISSION.on()) busy(); else if (HUNT.on()) HUNT.quit(); else HUNT.start(); } else if (e.code === 'KeyP') { if (MISSION.on()) busy(); else if (CHASE.on()) CHASE.quit(); else CHASE.start(); } else if (e.code === 'Tab') { e.preventDefault(); BIGMAP.open(); } else if (e.code === 'Escape') { if (MISSION.on()) MISSION.out(); else HOME.set('home'); }   // (Esc on a job goes back to the streets)
});
addEventListener('keyup', e => { if (KEYMAP[e.code] && (MODE === 'drive' || MODE === 'race') && !NAV.isOpen() && !BIGMAP.isOpen()) keys[KEYMAP[e.code]] = false; if (e.code === 'ShiftLeft' || e.code === 'ShiftRight') keys.run = false; });
addEventListener('blur', () => { for (const k in keys) keys[k] = false; });
$('bFoot').onclick = () => { if (MODE !== 'drive' || LRT.on() || CITY.fading() || CITY.done()) return; const e = { code: 'KeyF', repeat: false }; if (CITY.roam()) CITY.key(e); else FOOT.key(e); }; $('bCam').onclick = nextCam; $('bTod').onclick = nextTod; $('bTraf').onclick = nextTraffic; $('bSnd').onclick = toggleSound; $('bHelp').onclick = () => toggleHelp(); $('bEat').onclick = () => { if (!HUNT.on() && !CHASE.on() && !MISSION.on()) NAV.open(); };
document.querySelectorAll('#btns button').forEach(b => b.addEventListener('click', () => { b.blur(); if (b.id !== 'bSnd') audioKick(); }));   // keep Space for the handbrake, not the last button
// In a narrow window the row of buttons is folded into one Menu button (the style sheet decides when) and drops down from it.
function menuShut() { $('btns').classList.remove('open'); $('bMenu').setAttribute('aria-expanded', 'false'); }
$('bMenu').addEventListener('click', () => { $('bMenu').setAttribute('aria-expanded', String($('btns').classList.toggle('open'))); });
$('btns').addEventListener('click', e => { const b = e.target.closest('button'); if (b && !/^b(Menu|Cam|Tod|Snd|Wipe)$/.test(b.id)) menuShut(); });   // the three that only flip a setting leave the list open, so they can be pressed again
addEventListener('pointerdown', e => { if ($('btns').classList.contains('open') && !$('btns').contains(e.target)) menuShut(); }, true);
addEventListener('resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });
