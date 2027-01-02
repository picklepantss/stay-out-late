// The evening at the fire: who sits with whom, who gets up, who comes back and finds somebody in her place. It goes on by itself, whether anybody looks or not.
// nobody here says a word that could be heard up on the hill. what there is to know one has to see.
import * as THREE from 'three';
import { ground } from './world.js';
import { makePose, sample, lengthOf } from './moves.js';
import { boy } from './cast.js';
import { firelog, megaphone } from './stuff.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, rnd = (a, b) => a + Math.random() * (b - a), RAD = Math.PI / 180, V3 = THREE.Vector3, N = Math.PI;
export function makeEvening(G, { walk, halt, put, sits, gone, gets, until, plays, lists, loose }) {
  const { st, over, S } = G, { see, toward } = G.on, V = (x, y, h) => new V3(x, h, -y), P0 = makePose(), set = k => boy(k) ? 'm_' : 'f_', QE = (...a) => new THREE.Quaternion().setFromEuler(new THREE.Euler(...a, 'YXZ'));
  const FIRE = [0, 13], STAGE = [.42, 16.15], NEXT = [1.40, 15.40], LAWN = [6.9, 15.4], STAND = [-9.72, 25.6], HP = [[-16.6, 13.4], [-12.4, 12.3]], HY = .25, E = { on: false };
  // ------------------------------------------------ seats. n: which log, s: how far along it from its middle. two on one log sit close
  const on = (n, s, t = FIRE, up = 0) => { const [x, y, h] = G.W.at.seats[n], a = +n * RAD, X = x + Math.cos(a) * s - Math.sin(a) * .06, Y = y - Math.sin(a) * s - Math.cos(a) * .06; return { x: X, y: Y, h: h + up, yaw: toward(X, Y, ...t) }; };
  const grass = (x, y, t) => ({ x, y, h: 0, low: true, yaw: toward(x, y, ...t) });
  // k sits there and does c. ease: how softly that begins
  const seat = (k, s, c, o = {}) => { const X = G[k], look = X.st?.look; if (s.low) { put(k, s.x, s.y, s.yaw, o.mood ?? X.mood); G.stay(X, set(k) + c, [s.x, s.y, ground(s.x, -s.y), s.yaw], { home: true, ease: o.ease ?? 0, from: o.from ?? rnd(0, lengthOf(set(k) + c)), look: o.look ?? .8 }, clears(s, o.ease)); } else sits(k, c, s.x, s.y, s.h, s.yaw, { mood: X.mood, ...o }); X.seat = s; X.st.look = look ?? null; return X; };
  // (between squatting and sitting on the ground the feet would go through it)
  const clears = (s, T) => (q, K) => { const u = T ? cl(q / T) : 1; K.h = ground(s.x, -s.y) + .15 * Math.pow(Math.sin(Math.PI * u), 2); };
  const hips = X => X.hip ||= X.restHip?.() ?? .95, high = (X, n, t) => hips(X) * (1 + sample(n, t, P0).h.y) - .105;
  // ---- up. heels under oneself first, then the weight goes forward, and only then the legs. from the ground there is a squat in between
  const does = f => (k, ...a) => G[k].does = f(k, ...a), rise = does(async (k, o = {}) => {
    const X = G[k], s = X.seat; if (!s) return; X.seat = null; const g = ground(s.x, -s.y), c = set(k); o = { look: .7, ...o };
    if (s.low) { G.stay(X, c + 'crouch0', [s.x, s.y, g, s.yaw], { home: true, ease: .85, look: .5, from: 1 }, clears(s, .85)); await over(.72); if (X.seat) return; await G.play(X, c + 'crout', [s.x, s.y, g, s.yaw], { ease: .35, out: .5, free: true, look: o.look }); }
    else { const n = c + 'rise', T = lengthOf(n), h = s.h - high(X, n, 0); await G.play(X, n, [s.x, s.y, g + h, s.yaw], { ease: .45, out: .5, free: true, look: o.look, sp: o.sp }, (t, K) => { K.h = g + h * (1 - ss(.30, .72, t / T)); }); }
    X.under = 0;
  });
  // ---- and down: in front of it, back to it, one look behind, and then slowly. way: how they get there
  const sit = does(async (k, s, c, way = [], o = {}) => {
    const X = G[k], n = set(k) + (s.low ? 'crin' : 'down'), T = lengthOf(n), h0 = sample(n, 0, P0).h, x = h0.x * hips(X), z = h0.z * hips(X), C = Math.cos(s.yaw), Z = Math.sin(s.yaw), g = ground(s.x, -s.y); await walk(k, past(k, [...way, [s.x + x * C + z * Z, s.y + x * Z - z * C]]), { v: o.v ?? 1.1, yaw: s.yaw }); if (E.off || !E.on) return;
    const h = s.low ? 0 : s.h - high(X, n, T); await G.play(X, n, [s.x, s.y, g, s.yaw], { ease: .4, look: .6 }, (t, K) => { K.h = g + h * ss(.28, .78, t / T); }); if (!E.on) return; seat(k, s, c, { ease: s.low ? .9 : .6, ...o });
  });
  // ------------------------------------------------ everybody's own evening. go(...): waits, and is over when the evening is
  let me = null, STOP = {}; const held = new Set(), alive = m => me === m && /^(hill|spy)$/.test(st.step) && G.troy.root.visible;
  const life = (k, f) => { const m = me, go = async p => { const v = await p; if (!alive(m)) throw STOP; if (held.has(k)) { await until(() => !held.has(k) || !alive(m)); if (!alive(m)) throw STOP; } return v; }; f(go).catch(e => { if (e !== STOP) throw e; }); };
  const SEAT = {}, THRONE = () => { const [x, y] = G.W.at.chair; return { x, y, h: .505, yaw: toward(x, y, .3, 13.4) }; };
  const gest = (k, n, from, to, kk = 1) => G[k].mover?.play(set(k) + n, { from, to, k: kk, body: G[k].seat ? .3 : 1 });
  const LIVES = {
    // she talks, and looks whether Paige is smiling. then she wants another song, and when she comes back there is somebody in her place
    async amy(go) {
      const s = SEAT.amy; for (let i = 0; ; i++) {
        see('amy', 'paige'); G.amy.mood = 'smile'; seat('amy', s, 'seatsay', { ease: i ? .7 : 0 }); await go(over(rnd(5, 7))); seat('amy', s, 'seat1', { ease: .7 }); G.amy.mood = 'amused'; await go(over(rnd(3, 4.5)));
        if (i % 4 !== 1) continue; see('amy', 'fitz'); await go(over(.5)); E.seatless = true; await go(rise('amy')); await go(walk('amy', [[-1.15, 14.25], [.1, 14.80], [1.1, 14.45], [1.52, 14.02]], { v: 1.2, yaw: toward(1.52, 14.02, SEAT.fitz.x, SEAT.fitz.y) })); see('fitz', 'amy'); if (G.fitz.st.take) G.fitz.st.take.look = .8;
        G.amy.mood = 'excited'; gest('amy', 'talkP', 1.5, 5.2); await go(over(3.9)); G.fitz.act?.does?.([0, 'nod', 1]); G.amy.mood = 'laugh'; await go(over(1.5)); G.fitz.st.look = null; if (G.fitz.st.take) G.fitz.st.take.look = 0; see('amy', 'paige'); G.amy.mood = 'smile'; E.seatless = false; await go(walk('amy', [[1.1, 14.45], [.1, 14.80], [-.85, 14.35]], { v: 1.2, yaw: toward(-.85, 14.35, s.x, s.y) }));
        // (and there she stands, until there is room again)
        if (G.gus.seat === s) { see('amy', 'gus'); G.amy.mood = 'awkward'; await go(until(() => G.gus.seat !== s && Math.hypot(G.gus.root.position.x - s.x, -G.gus.root.position.z - s.y) > 1.3)); } await go(sit('amy', s, 'seat1', [[-1.25, 14.55]]));
      }
    },
    // she has a chair. everybody else has a log
    async paige(go) {
      for (let i = 0; ; i++) {
        see('paige', 'amy'); await go(over(rnd(6, 9))); if (!held.has('paige') && !(E.stool && i < 99)) throne('seathair', { from: 0, ease: .6 }); await go(over(lengthOf('f_seathair') - .7)); throne('seat2', { ease: .6 });
      }
    },
    // the seat next to her is free. that does not mean that it is free
    async gus(go) {
      const s = SEAT.gus; G.gus.mood = 'amused'; for (let i = 0; ; i++) {
        seat('gus', s, i % 2 ? 'seat1' : 'seat3', { ease: i ? .6 : 0 }); see('gus', i % 2 ? 'dex' : 'troy'); await go(over(rnd(4, 6)));
        if (i < 9 && E.seatless && !E.stool) {
          E.stool = true; see('gus', 'paige'); G.gus.mood = 'grin'; await go(over(.8)); await go(rise('gus')); await go(sit('gus', SEAT.amy, 'seat3', [[1.35, 11.0], [-.3, 10.95], [-1.65, 12.1], [-1.75, 13.6]], { v: 1.35, mood: 'grin' })); see('gus', 'paige'); gest('gus', 'talkC', 2, 5.5); await go(over(1.0));
          // (first her eyes. then her head. nothing else of her)
          see('paige', 'gus'); G.paige.mood = 'cold'; await go(over(2.7)); G.gus.mood = 'awkward'; await go(over(.9)); G.gus.st.look = V(-.9, 13.2, .3); await go(rise('gus', { sp: 1.15 })); see('paige', 'amy'); G.paige.mood = 'smile'; see('gus', 'dex'); await go(sit('gus', s, 'seat3', [[-1.75, 13.6], [-1.65, 12.1], [-.3, 10.95], [1.35, 11.0]], { v: 1.25, mood: 'awkward' })); see('gus', 'dex'); G.dex.mood = 'laugh'; G.dex.st.look = G.HEAD.gus; await go(over(2)); G.gus.mood = G.dex.mood = 'amused';
        }
        // he dances, and for a while nobody looks at Troy
        if (i >= 3 && !E.danced && !E.seatless) {
          E.danced = true; G.gus.mood = 'laugh'; await go(rise('gus')); await go(walk('gus', [[1.75, 10.35]], { v: 1.3, yaw: toward(1.75, 10.35, 1.2, 16) })); E.show = 1; for (const k of ['dex', 'fitz', 'amy']) see(k, 'gus'); G.dex.mood = 'laugh'; if (G.fitz.st.take) G.fitz.st.take.look = .6; gest('dex', 'clap', 1, 8);
          G.play(G.gus, 'm_dance', [1.75, 10.35, undefined, toward(1.75, 10.35, 1.2, 16)], { ease: .6, from: 2, to: 11, look: .3 }); await go(over(5.4)); see('mitch', 'gus'); E.show = 2; await go(over(3.2)); G.free(G.gus); E.show = 0; see('gus', 'troy'); G.gus.mood = 'awkward'; await go(over(.8)); for (const k of ['dex', 'fitz']) see(k, 'troy'); G.fitz.st.look = null; if (G.fitz.st.take) G.fitz.st.take.look = 0; G.dex.mood = 'amused'; await go(sit('gus', s, 'seat3', [], { mood: 'amused' }));
        }
      }
    },
    async dex(go) { const s = SEAT.dex; for (let i = 0; ; i++) { seat('dex', s, i % 2 ? 'seat2' : 'seat1', { ease: i ? .7 : 0, mood: 'amused' }); if (!E.show) see('dex', i % 3 === 2 ? 'gus' : 'troy'); await go(over(rnd(7, 11))); } },
    // he has sat there since supper. then the fire goes down, and somebody has to
    async ray(go) {
      const s = SEAT.ray, R = G.ray; seat('ray', s, 'seat2', { mood: 'tired' }); R.st.look = V(...FIRE, .5); await go(over(8)); R.st.look = V(...FIRE, .2); await go(over(1.4)); await go(rise('ray')); R.st.look = null; await go(walk('ray', [[-1.9, 10.6], [1.2, 8.1], [7.0, 2.3], [11.0, 1.7], [12.2, .62]], { v: 1.12, yaw: 0 }));
      const AT = [12.2, .62], g = ground(...[AT[0], -AT[1]]); await go(G.play(R, 'm_crin', [...AT, g, 0], { ease: .4, look: .5 })); G.stay(R, 'm_crouch0', [...here(R), 0], { home: true, ease: .5, look: .6, from: 1 }); await go(over(.7)); wood(true); await go(over(.5)); await go(G.play(R, 'm_crout', [...here(R), 0], { ease: .4, out: .5, free: true, look: .6 }));
      await go(walk('ray', [[11.0, 1.8], [7.2, 2.3], [2.2, 9.2], [.95, 11.28]], { v: 1.0, yaw: toward(.95, 11.28, .2, 12.8) })); const y = R.root.rotation.y; await go(G.play(R, 'm_crin', [.95, 11.28, undefined, y], { ease: .4, look: .5 })); G.stay(R, 'm_crouch0', [...here(R), y], { home: true, ease: .5, look: .6, from: 1 }); R.st.look = V(...FIRE, .2); const r = R.st.reach = { n: 'R', at: V(.50, 12.18, .34), w: 0, grip: 1.9, f: [-.3, .9, -.2], p: [.2, .2, 1] }; await go(over(.8, u => { r.w = ss(0, 1, u); })); wood(false); flare(); R.mood = 'wary'; await go(over(.5, u => { r.w = 1 - ss(0, 1, u); })); R.st.reach = null; await go(over(.5)); await go(G.play(R, 'm_crout', [...here(R), y], { ease: .4, out: .5, free: true, look: .6 })); R.mood = 'tired';
      await go(sit('ray', s, 'seat4', [[.2, 10.9], [-1.5, 11.2]], { v: 1.0 })); R.st.look = V(...FIRE, .6); for (let i = 0; ; i++) { await go(over(rnd(9, 13))); seat('ray', s, i % 2 ? 'seat4' : 'seat2', { ease: .8 }); }
    },
    // he is new. he gets as far as where the light begins
    async luke(go) {
      const L = G.luke; seat('luke', SEAT.luke, 'floor', { mood: 'wistful', look: .7 }); L.st.look = V(...FIRE, .9); for (; ;) {
        await go(over(26)); L.st.look = V(2.9, 14.6, 1.2); await go(over(1.5)); await go(rise('luke')); L.mood = 'curious'; await go(walk('luke', [[5.15, 14.05]], { v: .95, yaw: toward(5.15, 14.05, 1, 13.9) })); await go(over(2.6)); see('luke', 'gus'); await go(over(1.8)); L.mood = 'smile'; see('luke', 'dex'); await go(over(1.5)); L.mood = 'sad'; L.st.look = V(4.6, 13.9, 0); await go(over(1.6));
        L.st.look = null; SEAT.luke = grass(...LAWN, [9.5, 40]); await go(sit('luke', SEAT.luke, 'floor', [[6.2, 15.0]], { v: .85, mood: 'wistful' })); L.st.look = V(8, 60, 2); await go(over(40)); SEAT.luke = grass(...LAWN, [1.5, 11.5]);
      }
    },
    // somebody has to look after the water. somebody up on the log keeps looking over there
    async kim(go) {
      const K = G.kim, y = toward(...STAND, 1, 8), stand = () => { put('kim', ...STAND, y, 'cold'); G.stay(K, 'f_arms', [...STAND, undefined, y], { home: true, ease: .6 }); see('kim', 'troy'); }; { put('kim', ...STAND, y, 'cold'); G.stay(K, 'f_arms', [...STAND, undefined, y], { home: true, ease: 0 }); } see('kim', 'troy');
      for (; ;) { await go(over(17)); E.glance = 2.2; await go(over(2.5)); K.mood = 'soft'; await go(over(1.2)); K.mood = 'cold'; G.free(K); K.st.look = V(-3, 40, 0); await go(walk('kim', [[-7.4, 26.2], [-2.6, 26.5]], { v: 1.15, yaw: 2.9 })); K.st.look = V(6, 46, 0); await go(over(4.5)); K.st.look = null; await go(walk('kim', [[-7.4, 26.2], STAND], { v: 1.15, yaw: y })); stand(); }
    },
  };
  // from where somebody stands to the first of those points, but not through the fire
  const past = (k, pts) => {
    const p = G[k].root.position, x = p.x - FIRE[0], y = -p.z - FIRE[1], q = pts[0], u = q[0] - FIRE[0], w = q[1] - FIRE[1], l = Math.hypot(u - x, w - y); if (l < .1) return pts; const t = cl(-(x * (u - x) + y * (w - y)) / l / l), cx = x + (u - x) * t, cy = y + (w - y) * t, d = Math.hypot(cx, cy); if (d > 1.55 || Math.hypot(x, y) < .5) return pts;
    const a0 = Math.atan2(y, x), da = Math.atan2(Math.sin(Math.atan2(w, u) - a0), Math.cos(Math.atan2(w, u) - a0)), n = Math.ceil(Math.abs(da) / .8), out = []; for (let i = 1; i < n; i++) { const a = a0 + da * i / n, r = 1.95; out.push([FIRE[0] + Math.cos(a) * r, FIRE[1] + Math.sin(a) * r]); } return [...out, ...pts];
  };
  const here = X => { const [a, b, c] = X.root.position.toArray(); const s = X.st.take; if (s) { const w = X.was; if (w) return [w[0], -w[2], ground(w[0], w[2])]; } return [a, -c, ground(a, c)]; };
  // ---- a log for the fire, and what the fire says to that
  const wood = k => { if (k) { gets('ray', 'wood', firelog, 'handR', new V3(-.02, -.085, .03), QE(.1, .1, .12)); G.ray.full = 'R'; } else { G.ray.full = null; const o = gets('ray', 'wood', firelog, 'handR', new V3(), QE(0, 0, 0)); o.visible = false; } };
  const flare = () => { const F = G.W.fire, k0 = 1; E.hot = true; over(5, u => { const t = u * 5; if (!E.on && F.k < .5) return; F.k = k0 + .55 * ss(0, .35, t) * (1 - ss(.5, 5, t)); if (F.uB) F.uB.value = ss(.05, .25, t) * (1 - ss(.9, 3.6, t)); }).then(() => { if (F.uB) F.uB.value = 0; E.hot = false; }); for (const k of ['gus', 'dex', 'amy', 'fitz']) over(rnd(.1, .5)).then(() => { G[k].act?.blink?.(1); }); };
  // ------------------------------------------------ Troy has climbed onto the big log and tells everybody how good he is. what Troy does Mitch does too, a moment later. and Howard goes round with his list
  const throne = (c, o) => { const s = SEAT.paige; seat('paige', s, c, { mood: G.paige.mood === 'rest' ? 'smile' : G.paige.mood, ...o }); };
  let T, M, W, AT, BY, says = 0, r = 0, stage = {}; const SAYS = [['m_talkX', 2], ['m_talkS', 8], ['m_talkP', 2.5]], CROWD = V(2.2, 11.2, 1.1);
  const talks = (ease = .7) => { const [c, from] = SAYS[says++ % 3]; T.mood = 'proud'; T.st.look = CROWD; G.stay(T, c, AT, { home: true, ease, look: .7, from }); }, back = () => { G.free(M); M.mood = 'grin'; for (const k of ['dex', 'gus']) if (G[k].seat) G[k].mood = 'amused'; };
  const rounds = async () => { const m = me, q = stage.round = {}, no = () => !alive(m) || stage.round !== q; for (let i = 0; ; i++) { const p = HP[r = 1 - r]; W.st.look = null; await walk('howard', [p], { v: .85, yaw: HY }); if (no()) return; W.st.look = V(p[0] + .1, p[1] - .4, 1.12); await over(.7); if (no()) return; gest('howard', 'note', 1.3, 4.6); await over(2.4); if (no()) return; see('howard', 'troy'); await over(1.5); if (no()) return; } };
  // (his laugh comes in three goes: the best one into the pause after "He laughs when Troy laughs", the next one breaks off when he sees that he is the only one)
  const ha = (from, k) => { stage.ha?.stop(); stage.ha = S.also('Mitch', '(laughs)', k, 2400, from); };
  async function show(m) {
    for (let t = 5; ;) {
      await until(dt => { t = stage.still ? Math.max(t, 6) : t - dt; if (E.glance > 0 && !stage.still) { E.glance -= dt; T.st.look = G.HEAD.kim; if (E.glance <= 0) T.st.look = CROWD; } return t < 0 || stage.now || E.show === 2 || !alive(m); }); if (!alive(m)) return; const sulks = E.show === 2 && !stage.now; stage.now = false; E.glance = 0; t = rnd(9, 12);
      // (he has seen that they all look at somebody else. he lets that go on for just as long as he can stand it)
      if (sulks) { T.mood = 'cold'; see('troy', 'gus'); G.stay(T, 'm_arms', AT, { home: true, ease: .6, look: .9 }); await over(2.0); if (!alive(m)) return; if (stage.still) continue; }
      T.mood = 'proud'; G.play(T, 'm_cheer4', AT, { home: true, ease: .45, from: .1, to: 4.3, look: .5 }); await over(1.0); if (!alive(m)) return; if (stage.still) continue; for (const k of ['mitch', 'dex', 'gus']) if (k === 'mitch' || G[k].seat) { G[k].mood = 'laugh'; if (k !== 'mitch') see(k, 'troy'); }
      G.play(M, 'm_cheer4', BY, { home: true, ease: .45, from: .3, to: 4.2, look: .8 }); await over(3.3); if (!alive(m)) return; if (stage.still) continue; talks(); await over(.8); if (!alive(m)) return; if (!stage.still) { back(); see('mitch', 'troy'); }
    }
  }
  // where he stands when he calls them, and how he holds it: right before his mouth, with the fist under it
  const HM = [-4.35, 14.9], MEG = E.MEG = { p: new V3(0, .035, .235), q: QE(.06, 0, 0), h: [-.005, -.075, .125], f: [.1, .15, 1], n: [1, .1, -.1] };
  // he takes the guitar by the neck
  const NECK = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(new V3(0, .77, -.64), new V3(0, .64, .77), new V3(1, 0, 0))), carry = () => { gets('fitz', 'guitar', null, 'handL', new V3(-.016, -.412, -.365), NECK); G.fitz.full = 'L'; };
  // down from the log in one go: knees, a short flight, and his knees again. u: seconds
  const hop = () => new Promise(ok => {
    see('troy', 'mitch'); let u = 0; const y = AT[3], g = ground(STAGE[0], -STAGE[1]), fwd = .64, D = T.does = G.play(T, 'm_crin', AT, { ease: .35, sp: 1e-6, from: .5, to: 9, look: .4 }, (t, K, dt = 0) => {
      u += dt; const a = ss(0, .42, u), q = cl((u - .44) / .33), l = ss(0, 1, (u - .77) / .32); K.t = .5 + .48 * a - .34 * ss(0, .6, q) + .74 * l; K.x = AT[0] + Math.sin(y) * fwd * q; K.z = -(AT[1] - Math.cos(y) * fwd * q); K.h = AT[2] + .26 * q - (.26 + AT[2] - g) * q * q; if (u > .77 && !K.hit) { K.hit = 1; S.hitN?.(90, 1.2, .02, .1, 'lowpass'); }
      if (u > 1.10) { const X = T.was; G.play(T, 'm_crout', [X[0], -X[2], g, y], { ease: .25, out: .45, from: .42, free: true, look: .6 }).then(ok); }
    });
  });
  Object.assign(E, {
    SEAT, rise, sit,
    begin() {
      me = {}; stage = {}; held.clear(); Object.assign(E, { on: true, off: false, horned: false, seatless: false, stool: false, danced: false, show: 0, glance: 0 }); T = G.troy; M = G.mitch; W = G.howard; for (const k of ['amy', 'paige', 'gus', 'dex', 'ray', 'luke', 'fitz']) G[k].seat = null;
      Object.assign(SEAT, { paige: THRONE(), amy: on('-50', .46, [-.6, 14.9]), gus: on('102', .46, [-.3, 14.2], .05), dex: on('102', -.46, [0, 14.6], .03), fitz: on('52', .12), ray: on('-104', .1, FIRE, .03), luke: grass(...LAWN, [1.5, 11.5]) });
      AT = [...STAGE, ground(STAGE[0], -STAGE[1]) + .475, toward(...STAGE, 1.3, 9)]; BY = [...NEXT, undefined, toward(...NEXT, .9, 12.2)]; G.paige.mood = 'smile'; throne('seat2', { ease: 0 }); seat('fitz', SEAT.fitz, 'guitar', { mood: 'soft', look: 0 }); plays(); gone('wren');
      put('troy', ...STAGE, AT[3]); put('mitch', ...NEXT, BY[3], 'grin'); T.gy = AT[2]; see('mitch', 'troy'); talks(0); put('howard', ...HP[0], HY, 'serious'); lists(); rounds(); show(me); for (const k in LIVES) life(k, LIVES[k]);
    },
    // whoever somebody is looking at does what they are known for
    meet(k) {
      if (k === 'troy') stage.now = true;
      if (k === 'mitch') { stage.still = true; E.glance = 0; G.free(M); see('mitch', 'troy'); T.mood = 'laugh'; G.play(T, 'm_laugh2', AT, { home: true, ease: .45, from: .4, to: 7.5, look: .5 }); over(.55).then(() => { if (stage.still !== true) return; M.mood = 'laugh'; ha(2.7, .32); G.play(M, 'm_laugh3', BY, { home: true, ease: .4, from: .45, to: 7, look: .2 }); }); }
      if (k === 'paige' && G.paige.mood !== 'cold') { held.add('paige'); throne('seathair', { from: 0, ease: .6 }); over(lengthOf('f_seathair') - .7).then(() => { if (E.on) throne('seat2', { ease: .6 }); }); }
      if (k === 'howard') { stage.round = null; walk('howard', [], { yaw: HY }); W.st.look = V(W.root.position.x + .1, -W.root.position.z - .4, 1.12); gest('howard', 'note', 1.3, 4.6); }
    },
    stops() { stage.still = 1; ha(.22, .5); T.mood = 'cold'; see('troy', 'mitch'); G.stay(T, 'm_arms', AT, { home: true, ease: .6, look: .9 }); over(.9).then(() => { stage.ha?.stop(); if (stage.still === 1) { M.mood = 'awkward'; G.free(M); } }); },
    left(k) { held.delete(k); if (k === 'mitch') { stage.ha?.stop(); stage.still = false; back(); talks(); } if (k === 'howard') rounds(); },
    // ------------------------------------------------ a quarter to twelve. he has it in his hand already, and waits until nobody expects it
    horn() {
      stage.round = null; const y = toward(...HM, .2, 14.6); put('howard', ...HM, y, 'serious'); lists(); const m = gets('howard', 'horn', megaphone, 'head', MEG.p, MEG.q); m.visible = true; W.st.hands = { ...(W.st.hands || {}), R: { of: 'head', p: MEG.h, q: W.palm('R', MEG.f, MEG.n), pole: [-.8, -.5, -.1], grip: 1.9, k: 9 } }; W.full = 'R'; W.st.look = V(.3, 15, 1.4); E.horned = true;
    },
    // one after the other they turn round. Troy does not
    hears() { me = {}; held.clear(); if (stage.still) this.left('mitch'); for (const [k, t] of [['dex', .35], ['amy', .5], ['gus', .7], ['paige', 1.3], ['ray', 1.6], ['fitz', .9], ['mitch', 2.2], ['kim', 1.0], ['luke', .8]]) over(t).then(() => { if (!E.on || E.off) return; see(k, 'howard'); if (k === 'fitz' && G.fitz.st.take) G.fitz.st.take.look = .8; G[k].mood = { paige: 'deadpan', ray: 'tired', gus: 'amused', dex: 'amused', mitch: 'grin', kim: 'rest', luke: 'curious', amy: 'rest', fitz: 'rest' }[k]; }); },
    // who was told to go goes: Amy at once, because she was told to. Paige a little later, because it is her own idea
    up() { E.off = true; const up = (k, t) => over(t).then(async () => { if (!E.on) return; await G[k].does; if (E.on) await rise(k, { look: .5 }); }); up('amy', 0); up('ray', .5); up('paige', 1.5); up('dex', 1.1); up('gus', 1.9); up('fitz', 1.3); },
    // (his arms go down last)
    troy() { E.off = true; over(.75).then(() => { if (!E.on) return; see('troy', 'howard'); T.mood = 'awkward'; G.stay(T, 'm_calm', AT, { home: true, ease: .7, look: .9 }); see('mitch', 'troy'); M.mood = 'awkward'; }); },
    async leave() {
      E.off = true; const row = i => [[-30, -17, -3.5, 10, 24.5][i], -8.9], off = async (k, t, pts, v = 1.25, o = {}) => { await over(t); if (!E.on) return; await G[k].does; if (!E.on) return; if (G[k].seat) await rise(k); else if (G[k].st.take) G.free(G[k]); if (!E.on) return; if (o.look) see(k, o.look); else G[k].st.look = null; G[k].mood = o.mood || 'rest'; await walk(k, past(k, pts), { v, yaw: null }); if (E.on) gone(k); };
      // two and two. nobody goes to bed alone who does not want to
      off('amy', .2, [[-1.55, 12.5], [-2.2, 9.0], [-5.6, 3.4], [-7.4, -3.0], [-16.4, -8.4]], 1.22, { look: 'paige', mood: 'smile' }); off('paige', .9, [[-1.1, 13.4], [-1.5, 9.6], [-4.9, 3.2], [-6.7, -3.4], [-15.6, -8.8]], 1.3, { mood: 'rest' });
      off('gus', .4, [[1.9, 10.7], [2.0, 7.8], [5.4, 2.5], [11.6, -5.0], [23.0, -9.1]], 1.3, { look: 'dex', mood: 'laugh' }); off('dex', 1.1, [[2.0, 12.3], [1.9, 11.0], [2.7, 8.4], [6.1, 3.0], [12.2, -4.4], [23.6, -8.5]], 1.4, { look: 'gus', mood: 'laugh' });
      off('ray', 5.2, [[-1.3, 10.4], [1.8, 6.8], [6.0, 1.8], [12.0, -5.2], [23.2, -9.2]], .95, { mood: 'tired' }); hop().then(() => { if (!E.on) return; off('troy', .1, [[.95, 14.45], [1.6, 12.9], [1.4, 11.5], [1.9, 9.0], [6.0, 2.6], [11.8, -4.9], [24.2, -8.9]], 1.3, { mood: 'rest' }); off('mitch', .75, [[1.85, 14.5], [2.4, 12.9], [2.15, 11.2], [2.2, 10.0], [3.0, 8.6], [7.0, 2.9], [12.6, -4.2], [24.0, -8.0]], 1.33, { look: 'troy', mood: 'grin' }); });
      over(5).then(() => { if (!E.on) return; W.full = null; if (W.st.hands) { const { R, ...r } = W.st.hands; W.st.hands = r; } gets('howard', 'horn', megaphone, 'handR', new V3(-.01, -.09, .03), QE(1.35, 0, 0)); W.full = 'R'; });
      // and the one with the guitar makes a small detour
      (async () => { await over(1.2); if (!E.on) return; await G.fitz.does; if (G.fitz.seat) await rise('fitz'); if (!E.on) return; carry(); await walk('fitz', [[2.15, 14.0], [3.25, 13.76], [5.55, 14.45]], { v: 1.15, yaw: toward(5.55, 14.45, ...LAWN) }); if (!E.on) return; see('fitz', 'luke'); see('luke', 'fitz'); G.fitz.mood = 'smile'; G.fitz.act?.does?.([0, 'nod', 1]); await over(1.1); if (!E.on) return; G.luke.mood = 'smile'; await G.luke.does; if (G.luke.seat) await rise('luke'); else if (G.luke.st.take) G.free(G.luke); off('fitz', .1, [[5.0, 11.6], [4.2, 7.4], [1.2, 1.6], [-2.9, -8.6]], 1.15, { mood: 'soft' }); off('luke', .3, [[6.0, 11.6], [5.1, 7.6], [2.0, 1.4], [-2.2, -9.0]], 1.18, { look: 'fitz', mood: 'smile' }); })();
      off('kim', 1.5, [[-8.2, 21.5], [-7.3, 9.5], [-7.4, -2.6], [-20, -7.0], [-29.6, -8.8]], 1.3, { look: 'troy' });
    },
    // he stays until the last one is gone. and then he looks up at the hill, because somebody has to
    looks() { if (!W) return; const p = W.root.position; W.mood = 'serious'; W.st.look = V(.55, -64.9, ground(.55, 64.9) + 1); walk('howard', [], { yaw: toward(p.x, -p.z, .55, -64.9) }); },
    end() { me = null; E.on = false; E.off = false; E.horned = false; W && (W.full = null); },
  });
  return E;
}
