"""the new head on the bench -> game/lab/lab.json"""
import json
from head import *
def dump(HD, tex):
    out = {'names': list(HD.X), 'tex': 'assets/tex/' + tex, 'parts': {}}; g3 = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]
    def part(v, F, uv, FT, sh, **k):
        key, vi, ui, idx = {}, [], [], []
        for a, b in zip(F, FT):
            q = []
            for i, j in zip(a, b):
                if (i, j) not in key: key[i, j] = len(vi); vi.append(i); ui.append(j)
                q.append(key[i, j])
            [idx.extend((q[0], q[i], q[i + 1])) for i in range(1, len(q) - 1)]
        vi = np.array(vi); by = {}; [by.setdefault(int(i), []).append(n) for n, i in enumerate(vi)]; d = {'v': np.round(g3(v)[vi], 6).ravel().tolist(), 'i': idx, 's': {}, 'w': [(l[0], b) for l in by.values() for b in l[1:]]} | k
        if uv is not None: d['uv'] = np.round(uv[np.array(ui)], 5).ravel().tolist()
        for n, x in sh.items(): x = g3(x)[vi]; e = np.nonzero(np.abs(x).max(1) > 2e-6)[0]; d['s'][n] = [e.tolist(), np.round(x[e] * 1e5).astype(int).ravel().tolist()]
        return d
    P = HD.v - HD.H; J = {'jaw': (turn(P, OPEN) - P) * HD.J[:, None]}; out['parts']['skin'] = part(P, HD.F, HD.uv, HD.FT, HD.X | J)
    for n, (v, F, col, X, low) in HD.keep.items(): q = v - HD.H; out['parts'][n] = part(q, F, None, F, X | ({'jaw': (turn(q, OPEN) - q) * low[:, None]} if low is not None else {}), c=col, r=.25)
    json.dump(out, open(HERE + '/../../game/lab/lab.json', 'w'))
