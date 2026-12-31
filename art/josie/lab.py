"""WHO=josie python3 lab.py [raw] -> game/lab/lab.json, for tests/lab.html (raw: the open shapes as they come)"""
import sys, os, json; from face import *; import body as BD, paint
WHO = os.environ.get('WHO', 'josie'); B = BD.Body(); H = B.J['head']; f, ft = BF[BG['body']], BFT[BG['body']]; P = B.v - H; c = P[f].mean(1); ok = c[:, 2] > -.13; f, ft = f[ok], ft[ok]; c = c[ok]; uv2, hit = paint.where(BT)
pick = front(P)[f].min(1) > 0; S, q, T, qt = fine(f, ft, pick, len(BV), len(uv2)); uv = T @ uv2; print('fine', pick.sum(), 'of', len(f), '->', len(q))
g3 = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]]
def part(v, faces, uv=None, fuv=None, sh={}):
    """v and shapes in the figure's axes"""
    key, vi, ui, idx = {}, [], [], []; fuv = fuv if fuv is not None else faces
    for a, b in zip(faces, fuv):
        k = []
        for i, j in zip(a, b):
            if (i, j) not in key: key[i, j] = len(vi); vi.append(i); ui.append(j)
            k.append(key[i, j])
        k = list(dict.fromkeys(k)); [idx.extend((k[0], k[i], k[i + 1])) for i in range(1, len(k) - 1)]
    vi = np.array(vi); by = {}; w = []
    for n, i in enumerate(vi): by.setdefault(int(i), []).append(n)
    w = [(l[0], b) for l in by.values() for b in l[1:]]; d = {'v': np.round(g3(v)[vi], 6).ravel().tolist(), 'i': idx, 's': {}, 'w': w}
    if uv is not None: d['uv'] = np.round(uv[np.array(ui)], 5).ravel().tolist()
    for n, x in sh.items(): x = g3(x)[vi]; k = np.nonzero(np.abs(x).max(1) > 2e-6)[0]; d['s'][n] = [k.tolist(), np.round(x[k] * 1e5).astype(int).ravel().tolist()]
    return d
if len(sys.argv) > 1 and sys.argv[1] == 'raw': X = {k[8:-6].split('/')[-1]: target(k[8:-6]) for k in sorted(BD.TZ.files) if 'units/caucasian' in k and k.endswith('.index') and 'right' not in k}; SH = {n: B.shape(d) for n, d in X.items()}
else: SH = shapes(B); SH['jaw'] = (turn(P, OPEN) - P) * jawW()[:, None]
out = {'names': list(SH), 'tex': 'assets/tex/' + {'josie': 'j', 'tess': 't', 'zach': 'z', 'dell': 'd'}[WHO] + '_skin.webp', 'parts': {'skin': part(S @ P, q, uv, qt, {n: S @ d for n, d in SH.items()})}}
v, _, _, (I, w) = B.wear(D + 'eyes/low-poly/low-poly.mhclo'); fv, uu, fu = BD.npz(D + 'eyes/low-poly/low-poly.npz'); out['parts']['eyes'] = part(v - H, fv[:len(fv)], None, None) | {'c': '#c9c4bd', 'r': .15}
v, W, _, (I, w) = B.wear(D + 'teeth/teeth_base/teeth_base.mhclo'); fv, uu, fu = BD.npz(D + 'teeth/teeth_base/teeth_base.npz'); q = v - H; low = teethlow(v, fv); out['parts']['teeth'] = part(q, fv, None, None, {'jaw': (turn(q, OPEN) - q) * low[:, None]}) | {'c': '#e8dfcc', 'r': .2}
v, W, _, (I, w) = B.wear(D + 'tongue/tongue01/tongue01.mhclo'); fv, uu, fu = BD.npz(D + 'tongue/tongue01/tongue01.npz'); q = v - H; out['parts']['tongue'] = part(q, fv, None, None, {'jaw': turn(q, OPEN) - q}) | {'c': '#a8574f', 'r': .35}
json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + '/../../game/lab/lab.json', 'w')); print(os.path.getsize(os.path.dirname(os.path.abspath(__file__)) + '/../../game/lab/lab.json') // 1000, 'KB')
