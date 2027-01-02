// Getting about the yard, and the camera over her shoulder.
import * as THREE from 'three';
import { ground, level, steps, climbing } from './world.js';
const cl = (x, a, b) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), ss = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
// x east, y north, like the art scripts
export const gate = { open: false }, OPEN = -1.42;        // it opens away from the yard, towards the drive
// keeps somebody where there is room for them. what is in the way is read off the models, in solid.js. extra: how far this part of the story lets her go
export function solve(p, from) { const L = level(); L.extra?.(p); return L.solid ? L.solid.push(p, from) : p; }
const TIP = [-.22, -.11, .11, .22], ease = (o, k, to, w, dt) => { const v = o[k + 'v'] || 0, d = o[k] - to, j = (v + w * d) * dt, e = Math.exp(-w * dt); o[k] = to + (d + j) * e; o[k + 'v'] = (v - w * j) * e; };        // ease: it gets there softly, and sets off softly, too
export class Player {
  constructor(J, cam, I) { Object.assign(this, { J, cam, I }); this.pos = { x: 2.92, y: .95 }; this.yaw = Math.PI; this.v = 0; this.vel = { x: 0, y: 0 }; this.y = .27; this.cy = Math.PI; this.cp = .10; this.dist = 2.5; this.d = 2.5; this.cam3 = new THREE.Vector3(); this.piv = new THREE.Vector3(2.92, 1.6, -.95); this.st = { speed: 0, yawRate: 0, look: null, hold: null, sit: 0, swingV: 0 }; this.locked = true; this.steps = 0; this.sh = .36; this.auto = null; }
  // yaw: 0 faces the house (south, +z), pi faces the sunset end of the yard
  face(x, y) { this.want = Math.atan2(x - this.pos.x, -(y - this.pos.y)); }
  // something in the way: she slows down before she gets there, and turns along it instead of leaning into it
  along(dx, dy, sp) {
    const S = level().solid, o = this.o ||= { x: 0, y: 0 }, p = this.pos, f = .22 + this.v * .14; if (!S || this.noclip) return [dx, dy, sp]; const far = S.room(p.x + dx * f, p.y + dy * f, o); let into = -(dx * o.x + dy * o.y); if (into > 0) sp += Math.min(0, .9 - sp) * ss(.40, .05, far) * into;
    const near = S.room(p.x + dx * .22, p.y + dy * .22, o), w = ss(.44, .15, near); into = -(dx * o.x + dy * o.y); if (into > 0 && w > 0) { const x = dx + o.x * into * w, y = dy + o.y * into * w, l = Math.hypot(x, y); sp *= l; if (l > .25) { dx = x / l; dy = y / l; } } return [dx, dy, sp];
  }
  // nobody runs into a wall at full speed and stands still from one moment to the next: what would take her into it within a tenth of a second is taken off before
  soft(x, y) { const S = level().solid, o = this.o ||= { x: 0, y: 0 }, r = this.go ||= { x: 0, y: 0 }; r.x = x; r.y = y; if (S && !this.noclip) for (let k = 0; k < 2; k++) { const v = Math.hypot(r.x, r.y); if (v < .05) break; const T = Math.min(.1, .28 / v), e = level().extra; if (e) { const a = this.ge ||= {}; const x0 = a.x = this.pos.x + r.x * T, y0 = a.y = this.pos.y + r.y * T; e(a); r.x += (a.x - x0) / T; r.y += (a.y - y0) / T; } const g = S.room(this.pos.x + r.x * T, this.pos.y + r.y * T, o) - S.R; if (g >= 0) break; const q = Math.min(-g / T, Math.max(0, -(r.x * o.x + r.y * o.y))); r.x += o.x * q; r.y += o.y * q; } return r; }
  // the nearest place where both her feet stand equally high. null: she is standing in one
  flat() {
    const S = level().solid, p = this.pos, o = this.o ||= { x: 0, y: 0 }, even = (x, y) => { const g = ground(x, -y); for (let i = 0; i < 16; i++) { const a = i * .7854, r = i < 8 ? .12 : .22; if (Math.abs(ground(x + r * Math.cos(a), -y - r * Math.sin(a)) - g) > .02) return false; } return true; };
    if (!even(p.x, p.y)) for (let r = .08; r < .7; r += .06) for (let i = 0; i < 16; i++) { const a = i * .3927, x = p.x + r * Math.cos(a), y = p.y + r * Math.sin(a); if (even(x, y) && !(S && S.room(x, y, o) < .32)) return [x, y]; } return null;
  }
  // and when she stands, she does not stand with her elbow against a wall: she shifts away from it a little
  apart(dt) { const S = level().solid, a = this.ap ||= { x: 0, y: 0 }, o = this.o ||= { x: 0, y: 0 }; let k = 0; if (S && !this.locked && !this.auto && !this.st.busy && this.v < .4) k = Math.max(0, .44 - S.room(this.pos.x, this.pos.y, o)) * 3; if (k > .3) k = .3; a.x = damp(a.x, k ? o.x * k : 0, 7, dt); a.y = damp(a.y, k ? o.y * k : 0, 7, dt); if (Math.abs(a.x) + Math.abs(a.y) > .004) { this.pos.x += a.x * dt; this.pos.y += a.y * dt; } }
  // where there is no room under her for her feet they stand where there is some, and the rest of her comes after them: nobody stands leaning out over a step
  after(dt) { const F = this.J.feet?.(), b = this.af ||= { x: 0, y: 0 }, on = F && F.ok && !F.walk && !this.auto && !this.st.take && !this.st.sit, x = on ? (F.L.qx + F.R.qx) / 2 || 0 : 0, y = on ? -(F.L.qz + F.R.qz) / 2 || 0 : 0; b.x += (30 * x - 11 * b.x) * dt; b.y += (30 * y - 11 * b.y) * dt; if (Math.abs(b.x) + Math.abs(b.y) > .002) { this.pos.x += b.x * dt; this.pos.y += b.y * dt; } }
  move(dt) {
    const { I, J } = this; let m = this.locked ? { x: 0, y: 0, mag: 0 } : I.move, run = I.run; let dx = 0, dy = 0, sp = 0;
    let near = null; if (this.auto) { const A = this.auto, way = A.way ||= this.noclip || !level().solid ? [[A.x, A.y]] : level().solid.way(this.pos.x, this.pos.y, A.x, A.y); if (!way.length) way.push([A.x, A.y]); if (!A.on) { A.on = true; let L = 0, x = this.pos.x, y = this.pos.y; for (const w of way) { L += Math.hypot(w[0] - x, w[1] - y); [x, y] = w; } A.t = Math.max(A.t, 1.8 + L * 1.5); } if (way.length > 1 && Math.hypot(way[0][0] - this.pos.x, way[0][1] - this.pos.y) < .16) way.shift(); if (A.into && way.length < 2) this.noclip = true; const ax = way[0][0] - this.pos.x, ay = way[0][1] - this.pos.y, l = Math.hypot(ax, ay); if (l < .06 && way.length < 2 || (A.t -= dt) < 0) { this.auto = null; A.done?.(); } else { dx = ax / l; dy = ay / l; sp = way.length > 1 ? A.v || 1.25 : Math.min(A.v || 1.25, l * 2 + .15); if (way.length < 2 && l < .5) near = l + .07; } }
    else if (m.mag > 0) { const s = Math.sin(this.cy), c = Math.cos(this.cy); const fx = s, fz = c, rx = -c, rz = s; const wx = fx * m.y + rx * m.x, wz = fz * m.y + rz * m.x; [dx, dy, sp] = this.along(wx, -wz, this.sneak ? (I.mode === 'keys' || run ? 1 : .35 + m.mag * .65) * (run ? 1.75 : 1.2) : run ? 3.35 : I.mode === 'keys' ? 1.62 : .55 + m.mag * 1.1); }
    // steps are taken one at a time, and nobody hurries over a kerb
    if (sp > 0) { const E = steps(this.pos.x, -this.pos.y, Math.sin(this.yaw), Math.cos(this.yaw), this.E ||= []), on = far => E.find(e => e[0] > -.16 && e[0] < far), a = on(.34 + this.v * .5); if (a) { if (E.some(e => e !== a && e[1] * a[1] > 0 && Math.abs(e[0] - a[0]) < .6)) sp = Math.min(sp, run ? 1.5 : .60); else if (on(.24 + this.v * .24)) sp = Math.min(sp, run ? 2.7 : 1.1); } }
    // she weighs something: setting off, stopping and turning take her about as long as they take people. vt: how fast she wants to go, va: how fast that is changing
    const pv = this.v, pace = (vt, w) => { const d = this.v - vt, j = (this.va || 0) + w * d, e = Math.exp(-w * dt); this.v = Math.max(0, vt + (d + j * dt) * e); this.va = ((this.va || 0) - w * j * dt) * e; };
    if (sp > 0) {
      const h = Math.atan2(dx, -dy); let df = wrap(h - this.yaw); if (Math.abs(df) > 2.5 && df * (this.yr || 0) < -.5) df -= 2 * Math.PI * Math.sign(df);        // once she is going round one way she goes on that way
      const a = Math.abs(df), most = Math.min(this.auto ? 3.5 : 4.9, 1.6 + 5.2 / Math.max(this.v, .2)); this.yr = damp(this.yr || 0, cl(df * 6, -most, most), 13, dt); this.yaw += Math.abs(this.yr * dt) > a ? df : this.yr * dt;
      pace(sp * mix(.38 + .62 * Math.max(0, Math.cos(df)), .06, ss(1.5, 2.3, a)), sp > this.v ? 7 : 9); this.want = null; }
    else { pace(0, 7.5); if (this.v < .04) this.v = this.va = 0; if (this.want != null) { const df = wrap(this.want - this.yaw); this.yr = damp(this.yr || 0, cl(df * 5, -3.4, 3.4), 14, dt); this.yaw += this.yr * dt; if (Math.abs(df) < .02) { this.want = null; } } else this.yr = damp(this.yr || 0, 0, 14, dt); }
    if (sp === 0 && !this.noclip) this.after(dt); const ox = this.pos.x, oy = this.pos.y, go = this.soft(Math.sin(this.yaw) * this.v, -Math.cos(this.yaw) * this.v); this.pos.x += go.x * dt; this.pos.y += go.y * dt; if (!this.noclip) { if (sp === 0) this.apart(dt); const ix = this.pos.x, iy = this.pos.y; solve(this.pos, { x: ox, y: oy });
      // what suddenly stands where she stands (a bicycle on its stand, a gate) pushes her aside. it does not throw her
      const px = this.pos.x - ix, py = this.pos.y - iy, l = Math.hypot(px, py), most = (Math.hypot(go.x, go.y) * 1.5 + 1.3) * dt; if (l > most && l < .6) { this.pos.x = ix + px / l * most; this.pos.y = iy + py / l * most; } } const got = Math.hypot(this.pos.x - ox, this.pos.y - oy) / Math.max(dt, 1e-4); this.v = Math.min(this.v, damp(this.v, Math.max(got, 0), 12, dt) + .02 * (sp > 0)); if (got < .1 && sp > 0 && this.v < .5) this.v = Math.min(this.v, .12); this.real = got;
    this.st.rem = near ?? (sp > 0 ? 0 : Math.max(0, .267 * this.v + .0178 * (this.va || 0)));        // how far she still goes before she stands: her last step lands there
    { const g = climbing(this.pos.x, -this.pos.y, Math.sin(this.yaw), Math.cos(this.yaw), this.v, this.st.rem); if (Math.hypot(ox - (this.ax ?? ox), oy - (this.ay ?? oy)) > .8) { this.y = g; this.vy = 0; } this.ax = this.pos.x; this.ay = this.pos.y; const d = this.y - g, j = (this.vy || 0) + 13 * d, e = Math.exp(-13 * dt); this.y = g + (d + j * dt) * e; this.vy = ((this.vy || 0) - 13 * j * dt) * e; } this.st.speed = this.v; this.st.to = sp; this.st.yawRate = this.yr; this.st.accel = (this.v - pv) / Math.max(dt, .001);
    if (this.v > .15) { const a = Math.floor(J.prev * 2 + .02), b = Math.floor(J.phase * 2 + .02); if (a !== b) { this.steps++; this.onstep?.(this.v, level().hard(this.pos.x, this.pos.y)); } }
  }
  body(dt) { const r = this.J.root; r.position.set(this.pos.x, this.y, -this.pos.y); r.rotation.set(0, this.yaw, 0); }
  camera(dt, snap) {
    const { I, cam, piv } = this, now = performance.now() / 1000, idle = now - I.lastLook, S = level().solid, port = cam.aspect < 1, was = this.cy; if (!this.camLock) { this.cy -= I.look.x * .0026; this.cp = cl(this.cp + I.look.y * .0021, -.50, .85); }
    // it comes round behind her when nobody holds it, and it starts and stops doing that softly
    let turn = this.round || 0, tip = 0; if (this.v > .4 && idle > 1.1 && !this.auto) { const d = wrap(this.yaw - this.cy); turn += Math.sin(d) * (Math.abs(d) > 2.6 ? .25 : .95) * Math.min(1, this.v / 1.6); tip = (.10 - this.cp) * .7; } this.cyv = damp(this.cyv || 0, turn, 5, dt); this.cpv = damp(this.cpv || 0, tip, 5, dt); this.cy += this.cyv * dt; this.cp += this.cpv * dt;
    this.cu = damp(this.cu || 0, this.closeUp ? 1 : 0, 3, dt); this.fa = damp(this.fa || 0, this.far || 0, snap ? 1e3 : 2, dt); const want = (port ? 3.0 : 2.55) - this.cu * .95 + this.v * .10 + this.fa, s = Math.sin(this.cy), c = Math.cos(this.cy), cp = Math.cos(this.cp), sp = Math.sin(this.cp);
    piv.x = damp(piv.x, this.pos.x, snap ? 1e3 : 14, dt); piv.z = damp(piv.z, -this.pos.y, snap ? 1e3 : 14, dt); const hh = this.J.P ? this.J.P.head.y + this.J.root.position.y - this.y : 0; this.tall = Math.max(this.tall || 0, hh); this.low = damp(this.low || 0, Math.max(0, this.tall - .14 - hh) * .85, snap ? 1e3 : 6, dt); piv.y = damp(piv.y, this.y + 1.36 + this.cu * .10 - this.low, snap ? 1e3 : 8, dt);        // (low: when she gets down on the ground, so does the camera)
    // over her shoulder, as far as there is room beside her
    const py = piv.y, ah = py + .05; let side = (port ? .16 : .42) - this.cu * .06; if (S) { let k = .06; while (k < side + .2 && !S.full(piv.x - c * k, -piv.z - s * k, ah)) k += .04; side = cl(k - .2, 0, side) * ss(.35, .8, this.d); } if (snap) { this.sh = side; this.shv = 0; } else ease(this, 'sh', side, side < this.sh ? 11 : 3.5, dt);
    const ax = piv.x - c * this.sh, ay = -piv.z - s * this.sh, high = d => Math.max(py + sp * d + .05, ground(ax, -ay) + .18); let to = want, free = 9;
    if (S) {
      // what is about to come between them, going on like this, is there already: so it never has to jump
      this.cr = damp(this.cr || 0, snap ? 0 : wrap(this.cy - was) / Math.max(dt, .001), 12, dt); const p = cl(this.cr * .22, -.7, .7), p0 = Math.min(0, p), p1 = Math.max(0, p), t = snap ? 0 : .14 * this.v, x = ax + Math.sin(this.yaw) * t, y = ay - Math.cos(this.yaw) * t, F = S.fan(x, y, ah, this.cy, cp, sp, p0 - .72, p1 + .72, want), off = (a, b) => Math.max(0, a - p1, p0 - b);
      let l = want, r = want; for (let i = 0; i < F.n; i++) { const a = F.a[i], e = off(a, a), h = F.h[i]; to = Math.min(to, h - .18 + 3 * Math.max(0, e - .05)); if (e < .05) free = Math.min(free, h - .18); if (Math.abs(a - .5) < .05) r = Math.min(r, h); if (Math.abs(a + .5) < .05) l = Math.min(l, h); }
      for (const b of TIP) { const q = this.cp + b, go = k => S.ray(x, y, ah, this.cy, Math.cos(q), Math.sin(q), want, k); let k = go(.3); for (let i = 0; i < F.thin.length; i += 3) if (Math.abs(F.thin[i + 2] - k) < .35 && off(F.thin[i], F.thin[i + 1]) < .1) { k = go(k + .35); break; } to = Math.min(to, k - .18 + 3 * Math.abs(b)); }
      // it goes past a post, and past somebody, in front or behind, but not through them
      let by = 0; const past = (a, b, m, w, e) => { const k = (a + b) / 2, g = .15 + w / m + (b - a) / 2 - Math.abs(k); if (g > 0) by -= (k < 0 ? -1 : 1) * g * 2.2; if (m < .85) return; const q = 3 * Math.max(0, off(a, b) - w / m); if (this.d < m || to < m + e) to = Math.min(to, m - e + q); }; for (let i = 0; i < F.thin.length; i += 3) past(F.thin[i], F.thin[i + 1], F.thin[i + 2], .12, .34);
      for (const o of S.who(this.J)) { const dx = (o[0] + o[2]) / 2 - x, dy = (o[1] + o[3]) / 2 - y, m = Math.hypot(dx, dy), a = wrap(Math.atan2(-dx, dy) - this.cy); if (m > 1.1 && m < want + .6) past(a, a, m, .32, .50); }
      to = Math.max(.24, to); while (to > .24 && S.tight(ax - s * cp * to, ay + c * cp * to, high(to), .07)) to -= .05;
      // with her back to a wall it goes round her, to where there is room
      this.round = damp(this.round || 0, free < 1.3 && idle > .7 && !this.camLock ? cl(((r - l) || .2 * Math.sign(wrap(this.yaw - this.cy))) * 2, -1, 1) * (1.3 - free) * 1.7 : idle > .7 && !this.camLock ? by : 0, 5, dt);
    }
    if (snap) { this.d = to; this.dv = 0; } else ease(this, 'd', to, to < this.d ? 10 : 2.6, dt);
    // and then it is a thing of its own, as big as a fist, on a spring: where a post has to come through, or the leg of the swing, or somebody, they push it softly aside and it slides round them
    const wx = ax - s * cp * this.d, wy = ay + c * cp * this.d; if (snap || this.wx == null || Math.hypot(wx - this.wx, wy - this.wy) > .5) this.ox = this.oy = this.oxv = this.oyv = 0; else {
      const x = this.ox, y = this.oy, vx = (wx - this.wx) / dt, vy = (wy - this.wy) / dt; ease(this, 'ox', 0, 7, dt); ease(this, 'oy', 0, 7, dt);
      if (S) { const v = { x: vx + (this.ox - x) / dt, y: vy + (this.oy - y) / dt }; if (S.hold(this.wx + x, this.wy + y, cam.position.y, v, S.who(this.J), Math.max(0, Math.hypot(x, y) - .45) * 20)) { this.ox = this.wx + x + v.x * dt - wx; this.oy = this.wy + y + v.y * dt - wy; this.oxv = v.x - vx; this.oyv = v.y - vy; } }
    } this.wx = wx; this.wy = wy;
    // low down, it goes over a kerb or a step the way a hand would carry it there
    const qx = wx + this.ox, qz = -wy - this.oy;
    const fl = Math.max(Math.max(ground(ax, -ay), Math.min(ground(qx, qz), this.y + .8)) + .18, S ? S.top(qx, -qz, snap ? high(this.d) : cam.position.y) : 0), up = py + sp * this.d + .05; if (snap || this.fl == null) { this.fl = fl; this.flv = 0; } else ease(this, 'fl', fl, fl > this.fl ? 9 : 5, dt); const u = up - this.fl;
    cam.position.set(qx, this.fl + (u + Math.sqrt(u * u + .006)) / 2, qz); const b = Math.sin(this.J.phase * 12.566) * .005 * this.v; cam.lookAt(ax + s * 3 * cp, py - sp * 3 + .02 + b * .3, -ay + c * 3 * cp); this.fov = damp(this.fov || 46, (port ? 60 : 46) + (this.v > 2.4 ? 3 : 0) - this.cu * 6, 3, dt); if (Math.abs(cam.fov - this.fov) > .01) { cam.fov = this.fov; cam.near = .08; cam.updateProjectionMatrix(); }
    this.J.fade.value = ss(.44, .66, this.d);
  }
}
