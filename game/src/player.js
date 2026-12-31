// Getting about the yard, and the camera over her shoulder.
import * as THREE from 'three';
import { ground, YARD, level } from './world.js';
const cl = (x, a, b) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
// x east, y north, like the art scripts
const R = .27, BOX = [[-6.55, 6.55, -8.56, .06], [-7.95, -6.5, -2.5, -1.78], [-1.68, -1.05, 7.62, 10.62], [-5.90, -5.72, 8.7, 10.5], [-1.98, -1.80, 8.7, 10.5], [-2.7, -2.0, .4, .84], [-6.2, -2.85, 0, .95], [4.3, 5.55, 0, .95], [5.7, 6.2, 0, .3],
  [-2.68, 1.70, 2.88, 3.02], [-2.69, -2.55, 0, 3.0],                                                        // the porch rail
  [-30, -11.52, -2.62, 20], [11.12, 30, -1.06, 20], [-11.6, -9.32, -2.68, -2.52], [-8.18, -6.5, -2.68, -2.52], [6.5, 11.3, -1.06, -.94], [-12, 12, 17.12, 20],   // fences
  [-6.5, 6.5, -10.72, -8.5], [-6.4, -3.3, -11.9, -10.7], [-.8, 6.4, -11.9, -10.7], [-3.2, -.9, -11.7, -10.7], [-9.75, -7.78, -12.0, -6.85], [2.05, 3.95, -43.6, -38.4], [9.48, 9.60, -31.6, -29.2], [11.80, 11.92, -31.6, -29.2]],       // the front porch, Mom's car
  CIR = [[-10.9, -2.05, .34], [-10.15, -1.95, .34], [2.3, 7.6, .90], [9.2, 2.7, .1], [9.2, 8.7, .1], [6.9, 12.3, .46], [-1.55, 2.3, .36], [-.25, 2.65, .3], [-.92, 2.75, .24], [5.55, 1.75, .33], [-3, 3.35, .06], [-2.45, 2.7, .17], [4.25, 2.85, .2], [3.9, 3.0, .13], [-10.2, 12.6, .14], [-9.6, 13.3, .14], [-11.1, 3.8, .55], [-11.1, 7.5, .5], [-11.1, 15.3, .7], [10.7, 11.5, .55], [6.65, 11.0, .3], [1.75, 2.95, .12], [4.34, 2.95, .12],
    [-15.4, -13, .4], [12.5, -13.4, .4], [-15.5, -18.75, .12], [6.1, -28.15, .16], [-5.75, -28.3, .32], [7.35, -28.55, .29], [5.05, -28.2, .05], [-12.2, -17.05, .16], [-7.3, -29.3, .16]], GATE = [-9.4, -8.1, -2.68, -2.52];
export const gate = { open: false };
export function solve(p) { return level().solve(p); }
// keeps a round person of size R out of boxes and circles
export function keepOut(p, boxes, circles, from = 0) {
  for (let k = from; k < boxes.length; k++) { const [a, b, c, d] = boxes[k], x = cl(p.x, a, b), y = cl(p.y, c, d); let dx = p.x - x, dy = p.y - y, l = Math.hypot(dx, dy); if (l > R) continue; if (l > 1e-5) { p.x = x + dx / l * R; p.y = y + dy / l * R; } else { const m = [p.x - a, b - p.x, p.y - c, d - p.y], q = m.indexOf(Math.min(...m)); if (q === 0) p.x = a - R; else if (q === 1) p.x = b + R; else if (q === 2) p.y = c - R; else p.y = d + R; } }
  for (const [x, y, r] of circles) { const dx = p.x - x, dy = p.y - y, l = Math.hypot(dx, dy) || 1e-4; if (l < r + R) { p.x = x + dx / l * (r + R); p.y = y + dy / l * (r + R); } } }
YARD.solve = p => {
  for (let i = 0; i < 3; i++) {
    p.x = cl(p.x, p.y < -17 ? -19 : -16.5, p.y < -17 ? 16 : 15.5); p.y = cl(p.y, p.x > -4.2 && p.x < 4.2 ? -36 : p.x > 9.6 && p.x < 11.8 ? -31.2 : -30.0, 16.0); YARD.extra?.(p);
    if (p.y < -30.05 && p.x < 9) p.x = cl(p.x, -3.9, 3.9);
    if (!gate.open) keepOut(p, [GATE], []); keepOut(p, BOX, CIR);
  } return p; };
const inb = (x, y, a, b, c, d) => x > a && x < b && y > c && y < d;
YARD.blocked = (x, y, h) => h < 6.5 && inb(x, y, -6.75, 6.75, -8.75, .28) || h > 2.42 && h < 3.5 && inb(x, y, -2.95, 4.7, 0, 3.5) || h < 3.6 && inb(x, y, -6.5, 6.5, -10.9, -8.5) || h < 1.6 && inb(x, y, -9.8, -7.75, -12, -6.8)
  || h < 2.05 && (inb(x, y, -11.8, -11.4, -2.7, 17) || inb(x, y, 10.95, 11.4, -1.1, 17) || y > 16.95 || inb(x, y, -11.6, gate.open ? -9.35 : -6.5, -2.8, -2.4) || inb(x, y, -8.15, -6.5, -2.8, -2.4) || inb(x, y, 6.5, 11.3, -1.2, -.8))
  || h < 7 && (inb(x, y, -24, -8.8, -46, -33.9) || inb(x, y, 5.4, 16.4, -41, -31.4)) || h < 3.4 && inb(x, y, -24, -6.4, -46, -31.4) || Math.hypot(x - 6.9, y - 12.3) < .5 || h > 2.4 && h < 3.3 && x > 5.9 && x < 7.7 && y > 10.3 && y < 12.2 || Math.hypot(x + 3, y - 3.35) < .12;
export class Player {
  constructor(J, cam, I) { Object.assign(this, { J, cam, I }); this.pos = { x: 2.92, y: .95 }; this.yaw = Math.PI; this.v = 0; this.vel = { x: 0, y: 0 }; this.y = .27; this.cy = Math.PI; this.cp = .10; this.dist = 2.5; this.d = 2.5; this.cam3 = new THREE.Vector3(); this.piv = new THREE.Vector3(2.92, 1.6, -.95); this.st = { speed: 0, yawRate: 0, look: null, hold: null, sit: 0, swingV: 0 }; this.locked = true; this.steps = 0; this.sh = .36; this.auto = null; }
  // yaw: 0 faces the house (south, +z), pi faces the sunset end of the yard
  face(x, y) { this.want = Math.atan2(x - this.pos.x, -(y - this.pos.y)); }
  move(dt) {
    const { I, J } = this; let m = this.locked ? { x: 0, y: 0, mag: 0 } : I.move, run = I.run; let dx = 0, dy = 0, sp = 0;
    if (this.auto) { const ax = this.auto.x - this.pos.x, ay = this.auto.y - this.pos.y, l = Math.hypot(ax, ay); if (l < .06 || (this.auto.t -= dt) < 0) { const f = this.auto.done; this.auto = null; f?.(); } else { dx = ax / l; dy = ay / l; sp = Math.min(1.25, l * 3 + .25); } }
    else if (m.mag > 0) { const s = Math.sin(this.cy), c = Math.cos(this.cy); const fx = s, fz = c, rx = -c, rz = s; const wx = fx * m.y + rx * m.x, wz = fz * m.y + rz * m.x; dx = wx; dy = -wz; sp = run ? 3.35 : I.mode === 'keys' ? 1.62 : .55 + m.mag * 1.1; }
    const pv = this.v; if (sp > 0) { const h = Math.atan2(dx, -dy), df = wrap(h - this.yaw), rate = cl(df * (8.5 - this.v), -7.5, 7.5); this.yr = damp(this.yr || 0, rate, 16, dt); this.yaw += Math.abs(this.yr * dt) > Math.abs(df) ? df : this.yr * dt; const al = Math.max(0, Math.cos(df)); this.v = damp(this.v, sp * (Math.abs(df) > 1.9 ? .05 : .3 + .7 * al), sp > this.v ? 5.5 : 7, dt); this.want = null; }
    else { this.v = damp(this.v, 0, 6, dt); if (this.v < .04) this.v = 0; if (this.want != null) { const df = wrap(this.want - this.yaw); this.yr = damp(this.yr || 0, cl(df * 5, -3.4, 3.4), 14, dt); this.yaw += this.yr * dt; if (Math.abs(df) < .02) { this.want = null; } } else this.yr = damp(this.yr || 0, 0, 14, dt); }
    const ox = this.pos.x, oy = this.pos.y; this.pos.x += Math.sin(this.yaw) * this.v * dt; this.pos.y -= Math.cos(this.yaw) * this.v * dt; if (!this.noclip) solve(this.pos); const got = Math.hypot(this.pos.x - ox, this.pos.y - oy) / Math.max(dt, 1e-4); this.v = Math.min(this.v, damp(this.v, Math.max(got, 0), 12, dt) + .02 * (sp > 0)); if (got < .1 && sp > 0 && this.v < .5) this.v = Math.min(this.v, .12); this.real = got;
    { const g = ground(this.pos.x, -this.pos.y); if (Math.hypot(ox - (this.ax ?? ox), oy - (this.ay ?? oy)) > .8) { this.y = g; this.vy = 0; } this.ax = this.pos.x; this.ay = this.pos.y; const d = this.y - g, j = (this.vy || 0) + 13 * d, e = Math.exp(-13 * dt); this.y = g + (d + j * dt) * e; this.vy = ((this.vy || 0) - 13 * j * dt) * e; } this.st.speed = this.v; this.st.yawRate = this.yr; this.st.accel = (this.v - pv) / Math.max(dt, .001);
    if (this.v > .15) { const a = Math.floor(J.prev * 2 + .02), b = Math.floor(J.phase * 2 + .02); if (a !== b) { this.steps++; this.onstep?.(this.v, level().hard(this.pos.x, this.pos.y)); } }
  }
  body(dt) { const r = this.J.root; r.position.set(this.pos.x, this.y, -this.pos.y); r.rotation.set(0, this.yaw, 0); }
  camera(dt, snap) {
    const { I, cam } = this; const now = performance.now() / 1000; if (!this.camLock) { this.cy -= I.look.x * .0026; this.cp = cl(this.cp + I.look.y * .0021, -.50, .85); }
    if (this.v > .4 && now - I.lastLook > 1.1 && !this.auto) { const d = wrap(this.yaw - this.cy); this.cy += Math.sin(d) * (Math.abs(d) > 2.6 ? .25 : .95) * dt * Math.min(1, this.v / 1.6); this.cp = damp(this.cp, .10, .7, dt); }
    const port = cam.aspect < 1; const sc = this.closeUp ? 1 : 0; this.cu = damp(this.cu || 0, sc, 3, dt); const want = (port ? 3.0 : 2.55) - this.cu * .95 + this.v * .10; const s = Math.sin(this.cy), c = Math.cos(this.cy); const sh = (port ? .16 : .42) - this.cu * .06;
    this.piv.x = damp(this.piv.x, this.pos.x, snap ? 1e3 : 14, dt); this.piv.z = damp(this.piv.z, -this.pos.y, snap ? 1e3 : 14, dt); this.piv.y = damp(this.piv.y, this.y + 1.36 + this.cu * .10, snap ? 1e3 : 8, dt); const cp = Math.cos(this.cp), sp = Math.sin(this.cp); const px = this.piv.x - c * sh, pz = this.piv.z + s * sh, py = this.piv.y;
    let d = want; for (let k = .35; k <= want + .15; k += .1) { if (level().blocked(px - s * cp * k, -(pz - c * cp * k), py + sp * k + .05)) { d = Math.max(.42, k - .2); break; } } this.d = d < this.d ? damp(this.d, d, 22, dt) : damp(this.d, d, 2.6, dt); if (snap) this.d = d;
    cam.position.set(px - s * cp * this.d, Math.max(py + sp * this.d + .05, ground(px, pz) + .18), pz - c * cp * this.d); const b = Math.sin(this.J.phase * 12.566) * .005 * this.v; cam.lookAt(px + s * 3 * cp, py - sp * 3 + .02 + b * .3, pz + c * 3 * cp); this.fov = damp(this.fov || 46, (port ? 60 : 46) + (this.v > 2.4 ? 3 : 0) - this.cu * 6, 3, dt); if (Math.abs(cam.fov - this.fov) > .01) { cam.fov = this.fov; cam.updateProjectionMatrix(); }
    this.J.body.visible = this.d > .62;
  }
}
