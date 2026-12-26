// Our own blocky 3D town. Characters, houses and props are ours: no Roblox avatar, logo, studs or map.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
export { THREE };
export const W = 1080, H = 1920;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const lerp = (a, b, p) => a + (b - a) * p;
export const pop = x => { x = clamp(x); return x === 0 ? 0 : 1 + Math.pow(2, -9 * x) * Math.sin((x * 9 - .75) * 2.1) ; };
const mats = {};
export const mat = c => mats[c] ||= new THREE.MeshStandardMaterial({ color: c, roughness: .75, metalness: 0 });
export function box(w, h, d, c, x = 0, y = 0, z = 0, r = .04) {
  const m = new THREE.Mesh(r ? new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 3, h / 3, d / 3)) : new THREE.BoxGeometry(w, h, d), typeof c === 'string' ? mat(c) : c);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; return m;
}
export const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.12;
export const scene = new THREE.Scene(); export const camera = new THREE.PerspectiveCamera(42, W / H, .1, 300);
export const hemi = new THREE.HemisphereLight('#dff1ff', '#7fa35a', 1.5), sun = new THREE.DirectionalLight('#fff0cf', 3);
sun.position.set(14, 24, 16); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.0006; sun.shadow.normalBias = .05;
Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 15, bottom: -12, far: 80 }); scene.add(hemi, sun, sun.target);
export function sky(top, bottom, near = 40, far = 120) {
  const k = top + bottom; if (sky.k !== k) { sky.k = k; const c = document.createElement('canvas'); c.width = 4; c.height = 256; const g = c.getContext('2d'), q = g.createLinearGradient(0, 0, 0, 256); q.addColorStop(0, top); q.addColorStop(.75, bottom); q.addColorStop(1, bottom); g.fillStyle = q; g.fillRect(0, 0, 4, 256); sky.t?.dispose(); sky.t = new THREE.CanvasTexture(c); sky.t.colorSpace = THREE.SRGBColorSpace; scene.background = sky.t; }
  scene.fog = new THREE.Fog(bottom, near, far);
}
// ---------- characters ----------
export function person(o) {
  const P = new THREE.Group(), body = new THREE.Group(); P.add(body); P.o = o;
  const limb = (w, h, d, c, x, y, hand) => { const g = new THREE.Group(); g.position.set(x, y, 0); g.add(box(w, h, d, c, 0, -h / 2, 0, .07)); if (hand) g.add(box(w * .96, h * .26, d * .96, hand, 0, -h * .96, 0, .07)); body.add(g); return g; };
  P.legL = limb(.42, .95, .44, o.pants, -.23, .95, o.shoe || '#2a2a33'); P.legR = limb(.42, .95, .44, o.pants, .23, .95, o.shoe || '#2a2a33');
  const torso = box(.96, 1.02, .5, o.shirt, 0, 1.46, 0, .09); body.add(torso); P.torso = torso;
  if (o.bolt) { const s = new THREE.Shape(); [[.08, .32], [-.17, -.03], [-.01, -.03], [-.08, -.33], [.18, .07], [.02, .07]].forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .03, bevelEnabled: false }), mat('#ffffff')); m.position.set(0, 1.46, .25); body.add(m); }
  if (o.tie) body.add(box(.14, .6, .05, o.tie, 0, 1.6, .27, .02));
  P.armL = limb(.32, .95, .36, o.shirt, -.66, 1.92, o.skin); P.armR = limb(.32, .95, .36, o.shirt, .66, 1.92, o.skin);
  const head = P.head = new THREE.Group(); head.position.y = 1.97; body.add(head); P.body = body; P.neck = box(.42, 1, .42, o.skin, 0, 1.97, 0, .05); P.neck.visible = false; body.add(P.neck); if (o.wide) { torso.scale.x = o.wide; P.armL.position.x *= o.wide; P.armR.position.x *= o.wide; P.armL.scale.set(1.35, 1, 1.35); P.armR.scale.set(1.35, 1, 1.35); }
  head.add(box(1.02, .98, .98, o.skin, 0, .5, 0, .12));
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; P.g = cv.getContext('2d'); P.tex = new THREE.CanvasTexture(cv); P.tex.colorSpace = THREE.SRGBColorSpace; P.tex.anisotropy = 8;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(.98, .94), new THREE.MeshStandardMaterial({ map: P.tex, transparent: true, roughness: .8 })); face.position.set(0, .49, .496); head.add(face);
  if (o.hair) { head.add(box(1.1, .3, 1.08, o.hair, 0, .97, -.02, .1), box(1.1, .72, .3, o.hair, 0, .66, -.42, .1)); if (o.long) head.add(box(.16, .95, .8, o.hair, -.54, .45, -.1, .07), box(.16, .95, .8, o.hair, .54, .45, -.1, .07)); else head.add(box(.34, .2, .16, o.hair, -.3, .82, .48, .05), box(.3, .16, .16, o.hair, .05, .85, .49, .05), box(.26, .22, .16, o.hair, .36, .81, .47, .05)); }
  if (o.hat === 'top') head.add(box(1.4, .1, 1.4, '#22222c', 0, 1.02, 0, .04), box(.92, .75, .92, '#22222c', 0, 1.42, 0, .06), box(.95, .16, .95, '#d8343a', 0, 1.15, 0, .03));
  if (o.hat === 'cap') head.add(box(1.1, .34, 1.1, o.cap, 0, 1.02, 0, .12), box(.9, .09, .55, o.cap, 0, .9, .72, .04));
  if (o.hat === 'bun') head.add(box(.5, .45, .5, o.hair, 0, 1.3, -.1, .14));
  P.shades = new THREE.Group(); P.shades.add(box(.42, .26, .07, '#14141c', -.24, .58, .54, .04), box(.42, .26, .07, '#14141c', .24, .58, .54, .04), box(.98, .07, .06, '#14141c', 0, .67, .53, .02)); P.shades.visible = !!o.shades; head.add(P.shades);
  scene.add(P); P.visible = false; return P;
}
export function faceDraw(P, mood = 'happy', mouth = 0, blink = false, look = 0) {
  const k = [mood, Math.round(mouth * 8), blink, Math.round(look * 5)].join(); if (P.k === k) return; P.k = k; const g = P.g; g.clearRect(0, 0, 256, 256); g.lineCap = 'round'; g.lineJoin = 'round';
  const wide = mood === 'scared' ? 1.3 : mood === 'smug' ? .72 : 1;
  for (const s of [-1, 1]) { const x = 128 + s * 52, y = 104;
    if (blink || mood === 'laugh') { g.strokeStyle = '#26202a'; g.lineWidth = 11; g.beginPath(); mood === 'laugh' ? g.arc(x, y + 10, 21, Math.PI * 1.1, Math.PI * 1.9) : (g.moveTo(x - 20, y), g.lineTo(x + 20, y)); g.stroke(); }
    else { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, y, 27 * Math.min(1.12, wide), 33 * wide, 0, 0, 7); g.fill(); g.fillStyle = '#26202a'; g.beginPath(); const r = mood === 'scared' ? 9 : 16; g.ellipse(x + look * 11, y + 3, r, r * 1.25, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + look * 11 + 5, y - 5, 5, 0, 7); g.fill(); }
    g.strokeStyle = '#3a2418'; g.lineWidth = 11; g.beginPath(); const b = { happy: [-48, -48], smug: [s > 0 ? -58 : -34, s > 0 ? -52 : -34], scared: [-52, -66], mad: [-50, -34], laugh: [-46, -46], sad: [-42, -56] }[mood] || [-48, -48]; g.moveTo(x + s * 24, y + b[0]); g.lineTo(x - s * 20, y + b[1]); g.stroke(); }
  const o = clamp(mouth), y = 184; g.fillStyle = '#5c1722'; g.strokeStyle = '#26202a'; g.lineWidth = 9;
  if (o > .12 || mood === 'laugh') { const h = 10 + 34 * Math.max(o, mood === 'laugh' ? .6 : 0), w = mood === 'scared' ? 24 : 40; g.beginPath(); if (mood === 'scared') g.ellipse(128, y + 4, w, h, 0, 0, 7); else { g.moveTo(128 - w, y - 8); g.quadraticCurveTo(128, y - 2, 128 + w, y - 8); g.quadraticCurveTo(128 + w * .8, y + h, 128, y + h); g.quadraticCurveTo(128 - w * .8, y + h, 128 - w, y - 8); } g.fill(); g.save(); g.clip(); g.fillStyle = '#f07a86'; g.beginPath(); g.ellipse(128, y + h * 1.05, w * .7, h * .5, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.fillRect(128 - w, y - 12, w * 2, 12); g.restore(); }
  else { g.beginPath(); if (mood === 'smug') { g.moveTo(98, y + 4); g.quadraticCurveTo(140, y + 14, 162, y - 12); } else if (mood === 'scared' || mood === 'sad') { g.moveTo(102, y + 10); g.quadraticCurveTo(128, y - 10, 154, y + 10); } else { g.moveTo(98, y - 4); g.quadraticCurveTo(128, y + 24, 158, y - 4); } g.stroke(); }
  P.tex.needsUpdate = true;
}
export function pose(P, o = {}) {   // x y z ry head walk(phase) arms [l, r] (x) armz lean dangle
  P.visible = true; P.position.set(o.x || 0, o.y || 0, o.z || 0); P.rotation.set(o.rx || 0, o.ry || 0, o.rz || 0); P.scale.setScalar(o.s || 1);
  const w = o.walk === undefined ? 0 : Math.sin(o.walk) * (o.stride || .75), a = o.arms || [w * .9, -w * .9], az = o.armz || [0, 0];
  P.legL.rotation.x = o.legs ? o.legs[0] : -w; P.legR.rotation.x = o.legs ? o.legs[1] : w; P.armL.rotation.set(a[0], 0, -az[0]); P.armR.rotation.set(a[1], 0, az[1]);
  P.body.position.y = o.walk === undefined ? (o.bob || 0) : Math.abs(Math.cos(o.walk)) * .07; P.body.rotation.set(o.lean || 0, 0, o.tilt || 0);
  const h = o.head || 1, q = o.squash || 0; P.head.scale.set(h * (1 + q), h * (1 - q), h * (1 + q)); P.head.rotation.set(o.hx || 0, o.hy || 0, o.hz || 0);
  const lf = o.lift || 0; P.head.position.y = 1.97 + lf; P.neck.visible = lf > .02; P.neck.scale.y = lf + .1; P.neck.position.y = 1.97 + lf / 2; if (o.shades !== undefined) P.shades.visible = o.shades; faceDraw(P, o.mood, o.mouth, o.blink, o.look);
}
// ---------- town ----------
export function house(x, z, c, roof, o = {}) {
  const g = new THREE.Group(), w = o.w || 4.4, h = o.h || 3.6, d = o.d || 4; g.position.set(x, 0, z); g.rotation.y = o.ry || 0; g.add(box(w, h, d, c, 0, h / 2, 0, .06), box(w + .16, .3, d + .16, '#8d8f99', 0, .15, 0, .03));
  for (let i = 0; i < 4; i++) g.add(box(w + .6 - i * (w + .2) / 4.4, .42, d + .5, roof, 0, h + .2 + i * .4, 0, .05));
  g.add(box(.62, 1.3, .62, '#a4553f', w * .28, h + 1.5, -.7, .04), box(1.06, 1.9, .12, '#ffffff', 0, .95, d / 2 + .02, .03), box(.88, 1.76, .14, o.door || '#6b4129', 0, .9, d / 2 + .05, .03), box(.1, .1, .1, '#ffd34d', .3, .9, d / 2 + .15, .03));
  for (const s of [-1, 1]) for (const y of h > 4 ? [1.75, 3.7] : [1.9]) g.add(box(.98, .98, .1, '#ffffff', s * w * .33, y, d / 2 + .02, .03), box(.8, .8, .12, new THREE.MeshStandardMaterial({ color: '#8fd6ff', roughness: .15, metalness: .2, emissive: '#3f8fc0', emissiveIntensity: .25 }), s * w * .33, y, d / 2 + .04, .02), box(.07, .8, .14, '#ffffff', s * w * .33, y, d / 2 + .06, 0), box(1.05, .22, .34, '#c9713d', s * w * .33, y - .62, d / 2 + .15, .04), ...[-.3, 0, .3].map((q, i) => box(.2, .2, .2, ['#ff6f91', '#ffd34d', '#ff8f4d'][i], s * w * .33 + q, y - .45, d / 2 + .16, .06)));
  scene.add(g); return g;
}
export function tree(x, z, s = 1, c = '#5fb84a') { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); g.add(box(.5, 1.7, .5, '#8a5a36', 0, .85, 0, .06), box(2.1, 1.4, 2.1, c, 0, 2.2, 0, .18), box(1.5, 1.1, 1.5, c, .1, 3.2, .05, .16), box(.9, .7, .9, '#7fd05e', -.05, 3.95, 0, .14)); scene.add(g); return g; }
export function cloud(x, y, z, s = 1) { const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 1, emissive: '#ffffff', emissiveIntensity: .25, fog: false }); [[0, 0, 4, 1.2], [-1.5, .5, 2, 1.2], [.7, .8, 2.4, 1.5], [2, .1, 1.8, .9]].forEach(([a, b, w, h]) => { const q = box(w, h, 1.6, m, a, b, 0, .3); q.castShadow = false; g.add(q); }); g.position.set(x, y, z); g.scale.setScalar(s); g.mat = m; scene.add(g); return g; }
export function ground() {
  const g = box(160, 1, 160, '#86cf62', 0, -.5, 0, 0), road = box(160, .06, 5.4, '#5b6070', 0, .0, 4.2, 0), w1 = box(160, .16, 1.7, '#d9d5c8', 0, .02, .75, 0), w2 = box(160, .16, 1.7, '#d9d5c8', 0, .02, 7.7, 0); [g, road, w1, w2].forEach(m => { m.castShadow = false; scene.add(m); });
  for (let i = -20; i < 20; i++) { const m = box(1.3, .02, .2, '#ffe08a', i * 2.6, .04, 4.2, 0); m.castShadow = false; scene.add(m); }
  for (let i = 0; i < 90; i++) { const a = Math.sin(i * 12.9) * 26, b = -1 - Math.abs(Math.sin(i * 7.7)) * 3; const f = box(.14, .22, .14, ['#fff', '#ffd34d', '#ff8fb0'][i % 3], a, .1, b, .04); scene.add(f); }
}
// ---------- picture ----------
export const out = document.createElement('canvas'); out.width = W; out.height = H; const G = out.getContext('2d');
export function caption(word, age, o = {}) { if (!word) return; const s = (o.size || 150) * (1 + .22 * Math.max(0, 1 - age * 9)); G.save(); G.translate((o.x || W / 2) + (o.shake ? Math.sin(age * 90) * 10 : 0), o.y || 1330); G.rotate(o.rot || 0); let f = s; G.font = `${f}px Lilita One`; const w = G.measureText(word).width; if (w > 940) { f *= 940 / w; G.font = `${f}px Lilita One`; } G.textAlign = 'center'; G.textBaseline = 'middle'; G.lineJoin = 'round'; G.strokeStyle = '#17131f'; G.lineWidth = f * .24; G.strokeText(word, 0, f * .05); G.fillStyle = o.color || '#ffffff'; G.fillText(word, 0, 0); G.restore(); }
export function present(fx = {}) { renderer.render(scene, camera); G.globalAlpha = 1; G.drawImage(renderer.domElement, 0, 0); const v = G.createRadialGradient(W / 2, H * .47, H * .32, W / 2, H * .47, H * .72); v.addColorStop(0, 'rgba(20,10,40,0)'); v.addColorStop(1, `rgba(20,10,40,${fx.vig ?? .32})`); G.fillStyle = v; G.fillRect(0, 0, W, H);
  if (fx.lines) { G.strokeStyle = 'rgba(255,255,255,.75)'; for (let i = 0; i < 46; i++) { const a = i * 2.399 + Math.floor(fx.t * 15) * .7, r0 = 620 + 170 * Math.abs(Math.sin(i * 5 + Math.floor(fx.t * 15))); G.lineWidth = 5 + 9 * Math.abs(Math.sin(i * 3)); G.beginPath(); G.moveTo(W / 2 + Math.cos(a) * r0 * .8, H * .45 + Math.sin(a) * r0 * 1.25); G.lineTo(W / 2 + Math.cos(a) * 1500, H * .45 + Math.sin(a) * 2000); G.stroke(); } }
  if (fx.flash) { G.fillStyle = `rgba(255,255,255,${fx.flash})`; G.fillRect(0, 0, W, H); } }
export const look = (px, py, pz, x, y, z, fov = 42, shake = 0, t = 0) => { camera.position.set(px + Math.sin(t * 71) * shake, py + Math.sin(t * 83) * shake, pz); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(x, y, z); sun.target.position.set(x, 2, z); sun.position.set(x + 14, 26, z + 16); };

export function sign(text, w, h, o = {}) { const c = document.createElement('canvas'); c.width = 1024; c.height = Math.round(1024 * h / w); const g = c.getContext('2d'); g.fillStyle = o.bg || '#1f6b4a'; g.fillRect(0, 0, c.width, c.height); g.fillStyle = o.fg || '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; const L = text.split('|'), f = Math.min(c.height / L.length * .72, 1800 / Math.max(...L.map(l => l.length))); g.font = `${f}px Lilita One`; L.forEach((l, i) => g.fillText(l, 512, c.height * (i + .5) / L.length)); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const G = new THREE.Group(); G.add(box(w + .2, h + .2, .16, o.frame || '#8a5a36', 0, 0, 0, .04)); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, roughness: .9 })); m.position.z = .09; G.add(m); return G; }
