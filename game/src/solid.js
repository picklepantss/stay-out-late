// What is solid is what you can see. When a place opens, its own models are read once, and whatever stands between a shin and the top of a head is in the way.
// Nobody types in where a wall is, so nobody can be wrong about it. x east, y north, h up
import * as THREE from 'three';
const C = .05, TOP = 31, storey = r => r < .4 ? r / .05 | 0 : Math.min(TOP, 8 + ((r - .4) / .15 | 0)), upTo = r => { const k = storey(r); return k >= 31 ? -1 : (1 << k + 1) - 1; };       // 32 storeys above the floor: 5 cm each up to a knee, then 15 cm each up to 4 m
const FAN = .045;
export const BODY = .32, ELBOW = .50;        // from the middle of somebody to the sleeve of their coat; and with their arms swinging. a gap with no room for that is one that nobody squeezes into
// distance, in cells, from every cell to the nearest one that is on
function distance(on, w, h) {
  const F = 1e9, f = new Float32Array(w * h), n = Math.max(w, h), v = new Int32Array(n), z = new Float32Array(n + 1), g = new Float32Array(n); for (let i = 0; i < f.length; i++) f[i] = on[i] ? 0 : F;
  const line = (o, s, m) => { let k = -1; for (let q = 0; q < m; q++) { const a = g[q] = f[o + q * s]; if (a >= F) continue; let t = -F; while (k >= 0) { const p = v[k]; t = (a + q * q - g[p] - p * p) / (2 * q - 2 * p); if (t > z[k]) break; k--; } if (k < 0) t = -F; v[++k] = q; z[k] = t; z[k + 1] = F; } if (k < 0) return; for (let q = 0, j = 0; q < m; q++) { while (z[j + 1] < q) j++; const d = q - v[j]; f[o + q * s] = d * d + g[v[j]]; } };
  for (let x = 0; x < w; x++) line(x, w, h); for (let y = 0; y < h; y++) line(y * w, 1, w); for (let i = 0; i < f.length; i++) f[i] = Math.sqrt(f[i]); return f;
}
// how far it is from (x, y) to the middle of the i-th thing in a list like that, and which way is away from it
function gap(L, i, x, y, o) { const bx = L[i + 2] - L[i], by = L[i + 3] - L[i + 1], t = Math.min(1, Math.max(0, ((x - L[i]) * bx + (y - L[i + 1]) * by) / (bx * bx + by * by || 1))), dx = x - L[i] - bx * t, dy = y - L[i + 1] - by * t, l = Math.hypot(dx, dy) || 1e-4; if (o) { o.x = dx / l; o.y = dy / l; } return l; }
export class Solid {
  // lift: how high above the sea all of it is, if it is on a hill. rect: [x0, x1, y0, y1], as far as anybody walks. start: somewhere in it that is open ground. floor(x, -y): how high you stand there. more: how far it knows what is there past that: the camera stands behind whoever walks there
  constructor(rect, start, floor, more = 0, lift = 0) { this.lift = lift; const e = Math.round(more / C), [a, b, c, d] = rect; Object.assign(this, { e, x0: a - e * C, y0: c - e * C, w: Math.ceil((b - a) / C) + 2 * e, h: Math.ceil((d - c) / C) + 2 * e, start, floor, movers: [] }); this.bits = new Uint32Array(this.w * this.h); this.low = new Float32Array(this.w * this.h); this.g = new Float32Array(this.w * this.h).fill(NaN); }
  under(i) { const g = this.g[i]; if (g === g) return g; const x = i % this.w, y = (i - x) / this.w; return this.g[i] = this.floor(this.x0 + (x + .5) * C, -(this.y0 + (y + .5) * C)); }
  mark(x, y, h) { const i = (x - this.x0) / C | 0, j = (y - this.y0) / C | 0; if (x < this.x0 || y < this.y0 || i >= this.w || j >= this.h) return; const k = j * this.w + i, r = h - this.under(k); if (r > 0 && r < 4) { this.bits[k] |= 1 << storey(r); if (r < .12 && r > this.low[k]) this.low[k] = r; } }
  // everything one model is made of
  read(o) {
    const p = o.geometry.attributes.position, ix = o.geometry.index, n = ix ? ix.count : p.count, a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), X1 = this.x0 + this.w * C, Y1 = this.y0 + this.h * C, S = C * .8, U = this.lift && this.lift + 2, L = this.lift && this.lift - 3; o.updateWorldMatrix(true, false); const M = o.matrixWorld;
    for (let t = 0; t < n; t += 3) {
      a.fromBufferAttribute(p, ix ? ix.getX(t) : t).applyMatrix4(M); b.fromBufferAttribute(p, ix ? ix.getX(t + 1) : t + 1).applyMatrix4(M); c.fromBufferAttribute(p, ix ? ix.getX(t + 2) : t + 2).applyMatrix4(M);
      if (Math.min(a.y, b.y, c.y) > 4.6 + U || Math.max(a.y, b.y, c.y) < L || Math.min(a.x, b.x, c.x) > X1 || Math.max(a.x, b.x, c.x) < this.x0 || Math.min(-a.z, -b.z, -c.z) > Y1 || Math.max(-a.z, -b.z, -c.z) < this.y0) continue;
      const u = Math.max(1, Math.ceil(a.distanceTo(b) / S)), v = Math.max(1, Math.ceil(a.distanceTo(c) / S));
      for (let i = 0; i <= u; i++) { const e = i / u, m = Math.ceil(v * (1 - e)); for (let j = 0; j <= m; j++) { const f = Math.min(j / v, 1 - e), x = a.x + (b.x - a.x) * e + (c.x - a.x) * f, y = a.y + (b.y - a.y) * e + (c.y - a.y) * f, z = a.z + (b.z - a.z) * e + (c.z - a.z) * f; this.mark(x, -z, y); } }
    }
  }
  // a bush is a crowd of small pictures of leaves. each one is about as wide as a fist, if it hangs lower than a chest
  leaves(o) { const p = o.geometry.attributes.position, ix = o.geometry.index, n = ix ? ix.count : p.count; o.updateWorldMatrix(true, false); const v = new THREE.Vector3(), q = new THREE.Vector3(); for (let t = 0; t < n; t += 6) { v.set(0, 0, 0); for (let k = 0; k < 6; k++) v.add(q.fromBufferAttribute(p, ix ? ix.getX(t + k) : t + k)); v.multiplyScalar(1 / 6).applyMatrix4(o.matrixWorld); const x = v.x, y = -v.z, h = v.y - this.floor(x, -y); if (h > .22 && h < 1.15) for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) if (i * i + j * j < 6) this.mark(x + i * C, y + j * C, v.y); } }
  // then: where can somebody stand, starting from a place where somebody does
  done(R = BODY) {
    const { w, h, bits, g, start, e } = this, n = w * h, on = new Uint8Array(n), body = upTo(1.65); let k = 0;
    for (let i = 0; i < n; i++) this.under(i);
    // a step is not a wall: something is only in the way if it is higher than the floor next to it. and nobody walks up a ledge that comes to their knee
    for (let y = 3; y < h - 3; y++) for (let x = 3, i = y * w + 3; x < w - 3; x++, i++) { const b = bits[i], f = g[i], top = Math.max(f, g[i + 3], g[i - 3], g[i + 3 * w], g[i - 3 * w], g[i + 2 * w + 2], g[i + 2 * w - 2], g[i - 2 * w + 2], g[i - 2 * w - 2]); if (top - f > .26 || b && (b & body & ~upTo(top - f + .09)) !== 0) on[i] = 1; }
    for (let x = e; x < w - e; x++) on[e * w + x] = on[(h - 1 - e) * w + x] = 1; for (let y = e; y < h - e; y++) on[y * w + e] = on[y * w + w - 1 - e] = 1; this.on = on;
    // what just lies there, a hose, a bat: nobody walks round it, but a foot goes on top of it
    const low = this.low, lie = low.slice(), tall = ~upTo(.12); low.fill(-9); for (let i = w + 1; i < n - w - 1; i++) if (lie[i] > .025 && !on[i] && !(bits[i] & tall)) for (const j of [i, i - 1, i + 1, i - w, i + w]) if (g[i] + lie[i] > low[j]) low[j] = g[i] + lie[i];
    const D = this.D = distance(on, w, h), open = new Uint8Array(n), q = new Int32Array(n), r = (R + C * .3) / C, wide = new Uint8Array(n); for (let i = 0; i < n; i++) wide[i] = D[i] >= ELBOW / C ? 1 : 0; const N = distance(wide, w, h), near = (ELBOW - R) / C + .6; let a = 0; for (const [x, y] of start) { const s = ((y - this.y0) / C | 0) * w + ((x - this.x0) / C | 0); if (D[s] >= r && !open[s]) { open[s] = 1; q[k++] = s; } else if (D[s] < r) console.warn('no room to stand at', x, y); }
    while (a < k) { const i = q[a++]; for (const j of [i - 1, i + 1, i - w, i + w]) if (!open[j] && D[j] >= r && N[j] <= near) { open[j] = 1; q[k++] = j; } } this.open = open; this.E = distance(open, w, h); this.R = R; return this;
  }
  // a height out of one of the two maps above, and which way it goes up. metres
  at(F, x, y, o) { const w = this.w, u = Math.min(w - 1.001, Math.max(0, (x - this.x0) / C - .5)), v = Math.min(this.h - 1.001, Math.max(0, (y - this.y0) / C - .5)), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * w + i, A = F[k], B = F[k + 1], c = F[k + w], d = F[k + w + 1]; if (o) { let gx = (B - A) * (1 - b) + (d - c) * b, gy = (c - A) * (1 - a) + (d - B) * a; const l = Math.hypot(gx, gy) || 1; o.x = gx / l; o.y = gy / l; } return ((A * (1 - a) + B * a) * (1 - b) + (c * (1 - a) + d * a) * b) * C; }
  // what moves and is in the way all the same, right now: x, y, x, y, how thick, one after the other
  // (people: false, and nobody counts. me: whoever is asking, nobody is in their own way)
  now(people = true, me) { const L = []; for (const m of this.movers) { if (m.who && !people) continue; const l = m(me); if (l) L.push(...l); } return L; }
  // who stands there, one by one, for arms that want to make room for them. her: only Josie, for a friend who is asking, and only while she goes where she wants to
  who(me, her) { const L = []; for (const m of this.movers) if (m.who) { const l = m(me, her); for (let i = 0; i < l.length; i += 5) L.push(l.slice(i, i + 5)); } return L; }
  far(L, i, x, y, o) { return gap(L, i, x, y, o); }
  // how deep a place is in any of that, and which way is out
  inside(L, x, y, o) { const g = this.q ||= { x: 0, y: 0 }; let d = -9; for (let i = 0; i < L.length; i += 5) { const e = L[i + 4] - gap(L, i, x, y, g); if (e > d) { d = e; o.x = g.x; o.y = g.y; } } return d; }
  // how much room there is round a place, and which way is away from whatever is nearest. inside a wall it is less than nothing
  room(x, y, o, me) { let d = this.at(this.D, x, y, o) - C * .5; if (d < .04) { const e = this.at(this.E, x, y, o); if (e > .02) { d = -e; o.x = -o.x; o.y = -o.y; } } const L = this.now(true, me), g = { x: 0, y: 0 }; for (let i = 0; i < L.length; i += 5) { const l = gap(L, i, x, y, g) - L[i + 4]; if (l < d) { d = l; o.x = g.x; o.y = g.y; } } return d; }
  // how deep somebody would stand in something there
  deep(x, y, L, R) { let d = R - this.at(this.D, x, y) + C * .5; for (let i = 0; i < L.length; i += 5) d = Math.max(d, L[i + 4] + R - gap(L, i, x, y)); return d; }
  // puts somebody back where there is room for them. moves p. from: where they were. between two things that both push, nobody ends up inside one of them: they stay where they were
  // wide: somebody who sneaks has their knees in front of them, and needs that much more
  push(p, from, R = this.R + (this.wide || 0)) {
    const o = this.o ||= { x: 0, y: 0 }, { D, E } = this, far = C * .5, L = this.now();
    for (let k = 0; k < 5; k++) {
      let moved = false; const e = this.at(E, p.x, p.y, o); if (e > .12) { p.x -= o.x * (e - .119); p.y -= o.y * (e - .119); moved = true; } const d = this.at(D, p.x, p.y, o) - far; if (d < R) { p.x += o.x * (R - d); p.y += o.y * (R - d); moved = R - d > .002; }
      for (let i = 0; i < L.length; i += 5) { const g = gap(L, i, p.x, p.y, o), r = L[i + 4] + R; if (g < r) { p.x += o.x * (r - g); p.y += o.y * (r - g); moved = true; } } if (!moved) break;
    } if (from) { const d = this.deep(p.x, p.y, L, R); if (d > .02 && d > this.deep(from.x, from.y, L, R) + .002) { p.x = from.x; p.y = from.y; } } return p;
  }
  // is there room all the way from a to b?
  clear(ax, ay, bx, by, L) { const l = Math.hypot(bx - ax, by - ay), n = Math.ceil(l / C), r = this.R - .035; for (let i = 1; i < n; i++) { const x = ax + (bx - ax) * i / n, y = ay + (by - ay) * i / n; if (this.at(this.D, x, y) - C * .5 < r) return false; for (let k = 0; k < L.length; k += 5) if (gap(L, k, x, y) < L[k + 4] + r) return false; } return true; }
  // the way from a to b, round whatever is between them: a list of places to walk to, one after the other
  way(ax, ay, bx, by) {
    const M = this.now(); if (this.clear(ax, ay, bx, by, M)) return [[bx, by]]; const { w, h, E } = this, n = w * h, open = this.open.slice(), cell = (x, y) => Math.min(h - 1, Math.max(0, (y - this.y0) / C | 0)) * w + Math.min(w - 1, Math.max(0, (x - this.x0) / C | 0)), X = i => this.x0 + (i % w + .5) * C, Y = i => this.y0 + ((i / w | 0) + .5) * C;
    for (let k = 0; k < M.length; k += 5) { const r = M[k + 4] + this.R, x0 = Math.min(M[k], M[k + 2]) - r, x1 = Math.max(M[k], M[k + 2]) + r, y1 = Math.max(M[k + 1], M[k + 3]) + r; for (let y = Math.min(M[k + 1], M[k + 3]) - r; y < y1; y += C) for (let x = x0; x < x1; x += C) if (gap(M, k, x, y) < r) open[cell(x, y)] = 0; }
    const near = i => { if (open[i]) return i; const x = i % w, y = i / w | 0; for (let r = 1; r < 24; r++) { let b = -1, bd = 1e9; for (let u = -r; u <= r; u++) for (const [p, q] of [[x + u, y - r], [x + u, y + r], [x - r, y + u], [x + r, y + u]]) if (p > 0 && q > 0 && p < w && q < h && open[q * w + p]) { const d = Math.hypot(p - x, q - y); if (d < bd) { bd = d; b = q * w + p; } } if (b >= 0) return b; } return i; }, A = near(cell(ax, ay)), B = near(cell(bx, by)); if (!open[A] || !open[B]) return [[bx, by]];
    const from = new Int32Array(n).fill(-1), q = new Int32Array(n); let a = 0, k = 0; q[k++] = B; from[B] = B; const nb = [1, -1, w, -w, w + 1, w - 1, 1 - w, -1 - w]; while (a < k && from[A] < 0) { const i = q[a++]; for (const d of nb) { const j = i + d; if (open[j] && from[j] < 0) { from[j] = i; q[k++] = j; } } } if (from[A] < 0) return [[bx, by]];
    const P = []; for (let i = A; i !== B; i = from[i]) P.push(i); P.push(B); const L = []; let x = ax, y = ay; for (let i = 0; i < P.length - 1;) { let j = P.length - 1; while (j > i + 1 && !this.clear(x, y, X(P[j]), Y(P[j]), M)) j -= Math.max(1, (j - i) >> 3); i = j; x = X(P[i]); y = Y(P[i]); L.push([x, y]); } if (B === cell(bx, by)) { L.pop(); L.push([bx, by]); } return L;
  }
  // is this very spot inside something?
  spot(x, y, H) { const i = (x - this.x0) / C | 0, j = (y - this.y0) / C | 0; if (i < 0 || j < 0 || i >= this.w || j >= this.h) return false; const k = j * this.w + i, r = H - this.under(k); if (r < 0 || r > 4) return false; const s = storey(r); return (this.bits[k] & (1 << s | (s ? 1 << s - 1 : 0))) !== 0; }
  // and how far is it to the nearest thing that is there at this height? up to r, farther does not matter
  near(x, y, H, r) { const u = (x - this.x0) / C, v = (y - this.y0) / C, n = Math.ceil(r / C) + 1, w = this.w; let d = r; for (let j = Math.max(0, (v | 0) - n); j <= Math.min(this.h - 1, (v | 0) + n); j++) for (let i = Math.max(0, (u | 0) - n); i <= Math.min(w - 1, (u | 0) + n); i++) { const k = j * w + i; if (!this.bits[k]) continue; const g = Math.max(0, Math.hypot(u - i - .5, v - j - .5) - .5) * C; if (g >= d) continue; const q = H - this.under(k); if (q < 0 || q > 4) continue; const s = storey(q); if (this.bits[k] & (1 << s | (s ? 1 << s - 1 : 0) | (s < TOP ? 1 << s + 1 : 0))) d = g; } return d; }
  // is there something here, this high up? for the camera
  full(x, y, H) { const i = (x - this.x0) / C | 0, j = (y - this.y0) / C | 0; if (i < 1 || j < 1 || i >= this.w - 1 || j >= this.h - 1) return false; const k = j * this.w + i, w = this.w, r = H - this.under(k); if (r < 0 || r > 4) return false; const s = storey(r), m = 1 << s | (s ? 1 << s - 1 : 0); return ((this.bits[k] | this.bits[k + 1] | this.bits[k - 1] | this.bits[k + w] | this.bits[k - w]) & m) !== 0; }
  // how high a foot stands here: on the floor, or on what lies there. g: how high the floor is, right here. (the edge of a low step is not something that lies on top of it)
  lies(x, y, g) { const i = (x - this.x0) / C | 0, j = (y - this.y0) / C | 0; return i < 0 || j < 0 || i >= this.w || j >= this.h ? g : Math.max(g, this.low[j * this.w + i]); }
  // could a foot be here, this high up? a step is no wall, and under a table there is room. L: what moves
  foot(x, y, H, L) { for (let i = 0; i < L.length; i += 5) if (gap(L, i, x, y) < L[i + 4] + .03) return false; const i = (x - this.x0) / C | 0, j = (y - this.y0) / C | 0; if (i < 1 || j < 1 || i >= this.w - 1 || j >= this.h - 1) return true; const w = this.w, k = j * w + i, r = H - this.under(k); if (r < -.1 || r > 2) return true; const s = storey(Math.max(0, r)), m = 1 << s | 1 << s + 1; for (const q of [k, k + 1, k - 1, k + w, k - w]) if (this.on[q] && this.bits[q] & m) return false; return true; }
  // is there anything as close to this place as a hand is wide? for the camera, which must not put its nose into a wall, or into a post
  tight(x, y, H, r = .13) { if (this.full(x, y, H) || this.full(x, y, H + .1) || this.full(x, y, H - .1)) return true; for (let i = 0; i < 8; i++) if (this.full(x + r * Math.cos(i * .7854), y + r * Math.sin(i * .7854), H)) return true; return false; }
  // how far it is to the first thing in one direction. 9: there is none
  ray(ax, ay, ah, q, cp, sp, far, k = .3) { const x = -Math.sin(q) * cp, y = Math.cos(q) * cp; for (; k <= far + .2; k += C) if (this.full(ax + x * k, ay + y * k, ah + sp * k)) return k; return 9; }
  // and how high it has to stay to get over what is under it, or right beside it: the roof of a car, a railing, a hedge. H: how high it is now. what is higher than that is no matter of this
  top(x, y, H) {
    const i0 = (x - this.x0) / C | 0, j0 = (y - this.y0) / C | 0; let t = -9; for (let j = Math.max(0, j0 - 9); j <= Math.min(this.h - 1, j0 + 9); j++) for (let i = Math.max(0, i0 - 9); i <= Math.min(this.w - 1, i0 + 9); i++) { const k = j * this.w + i, b = this.bits[k]; if (!b) continue; const m = Math.hypot(x - this.x0 - (i + .5) * C, y - this.y0 - (j + .5) * C); if (m > .45) continue;
      const g = this.under(k), s = storey(Math.max(0, H - g)), q = s >= TOP ? b : b & (1 << s + 1) - 1; if (!q || s < TOP && b >> s & 1 && b >> s + 1 & 1) continue; const e = 31 - Math.clz32(q); t = Math.max(t, g + (e < 8 ? (e + 1) * .05 : .4 + (e - 7) * .15) + .16 - Math.max(0, m - .17)); } return t;
  }
  // something as big as a fist, h up in the air, moves at v: whatever it would run into within a moment slows it down, and what it loses that way takes it round. did anything? give: how much of that it ignores
  hold(x, y, h, v, who, give) {
    const T = .12, R = Math.min(1, .25 + T * Math.hypot(v.x, v.y)), n = Math.ceil(R / C), i0 = (x - this.x0) / C | 0, j0 = (y - this.y0) / C | 0, L = this.hl ||= []; L.length = 0; let d = 9; const put = (dx, dy, r) => { const m = Math.hypot(dx, dy) || .001, g = m - r; if (g < R) { L.push(dx / m, dy / m, g); d = Math.min(d, g); } };
    for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const X = this.x0 + (i0 + i + .5) * C, Y = this.y0 + (j0 + j + .5) * C; if (this.full(X, Y, h)) put(x - X, y - Y, .12); } for (const o of who) put(x - (o[0] + o[2]) / 2, y - (o[1] + o[3]) / 2, .30); if (!L.length) return false;
    let nx = 0, ny = 0; for (let i = 0; i < L.length; i += 3) { const w = Math.exp((d - L[i + 2]) / .03); nx += w * L[i]; ny += w * L[i + 1]; } const l = Math.hypot(nx, ny); if (l < .05) return false; nx /= l; ny /= l;
    const a = v.x * nx + v.y * ny, b = -a - d / T - give; if (b <= 0) return false; const t = -v.x * ny + v.y * nx + .04, s = t / Math.hypot(t, .25 * b + .01) * b; v.x += nx * b - ny * s; v.y += ny * b + nx * s; return true;
  }
  // what stands round her, seen from above her shoulder: for every direction between two angles the distance to the first thing that would hide her. a post, a chain, a pole is seen past. those go into thin, for the camera must not run into them either
  fan(ax, ay, ah, yaw, cp, sp, lo, hi, far) {
    const n = Math.min(64, Math.round((hi - lo) / FAN) + 1), o = this.f ||= { a: new Float32Array(64), h: new Float32Array(64), r: new Float32Array(64), thin: [] }, go = (i, k) => this.ray(ax, ay, ah, yaw + o.a[i], cp, sp, far, k); o.n = n; o.thin.length = 0;
    for (let i = 0; i < n; i++) { o.a[i] = lo + i * FAN; o.h[i] = o.r[i] = go(i, .3); }
    for (let i = 0, j; i < n; i = j + 1) { let m = o.r[i]; for (j = i; j + 1 < n && Math.abs(o.r[j + 1] - o.r[j]) < .3; j++) m = Math.min(m, o.r[j + 1]); if (m < 9 && i && j < n - 1 && (j - i + 1) * FAN * m < .48 && o.r[i - 1] > m + .3 && o.r[j + 1] > m + .3) { o.thin.push(o.a[i], o.a[j], m); for (let k = i; k <= j; k++) o.h[k] = go(k, o.r[k] + .3); } }
    return o;
  }
}
// reads a whole place: every model in it that is not the ground, a light, or something that moves
const NOT = /^(ground|land|road|pave|flat|glow|door[49]|decal|lake|pines|shores|momlamp|tv|water|leaves|gate|swing|duck|dadhead|sash|sky)/;
export function readPlace(W, rect, start, floor, more, lift) { const s = new Solid(rect, start, floor, more, lift); s.names = {}; W.group.traverse(o => { if (!o.isMesh || o.isInstancedMesh || !o.material) return; let n = o.name.replace(/_\d+$/, ''); if (!W.node[n]) n = o.parent?.name; if (!n || !W.node[n]) return; if (n === 'leaves') s.leaves(o); else if (!NOT.test(n)) { s.read(o); s.names[n] = 1; } }); return s.done(); }
// ---- and what does not stand still: the gate, a bicycle somebody left, a hanging seat, somebody
export const SWING = { y: 9.6, L: 1.85, A: -4.85, B: -3.45 };
export function moving(G) {
  const v = new THREE.Vector3(), flat = (o, x, y, z) => { v.set(x, y, z); o.localToWorld(v); return [v.x, -v.z]; };
  // a bicycle that somebody left: read off its model, too, the first time it is seen standing still. slices across it, as wide as it is there
  const slices = b => {
    const o = b.root, X = o.position.x, Z = o.position.z, s = Math.sin(o.rotation.y), c = Math.cos(o.rotation.y), cut = new Map(), L = [], r = .07; o.updateMatrixWorld(true);
    o.traverse(m => { if (!m.isMesh || !m.visible || m.material.transparent) return; const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); const h = v.y - o.position.y; if (h < .1 || h > 1.25) continue; const x = v.x - X, z = v.z - Z, k = Math.round((x * s + z * c) / .12), e = x * c - z * s, q = cut.get(k); if (!q) cut.set(k, [e, e]); else { if (e < q[0]) q[0] = e; if (e > q[1]) q[1] = e; } } });
    for (const [k, [a, b]] of cut) { const h = Math.max(0, (b - a) / 2 + .02 - r), z = k * .12; for (const e of [(a + b) / 2 - h, (a + b) / 2 + h]) L.push(X + z * s + e * c, -(Z + z * c - e * s)); L.push(r); } return L;
  };
  return [
    () => { const g = G.W.node.gate; if (!g) return; const a = g.rotation.y, x = g.position.x, y = -g.position.z; return [x, y, x + 1.16 * Math.cos(a), y + 1.16 * Math.sin(a), .045]; },
    () => { const L = []; for (const b of [G.bike, G.tbike, G.zbike]) if (b?.root.visible && !b.held) {
      const o = b.root, p = o.position, k = p.x + 7 * p.z + 31 * o.rotation.y + 97 * o.rotation.z; let c; if (b.was === k) c = b.cut ||= slices(b); else { b.was = k; b.cut = null; o.updateMatrixWorld(); c = [...flat(o, 0, .3, -.76), ...flat(o, 0, .3, .84), .07, ...flat(o, -.29, .98, .30), ...flat(o, .29, .98, .30), .03]; }
      // near: she has just put it there and stands right beside it. it is not in her way until she has stepped back from it
      if (b.near) { const q = G.P.pos; let in_ = false; for (let i = 0; i < c.length; i += 5) if (gap(c, i, q.x, q.y) < c[i + 4] + BODY + .01) in_ = true; if (in_) continue; b.near = false; } L.push(...c); } return L; },
    () => { if (!G.W.node.swingB || G.swing.on) return; const L = []; for (const [n, x] of [['swingA', SWING.A], ['swingB', SWING.B]]) { const y = SWING.y + SWING.L * Math.sin(G.W.node[n].rotation.x); L.push(x - .22, y, x + .22, y, .0); } return L; },
    Object.assign((me, her) => { const L = []; if (me && me !== G.J && !G.cine && !G.P.locked && G.J.root.visible) { const p = G.J.root.position; L.push(p.x, -p.z, p.x, -p.z, .17); } if (!her) for (const c of G.cast) if (c !== me && c.root.visible && c.P.hips) { const o = c.root; const up = o.position.y - G.W.level.ground(o.position.x, o.position.z); if (up > 1) continue; o.updateMatrixWorld(); const h = c.P.hips, a = c.P.toeL, b = c.P.toeR; L.push(...flat(o, h.x, 0, h.z), ...flat(o, (a.x + b.x) / 2, 0, (a.z + b.z) / 2 - .06), h.y + Math.min(0, up) < .7 ? .43 : c === G.D ? .26 : .20); } return L; }, { who: 1 })
  ];
}
