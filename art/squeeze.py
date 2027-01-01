"""python3 squeeze.py in.glb out.glb: the same model in about half the space (normals, weights and pictures' places need no 32 bits)"""
import sys, json, struct, numpy as np
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bo = 28 + n; T = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4', 5120: 'i1', 5122: '<i2'}; C = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def acc(a): v = j['bufferViews'][a['bufferView']]; c = C[a['type']]; return np.frombuffer(b, T[a['componentType']], a['count'] * c, bo + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
D = [acc(a).copy() for a in j['accessors']]; seen = {}
def put(i, d, ct, norm): j['accessors'][i]['componentType'] = ct; D[i] = d; [j['accessors'][i].pop(k, None) for k in ('min', 'max')]; norm and j['accessors'][i].__setitem__('normalized', True)
for m in j['meshes']:
    for p in m['primitives']:
        for k, i in p['attributes'].items():
            if i in seen: continue
            seen[i] = k; d = D[i]
            if k == 'NORMAL': q = np.clip(np.round(d * 127), -127, 127).astype(np.int8); put(i, np.c_[q, np.zeros(len(q), np.int8)], 5120, True)
            elif k.startswith('TEXCOORD') and d.min() >= 0 and d.max() <= 1: put(i, np.round(d * 65535).astype('<u2'), 5123, True)
            elif k.startswith('WEIGHTS') and j['accessors'][i]['componentType'] == 5126: w = d / np.maximum(d.sum(1, keepdims=True), 1e-9); q = np.floor(w * 255).astype(int); q[np.arange(len(q)), w.argmax(1)] += 255 - q.sum(1); put(i, q.astype(np.uint8), 5121, True)
for a in j.get('animations', []):
    for c in a['channels']:
        i = a['samplers'][c['sampler']]['output']
        if c['target']['path'] == 'rotation' and i not in seen: seen[i] = 1; put(i, np.round(D[i] * 32767).astype('<i2'), 5122, True)
views, out = [], b''
for a, d in zip(j['accessors'], D):
    r = d.tobytes(); v = {'buffer': 0, 'byteOffset': len(out), 'byteLength': len(r)}; old = j['bufferViews'][a['bufferView']]
    if 'target' in old: v['target'] = old['target']
    if a['type'] == 'VEC3' and a['componentType'] == 5120: v['byteStride'] = 4
    a['bufferView'] = len(views); a.pop('byteOffset', None); views.append(v); out += r + b'\0' * (-len(r) % 4)
j['bufferViews'] = views; j['buffers'] = [{'byteLength': len(out)}]; j['extensionsUsed'] = j['extensionsRequired'] = ['KHR_mesh_quantization']; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(out)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(out), 0x004E4942) + out); print(len(b) // 1024, '->', (28 + len(t) + len(out)) // 1024, 'KB')
