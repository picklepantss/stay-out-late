// leaving the browser and coming back, on pretend phones that take the sound away in all the ways real ones have been reported to. node tests/sound.mjs [kind …] (ROOT=another copy of the game)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const { chromium } = createRequire(import.meta.url)('playwright'), root = path.resolve(process.env.ROOT || 'game'), ty = { html: 'text/html', js: 'text/javascript', webp: 'image/webp', glb: 'model/gltf-binary', json: 'application/json', ttf: 'font/ttf', mp3: 'audio/mpeg' };
const srv = http.createServer((q, r) => { const f = path.join(root, q.url.split('?')[0].replace(/\/$/, '/index.html')); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': ty[f.split('.').pop()] || 'text/plain' }); r.end(b); }); }).listen(0), bad = [], say = (ok, t) => { console.log(ok ? 'ok  ' : 'BAD ', t); if (!ok) bad.push(t); };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
// kind: what this phone does to a sound that was running when somebody left. tap: does it need a finger to come back?
const KIND = { good: 0, late: 0, mute: 0, frozen: 0, throws: 0, finger: 1, dead: 2, silent: 1 };
const phone = kind => {
  let hidden = false, left = 0, came = 0, finger = -1e9; const Real = window.AudioContext, now = () => performance.now(); window.all = []; window.made = 0;
  Object.defineProperty(document, 'hidden', { get: () => hidden }); Object.defineProperty(document, 'visibilityState', { get: () => hidden ? 'hidden' : 'visible' }); for (const e of ['touchend', 'click', 'keydown']) window.addEventListener(e, () => { finger = now(); }, true); const byHand = () => now() - finger < 60, never = () => new Promise(() => { });
  window.AudioContext = class extends Real {
    constructor() { super(); made++; this.hurt = 0; this.ears = super.createAnalyser(); this.ears.fftSize = 2048; this.gate = super.createGain(); this.gate.connect(this.ears); this.ears.connect(super.destination); all.push(this); if (left && !byHand()) { this.hurt = 1; super.suspend(); } }
    get destination() { return this.gate || super.destination; }
    get state() { return this.lie || super.state; }
    take() { this.hurt = 1; this.cycle = 0; this.lie = 'interrupted'; super.suspend(); }
    suspend() { this.lie = null; this.cycle = 1; return super.suspend(); }
    resume() {
      if (!this.hurt || kind === 'good') { this.lie = null; return super.resume(); } const ago = now() - came, heal = () => { this.hurt = 0; this.lie = null; this.gate.gain.value = 1; return super.resume(); };
      if (kind === 'late') return ago > 1000 ? heal() : never();                                    // not ready yet: no answer
      if (kind === 'mute') return ago > 250 ? heal() : never();
      if (kind === 'throws') return ago > 700 ? heal() : Promise.reject(new DOMException('not now', 'InvalidStateError'));
      if (kind === 'frozen') { if (this.cycle === 1 && this.once) return heal(); this.once = 1; this.cycle = 0; this.lie = 'running'; return Promise.resolve(); }      // says it runs, and does not
      if (kind === 'finger') return byHand() ? heal() : never();
      if (kind === 'silent') { if (byHand() || now() - finger < 300 && this.cycle) return heal(); this.lie = null; this.gate.gain.value = 0; return super.resume(); }      // the clock goes, nothing is heard
      if (kind === 'dead') { if (this === all[0]) return never(); return byHand() ? heal() : never(); }
    }
    loud() { const d = new Float32Array(2048); this.ears.getFloatTimeDomainData(d); return Math.sqrt(d.reduce((a, x) => a + x * x, 0) / 2048); }
  }; window.webkitAudioContext = undefined;
  window.go = on => { hidden = !on; if (on) came = now(); else { left = now(); for (const c of all) if (c.state !== 'closed') c.take(); } document.dispatchEvent(new Event('visibilitychange', { bubbles: true })); };
  window.hear = async () => { let m = 0; const c = all.at(-1); for (let i = 0; i < 12; i++) { const t = c.currentTime; await new Promise(r => setTimeout(r, 40)); if (c.currentTime > t) m = Math.max(m, c.loud()); } return m; };
};
const one = async kind => {
  const cx = await b.newContext({ viewport: { width: 300, height: 520 }, hasTouch: true, isMobile: true }), p = await cx.newPage(), need = KIND[kind]; p.on('pageerror', e => say(false, `${kind}: error ${e.message}`)); await p.addInitScript(phone, kind); await p.goto(`http://localhost:${srv.address().port}/?low&fix`); await p.waitForFunction(() => window.G && G.ready && document.body.classList.contains('ready'), null, { timeout: 90000 });
  await p.tap('#begin'); await p.evaluate(() => { G.resume({ x: -3.5, y: 6.5, yaw: 1, called: true }); }); await p.waitForTimeout(3500); const before = await p.evaluate(() => { G.S?.music(.2, false); G.S?.cr.setTargetAtTime(.3, G.S.c.currentTime, .1); return hear(); });
  // away for three seconds: nothing goes on
  const a = await p.evaluate(async () => { const t0 = performance.now(); window.waited = null; const w = G.wait(1.5).then(() => { window.waited = performance.now(); }); go(false); const g = G.t; await new Promise(r => setTimeout(r, 3000)); return { g: G.t - g, early: !!window.waited }; });
  const back = await p.evaluate(() => { window.t1 = performance.now(); go(true); const g = G.t; return new Promise(r => { const f = () => G.t > g ? r(performance.now() - t1) : requestAnimationFrame(f); f(); }); }); await p.waitForTimeout(2600); let after = await p.evaluate(() => hear()), taps = 0; const self = after; while (after < before * .2 && taps < 4) { taps++; await p.touchscreen.tap(200, 200); await p.waitForTimeout(1300); after = await p.evaluate(() => hear()); }
  const z = await p.evaluate(() => ({ waited: window.waited && window.waited - t1, made, cr: G.S?.crg?.gain?.value ?? G.S?.crg?.value, mus: G.S?.mus.gain.value }));
  say(before > .001 && after > before * .2, `${kind}: the sound is back ${taps ? `after ${taps} tap${taps > 1 ? 's' : ''}` : 'by itself'} (${before.toFixed(4)} → ${self.toFixed(4)} → ${after.toFixed(4)}, built ${z.made}×)`); say(taps <= need, `${kind}: with no more than ${need} taps`); say(a.g === 0 && !a.early && z.waited > 300, `${kind}: everything stood still meanwhile (${a.g.toFixed(2)} s, goes on after ${(back / 1000).toFixed(2)} s, the wait ended ${(z.waited / 1000).toFixed(2)} s after coming back)`); if (z.cr != null) say(Math.abs(z.cr - .3) < .08, `${kind}: the crickets are as loud as before (${z.cr.toFixed(2)})`); await cx.close();
};
const L = process.argv.slice(2), K = L.length ? L : Object.keys(KIND); for (let i = 0; i < K.length; i += 2) await Promise.all(K.slice(i, i + 2).map(k => one(k).catch(e => say(false, k + ': ' + e.message.slice(0, 200)))));
console.log(bad.length ? 'FAIL ' + bad.length : 'PASS'); await b.close(); srv.close(); process.exit(bad.length ? 1 : 0);
