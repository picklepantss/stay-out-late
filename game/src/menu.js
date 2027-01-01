// What is on the title and at the end also works without a finger or a mouse; and the game knows where you stopped.
import { $ } from './ui.js';
const KEY = 'stay-out-late', V = 1;
// only in this browser, and only how far the story is. a browser that doesn't want to keep anything simply doesn't
export const kept = { get() { try { const s = JSON.parse(localStorage.getItem(KEY)); return s?.v === V ? s.s : null; } catch { return null; } }, set(s) { try { s ? localStorage.setItem(KEY, JSON.stringify({ v: V, s })) : localStorage.removeItem(KEY); } catch { } } };
// tab or the arrows go from one button to the next, enter, space or E takes it
export class Menu {
  get on() { const t = $('title'), e = $('end'); return e.classList.contains('on') ? e : document.body.classList.contains('ready') && !t.classList.contains('gone') ? t : null; }
  get all() { return [...this.on?.querySelectorAll('button') || []].filter(b => b.offsetParent); }
  go(d) { const a = this.all, i = a.indexOf(document.activeElement); a[i < 0 ? d > 0 ? 0 : a.length - 1 : (i + d + a.length) % a.length]?.focus({ focusVisible: true }); }
  take() { const a = this.all; (a.includes(document.activeElement) ? document.activeElement : a[0])?.click(); }
  key(c, back) { if (c === 'Tab') this.go(back ? -1 : 1); else if (c === 'Enter' || c === 'Space' || c === 'KeyE') this.take(); else if (c === 'ArrowDown' || c === 'ArrowRight' || c === 'KeyS') this.go(1); else if (c === 'ArrowUp' || c === 'ArrowLeft' || c === 'KeyW') this.go(-1); else return false; return true; }
}
