"""stores normals, second uvs and bone weights at the precision they need (KHR_mesh_quantization). in place; safe to run twice"""
import json, struct, sys
import numpy as np
DT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
for path in sys.argv[1:]:
    b = open(path, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l]); raw = b[20 + l + 8:]; A, V = j['accessors'], j['bufferViews']; how = {}
    for m in j['meshes']:
        for p in m['primitives']:
            for k, a in p['attributes'].items():
                if A[a]['componentType'] == 5126 and k in ('NORMAL', 'TEXCOORD_1', 'WEIGHTS_0'): how[a] = k
    out, views = bytearray(), []
    for i, a in enumerate(A):
        v = V[a['bufferView']]; n = NC[a['type']]; d = np.dtype(DT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', d.itemsize * n); x = np.ndarray((a['count'], n), d, raw, o, (st, d.itemsize)).copy(); nv = {'buffer': 0}
        k = how.get(i)
        if k == 'NORMAL': y = np.zeros((len(x), 4), np.int16 if any(w in path for w in ('josie', 'tess')) else np.int8); y[:, :3] = np.round(np.clip(x, -1, 1) * np.iinfo(y.dtype).max); a['componentType'] = 5122 if any(w in path for w in ('josie', 'tess')) else 5120; a['normalized'] = True; nv['byteStride'] = y.dtype.itemsize * 4; x = y
        elif k == 'TEXCOORD_1' and x.min() >= 0 and x.max() <= 1: x = np.round(x * 65535).astype(np.uint16); a['componentType'] = 5123; a['normalized'] = True
        elif k == 'WEIGHTS_0': y = np.round(x / np.maximum(x.sum(1, keepdims=True), 1e-9) * 65535).astype(np.int64); y[np.arange(len(y)), y.argmax(1)] += 65535 - y.sum(1); x = y.astype(np.uint16); a['componentType'] = 5123; a['normalized'] = True
        elif 'byteStride' in v: nv['byteStride'] = x.dtype.itemsize * (4 if st > x.dtype.itemsize * n else n); x = np.c_[x, np.zeros((len(x), nv['byteStride'] // x.dtype.itemsize - n), x.dtype)]
        for q in ('target',):
            if q in v: nv[q] = v[q]
        if k: a.pop('min', None); a.pop('max', None)
        a.pop('byteOffset', None); d_ = x.tobytes(); nv.update(byteOffset=len(out), byteLength=len(d_)); a['bufferView'] = len(views); views.append(nv); out += d_; out += b'\0' * (-len(out) % 4)
    assert not j.get('images'); j['bufferViews'] = views; j['buffers'] = [{'byteLength': len(out)}]
    for q in ('extensionsUsed', 'extensionsRequired'): j[q] = sorted(set(j.get(q, [])) | {'KHR_mesh_quantization'})
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out)); print(path, len(b) // 1024, '->', (28 + len(js) + len(out)) // 1024, 'KB')
