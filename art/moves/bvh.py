"""bvh.py: reads a recording of the CMU Graphics Lab (mocap.cs.cmu.edu, free to use) in its .bvh form: rotations (world) and places of all joints, 120/s, metres. what is not in CMU yet is fetched"""
import numpy as np, os, sys, urllib.request
B = os.environ.get('CMU', '/tmp/mocap/bvh/'); N = os.environ.get('MADE', '/tmp/made_moves/'); URL = 'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/%03d/%s.bvh'
def fetch(f):
    if not os.path.exists(B + f + '.bvh'): os.makedirs(B, exist_ok=True); urllib.request.urlretrieve(URL % (int(f.split('_')[0]), f), B + f + '.bvh')
def rx(a, ax):
    c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
    m = {'X': [[i, o, o], [o, c, -s], [o, s, c]], 'Y': [[c, o, s], [o, i, o], [-s, o, c]], 'Z': [[c, -s, o], [s, c, o], [o, o, i]]}[ax]; return np.moveaxis(np.array(m), (0, 1), (-2, -1))
def load(f):
    if os.path.exists(N + f + '.npz'): z = np.load(N + f + '.npz'); return z['names'].tolist(), z['par'], z['G'].astype(float), z['P'].astype(float)
    fetch(f); tx = open(B + f + '.bvh').read(); k = tx.index('Frame Time'); L = tx[:k].split('\n'); body = tx[tx.index('\n', k) + 1:]; names, par, off, ch, st, cur = [], [], [], [], [], None
    for l in L:
        w = l.split()
        if not w: continue
        if w[0] in ('ROOT', 'JOINT'): names.append(w[1]); par.append(st[-1] if st else -1); cur = len(names) - 1
        elif w[0] == 'End': cur = None
        elif w[0] == '{': st.append(cur if cur is not None else st[-1])
        elif w[0] == '}': st.pop()
        elif w[0] == 'OFFSET' and cur is not None and len(off) < len(names): off.append([float(x) for x in w[1:4]])
        elif w[0] == 'CHANNELS': ch.append(w[2:])
    nc = sum(map(len, ch)); D = np.fromstring(body, sep=' ').reshape(-1, nc); T = len(D); c = 0; G = np.zeros((T, len(names), 3, 3)); P = np.zeros((T, len(names), 3))
    for j, n in enumerate(names):
        R = np.broadcast_to(np.eye(3), (T, 3, 3)); p = np.zeros((T, 3)) + off[j]
        for h in ch[j]:
            v = D[:, c]; c += 1
            if h.endswith('rotation'): R = R @ rx(np.radians(v), h[0])
            else: i = 'XYZ'.index(h[0]); p[:, i] = v + (0 if j == 0 else off[j][i])
        q = par[j]
        if q >= 0: P[:, j] = P[:, q] + (G[:, q] @ p[..., None])[..., 0]; G[:, j] = G[:, q] @ R
        else: P[:, j] = p; G[:, j] = R
    P *= .0254 / .45 * 1.0; np.savez(N + f + '.npz', names=np.array(names), par=np.array(par), G=G.astype(np.float32), P=P.astype(np.float32)); return names, np.array(par), G, P
if __name__ == '__main__':
    for f in sys.argv[1:]:
        try: n, p, G, P = load(f); print(f, len(P) / 120, 's', P[1:, 0, 1].min().round(2), P[1:, 0, 1].max().round(2), flush=True)
        except Exception as e: print('FAILED', f, repr(e)[:100], flush=True)
