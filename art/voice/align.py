"""where every sound falls in every recording -> phones.json {nr: {d, words: [[word, t0, t1]], ph: [[phone, t0, t1]], beats: [[t, strength]], end}}   python3 align.py <part> <parts>"""
import sys, os, json, re, subprocess, numpy as np
from pocketsphinx import Decoder, Config
A = '../../game/assets/voice/'; L = json.load(open(A + 'lines.json')); part, parts = int(sys.argv[1]), int(sys.argv[2]); NUM = {'1982': 'nineteen eighty two', '1979': 'nineteen seventy nine', 'cabin 9': 'cabin nine'}
EX = {'troy': 'T R OY', "troy's": 'T R OY Z', 'maddox': 'M AE D AH K S', 'paige': 'P EY JH', 'mitch': 'M IH CH', 'kim': 'K IH M', 'howard': 'HH AW ER D', 'gary': 'G EH R IY', 'eli': 'IY L AY', 'splinter': 'S P L IH N T ER', "who's": 'HH UW Z', "how's": 'HH AW Z', 'hansel': 'HH AE N S AH L', 'gretel': 'G R EH T AH L', 'zoom': 'Z UW M', 'josie': 'JH OW S IY', 'zach': 'Z AE K', "zach's": 'Z AE K S', 'dell': 'D EH L', "dell's": 'D EH L Z', "sign's": 'S AY N Z', "jo's": 'JH OW Z', 'tess': 'T EH S', "tess's": 'T EH S AH Z', 'jo': 'JH OW', 'shh': 'SH', 'ba': 'B AA', 'marshmallows': 'M AA R SH M EH L OW Z', 'ow': 'AW', 'ketchup': 'K EH CH AH P', "aunt's": 'AE N T S', "what'd": 'W AH D', "where'd": 'W EH R D', "why'd": 'W AY D', "dad'll": 'D AE D AH L', "somebody's": 'S AH M B AA D IY Z', "nobody's": 'N OW B AA D IY Z', "whoever's": 'HH UW EH V ER Z', "chain's": 'CH EY N Z', "mine's": 'M AY N Z', 'binoculars': 'B AH N AA K Y AH L ER Z', 'loon': 'L UW N', 'dex': 'D EH K S', "he's": 'HH IY Z', "didn't": 'D IH D AH N T', "everybody's": 'EH V R IY B AA D IY Z', 'huh': 'HH AH', 'ironing': 'AY ER N IH NG', 'marshmallow': 'M AA R SH M EH L OW'}
KW = dict(bestpath=False, beam=1e-120, wbeam=1e-100, pbeam=1e-120, fwdflat=False) if len(sys.argv) > 3 else {}; ONLY = [int(q) for q in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
def dec():
    d = Decoder(Config(lm=None, **KW))
    for w, p in EX.items():
        if d.lookup_word(w) is None: d.add_word(w, p, False)
    return d
d = dec(); out = {}
for k, (nr, dur) in L.items():
    if ONLY and nr not in ONLY or not ONLY and nr % parts != part: continue
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'mp3/{nr:02d}.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout; x = np.frombuffer(raw, np.int16).astype(float) / 32768; t = k.split('|', 1)[1].lower().replace('’', "'")
    for a, b in NUM.items(): t = t.replace(a, b)
    w = re.findall(r"[a-z']+", t); w = [q.strip("'") or q for q in w]; miss = [q for q in w if d.lookup_word(q) is None]
    if miss: print(nr, 'unknown', miss)
    w = [q for q in w if q not in miss]; e = np.array([np.sqrt((x[i:i + 320] ** 2).mean()) for i in range(0, max(1, len(x) - 320), 160)]); r = {'d': round(len(x) / 16000, 3)}
    try:
        d.set_align_text(' '.join(w)); d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt(); d.set_alignment(); d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt(); al = d.get_alignment(); r['words'], r['ph'] = [], []
        for q in al:
            if q.name.startswith('<') or q.name == '(NULL)': continue
            r['words'].append([q.name, round(q.start / 100, 2), round((q.start + q.duration) / 100, 2)]); r['ph'] += [[p.name, round(p.start / 100, 2), round((p.start + p.duration) / 100, 2)] for p in q]
    except Exception as ex: print(nr, 'failed', ex, t); r['words'] = r['ph'] = []
    # what is stressed: the loud, high vowels
    f0 = np.zeros(len(e))
    for i in range(len(e)):
        s = x[i * 160:i * 160 + 800]
        if len(s) < 800 or e[i] < .02: continue
        s = s - s.mean(); c = np.correlate(s, s, 'full')[799:]; lo, hi = 16000 // 420, 16000 // 80; j = lo + c[lo:hi].argmax()
        if c[j] > .45 * c[0]: f0[i] = 16000 / j
    v = f0[f0 > 0]; m = np.median(v) if len(v) else 1; B = []
    for p, a, b in r['ph']:
        if p[:2] in ('AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'):
            i, j = int(a * 100), max(int(a * 100) + 1, int(b * 100)); en = e[i:j].max() if j <= len(e) and i < len(e) else 0; fz = f0[i:j]; fz = np.median(fz[fz > 0]) / m if (fz > 0).any() else .9; B.append([round((a + b) / 2, 2), float(en / (e.max() + 1e-9) * .55 + np.clip(fz - .8, 0, .8) * .55 + min(.3, b - a) * .7)])
    r['beats'] = [[a, round(b, 2)] for a, b in B]; voiced = np.nonzero(e > .012)[0]; r['on'] = [round(voiced[0] / 100, 2), round(voiced[-1] / 100, 2)] if len(voiced) else [0, r['d']]; r['e'] = ''.join(chr(65 + int(min(25, q / (e.max() + 1e-9) * 25))) for q in e[::3]); out[nr] = r
json.dump(out, open(os.environ.get('OUT') or ('fix.json' if ONLY else f'part{part}.json'), 'w')); print('part', part, len(out), 'lines, without sounds:', [n for n, r in out.items() if not r['ph']])
