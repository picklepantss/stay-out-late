// Getting about the yard, and the camera over her shoulder.
import * as THREE from 'three';
import { ground, level, steps, climbing } from './world.js';
const cl = (x, a, b) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), ss = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
// x east, y north, like the art scripts
export const gate = { open: false }, OPEN = -1.42;        // it opens away from the yard, towards the drive
// keeps somebody where there is room for them. what is in the way is read off the models, in solid.js. extra: how far this part of the story lets her go
export function solve(p, from) { const L = level(); L.extra?.(p); return L.solid ? L.solid.push(p, from) : p; }
const FEEL = [[.09, .10], [-.09, .10], [.20, .34], [-.20, .34]];
export class Player {
  constructor(J, cam, I) { Object.assign(this, { J, cam, I }); this.pos = { x: 2.92, y: .95 }; this.yaw = Math.PI; this.v = 0; this.vel = { x: 0, y: 0 }; this.y = .27; this.cy = Math.PI; this.cp = .10; this.dist = 2.5; this.d = 2.5; this.cam3 = new THREE.Vector3(); this.piv = new THREE.Vector3(2.92, 1.6, -.95); this.st = { speed: 0, yawRate: 0, look: null, hold: null, sit: 0, swingV: 0 }; this.locked = true; this.steps = 0; this.sh = .36; this.auto = null; }
  // yaw: 0 faces the house (south, +z), pi faces the sunset end of the yard
  face(x, y) { this.want = Math.atan2(x - this.pos.x, -(y - this.pos.y)); }
  // something in the way: she slows down before she gets there, and turns along it instead of leaning into it
  along(dx, dy, sp) {
    const S = level().solid, o = this.o ||= { x: 0, y: 0 }, p = this.pos, f = .22 + this.v * .14; if (!S || this.noclip) return [dx, dy, sp]; const far = S.room(p.x + dx * f, p.y + dy * f, o); let into = -(dx * o.x + dy * o.y); if (into > 0) sp += Math.min(0, .9 - sp) * ss(.40, .05, far) * into;
    const near = S.room(p.x + dx * .22, p.y + dy * .22, o), w = ss(.44, .15, near); into = -(dx * o.x + dy * o.y); if (into > 0 && w > 0) { const x = dx + o.x * into * w, y = dy + o.y * into * w, l = Math.hypot(x, y); sp *= l; if (l > .25) { dx = x / l; dy = y / l; } } return [dx, dy, sp];
  }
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
    if (this.auto) { const A = this.auto, way = A.way ||= this.noclip || !level().solid ? [[A.x, A.y]] : level().solid.way(this.pos.x, this.pos.y, A.x, A.y); if (!A.on) { A.on = true; let L = 0, x = this.pos.x, y = this.pos.y; for (const w of way) { L += Math.hypot(w[0] - x, w[1] - y); [x, y] = w; } A.t = Math.max(A.t, 1.8 + L * 1.5); } if (way.length > 1 && Math.hypot(way[0][0] - this.pos.x, way[0][1] - this.pos.y) < .16) way.shift(); if (A.into && way.length < 2) this.noclip = true; const ax = way[0][0] - this.pos.x, ay = way[0][1] - this.pos.y, l = Math.hypot(ax, ay); if (l < .06 && way.length < 2 || (A.t -= dt) < 0) { this.auto = null; A.done?.(); } else { dx = ax / l; dy = ay / l; sp = way.length > 1 ? 1.25 : Math.min(1.25, l * 2 + .15); } }
    else if (m.mag > 0) { const s = Math.sin(this.cy), c = Math.cos(this.cy); const fx = s, fz = c, rx = -c, rz = s; const wx = fx * m.y + rx * m.x, wz = fz * m.y + rz * m.x; [dx, dy, sp] = this.along(wx, -wz, run ? 3.35 : I.mode === 'keys' ? 1.62 : .55 + m.mag * 1.1); }
    // steps are taken one at a time, and nobody hurries over a kerb
    if (sp > 0) { const E = steps(this.pos.x, -this.pos.y, Math.sin(this.yaw), Math.cos(this.yaw), this.E ||= []), on = far => E.find(e => e[0] > -.16 && e[0] < far), a = on(.34 + this.v * .5); if (a) { if (E.some(e => e !== a && e[1] * a[1] > 0 && Math.abs(e[0] - a[0]) < .6)) sp = Math.min(sp, run ? 1.5 : .60); else if (on(.24 + this.v * .24)) sp = Math.min(sp, run ? 2.7 : 1.1); } }
    // she weighs something: setting off, stopping and turning take her about as long as they take people. vt: how fast she wants to go, va: how fast that is changing
    const pv = this.v, pace = (vt, w) => { const d = this.v - vt, j = (this.va || 0) + w * d, e = Math.exp(-w * dt); this.v = Math.max(0, vt + (d + j * dt) * e); this.va = ((this.va || 0) - w * j * dt) * e; };
    if (sp > 0) {
      const h = Math.atan2(dx, -dy); let df = wrap(h - this.yaw); if (Math.abs(df) > 2.5 && df * (this.yr || 0) < -.5) df -= 2 * Math.PI * Math.sign(df);        // once she is going round one way she goes on that way
      const a = Math.abs(df), most = Math.min(4.9, 1.6 + 5.2 / Math.max(this.v, .2)); this.yr = damp(this.yr || 0, cl(df * 6, -most, most), 13, dt); this.yaw += Math.abs(this.yr * dt) > a ? df : this.yr * dt;
      pace(sp * mix(.38 + .62 * Math.max(0, Math.cos(df)), .06, ss(1.5, 2.3, a)), sp > this.v ? 7 : 9); this.want = null; }
    else { pace(0, 7.5); if (this.v < .04) this.v = this.va = 0; if (this.want != null) { const df = wrap(this.want - this.yaw); this.yr = damp(this.yr || 0, cl(df * 5, -3.4, 3.4), 14, dt); this.yaw += this.yr * dt; if (Math.abs(df) < .02) { this.want = null; } } else this.yr = damp(this.yr || 0, 0, 14, dt); }
    if (sp === 0 && !this.noclip) this.after(dt); const ox = this.pos.x, oy = this.pos.y; this.pos.x += Math.sin(this.yaw) * this.v * dt; this.pos.y -= Math.cos(this.yaw) * this.v * dt; if (!this.noclip) { if (sp === 0) this.apart(dt); solve(this.pos, { x: ox, y: oy }); } const got = Math.hypot(this.pos.x - ox, this.pos.y - oy) / Math.max(dt, 1e-4); this.v = Math.min(this.v, damp(this.v, Math.max(got, 0), 12, dt) + .02 * (sp > 0)); if (got < .1 && sp > 0 && this.v < .5) this.v = Math.min(this.v, .12); this.real = got;
    this.st.rem = sp > 0 ? 0 : Math.max(0, .267 * this.v + .0178 * (this.va || 0)); { const g = climbing(this.pos.x, -this.pos.y, Math.sin(this.yaw), Math.cos(this.yaw), this.v, this.st.rem); if (Math.hypot(ox - (this.ax ?? ox), oy - (this.ay ?? oy)) > .8) { this.y = g; this.vy = 0; } this.ax = this.pos.x; this.ay = this.pos.y; const d = this.y - g, j = (this.vy || 0) + 13 * d, e = Math.exp(-13 * dt); this.y = g + (d + j * dt) * e; this.vy = ((this.vy || 0) - 13 * j * dt) * e; } this.st.speed = this.v; this.st.to = sp; this.st.yawRate = this.yr; this.st.accel = (this.v - pv) / Math.max(dt, .001);
    if (this.v > .15) { const a = Math.floor(J.prev * 2 + .02), b = Math.floor(J.phase * 2 + .02); if (a !== b) { this.steps++; this.onstep?.(this.v, level().hard(this.pos.x, this.pos.y)); } }
  }
  body(dt) { const r = this.J.root; r.position.set(this.pos.x, this.y, -this.pos.y); r.rotation.set(0, this.yaw, 0); }
  camera(dt, snap) {
    const { I, cam } = this; const now = performance.now() / 1000; if (!this.camLock) { this.cy -= I.look.x * .0026; this.cp = cl(this.cp + I.look.y * .0021, -.50, .85); }
    if (this.v > .4 && now - I.lastLook > 1.1 && !this.auto) { const d = wrap(this.yaw - this.cy); this.cy += Math.sin(d) * (Math.abs(d) > 2.6 ? .25 : .95) * dt * Math.min(1, this.v / 1.6); this.cp = damp(this.cp, .10, .7, dt); }
    const port = cam.aspect < 1; const sc = this.closeUp ? 1 : 0; this.cu = damp(this.cu || 0, sc, 3, dt); const want = (port ? 3.0 : 2.55) - this.cu * .95 + this.v * .10; const s = Math.sin(this.cy), c = Math.cos(this.cy); const S = level().solid; let side = (port ? .16 : .42) - this.cu * .06;
    this.piv.x = damp(this.piv.x, this.pos.x, snap ? 1e3 : 14, dt); this.piv.z = damp(this.piv.z, -this.pos.y, snap ? 1e3 : 14, dt); const hh = this.J.P ? this.J.P.head.y + this.J.root.position.y - this.y : 0; this.tall = Math.max(this.tall || 0, hh); this.low = damp(this.low || 0, Math.max(0, this.tall - .14 - hh) * .85, snap ? 1e3 : 6, dt); this.piv.y = damp(this.piv.y, this.y + 1.36 + this.cu * .10 - this.low, snap ? 1e3 : 8, dt);        // (low: when she gets down on the ground, so does the camera)
    const cp = Math.cos(this.cp), sp = Math.sin(this.cp); const py = this.piv.y;
    // over her shoulder, as far as there is room beside her
    if (S) { let k = .06; while (k < side + .2 && !S.full(this.piv.x - c * k, -this.piv.z - s * k, py + .05)) k += .04; side = Math.max(0, Math.min(side, k - .2)); } let sh = snap ? side : damp(this.sh, side, side < this.sh ? 14 : 3, dt), D = want;
    const high = d => Math.max(py + sp * d + .05, ground(this.piv.x - c * sh, this.piv.z + s * sh) + .18);
    if (S) {
      // it feels for walls a little to the left and to the right too, so it is already coming closer when one gets there
      const feel = a => S.back(this.piv.x - c * sh, -this.piv.z - s * sh, py + .05, -Math.sin(this.cy + a) * cp, Math.cos(this.cy + a) * cp, sp, want), most = feel(0); let d = most; for (const [a, more] of FEEL) d = Math.min(d, feel(a) + more);
      D = snap ? d : Math.min(most, d < this.d ? damp(this.d, d, 16, dt) : damp(this.d, d, 2.6, dt));
      // with her back to a wall it goes round her, to where there is room
      if (most < 1.3 && now - I.lastLook > .7 && !this.camLock) { const t = feel(.5) - feel(-.5) || .2 * Math.sign(wrap(this.yaw - this.cy)); this.round = damp(this.round || 0, cl(t * 2, -1, 1) * (1.3 - most) * 1.7, 5, dt); } else this.round = damp(this.round || 0, 0, 5, dt); this.cy += this.round * dt;
      // and it never stays inside anything
      while ((D > .30 || sh > 0) && S.tight(this.piv.x - c * sh - s * cp * D, c * cp * D - this.piv.z - s * sh, high(D))) { if (D > .42) D = Math.max(.42, D - .04); else if (sh > 0) sh = Math.max(0, sh - .05); else D -= .04; }
    }
    this.sh = sh; this.d = D; const px = this.piv.x - c * sh, pz = this.piv.z + s * sh;
    cam.position.set(px - s * cp * this.d, high(D), pz - c * cp * this.d); const b = Math.sin(this.J.phase * 12.566) * .005 * this.v; cam.lookAt(px + s * 3 * cp, py - sp * 3 + .02 + b * .3, pz + c * 3 * cp); this.fov = damp(this.fov || 46, (port ? 60 : 46) + (this.v > 2.4 ? 3 : 0) - this.cu * 6, 3, dt); if (Math.abs(cam.fov - this.fov) > .01) { cam.fov = this.fov; cam.updateProjectionMatrix(); }
    this.J.body.visible = this.d > .62;
  }
}
