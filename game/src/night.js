// The ride to Birch Lane, small stones at a window, and Tess coming down. Lines are ['who', 'what', mood]; '' is Josie thinking.
import * as THREE from 'three';
import { $ } from './ui.js';
import { ground } from './world.js';
import { BIRCH, keep } from './birch.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
import { wear, act } from './stunt.js'; import * as ES from './escape.js';
const HOLDOUT = s => new THREE.Quaternion().setFromEuler(new THREE.Euler(-1.9, s * -.35, s * -.9, 'YXZ'));
const WX = 3.6, SPOT = [3.3, 9.7], LAND = [3.5, 11.3], roofZ = y => 2.76 + (y - 12.28) / 2.72 * .52;
export function makeNight(G) {
  const { P, J, ui, I, S, cam, st } = G, { lines, say } = G, V = (x, y, h) => new THREE.Vector3(x, h, -y); let ball = null, glow = null;
  // something that goes on for T seconds of the game's own time. f gets 0..1
  const over = (T, f = () => { }) => new Promise(ok => { let t = 0; const h = dt => { t += dt; f(cl(t / T), dt); if (t >= T) { G.tasks.delete(h); ok(); } }; G.tasks.add(h); });
  const cutTo = n => { J.body.visible = true; J.focus = ['win', 'edgeT', 'roof', 'climb', 'sit'].includes(n) ? G.T.root.position : null; if (G.cine !== n) { G.cine = n; G.cineT = 0; } };
  const film = on => document.body.classList.toggle('film', on);
  // ---- where the camera stands: [from], [to], how wide, how wide on a phone held upright. x east, y north, height
  const still = (a, b, f, fp, drift = [0, 0, 0], T = 14) => (t, dt, port) => { const u = ss(0, 1, Math.min(1, t / T)); cam.position.set(a[0] + drift[0] * u, a[2] + drift[2] * u, -(a[1] + drift[1] * u)); cam.lookAt(b[0], b[2], -b[1]); return port ? fp : f; };
  Object.assign(G.views, {
    ride1: (t, dt, port) => { const r = G.r, u = cl(t / 4.5); cam.position.set(r.x + mix(4.6, 3.4, u), mix(.55, .95, u), -r.y + (port ? 1.0 : 1.9)); cam.lookAt(r.x + .3, 1.02, -r.y); return port ? 52 : 40; },
    ride2: (t, dt, port) => { const r = G.r; r.lx = (r.lx || 0) - I.look.x * .0026; r.ly = cl((r.ly || 0) + I.look.y * .002, -.25, .45); if (performance.now() / 1000 - I.lastLook > 1.2) { r.lx = damp(r.lx, 0, 1.6, dt); r.ly = damp(r.ly, 0, 1.6, dt); } r.cy = damp(r.cy ?? P.yaw, P.yaw, 3.2, dt); const a = r.cy + r.lx, d = (port ? 3.9 : 3.3) + r.v * .06, s = Math.sin(a), c = Math.cos(a), sh = port ? .10 : .45, x = r.x - c * sh, z = -r.y + s * sh; cam.position.set(x - s * d * Math.cos(r.ly), 1.72 + d * Math.sin(r.ly), z - c * d * Math.cos(r.ly)); cam.lookAt(x + s * 5, 1.22 - r.ly * 3, z + c * 5); return (port ? 62 : 48) + r.v * .5; },
    arrive: still([10.2, 8.4, 1.45], [4.3, 15, 3.75], 38, 56, [-.7, .3, .1]), toss: still([4.55, 7.5, 1.42], [3.2, 14.2, 3.25], 48, 66, [-.1, .3, 0]), mom: still([1.5, 8.5, 1.25], [7.0, 14.0, 1.55], 46, 64, [.2, .1, 0]),
    win: still([2.35, 11.7, 3.42], [WX - .02, 15.1, 3.98], 24, 34, [.12, .1, 0]), jo: still([4.15, 11.25, 2.05], [3.32, 9.7, 1.42], 34, 44, [-.08, -.05, 0]), roof: still([.7, 10.2, 1.75], [3.4, 13.4, 3.35], 46, 62, [.25, .1, 0]), edge: still([1.75, 9.15, 1.62], [3.5, 12.3, 2.32], 46, 62, [.12, .1, 0]), edgeT: still([2.7, 10.2, 2.05], [3.5, 12.4, 2.98], 32, 42, [.05, 0, 0]), jo2: still([4.35, 11.9, 2.3], [3.35, 10.25, 1.45], 34, 44),
    climb: (t, dt, port) => { const u = ss(0, 1, Math.min(1, t / 5)), k = port ? ss(.6, 3.2, t) : 0; cam.position.set(1.75 + .22 * u, 3.72 + .04 * u, -(12.7 + .06 * u)); cam.lookAt(3.66 - .10 * k, 3.58 + .17 * ss(1.0, 2.3, t), -(14.62 - .62 * k)); return port ? 58 : 40; }, sit: still([1.95, 10.55, 2.42], [3.55, 12.62, 3.0], 38, 52, [.2, .05, .05], 6),
    two: still([.75, 10.1, 1.22], [3.5, 10.85, 1.05], 36, 58, [.2, 0, 0]), landT: still([2.55, 9.5, 1.55], [3.62, 11.0, 1.32], 32, 42), landJ: still([4.75, 12.15, 1.6], [3.35, 10.25, 1.38], 32, 42)
  });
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
  G.where = () => st.step === 'ride' ? { at: 'birch', part: 'ride', looked: st.looked } : st.step === 'tess' ? { at: 'birch', part: 'house', got: true, looked: st.looked } : st.step === 'house' ? { at: 'birch', part: 'house', got: !!st.got, x: P.pos.x, y: P.pos.y, cy: P.cy, looked: st.looked } : null;
  // ------------------------------------------------ getting there
  G.toBirch = async s => {
    st.step = 'load'; G.fade = 0; P.locked = true; P.want = P.auto = null; J.root.visible = false; for (const k in G.things) ui.untag(k); G.things = {}; ui.note(''); ui.hush(); if (s.looked != null) st.looked = s.looked; if (s.part !== 'house') { $('card').innerHTML = 'Birch Lane<br><small>' + (s.part === 'ride' ? '12 minutes past ten' : 'half past ten') + '</small>'; $('card').className = 'on'; } await G.wait(.9); const t0 = performance.now(); await G.travel('birch'); await G.wait(Math.max(0, 2.2 - (performance.now() - t0) / 1000)); $('card').className = '';
    ball = new THREE.Mesh(new THREE.IcosahedronGeometry(.017, 0), new THREE.MeshBasicMaterial({ color: '#8d897c' })); ball.visible = false; G.scene.add(ball); glow = G.glow('#ffb45e'); glow.scale.set(5.5, 4.2, 1); glow.position.set(8.3, 1.9, -14.4); glow.visible = false; J.root.visible = true; J.mood = 'rest'; J.walkie.visible = false; Object.assign(P.st, { hold: null, busy: false, look: null, sit: 0 }); P.closeUp = false; G.busy = 0;
    if (s.part === 'ride') return ride(); if (s.part === 'two') return G.two(); if (s.part === 'mask') return G.mask(true); G.bike.park(13.0, 6.0, 2.7, -.16); G.things = B; st.step = 'house'; if (s.got) { got(); } P.pos.x = s.x ?? 9.7; P.pos.y = s.y ?? 8.0; P.yaw = P.cy = s.cy ?? 3.9; P.cp = -.02; P.noclip = false; G.cine = null; P.camera(.1, true); G.fade = 1; P.locked = false; I.free = true;
  };
  async function ride() {
    const r = G.r = { x: -132, y: -1.5, v: 3.6, vy: 0, yr: 0, roll: 0, crank: 0, pedal: 1, steer: 0, lean: 0, auto: true, stand: 0, tk: 0 }; st.step = 'ride'; P.st.ride = r; P.st.speed = 0; P.st.yawRate = 0; P.st.busy = true; J.mood = 'smile'; G.sim = rolling; cutTo('ride1'); film(true); S.music(.30, true); G.fade = 1; await over(4.6); film(false); r.auto = false; cutTo('ride2'); r.cy = P.yaw; P.locked = false; I.free = true; help();
    const at = x => new Promise(ok => { const h = () => { if (G.r.x > x) { G.tasks.delete(h); ok(); } }; G.tasks.add(h); }); const think = async (tx, m) => { $('help').className = ''; J.mood = m; const d = say('', tx); await over(d ? Math.max(2.4, d + .7) : 4); ui.hush(); };
    await at(-98); await think('I could ride this with my eyes closed. I have. Once.', 'smile'); await at(-52); await think('At night the whole street looks like somebody forgot to turn it off.', 'wistful'); await at(-7); r.auto = r.stop = true; P.locked = true; await at(1.2); G.fade = 0; S.music(.15, false); await over(1.1); G.sim = null; S.wheel = 0; P.st.ride = null; J.root.rotation.set(0, 0, 0); G.bike.park(13.0, 6.0, 2.7, -.16); S.stand();
    P.pos.x = 9.7; P.pos.y = 8.0; P.v = 0; P.y = ground(9.7, -8); P.yaw = 3.75; P.cy = 3.9; P.cp = -.02; P.st.look = V(WX, 15, 4.2); cutTo('arrive'); film(true); await over(.7); G.fade = 1; await over(1.6); await lines([['', "Light's on. She's awake.", 'smile']]); G.cine = null; film(false); P.camera(.1, true); P.st.look = null; P.st.busy = false; G.things = B; st.step = 'house'; P.locked = false; ui.note('Get her attention. Small stones, from the drive.');
  }
  const help = () => { $('help').textContent = I.mode === 'touch' ? 'left thumb: up to pedal, sideways to steer' : I.mode === 'pad' ? 'left stick: forward to pedal, sideways to steer' : 'W to pedal · A D to steer'; $('help').className = 'on'; setTimeout(() => $('help').className = '', 6500); };
  // the bicycle. x is how far along the lane, y how far across it
  function rolling(dt) {
    const r = G.r, m = r.auto ? { x: cl((r.y + 1.5) * .7, -1, 1), y: r.stop ? 0 : 1, mag: 1 } : I.move, push = m.mag > 0 && m.y > .2 && !r.stop, want = r.stop ? 3.6 : push ? 6.3 : m.y < -.3 && m.mag ? 1.8 : 3.6; r.v = damp(r.v, want, push ? .8 : .55, dt);
    let vy = -(m.mag ? m.x : 0) * (1.0 + r.v * .22); for (const [cx, cy] of BIRCH.CARS) { const dx = cx - r.x, s = -Math.sign(cy), g = (r.y - cy) * s; if (dx > -7 && dx < 13 && g < 2.5) vy = s * Math.max(vy * s, (2.5 - g) * 2.2 * ss(13, 7, dx)); } const e = 2.75; if (r.y > e - .5 && vy > 0) vy *= cl((e - r.y) / .5); if (r.y < -e + .5 && vy < 0) vy *= cl((r.y + e) / .5);
    r.vy = damp(r.vy, vy, 3.2, dt); r.y = cl(r.y + r.vy * dt, -e, e); r.x += r.v * dt; const wob = .010 * Math.sin(r.roll * .9) * (push ? 1 : .4), yaw = Math.PI / 2 + Math.atan2(r.vy, r.v) + wob; const yr = (yaw - (r.yaw ?? yaw)) / Math.max(dt, .001); r.yaw = yaw; r.yr = damp(r.yr, yr, 9, dt); r.steer = damp(r.steer, cl(r.yr * 1.02 / Math.max(r.v, 1.5) * 1.5, -.35, .35), 10, dt); r.lean = damp(r.lean, cl(-r.v * r.yr / 9.81 * .9, -.3, .3) + wob * 1.5, 7, dt);
    r.pedal = damp(r.pedal, push ? 1 : 0, 5, dt); r.stand = damp(r.stand, push && r.v < 4.6 && !r.auto ? .85 : 0, 2.6, dt); r.roll += r.v / .335 * dt; const c0 = r.crank; if (push) r.crank -= Math.max(r.v, 2) / .335 * .42 * r.pedal * dt; S.wheel = r.v; r.tk += r.v * dt; if (!push && r.tk > .27) { r.tk = 0; S.tick1(); } if (push && Math.floor(c0 / Math.PI) !== Math.floor(r.crank / Math.PI)) S.chain();
    P.yaw = yaw; P.pos.x = r.x; P.pos.y = r.y; P.y = ground(r.x, -r.y); P.v = 0; P.st.speed = 0; P.st.yawRate = 0; for (const o of [J.root, G.bike.root]) { o.position.set(r.x, P.y, -r.y); o.rotation.set(0, yaw, r.lean, 'YXZ'); } G.bike.pose(r.roll, r.crank, r.steer);
  }
  // ------------------------------------------------ stones
  const got = () => { st.got = true; delete B.stones; ui.untag('stones'); B.win = win; };
  async function gather() {
    P.locked = true; G.busy++; P.face(11.75, 9.0); P.st.look = V(11.75, 9, .1); await over(.5); P.st.busy = true; await over(.7, u => P.st.crouch = ss(0, 1, u)); for (let i = 0; i < 5; i++) S.hitN(3000 + i * 260, 6, .10, .03, 'bandpass', i * .07); await over(.5); await lines([['', 'Small ones. I learned that the hard way.', 'smile']]); await over(.7, u => P.st.crouch = 1 - ss(0, 1, u)); P.st.crouch = 0; P.st.busy = false; P.st.look = null; got(); ui.note(''); G.busy--; P.locked = false;
  }
  async function throwAt(target, hit) {
    let out = null; const from = new THREE.Vector3(), v = new THREE.Vector3(), g = -9.81, T = .62; P.st.busy = true; S.cloth(.05); const at = n => { const v = J.P['toe' + n], q = new THREE.Vector3(0, 0, 1).applyQuaternion(J.D['foot' + n]); return [v.x, -v.z, (n === 'L' ? 1 : -1) * Math.atan2(q.x, q.z)]; }, do_ = ES.toss(at('L'), at('R')); await over(do_.len, u => { const t = u * do_.len; P.st.stunt = act(do_, t, ss(0, .28, t) * (1 - ss(do_.len - .45, do_.len, t))); if (!out && t > ES.LET) { out = true; J.b.handR.getWorldPosition(from); v.copy(target).sub(from).divideScalar(T); v.y -= .5 * g * T; ball.visible = true; S.hitN(1500, 1, .10, .12); let t = 0, down = false; const h = d => { t += d; if (!down && t >= T) { down = true; t = 0; from.copy(target); v.set(.35, .5, 1.1); hit(); } ball.position.copy(from).addScaledVector(v, t); ball.position.y += .5 * g * t * t; if (down && ball.position.y < .02) { ball.visible = false; G.tasks.delete(h); } }; G.tasks.add(h); } }); P.st.stunt = null; P.st.busy = false;
  }
  async function toss() {
    P.locked = true; G.busy++; const n = st.toss = (st.toss || 0) + 1; await new Promise(ok => P.auto = { x: SPOT[0], y: SPOT[1], t: 5, done: ok }); P.face(WX, 15); P.st.look = V(WX, 15, 4.2); await over(.45); cutTo('toss'); film(true); J.mood = 'curious'; await over(.7);
    if (n === 1) {
      await throwAt(V(4.35, 12.2, 2.76), () => S.gutter()); J.mood = 'wince'; await over(.35); await lines([['', '…Gutter.', 'wince']], { keep: 1 }); await over(.5); S.hitN(1900, 8, .12, .02); G.W.node.momlamp.visible = glow.visible = true; glow.material.opacity = .30; P.st.look = V(8.3, 14.5, 1.7); cutTo('mom'); await over(.9); await lines([['', "Don't move. Don't even blink.", 'wary']], { keep: 1 }); await over(2.2); S.hitN(1900, 8, .10, .02); G.W.node.momlamp.visible = glow.visible = false; await over(.8); await lines([['', 'Okay. Okay.', 'smile']]); P.st.look = null; G.cine = null; film(false); P.yaw = Math.PI; P.cy = Math.PI + .1; P.cp = -.08; P.camera(.1, true); P.locked = false; G.busy--; return;
    }
    await throwAt(V(WX + .12, 14.96, 4.45), () => S.glass()); await over(.9); delete B.win; ui.untag('win'); G.busy--; window_();
  }
  // ------------------------------------------------ Tess
  async function window_() {
    const T = G.T, W = G.W, R = T.root; st.step = 'tess'; ui.note(''); P.locked = true; G.busy++; R.visible = true; T.gy = 2.95; T.mood = 'wary'; const at = (x, y, h, yaw = 0) => { R.position.set(x, h, -y); R.rotation.set(0, yaw, 0); };
    G.cut = null; at(4.75, 15.72, 2.95, -Math.PI / 2); T.st.look = V(...SPOT, 1.5); cutTo('win'); await over(.35); { let x0 = 4.75; await over(1.45, (u, dt) => { const x = mix(4.75, WX, ss(0, 1, u)); T.st.speed = Math.max(0, x0 - x) / Math.max(dt, .001); x0 = x; at(x, 15.72, 2.95, -Math.PI / 2); }); } T.st.speed = 0; await over(.7, u => { u = ss(0, 1, u); at(WX, mix(15.72, 15.5, u), 2.95, mix(-Math.PI / 2, 0, u)); }); await over(.35);
    // she wears one of the things she can do, from t0 to t1
    const play = (s, t0, t1, f = () => { }, sp = 1) => over((t1 - t0) / sp, u => { const t = mix(t0, t1, u), o = wear(T, s, t, WX); f(t, o); }), rest = (s, f) => { const t = s.len; let q = 0; const h = dt => { q += dt; const o = wear(T, s, t, WX), e = ss(0, 1.5, q), a = Math.sin(q * .83) * .6 + Math.sin(q * 1.31 + 1) * .4, b = Math.sin(q * .61 + 2); o.hip.x += .009 * a * e; o.hip.y += .003 * b * e; o.hr.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(.014 * b * e, .030 * a * e, .012 * a * e))); o.sp.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(.010 * a * e, -.022 * a * e, 0))); f?.(o, q); }; G.tasks.add(h); h(0); return () => G.tasks.delete(h); };
    T.st.busy = true; T.st.look = V(...SPOT, 1.5); await over(.34, u => { wear(T, ES.lean, 0, WX, ss(0, 1, u)); }); S.sash(); await play(ES.lean, 0, ES.lean.len, t => { W.node.sash.position.y = .64 * ss(.12, .72, t); }); let hold = rest(ES.lean); await over(.25); G.busy--;
    G.cut = who => cutTo(who === 'Tess' ? 'win' : 'jo'); await lines([['Tess', 'Was that a rock?', 'wary'], ['Josie', 'It was a pebble.', 'smile'], ['Tess', 'You cracked my window in March with a pebble.', 'smirk']], { keep: 1 }); cutTo('jo'); const k = await ui.choose(['Are you coming or not?', 'That was a rock. This is a pebble.']); st.tease = k;
    await lines(k === 0 ? [['Josie', 'Are you coming or not?', 'smile'], ['Tess', 'Shh. My mom just fell asleep. Hold on.', 'soft']] : [['Josie', 'That was a rock. This is a pebble.', 'smirk'], ['Tess', "You're so dumb. Hold on.", 'smile']], { keep: 1 }); G.busy++;
    hold(); await play(ES.back, 0, ES.back.len); T.st.stunt = null; R.visible = false; cutTo('jo'); P.st.look = V(WX, 14.5, 3.7); S.cloth(.10); await over(.8); S.hitN(240, 3, .3, .08, 'bandpass', 0, 0, .4); G.cut = null; await lines([['', "There's a front door. She has never once used it.", 'smirk']], { keep: 1 }); S.cloth(.12);
    // out over the porch roof
    T.st.look = V(WX, 13.4, 3.0); R.visible = true; T.mood = 'focus'; T.st.busy = true; T.st.crouch = 0; wear(T, ES.out, 0, WX); cutTo('climb'); S.cloth(.10); const TAP = [.94, 1.94, 2.48, 3.95, 4.35, 4.82, 5.20, 5.55, 5.98, 6.12]; let ti = 0;
    await play(ES.out, 0, ES.out.len, (t, o) => { while (TAP[ti] < t) { ti++; S.roof(); } if (t > 3.2) cutTo(t < 5.45 ? 'roof' : 'sit'); T.gy = roofZ(o.h[1]); T.st.look = t < 2.0 ? V(WX, 13.5, 3.05) : t < 2.92 ? V(5.6, 14.3, 3.8) : t < 5.7 ? V(WX, 12.2, 2.5) : t < 7.35 ? V(WX, 11.2, 0) : V(3.35, 10.25, 1.5); if (t > 2.1 && t < 2.2) T.mood = 'wary'; if (t > 4.7 && !P.auto && P.pos.y < 10.1) P.auto = { x: 3.35, y: 10.25, t: 2, done: null }; }); T.gy = -9;
    let dk = 0; hold = rest(ES.out, (o, q) => { dk = q; ES.dangle(o, q, ss(0, 1.2, q)); }); P.face(WX, 15); P.st.look = V(WX, 12.4, 3.35); await over(.3); G.busy--;
    G.cut = who => cutTo(who === 'Tess' ? 'edgeT' : 'jo2'); await lines([['Tess', 'Catch me.', 'smirk']], { keep: 1 }); await over(.3); cutTo('edge'); const c = await ui.choose(['No.', "Jump. I've got you."]); st.caught = c; await lines(c === 0 ? [['Josie', 'No.', 'smirk'], ['Tess', 'Worst friend ever.', 'smile']] : [['Josie', "Jump. I've got you.", 'smile'], ['Tess', "You're lying.", 'smirk']], { keep: 1 }); G.busy++; G.cut = null; cutTo('edge'); await over(.45);
    // and down
    hold(); T.mood = 'focus'; T.st.look = V(3.5, 11.0, 0); let hit = false, up = false, gone = false; if (c === 1) { P.st.hands = { L: { p: [.22, .02, .40], q: HOLDOUT(1), of: 'chest', k: 7 }, R: { p: [-.22, .02, .40], q: HOLDOUT(-1), of: 'chest', k: 7 } }; J.mood = 'excited'; }
    await play(ES.jump, 0, ES.jump.len, (t, o) => {
      ES.dangle(o, dk + t, 1 - ss(0, .42, t)); T.gy = 0; if (t > .62 && !gone) { gone = true; S.cloth(.14); T.mood = 'surprised'; T.st.look = null; J.mood = 'surprised'; { const k = c === 1 ? 1 : .5, x0 = P.pos.x, y0 = P.pos.y; over(.62, u => { const e = ss(.05, .95, u); P.pos.x = mix(x0, x0 - .14 * k, e); P.pos.y = mix(y0, y0 - .42 * k, e); P.st.stepR = .07 * Math.sin(Math.PI * cl(u * 2)); P.st.stepL = .07 * Math.sin(Math.PI * cl(u * 2 - 1)); }).then(() => { P.st.stepL = P.st.stepR = 0; }); } }
      P.st.look = V(o.hip.x + R.position.x, -R.position.z, R.position.y + 1.3);
      if (t > ES.LANDS && !hit) { hit = true; S.thud(); J.mood = 'wince'; T.mood = 'wince'; cutTo('two'); P.st.hands = null; }
      if (t > ES.LANDS + .85 && !up) { up = true; T.st.look = V(3.35, 10.25, 1.45); T.mood = 'awkward'; P.auto = { x: 3.35, y: 10.25, t: 2, done: () => P.face(3.5, 11.3) }; }
    }); T.st.stunt = null; T.gy = 0; T.st.edge = false; T.st.crouch = 0; R.position.set(LAND[0], 0, -LAND[1]); P.st.look = V(WX, LAND[1], 1.5); T.st.busy = false; keep([WX, LAND[1], .24]); G.busy--;
    if (c === 1) { G.cut = null; await lines([['Tess', 'You moved!', 'wary'], ['Josie', 'You were falling on me.', 'smile']], { keep: 1 }); } G.cut = who => cutTo(who === 'Tess' ? 'landT' : 'landJ');
    await lines([['Tess', "Ow. …Okay. I'm fine.", 'wince'], ['Josie', "You could've used the door.", 'smirk'], ['Tess', "The door's for people who aren't sneaking out.", 'smirk']], { keep: 1 }); G.cut = null; cutTo('two'); T.mood = 'soft'; await over(1.1); G.cut = who => cutTo(who === 'Tess' ? 'landT' : 'landJ'); await lines([['Tess', 'Did you bring it?', 'soft'], ['Josie', "It's right here.", 'curious'], ['Tess', 'Not here. Come on, get your bike.', 'soft']], { keep: 1 }); G.cut = null; G.two();
  }
  Object.assign(G, { over, cutTo, film, still }); return G;
}
