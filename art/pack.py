"""puts the measured light and the meshes together into game/assets/yard.glb"""
import pickle
from kit import *
bpy.ops.wm.open_mainfile(filepath='/tmp/yard.blend'); K = pickle.load(open('/tmp/yard.pkl', 'rb')); O = bpy.data.objects; R = np.load('/tmp/verts.npz')
still_fits('yard', {n: O[n] for n in ('near', 'far', 'street')})
def mul(o, L):
    n = len(o.data.vertices); c = np.empty(n * 4, np.float32); at = o.data.color_attributes['Col']; at.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = np.clip(c[:, :3] * L / SCALE, 0, 1); at.data.foreach_set('color', c.ravel())
for n in ('double', 'cloth', 'swingA', 'swingB', 'gate', 'duck', 'dadhead', 'land'): mul(O[n], R[n])
for n in ('glow', 'flat'): mul(O[n], 1.)
P = R['leaf_dirs']; M = R['leaf_mean']; n = np.array([c[3] for c in K['cards']]); w = np.stack([n[:, 0], -n[:, 0], n[:, 1], -n[:, 1], n[:, 2], -n[:, 2]], 1).clip(0) + .16; w /= w.sum(1, keepdims=True); L = (P * w[..., None]).sum(1) * .65 + M * .35 + [.026, .030, .028]; print('leaf light', L.mean(0)); mul(O['leaves'], np.repeat(L, 4, 0))
names = ['near', 'far', 'street', 'road', 'pave', 'ground', 'leaves', 'double', 'cloth', 'swingA', 'swingB', 'gate', 'duck', 'dadhead', 'land', 'glow', 'flat', 'tv', 'glass', 'water']
export_glb([O[n] for n in names], ASSETS + '/yard.glb')
