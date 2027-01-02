// The quiet way out of the yard: a bicycle that ticks, a father behind an open glass door, a ball game on TV, and a gate that squeaks.
// Nothing here fails. Whoever is too loud gets talked to by Dad, and that is its own way out.
import * as THREE from 'three';
import { gate, OPEN } from './player.js'; import { ground } from './world.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), rnd = (a, b) => a + Math.random() * (b - a);
const V = (...a) => new THREE.Vector3(...a);
const DOOR = [-.1, .3], GX = -9.35, GY = -2.6, LINE = -8.93, OUT = [-9.45, -5.45, -.50];        // where the noise gets in; the hinge of the gate; the line the bicycle takes through it, and where it stops outside: past the gate, pointing past the wagon
export const LEAN = [.75, 3.50, Math.PI / 2, .18];        // where she left her bicycle: on the porch rail, right outside his door
export function makeQuiet(G) {
  const { P, J, ui, I, S, scene } = G, st = G.st, w = G.wheel, T = G.things, over = G.over, wait = G.wait, yard = () => G.W.level.name === 'yard';
  // ---- the game on TV. every now and then the crowd goes wild, and then nobody in that room hears anything else
  const C = { next: 7, on: 0, k: 0, n: 0 }; G.crowd = 0; const roar = (T = rnd(4.0, 5.0)) => { C.on = T; C.lead = 1.1; C.next = T + 1.1 + rnd(8.5, 13); C.n++; S.roar(T, 1.1); };        // first the organ, then the crowd
  // ---- what he hears
  const N = { on: false, k: 0, up: 0, calm: 0, still: 0, t: 0, n: 0 }; G.ears = N; const near = () => ss(9.2, 2.4, Math.hypot(P.pos.x - DOOR[0], P.pos.y - DOOR[1])), noise = (k, v = 0) => { if (N.on && N.up < 3) N.k += k * near() * (1 - .95 * ss(.1, .6, G.crowd)) * (N.up ? 1.25 : 1); };
  const tv = k => { S.tvk = k; G.dadTurn = k < 1 ? 1 : 0; };
  async function relax() { N.up = 0; N.k = Math.min(N.k, .2); N.calm = 0; tv(1); J.mood = 'rest'; }
  async function calls() {
    N.up = 2; N.n++; N.still = 0; N.t = 0; J.mood = 'scared'; S.hushed = true; const d = say('Dad', 'Josie? That you?'); await wait(Math.max(1.7, d + .3)); if (N.up !== 2) return; ui.hush();
    // somebody who stands still now is not there
    await new Promise(ok => { const h = dt => { if (N.up !== 2 || N.still > 2.3) { G.tasks.delete(h); ok(); } }; G.tasks.add(h); }); S.hushed = false; if (N.up !== 2) return; const e = say('Dad', '…Huh.'); await wait(Math.max(1.3, e + .2)); ui.hush(); if (N.up === 2) { relax(); N.k = .25; }
  }
  const say = (...a) => G.say(...a);
  G.tasks.add(dt => {
    if (!yard()) return; C.next -= dt; if (C.next < 0 && !C.hold && N.up < 2) roar(); if (C.lead > 0) C.lead -= dt; else C.on -= dt; const loud = C.on > 0 && !(C.lead > 0); C.k = damp(C.k, loud ? 1 : 0, loud ? 4.5 : 1.5, dt); G.crowd = C.k; S.crowd = C.k; if (!N.on) return;
    N.k = Math.max(0, N.k - (N.up ? .12 : .17) * dt); if (N.up === 0 && N.k > .55) { N.up = 1; N.calm = N.t = 0; N.k = Math.min(N.k, .75); J.mood = 'wary'; tv(.25); ui.cap?.('the TV goes quiet'); } else if (N.up === 1) { N.t += dt; N.calm = N.k < .32 ? N.calm + dt : 0; if (N.calm > 1.6) relax(); else if (N.k > 1 && N.t > 1.3) { if (N.n) { N.up = 3; caught(); } else calls(); } }
    else if (N.up === 2) { N.t += dt; if (Math.abs(w.v) > .12) { N.still = 0; if (N.t > 1.5) { N.moved = (N.moved || 0) + dt; if (N.moved > .30) { N.up = 3; caught(); } } } else { N.moved = 0; N.still += dt; } }
  });
  w.heard = v => noise(.030 + .100 * (v / .86) ** 2); w.knock = v => { S.hitN(420, 3, .20, .10); S.hitN(2300, 9, .10, .16, 'bandpass', .03); S.hitN(3100, 9, .05, .2, 'bandpass', .09); noise(.30); }; w.bump = (h, v) => { S.hitN(300, 2, .16, .09); S.hitN(2700, 8, .08, .14, 'bandpass', .04); noise(.22); };
  // ---- the bicycle by itself, standing there
  const here = (x, y, yaw, lean) => { G.bike.root.visible = true; G.bike.park(x, y, yaw, lean); }; G.leanBike = () => here(...LEAN);
  async function kick() { const r = G.bike.root, l = w.lean, s0 = w.steer; P.locked = true; w.v = w.va = 0; await over(.55, u => { w.tip = -.085 * ss(0, 1, u); }); S.stand(); w.hands = { L: w.hands.L }; await over(.15); const [x, y, a] = [w.x, w.y, w.yaw]; w.drop(); G.bike.near = true; G.bike.park(x, y, a, -.13); G.bike.pose(w.roll, w.crank, s0); w.tip = 0; await over(.35); }
  // the camera comes round by itself, unless somebody else wants to look somewhere
  const turn = (to, T) => { let t = 0; const a = P.cy, d = wrap(to - a), h = dt => { if (!w.on || Math.hypot(I.look.x, I.look.y) > 2 || (t += dt) > T) return G.tasks.delete(h); P.cy = a + d * ss(0, 1, t / T); P.cyv = 0; }; G.tasks.add(h); }, film = on => document.body.classList.toggle('film', on), shot = n => { G.cine = n; G.cineT = 0; };
  // ---- she takes it
  const only = o => { for (const k in G.things) ui.untag(k); G.things = o; };
  G.quiet = async () => {
    P.locked = true; G.busy++; ui.note(''); P.st.look = V(1.0, .9, -3.5); const first = (async () => { await over(.5); await G.lines([['', 'Okay. Quietly.', 'smile']], { keep: 1 }); })(); await w.take(); await first; G.busy--; st.step = 'wheel'; hold(); P.locked = false; turn(-Math.PI / 2 - .15, 1.5); N.on = true; C.on = 0; C.next = 5.2; ui.note('Out through the side gate. He can hear that wheel tick.'); S.music(.10, false);
    // the first time the crowd goes wild she notices
    const n = C.n, h = () => { if (!N.on || st.step !== 'wheel') G.tasks.delete(h); else if (C.n > n && C.k > .5 && !N.up && !G.busy) { G.tasks.delete(h); const d = say('', "When they cheer, he can't hear a thing."); wait(Math.max(2.2, d + .4)).then(() => ui.hush()); } }; G.tasks.add(h);
  };
  // with the bicycle in her hands there are only two things in the world: the gate and the street
  const hold = () => { P.far = .85; only({ gate: { p: [-8.75, -2.5, 1.35], s: [-8.9, -1.2], r: 1.7, name: 'gate', verb: 'Open', act: through, guide: !gate.open } }); if (gate.open) { const h = () => { if (st.step !== 'wheel' || !w.on) return G.tasks.delete(h); if (!G.busy && !P.locked && Math.abs(w.x - LINE) < .75 && w.y < -.9 && w.y > -2.3 && Math.abs(wrap(w.yaw)) < .9 && w.v > .05) { G.tasks.delete(h); through(); } }; G.tasks.add(h); G.things.gate.verb = 'Go through'; } };
  G.hold = hold;
  // somebody comes back to the page with the bicycle in her hands
  G.again = s => { const [x, y, yaw] = s.wheel; w.start(x, y, yaw); w.hands = { L: 1, R: 1 }; w.fh = null; P.cy = s.cy ?? yaw; if (s.out) { st.step = 'out'; outside(); } else { st.step = 'wheel'; hold(); N.on = !st.saw; } P.camera(.1, true); };
  // ---- through the gate. if it is shut she lifts the latch, and the front wheel does the rest
  const leaf = () => G.W.node.gate, end = (r, n, h) => { const a = -leaf().rotation.y; return V(GX + Math.cos(a) * r - Math.sin(a) * n, h, -(GY - Math.sin(a) * r - Math.cos(a) * n)); };        // a place on it: that far from the hinge, that far to the side she pushes from
  const inv = new THREE.Quaternion(), eu = new THREE.Euler(), on = (n, at, f, p, o = {}) => { const h = { ...o, wheel: 1 }; inv.setFromEuler(eu.set(0, P.yaw, 0)).invert(); const t = at().sub(V(P.pos.x, P.y, -P.pos.y)).applyQuaternion(inv), dir = V(...f).normalize(); h.q = J.palm(n, f, p); h.p = t.addScaledVector(dir, -(o.len ?? .15)).toArray(); h.pole ||= [n === 'L' ? .6 : -.6, -.7, -.4]; h.grip ??= .5; h.k ??= 3; return h; };
  async function through() {
    G.busy++; P.locked = true; P.want = null; P.st.look = null; G.spill(-7.6, -.9, 2.3, .55, [.80, .88, 1]); const shut = !gate.open; await w.goTo(LINE, shut ? -1.60 : -1.50, 0, .6, 5);
    if (shut) {
      J.mood = 'focus'; P.st.look = V(-8.28, 1.0, 2.55); const bar = () => w.reach('R', V(.135, .985, .215), J.palm('R', [-.05, -.35, 1], [.1, -1, -.3]), [-.8, -.4, -.5], 2.0, 3); w.hands = { L: 1, R: bar }; await over(.45); w.hands = { R: bar }; w.ahead = .44; await over(1.05); const latch = () => on('L', () => V(-8.27, 1.03, 2.55), [-.05, -.25, 1], [0, -1, -.25], { grip: 1.0, k: 3.2 }); w.hands = { R: bar, L: latch }; await over(.85); S.latch(); J.mood = 'wince'; gate.open = true; await over(.25); w.ahead = -.2; await over(.20); w.hands = { R: bar, L: 1 }; await over(.55); w.hands = { L: 1, R: 1 }; await over(.30); P.st.look = null;
    }
    // the wheel, the basket and the end of the bar: whichever is furthest through holds it open
    let sq = 0, av = 0, a = -G.gate, kiss = shut; const push = dt => { const r = G.bike.root, W = [[.86, 0], [.80, .17], [.62, .17], [.07, .31], [.20, .25]]; let need = 0; for (const [f, l] of W) { const [x, y] = w.at(f, -l); const dx = x - GX, dy = GY - y; if (dy > -.03 && dx > .02) need = Math.max(need, Math.atan2(dy + .05, dx)); } const was = a; if (need > a) { a = Math.min(need, 1.50); av = (a - was) / Math.max(dt, 1e-4); } else if (shut) { a = Math.min(-OPEN, a + av * dt); av *= Math.exp(-1.1 * dt); } if (kiss && a > .03) { kiss = false; S.hitN(700, 3, .12, .06); S.creak(1, .5); } sq += Math.abs(a - was); if (sq > .42) { sq = 0; S.creak(Math.random() < .5 ? 1 : -1, .25 + .2 * Math.random()); noise(.05); } G.gate = leaf().rotation.y = -Math.min(a, 1.50); }; G.tasks.add(push); w.ghost = true; const bend = () => { if (w.to && w.y < -3.75) { G.tasks.delete(bend); Object.assign(w.to, { x: OUT[0], y: OUT[1], yaw: OUT[2] }); } }; G.tasks.add(bend); await w.goTo(LINE, -5.4, 0, .85, 11); G.tasks.delete(bend); w.ghost = false; over(2).then(() => G.tasks.delete(push)); N.on = false; N.up = 0; tv(1); J.mood = 'rest'; G.spill(0, 50, 0, 0); st.step = 'out'; P.locked = false; G.busy--; outside();
  }
  // ---- outside. the gate stands open behind her, and it is up to her
  const outside = () => { P.far = .85; only({ gate: { p: [-9.16, -3.6, 1.3], s: [-9.0, -4.0], r: 2.0, name: 'gate', verb: 'Close', act: close }, street: { p: [-10.3, -8.6, 1.1], s: [-10.3, -7.9], r: 2.3, name: 'the street', verb: 'Ride', act: ride, guide: true } }); if (st.shut) { delete G.things.gate; ui.untag('gate'); } ui.note(st.asked && !st.shut ? 'He said to get the gate.' : ''); }; G.outside = outside;
  // she walks along a curve. at: where she is and which way she looks, u of the way
  const soft = u => ((-1.75 * u + 2.5) * u + .25) * u, walk = (T, at, len) => { const [x0, y0] = at(0), dx = P.pos.x - x0, dy = P.pos.y - y0; let t = 0; return over(T, (u, dt) => { t += dt; const k = 1 - ss(0, .7, t); let [x, y, yaw] = at(u); x += dx * k; y += dy * k; const vx = (x - P.pos.x) / Math.max(dt, 1e-4), vy = (y - P.pos.y) / Math.max(dt, 1e-4), v = Math.hypot(vx, vy), yr = wrap(yaw - P.yaw) / Math.max(dt, 1e-4); P.pos.x = x; P.pos.y = y; P.yaw = yaw; P.yr = yr; P.v = damp(P.v, v, 14, dt); P.y = damp(P.y, ground(x, -y), 14, dt); Object.assign(P.st, { speed: P.v, to: len * (1 - soft(u)) > .16 ? Math.max(.2, v) : 0, yawRate: yr, accel: 0, rem: len * (1 - soft(u)) > .16 ? 0 : len * (1 - soft(u)) }); if (P.v > .15) { const a = Math.floor(J.prev * 2 + .02), b = Math.floor(J.phase * 2 + .02); if (a !== b) P.onstep?.(P.v, false); } P.body(dt); }); };
  async function close() {
    G.busy++; P.locked = true; const had = w.on; film(true); shot('gateW'); if (had) { P.st.look = null; await kick(); } const A = -OPEN, stand = a => [GX + Math.cos(a) * .92 - Math.sin(a) * .46, GY - Math.sin(a) * .92 - Math.cos(a) * .46, Math.PI - a];
    G.spill(-8.2, -4.6, 2.2, .55, [.80, .88, 1]); P.st.look = end(1, 0, 1.2); { const [x, y, yaw] = stand(A), r = w.at(-.86, 0), tip = [GX + 1.16 * Math.cos(A), GY - 1.16 * Math.sin(A)], way = had ? [w.at(-.62, .50), [(r[0] + tip[0]) / 2, (r[1] + tip[1]) / 2], [x, y]] : null;        // round the back wheel, between it and the gate
      await new Promise(ok => { P.auto = { x, y, t: 5, done: ok, way }; }); P.want = yaw; } await over(.75);
    // both hands on it, and round with it until it clicks
    const hand = n => on(n, () => end(n === 'L' ? .80 : 1.05, .035, n === 'L' ? 1.16 : 1.10), [n === 'L' ? .12 : -.12, .92, .30], [0, -.25, 1], { len: .10, grip: .25, k: 3.4 }); const touch = () => { P.st.hands = { L: hand('L'), R: hand('R') }; }; G.tasks.add(touch); await over(.62); S.creak(1, .5); let c = 0; G.sim = () => { }; let a0 = A; J.mood = 'focus';
    await walk(2.9, u => { const e = soft(u), a = A * (1 - e); G.gate = leaf().rotation.y = -a; if (Math.abs(a - a0) > .45) { a0 = a; S.creak(c++ % 2 ? 1 : -1, .30); } return stand(a); }, 1.42 * 1.03); G.sim = null; gate.open = false; G.gate = 0; S.latch(); st.shut = true; J.mood = 'soft'; await over(.5);
    // and for a moment she leaves her hands where they are
    if (!st.asked && !st.night) { st.night = 1; shot('night'); G.spill(-7.9, -1.5, 1.9, .42, [1, .86, .66]); P.st.look = V(-7.0, 1.55, .2); await over(1.0); await G.lines([['', 'Night, Dad.', 'wistful']], { keep: 1 }); await over(.7); } else await over(.45);
    // and back to her bicycle
    shot('gateB'); G.spill(-8.0, -5.3, 2.2, .40, [.80, .88, 1]); await over(.30); G.tasks.delete(touch); P.st.hands = null; P.st.look = null; J.mood = 'soft'; await over(.45); ui.remember('You closed the gate.'); if (had) { await w.take(); w.hands = { L: 1, R: 1 }; } J.mood = 'rest'; G.spill(0, 50, 0, 0); film(false); G.cine = null; P.cy = w.yaw; P.cp = .06; P.camera(.1, true); outside(); P.locked = false; G.busy--;
  }
  let seen = null;        // where the camera looks while she walks from the gate back to her bicycle
  // ---- and off. seen from inside the yard, over the gate, the way she left it
  async function ride() { G.busy++; P.locked = true; only({}); ui.note(''); G.fade = 0; await over(.5); w.drop(); await G.rideOff(); G.busy--; }
  // the bicycle on the road: down the drive, past the wagon and off to the right
  const WAY = new THREE.CatmullRomCurve3([[-10.45, -5.7], [-10.55, -8.4], [-10.8, -11.6], [-11.7, -15.4], [-14.3, -19.0], [-19, -20.9], [-27, -21.5], [-40, -21.6]].map(([x, y]) => V(x, 0, -y)));
  G.rideOff = async () => {
    const r = { s: .05, v: 0, yr: 0, roll: 0, crank: 1.25, pedal: 0, steer: 0, lean: 0, stand: 0, sway: 0, down: 1, tk: 0, t: 0 }, L = WAY.getLength(), a = V(), b = V(); P.far = 0; P.st.hands = null; P.st.busy = true; P.st.ride = r; P.st.look = null; J.mood = 'smile';
    G.sim = dt => {
      r.t += dt; const go = r.t > .9; { const to = go ? 0 : 1, d = r.down - to, j = (r.dv || 0) + 9 * d, e = Math.exp(-9 * dt); r.down = to + (d + j * dt) * e; r.dv = (r.dv || 0) * e - 9 * j * dt * e; } r.v = damp(r.v, go ? 4.4 : 0, .62, dt); r.pedal = damp(r.pedal, go && r.t > 1.25 ? 1 : 0, 5, dt); r.stand = damp(r.stand, r.t > 1.5 && r.v < 3.1 ? .8 : 0, 2.6, dt); r.s = Math.min(L - 1, r.s + r.v * dt); WAY.getPointAt(r.s / L, a); WAY.getPointAt((r.s + .9) / L, b); const yaw = Math.atan2(b.x - a.x, b.z - a.z), yr = wrap(yaw - (r.yaw ?? yaw)) / Math.max(dt, 1e-3); r.yaw = yaw; r.yr = damp(r.yr, yr, 7, dt);
      r.steer = damp(r.steer, cl(r.yr * 1.02 / Math.max(r.v, 1.2) * 1.4 + .10 * ss(1.6, .3, r.v) * Math.sin(r.t * 3.4), -.4, .4), 8, dt); r.lean = damp(r.lean, cl(-r.v * r.yr / 9.81 * .9, -.3, .3) - .03 * ss(.6, 0, r.v), 6, dt); r.roll += r.v / .335 * dt; const c0 = r.crank; r.crank -= Math.max(r.v, .9) / .335 * .42 * r.pedal * dt; r.sway = .055 * r.stand * r.pedal * Math.cos(r.crank); S.wheel = r.v; r.tk += r.v * dt; if (r.pedal < .3 && r.tk > .27) { r.tk = 0; S.tick1(); } if (r.pedal > .3 && Math.floor(c0 / Math.PI) !== Math.floor(r.crank / Math.PI)) S.chain();
      P.yaw = yaw; P.pos.x = a.x; P.pos.y = -a.z; P.y = damp(P.y, ground(a.x, a.z), 16, dt); P.v = 0; P.st.speed = P.st.to = 0; P.st.yawRate = 0; for (const o of [J.root, G.bike.root]) { o.position.set(a.x, P.y, a.z); o.rotation.set(0, yaw, r.lean + r.sway, 'YXZ'); } G.bike.pose(r.roll, r.crank, r.steer);
    };
    P.y = ground(-10.45, 5.7); G.cine = 'away'; G.cineT = 0; document.body.classList.add('film'); G.fade = 1; S.music(.24, false); await over(6.4); G.fade = 0; S.music(.10, false); await over(1.1); G.sim = null; S.wheel = 0; P.st.ride = null; P.st.busy = false; document.body.classList.remove('film'); G.toBirch({ part: 'ride' });
  };
  Object.assign(G.views, {
    gateW: (t, dt, port) => { const u = ss(0, 10, t); G.cam.position.set(-8.02 - .12 * u, 1.60, .62 + .18 * u); G.cam.lookAt(-9.00 + .28 * u, 1.10, 3.55); return port ? 56 : 41; }, gateB: (t, dt, port) => { const u = ss(0, 6, t), k = port ? 1 : .55, x = mix(-8.95, P.pos.x, k), z = mix(4.7, -P.pos.y, k); if (t < .05 || !seen) seen = [x, z]; seen[0] = damp(seen[0], x, 3, dt); seen[1] = damp(seen[1], z, 3, dt); G.cam.position.set(-6.95, 1.52 + .05 * u, 6.9); G.cam.lookAt(seen[0], 1.08, seen[1]); return port ? 50 : 40; },
    night: (t, dt, port) => { const u = ss(0, 4, t); G.cam.position.set(-8.05 - .04 * u, 1.56, 1.42 + .10 * u); G.cam.lookAt(-8.52, 1.50, 3.05); return port ? 42 : 31; }, away: (t, dt, port) => { const u = ss(0, 7, t); G.cam.position.set(-7.25, mix(1.66, 1.78, u), -1.7 - .25 * u); G.cam.lookAt(mix(-9.3, -10.0, u), .95, 11); return port ? 46 : 36; } });
  // ---- he heard her. he gets up and comes to the door, and she has to say something
  async function caught() { G.busy++; P.locked = true; ui.hush(); S.hushed = false; w.v *= .5; st.saw = true; st.asked = true; await G.atDoor(tv); N.on = false; N.up = 0; tv(1); P.locked = false; G.busy--; ui.note('He said to get the gate.'); }
  return G;
}
