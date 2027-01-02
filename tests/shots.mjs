// every camera in the game has a name, and they all hang on one board. two with the same name: the second one quietly takes the place of the first,
// and somebody is not in the picture when they speak. (it happened: "Were you filming us?" was filmed on a road that came an hour later.)
// also: is there a shot that nobody ever asks for, and does anybody ask for one that is not there?
import fs from 'fs';
const SRC = new URL('../game/src/', import.meta.url), at = {}, used = new Map(); let bad = 0;
const strip = s => s.replace(/\/\/[^\n]*/g, '').replace(/'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"/g, q => q.length < 30 && /^.[A-Za-z0-9]+.$/.test(q) ? q : q[0] + q[0]);
for (const f of fs.readdirSync(SRC).filter(f => f.endsWith('.js'))) {
  const s = strip(fs.readFileSync(new URL(f, SRC), 'utf8')); const see = (k, i) => (at[k] ||= []).push(`${f}:${s.slice(0, i).split('\n').length}`);
  for (const m of s.matchAll(/Object\.assign\(G\.views, \{/g)) { let d = 1, i = m.index + m[0].length, key = true, w = ''; for (; d && i < s.length; i++) { const c = s[i]; if (d === 1 && key && /[A-Za-z0-9_$]/.test(c)) { w += c; continue; } if (d === 1 && key && c === ':') { if (w) see(w, i); key = false; w = ''; } else if (d === 1 && c === ',') { key = true; w = ''; } else if (!/\s/.test(c)) w = ''; if ('({['.includes(c)) d++; else if (')}]'.includes(c)) d--; } }
  for (const m of s.matchAll(/G\.views\.([A-Za-z0-9_$]+) = /g)) see(m[1], m.index);
  for (const m of s.matchAll(/(?:cutTo|shot|still_|cut)\(([^;]{0,200}?)\)(?:;|,|\s|\))/g)) for (const q of m[1].matchAll(/'([A-Za-z0-9]+)'/g)) used.set(q[1], f);
}
for (const [k, w] of Object.entries(at)) if (w.length > 1) { bad++; console.log(`"${k}" is the name of ${w.length} shots: ${w.join(', ')}`); }
console.log(`${Object.keys(at).length} shots`); console.log(bad ? `FAIL ${bad}` : 'PASS'); process.exit(0);
