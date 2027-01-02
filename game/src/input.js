// Keyboard, mouse, touch and gamepad, boiled down to: move, run, look, act, and which kind of hands are playing.
export class Input {
  constructor(el) {
    this.k = {}; this.look = { x: 0, y: 0 }; this.hit = {}; this.move = { x: 0, y: 0, mag: 0 }; this.run = false; this.mode = matchMedia('(pointer: coarse)').matches ? 'touch' : 'keys'; this.lastLook = -9; this.free = false; this.tk = {}; this.pw = []; const now = () => performance.now() / 1000;
    addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (this.menu?.on) { this.mode = 'keys'; if (!e.repeat && this.menu.key(e.code, e.shiftKey)) e.preventDefault(); return; } if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Tab'].includes(e.code)) e.preventDefault(); if (!e.repeat) { this.k[e.code] = true; this.hit[e.code] = true; if (['KeyE', 'Enter', 'Space'].includes(e.code)) this.hit.act = true; } this.mode = 'keys'; }); addEventListener('keyup', e => { this.k[e.code] = false; }); addEventListener('blur', () => { this.k = {}; });
    el.addEventListener('mousedown', () => { this.mode = 'keys'; this.drag = true; if (document.pointerLockElement === el) this.hit.act = true; else if (this.free && document.pointerLockElement !== el) { try { el.requestPointerLock()?.catch?.(() => { }); } catch { } } }); addEventListener('mouseup', () => { this.drag = false; });
    addEventListener('mousemove', e => { if (document.pointerLockElement === el || this.drag) { this.look.x += e.movementX; this.look.y += e.movementY; this.lastLook = now(); } });
    addEventListener('wheel', e => { if (!this.menu?.on && e.deltaY) this.hit.wheel = Math.sign(e.deltaY); }, { passive: true });
    const ring = document.getElementById('ring'), knob = document.getElementById('knob'); let st = null, lk = null;
    el.addEventListener('touchstart', e => { e.preventDefault(); this.mode = 'touch'; for (const t of e.changedTouches) { if (t.clientX < innerWidth * .48 && !st) { st = { id: t.identifier, x: t.clientX, y: t.clientY }; ring.style.cssText = `display:block;left:${t.clientX}px;top:${t.clientY}px`; knob.style.transform = ''; } else if (!lk) lk = { id: t.identifier, x: t.clientX, y: t.clientY }; } }, { passive: false });
    el.addEventListener('touchmove', e => { e.preventDefault(); for (const t of e.changedTouches) { if (st && t.identifier === st.id) { let x = t.clientX - st.x, y = t.clientY - st.y; const d = Math.hypot(x, y), m = 58; if (d > m) { x *= m / d; y *= m / d; } knob.style.transform = `translate(${x}px,${y}px)`; this.stick = { x: x / m, y: -y / m, mag: Math.min(1, d / m), far: d > m * 1.5 }; } if (lk && t.identifier === lk.id) { this.look.x += (t.clientX - lk.x) * 2.1; this.look.y += (t.clientY - lk.y) * 2.1; lk.x = t.clientX; lk.y = t.clientY; this.lastLook = now(); } } }, { passive: false });
    const end = e => { for (const t of e.changedTouches) { if (st && t.identifier === st.id) { st = null; this.stick = null; ring.style.display = 'none'; } if (lk && t.identifier === lk.id) lk = null; } }; el.addEventListener('touchend', end); el.addEventListener('touchcancel', end);
  }
  unlock() { if (document.pointerLockElement) document.exitPointerLock(); }
  poll(dt) {
    const k = this.k; let x = (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), y = (k.KeyW || k.ArrowUp ? 1 : 0) - (k.KeyS || k.ArrowDown ? 1 : 0), mag = Math.min(1, Math.hypot(x, y)); this.run = !!(k.ShiftLeft || k.ShiftRight); if (mag) { x /= Math.hypot(x, y); y /= Math.hypot(x, y); }
    if (this.stick) { x = this.stick.x; y = this.stick.y; mag = this.stick.mag; this.run = this.stick.far; const l = Math.hypot(x, y) || 1; x /= l; y /= l; if (mag < .15) mag = 0; }
    for (const p of navigator.getGamepads?.() || []) { if (!p?.connected) continue; const z = v => Math.abs(v) < .18 ? 0 : v, a = z(p.axes[0] || 0), b = z(p.axes[1] || 0), c = z(p.axes[2] || 0), d = z(p.axes[3] || 0); if (a || b) { mag = Math.min(1, Math.hypot(a, b)); x = a / Math.hypot(a, b); y = -b / Math.hypot(a, b); this.mode = 'pad'; } if (c || d) { this.look.x += c * 900 * dt; this.look.y += d * 620 * dt; this.lastLook = performance.now() / 1000; this.mode = 'pad'; } const B = p.buttons.map(q => q.pressed); if (B[5] || B[7]) this.run = true; const new_ = i => B[i] && !this.pw[i]; if (this.menu?.on) { const m = this.menu, v = Math.abs(b) > .6 ? Math.sign(b) : 0; if (new_(13) || v > 0 && !(this.pv > 0)) m.go(1); if (new_(12) || v < 0 && !(this.pv < 0)) m.go(-1); if (new_(0) || new_(9)) m.take(); this.pv = v; } else [[0, 'act'], [2, 'c0'], [1, 'c1']].forEach(([i, n]) => { if (new_(i)) { this.hit[n] = true; this.mode = 'pad'; } }); this.pw = B; break; }
    this.move = { x, y, mag };
  }
  // is it held down? the key, the mouse, the button on the glass, the one on the pad
  get press() { const k = this.k; return !!(k.KeyE || k.Enter || k.Space || this.drag || this.goes || this.pw[0]); }
  // the same without the mouse when that is what looks around
  get grips() { const k = this.k; return !!(k.KeyE || k.Enter || k.Space || this.goes || this.pw[0] || this.drag && document.pointerLockElement); }
  take(n) { const h = this.hit[n]; this.hit[n] = false; return !!h; }
  end() { this.look.x = this.look.y = 0; this.hit = {}; }
  glyph() { return this.mode === 'pad' ? 'A' : this.mode === 'touch' ? '' : 'E'; }
}
