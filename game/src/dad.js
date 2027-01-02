// The man on the couch. He watches his game, he hears more than he lets on, and for one thing he gets up.
import * as THREE from 'three';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const V = (x, y, h) => new THREE.Vector3(x, h, -y);
const COUCH = [-.72, -2.62, .30, 0], TV = V(-.47, -4.25, .76), EAR = V(1.9, -2.3, 1.36), HERE = [.40, 1.05];        // where he sits, what he looks at, where he looks when he listens, where he stands when he comes out
const OUT = [[.15, -3.44], [1.10, -3.28], [1.30, -2.45], [1.14, -1.45], [.52, -.52], [.38, .30], HERE], IN = [[.38, .10], [.52, -.52], [1.14, -1.45], [1.30, -2.45], [1.10, -3.28], [.10, -3.40], [-.72, -3.06]];
// what stands between the porch and the yard and is as tall as a person: a camera must not look at it
const TALL = [[-2.62, 2.96, .11], [-.45, 2.96, .11], [1.75, 2.96, .11], [4.34, 2.96, .11], [-3.0, 3.35, .08], [-3.45, 9.6, .5], [6.75, 10.4, .35]];
export function makeDad(G) {
  const { P, J, ui, S } = G, st = G.st, w = G.wheel, over = G.over, cam = G.cam, D = { busy: false, arm: 0, t: 0 }, him = () => G.dad, HEAD = k => G.HEAD[k] ||= new THREE.Vector3(); G.home = D;
  const sit = ease => G.stay(him(), 'dad_sit', COUCH, { home: true, ease, look: 1 });
  G.atHome = () => { const d = him(); if (!d) return; if (!G.cast.includes(d)) G.cast.push(d); d.root.visible = true; d.mood = 'rest'; d.gy = .30; d.st.busy = true; d.st.look = TV; sit(0); };
  G.leaveHome = () => { const d = him(); if (!d) return; d.root.visible = false; d.root.removeFromParent(); const i = G.cast.indexOf(d); if (i >= 0) G.cast.splice(i, 1); G.dad = null; };
  // ---- by himself. when the crowd goes wild so do his arms, and when something ticks outside he stops and listens
  const yes = { n: 'R', at: { head: [-.25, .37, .07] }, f: [.04, 1, -.04], p: [.10, -.1, 1], grip: 2.3, pole: [-1, -.1, .1], w: 0, too: { n: 'L', at: { head: [.28, .30, .09] }, f: [-.05, 1, .06], p: [-.10, -.1, 1], grip: 2.3, pole: [1, -.1, .1] } };
  G.tasks.add(dt => {
    const d = him(); if (d?.root.visible) { const h = d.b.head.getWorldPosition(HEAD('dad')); h.y += .05; } if (!d || D.busy || !d.root.visible || d.st.take?.n !== 'dad_sit') return; const s = d.st, hears = G.ears?.up > 0 || G.dadTurn > 0, c = hears ? 0 : ss(.3, .8, G.crowd || 0); s.look = hears ? EAR : TV; d.mood = hears ? 'wary' : c > .4 ? 'excited' : 'rest'; D.t = c > .5 ? D.t + dt : 0;
    D.av = (D.av || 0) + (((hears ? 0 : ss(.15, .45, D.t) * (1 - ss(1.9, 2.3, D.t))) - D.arm) * 100 - 20 * (D.av || 0)) * dt; D.arm += D.av * dt; if (D.arm > .004) { const k = Math.exp(-1.3 * D.t) * Math.sin(D.t * 13); yes.w = D.arm; yes.at.head[1] = .37 + .05 * k; yes.too.at.head[1] = .30 + .05 * k; s.reach = yes; } else if (s.reach === yes) s.reach = null;
  });
  // ---- cameras that find their own place. K: where they stand, for where she happens to be
  const K = {}, free = (a, b) => { let m = 9; for (const [x, y, r] of TALL) { const dx = b[0] - a[0], dy = b[1] - a[1], u = cl(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)); m = Math.min(m, Math.hypot(a[0] + dx * u - x, a[1] + dy * u - y) - r); } return m - (a[1] < .25 && (a[0] < .05 || a[0] > .95) ? 9 : 0); };
  const best = (L, to) => L.reduce((a, c) => Math.min(free(c, to), .30) > Math.min(free(a, to), .30) + .02 ? c : a);
  const place = () => {
    const p = [P.pos.x, P.pos.y], l = Math.hypot(HERE[0] - p[0], HERE[1] - p[1]), d = [(HERE[0] - p[0]) / l, (HERE[1] - p[1]) / l], n = [-d[1], d[0]], on = (q, a, b) => [q[0] + d[0] * a + n[0] * b, q[1] + d[1] * a + n[1] * b]; K.p = p; K.d = d; K.l = l;
    const far = a => Math.min(a, l - .9); K.over = best([[1.15, .50], [1.15, -.50], [.95, .62], [.95, -.62], [.8, .8], [.8, -.8]].map(([a, b]) => on(HERE, a, b)), p); K.her = best([[1.95, .35], [1.95, -.35], [1.8, .8], [1.8, -.8], [1.5, 1.2], [1.5, -1.2]].map(([a, b]) => on(p, far(a), b)), p); K.him = best([[-2.1, .55], [-2.1, -.55], [-1.7, .9], [-1.7, -.9], [-1.3, 1.1], [-1.3, -1.1]].map(([a, b]) => on(HERE, a, b)), HERE); K.back = best([[-1.35, .62], [-1.35, -.62], [-1.2, .95], [-1.2, -.95]].map(([a, b]) => on(p, a, b)), HERE);
  };
  const at = V(0, 0, 0), to = V(0, 0, 0), calm = (k, t, dt, up = 0) => { to.copy(HEAD(k)); to.y += up; if (t < .05) at.copy(to); else at.lerp(to, 1 - Math.exp(-2.6 * dt)); return at; }, from = (c, h) => cam.position.set(c[0], h, -c[1]);
  Object.assign(G.views, {
    dadUp: (t, dt, port) => { const h = calm('dad', t, dt, port ? -.22 : -.10); cam.position.set(port ? .86 : .66, 1.22, port ? 4.50 : 4.42); cam.lookAt(port ? mix(h.x, .1, .06) : mix(h.x, .2, .42), h.y, mix(h.z, .6, port ? .05 : .30)); return port ? 58 : 42; },
    dadO: (t, dt, port) => { const h = calm('J', t, dt, -.28), u = ss(0, 6, t); from([mix(K.over[0], HERE[0], .06 * u), mix(K.over[1], HERE[1], .06 * u)], 1.80); cam.lookAt(h.x, h.y, h.z); return port ? 52 : 34; },
    joF: (t, dt, port) => { const h = calm('J', t, dt, port ? -.20 : -.12), u = ss(0, 5, t); from([mix(K.her[0], K.p[0], .10 * u), mix(K.her[1], K.p[1], .10 * u)], 1.47); cam.lookAt(h.x, h.y, h.z); return port ? 44 : 31; },
    joC: (t, dt, port) => { const h = calm('J', t, dt, -.05), u = ss(0, 6, t); from([mix(K.her[0], K.p[0], .30 + .12 * u), mix(K.her[1], K.p[1], .30 + .12 * u)], 1.46); cam.lookAt(h.x, h.y, h.z); return port ? 36 : 25; },
    dadM: (t, dt, port) => { const h = calm('dad', t, dt, port ? -.18 : -.14), u = ss(0, 6, t); from([mix(K.him[0], HERE[0], .08 * u), mix(K.him[1], HERE[1], .08 * u)], 1.50); cam.lookAt(h.x, h.y, h.z); return port ? 44 : 30; },
    joB: (t, dt, port) => { const u = ss(0, 6, t); from(port ? [mix(K.back[0], K.p[0], .30), mix(K.back[1], K.p[1], .30)] : K.back, 1.66 + .05 * u); if (port) { cam.position.x -= K.d[0] * .55; cam.position.z += K.d[1] * .55; } cam.lookAt(mix(K.p[0], HERE[0], .8), 1.20, -mix(K.p[1], HERE[1], .8)); return port ? 52 : 36; },
  });
  const her = () => G.spill(K.p[0] + K.d[0] * 1.5 - K.d[1] * .8, K.p[1] + K.d[1] * 1.5 + K.d[0] * .8, 1.95, .34, [1, .80, .56]), his = () => G.spill(HERE[0] - K.d[0] * 1.5 + .5, HERE[1] - K.d[1] * 1.5, 2.0, .10, [1, .84, .64]), shot = n => { G.cutTo(n); if (n === 'joF' || n === 'joC' || n === 'dadO') her(); else if (n === 'dadM') his(); };
  // ---- and back to his game
  const back = async () => { const d = him(); await G.walkTo('dad', IN, { v: 1.15, yaw: 0 }); d.st.look = TV; await G.play(d, 'dad_down', COUCH, { ease: .4, look: .4 }, t => { if (t > 1.5 && !D.sat) { D.sat = 1; S.hitN(140, 1, .10, .16); S.cloth(.05); } }); sit(.4); D.busy = false; D.sat = 0; };
  // ---- he gets up. there she stands, with a bicycle, at ten at night
  G.atDoor = async tv => {
    const d = him(), L = (x, o = { keep: 1 }) => G.lines(x, o); place(); D.busy = true; G.film(true); w.aside(HERE); P.st.look = V(.35, 0, 1.55); J.mood = 'scared'; G.cut = null;
    if (d) {
      G.spill(-.42, -3.75, 1.0, .55, [.58, .74, 1]); D.arm = 0; d.st.reach = null; d.st.look = EAR; d.mood = 'curious'; shot('dadUp'); let creak = 0; await over(.45); await G.play(d, 'dad_up', COUCH, { ease: .35, look: .35, free: true }, t => { if (!creak && t > 1.25) { creak = 1; S.hitN(160, 1.1, .09, .14); S.cloth(.07); } }); d.st.look = null; const yaw = Math.atan2(K.p[0] - HERE[0], HERE[1] - K.p[1]); G.walkTo('dad', OUT, { v: 1.22, yaw }); await over(1.0);
      // what does one do with one's face
      shot('joF'); d.root.position.set(1.26, .30, 2.1); d.root.rotation.y = 2.9; d.fresh = true; const goes = G.walkTo('dad', OUT.slice(3), { v: 1.15, yaw }); await over(.55); P.st.look = V(-8.9, -2.4, 1.2); await over(.55); J.act.blink(1); P.st.look = V(.35, 0, 1.55); await over(.55); d.st.look = HEAD('J'); P.st.look = HEAD('dad'); shot('dadO'); let board = 0; const h = () => { if (board < 2 && -d.root.position.z > (board ? .75 : .18)) { board++; S.hitN(150, 1.4, .07, .09); S.hitN(900, 2, .02, .05); } }; G.tasks.add(h); await goes; G.tasks.delete(h); await over(.15);
    } else { shot('joF'); await over(.9); }
    J.mood = 'awkward'; G.cut = who => shot(who === 'Dad' ? (d ? 'dadM' : 'joF') : 'joF'); if (d) { G.cut = null; } await L([['Dad', 'Jo? What are you doing out here?', 'curious']]); G.cut = who => shot(who === 'Dad' && d ? 'dadM' : 'joF'); shot('joF'); await over(.35);
    const k = await ui.choose(['Putting my bike away.', "I couldn't sleep."]); st.told_dad = k; if (d) d.mood = k ? 'soft' : 'rest';
    await L(k === 0 ? [['Josie', 'Putting my bike away.', 'awkward'], ['Dad', "Huh. Good. …Get the gate while you're at it.", 'smile']] : [['Josie', "I couldn't sleep.", 'awkward'], ['Dad', 'Yeah. Me neither. …Five minutes. And get the gate, would you?', 'soft']]);
    await over(.35); await L([['Josie', 'Night, Dad.', 'soft']]); G.cut = null; let home = null; if (d) { d.st.look = null; shot('joB'); G.spill(0, 50, 0, 0); J.mood = 'wistful'; await over(.55); home = back(); await over(2.7); } tv?.(1); J.mood = 'sad'; P.st.look = d ? V(.3, -1, 1.5) : null; shot('joC'); await over(.5); await L([['', "He believed me. …That's worse.", 'sad']]); await over(.35);
    ui.hush(); G.film(false); G.spill(0, 50, 0, 0); G.cine = null; P.st.look = null; J.mood = 'rest'; w.aside(null); P.cy = w.yaw; P.cp = .06; P.camera(.1, true); await over(.6); if (!d) D.busy = false;
  };
  // ---- she has a look at him. nobody else does, these days
  Object.assign(G.views, {
    watch1: (t, dt, port) => { const u = ss(0, 9, t); cam.position.set(1.02 - .10 * u, 1.60, -2.55 + .22 * u); cam.lookAt(-.34, 1.28, 2.2); return port ? 50 : 36; },
    watch2: (t, dt, port) => { const u = ss(0, 8, t); cam.position.set(port ? .42 : .50, 1.30, 4.30 - .12 * u); cam.lookAt(port ? -.25 : -.30, 1.34, 1.0); return port ? 56 : 38; },
  });
  G.watchDad = async () => {
    if (!him()) { P.locked = true; P.face(-.2, -2); await G.lines([['', "Tigers, bottom of the ninth. He won't blink till it's over.", 'curious'], ['', '…He looks kind of small from out here.', 'wistful']]); P.locked = false; return; }
    G.busy++; P.locked = true; G.film(true); P.st.look = HEAD('dad'); await new Promise(ok => { P.auto = { x: .22, y: 1.38, t: 3, done: ok }; }); P.want = 0; G.cutTo('watch1'); J.mood = 'curious'; await over(.5); await G.lines([['', "Tigers, bottom of the ninth. He won't blink till it's over.", 'curious']], { keep: 1 }); await over(.25);
    G.spill(-.42, -3.8, 1.0, .5, [.58, .74, 1]); G.cutTo('watch2'); J.mood = 'wistful'; await over(.7); await G.lines([['', '…He looks kind of small from out here.', 'wistful']], { keep: 1 }); await over(.8); G.spill(0, 50, 0, 0); G.film(false); G.cine = null; P.st.look = null; J.mood = 'rest'; P.cy = 0; P.camera(.1, true); P.locked = false; G.busy--;
  };
  return G;
}
