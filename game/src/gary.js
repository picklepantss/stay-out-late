// Gary. The bones and the movements are those of the fox in the mesh2motion library (CC0); the raccoon round them and the jacket on him are made in art/gary.py and art/jacket.py.
import * as THREE from 'three';
import { glb, tex, ground, softTex } from './world.js';
const V3 = THREE.Vector3, Q4 = THREE.Quaternion, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const S = .30, STEP = .189;        // how big he is, and how fast the sneaking is when it runs as it was made
export async function makeGary(scene) {
  const [g, fur, cloth] = await Promise.all([glb('assets/gary.glb'), tex('assets/tex/gary.webp', true, false), tex('assets/tex/troy_coat.webp', true, false)]), root = new THREE.Group(), tilt = new THREE.Group(), by = {}; fur.anisotropy = cloth.anisotropy = 4;
  g.scene.traverse(o => { by[o.name] = o; if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } }); const skin = new THREE.MeshLambertMaterial({ map: fur }), wool = new THREE.MeshLambertMaterial({ map: cloth, side: 2 }), bead = new THREE.MeshBasicMaterial({ color: '#050404' }); by.gary.material = skin; by.eyel.material = by.eyer.material = bead; by.coat.material = by.hung.material = wool; by.coat.visible = false;
  const hung = by.hung; hung.removeFromParent(); hung.visible = true; tilt.scale.set(S, S * .84, S); tilt.add(g.scene); root.add(tilt); root.visible = false; scene.add(root);
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(.44, .95), new THREE.MeshBasicMaterial({ color: '#03040a', map: softTex(), transparent: true, opacity: .55, depthWrite: false })); blob.rotation.x = -Math.PI / 2; blob.position.y = .02; root.add(blob);
  const mx = new THREE.AnimationMixer(g.scene), act = Object.fromEntries(g.animations.map(c => [c.name, mx.clipAction(c)])), up = new V3(0, 1, 0), side = new V3(), A = new V3(), B = new V3(), q = new Q4(), p = new Q4(), r = new Q4(); const neck = ['spine_4', 'spine_5', 'head'].map(n => [by[n], by[n].quaternion.clone()]); let cur = null, way = null, v = 0, hy = 0, ly = 0, lp = 0;
  const X = { root, coat: by.coat, hung, look: null, shine: 0, yaw: 0, at: [0, 0], get v() { return v; },
    play(n, ease = .25, sp = 1) { const a = act[n]; a.timeScale = sp; if (cur === a) return; a.reset().setEffectiveWeight(1).play(); if (cur) a.crossFadeFrom(cur, ease, false); cur = a; },
    put(x, y, yaw) { way = null; X.to = null; X.wait = false; v = 0; X.at = [x, y]; X.yaw = yaw; hy = ground(x, -y); root.visible = true; X.play('stand', 0); tilt.rotation.x = 0; X.update(0); },
    // along these points. he waddles, and he is in no hurry
    go(pts, { v = .5, near = .07 } = {}) { return new Promise(ok => { X.to = null; way = { pts, i: 0, v, near, ok }; }); },
    stop() { way = null; X.to = null; X.wait = false; },
    // he turns round where he stands
    face(yaw) { way = null; X.to = yaw; },
    update(dt) {
      if (!root.visible) return; if (way && !X.wait) { const t = way.pts[way.i], dx = t[0] - X.at[0], dy = t[1] - X.at[1]; if (Math.hypot(dx, dy) < way.near) { if (++way.i >= way.pts.length) { const f = way.ok; way = null; f(); } } else { const d = wrap(Math.atan2(dx, -dy) - X.yaw); X.yaw += cl(d * 6, -3, 3) * dt; v = damp(v, way.v * (.2 + .8 * Math.max(0, Math.cos(d))), 7, dt); } } else v = damp(v, 0, 9, dt); let turns = false; if (X.to != null && (!way || X.wait)) { const d = wrap(X.to - X.yaw); X.yaw += cl(d * 5, -2.4, 2.4) * dt; turns = Math.abs(d) > .2; }
      const s = Math.sin(X.yaw), c = Math.cos(X.yaw); X.at[0] += s * v * dt; X.at[1] -= c * v * dt; const [x, y] = X.at, f = ground(x + s * .21, -y + c * .21), b = ground(x - s * .21, -y - c * .21); hy = dt ? damp(hy, (f + b) / 2, 14, dt) : (f + b) / 2; tilt.rotation.x = dt ? damp(tilt.rotation.x, cl(Math.atan2(b - f, .42), -.75, .75), 10, dt) : Math.atan2(b - f, .42); root.position.set(x, hy, -y); root.rotation.y = X.yaw;
      if (v > .04 || turns) X.play('sneak', .18, turns ? 2 : v / STEP); else if (cur === act.sneak) X.play('stand', .22); for (const [o, k] of neck) o.quaternion.copy(k); mx.update(dt); for (const [o, k] of neck) k.copy(o.quaternion);      // (the mixer leaves alone what stays as it was)
      let a = 0, e = 0; if (X.look) { by.head.getWorldPosition(A); B.copy(X.look).sub(A); a = cl(wrap(Math.atan2(B.x, B.z) - X.yaw), -1.35, 1.35); e = cl(Math.atan2(B.y, Math.hypot(B.x, B.z)), -.5, .6); } ly = damp(ly, a, 5, dt); lp = damp(lp, e, 5, dt);
      if (Math.abs(ly) + Math.abs(lp) > .003) { side.set(Math.cos(X.yaw), 0, -Math.sin(X.yaw)); for (const [o] of neck) { o.parent.updateWorldMatrix(true, false); o.parent.getWorldQuaternion(p); q.setFromAxisAngle(up, ly / 3).multiply(r.setFromAxisAngle(side, -lp / 3)); o.quaternion.premultiply(q.multiply(p)).premultiply(p.invert()); } }
    },
    // his eyes give the light back when he looks at whoever looks at him
    glint(cam) { by.head.updateWorldMatrix(true, false); const e = by.head.matrixWorld.elements; A.set(cam.matrixWorld.elements[12] - e[12], cam.matrixWorld.elements[13] - e[13], cam.matrixWorld.elements[14] - e[14]).normalize(); B.set(e[4], e[5], e[6]).normalize(); const k = X.shine * Math.pow(cl(A.dot(B)), 5); bead.color.setRGB(.02 + .95 * k, .016 + 1.1 * k, .016 + .72 * k); } };
  return X;
}
