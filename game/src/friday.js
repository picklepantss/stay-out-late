// Camp Loon Lake, the first night. A hill, a camcorder, an empty cabin, five windows, two people who should not be by the boathouse, and a raccoon. Lines are ['who', 'what', mood]; '' is Josie thinking.
// the camera stays with Josie: what is big happens far away, half hidden, or is only heard.
import * as THREE from 'three';
import { $ } from './ui.js';
import { ground, climbing, level } from './world.js';
import { makePose, sample, lengthOf } from './moves.js';
import { boy } from './cast.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), rnd = (a, b) => a + Math.random() * (b - a);
const V3 = THREE.Vector3, RX = a => new THREE.Quaternion().setFromAxisAngle(new V3(1, 0, 0), a);
export const KIDS = 'troy mitch dex ray gus paige amy luke kim howard fitz wren'.split(' ');
export function makeFriday(G) {
  const { P, J, ui, I, S, cam, st, over, film, still, lines, say } = G, { see, stand, her, toward, calm, sway, face, hang, drop, reset, step } = G.on, HEAD = G.HEAD, who = k => k === 'J' ? J : G[k], its = k => k === 'J' ? P.st : G[k].st, props = () => G.props, V = (x, y, h) => new V3(x, h, -y), up = (x, y, h) => [x, y, ground(x, -y) + h], A = new V3(), B = new V3(), C = new V3();
  const cutTo = n => { G.cutTo(n); J.fresh = true; }, until = f => new Promise(ok => { const h = dt => { if (f(dt)) { G.tasks.delete(h); ok(); } }; G.tasks.add(h); });
  // ------------------------------------------------ people who get about by themselves
  // along these points, and there they stop. v: how fast, yaw: how they stand then
  const walk = (k, pts, { v = 1.25, yaw = null, near = .06 } = {}) => new Promise(ok => {
    const o = who(k), s = o.st, r = o.root; if (o.goes) G.tasks.delete(o.goes); let i = 0, V = s.speed || 0, va = 0, yr = 0; const h = dt => {
      const x = r.position.x, y = -r.position.z, t = pts[i]; let sp = 0, dx = 0, dy = 0; if (t) { dx = t[0] - x; dy = t[1] - y; const l = Math.hypot(dx, dy), last = i === pts.length - 1; if (l < (last ? near : .25 + V * .12)) { i++; if (!pts[i]) va = Math.min(va, 0); return h(dt); } sp = last && yaw !== undefined ? Math.min(v, l * 2 + .15) : v; }
      const pv = V, pace = (vt, w) => { const d = V - vt, j = va + w * d, e = Math.exp(-w * dt); V = Math.max(0, vt + (d + j * dt) * e); va = (va - w * j * dt) * e; };
      if (sp > 0) { const df = wrap(Math.atan2(dx, -dy) - r.rotation.y), a = Math.abs(df), most = Math.min(4.9, 1.6 + 5.2 / Math.max(V, .2)); yr = damp(yr, cl(df * 6, -most, most), 13, dt); r.rotation.y += Math.abs(yr * dt) > a ? df : yr * dt; pace(sp * mix(.38 + .62 * Math.max(0, Math.cos(df)), .06, ss(1.5, 2.3, a)), sp > V ? 7 : 9); }
      else { pace(0, 7.5); if (V < .04) V = va = 0; const df = yaw != null ? wrap(yaw - r.rotation.y) : 0; yr = damp(yr, cl(df * 5, -3.4, 3.4), 14, dt); r.rotation.y += yr * dt; if (!V && Math.abs(df) < .02 && Math.abs(yr) < .05) { s.speed = s.yawRate = s.accel = 0; G.tasks.delete(h); o.goes = null; return ok(); } }
      const a = r.rotation.y; s.rem = sp > 0 ? 0 : Math.max(0, .267 * V + .0178 * va); s.to = sp; s.accel = (V - pv) / Math.max(dt, .001); s.speed = V; s.yawRate = yr; r.position.x += Math.sin(a) * V * dt; r.position.z += Math.cos(a) * V * dt; const g = climbing(r.position.x, r.position.z, Math.sin(a), Math.cos(a), V, s.rem); r.position.y = step(o, g, dt); o.gy = ground(r.position.x, r.position.z); if (o.carries) o.carries(dt);
    }; o.goes = h; G.tasks.add(h); });
  const halt = k => { const o = who(k); if (o.goes) { G.tasks.delete(o.goes); o.goes = null; } o.st.speed = o.st.yawRate = o.st.accel = 0; };
  const put = (k, x, y, yaw, mood = 'rest', s) => { const o = who(k); halt(k); G.free(o); stand(o, x, y, yaw, s); o.mood = mood; return o; };
  // somebody sits down on something. h: how high it is ; c: what they do there
  let TP; const sits = (k, c, x, y, h, yaw, o = {}) => { const X = put(k, x, y, yaw, o.mood), n = (boy(k === 'Z' ? 'zach' : k) ? 'm_' : 'f_') + c, H = X.b.hips ? X.hip ||= X.restHip?.() ?? .95 : .95; const low = H * (1 + sample(n, 1, TP ||= makePose()).h.y) - .105; G.stay(X, n, [x, y, ground(x, -y) + h - low, yaw], { home: true, ease: o.ease ?? 0, from: rnd(0, lengthOf(n)), look: o.look ?? .8 }); X.gy = ground(x, -y); return X; };
  const squat = (k, x, y, yaw, o = {}) => { const X = who(k), n = (k === 'Z' ? 'm_' : 'f_') + (o.c || 'crouch0'); if (k === 'J') her(x, y, yaw); else put(k, x, y, yaw, o.mood); if (o.mood) X.mood = o.mood; G.stay(X, n, [x, y, ground(x, -y), yaw], { home: true, ease: o.ease ?? 0, from: rnd(0, 4), look: o.look ?? .9 }); return X; };
  const gone = (...L) => { for (const k of L) { const o = who(k); if (!o) continue; halt(k); G.free(o); o.root.visible = false; } };
  // a title, and what is behind it gets ready meanwhile
  const open = async (html, s, f) => { st.step = 'load'; if (s) Object.assign(st, s.st || {}); P.locked = true; $('card').innerHTML = html; G.fade = 0; $('card').className = 'on'; J.root.visible = false; await G.wait(.8); reset(); $('card').className = 'on'; const t0 = performance.now(); await f(); await G.wait(Math.max(0, 2.4 - (performance.now() - t0) / 1000)); $('card').className = ''; };
  // and everything is hers again
  const free = (things, note) => { film(false); G.cine = null; J.mood = 'rest'; P.st.look = null; P.st.busy = false; P.y = ground(P.pos.x, -P.pos.y); P.cy = P.yaw; P.cp = .08; J.fresh = true; P.camera(.1, true); P.locked = false; I.free = true; G.things = things; ui.note(note || ''); };
  const place = (x, y, yaw) => { P.noclip = false; her(x, y, yaw); P.st.busy = false; J.root.visible = true; };
  // ------------------------------------------------ 1. from the hill
  const LOG = { J: [.45, -66.22], T: [-.50, -66.02], Z: [1.42, -66.36] }, N = Math.PI;
  Object.assign(G.views, {
    hill: (t, dt, port) => { const u = ss(0, 1, cl(t / 12)), y = -74.6 + 1.2 * u; cam.position.set(port ? .1 : .5, ground(0, -y) + 1.72, -y); cam.lookAt(port ? .1 : .2, ground(0, 70) + .72 + .1 * u, 60); return port ? 60 : 44; },
    hillT: face('T', [1.05, -.40, .02], 32, 42), hillJ: face('J', [1.05, .34, .02], 32, 42), hillZ: face('Z', [1.05, .40, .0], 32, 42),
    hill3: still([.15, -66.75, 13.9], [-.05, -70.6, 13.35], 42, 62, [-.15, 0, 0]),
  });
  // the camp, as they see it from up there
  const FIRE = [0, 13], about = () => {
    const a = G.W.at, seat = (k, n, c, o) => { const [x, y, h] = a.seats[n]; sits(k, c, x, y, h, toward(x, y, ...FIRE), o); }; { const [x, y] = a.chair; sits('paige', 'seat2', x, y, .44, toward(x, y, ...FIRE), { mood: 'smile' }); } seat('amy', '-50', 'seatsay', { mood: 'smile' }); seat('fitz', '52', 'guitar', { mood: 'soft', look: 0 }); seat('gus', '102', 'seat3'); seat('ray', '-104', 'seat4');
    put('troy', 5.5, 14.9, toward(5.5, 14.9, 6.9, 15.2), 'proud'); put('mitch', 6.9, 15.25, toward(6.9, 15.25, 5.5, 14.9), 'laugh'); put('dex', 6.5, 13.9, toward(6.5, 13.9, 5.5, 14.9), 'amused'); see('troy', 'mitch'); see('mitch', 'troy'); see('dex', 'troy'); see('amy', 'paige'); see('paige', 'amy'); see('gus', 'fitz');
    put('luke', 9.9, 4.2, -2.6, 'wistful'); G.luke.st.look = V(20, 60, 4); put('kim', -7.6, 26.0, toward(-7.6, 26, 3, 12), 'cold'); G.stay(G.kim, 'f_arms', [-7.6, 26.0, undefined, toward(-7.6, 26, 3, 12)], { home: true, ease: 0 }); see('kim', 'troy'); put('howard', -16.6, 13.4, .35, 'serious'); gone('wren');
  };
  G.toCamp = async s => {
    await open('Camp Loon Lake<br><small>half past eleven</small>', s, async () => { await G.travel('camp', KIDS); });
    if (s?.part && s.part !== 'hill') return G.camp[s.part](s); return hill();
  };
  async function hill() {
    st.step = 'hill'; const { T, Z, W } = G; for (const b of ['bike', 'tbike', 'zbike']) if (G[b]?.root) G[b].root.visible = false; for (const n in props()) drop(n); W.zone('hill'); about(); S.cr?.setTargetAtTime(.5, S.c.currentTime, 1); S.hushed = false; J.root.visible = true;
    // out of the trees, and there it is
    place(.15, -73.0, N); P.st.busy = true; put('T', -.85, -73.4, N, 'rest'); put('Z', 1.15, -73.7, N, 'rest'); film(true); cutTo('hill'); J.mood = 'curious'; P.auto = { x: .15, y: -70.9, t: 4 }; walk('T', [[-.85, -70.75]], { v: 1.1, yaw: N }); walk('Z', [[1.18, -71.05]], { v: 1.05, yaw: N }); G.fade = 1; S.music(.16, true); await over(5.2);
    await lines([['Josie', "It's pretty.", 'soft']], { keep: 1 }); see('T', 'J'); await lines([['Tess', "It's full of people we hate.", 'deadpan']], { keep: 1 }); cutTo('hill3'); see('J', 'T'); await lines([['Josie', "It's pretty, and it's full of people we hate.", 'smile']], { keep: 1 }); see('Z', 'J'); P.st.look = T.st.look = null; cutTo('hillZ'); await lines([['Zach', "That's every horror movie ever made.", 'rest']], { keep: 1 }); see('J', 'Z'); see('T', 'Z'); await over(.3);
    await lines([['Zach', 'Come here. Get behind the log. I have to show you something.', 'excited']], { keep: 1 }); cutTo('hill'); walk('Z', [[2.1, -69], [LOG.Z[0], LOG.Z[1]]], { v: 1.35, yaw: N }).then(() => squat('Z', ...LOG.Z, N, { ease: .6 })); walk('T', [LOG.T], { v: 1.3, yaw: N }).then(() => squat('T', ...LOG.T, N, { ease: .6 })); P.st.look = null; await over(1.2);
    free({ log: { p: [.45, -65.5, ground(.45, 65.5) + .75], s: LOG.J, r: 1.25, name: 'the log', verb: 'Get down', act: peek, guide: true } }); S.music(.08, false); await over(1.6); if (st.step === 'hill' && !G.busy) { const d = say('', 'We hid the bikes in the ferns. Zach said sorry to his.', 4.4); await over(Math.max(3, d + .5)); if (S.now?.who === '') ui.hush(); }
  }
  async function peek() { }
  G.camp = { hill };
  const w0 = G.where; G.where = () => /^(hill)$/.test(st.step) ? { at: 'camp', part: st.step, st: { looked: st.looked, told: st.told } } : w0();
  return G;
}
