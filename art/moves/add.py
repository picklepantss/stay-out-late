"""add.py [out.bin] : puts more recordings into game/assets/moves.bin without making the rest again. more.py says which, and what they are called.
add.py out.bin change : only the getting up and sitting down (more.CHANGE)
add.py out.bin t_home:up=dad_up ... : the same for whole movements that have been fitted to a place (takes.py)
what is there already stays exactly as it is, bit for bit; a clip with the same name is replaced"""
import os, sys, json, zlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import pack
def old(f=pack.OUT):
    """the file, back in the hands of pack.Pack"""
    u = open(f, 'rb').read(); n = int(np.frombuffer(u[:4], '<u4')[0]); H = json.loads(u[4:4 + n]); raw = np.frombuffer(zlib.decompress(u[4 + n:], -15), np.uint8); nb, nf = H['nb'], H['nf']; z, zf = len(H['b']) * 3 + 5, len(H['f']) * 3
    un = lambda lo, hi: (lambda e: np.where(e & 1, -(e + 1) // 2, e // 2))(lo.astype(np.int32) | hi.astype(np.int32) << 8); B, F = un(raw[:nb], raw[nb:2 * nb]), un(raw[2 * nb:2 * nb + nf], raw[2 * nb + nf:2 * nb + 2 * nf]); t = raw[2 * nb + 2 * nf:]
    P = pack.Pack(); P.c, P.w, P.k, P.kg = H['c'], H['w'], H['k'], H.get('kg', {}); bl = [(c[0], c[1], z) for c in P.c.values()] + [(c[0], c[1], z) for c in P.w.values()] + [(c[0], c[1], z) for c in P.k.values()] + [(c[3], c[1], 3) for c in P.k.values()] + [(c[4], c[1], 6) for c in P.k.values() if len(c) > 4 and c[4] is not None]; fl = [(c[4], c[5], zf) for c in P.c.values()] + [(c[4], 1, zf) for c in P.w.values()] + [(c[0], c[1], zf) for c in P.kg.values()]
    for L, src, out in ((bl, B, P.b), (fl, F, P.f)):
        at = 0
        for a, r, c in sorted(L): assert a == at, (a, at); out.append(np.cumsum(src[a:a + r * c].reshape(c, r), 1).T.astype(np.int32)); at += r * c
        assert at == len(src)
    P.nb, P.nf, P.nt, P.t = nb, nf, H['nt'], [t]; return P
def without(P, names):
    """some clips out of it, and everything behind them moves up"""
    names = [n for n in names if n in P.c]
    if not names: return P
    for L, ix, ln in ((P.b, 0, 1), (P.f, 4, 5)):
        cut = sorted(P.c[n][ix] for n in names); at, keep, mv = 0, [], []
        for a in L:
            if at in cut: mv.append((at, a.size))
            else: keep.append(a)
            at += a.size
        L[:] = keep; sh = lambda x: x - sum(s for p, s in mv if p < x)
        for n, c in P.c.items():
            if n not in names: c[ix] = sh(c[ix])
        for c in P.w.values(): c[ix] = sh(c[ix])
        if ix == 0:
            for c in P.k.values(): c[0], c[3] = sh(c[0]), sh(c[3]); c[4:5] = [sh(x) for x in c[4:5] if x is not None]
        else:
            for c in P.kg.values(): c[0] = sh(c[0])
    for n in names: P.c.pop(n)        # (beats in t stay where they are: a few hundred bytes)
    P.nb, P.nf = sum(a.size for a in P.b), sum(a.size for a in P.f); return P
def drop(P, names):
    """the same for whole movements"""
    cut = sorted(x for n in names if n in P.k for x in [P.k[n][0], *P.k[n][3:5]] if x is not None); at, keep, mv = 0, [], []
    for a in P.b: (mv.append((at, a.size)) if at in cut else keep.append(a)); at += a.size
    P.b[:] = keep; sh = lambda x: x - sum(s for p, s in mv if p < x); [P.k.pop(n, None) for n in names]
    for c in [*P.c.values(), *P.w.values()]: c[0] = sh(c[0])
    for c in P.k.values(): c[0], c[3:] = sh(c[0]), [x if x is None else sh(x) for x in c[3:]]
    P.nb = sum(a.size for a in P.b); return P
if __name__ == '__main__' and sys.argv[2:] == ['change']:
    import more; P = old(); more.change(without(P, [s + '_' + k for s in 'mf' for k in more.CHANGE[s]])); P.write(sys.argv[1])
elif __name__ == '__main__' and len(sys.argv) > 2:
    import takes; L = sys.argv[2:]; V = [takes.made(*takes.split(s)[:2]) for s in L]; P = drop(old(), [takes.split(s)[2] for s in L]); [P.take(takes.split(s)[2], *v[0], it=v[1]) for s, v in zip(L, V)]; P.write(sys.argv[1]); takes.jumps(L, V)
elif __name__ == '__main__':
    import more; P = old(); more.fill(without(P, more.names())); P.write(sys.argv[1] if len(sys.argv) > 1 else pack.OUT)
