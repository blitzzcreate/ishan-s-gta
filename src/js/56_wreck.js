// =====================================================================================
// Things a car can knock down: street lamps, sign posts, litter bins and trees. Each is one of the town's fixed round obstacles with a note of what it is and
// where its parts are kept (50_props.js: BRK). Hit more slowly than it takes, it is as solid as it ever was. Hit hard enough, it breaks off at the
// foot: it takes some of the car's speed with it (the heavier the thing, the more), is out of the way from that moment, and goes over the way it was
// pushed: turning about its foot under its own weight, its foot sliding a little, landing with a thump and a small bounce. A lamp that is down is
// dark. What lies on the ground is no longer in anybody's way, but it is still there: a wheel that goes over a pole or a trunk is thrown up by it as
// by a curb (and a sign post is knocked skittering along), and the crown of a fallen tree holds back a car that pushes through it, with leaves flying.
// It all stays down for as long as anybody could see it; once nobody has been able to for a while it is found standing again.
// =====================================================================================
const WRECK = (() => {
  // v: how fast (m/s) a 1500 kg car has to be closing on it to break it (a heavier car needs less, a lighter one more); m: what it weighs in the blow
  // (it is rooted, or bolted down: more than the thing itself); go: how fast its foot can be sent sliding; lie: how far over it ends up (rad); r: half its thickness.
  // Lying down: hi: how far it lifts a wheel that goes over it; kick: how hard that is, beside a curb; cost: the part of its speed the car loses at each wheel;
  // len: how much of its height is pole or bare trunk. A tree's crown: from c0 to c1 of its height, cr of its height wide; drag: how it holds a car back (per second)
  const SPEC = {
    bin: { v: 2.5, m: 28, go: 8, lie: 1.5, r: 0.27, hi: 0.16, kick: 0.9, cost: 0.02, len: 1 },
    sign: { v: 5, m: 45, go: 7, lie: 1.552, r: 0.04, hi: 0.05, kick: 0.45, cost: 0.006, len: 1 },
    lampS: { v: 8, m: 160, go: 4.5, lie: 1.548, r: 0.08, hi: 0.11, kick: 0.8, cost: 0.014, len: 1 },
    lampT: { v: 11, m: 320, go: 4, lie: 1.558, r: 0.1, hi: 0.14, kick: 1, cost: 0.022, len: 1 },
    tree2: { v: 13.5, m: 420, go: 2.6, lie: 1.42, r: 0.1, hi: 0.15, kick: 1.1, cost: 0.035, len: 0.38, c0: 0.64, c1: 0.64, cr: 0.25, drag: 0.9 },
    tree0: { v: 15, m: 2600, go: 1.3, lie: 1.36, r: 0.2, hi: 0.24, kick: 1.8, cost: 0.1, len: 0.34, c0: 0.66, c1: 0.66, cr: 0.31, drag: 1.7 },
    tree1: { v: 16, m: 4200, go: 1.1, lie: 1.47, r: 0.3, hi: 0.26, kick: 2, cost: 0.13, len: 0.22, c0: 0.3, c1: 0.9, cr: 0.11, drag: 1.9 }
  };
  const down = [], MAX = 60, HIDE = new THREE.Matrix4().makeScale(0, 0, 0), _m = new THREE.Matrix4(), _ax = new THREE.Vector3(), _q = new THREE.Quaternion(), _qy = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);
  const _fr = new THREE.Frustum(), _pm = new THREE.Matrix4(), _inv = new THREE.Matrix4(), _sp = new THREE.Sphere();
  // the speed it takes, for a car of this weight. Never more than most of what the car can really do (top: 60_car.js realTop), so that any car can bring down a
  // tree, flat out; but a curb on the way costs speed (curbStrike), so a big tree behind one wants a run at it, or a bigger engine
  const need = (b, kg, top) => Math.min(SPEC[b.kind].v * Math.sqrt(1500 / (kg || 1500)), 0.85 * (top || 30));
  const body = o => { const s = SPEC[o.brk.kind]; return { x: o.x, z: o.z, vx: 0, vz: 0, w: 0, m: s.m, I: s.m * 1e3 }; };   // what it is to the sums of a blow (crashSolve, 60_car.js)
  // could anyone see it, standing or lying? (Never from near by; and not while any of the ground it stands on or lies over is in the picture)
  const view = () => { camera.updateMatrixWorld(); _fr.setFromProjectionMatrix(_pm.multiplyMatrices(camera.projectionMatrix, _inv.copy(camera.matrixWorld).invert())); };
  function hidden(d, same) {     // (same: the camera has not moved since the last look)
    if (!world.visible) return true; const b = d.b; if (Math.hypot(b.x - P.x, b.z - P.z) < 70 || Math.hypot(-b.x - camera.position.x, b.z - camera.position.z) < 70) return false;
    if (!same) view(); _sp.center.set(-b.x, b.H * 0.4, b.z); _sp.radius = b.H + 4; return !_fr.intersectsSphere(_sp);   // (the town is mirrored: scene x = -east)
  }
  const inWay = o => { for (const q of DYN) if (Math.hypot(q.x - o.x, q.z - o.z) < q.r + o.r + 0.5) return true; return false; };   // a car or a person standing where it stood: it cannot be put back on top of them
  const room = () => down.length < MAX || down.some(d => d.rest && d.t > 4 && hidden(d));
  // a piece of one of the merged batches (a PB or QB that has been made into a mesh), lifted out as a geometry of its own about the foot of the thing, and
  // blanked where it was (every corner moved to one point: nothing is drawn). What was there is kept, to be put back
  const changed = (A, a, e) => { const R = A.updateRange, end = Math.max(e, R.count < 0 ? 0 : R.offset + R.count); R.offset = R.count < 0 ? a : Math.min(a, R.offset); R.count = end - R.offset; A.needsUpdate = true; };      // (only that much of it goes to the graphics card again: the batches are large)
  function lift(batch, a, e, b, keep, uvToo, dark, t0, t1) {
    if (batch.v0) { a += batch.v0 * 3; e += batch.v0 * 3; t0 += batch.i0; t1 += batch.i0; }      // (it is drawn as part of another one: PB.take)
    const g = batch.made.geometry, P3 = g.attributes.position, old = P3.array.slice(a, e), wide = q => { const A = q.isInterleavedBufferAttribute ? q.data.array : q.array, s = q.isInterleavedBufferAttribute ? q.data.stride : q.itemSize; if (A.BYTES_PER_ELEMENT === 4) return pick(A, 3); const m = A.BYTES_PER_ELEMENT === 1 ? 127 : 65535, b = new Float32Array(e - a); for (let i = a / 3, j = 0; i < e / 3; i++) for (let k = 0; k < 3; k++) b[j++] = A[i * s + k] / m; return pick(b, 3, a); };      // (wide: the big batches keep normals and colors in small numbers: 10_core.js slim)
    // (a to e: its corners. t0 to t1: which of them its triangles have, one after another; where nothing is said of that, they are just as they stand)
    const I = uvToo ? null : g.index.array.slice(t0, t1), n = I ? I.length * 3 : e - a, pick = (A, s, o = 0) => { if (!I) return A.slice(a / 3 * s - o, e / 3 * s - o); const q = new A.constructor(I.length * s); for (let i = 0; i < I.length; i++) for (let k = 0; k < s; k++) q[i * s + k] = A[I[i] * s + k - o]; return q; }, pos = pick(P3.array, 3);
    for (let i = 0; i < n; i += 3) { pos[i] -= b.x; pos[i + 1] -= b.y; pos[i + 2] -= b.z; } for (let i = a; i < e; i += 3) { P3.array[i] = b.x; P3.array[i + 1] = b.y - 3; P3.array[i + 2] = b.z; }
    changed(P3, a, e); keep.push([P3, a, old]);
    const out = { pos, nor: wide(g.attributes.normal) };
    if (uvToo) { out.uv = pick(g.attributes.uv.array, 2); if (g.attributes.aBg) for (const k of ['aBg', 'aFg']) out[k] = pick(g.attributes[k].array, 4); } else { out.col = wide(g.attributes.color); out.mt = g.attributes.mt ? pick(g.attributes.mt.array, 4) : new Uint8Array(n / 3 * 4).fill(60).map((v, i) => i % 4 === 1 ? v : 0); if (dark) for (let i = 0; i < n; i++) out.col[i] *= 0.16; }   // (dark: a lamp's lens, out)
    return out;
  }
  const join = (list, key) => { let n = 0; for (const q of list) n += q[key].length; const out = new list[0][key].constructor(n); n = 0; for (const q of list) { out.set(q[key], n); n += q[key].length; } return out; };
  function solidMesh(list, mat) { if (!list.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(join(list, 'pos'), 3)); g.setAttribute('normal', new THREE.BufferAttribute(join(list, 'nor'), 3)); g.setAttribute('color', new THREE.BufferAttribute(join(list, 'col'), 3)); g.setAttribute('mt', new THREE.BufferAttribute(join(list, 'mt'), 4)); const m = new THREE.Mesh(g, mat); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; return m; }
  function faceMesh(q, mat) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(q.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q.nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(q.uv, 2)); for (const k of ['aBg', 'aFg']) if (q[k]) g.setAttribute(k, new THREE.BufferAttribute(q[k], 4, true)); const m = new THREE.Mesh(g, mat); m.castShadow = true; m.frustumCulled = false; return m; }
  // It breaks off. (vx, vz): how fast the blow has left its foot going -> false if it has to stay up after all (too many things are down already, all of them in sight)
  function fell(o, vx, vz) {
    const b = o.brk; if (b.out) return true;
    if (down.length >= MAX) { const old = down.find(d => d.rest && d.t > 4 && hidden(d)); if (!old) return false; restore(old); }
    const s = SPEC[b.kind], sp = Math.hypot(vx, vz) || 1, g = new THREE.Group(), keep = [], made = []; let dx = vx / sp, dz = vz / sp;
    // which way it goes over: the way it was pushed, unless a building stands there (then to one side of that, the nearest that is clear)
    for (const a of [0, 0.6, -0.6, 1.2, -1.2, 1.75, -1.75]) { const c = Math.cos(a), sn = Math.sin(a), ex = dx * c - dz * sn, ez = dx * sn + dz * c; if (!buildingAt(b.x + ex * b.H * 0.45, b.z + ez * b.H * 0.45) && !buildingAt(b.x + ex * b.H * 0.9, b.z + ez * b.H * 0.9)) { dx = ex; dz = ez; break; } }
    if (b.tree) {                // a tree: one of the many the town draws at once; it gets a mesh of its own (drawn with the same material), and the town's is put out of sight
      const t = b.tree, m = new THREE.InstancedMesh(t.k.full, t.k.mat, 1); _m.copy(t.m); _m.elements[12] -= b.x; _m.elements[13] -= b.y; _m.elements[14] -= b.z; m.setMatrixAt(0, _m); m.setColorAt(0, t.c); m.frustumCulled = false; m.castShadow = true; m.receiveShadow = false; m.customDepthMaterial = FLORA.depth; g.add(m); SQ.put(t, HIDE);
    } else {                     // a lamp or a sign: its parts are lifted out of the merged meshes they were built into
      const metal = [], paint = [];
      for (const [pb, a, e, t0, t1] of b.parts) if (e > a && pb.made) (pb === METAL ? metal : paint).push(lift(pb, a, e, b, keep, false, pb === GLOW, t0, t1));
      for (const [mesh, list] of [[solidMesh(metal, METAL.made.material), metal], [solidMesh(paint, PAINT.made.material), paint]]) if (mesh) { g.add(mesh); made.push(mesh.geometry); }
      for (const [qb, a, e] of b.faces) if (e > a && qb.made) { const m = faceMesh(lift(qb, a, e, b, keep, true), qb.made.material); g.add(m); made.push(m.geometry); }
      if (b.halo && b.halo[1] > b.halo[0] && POOLS.halo) { const H3 = POOLS.halo.geometry.attributes.position, a = b.halo[0], old = H3.array.slice(a, b.halo[1]); for (let i = a + 1; i < b.halo[1]; i += 3) H3.array[i] = -999; H3.needsUpdate = true; keep.push([H3, a, old]); }   // its glow, out
      if (b.lm !== undefined) LMAP.put(b.lm, false);     // and the light it threw on the ground
      for (const q of b.hang || []) SQ.put(q, HIDE);     // (what hung on it is gone)
    }
    g.position.set(b.x, b.y, b.z); world.add(g); ogDrop(o);
    const k = Math.min(1, s.go / sp), d = { o, b, s, g, keep, made, dx, dz, px: b.x, pz: b.z, vx: vx * k, vz: vz * k, th: 0.02, om: clamp(1.8 * sp / (b.H * b.H), 0.25, 3), yaw: 0, yt: 0, t: 0, rest: false, hit: false, look: 0, len: b.H * s.len * Math.sin(s.lie) };
    // how it turns about its own length as it goes: a sign so that it comes to lie on its face or its back, a street light so that its arm lies along the ground (neither is left standing on edge)
    // (either of two ways round does that. The one that leaves less of it below the ground is taken: a street-name sign has two plates at right angles, and the one left on edge should stand up, not be buried)
    if (!b.tree && (b.face !== undefined || (b.arm !== null && b.arm !== undefined))) {
      const hd = Math.atan2(dx, dz), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), a = wrap(b.face !== undefined ? hd - b.face : hd + Math.PI / 2 - b.arm), a2 = wrap(a + Math.PI);
      const lowest = yaw => { _ax.set(dz, 0, -dx); _q.setFromAxisAngle(_ax, s.lie); _qy.setFromAxisAngle(UP, yaw); _q.multiply(_qy); let lo = 1e9; for (const gm of made) { const A = gm.attributes.position.array; for (let i = 0; i < A.length; i += 3) { const y = _ax.set(A[i], A[i + 1], A[i + 2]).applyQuaternion(_q).y; if (y < lo) lo = y; } } return lo; };
      const la = lowest(a), lb = lowest(a2); d.yt = Math.abs(la - lb) < 0.03 ? (Math.abs(a) < Math.abs(a2) ? a : a2) : la > lb ? a : a2;
    }
    b.out = d; down.push(d); pose(d); return true;
  }
  function pose(d) {             // where it is and how far over
    _ax.set(d.dz, 0, -d.dx); _q.setFromAxisAngle(_ax, d.th); _qy.setFromAxisAngle(UP, d.yaw); d.g.quaternion.copy(_q).multiply(_qy);
    d.g.position.set(d.px, d.b.y + d.s.r * Math.sin(d.th), d.pz);
  }
  function restore(d) {          // standing again, as it was
    const b = d.b; world.remove(d.g); for (const g of d.made) g.dispose();
    for (const [attr, a, old] of d.keep) { attr.array.set(old, a); changed(attr, a, a + old.length); } if (b.lm !== undefined) LMAP.put(b.lm, true);
    for (const q of b.hang || []) SQ.put(q, q.m); if (b.tree) { SQ.put(b.tree, b.tree.m); for (const m of d.g.children) m.dispose && m.dispose(); }
    ogAdd(d.o); b.out = null; const i = down.indexOf(d); if (i >= 0) down.splice(i, 1);
  }
  // ---- what is down is still there to be driven over. A wheel that meets a pole or a bare trunk lying on the ground is lifted over it (60_car.js: curbs)
  let under = null;
  function over(x, z, x0, z0) {  // how far whatever lies at this point lifts a wheel (0: nothing lies here); `under`: what it is. (x0, z0): where the wheel was a step ago, if it has rolled here
    under = null; let h = 0; const far = x0 === undefined || Math.abs(x - x0) + Math.abs(z - z0) > 3;
    for (const d of down) {
      if (!d.hit || d.s.hi <= h) continue; const rx = x - d.px, rz = z - d.pz, t = rx * d.dx + rz * d.dz, u = rx * d.dz - rz * d.dx; if (t < -3.2 || t > d.len + 3.2) continue;
      let on = t >= -0.2 && t <= d.len + 0.2 && Math.abs(u) <= d.s.r + 0.14;
      if (!on && !far) { const qx = x0 - d.px, qz = z0 - d.pz, u0 = qx * d.dz - qz * d.dx; if (u0 * u < 0) { const t0 = qx * d.dx + qz * d.dz, tc = t0 + (t - t0) * (u0 / (u0 - u)); on = tc >= -0.2 && tc <= d.len + 0.2; } }   // at speed a wheel is over a thin pole and past it within one step: it has still gone over it
      if (on) { h = d.s.hi; under = d; }
    }
    return h;
  }
  function ranOver(d, hx, hz, sp) {   // a wheel going this way at this speed has gone over it: a light thing is knocked along and jumps, a tree only shudders
    const k = clamp(sp / 12, 0, 1), q = k * Math.min(1, 90 / d.s.m);
    if (q > 0.02) { d.vx += hx * 2.4 * q; d.vz += hz * 2.4 * q; const v = Math.hypot(d.vx, d.vz), top = d.s.go * 0.6; if (v > top) { d.vx *= top / v; d.vz *= top / v; } d.om = Math.min(d.om, -0.9 * q); d.rest = false; }
    if (onCrash) { if (!d.b.tree) onCrash('clang', 1.6 + 3.4 * k, 0); else if (d.s.kick > 1.5) onCrash('tree', 2 + 5 * k, 0); }   // a pole rings; a big trunk is a blow of its own (a thin one is no more than the knock of the wheel)
  }
  let brushT = 0;
  function crowns(dt) {          // what the body of the player's car meets of the things that are down (its wheels are seen to in `over`)
    brushT -= dt; const sp = Math.abs(P.v); if (sp < 0.5) return; const f = Math.sign(P.v), hx = Math.sin(P.h) * f, hz = Math.cos(P.h) * f;
    for (const d of down) {
      if (!d.hit) continue; const s = d.s, rx = P.x - d.px, rz = P.z - d.pz;
      if (d.b.kind === 'bin') {  // a bin on its side does not go under a car: it is kicked along by whatever part of the car comes up to it
        const mx = d.px + d.dx * d.len * 0.5 - P.x, mz = d.pz + d.dz * d.len * 0.5 - P.z, al = mx * hx + mz * hz, la = mx * hz - mz * hx; if (al < -hero.hb.l || al > hero.hb.l + 0.45 || Math.abs(la) > hero.hb.w + 0.4) continue;
        const v = Math.min(s.go, sp * 0.9 + 1.2), side = clamp(la * 1.5, -0.6, 0.6); d.vx = (hx + hz * side) * v; d.vz = (hz - hx * side) * v; d.om = Math.min(d.om, -0.5); d.rest = false; P.v *= 0.995;
        if (brushT <= 0 && onCrash) { brushT = 0.25; onCrash('clang', 1.5 + sp * 0.2, 0); } continue;
      }
      if (!d.b.tree || sp < 1) continue;
      // the trunk of a tree: a car that goes along it, with a wheel on either side, drags its belly over it
      { const t = clamp(rx * d.dx + rz * d.dz, 0, d.len), ex = rx - d.dx * t, ez = rz - d.dz * t, R = s.r + 0.8; if (ex * ex + ez * ez < R * R) P.v *= Math.max(0, 1 - s.drag * clamp((sp - 2.5) / 3, 0, 1) * dt); }
      // and its crown: the branches hold the car back, and leaves fly
      const H = d.b.H * Math.sin(s.lie), t = clamp(rx * d.dx + rz * d.dz, s.c0 * H, s.c1 * H), ex = rx - d.dx * t, ez = rz - d.dz * t, R = s.cr * d.b.H + 0.7;
      if (ex * ex + ez * ez > R * R) continue;
      P.v *= Math.max(0, 1 - s.drag * clamp((sp - 2.5) / 3, 0, 1) * dt);   // (a car that is only crawling is let through: nobody is held fast in a tree)
      if (brushT <= 0 && onCrash) { brushT = 0.2; onCrash('brush', 2.6 + sp * 0.25, 0, P.x + hx * 1.6, P.z + hz * 1.6, hx * sp, hz * sp); }
      return;
    }
  }
  function update(dt) {
    if (down.length) { view(); crowns(dt); }
    for (let i = down.length - 1; i >= 0; i--) {
      const d = down[i]; d.t += dt;
      { const H = d.b.H, a = H * 0.5 * Math.sin(d.th); _sp.center.set(-(d.px + d.dx * a), H * 0.5 * Math.cos(d.th), d.pz + d.dz * a); _sp.radius = H * 0.9 + 3; d.g.visible = _fr.intersectsSphere(_sp); }   // drawn (and throwing a shadow) only where the camera is looking
      if (d.rest) { if (d.t > 30 && (d.look -= dt) <= 0) { d.look = 0.7; if (hidden(d, true) && !inWay(d.o)) restore(d); } continue; }
      // its foot slides on, slowing (and stops short of a wall); it turns a little as it goes
      const v = Math.hypot(d.vx, d.vz); if (v > 0) { const nx = d.px + d.vx * dt, nz = d.pz + d.vz * dt, f = Math.max(0, v - 7 * dt) / v; if (onGround(nx, nz)) { d.px = nx; d.pz = nz; d.vx *= f; d.vz *= f; } else d.vx = d.vz = 0; }
      d.yaw += clamp(d.yt - d.yaw, -5 * dt, 5 * dt);
      // and it goes over about its foot: slowly at first, then faster, as a thing that is falling does (a tall tree takes seconds, a sign post no time at all)
      d.om += (14.7 / d.b.H) * (d.b.tree ? 0.8 : 1) * Math.sin(d.th) * dt; d.om *= Math.max(0, 1 - 0.15 * dt); d.th += d.om * dt;
      if (d.th >= d.s.lie) {
        d.th = d.s.lie; const hard = d.om * d.b.H;
        if (!d.hit) { d.hit = true; if (onCrash) onCrash(d.b.tree ? 'timber' : 'clang', clamp(hard * 0.6, 1.5, 11), Math.hypot(d.px + d.dx * d.b.H * 0.6 - P.x, d.pz + d.dz * d.b.H * 0.6 - P.z), d.px + d.dx * d.b.H * 0.7, d.pz + d.dz * d.b.H * 0.7, 0, 0); }
        if (d.om > 0.5) d.om *= -0.2; else { d.om = 0; if (v < 0.05) d.rest = true; }
      } else if (d.th < 0.02) { d.th = 0.02; d.om = Math.abs(d.om); }
      pose(d);
    }
  }
  const restoreAll = () => { for (const d of down.slice()) restore(d); };
  TOWN_HOOKS.push((t, was) => { if (was && was.world === world) restoreAll(); });   // when the player leaves this town, everything in it is found standing again
  return { need, room, body, fell, update, restoreAll, over, ranOver, under: () => under, down, list: BRK, SPEC };
})();
