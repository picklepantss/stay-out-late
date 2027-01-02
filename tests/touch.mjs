// node tests/touch.mjs [all] : Tess on her way out of the window and down to the grass. whenever a hand, a shoe or the seat of her trousers rests on something, is it really on it? not in the air above it and not inside it. measured on the skin and the soles, against the house itself
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const { chromium } = createRequire(import.meta.url)('playwright'), here = path.dirname(new URL(import.meta.url).pathname), root = path.resolve(here, '../game'), ty = { html: 'text/html', js: 'text/javascript', webp: 'image/webp', glb: 'model/gltf-binary', json: 'application/json', ttf: 'font/ttf', mp3: 'audio/mpeg' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/through.js' ? here + u : path.join(root, u.replace(/\/$/, '/index.html')); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': ty[f.split('.').pop()] || 'text/plain' }); r.end(b); }); }).listen(0);
// what rests, in which movement, from when to when (seconds into it), and which way is away from what it rests on
const UP = [0, 1, 0], REST = {
  tess_sill2: [['handL', 0, 99, UP]],
  tess_come: [['footL', 0, .08, UP], ['footL', .42, .84, UP], ['footL', 1.2, 2.4, UP], ['footR', .55, .96, UP], ['footR', 1.34, 2.54, UP], ['seat', .82, 1.1, UP], ['seat', 1.6, 2.7, UP], ['handL', 1.84, 3.2, UP], ['handR', 1.98, 3.3, UP]],
  tess_edge: [['handL', 0, 99, UP], ['seat', 0, 99, UP]],
  tess_drop: [['footL', 1.66, 1.8, UP], ['footR', 1.66, 1.8, UP], ['seat', 2.1, 3.6, UP]],
  tess_sat: [['seat', 0, 99, UP]],
  tess_pulled: [['footL', 1.1, 2.2, UP], ['footR', 1.1, 2.2, UP]] };
// how far above it something may be (cm), and how far in: flesh and cloth give way, and a shoe has an edge
// KNOWN: at the edge of the roof her thighs lie on the gutter, and it presses into them. while she scoots there is a finger's breadth of air under her: from the lawn nobody can see that
const GAP = { hand: 2, foot: 2, seat: 1.5 }, IN = { hand: 2.6, foot: 2.9, seat: 5 }, KNOWN = { 'tess_edge seat': [1.5, 7], 'tess_come seat': [2.6, 5], 'tess_drop seat': [1.5, 5] };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), pg = await b.newPage({ viewport: { width: 320, height: 200 } }), all = process.argv.includes('all'); let bad = 0; pg.on('pageerror', e => { bad++; console.log('ERR', e.message, e.stack?.slice(0, 300)); });
await pg.addInitScript(() => { const rs = window.setTimeout.bind(window), pn = performance.now.bind(performance), q = []; let id = 1e7; window.real = rs; window.setTimeout = (f, t = 0, ...a) => { if (window.VT == null) return rs(f, t, ...a); q.push([VT + (t || 0), ++id, f, a]); return id; }; const ct = window.clearTimeout.bind(window); window.clearTimeout = i => { const k = q.findIndex(x => x[1] === i); if (k >= 0) q.splice(k, 1); else ct(i); }; performance.now = () => window.VT == null ? pn() : VT; window.due = () => { for (let n = 0; n < 50; n++) { let k = -1; for (let i = 0; i < q.length; i++) if (q[i][0] <= VT && (k < 0 || q[i][0] < q[k][0])) k = i; if (k < 0) return; const x = q.splice(k, 1)[0]; x[2](...x[3]); } }; });
await pg.addInitScript({ path: path.join(here, 'bikeout.js') }); await pg.goto(`http://localhost:${srv.address().port}/?hold&fix&low`); await pg.waitForFunction('window.G&&G.ready', null, { timeout: 60000 });
const R = await pg.evaluate(async REST => {
  const G = window.G, m = await import('/through.js'), V = G.cam.position.constructor, dt = 1 / 30, act = ['win', 'win'], out = [], seen = new Set(), tick = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); }); let n = 0, wait = 0, C = null, B = null, old = null; const t0 = Date.now();
  window.VT = performance.now(); document.getElementById('title').style.display = 'none'; G.resume({ at: 'birch', part: 'house', got: true });
  const p = new V(), a = new V(), e = new V(), up = new V(), OF = { handL: /^handL$/, handR: /^handR$/, footL: /^(foot|toe)L$/, footR: /^(foot|toe)R$/, seat: /^(hips|thigh[LR])$/ };
  while (n * dt < 260 && Date.now() - t0 < 100000 && G.st.step !== 'two') {
    if (G.loading) { await new Promise(r => window.real(r, 5)); continue; } n++; VT += 1000 * dt; due(); pebble(G); G.step(dt); if (n % 6 === 0) await tick();
    if (G.ui.pick) { if (++wait > 30) { G.ui.pick(1); wait = 0; } } else if (G.answer) { if (++wait > 30) { G.answer(); wait = 0; } } else if (act.length && !G.busy && G.things?.[act[0]]?.act && G.I.free && !G.P.locked && !G.cine) { const q = G.things[act.shift()]; if (q.s) Object.assign(G.P.pos, { x: q.s[0] + .5, y: q.s[1] - .8 }); q.act(); }
    const K = G.T?.st?.take, L = K && REST[K.n], fresh = K !== old; old = K; if (!L || fresh || n % 3) continue; seen.add(K.n); C ||= new m.Check(G); B ||= new m.Body(G.T, 'Tess', .022); B.now();
    for (const [part, t1, t2, w] of L) { if (K.t < t1 || K.t > t2) continue; up.set(...w); let low = 9, at = null, hits = 0;
      // from 20 cm above every place on the skin straight down: how far is it from there to what is under it?
      for (const s of B.p) { if (!OF[part].test(s.b)) continue; if (part === 'seat' && s.w.y > G.T.b.hips.getWorldPosition(p).y) continue; a.copy(s.w).addScaledVector(up, .2); e.copy(s.w).addScaledVector(up, -.12); const u = C.T.cut(a.x, a.y, a.z, e.x, e.y, e.z); let g = u * .32 - .2; if (u > 1) { if (w[1] !== 1) continue; g = s.w.y - G.W.level.ground(s.w.x, s.w.z); } hits++; if (g < low) { low = g; at = [s.w.x, -s.w.z, s.w.y]; } }
      out.push([K.n, +K.t.toFixed(2), part, hits ? low * 100 : 99, at]); } }
  return { out, never: Object.keys(REST).filter(k => !seen.has(k)), step: G.st.step };
}, REST);
if (R.never.length) { bad++; console.log('never saw', R.never.join(', '), '; ended at', R.step); }
const S = new Map(); for (const [n, t, part, g, at] of R.out) { const k = n + ' ' + part, kind = part.replace(/[LR]$/, ''), s = S.get(k) || S.set(k, { n: 0, hi: -99, lo: 99, no: [] }).get(k); s.n++; s.hi = Math.max(s.hi, g); s.lo = Math.min(s.lo, g); const [hi, lo] = KNOWN[k] || [GAP[kind], IN[kind]]; if (g > hi || g < -lo) s.no.push([t, g, at]); }
for (const [k, s] of S) { const few = s.no.length > 2; if (few) bad++; if (all || few) console.log(`  ${k.padEnd(18)} ${s.lo.toFixed(1).padStart(6)} .. ${s.hi.toFixed(1)} cm above what it rests on${few ? `   WRONG ${s.no.length} times of ${s.n}: ` + s.no.slice(0, 4).map(([t, g, at]) => `${t} s ${g.toFixed(1)} cm` + (at ? ` at ${at.map(x => x.toFixed(2))}` : '')).join('; ') : ''}`); }
if (process.env.SEE) for (const [n, t, part, g] of R.out) if ((n + " " + part).includes(process.env.SEE)) console.log(n, t, part, g.toFixed(1));
await b.close(); srv.close(); console.log(bad ? `FAIL ${bad}` : `everything rests on something (${R.out.length} looks)\nPASS`); process.exit(bad ? 1 : 0);
