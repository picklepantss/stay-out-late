// somebody who looks through the camcorder for the tests: swings it to one after the other, goes close, waits until they have said what they have to say, and goes on. about as fast as a hand with a mouse
// window.eye(G, order) gives a function to be called before every step. order: whom, one after the other ; 'x,y' in radians for a place where nobody is
window.eye = (G, order, o = {}) => {
  let i = 0, t = 0, near = 0, was = 0, calm = 0, long = 0; const V = new G.cam.position.constructor(), seen = window.EYE_ = { done: [], t: {} };
  return () => {
    if (G.cine !== 'spy' || !G.ask?.low) { t = near = 0; return; } const k = order[i], I = G.I; if (!k) { I.goes = false; return; } const now = G.cineT, dt = Math.min(.1, Math.max(0, now - was)), talk = document.getElementById('say').classList.contains('on'); was = now; if (!talk) t += dt; const met = G.st.met || [];
    if (met.includes(k)) { calm = talk ? 0 : calm + dt; if (calm > 1.4 || o.rude) { calm = 0; seen.done.push(k); i++; t = 0; I.goes = false; } return; }
    const f = G.cam.fov * (G.cam.aspect < 1 ? 1 / 1.55 : 1), kk = f / 7.2, h = G.cam.fov * Math.PI / 360; G.cam.updateMatrixWorld(); if (k.includes?.(',')) { const [a, b] = k.split(',').map(Number); V.set(.55 + 50 * Math.sin(a) * Math.cos(b), G.cam.position.y + 50 * Math.sin(b), 64.9 - 50 * Math.cos(a) * Math.cos(b)); if (t > 4) { i++; t = 0; return; } } else { V.copy(G.HEAD[k]); V.y -= .5; }
    V.applyMatrix4(G.cam.matrixWorldInverse); const dx = Math.atan2(V.x, -V.z), dy = Math.atan2(V.y, -V.z), lim = o.lim || 22, c = v => Math.max(-lim, Math.min(lim, v)); I.look.x += c(dx * .35 / (.00062 * kk)); I.look.y += c(-dy * .35 / (.00055 * kk)); const on = Math.hypot(dx, dy) < h * .5; near = on ? near + dt : 0;
    if (near > .2 && !I.goes && !talk) { I.goes = true; I.hit.act = true; long = 0; } if (I.goes && f > 5 && !talk && (long += dt) > 1.3) I.goes = false; if (I.goes && near === 0 && Math.hypot(dx, dy) > h * 1.6) I.goes = false; if (t > 25) { i++; t = 0; I.goes = false; }
  };
};
