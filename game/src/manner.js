// Everybody carries themselves in their own way: who stands how, walks how, and what their hands say while they talk.
import { beatOf, upOf, lengthOf } from './moves.js'; import { boy, of } from './cast.js';
const M = Math, rnd = (a, b) => a + M.random() * (b - a), pick = L => L[M.random() * L.length | 0], F = (...n) => n.map(x => x.map ? ['f_' + x[0], x[1], x[2]] : 'f_' + x), B = (...n) => n.map(x => x.map ? ['m_' + x[0], x[1], x[2]] : 'm_' + x);
// stand: nothing going on. hear: with somebody. muse: looking at something, thinking. tense, cross: what it sounds like. [name, from, to]: only that part of it, where the rest stretches, bends over sideways to look past somebody, or does what nobody does for no reason
export const SETS = {
  josie: { stand: F('idle8', ['idle7', 9, 18.8], ['idle7', 23.3, 34.2], ['idle7', 39, 47.8], 'idle6'), hear: F('hear1', 'hear2', 'hearR', 'hearN'), muse: F('idle8', 'hear1'), tense: F('tense1', 'hearN'), cross: F(['hearA', 15.8, 27.8], 'hear2'), calm: F('calm'), sit: F('sit1', 'sit2'), low: F('crouch0') },
  tess: { stand: F('wait1', 'idle9', 'idle6', ['wait2', 0, 13.3], ['wait2', 17.6, 27.8], ['wait2', 37.3, 51.6]), hear: F(['hearS', 0, 18.2], ['hearS', 20.5, 27.5], 'hear1', 'hearR', 'hear2'), muse: F('idle9', ['hearS', 0, 18.2]), tense: F('tense1', 'hearN'), cross: F(['hearA', 15.8, 27.8], ['hearS', 0, 18.2]), calm: F('calm'), sit: F('sit2', 'sit1'), low: F('crouch0') },
  zach: { stand: B('wait1', 'idle7', 'idle9', 'wait2'), hear: B('hear3', 'hear2', 'hearR'), muse: B('idle9', 'hear2'), tense: B('tense1', 'hearN'), cross: B('hearA', 'hear3'), calm: B('calm'), sit: B('sit2', 'sit1'), low: B('crouch0') },
  dell: { stand: B(['idle8', 8.4, 50.5], 'idle6'), hear: B('hear1', 'hear2'), muse: B(['idle8', 8.4, 50.5]), tense: B('hear2', 'hearN'), cross: B('hearA', 'hear1'), calm: B('calm'), sit: B('sit1'), low: B('crouch0') } };
export const GAITS = { josie: F('walk_slow_01', 'walk_neutral_01', 'walk_fast_01', 'run_slow_01', 'run_neutral'), tess: F('walk_stroll_01', 'walk_neutral', 'walk_fast_02', 'run_slow_01', 'run_neutral'), zach: B('walk_slow_01', 'walk_neutral_01', 'walk_fast_01', 'run_slow_01', 'run_neutral'), dell: B('walk_slow_01', 'walk_neutral_02', 'walk_fast_01', 'run_slow_01') };
// back: how much straighter (-) or rounder (+) low, middle and high; sh: shoulders; out: how far sleeves keep arms off the sides; strap: where she holds it
export const FIT = { josie: { back: [0, 0, 0], sh: 0, out: 0, strap: [.108, .100, .138] }, tess: { back: [0, -.01, -.02], sh: 0, out: -.02 }, zach: { back: [.01, .03, .06], sh: .01, out: -.09 }, dell: { back: [0, .02, .04], sh: 0, out: -.05, round: [.166, .178] } };
// ---- hands that talk
const GROUP = { calm: 'rest soft warm serious wistful sad think focus curious deadpan', live: 'smile amused grin proud smirk tease excited laugh', tense: 'scared worried wary awkward wince hurt confused shock surprised eerie', cross: 'annoyed skeptic disgust eyeroll cold angry' }, OF = {}; for (const g in GROUP) for (const m of GROUP[g].split(' ')) OF[m] = g;
const TALK = {
  josie: { calm: F('talk2', 'talkS', 'talk3'), live: F('talk3', 'talkS', 'talkP'), tense: F('talkN', 'talk2'), cross: F('talkA', 'talk3'), often: .8 },
  tess: { calm: F('talk3', 'talkR', 'talkP'), live: F('talk4', 'talkP', 'talk3'), tense: F('talkN', 'talk3'), cross: F('talkA', 'talkP'), often: .88 },
  zach: { calm: B('talk3', 'talkR', 'talkP'), live: B('talk4', 'talkX', 'talkP'), tense: B('talkN', 'talk3'), cross: B('talkA', 'talk3'), often: .95 },
  dell: { calm: B('talk1', 'talk2', 'talkS'), live: B('talkS', 'talk2'), tense: B('talk2', 'talkN'), cross: B('talk1', 'talk2'), often: .6 } };
const CUE = { shrug: ['shrug2', 0, 4.6], shrug3: ['shrug1', 0, 1.9] };
export const speak = {
  // where in all they have recorded do hands beat time to this line? low hands to begin with, and to end with. a hand that is full (J.full) keeps still, and the other one does the talking
  find(who, mood, t, len, beats, used) { const T = of(TALK, who), L = T[OF[mood] || 'calm'], c = []; for (const n of L) { const E = lengthOf(n) - len - .7; for (let a = .2; a < E; a += .1) { let s = 0, w = .001; for (const [b, p] of beats) { if (b < t || b > t + len) continue; s += p * M.max(beatOf(n, a + b - t), .8 * beatOf(n, a + b - t - .07)); w += p; } const near = used.some(u => u[0] === n && M.abs(u[1] - a) < len + 1.5); c.push([n, a, s / w - .50 * upOf(n, a) - .32 * upOf(n, a + len + .2) + (len < 1.4 ? -.1 * upOf(n, a + len * .6) : .05 * upOf(n, a + len * .5)) - (near ? .5 : 0) + M.random() * .05]); } } c.sort((x, y) => y[2] - x[2]); return c[0]; },
  // somebody was told to do something with their hands
  cue(J, mover, n, o) { if (J.low) return; const s = J.says, c = CUE[n], sex = s.sex; if (c) { mover.play(sex + c[0], { from: c[1], to: c[2] }); s.busy = c[2] - .6; } else s.want = 1; },
  step(J, mover, act, dt, st) {
    const s = J.says ||= { sex: boy(act.who) ? 'm_' : 'f_', used: [], busy: 0, want: 0, hold: 0, way: 'stand', wt: 9, lt: 0 }, L = act.line; s.busy -= dt; s.wt += dt; s.lt = act.mood === s.mood ? s.lt + dt : 0; s.mood = act.mood;
    if (L !== s.line) { s.line = L; s.said = false; s.go = L && (M.random() < of(TALK, act.who).often) && (L.len || 2) > .8; if (!L && s.on) { s.on = false; mover.stop(.35); } }
    if (J.low) { s.go = false; s.want = 0; }        // who hides and whispers keeps her hands where they are: everybody in the recordings stands while they talk, and she would jump up
    if (L && !s.said && s.busy <= 0 && (s.go || s.want)) { s.said = true; s.want = 0; const t = M.max(0, L.t), len = M.max(.7, (L.tr?.end || L.len || 2) - t), g = len < 14 && speak.find(act.who, act.mood, t, len, L.tr?.beats || [[t + .4, 1]], s.used); if (g) { mover.play(g[0], { from: g[1], to: g[1] + len + .75, arms: J.full === 'L' ? 'R' : J.full === 'R' ? 'L' : 'LR' }); s.on = true; s.used.unshift(g); s.used.length = M.min(s.used.length, 7); } }
    // laughing takes the whole body
    if (act.mood === 'laugh' && !L && !J.low && s.lt === 0 && act.k > .45 && s.busy <= 0) { const n = s.sex + (act.k > .75 ? 'laugh2' : 'laugh1'); s.busy = mover.play(n, { from: .4, to: rnd(3, 4.4) }); }
    const g = OF[act.mood], way = L ? s.way : s.lt > .8 && g === 'tense' && act.mood !== 'awkward' && act.k > .5 ? 'tense' : s.lt > .8 && g === 'cross' && act.k > .5 ? 'cross' : act.muse ? 'muse' : st.look ? 'hear' : 'stand'; if (way !== s.way && s.wt > 3.5) { s.way = way; s.wt = 0; J.way = way; }
  }
};
