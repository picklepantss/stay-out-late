// What happens in the yard, and at the corner, on the first night. Lines are ['who', 'what', mood]; '' is Josie thinking.
import * as THREE from 'three';
import { $ } from './ui.js';
import { gate, OPEN } from './player.js';
import { prefetch } from './birch.js';
import { direct } from './acts.js'; import { wordAt } from './face.js';
const wait = s => new Promise(r => setTimeout(r, s * 1000));
export function makeStory(G) {
  const { P, J, ui, I, S, W } = G, st = G.st = { step: 'title', called: false, looked: null, seen: {}, dad: 0, beam: 0 };
  // p: where the words float (x, y, height). r: how close. at: where she turns to
  const T = {
    pool: { p: [2.3, 7.2, .55], r: 1.7, name: 'paddling pool', verb: 'Look', lines: [['', 'Dad still fills it up every June.', 'smile'], ['', "Nobody in this family has fit in it since 1982."]] },
    tree: { p: [6.75, 10.4, 2.1], r: 2.6, name: 'treehouse', verb: 'Look', lines: [['', 'Tess and I swore a blood oath up there.', 'wistful'], ['', 'It was ketchup. But we meant it.', 'smile']] },
    zap: { p: [-2.62, 3.35, 1.75], r: 1.6, name: 'bug zapper', verb: 'Look', lines: [['', 'Bzzt. The sound of summer.', 'curious']] },
    dad: { p: [-.2, .1, 1.95], r: 2.2, name: 'Dad', verb: 'Watch', lines: [['', "Tigers, bottom of the ninth. He won't blink till it's over.", 'curious'], ['', '…He looks kind of small from out here.', 'wistful']] },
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
    bike: { p: [-7.0, -1.55, 1.25], r: 1.7, name: 'my bike', verb: 'Take', act: leave },
  };
  // she stands by the latch, lifts it and gives the gate a push, and it goes round by itself: away from her, and squeaking
  const LATCH = new THREE.Vector3(1.10, 1.03, -.05), PALM = (a, b = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(a, b, -1.35, 'ZYX'));
  async function opengate() {
    P.locked = true; G.busy++; await new Promise(ok => { P.auto = { x: -8.14, y: -2.12, t: 4, done: ok }; }); P.want = -.12; P.st.look = G.at([-8.3, -2.6, .95]); await over(.35); if (!st.seen.gate) await lines([['', 'It squeaks. I oiled it Tuesday. I plan ahead.', 'smile']], { keep: 1 }); st.seen.gate = 1; P.st.busy = true;
    const g = G.W.node.gate, v = new THREE.Vector3(), hand = { R: { p: [0, 0, 0], q: PALM(-1.35), pole: [-.8, -.8, -.2], grip: 1.7, k: 5 } }, hold = () => { v.copy(LATCH); g.localToWorld(v); J.root.worldToLocal(v); hand.R.p = [v.x, v.y + .035, v.z - .085]; }; G.tasks.add(hold); hold(); P.st.hands = hand; await over(.62); S.latch(); hand.R.grip = 1.1; await over(.16);
    gate.open = true; S.creak(1, .5); await over(2.1, (u, dt) => { const a = u * u * (3 - 2 * u); G.gate = OPEN * (1 - Math.pow(1 - a, 1.25)); if (G.gate < -.34 && P.st.hands) { P.st.hands = null; G.tasks.delete(hold); S.creak(-1, .35); J.mood = 'wince'; } if (u > .5) P.st.look = null; }); S.hitN(420, 2, .10, .06);
    J.mood = 'rest'; P.st.busy = false; P.locked = false; G.busy--; delete T.gate; ui.untag?.('gate');
  }
  const over = (T, f = () => { }) => new Promise(ok => { let t = 0; const h = dt => { t += dt; f(Math.min(1, t / T), dt); if (t >= T) { G.tasks.delete(h); ok(); } }; G.tasks.add(h); });
  G.things = T; G.wait = wait;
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
    G.busy++; for (const [who, tx, mood] of L) { const far = who === 'Tess' && !G.T, g = who === 'Josie' || !who ? J : G.cast.find(c => c.name === who) || (far ? J : null); G.cut?.(who); if (mood && g) g.mood = mood; const d = say(who, tx); if (g && who && !far) g.talk = d || Math.min(3, tx.length * .055); if (far) { S.squelch(true); if (!d) S.garble(tx); } I.hit.skip = I.hit.act = false; let t = 0; await new Promise(ok => { G.onframe = dt => { t += dt; if (t > ui.until || (t > .35 && (I.hit.skip || I.hit.act))) { G.onframe = null; I.hit.skip = I.hit.act = false; ok(); } }; }); if (far) S.squelch(false); if (g) g.talk = 0; await wait(.12); }
    ui.hush(); G.busy--; if (!o.keep) J.mood = 'rest';
  }
  G.lines = lines;
  async function look(k) { const t = G.things[k]; if (t.act) return t.act(); P.locked = true; P.face(t.p[0], t.p[1]); P.st.look = G.at(t.p); await lines(st.seen[k] && t.lines.length > 1 ? t.lines.slice(-1) : t.lines); st.seen[k] = 1; P.st.look = null; P.locked = false; }
  G.interact = look;
  // ---- the beginning
  G.begin = async () => {
    st.step = 'intro'; $('title').classList.add('gone'); G.fade = 0; await wait(1.3); G.cine = null; P.pos.x = 2.92; P.pos.y = .62; P.yaw = Math.PI; P.cy = Math.PI + .36; P.cp = .06; P.camera(.1, true); $('card').innerHTML = 'Friday, June 23, 1989<br><small>9:52 at night</small>'; $('card').className = 'on'; S.music(.0, false); await wait(3.0); $('card').className = ''; await wait(1.0); S.latch && S.hitN(900, 4, .2, .08); G.fade = 1; P.locked = true; await wait(.5);
    P.auto = { x: 2.6, y: 1.75, t: 3 }; await wait(1.6); await lines([['', 'Okay. Nobody heard that.', 'wary']]); P.locked = false; st.step = 'walk'; S.music(.13, false); help(true); await wait(5.5); call();
  };
  G.resume = s => { if (s.at) { $('title').classList.add('gone'); addEventListener('pointerdown', () => S.start(), { once: true }); return s.at === 'dell' ? G.toDell(s) : s.at === 'road' ? G.toRoad(s) : G.toBirch(s); } $('title').classList.add('gone'); G.cine = null; Object.assign(P, { yaw: s.yaw ?? 0, cy: s.cy ?? s.yaw ?? 0 }); P.pos = { x: s.x, y: s.y }; if (s.gate) { G.gate = OPEN; gate.open = true; delete T.gate; } st.called = s.called; st.looked = s.looked; st.step = s.called ? 'bike' : 'walk'; T.bike.guide = s.called; G.fade = 1; P.locked = false; I.free = true; P.camera(.1, true); if (!s.called) setTimeout(call, 4000); addEventListener('pointerdown', () => S.start(), { once: true }); };
  const help = on => { $('help').textContent = I.mode === 'touch' ? 'left thumb to walk · right thumb to look' : I.mode === 'pad' ? 'left stick to walk · right stick to look' : 'W A S D to walk · mouse to look · Shift to run'; $('help').className = on ? 'on' : ''; if (on) setTimeout(() => $('help').className = '', 7500); };
  async function call() {
    while (G.busy || P.auto || P.st.sit) await wait(.3); st.ring = true; const hail = () => { S.squelch(true); if (!S.speak('Tess', 'Josie? Come in. Over.', true)) S.garble('Josie come in over'); }; hail(); ui.note(''); $('ring2').classList.add('on'); let t = 0; await new Promise(ok => { G.answer = () => { G.answer = null; ok(); }; const f = () => { if (!G.answer) return; t++; if (t % 5 === 0) hail(); if (t > 16) G.answer(); else setTimeout(f, 1000); }; setTimeout(f, 1000); });
    $('ring2').classList.remove('on'); st.ring = false; while (G.busy) await wait(.1); P.locked = true; P.closeUp = true; P.want = null; P.st.look = null; J.walkie.visible = true; P.st.hold = 'walkie'; P.st.busy = true; const c0 = P.yaw - 2.45; G.swingCam(c0); await wait(.7);
    await lines([['Tess', 'Josie. Josie, come in. Over.']], { keep: 1 }); let k = await ui.choose(["I'm here. Over.", 'Who is this? This is a secure line.']); 
    if (k === 0) await lines([['Josie', "I'm here. Over.", 'smile'], ['Tess', 'You took forever. Are you out?']], { keep: 1 }); else await lines([['Josie', 'Who is this? This is a secure line.', 'smile'], ['Tess', "It's the only other person on earth with one of these, dummy."], ['Tess', 'Are you out?']], { keep: 1 });
    await lines([['Josie', "I'm in the yard. Dad's watching the game.", 'rest'], ['Tess', 'Okay. Did you bring it?'], ['Josie', "It's in my backpack.", 'curious'], ['Tess', '…Did you look at it?']], { keep: 1 }); J.mood = 'wary'; k = await ui.choose(['No. You told me not to.', 'Maybe a little.']); st.looked = k;
    if (k === 0) await lines([['Josie', 'No. You told me not to.', 'rest'], ['Tess', 'Good. …Thanks, Jo.']], { keep: 1 }); else await lines([['Josie', 'Maybe a little.', 'wary'], ['Tess', '…'], ['Tess', "Then you know why I couldn't say it on the phone."]], { keep: 1 });
    ui.remember(k ? 'Tess knows you looked.' : 'Tess trusts you.'); await wait(.6); await lines([['Tess', "My house. Ten minutes. Don't knock. And don't let your dad hear the bike."], ['Josie', 'Over and out.', 'smile']]);
    P.st.hold = null; P.st.busy = false; await wait(.45); J.walkie.visible = false; P.closeUp = false; P.locked = false; st.called = true; st.step = 'bike'; T.bike.guide = true; prefetch(); ui.note('Get my bike, by the side gate. No rush.'); S.music(.17, false);
  }
  // ---- the swing
  async function sit() {
    P.locked = true; G.busy++; const sx = -3.45, sy = 9.6; await new Promise(ok => { P.auto = { x: sx, y: sy + .62, t: 3.5, done: ok }; }); P.want = Math.PI; await wait(.75); P.noclip = true; G.swing.on = true; G.swing.a = .02; G.swing.v = 0; P.st.sit = 1; P.st.busy = true; G.cine = 'swing'; G.cineT = 0; S.music(.30, true); J.mood = 'wistful'; document.body.classList.add('film'); st.sat = (st.sat || 0) + 1; G.busy--; await wait(4.5); 
    const L = st.sat > 1 ? [['', 'One more minute.', 'wistful']] : [['', 'I used to think if you went high enough, you could go all the way around.', 'wistful'], ['', 'And come down somewhere else.', 'wistful']]; for (const l of L) { if (!G.swing.on) break; const d = say('', l[1], 4.2); J.mood = l[2]; await wait(d ? Math.max(2.4, d + .6) : 4.4); ui.hush(); await wait(1.2); }
    if (st.sat === 1 && G.swing.on) { await wait(5); if (!G.swing.on) return; st.beam = .001; await wait(3.0); if (G.swing.on) { say('', '…Is somebody back there?', 3); J.mood = 'wary'; await wait(3.4); ui.hush(); await wait(3.6); if (G.swing.on) { { const d = say('', 'Who walks down the alley with a flashlight at ten at night?', 3.6); J.mood = 'curious'; await wait(Math.max(3.8, d + .5)); } ui.hush(); J.mood = 'rest'; } } }
  }
  G.stand = async () => { if (!G.swing.on || G.busy) return; G.busy++; ui.hush(); G.swing.stop = true; let n = 0; while (Math.abs(G.swing.a) > .035 && n++ < 24) await wait(.1); G.swing.on = false; G.swing.stop = false; P.st.sit = 0; P.pos.x = -3.45; P.pos.y = 9.6 + .42; G.cine = null; P.cy = Math.PI + .5; P.cp = .08; P.camera(.1, true); P.noclip = false; P.auto = { x: -3.45, y: 10.75, t: 2 }; document.body.classList.remove('film'); S.music(st.called ? .17 : .13, false); await wait(.9); P.st.busy = false; P.locked = false; G.busy--; };
  // ---- the hole in the fence
  async function peek() {
    P.locked = true; G.busy++; await new Promise(ok => { P.auto = { x: -2.25, y: 15.95, t: 3, done: ok }; }); P.want = Math.PI; await wait(.6); G.fade = 0; await wait(.45); G.cine = 'peek'; G.cineT = 0; document.body.classList.add('film'); G.fade = 1; await wait(1.2); G.busy--; await lines(st.beamDone ? [['', 'The alley goes all the way out to the old drive-in.', 'curious'], ['', "Whoever it was, that's where they were headed."]] : [['', 'The alley goes all the way out to the old drive-in.', 'curious'], ['', 'It closed when I was ten. Nobody goes there.']]); G.busy++; G.fade = 0; await wait(.45); G.cine = null; document.body.classList.remove('film'); P.cy = Math.PI; P.camera(.1, true); G.fade = 1; P.locked = false; G.busy--;
  }
  // ---- if she runs past the glass door
  G.dadHears = async () => { if (st.dad > 1 || st.dadBusy || G.busy) return; st.dad++; st.dadBusy = true; P.locked = true; G.dadTurn = 1; await lines([['Dad', st.dad === 1 ? 'Jo? That you?' : 'Hello?', 'wary']], { keep: 1 }); await wait(1.1); G.dadTurn = 0; await lines([['', st.dad === 1 ? '…Walk. Walk like a normal person.' : "Raccoon, Dad. It's a raccoon.", 'wary']]); P.locked = false; await wait(5); st.dadBusy = false; };
  // ---- and away
  async function leave() {
    if (!st.called) { P.locked = true; P.face(-7.0, -1.55); await lines([['', "Not yet. Tess said she'd call first."]]); P.locked = false; return; }
    P.locked = true; P.face(-7.0, -1.55); ui.note(''); await lines([['', 'Okay. Quietly.', 'smile']]); G.busy++; G.fade = 0; S.latch(); await wait(2.6); G.busy--; G.toBirch({ part: 'ride' });
  }
  $('stay').addEventListener('click', e => { e.stopPropagation(); $('end').classList.remove('on'); I.free = true; G.toRoad({}); });
  return G;
}
