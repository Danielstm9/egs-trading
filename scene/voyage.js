// Scène d'ouverture pilotée par le défilement : usine → camion → client.
import * as T from '../vendor/three.bundle.min.js';
import { buildTruck, palletKinds, logoReady, WHEEL_R, AXLES, M } from './truck.js';
import { buildWorld, makeGround, makeSky, layout, letterGeo, pointAt, RC, ROAD_Z, DEPOT_X } from './world.js';

const section = document.getElementById('voyage'), canvas = document.getElementById('voyageCanvas');
const root = document.documentElement, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = Math.min(innerWidth, innerHeight) < 600 || matchMedia('(pointer: coarse)').matches;
const { clamp, lerp, smoothstep } = T.MathUtils;
const ss = (p, a, b) => smoothstep(p, a, b);
const V = (x, y, z) => new T.Vector3(x, y, z);

const fail = (e) => { console.warn('Scène 3D indisponible', e); section.classList.add('voyage--fallback'); };
try { await start(); } catch (e) { fail(e); }

async function start() {
  const renderer = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  await Promise.all([logoReady, document.fonts.load('700 40px Outfit').catch(() => {})]);
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(innerWidth / innerHeight < 0.8 ? 46 : 32, 1, 0.1, 4000);
  scene.fog = new T.FogExp2(0x1a0d13, 0.006);
  const portrait = innerWidth / innerHeight < 0.8;

  const sky = makeSky(); scene.add(sky.mesh);
  const ground = makeGround(small ? 512 : 1024); scene.add(ground.mirror);
  const stock = palletKinds(), kinds = stock.full, world = buildWorld(scene, { portrait, roadMat: ground.roadMat, roads: ground.roads, kinds: stock.lite });
  const truck = buildTruck(kinds); scene.add(truck.root);

  /* Reflets d'ambiance : studio sombre avec bandeaux lumineux */
  {
    const s = new T.Scene(), pm = new T.PMREMGenerator(renderer);
    const b = (c, i, w, h, d, x, y, z) => { const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i), side: T.DoubleSide })); m.position.set(x, y, z); s.add(m); };
    b(0x2b1a22, 1, 60, 40, 60, 0, 10, 0); b(0x0a0809, 1, 58, 0.1, 58, 0, -2, 0);
    b(0xffe6d2, 9, 24, 1.2, 0.2, 0, 9, 22); b(0xffd2a8, 7, 16, 0.8, 0.2, -10, 4, -22); b(0xd8c8ff, 4, 0.2, 5, 14, 24, 9, 0); b(0xffffff, 5, 20, 0.2, 2.5, 0, 20, 4); b(0xb04a60, 3, 0.2, 3, 30, -26, 3, 0);
    scene.environment = pm.fromScene(s, 0.03).texture; pm.dispose();
  }
  const hemi = new T.HemisphereLight(0xb8a4b4, 0x2a1a1c, 0.7), key = new T.DirectionalLight(0xffdcc4, 1.6);
  key.castShadow = true; key.shadow.mapSize.setScalar(small ? 1024 : 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03;
  Object.assign(key.shadow.camera, { left: -26, right: 26, top: 22, bottom: -22, near: 1, far: 160 });
  scene.add(hemi, key, key.target);
  const beam = new T.SpotLight(0xffecd2, 0, 90, 0.42, 0.7, 1.3); truck.tractor.add(beam, beam.target); beam.position.set(1.7, 0.9, 0); beam.target.position.set(22, -0.4, 0);
  for (const [z, c, s, par, x, y] of [[0.9, 0xffe8cc, 2.2, truck.tractor, 1.62, 0.88], [-0.9, 0xffe8cc, 2.2, truck.tractor, 1.62, 0.88], [0.92, 0xff1828, 1.3, truck.trailer, -12.3, 0.86], [-0.92, 0xff1828, 1.3, truck.trailer, -12.3, 0.86]]) {
    const sp = new T.Sprite(new T.SpriteMaterial({ map: world.glowTex, color: c, transparent: true, opacity: 0.3, depthWrite: false, blending: T.AdditiveBlending, fog: false })); sp.scale.setScalar(s); sp.position.set(x, y, z); par.add(sp);
  }

  /* Mot 1 : SOURCING, le O est une roue de la remorque */
  const oX = -3.2 + AXLES[0], l1 = layout(['SOURCING'], 1.0, 0.045), w1 = new T.Group(); scene.add(w1);
  const m1 = new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4, emissive: 0xfff1ea, emissiveIntensity: 0.5 }), m1s = new T.MeshStandardMaterial({ color: 0x5a1f2d, roughness: 0.4 });
  const word1 = l1.letters.filter((q) => q.ch !== 'O').map((q, i) => {
    const mesh = new T.Mesh(letterGeo(q, 0.16, 0.012), [m1, m1s]); mesh.castShadow = true;
    const piv = new T.Group(); piv.position.set(oX + q.x - l1.o.x, 0.02, 1.36); piv.add(mesh); w1.add(piv); return { piv, i, x: piv.position.x };
  });
  const c1 = V(oX - l1.o.x, 0, 1.4);

  // Bande blanche du pneu : la roue se lit alors comme un O
  const oRing = new T.Mesh(new T.RingGeometry(0.345, 0.503, 96), new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.45, emissive: 0xfff1ea, emissiveIntensity: 0.4, transparent: true, depthWrite: false }));
  oRing.position.set(AXLES[0], WHEEL_R, 1.05 + 0.2); truck.trailer.add(oRing);

  /* Pluie */
  const RN = small ? 700 : 1600, rp = new Float32Array(RN * 6), re = new Float32Array(RN * 2);
  for (let i = 0; i < RN; i++) { const x = Math.random(), y = Math.random(), z = Math.random(); rp.set([x, y, z, x, y, z], i * 6); re[i * 2 + 1] = 1; }
  const rg = new T.BufferGeometry(); rg.setAttribute('position', new T.BufferAttribute(rp, 3)); rg.setAttribute('e', new T.BufferAttribute(re, 1));
  const ru = { t: { value: 0 }, c: { value: V(0, 0, 0) }, o: { value: 1 } };
  const rain = new T.LineSegments(rg, new T.ShaderMaterial({ uniforms: ru, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
    vertexShader: 'attribute float e;uniform float t;uniform vec3 c;varying float a;void main(){vec3 B=vec3(26.,13.,26.);vec3 q=position*B;q.y-=t*(11.+position.x*4.);q.x-=t*.9;q=mod(q-c,B)-B*.5+c;q.y+=e*.38;q.x+=e*.03;a=(.35+.65*e)*step(0.,q.y);vec4 m=viewMatrix*vec4(q,1.);a*=smoothstep(1.2,4.,-m.z);gl_Position=projectionMatrix*m;}',
    fragmentShader: 'varying float a;uniform float o;void main(){gl_FragColor=vec4(vec3(1.,.9,.86),a*o*.17);}' })); rain.frustumCulled = false; scene.add(rain);

  /* Rendu */
  const rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: small ? 2 : 4 });
  const comp = new T.EffectComposer(renderer, rt); comp.addPass(new T.RenderPass(scene, cam));
  const bloom = new T.UnrealBloomPass(new T.Vector2(256, 256), 0.3, 0.5, 1.15); comp.addPass(bloom); comp.addPass(new T.OutputPass());
  let ratio = Math.min(devicePixelRatio || 1, small ? 1.6 : 1.75), W = 0, H = 0;
  const resize = () => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; W = w; H = h; renderer.setPixelRatio(ratio); renderer.setSize(w, h, false); comp.setPixelRatio(ratio); comp.setSize(w, h); cam.aspect = w / h; };
  new ResizeObserver(resize).observe(canvas); resize();

  /* Courbe de progression du camion (interpolation monotone) */
  const K = [[0, 2.6], [0.1, 0], [0.44, 0], [0.5, 62], [0.6, world.sIn - 26], [0.72, world.sOut + 12], [0.8, world.sEnd - 200], [0.9, world.sEnd - 34], [0.97, world.sEnd + 24], [1, world.sEnd + 24]];
  const dl = K.slice(1).map((k, i) => (k[1] - K[i][1]) / (k[0] - K[i][0])), tn = K.map((_, i) => i === 0 || i === K.length - 1 ? 0 : dl[i - 1] * dl[i] <= 0 ? 0 : 2 * dl[i - 1] * dl[i] / (dl[i - 1] + dl[i]));
  const travel = (p) => { let i = 0; while (i < K.length - 2 && p > K[i + 1][0]) i++; const h = K[i + 1][0] - K[i][0], t = clamp((p - K[i][0]) / h, 0, 1), a = t * t, b = a * t; return (2 * b - 3 * a + 1) * K[i][1] + (b - 2 * a + t) * h * tn[i] + (3 * a - 2 * b) * K[i + 1][1] + (b - a) * h * tn[i + 1]; };

  const fA = V(), fB = V(), kp = V(), ax = V();
  let last = null;
  const placeTruck = (s) => {
    pointAt(s, fA); pointAt(s - 3.7, fB); const d = fA.clone().sub(fB).normalize();
    truck.tractor.position.copy(fA); truck.tractor.rotation.y = Math.atan2(-d.z, d.x);
    kp.copy(fA).addScaledVector(d, -3.2); pointAt(s - 10.9, ax); const e = kp.clone().sub(ax).normalize();
    truck.trailer.position.copy(kp); truck.trailer.rotation.y = Math.atan2(-e.z, e.x);
    truck.spin(s); last = { d, e };
  };

  /* Plans de caméra */
  const UP = V(0, 1, 0), NORTH = V(0, 0, -1), tanH = () => Math.tan(cam.fov * Math.PI / 360);
  const fit = (w, h) => Math.max(w / 2 / (tanH() * cam.aspect), h / 2 / tanH());
  const at = (o, f, r, u) => o.clone().addScaledVector(last.d, f).add(V(-last.d.z * r, u, last.d.x * r));
  const two = V(RC.x - world.l2.o.x, 0, RC.y + world.l2.o.y + world.cap2 / 2 - world.l2.height / 2);
  const shots = [
    [0.0, () => { const x = truck.trailer.position.x + AXLES[0]; const k = fit(0.95, 1.0); return [V(x + 0.45, 0.66, 1.25 + k), V(x + 0.06, 0.43, 1.2), UP]; }],
    [0.13, () => { const k = fit(l1.width * 1.14, 3.9); return [V(c1.x + 0.5, 1.15, 1.4 + k), V(c1.x, portrait ? 2.0 : 1.32, 1.4), UP]; }],
    [0.19, () => { const k = fit(l1.width * 1.14, 3.9); return [V(c1.x - 0.5, 1.2, 1.4 + k), V(c1.x, portrait ? 2.0 : 1.32, 1.4), UP]; }],
    [0.27, () => { const k = fit(portrait ? 21 : 33, 13); return [V(-7, 5.2, k), V(portrait ? -14 : -13.5, 2.9, 0), UP]; }],
    [0.42, () => { const k = fit(portrait ? 20 : 27, 10); return [V(4, 3.4, k), V(-8.5, 2.5, 0), UP]; }],
    [0.49, () => [at(fA, portrait ? 21 : 15, portrait ? 9 : 8.5, 1.5), at(fA, -4.5, 0, 2.2), UP]],
    [0.545, () => [at(fA, 6, 26, 11), at(fA, -5, 0, 1), UP]],
    [0.605, () => [V(fA.x, 105, fA.z + 34), V(fA.x, 0, fA.z - 6), NORTH.clone().lerp(UP, 0.25)]],
    [0.665, () => { const k = fit(world.l2.width * 1.1, world.l2.height * 1.7); return [V(two.x, k, two.z + 2), two, NORTH]; }],
    [0.71, () => { const k = fit(world.l2.width * 1.06, world.l2.height * 1.7); return [V(two.x, k, two.z + 2), two, NORTH]; }],
    [0.785, () => [at(fA, -40, 9, 9), at(fA, 26, 0, 5), UP]],
    [0.86, () => [at(fA, -34, 3.5, 4.2), at(fA, 40, 0, 9), UP]],
    [0.93, () => finale(1)], [1.0, () => finale(0.94)],
  ];
  const finale = (z) => { const k = fit(world.l3.width * (portrait ? 1.12 : 1.22), world.base3 + world.l3.height + 22) * z; return [V(DEPOT_X - k, 7.5, ROAD_Z + 0.4), V(DEPOT_X, (world.base3 + world.l3.height) * 0.56, ROAD_Z), UP]; };
  const pos = V(), tgt = V(), up = V();
  const shoot = (p) => {
    let i = 0; while (i < shots.length - 2 && p > shots[i + 1][0]) i++;
    const t = clamp((p - shots[i][0]) / (shots[i + 1][0] - shots[i][0]), 0, 1), e = t * t * (3 - 2 * t), a = shots[i][1](), b = shots[i + 1][1]();
    tgt.lerpVectors(a[1], b[1], e); up.lerpVectors(a[2], b[2], e).normalize();
    // Distance interpolée en échelle logarithmique : zoom régulier du macro au plan large
    const da = a[0].clone().sub(a[1]), db = b[0].clone().sub(b[1]), la = da.length(), lb = db.length();
    pos.lerpVectors(da.divideScalar(la), db.divideScalar(lb), e).normalize().multiplyScalar(Math.exp(lerp(Math.log(la), Math.log(lb), e))).add(tgt);
  };

  /* Ambiance : crépuscule → nuit → aube */
  const C = (h) => new T.Color(h);
  const moods = [
    [0.0, { top: C(0x120b14), mid: C(0x3a2030), hor: C(0x9c5a50), glow: C(0xe0784a), fog: C(0x3a1e26), den: 0.008, hemi: 0.75, key: 1.5, env: 0.75, halo: 0.6, exp: 1.12 }],
    [0.46, { top: C(0x120b14), mid: C(0x3a2030), hor: C(0x9c5a50), glow: C(0xe0784a), fog: C(0x3a1e26), den: 0.007, hemi: 0.75, key: 1.3, env: 0.75, halo: 0.65, exp: 1.12 }],
    [0.6, { top: C(0x07060c), mid: C(0x1b111d), hor: C(0x3e2028), glow: C(0x552430), fog: C(0x150c12), den: 0.0009, hemi: 1.5, key: 1.5, env: 0.8, halo: 0.7, exp: 1.5 }],
    [0.73, { top: C(0x07060c), mid: C(0x1b111d), hor: C(0x4e2630), glow: C(0x7a3034), fog: C(0x1a0e14), den: 0.0009, hemi: 1.5, key: 1.5, env: 0.8, halo: 0.7, exp: 1.5 }],
    [0.83, { top: C(0x2b2338), mid: C(0x8a4a58), hor: C(0xe08a68), glow: C(0xff9a58), fog: C(0x8a4e50), den: 0.0022, hemi: 1.1, key: 0.9, env: 0.7, halo: 0.45, exp: 1.05 }],
    [0.95, { top: C(0x6d6a8c), mid: C(0xe0a596), hor: C(0xffcf9e), glow: C(0xffb060), fog: C(0xc4806c), den: 0.0017, hemi: 1.5, key: 1.1, env: 0.8, halo: 0.12, exp: 0.9 }],
    [1.01, { top: C(0x6f6b94), mid: C(0xdd9c8c), hor: C(0xffca90), glow: C(0xffb868), fog: C(0xc98872), den: 0.0016, hemi: 1.6, key: 1.1, env: 0.8, halo: 0.05, exp: 0.9 }],
  ];
  const mood = (p) => {
    let i = 0; while (i < moods.length - 2 && p > moods[i + 1][0]) i++;
    const a = moods[i][1], b = moods[i + 1][1], t = ss(p, moods[i][0], moods[i + 1][0]), n = (k) => lerp(a[k], b[k], t);
    for (const k of ['top', 'mid', 'hor', 'glow']) sky.u[k].value.lerpColors(a[k], b[k], t);
    scene.fog.color.lerpColors(a.fog, b.fog, t); scene.fog.density = n('den');
    hemi.intensity = n('hemi'); key.intensity = n('key'); scene.environmentIntensity = n('env'); renderer.toneMappingExposure = n('exp');
    world.halos.material.opacity = n('halo'); world.pool.material.opacity = n('halo') * 0.36;
    sky.u.stars.value = ss(p, 0.5, 0.62) * (1 - ss(p, 0.76, 0.86)); sky.u.gdir.value.set(lerp(0.35, 1, ss(p, 0.55, 0.75)), 0.05, lerp(-1, 0, ss(p, 0.55, 0.75)));
  };

  /* Pointeur : parallaxe et ondes dans les flaques */
  const mouse = { x: 0, y: 0, sx: 0, sy: 0 }, ray = new T.Raycaster(), plane = new T.Plane(UP, 0), hit = V(), lh = V(99, 0, 99); let hi = 0, time = 0;
  section.addEventListener('pointermove', (e) => {
    mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = e.clientY / innerHeight * 2 - 1;
    ray.setFromCamera(new T.Vector2(mouse.x, 1 - (e.clientY - canvas.getBoundingClientRect().top) / H * 2), cam);
    if (ray.ray.intersectPlane(plane, hit) && hit.distanceTo(cam.position) < 60 && hit.distanceTo(lh) > 0.35) { ground.U.uHits.value[hi++ % 8].set(hit.x, hit.z, time); lh.copy(hit); }
  }, { passive: true });

  const caps = [...section.querySelectorAll('[data-from]')], dots = [...section.querySelectorAll('[data-step]')], bar = section.querySelector('.voyage__bar i');
  const side = V();
  const update = (p) => {
    const s = travel(p); placeTruck(s);
    truck.load(ss(p, 0.0, 0.1) * 0.42 + clamp((p - 0.18) / 0.17, 0, 1) * 0.6);
    truck.curtain.set(ss(p, 0.335, 0.425)); truck.setDoors(1 - ss(p, 0.445, 0.475));
    const inner = 1 - ss(p, 0.39, 0.43); truck.lamps.forEach((l) => { l.intensity = 5 * inner; });
    const nearFac = p < 0.56; world.factoryLights.forEach((l) => { l.visible = nearFac; });
    for (const { piv, i, x } of word1) {
      const k = clamp((p - 0.045 - i * 0.007) / 0.035, 0, 1), e = 1 - Math.pow(1 - k, 3);
      const fall = x > oX ? clamp((s - (x - oX) + 0.7) / 1.1, 0, 1) : clamp((s - 0.4) / 1.5, 0, 1);
      piv.position.y = 0.02 + (1 - e) * 5.5; piv.rotation.x = fall * fall * Math.PI / 2 * 0.99; piv.visible = k > 0 && p < 0.6;
    }
    beam.intensity = 420 * ss(p, 0.4, 0.45) * (1 - ss(p, 0.82, 0.92) * 0.8);
    M.head.emissiveIntensity = 1 + 9 * ss(p, 0.4, 0.45);
    world.gate.position.y = world.gateH * (0.5 + ss(p, 0.83, 0.9) * 0.96);
    const sr = ss(p, 0.8, 0.945); world.sun.position.y = lerp(-14, world.sunTo.y, sr); world.sun.visible = p > 0.74;
    mood(p); shoot(p);
    const near = p < 0.56 || p > 0.75, wet = p < 0.56 ? 1 : 0.42;
    // On n'affiche que ce que le plan en cours peut voir
    for (const o of world.hall) o.visible = p < 0.58; for (const o of world.word2) o.visible = p > 0.53 && p < 0.82; world.trees.visible = p > 0.43;
    oRing.material.opacity = ss(p, 0.055, 0.1) * (1 - ss(p, 0.45, 0.48)); oRing.visible = oRing.material.opacity > 0;
    ground.mirror.forceUpdate = false; ground.U.uWet.value = near ? wet * (p < 0.56 ? 1 - ss(p, 0.52, 0.56) : ss(p, 0.75, 0.79)) : 0;
    const wetness = ground.U.uRain.value = 1 - ss(p, 0.47, 0.56); ru.o.value = wetness; rain.visible = wetness > 0.01;
    // Lumière principale : suit le camion ; à contre-jour à l'aube
    const dawn = ss(p, 0.74, 0.84); side.set(lerp(14, 60, dawn), lerp(30, 26, dawn), lerp(34, 12, dawn));
    key.target.position.copy(fA).addScaledVector(last.d, p < 0.5 ? -6 : -5); key.position.copy(key.target.position).add(side);
    for (const c of caps) { const a = +c.dataset.from, b = +c.dataset.to; c.classList.toggle('on', p >= a && p < b); }
    const st = p < 0.44 ? 0 : p < 0.77 ? 1 : 2; dots.forEach((d, i) => d.classList.toggle('on', i === st)); if (bar) bar.style.transform = `scaleX(${p})`;
    root.classList.toggle('voyage-day', p > 0.84);
  };

  const frame = (dt) => {
    ground.U.uTime.value = ru.t.value = time;
    mouse.sx += (mouse.x - mouse.sx) * Math.min(1, dt * 3); mouse.sy += (mouse.y - mouse.sy) * Math.min(1, dt * 3);
    const dist = pos.distanceTo(tgt), r = V().crossVectors(tgt.clone().sub(pos), up).normalize();
    cam.position.copy(pos).addScaledVector(r, (mouse.sx * 0.045 + Math.sin(time * 0.35) * 0.008) * dist).addScaledVector(up, (-mouse.sy * 0.018 + Math.sin(time * 0.5) * 0.004) * dist);
    if (cam.position.y < 0.22) cam.position.y = 0.22;
    cam.up.copy(up); cam.near = clamp(dist * 0.03, 0.08, 12); cam.updateProjectionMatrix(); cam.lookAt(tgt); cam.updateMatrixWorld();
    sky.mesh.position.copy(cam.position); sky.mesh.scale.setScalar(1500); ru.c.value.copy(cam.position).addScaledVector(tgt.clone().sub(pos).normalize(), 9);
    comp.render(dt);
  };

  const target = () => { const r = section.getBoundingClientRect(); return clamp(-r.top / Math.max(1, r.height - innerHeight), 0, 1); };
  if (reduce) { root.classList.add('voyage-static'); update(0.16); const once = () => { resize(); time = 1; frame(0.016); }; once(); new ResizeObserver(once).observe(canvas); section.classList.add('voyage--ready'); return; }

  let p = target(), prev = performance.now(), slow = 0, n = 0, manual = null, visible = true, on = true;
  update(p); renderer.compile(scene, cam);
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(section);
  addEventListener('scroll', () => root.classList.toggle('in-voyage', section.getBoundingClientRect().bottom > 80), { passive: true });
  root.classList.toggle('in-voyage', section.getBoundingClientRect().bottom > 80);
  canvas.addEventListener('webglcontextlost', () => { on = false; fail('contexte perdu'); });
  const loop = (now) => {
    if (!on) return; requestAnimationFrame(loop);
    const raw = (now - prev) / 1000, dt = Math.min(raw, 0.05); prev = now;
    if (!visible || document.hidden || manual !== null) return;
    time += dt; p += (target() - p) * (1 - Math.exp(-dt * 5.5)); update(p); frame(dt);
    // Qualité adaptative : baisse la résolution si l'appareil peine
    if (raw < 0.5) { slow += raw; if (++n === 40) { if (slow / n > 0.026 && ratio > 0.8) { ratio = Math.max(0.8, ratio * 0.82); resize(); } n = slow = 0; } }
  };
  requestAnimationFrame(loop); section.classList.add('voyage--ready');
  window.voyage = { show(q, t = 3) { manual = q; time = t; update(q); renderer.info.autoReset = false; renderer.info.reset(); frame(0.016); const i = renderer.info.render; return { calls: i.calls, triangles: i.triangles }; }, resume() { manual = null; } };
}
