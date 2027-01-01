// Is everybody's face in the picture? Runs inside the page, next to the game: through.mjs and night.mjs (FRAME=1) play the evening and ask here every few moments.
// a face that is half in the picture is a mistake: cut off by a black bar, or by the edge. one that is nowhere in it is somebody who talks from outside, and that may be meant
import * as THREE from 'three';
const V = THREE.Vector3, e = new V(), h = new V(), a = new V(), b = new V(), c = new V(), BAR = .085;
export class Frame {
  constructor(G) { this.G = G; this.m = new Map(); }
  look(dt) {
    const G = this.G; if (!G.cine || G.cine === 'title' || G.fade < .9 || document.body.classList.contains('film') !== true && !G.ui.pick) return; const say = document.getElementById('say'), on = say.className.includes('on'), who = on ? document.getElementById('who').textContent : '', line = on ? document.getElementById('line').textContent : ''; G.cam.updateMatrixWorld();
    for (const o of [G.J, ...G.cast]) {
      if (!o.root.visible || !o.b?.eyeL) continue; o.root.updateMatrixWorld(true); o.b.eyeL.getWorldPosition(e); o.b.eyeR.getWorldPosition(a); e.add(a).multiplyScalar(.5); o.b.head.getWorldPosition(h); c.copy(G.cam.position).sub(e); const far = c.length(), f = a.copy(e).sub(h); f.y = 0; f.normalize(); c.normalize(); const facing = f.dot(c); if (facing < .1) continue;
      // from the top of the head down to the chin. right up close it may begin at the brows, as in any film
      a.copy(e); a.y += .135; b.copy(e); b.y -= .115; a.project(G.cam); b.project(G.cam); if (a.z > 1 || b.z > 1) continue; if (Math.abs(a.y - b.y) / 2 > .36) { a.copy(e); a.y += .04; a.project(G.cam); } const big = Math.abs(a.y - b.y) / 2, wide = big * .8 * G.cam.projectionMatrix.elements[0] / G.cam.projectionMatrix.elements[5]; if (big < .05) continue;
      const top = 1 - 2 * BAR, lo = -top, y1 = Math.max(a.y, b.y), y0 = Math.min(a.y, b.y), x = (a.x + b.x) / 2, in_ = Math.max(0, Math.min(y1, top) - Math.max(y0, lo)) / (y1 - y0), inx = Math.max(0, Math.min(x + wide, 1) - Math.max(x - wide, -1)) / (2 * wide), part = in_ * inx; if (part <= 0) { const k = G.cine + '|' + (o.name || 'Josie') + '|out'; if (who === (o.name || 'Josie')) { const q = this.m.get(k) || { cine: G.cine, who: who, out: true, t: 0, all: 0, line, part: 0, big, talk: 0 }; q.t += dt; q.all += dt; if (q.t > .5 && !q.shot) { q.shot = 1; this.want = `${G.cine}_${who}_out`; } this.m.set(k, q); } continue; }
      const n = o.name || 'Josie', k = G.cine + '|' + n, q = this.m.get(k) || { cine: G.cine, who: n, t: 0, all: 0, part: 1, big, talk: 0, line: '', under: 0 }; q.all += dt; const talks = who === n; if (talks) q.talk += dt; if (part < .93) { q.t += dt; if (talks) q.cutTalk = (q.cutTalk || 0) + dt; if (q.t > .5 && !q.shot) { q.shot = 1; this.want = `${G.cine}_${n}`; } if (part < q.part) { q.part = part; q.x = +x.toFixed(2); q.y = +((y0 + y1) / 2).toFixed(2); q.line = line || (G.ui.pick ? '(a choice)' : ''); } }
      // and do the words lie right across it?
      if (on) { const r = say.getBoundingClientRect(), H = innerHeight, W = innerWidth, top_ = 1 - 2 * r.top / H; if (y0 + (y1 - y0) * .45 < top_ && y1 > 1 - 2 * r.bottom / H && Math.abs(x) * W / 2 < r.width * .3) { q.under += dt; q.underLine = line; } }
      this.m.set(k, q);
    }
  }
  // a picture of it, for whoever wants to see for themselves
  async shoot() { const w = this.want; this.want = null; if (!w || !window.snapface) return; this.G.draw(); await window.snapface(w); }
  list() { return [...this.m.values()]; }
}
