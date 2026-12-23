// =====================================================================================
// What comes off a car: smoke from sliding tires, the marks they leave on the road, bits thrown out by a crash. It is all only to be
// looked at: nothing in the game asks where any of it is. Smoke and bits take the light of the street they are in: the sun where it is not
// behind something, the sky, street lamps, headlamps, and for smoke the red of the car's own tail lamps.
// =====================================================================================
const AIRLIGHT = (() => {
  const U = { tNoise: { value: TX.noise }, tSh0: { value: null }, tSh1: { value: null }, uSh0: { value: sunLight.shadow.matrix }, uSh1: { value: sunFar.shadow.matrix }, uTail: { value: new THREE.Vector4(0, 0, 0, 0) }, uFloor: { value: 0 } };      // (uFloor: how high the road is under the car)
  const glsl = `
#include <packing>
uniform sampler2D uSkyLo, uTownMap, tSh0, tSh1; uniform mat4 uSh0, uSh1; uniform vec4 uTownBox, uLampK, uLitG, uHeadP, uHeadD, uSpotP, uSpotD, uTail; uniform vec3 uSunV, uSunC; uniform float uFloor;
// whether the sun gets to a point (the same two shadow maps everything else is shaded by: 12_render.js)
float sunAt( vec3 p ) {
 vec3 a = ( uSh0 * vec4( p, 1.0 ) ).xyz; vec2 e = abs( a.xy - 0.5 ); if ( max( e.x, e.y ) < 0.49 && a.z < 1.0 ) return step( a.z - 0.0006, unpackRGBAToDepth( texture2D( tSh0, a.xy ) ) );
 a = ( uSh1 * vec4( p, 1.0 ) ).xyz; e = abs( a.xy - 0.5 ); if ( max( e.x, e.y ) < 0.49 && a.z < 1.0 ) return step( a.z - 0.0012, unpackRGBAToDepth( texture2D( tSh1, a.xy ) ) ); return 1.0;
}
vec3 skyAll() { return ( texture2D( uSkyLo, vec2( 0.1, 0.16 ) ).rgb + texture2D( uSkyLo, vec2( 0.35, 0.16 ) ).rgb + texture2D( uSkyLo, vec2( 0.6, 0.16 ) ).rgb + texture2D( uSkyLo, vec2( 0.85, 0.16 ) ).rgb ) * 0.15 + texture2D( uSkyLo, vec2( 0.5, 0.5 ) ).rgb * 0.4; }
float lampsOn( vec3 p ) { float f = 0.5 + 0.5 * sin( p.x * 0.043 + 2.0 * sin( p.z * 0.029 ) ) * cos( p.z * 0.047 + 1.7 * sin( p.x * 0.021 ) ); return smoothstep( 0.0, 18.0, uLitG.z - distance( p.xz, uLitG.xy ) - uLitG.w * f ); }
// street light at a point, and how much of the sky is open over it
vec4 townAt( vec3 p ) {
 if ( uLampK.x + uLampK.y <= 0.0 || uLampK.z > 0.0 ) return vec4( 0.0, 0.0, 0.0, 1.0 ); vec4 t = texture2D( uTownMap, ( p.xz - uTownBox.xy ) * uTownBox.zw );
 float y = p.y - max( t.a - 1.0, 0.0 ); return vec4( t.rgb * ( uLampK.x * lampsOn( p ) * ( 1.0 + 0.05 * clamp( y, 0.0, 6.0 ) ) * ( 1.0 - 0.92 * smoothstep( 4.0, 12.0, y ) ) ), mix( 1.0, mix( min( t.a, 1.0 ), 1.0, smoothstep( 1.0, 26.0, y ) ), uLampK.y ) );
}
vec3 beamAt( vec3 p ) {
 vec3 c = vec3( 0.0 ), d = p - uHeadP.xyz; float z = dot( d, uHeadD.xyz );
 if ( uHeadP.w > 0.0 && z > 0.0 ) { float s = length( ( d - uHeadD.xyz * z ).xz ) / z; c += vec3( 1.0, 0.95, 0.86 ) * ( uHeadP.w * exp( - s * s * 9.0 ) * smoothstep( 0.22, 0.0, d.y / z - uHeadD.y ) * 1200.0 / ( 110.0 + dot( d, d ) ) ); }
 if ( uSpotP.w > 0.0 ) { vec3 h = p - uSpotP.xyz; float k = max( dot( h, uSpotD.xyz ), 0.01 ), r = length( h - uSpotD.xyz * k ) / ( k * uSpotD.w ); c += vec3( 0.80, 0.91, 1.0 ) * uSpotP.w * smoothstep( 1.06, 0.90, r ); }
 return c;
}
`;
  function sync() {                // before a picture with any of it in: the shadow maps (made with the first picture), and the car's tail lamps
    const a = sunLight.shadow.map, b = sunFar.shadow.map; U.tSh0.value = a ? a.texture : null; U.tSh1.value = b ? b.texture : null;
    const c = hero.cg, z = c.zR - 0.12, s = Math.sin(P.h), k = Math.cos(P.h); U.uFloor.value = P.ly || 0; U.uTail.value.set(-(P.x + s * z), hero.root.position.y + c.plateR.y + 0.1, P.z + k * z, hero.lamp.y * 0.30 + hero.lamp.z * 0.85);
  }
  return { U, glsl, sync };
})();
// a flat square for each of many things drawn in one go: { g, set(name, how many numbers) -> the array }
function flockOf(n) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(12), 3)); g.setAttribute('cor', new THREE.BufferAttribute(new Float32Array([-1, -1, 1, -1, 1, 1, -1, 1]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = 0; const all = [];
  return { g, set(name, w) { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * w), w); a.usage = THREE.DynamicDrawUsage; g.setAttribute(name, a); all.push(a); return a.array; }, show(k) { g.instanceCount = k; for (const a of all) { a.updateRange.count = k * a.itemSize; a.needsUpdate = true; } } };
}

// Bits thrown out by a hard crash: glass, trim and the red of a lamp, and sparks where metal has scraped; off a tree, leaves and splinters. They fly out tumbling, fall, bounce and are gone.
const DEBRIS = (() => {
  const N = 260, GLASS = 0, TRIM = 1, LENS = 2, SPARK = 3, LEAF = 4, CHIP = 5, pos = new Float32Array(N * 3), vel = new Float32Array(N * 3), rgb = new Float32Array(N * 3), life = new Float32Array(N), kind = new Uint8Array(N), size = new Float32Array(N), ang = new Float32Array(N), spin = new Float32Array(N), seed = new Float32Array(N), low = new Float32Array(N); let next = 0;      // (low: how high the ground is that it falls on)
  const F = flockOf(N), iP = F.set('iP', 4), iV = F.set('iV', 4), iC = F.set('iC', 4), iA = F.set('iA', 1);      // iP: where, how big; iV: how fast, what it is; iC: color, a number of its own; iA: how far it has turned
  const mat = new THREE.ShaderMaterial({ uniforms: AIRLIGHT.U, transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: AIRLIGHT.glsl + `
attribute vec2 cor; attribute vec4 iP, iV, iC; attribute float iA; varying vec2 vP; varying vec3 vC; varying vec2 vK;
void main() {
 vP = cor; vK = vec2( iV.w, iC.w ); vec3 p = iP.xyz;
 if ( iV.w > 2.5 && iV.w < 3.5 ) {                        // a spark: a streak along its way, seen for as long as an eye holds it
  vec3 a = ( viewMatrix * vec4( p, 1.0 ) ).xyz, t = ( viewMatrix * vec4( - iV.xyz * 0.030, 0.0 ) ).xyz, s = cross( t, a ); s *= iP.w / max( length( s ), 1e-5 );
  vC = iC.rgb; gl_Position = projectionMatrix * vec4( a + t * ( cor.y * 0.5 + 0.5 ) + s * cor.x, 1.0 ); return;
 }
 vec3 u = normalize( vec3( sin( iC.w * 40.0 ), cos( iC.w * 23.0 ), sin( iC.w * 71.0 ) + 0.02 ) ), q = vec3( cor * iP.w * ( iV.w > 4.5 ? vec2( 0.28, 1.0 ) : vec2( 1.0 ) ), 0.0 ), n = vec3( 0.0, 0.0, 1.0 ); float c = cos( iA ), s = sin( iA );
 q = q * c + cross( u, q ) * s + u * dot( u, q ) * ( 1.0 - c ); n = n * c + cross( u, n ) * s + u * dot( u, n ) * ( 1.0 - c );
 vec3 v = normalize( cameraPosition - p ); if ( dot( n, v ) < 0.0 ) n = - n; vec4 t = townAt( p ); vec3 sun = uSunC * sunAt( p ), r = reflect( - v, n );
 vC = iC.rgb * ( sun * max( dot( n, uSunV ), 0.0 ) + skyAll() * t.a * ( 0.65 + 0.35 * n.y ) + t.rgb * ( 0.5 + 0.5 * n.y ) + beamAt( p ) * 0.35 );
 if ( iV.w < 2.5 && iV.w != 1.0 ) vC += sun * pow( max( dot( r, uSunV ), 0.0 ), 24.0 ) * 3.0 + ( skyAll() * t.a * 0.5 + t.rgb * 1.6 ) * pow( max( r.y, 0.0 ), 3.0 );      // glass flashes as it turns over
 gl_Position = projectionMatrix * viewMatrix * vec4( p + q, 1.0 );
}`,
    fragmentShader: `
varying vec2 vP; varying vec3 vC; varying vec2 vK;
void main() {
 float a = 1.0;
 if ( vK.x < 2.5 ) { float s = vK.y * 6.2831853; for ( int i = 0; i < 4; i ++ ) { float f = float( i ), t = s + f * 1.5707963 + sin( s * ( 3.0 + f ) ) * 0.5; if ( dot( vP, vec2( cos( t ), sin( t ) ) ) > 0.34 + 0.5 * fract( vK.y * ( 17.3 + f * 13.7 ) ) ) discard; } }      // a shard, cut by four lines
 else if ( vK.x < 3.5 ) { float w = 1.0 - abs( vP.x ); gl_FragColor = vec4( vC * w * smoothstep( 1.0, - 1.0, vP.y ), 0.0 ); return; }
 else if ( vK.x < 4.5 ) { float w = ( 1.0 - vP.y * vP.y ) * ( 0.62 - 0.18 * vP.y ); if ( abs( vP.x ) > w ) discard; a = 1.0 - 0.3 * smoothstep( 0.10, 0.02, abs( vP.x ) ); gl_FragColor = vec4( vC * a, 1.0 );
#include <tonemapping_fragment>
#include <encodings_fragment>
  return; }
 gl_FragColor = vec4( vC, 1.0 );
#include <tonemapping_fragment>
#include <encodings_fragment>
}` });
  const mesh = new THREE.Mesh(F.g, mat); mesh.frustumCulled = false; mesh.visible = false; mesh.renderOrder = 8; scene.add(mesh);
  function burst(x, z, power, vx, vz, what) {   // from a point (on the town's plan) where things going this way on average have met this hard
    if (MODE !== 'drive' || !world.visible) return; const r = Math.random, leafy = what === 'wood' || what === 'tree' || what === 'timber' || what === 'brush', n = what === 'brush' ? 14 : Math.round(clamp(power * (what === 'car' ? 6 : leafy ? 9 : 4), 8, leafy ? 90 : 70)), sp = 1.4 + power * 0.32;   // (leafy: off a tree come leaves and splinters, and nothing that sparks)
    for (let k = 0; k < n; k++) {
      const i = next, j = i * 3, a = r() * 6.283, s = sp * (0.25 + r()), spark = !leafy && r() < (what === 'car' ? 0.3 : 0.5), q = r(); next = (next + 1) % N;
      pos[j] = -(x + (r() - 0.5) * (leafy ? 2.4 : 0.6)); low[i] = LINKS.y(x, z); pos[j + 1] = low[i] + 0.3 + r() * (leafy ? 2.6 : 0.6); pos[j + 2] = z + (r() - 0.5) * (leafy ? 2.4 : 0.6);   // (the town is mirrored: east is the other way in the scene)
      vel[j] = -(vx * 0.45 + Math.cos(a) * s); vel[j + 1] = 0.8 + r() * (1.8 + power * 0.22); vel[j + 2] = vz * 0.45 + Math.sin(a) * s; seed[i] = r(); ang[i] = r() * 6.283; spin[i] = (r() - 0.5) * (leafy ? 9 : 30);
      const K = kind[i] = leafy ? (q < 0.8 ? LEAF : CHIP) : spark ? SPARK : q < 0.55 ? GLASS : q < 0.82 ? TRIM : LENS, v = 0.75 + 0.5 * r(), c = K === LEAF ? [(0.10 + 0.14 * q) * v, (0.24 + 0.16 * q) * v, 0.05 * v] : K === CHIP ? [0.30 * v, 0.20 * v, 0.11 * v] : K === SPARK ? [9, 5.2, 1.5] : K === GLASS ? [0.34 * v, 0.42 * v, 0.42 * v] : K === TRIM ? [0.03, 0.03, 0.033] : [0.42 * v, 0.02, 0.015];
      rgb[j] = c[0]; rgb[j + 1] = c[1]; rgb[j + 2] = c[2]; size[i] = K === SPARK ? 0.009 : K === LEAF ? 0.040 + 0.035 * r() : K === CHIP ? 0.06 + 0.07 * r() : 0.024 + 0.050 * r() * r(); if (K === SPARK) { vel[j] *= 1.7; vel[j + 1] *= 1.25; vel[j + 2] *= 1.7; }
      life[i] = spark ? 0.2 + r() * 0.4 : 1.0 + r() * 1.2 + (leafy ? 1.1 : 0);
    }
    mesh.visible = true; write();
  }
  function write() {
    let k = 0; for (let i = 0; i < N; i++) {
      if (life[i] <= 0) continue; const j = i * 3, o = k * 4, f = kind[i] === SPARK ? 1 : Math.min(1, life[i] * 3), hot = kind[i] === SPARK ? Math.min(1, life[i] * 4) : 1; iP[o] = pos[j]; iP[o + 1] = pos[j + 1]; iP[o + 2] = pos[j + 2]; iP[o + 3] = size[i] * f; iV[o] = vel[j]; iV[o + 1] = vel[j + 1]; iV[o + 2] = vel[j + 2]; iV[o + 3] = kind[i];
      iC[o] = rgb[j] * hot; iC[o + 1] = rgb[j + 1] * hot * hot; iC[o + 2] = rgb[j + 2] * hot * hot * hot; iC[o + 3] = seed[i]; iA[k] = ang[i]; k++; }
    if (k) AIRLIGHT.sync(); F.show(k); return k;
  }
  function update(dt) {
    if (!mesh.visible) return;
    for (let i = 0, j = 0; i < N; i++, j += 3) {
      if (life[i] <= 0) continue; life[i] -= dt; if (life[i] <= 0) continue; const leaf = kind[i] === LEAF, down = pos[j + 1] <= low[i] + 0.021 && Math.abs(vel[j + 1]) < 0.4;
      vel[j + 1] -= 9.81 * dt; if (leaf) { const f = Math.exp(-3.4 * dt); vel[j] = vel[j] * f + Math.sin(ang[i] * 1.7 + seed[i] * 9) * dt * 2.2; vel[j + 1] *= f; vel[j + 2] = vel[j + 2] * f + Math.cos(ang[i] * 1.3) * dt * 2.2; }      // (a leaf is mostly held up by the air, and swings from side to side as it comes down)
      pos[j] += vel[j] * dt; pos[j + 1] += vel[j + 1] * dt; pos[j + 2] += vel[j + 2] * dt; if (!down) ang[i] += spin[i] * dt;
      if (pos[j + 1] < low[i] + 0.02) { pos[j + 1] = low[i] + 0.02; vel[j + 1] *= leaf ? 0 : -0.3; vel[j] *= 0.5; vel[j + 2] *= 0.5; spin[i] *= 0.6; }
    }
    if (!write()) mesh.visible = false;
  }
  function clear() { if (!mesh.visible) return; life.fill(0); F.show(0); mesh.visible = false; }
  function shift(o) { for (let j = 0; j < N * 3; j += 3) { pos[j] -= o.dx; pos[j + 2] += o.dz; } }      // the towns have changed places on the road (88_roads.js): everything keeps its place round the car
  return { burst, update, clear, shift, live: () => { let n = 0; for (let i = 0; i < N; i++) if (life[i] > 0) n++; return n; } };
})();

// Tire marks. Where a tire slides it leaves rubber on the ground: a dark band as wide as the tire, laid down in short pieces behind each wheel that is sliding (the
// rear pair first and darkest, all four in a hard slide), darker the harder it slides. They do not last: each piece starts to fade after eleven seconds and is gone twenty seconds after it was laid.
// A mark is not a color of its own but takes light away from what is under it, so that it is right by day, at dusk and under a lamp. On grass it is a rut, and brown.
const SKID = (() => {
  const N = 3200, LIFE = 20, pos = new Float32Array(N * 18), inf = new Float32Array(N * 24).fill(-1e9), g = new THREE.BufferGeometry(); let next = 0, T = 0, lastT = -1e9;
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('inf', new THREE.BufferAttribute(inf, 4));   // inf: when it was laid; how dark it is (less than nothing: on grass); where across the tire, -1 to 1; how far along the mark (m)
  const mat = new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, tNoise: { value: TX.noise } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.ZeroFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    vertexShader: 'attribute vec4 inf; uniform float uT; varying float vA; varying vec2 vU, vG; void main() { vA = inf.y * (1.0 - smoothstep(' + (LIFE * 0.55).toFixed(1) + ', ' + LIFE.toFixed(1) + ', uT - inf.x)); vU = inf.zw; vG = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D tNoise; varying float vA; varying vec2 vU, vG;
void main() {
 float e = abs( vU.x ), k = abs( vA ), w = fwidth( vU.x ) + 1e-4; if ( k < 0.01 ) discard;
 float streak = texture2D( tNoise, vec2( vU.x * 0.21, vU.y * 0.035 ) ).g, patchy = texture2D( tNoise, vec2( vU.x * 0.03 + 0.4, vU.y * 0.11 ) ).r, stone = texture2D( tNoise, vG * 2.1 ).b;
 float side = smoothstep( 1.0 + w * 0.5, 0.86 - w, e + ( streak - 0.5 ) * 0.30 ), press = 0.80 + 0.32 * smoothstep( 0.35, 0.80, e );      // (a tire at its limit leans on its shoulders)
 float ribs = 1.0 - 0.34 * ( smoothstep( 0.05 + w, 0.02, abs( e - 0.24 ) ) + smoothstep( 0.05 + w, 0.02, abs( e - 0.62 ) ) ) * smoothstep( 0.30, 0.06, w );
 float a = k * side * press * ribs * ( 0.50 + 1.0 * streak ) * ( 0.62 + 0.76 * patchy ) * ( vA > 0.0 ? 1.12 - 0.42 * stone : 1.25 );
 a = clamp( a * 1.25, 0.0, 0.90 ); vec3 c = vA > 0.0 ? vec3( 0.10, 0.10, 0.105 ) : vec3( 0.62, 0.34, 0.20 ); gl_FragColor = vec4( mix( vec3( 1.0 ), c, a ), a * 0.75 );
}`, extensions: { derivatives: true } });
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.visible = false; mesh.renderOrder = 1; scene.add(mesh);
  const W = [0, 1, 2, 3].map(() => ({ on: false, has: false, x: 0, z: 0, y: 0, s: 0, k: 0, e: [0, 0, 0, 0] }));   // each wheel: where its mark has got to, how long and how dark it is there, and the edge it ends in
  function quad(a, b, y0, y1, k0, k1, s0, s1) {   // a piece of mark from the edge a (two points: x, z, x, z) at height y0 to the edge b at y1; k0, k1: how dark at either end; s0, s1: how far along
    const j = next * 18, i = next * 24, Q = [a[0], y0, a[1], a[2], y0, a[3], b[2], y1, b[3], a[0], y0, a[1], b[2], y1, b[3], b[0], y1, b[1]]; next = (next + 1) % N;
    for (let q = 0; q < 6; q++) { pos[j + q * 3] = -Q[q * 3]; pos[j + q * 3 + 1] = Q[q * 3 + 1]; pos[j + q * 3 + 2] = Q[q * 3 + 2]; const end = q === 2 || q > 3; inf[i + q * 4] = T; inf[i + q * 4 + 1] = end ? k1 : k0; inf[i + q * 4 + 2] = q === 1 || q === 2 || q === 4 ? 1 : -1; inf[i + q * 4 + 3] = end ? s1 : s0; }   // (the town is mirrored: scene x = -east)
    g.attributes.position.needsUpdate = true; g.attributes.inf.needsUpdate = true; lastT = T;
  }
  function lay(c, sp) {          // every step of the player's car (60_car.js: onSkid)
    const ws = hero.wheels, seg = clamp(sp * 0.022, 0.18, 0.7);
    for (let i = 0; i < ws.length && i < 4; i++) {
      const w = ws[i], q = W[i], k = MODE !== 'drive' || w.wx === undefined ? 0 : w.front ? (c.lock ? 0 : clamp((c.skid - 0.4) * 0.9, 0, 0.42)) : clamp(c.skid * 0.95, 0, 0.64);   // (the front tires mark only in a hard slide, and not when it is the handbrake that has the rear ones locked)
      if (k < 0.06) { q.on = false; continue; }
      const y = (w.g || 0) + LINKS.y(w.wx, w.wz) + 0.022; if (!q.on || Math.abs(w.wx - q.x) + Math.abs(w.wz - q.z) > 4) { q.on = true; q.has = false; q.x = w.wx; q.z = w.wz; q.y = y; q.k = 0; q.s = i * 7.3; continue; }
      const dx = w.wx - q.x, dz = w.wz - q.z, d = Math.hypot(dx, dz); if (d < seg) continue;
      const nx = -dz / d * 0.112, nz = dx / d * 0.112, b = [w.wx - nx, w.wz - nz, w.wx + nx, w.wz + nz], a = q.has ? q.e : [q.x - nx, q.z - nz, q.x + nx, q.z + nz], soft = (w.g || 0) > 0.05 && !onRoad(w.wx, w.wz) && onGrass(w.wx, w.wz) ? -1 : 1;
      quad(a, b, q.y, y, Math.abs(q.k) * soft, k * soft, q.s, q.s + d); q.e = b; q.has = true; q.x = w.wx; q.z = w.wz; q.y = y; q.k = k; q.s += d;
    }
  }
  function update(dt) { T += dt; mat.uniforms.uT.value = T; mesh.visible = world.visible && T - lastT < LIFE; }
  function clear() { if (lastT < -1e8) return; inf.fill(-1e9); g.attributes.inf.needsUpdate = true; lastT = -1e9; mesh.visible = false; for (const q of W) q.on = false; }
  function shift(o) { for (let j = 0; j < pos.length; j += 3) { pos[j] -= o.dx; pos[j + 2] += o.dz; } g.attributes.position.needsUpdate = true; for (const q of W) { q.x += o.dx; q.z += o.dz; q.e = [q.e[0] + o.dx, q.e[1] + o.dz, q.e[2] + o.dx, q.e[3] + o.dz]; } }
  return { lay, update, clear, shift, mesh, live: () => { let n = 0; for (let i = 0; i < N; i++) if (T - inf[i * 24] < LIFE) n++; return n; } };
})();
onSkid = (c, sp) => SKID.lay(c, sp);
TOWN_HOOKS.push((t, was, over) => { if (over) SKID.shift(over); else SKID.clear(); });   // another town: its streets are clean (over: the car has driven there, and is still on the same road)

// Tire smoke. In a hard slide (well sideways, or the rear wheels locked at speed) the rear tires give off gray-white smoke: soft puffs that start small at the tire,
// get carried a little the way the car was going, rise, spread out and thin away over two to three seconds. The harder the slide, the more and the thicker.
const SMOKE = (() => {
  const N = 600, pos = new Float32Array(N * 3), vel = new Float32Array(N * 3), born = new Float32Array(N).fill(-1e9), life = new Float32Array(N).fill(1), thick = new Float32Array(N), seed = new Float32Array(N), turn = new Float32Array(N), far = new Float32Array(N), acc = [0, 0], order = [], ahead = new THREE.Vector3(); let next = 0, T = 0, lastT = -1e9;
  const F = flockOf(N), iP = F.set('iP', 4), iQ = F.set('iQ', 4);        // iP: its middle, how big it is; iQ: how old (0 to 1), how thick, a number of its own, how far round it has turned
  const mat = new THREE.ShaderMaterial({ uniforms: AIRLIGHT.U, transparent: true, depthWrite: false,
    vertexShader: AIRLIGHT.glsl + `
attribute vec2 cor; attribute vec4 iP, iQ; varying vec2 vP, vQ, vL2; varying vec4 vI; varying vec3 vS, vA, vE, vL, vUp; varying float vH, vF;
void main() {
 vec4 mv = viewMatrix * vec4( iP.xyz, 1.0 ); float c = cos( iQ.w ), s = sin( iQ.w ); mat2 R = mat2( c, s, - s, c ); vP = cor; vQ = R * cor; vL = mat3( viewMatrix ) * uSunV; vL2 = R * vL.xy; vUp = mat3( viewMatrix ) * vec3( 0.0, 1.0, 0.0 );
 vI = vec4( iQ.x, iQ.y * smoothstep( 1.2, 4.2, - mv.z ), iQ.z, 0.0 );      // (thinned right in front of the camera, so that it never fogs the whole picture)
 vec3 o = ( cor.x * vec3( viewMatrix[ 0 ][ 0 ], viewMatrix[ 1 ][ 0 ], viewMatrix[ 2 ][ 0 ] ) + cor.y * vec3( viewMatrix[ 0 ][ 1 ], viewMatrix[ 1 ][ 1 ], viewMatrix[ 2 ][ 1 ] ) ) * iP.w, p = iP.xyz + o * 0.6; p.y = max( p.y, uFloor + 0.15 ); vH = iP.y + o.y - uFloor;
 vec4 t = townAt( p ); vec3 q = p - uTail.xyz; vS = uSunC * sunAt( p ); vA = skyAll() * t.a; vE = t.rgb * 0.19 + beamAt( p ) * 0.40 + vec3( 1.0, 0.035, 0.02 ) * uTail.w * 0.75 / ( 0.35 + dot( q, q ) );
 vF = 1.6 * pow( max( dot( normalize( p - cameraPosition ), uSunV ), 0.0 ), 7.0 ); mv.xy += cor * iP.w; gl_Position = projectionMatrix * mv;
}`,
    fragmentShader: `
uniform sampler2D tNoise; varying vec2 vP, vQ, vL2; varying vec4 vI; varying vec3 vS, vA, vE, vL, vUp; varying float vH, vF;
void main() {
 float r2 = dot( vP, vP ); if ( r2 > 1.0 || vI.y < 0.003 ) discard; vec2 q = vQ * ( 0.16 - 0.045 * vI.x ) + vec2( vI.z * 7.31, vI.z * 3.17 );
 float a = texture2D( tNoise, q ).r, b = texture2D( tNoise, q * 1.6 + vec2( vI.x * 0.05, 0.3 ) ).g, n = a * 0.64 + b * 0.36, d = ( 1.0 - r2 ) * 1.15 + ( n - 0.5 ) * 2.3 - mix( 0.20, 0.55, vI.x );
 float al = smoothstep( 0.0, 0.85, d ) * vI.y * smoothstep( 0.0, 0.45, vH ) * smoothstep( 1.0, 0.66, r2 ); if ( al < 0.004 ) discard;
 // what stands between this part of the puff and the light: thicker smoke a little way toward it
 float n2 = texture2D( tNoise, q + vL2 * 0.024 ).r * 0.64 + texture2D( tNoise, ( q + vL2 * 0.012 ) * 1.6 + vec2( vI.x * 0.05, 0.3 ) ).g * 0.36, lit = clamp( 1.0 - ( n2 - n ) * 5.0, 0.25, 1.6 );
 vec3 N = normalize( vec3( vP, sqrt( 1.0 - r2 ) * 0.8 + 0.2 ) ); float s = clamp( 0.42 + 0.58 * dot( N, vL ), 0.0, 1.0 ) * lit, up = 0.60 + 0.40 * dot( N, vUp );
 vec3 c = vec3( 0.80, 0.80, 0.815 ) * ( vS * ( 0.62 * s + vF * ( 1.0 - 0.8 * al ) * 0.35 ) + vA * up * ( 0.70 + 0.24 * lit ) + vE * ( 0.55 + 0.45 * lit ) );
 gl_FragColor = vec4( c, al );
#include <tonemapping_fragment>
#include <encodings_fragment>
}` });
  const mesh = new THREE.Mesh(F.g, mat); mesh.frustumCulled = false; mesh.visible = false; mesh.renderOrder = 7; scene.add(mesh);
  function puff(x, y, z, vx, vz, k) {
    const i = next, r = Math.random, o = i * 3; next = (next + 1) % N;
    pos[o] = -x + (r() - 0.5) * 0.3; pos[o + 1] = y + 0.3; pos[o + 2] = z + (r() - 0.5) * 0.3; vel[o] = -(vx * 0.35 + (r() - 0.5) * 1.4); vel[o + 1] = 0.45 + r() * 0.5; vel[o + 2] = vz * 0.35 + (r() - 0.5) * 1.4;
    born[i] = lastT = T; life[i] = 2.2 + r() * 1.2; thick[i] = (0.16 + 0.17 * k) * (0.7 + 0.3 * r()); seed[i] = r(); turn[i] = r() * 6.283;
  }
  function update(dt) {
    T += dt;
    if (MODE === 'drive' && world.visible) {
      const sp = Math.hypot(P.v, P.kl), side = clamp((P.skid - 0.45) * 1.8, 0, 1), lock = P.lock ? clamp((sp - 8) / 14, 0, 0.7) : 0, k = Math.max(side, lock);
      if (k > 0.02 && sp > 4) {
        const s = Math.sin(P.h), c = Math.cos(P.h), vx = s * P.v + c * P.kl, vz = c * P.v - s * P.kl; let j = 0;
        for (const w of hero.wheels) { if (w.front || w.wx === undefined || j > 1) continue;
          acc[j] += dt * 36 * k; while (acc[j] >= 1) { acc[j] -= 1; puff(w.wx, (w.g || 0) + LINKS.y(w.wx, w.wz), w.wz, vx, vz, k); } j++; }
      } else acc[0] = acc[1] = 0;
    }
    const live = T - lastT < 3.5; mesh.visible = live && world.visible; if (!live) return;
    const f = Math.exp(-1.6 * dt), d = camera.getWorldDirection(ahead), c = camera.position; order.length = 0;
    for (let i = 0; i < N; i++) {
      if (T - born[i] > life[i]) continue; const o = i * 3, w = seed[i] * 40 + (T - born[i]) * 1.7; vel[o] = vel[o] * f + Math.sin(w) * 0.5 * dt; vel[o + 1] = vel[o + 1] * f + 0.25 * dt; vel[o + 2] = vel[o + 2] * f + Math.cos(w * 1.3) * 0.5 * dt;
      pos[o] += vel[o] * dt; pos[o + 1] += vel[o + 1] * dt; pos[o + 2] += vel[o + 2] * dt; turn[i] += (seed[i] - 0.5) * 0.9 * dt; far[i] = (pos[o] - c.x) * d.x + (pos[o + 1] - c.y) * d.y + (pos[o + 2] - c.z) * d.z; order.push(i);
    }
    order.sort((a, b) => far[b] - far[a]);       // (the farthest first, so that the nearer ones lie over them)
    for (let k = 0; k < order.length; k++) { const i = order[k], o = i * 3, q = k * 4, a = clamp((T - born[i]) / life[i], 0, 1), e = iP; e[q] = pos[o]; e[q + 1] = pos[o + 1]; e[q + 2] = pos[o + 2]; e[q + 3] = 0.42 + 2.15 * Math.sqrt(a); iQ[q] = a; iQ[q + 1] = thick[i] * Math.min(1, a * 9) * Math.pow(1 - a, 1.35); iQ[q + 2] = seed[i]; iQ[q + 3] = turn[i]; }
    AIRLIGHT.sync(); F.show(order.length);
  }
  function clear() { if (lastT < -1e8) return; born.fill(-1e9); F.show(0); lastT = -1e9; mesh.visible = false; }
  function shift(o) { for (let j = 0; j < N * 3; j += 3) { pos[j] -= o.dx; pos[j + 2] += o.dz; } }
  function burst(x, z, vx, vz, k) { const n = Math.round(4 + 10 * k); for (let i = 0; i < n; i++) puff(x + (Math.random() - 0.5) * 1.2, 0.1 + LINKS.y(x, z), z + (Math.random() - 0.5) * 1.2, vx * 1.6, vz * 1.6, k * 0.8); }   // a hard crash throws up a cloud of dust and grit where the cars met
  return { update, clear, shift, burst, live: () => { let n = 0; for (let i = 0; i < N; i++) if (T - born[i] <= life[i]) n++; return n; }, mesh };
})();
TOWN_HOOKS.push((t, was, over) => { if (over) { SMOKE.shift(over); DEBRIS.shift(over); } else SMOKE.clear(); });
