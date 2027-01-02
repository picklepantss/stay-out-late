// What happens in the yard, and at the corner, on the first night. Lines are ['who', 'what', mood]; '' is Josie thinking.
import * as THREE from 'three';
import { $ } from './ui.js';
import { gate, OPEN } from './player.js'; import { level } from './world.js';
import { prefetch } from './birch.js';
import { lasts } from './moves.js'; import { direct } from './acts.js'; import { wordAt } from './face.js';
// waiting stands still while nobody is looking at the page
const due = new Set(); let still = false; const arm = w => { w.t = performance.now(); w.id = setTimeout(() => { due.delete(w); w.r(); }, w.ms); };
const wait = s => new Promise(r => { const w = { ms: s * 1000, r }; due.add(w); if (!still) arm(w); });
export function hold(on) { if (on === still) return; still = on; for (const w of due) if (on) { clearTimeout(w.id); w.ms = Math.max(0, w.ms - (performance.now() - w.t)); } else arm(w); }
export function makeStory(G) {
  const { P, J, ui, I, S, W } = G, st = G.st = { step: 'title', called: false, looked: null, seen: {}, dad: 0, beam: 0 };
  // what the night does not forget from one chapter to the next. wherever somebody comes back to, this comes back with them
  const KEEP = ['looked', 'shut', 'dell', 'told', 'won', 'caught', 'porch']; G.memory = () => Object.fromEntries(KEEP.filter(k => st[k] != null).map(k => [k, st[k]])); G.recall = s => { for (const k of KEEP) if (s?.[k] != null) st[k] = s[k]; };
  // p: where the words float (x, y, height). r: how close. at: where she turns to
  const V3 = (x, h, z) => new THREE.Vector3(x, h, z), T = {
    pool: { p: [2.3, 7.2, .55], r: 1.7, name: 'paddling pool', verb: 'Look', lines: [['', 'Dad still fills it up every June.', 'smile'], ['', "Nobody in this family has fit in it since 1982."]] },
    tree: { p: [6.75, 10.4, 2.1], r: 2.6, name: 'treehouse', verb: 'Look', lines: [['', 'Tess and I swore a blood oath up there.', 'wistful'], ['', 'It was ketchup. But we meant it.', 'smile']] },
    zap: { p: [-2.62, 3.35, 1.75], r: 1.6, name: 'bug zapper', verb: 'Look', lines: [['', 'Bzzt. The sound of summer.', 'curious']] },
    dad: { p: [-.2, .1, 1.95], r: 2.2, name: 'Dad', verb: 'Watch', act: () => G.watchDad() },
    wash: { p: [8.7, 4.6, 1.75], r: 2.0, name: 'laundry', verb: 'Smell', lines: [['', 'Mom forgot the sheets again.'], ['', 'Good. They smell like outside.', 'smile']] },
    flam: { p: [-9.9, 12.9, 1.05], r: 1.9, name: 'flamingos', verb: 'Look', lines: [['', "Grandma's. Tess named them Cagney and Lacey.", 'smile']] },
    gnome: { p: [-5.95, .6, .72], r: 1.7, name: 'gnome', verb: 'Look', lines: [['', 'Hey, creep.', 'curious'], ['', '…Wait. Was he always facing this way?', 'wary']] },
    room: { p: [-4.05, .2, 3.3], r: 3.4, name: 'my room', verb: 'Look up', lines: [['', "Lights on, radio low, pillow under the blanket."], ['', 'As far as anyone knows, I am asleep.', 'smile']] },
    peek: { p: [-2.25, 16.9, 1.3], r: 1.6, name: 'missing board', verb: 'Peek', act: peek },
    swing: { p: [-3.45, 9.6, 1.25], r: 1.7, name: 'swing', verb: 'Sit', act: sit },
    gate: { p: [-8.75, -2.5, 1.35], r: 1.5, name: 'gate', verb: 'Open', act: opengate },
    car: { p: [-8.3, -6.7, 1.2], r: 1.6, name: "Mom's wagon", verb: 'Look', lines: [['', 'There are fries under that seat from before I was born.', 'smile']] },
    porch: { p: [-8.3, -30.6, 1.9], r: 2.4, name: 'Marlow House', verb: 'Look', lines: [['', 'Mrs. Marlow leaves every single light on, all night.', 'curious'], ['', "Mom says she's scared of the dark. I think she's waiting for somebody.", 'wistful']] },
    neon: { p: [10.6, -30.9, 1.6], r: 2.3, name: "Dell's", verb: 'Look', lines: [['', 'The sign says OPEN. The door says closed Sundays. Dell says ask him tomorrow.', 'smile']] },
    mail: { p: [-5.75, -28.3, 1.45], r: 1.5, name: 'mailbox', verb: 'Look', lines: [['', 'I mailed one letter in this. I tried to fish it back out for an hour.', 'smile'], ['', 'Never got an answer, so. It worked, I guess.', 'wistful']] },
    corner: { p: [5.05, -28.2, 1.8], r: 1.6, name: 'Maple and 3rd', verb: 'Look', lines: [['', 'Left is school. Right is everywhere else.', 'curious']] },
    bike: { p: [1.0, 3.45, 1.15], s: [.75, 3.9], r: 1.5, name: 'my bike', verb: 'Take', act: leave },
  };
  // she lifts the latch and gives the gate a push: as long as her hand is on it it gets faster, then it goes on by itself and comes to rest. her side of it was fitted to this (art/moves/t_yard.py)
  const swung = t => { const u = Math.min(1, Math.max(0, (t - .98) / .72)), w = .68 / .72, T = 2.16 / w, v = Math.min(T, Math.max(0, t - 1.70)); return .34 * u * u + w * v - w * v * v / (2 * T); };
  async function opengate() {
    P.locked = true; G.busy++; await new Promise(ok => { P.auto = { x: -8.33, y: -2.08, t: 4, done: ok }; }); P.want = 0; P.st.look = G.at([-8.3, -2.6, .95]); await over(.5); if (!st.seen.gate) await lines([['', 'It squeaks. I oiled it Tuesday. I plan ahead.', 'smile']], { keep: 1 }); st.seen.gate = 1; P.st.busy = true;
    const g = G.W.node.gate, at = (t, s, f) => { if (s <= t && s > at.t) f(); }; at.t = -1; const turn = over(4.1, (u, dt) => { const t = u * 4.1; G.gate = g.rotation.y = -swung(t); at(t, .80, () => S.latch()); at(t, .98, () => { gate.open = true; J.mood = 'wince'; S.creak(1, .5); }); at(t, 1.72, () => S.creak(-1, .35)); at(t, 3.6, () => S.hitN(420, 2, .08, .06)); at.t = t; });
    await G.play(J, 'josie_gate', [-8.33, -2.08, undefined, 0], { to: 2.95, look: 0, free: true }, t => { if (t > 1.9) P.st.look = null; }); J.mood = 'rest'; P.st.busy = false; P.locked = false; G.busy--; delete T.gate; ui.untag?.('gate'); if (!st.called) left = Math.min(left, 6); await turn;
  }
  const over = (T, f = () => { }) => new Promise(ok => { let t = 0; const h = dt => { t += dt; f(Math.min(1, t / T), dt); if (t >= T) { G.tasks.delete(h); ok(); } }; G.tasks.add(h); });
  G.things = T; G.wait = wait; G.over = over;
  // puts a line on the screen and lets it be heard. the words stay up for as long as the voice does
  const say = (who, tx, dur) => { const d = S.speak(who, tx); ui.say(who, tx, d ? Math.max(1.4, d + .5) : dur); act(who, tx, d); return d; };
  // everybody plays their part in it: the one who says it, and the ones who hear it
  function act(who, tx, d) {
    const v = S.list?.[who + '|' + tx]; for (const c of [J, ...G.cast]) c.act?.hush(); if (!v) return; const n = v[0], len = d || v[1], cue = direct(n, wordAt), me = !who ? J : who === 'Josie' ? J : G.cast.find(c => c.name === who && c.root.visible); if (me) { if (who) me.act.say(n, cue.own, len); else { me.act.react(cue.own); me.act.muse = true; } }
    for (const k in cue.other) { const c = k === 'Josie' ? J : G.cast.find(c => c.name === k); if (c && c !== me) c.act.react(cue.other[k]); }
  }
  ui.onhush = () => S.quiet();
  G.say = say;
  async function lines(L, o = {}) {
    G.busy++; for (const [who, tx, mood] of L) { const far = S.way(who) === 'radio', g = who === 'Josie' || !who ? J : G.cast.find(c => c.name === who) || (far ? J : null); G.cut?.(who); if (mood && g) g.mood = mood; const d = say(who, tx); if (g && who && !far) g.talk = d || Math.min(3, tx.length * .055); if (far) { S.squelch(true); if (!d) S.garble(tx); } I.hit.skip = I.hit.act = false; let t = 0; await new Promise(ok => { G.onframe = dt => { t += dt; if (t > ui.until || (t > .35 && (I.hit.skip || I.hit.act))) { G.onframe = null; I.hit.skip = I.hit.act = false; ok(); } }; }); if (far) S.squelch(false); if (g) g.talk = 0; await wait(.12); }
    ui.hush(); G.busy--; if (!o.keep) J.mood = 'rest';
  }
  G.lines = lines;
  async function look(k) { const t = G.things[k]; if (t.act) return t.act(); P.locked = true; P.face(t.p[0], t.p[1]); P.st.look = G.at(t.p); await lines(st.seen[k] && t.lines.length > 1 ? t.lines.slice(-1) : t.lines); st.seen[k] = 1; P.st.look = null; P.locked = false; }
  G.interact = look;
  // ---- the beginning
  G.begin = async () => {
    st.step = 'intro'; $('title').classList.add('gone'); G.fade = 0; S.music(.0, false); await wait(.7); $('card').innerHTML = 'Friday, June 23, 1989<br><small>9:52 at night</small>'; $('card').className = 'on'; await wait(.5); G.cine = null; P.pos.x = 2.92; P.pos.y = .62; P.yaw = Math.PI; P.cy = Math.PI + .36; P.cp = .06; P.camera(.1, true); await wait(1.7); S.hitN(900, 4, .2, .08); $('card').className = ''; await wait(.35); G.fade = 1; P.locked = true; await wait(.5);
    P.auto = { x: 2.85, y: 2.3, t: 3 }; await wait(1.6);
    // and round to where the boards end and the yard begins: whoever simply goes forward goes down into it
    const side = P.cy; over(3.2, u => { P.cy = side + (3.5 - side) * (u * u * (3 - 2 * u)); P.cyv = 0; }); P.face(1.9, 6); await lines([['', 'Okay. Nobody heard that.', 'wary']]); P.locked = false; st.step = 'walk'; S.music(.13, false); help(true); soon(24);
  };
  G.resume = s => { if (s.at) { $('title').classList.add('gone'); addEventListener('pointerdown', () => S.start(), { once: true }); return s.at === 'dell' ? G.toDell(s) : s.at === 'road' ? G.toRoad(s) : s.at === 'camp' ? G.toCamp(s) : G.toBirch(s); } $('title').classList.add('gone'); G.cine = null; Object.assign(P, { yaw: s.yaw ?? 0, cy: s.cy ?? s.yaw ?? 0 }); P.pos = { x: s.x, y: s.y }; if (s.gate) { G.gate = OPEN; gate.open = true; delete T.gate; } st.called = s.called; st.looked = s.looked; Object.assign(st, { shut: s.shut, saw: s.saw, asked: s.asked, night: s.night }); st.step = s.called ? 'bike' : 'walk'; T.bike.guide = s.called; G.fade = 1; P.locked = false; I.free = true; P.camera(.1, true); if (!s.called) soon(6); if (s.wheel) G.again(s); addEventListener('pointerdown', () => S.start(), { once: true }); };
  const help = on => { $('help').textContent = I.mode === 'touch' ? 'left thumb to walk · right thumb to look' : I.mode === 'pad' ? 'left stick to walk · right stick to look' : 'W A S D to walk · mouse to look · Shift to run'; $('help').className = on ? 'on' : ''; if (on) setTimeout(() => $('help').className = '', 7500); };
  // first the yard is hers. Tess calls when she has been about for a while, or has had a look at a few things, or wants to be off
  let left = 0; const soon = s => { left = s; const n = Object.keys(st.seen).length, h = dt => { left -= dt * (1 + 1.2 * (Object.keys(st.seen).length - n)); if (left < 0) { G.tasks.delete(h); call(); } }; G.tasks.add(h); };
  // ---- Tess. Josie takes the radio as far away from that open door as she gets
  const SPOT = { x: .3, y: 9.9 }, by = (a, b, f, c, d, fp, dr = [0, 0, 0], T = 10) => (t, dt, port) => { const u = Math.min(1, t / T), e = u * u * (3 - 2 * u), p = port ? c : a, q = port ? d : b; G.cam.position.set(SPOT.x + p[0] + dr[0] * e, p[2] + dr[2] * e, -(SPOT.y + p[1] + dr[1] * e)); G.cam.lookAt(SPOT.x + q[0], q[2], -(SPOT.y + q[1])); return port ? fp : f; };
  // her head may wander, but not out of the picture. how far out its middle may get, to the left and to the right (1 is the edge), and the same on a phone
  const keep = (f, lo, hi, plo, phi) => { let y = 0; const v = new THREE.Vector3(); return (t, dt, port) => { const fov = f(t, dt, port), c = G.cam, h = Math.tan(fov * Math.PI / 360) * c.aspect; c.updateMatrixWorld(); J.b.head.getWorldPosition(v); v.y += .07; c.worldToLocal(v); const a = Math.atan2(v.x, -v.z), A = Math.atan(h * (port ? plo : lo)), B = Math.atan(h * (port ? phi : hi)), e = a > B ? a - B : a < A ? a - A : 0; y = t < .05 ? e : y + (e - y) * (1 - Math.exp(-4.5 * dt)); c.rotateY(-y); return fov; }; };
  Object.assign(G.views, {
    fence1: (t, dt, port) => { const u = Math.min(1, t / 3.2), e = u * u * (3 - 2 * u); G.cam.position.set(-.98 - .22 * e, 1.66, -15.55 - .35 * e); G.cam.lookAt(-2.75, 1.44, -17.35); return port ? 56 : 40; },
    fence2: (t, dt, port) => { const s = (a, b) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); }, y = 16.90 + .09 * s(0, 1.3) + .62 * s(1.0, 3.3), a = s(1.9, 4.2), z = s(3.5, 12); G.cam.position.set(GAP + Math.sin(t * .7) * .008, 1.50 + Math.sin(t * .9) * .006, -y - .5 * z); G.cam.lookAt(-3.4 - (port ? 18 : 16.5) * a, 1.55 + (port ? .9 : .45 + .3 * z) * a, -23 + (port ? 4.1 : 3.0) * a + (port ? 0 : .7 * z)); return port ? 60 - 16 * z : 50 - 6 * a - 13 * z; },
    fence3: (t, dt, port) => { const u = Math.min(1, t / 3); G.cam.position.set(-2.32, 1.50, -18.35 + .10 * u); G.cam.lookAt(GAP, 1.505, -16.9); return port ? 30 : 21; },
    callW: by([1.35, 2.5, 1.30], [-.45, -1.2, 1.35], 40, [.75, 2.9, 1.35], [-.10, -1.2, 1.42], 54, [-.22, -.12, .02]), callC: keep(by([-.45, 1.18, 1.52], [.05, -.05, 1.475], 31, [-.36, 1.5, 1.54], [.04, -.05, 1.40], 40, [.03, -.10, 0]), -.34, .30, -.14, .22), callP: keep(by([-.30, 1.12, 1.37], [.03, -.05, 1.485], 28, [-.24, 1.38, 1.38], [.03, -.05, 1.43], 38, [.05, -.24, .01], 7), -.30, .30, -.14, .18),
    callD: keep(by([.60, 1.02, 1.50], [-.62, -4, 1.33], 25, [.30, 1.05, 1.52], [-.28, -4, 1.28], 42, [-.03, .02, 0]), -1, .56, -1, .26), callB: by([-.95, -1.7, 1.38], [.06, .3, 1.22], 34, [-.75, -1.9, 1.45], [.02, .3, 1.20], 46, [.10, .14, 0]), callL: keep(by([-.8, 1.5, .98], [.08, -.2, 1.47], 35, [-.6, 1.9, 1.05], [.02, -.2, 1.45], 46, [.04, -.05, 0]), -.5, .4, -.24, .24)
  });
  const shot = n => { if (G.cine !== n) { G.cine = n; G.cineT = 0; } }, film = on => document.body.classList.toggle('film', on);
  async function call() {
    while (G.busy || P.auto || P.locked || G.swing.on) await wait(.3); st.ring = true; const hail = () => { S.squelch(true); if (!S.speak('Tess', 'Josie? Come in. Over.', true)) S.garble('Josie come in over'); }; hail(); ui.note(''); $('ring2').classList.add('on'); let t = 0; await new Promise(ok => { G.answer = () => { G.answer = null; ok(); }; const f = () => { if (!G.answer) return; t++; if (t % 5 === 0) hail(); if (t > 16) G.answer(); else wait(1).then(f); }; wait(1).then(f); });
    $('ring2').classList.remove('on'); st.ring = false; while (G.busy) await wait(.1); P.locked = true; P.want = null; P.st.look = null; G.busy++; SPOT.x = .3; SPOT.y = P.pos.y > 13.2 ? 14.1 : 9.9; J.mood = 'awkward';
    if (Math.hypot(P.pos.x - SPOT.x, P.pos.y - SPOT.y) > .5) await new Promise(ok => { P.auto = { x: SPOT.x, y: SPOT.y, t: 6, v: 2.5, done: ok }; }); P.want = Math.PI; await wait(.55); G.busy--; P.st.busy = true;
    // she may have been running, or have one foot on a step
    const still = async () => { for (let i = 0; i < 60 && (P.auto || P.v > .2); i++) await wait(.03); }; await still(); { const f = P.flat(); if (f) { P.auto = { x: f[0], y: f[1], t: 1.5 }; await wait(.1); await still(); await wait(.2); } }
    // out of her back pocket, a look at it, and up to her mouth ; and it stays there as long as they talk
    const at = [P.pos.x, P.pos.y, undefined, P.yaw], o = { look: 0, home: true }; SPOT.x = at[0]; SPOT.y = at[1]; film(true); shot('callW'); G.spill(SPOT.x - .5, SPOT.y + 1.0, 1.9, .30, [1, .82, .62]); G.play(J, 'josie_call', at, o, t => { J.walkie.visible = t > .42; }).then(() => G.stay(J, 'josie_talk', at, { ...o, ease: .3 })); await wait(1.05);
    await lines([['Tess', 'Josie. Josie, come in. Over.']], { keep: 1 }); J.mood = 'smile'; shot('callC'); let k = await ui.choose(["I'm here. Over.", 'Who is this? This is a secure line.']); 
    if (k === 0) await lines([['Josie', "I'm here. Over.", 'smile'], ['Tess', 'You took forever. Are you out?']], { keep: 1 }); else await lines([['Josie', 'Who is this? This is a secure line.', 'smile'], ['Tess', "It's the only other person on earth with one of these, dummy."], ['Tess', 'Are you out?']], { keep: 1 });
    shot('callD'); { const back = V3(SPOT.x + 3.2, 1.25, -SPOT.y + .7); over(3.2, u => { const k = P.st.take; if (k) k.look = .85 * s3(.0, .10, u) * (1 - s3(.72, .95, u)); P.st.look = u < .80 ? back : null; }); } await lines([['Josie', "I'm in the yard. Dad's watching the game.", 'rest']], { keep: 1 }); P.st.look = null; await wait(.3); await lines([['Tess', 'Okay. Did you bring it?']], { keep: 1 }); shot('callB'); await wait(.35); await lines([['Josie', "It's in my backpack.", 'curious']], { keep: 1 }); await wait(.5); shot('callP'); await lines([['Tess', '…Did you look at it?']], { keep: 1 }); J.mood = 'wary'; await wait(.7); k = await ui.choose(['No. You told me not to.', 'Maybe a little.']); st.looked = k;
    if (k === 0) await lines([['Josie', 'No. You told me not to.', 'rest'], ['Tess', 'Good. …Thanks, Jo.']], { keep: 1 }); else await lines([['Josie', 'Maybe a little.', 'wary'], ['Tess', '…'], ['Tess', "Then you know why I couldn't say it on the phone."]], { keep: 1 });
    ui.remember(k ? 'Tess knows you looked.' : 'Tess trusts you.'); await wait(.8); shot('callL'); await lines([['Tess', "My house. Ten minutes. Don't knock. And don't let your dad hear the bike."], ['Josie', 'Over and out.', 'smile']]);
    await G.play(J, 'josie_away', at, { ...o, to: 2.15, free: true }, t => { J.walkie.visible = t < 1.6; }); G.spill(0, 50, 0, 0); film(false); G.cine = null; P.cy = .25; P.cp = .05; P.yaw = Math.PI; P.camera(.1, true); P.face(.6, 3.5); P.st.busy = false; P.locked = false; st.called = true; st.step = 'bike'; T.bike.guide = true; prefetch(); ui.note('Get my bike. It would be right outside Dad\'s door.'); S.music(.17, false);
  }
  // ---- the swing. she takes hold of the chains, sits down, pushes herself back with her feet and lets go. how it hangs while her hands or feet have it: the same as in art/moves/t_swing.py
  const SX = -3.45, SY = 9.6, AT = [SX, SY, 0, Math.PI], W0 = Math.sqrt(9.81 / 2.05), s3 = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); }, OFF = 3.45, LETS = 1.28;
  const sitting = t => t < OFF ? .06 * s3(.80, 1.15, t) - .06 * s3(1.25, 2, t) - .11 * s3(2.62, OFF, t) : -.11 * Math.cos(W0 * (t - OFF)), rising = t => .05 * s3(.75, 1.2, t), hangs = (a, v = 0) => { const s = G.swing; s.a = a; s.v = v; G.W.node.swingB.rotation.x = a; };
  async function sit() {
    P.locked = true; G.busy++; const q = P.pos.x > SX ? 1 : -1;
    // she comes up to it from the side, so that a quarter turn is enough to have her back to the seat
    await new Promise(ok => { P.auto = { x: SX, y: SY + .28, t: 5, done: ok, into: true, way: [...(level().solid?.way(P.pos.x, P.pos.y, SX + q * .95, SY + .40) || [[SX + q * .95, SY + .40]]), [SX, SY + .28]] }; }); P.noclip = true; P.want = Math.PI; await wait(.95); const sw = G.swing, a = sw.a; sw.on = sw.hand = true; P.st.busy = true; G.cine = 'swing'; G.cineT = 0; S.music(.30, true); J.mood = 'wistful'; document.body.classList.add('film'); st.sat = (st.sat || 0) + 1;
    await G.play(J, 'josie_sit', AT, { look: .25 }, t => hangs(sitting(t) + a * (1 - s3(0, .7, t)), t > OFF ? .11 * W0 * Math.sin(W0 * (t - OFF)) : 0)); sw.hand = false;
    // and now it swings by itself: where it is says what she does
    G.stay(J, 'josie_swing', AT, { look: .7, ease: .3 }, (q, K) => { K.top = 2.32; K.tilt = -sw.a; K.t = ((Math.atan2(sw.v / W0, -sw.a) / (2 * Math.PI) + 1) % 1) * lasts('josie_swing'); }); G.busy--; await wait(.8);
    const L = st.sat > 1 ? [['', 'One more minute.', 'wistful']] : [['', 'I used to think if you went high enough, you could go all the way around.', 'wistful'], ['', 'And come down somewhere else.', 'wistful']]; for (const l of L) { if (!G.swing.on) break; const d = say('', l[1], 4.2); J.mood = l[2]; await wait(d ? Math.max(2.4, d + .6) : 4.4); ui.hush(); await wait(1.2); }
    if (st.sat === 1 && G.swing.on) { await wait(5); if (!G.swing.on) return; st.beam = .001; await wait(3.0); if (G.swing.on) { say('', '…Is somebody back there?', 3); J.mood = 'wary'; await wait(3.4); ui.hush(); await wait(3.6); if (G.swing.on) { { const d = say('', 'Who walks down the alley with a flashlight at ten at night?', 3.6); J.mood = 'curious'; await wait(Math.max(3.8, d + .5)); } ui.hush(); J.mood = 'rest'; } } }
  }
  G.stand = async () => {
    const sw = G.swing; if (!sw.on || sw.hand || G.busy) return; G.busy++; ui.hush(); sw.stop = true; let n = 0; while ((Math.abs(sw.a) > .05 || Math.abs(sw.v) > .14) && n++ < 26) await wait(.1); const a = sw.a; sw.hand = true; J.mood = 'rest';
    await G.play(J, 'josie_up', AT, { to: 2.1, look: .3, free: true, ease: .5 }, t => { if (t < LETS) hangs(rising(t) + a * (1 - s3(0, .5, t))); else if (sw.hand) { sw.hand = sw.on = sw.stop = false; } });
    G.cine = null; P.cy = Math.PI + .5; P.cp = .08; P.camera(.1, true); P.noclip = false; P.auto = { x: SX, y: 10.75, t: 2 }; document.body.classList.remove('film'); S.music(st.called ? .17 : .13, false); await wait(.9); P.st.busy = false; P.locked = false; G.busy--;
  };
  // ---- the hole in the fence
  // she goes right up to it, a hand on the board on either side, and looks; we go through with her. far out at the foot of the screen there is a light. then there isn't
  const GAP = -2.172, palms = k => { const q = P.st, at = (n, x, h) => { const s = V3(x, h, -17.13).sub(V3(P.pos.x, P.y, -P.pos.y)); return { p: [-s.x, s.y - .07, -s.z - .035], q: J.palm(n, [n === 'L' ? .10 : -.10, 1, .12], [0, -.08, 1]), pole: [n === 'L' ? .7 : -.7, -.9, -.2], grip: .25, k: 3 }; }; q.hands = k ? { L: at('L', GAP - .19, 1.40), R: at('R', GAP + .20, 1.34) } : null; };
  async function peek() {
    P.locked = true; G.busy++; await new Promise(ok => { P.auto = { x: GAP, y: 16.35, t: 4, done: ok }; }); P.want = Math.PI; await wait(.45); film(true); shot('fence1'); P.noclip = true; G.spill(-1.2, 15.6, 2.1, .34, [.84, .90, 1]); await over(.25); palms(1); const y0 = P.pos.y, hold = dt => { palms(1); }; G.tasks.add(hold); P.st.look = V3(-9, 1.6, -24); await over(1.0, u => { P.pos.y = y0 + (16.72 - y0) * u * u * (3 - 2 * u); P.st.lean = .16 * u; }); await over(.7);
    const far = (t => dt => { t += dt; const x = -86 + 5 * Math.sin(t * .42) + 1.2 * Math.sin(t * 1.9), on = Math.min(1, t / .8) * (t > 7.2 ? 0 : 1) * (.75 + .25 * Math.sin(t * 7) * Math.sin(t * 3.1)); G.beam.visible = on > .02; G.beam.position.set(x, 1.5 + .25 * Math.sin(t * 2.3), -16.5); G.beam.scale.set(1.5, 1.5, 1); G.beam.material.opacity = on * .8; })(0); 
    J.body.visible = J.root.visible = false; shot('fence2'); await wait(1.0); G.busy--; await lines([['', 'The alley goes all the way out to the old drive-in.', 'curious']], { keep: 1 }); if (!st.beam) G.tasks.add(far); await wait(.9); await lines([['', st.beamDone ? "Whoever it was, that's where they were headed." : 'It closed when I was ten. Nobody goes there.']], { keep: 1 }); await wait(1.5); G.busy++; J.root.visible = J.body.visible = true; J.mood = 'wary'; shot('fence3'); await over(2.3); G.tasks.delete(far); G.tasks.delete(hold); if (!st.beam) G.beam.visible = false; G.beam.scale.set(.62, .62, 1);
    P.st.look = null; palms(0); film(false); G.cine = null; P.cy = Math.PI - .35; P.camera(.1, true); await over(.8, u => { P.pos.y = 16.72 + (16.05 - 16.72) * u * u * (3 - 2 * u); P.st.lean = .16 * (1 - u); }); P.st.lean = 0; G.spill(0, 50, 0, 0); P.noclip = false; J.mood = 'rest'; P.locked = false; G.busy--; st.seen.peek = 1;
  }
  // ---- if she runs past the glass door
  G.dadHears = async () => { if (st.dad > 1 || st.dadBusy || G.busy) return; st.dad++; st.dadBusy = true; P.locked = true; G.dadTurn = 1; await lines([['Dad', st.dad === 1 ? 'Jo? That you?' : 'Hello?', 'wary']], { keep: 1 }); await wait(1.1); G.dadTurn = 0; await lines([['', st.dad === 1 ? '…Walk. Walk like a normal person.' : "Raccoon, Dad. It's a raccoon.", 'wary']]); P.locked = false; await wait(5); st.dadBusy = false; };
  // ---- and away
  async function leave() {
    if (!st.called) { P.locked = true; P.face(.9, 3.5); await lines([['', "Not yet. Tess said she'd call first."]]); P.locked = false; left = Math.min(left, 1.2); return; }
    return G.quiet();
  }
  $('stay').addEventListener('click', e => { e.stopPropagation(); $('end').classList.remove('on'); I.free = true; G.toCamp({}); });
  return G;
}
