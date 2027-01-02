// The yard and the corner of Maple and 3rd: measured light, painted surfaces, grass, leaves in the wind, a wet road, and the evening itself.
import * as THREE from 'three';
import { readPlace } from './solid.js';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
export const SCALE = 4, U = { time: { value: 0 }, wind: { value: 1 }, feet: { value: new THREE.Vector3(0, 0, 0) }, hush: { value: 0 } };
export const GAIN = { goods: 1, signs: 1, boards2: 1.5, haircard: 1.75, satin: 1.6, denim: 1.7, cord: 2, siding: 1.5, roof: 1.6, concrete: 1.5, asphalt: 1.7, shag: 1.7, panel: 1.6, wallpaper: 1.25, plaid: 1.7, webbing: 1.35, leafcard: 1.6, wood: 1.45, bark: 1.3, brick: 1.3, felt: 1.6, knit: 1.75, canvas: 1.6, hair: 1.9, metal: 1.7, plaster: 1.45 };
const TL = new THREE.TextureLoader(), cache = {};
// a phone takes the smaller copies of the heaviest pictures (art/small.py makes them): it can't show more than that, and it has less memory
export const PHONE = matchMedia('(pointer: coarse)').matches;
const SMALL = PHONE && new Set('tex/j_face tex/t_face tex/z_face tex/d_face tex/t_strand tex/j_strand tex/t_coat tex/z_coat tex/d_coat tex/dex_face tex/ray_face tex/gus_face tex/amy_strand tex/kim_strand tex/mitch_strand tex/mitch_face tex/amy_face tex/luke_face tex/kim_face tex/howard_face tex/fitz_face tex/wren_face tex/wren_coat tex/wren_strand tex/dad_face tex/dad_coat tex/dad_strand camp_out camp_rooms camp_ground'.split(' ').map(n => `assets/${n}.webp`));
export const small = url => SMALL && SMALL.has(url) ? url.replace('.webp', '_s.webp') : url;
export function tex(url, srgb = true, rep = true) {
  if (cache[url]) return cache[url];
  const p = new Promise((ok, no) => TL.load(small(url), t => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; ok(t); }, undefined, no)); return cache[url] = p;
}
const loadGLB = url => new Promise((ok, no) => new GLTFLoader().load(url, ok, undefined, no));
export const glb = loadGLB;
// where we are. a level knows its own ground, walls and lamps
let LV = null; export const setLevel = l => { LV = l; }, level = () => LV, ground = (x, z) => LV.ground(x, z);
// the steps under and in front of somebody who goes that way (s, c: sine and cosine of where they are heading): where each begins, in metres from where they are, and how much higher it is. a kerb is a step, too
export function steps(x, z, s, c, out = []) { out.length = 0; if (!LV?.ground) return out; let a = LV.ground(x - s * .5, z - c * .5); for (let k = -.46; k < 1.34; k += .04) { const b = LV.ground(x + s * k, z + c * k); if (Math.abs(b - a) > .06 && Math.abs(b - a) < .30) { let u = k - .04, w = k; for (let i = 0; i < 4; i++) { const m = (u + w) / 2; if (Math.abs(LV.ground(x + s * m, z + c * m) - a) < Math.abs(b - a) / 2) u = m; else w = m; } out.push([(u + w) / 2, b - a]); } a = b; } return out; }
// how high somebody is who walks there at this speed (rem: and is that far from standing still): on steps the middle of a body goes up as if on a ramp, it does not jump from one to the next. (and a little ahead of time, for what comes after is slow)
export function climbing(x, z, s, c, v, rem = 0) { const g = LV.ground(x + s * rem, z + c * rem), w = Math.min(1, Math.max(0, (v - .08) * 4)); if (w <= 0) return g; let a = 0, flat = true; for (let i = 0; i < 9; i++) { const k = v * .15 + (i - 4) * .0375, h = LV.ground(x + s * k, z + c * k); if (Math.abs(h - g) > .5) return g; if (Math.abs(h - g) > .03) flat = false; a += h; } return flat ? g : g + (a / 9 - g) * w; }
export const YARD = { name: 'yard', rooms: [-6.44, 6.44, .10, 8.44], rect: [-34, -26, 68, 68], ground: yardGround, lamp: l => Math.hypot(l.p[0], l.p[1] + 12) < 34, lines: true,
  indoors: (l, p) => l.z > 0 && l.z < 8.5 && Math.abs(l.x) < 6.5 && !(p.z < -.2 && l.z > -.01 && Math.abs(p.x - l.x) < 1.2 + Math.abs(p.z) * .9),      // lamps indoors only reach out through their windows
  show: (p, W) => { W.lawn.visible = p.z > 0 || p.x < -6.2 || p.x > 6.4; W.grass.visible = p.z < 9 || p.x < -6.2; }, wet: p => p.z > 1 && p.z < 60 && (p.z > 9 || Math.abs(p.x) > 6), hard: (x, y) => x > -2.8 && x < 4.5 && y < 3.14 && y > 0 || y < -17.1 || y < -2.6 && x > -11.1 && x < -7.5 };
// ground height, the same sum as gh() in art/yard.py. x east, z south
function yardGround(x, z) {
  const y = -z; if (x > 9.5 && x < 11.9 && y < -29.13 && y > -31.7) return y < -30.15 ? .60 : y < -29.81 ? .45 : y < -29.47 ? .30 : .15;      // up to the shop door
  if (x > -2.8 && x < 4.5 && y > 0 && y < 3.14) return (x > 2.2 && x < 3.65 && y < .63) ? .27 : .105;
  if (y < -.02 && y > -5 && x > -6.3 && x < 1.75) return .30;      // the living room
  if (y < -17.1) { if (y < -19.1) { const a = Math.abs(x); if (y > -27.76 || a < 4.3) return -.075; if (y > -27.94 || y < -28.2 && a < 4.48) return .06; return y < -28.2 && (y > -30.1 || a < 6.1) ? .045 : 0; } return y < -18.95 && x > -11 && x < -7.6 ? .0 : .04; }
  if (y < -2.7) return x > -11.1 && x < -7.5 ? .035 : Math.abs(x + 2.08) < .65 && y < -10.8 ? .03 : 0;
  const c = Math.min(Math.max((y - 3.5) / 3, 0), 1); return .045 * Math.sin(x * .55 + 1) * Math.sin(y * .47) * c - .05 * Math.exp(-(((x + 3.7) / 1.9) ** 2) - (y - 9.6) ** 2); }
// the light was measured under a grey sky. what came from that sky and what came from the lamps are told apart by their colour: so the sky can go, and the lamps stay. (that is looked up in a blurred copy of the light: otherwise the little squares it was compressed in show on every wall.) S: what is left of it, L: of the lamps
export const HOURS = {
  dusk: { sky: 'sky_dusk', S: [.410, .510, .700], L: [1.06, .98, .86], flat: [.330, .415, .600], plain: .66, dim: .88, fog: [.118, .136, .190], stars: .35 },        // eight minutes to ten, in June
  blue: { sky: 'sky_blue', S: [.295, .378, .545], L: [1.02, .94, .83], flat: [.232, .302, .445], plain: .52, dim: .74, fog: [.064, .080, .118], stars: .65 },
  night: { sky: 'sky_night', S: [.135, .175, .235], L: [.94, .85, .74], flat: [.135, .175, .235], plain: .30, dim: .50, fog: [.030, .041, .060], stars: 1 } };
// indoors (ROOMS: west, east, north, south) there is no sky at all
const LIT = '\n#ifdef HOUR\nvec3 lit(vec3 L,vec3 S){ float w=smoothstep(.10,.42,(S.r-S.b)/(S.r+1e-4)); return L*mix(HOUR,LAMPS,w); } vec3 lit(vec3 L){ return lit(L,L); }\n#else\nvec3 lit(vec3 L,vec3 S){ return L; } vec3 lit(vec3 L){ return L; }\n#endif\n';
THREE.ShaderLib.basic.fragmentShader = THREE.ShaderLib.basic.fragmentShader.replace('void main() {', LIT + 'void main() {').replace('vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );', 'vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );\n#ifdef ROOMS\nif( vWp.x > ROOMS.x && vWp.x < ROOMS.y && vWp.z > ROOMS.z && vWp.z < ROOMS.w && vWp.y < 8. ) lightMapTexel.rgb *= LAMPS; else\n#endif\nlightMapTexel.rgb = lit( lightMapTexel.rgb, texture2D( lightMap, vLightMapUv, 4. ).rgb );').replace('void main() {', 'varying vec3 vWp;\nvoid main() {');
THREE.ShaderLib.basic.vertexShader = THREE.ShaderLib.basic.vertexShader.replace('void main() {', 'varying vec3 vWp;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvWp = ( modelMatrix * vec4( transformed, 1. ) ).xyz;');
export const skies = (...n) => Promise.all(n.map(k => tex('assets/' + HOURS[k].sky + '.webp', true, false).then(t => { t.wrapS = THREE.RepeatWrapping; return [k, t]; }))).then(Object.fromEntries);
// what time it is here. it can get later, but not earlier
export function hour(W, world, name) {
  if (W.hour === name) return; W.hour = name; const H = HOURS[name], seen = new Set(), f = W.sampler0 ||= W.sampler, v = a => `vec3(${a.map(x => x.toFixed(3)).join(',')})`; SKYT.value = W.sky.material.uniforms.uS.value = W.skies[name]; W.sky.material.uniforms.uK.value = H.stars; W.dim = H.dim;
  W.sampler = (x, z, o = [0, 0, 0]) => { f(x, z, o); const q = Math.min(1, Math.max(0, ((o[0] - o[2]) / (o[0] + 1e-4) - .10) / .32)), w = q * q * (3 - 2 * q); for (let i = 0; i < 3; i++) o[i] *= H.S[i] + (H.L[i] - H.S[i]) * w; return o; };
  W.group.traverse(o => { const m = o.material; if (!m || seen.has(m)) return; seen.add(m); const k = m.userData.kind; if (m.uniforms?.uL || m.lightMap) { m.defines = { ...m.defines, HOUR: v(H.S), LAMPS: v(H.L), ...(m.lightMap && W.level.rooms ? { ROOMS: `vec4(${W.level.rooms.map(x => x.toFixed(2)).join(',')})` } : {}) }; m.needsUpdate = true; } else if (k === 'flat' || k === 'plain') { m.color.copy(m.userData.c0 ||= m.color.clone()); if (k === 'flat') m.color.multiply(new THREE.Color(...H.flat)); else m.color.multiplyScalar(H.plain); } });
  world.fog.color.setRGB(...H.fog);
}
export const nightfall = (W, world) => hour(W, world, 'night');
const UVW = () => { const f = v => v.toFixed(3), r = LV.rect; return `vec2 lmuv(vec2 p){ return (p-vec2(${f(r[0])},${f(r[1])}))/vec2(${f(r[2])},${f(r[3])}); }\n` + LIT; };        // the piece of ground that the measured light covers: west, north, how wide, how deep

const NOISE = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
`;
function windy(m, kind) {
  m.onBeforeCompile = s => { s.uniforms.uT = U.time; s.uniforms.uW = U.wind; s.vertexShader = 'uniform float uT,uW;' + NOISE + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
    ${kind === 'leaf' ? `float g=vn(position.xz*.16+vec2(uT*.35,uT*.12)); vec3 q=position; transformed+= uW*vec3(sin(uT*1.1+q.x*1.7+q.y),cos(uT*1.4+q.z*2.1),sin(uT*.9+q.z+q.y*1.3))*(.012+.05*g*g)*step(1.2,q.y); transformed.x+=uW*g*g*.10*smoothstep(2.,8.,q.y);`
      : `float dn=clamp((1.98-position.y)/1.4,0.,1.); float g=vn(vec2(uT*.45,position.z*.18))*.8+.2; transformed.x+=uW*dn*dn*(g*.34*sin(uT*.8)+.10*sin(uT*2.1+position.z*3.)+.05*sin(uT*4.3+position.z*7.+position.y*5.));`}`); };
  m.customProgramCacheKey = () => kind; return m;
}
export async function buildYard(world, q, night = false) {
  setLevel(YARD); const scene = new THREE.Group(); world.add(scene);
  const A = 'assets/', [G, near, far, street, gl, gm, gt, dt, at, ct, st, lamps] = await Promise.all([loadGLB(A + 'yard.glb'), tex(A + 'near_light.webp', true, false), tex(A + 'far_light.webp', true, false), tex(A + 'street_light.webp', true, false), tex(A + 'ground_light.webp', true, false), tex(A + 'ground_mask.webp', false, false), tex(A + 'tex/grass.webp'), tex(A + 'tex/dirt.webp'), tex(A + 'tex/asphalt.webp'), tex(A + 'tex/concrete.webp'), skies(night ? 'night' : 'dusk'), fetch(A + 'lamps.json').then(r => r.json())]);
  for (const t of [near, far, street, gl]) { t.channel = 1; } const first = Object.values(st)[0]; SKYT.value = first;
  const W = { node: {}, lamps, gl, level: YARD, group: scene, skies: st, spill: { p: [0, 0, -50], e: 0, c: [1, .86, .60], live: true } }, root = G.scene; lamps.push(W.spill); scene.add(root); const jobs = [];
  root.traverse(o => { if (o.name && !o.isBone) W.node[o.name] = o; });
  dress(root, W, { near, far, street }, { gl, gm, gt, dt, at, ct }, jobs);
  await Promise.all(jobs); W.sky = sky(first); scene.add(W.sky); W.sampler = lightSampler(gl); const mask = lightSampler(gm, true);
  W.sky.layers.enable(1); W.grass = grass(gl, gt, mask, q, 0); W.lawn = grass(gl, gt, mask, q, 1); scene.add(W.grass, W.lawn); W.flies = fireflies(q); scene.add(W.flies); W.moths = moths(); scene.add(W.moths);
  world.fog = new THREE.FogExp2(new THREE.Color(.300, .325, .312), night ? .0085 : .0058);
  // the blue of the television, moving on the grass outside the glass door
  const gm2 = new THREE.MeshBasicMaterial({ color: '#3f6ab8', transparent: true, opacity: .1, blending: THREE.AdditiveBlending, depthWrite: false, map: softTex() }); const pl = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 4.6), gm2); pl.rotation.x = -Math.PI / 2; pl.position.set(-.2, .125, -1.9); scene.add(pl); W.tvGlow = pl; W.sign = sign(); scene.add(W.sign);
  W.dad = W.node.dadhead; YARD.extra = null; YARD.solid = W.solid = readPlace(W, night ? [-19.3, 16.3, -36.3, -16] : [-19.3, 16.3, -36.3, 17.6], night ? [[0, -24]] : [[2.9, 1.4], [-8.7, -4]], yardGround, night ? 3.4 : 0); hour(W, world, night ? 'night' : 'dusk'); return W;
}
// gives everything its paint
export function dress(root, W, LM, { gl, gm, gt, dt, at, ct }, jobs) {
  root.traverse(o => {
    if (!o.isMesh) return; let n = o.name.replace(/_\d+$/, ''); if (!W.node[n]) n = o.parent?.name; const mn = o.material.name.replace(/_e$/, ''); let m; o.frustumCulled = n !== 'leaves';
    if (n === 'ground') { m = groundMat(gl, gm, gt, dt); }
    else if (n === 'road') { m = W.road = roadMat(gl, at); o.renderOrder = 1; }
    else if (n === 'pave') { m = paveMat(gl, ct); }
    else if (n === 'glow' || n === 'momlamp') { m = new THREE.MeshBasicMaterial({ vertexColors: true, fog: false }); m.color.setScalar(SCALE); }
    else if (n === 'flat') { m = new THREE.MeshBasicMaterial({ vertexColors: true, fog: W.level.name === 'birch', side: 2 }); m.color.setScalar(SCALE); }
    else if (n === 'tv') { m = W.tv = tvMat(); }
    else if (n === 'glass') { m = glassMat(); o.renderOrder = 3; }
    else if (n === 'water') { m = W.water = waterMat(); }
    else {
      m = new THREE.MeshBasicMaterial({ vertexColors: true }); const g = GAIN[mn] || 1; m.color.setScalar(g * (LM[n] ? 1 : SCALE)); if (LM[n]) { m.lightMap = LM[n]; m.lightMapIntensity = SCALE * Math.PI; } else m.userData.kind = 'plain';
      if (n === 'cloth' || n === 'double') m.side = 2; if (n === 'cloth') windy(m, 'cloth'); if (n === 'leaves') { m.alphaTest = .42; m.side = 2; windy(m, 'leaf'); }
      jobs.push(tex('assets/tex/' + (mn === 'grass' ? 'grass' : mn) + '.webp').then(t => { m.map = t; m.needsUpdate = true; }).catch(() => { }));
    }
    if (n === 'flat') m.userData.kind = n; o.material = m; if (n === 'street' || n === 'row' || n === 'glow' || n === 'far' || n === 'leaves' || n === 'double' || n === 'flat') o.layers.enable(1);
  });
}
export function lightSampler(t, raw) {
  const R = LV.rect, im = t.image, c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, 512, 512); const d = x.getImageData(0, 0, 512, 512).data, L = v => { v /= 255; return raw ? v : (v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4) * SCALE; };
  return (px, pz, out = [0, 0, 0]) => { const i = Math.min(511, Math.max(0, (px - R[0]) / R[2] * 511 | 0)), j = Math.min(511, Math.max(0, (pz - R[1]) / R[3] * 511 | 0)), k = (j * 512 + i) * 4; out[0] = L(d[k]); out[1] = L(d[k + 1]); out[2] = L(d[k + 2]); return out; };
}
export const SKYT = { value: null }, SKYF = `\n#define SKYK .62\nvec3 skyAt(sampler2D s,vec3 n,float lod){ float a=atan(-n.z,n.x); return textureLod(s,vec2(fract(.5-a/6.2831853),acos(clamp(n.y,-1.,1.))/3.14159265),lod).rgb*SKYK; }\n`;
const FOGV = '\n#include <fog_pars_vertex>\n', FOGF = '\n#include <fog_pars_fragment>\n';
function groundMat(gl, gm, gt, dt) {
  return new THREE.ShaderMaterial({ fog: true, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uL: { value: gl }, uM: { value: gm }, uG: { value: gt }, uD: { value: dt } },
    vertexShader: `varying vec2 w; ${FOGV} void main(){ w=position.xz; vec4 mvPosition=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mvPosition; #include <fog_vertex>
    }`.replace(/; #/g, ';\n#'), fragmentShader: `uniform sampler2D uL,uM,uG,uD; varying vec2 w; ${UVW()} ${FOGF}
    void main(){ vec2 uv=lmuv(w); vec3 L=lit(texture2D(uL,uv).rgb*4.,textureLod(uL,uv,4.).rgb); vec3 m=texture2D(uM,uv).rgb; vec3 a=texture2D(uG,w*.42).rgb, b=texture2D(uG,w.yx*.137+.3).rgb; vec3 g=mix(a,b,.42); g*=mix(vec3(.88,1.,.92),vec3(1.22,1.10,.86),smoothstep(.45,.85,m.g)); float stripe=smoothstep(-.25,.25,sin(w.x*5.2)); g*=mix(1.,.93+.11*stripe,1.-m.b); g=mix(vec3(dot(g,vec3(.3,.55,.15))),g,.72)*vec3(.92,.97,.98);
    vec3 d=texture2D(uD,w*.30).rgb; float k=smoothstep(.25,.75,m.r+(a.g-.35)*.8); g=mix(g*.80,d*.78,k); bool st=(w.y>18.90&&w.y<28.0)||(abs(w.x)<4.42&&w.y>27.5); if(st) g=vec3(.035,.037,.038); gl_FragColor=vec4(g*L,1.);
    #include <fog_fragment>
    }` });
}
// spot(r): somewhere for a blade to grow, [x, y, how tall], or nothing
export function grass(gl, gt, mask, q, front, spot) {
  const N = spot ? Math.floor(q.grass * spot.much) : front ? Math.floor(q.grass * .8) : q.grass, bl = 5, geo = new THREE.InstancedBufferGeometry(), v = [], ix = [], r = mulberry(front ? 11 : 4);
  for (let b = 0; b < bl; b++) { const a = r() * 6.28, d = .012 + r() * .055, x = Math.cos(a) * d, z = Math.sin(a) * d, f = r() * 6.28, h = .6 + r() * .6, w = .0045 + r() * .003, bx = Math.cos(f), bz = Math.sin(f), l = .25 + r() * .5, k = v.length / 5; const P = (s, y, o) => v.push(x + s * w * -bz + bx * o * l * .06, y * h, z + s * w * bx + bz * o * l * .06, y, b / bl); P(-1, 0, 0); P(1, 0, 0); P(-.75, .55, .3); P(.75, .55, .3); P(0, 1, 1); ix.push(k, k + 1, k + 3, k, k + 3, k + 2, k + 2, k + 3, k + 4); }
  geo.setAttribute('position', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Float32Array(v), 5), 3, 0)); geo.setAttribute('up', new THREE.InterleavedBufferAttribute(geo.attributes.position.data, 2, 3)); geo.setIndex(ix);
  const I = new Float32Array(N * 4), T = new Float32Array(N); let n = 0, tries = 0; const m = [0, 0, 0];
  const solid = (x, y) => front ? Math.abs(x + 9.3) < 1.9 || Math.abs(x + 2.08) < .75 && y < -10 || Math.abs(x) < 6.6 && y > -11.1 || x < -6.5 && y > -2.8 || x > 6.5 && y > -1.2 || Math.abs(y + 29.3) < 1.7 && y > -31 : (x > -2.9 && x < 4.6 && y < 3.35) || y < .3 && x > -6.6 && x < 6.6 || Math.hypot(x - 2.3, y - 7.6) < .9 || (x > 6.45 && y < -1);
  while (n < N && tries++ < N * 12) {
    if (spot) { const s = spot(r); if (!s) continue; mask(s[0], -s[1], m); if (r() < m[0] * 1.25) continue; I.set([s[0], ground(s[0], -s[1]) - .004, -s[1], r() * 6.28], n * 4); T[n] = (.040 + r() * .030) * s[2] * (m[1] > .75 ? .8 : 1); n++; continue; }
    const e = r(); let x = -11.45 + r() * 22.5, y = -2.4 + r() * 19.4; if (front) { x = -17.5 + r() * 35; y = -17.1 + r() * 16; if (r() < .10) { y = -30.5 - r() * 1.0; x = r() < .5 ? -6.3 - r() * 14 : 16 + r() * 4; } } else if (e < .10) { const s = r(); if (s < .4) y = 17.05 - r() * r() * .8; else if (s < .7) x = -11.5 + r() * r() * .7; else x = 11.1 - r() * r() * .7; } if (solid(x, y)) continue; mask(x, -y, m); if (r() < m[0] * 1.25) continue;
    const ed = front ? Math.min(Math.abs(y + 2.65) + (x > -6.5) * 9, Math.abs(y + 17.12) * 2 + .25) : Math.min(17.2 - y, x + 11.6, 11.2 - x), tall = ed < .5 ? 1.5 + r() * 1.6 * (1 - ed / .5) : 1, sw = !front && Math.abs(Math.hypot(x - 2.3, y - 7.6) - .92) < .1 ? 1.8 : 1; I.set([x, ground(x, -y) - .004, -y, r() * 6.28], n * 4); T[n] = (.040 + r() * .030) * tall * sw * (m[1] > .75 ? .8 : 1); n++;
  }
  geo.setAttribute('inst', new THREE.InstancedBufferAttribute(I, 4)); geo.setAttribute('tall', new THREE.InstancedBufferAttribute(T, 1)); geo.instanceCount = n;
  const mat = new THREE.ShaderMaterial({ side: 2, uniforms: { uL: { value: gl }, uG: { value: gt }, uT: U.time, uW: U.wind, uF: U.feet }, vertexShader: `attribute vec4 inst; attribute vec2 up; attribute float tall; uniform sampler2D uL,uG; uniform float uT,uW; uniform vec3 uF; varying vec3 c; ${UVW()} ${NOISE}
    void main(){ float s=sin(inst.w),k=cos(inst.w); vec3 p=position; float H=tall; p.y*=H; float sc=.7+H*9.; p.xz=mat2(k,s,-s,k)*p.xz*sc; vec3 w=p+inst.xyz; float h2=up.x*up.x; float g=vn(inst.xz*.35+vec2(uT*.5,uT*.2)); w.xz+=uW*h2*H*vec2(.55*g+.12*sin(uT*2.3+inst.x*3.),.25*g+.10*sin(uT*1.9+inst.z*4.)); vec2 d=w.xz-uF.xz; float r=length(d); float push=smoothstep(.30,.05,r)*step(abs(uF.y-inst.y),.25); w.xz+=normalize(d+1e-4)*push*H*up.x*.9; w.y-=push*H*up.x*.7;
    vec3 L=lit(texture2D(uL,lmuv(inst.xz)).rgb*4.); vec3 a=mix(texture2D(uG,inst.xz*.42).rgb,texture2D(uG,inst.zx*.137+.3).rgb,.42); float v=h21(inst.xz+up.y); a=mix(vec3(dot(a,vec3(.3,.55,.15))),a,.74)*vec3(.92,.97,.98); c=a*L*mix(.70,1.50,up.x)*(.80+.42*v); c=mix(c,c*vec3(1.18,1.08,.84),step(.86,v)); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`, fragmentShader: `varying vec3 c; void main(){ gl_FragColor=vec4(c,1.); }` });
  const o = new THREE.Mesh(geo, mat); o.frustumCulled = false; return o;
}
export function sky(t) {
  const m = new THREE.ShaderMaterial({ side: 1, depthWrite: false, uniforms: { uS: { value: t }, uT: U.time, uK: { value: 0 } }, vertexShader: `varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`, fragmentShader: `uniform sampler2D uS; uniform float uT,uK; varying vec3 d; ${SKYF} ${NOISE}
    // one star at most in every box of a net that is spread over the sky (an eight-sided roof laid flat, so that one look is enough). uK: how many of them are out already
    vec3 stars(vec3 n,float dim){ vec3 q=n*46.,a=abs(n); float w=fwidth(q.x)+fwidth(q.y)+fwidth(q.z); vec2 p=n.xz/(a.x+a.y+a.z),b=floor(vec2(p.x+p.y,p.x-p.y)*70.); float h=h21(b+.37),m=(h-.935)/.065; if(h<.935||m>uK*1.1) return vec3(0.); vec2 e=(b+.5+.6*(vec2(h21(b.yx+3.3),h21(b+8.1))-.5))/70.; e=vec2(e.x+e.y,e.x-e.y)*.5; float g=pow(h21(b.yx+7.7),5.),r=length(n-normalize(vec3(e.x,1.-abs(e.x)-abs(e.y),e.y)))*46.,z=max(.020+.030*g,w*.42); return dim*exp(-r*r/(z*z))*(.020/z)*(.020/z)*6.*(.16+1.5*g)*mix(vec3(.75,.86,1.1),vec3(1.1,.92,.74),h21(b.yx+1.9))*(.82+.18*sin(uT*(1.5+3.*m)+h*90.)); }
    void main(){ vec3 n=normalize(d); float a=atan(-n.z,n.x); vec2 uv=vec2(fract(.5-a/6.2831853+uT*.00006),acos(clamp(n.y,-1.,1.))/3.14159265); vec3 c=textureLod(uS,uv,0.).rgb*SKYK; c*=1.+(h21(gl_FragCoord.xy)-.5)*.05;
    if(n.y>.05&&uK>0.){ float clear=smoothstep(.9,1.25,c.b/max(c.r*1.18,.0008)); c+=stars(n,smoothstep(.05,.42,n.y)*clear*uK)*.42; }
    gl_FragColor=vec4(c,1.); }` }); const o = new THREE.Mesh(new THREE.SphereGeometry(200, 48, 32), m); o.frustumCulled = false; o.renderOrder = -10; return o;
}
function tvMat() {                                               // a ball game, from a long way off
  return new THREE.ShaderMaterial({ side: 2, uniforms: { uT: U.time, uB: { value: 1 } }, vertexShader: `varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `varying vec2 u; uniform float uT,uB; ${NOISE}
    void main(){ vec2 p=u; float cut=floor(uT/5.3); float k=h21(vec2(cut,3.)); vec3 c; float x=p.x+.03*sin(uT*.4+k*9.);
      if(k<.6){ c=mix(vec3(.10,.42,.16),vec3(.55,.36,.2),smoothstep(.62,.60,length((vec2(x,p.y)-vec2(.5,.15))*vec2(1.,1.3)))); c=mix(c,vec3(.12,.5,.2),smoothstep(.36,.34,length((vec2(x,p.y)-vec2(.5,.2))*vec2(1.,1.3)))); c=mix(c,vec3(.2,.25,.5),step(.78,p.y)); for(int i=0;i<4;i++){ float fi=float(i); vec2 m=vec2(.2+.2*fi+.02*sin(uT*1.7+fi*4.),.3+.12*h21(vec2(fi,cut))); c=mix(c,vec3(.95),smoothstep(.03,.02,length((vec2(x,p.y)-m)*vec2(1.6,.7)))); } }
      else { c=mix(vec3(.15,.2,.45),vec3(.3,.3,.6),p.y); c=mix(c,vec3(.85,.62,.48),smoothstep(.17,.15,length((vec2(x,p.y)-vec2(.5,.55))*vec2(1.2,.9)))); c=mix(c,vec3(.95,.95,1.),step(p.y,.34)*step(abs(x-.5),.27)); c=mix(c,vec3(.1,.15,.4),smoothstep(.0,.02,p.y-.64)*step(abs(x-.5),.14)*step(p.y,.75)); }
      c*=.85+.15*sin(p.y*330.); c+=.05*h21(p*200.+uT); vec2 e=abs(p-.5)*2.; c*=smoothstep(1.02,.88,max(e.x,e.y)); gl_FragColor=vec4(c*vec3(1.5,1.9,2.8)*uB,1.); }` });
}
function glassMat() { return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, uniforms: { uS: SKYT }, vertexShader: `varying vec3 w,n; void main(){ w=(modelMatrix*vec4(position,1.)).xyz; n=normal; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`, fragmentShader: `uniform sampler2D uS; varying vec3 w,n; ${SKYF} ${NOISE}
    void main(){ vec3 v=normalize(w-cameraPosition),N=normalize(n); N*=-sign(dot(N,v)); vec2 p=vec2(w.x+w.z,w.y); N=normalize(N+(vec3(vn(p*1.3),vn(p*1.3+9.),vn(p*1.3+4.))-.5)*.05); vec3 r=reflect(v,N); float f=.05+.95*pow(1.-max(dot(-v,N),0.),5.); float tree=smoothstep(.34,.20,r.y+(vn(vec2(atan(r.z,r.x)*9.,r.y*7.))-.5)*.22); vec3 c=mix(skyAt(uS,r,2.),vec3(.020,.028,.022),tree*.92); gl_FragColor=vec4(c,clamp(f*1.6+.05,0.,.9)); }` }); }
function waterMat() { return new THREE.ShaderMaterial({ transparent: true, uniforms: { uT: U.time, uS: SKYT }, vertexShader: `varying vec3 w; void main(){ w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`, fragmentShader: `uniform float uT; uniform sampler2D uS; varying vec3 w; ${SKYF} ${NOISE}
    void main(){ vec2 p=w.xz; float a=vn(p*3.+uT*.25),b=vn(p*3.+vec2(3.1,uT*.3)); vec3 n=normalize(vec3((a-.5)*.12,1.,(b-.5)*.12)); vec3 v=normalize(w-cameraPosition),r=reflect(v,n); float f=.04+.96*pow(1.-max(dot(-v,n),0.),5.); gl_FragColor=vec4(skyAt(uS,r,2.),clamp(.16+f,0.,.95)); }` }); }
// concrete: the path, the drive, the kerbs. dark where it is still wet
function paveMat(gl, ct) { return new THREE.ShaderMaterial({ fog: true, vertexColors: true, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uL: { value: gl }, uC: { value: ct }, uS: SKYT }, vertexShader: `varying vec3 w,n,k; ${FOGV} void main(){ w=position; n=normal; k=color.rgb; vec4 mvPosition=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mvPosition;
    #include <fog_vertex>
    }`, fragmentShader: `uniform sampler2D uL,uC,uS; varying vec3 w,n,k; ${UVW()} ${SKYF} ${NOISE} ${FOGF}
    void main(){ vec3 L=lit(texture2D(uL,lmuv(w.xz)).rgb*4.,textureLod(uL,lmuv(w.xz),4.).rgb); vec3 t=texture2D(uC,w.xz*.33).rgb*.6+texture2D(uC,w.zx*.11).rgb*.4; float wet=smoothstep(.42,.66,vn(w.xz*.55)*.6+vn(w.xz*1.9)*.4)*step(.5,n.y); vec3 c=k*t*1.5*L*mix(1.,.56,wet)*mix(.72,1.,step(.5,n.y)); vec3 v=normalize(w-cameraPosition),r=reflect(v,vec3(0.,1.,0.)); float f=.02+.98*pow(1.-max(-v.y,0.),5.); c+=skyAt(uS,normalize(r+vec3(0.,.12,0.)),4.)*f*wet*.30; gl_FragColor=vec4(c,1.);
    #include <fog_fragment>
    }` }); }
// asphalt after rain. the reflection is a real second look at the street from under the road, smeared by how rough each patch is
function roadMat(gl, at) { return new THREE.ShaderMaterial({ fog: true, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uL: { value: gl }, uA: { value: at }, uR: { value: null }, uM: { value: new THREE.Matrix4() }, uS: SKYT, uOn: { value: 0 } }, vertexShader: `uniform mat4 uM; varying vec3 w; varying vec4 q; ${FOGV} void main(){ w=position; q=uM*vec4(position,1.); vec4 mvPosition=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mvPosition;
    #include <fog_vertex>
    }`, fragmentShader: `uniform sampler2D uL,uA,uR,uS; uniform float uOn; varying vec3 w; varying vec4 q; ${UVW()} ${SKYF} ${NOISE} ${FOGF}
    float bar(vec2 p,vec2 c,vec2 h){ vec2 d=abs(p-c)-h; return smoothstep(.02,-.02,max(d.x,d.y)); }
    void main(){ vec2 p=w.xz; vec2 lu=clamp(lmuv(p),.002,.998); vec3 L=lit(texture2D(uL,lu).rgb*4.,textureLod(uL,lu,4.).rgb); vec3 a=texture2D(uA,p*.55).rgb*.62+texture2D(uA,p.yx*.17).rgb*.38; float big=vn(p*.22+3.)*.55+vn(p*.61)*.30+vn(p*1.7)*.15; float pud=smoothstep(.55,.70,big+.10*smoothstep(3.2,4.2,abs(p.y-23.45))); vec3 c=vec3(.105,.112,.116)*a*1.75;
      float line=0.; ${LV.lines ? '' : '/*'} for(int i=0;i<9;i++){ float x=float(i)*9.; line=max(line,max(bar(p,vec2(-9.5-x,23.45),vec2(1.5,.055)),bar(p,vec2(9.5+x,23.45),vec2(1.5,.055)))); } line=max(line,max(bar(p,vec2(-5.4,25.6),vec2(.20,2.05)),bar(p,vec2(5.4,21.3),vec2(.20,2.05)))); line=max(line,max(bar(p,vec2(0.,28.6),vec2(4.0,.09)),bar(p,vec2(0.,30.9),vec2(4.0,.09)))); line=max(line,bar(p,vec2(-2.1,32.0),vec2(1.95,.20))); ${LV.lines ? '' : '*/'} line*=smoothstep(.22,.42,vn(p*7.)*.5+vn(p*23.)*.5)*.80; c=mix(c,vec3(.50,.50,.47),line); c*=mix(1.,.62,pud);
      vec3 v=normalize(w-cameraPosition); float g=(vn(p*34.)-.5)*.6+(vn(p*90.)-.5)*.4; float f=.02+.98*pow(1.-max(-v.y,0.),5.); float ro=mix(1.,.10,pud); vec3 R=vec3(0.);
      if(uOn>.5&&q.w>0.){ vec2 s=q.xy/q.w; float far=clamp(6./length(w-cameraPosition),.12,1.); float W=0.; for(int i=-3;i<4;i++){ float t=float(i)/3.; float k=exp(-t*t*1.6); vec2 o=vec2(g*.010*ro,(t*.085+g*.05)*ro)*far; R+=min(textureLod(uR,s+o,.4+3.0*ro).rgb,vec3(3.))*k; W+=k; } R/=W; } else R=skyAt(uS,normalize(reflect(v,vec3(0.,1.,0.))+vec3(0.,.1,0.)),4.)*${LV.lines ? '1.' : '.38'};          // under trees most of what a road could mirror is leaves
      c=c*L*1.15+R*clamp(f*mix(.62,1.05,pud)+mix(.015,.05,pud),0.,1.); gl_FragColor=vec4(c,1.);
    #include <fog_fragment>
    }` }); }
export function mirror(r, W, scene, H = -.075) {
  const rt = new THREE.WebGLRenderTarget(512, 288, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), mc = new THREE.PerspectiveCamera(); mc.layers.set(1); W.road.uniforms.uR.value = rt.texture; const a = new THREE.Vector3(), b = new THREE.Vector3(), u = new THREE.Vector3(), m = W.road.uniforms.uM.value;
  return (cam, on) => { W.road.uniforms.uOn.value = on ? 1 : 0; if (!on) return; const w = Math.round(cam.aspect > 1 ? 640 : 384), h = Math.round(w / cam.aspect); if (rt.width !== w || rt.height !== h) rt.setSize(w, h);
    cam.getWorldPosition(a); cam.getWorldDirection(b); u.set(0, 1, 0).applyQuaternion(cam.quaternion); mc.position.set(a.x, 2 * H - a.y, a.z); mc.up.set(-u.x, u.y, -u.z); mc.lookAt(a.x + b.x, 2 * H - a.y - b.y, a.z + b.z); mc.updateMatrixWorld(); mc.projectionMatrix.copy(cam.projectionMatrix); mc.projectionMatrixInverse.copy(cam.projectionMatrixInverse);
    m.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse); const f = scene.fog, ro = W.node.road; r.setRenderTarget(rt); r.render(scene, mc); };
}
export function softTex() { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, '#fff'); g.addColorStop(.35, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
// what a lamp does to an eye that looks into it: one small point that is too bright, and round it a veil that has no edge (softTex has one: in light it falls off evenly, and that looks like a ball)
let halo = null; export function haloTex() { if (halo) return halo; const n = 128, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), d = x.createImageData(n, n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const r = Math.min(1, Math.hypot(i - 63.5, j - 63.5) / 63.5), k = (j * n + i) * 4; d.data[k] = d.data[k + 1] = d.data[k + 2] = 255; d.data[k + 3] = 255 * Math.min(1, 1.1 * Math.exp(-((r / .17) ** 2)) + .26 * (1 - r) ** 3.2); } x.putImageData(d, 0, 0); halo = new THREE.CanvasTexture(c); halo.colorSpace = THREE.SRGBColorSpace; return halo; }
export function fireflies(q, spot) {
  const n = q.flies, g = new THREE.BufferGeometry(), a = new Float32Array(n * 3), s = new Float32Array(n), r = mulberry(8); for (let i = 0; i < n; i++) { const e = r() < .55; a.set(spot ? spot(r) : [e ? -10.5 + r() * 21 : 3 + r() * 7, .25 + r() * r() * 2.0, e ? -(11 + r() * 5.8) : -(5 + r() * 10)], i * 3); s[i] = r(); }
  g.setAttribute('position', new THREE.BufferAttribute(a, 3)); g.setAttribute('s', new THREE.BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: U.time, uP: { value: 600 } }, vertexShader: `attribute float s; uniform float uT,uP; varying float b; void main(){ float t=uT*.35+s*60.; vec3 p=position+vec3(sin(t*1.1+s*9.)*.9,sin(t*1.7)*.22+.10*sin(uT*1.3+s*20.),cos(t*.8+s*5.)*.9); float c=fract(uT*(.13+.07*s)+s*7.); b=smoothstep(0.,.06,c)*smoothstep(.34,.10,c); vec4 v=viewMatrix*vec4(p,1.); gl_PointSize=uP*.085/-v.z*(.6+b); gl_Position=projectionMatrix*v; }`, fragmentShader: `varying float b; void main(){ float r=length(gl_PointCoord-.5)*2.; float k=exp(-r*r*22.)*1.8+exp(-r*r*4.)*.22; gl_FragColor=vec4(vec3(.85,1.,.28)*k*b*1.5,1.); }` }); const o = new THREE.Points(g, m); o.frustumCulled = false; return o;
}
export function moths(at) { const n = 9, g = new THREE.BufferGeometry(), a = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { const p = at ? at[i % at.length] : i < 4 ? [3.05, 2.30, -1.95] : i < 7 ? [-1.55, 2.30, -1.95] : [-2.62, 2.1, -3.35]; a.set(p, i * 3); s[i] = i / n; } g.setAttribute('position', new THREE.BufferAttribute(a, 3)); g.setAttribute('s', new THREE.BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: U.time, uP: { value: 600 } }, vertexShader: `attribute float s; uniform float uT,uP; varying float f; void main(){ float t=uT*(1.6+s*1.4)+s*50.; vec3 p=position+vec3(sin(t)*.20+sin(t*2.7)*.08,sin(t*1.6+1.)*.16+sin(t*3.9)*.05,-abs(cos(t*.9))*.22); f=abs(sin(uT*26.+s*9.)); vec4 v=viewMatrix*vec4(p,1.); gl_PointSize=max(2.,uP*.030/-v.z); gl_Position=projectionMatrix*v; }`, fragmentShader: `varying float f; void main(){ vec2 p=gl_PointCoord-.5; float k=step(abs(p.x)*mix(1.,3.,f)+abs(p.y)*1.4,.46); if(k<.5) discard; gl_FragColor=vec4(vec3(1.,.82,.58)*1.2,.9); }` }); const o = new THREE.Points(g, m); o.frustumCulled = false; return o; }
function sign() {                                                // painted by two nine-year-olds
  const c = document.createElement('canvas'); c.width = 512; c.height = 232; const x = c.getContext('2d'); x.fillStyle = '#b3341f'; x.font = '92px Reenie'; x.textAlign = 'center'; x.save(); x.translate(256, 92); x.rotate(-.04); x.fillText('KEEP OUT', 0, 0); x.restore(); x.fillStyle = '#2f4a7a'; x.font = '58px Reenie'; x.save(); x.translate(250, 158); x.rotate(.02); x.fillText('(this means YOU, Dad)', 0, 0); x.restore(); x.fillStyle = '#2f7a5a'; x.fillText('J + T  1982', 262, 212); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const o = new THREE.Mesh(new THREE.PlaneGeometry(.62, .28), new THREE.MeshBasicMaterial({ map: t, transparent: true, color: new THREE.Color(.30, .27, .28), polygonOffset: true, polygonOffsetFactor: -2 })); o.position.set(6.85, 3.21, -10.413); o.rotation.z = .06; return o;
}
export function mulberry(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
