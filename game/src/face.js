// A face: forty-odd muscles, and somebody behind them. What is felt comes first in the eyes, then the brows, then the mouth;
// what is said goes on top of it; and nothing is ever quite still, or quite the same on both sides.
import * as THREE from 'three';
const M = Math, cl = (x, a = 0, b = 1) => M.min(b, M.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - M.exp(-k * dt)), rnd = (a, b) => a + M.random() * (b - a);
const wob = (t, s) => M.sin(t * 1.31 + s * 7.1) * .5 + M.sin(t * .57 + s * 3.7) * .3 + M.sin(t * 2.63 + s * 11.3) * .2;
// ---- what a feeling looks like. LR: both sides alike. head: down, turned, tilted. sh: shoulders up. lean: forward. br: how fast, how deep. bl: blinks a minute. st: how still the eyes are
const E = {
  rest: { f: { browInLR: .08, smileLR: .16, lowLR: .06, blinkLR: .05 }, bl: 15 },
  smile: { f: { smileLR: .62, cheekLR: .42, lowLR: .30, browOutLR: .16, browInLR: .10, grinLR: .10 }, head: [-.02, 0, .03], bl: 17, sh: .05 },
  warm: { f: { smileLR: .55, cheekLR: .40, lowLR: .32, browInLR: .34, blinkLR: .08 }, head: [.02, 0, .08], bl: 14 },
  amused: { f: { smileLR: .70, dimpleLR: .22, cheekLR: .55, lowLR: .42, browOutLR: .22, browInLR: .16, grinLR: .12 }, head: [-.03, 0, .05], bl: 18, sh: .06 },
  grin: { f: { smileLR: .55, grinLR: .72, cheekLR: .85, lowLR: .52, browOutLR: .30, browInLR: .22, jaw: .10 }, head: [-.04, 0, .04], bl: 18, sh: .12, lean: .02 },
  laugh: { f: { smileLR: .62, grinLR: .78, cheekLR: 1, lowLR: .85, browInLR: .40, browOutLR: .26, jaw: .42, laugh: .50, blinkLR: .22, sneerLR: .16 }, head: [-.10, 0, .05], bl: 24, sh: .30, lean: -.04, br: [2.4, 2.2], giggle: 1 },
  smirk: { f: { smileL: .74, smileR: .14, dimpleL: .42, cheekL: .46, lowL: .34, lowR: .16, browOutL: .58, browInL: .20, browDownR: .22, blinkLR: .13 }, head: [-.02, .05, -.06], bl: 12 },
  tease: { f: { smileL: .70, smileR: .36, grinL: .30, cheekLR: .45, lowLR: .32, browOutL: .80, browInL: .30, browOutR: .22, blinkLR: .06 }, head: [.05, .08, -.09], bl: 14, lean: .03 },
  proud: { f: { smileLR: .48, dimpleLR: .30, browOutLR: .30, blinkLR: .20, cheekLR: .26, shrug: .20, browInLR: .10 }, head: [-.09, 0, .03], bl: 11, sh: .02, lean: -.03 },
  excited: { f: { smileLR: .50, grinLR: .60, cheekLR: .60, lowLR: .22, browOutLR: .85, browInLR: .60, wideLR: .34, jaw: .12 }, head: [-.05, 0, .02], bl: 20, sh: .22, lean: .05, br: [1.5, 1.5] },
  soft: { f: { smileLR: .30, browInLR: .58, browOutLR: .06, lowLR: .22, blinkLR: .10, cheekLR: .16 }, head: [.03, 0, .10], bl: 13 },
  curious: { f: { browOutL: .72, browInL: .42, browOutR: .28, browInR: .20, wideLR: .14, smileL: .16, part: .16, jaw: .03 }, head: [.02, .04, .12], bl: 12, lean: .05 },
  think: { f: { browDownL: .26, browInR: .30, browOutR: .24, slitLR: .10, shift: .40, press: .16, dimpleR: .24 }, head: [-.03, .10, .07], bl: 10, away: 1 },
  skeptic: { f: { browOutL: .92, browInL: .50, browDownR: .52, slitR: .18, dimpleR: .30, frownL: .18, shift: -.25, lowR: .22 }, head: [.02, -.10, -.08], bl: 10 },
  confused: { f: { browDownLR: .40, browInLR: .34, browOutR: .40, slitLR: .10, part: .24, upperL: .14, jaw: .05, sneerL: .10 }, head: [.03, .05, .13], bl: 16, lean: .04 },
  deadpan: { f: { blinkLR: .26, browOutLR: .10, dimpleLR: .12, frownLR: .10, press: .06 }, head: [.02, 0, 0], bl: 7 },
  eyeroll: { f: { blinkLR: .18, browOutLR: .50, browInLR: .22, dimpleL: .46, frownR: .20, shift: .20 }, head: [-.06, .10, -.10], bl: 12, roll: 1 },
  surprised: { f: { browOutLR: 1, browInLR: .85, wideLR: .72, jaw: .26, part: .20 }, head: [-.05, 0, 0], bl: 6, sh: .16, lean: -.04, br: [1.2, 1.9] },
  shock: { f: { browOutLR: .75, browInLR: 1.05, wideLR: 1, jaw: .34, stretchLR: .22, browDownLR: .16, flare: .5, neck: .16 }, head: [-.03, 0, 0], bl: 3, sh: .55, lean: -.08, br: [2.2, 2.2], st: 1 },
  scared: { f: { browInLR: 1.05, browOutLR: .42, browDownLR: .34, wideLR: .80, stretchLR: .34, part: .22, jaw: .10, neck: .26, flare: .45 }, head: [.06, 0, 0], bl: 5, sh: .62, lean: -.06, br: [2.5, 1.7], shiver: .5, dart: 1 },
  wary: { f: { browInLR: .52, browDownLR: .34, wideLR: .24, lowLR: .24, frownLR: .24, press: .16, stretchLR: .06 }, head: [.05, .06, 0], bl: 9, sh: .24, lean: -.02, br: [1.6, 1.1], dart: .5 },
  worried: { f: { browInLR: .95, browDownLR: .22, frownLR: .32, lowLR: .22, shrug: .22, press: .12, wideLR: .08 }, head: [.05, 0, .06], bl: 19, sh: .20, br: [1.5, 1.2] },
  sad: { f: { browInLR: 1.05, browDownLR: .24, frownLR: .50, shrug: .40, blinkLR: .24, lowLR: .22, cheekLR: .12 }, head: [.14, 0, .06], bl: 17, sh: -.10, lean: .04, br: [.8, 1.5] },
  hurt: { f: { browInLR: .90, browDownLR: .30, press: .30, frownLR: .34, blinkLR: .14, lowLR: .26, shrug: .26 }, head: [.08, -.10, .04], bl: 22, br: [1.1, 1.5], away: .6 },
  wistful: { f: { browInLR: .62, smileLR: .16, blinkLR: .20, browOutLR: .06, part: .08 }, head: [.0, .06, .09], bl: 10, br: [.75, 1.5], away: .8 },
  awkward: { f: { stretchLR: .30, smileLR: .22, browInLR: .60, browOutLR: .30, lowLR: .30, dimpleR: .30, shift: .24, part: .10 }, head: [.05, -.08, .08], bl: 26, sh: .28, away: .5 },
  annoyed: { f: { browDownLR: .62, slitLR: .16, dimpleL: .40, press: .22, frownR: .26, sneerL: .14, flare: .3 }, head: [.03, .06, -.06], bl: 12, br: [1.2, 1.6] },
  angry: { f: { browDownLR: 1, slitLR: .16, sneerLR: .40, press: .20, frownLR: .30, flare: .9, lowLR: .30, wideLR: .10 }, head: [.10, 0, 0], bl: 7, sh: .20, lean: .05, br: [1.7, 1.7], st: 1 },
  serious: { f: { browDownLR: .36, browInLR: .20, press: .14, frownLR: .12, lowLR: .10 }, head: [.05, 0, 0], bl: 9, st: .7 },
  disgust: { f: { sneerL: .85, sneerR: .62, upperL: .42, upperR: .22, browDownLR: .52, lowLR: .50, frownLR: .30, shrug: .30, slitLR: .10 }, head: [-.05, -.12, .06], bl: 16, lean: -.05 },
  wince: { f: { lowLR: .85, blinkLR: .34, browDownLR: .60, browInLR: .55, stretchLR: .55, cheekLR: .60, sneerLR: .34, part: .15 }, head: [.05, .12, .10], bl: 22, sh: .55, lean: .03 },
  tired: { f: { blinkLR: .36, browInLR: .32, frownLR: .14, part: .10, browOutLR: .14 }, head: [.06, 0, .05], bl: 13, sh: -.12, br: [.7, 1.5] },
  cold: { f: { browInLR: .55, browDownLR: .30, lowLR: .30, press: .24, stretchLR: .18, shrug: .16 }, head: [.10, 0, 0], bl: 18, sh: .72, br: [1.8, 1.1], shiver: 1 },
  eerie: { f: { browOutLR: .34, browInLR: .20, wideLR: .24, smileL: .14, part: .05, browDownLR: .12 }, head: [.10, 0, .04], bl: 4, st: 1, lean: .05 },
  focus: { f: { browDownLR: .34, slitLR: .14, lowLR: .22, press: .20, shift: .14 }, head: [.05, 0, .02], bl: 7, st: .8 },
};
// ---- what a sound looks like
const V = { _: {}, M: { roll: .80, press: .10, jaw: .02 }, F: { fv: .95, jaw: .08 }, H: { jaw: .16, part: .42, tOut: .9 }, T: { jaw: .16, part: .42, tUp: 1 }, S: { jaw: .07, part: .46, stretchLR: .16, tUp: .55 }, C: { funnel: .46, jaw: .12, part: .22, tUp: .4 }, K: { jaw: .24, part: .34, tBack: 1 }, R: { pucker: .30, funnel: .20, jaw: .17, tBack: .5 }, U: { pucker: .66, funnel: .10, jaw: .15 }, O: { funnel: .38, pucker: .30, jaw: .42 }, A: { jaw: .74, part: .30, lower: .14 }, B: { jaw: .42, part: .34, lower: .08 }, E: { jaw: .54, stretchLR: .18, part: .38, grinLR: .10 }, I: { jaw: .20, stretchLR: .24, part: .42, grinLR: .14, tUp: .2 } };
const HARD = { M: 1, F: 1 }, VOW = { O: 1, A: 1, B: 1, E: 1, I: 1, U: 1 }, spread = o => { const r = {}; for (const k in o) if (k.endsWith('LR')) { r[k.slice(0, -2) + 'L'] = (r[k.slice(0, -2) + 'L'] || 0) + o[k]; r[k.slice(0, -2) + 'R'] = (r[k.slice(0, -2) + 'R'] || 0) + o[k]; } else r[k] = (r[k] || 0) + o[k]; return r; };
for (const k in E) E[k].f = spread(E[k].f); for (const k in V) V[k] = spread(V[k]);
const MOUTH = new Set(['smileL', 'smileR', 'grinL', 'grinR', 'frownL', 'frownR', 'stretchL', 'stretchR', 'upperL', 'upperR', 'dimpleL', 'dimpleR', 'pucker', 'funnel', 'pout', 'part', 'press', 'roll', 'fv', 'lower', 'laugh', 'shrug', 'shift', 'puff', 'jaw']), EYE = new Set(['blinkL', 'blinkR', 'wideL', 'wideR', 'lowL', 'lowR', 'slitL', 'slitR']), HUSH = { press: .1, jaw: .55, part: .5, laugh: .7, shrug: .45, roll: 0, grinL: .72, grinR: .72, stretchL: .7, stretchR: .7 };
let tracks = null; export const loadMouths = async () => { if (tracks) return tracks; try { tracks = await (await fetch('assets/voice/mouth.json')).json(); } catch { tracks = {}; } return tracks; };
const heard = {}; function track(n) { if (heard[n]) return heard[n]; const q = tracks?.[n]; if (!q) return null; const s = []; let t = 0; for (let i = 0; i < q[0].length; i += 2) { t += parseInt(q[0][i + 1], 36) / 100; s.push([q[0][i], t]); } s.forEach((x, i) => x.push(s[i + 1]?.[1] ?? x[1] + .08)); return heard[n] = { s, beats: q[1].map(b => [b[0] / 100, b[1] / 100]), words: q[2].map(x => x / 100), end: t }; }
export const wordAt = (n, i) => track(n)?.words[i] ?? 0;
export async function makeFace(who, body) {
  const buf = await (await fetch(`assets/${who}.face`)).arrayBuffer(), dv = new DataView(buf), n0 = dv.getUint32(0, true), I = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n0))), base = 4 + n0, parts = [];
  body.traverse(o => { const p = I.parts[o.name?.split('.')[0]] || I.parts[o.name?.replace(/_?\d+$/, '')]; if (!o.isMesh || !p || !o.geometry.attributes._sid) return; const g = o.geometry, sid = g.attributes._sid, pa = g.attributes.position, na = g.attributes.normal, m = sid.count, P0 = new Float32Array(p.n * 3), N0 = new Float32Array(p.n * 3), of = new Uint32Array(m); for (let i = 0; i < m; i++) { const s = of[i] = M.round(sid.getX(i)); P0[s * 3] = pa.getX(i); P0[s * 3 + 1] = pa.getY(i); P0[s * 3 + 2] = pa.getZ(i); N0[s * 3] = na.getX(i); N0[s * 3 + 1] = na.getY(i); N0[s * 3 + 2] = na.getZ(i); }
    const S = {}, hit = new Uint8Array(p.n); for (const k in p.s) { const [o0, c] = p.s[k], a = base + o0, idx = new Uint16Array(buf.slice(a, a + c * 2)), d = new Int16Array(buf.slice(a + c * 2, a + c * 8)), nn = new Int8Array(buf.slice(a + c * 8, a + c * 11)); S[k] = { idx, d, nn }; for (const i of idx) hit[i] = 1; }
    const pos = new Float32Array(m * 3), nrm = new Float32Array(m * 3); for (let i = 0; i < m; i++) for (let c = 0; c < 3; c++) { pos[i * 3 + c] = P0[of[i] * 3 + c]; nrm[i * 3 + c] = N0[of[i] * 3 + c]; } const A = new THREE.BufferAttribute(pos, 3), B = new THREE.BufferAttribute(nrm, 3); A.setUsage(THREE.DynamicDrawUsage); B.setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', A); g.setAttribute('normal', B); g.deleteAttribute('_sid'); const live = [], src = []; for (let i = 0; i < p.n; i++) if (hit[i]) src.push(i); for (let i = 0; i < m; i++) if (hit[of[i]]) live.push(i);
    parts.push({ o, S, P0, N0, of, pos, nrm, A, B, live: new Uint32Array(live), src: new Uint32Array(src), dp: new Float32Array(p.n * 3), dn: new Float32Array(p.n * 3) }); });
  const q = I.q, last = {}, F = { I, w: {}, wr: new THREE.Vector3(), lid: [0, 0], eye: I.eye, r: I.r };
  // the muscles, moved
  F.write = w => {
    let same = true; for (const p of parts) for (const k in p.S) if (M.abs((w[k] || 0) - (last[k] ?? -9)) > .004) { same = false; break; } if (same) return false; for (const k in w) last[k] = w[k]; for (const p of parts) for (const k in p.S) last[k] = w[k] || 0;
    for (const p of parts) { const { dp, dn, P0, N0, of, pos, nrm } = p; for (const i of p.src) { const j = i * 3; dp[j] = dp[j + 1] = dp[j + 2] = dn[j] = dn[j + 1] = dn[j + 2] = 0; } for (const k in p.S) { const a = w[k] || 0; if (M.abs(a) < .004) continue; const { idx, d, nn } = p.S[k], c = a * q, e = a / 63; for (let i = 0, j = 0; i < idx.length; i++, j += 3) { const v = idx[i] * 3; dp[v] += d[j] * c; dp[v + 1] += d[j + 1] * c; dp[v + 2] += d[j + 2] * c; dn[v] += nn[j] * e; dn[v + 1] += nn[j + 1] * e; dn[v + 2] += nn[j + 2] * e; } }
      for (const i of p.live) { const s = of[i] * 3, j = i * 3; pos[j] = P0[s] + dp[s]; pos[j + 1] = P0[s + 1] + dp[s + 1]; pos[j + 2] = P0[s + 2] + dp[s + 2]; const x = N0[s] + dn[s], y = N0[s + 1] + dn[s + 1], z = N0[s + 2] + dn[s + 2], l = 1 / (M.sqrt(x * x + y * y + z * z) || 1); nrm[j] = x * l; nrm[j + 1] = y * l; nrm[j + 2] = z * l; } p.A.needsUpdate = p.B.needsUpdate = true; }
    return true; };
  return F;
}
// ---- the one behind it
export class Actor {
  constructor(who) { this.who = who; const h = { josie: 1, tess: 2, zach: 3, dell: 4 }[who] || 5; this.seed = h; this.side = h === 3 ? -1 : 1; this.own = { josie: {}, tess: { smile: 1.12 }, zach: { brow: 1.15 }, dell: { brow: .85, smile: .85 } }[who] || {}; this.t = h * 13.7; this.mood = 'rest'; this.k = 1; this.cur = {}; this.vel = {}; this.w = {}; this.head = [0, 0, 0]; this.sh = 0; this.lean = 0; this.beat = 0; this.nod = 0; this.nodV = 0; this.tilt = 0; this.bt = 1; this.bp = -1; this.bk = 1; this.sac = [0, 0]; this.sacT = 0; this.pop = 0; this.breath = 0; this.brPh = h; this.brA = 1; this.brR = 1; this.line = null; this.cues = []; this.shiver = 0; this.glance = null; this.jaw = 0; this.tick = 0; this.pupil = 0; this.queue = []; this.age = 9; }
  feel(m, k = 1) { if (!E[m]) m = 'rest'; if (m !== this.mood || M.abs(k - this.k) > .2) { this.age = 0; if (M.random() < .55 && this.bp < 0) this.bt = M.min(this.bt, rnd(0, .18)); } this.mood = m; this.k = k; }
  // n: which recording, at: how far it has got. cues: [[seconds, what, how much]]
  say(n, cues, len) { this.line = { n, t: 0, tr: track(n), len, b: 0 }; this.cues = cues || []; this.ci = 0; }
  hush() { this.line = null; this.cues = []; }
  // how somebody takes what is being said to them
  react(cues) { this.take = cues.map(c => [c[0], c[1], c[2]]); this.tt = 0; }
  blink(k = 1) { if (this.bp < 0) { this.bp = 0; this.bk = k; } }
  look(kind, s = 1) { this.glance = { kind, t: s }; }
  step(dt, now, voice) {
    const T = this.t += dt, L = this.line, own = this.own; this.age += dt;
    if (L) { if (now != null) L.t = now; else L.t += dt; while (this.ci < this.cues.length && this.cues[this.ci][0] <= L.t + .12) { const c = this.cues[this.ci++]; if (c[1] === 'look') this.look(c[2], c[3] || 1); else if (c[1] === 'nod') this.nodV += (c[2] || 1) * 2.2; else if (c[1] === 'shake') this.shk = { t: 0, k: c[2] || 1 }; else if (c[1] === 'blink') this.blink(); else if (c[1] === 'g') this.onGesture?.(c[2], c[3]); else this.feel(c[1], c[2] ?? 1); } if (L.t > (L.len || 2) + .3) this.line = null; }
    if (this.take?.length) { this.tt += dt; while (this.take.length && this.take[0][0] <= this.tt) { const c = this.take.shift(); this.feel(c[1], c[2] ?? 1); if (Math.random() < .5) this.nodV += rnd(.4, 1.1); } }
    const e = E[this.mood] || E.rest, k = this.k, w = this.w, tgt = {}; for (const n in e.f) { let v = e.f[n] * k, m = n; if (this.side < 0 && /[LR]$/.test(n)) m = n.slice(0, -1) + (n.endsWith('L') ? 'R' : 'L'); else if (this.side < 0 && n === 'shift') v = -v; const s = /[LR]$/.test(m) ? (m.endsWith('L') ? 1 : -1) * this.side : 0; v *= 1 + s * .09; if (own.smile && m.startsWith('smile')) v *= own.smile; if (own.brow && m.startsWith('brow')) v *= own.brow; tgt[m] = v; }
    // speech: what is coming shapes the mouth before it is heard
    let sp = 0; const vis = {}; if (L?.tr && L.t > -.1 && L.t < L.tr.end + .25) {
      const t = L.t + .045, s = L.tr.s; let sum = .0001, loud = voice == null ? .75 : cl(.35 + voice * 1.0, .35, 1.15); while (L.b < s.length - 1 && s[L.b][2] < t - .16) L.b++; for (let i = L.b; i < s.length && s[i][1] < t + .16; i++) { const [c, a, b] = s[i], mid = (a + b) / 2, h = (b - a) / 2, r = HARD[c] ? .035 : VOW[c] ? .075 : .05, x = M.max(0, M.abs(t - mid) - h * .6) / r, g = M.exp(-x * x) * (HARD[c] ? 2.6 : VOW[c] ? 1.05 : c === '_' ? .8 : .8); sum += g; const o = V[c]; for (const n in o) vis[n] = (vis[n] || 0) + o[n] * g * (n === 'jaw' ? loud : 1); if (c !== '_') sp += g; } for (const n in vis) vis[n] /= sum; sp = cl(sp / sum); }
    this.sp = damp(this.sp || 0, L?.tr ? mix(.35, 1, sp) : 0, 14, dt);
    // the stressed syllables lift the brows, tip the head and sometimes make her blink
    if (L?.tr) { L.bi ??= 0; const B = L.tr.beats; while (L.bi < B.length && B[L.bi][0] - .06 < L.t) { const p = B[L.bi++][1]; if (p > .5) { const s = cl((p - .45) * 1.7, .1, 1); if (M.random() < .72) this.beat = M.max(this.beat, s * rnd(.5, 1)); this.nodV += s * rnd(.5, 1.5) * (M.random() < .82 ? 1 : -.8); this.tiltV = rnd(-1, 1) * s; if (M.random() < .16) this.blink(.9); } } }
    this.beat = damp(this.beat, 0, 4.2, dt); this.beatS = damp(this.beatS || 0, this.beat, 16, dt); this.nodV += (-this.nod * 95 - this.nodV * 11) * dt; this.nod += this.nodV * dt * .5; this.tilt = damp(this.tilt, (L ? this.tiltV || 0 : 0) * .05, 3, dt);
    // every muscle finds its own way there: eyes first, then brows, then mouth
    const lag = this.age, names = new Set([...Object.keys(this.cur), ...Object.keys(tgt)]); for (const n of names) { let v = tgt[n] || 0; const mo = MOUTH.has(n), ey = EYE.has(n); if (mo && this.sp > .01) v *= mix(1, HUSH[n] ?? .85, this.sp); const go = ey ? lag > 0 : mo ? lag > .09 : lag > .04, f = ey ? 15 : mo ? (v > (this.cur[n] || 0) ? 8.5 : 5) : 11; if (!go) continue; let c = this.cur[n] ?? 0, a = this.vel[n] || 0; a += ((v - c) * f * f - a * 2 * f * .82) * dt; c += a * dt; this.cur[n] = c; this.vel[n] = a; if (!v && M.abs(c) < .002 && M.abs(a) < .01) { delete this.cur[n]; delete this.vel[n]; } }
    for (const n in w) w[n] = 0; for (const n in this.cur) w[n] = this.cur[n]; for (const n in vis) w[n] = (w[n] || 0) * (n === 'jaw' ? 1 - .75 * this.sp : 1) + vis[n] * this.sp;
    if (L?.tr) { const hush = 1 - .55 * cl((vis.roll || 0) + (vis.fv || 0)); for (const n of ['grinL', 'grinR', 'part', 'jaw', 'laugh', 'stretchL', 'stretchR', 'upperL', 'upperR']) w[n] = (w[n] || 0) * hush; const rd = 1 - .5 * cl((vis.pucker || 0) + (vis.funnel || 0)); for (const n of ['smileL', 'smileR', 'grinL', 'grinR', 'dimpleL', 'dimpleR', 'stretchL', 'stretchR']) w[n] = (w[n] || 0) * rd; }
    if (e.giggle) { this.gg = damp(this.gg || 0, k, 4, dt); } else this.gg = damp(this.gg || 0, 0, 3, dt); const gig = this.gg > .02 ? (.5 + .5 * M.sin(T * 27)) * (.5 + .5 * M.sin(T * 2.1 + 1)) * this.gg : 0; w.jaw = (w.jaw || 0) + gig * .10; this.gig = gig;
    // small things that never stop
    const sm = (n, s, a) => { w[n] = (w[n] || 0) + a * wob(T * .9, this.seed + s); }; sm('browInL', 1, .045); sm('browInR', 2, .045); sm('browOutL', 3, .035); sm('browOutR', 4, .035); sm('smileL', 5, .035); sm('smileR', 6, .035); sm('lowL', 7, .05); sm('lowR', 7.4, .05); sm('press', 8, .04); sm('shift', 9, .035); sm('cheekL', 10, .03); sm('cheekR', 11, .03);
    this.twT = (this.twT ?? 2) - dt; if (this.twT < 0) { this.twT = rnd(2.2, 7); const c = ['press', 'dimpleL', 'dimpleR', 'browInL', 'browInR', 'lowL', 'roll', 'shift', 'flare', 'smileL', 'browOutL', 'browOutR', 'pout']; this.tw = { n: c[M.random() * c.length | 0], t: 0, d: rnd(.35, 1.1), a: rnd(.12, .38) }; } if (this.tw && !(L && MOUTH.has(this.tw.n))) { const q = this.tw; q.t += dt; const g = M.sin(M.PI * cl(q.t / q.d)); w[q.n] = (w[q.n] || 0) + q.a * g * g; if (q.t > q.d) this.tw = null; }
    const bb = this.beatS; w.browOutL = (w.browOutL || 0) + bb * .34; w.browOutR = (w.browOutR || 0) + bb * .34; w.browInL = (w.browInL || 0) + bb * .22; w.browInR = (w.browInR || 0) + bb * .22; w.wideL = (w.wideL || 0) + bb * .12; w.wideR = (w.wideR || 0) + bb * .12;
    // blinks
    this.bt -= dt; if (this.bt < 0 && this.bp < 0) { this.blink(M.random() < .12 ? .55 : 1); this.bt = (60 / (e.bl || 15)) * rnd(.45, 1.6) * (M.random() < .13 ? .08 : 1); } let bl = 0; if (this.bp >= 0) { this.bp += dt; const p = this.bp; bl = p < .075 ? ss(0, .075, p) : p < .105 ? 1 : 1 - ss(.105, .30, p); bl *= this.bk; if (p > .30) this.bp = -1; } this.bl = bl;
    // breath
    const [br, ba] = e.br || [1, 1]; this.brR = damp(this.brR, br, 1.2, dt); this.brA = damp(this.brA, ba, 1.2, dt); this.brPh += dt * this.brR * (L ? 1.15 : 1) * 1.55; const s = M.sin(this.brPh), up = s > 0 ? M.pow(s, .8) : -M.pow(-s, 1.2); this.breath = damp(this.breath, up * this.brA * (this.sp > .3 ? .4 : 1), 9, dt); w.flare = (w.flare || 0) + M.max(0, this.breath) * .10 * this.brA; if (this.brA > 1.4) w.part = (w.part || 0) + .12 * (this.brA - 1.2);
    // where the head goes with it, and the shoulders
    const h = e.head || [0, 0, 0]; for (let i = 0; i < 3; i++) this.head[i] = damp(this.head[i], h[i] * k * (i ? this.side : 1), 3.2, dt); this.sh = damp(this.sh, (e.sh || 0) * k, 4.5, dt); this.lean = damp(this.lean, (e.lean || 0) * k, 3.2, dt); this.shiver = damp(this.shiver, (e.shiver || 0) * k, 2.5, dt); if (this.shk) { const q = this.shk; q.t += dt; this.shake = M.sin(q.t * 11.5) * .11 * q.k * M.sin(M.PI * cl(q.t / 1.0)); if (q.t > 1.0) { this.shk = null; this.shake = 0; } }
    // eyes: they jump, they rest, they jump. from one eye of the other to the other, now and then to the mouth; away, to think
    this.sacT -= dt; if (this.sacT < 0) { const still = e.st || 0, dart = e.dart || 0; this.sacT = (dart ? rnd(.25, 1.1) : rnd(.5, 2.0)) * (1 + still * 1.2); const r = M.random(); this.spot = [r < .42 ? .030 : r < .84 ? -.030 : 0, r > .84 ? -.062 : 0]; this.sac = [rnd(-1, 1) * mix(.018, .05, dart), rnd(-1, 1) * .014]; if (!this.glance && ((e.away || 0) > M.random() * 1.7 || (L ? .13 : .07) > M.random())) this.glance = { kind: M.random() < .55 ? 'side' : M.random() < .6 ? 'down' : 'up', t: rnd(.45, 1.3) }; if (dart && M.random() < .30 * dart) this.glance = { kind: 'dart', t: rnd(.25, .6) }; }
    let gx = 0, gy = 0; if (e.roll && this.age < 1.1) { const a = cl(this.age / 1.0) * M.PI; gy = -.36 * M.sin(a); gx = .34 * M.cos(a) * this.side; } else if (this.glance) { const G = this.glance; if (G.s == null) { G.s = M.random() < .5 ? -1 : 1; if (this.bp < 0 && M.random() < .5) this.blink(.85); } G.t -= dt; const q = { side: [.34 * G.s, .02], down: [.12 * G.s, .30], up: [.22 * G.s, -.24], dart: [.42 * G.s, -.02], away: [.40 * G.s, .10] }[G.kind] || [0, 0]; gx = q[0]; gy = q[1]; if (G.t < 0) this.glance = null; }
    this.gz = [gx + this.sac[0], gy + this.sac[1]]; this.pupil = damp(this.pupil, { scared: .5, shock: .6, excited: .3, soft: .25, warm: .25, angry: -.25 }[this.mood] || 0, 1.5, dt);
    return w;
  }
}
export const FEEL = E;
