"""bake.py <what> [draft]: measures the light on one thing in the saved yard, in a process of its own"""
import sys, pickle, time
from kit import *
what = sys.argv[1]; D = 'draft' in sys.argv; T0 = time.time(); bpy.ops.wm.open_mainfile(filepath='/tmp/yard.blend'); K = pickle.load(open('/tmp/yard.pkl', 'rb')); O = bpy.data.objects; S = bpy.context.scene; S.render.threads_mode = 'AUTO'
A = np.array
if what in ('near', 'far', 'street'): bake_map(O[what], 1024 if D else 2048, (24 if D else 96) if what != 'far' else (16 if D else 40), f'{ASSETS}/{what}_light.webp')
elif what == 'ground': O['road'].hide_render = O['pave'].hide_render = True; L = bake_map(O['ground'], 1024 if D else 2048, 24 if D else 96, f'{ASSETS}/ground_light.webp')
elif what == 'verts':
    R = {}
    ps = A([c[0] for c in K['cards']]); e = .06; oc = A([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * e; fc = A([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); V = (ps[:, None] + oc[None]).reshape(-1, 3); F = (fc[None] + np.arange(len(ps))[:, None, None] * 6).reshape(-1, 3)
    px = mesh_obj('proxy', V, F, np.ones((len(V), 3)), mat=vcol_material('pm')); px.visible_shadow = False; px.visible_diffuse = False
    P = bake_vertex(px, 'DIFFUSE', 24 if D else 64, pass_filter={'DIRECT', 'INDIRECT'}).reshape(-1, 6, 3); R['leaf_mean'] = P.mean(1); R['leaf_dirs'] = P; bpy.data.objects.remove(px); print('leaves', P.mean((0, 1)), flush=True)
    for n in ('double', 'cloth', 'swingA', 'swingB', 'gate', 'duck', 'dadhead', 'land'): R[n] = bake_vertex(O[n], 'DIFFUSE', 24 if D else 80, pass_filter={'DIRECT', 'INDIRECT'}); print(n, R[n].mean(0).round(3), flush=True)
    np.savez('/tmp/verts.npz', **R)
print('BAKED', what, round(time.time() - T0), 's')
