// Everybody carries themselves in their own way: who stands how, walks how, what their hands say while they talk, what they do when nobody wants anything from them, and who they keep an eye on.
import * as THREE from 'three';
import { beatOf, upOf, lengthOf } from './moves.js'; import { boy, of } from './cast.js';
const M = Math, rnd = (a, b) => a + M.random() * (b - a), pick = L => L[M.random() * L.length | 0], F = (...n) => n.map(x => x.map ? ['f_' + x[0], x[1], x[2]] : 'f_' + x), B = (...n) => n.map(x => x.map ? ['m_' + x[0], x[1], x[2]] : 'm_' + x);
// hands on her hips, both of them ; one of them, the other one ; arms folded ; his hands on his hips, a long time, and when he means it
const HIP = ['hip1', .1, 5.6], HIP1 = ['hip1', 6.1, 12.6], SIDEON = ['hearS', 3.6, 21.6], FOLD = 'arms', HIPS = ['hearA', 2.6, 21.6], HIPS1 = ['hips', .3, 6.3];
// stand: nothing going on. hear: with somebody. muse: looking at something, thinking. tense, cross: what it sounds like. [name, from, to]: only that part of it, where the rest stretches, bends over sideways to look past somebody, or does what nobody does for no reason
const girl = o => ({ calm: F('calm'), sit: F('sit1', 'sit2'), low: F('crouch0'), ...o }), guy = o => ({ calm: B('calm'), sit: B('sit2', 'sit1'), low: B('crouch0'), ...o });
export const SETS = {
  // she watches. her weight is on one leg, and she is in no hurry to take it off
  josie: girl({ stand: F('idle8', ['idle7', 9, 18.8], ['idle7', 23.3, 34.2], ['idle7', 39, 47.8], 'idle6', 'look5'), hear: F('hear1', 'hear2', 'hearR', 'hearN'), muse: F('idle8', 'look4', 'hear1'), tense: F('tense1', 'hearN'), cross: F(FOLD, 'hear2') }),
  // she takes up room
  tess: girl({ stand: F('wait1', HIP1, 'idle9', HIP, ['wait2', 0, 13.3], ['wait2', 17.6, 27.8], ['wait2', 37.3, 51.6]), hear: F(HIP1, SIDEON, 'hear1', 'hearR'), muse: F('idle9', SIDEON), tense: F('tense1', 'hearN'), cross: F(FOLD, HIP, SIDEON), sit: F('sit2', 'sit1') }),
  // he cannot stand still, and does not know where to put his arms
  zach: guy({ stand: B('wait1', 'idle7', 'idle9', 'wait2'), hear: B('hearX', 'hear3', 'hear2', 'hearR'), muse: B('idle9', 'hear2'), tense: B('tense1', 'nerv', 'hearN'), cross: B(FOLD, 'hear3') }),
  dell: guy({ stand: B(['idle8', 8.4, 50.5], 'idle6'), hear: B('hear1', 'hear2'), muse: B(['idle8', 8.4, 50.5]), tense: B('hear2', 'hearN'), cross: B(FOLD, 'hear1'), sit: B('sit1') }),
  // somebody could be looking
  troy: guy({ stand: B(HIPS, 'wait1', 'look5', 'idle9'), hear: B(HIPS, 'hear3', 'hearR'), muse: B('idle9', HIPS), tense: B('tense1', 'nerv'), cross: B(FOLD, HIPS1) }),
  mitch: guy({ stand: B('wait2', 'idle7'), hear: B('hearX', 'hear2'), muse: B('idle7'), tense: B('nerv', 'tense1'), cross: B(FOLD, 'hear3') }),
  dex: guy({ stand: B('look5', 'idle9'), hear: B('hear1', 'look5', FOLD), muse: B('look5'), tense: B('tense2', 'hearN'), cross: B(FOLD) }),
  // he has been on that couch since supper
  dad: guy({ stand: B(['idle8', 8.4, 50.5], HIPS1, 'idle6'), hear: B('hear1', HIPS), muse: B(['idle8', 8.4, 50.5]), tense: B('hear2', 'hearN'), cross: B(HIPS, FOLD), sit: B('sit1') }),
  ray: guy({ stand: B('sad', ['idle8', 8.4, 50.5]), hear: B('sad', 'hear2'), muse: B('sad'), tense: B('hearN', 'tense2'), cross: B('hear2') }),
  gus: guy({ stand: B('wait2', 'look4', 'idle7'), hear: B('hearX', 'hear3', HIPS), muse: B('look4'), tense: B('tense1', 'nerv'), cross: B('hear3', FOLD) }),
  luke: guy({ stand: B('look4', 'sad', 'idle6'), hear: B('hear1', 'look4'), muse: B('look4'), tense: B('hearN'), cross: B(FOLD) }),
  howard: guy({ stand: B('idle6', HIPS, HIPS1), hear: B('hear1', HIPS), muse: B('idle6'), tense: B('hearN'), cross: B(HIPS1, HIPS) }),
  fitz: guy({ stand: B('look5', 'idle9'), hear: B('hear2', 'look5'), muse: B('look5'), tense: B('hearN'), cross: B(FOLD) }),
  // one hand on her hip, and everything else under control
  paige: girl({ stand: F(HIP1, FOLD, 'look4'), hear: F(HIP1, FOLD, SIDEON), muse: F('look4', FOLD), tense: F('hearN', 'tense1'), cross: F(FOLD, HIP) }),
  amy: girl({ stand: F('idle8', 'nerv', 'hear1'), hear: F('hear1', 'hear2'), muse: F('idle8'), tense: F('nerv', 'tense1'), cross: F('hear2') }),
  kim: girl({ stand: F(FOLD, 'idle9', 'look5'), hear: F(FOLD, 'hear1'), muse: F('look5'), tense: F('hearN'), cross: F(FOLD, HIP) }),
  wren: girl({ stand: F('calm'), hear: F('calm'), muse: F('calm'), tense: F('calm'), cross: F('calm') }) };
export const GAITS = { josie: F('walk_slow_01', 'walk_neutral_01', 'walk_fast_01', 'run_slow_01', 'run_neutral'), tess: F('walk_stroll_01', 'walk_neutral', 'walk_fast_02', 'run_slow_01', 'run_neutral'), zach: B('walk_slow_01', 'walk_neutral_01', 'walk_fast_01', 'run_slow_01', 'run_neutral'), dell: B('walk_slow_01', 'walk_neutral_02', 'walk_fast_01', 'run_slow_01'),
  dad: B('walk_slow_01', 'walk_neutral_02', 'walk_fast_01', 'run_slow_01'), troy: B('walk_cool_01', 'walk_cool_02', 'walk_fast_02', 'run_slow_01', 'run_neutral'), mitch: B('walk_slow_01', 'walk_cool_01', 'walk_neutral', 'run_slow_01', 'run_neutral'), dex: B('walk_slow_01', 'walk_cool_01', 'walk_neutral_02', 'run_slow_01', 'run_neutral'), ray: B('walk_slow_01', 'walk_neutral_02', 'run_slow_01', 'run_neutral'), gus: B('walk_funny_01', 'walk_neutral_02', 'run_slow_01', 'run_funny_02'),
  howard: B('walk_neutral_01', 'walk_neutral', 'walk_fast_02', 'run_slow_01'), paige: F('walk_slow_01', 'walk_self-assured', 'walk_fast_01', 'run_slow_01', 'run_neutral'), kim: F('walk_cool_01', 'walk_neutral', 'walk_fast_02', 'run_slow_01', 'run_neutral'), amy: F('walk_slow_01', 'walk_neutral_01', 'walk_fast_01', 'run_funny_01') };
// back: how much straighter (-) or rounder (+) low, middle and high; sh: shoulders; out: how far sleeves keep arms off the sides; strap: where she holds it
export const FIT = { josie: { back: [0, 0, 0], sh: 0, out: 0, strap: [.108, .100, .138] }, tess: { back: [0, -.01, -.02], sh: 0, out: -.02 }, zach: { back: [.01, .03, .06], sh: .01, out: -.09 }, dell: { back: [0, .02, .04], sh: 0, out: -.05, round: [.166, .178] },
  dad: { back: [0, .03, .06], sh: -.01, out: -.05, round: [.174, .212], thigh: .100 }, troy: { back: [0, -.03, -.05], sh: -.01, out: -.07 }, mitch: { back: [.01, .01, .03], sh: .02, out: -.09 }, dex: { back: [.02, .04, .05], sh: -.01, out: -.09 }, ray: { back: [.03, .05, .07], sh: -.02, out: -.09, round: [.185, .24], thigh: .12 }, gus: { back: [0, .02, .03], sh: .01, out: -.07, round: [.164, .17], thigh: .095 }, luke: { back: [.01, .03, .05], sh: 0, out: -.09 }, howard: { back: [-.01, -.03, -.04], sh: .015, out: -.07 }, fitz: { back: [.01, .03, .03], sh: 0, out: -.09 },
  paige: { back: [-.01, -.03, -.05], sh: -.02, out: -.02 }, amy: { back: [.01, .03, .05], sh: .02, out: -.02 }, kim: { back: [0, -.02, -.03], sh: -.01, out: -.02 }, wren: { back: [0, -.01, -.02], sh: 0, out: -.02 } };
// ---- hands that talk. one: how often only one of them does
const GROUP = { calm: 'rest soft warm relief serious wistful sad think focus curious deadpan', live: 'smile amused grin proud smirk tease excited laugh', tense: 'frozen scared worried wary awkward wince hurt confused shock surprised eerie', cross: 'annoyed skeptic disgust eyeroll cold angry' }, OF = {}; for (const g in GROUP) for (const m of GROUP[g].split(' ')) OF[m] = g;
const TALK = {
  josie: { calm: F('talk2', 'talkS', 'talkW', 'talk3'), live: F('talk3', 'talkS', 'talkP'), tense: F('talkN', 'talk2'), cross: F('talkA', 'talk3'), often: .8, one: .45 },
  tess: { calm: F('talk3', 'talkR', 'talkC', 'talkV'), live: F('talk4', 'talkC', 'talkZ', 'talkP'), tense: F('talkN', 'talk3'), cross: F('talkA', 'talkC', 'talkP'), often: .92, one: .55 },
  zach: { calm: B('talk3', 'talkR', 'talkP'), live: B('talk4', 'talkX', 'talkZ', 'talkP'), tense: B('talkN', 'talkZ', 'talk3'), cross: B('talkA', 'talk3'), often: .95, one: .15 },
  dell: { calm: B('talk1', 'talk2', 'talkS'), live: B('talkS', 'talk2'), tense: B('talk2', 'talkN'), cross: B('talk1', 'talk2'), often: .6, one: .4 },
  troy: { calm: B('talkC', 'talkQ', 'talk3'), live: B('talkQ', 'talkC', 'talkZ'), tense: B('talkN', 'talkC'), cross: B('talkB', 'talkC'), often: .95, one: .5 },
  mitch: { calm: B('talkX', 'talk3'), live: B('talkZ', 'talkX'), tense: B('talkN', 'talkZ'), cross: B('talkA', 'talkX'), often: .9, one: .2 },
  dex: { calm: B('talkC', 'talk1'), live: B('talkC', 'talkS'), tense: B('talk1'), cross: B('talkC'), often: .5, one: .8 },
  dad: { calm: B('talk1', 'talk2', 'talkS'), live: B('talkS', 'talk2'), tense: B('talk2', 'talkN'), cross: B('talk1', 'talk2'), often: .6, one: .6 },
  ray: { calm: B('talk1', 'talk2'), live: B('talk1'), tense: B('talk2'), cross: B('talk1'), often: .3, one: .8 },
  gus: { calm: B('talkX', 'talk4'), live: B('talkZ', 'talkB', 'talkX'), tense: B('talkZ', 'talkN'), cross: B('talkB'), often: .95, one: .1 },
  luke: { calm: B('talkR', 'talk2'), live: B('talkR', 'talkS'), tense: B('talkN'), cross: B('talkR'), often: .6, one: .6 },
  howard: { calm: B('talkM', 'talkP'), live: B('talkM'), tense: B('talkN', 'talkM'), cross: B('talkM', 'talkA'), often: .9, one: .4 },
  fitz: { calm: B('talk1', 'talkR'), live: B('talkS'), tense: B('talkN'), cross: B('talk1'), often: .4, one: .6 },
  paige: { calm: F('talkQ', 'talkS'), live: F('talkQ', 'talkP'), tense: F('talk2', 'talkQ'), cross: F('talkQ', 'talkC'), often: .75, one: .85 },
  amy: { calm: F('talkW', 'talk2'), live: F('talkW', 'talkS'), tense: F('talkN', 'talkW'), cross: F('talkN'), often: .8, one: .2 },
  kim: { calm: F('talkC', 'talkV'), live: F('talkC'), tense: F('talkV'), cross: F('talkC'), often: .35, one: .95 },
  wren: { calm: F('talk1'), live: F('talk1'), tense: F('talk1'), cross: F('talk1'), often: 0, one: 1 } };
const CUE = { shrug: ['shrug2', 0, 4.6], shrug3: ['shrug1', 0, 1.9] };
// ---- what somebody does now and then, without thinking. legs: it takes the legs as well, so it is only for who stands
const DO = { m: { hair: [.1, 4.7], scratch: [.1, 4.6], glasses: [.15, 5.6], dust: [.1, 5.3, 1], neck: [.1, 7.4, 1], loosen: [.05, 3.55, 1], legs: [.1, 4.3, 1], yawn: [.1, 8.9], round: [.2, 11.6, 1], palm: [1.2, 8.6], think: [.2, 12], clap: [.1, 6.8], cheer5: [.1, 6.1], beg: [21, 26.4, 0, 'talkZ'], panic: [1.1, 5.9, 0, 'wave2'] }, f: { hair: [.1, 4.6], scratch: [.1, 3.9], cheek: [.1, 5.3], nail: [.1, 5.2], foot: [.2, 10.4, 1], legs: [.1, 6.5, 1], stretch: [.1, 7.1, 1], round: [.1, 4.3, 1], think: [.2, 8.6], clap: [.1, 6] } };
// every so many seconds, one of these
const HABIT = { josie: [17, 33, 'hair hair foot cheek'], tess: [13, 26, 'legs nail scratch stretch'], zach: [9, 20, 'glasses glasses scratch hair neck'], dell: [24, 48, 'scratch'], dad: [20, 40, 'scratch neck'], troy: [11, 22, 'dust hair neck loosen hair'], mitch: [20, 38, 'scratch legs'], dex: [18, 36, 'hair neck'], ray: [13, 27, 'yawn scratch yawn'], gus: [9, 18, 'legs loosen dust scratch'], luke: [20, 38, 'hair round'], howard: [14, 28, 'dust round'], fitz: [22, 42, 'scratch'], paige: [12, 24, 'hair nail hair'], amy: [11, 23, 'cheek foot nail'], kim: [20, 40, 'stretch legs'] };
// ---- where hands go when they have nothing to do. a pocket: [out to the side, up, forward] from the middle of the hips; where the cloth over it ends is different for everybody
const POCKET = { troy: [.135, .01, .045], luke: [.135, .01, .045], dex: [.130, -.055, .028], mitch: [.126, -.055, .018], fitz: [.130, -.055, .028], tess: [.108, -.015, -.012] }, PLACE = {
  // in the front pockets of the jeans, thumbs inside too
  pocket: (J, n, s, who) => { const p = POCKET[who] || POCKET.dex; return { of: 'hips', p: [s * p[0], p[1], p[2]], q: J.palm(n, [s * -.10, -1, .10], [s * -1, .05, -.10]), pole: [s * .8, -.2, -.75], grip: .35, k: 2.6, in: 1 }; },
  // both of them in the pouch of a hooded sweater
  pouch: (J, n, s) => ({ of: 'hips', p: [s * .175, .13, .175], q: J.palm(n, [s * -1, -.12, .12], [0, .1, -1]), pole: [s * .9, -.5, -.3], grip: .4, k: 2.4, in: 1 }),
  // behind his back, one hand round the wrist of the other
  back: (J, n, s) => ({ of: 'hips', p: [s > 0 ? .055 : -.02, s > 0 ? .055 : .075, s > 0 ? -.185 : -.155], q: J.palm(n, [s * -.9, -.45, 0], [0, .1, -1]), pole: [s * .9, -.3, -.55], grip: s > 0 ? 1.2 : 2.2, k: 2.4, in: 1 }),
  // one arm hangs, and the other hand holds on to it
  elbow: (J, n, s) => n === 'R' ? { of: 'chest', at: 'farmL', p: [.005, .0, .06], q: J.palm('R', [.9, .35, .1], [.1, 0, -1]), pole: [-.8, -.7, .1], grip: 1.3, k: 2.2, in: 1 } : null };
// who does that, and how often: both hands, or only the one that says less
const REST = { troy: [.45, 'pocket', .7], mitch: [.1, 'pocket', .5], dex: [.7, 'pocket', .4], ray: [.95, 'pouch', 0], luke: [.9, 'pocket', .25], howard: [.75, 'back', 0], fitz: [.5, 'pocket', .6], amy: [.8, 'elbow', 0], kim: [.25, 'back', 0], tess: [.35, 'pocket', .8] };
// ---- who somebody cannot help looking at, even while another one is talking: how often, and for how long
const WATCH = { mitch: ['troy', 1.8, 4.2, .5, 1.2], amy: ['paige', 3, 7, .5, 1.3], gus: ['troy', 4, 9, .5, 1.1], dex: ['troy gus', 5, 11, .6, 1.3], ray: ['dex', 7, 15, .6, 1.4], kim: ['troy', 6, 13, .4, .9], howard: ['troy', 4, 9, .6, 1.3], paige: ['luke gus dex amy', 4, 9, .4, .9], troy: ['dex paige gus mitch', 2.2, 5, .6, 1.4], josie: ['tess zach', 5, 11, .5, 1.2], zach: ['josie tess', 4, 9, .5, 1.1], tess: ['josie', 5, 12, .5, 1.2] };
// what he does this one does too, a little later
const APES = { mitch: 'troy' };
const WHO = {}, near = (a, b, d) => a && a.root.visible && a.root.position.distanceTo(b.root.position) < d;
export const eyesOf = (o, v) => o.P?.head ? o.root.localToWorld(v.set(o.P.head.x, o.P.head.y + .07, o.P.head.z + .08)) : o.root.getWorldPosition(v);
export const speak = {
  join(J, act) { WHO[act.who] = J; },
  // for a moment their eyes are on somebody else than the scene says
  see(J, name, s = 1.4) { const o = WHO[name?.toLowerCase?.()]; if (o && o !== J) J.glances = { o, t: s }; },
  // where in all they have recorded do hands beat time to this line? low hands to begin with, and to end with. a hand that is full (J.full) keeps still, and the other one does the talking
  find(who, mood, t, len, beats, used) { const T = of(TALK, who), L = T[OF[mood] || 'calm'], c = []; for (const n of L) { const E = lengthOf(n) - len - .7; for (let a = .2; a < E; a += .1) { let s = 0, w = .001; for (const [b, p] of beats) { if (b < t || b > t + len) continue; s += p * M.max(beatOf(n, a + b - t), .8 * beatOf(n, a + b - t - .07)); w += p; } const near = used.some(u => u[0] === n && M.abs(u[1] - a) < len + 1.5); c.push([n, a, s / w - .50 * upOf(n, a) - .32 * upOf(n, a + len + .2) + (len < 1.4 ? -.1 * upOf(n, a + len * .6) : .05 * upOf(n, a + len * .5)) - (near ? .5 : 0) + M.random() * .05]); } } c.sort((x, y) => y[2] - x[2]); return c[0]; },
  // somebody was told to do something with their hands
  cue(J, mover, n, o) { if (J.low) return; const s = J.says, c = CUE[n], sex = s.sex; if (c) { mover.play(sex + c[0], { from: c[1], to: c[2] }); s.busy = c[2] - .6; } else s.want = 1; },
  // one of those things. whoever sits does it with their hands only
  habit(J, mover, n, k = 1) { const s = J.says, h = s && DO[s.sex[0]][n]; if (!h || (h[2] && J.sat)) return false; s.busy = mover.play(s.sex + (h[3] || n), { from: h[0], to: h[1], k, body: J.sat ? .3 : 1, arms: J.full === 'L' ? 'R' : J.full === 'R' ? 'L' : s.rest && !/loosen|stretch|clap|nail/.test(n) ? mover.busier(s.sex + (h[3] || n), h[0], h[1]) : 'LR' }) - .4; s.own = true; s.did = [n, s.did?.[1] + 1 || 1]; return true; },
  step(J, mover, act, dt, st) {
    const s = J.says ||= { sex: boy(act.who) ? 'm_' : 'f_', used: [], busy: 0, want: 0, hold: 0, way: 'stand', wt: 9, lt: 0, h: rnd(4, 20), w: rnd(1, 5) }, L = act.line; s.busy -= dt; s.wt += dt; s.lt = act.mood === s.mood ? s.lt + dt : 0; s.mood = act.mood; mover.holds(J.full); J.sat = !!st.take?.home && /_(sit|seat|floor|crouch|edge|sat|sill)/.test(st.take.n); const T = of(TALK, act.who);
    if (L !== s.line) { s.line = L; s.said = false; s.go = L && (M.random() < T.often) && (L.len || 2) > .8; if (L && s.own && s.busy > 0) { mover.stop(.3); s.busy = 0; } if (!L && s.on) { s.on = false; mover.stop(.35); } }
    if (J.low) { s.go = false; s.want = 0; }        // who hides and whispers keeps her hands where they are: everybody in the recordings stands while they talk, and she would jump up
    if (L && !s.said && s.busy <= 0 && (s.go || s.want)) { s.said = true; s.want = 0; const t = M.max(0, L.t), len = M.max(.7, (L.tr?.end || L.len || 2) - t), g = len < 14 && speak.find(act.who, act.mood, t, len, L.tr?.beats || [[t + .4, 1]], s.used); if (g) { const to = g[1] + len + .75, one = !J.full && M.random() < (s.rest ? .85 : T.one ?? .3); mover.play(g[0], { from: g[1], to, arms: J.full === 'L' ? 'R' : J.full === 'R' ? 'L' : one ? mover.busier(g[0], g[1], to) : 'LR', body: one ? .7 : 1 }); s.own = false; s.on = true; s.used.unshift(g); s.used.length = M.min(s.used.length, 7); } }
    // laughing takes the whole body
    if (act.mood === 'laugh' && !L && !J.low && s.lt === 0 && act.k > .45 && s.busy <= 0) { const n = s.sex + (act.k > .75 ? 'laugh2' : 'laugh1'); s.busy = mover.play(n, { from: .4, to: rnd(3, 4.4), body: J.sat ? .4 : 1 }); s.own = false; }
    // nothing to say, and nothing to do: then everybody does what they always do. not while it is serious, and nobody does it on the way somewhere
    const g = OF[act.mood], idle = !L && !J.low && !st.busy && !st.ride && (st.speed || 0) < .05 && !(st.take && !J.sat); if (s.own && s.busy > 0 && (st.speed || 0) > .2) { mover.stop(.3); s.busy = 0; }
    const H = HABIT[act.who]; if (H && idle && (g === 'calm' || g === 'live') && act.mood !== 'laugh' && !(st.look && /^(josie|tess|zach|dell)$/.test(act.who))) { if ((s.h -= dt) < 0 && s.busy <= 0) { s.h = rnd(H[0], H[1]); speak.habit(J, mover, pick(H[2].split(' '))); } }
    const A = APES[act.who] && WHO[APES[act.who]]; if (A && near(A, J, 3.4) && idle) { const p = A.mover.i, d = A.says?.did?.[1]; if (p !== s.ap && !/_(crouch|sit|seat|floor)/.test(p)) { s.ap = p; s.apT = rnd(.8, 1.6); } if (d !== s.ad) { s.ad = d; if (s.busy <= 0) { s.adT = rnd(.7, 1.3); s.adN = A.says.did[0]; } } if (s.apT > 0 && (s.apT -= dt) <= 0) mover.as(A.mover); const ar = A.says?.rest, kind = ar ? (ar.L ? 'L' : '') + (ar.R ? 'R' : '') : ''; if (kind !== s.ak) { s.ak = kind; s.akT = rnd(.9, 1.7); } if (s.akT > 0 && (s.akT -= dt) <= 0) { s.rt = 99; s.rest = s.ak ? { L: s.ak.includes('L') ? PLACE.pocket(J, 'L', 1, act.who) : null, R: s.ak.includes('R') ? PLACE.pocket(J, 'R', -1, act.who) : null } : null; } if (s.adT > 0 && (s.adT -= dt) <= 0) speak.habit(J, mover, s.adN); }
    // hands in pockets, or wherever they feel at home. while one of them talks the other one may stay there
    const Z = REST[act.who]; if (Z && J.palm) { if (!L && (s.rt = (s.rt ?? 0) - dt) < 0) { s.rt = rnd(9, 24); const p = PLACE[Z[1]], both = M.random() > Z[2], one = pick('LLR'); s.rest = g === 'cross' || M.random() > Z[0] ? null : { L: both || one === 'L' ? p(J, 'L', 1, act.who) : null, R: both || one === 'R' ? p(J, 'R', -1, act.who) : null }; } const G = mover.g, R = s.rest; J.rest = R && !J.low && g !== 'tense' ? { L: G && G.arms.includes('L') || J.full === 'L' ? null : R.L, R: G && G.arms.includes('R') || J.full === 'R' ? null : R.R } : null; }
    const way = L ? s.way : s.lt > .8 && g === 'tense' && act.mood !== 'awkward' && act.k > .5 ? 'tense' : s.lt > .8 && g === 'cross' && act.k > .5 ? 'cross' : act.muse ? 'muse' : st.look ? 'hear' : 'stand'; if (way !== s.way && s.wt > 3.5) { s.way = way; s.wt = 0; J.way = way; }
    // eyes. st.look is where the scene wants them ; now and then they are somewhere else for a moment, and then they are back
    if (s.fake && st.look === s.fake) st.look = s.real; const W = WATCH[act.who]; if (W && !J.glances && (!L || act.who === 'mitch') && st.look && (s.w -= dt) < 0) { s.w = rnd(W[1], W[2]); const o = WHO[pick(W[0].split(' '))]; if (o && o !== J && near(o, J, 7)) J.glances = { o, t: rnd(W[3], W[4]) }; }
    const e = J.glances; if (e) { if ((e.t -= dt) < 0 || !e.o.root.visible) J.glances = null; else { s.real = st.look; st.look = eyesOf(e.o, s.fake ||= new THREE.Vector3()); } }
  }
};
