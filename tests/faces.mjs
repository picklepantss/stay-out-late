import fs from 'fs';
// what frame.js saw, put into words. the worst first
export function tell(part, F) {
  const L = F.filter(q => !q.out && q.t > .35).sort((a, b) => (b.cutTalk || 0) * 9 + b.t * (1 - b.part) * b.big * 9 - (a.cutTalk || 0) * 9 - a.t * (1 - a.part) * a.big * 9);
  for (const q of L) console.log(`${q.cutTalk > .3 ? 'CUT WHILE TALKING' : 'cut              '} ${part} [${q.cine}] ${q.who}: ${Math.round(q.part * 100)} % of the head left, ${q.t.toFixed(1)} of ${q.all.toFixed(1)} s, at ${q.x} ${q.y}, head ${Math.round(q.big * 100)} % high: ${q.line}`);
  for (const q of F.filter(q => q.under > .5)) console.log(`words over a face ${part} [${q.cine}] ${q.who}: ${q.under.toFixed(1)} s: ${q.underLine}`);
  for (const q of F.filter(q => q.out && q.t > .6)) console.log(`not in the picture ${part} [${q.cine}] ${q.who}, ${q.t.toFixed(1)} s: ${q.line}`);
}
// PICS=folder: and a picture of every one of them
export async function pics(pg, part) { if (!process.env.PICS) return; fs.mkdirSync(process.env.PICS, { recursive: true }); const z = pg.viewportSize(); await pg.exposeFunction('snapface', async n => { await pg.screenshot({ path: `${process.env.PICS}/${z.width}x${z.height}_${part}_${n}.png` }); }); }
