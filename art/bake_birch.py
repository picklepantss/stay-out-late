"""bake_birch.py <near|row|far|ground|verts>, or pack: the light on Tess's street"""
import sys, pickle, time
from kit import *
what = sys.argv[1]; T0 = time.time(); bpy.ops.wm.open_mainfile(filepath='/tmp/birch.blend'); K = pickle.load(open('/tmp/birch.pkl', 'rb')); O = bpy.data.objects; S = bpy.context.scene; A = np.array; VS = ('sash', 'land')
if what in ('near', 'far', 'row'): bake_map(O[what], 2048, dict(near=64, row=36, far=16)[what], f'{ASSETS}/birch_{what}.webp'); baked('birch', what, O[what])
elif what == 'ground': O['road'].hide_render = O['pave'].hide_render = True; bake_map(O['ground'], 2048, 32, f'{ASSETS}/birch_ground.webp')
elif what == 'verts':
    R = {}; ps = A([c[0] for c in K['cards']]); e = .06; oc = A([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * e; fc = A([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); V = (ps[:, None] + oc[None]).reshape(-1, 3); F = (fc[None] + np.arange(len(ps))[:, None, None] * 6).reshape(-1, 3); px = mesh_obj('proxy', V, F, np.ones((len(V), 3)), mat=vcol_material('pm')); px.visible_shadow = False; px.visible_diffuse = False
    R['leaf'] = bake_vertex(px, 'DIFFUSE', 48, pass_filter={'DIRECT', 'INDIRECT'}).reshape(-1, 6, 3); bpy.data.objects.remove(px)
    for n in VS: R[n] = bake_vertex(O[n], 'DIFFUSE', 48, pass_filter={'DIRECT', 'INDIRECT'})
    np.savez('/tmp/birch_verts.npz', **R)
elif what == 'pack':
    still_fits('birch', {n: O[n] for n in ('near', 'row', 'far')}); R = np.load('/tmp/birch_verts.npz')
    def mul(o, L): n = len(o.data.vertices); c = np.empty(n * 4, np.float32); at = o.data.color_attributes['Col']; at.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = np.clip(c[:, :3] * L / SCALE, 0, 1); at.data.foreach_set('color', c.ravel())
    for n in VS: mul(O[n], R[n])
    for n in ('glow', 'flat', 'momlamp'): mul(O[n], 1.)
    P = R['leaf']; n = A([c[3] for c in K['cards']]); w = np.stack([n[:, 0], -n[:, 0], n[:, 1], -n[:, 1], n[:, 2], -n[:, 2]], 1).clip(0) + .16; w /= w.sum(1, keepdims=True); L = (P * w[..., None]).sum(1) * .65 + P.mean(1) * .35 + [.030, .035, .032]; print('leaf light', L.mean(0)); mul(O['leaves'], np.repeat(L, 4, 0))
    export_glb([O[n] for n in ('near', 'row', 'far', 'road', 'pave', 'ground', 'leaves', 'sash', 'land', 'glow', 'momlamp', 'flat', 'glass')], ASSETS + '/birch.glb')
print('BAKED', what, round(time.time() - T0), 's')
