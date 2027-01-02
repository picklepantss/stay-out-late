// The ride to Birch Lane, small stones at a window, and Tess coming down. Lines are ['who', 'what', mood]; '' is Josie thinking.
import * as THREE from 'three';
import { $ } from './ui.js';
import { ground } from './world.js';
import { BIRCH, makeBike } from './birch.js';
import { furnish } from './room.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const HOLDOUT = s => new THREE.Quaternion().setFromEuler(new THREE.Euler(-1.9, s * -.35, s * -.9, 'YXZ'));
const WX = 3.6, SPOT = [3.3, 9.7], LAWN = -.03, roofZ = y => 2.76 + (y - 12.28) / 2.72 * .52;
export function makeNight(G) {
  const { P, J, ui, I, S, cam, st } = G, { lines, say } = G, V = (x, y, h) => new THREE.Vector3(x, h, -y); let ball = null, glow = null, shade = null; const UPTHERE = V(WX, 14.9, 4.05), MOMS = V(8.3, 14.9, 1.95);
  // something that goes on for T seconds of the game's own time. f gets 0..1
  const over = (T, f = () => { }) => new Promise(ok => { let t = 0; const h = dt => { t += dt; f(cl(t / T), dt); if (t >= T) { G.tasks.delete(h); ok(); } }; G.tasks.add(h); });
  const cutTo = n => { J.body.visible = true; J.focus = ['win', 'sill', 'sillw', 'over', 'over2', 'edgeT', 'drop', 'sat', 'landT'].includes(n) ? G.T.root.position : null; if (G.cine !== n) { G.cine = n; G.cineT = 0; } };
  const film = on => document.body.classList.toggle('film', on);
  // ---- where the camera stands: [from], [to], how wide, how wide on a phone held upright. x east, y north, height
  const by = (wide, tall) => (t, dt, port) => (port ? tall : wide)(t, dt, port);        // on a wide screen black bars lie over the top and the bottom: there a head needs more room above it
  const still = (a, b, f, fp, drift = [0, 0, 0], T = 14) => (t, dt, port) => { const u = ss(0, 1, Math.min(1, t / T)); cam.position.set(a[0] + drift[0] * u, a[2] + drift[2] * u, -(a[1] + drift[1] * u)); cam.lookAt(b[0], b[2], -b[1]); return port ? fp : f; };
  // the same, counted from where Josie stands when it begins
  const near = (a, b, f, fp, d = [0, 0, 0], T = 14) => { let x = null, y = 0; return (t, dt, port) => { if (x == null || t <= dt * 1.5) { x = P.pos.x; y = P.pos.y; } const u = ss(0, 1, Math.min(1, t / T)); cam.position.set(x + a[0] + d[0] * u, a[2] + d[2] * u, -(y + a[1] + d[1] * u)); cam.lookAt(x + b[0], b[2], -(y + b[1])); return port ? fp : f; }; };
  // and one that only tilts: [from], [to], then as high as h1 between t0 and t1
  const tilt = (a, b, h1, t0, t1, f, fp, d = [0, 0, 0]) => (t, dt, port) => { const u = ss(t0, t1, t), v = ss(0, 1, Math.min(1, t / 6)); cam.position.set(a[0] + d[0] * v, a[2] + d[2] * v, -(a[1] + d[1] * v)); cam.lookAt(b[0], mix(b[2], h1, u), -b[1]); return port ? fp : f; };
  Object.assign(G.views, {
    ride1: (t, dt, port) => { const r = G.R.J, u = cl(t / 4.5); cam.position.set(r.s + mix(4.6, 3.4, u), mix(.55, .95, u), -r.l + (port ? 1.0 : 1.9)); cam.lookAt(r.s + .3, 1.02, -r.l); return port ? 52 : 40; },
    ride2: (t, dt, port) => { const r = G.R.J; r.lx = (r.lx || 0) - I.look.x * .0026; r.ly = cl((r.ly || 0) + I.look.y * .002, -.25, .45); if (performance.now() / 1000 - I.lastLook > 1.2) { r.lx = damp(r.lx, 0, 1.6, dt); r.ly = damp(r.ly, 0, 1.6, dt); } r.cy = damp(r.cy ?? P.yaw, P.yaw, 3.2, dt); const a = r.cy + r.lx, d = (port ? 3.9 : 3.3) + r.v * .06, s = Math.sin(a), c = Math.cos(a), sh = port ? .10 : .45, x = r.s - c * sh, z = -r.l + s * sh; cam.position.set(x - s * d * Math.cos(r.ly), 1.72 + d * Math.sin(r.ly), z - c * d * Math.cos(r.ly)); cam.lookAt(x + s * 5, 1.22 - r.ly * 3, z + c * 5); return (port ? 62 : 48) + r.v * .5; },
    arrive: still([10.2, 8.4, 1.45], [4.3, 15, 3.75], 38, 56, [-.7, .3, .1]), 
    // over her shoulder, and then after the stone
    aim: (t, dt, port) => { const a = port ? [4.05, 6.1, 1.25] : [4.72, 6.50, 1.16]; A.s = damp(A.s, A.see ? 1 : 0, A.see ? 4.5 : 3, dt); if (A.see) A.at.lerp(A.see, 1 - Math.exp(-9 * dt)); else if (A.s < .05) A.at.set(WX, 3.2, -13.6); const w = .62 * A.s; cam.position.set(a[0], a[2] + .10 * A.k, -a[1] - .25 * A.s); cam.lookAt(mix(port ? 3.3 : 3.05, A.at.x, w), mix(port ? 2.45 : 2.22, A.at.y, w), mix(-13.6, A.at.z, w)); return (port ? 62 : 47) * (1 - .22 * A.s) - 2 * A.k; }, mom: by(near([-.86, -1.45, 1.56], [4.39, 4.40, 1.66], 32, 0, [.06, .06, 0]), near([-.90, -1.45, 1.56], [3.36, 4.10, 1.66], 0, 44, [.06, .06, 0])),
    // all of it from the same side of the two of them: Tess looks down to the left, and Josie up to the right
    win: still([4.85, 11.7, 3.42], [WX + .02, 15.1, 3.98], 24, 34, [-.12, .1, 0]), joc: by(near([.69, 1.50, 1.98], [.06, -.09, 1.45], 24, 0, [-.10, -.06, 0]), near([.69, 1.50, 1.98], [-.02, -.05, 1.45], 0, 35, [-.10, -.06, 0])), sill: still([4.62, 11.9, 3.72], [3.60, 15.0, 3.92], 18, 27, [-.10, .05, 0]), sillw: still([4.88, 11.5, 3.62], [3.60, 15.0, 4.14], 23, 33, [-.08, .05, 0]),
    over: still([4.6, 6.2, 1.25], [3.85, 13, 2.85], 30, 50, [-.06, .12, 0]), over2: still([4.9, 5.9, 1.6], [3.72, 12.6, 2.72], 27, 46, [-.08, .14, 0]), edgeT: still([4.55, 10.15, 2.05], [3.60, 12.5, 3.40], 25, 33, [-.05, .03, 0]), jo2c: still([4.3, 11.9, 2.25], [3.35, 10.25, 1.47], 23, 32, [-.05, -.06, 0]), catchJ: by(still([3.63, 12.27, 3.74], [3.53, 11.02, 1.42], 50, 0, [0, -.03, -.03]), still([3.63, 12.27, 3.74], [3.53, 10.86, 1.42], 0, 60, [0, -.03, -.03])),
    drop: by(tilt([6.6, 8.3, 1.35], [3.62, 11.6, 2.02], 1.38, .95, 1.8, 50, 0), tilt([5.3, 6.9, 1.45], [3.5, 11.3, 2.05], 1.42, .95, 1.8, 0, 56)), sat: still([4.5, 9.7, 1.15], [3.52, 11.25, .62], 30, 42, [-.05, .03, 0]), upJ: still([4.45, 11.95, .92], [3.50, 10.05, 1.40], 30, 42, [-.05, -.04, 0]), handup: by(still([6.1, 9.4, 1.25], [3.55, 10.72, .95], 36, 0, [-.15, .05, 0]), still([6.4, 8.95, 1.3], [3.52, 10.56, .98], 0, 60, [-.15, .05, 0])), landT: still([4.5, 9.35, 1.55], [3.58, 10.9, 1.37], 30, 42, [-.05, .03, 0]), landJ: still([4.6, 12.0, 1.58], [3.52, 10.25, 1.42], 30, 42, [-.05, -.03, 0]), two2: still([6.0, 9.1, 1.3], [3.5, 10.6, 1.12], 36, 58, [-.2, .05, 0])
  });
  // somebody behind a curtain, with the light on behind her: her mother, in curlers
  function shadow() { const c = document.createElement('canvas'); c.width = 128; c.height = 176; const x = c.getContext('2d'); x.filter = 'blur(3px)'; x.fillStyle = '#2a1408'; x.beginPath(); x.ellipse(64, 44, 21, 26, 0, 0, 7); x.fill(); for (let i = 0; i < 7; i++) { const a = Math.PI * (1.02 + i * .16); x.beginPath(); x.arc(64 + Math.cos(a) * 24, 41 + Math.sin(a) * 27, 7.5, 0, 7); x.fill(); } x.fillRect(55, 62, 18, 24); x.beginPath(); x.moveTo(56, 76); x.bezierCurveTo(30, 82, 20, 92, 17, 122); x.lineTo(13, 180); x.lineTo(115, 180); x.lineTo(111, 122); x.bezierCurveTo(108, 92, 98, 82, 72, 76); x.fill(); const t = new THREE.CanvasTexture(c), m = new THREE.Mesh(new THREE.PlaneGeometry(.80, 1.10), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: .97, depthWrite: false })); m.position.set(9.5, 1.72, -15.03); m.renderOrder = 4; m.visible = false; return m; }
  // ---- things to look at
  const B = {
    tbike: { p: [1.6, 7.75, .75], r: 1.7, name: "Tess's bike", verb: 'Look', lines: [['', "Tess's bike. She never locks it. Nobody would dare.", 'smile']] },
    door: { p: [5.1, 14.8, 1.75], s: [5.1, 13.2], r: 1.9, name: 'front door', verb: 'Look', lines: [['', "Don't knock, she said. Her mom could hear a moth land.", 'curious']] },
    tv: { p: [8.3, 14.9, 1.95], s: [8.2, 11.6], r: 2.3, name: "her mom's window", verb: 'Look', lines: [['', "Her mom falls asleep with the TV on. Every night. It's like a night-light.", 'wistful']] },
    tire: { p: [.95, 9.45, 1.15], r: 1.5, name: 'tire swing', verb: 'Look', lines: [['', 'We both used to fit.', 'wistful']] },
    box: { p: [10.6, 4.5, 1.45], r: 1.4, name: 'mailbox', verb: 'Look', lines: [['', "The flag's been broken since Tess backed her mom's car into it.", 'smile'], ['', 'She was eleven.', 'smile']] },
    stones: { p: [11.75, 9.0, .45], r: 1.6, name: 'gravel', verb: 'Pick up a few', act: gather, guide: true }
  };
  const win = { p: [WX, 14.9, 4.35], s: SPOT, r: 2.6, name: 'her window', verb: 'Throw', act: toss, guide: true };
  G.where = () => st.step === 'ride' ? { at: 'birch', part: 'ride', ...G.memory() } : st.step === 'tess' ? { at: 'birch', part: 'house', got: true, ...G.memory() } : st.step === 'house' ? { at: 'birch', part: 'house', got: !!st.got, x: P.pos.x, y: P.pos.y, cy: P.cy, ...G.memory() } : null;
  // ------------------------------------------------ getting there
  G.toBirch = async s => {
    st.step = 'load'; G.fade = 0; P.locked = true; P.want = P.auto = null; J.root.visible = false; for (const k in G.things) ui.untag(k); G.things = {}; ui.note(''); ui.hush(); G.recall(s); if (s.part !== 'house') { $('card').innerHTML = 'Birch Lane<br><small>' + (s.part === 'ride' ? '12 minutes past ten' : 'half past ten') + '</small>'; $('card').className = 'on'; } await G.wait(.9); const t0 = performance.now(); await G.travel('birch'); await G.wait(Math.max(0, 2.2 - (performance.now() - t0) / 1000)); $('card').className = '';
    ball = new THREE.Mesh(new THREE.IcosahedronGeometry(.021, 1), new THREE.MeshBasicMaterial({ color: '#b9b3a2' })); ball.visible = false; G.scene.add(ball); glow = G.glow('#ffb45e'); glow.scale.set(3.0, 2.6, 1); glow.position.set(8.3, 1.85, -14.78); glow.visible = false; shade = shadow(); G.scene.add(shade); furnish(G.W); G.tbike ||= await makeBike(G.scene, 'T'); G.tbike.root.visible = false; J.root.visible = true; J.mood = 'rest'; J.walkie.visible = false; Object.assign(P.st, { hold: null, busy: false, look: null, sit: 0 }); P.closeUp = false; G.busy = 0;
    if (s.part === 'ride') return ride(); if (s.part === 'two') return G.two(); if (s.part === 'mask') return G.mask(true); hers(); G.bike.park(13.0, 6.0, 2.7, -.16); G.things = B; st.step = 'house'; if (s.got) { got(); } P.pos.x = s.x ?? 9.7; P.pos.y = s.y ?? 8.0; P.yaw = P.cy = s.cy ?? 3.9; P.cp = -.02; P.noclip = false; G.cine = null; P.camera(.1, true); G.fade = 1; P.locked = false; I.free = true;
  };
  const hers = () => { G.tbike.root.visible = true; if (G.tbike.beam) G.tbike.beam.visible = false; G.tbike.lie(1.86, 7.87, 2.55); };        // where she dropped it
  async function ride() {
    hers(); const { rider, on, off, go, at, lampOff } = G.wheels, r = rider('J', G.bike, { s: -132, l: -1.5, aim: -1.5, v: 3.6, want: 3.6, top: 6.3 }); on(r); go(1, r); st.step = 'ride'; J.mood = 'smile'; cutTo('ride1'); film(true); S.music(.30, true); G.fade = 1; await over(4.6); film(false); cutTo('ride2'); r.cy = P.yaw; P.locked = false; I.free = true; help();
    const think = async (tx, m) => { J.mood = m; const d = say('', tx); await over(d ? Math.max(2.4, d + .7) : 4); ui.hush(); };
    await at(-111); await think('I could ride this with my eyes closed. I have. Once.', 'smile'); await blind(r); await at(-60); await think('At night the whole street looks like somebody forgot to turn it off.', 'wistful'); await at(-7); P.locked = true; r.want = 3.6; r.aim = -1.5; await at(1.2); G.fade = 0; S.music(.15, false); await over(1.1); off(); lampOff(G.bike); J.root.rotation.set(0, 0, 0); G.bike.park(13.0, 6.0, 2.7, -.16); S.stand();
    P.pos.x = 9.7; P.pos.y = 8.0; P.v = 0; P.y = ground(9.7, -8); P.yaw = 3.75; P.cy = 3.9; P.cp = -.02; P.st.look = V(WX, 15, 4.2); cutTo('arrive'); film(true); await over(.7); G.fade = 1; await over(1.6); await lines([['', "Light's on. She's awake.", 'smile']]); G.cine = null; film(false); P.camera(.1, true); P.st.look = null; P.st.busy = false; G.things = B; st.step = 'house'; P.locked = false; ui.note('Get her attention. Small stones, from the drive.');
  }
  // whoever wants to know why only once can hold the button. she rides on behind her lids, the lamps go by as something warm, and the street does not go quite where she thinks it does.
  // four seconds is a long time. one can steer against it, by feel; or there is the kerb
  const blind = r => new Promise(ok => {
    const verb = 'Close your eyes', ask = G.ask = { verb, k: 0, act: () => { } }; let c = 0, shut = 0, was = false, over_ = 0, t = 0;
    const h = dt => {
      t += dt; const here = st.step === 'ride' && G.R.J === r && !P.locked, on = I.press && here && !over_; c = damp(c, on ? 1 : 0, on ? 7 : 13, dt); shut = on ? shut + dt : 0;
      if (on !== was) { was = on; S.music(on ? .07 : .30, true); if (!over_) J.mood = on ? 'soft' : 'smile'; }
      r.blind = on ? -(.25 + .42 * shut) * ss(0, .5, shut) : 0; r.edge = on || over_ && over_ < 1 ? 3.25 : 2.75; if (G.ask === ask) ask.k = cl(shut / 4);
      if (on && Math.abs(r.l) > 3.17) { over_ = .01; r.hv = .95; r.wb = .12; r.v *= .72; r.stand = .4; J.mood = 'shock'; S.hitN(95, 1.2, .5, .16); S.hitN(1500, 2, .16, .09, 'bandpass', .03); S.hitN(2600, 4, .10, .12, 'bandpass', .15); S.hitN(80, 1.2, .34, .15, 'lowpass', .17); over(.16).then(() => { r.hv = .7; }); S.also('Josie', '(gasps)', .8); over(.85).then(() => { J.mood = 'laugh'; S.also('Josie', '(giggles)', .6); }); }
      else if (shut > 4) { over_ = .01; J.mood = 'proud'; over(.4).then(() => S.also('Josie', '(giggles)', .55)); }
      if (over_) { over_ += dt; if (G.ask === ask) G.ask = null; } if (c > .002) { let l = 0; for (const x of [-138, -114, -90, -66, -42, -19]) l = Math.max(l, Math.exp(-(((r.s - x) / 5) ** 2))); G.fade = G.post.u.fade.value = 1 - c * (.985 - .075 * l); } else if (G.fade !== 0) G.fade = 1;
      if (!here || over_ && c < .003 && over_ > 1.2 || t > 5 && !on) { G.tasks.delete(h); r.blind = 0; r.edge = 2.75; if (G.ask === ask) G.ask = null; if (here && J.mood !== 'laugh') J.mood = 'smile'; ok(); }
    }; G.tasks.add(h);
  });
  const help = () => { $('help').textContent = I.mode === 'touch' ? 'left thumb: up to pedal, sideways to steer' : I.mode === 'pad' ? 'left stick: forward to pedal, sideways to steer' : 'W to pedal · A D to steer'; $('help').className = 'on'; let n = 0, t = 0; const h = dt => { t += dt; if (I.move.mag > 0 && I.move.y > .2) n += dt; if (n > 1.6 || t > 16) { $('help').className = ''; G.tasks.delete(h); } }; G.tasks.add(h); };        // it stays until she has done it
  // ------------------------------------------------ stones
  const got = () => { st.got = true; delete B.stones; ui.untag('stones'); B.win = win; };
  async function gather() {
    // near enough to it, and looking at it
    P.locked = true; G.busy++; const dx = P.pos.x - 11.75, dy = P.pos.y - 9, d = Math.hypot(dx, dy); if (d > .72) await new Promise(ok => P.auto = { x: 11.75 + dx / d * .5, y: 9 + dy / d * .5, t: 3, done: ok }); if (d > .3) P.face(11.75, 9.0); P.st.look = V(11.75, 9, .1); await over(.45); P.st.busy = true; J.mood = 'curious';
    const said = over(2.95).then(() => lines([['', 'Small ones. I learned that the hard way.', 'smile']])), dig = [1.1, 1.64]; await G.play(J, 'josie_gather', [P.pos.x, P.pos.y, undefined, P.yaw], { look: 0, free: true }, (t, K, dt) => { if (dig.length && t > dig[0]) { dig.shift(); for (let i = 0; i < 4; i++) S.hitN(3000 + i * 260, 6, .10, .03, 'bandpass', i * .05); } }); await said; P.st.busy = false; P.st.look = null; got(); ui.note(''); G.busy--; P.locked = false;
  }
  // ---- and up it goes. she takes one out of her other hand and waits for you. hold: she reaches back, and a ring climbs the house to where it would hit; her arm tires, and it sinks again. let go. (a tap will do as well: then the next one lets go.) walking away is allowed, too
  const LET = 2.16, STONE = [new THREE.Vector3(.022, -.098, .018), new THREE.Quaternion()], HAND = [3.51, 10.07, 1.36], A = G.aim = { k: 0, phase: '', on: '', s: 0, see: null, v: new THREE.Vector3(), at: new THREE.Vector3() };
  // thrown like this, where does it come down? in the gutter, on the porch roof, on the boards under her window, on the glass, or on the boards above it
  const path = k => { const c = Math.SQRT1_2 * (7.0 + 6.6 * k); for (let t = .15; ; t += .006) { const y = HAND[1] + c * t, h = HAND[2] + c * t - 4.905 * t * t, x = mix(HAND[0], WX + .06, (y - HAND[1]) / (14.95 - HAND[1])); if (y > 12.18 && y < 12.62 && h < roofZ(12.28) + .10) return { t, p: [x, 12.20, 2.77], on: 'gutter' }; if (y > 12.28 && h < roofZ(y) + .02) return { t, p: [x, y, h], on: 'roof' }; if (y >= 14.95) return { t, p: [x, 14.95, h], on: h < 3.74 ? 'low' : h < 4.72 ? 'glass' : 'high' }; } };
  const bang = on => { if (on === 'gutter') S.gutter(); else if (on === 'glass') S.fx('pebble', .9, 0, .2); else if (on === 'roof') { S.fx('roof0', .34, .05, .1); S.hitN(1500, 2, .12, .03); } else { S.hitN(520, 2.2, .34, .07, 'bandpass', 0, .05, .5); S.hitN(1400, 2, .16, .03, 'bandpass', 0, .05, .5); } };
  // a stone in the air gets where it was going. and then it does what stones do: off the glass, down the shingles, over the edge into the grass
  function fly(from, to) {
    const p = ball.position, goal = V(...to.p), v = goal.clone().sub(from).divideScalar(to.t); v.y += 4.905 * to.t; G.letGo(ball); G.scene.add(ball); ball.visible = true; p.copy(from); A.see = p; S.cloth(.06); S.hitN(1500, 1, .10, .12); let t = 0, hit = false, rest = 0;
    return new Promise(ok => { const h = dt => {
      t += dt; if (!hit) { if (t < to.t) { p.copy(from).addScaledVector(v, t); p.y -= 4.905 * t * t; return; } hit = true; p.copy(goal); A.see = goal; bang(to.on); v.set(.25, to.on === 'gutter' ? 1.35 : to.on === 'roof' ? 1.5 : .5, to.on === 'gutter' ? 0 : to.on === 'roof' ? -.3 : to.on === 'high' ? 1.7 : 1.2); if (to.on === 'roof') v.z = .5; ok(to.on); return; }
      v.y -= 9.81 * dt; p.addScaledVector(v, dt); const y = -p.z, floor = to.on === 'gutter' ? 2.74 : y > 12.24 && y < 14.97 ? roofZ(y) + .018 : .03;
      if (p.y < floor) { const fell = -v.y; p.y = floor; if (floor < 1) { S.hitN(320, .8, .06, .06, 'lowpass'); ball.visible = false; G.tasks.delete(h); return; } if (fell > .35) S.hitN(to.on === 'gutter' ? 2600 : 1300 + 300 * Math.random(), to.on === 'gutter' ? 9 : 2, Math.min(.12, .05 * fell), .03, 'bandpass', 0, .05, .4); v.y = fell > .35 ? fell * .36 : 0; v.x *= .8; if (to.on === 'gutter') { v.z = 0; if (!v.y && (rest += dt) > .05) G.tasks.delete(h); } else v.z = Math.min(1.9, v.z * .9 + .9 * dt + .05); }
    }; G.tasks.add(h); });
  }
  // what there is to throw with: how hard, or null if she thinks better of it
  const reach = () => new Promise(ok => {
    const o = { look: .8, free: true }, hand = new THREE.Vector3(); let t0 = 0, tap = false, down = 0, was = true, off = 0, gone = false, v = 1; A.phase = 'take';
    // where in the throw she is, held there by hand: it has a speed of its own, so an arm sets off and stops and does not jump
    const drive = (K, to, w, dt) => { v += (w * w * (to - K.t) - 2 * w * v) * dt; K.t += v * dt; }; A.k = 0; A.see = null; P.st.busy = true; S.cloth(.05);
    const end = k => { A.phase = ''; G.ask = null; if (k == null) { ui.mark(null); ok(null); } };
    G.play(J, 'josie_throw', [P.pos.x, P.pos.y, undefined, P.yaw], o, (t, K, dt = 0) => {
      if (t > .7 && !gone) G.carry(ball, J, 'handR', ...STONE, dt);
      if (A.phase === 'out') { const to = mix(2.4, 1, ss(1.72, 2.02, K.t)); v += cl(to - v, -14 * dt, 26 * dt); o.sp = Math.max(v, 1e-6); if (!gone && K.t >= LET) { gone = true; ball.getWorldPosition(hand); ok(fly(hand, path(A.k))); } return; }
      const on = I.press; if (A.phase === 'take') { if (t > .92) { A.phase = 'ready'; o.sp = 1e-6; } was = on; return; }
      if (A.phase === 'ready') { t0 += dt; drive(K, 1.02 + .05 * Math.sin(t0 * 1.7), 7, dt); G.ask = { verb: 'Hold to throw', k: 0, act: () => { } }; if (on && !was) { A.phase = 'hold'; down = 0; tap = false; A.k = 0; A.up = 1; S.cloth(.05); } was = on; off = I.move.mag > .6 ? off + dt : 0; if (off > .28) { K.t = 1; o.to = 0; G.free(J); G.letGo(ball); P.st.busy = false; end(null); } return; }
      down += dt; if (A.up > 0) { A.k += .60 * dt; if (A.k >= 1) { A.k = 1; A.up = -1; } } else { A.k -= .50 * dt; if (A.k <= .05) { A.k = .05; A.up = 1; } }
      const a = path(A.k); A.on = a.on; ui.mark(V(...a.p), cam, a.on === 'glass'); drive(K, mix(1.46, 1.95, Math.sqrt(A.k)), 9, dt); G.ask = { verb: tap ? 'Now' : 'Let go', k: A.k, act: () => { } };
      const go = tap ? on && !was : !on; if (!tap && !on && down < .22) { tap = true; was = on; return; } was = on; if (go) { A.phase = 'out'; G.ask = null; over(.25).then(() => ui.mark(null)); }
    }).then(() => { P.st.busy = false; });
  });
  // her mother. the light goes on, and somebody stands there and listens
  async function awake(short) { const W = G.W, c = W.node.momlamp; S.hitN(1900, 8, .12, .02); c.visible = glow.visible = true; glow.material.opacity = .14; shade.visible = true; const from = short ? 9.35 : 9.45, to = short ? 8.75 : 8.35; shade.position.x = from; over(short ? .7 : 1.1, u => { shade.position.x = mix(from, to, ss(0, 1, u)); shade.position.y = 1.72 + .012 * Math.sin(u * 9); }); }
  async function asleep() { const x = shade.position.x; await over(.8, u => { shade.position.x = mix(x, 9.5, ss(0, 1, u)); }); S.hitN(1900, 8, .10, .02); shade.visible = G.W.node.momlamp.visible = glow.visible = false; }
  async function missed(on) {
    await over(.35); J.mood = 'wince'; film(true); cutTo('joc'); A.see = null; await over(.3); await lines([on === 'gutter' ? ['', '…Gutter.', 'wince'] : on === 'high' ? ['', '…Softer. It\'s glass.', 'wince'] : ['', 'Too low.', 'deadpan']], { keep: 1 });
    if (!st.mom) { st.mom = true; P.st.look = MOMS; await over(.25); awake(); J.mood = 'shock'; await over(.45); J.mood = 'scared'; cutTo('mom'); await over(1.1); await lines([['', "Don't move. Don't even blink.", 'wary']], { keep: 1 }); await over(1.1); await asleep(); await over(.5); cutTo('joc'); J.mood = 'wary'; await over(.3); const said = lines([['', 'Okay. Okay.', 'smile']]); await over(1.7); film(false); P.st.look = UPTHERE; cutTo('aim'); await said; } else await over(.25);
    ui.hush(); film(false); P.st.look = UPTHERE; cutTo('aim'); await over(.25);
  }
  async function toss() {
    P.locked = true; G.busy++; ui.note(''); await new Promise(ok => P.auto = { x: SPOT[0], y: SPOT[1], t: 5, done: ok }); P.want = Math.PI; P.st.look = UPTHERE; await over(.35); J.mood = 'curious'; A.s = 0; A.see = null; cutTo('aim'); await over(.2); P.want = null;
    for (let n = 1; ; n++) { const on = await reach(); if (on == null) { P.st.look = null; G.cine = null; P.cy = Math.PI + .1; P.cp = -.08; P.camera(.1, true); P.locked = false; G.busy--; return; } if (on === 'glass') break; await missed(on); if (n > 2) break; /* and by now she has heard it anyway */ }
    await over(.9); A.see = null; film(true); delete B.win; ui.untag('win'); G.busy--; window_();
  }
  // ------------------------------------------------ Tess
  // one hand of hers always holds on to something: the sill, the shingles. the other one does the talking
  // her right hand, while the other one holds on to something. to: where it goes, and there it stays until it goes back
  const goes = (X, o, T = .5) => { const r = X.st.reach = { n: 'R', w: 0, u: 0, len: 1.28, ...o }; return over(T, u => { r.w = ss(0, 1, u); }).then(() => r); }, back = (X, T = .6) => { const r = X.st.reach, w = r?.w || 0; return r ? over(T, u => { r.w = w * (1 - ss(0, 1, u)); }).then(() => { if (X.st.reach === r) X.st.reach = null; }) : over(.01); };
  async function window_() {
    const T = G.T, W = G.W, R = T.root, AT = [WX, 15, 0], see = (a, b) => G.on.see(a, b), pass = (t, dt, s, f) => { if (t >= s && t - dt < s) f(); }, at = (x, y, h, yaw = 0) => { R.position.set(x, h, -y); R.rotation.set(0, yaw, 0); };
    st.step = 'tess'; ui.note(''); P.locked = true; G.busy++; if (Math.hypot(P.pos.x - 3.36, P.pos.y - 9.95) > .12) P.auto = { x: 3.36, y: 9.95, t: 3, done: () => P.face(WX, 15) }; R.visible = true; T.gy = 2.95; T.mood = 'wary'; T.full = T.st.reach = null;
    G.cut = null; at(4.75, 15.72, 2.95, -Math.PI / 2); T.st.look = V(...SPOT, 1.5); P.st.look = UPTHERE; cutTo('win'); await over(.35); { let x0 = 4.75; await over(1.45, (u, dt) => { const x = mix(4.75, WX, ss(0, 1, u)); T.st.speed = Math.max(0, x0 - x) / Math.max(dt, .001); x0 = x; at(x, 15.72, 2.95, -Math.PI / 2); }); } T.st.speed = 0; await over(.7, u => { u = ss(0, 1, u); at(WX, mix(15.72, 15.5, u), 2.95, mix(-Math.PI / 2, 0, u)); }); await over(.25);
    // it opens, and not quietly
    cutTo('joc'); J.mood = 'curious'; await over(.3); S.fx('window', 1.25); await over(.22); J.mood = 'wince'; T.st.busy = true; W.node.sash.position.y = BIRCH.sash; T.full = 'L'; G.stay(T, 'tess_sill2', AT, { ease: 0, from: 3.2, look: .85, home: true, desk: 3.58 }); await over(.35); P.st.look = MOMS; J.mood = 'worried'; await over(.75); J.mood = 'smile'; see('J', 'T'); see('T', 'J'); await over(.6); G.busy--;
    G.cut = who => cutTo(who === 'Tess' ? 'sill' : 'joc'); await lines([['Tess', 'Was that a rock?', 'wary'], ['Josie', 'It was a pebble.', 'smile']], { keep: 1 });
    // she still has the evidence. a knuckle against it, twice, and then that hand asks the rest of the question
    G.cut = null; cutTo('sillw'); (async () => { await over(.12); const z = -15.135, at = V(3.39, 15.135, 4.46), r = await goes(T, { at, f: [-.05, 1, .02], p: [.1, 0, 1], len: .95, grip: 1.8, pole: [-.9, -.5, .2], to: { at: V(3.36, 14.70, 3.90), f: [-.10, .05, 1], p: [.35, .9, .15] } }, .5); const tap = (t, s) => Math.max(0, 1 - Math.abs(t - s) / .075); await over(.44, (u, dt) => { const t = u * .44; at.z = z - .03 + .03 * Math.max(tap(t, .10), tap(t, .29)); for (const s of [.10, .29]) pass(t, dt, s, () => { S.hitN(950, 6, .16, .05, 'bandpass', 0, .05, .35); S.hitN(2700, 11, .09, .07, 'bandpass', 0, .05, .5); }); }); await over(.42, u => { r.u = ss(0, 1, u); r.grip = mix(1.8, .3, r.u); }); await over(.75); await back(T, .7); })();
    await lines([['Tess', 'You cracked my window in March with a pebble.', 'smirk']], { keep: 1 }); cutTo('joc'); const k = await ui.choose(['Are you coming or not?', 'That was a rock. This is a pebble.']); st.tease = k; G.cut = who => cutTo(who === 'Tess' ? 'sill' : 'joc');
    await lines(k === 0 ? [['Josie', 'Are you coming or not?', 'smile'], ['Tess', 'Shh. My mom just fell asleep. Hold on.', 'soft']] : [['Josie', 'That was a rock. This is a pebble.', 'smirk'], ['Tess', "You're so dumb. Hold on.", 'smile']], { keep: 1 }); G.busy++;
    // she is gone. things can be heard in there
    T.st.look = T.st.take = T.st.reach = T.full = null; R.visible = false; G.cut = null; cutTo('joc'); P.st.look = UPTHERE; await over(.84); cutTo('over'); await over(.12); const said = lines([['', "There's a front door. She has never once used it.", 'smirk']], { keep: 1 }); await over(1.24);
    // and out she comes. it stays down here, behind Josie: the front door is right there in the picture, and Tess comes up above it
    R.visible = true; T.mood = 'focus'; T.st.look = V(WX + .15, 12.4, 2.9); { const o = { ease: 0, look: .3, sp: .84, to: 1.39 }, H = [[.10, 'cloth', .26], [.48, 'roof0', .13], [.68, 'cloth', .20], [.95, 'roof1', .25], [1.34, 'roof2', .18]]; await G.play(T, 'tess_climb', AT, o, t => { while (H.length && t > H[0][0]) { const h = H.shift(); S.fx(h[1], h[2], .1, .05); } o.sp = mix(.84, .34, ss(1.12, 1.39, t)); if (t > 1.05) T.st.look = MOMS; }); }
    await over(.05); ui.until = 0; T.st.take = null; R.visible = false; cutTo('joc'); S.fx('bump', 1.3, 0, .1); J.mood = 'shock'; J.act.blink(1); await said; await over(.3);
    // that was louder than any pebble. nobody moves, up there or down here
    P.st.look = MOMS; st.mom = true; awake(true); J.mood = 'scared'; await over(.35); cutTo('mom'); await over(1.7); await asleep(); await over(.55); J.mood = 'wary';
    // and there she sits, where she has slipped to. down to the edge she goes the safe way
    R.visible = true; T.gy = 0; T.mood = 'shock'; T.st.look = MOMS; see('J', 'T'); const o = { home: true, ease: 0, look: .9, sp: .03 }, slide = G.play(T, 'tess_come', AT, o, (t, K, dt = 0) => { K.look = mix(.9, .35, ss(.1, .4, t)) + .5 * ss(3.6, 4.3, t); for (const [s, n, g] of [[.34, 'roof0', .16], [.50, 'roof0', .12], [.66, 'cloth', .24], [.74, 'roof1', .15], [1.12, 'roof0', .14], [1.44, 'cloth', .24], [1.52, 'roof1', .15], [2.95, 'cloth', .22], [3.20, 'roof1', .2], [3.55, 'cloth', .16]]) pass(t, dt, s, () => S.fx(n, g, .1, .05)); pass(t, dt, .2, () => { T.st.look = V(WX, 12.3, 2.6); }); pass(t, dt, 3.4, () => see('T', 'J')); });
    P.auto = { x: 3.35, y: 10.25, t: 2, done: () => { P.want = Math.PI; } }; cutTo('over2'); await over(.75); see('T', 'J'); await over(.25); await lines([['Tess', "I'm okay! I'm okay.", 'wince']], { keep: 1 }); J.mood = 'deadpan'; T.mood = 'focus'; await over(.25, u => { o.sp = mix(.03, 1, u); }); o.sp = 1; await slide; T.full = 'L'; G.stay(T, 'tess_edge', AT, { home: true, ease: .35, look: .9 }); T.mood = 'rest'; await over(.5); G.busy--;
    // it is farther down than it looks from a window. that is nobody's business
    G.cut = who => cutTo(who === 'Tess' ? 'edgeT' : 'jo2c'); T.st.look = V(3.5, 11.25, 0); cutTo('edgeT'); await over(.5); T.mood = 'worried'; T.moodK = .6; await over(.95); T.act.blink?.(1); T.moodK = 1; see('T', 'J'); T.mood = 'smirk'; await over(.55); goes(T, { at: V(3.14, 12.06, 3.16), f: [-.55, -.25, .8], p: [.1, .95, .3], grip: .25, pole: [-.3, -.9, -.3] }, .42); await over(.12); await lines([['Tess', 'Catch me.', 'smirk']], { keep: 1 }); await over(.3); await back(T, .55); cutTo('over2'); const c = await ui.choose(['No.', "Jump. I've got you."]); st.caught = c;
    if (c === 1) { G.cut = null; cutTo('catchJ'); P.auto = { x: 3.5, y: 10.85, t: 2, done: () => { P.want = null; G.stay(J, 'josie_catch', [P.pos.x, P.pos.y, undefined, Math.PI], { home: true, ease: .55, look: .9 }); } }; await over(.15); await lines([['Josie', "Jump. I've got you.", 'smile']], { keep: 1 }); await over(.35); } else await lines([['Josie', 'No.', 'smirk']], { keep: 1 });
    G.cut = who => cutTo(who === 'Tess' ? 'edgeT' : 'jo2c'); await lines(c === 0 ? [['Tess', 'Worst friend ever.', 'smile']] : [['Tess', "You're lying.", 'smirk']], { keep: 1 }); G.busy++; G.cut = null; T.mood = 'focus'; T.st.look = V(3.5, 11.25, 0); await over(.9);
    // and she lets go. Josie said she would catch her, and has a better idea. one picture, from the edge to the grass
    T.full = null; J.mood = 'wary'; see('J', 'T'); cutTo('drop'); { let sits = null; const til = new Promise(ok => { sits = ok; }); G.play(T, 'tess_drop', AT, { home: true, ease: .35, look: .15 }, (t, K, dt = 0) => {
      pass(t, dt, .62, () => { J.mood = 'scared'; S.fx('cloth', .3, 0, .03); }); pass(t, dt, .90, () => S.fx('roof1', .48, 0, .03)); K.look = .15 + .75 * ss(2.3, 3, t);
      pass(t, dt, .92, () => { J.mood = 'shock'; G.play(J, 'josie_duck', [P.pos.x, P.pos.y, undefined, Math.PI], { ease: c ? .10 : .24, out: .5, free: true }, (t, K, dt = 0) => { K.look = 1 - .9 * ss(.2, .45, t) + .9 * ss(1.15, 1.6, t); pass(t, dt, .30, () => { J.mood = 'wince'; J.act.blink(1); S.step(.5); }); pass(t, dt, .52, () => S.step(.5)); pass(t, dt, 1.25, () => { J.mood = 'worried'; }); pass(t, dt, 2.1, () => { J.mood = 'awkward'; }); }); });
      pass(t, dt, 1.61, () => { S.fx('fall', 1.2, 0, .03); T.mood = 'wince'; over(.06).then(() => S.speak('Tess', '(oof)')); }); pass(t, dt, 2.35, () => { T.st.look = V(3.5, 10.4, .3); }); pass(t, dt, 3.0, sits); }).then(() => { G.stay(T, 'tess_sat', AT, { home: true, ease: .4, look: .9 }); }); await til; }
    see('T', 'J'); await over(.35); G.busy--; G.cut = who => cutTo(who === 'Tess' ? 'sat' : 'upJ'); if (c === 1) await lines([['Tess', 'You moved!', 'wary'], ['Josie', 'You were falling on me.', 'smile']], { keep: 1 });
    // (she comes back, now that it is over)
    P.auto = { x: 3.55, y: 10.20, t: 3, done: () => { P.want = Math.PI; } }; await lines([['Tess', "Ow. …Okay. I'm fine.", 'wince']], { keep: 1 }); G.cut = null; G.busy++; cutTo('handup'); P.want = Math.PI; await over(.25); P.want = null;
    // a hand. and Tess is heavier than she looks, or Josie is not
    const door = lines([['Josie', "You could've used the door.", 'smirk']], { keep: 1 }); await over(.45); G.play(T, 'tess_pulled', [WX, 15, LAWN], { ease: .35, out: .6, look: .5, free: true }, (t, K, dt = 0) => { K.look = mix(.6, .9, ss(2, 2.6, t)); pass(t, dt, 1.45, () => S.also('Tess', '(lands)', .9)); pass(t, dt, 1.55, () => S.fx('cloth', .3, 0, .05)); }).then(() => { T.st.busy = false; });
    const lift = G.play(J, 'josie_pull', [3.55, 10.20, undefined, Math.PI], { ease: .35, out: .6, look: .5, free: true }, (t, K, dt = 0) => { K.look = .5; pass(t, dt, .98, () => S.cloth(.08)); pass(t, dt, 1.36, () => S.also('Josie', '(climbs)', .8)); }); await door; await over(.01); await new Promise(ok => { const h = () => { const K = P.st.take; if (!K || K.t > 2.75) { G.tasks.delete(h); ok(); } }; G.tasks.add(h); }); G.busy--;
    T.gy = LAWN; G.cut = who => cutTo(who === 'Tess' ? 'landT' : 'landJ'); await lines([['Tess', "The door's for people who aren't sneaking out.", 'smirk']], { keep: 1 }); await lift; G.cut = null;
    // (nobody goes on talking nose to nose: behind the cut they have taken half a step apart)
    cutTo('two2'); G.on.stand(T, 3.60, 11.14, .02); T.gy = LAWN; G.on.her(3.54, 10.14, Math.PI + .03); T.mood = 'soft'; see('T', 'J'); see('J', 'T'); await over(1.1);
    G.cut = who => cutTo(who === 'Tess' ? 'landT' : 'landJ'); await lines([['Tess', 'Did you bring it?', 'soft'], ['Josie', "It's right here.", 'curious'], ...(st.looked ? [['Josie', 'You want to see it?', 'excited']] : []), ['Tess', 'Not here. Come on, get your bike.', 'soft']], { keep: 1 }); G.cut = null; G.two();
  }
  Object.assign(G, { over, cutTo, film, still, windowed: window_ }); return G;
}
