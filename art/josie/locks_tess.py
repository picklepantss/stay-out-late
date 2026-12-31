"""the same as locks.py, for hair that is nearly straight. -> ../tex/straight_raw.png"""
import locks, numpy as np; from locks import *
def lock(kind, r):
    M = 190; s = np.linspace(0, 1, M); N, wid, loose = [(430, .0135, .05), (460, .0140, .06), (400, .0130, .08), (440, .0138, .06), (300, .0115, .10), (330, .0120, .08), (90, .010, .3), (40, .012, 1.)][kind]; out, rad = [], []; nb = 7; cx = r.uniform(-1, 1, nb) * wid; ph = r.uniform(0, 6.28, nb)
    for j in range(N):
        b = r.integers(nb); ls = r.random() < loose; ln = locks.L_ * (r.uniform(.80, .97) if not ls else r.uniform(.5, .97)); t = s * ln; o = r.normal(0, .0026, 2); w = .0022 * np.sin(6.28 * t / .17 + ph[b]) * s + noise(1, M, 60, r)[0] * (.0011 if not ls else .003) * (.3 + s) + noise(1, M, 12, r)[0] * .00018; x = (cx[b] + o[0] * (1 if not ls else 1.8)) * (1 - .28 * s ** 3) + w; y = .0035 * np.cos(cx[b] * 300 + ph[b]) + o[1] + noise(1, M, 60, r)[0] * .0012; out.append(np.c_[x, y, -t]); rad.append(.00016 * (1 - .75 * sm(.80, 1, s)) * r.uniform(.8, 1.15))
    return np.array(out), np.array(rad)
locks.lock = lock
import shutil; shutil.copy('../tex/curls_raw.png', '../tex/curls_keep.png')
try: main()
finally: shutil.move('../tex/curls_raw.png', '../tex/straight_raw.png'); shutil.move('../tex/curls_keep.png', '../tex/curls_raw.png')
