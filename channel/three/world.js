// 3D sahneler: aynı karakterler, 6 farklı malzeme/geometri tarzı.
import * as THREE from './node_modules/three/build/three.module.js';

const STYLE = new URLSearchParams(location.search).get('style') || 'cel';
const W = 720, H = 1280;
const renderer = new THREE.WebGLRenderer({ antialias: STYLE !== 'voxel', preserveDrawingBuffer: true });
renderer.setSize(W, H);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = STYLE !== 'vector' && STYLE !== 'silhouette';
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
if (STYLE === 'realistic') { renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1; }
document.body.appendChild(renderer.domElement);

// ---------------------------------------------------------------- malzemeler
const grad = (() => { const d = new Uint8Array([90, 255]); const t = new THREE.DataTexture(d, 2, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const noise = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const im = g.createImageData(256, 256);
  for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (Math.random() - 0.5) * 90; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return t; })();
const paperTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  g.fillStyle = '#f4efe4'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2500; i++) { g.strokeStyle = `rgba(120,100,70,${Math.random() * 0.12})`; g.lineWidth = Math.random() * 1.2; const x = Math.random() * 512, y = Math.random() * 512, a = Math.random() * 6.28, l = 4 + Math.random() * 14;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); return t; })();
const grad3 = (() => { const d = new Uint8Array([110, 190, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
function skyTex(night) { const c = document.createElement('canvas'); c.width = 4; c.height = 512; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 512);
  if (night) { gr.addColorStop(0, '#0b1030'); gr.addColorStop(0.55, '#3a2d6a'); gr.addColorStop(1, '#c86a7a'); }
  else { gr.addColorStop(0, '#f6c768'); gr.addColorStop(0.5, '#f08a4b'); gr.addColorStop(1, '#b3405a'); }
  g.fillStyle = gr; g.fillRect(0, 0, 4, 512); return new THREE.CanvasTexture(c); }
const NEON = [0x39fff0, 0xff3df0, 0xfff23d, 0x6dff4a, 0xff8a3d];
let neonI = 0;

function mat(color, opts = {}) {
  const c = new THREE.Color(color);
  if (opts.emissive) return new THREE.MeshBasicMaterial({ color: c });
  switch (STYLE) {
    case 'cel': return new THREE.MeshToonMaterial({ color: c.clone().offsetHSL(0, 0.2, 0.06), gradientMap: grad });
    case 'clay': return new THREE.MeshStandardMaterial({ color: c.clone().offsetHSL(0, 0.15, 0.05), roughness: 1, metalness: 0, bumpMap: noise, bumpScale: 3 });
    case 'realistic': return new THREE.MeshPhysicalMaterial({ color: c, roughness: opts.rough ?? 0.55, metalness: opts.metal ?? 0, clearcoat: 0.15 });
    case 'lowpoly': return new THREE.MeshStandardMaterial({ color: c, roughness: 1, flatShading: true });
    case 'voxel': return new THREE.MeshLambertMaterial({ color: c });
    case 'vector': return new THREE.MeshBasicMaterial({ color: 0x05030c });
    case 'silhouette': return new THREE.MeshBasicMaterial({ color: 0x0a0608 });
    case 'paper': return new THREE.MeshToonMaterial({ color: c.clone().offsetHSL(0, -0.1, 0.12), gradientMap: grad3, map: paperTex });
    case 'watercolor': return new THREE.MeshLambertMaterial({ color: c.clone().offsetHSL(0, 0.15, 0.04) });
  }
}

function geo(kind, a, b, c) {
  const lp = STYLE === 'lowpoly' || STYLE === 'vector', vx = STYLE === 'voxel';
  if (kind === 'box' || vx) {
    if (kind === 'sphere') return new THREE.BoxGeometry(a * 1.8, a * 1.8, a * 1.8);
    if (kind === 'limb') return new THREE.BoxGeometry(a * 2, b, a * 2);
    if (kind === 'cyl') return new THREE.BoxGeometry(a * 2, c, a * 2);
    return new THREE.BoxGeometry(a, b, c);
  }
  if (kind === 'sphere') return lp ? new THREE.IcosahedronGeometry(a, 0) : new THREE.SphereGeometry(a, 32, 20);
  if (kind === 'limb' && STYLE === 'clay') return new THREE.CapsuleGeometry(a * 1.35, Math.max(0.01, b - 2 * a), 8, 16);
  if (kind === 'limb') return lp ? new THREE.CylinderGeometry(a, a * 0.9, b, 5) : new THREE.CapsuleGeometry(a, Math.max(0.01, b - 2 * a), 6, 16);
  if (kind === 'cyl') return new THREE.CylinderGeometry(a, b, c, lp ? 6 : 32);
}

function mesh(g, color, opts = {}) {
  const m = new THREE.Mesh(g, mat(color, opts));
  m.castShadow = m.receiveShadow = STYLE !== 'vector';
  const grp = new THREE.Group(); grp.add(m);
  if ((STYLE === 'cel' || STYLE === 'paper') && !opts.emissive && !opts.noOutline) {
    const o = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: STYLE === 'paper' ? 0xfbf8f0 : 0x101018, side: THREE.BackSide }));
    o.scale.setScalar(opts.big ? 1.015 : (STYLE === 'paper' ? 1.1 : 1.16)); grp.add(o);
  }
  if (STYLE === 'vector') {
    const col = opts.emissive ? new THREE.Color(color) : new THREE.Color(NEON[(neonI++) % NEON.length]);
    grp.add(new THREE.LineSegments(new THREE.EdgesGeometry(g, 8), new THREE.LineBasicMaterial({ color: col })));
  }
  return grp;
}
const box = (w, h, d, col, o) => mesh(geo('box', w, h, d), col, o);

// ---------------------------------------------------------------- karakter (insansı)
function torsoGeo(belly) {
  const vx = STYLE === 'voxel', lp = STYLE === 'lowpoly' || STYLE === 'vector';
  if (vx) return new THREE.BoxGeometry(0.42, 0.62, 0.26 + belly * 0.06);
  const pts = [[0.0, 0], [0.17, 0.0], [0.18, 0.08], [0.17 + belly * 0.03, 0.22], [0.19, 0.4], [0.22, 0.54], [0.2, 0.6], [0.07, 0.64], [0, 0.64]]
    .map(([x, y]) => new THREE.Vector2(x, y));
  const g = new THREE.LatheGeometry(pts, lp ? 7 : 28);
  g.scale(1, 1, 0.62 + belly * 0.12); return g;
}
function person(look) {
  const root = new THREE.Group();
  const pelvis = new THREE.Group(); pelvis.position.y = 0.95; root.add(pelvis);
  const torso = new THREE.Group(); pelvis.add(torso);
  const body = mesh(torsoGeo(look.belly || 0), look.shirt); body.position.y = -0.04; torso.add(body);
  const belt = mesh(geo('cyl', 0.175, 0.175, 0.05), look.pants); belt.position.y = 0.0; belt.scale.z = 0.66; torso.add(belt);
  if (look.jacket) { for (const sd of [-1, 1]) { const lap = box(0.07, 0.5, 0.03, look.jacket); lap.position.set(sd * 0.1, 0.3, 0.13); lap.rotation.z = sd * 0.12; torso.add(lap); } }
  const collar = box(0.2, 0.05, 0.05, look.collar || 0xf0f0f0); collar.position.set(0, 0.6, 0.08); torso.add(collar);
  const neckM = mesh(geo('cyl', 0.055, 0.06, 0.1), look.skin); neckM.position.y = 0.66; torso.add(neckM);
  const neck = new THREE.Group(); neck.position.y = 0.68; torso.add(neck);
  const head = mesh(geo('sphere', 0.15), look.skin); head.position.y = 0.15; head.scale.set(0.92, 1.08, 0.98); neck.add(head);
  for (const sd of [-1, 1]) {
    const ear = mesh(geo('sphere', 0.035), look.skin, { noOutline: true }); ear.position.set(sd * 0.14, 0.15, 0); ear.scale.set(0.6, 1, 0.8); neck.add(ear);
    const ew = mesh(geo('sphere', 0.026), 0xffffff, { noOutline: true }); ew.position.set(sd * 0.055, 0.18, 0.125); ew.scale.z = 0.5; neck.add(ew);
    const pu = mesh(geo('sphere', 0.014), 0x1a1410, { noOutline: true }); pu.position.set(sd * 0.055, 0.18, 0.14); neck.add(pu);
    const br = box(0.06, 0.014, 0.02, look.hairDark, { noOutline: true }); br.position.set(sd * 0.055, 0.225, 0.13); br.rotation.z = -sd * (look.sad ? 0.25 : 0.05); neck.add(br);
  }
  const nose = mesh(geo('sphere', 0.025), look.skinDark || look.skin, { noOutline: true }); nose.position.set(0, 0.14, 0.15); nose.scale.set(0.8, 1, 1.1); neck.add(nose);
  const mouth = box(0.06, 0.012, 0.02, 0x8a4a40, { noOutline: true }); mouth.position.set(0, 0.075, 0.135); neck.add(mouth);
  if (look.mustache) { const m = box(0.11, 0.028, 0.035, look.hairDark, { noOutline: true }); m.position.set(0, 0.1, 0.145); neck.add(m); }
  if (look.helmet) { const hm = mesh(geo('sphere', 0.18), 0xf2c21b); hm.position.set(0, 0.24, 0); hm.scale.set(1, 0.62, 1.05); neck.add(hm);
    const brim = mesh(geo('cyl', 0.2, 0.2, 0.02), 0xf2c21b); brim.position.set(0, 0.2, 0.04); neck.add(brim); }
  else if (look.tousled) {
    for (const [x, y, z, r] of [[0, 0.26, -0.01, 0.12], [-0.08, 0.24, 0.05, 0.07], [0.07, 0.25, 0.06, 0.07], [0.0, 0.27, 0.08, 0.06], [-0.1, 0.18, -0.06, 0.08], [0.1, 0.18, -0.06, 0.08], [0, 0.2, -0.1, 0.11]]) {
      const h = mesh(geo('sphere', r), look.hair); h.position.set(x, y, z); neck.add(h); }
  } else {
    const cap = mesh(geo('sphere', 0.158), look.hair); cap.position.set(0, 0.19, -0.03); cap.scale.set(1, 0.62, 1); neck.add(cap);
    for (const sd of [-1, 1]) { const sb = box(0.03, 0.08, 0.06, look.hair, { noOutline: true }); sb.position.set(sd * 0.135, 0.15, 0.02); neck.add(sb); }
  }
  const arms = [], legs = [];
  for (const sd of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(sd * 0.23, 0.55, 0); torso.add(sh);
    const shoulder = mesh(geo('sphere', 0.07), look.jacket || look.shirt); sh.add(shoulder);
    const ua = mesh(geo('limb', 0.065, 0.3), look.jacket || look.shirt); ua.position.y = -0.15; sh.add(ua);
    const el = new THREE.Group(); el.position.y = -0.3; sh.add(el);
    const cuff = mesh(geo('limb', 0.06, 0.16), look.jacket || look.shirt); cuff.position.y = -0.06; el.add(cuff);
    const fa = mesh(geo('limb', 0.048, 0.18), look.skin); fa.position.y = -0.18; el.add(fa);
    const handM = mesh(geo('sphere', 0.055), look.skin); handM.position.y = -0.3; handM.scale.set(0.8, 1.15, 0.6); el.add(handM);
    const thumb = mesh(geo('sphere', 0.022), look.skin, { noOutline: true }); thumb.position.set(-sd * 0.04, -0.28, 0.03); el.add(thumb);
    const hand = new THREE.Group(); hand.position.y = -0.33; el.add(hand);
    arms.push({ sh, el, hand });
    const hp = new THREE.Group(); hp.position.set(sd * 0.095, 0, 0); pelvis.add(hp);
    const th = mesh(geo('limb', 0.088, 0.47), look.pants); th.position.y = -0.22; hp.add(th);
    const kn = new THREE.Group(); kn.position.y = -0.46; hp.add(kn);
    const shn = mesh(geo('limb', 0.072, 0.44), look.pants); shn.position.y = -0.21; kn.add(shn);
    const shoe = mesh(geo('sphere', 0.08), look.shoes); shoe.position.set(0, -0.45, 0.06); shoe.scale.set(0.9, 0.55, 1.6); kn.add(shoe);
    legs.push({ hp, kn });
  }
  root.userData = { pelvis, torso, neck, arms, legs };
  return root;
}
// poz: kollar [omuzX, omuzZ, dirsekX] (negatif X = öne), bacaklar [kalçaX, dizX]
function pose(p, o) {
  const u = p.userData;
  u.torso.rotation.x = o.lean || 0; u.neck.rotation.x = o.head || 0;
  (o.arms || [[0, 0.1, 0], [0, -0.1, 0]]).forEach((a, i) => { u.arms[i].sh.rotation.set(a[0], 0, a[1]); u.arms[i].el.rotation.x = a[2]; });
  (o.legs || [[0, 0], [0, 0]]).forEach((l, i) => { u.legs[i].hp.rotation.x = l[0]; u.legs[i].kn.rotation.x = l[1]; });
  u.pelvis.position.y = o.sit ? 0.52 : 0.93;
}

const FATHER = { skin: 0xe2b28c, skinDark: 0xd09a74, hair: 0xa8a8b0, hairDark: 0x6e6e76, shirt: 0x7a9cc0, jacket: 0x5a4a3c, collar: 0xe8e2d0, pants: 0x3e3632, shoes: 0x2a2220, mustache: true, belly: 1, sad: true };
const CHILD = { skin: 0xecc09c, skinDark: 0xdcaa84, hair: 0x3c2818, hairDark: 0x2a1a10, shirt: 0xc85a50, collar: 0xb04a42, pants: 0x3c4664, shoes: 0xeeeeee, tousled: true };
const WORKER = { ...FATHER, shirt: 0xd68c28, jacket: null, collar: 0xb87018, helmet: true };

// ---------------------------------------------------------------- oda
function room(wallCol, floorCol, night) {
  const s = new THREE.Scene();
  s.background = new THREE.Color(STYLE === 'vector' ? 0x030108 : (night ? 0x10121e : 0xdcd2c4));
  if (STYLE === 'realistic') s.fog = new THREE.Fog(s.background, 6, 14);
  const floor = box(12, 0.1, 16, floorCol, { big: true }); floor.position.set(0, -0.05, 4); s.add(floor);
  const wall = box(10, 9, 0.1, wallCol, { big: true }); wall.position.set(0, 4.5, -1.6); s.add(wall);
  if (STYLE === 'silhouette') {  // duvar yerine gün batımı / gece göğü
    wall.children[0].material = new THREE.MeshBasicMaterial({ map: skyTex(night) });
    const sunD = new THREE.Mesh(new THREE.CircleGeometry(night ? 0.35 : 0.7, 48), new THREE.MeshBasicMaterial({ color: night ? 0xfff2c8 : 0xffe9a8 }));
    sunD.position.set(night ? 1.2 : -0.9, night ? 2.6 : 1.35, -1.54); s.add(sunD);
    if (night) for (let i = 0; i < 60; i++) { const st = new THREE.Mesh(new THREE.CircleGeometry(0.012 + Math.random() * 0.012, 6), new THREE.MeshBasicMaterial({ color: 0xffffff }));
      st.position.set(-3 + Math.random() * 6, 1.6 + Math.random() * 3, -1.54); s.add(st); }
  }
  s.add(new THREE.HemisphereLight(0xffffff, 0x444455, night ? 0.35 : 0.9));
  const sun = new THREE.DirectionalLight(0xfff1dd, night ? 0.25 : 1.6);
  sun.position.set(-2, 5, 4); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); s.add(sun);
  return s;
}
function camera(x = 0) {
  const c = new THREE.PerspectiveCamera(30, W / H, 0.1, 50);
  c.position.set(x, 1.5, 6.6); c.lookAt(x, 0.82, 0); return c;
}

// ---------------------------------------------------------------- sahneler
function kitchen() {
  const s = room(0x2e3456, 0x5a3e2e, true), cam = camera(0.3);
  const top = box(1.5, 0.06, 0.8, 0x8c5a38); top.position.set(0.55, 0.78, 0); s.add(top);
  for (const x of [-0.15, 1.25]) for (const z of [-0.3, 0.3]) { const l = box(0.06, 0.78, 0.06, 0x64402a); l.position.set(x, 0.39, z); s.add(l); }
  const mug = mesh(geo('cyl', 0.06, 0.06, 0.12), 0xeeeeee); mug.position.set(0.5, 0.87, 0.1); s.add(mug);
  const seat = box(0.45, 0.05, 0.45, 0x6e4628); seat.position.set(-0.55, 0.47, 0); s.add(seat);
  const back = box(0.05, 0.6, 0.45, 0x6e4628); back.position.set(-0.78, 0.78, 0); s.add(back);
  for (const x of [-0.75, -0.35]) for (const z of [-0.2, 0.2]) { const l = box(0.04, 0.47, 0.04, 0x6e4628); l.position.set(x, 0.23, z); s.add(l); }
  const win = box(0.9, 0.9, 0.04, 0x0c1030, { emissive: true }); win.position.set(1.3, 1.95, -1.53); s.add(win);
  const moon = mesh(geo('sphere', 0.12), 0xfff0b4, { emissive: true }); moon.position.set(1.5, 2.15, -1.5); s.add(moon);
  const shade = mesh(geo('cyl', 0.05, 0.28, 0.22), 0x3c5a4a); shade.position.set(0.55, 2.1, 0); s.add(shade);
  const bulb = mesh(geo('sphere', 0.07), 0xfff0b0, { emissive: true }); bulb.position.set(0.55, 1.98, 0); s.add(bulb);
  const lamp = new THREE.PointLight(0xffc878, 6, 6, 1.5); lamp.position.set(0.55, 1.9, 0.1); lamp.castShadow = STYLE !== 'vector'; s.add(lamp);
  const dad = person(FATHER); dad.position.set(-0.55, 0, 0); dad.rotation.y = Math.PI / 2; s.add(dad);
  return { s, cam, update(t, ts) {
    pose(dad, { sit: true, lean: 0.45 + 0.02 * Math.sin(ts * 1.5), head: 0.25, legs: [[-1.5, 1.5], [-1.5, 1.45]],
      arms: [[-1.2, 0.15, -0.3], [-1.1, -0.15, -0.4]] });
    lamp.intensity = 6 + (Math.sin(ts * 13) > 0.92 ? -2 : 0);
  } };
}

function doorScene() {
  const s = room(0x9a7a62, 0x7a5c46, false), cam = camera();
  const door = box(0.9, 2.1, 0.08, 0x8a5634); door.position.set(1.55, 1.05, -1.5); s.add(door);
  const knob = mesh(geo('sphere', 0.04), 0xdcbe50); knob.position.set(1.25, 1.0, -1.44); s.add(knob);
  const frame = box(0.6, 0.45, 0.04, 0x5a7a5a); frame.position.set(-1.1, 1.9, -1.53); s.add(frame);
  const dad = person(FATHER); dad.position.set(-0.55, 0, 0); dad.rotation.y = Math.PI / 2 - 0.25; s.add(dad);
  const kid = person(CHILD); kid.position.set(0.6, 0, 0); kid.rotation.y = -Math.PI / 2 + 0.25; s.add(kid);
  const keys = new THREE.Group(); keys.add(box(0.06, 0.1, 0.02, 0xe6c83c)); const ring = mesh(new THREE.TorusGeometry(0.04, 0.01, 6, 12), 0xcfcfd8); ring.position.y = 0.07; keys.add(ring);
  keys.position.y = -0.06; dad.userData.arms[0].hand.add(keys);
  return { s, cam, update(t, ts) {
    const k = Math.min(1, t * 2.2);
    pose(dad, { arms: [[-1.3 * k, 0.1, -0.2 * k], [0, -0.1, 0]], head: 0.05 });
    pose(kid, { arms: [[-1.2 * k, -0.1, -0.2 * k], [0, 0.1, 0]] });
    keys.rotation.x = 0.4 * Math.sin(ts * 6);
  } };
}

function factory() {
  const s = room(0x50545e, 0x46464c, false), cam = camera(0.4);
  s.children.filter(c => c.isDirectionalLight).forEach(l => (l.intensity = 0.7));
  const gears = [];
  for (const [x, y, r, sp] of [[0.9, 2.4, 0.5, 1], [1.55, 1.85, 0.32, -1.6]]) {
    const g = new THREE.Group(); g.position.set(x, y, -1.4);
    const disc = mesh(geo('cyl', r * 0.8, r * 0.8, 0.12), 0x8a8a96); disc.rotation.x = Math.PI / 2; g.add(disc);
    for (let i = 0; i < 10; i++) { const tth = box(0.12, r * 0.4, 0.12, 0x8a8a96); const a = i / 10 * Math.PI * 2; tth.position.set(Math.cos(a) * r * 0.9, Math.sin(a) * r * 0.9, 0); tth.rotation.z = a - Math.PI / 2; g.add(tth); }
    g.userData.sp = sp; gears.push(g); s.add(g);
  }
  const mach = box(1.2, 1.0, 0.8, 0x5e6474); mach.position.set(1.0, 0.5, -0.3); s.add(mach);
  const lights = [0, 1, 2].map(i => { const l = mesh(geo('sphere', 0.05), 0xff4030, { emissive: true }); l.position.set(0.65 + i * 0.3, 0.8, 0.11); s.add(l); return l; });
  const work = person(WORKER); work.position.set(-0.35, 0, 0.2); work.rotation.y = Math.PI / 2 - 0.3; s.add(work);
  const hammer = new THREE.Group(); const hnd = box(0.035, 0.3, 0.035, 0x7a5a3c); hnd.position.y = -0.1; hammer.add(hnd);
  const hd = box(0.16, 0.08, 0.08, 0xa0a0aa); hd.position.set(0, -0.24, 0); hammer.add(hd); hammer.rotation.x = -1.4;
  work.userData.arms[0].hand.add(hammer);
  const sparks = [0, 1, 2, 3, 4, 5].map(() => { const p = mesh(geo('sphere', 0.025), 0xffd860, { emissive: true }); s.add(p); return p; });
  const over = new THREE.SpotLight(0xdfeaff, 25, 9, 0.6, 0.5); over.position.set(0, 4, 1.5); over.target.position.set(0, 0, 0); over.castShadow = STYLE !== 'vector'; s.add(over, over.target);
  return { s, cam, update(t, ts) {
    const hit = Math.abs(Math.sin(ts * 4));
    pose(work, { lean: 0.1, arms: [[-2.6 + 1.6 * (1 - hit), 0.1, -0.5], [-0.6, -0.1, -0.8]] });
    gears.forEach(g => (g.rotation.z = ts * g.userData.sp));
    lights.forEach((l, i) => (l.visible = Math.sin(ts * 5 + i) > 0));
    sparks.forEach((p, i) => { const a = i * 1.05 + ts * 9; p.visible = hit < 0.3; p.position.set(0.5 + 0.18 * Math.cos(a), 1.0 + 0.15 * Math.sin(a), 0.2); });
  } };
}

function hug() {
  const s = room(0xe6b892, 0x96704e, false), cam = camera();
  const glow = new THREE.PointLight(0xffd9a0, 0, 6, 1.2); glow.position.set(0, 1.5, 1.2); s.add(glow);
  const halo = mesh(geo('sphere', 0.9), 0xfff0c8, { emissive: STYLE !== 'vector' }); halo.position.set(0, 1.4, -1.5); halo.scale.set(1, 1, 0.05); s.add(halo);
  const dad = person(FATHER); dad.position.set(0.2, 0, 0); dad.rotation.y = -Math.PI / 2 + 0.5; s.add(dad);
  const kid = person(CHILD); kid.scale.setScalar(0.72); kid.position.set(-0.12, 0, 0.05); kid.rotation.y = Math.PI / 2 - 0.5; s.add(kid);
  const hs = new THREE.Shape(); hs.moveTo(0, -0.08); hs.bezierCurveTo(-0.16, 0.02, -0.08, 0.14, 0, 0.06); hs.bezierCurveTo(0.08, 0.14, 0.16, 0.02, 0, -0.08);
  const hg = new THREE.ExtrudeGeometry(hs, { depth: 0.04, bevelEnabled: STYLE !== 'voxel' && STYLE !== 'lowpoly', bevelSize: 0.01, bevelThickness: 0.01 });
  const hearts = [0, 1, 2].map(() => { const h = mesh(hg, 0xe0506a, { emissive: STYLE === 'vector' || STYLE === 'silhouette' }); s.add(h); return h; });
  return { s, cam, update(t, ts) {
    const k = Math.min(1, t * 1.6);
    pose(dad, { arms: [[-0.9 * k, 0.5 * k, -1.0 * k], [-0.9 * k, -0.5 * k, -1.0 * k]], head: 0.35 * k });
    dad.rotation.x = 0; dad.children.forEach(c => {}); 
    pose(kid, { arms: [[-1.3 * k, 0.5 * k, -1.3 * k], [-1.3 * k, -0.5 * k, -1.3 * k]], head: 0.05 });
    glow.intensity = 3 * k; halo.scale.setScalar(0.4 + 0.6 * k); halo.scale.z = 0.05;
    hearts.forEach((h, i) => { const y = 1.75 + ((ts * 0.35 + i * 0.33) % 1) * 0.6; h.position.set(0.15 * Math.sin(ts * 2 + i), y, 0.3); h.rotation.y = ts * 1.5 + i; h.scale.setScalar(1.4); });
  } };
}

const SCENES = [kitchen(), doorScene(), factory(), hug()];
window.renderFrame = (i, t, ts) => {
  const sc = SCENES[i]; sc.update(t, ts);
  renderer.render(sc.s, sc.cam);
  return renderer.domElement.toDataURL('image/jpeg', 0.93);
};
window.ready = true;
