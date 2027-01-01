"""trims and levels the chosen takes: art/voice/mp3, and a list the game reads. then pack.py puts them into the game"""
import json, sys, subprocess, os, glob, numpy as np; from lines import L
T, O, S = sys.argv[1], '../../game/assets/voice', 'mp3'; R = {r['i']: r for f in glob.glob(T + '/r*.json') for r in json.load(open(f)) if r['said'] == L[r['i']][1]}; sr = 24000; P = {}; FROM = int(sys.argv[2]) if len(sys.argv) > 2 else 0     # from which line on. the ones before it are kept as they are
M = {k: v for k, v in json.load(open(f'{O}/lines.json')).items() if v[0] < FROM} if FROM else {}
for i, (who, tx, how) in enumerate(L):
    if i < FROM: continue
    x = np.frombuffer(open(f"{T}/{i:02d}_{R[i]['take']}.pcm", 'rb').read(), '<i2').astype(float) / 32768; h = sr // 100; e = np.sqrt(np.convolve(x * x, np.ones(h) / h, 'same')); on = np.nonzero(e > max(e.max() * .025, .0012))[0]; a, b = max(0, on[0] - int(.05 * sr)), min(len(x), on[-1] + int(.16 * sr)); x = x[a:b]; e = e[a:b]
    x = x - x.mean(); loud = e > e.max() * .15; x *= .115 / np.sqrt((x[loud] ** 2).mean()); x = np.tanh(x * 1.1) / 1.1; n = int(.012 * sr); x[:n] *= np.linspace(0, 1, n); m = int(.07 * sr); x[-m:] *= np.linspace(1, 0, m)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', '-map_metadata', '-1', f'{S}/{i:02d}.mp3'], input=(np.clip(x, -1, 1) * 32767).astype('<i2').tobytes(), check=True); M[who + '|' + tx] = [i, round(len(x) / sr, 2)]
    f0 = []
    for k in range(0, len(x) - 1200, 600):
        w = x[k:k + 1200]
        if (w ** 2).mean() < .004: continue
        w = w - w.mean(); c = np.correlate(w, w, 'full')[1199:]; lo, hi = sr // 420, sr // 75; q = lo + c[lo:hi].argmax()
        if c[q] > .5 * c[0]: f0.append(sr / q)
    P.setdefault(who or 'thinking', []).append((round(np.median(f0)) if f0 else 0, i))
json.dump(M, open(f'{O}/lines.json', 'w'), ensure_ascii=False, indent=0)
for w, p in P.items(): print(w, 'pitch', np.median([q[0] for q in p]), 'far off:', [q for q in p if abs(q[0] / np.median([z[0] for z in p]) - 1) > .28])
print('seconds', round(sum(v[1] for v in M.values())), 'longest', max(M.values(), key=lambda v: v[1]), 'KB', sum(os.path.getsize(f) for f in glob.glob(S + '/*')) // 1024); import pack
