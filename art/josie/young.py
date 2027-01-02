"""young.py: a teenager is not a small grown-up. the artists' heads are grown-ups (and a few children), all on one sheet: a place on the sheet is the same place on every face.
so a face here is its own head, part of the way to a child's, and then what makes it this one and nobody else: eyes, nose, mouth, jaw, cheeks, ears, neck, in millimetres.
python3 young.py <folder with the avatars>: takes the four children's heads out -> src/children.npz"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); MM = .001
CHILDREN = {'girl1': 'Children/Female_Child_01', 'girl2': 'Children/Female_Child_02', 'boy1': 'Children/Male_Child_01', 'boy2': 'Children/Male_Child_02'}
# mix: how much of whom is in it, the rest is the head itself; own: and how much more of what sets this head apart from the others. eyes: (bigger, further apart, higher, further out, tilted up outside), open: how far the lids stand open. nose: (narrower, flatter, shorter, bridge lower, tip rounder). lips: (fuller, wider, higher).
# chin: (up, narrower, forward), jaw: the corner of it goes in, cheek: rounder, bone: the cheekbone, brow: the ridge goes, fore: a rounder forehead, ears: (bigger, sticking out), neck: how thick, wide: the whole face, fat: under the chin, rest: how much of a smile there is in it when nothing happens, big: the head
TEEN = {'m': dict(own=.3, eyes=(.13, 0, 0, .6, 0), open=.30, nose=(.08, 2.4, 1.6, 1.0, .0), lips=(.14, .0, .0), chin=(4.5, .06, 0), jaw=3.0, cheek=2.0, bone=0, brow=1.4, fore=1.0, ears=(0, 0), neck=.86, wide=0, fat=0, rest=0, big=1.03),
        'f': dict(own=.3, eyes=(.15, 0, 0, .5, 0), open=.20, nose=(.08, 2.2, 1.4, .8, .0), lips=(.04, .0, .0), chin=(3.5, .03, 0), jaw=1.0, cheek=1.6, bone=0, brow=0, fore=.8, ears=(0, 0), neck=.92, wide=0, fat=0, rest=0, big=1.03)}
FACES = {
    # the one on the yearbook cover: broad, straight, a square chin
    'troy': dict(sex='m', rest=0.08, mix={'boy1': .42}, own=.35, eyes=(.10, .6, -.4, .2, 1), open=.18, nose=(.04, 1.6, 1.2, .2, 0), lips=(.10, .07, 0), chin=(2.6, -.08, 1.0), jaw=-.5, cheek=.6, bone=1.2, brow=.6, neck=.97, wide=.03, big=1.01),
    # a narrow fox: ears, freckles, no chin to speak of
    'mitch': dict(sex='m', rest=.07, mix={'boy1': .45}, own=.5, eyes=(.17, -1.2, .6, .6, -2), open=.45, nose=(.16, .2, 2.6, -.4, .10), lips=(.0, .10, .4), chin=(4.2, .16, -3.2), jaw=5.0, cheek=.4, bone=.6, brow=1.6, ears=(.16, 20), neck=.78, wide=-.045, big=1.045),
    # long and fine: high bones, a wide mouth
    'dex': dict(sex='m', mix={'boy2': .42}, own=.5, eyes=(.14, .4, .4, .8, 3), open=.24, nose=(.05, 2.0, 1.4, 1.0, 0), lips=(.18, .05, 0), chin=(1.0, .10, .6), jaw=3.4, cheek=-.6, bone=2.2, brow=1.0, fore=1.4, ears=(.04, 6), neck=.84, wide=-.035, big=1.0),
    # the big one: a round face, and small things in the middle of it
    'ray': dict(sex='m', rest=0.05, mix={'boy1': .50}, own=.1, eyes=(.05, -.6, .4, .2, -2), open=.20, nose=(-.04, 2.6, 2.4, 1.4, .14), lips=(.10, -.06, .6), chin=(4.0, -.06, -1.0), jaw=-5.0, cheek=6.5, bone=.5, brow=2.0, neck=1.14, wide=.075, fat=7.0, big=1.03),
    # short and square with a big nose and a bigger grin
    'gus': dict(sex='m', rest=0.14, mix={'boy1': .55}, own=-.3, eyes=(.16, .8, 1.0, 1.2, -3), open=.45, nose=(-.16, -1.4, .8, .6, .22), lips=(.06, .15, .4), chin=(6.5, -.05, .4), jaw=.0, cheek=3.6, bone=1.0, brow=1.0, ears=(.12, 14), neck=.96, wide=.045, fat=1.5, big=1.04),
    # the one nobody knows: bones, a straight nose, eyes lying deep
    'luke': dict(sex='m', mix={'boy1': .42}, own=.35, eyes=(.16, .2, -.4, .0, 2), open=.20, nose=(.15, 2.0, 1.4, .0, -.04), lips=(.20, -.02, .2), chin=(3.0, .12, .6), jaw=2.8, cheek=.2, bone=1.6, brow=.5, fore=.6, neck=.82, wide=-.025, big=1.02),
    # eighteen and taking it seriously: everything a little long
    'howard': dict(sex='m', mix={'boy1': .28}, own=.5, eyes=(.06, -1.0, .2, .2, -1), open=.22, nose=(.10, -.6, -.6, -.6, .05), lips=(.0, -.04, .2), chin=(-1.6, .08, 1.0), jaw=3.2, cheek=.0, bone=.4, brow=1.0, ears=(.14, 12), neck=.80, wide=-.035, big=1.0),
    'fitz': dict(sex='m', mix={'boy2': .22}, own=.25, eyes=(.10, .4, 0, .4, -2), open=-.06, nose=(-.03, 1.2, .6, .6, .06), lips=(.06, .02, 0), chin=(2.0, .0, 0), jaw=.5, cheek=1.6, brow=.6, neck=.90, big=1.02),
    'zach': dict(sex='m', mix={'boy1': .32}, own=.4, eyes=(.16, -.2, .2, .6, -1), open=.34, nose=(.08, -.2, .6, -.2, .08), lips=(.08, .05, 0), chin=(2.4, .12, -.8), jaw=3.8, cheek=.6, bone=.4, brow=1.2, ears=(.06, 8), neck=.80, wide=-.03, big=1.03),
    # a heart: broad bones, a small chin, a nose like a ski slope
    'paige': dict(sex='f', mix={'girl1': .66}, own=.15, rest=.10, eyes=(.23, .6, -.8, 1.0, 1), open=.28, nose=(.16, 2.8, 3.0, 1.2, .0), lips=(.10, -.06, .8), chin=(5.0, .10, .2), jaw=1.6, cheek=3.4, bone=.3, fore=1.2, neck=.86, wide=.02, big=1.045),
    # square and sunburnt, and looking right at you
    'kim': dict(sex='f', rest=0.06, mix={'girl2': .40}, own=.5, eyes=(.13, .8, 0, .4, 4), open=.16, nose=(-.06, 2.4, 1.2, 1.2, .06), lips=(.08, .10, 0), chin=(2.2, -.07, .6), jaw=-1.6, cheek=1.0, bone=1.8, neck=1.0, wide=.035, big=1.0),
    # long and hollow, mostly eyes
    'wren': dict(sex='f', mix={'girl2': .58}, own=.30, eyes=(.28, .3, -1.2, 1.0, 0), open=.32, nose=(.14, 2.2, 2.2, .8, .0), lips=(.08, -.12, .8), chin=(4.6, .10, 0), jaw=1.6, cheek=2.4, bone=.3, fore=1.4, neck=.82, wide=-.02, big=1.045),
    # the youngest: round, all cheeks
    'amy': dict(sex='f', rest=0.1, mix={'girl1': .30, 'girl2': .30}, own=.2, eyes=(.20, .4, .4, .9, -1), open=.34, nose=(-.02, 3.2, 2.8, 1.8, .14), lips=(.08, -.04, .5), chin=(5.6, .02, -.6), jaw=-1.2, cheek=4.2, bone=.2, neck=.92, wide=.04, fat=1.5, big=1.055),
    # somebody's father: no child in it any more. soft jaw, tired eyes that hang a little outside, and something kind about the mouth
    'dad': dict(sex='m', grown=1, mix={}, own=0, rest=.07, eyes=(.04, 0, -.3, .6, -6), open=-.20, nose=(-.06, -.8, -.6, 0, .08), lips=(.0, .0, .0), chin=(-.5, -.04, -1.2), jaw=-3.4, cheek=2.6, bone=.2, brow=.2, fore=.0, ears=(.06, 6), neck=1.06, wide=.025, fat=5.0, big=1.0),
    'josie': dict(sex='f', mix={'girl1': .62}, own=.18, rest=.05, eyes=(.24, .3, -1.0, 1.0, 0), open=.32, nose=(.10, 2.4, 2.4, 1.0, .06), lips=(.12, -.04, .8), chin=(5.2, .04, .2), jaw=1.0, cheek=3.6, bone=0, fore=1.3, neck=.86, wide=.01, big=1.05),
    'tess': dict(sex='f', mix={'girl1': .62}, own=.25, rest=.10, eyes=(.24, .4, -1.2, 1.0, 1), open=.36, nose=(.06, 2.6, 2.6, 1.2, .08), lips=(.10, -.02, .8), chin=(5.0, .03, .4), jaw=.4, cheek=3.6, bone=.2, fore=1.3, neck=.86, wide=.02, big=1.045)}
def head(n):
    f = f'{HERE}/src/{n}_head.npz'
    if os.path.exists(f): z = np.load(f); return {k: z[k] for k in z.files}
    z = np.load(HERE + '/src/children.npz'); return {k[len(n) + 1:]: z[k] for k in z.files if k.startswith(n + '_')}
def at(z, uv):
    """where on this head a place of the sheet is"""
    k = z['kind'] == 0; U = z['UV'][k].astype(float); P = z['X'][z['T'][k]].astype(float); a, b, c = U[:, 0], U[:, 1], U[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); ok = np.abs(d) > 1e-12; a, b, c, d, P = a[ok], b[ok], c[ok], d[ok], P[ok]; o = np.full((len(uv), 3), np.nan)
    for i in range(0, len(uv), 200):
        q = uv[i:i + 200, None]; w1 = ((q[..., 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (q[..., 1] - a[:, 1])) / d; w2 = ((b[:, 0] - a[:, 0]) * (q[..., 1] - a[:, 1]) - (q[..., 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; w0 = 1 - w1 - w2; m = np.minimum(np.minimum(w0, w1), w2); j = m.argmax(1); r = np.arange(len(j)); w = np.stack([w0[r, j], w1[r, j], w2[r, j]], 1); good = w.min(1) > -.5; w = np.clip(w, 0, None); w /= w.sum(1, keepdims=True); o[i:i + 200] = np.where(good[:, None], (P[j] * w[..., None]).sum(1), np.nan)
    return o
def near(P, Q, D, s=.014, fade=.05):
    """what the skin next to it does, for everything that is not skin itself"""
    from scipy.spatial import cKDTree
    d, i = cKDTree(P).query(Q, k=24); w = np.exp(-(d / s) ** 2 / 2 + (d[:, :1] / s) ** 2 / 2); w /= w.sum(1, keepdims=True); return (D[i] * w[..., None]).sum(1) * np.exp(-(np.maximum(0, d[:, :1] - .004) / fade) ** 2)
def blend(z, mix, own=0, sex='m'):
    """its own head, part of the way to somebody else's. -> X, S, eyes, r: an eye and the lids over it go together"""
    G = [n for n in FACES if FACES[n]['sex'] == sex and 'grown' not in FACES[n]]; mix = dict(mix) | {n: -own / len(G) for n in G if own}
    X, T, kind = z['X'].astype(float), z['T'], z['kind']; E = {s: z['eye' + s].astype(float) for s in 'LR'}; r = float(z['r']); i = T[kind == 0].ravel(); u, j = np.unique(i, return_index=True); uv = z['UV'][kind == 0].reshape(-1, 2)[j].astype(float); P = X[u]; D = np.zeros_like(P); C = {s: np.zeros(3) for s in 'LR'}; dr = 0.
    front = (P[:, 1] < .02) & (P[:, 2] > -.02) & (np.abs(uv[:, 0] - .5) < .24) & (P[:, 2] < .15)
    for n, a in mix.items():
        o = head(n); Q = at(o, uv); ok = ~np.isnan(Q).any(1); m = ok & front; c0, c1 = Q[m].mean(0), P[m].mean(0); k = np.sqrt(((P[m] - c1) ** 2).sum() / ((Q[m] - c0) ** 2).sum()); put = lambda q: (q - c0) * k + c1; d = np.where(ok[:, None], put(np.nan_to_num(Q)) - P, 0); D += a * d; dr += a * (float(o['r']) * k - r)
        for s in 'LR': C[s] += a * (put(o['eye' + s].astype(float)) - E[s])
        if not ok.all():      # where the other one has nothing to say: as next to it
            D[~ok] += a * near(P[ok], P[~ok], d[ok], .012, .03)
    hv = z['hv'][u] if 'hv' in z else ss(.145, .165, P[:, 2]); w = ss(.030, -.010, P[:, 1]) * ss(.172, .145, P[:, 2]) * ss(-.060, -.022, P[:, 2] - .25 * (P[:, 1] + .11)) * (1 - ss(.15, .85, hv)); ear = np.abs(P[:, 0]) > .078; w = np.where(ear, w * .5, w); D *= w[:, None]
    Y = X.copy(); Y[u] = P + D; S = {a: b.astype(float).copy() for a, b in zip(z['names'].tolist(), z['S'])}; g = (r + dr) / r; rest = np.setdiff1d(np.unique(T), u); ks = {k: np.unique(T[kind == k]) for k in range(6)}
    for k in (4, 5): q = np.setdiff1d(ks[k], u); Y[q] = X[q] + near(P, X[q], D) if len(q) else X[q]
    lip = np.hypot(uv[:, 0] - .5, (uv[:, 1] - .595) * 1.6) < .050; Y[ks[2]] = X[ks[2]] + D[lip].mean(0)
    for s, sg in (('L', 1), ('R', -1)):
        for k in (1, 3): q = ks[k][X[ks[k], 0] * sg > 0]; Y[q] = E[s] + C[s] + (X[q] - E[s]) * g
        k = ss(.030, .021, np.linalg.norm((X - E[s]) * [1, .7, 1], axis=1))[:, None]
        for a in S: S[a] = S[a] * (1 + (g - 1) * k)
    return Y, S, {s: E[s] + C[s] for s in 'LR'}, r + dr
def blob(P, c, R, sq=(1, 1, 1)): return np.clip(1 - (((P - c) * sq) ** 2).sum(1) / R ** 2, 0, 1) ** 2
class Warp:
    """bends the room a face is in; everything in it goes along, and so does everything it does"""
    def __init__(s, X, S): s.X, s.S = X, S
    def __call__(s, f): Y = f(s.X); s.S.update({a: f(s.X + b) - Y for a, b in s.S.items() if np.abs(b).max() > 1e-6}); s.X = Y
MARKS = {'brow': (.5, .245), 'root': (.5, .283), 'tip': (.5, .342), 'base': (.5, .368), 'mouth': (.5, .4052), 'lipT': (.5, .390), 'lipB': (.5, .426), 'chin': (.5, .470), 'corner': (.5476, .4066), 'wing': (.530, .352), 'bone': (.62, .325), 'buccal': (.64, .395), 'jaw': (.70, .44), 'fore': (.5, .17)}
def face(who):
    """-> X, S, eye, r, like in src/, but it is this face now"""
    z = head(who); d = FACES[who]; t = dict(TEEN[d['sex']]); t.update(d); X, S, eye, r = blend(z, t['mix'], t['own'], d['sex']); o = dict(z); o['X'] = X; M = {k: p for k, p in zip(MARKS, at(o, np.array([(a, 1 - b) for a, b in MARKS.values()])))}; w = Warp(X, S); E = eye; side = lambda P: np.sign(P[:, :1]) * np.array([[1, 0, 0]]) + [[0, 1, 1]]
    both = lambda P, c, R, sq=(1, 1, 1): blob(np.c_[np.abs(P[:, 0]), P[:, 1:]], np.array([abs(c[0]), *c[1:]]), R, sq)
    # the lower half of the face is shorter, the chin smaller
    up, na, fw = np.array(t['chin'], float); zc, ze = M['chin'][2], E['L'][2] - .016
    def chin(P): q = P.copy(); k = ss(ze, zc + .004, P[:, 2]) * ss(-.085, -.045, P[:, 2]) * ss(.02, -.045, P[:, 1]); q[:, 2] += up * MM * k; c = ss(M['lipB'][2] + .004, zc + .004, P[:, 2]) * ss(-.060, -.030, P[:, 2]) * ss(-.045, -.085, P[:, 1]); q[:, 0] *= 1 - na * c; q[:, 1] -= fw * MM * c; return q
    w(chin)
    def jaw(P): q = P.copy(); k = both(P, M['jaw'], .052, (.8, .75, 1)); s = np.sign(P[:, 0]); q[:, 0] -= s * t['jaw'] * MM * k; q[:, 2] += .45 * t['jaw'] * MM * k; k = both(P, M['buccal'] + [-.004, 0, -.006], .040, (.8, .8, 1)); q[:, 0] += s * t['cheek'] * .80 * MM * k; q[:, 1] -= t['cheek'] * .60 * MM * k; k = both(P, M['bone'], .030); q[:, 0] += s * t['bone'] * MM * k; q[:, 1] -= t['bone'] * .5 * MM * k; q[:, 0] *= 1 + t['wide'] * ss(-.05, -.01, P[:, 2]) * ss(.19, .12, P[:, 2]) * ss(.05, -.02, P[:, 1]); return q
    w(jaw)
    if t['fat']:
        def under(P): q = P.copy(); k = blob(P, M['chin'] + [0, .030, .004], .052, (.72, .85, 1.1)); q[:, 2] -= t['fat'] * MM * k; q[:, 1] -= .35 * t['fat'] * MM * k; return q
        w(under)
    nn, nf, nu, nb, nt = t['nose']; tip, base, root, wing = (M[k] for k in ('tip', 'base', 'root', 'wing'))
    def nose(P): q = P.copy(); k = blob(P, np.array([0, wing[1] + .002, (tip[2] + base[2]) / 2 + .002]), .036, (1, .9, .9)); q[:, 0] *= 1 - nn * 1.3 * k; k = blob(P, tip + [0, .004, -.002], .030, (1, .9, .8)); q[:, 1] += nf * 1.1 * MM * k; q[:, 2] += nu * 1.1 * MM * k; k = blob(P, (root * .55 + tip * .45) + [0, .004, 0], .030, (1.25, 1, .85)); q[:, 1] += nb * 1.1 * MM * k; k = blob(P, tip, .014); q[:, 0] *= 1 + nt * k; return q
    w(nose)
    lf, lw, lu = t['lips']; m0 = M['mouth']
    def lips(P): q = P.copy(); k = blob(P, m0, .034, (.85, .8, 1.5)); dz = P[:, 2] - m0[2]; q[:, 2] += dz * lf * k; q[:, 1] -= lf * 9 * MM * blob(P, m0, .030, (.75, .8, 1.9)) * ss(.0015, .0045, np.abs(dz)); q[:, 0] *= 1 + lw * blob(P, m0, .050, (.8, .8, 1)); q[:, 2] += lu * MM * k; return q
    w(lips)
    bz = E['L'][2] + .019
    def brow(P): q = P.copy(); k = both(P, np.array([.026, M['brow'][1] + .006, bz]), .034, (.75, .9, 1.15)); q[:, 1] += t['brow'] * MM * k; k = blob(P, M['fore'] + [0, .006, 0], .062, (.8, .8, 1)); q[:, 1] -= t['fore'] * MM * k; return q
    w(brow)
    g, ap, hi, ou, tl = t['eyes']
    def eyes(P):      # the ball and the lids on it: turned, moved and grown as one. further away it dies down
        q = P.copy()
        for s, sg in (('L', 1), ('R', -1)): c = E[s]; f = ss(.046, r * 1.08, np.linalg.norm((P - c) * [1, .7, 1], axis=1))[:, None]; v = P - c; a = -sg * tl * np.pi / 180; co, si = np.cos(a), np.sin(a); v2 = np.c_[v[:, 0] * co + v[:, 2] * si, v[:, 1], -v[:, 0] * si + v[:, 2] * co] * (1 + g); q += f * (v2 - v + np.array([sg * ap, -ou, hi]) * MM)
        return q
    w(eyes); E = {s: E[s] + np.array([(1 if s == 'L' else -1) * ap, -ou, hi]) * MM for s in 'LR'}; r = r * (1 + g); op = t['open']
    eb, eo = t['ears']
    if eb or eo:
        uv = np.zeros((len(w.X), 2)); k0 = z['kind'] == 0; uv[z['T'][k0].ravel()] = z['UV'][k0].reshape(-1, 2); on = np.zeros(len(w.X)); i = np.unique(z['T'][k0]); dx = np.abs(np.abs(uv[i, 0] - .5) - .262); on[i] = ss(1.25, .80, np.hypot(dx / .050, (uv[i, 1] - .655) / .075)); P = w.X
        for sg in (1, -1): k = on * (P[:, 0] * sg > .05); c = np.average(P, 0, k * ss(.084, .074, P[:, 0] * sg) + 1e-9); v = P - c; a = sg * eo * np.pi / 180; co, si = np.cos(a), np.sin(a); b = v[:, 1] > -.004; v2 = np.c_[v[:, 0] * co + v[:, 1] * si, -v[:, 0] * si + v[:, 1] * co, v[:, 2]] * (1 + eb); P = P + (v2 - v) * k[:, None]
        w.X = P
    nk = t['neck']; line = lambda P: -.024 + (P[:, 1] + .11) * .30
    def neck(P): q = P.copy(); k = ss(.012, -.020, P[:, 2] - line(P)) * ss(-.150, -.085, P[:, 2]); ax = np.array([0, .012 - .10 * np.clip(-.02, None, 0)]); c = np.c_[0 * P[:, 0], .010 + .18 * np.clip(-P[:, 2] - .03, 0, .08)]; q[:, :2] = c + (P[:, :2] - c) * (1 + (nk - 1) * k)[:, None]; return q
    w(neck); X, S = w.X, w.S
    for s in 'LR': X = X + op * S['wide' + s]; S['blink' + s] = S['blink' + s] - op * S['wide' + s]; S['wide' + s] = S['wide' + s] * (1 - .55 * op)
    if t['rest']: X = X + t['rest'] * (S['smileL'] + S['smileR'])
    return dict(z, X=X, S=S, eye=E, r=r, big=t['big'])
if __name__ == '__main__':
    import rocket, tempfile; rocket.AV = sys.argv[1]; keep = rocket.HERE; o = {}
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(d + '/src'); rocket.HERE = d
        for n, p in CHILDREN.items(): rocket.head(n, p); z = np.load(f'{d}/src/{n}_head.npz'); k = np.isin(z['kind'], (0, 1)); o |= {f'{n}_{a}': z[a] for a in ('X', 'eyeL', 'eyeR', 'r')} | {f'{n}_{a}': z[a][k] for a in ('T', 'UV', 'kind')}
    np.savez_compressed(HERE + '/src/children.npz', **o); print('children', os.path.getsize(HERE + '/src/children.npz') // 1000, 'KB')
