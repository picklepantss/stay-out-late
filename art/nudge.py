"""python3 art/nudge.py game/assets/yard.glb near plaid x0 x1 y0 y1 h0 h1 dx dy dh: moves the corners of a finished model that lie inside a box (east, north, up), and the pattern on its sides goes along instead of being stretched.
For things that turn out too low or too short once a real person sits on them: the back of the couch. (the light on them stays as it was baked: for a hand's breadth, not for a new room)"""
import sys, json, struct, numpy as np
f, name, mat, *v = sys.argv[1:]; x0, x1, y0, y1, h0, h1, dx, dy, dh = map(float, v); b = bytearray(open(f, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); base = 28 + n; d = np.array([dx, dh, -dy]); ax = int(np.abs(d).argmax()); rest = [k for k in range(3) if k != ax]
T = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def see(i): a = j['accessors'][i]; w = j['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]; return np.ndarray((a['count'], k), t, b, base + w.get('byteOffset', 0) + a.get('byteOffset', 0), (w.get('byteStride') or t.itemsize * k, t.itemsize))
for m in j['meshes']:
    for p in m['primitives'] if m['name'] == name else []:
        if j['materials'][p['material']]['name'] != mat: continue
        A = p['attributes']; P = see(A['POSITION']); N = see(A['NORMAL']).astype(float) if 'NORMAL' in A else None; U = see(A['TEXCOORD_0']); was = P.copy().astype(float); uv = U.copy().astype(float); inn = (was[:, 0] > x0) & (was[:, 0] < x1) & (-was[:, 2] > y0) & (-was[:, 2] < y1) & (was[:, 1] > h0) & (was[:, 1] < h1); I = np.where(inn)[0]; c = 0
        for i in I:
            # the corner at the other end of the same side: from there the pattern runs on as it did
            o = np.where(~inn & (np.abs(was[:, rest] - was[i, rest]).max(1) < .004) & (np.abs(was[:, ax] - was[i, ax]) > .05))[0]
            if N is not None: o = o[np.abs(N[o] - N[i]).max(1) < .05 * max(1, np.abs(N).max())]
            if len(o): k = o[0]; q = uv[k] + (uv[i] - uv[k]) * (was[i, ax] + d[ax] - was[k, ax]) / (was[i, ax] - was[k, ax]); U[i] = np.round(q) if U.dtype.kind in 'iu' else q; c += 1
        P[I] = was[I] + d; a = j['accessors'][A['POSITION']]; print(mat, len(I), 'corners moved,', c, 'with their pattern', P.dtype, U.dtype); assert all(P.min(0) >= np.array(a['min']) - 1e-4) and all(P.max(0) <= np.array(a['max']) + 1e-4), 'the box around it all would have to grow'
open(f, 'wb').write(b)
