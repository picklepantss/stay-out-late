import * as THREE from 'three';
import { buildYard, U, ground, softTex, haloTex, mirror, glb } from './world.js';
import { makeGirl } from './josie.js';
import { buildBirch, makeBike, ours, putAway } from './birch.js';
import { makeNight } from './night.js'; import { makeTakes } from './takes.js';
import { makeRide } from './ride.js'; import { makeWheel } from './wheel.js'; import { makeQuiet } from './quiet.js'; import { makeDad } from './dad.js';
import { buildRoad } from './road.js';
import { buildCamp } from './camp.js';
import { makeFriday } from './friday.js';
import { makePost } from './post.js';
import { Input } from './input.js';
import { Player, gate } from './player.js';
import { moving, SWING } from './solid.js';
import { Sound } from './audio.js';
import { UI, $ } from './ui.js';
import { makeStory, hold } from './story.js';
import { Menu, kept } from './menu.js';
const el = $('c'), phone = matchMedia('(pointer: coarse)').matches, q = phone ? { grass: 14000, flies: 26, msaa: 2, dpr: 2 } : { grass: 42000, flies: 40, msaa: 4, dpr: 2 }, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const params = new URLSearchParams(location.search); if (params.has('low')) Object.assign(q, { grass: 9000, dpr: .7, msaa: 0 });
const r = new THREE.WebGLRenderer({ canvas: el, antialias: false, powerPreference: 'high-performance' }); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NoToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(46, 1, .08, 420), post = makePost(r, q), I = new Input(el), S = new Sound(), ui = new UI(I); let scale = 1, w = 1, h = 1;
function size() { w = innerWidth; h = innerHeight; const d = Math.min(devicePixelRatio || 1, q.dpr) * scale; r.setPixelRatio(d); r.setSize(w, h, false); post.size(Math.round(w * d), Math.round(h * d)); cam.aspect = w / h; cam.updateProjectionMatrix(); if (G.W) for (const k of ['flies', 'moths']) G.W[k].material.uniforms.uP.value = h * d; }
const G = window.G = { ui, I, S, cam, scene, post, busy: 0, fade: 1, cine: 'title', cineT: 0, swing: { a: 0, v: 0, on: false, b: 0, other: { a: 0, v: 0 } }, t: 0, gate: 0, at: p => new THREE.Vector3(p[0], p[2], -p[1]), dadTurn: 0, tasks: new Set(), views: {}, cast: [], props: {} };
S.near = (x, y, R) => { const p = cam.position; return Math.max(0, 1 - Math.hypot(p.x - x, -p.z - y) / R); };
addEventListener('resize', size);
const bar = f => $('bar').style.transform = `scaleX(${f})`;
let got = 0; const mgr = THREE.DefaultLoadingManager; mgr.onProgress = (u, a, b) => { got = Math.max(got, a / Math.max(b, 34)); bar(Math.min(.97, got)); };
// ------------------------------------------------ camera positions for when the camera is not hers. v3 are x, height, -north
const sm = { p: new THREE.Vector3(), l: new THREE.Vector3() }, A = new THREE.Vector3(), B = new THREE.Vector3(), port = () => cam.aspect < 1;
function cine(dt) {
  const t = G.cineT += dt, s = (x, y, z, a, b, c) => { cam.position.set(x, y, z); cam.lookAt(a, b, c); }; let fov = port() ? 62 : 40; const k = t * .06;
  if (G.cine === 'title') { const a = Math.sin(t * .045); if (port()) s(6.6 + a * .5, 1.75, 26.4, -8.6 + a * .3, 2.9, 34.5); else s(12.0 + a * .8, 1.85 + .04 * Math.sin(t * .2), 26.9 - a * .15, -5.6 + a * .4, 2.75, 32.8); fov = port() ? 64 : 44; }
  if (G.cine === 'swing') { const sg = G.swing; if (!sg.stop && !(sg.hand && sg.cut != null && t > 5)) sg.cut = Math.floor(t / 11) % 3; const c = sg.cut ?? 0, u = Math.min(1, sg.stop || sg.hand ? (sg.at ?? 0) + .02 * (t - (sg.t0 ?? t)) : (sg.t0 = t, sg.at = (t % 11) / 11)), b = G.W.node.swingB.position, sw = Math.sin(G.swing.a) * 1.85; 
    if (c === 0) { s(b.x - 1.35 + u * .55, 1.30, b.z - 3.0 - .1 * u, b.x + .22, 1.16, b.z + 1.2); fov = port() ? 56 : 38; } else if (c === 1) { s(b.x + .85 - u * .5, 1.45 + u * .12, b.z + 3.3 - u * .35, b.x - .35, 1.55, b.z - 3); fov = port() ? 62 : 44; } else { s(b.x + 1.55 - u * .1, 1.18, b.z - 1.05 - u * .2, b.x - .05, 1.10 + sw * .05, b.z - sw * .55); fov = port() ? 58 : 40; } }
  if (G.cine === 'end') { const u = Math.min(1, t / 26), e = u * u * (3 - 2 * u); s(-2.6 - e * .8, 1.45 + e * .5, 20.4, port() ? 9.0 - e * .8 : 3.4 - e * 1.2, 2.0 + e * .25, port() ? 32 : 34); fov = port() ? 66 : 48; }
  if (G.views[G.cine]) fov = G.views[G.cine](t, dt, port()); if (Math.abs(cam.fov - fov) > .01) { cam.fov = fov; cam.near = fov < 16 ? 1.2 : .08; cam.updateProjectionMatrix(); }
}
G.swingCam = to => { G.camTo = to; };
// the old drive-in, across the fields at the end of the alley
function driveIn() {
  const g = new THREE.Group(), m = c => new THREE.MeshBasicMaterial({ color: c, fog: false }), bx = (w, h, d, c, x, y, z, rz = 0) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m(c)); o.position.set(x, y, z); o.rotation.z = rz; g.add(o); };
  bx(21, 10, .5, '#6f7977', 0, 13, 0); bx(22, .6, .8, '#5f6967', 0, 18.2, 0); bx(22, .6, .8, '#5f6967', 0, 7.8, 0); for (const [x, y, w, h] of [[-6.4, 15.6, 3.2, 1.6], [4.8, 10.2, 2.4, 2.6], [8.2, 16.4, 1.6, 1.4]]) bx(w, h, .1, '#525b59', x, y, .3); for (let i = 0; i < 6; i++) { const x = -10 + i * 4; bx(.5, 9, .5, '#525b59', x, 4, -.5); if (i < 5) { bx(.25, 9, .25, '#525b59', x + 2, 4, -.6, .46); bx(.25, 9, .25, '#525b59', x + 2, 4, -.6, -.46); } } g.position.set(-92, -1, -19.5); g.lookAt(0, -1, -12); g.visible = false; scene.add(g); return g;
}
let away = false, last = 0, slow = 0, frames = 0;
export function frame(now) { requestAnimationFrame(frame); const dt = Math.min(.05, (now - last) / 1000 || .016); const raw = (now - last) / 1000; last = now; if (document.hidden || away) return; step(dt); draw(); if (!params.has('fix') && !G.loading && G.t > 2 && raw < 1.5) { slow += raw; frames++; if (slow > 3) { const avg = slow / frames; slow = frames = 0; if (avg > .030 && (scale > .72 || G.mir)) { if (G.mir && scale < .87) G.mir = false; else if (scale > .72) scale = Math.max(.72, scale * .87); for (const k of G.W.lawn === G.W.grass ? ['grass'] : ['grass', 'lawn']) { const g = G.W[k].geometry; g.instanceCount = Math.max(5000, Math.floor(g.instanceCount * .76)); } size(); } } } }
// a hanging seat gives way when somebody walks into it, goes along in front of them, and swings back behind them
function nudge(x, s) { const p = G.P.pos, y = p.y - SWING.y, d = y - SWING.L * Math.sin(s.a); if (G.P.noclip || Math.abs(p.x - x) > .44 || Math.abs(d) > .34) return; const a = Math.asin(Math.max(-.5, Math.min(.5, (y - Math.sign(d) * .34) / SWING.L))); if (Math.abs(a) < .5) s.v = -Math.cos(G.P.yaw) * G.P.v / SWING.L; else s.v = 0; s.a = a; }
function step(dt) {
  if (G.loading) { S.tick(dt, S); return; }
  const { P, J, W, st } = G, yard = W.level.name === 'yard'; G.t += dt; U.time.value += dt; I.poll(dt); if (I.hit.c0 || I.hit.Digit1 || I.hit.Numpad1) ui.pick?.(0); if (I.hit.c1 || I.hit.Digit2 || I.hit.Numpad2) ui.pick?.(1);
  if (G.answer && !G.busy && I.take('act')) G.answer();
  // the swings: a weight on a chain, and one of them with her on it
  const sw = G.swing, Lc = 2.05; if (yard) { if (!sw.hand) { const f = -9.81 / Lc * Math.sin(sw.a) - sw.v * (sw.stop ? 2.4 : .035); sw.v += f * dt; } const want = I.move.y > .3 || I.k.Space ? .62 : .30; if (sw.on && !sw.stop && !sw.hand) { const e = .5 * sw.v * sw.v + 9.81 / Lc * (1 - Math.cos(sw.a)), eW = 9.81 / Lc * (1 - Math.cos(want)); sw.v += Math.sign(sw.v || 1) * Math.max(-.12, Math.min(.35, (eW - e) * .9)) * dt; } const a0 = sw.v; if (!sw.hand) sw.a += sw.v * dt; if (Math.sign(a0) !== Math.sign(sw.pv || a0)) S.creak(Math.sign(a0), Math.abs(sw.a)); sw.pv = a0; if (!sw.on) { sw.a *= Math.exp(-dt * .12); nudge(SWING.B, sw); } W.node.swingB.rotation.x = sw.a; const o = sw.other; o.v += (-9.81 / Lc * Math.sin(o.a) - o.v * .05) * dt; o.a += o.v * dt; nudge(SWING.A, o); sw.b = o.a + .035 * Math.sin(U.time.value * 2.13) * (.6 + .4 * Math.sin(U.time.value * .3)); W.node.swingA.rotation.x = sw.b; }
  W.tickle?.(dt); for (const f of [...G.tasks]) f(dt);
  if (G.sim) G.sim(dt); else if (!G.cine) P.move(dt); else if (P.auto || P.want != null) P.move(dt);
  if (G.sim) ; else if (sw.on) { P.yaw = Math.PI; P.st.swingV = Math.max(-1, Math.min(1, sw.v * .75)); P.st.speed = P.st.yawRate = 0; } else { P.st.swingV = 0; P.body(dt); }
  if (G.camTo != null && P.closeUp) { const d = Math.atan2(Math.sin(G.camTo - P.cy), Math.cos(G.camTo - P.cy)); P.cy += d * (1 - Math.exp(-2.2 * dt)); P.cp = damp(P.cp, .03, 2, dt); if (Math.hypot(I.look.x, I.look.y) > 3) G.camTo = null; }
  // things to notice
  let best = null, bd = 9; const quiet = G.busy || P.locked || G.cine || ui.pick || G.answer; for (const k in G.things) { const t = G.things[k], c = t.s || t.p, d = Math.hypot(c[0] - P.pos.x, c[1] - P.pos.y), f = Math.cos(Math.atan2(t.p[0] - P.pos.x, -(t.p[1] - P.pos.y)) - P.cy); t.d = d; const s = d - f * 1.0; if (d < t.r && f > -.2 && s < bd) { bd = s; best = k; } }
  if (G.ask && I.take('act')) G.ask.act(); G.best = quiet ? null : best; if (!quiet) P.st.look = best ? G.at(G.things[best].p) : null; if (!quiet && best && I.take('act')) { G.interact(best); if (!G.things[best]) G.best = null; } if (G.cine === 'swing' && !G.busy && I.take('act')) G.stand();
  if (yard && P.v > 2.3 && !G.cine && P.pos.y < 3.6 && P.pos.x > -3 && P.pos.x < 2.2 && st.step !== 'intro') G.dadHears();
  J.root.updateMatrixWorld(); J.update(dt, P.st); J.light(dt, sw.on ? ground(J.root.position.x, J.root.position.z) : P.y); U.feet.value.copy(J.root.position); if (sw.on) U.feet.value.y = 9; for (const c of G.cast) { if (c.root.visible) { c.owe = (c.owe || 0) + dt; if (c.few && ++c.turn % c.few) continue; c.root.updateMatrixWorld(); c.update(Math.min(c.owe, .15), c.st); c.owe = 0; if (c.tilt) c.b.head.rotateZ(c.tilt); } c.light(dt, c.gy); }
  if (yard) { W.dad.visible = false; W.node.gate.rotation.y = damp(W.node.gate.rotation.y, G.gate, 14, dt);
  const T = U.time.value, cut = Math.floor(T / 5.3), fl = .75 + .25 * Math.sin(cut * 12.9) + .08 * Math.sin(T * 13) + .06 * Math.sin(T * 31); W.tv.uniforms.uB.value = .8 + .3 * fl + .55 * (G.crowd || 0); W.tvGlow.material.opacity = .05 * fl + .07 * (G.crowd || 0); const dk = W.node.duck; dk.rotation.y = T * .13; dk.position.x = 2.5 + .22 * Math.sin(T * .11); dk.position.z = -7.5 + .22 * Math.cos(T * .14); dk.position.y = .168 + .006 * Math.sin(T * 1.7);
  if (st.beam) { st.beam += dt; const x = -8 + st.beam * 1.35, on = Math.min(1, st.beam) * (x > 7 ? Math.max(0, 1 - (x - 7)) : 1); G.beam.visible = on > .01; G.beam.position.set(x, 1.72 + .10 * Math.sin(st.beam * 5.6), -18.6); G.beam.material.opacity = on * .75; G.beam2.visible = on > .01; G.beam2.position.set(x + 2.2 + Math.sin(st.beam * 1.3) * 1.2, 2.9 + .5 * Math.sin(st.beam * .9), -21.5); G.beam2.material.opacity = on * .085; P.st.look = G.at([x, 18.6, 1.7]); if (Math.floor(st.beam * 1.9) !== Math.floor((st.beam - dt) * 1.9)) S.hitN(1500, 1, .022 * on, .09, 'bandpass', 0, Math.max(-1, Math.min(1, x / 9)), .4); if (x > 8.2) { st.beam = 0; st.beamDone = true; G.beam.visible = G.beam2.visible = false; P.st.look = null; } } }
  G.screen.visible = yard && ['fence1', 'fence2', 'swing'].includes(G.cine); post.u.soft.value = 0; if (G.cine) { G.J.fade.value = 1; cine(dt); } else P.camera(dt); post.u.fade.value = damp(post.u.fade.value, G.fade, G.fade ? 1.9 : 4.5, dt); S.tick(dt, S); const said = w_ => S.on && S.now?.who === w_ ? S.c.currentTime - S.now.t : null; J.voice = S.on ? S.mouth() : null; J.now = said('Josie'); for (const c of G.cast) { c.voice = S.on ? S.mouth(c.name) : null; c.now = said(c.name); }
  cam.updateMatrixWorld(); for (const k of G.kids || []) { const c = G[k], p = A.copy(c.root.position); p.y += 1; const d = p.distanceTo(cam.position), big = .9 / (d * Math.tan(cam.fov * Math.PI / 360)), out = d > 4 && (p.project(cam).z > 1 || Math.abs(p.x) > 1.25 || Math.abs(p.y) > 1 + big); c.turn ??= G.kids.indexOf(k); c.few = out ? 6 : big < .05 ? 4 : big < .12 ? 2 : 0; }
  A.copy(J.root.position).y += 1.1; const hd = A.distanceTo(cam.position); A.project(cam); ui.her = [(A.x * .5 + .5) * w, h * .30 / (hd * Math.tan(cam.fov * Math.PI / 360) * 1.0) + 62]; for (const k in G.things) { const t = G.things[k]; ui.tag(k, t.name, t.verb); const guide = t.guide && t.d > 3.2 && (!yard || P.pos.y > -4 || st.step === 'dell'); ui.place(k, t.p, cam, G.best === k, !quiet && (G.best === k || guide || (t.d < 4.2 && !G.best)), w, h, guide); }
  const bt = $('go'), up = G.cine === 'swing' && !G.busy; const lab = G.ask ? G.ask.verb : G.answer ? 'Answer' : up ? 'Get up' : G.best ? G.things[G.best].verb : ''; const show = I.mode === 'touch' && lab; if (bt.textContent !== lab && lab) bt.textContent = lab; bt.className = show ? 'on' : ''; const hint = I.mode !== 'touch' && G.ask ? `${G.ask.pre?.() || ''}<kbd>${I.glyph()}</kbd>${G.ask.verb}` : I.mode !== 'touch' && up && G.cineT > 5 ? `<kbd>${I.glyph()}</kbd>get up · hold ${I.mode === 'pad' ? 'the stick forward' : '<kbd>W</kbd>'} to go higher` : ''; if (G.ask?.k != null || G.strain) { G.strain = G.ask?.k ?? 0; for (const n of ['hint', 'go']) $(n).style.setProperty('--k', G.strain.toFixed(3)); } if (G.hinted !== hint) { G.hinted = hint; $('hint').innerHTML = hint; $('hint').className = G.ask && !G.ask.low ? 'ask' : ''; } document.body.classList.toggle('touch', I.mode === 'touch'); if (G.answer) { const q = I.mode === 'touch' ? '' : `<kbd>${I.glyph()}</kbd>answer`; if (G.rang !== q) { G.rang = q; $('ring2').querySelector('i').innerHTML = q; } }
  G.onframe?.(dt); I.end();
}
let road = () => { };
G.mir = true;
function draw() { if (G.loading) return; r.info.autoReset = false; r.info.reset(); const p = cam.position, W = G.W; W.level.show(p, W); road(cam, G.mir && W.level.wet(p)); post.render(scene, cam, U.time.value); G.info = { tri: r.info.render.triangles, calls: r.info.render.calls }; }
G.step = step; G.draw = draw;
// puts one place away and takes out another. the picture stays black meanwhile. whoever is needed there comes along
const people = async (...who) => { await Promise.all(who.map(async ([k, n]) => { if (G[k]) return; const c = await makeGirl(scene, G.W, n, G.J); Object.assign(c, { st: { speed: 0, yawRate: 0 }, gy: 0, name: n[0].toUpperCase() + n.slice(1), stiff: k === 'T' ? 1 : .4 }); c.root.visible = false; G[k] = c; G.cast.push(c); })); }; G.people = people;
const things = async () => { if (G.props.mask) return; const g = await glb('assets/props.glb'); const L = []; g.scene.traverse(o => { if (o.isMesh) L.push(o); }); for (const o of L) { const n = o.name.replace(/_\d+$/, ''); o.material = n === 'rec' ? new THREE.MeshBasicMaterial({ color: '#ff2a18' }) : new THREE.MeshLambertMaterial({ vertexColors: true, side: 2 }); o.castShadow = true; o.removeFromParent(); G.props[n] = o; } G.props.mask.add(G.props.ribbon); };
// somebody who isn't in the next part gives back what they take up on the graphics card. should they come along after all, it is simply brought again
const W_yard = () => G.W.level.name === 'yard' && !G.loading; const rest = c => c?.root.traverse(o => { if (!o.isMesh) return; o.geometry.dispose(); for (const m of [o.material].flat()) for (const k in m) if (m[k]?.isTexture) m[k].dispose(); });
// kids: who else is there
G.travel = async (to = 'birch', kids = [], more) => {
  G.loading = true; try {
    G.leaveHome?.(); putAway(scene, G.W); road = () => { }; if (to === 'road' || to === 'camp') rest(G.D); if (to !== 'camp') for (const k of G.kids || []) rest(G[k]); const W = to === 'birch' ? await buildBirch(scene, q) : to === 'road' ? await buildRoad(scene, q) : to === 'camp' ? await buildCamp(scene, q, cam) : await buildYard(scene, { ...q, grass: Math.round(q.grass * .5) }, true); G.W = ours(W); if (W.solid) W.solid.movers = moving(G); if (to !== 'road' && to !== 'camp') road = mirror(r, W, scene); G.J.setWorld(W); await Promise.all([things(), people(['T', 'tess'], ...(to === 'birch' ? [] : to === 'road' || to === 'camp' ? [['Z', 'zach']] : [['Z', 'zach'], ['D', 'dell']])), (async () => { G.bike ||= await makeBike(scene); })(), people(...kids.map(k => [k, k]))]); G.kids = [...new Set([...(G.kids || []), ...kids])]; await more?.();
    G.ex = post.u.ex; post.u.ex.value = to === 'corner' ? 2.3 : to === 'road' ? 2.5 : to === 'camp' ? 2.7 : 2.45; S.away = to === 'camp' ? 'road' : true; S.inPerson = true; S.how = null; const at = to === 'birch' ? [-120, 2, 0, 0, 2, 0] : to === 'road' ? [300, 1.4, 0, 340, 1.4, 0] : to === 'camp' ? [0, 14, 69, 0, 2, -10] : [6, 2, 24, 10, 1, 31]; cam.position.set(...at.slice(0, 3)); cam.lookAt(...at.slice(3)); cam.updateMatrixWorld(); for (const c of G.cast) c.root.visible = true; r.compile(scene, cam); for (const c of G.cast) c.root.visible = false; size(); G.loading = false;
  } catch (e) { console.error(e); $('card').innerHTML = 'The next street would not open.<br><small>Please reload the page.</small>'; $('card').className = 'on'; throw e; }
};
(async () => {
  try {
    await document.fonts.load('40px Reenie').catch(() => { }); G.W = ours(await buildYard(scene, q)); G.W.solid.movers = moving(G); road = mirror(r, G.W, scene); G.J = await makeGirl(scene, G.W); G.P = new Player(G.J, cam, I); G.P.onstep = (v, hard) => S.step(v, hard); G.bike = await makeBike(scene); G.bike.park(.75, 3.50, Math.PI / 2, .18); makeTakes(G); makeWheel(G); makeStory(G); makeQuiet(G); makeDad(G); makeNight(G); const gl = (c, map = haloTex()) => { const o = new THREE.Sprite(new THREE.SpriteMaterial({ map, color: c, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); o.visible = false; scene.add(o); return o; }; G.glow = gl; makeRide(G); makeFriday(G); G.beam = gl('#ffe9b0'); G.beam.scale.set(.62, .62, 1); G.screen = driveIn(); G.beam2 = gl('#ffdf9a', softTex()); G.beam2.scale.set(3.2, 2.6, 1);
    post.u.ex.value = 2.4; size(); G.P.locked = true; G.P.pos = { x: 60, y: 60 }; G.J.root.position.set(60, 0, 0); r.compile(scene, cam); bar(1); document.body.classList.add('ready'); if (!params.has('hold')) requestAnimationFrame(t => { last = t; frame(t); }); G.ready = true;
    // and somebody for that couch, as soon as there is time for it
    people(['dad', 'dad']).then(() => { if (W_yard()) G.atHome(); else G.leaveHome(); }).catch(() => { });
    const hot = window.claude?.hot, back = s => { if (s && (s.x != null || s.at)) G.resume(s); }, here = () => ['walk', 'bike', 'wheel', 'out'].includes(G.st.step) ? { x: G.P.pos.x, y: G.P.pos.y, yaw: G.P.yaw, cy: G.P.cy, called: G.st.called, looked: G.st.looked, gate: gate.open, shut: G.st.shut, saw: G.st.saw, asked: G.st.asked, night: G.st.night, ...(G.wheel.on || G.st.step === 'out' ? { wheel: G.wheel.on ? [G.wheel.x, G.wheel.y, G.wheel.yaw] : [-8.93, -4.5, 0], out: G.st.step === 'out' } : {}) } : G.where(); hot?.snapshot?.(here); if (hot?.ready) hot.ready(back);
    // where you are is written down every few seconds: a phone closes the page whenever it likes
    const keep = () => { const s = here(); if (s) kept.set(s); else if (G.st.step === 'end') kept.set(null); }; setInterval(keep, 2500); addEventListener('pagehide', keep);
  } catch (e) { console.error(e); $('load').textContent = 'Something went wrong while opening the yard. Please reload the page.'; }
})();
$('skip').addEventListener('click', () => { S.start(); I.free = true; $('title').classList.add('gone'); G.toCamp({}); });
S.load(); S.loadFx(); $('begin').addEventListener('click', () => { S.start(); I.free = true; G.begin(); });
I.menu = new Menu(); { const s = kept.get(); if (s) { document.body.classList.add('kept'); $('begin').textContent = 'or start from the beginning'; $('on').addEventListener('click', () => { S.start(); I.free = true; G.resume(s); }); } }
// whoever leaves the page finds everybody where they were, and the sound goes on together with the picture (or a second later without it, if the phone does not want to)
let turn = 0; const leave = () => { turn++; away = true; hold(true); S.leave(); }, back = async () => { if (document.hidden) return; const n = ++turn; await Promise.race([S.back(matchMedia('(pointer: coarse)').matches ? .3 : 0), new Promise(r => setTimeout(r, 1200))]); if (n === turn && !document.hidden) { away = false; hold(false); } };
document.addEventListener('visibilitychange', () => document.hidden ? leave() : back()); addEventListener('pageshow', e => { if (e.persisted) back(); }); for (const e of ['touchend', 'click', 'keydown']) addEventListener(e, () => S.tap(), { capture: true, passive: true });
