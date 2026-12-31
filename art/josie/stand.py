"""stand.py: the pose everything in the game is measured from: arms hanging, legs straight, feet forward. the mesh keeps the pose it was modelled in; only the bones of the file move"""
import json, struct, numpy as np
from tailor import rot, FING
C = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]])      # blender's axes to three's
un = lambda v: v / np.linalg.norm(v)
def basis(x, z): x = un(np.array(x, float)); z = np.array(z, float); z = un(z - x * (x @ z)); return np.stack([x, np.cross(z, x), z], 1)
def frame(u, a): u = un(u); a = un(a - u * (a @ u)); return np.stack([u, a, np.cross(u, a)], 1)
def rest(J, R):
    """J: joints, R: how the bones lie, as modelled -> how much each has to turn to stand at ease"""
    M = {}
    for S, k in (('L', 1), ('R', -1)):
        M['clav' + S] = rot(J['uarm' + S] - J['clav' + S], np.array([k * .925, .10, -.36])); M['uarm' + S] = basis([k * .187, .029, -.982], [1, 0, 0]) @ R['uarm' + S].T; M['farm' + S] = basis([k * .099, -.06, -.993], [1, 0, 0]) @ R['farm' + S].T
        M['hand' + S] = frame(np.array([k * .041, -.093, -.995]), np.array([k * .185, -.972, -.145])) @ frame(J['middle1' + S] - J['hand' + S], J['index1' + S] - J['pinky1' + S]).T; M |= {f'{f}{i}{S}': M['hand' + S] for f in FING for i in (1, 2, 3)}
        M['thigh' + S] = rot(J['shin' + S] - J['thigh' + S], np.array([k * .012, 0, -1])); d = M['thigh' + S] @ (J['foot' + S] - J['shin' + S]); M['shin' + S] = rot(d, np.array([k * .008, .035, -1])) @ M['thigh' + S]; f = J['toe' + S] - J['foot' + S]; a = np.arctan2(f[0], -f[1]); c, s = np.cos(-a), np.sin(-a); M['foot' + S] = M['toe' + S] = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); M['sho' + S], M['ftw' + S] = M['uarm' + S], M['farm' + S]
    return M
def quat(m):
    t = np.trace(m)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else: i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2; q = [0, 0, 0, (m[k, j] - m[j, k]) / s]; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)
def stand(path, J, SK, par, JO, RO, who):
    M = {n: np.eye(3) for n in JO}; M.update(rest(J, SK.R)); P = {'root': np.zeros(3)}
    def pos(n):
        if n not in P: p = par[n]; P[n] = pos(p) + M[p] @ (JO[n] - JO[p])
        return P[n]
    [pos(n) for n in JO]; up = np.mean([JO['foot' + S][2] - P['foot' + S][2] for S in 'LR']); [P.__setitem__(n, P[n] + [0, 0, up]) for n in P if n != 'root']
    G = {n: C @ M[n] @ RO[n] for n in JO}; b = open(path, 'rb').read(); n0 = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n0]); bin_ = b[20 + n0:]; k = 0
    for x in g['nodes']:
        n = x.get('name')
        if n in JO: p = par.get(n); Gp = G[p] if p else np.eye(3); t = Gp.T @ (C @ (P[n] - (P[p] if p else 0))); x['rotation'] = quat(Gp.T @ G[n]).tolist(); x['translation'] = t.tolist(); x.pop('scale', None); k += 1
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(j) + len(bin_)) + struct.pack('<I4s', len(j), b'JSON') + j + bin_); print('stands:', k, 'bones, lifted', round(up * 1000, 1), 'mm; hips', P['hips'].round(3), 'hands', P['handL'].round(3), 'head', P['head'].round(3))
