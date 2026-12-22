// =====================================================================================
// Environment: sky, sun, reflections, fog, clouds, far backdrop, lake water, time of day
// =====================================================================================
const sky = new THREE.Sky(); sky.scale.setScalar(6000); sky.material.fog = false; scene.add(sky);
const WIND = { value: 0 };                       // clock for the breeze in the trees
const sunLight = new THREE.DirectionalLight(0xffffff, 1); sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048); sunLight.shadow.bias = -0.0004; sunLight.shadow.normalBias = 0.04;
Object.assign(sunLight.shadow.camera, { left: -95, right: 95, top: 95, bottom: -95, near: 1, far: 800 });
scene.add(sunLight); scene.add(sunLight.target);
const hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 0.3); scene.add(hemi);
scene.fog = new THREE.Fog(0xbfd3e6, 260, 1900);
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene(); const envSky = new THREE.Sky(); envSky.scale.setScalar(1000); envScene.add(envSky);
const envGround = new THREE.Mesh(new THREE.CircleGeometry(1500, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x444444 })); envGround.position.y = -6; envScene.add(envGround);
let envRT = null;
const sunDir = new THREE.Vector3();          // scene-space direction to the sun (scene x = -east)

// clouds: one soft noise sheet high above, fading out toward its rim
const cloudMat = new THREE.MeshBasicMaterial({
  map: (() => {
    const S = 1024, c = pixelTex(S, (x, y) => {
      const u = x / S, v = y / S, n = fbm(nzA, u * 8 + 3, v * 8 + 5, 5, 8), m = fbm(nzB, u * 3, v * 3, 2, 4); let a = clamp((n * 0.75 + m * 0.5 - 0.62) * 3.8, 0, 1);
      const r = Math.hypot(u - 0.5, v - 0.5) * 2, f = clamp((1 - r) * 1.5, 0, 1); a *= f * f; const g = 225 + n * 30; return [g, g, g, a * 235];
    }, { raw: true }); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return t;
  })(), transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide
});
const clouds = new THREE.Mesh(new THREE.CircleGeometry(15000, 48).rotateX(Math.PI / 2), cloudMat); clouds.position.y = 1900; clouds.renderOrder = -5; scene.add(clouds);

// far backdrop: hazy hills all round, far shore and mountains to the west across the lake
const backMat = new THREE.MeshBasicMaterial({
  map: (() => {
    const W = 4096, Hh = 256, c = mkCanvas(W, Hh), g = c.getContext('2d'); const r = mulberry(99);
    const X = az => W * (1 - az / 360);
    const ridge = (base, amp, f, seed, colr, a0 = 0, a1 = 360) => {
      g.fillStyle = colr; g.beginPath(); g.moveTo(X(a1), Hh);
      for (let az = a1; az >= a0; az -= 0.25) { const t = az * f; const y = base - amp * (0.5 * Math.sin(t * 0.21 + seed) + 0.3 * Math.sin(t * 0.63 + seed * 2.1) + 0.2 * Math.sin(t * 1.7 + seed * 3.3) + 0.12 * Math.sin(t * 4.1 + seed)); const fade = Math.min(1, (az - a0) / 12, (a1 - az) / 12); g.lineTo(X(az), base + 30 - (base + 30 - y) * Math.max(0, fade)); }
      g.lineTo(X(a0), Hh); g.closePath(); g.fill();
    };
    g.clearRect(0, 0, W, Hh);
    // Olympic Mountains, far to the west (snow-capped), only between SW and NW. Horizon sits near row 191.
    ridge(158, 36, 1.9, 1.3, 'rgba(170,188,212,0.96)', 215, 330);
    g.globalCompositeOperation = 'source-atop'; g.fillStyle = 'rgba(246,249,253,0.8)'; g.fillRect(X(330), 100, X(215) - X(330), 36); g.globalCompositeOperation = 'source-over';
    ridge(178, 9, 2.6, 4.1, 'rgba(150,170,192,0.97)');                  // distant ridge line all round
    ridge(186, 7, 5.3, 2.2, 'rgba(112,138,146,1)');                     // nearer wooded hills / far shore
    for (let i = 0; i < 2600; i++) { const az = r() * 360, x = X(az), y = 178 + r() * 12; g.fillStyle = r() < 0.5 ? 'rgba(88,116,112,0.9)' : 'rgba(100,128,120,0.9)'; g.fillRect(x, y, 2 + r() * 3, 3 + r() * 6); }
    const gr = g.createLinearGradient(0, 178, 0, 194); gr.addColorStop(0, 'rgba(195,214,232,0)'); gr.addColorStop(1, 'rgba(195,214,232,1)'); g.fillStyle = gr; g.fillRect(0, 178, W, 16);
    g.fillStyle = 'rgb(195,214,232)'; g.fillRect(0, 194, W, Hh - 194);
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.wrapS = THREE.RepeatWrapping; return t;
  })(), transparent: true, depthWrite: false, fog: false, side: THREE.BackSide
});
const backdrop = new THREE.Mesh(new THREE.CylinderGeometry(5200, 5200, 640, 72, 1, true), backMat); backdrop.position.y = 160; backdrop.renderOrder = -4; scene.add(backdrop);

// stars (night only)
const stars = (() => { const p = [], r = mulberry(4); for (let i = 0; i < 1400; i++) { const a = r() * 6.283, e = Math.asin(r() * 0.98 + 0.02); p.push(Math.cos(a) * Math.cos(e) * 5600, Math.sin(e) * 5600, Math.sin(a) * Math.cos(e) * 5600); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 1.6, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.85, depthWrite: false })); m.visible = false; scene.add(m); return m; })();

// lake: a polygon mesh (no water under the land), with moving ripples and sky reflection
const waterMat = new THREE.MeshStandardMaterial({ color: C(0x1c4d60), roughness: 0.2, metalness: 0.0, normalMap: TX.waterN, normalScale: new THREE.Vector2(0.38, 0.38), envMapIntensity: 1.0, side: THREE.DoubleSide });
waterMat.onBeforeCompile = sh => {
  sh.uniforms.uT = { value: 0 }; waterMat.userData.sh = sh;
  const chunk = THREE.ShaderChunk.normal_fragment_maps.split('texture2D( normalMap, vUv )').join('((texture2D( normalMap, vUv + uT * vec2( 0.011, 0.005 ) ) + texture2D( normalMap, vUv * 0.43 - uT * vec2( 0.004, 0.008 ) )) * 0.5)');
  sh.fragmentShader = 'uniform float uT;\n' + sh.fragmentShader.replace('#include <normal_fragment_maps>', chunk);
};
const moon = new THREE.Mesh(new THREE.CircleGeometry(105, 28), new THREE.MeshBasicMaterial({ color: 0xf2f5ff, fog: false, toneMapped: false })); moon.visible = false; scene.add(moon);
const WATER_Y = -0.55;

const TODS = {
  day: { label: 'day', az: 222, el: 46, turb: 3.2, ray: 2.1, mie: 0.004, mieG: 0.8, exposure: 0.5, sunI: 3.2, sunCol: 0xfff3e2, hemiSky: 0xcfe2ff, hemiGnd: 0x6d675a, hemiI: 0.28, fog: 0xc3d6e8, fogNear: 300, fogFar: 2300, envG: 0x5a574e, cloud: [2.5, 2.5, 2.6], cloudA: 0.95, back: 0xffffff, envI: 1.0, night: 0 },
  sunset: { label: 'sunset', az: 284, el: 4.2, turb: 8, ray: 2.6, mie: 0.006, mieG: 0.9, exposure: 0.62, sunI: 2.6, sunCol: 0xffa25a, hemiSky: 0xa9b6dd, hemiGnd: 0x5a473c, hemiI: 0.32, fog: 0xd8ab8e, fogNear: 240, fogFar: 2100, envG: 0x3c3027, cloud: [2.6, 1.55, 1.05], cloudA: 0.95, back: 0xf3b9a0, envI: 1.0, night: 0.55 },
  night: { label: 'night', az: 150, el: 38, sunEl: -11, sunAz: 300, turb: 6, ray: 1.2, mie: 0.004, mieG: 0.8, exposure: 1.1, sunI: 0.55, sunCol: 0x9db6ff, hemiSky: 0x33447a, hemiGnd: 0x15130f, hemiI: 0.6, fog: 0x0a0f1e, fogNear: 180, fogFar: 1700, envG: 0x05070a, cloud: [0.05, 0.07, 0.12], cloudA: 0.5, back: 0x1b2438, envI: 0.5, night: 1 }
};
let TOD = TODS.day, todName = 'day';
function setTOD(name) {
  const t = TODS[name]; TOD = t; todName = name;
  const sAz = (t.sunAz !== undefined ? t.sunAz : t.az) * D2R, sEl = (t.sunEl !== undefined ? t.sunEl : t.el) * D2R;
  const skySun = new THREE.Vector3(-Math.sin(sAz) * Math.cos(sEl), Math.sin(sEl), Math.cos(sAz) * Math.cos(sEl));
  for (const s of [sky, envSky]) { const u = s.material.uniforms; u.sunPosition.value.copy(skySun); u.turbidity.value = t.turb; u.rayleigh.value = t.ray; u.mieCoefficient.value = t.mie; u.mieDirectionalG.value = t.mieG; }
  sunDir.set(-Math.sin(t.az * D2R) * Math.cos(t.el * D2R), Math.sin(t.el * D2R), Math.cos(t.az * D2R) * Math.cos(t.el * D2R));
  sunLight.color.copy(C(t.sunCol)); sunLight.intensity = t.sunI;
  hemi.color.copy(C(t.hemiSky)); hemi.groundColor.copy(C(t.hemiGnd)); hemi.intensity = t.hemiI;
  scene.fog.color.copy(C(t.fog)); scene.fog.near = t.fogNear; scene.fog.far = t.fogFar;
  renderer.toneMappingExposure = t.exposure;
  envGround.material.color.copy(C(t.envG));
  cloudMat.color.setRGB(t.cloud[0], t.cloud[1], t.cloud[2]); cloudMat.opacity = t.cloudA; backMat.color.copy(C(t.back));
  stars.visible = t.night >= 1; moon.visible = t.night >= 1;
  sky.visible = envSky.visible = t.night < 1; scene.background = t.night >= 1 ? C(0x070b17) : null; envScene.background = t.night >= 1 ? C(0x0b1122) : null;
  if (envRT) envRT.dispose();
  envRT = pmrem.fromScene(envScene, 0, 1, 4000); scene.environment = envRT.texture;
  NIGHT.on = t.night >= 0.5; NIGHT.level = t.night;
  for (const h of NIGHT.hooks) h(t);
}
function updateEnv(dt, time, cx, cz) {
  // cx, cz: scene-space point the shadow box follows
  sunLight.target.position.set(cx, 0, cz); sunLight.position.set(cx + sunDir.x * 320, sunDir.y * 320, cz + sunDir.z * 320);
  if (waterMat.userData.sh) waterMat.userData.sh.uniforms.uT.value = time; WIND.value = time;
  clouds.rotation.y = time * 0.0016; clouds.position.x = camera.position.x; clouds.position.z = camera.position.z;
  backdrop.position.x = camera.position.x; backdrop.position.z = camera.position.z; stars.position.copy(camera.position);
  if (moon.visible) { moon.position.set(camera.position.x + sunDir.x * 5300, camera.position.y + sunDir.y * 5300, camera.position.z + sunDir.z * 5300); moon.lookAt(camera.position); }
}
