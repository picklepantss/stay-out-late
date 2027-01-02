// pushes the bicycle out of the yard the way a person does: round by the pool, through the gate, off down the street. called every frame; says whether it had anything to do. shut: the gate is closed behind her first
window.bikeOut = (G, shut) => {
  window.pebble(G); const { I, P, st, wheel: w } = G, R = [[-1.5, 6.2], [-5.6, 6.0], [-8.8, 3.2], [-8.93, .4], [-8.93, -1.1]], me = window.bikeOut; if (st.step !== 'wheel' && st.step !== 'out') { me.k = 0; return false; }
  if (P.locked || G.busy || G.cine) { I.stick = null; return true; } if (st.step === 'out') { I.stick = null; G.interact(shut && G.things.gate ? 'gate' : 'street'); return true; }
  const [x, y] = R[me.k || 0], d = Math.hypot(x - w.x, y - w.y); if (d < .8) { if (me.k < R.length - 1) me.k++; else { I.stick = null; G.interact('gate'); return true; } }
  P.cy = Math.atan2(x - w.x, -(y - w.y)); I.stick = { x: 0, y: 1, mag: .9 }; return true;
};
// throws pebbles the way a person does: holds, waits until the ring is on the glass, lets go. called every frame. pebble.miss = 2: the first two go wrong, the first one into the gutter and the next one too high
window.pebble = G => {
  const A = G.aim, I = G.I, me = window.pebble; if (!A || A.phase !== 'ready' && A.phase !== 'hold') { if (me.on) I.goes = me.on = false; return; }
  if (A.phase === 'ready') { if (!me.on) me.n = (me.n || 0) + 1; me.on = I.goes = true; return; } const m = me.n <= (me.miss || 0); if (m ? me.n % 2 ? A.k > .15 : A.k > .9 : A.on === 'glass' && A.k > .56) I.goes = false;
};
