"""python3 art/cut.py game/assets/yard.glb near x0 x1 y0 y1 h0 h1 [material ...]: takes everything out of a finished model that lies inside a box (east, north, up), and the points that nobody needs any more.
For things that were built and lit together with a place and are now carried about in the game: her bicycle stood by the gate once."""
import sys, json, struct, numpy as np
f, name, *box = sys.argv[1:9]; mats = sys.argv[9:]; x0, x1, y0, y1, h0, h1 = map(float, box)
b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]
T = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def read(i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or t.itemsize * k
    return np.ndarray((a['count'], s), np.uint8, bin_, o).copy()
new = {}; gone = 0
for m in j['meshes']:
    if m['name'] != name: continue
    for p in list(m['primitives']):
        if mats and j['materials'][p['material']]['name'] not in mats: continue
        ix = read(p['indices']).view(T[j['accessors'][p['indices']]['componentType']]).reshape(-1, 3).astype(np.int64); P = read(p['attributes']['POSITION']).view(np.float32)[:, :3]
        inn = (P[:, 0] > x0) & (P[:, 0] < x1) & (-P[:, 2] > y0) & (-P[:, 2] < y1) & (P[:, 1] > h0) & (P[:, 1] < h1); out = inn[ix].all(1)
        if not out.any(): continue
        gone += int(out.sum()); ix = ix[~out]; full = len(ix) > 0; ix = ix if full else np.zeros((1, 3), np.int64); use = np.unique(ix); to = np.zeros(len(P), np.int64); to[use] = np.arange(len(use)); print(j['materials'][p['material']]['name'], int(out.sum()), 'of', len(out))
        for a in p['attributes'].values(): new[a] = read(a)[use]
        new[p['indices']] = to[ix].reshape(-1, 1).astype(T[j['accessors'][p['indices']]['componentType']]).view(np.uint8)
        q = P[use]; A = j['accessors'][p['attributes']['POSITION']]; A['min'] = [float(v) for v in q.min(0)]; A['max'] = [float(v) for v in q.max(0)]
        if not full: m['primitives'].remove(p)
# and the file put together again, one piece after the other
views = {}; 
for i, a in enumerate(j['accessors']): assert views.setdefault(a['bufferView'], i) == i, 'two things share one piece of the file'
blob = bytearray()
for k, v in enumerate(j['bufferViews']):
    i = views.get(k); d = new[i].tobytes() if i in new else bin_[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    if i in new: j['accessors'][i]['count'] = len(new[i])
    while len(blob) % 4: blob.append(0)
    v['byteOffset'] = len(blob); v['byteLength'] = len(d); blob += d
while len(blob) % 4: blob.append(0)
j['buffers'][0]['byteLength'] = len(blob); s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(blob)) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', len(blob), 0x004E4942) + blob); print(gone, 'triangles out of', f)
