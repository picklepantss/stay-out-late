"""clm2.py: the climb over an edge (mesh2motion ledge-climb-up, CC0) at Tess's window. nothing may go through the wall, the sill or the window; hands and shoes lie on the sill; everything else stays as the animator made it"""
import sys, json; from win import *; from t_tess import boxes, WALL, EDGE as EDG, ROOF, LAWN as LW, TB, LEGS, ARMS, SEAT, TOP as RAIL
from cut import own; SP = '/tmp/claude-0/s/117600526542/scratchpad/'
NOFLOOR = [w for w in WALL if w[3] != FL]; PLACE = boxes(NOFLOOR + [(-3, 3, 4.41, 6, -.11, -.03, '-y-z+z')] + EDG, ROOF + LW); A, B, LEDGE = .87, 2.2, 1.97
def raw(edge): q, h, _ = quat('ledge-climb-up', a=A, b=B); return q, at(h, 0, SILL - LEDGE, edge - .07)
def inside(q, h, sets=None):
    """how deep which part is inside something, at every moment"""
    D = acc(q[:, :NB]); P = R.fk(D, h); o = {}
    for b, c, r in (sets or TB + LEGS + ARMS + SEAT): v = np.linalg.norm(PLACE(P[:, IX[b]] + rotv(D[:, IX[b]], np.asarray(c, float)), r), axis=-1); o[b] = np.maximum(o.get(b, 0), v)
    return o
def selfin(q, h):
    D = acc(q[:, :NB]); P = R.fk(D, h); arms, body = own(WHO)[:2]; o = {}
    for b, c, r in arms:
        p = P[:, IX[b]] + rotv(D[:, IX[b]], np.asarray(c, float))
        for b2, c2, r2 in body: d = r + r2 - np.linalg.norm(p - P[:, IX[b2]] - rotv(D[:, IX[b2]], np.asarray(c2, float)), axis=-1); k = b + '-' + b2; o[k] = np.maximum(o.get(k, -9), d)
    return o
def bent(q, q0): d = np.degrees(2 * np.arccos(np.clip(np.abs((q[:, :NB] * q0[:, :NB]).sum(-1)), 0, 1))); return {BODY[i]: (round(float(d[:, i].max())), round(float(d[:, i].mean()))) for i in range(NB) if d[:, i].max() > 3}
def tell(name, q, h):
    o = inside(q, h); t = A + np.arange(len(q)) / HZ; print(name); print('   in something (cm):', {b: (round(float(v.max() * 100), 1), round(float(t[v.argmax()]), 2)) for b, v in o.items() if v.max() > .008}); s = selfin(q, h); print('   in herself (cm):', {b: (round(float(v.max() * 100), 1), round(float(t[v.argmax()]), 2)) for b, v in s.items() if v.max() > .008})
if __name__ == '__main__':
    print('sizes', {n: np.round(R.W[n + 'L'], 2).tolist() for n in ('thigh', 'shin', 'foot', 'toe', 'hand')}); print('own sets', [len(x) for x in own(WHO)[:2]])
    for e in (-.27, -.33, -.40): tell(f'edge {e}', *raw(e))
