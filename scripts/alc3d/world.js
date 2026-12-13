// #243 animation test (owner 13.12.2026: "geile Animation wie in dem Channel", chose 3D + motion graphics). Simplicissimus-like miniature
// reconstruction: Alcatraz at night from OSM data (alc.json), sweeping searchlights, the raft leaving the northeast shore; then a paper map on
// a desk where the planned route grows and pins drop. Offline accumulation renderer (from scripts/hf222w): every frame averages N jittered
// renders = real depth of field, soft shadows, motion blur. Pure function of t. 16:9.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const q = new URLSearchParams(location.search);
const W = +(q.get('w') || 960), H = +(q.get('h') || 540), N = +(q.get('n') || 8), OW = 1920, OH = 1080;
const cv = document.getElementById('gl'), ov = document.getElementById('ov'), o = ov.getContext('2d');
ov.width = OW; ov.height = OH; for (const c of [cv, ov]) { c.style.width = W + 'px'; c.style.height = H + 'px'; }
const R = new THREE.WebGLRenderer({ canvas: cv, antialias: false, preserveDrawingBuffer: true });
R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.outputColorSpace = THREE.LinearSRGBColorSpace; R.toneMapping = THREE.NoToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, W / H, .05, 9000);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); }, lerp = (a, b, u) => a + (b - a) * u;
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const hash = (x, y = 0) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), w = g * g * (3 - 2 * g);
  return lerp(lerp(hash(i, j), hash(i + 1, j), u), lerp(hash(i, j + 1), hash(i + 1, j + 1), u), w); };
const fbm = (x, y) => vn(x, y) * .5 + vn(x * 2.1, y * 2.1) * .25 + vn(x * 4.3, y * 4.3) * .125;
const D = await (await fetch('/scripts/alc3d/alc.json')).json();
const END = 15, CUT = 7.4;
const tex = url => new Promise(r => new THREE.TextureLoader().load(url, t => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; r(t); }));
const [mapT, deskT] = await Promise.all([tex('/scripts/explainer/ep243/bay.jpg'), tex('/scripts/alc3d/desk.jpg')]);

// ---------------- night sky + environment ----------------
const MOON = new THREE.Vector3(-.35, .32, -.88).normalize();   // north-west, in front of the camera: glitter path on the water
const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { m: { value: MOON } },
  vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;uniform vec3 m;float h(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
void main(){vec3 u=normalize(d);float y=clamp(u.y,0.,1.);vec3 c=mix(vec3(.09,.12,.2),vec3(.008,.012,.026),pow(y,.4));
vec3 g=floor(u*420.);float s=step(.9965,h(g))*smoothstep(.02,.25,y);c+=vec3(.9,.95,1.)*s*.9;
float md=max(dot(u,m),0.);c+=vec3(.55,.62,.8)*(pow(md,40.)*.25+pow(md,900.)*6.);gl_FragColor=vec4(c,1.);}` });
const sky = new THREE.Mesh(new THREE.SphereGeometry(8000, 48, 24), skyMat); scene.add(sky);
{ const es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(100, 32, 16), skyMat.clone()));
  const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromScene(es, .02).texture; pm.dispose(); }
const fogNight = new THREE.FogExp2('#101a2e', .00042); scene.fog = fogNight;
const hemi = new THREE.HemisphereLight('#2a3a66', '#05070b', .5); scene.add(hemi);
const key = new THREE.DirectionalLight('#a9bcff', 1.6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0004; key.shadow.normalBias = .4;
scene.add(key, key.target);

// ---------------- island ----------------
const NIGHT = new THREE.Group(); scene.add(NIGHT);
const P = D.island, NS = P.length;
const inside = (x, z) => { let c = false; for (let i = 0, j = NS - 1; i < NS; j = i++) { const [xi, zi] = P[i], [xj, zj] = P[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c; } return c; };
const edge = (x, z) => { let m = 1e9; for (let i = 0, j = NS - 1; i < NS; j = i++) { const [ax, az] = P[j], [bx, bz] = P[i], dx = bx - ax, dz = bz - az, u = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)); m = Math.min(m, Math.hypot(x - ax - u * dx, z - az - u * dz)); } return m; };
const height = (x, z) => { const d = edge(x, z), n = fbm(x * .03, z * .03); const rug = (fbm(x * .16, z * .16) - .5) * 9 * ss(0, 5, d) * (1 - ss(12, 30, d)) + (fbm(x * .5, z * .5) - .5) * 2.5 * ss(0, 3, d);
  return inside(x, z) ? 21 * ss(0, 12, d) + 15 * ss(12, 120, d) + (n - .4) * 4 * ss(0, 9, d) + rug : -2.5 - Math.min(d, 40) * .25 + n * 2; };
{ const g = new THREE.PlaneGeometry(600, 500, 300, 250); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, height(p.getX(i), p.getZ(i)));
  g.computeVertexNormals(); const nr = g.attributes.normal, col = new Float32Array(p.count * 3);
  const rock = new THREE.Color('#5e574f'), rock2 = new THREE.Color('#3b3732'), green = new THREE.Color('#2f3a27'), dirt = new THREE.Color('#57503f'), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = p.getY(i), steep = 1 - nr.getY(i), n = fbm(x * .12, z * .12);
    const strata = .75 + .5 * fbm(x * .08 + y * .9, z * .08 - y * .9); c.copy(green).lerp(dirt, ss(.3, .7, n)).lerp(rock.clone().multiplyScalar(strata), ss(.18, .5, steep)).lerp(rock2, ss(.55, .8, fbm(x * .4, z * .4)) * ss(.2, .5, steep)); if (y < .6) c.copy(rock2).multiplyScalar(.7);
    col.set([c.r, c.g, c.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const tm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 });
  tm.onBeforeCompile = s => {   // rock strata + cracks on steep faces (world-space noise, no texture files)
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;varying vec3 vWN;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;vWN=normalize(mat3(modelMatrix)*objectNormal);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWP;varying vec3 vWN;float h3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float f3(vec3 p){return n3(p)*.5+n3(p*2.07)*.25+n3(p*4.3)*.125+n3(p*8.9)*.0625;}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
float st=1.-smoothstep(.35,.75,vWN.y);float strata=f3(vec3(vWP.x*.15,vWP.y*1.6,vWP.z*.15));float crack=smoothstep(.62,.7,f3(vec3(vWP.x*.9,vWP.y*.12,vWP.z*.9)));
float grain=f3(vWP*1.3);diffuseColor.rgb*=mix(1.,(.55+.75*strata)*(1.-crack*.6)*(.8+.4*grain),st);`); };
  const m = new THREE.Mesh(g, tm); m.castShadow = m.receiveShadow = true; NIGHT.add(m); }

// boulders along the waterline
{ const g = new THREE.DodecahedronGeometry(1, 1), n = 900, im = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color: '#4a463f', roughness: .95, flatShading: true }), n), m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), e = new THREE.Euler();
  let k = 0; for (let i = 0; i < NS && k < n; i++) { const [ax, az] = P[i], [bx, bz] = P[(i + 1) % NS], L = Math.hypot(bx - ax, bz - az);
    for (let s = 0; s < L && k < n; s += 1.6) { const u = s / L, x = lerp(ax, bx, u) + (hash(k, 9) - .5) * 4, z = lerp(az, bz, u) + (hash(k, 8) - .5) * 4, sc = .6 + hash(k, 7) ** 2 * 2.4;
      e.set(hash(k, 1) * 6, hash(k, 2) * 6, hash(k, 3) * 6); qq.setFromEuler(e); m4.compose(new THREE.Vector3(x, -.4 + hash(k, 4) * .6, z), qq, new THREE.Vector3(sc, sc * .7, sc * 1.1)); im.setMatrixAt(k++, m4); } }
  im.count = k; im.castShadow = im.receiveShadow = true; NIGHT.add(im); }

// buildings with lit windows (world-space window grid in the shader)
const bMat = (lit, tint) => { const m = new THREE.MeshStandardMaterial({ color: tint, roughness: .88 });
  m.onBeforeCompile = s => { s.uniforms.uLit = { value: lit };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;varying vec3 vWN;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;vWN=normalize(mat3(modelMatrix)*objectNormal);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;varying vec3 vWN;uniform float uLit;float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
float vert=step(.5,1.-abs(vWN.y));float al=abs(vWN.x)>abs(vWN.z)?vWP.z:vWP.x;vec2 cl=vec2(al/2.4,vWP.y/3.4);vec2 f=fract(cl);
float win=step(.38,f.x)*step(f.x,.62)*step(.3,f.y)*step(f.y,.78)*vert;float on=step(1.-uLit,hh(floor(cl)+floor(vWP.xz*.01)));
diffuseColor.rgb*=1.-win*.75;diffuseColor.rgb*=mix(1.,.55,step(.5,vWN.y));totalEmissiveRadiance+=win*on*vec3(1.,.62,.28)*2.4;float grime=fract(sin(dot(floor(vWP.xz*.5)+floor(vWP.y*.7),vec2(7.1,3.7)))*913.1);diffuseColor.rgb*=.86+.14*grime;`); }; return m; };
const LIT = { 'Main Prison': .22, 'Building 64': .3, 'Administration Block': .3, 'Alcatraz Island Lighthouse': 0, 'Water Tower': 0 };
const cent = r => r.reduce((a, p) => [a[0] + p[0] / r.length, a[1] + p[1] / r.length], [0, 0]);
const BLD = {};
for (const b of D.buildings) {
  const sh = new THREE.Shape(b.ring.map(([x, z]) => new THREE.Vector2(x, -z))), [cx, cz] = cent(b.ring);
  let base = Infinity; for (const [x, z] of b.ring) base = Math.min(base, height(x, z)); base = Math.max(base, height(cx, cz) - 3);
  const g = new THREE.ExtrudeGeometry(sh, { depth: b.h, bevelEnabled: false }); g.rotateX(-Math.PI / 2); g.translate(0, base - .5, 0);
  const m = new THREE.Mesh(g, bMat(b.ruin ? 0 : (LIT[b.name] ?? .18), b.ruin ? '#4a453e' : '#8f897d')); m.castShadow = m.receiveShadow = true; NIGHT.add(m);
  BLD[b.name] = { c: new THREE.Vector3(cx, base + b.h, cz), base };
}
// water tower on legs (OSM gives the footprint only)
{ const w = BLD['Water Tower']; if (w) { const gTop = new THREE.Mesh(new THREE.CylinderGeometry(5.5, 5.5, 6, 24), new THREE.MeshStandardMaterial({ color: '#d6d0c2', roughness: .7 })); gTop.position.set(w.c.x, w.base + 22, w.c.z); gTop.castShadow = true; NIGHT.add(gTop);
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283, leg = new THREE.Mesh(new THREE.CylinderGeometry(.3, .3, 20, 6), new THREE.MeshStandardMaterial({ color: '#8a857a' })); leg.position.set(w.c.x + Math.cos(a) * 5, w.base + 10, w.c.z + Math.sin(a) * 5); leg.castShadow = true; NIGHT.add(leg); } } }

// glow helpers
const glowC = document.createElement('canvas'); glowC.width = glowC.height = 64; { const g = glowC.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.25, 'rgba(255,255,255,.5)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); }
const glowT = new THREE.CanvasTexture(glowC);
const spr = (c, s, parent = NIGHT) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowT, color: c, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false })); m.scale.setScalar(s); parent.add(m); return m; };

// searchlights: additive volumetric cones + spot lights that paint pools on the water
const beamMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, uniforms: { a: { value: .08 } },
  vertexShader: 'varying float l;varying vec3 n;varying vec3 vd;void main(){l=uv.y;vec4 w=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);vd=normalize(-w.xyz);gl_Position=projectionMatrix*w;}',
  fragmentShader: 'varying float l;varying vec3 n;varying vec3 vd;uniform float a;void main(){float e=pow(abs(dot(n,vd)),1.5);gl_FragColor=vec4(vec3(1.,.95,.82)*a*e*pow(l,1.6),1.);}' });
const LIGHTS = [];
const mkSearch = (pos, phase, speed, range) => {
  const pivot = new THREE.Object3D(); pivot.position.copy(pos); NIGHT.add(pivot);
  const len = range, g = new THREE.ConeGeometry(len * .09, len, 32, 1, true); g.translate(0, -len / 2, 0); g.rotateX(-Math.PI / 2);   // apex at pivot, points -z → +z after lookAt
  const cone = new THREE.Mesh(g, beamMat()); cone.rotation.y = Math.PI; pivot.add(cone);
  const sl = new THREE.SpotLight('#fff1d6', 900, len * 1.6, .1, .5, 1); sl.position.copy(pos); NIGHT.add(sl, sl.target);
  const lamp = spr('#fff4dc', 9); lamp.position.copy(pos);
  LIGHTS.push({ pivot, sl, phase, speed, pos, range }); };
const gt = BLD['Guard Tower'], mp = BLD['Main Prison'], lh = BLD['Alcatraz Island Lighthouse'];
if (gt) mkSearch(gt.c.clone().add(new THREE.Vector3(0, 1, 0)), 0, .35, 260);
if (mp) mkSearch(mp.c.clone().add(new THREE.Vector3(30, 1.5, -6)), 2.2, -.28, 300);
let lhLamp; if (lh) { lhLamp = spr('#ffe7b0', 16); lhLamp.position.copy(lh.c).add(new THREE.Vector3(0, 1.5, 0)); }

// water: dark, glossy, moving ripples
const nC = document.createElement('canvas'); nC.width = nC.height = 256; { const g = nC.getContext('2d'), im = g.createImageData(256, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) { const hx = (u, v) => fbm(u / 20, v / 20) * .7 + fbm(u / 7, v / 7) * .3, e = .8;
    const dx = hx((x + 1) % 256, y) - hx((x + 255) % 256, y), dy = hx(x, (y + 1) % 256) - hx(x, (y + 255) % 256), i = (y * 256 + x) * 4;
    im.data[i] = 128 + dx * 255 * e; im.data[i + 1] = 128 + dy * 255 * e; im.data[i + 2] = 255; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); }
const waterN = new THREE.CanvasTexture(nC); waterN.wrapS = waterN.wrapT = THREE.RepeatWrapping; waterN.repeat.set(700, 700);
const water = new THREE.Mesh(new THREE.PlaneGeometry(14000, 14000), new THREE.MeshStandardMaterial({ color: '#0b1828', roughness: .2, metalness: .15, normalMap: waterN, normalScale: new THREE.Vector2(.8, .8), envMapIntensity: 2.4 }));
water.rotation.x = -Math.PI / 2; water.receiveShadow = true; NIGHT.add(water);

// San Francisco on the horizon (south) and the Golden Gate (west-southwest): warm points of light
{ const g = new THREE.BoxGeometry(1, 1, 1), n = 2600, im = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ color: '#ffd9a0', toneMapped: false }), n), m4 = new THREE.Matrix4();
  for (let i = 0; i < n; i++) { const x = (hash(i, 1) - .5) * 7000, z = 2050 + hash(i, 2) * 900 + Math.max(0, Math.abs(x) - 2500) * -.3, y = 4 + hash(i, 3) * 30 + vn(x * .002, 0) * 120, s = 3 + hash(i, 4) * 6;
    m4.makeScale(s, s * .7, s).setPosition(x, y, z); im.setMatrixAt(i, m4); im.setColorAt(i, new THREE.Color().setHSL(.09 + hash(i, 5) * .05, .7, .5 + hash(i, 6) * .35)); }
  NIGHT.add(im);
  for (const [x, z] of [[-4300, 1400], [-4500, 2900]]) { const t = spr('#ff4030', 40); t.position.set(x, 220, z); }
  for (let i = 0; i <= 30; i++) { const u = i / 30, x = lerp(-4300, -4500, u), z = lerp(1400, 2900, u), y = 70 + 150 * Math.pow(2 * u - 1, 2); spr('#ffbf70', 14).position.set(x, y, z); } }

// the raft: 14 x 6 ft (4.3 x 1.8 m), three men paddling
const pw = BLD['Powerhouse'] || { c: new THREE.Vector3(60, 10, -120) }, NE = new THREE.Vector3(.72, 0, -.69).normalize();
const shore = pw.c.clone().setY(0); while (inside(shore.x, shore.z)) shore.addScaledVector(NE, 1);
const RAFT = new THREE.Group(); NIGHT.add(RAFT);
{ const rub = new THREE.MeshStandardMaterial({ color: '#2b2b29', roughness: .55 }), cloth = new THREE.MeshStandardMaterial({ color: '#2e3a52', roughness: .9 }), skin = new THREE.MeshStandardMaterial({ color: '#b98d73', roughness: .7 }), wood = new THREE.MeshStandardMaterial({ color: '#8a6a45', roughness: .8 });
  const tube = (l, x, z, ry) => { const m = new THREE.Mesh(new THREE.CapsuleGeometry(.2, l, 6, 12), rub); m.rotation.set(0, ry, Math.PI / 2); m.position.set(x, .18, z); m.castShadow = m.receiveShadow = true; RAFT.add(m); };
  tube(3.9, 0, .7, 0); tube(3.9, 0, -.7, 0); tube(1.1, 2.0, 0, Math.PI / 2); tube(1.1, -2.0, 0, Math.PI / 2);
  const floor = new THREE.Mesh(new THREE.BoxGeometry(4, .06, 1.3), rub); floor.position.y = .1; floor.receiveShadow = true; RAFT.add(floor);
  RAFT.userData.men = [-1.2, 0, 1.2].map((x, k) => { const man = new THREE.Group(); man.position.set(x, .15, 0);
    const torso = new THREE.Mesh(new THREE.CapsuleGeometry(.2, .42, 4, 10), cloth); torso.position.y = .5; torso.rotation.z = -.25;
    const head = new THREE.Mesh(new THREE.SphereGeometry(.12, 14, 10), skin); head.position.set(.08, .95, 0);
    const paddle = new THREE.Group(); const shaft = new THREE.Mesh(new THREE.CylinderGeometry(.025, .025, 1.5, 6), wood); const blade = new THREE.Mesh(new THREE.BoxGeometry(.03, .38, .16), wood); blade.position.y = -.75; paddle.add(shaft, blade); paddle.position.set(.1, .6, k % 2 ? .45 : -.45);
    for (const m of [torso, head, shaft, blade]) m.castShadow = true; man.add(torso, head, paddle); RAFT.add(man); return { paddle, k }; }); }
const foam = []; for (let i = 0; i < 10; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#cfd8e6', transparent: true, opacity: 0, depthWrite: false })); m.rotation.x = -Math.PI / 2; NIGHT.add(m); foam.push(m); }
const raftAt = t => shore.clone().addScaledVector(NE, 9 + Math.max(0, t - .5) * 1.9).add(new THREE.Vector3(0, 0, 0));

// ---------------- the desk + paper map ----------------
const DESK = new THREE.Group(); DESK.position.set(0, -2000, 0); scene.add(DESK);
const MW = 1.6, MH = .9, mpos = ([u, v]) => new THREE.Vector3((u - .5) * MW, .0045, (v - .5) * MH);
{ const desk = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 2.4), new THREE.MeshStandardMaterial({ map: deskT, roughness: .6 })); desk.rotation.x = -Math.PI / 2; desk.receiveShadow = true; DESK.add(desk);
  const paper = new THREE.Mesh(new THREE.BoxGeometry(MW, .004, MH), [0, 0, new THREE.MeshStandardMaterial({ map: mapT, roughness: .92 }), 0, 0, 0].map(m => m || new THREE.MeshStandardMaterial({ color: '#e8dfca', roughness: .9 })));
  paper.position.y = .002; paper.rotation.y = .02; paper.castShadow = paper.receiveShadow = true; DESK.add(paper);
  for (const [x, z, r, s] of [[-1.25, .55, .3, '#2a2420'], [1.3, -.6, -.2, '#3a3028']]) { const pr = new THREE.Mesh(new RoundedBoxGeometry(.52, .012, .38, 2, .004), new THREE.MeshStandardMaterial({ color: '#d8cfba', roughness: .9 })); pr.position.set(x, .006, z); pr.rotation.y = r; pr.castShadow = pr.receiveShadow = true; DESK.add(pr); } }
const RED = new THREE.MeshStandardMaterial({ color: '#c8322a', roughness: .35, metalness: .05 });
const mkPin = () => { const g = new THREE.Group(), head = new THREE.Mesh(new THREE.SphereGeometry(.016, 20, 14), RED), needle = new THREE.Mesh(new THREE.CylinderGeometry(.0018, .0012, .045, 6), new THREE.MeshStandardMaterial({ color: '#bbb', metalness: .9, roughness: .3 }));
  head.position.y = .052; needle.position.y = .022; head.castShadow = needle.castShadow = true; g.add(head, needle); DESK.add(g); return g; };
const PINS = [{ g: mkPin(), at: mpos(D.map.alcatraz), t0: 8.6 }, { g: mkPin(), at: mpos(D.map.angel_s), t0: 11.6 }];
const ROUTE = [D.map.alcatraz, D.map.angel_s, D.map.mainland_n].map(mpos), DASH = [];
{ let acc = 0; for (let k = 0; k < ROUTE.length - 1; k++) { const a = ROUTE[k], b = ROUTE[k + 1], L = a.distanceTo(b), n = Math.floor(L / .028);
    for (let i = 0; i < n; i++) { const p0 = a.clone().lerp(b, i / n), p1 = a.clone().lerp(b, (i + .55) / n), m = new THREE.Mesh(new THREE.CylinderGeometry(.0028, .0028, 1, 6), RED);
      m.position.copy(p0).lerp(p1, .5); m.position.y = .006; m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), p1.clone().sub(p0).normalize()); m.userData = { len: p0.distanceTo(p1), d: acc + i / n * L }; m.castShadow = true; DESK.add(m); DASH.push(m); }
    acc += L; } DASH.total = acc; }

// ---------------- animation ----------------
function setWorld(t) {
  const night = t < CUT; NIGHT.visible = night; DESK.visible = !night; sky.visible = night; scene.fog = night ? fogNight : null;
  hemi.intensity = night ? .5 : .25; hemi.color.set(night ? '#2a3a66' : '#ffe9cc');
  key.color.set(night ? '#a9bcff' : '#ffe2b8'); key.intensity = night ? 1.6 : 3.2;
  waterN.offset.set(t * .004, t * .0025);
  for (const L of LIGHTS) { const a = L.phase + t * L.speed, dir = new THREE.Vector3(Math.cos(a), -.2, Math.sin(a)).normalize(), tgt = L.pos.clone().addScaledVector(dir, L.range * .8); tgt.y = 0;
    L.pivot.lookAt(tgt); L.sl.target.position.copy(tgt); }
  const rp = raftAt(t); RAFT.position.copy(rp); RAFT.position.y = Math.sin(t * 1.7) * .05; RAFT.rotation.set(Math.sin(t * 1.3) * .03, Math.atan2(-NE.z, NE.x), Math.sin(t * 1.1) * .03);
  for (const { paddle, k } of RAFT.userData.men) { const ph = t * 2.6 + k * 1.3; paddle.rotation.set((k % 2 ? 1 : -1) * (.5 + Math.sin(ph) * .15), 0, Math.cos(ph) * .7); }
  foam.forEach((m, i) => { const age = i * .35, p = raftAt(t - age); m.position.set(p.x, .03, p.z); m.position.addScaledVector(new THREE.Vector3(-NE.z, 0, NE.x), (i % 2 ? 1 : -1) * (.9 + i * .18)); m.scale.set(.9 + age * .5, .12 + age * .05, 1); m.rotation.z = Math.atan2(-NE.z, NE.x) + Math.sin(i * 2.1) * .25; m.material.opacity = t > .6 ? .16 * (1 - i / 10) : 0; });
  if (lhLamp) lhLamp.material.opacity = .7 + .3 * Math.sin(t * 2);
  for (const p of PINS) { const u = clamp((t - p.t0) / .5), y = u < 1 ? (1 - u * u) * .35 : 0, bounce = u >= 1 ? Math.abs(Math.sin((t - p.t0 - .5) * 14)) * .012 * Math.exp(-(t - p.t0 - .5) * 6) : 0; p.g.position.copy(p.at).setY(y + bounce); p.g.visible = t > p.t0 - .05; }
  const grown = DASH.total * ss(9.2, 13.4, t); for (const m of DASH) { const v = clamp((grown - m.userData.d) / .03); m.visible = v > 0; m.scale.set(1, Math.max(.001, m.userData.len * v), 1); }
}
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
function camAt(t) {
  if (t < CUT) { const u = ss(0, CUT, t), r0 = raftAt(t);
    const p0 = V3(420, 230, -520), l0 = V3(0, 12, 0), p1 = r0.clone().addScaledVector(NE, 26).add(V3(-NE.z * 15, 7, NE.x * 15)), l1 = r0.clone().add(V3(0, .8, 0));
    const p = p0.clone().lerp(p1, u); p.y += Math.sin(u * Math.PI) * 40; const l = l0.clone().lerp(l1, ss(.25, 1, u)); return { p, l, ap: .006 }; }
  const u = ss(CUT, END, t), a = mpos(D.map.alcatraz), b = mpos(D.map.angel_s), mid = a.clone().lerp(b, ss(.2, .9, u));
  const p = mid.clone().add(V3(lerp(-.08, -.3, u), lerp(.32, .62, u), lerp(.42, .62, u))); return { p: p.add(DESK.position), l: mid.clone().add(DESK.position), ap: .02 };
}

// ---------------- overlay (thin caps, Simplicissimus-like labels in space) ----------------
function label(txt, x, y, a, lead) { if (a <= 0) return; o.save(); o.globalAlpha = a; o.font = '500 30px Mono'; o.letterSpacing = '4px'; o.shadowColor = 'rgba(0,0,0,.85)'; o.shadowBlur = 14;
  if (lead) { o.strokeStyle = 'rgba(255,255,255,.85)'; o.lineWidth = 2; o.beginPath(); o.moveTo(lead[0], lead[1]); o.lineTo(x - 14, y - 10); o.stroke(); o.fillStyle = '#fff'; o.beginPath(); o.arc(lead[0], lead[1], 5, 0, 7); o.fill(); }
  o.fillStyle = '#c8322a'; o.fillRect(x, y - 24, 18, 3); o.fillStyle = '#f2efe8'; o.fillText(txt, x + 30, y - 10); o.restore(); }
function proj(v) { const p = v.clone().project(cam); return [(p.x + 1) / 2 * OW, (1 - p.y) / 2 * OH, p.z]; }
function drawOverlay(t) {
  o.clearRect(0, 0, OW, OH); setWorld(t); const c = camAt(t); cam.position.copy(c.p); cam.lookAt(c.l); cam.updateMatrixWorld();
  o.font = '500 20px Mono'; o.letterSpacing = '2px'; o.fillStyle = 'rgba(232,228,218,.8)'; o.textAlign = 'left';
  o.fillText(t < CUT ? 'ILLUSTRATION · 3D RECONSTRUCTION · ISLAND AND BUILDINGS © OPENSTREETMAP CONTRIBUTORS' : 'GRAPHIC · MAP DATA © OPENSTREETMAP CONTRIBUTORS', 56, OH - 44);
  if (t < CUT) { label('ALCATRAZ · JUNE 11, 1962 · ABOUT 10 PM', 120, 140, ss(.6, 1.2, t) * (1 - ss(3.6, 4.1, t)));
    const [x, y] = proj(RAFT.position.clone().add(V3(0, 1.2, 0))); label('THE NORTHEAST SHORE · A BLIND SPOT', Math.min(x + 90, OW - 820), y - 120, ss(4.4, 5, t) * (1 - ss(6.9, 7.3, t)), [x, y]); }
  else { const [x, y] = proj(PINS[1].at.clone().add(DESK.position).add(V3(0, .06, 0))); label('THE PLAN: ANGEL ISLAND, THEN THE MAINLAND', Math.min(x + 70, OW - 980), y - 90, ss(12.2, 12.8, t), [x, y]); }
}

// ---------------- accumulation + finishing (from scripts/hf222w) ----------------
const rtOpts = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true };
const one = new THREE.WebGLRenderTarget(W, H, rtOpts), acc = new THREE.WebGLRenderTarget(W, H, { ...rtOpts, depthBuffer: false });
const b1 = new THREE.WebGLRenderTarget(W >> 2, H >> 2, { ...rtOpts, depthBuffer: false }), b2 = b1.clone(), b3 = new THREE.WebGLRenderTarget(W >> 4, H >> 4, { ...rtOpts, depthBuffer: false }), b4 = b3.clone();
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsG = new THREE.PlaneGeometry(2, 2);
const fs = (fragmentShader, uniforms = {}, extra = {}) => { const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader, ...extra }); const s = new THREE.Scene(); s.add(new THREE.Mesh(fsG, m)); s.m = m; return s; };
const addS = fs('varying vec2 v;uniform sampler2D t;uniform float a;void main(){gl_FragColor=vec4(texture2D(t,v).rgb*a,1.);}', { t: { value: null }, a: { value: 1 } }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, transparent: true });
const brightS = fs('varying vec2 v;uniform sampler2D t;void main(){vec3 c=texture2D(t,v).rgb;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.9,2.2,l),1.);}', { t: { value: null } });
const blurS = fs('varying vec2 v;uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,v).rgb*.227;c+=(texture2D(t,v+d*1.38).rgb+texture2D(t,v-d*1.38).rgb)*.316;c+=(texture2D(t,v+d*3.23).rgb+texture2D(t,v-d*3.23).rgb)*.07;gl_FragColor=vec4(c,1.);}', { t: { value: null }, d: { value: new THREE.Vector2() } });
const finalS = fs(`varying vec2 v;uniform sampler2D t,b,bb;uniform float seed,fade,warm;
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
void main(){vec3 c=texture2D(t,v).rgb+texture2D(b,v).rgb*.6+texture2D(bb,v).rgb*.5;c=aces(c*1.05);c=pow(c,vec3(1./2.2));
c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.85)*mix(vec3(.96,1.,1.06),vec3(1.04,1.,.95),warm);vec2 q=v-.5;c*=1.-dot(q,q)*.75;c+=(h(v*vec2(1920.,1080.))-.5)*.035;gl_FragColor=vec4(c*fade,1.);}`,
  { t: { value: acc.texture }, b: { value: b2.texture }, bb: { value: b4.texture }, seed: { value: 0 }, fade: { value: 1 }, warm: { value: 0 } });
const pass = (s, rt) => { R.setRenderTarget(rt); R.render(s, fsCam); };
const SHUTTER = .45 / 30;
window.seek = async function (t) {
  drawOverlay(t);
  R.setRenderTarget(acc); R.setClearColor(0, 0); R.clear(); R.autoClear = true;
  for (let i = 0; i < N; i++) {
    const j1 = halton(i + 1, 2), j2 = halton(i + 1, 3), j3 = halton(i + 1, 5), j4 = halton(i + 1, 7), j5 = halton(i + 1, 11), j6 = halton(i + 1, 13);
    const ts = t + (j3 - .5) * SHUTTER; setWorld(ts); const { p, l, ap: k } = camAt(ts);
    cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(l); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = p.distanceTo(l), ap = focus * k, ang = j1 * 6.2832, rad = Math.sqrt(j2) * ap, dx = Math.cos(ang) * rad, dy = Math.sin(ang) * rad;
    cam.translateX(dx); cam.translateY(dy); cam.updateMatrixWorld();
    const PM = cam.projectionMatrix.elements; PM[8] = -PM[0] * dx / focus - 2 * (j4 - .5) / W; PM[9] = -PM[5] * dy / focus - 2 * (j5 - .5) / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const night = ts < CUT, span = night ? 280 : .9, tgt = night ? V3(0, 0, 0) : DESK.position.clone();
    const sd = (night ? MOON.clone() : V3(-.55, .8, -.3).normalize()), s1 = V3(1, 0, 0).cross(sd).normalize(), s2 = sd.clone().cross(s1), sa = j6 * 6.2832, sr = Math.sqrt(j1) * (night ? .02 : .08);
    const sdir = sd.addScaledVector(s1, Math.cos(sa) * sr).addScaledVector(s2, Math.sin(sa) * sr).normalize();
    key.target.position.copy(tgt); key.position.copy(tgt).addScaledVector(sdir, span * 2.2); const c = key.shadow.camera; c.left = c.bottom = -span; c.right = c.top = span; c.near = .1; c.far = span * 5; c.updateProjectionMatrix();
    sky.position.copy(p);
    R.setRenderTarget(one); R.setClearColor(night ? 0x020308 : 0x000000, 1); R.clear(); R.render(scene, cam);
    addS.m.uniforms.t.value = one.texture; addS.m.uniforms.a.value = 1 / N; R.autoClear = false; pass(addS, acc); R.autoClear = true;
  }
  brightS.m.uniforms.t.value = acc.texture; pass(brightS, b1);
  blurS.m.uniforms.t.value = b1.texture; blurS.m.uniforms.d.value.set(4 / W, 0); pass(blurS, b2);
  blurS.m.uniforms.t.value = b2.texture; blurS.m.uniforms.d.value.set(0, 4 / H); pass(blurS, b1);
  blurS.m.uniforms.t.value = b1.texture; blurS.m.uniforms.d.value.set(16 / W, 0); pass(blurS, b4);
  blurS.m.uniforms.t.value = b4.texture; blurS.m.uniforms.d.value.set(0, 16 / H); pass(blurS, b3);
  blurS.m.uniforms.t.value = b3.texture; blurS.m.uniforms.d.value.set(8 / W, 0); pass(blurS, b4);
  blurS.m.uniforms.t.value = b1.texture; blurS.m.uniforms.d.value.set(4 / W, 0); pass(blurS, b2);
  finalS.m.uniforms.seed.value = t * 13.37; finalS.m.uniforms.warm.value = t < CUT ? 0 : 1;
  finalS.m.uniforms.fade.value = t < CUT ? ss(0, .4, t) * (1 - ss(CUT - .35, CUT, t)) : ss(CUT, CUT + .4, t) * (1 - ss(END - .3, END, t));
  R.setRenderTarget(null); R.render(finalS, fsCam);
  drawOverlay(t);
};
window.END = END;
await Promise.all(['500 23px Mono', '92px Serif'].map(f => document.fonts.load(f)));
window.ready = true;
