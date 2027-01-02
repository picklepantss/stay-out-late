"""pack.py [all|game] : the clips the game uses -> game/assets/moves.bin. rb.py has read them out of Microsoft Rocketbox (MIT) before.
every bone is kept as how far it has turned from standing at ease, counted from the bone it hangs on; so a clip fits anybody"""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../josie']; from tailor import BONES, BI, PAR, FING, Av; import stand
RB = os.environ.get('RBM', '/tmp/rocketbox_moves/'); OUT = os.path.abspath(HERE + '/../../game/assets/moves.bin')
BODY = ['hips', 'spine', 'mid', 'chest', 'neck', 'head'] + [n + S for S in 'LR' for n in ('clav', 'uarm', 'farm', 'hand')] + [n + S for S in 'LR' for n in ('thigh', 'shin', 'foot', 'toe')]; HAND = [f'{f}{i}{S}' for S in 'LR' for f in FING for i in (1, 2, 3)]; ALL = BODY + HAND
def qm(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
inv = lambda q: q * [-1, -1, -1, 1]
REST, LEGH = {}, {}
for s, a in (('f', 'Female_Adult_08'), ('m', 'Male_Adult_12')): sk = Av(a).sk; M = {'hips': np.eye(3)} | {n: np.eye(3) for n in ('spine', 'mid', 'chest', 'neck', 'head')} | stand.rest(sk.J, sk.R); REST[s] = np.array([stand.quat(stand.C @ M[n] @ sk.R[n]) for n in BONES]); LEGH[s] = sk.J['hips'][2]
ORD = [BI[n] for n in ALL]; UP = [ALL.index(PAR[n]) if n in PAR else -1 for n in ALL]
def turned(q, s):
    """how the bones lie -> how far each has turned, from the one before it"""
    D = qm(q[:, ORD], inv(REST[s][ORD])[None]); o = D.copy()
    for i, p in enumerate(UP):
        if p >= 0: o[:, i] = qm(inv(D[:, p]), D[:, i])
    return o * np.where(o[..., 3:] < 0, -1, 1)
def load(n): z = np.load(RB + n + '.npz'); return z['q'].astype(float), z['p'].astype(float), float(z['fps'])
class Pack:
    """b: bodies (13 bit), f: fingers (8 bit), t: for talking, how much of a beat every moment is, and how far the hands are up"""
    def __init__(s): s.b, s.f, s.t = [], [], []; s.nb = s.nf = s.nt = 0; s.c, s.w, s.k, s.kg = {}, {}, {}, {}
    def body(s, a): at = s.nb; s.b.append(np.round(np.clip(a, -1, 1) * 4095).astype(np.int32)); s.nb += a.size; return at
    def hands(s, a): at = s.nf; s.f.append(np.round(np.clip(a, -1, 1) * 127).astype(np.int32)); s.nf += a.size; return at
    def clip(s, name, src, a=0, b=None, loop=1, fps=15, ff=None, beats=False, zero=None):
        q, p, f = load(src); t0 = np.arange(len(q)) / f; T = t0[-1]; b = T if b is None else b; n = int(round((b - a) * fps)) + 1; t = np.linspace(a, b, n); fps = (n - 1) / (b - a); q, p = near(t0, q, t), np.stack([[np.interp(t, t0, p[:, i, k]) for k in range(3)] for i in range(p.shape[1])], 0).transpose(2, 0, 1); D = turned(q, src[0]); h = (p[:, 0] - [0, LEGH[src[0]], 0]) / LEGH[src[0]]; h = h if zero is None else h - h[zero] * [1, 0, 1]
        v = np.linalg.norm(np.diff(p[:, 3:5], axis=0, append=p[-1:, 3:5]), axis=-1) * fps; v = np.maximum(v, np.roll(v, 1, 0)); on = (v < .13).astype(float); g = D[:, [ALL.index(x) for x in HAND], :3]; ff = ff or (3 if fps > 12 else 2); g = g[::ff]
        s.c[name] = [s.body(np.concatenate([D[:, :len(BODY), :3].reshape(n, -1), h / 2, on], 1)), n, int(loop), round(fps, 4), s.hands(g.reshape(len(g), -1)), len(g), ff]
        if beats:
            H = p[:, 5:7] - p[:, :1]; hv = np.linalg.norm(np.gradient(H, axis=0), axis=-1) * fps; v = np.convolve(hv.max(1), [.25, .5, .25], 'same'); d = np.maximum(-np.gradient(v) * fps, 0) * np.minimum(1, v / .25); d = np.convolve(d, [.25, .5, .25], 'same'); up = np.clip((H[..., 1] + .02 - H[..., 1].min()).max(1) / .45, 0, 1); s.c[name].append(s.nt); s.t += [np.round(np.clip(d / 9, 0, 1) * 255).astype(np.uint8), np.round(up * 255).astype(np.uint8)]; s.nt += 2 * n
        return D, p
    def gait(s, name, src):
        """one whole stride, begun when her left heel comes down, walking on the spot"""
        q, p, f = load(src); go = p[-1, 0, 2] - p[0, 0, 2]; n = len(q) - 1; w = p[:n, 3:5]; w = np.concatenate([w[-3:] - [0, 0, go], w, w[:3] + [0, 0, go]]); v = np.linalg.norm(w[4:-2] - w[2:-4], axis=-1) * f / 2; on = (v < max(.35, .12 * go / n * f)) & (w[3:-3, :, 1] < w[..., 1].min(0) + .03); on = np.stack([calm(on[:, i]) for i in (0, 1)], 1); t = np.arange(n + 1) / n; p = p.copy(); p[..., 2] -= (go * t)[:, None]; q, p = q[:n], p[:n]; z = p[:, 1, 2]; k = int(np.argmax(z - 2. * np.maximum(p[:, 1, 1] - p[:, 1, 1].min() - .05, 0))); q, p, on = np.roll(q, -k, 0), np.roll(p, -k, 0), np.roll(on, -k, 0).astype(float); c = p[:, 1:3, 2].mean(); D = turned(q, src[0]); L = LEGH[src[0]]
        h = (p[:, 0] - [0, L, c]) / L; body = np.concatenate([D[:, :len(BODY), :3].reshape(n, -1), h / 2, on], 1); g = D[:, [ALL.index(x) for x in HAND], :3].mean(0, keepdims=True); s.w[name] = [s.body(body), n, round(go / L, 4), round(f, 2), s.hands(g.reshape(1, -1))]; print(f'{name:18} {n} frames, stride {go:.2f} m, {go / n * f:.2f} m/s, down', ''.join('LR'[0] if a and not b else 'R' if b and not a else '2' if a else '.' for a, b in on))
    def take(s, name, q, grip, go, fps, it=None, fing=None):
        """a performance (takes.py): q: how far every bone has turned from the one it hangs on, grip: how far fingers bend left and right, and how much that counts, go: where the hips are, in metres. it: something she has in her right hand: where it is, seen from there, and how it is turned"""
        n = len(q); q = q * np.where(q[..., 3:] < 0, -1, 1); at = s.body(np.concatenate([q[..., :3].reshape(n, -1), grip[:, :2] / 4, np.zeros((n, 1)), grip[:, 2:]], 1)); g = np.round(go * 4096).astype(np.int32); assert np.abs(g).max() < 32767, name; s.k[name] = [at, n, fps, s.nb]; s.b.append(g); s.nb += g.size
        if fing is not None: f = fing * np.where(fing[..., 3:] < 0, -1, 1); s.kg[name] = [s.hands(f[..., :3].reshape(len(f), -1)), len(f)]
        if it is not None: v = np.array(it); v[:, 3:] *= np.where(v[:, 6:] < 0, -1, 1); g = np.round(np.concatenate([v[:, :3] * 4096, v[:, 3:6] * 4095], 1)).astype(np.int32); s.k[name].append(s.nb); s.b.append(g); s.nb += g.size
    def write(s, out):
        """every channel by itself, only what changes from one frame to the next, small numbers first: that packs well"""
        import zlib
        def lay(L): o = []; [o.append(np.diff(x, axis=0, prepend=0).T.ravel()) for x in L]; d = np.concatenate(o); return np.where(d < 0, -2 * d - 1, 2 * d).astype(np.uint16)
        B, F = lay(s.b), lay(s.f); raw = (B & 255).astype(np.uint8).tobytes() + (B >> 8).astype(np.uint8).tobytes() + (F & 255).astype(np.uint8).tobytes() + (F >> 8).astype(np.uint8).tobytes() + np.concatenate(s.t or [np.zeros(0, np.uint8)]).tobytes()
        j = json.dumps({'b': BODY, 'f': HAND, 'nb': s.nb, 'nf': s.nf, 'nt': s.nt, 'c': s.c, 'w': s.w, 'k': s.k, 'kg': s.kg}, separators=(',', ':')).encode(); c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(raw) + c.flush(); open(out, 'wb').write(np.uint32(len(j)).tobytes() + j + z); print(out, os.path.getsize(out) // 1000, 'KB (', len(raw) // 1000, ')', len(s.c), 'clips', round(sum((c[1] - 1) / c[3] for c in s.c.values())), 's', len(s.w), 'gaits', len(s.k), 'performances', round(sum((k[1] - 1) / k[2] for k in s.k.values())), 's')
def calm(o):
    """a foot comes down once in every stride: the longest stretch, and no gaps in it"""
    n = len(o); best = (0, 0)
    for a in range(n):
        if o[a] and not (o[a - 1] and o[a - 2]):
            k = 0
            while k < n and (o[(a + k) % n] or o[(a + k + 1) % n]): k += 1
            best = max(best, (k, a))
    r = np.zeros(n, bool); r[[(best[1] + i) % n for i in range(best[0])]] = True; return r
def near(t0, q, t):
    """turns between the frames that were recorded"""
    k = np.clip(np.searchsorted(t0, t) - 1, 0, len(t0) - 2); u = ((t - t0[k]) / (t0[k + 1] - t0[k]))[:, None, None]; a, b = q[k], q[k + 1]; b = b * np.where((a * b).sum(-1, keepdims=True) < 0, -1, 1); o = a + (b - a) * u; return o / np.linalg.norm(o, axis=-1, keepdims=True)
if __name__ == '__main__':
    P = Pack(); import re
    if sys.argv[1:2] == ['all']:
        for f in sorted(os.listdir(RB)):
            n = f[:-4]
            if re.match(r'^' + (sys.argv[2] if len(sys.argv) > 2 else 'f') + r'_(idle|gestic|crouch|wave|cheer_0[34]|knock|listen_door|sit_chair)', n): P.clip(n, n, fps=10)
            if re.match(r'^[fm]_(walk|run)', n) and not re.search('start|stop|_to_', n): P.gait(n, n)
        P.write(OUT)
    else: import choice, camping; choice.fill(P); camping.all_(P); P.write(OUT)
