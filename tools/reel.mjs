// reel.mjs: the real game on a clock of its own, so that it can be played, filmed and measured on a machine without a graphics card.
//
// The game only ever asks three clocks what time it is: performance.now / setTimeout, the sound's currentTime, and CSS animations.
// Here all three move only when we say so, together, however long a picture takes to draw. What comes out is what a player with a
// fast computer would have seen and heard: same timing, same voices, same mouths.
//
//   import { open } from './reel.mjs';
//   const g = await open({ w: 640, h: 360 });
//   await g.start('{"at":"camp","part":"plan"}');        // or null for the title
//   await g.film('out', { fps: 3, until: 'G.st.step==="gary"', max: 120 });
//   await g.close();
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { spawn, spawnSync } from 'child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(new URL(import.meta.url).pathname), TY = { html: 'text/html', js: 'text/javascript', webp: 'image/webp', png: 'image/png', glb: 'model/gltf-binary', json: 'application/json', ttf: 'font/ttf', mp3: 'audio/mpeg' };

export function serve(root = path.resolve(here, '../game')) {
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': TY[f.split('.').pop()] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
  return srv;
}

// ------------------------------------------------ runs inside the page, before the game does
function clockwork({ secs, rate }) {
  const real = { now: performance.now.bind(performance), set: window.setTimeout.bind(window), clear: window.clearTimeout.bind(window) };
  const R = window.R = { t: 0, real, wait: 0, log: [], rate, secs, free: true, at0: null };
  let id = 1; const T = new Map();
  performance.now = () => R.t;
  const arm = (f, ms, a, every) => { T.set(id, { at: R.t + Math.max(0, +ms || 0), f, a, every: every ? Math.max(1, +ms || 1) : 0, n: id }); return id++; };
  window.setTimeout = (f, ms, ...a) => arm(f, ms, a, false); window.setInterval = (f, ms, ...a) => arm(f, ms, a, true);
  window.clearTimeout = window.clearInterval = i => { T.delete(i); };
  const ring = () => { for (let k = 0; k < 400; k++) { let b = null; for (const x of T.values()) if (x.at <= R.t && (!b || x.at < b.at || x.at === b.at && x.n < b.n)) b = x; if (!b) return; if (b.every) b.at += b.every; else T.delete(b.n); try { b.f(...b.a); } catch (e) { console.error(e); } } };
  // things that take as long as they take (reading files, unpacking a voice) cost no game time at all
  const slow = (o, k) => { const f = o[k]; o[k] = function (...a) { R.wait++; const p = f.apply(this, a); p.then(() => R.wait--, () => R.wait--); return p; }; }; slow(window, 'fetch');
  // the sound: rendered offline, and held still between two steps of the game
  const Off = window.OfflineAudioContext; slow(BaseAudioContext.prototype, 'decodeAudioData');
  const hush = Off.prototype.suspend, go = Off.prototype.resume;
  window.AudioContext = window.webkitAudioContext = class extends Off {
    constructor() {
      super(2, rate * secs, rate); R.ac = this; R.at0 = R.t / 1000; R.ahead = 0;
      Object.defineProperty(this, 'state', { get: () => 'running' }); Object.defineProperty(this, 'onstatechange', { set() { }, get: () => null });
      this.resume = this.suspend = this.close = async () => { }; R.first = hush.call(this, 0); R.done = this.startRendering();
    }
  };
  R.sound = async dt => { const c = R.ac; if (!c) return; if (R.first) { await R.first; R.first = null; } R.ahead += dt; const to = R.ahead; if (to >= secs - .1) return; if (to * rate < Math.ceil((c.currentTime * rate + 1) / 128) * 128) return; const p = hush.call(c, to); go.call(c); await p; };
  const A = new WeakMap();
  const css = () => { for (const a of document.getAnimations()) { let s = A.get(a); if (!s) { A.set(a, s = { t: R.t }); a.pause(); } const e = a.effect.getComputedTiming().endTime, x = R.t - s.t; if (x >= e) a.finish(); else a.currentTime = x; } };
  const beat = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); });
  const $ = i => document.getElementById(i), was = {};
  const note = (k, v) => { if (was[k] !== v) { was[k] = v; R.log.push([+(R.t / 1000).toFixed(2), k, v]); } };
  R.look = () => { const G = window.G; if (!G?.ready) return; note('line', $('say').classList.contains('on') ? ($('who').textContent || '(thinks)') + ': ' + $('line').textContent : ''); note('note', $('note').classList.contains('on') ? $('note').textContent : ''); note('mem', $('mem').classList.contains('on') ? $('mem').textContent.trim() : ''); note('card', $('card').classList.contains('on') ? $('card').innerText : ''); note('hint', $('hint').textContent); note('help', $('help').classList.contains('on') ? $('help').textContent : ''); note('ring', $('ring2').classList.contains('on') ? $('ring2').innerText : ''); note('choice', $('choice').classList.contains('on') ? [...$('choice').children].map(b => b.textContent).join(' / ') : ''); note('step', G.st?.step); note('cine', typeof G.cine === 'string' ? G.cine : G.cine ? 'yes' : ''); note('locked', !!(G.P?.locked || G.cine)); note('best', G.best && G.things[G.best] ? `${G.things[G.best].verb} ${G.things[G.best].name}` : ''); note('fade', G.fade); };
  // one step of everything. each: what to do after every step (a bot that steers, a probe that measures)
  R.each = new Set();
  R.adv = async (s, hz = 60) => {
    for (let k = Math.round(s * hz); k > 0; k--) {
      const t0 = real.now(); while (R.wait > 0 || window.G?.loading) { await new Promise(r => real.set(r, 4)); if (real.now() - t0 > 90000) throw Error('waited 90 s for a file'); }
      R.t += 1000 / hz; ring(); await beat(); if (window.G?.ready && !G.loading) { G.step(1 / hz); for (const f of R.each) f(1 / hz); } await R.sound(1 / hz); css(); R.look(); await beat();
    }
  };
  // while the title opens the clock goes by itself
  const run = () => { if (!R.free) return; R.t += 8; ring(); real.set(run, 8); }; real.set(run, 8);
  R.take = async () => { R.free = false; for (const f of ['opacity']) { const c = $('c'); c.style.transition = 'none'; c.style[f] = 1; } };
  // the walking bot: looks where it wants to go the way a hand on a mouse does, and lets the real W key do the walking
  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  R.steer = (x, y, rate = 2.6) => { R.aim = [x, y, rate]; }; R.each.add(dt => { if (!R.aim || !G.P) return; const [x, y, q] = R.aim, p = G.sim && G.r ? G.r : G.P.pos, e = wrap(Math.atan2(x - p.x, -(y - p.y)) - G.P.cy), v = Math.max(-q, Math.min(q, e * 4)); G.I.look.x -= v * dt / .0026; G.I.lastLook = R.t / 1000; });
  R.wav = async () => { const c = R.ac; if (!c) return null; const end = Math.min(secs, R.ahead); go.call(c); const b = await R.done, n = Math.floor(end * rate), o = new Int16Array(n * 2), a = b.getChannelData(0), z = b.getChannelData(1); for (let i = 0; i < n; i++) { o[2 * i] = Math.max(-1, Math.min(1, a[i])) * 32767; o[2 * i + 1] = Math.max(-1, Math.min(1, z[i])) * 32767; } const u = new Uint8Array(o.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); };
}

let screen = null;
// Mesa draws about twice as fast as Chromium's own software renderer, but it wants a screen
export async function display() {
  if (process.env.DISPLAY || screen !== null) return; if (spawnSync('which', ['Xvfb']).status !== 0) { screen = false; return; }
  for (let n = 90; n < 130; n++) { if (fs.existsSync(`/tmp/.X${n}-lock`)) continue; const p = spawn('Xvfb', [`:${n}`, '-screen', '0', '1920x1200x24'], { stdio: 'ignore' }); await new Promise(r => setTimeout(r, 700)); if (p.exitCode === null && fs.existsSync(`/tmp/.X${n}-lock`)) { screen = p; process.env.DISPLAY = `:${n}`; p.unref(); return; } } screen = false;
}

export async function open({ w = 640, h = 360, phone = false, low = false, query = '', secs = 900, rate = 32000, root, quiet = false, scale = 1 } = {}) {
  await display(); const srv = serve(root), mesa = !!process.env.DISPLAY;
  const b = await chromium.launch({ headless: !mesa, args: mesa ? ['--use-gl=angle', '--use-angle=gl', '--ignore-gpu-blocklist', '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE localhost', '--disable-background-networking', '--disable-component-update', '--hide-scrollbars'] : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const cx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: scale, ...(phone ? { hasTouch: true, isMobile: true } : {}) }), pg = await cx.newPage(); const bad = [];
  pg.on('pageerror', e => { bad.push(e.message); console.log('ERR', e.message, (e.stack || '').split('\n').slice(0, 4).join(' | ')); }); pg.on('console', m => { if (m.type() === 'error') { bad.push(m.text()); console.log('PAGE', m.text().slice(0, 300)); } });
  await pg.addInitScript(clockwork, { secs, rate }); await pg.goto(`http://localhost:${srv.address().port}/?hold&fix${low ? '&low' : ''}${query}`); await pg.waitForFunction('window.G&&G.ready', null, { timeout: 120000 }); await pg.evaluate('R.take()');
  const g = { pg, b, srv, bad, w, h, phone, shots: [] };
  g.js = (f, a) => pg.evaluate(f, a); g.adv = s => pg.evaluate(s => R.adv(s), s); g.now = () => pg.evaluate('R.t/1000');
  // start: null plays from the title; otherwise whatever G.resume takes
  g.start = async s => { if (!s) return; await pg.evaluate(s => { G.S.start(); G.I.free = true; document.getElementById('title').classList.add('gone'); G.resume(s); }, typeof s === 'string' ? JSON.parse(s) : s); await g.adv(.1); };
  g.shot = async (file, o = {}) => { await pg.evaluate('G.draw()'); return pg.screenshot({ path: file, ...(file && /jpg$/.test(file) ? { type: 'jpeg', quality: 86 } : {}), ...o }); };
  g.until = async (cond, max = 60, every = .1) => { const f = typeof cond === 'string' ? cond : `(${cond})()`; for (let t = 0; t < max; t += every) { if (await pg.evaluate(f)) return true; await g.adv(every); } return false; };
  // keys are the real ones. a tap lasts a tenth of a second
  g.key = async (k, s = .1) => { await pg.keyboard.down(k); await g.adv(s); await pg.keyboard.up(k); };
  // films dir/0001.jpg … : fps pictures per second of game time, until something is true. between: called for each picture, to play meanwhile
  g.film = async (dir, { fps = 2, until = null, max = 60, between = null, from = 0 } = {}) => { fs.mkdirSync(dir, { recursive: true }); const L = []; for (let i = 0; i < max * fps; i++) { if (until && await pg.evaluate(until)) break; await between?.(i); await g.adv(1 / fps); const t = await g.now(), n = String(g.shots.length + 1 + from).padStart(5, '0'); await g.shot(`${dir}/${n}.jpg`); g.shots.push(t); L.push(t); } return L; };
  g.log = () => pg.evaluate('R.log');
  g.wav = async file => { const s = await pg.evaluate('R.wav()'); if (!s) return null; const d = Buffer.from(s, 'base64'), hd = Buffer.alloc(44); hd.write('RIFF', 0); hd.writeUInt32LE(36 + d.length, 4); hd.write('WAVEfmt ', 8); hd.writeUInt32LE(16, 16); hd.writeUInt16LE(1, 20); hd.writeUInt16LE(2, 22); hd.writeUInt32LE(rate, 24); hd.writeUInt32LE(rate * 4, 28); hd.writeUInt16LE(4, 32); hd.writeUInt16LE(16, 34); hd.write('data', 36); hd.writeUInt32LE(d.length, 40); fs.writeFileSync(file, Buffer.concat([hd, d])); return pg.evaluate('R.at0'); };
  g.close = async () => { await b.close(); srv.close(); if (screen && screen.kill) { screen.kill(); screen = null; delete process.env.DISPLAY; } };
  return g;
}
