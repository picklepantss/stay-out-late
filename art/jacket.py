"""A team jacket on a raccoon, and on a hook: the cloth falls by itself.
python3 jacket.py <folder of gary.blend> <troy.glb> walk|hook"""
import bpy, sys, math, json, struct, numpy as np
from mathutils import Vector, Matrix
D, GLB, WHAT = sys.argv[1:4]; S = .30; SZ = .84; A = np.array
b = open(GLB, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bo = 28 + n
def acc(i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = bo + v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.frombuffer(b, t, a['count'] * c, o).reshape(-1, c)
m = next(m for m in j['meshes'] if m['name'] == 'body')['primitives'][0]; P, UV, I = acc(m['attributes']['POSITION']).astype(float), acc(m['attributes']['TEXCOORD_0']).astype(float), acc(m['indices']).reshape(-1, 3).astype(int)
# ---- the jacket alone: no trousers, no hands, and open in front
_, g = np.unique(P.round(5), axis=0, return_inverse=True); g = g.ravel(); G = np.array([P[g == k][0] for k in range(g.max() + 1)]); T = g[I]; par = np.arange(len(G))
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in T: a = f(t[0]); par[f(t[1])] = a; par[f(t[2])] = a
L = A([f(i) for i in range(len(G))]); big = [l for l in np.unique(L) if np.abs(G[L == l][:, 0]).max() > .4]; print('pieces with sleeves', [(l, (L == l).sum()) for l in big]); c = G[T].mean(1); ax = np.abs(G[T][:, :, 0]).max(1); nr = np.cross(G[T][:, 1] - G[T][:, 0], G[T][:, 2] - G[T][:, 0]); nr /= np.maximum(np.linalg.norm(nr, axis=1), 1e-12)[:, None]
from PIL import Image
TEX = np.asarray(Image.open(GLB.replace('troy.glb', 'tex/troy_coat.webp')).convert('RGB')).astype(float) / 255; uvc = UV[I].mean(1); col = TEX[np.clip((uvc[:, 1] * TEX.shape[0]).astype(int), 0, TEX.shape[0] - 1), np.clip((uvc[:, 0] * TEX.shape[1]).astype(int), 0, TEX.shape[1] - 1)]
arm_ = (np.abs(G[T][:, :, 0]) * .66 + (1.62 - G[T][:, :, 1]) * .75) * (np.abs(G[T][:, :, 0]) > .30); shirt = (np.abs(c[:, 0]) < .07) & (c[:, 2] > 0) & (c[:, 1] > 1.34) & (col.min(1) > .5); hand = (ax > .50) & (arm_.max(1) > .78) & (col[:, 1] > .42) & (col[:, 0] - col[:, 1] > .13); keep = np.isin(L[T[:, 0]], big) & (arm_.max(1) < .852) & ~shirt & ~hand
T, IU = T[keep], I[keep]; used = np.unique(T); new = np.full(len(G), -1); new[used] = np.arange(len(used)); G = G[used]; T = new[T]; print('jacket', len(G), 'corners', len(T), 'faces')
bpy.ops.wm.open_mainfile(filepath=D + '/gary.blend'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); gary = bpy.data.objects['gary']; sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start = 1
k = .95; me = bpy.data.meshes.new('jacket'); me.from_pydata([(p[0] * k, -p[2] * k, p[1] * k) for p in G], [], T.tolist()); ul = me.uv_layers.new(name='UVMap')
for q, t in zip(me.polygons, IU):
    for l, i in zip(q.loop_indices, t): ul.data[l].uv = (UV[i, 0], 1 - UV[i, 1])
jk = bpy.data.objects.new('jacket', me); sc.collection.objects.link(jk); bpy.ops.object.select_all(action='DESELECT'); jk.select_set(True); bpy.context.view_layer.objects.active = jk
import bmesh
bm = bmesh.new(); bm.from_mesh(me)
for x0 in (-.014, .006):
    fr = [q for q in bm.faces if q.calc_center_median().y < -.02 and abs(q.calc_center_median().x) < .12]; geo = fr + list({e for q in fr for e in q.edges}) + list({v for q in fr for v in q.verts}); bmesh.ops.bisect_plane(bm, geom=geo, plane_co=(x0, 0, 0), plane_no=(1, 0, 0))
bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.calc_center_median().y < -.02 and -.014 < q.calc_center_median().x < .006], context='FACES'); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .030], cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); print('cloth', len(me.vertices), len(me.polygons))
for q in me.polygons: q.use_smooth = True
mat = bpy.data.materials.new('jacket'); mat.use_nodes = True; nt = mat.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(__import__('os').path.abspath(GLB.replace('troy.glb', 'tex/troy_coat.webp'))); nt.links.new(tx.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(mat)
V = A([v.co for v in me.vertices]); pin = jk.vertex_groups.new(name='pin')
def solid(o, thick, fr):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = thick; o.collision.cloth_friction = fr
def cloth(**kw):
    m = jk.modifiers.new('cloth', 'CLOTH'); q = m.settings; q.quality = 10; q.mass = .25; q.tension_stiffness = q.compression_stiffness = 25; q.shear_stiffness = 8; q.bending_stiffness = 1.2; q.tension_damping = q.compression_damping = 8; q.bending_damping = .8; q.air_damping = 1.2; q.vertex_group_mass = 'pin'; q.pin_stiffness = 1.; cs = m.collision_settings; cs.distance_min = .006; cs.collision_quality = 4; cs.use_self_collision = True; cs.self_distance_min = .004; [setattr(q, a, v) for a, v in kw.items()]; return m
def look(name, p, t, fv, w=720, h=440, smp=16):
    if not sc.camera:
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .65, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.6; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, .3, .5); sc.collection.objects.link(lo); ca = bpy.data.cameras.new('c'); ca.clip_start = .01; co = bpy.data.objects.new('c', ca); sc.collection.objects.link(co); sc.camera = co
    co = sc.camera; co.location = p; co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); co.data.angle = math.radians(fv); sc.cycles.samples = smp; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.filepath = f'{D}/{name}.png'; bpy.ops.render.render(write_still=True)
shape = lambda o: (lambda e: A([e.matrix_world @ v.co for v in e.data.vertices]))(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.ops.mesh.primitive_plane_add(size=12); floor = bpy.context.object; floor.name = 'floor'; solid(floor, .004, 5.)
if WHAT == 'walk':
    POSE = 12; LEAD = 30; PULL = 44; LAST = 12; arm.scale = (S, S, S * SZ); arm.animation_data_create(); ac = bpy.data.actions['sneak']; arm.animation_data.action = ac; arm.animation_data.action_slot = ac.slots[0]; sc.frame_set(POSE); bpy.context.view_layer.update(); pose = {q.name: q.matrix_basis.copy() for q in arm.pose.bones}; arm.animation_data_clear()
    for q in arm.pose.bones: q.matrix_basis = pose[q.name]
    sc.frame_set(1); arm.location = (0, 0, 0); arm.keyframe_insert('location', frame=LEAD); arm.location = (0, -.34, 0); arm.keyframe_insert('location', frame=LEAD + PULL); SPEED = .3
    tr2 = None; sc.frame_set(1); B = shape(gary); from mathutils.bvhtree import BVHTree; tree = BVHTree.FromPolygons([Vector(p) for p in B], [list(q.vertices) for q in gary.data.polygons]); ny = -.205; h = tree.ray_cast(Vector((0, ny, 2)), Vector((0, 0, -1))); print('neck', h[0], 'back', tree.ray_cast(Vector((0, .05, 2)), Vector((0, 0, -1)))[0], 'rump', tree.ray_cast(Vector((0, .2, 2)), Vector((0, 0, -1)))[0], 'nose', B[:, 1].min(), 'tail', B[:, 1].max())
    back = np.abs(V[:, 0]) < .03; cb = V[back & (V[:, 1] > 0)]; top = cb[cb[:, 2].argmax()]; slope = math.radians(-6); hc = (1.53 * k); rot = lambda p: np.c_[p[:, 0], -(p[:, 2] - hc), p[:, 1]]; P0 = rot(V); cz = P0[(np.abs(P0[:, 0]) < .03) & (np.abs(P0[:, 1]) < .03)][:, 2].max(); P0 = P0 + [0, h[0].y, h[0].z + .016 - cz]; 
    # unzipped: what was his chest hangs down on both sides of him
    bd = np.abs(V[:, 0]) < .235; wy = V[:, 1]; cy = -.5 * (V[bd & (np.abs(V[:, 0]) < .04)][:, 1].min() + V[bd & (np.abs(V[:, 0]) < .04)][:, 1].max()); cyl = lambda q: q; sd = np.sign(V[:, 0]); mid = -.005; half = .178
    fr = bd & (V[:, 1] < mid) & (V[:, 2] < 1.47); s_ = (half - np.minimum(np.abs(V[:, 0]), half)) + np.clip(mid - V[:, 1], 0, .09) * .9; zs = P0[bd & (np.abs(V[:, 1] - mid) < .03)][:, 2].mean(); P0[fr, 0] = sd[fr] * (half + .012 + .22 * s_[fr]); P0[fr, 2] = zs - .96 * s_[fr]; P0[:, 2] = np.maximum(P0[:, 2], .012)
    top_ = np.abs(P0[:, 0]) < .125; w_ = np.where(P0[:, 1] < h[0].y + .012, 1., np.where(top_ & bd & ~fr, np.interp(P0[:, 1], [h[0].y + .012, h[0].y + .10, .20, .34], [.97, .93, .80, .35]), 0)); w_[fr] = 0; print('pinned', (w_ > .95).sum(), 'held', (w_ > 0).sum())
    for v, p in zip(me.vertices, P0): v.co = p
    for i in np.nonzero(w_ > 0)[0]: pin.add([int(i)], float(w_[i]), 'REPLACE')
    # every thread of it knows which part of him it lies on
    ns = [g_.name for g_ in gary.vertex_groups]; W0 = np.zeros((len(B), len(ns)))
    for v in gary.data.vertices:
        for g_ in v.groups: W0[v.index, g_.group] = g_.weight
    spine = [i for i, n_ in enumerate(ns) if n_.startswith(('spine', 'hips'))]; sp = W0[:, spine].sum(1) > .5; from scipy.spatial import cKDTree; near = cKDTree(B[sp]).query(P0)[1]; Wj = W0[sp][near][:, spine]; Wj /= Wj.sum(1, keepdims=True); gs = [jk.vertex_groups.new(name=ns[i]) for i in spine]
    for i in range(len(P0)):
        for q_, g_ in enumerate(gs):
            if Wj[i, q_] > .01: g_.add([i], float(Wj[i, q_]), 'REPLACE')
    # its place in the world is where he stands at this moment: the shape before the bones
    MW = {ns[i]: A(arm.matrix_world @ arm.pose.bones[ns[i]].matrix @ arm.data.bones[ns[i]].matrix_local.inverted()) for i in spine}; BL = np.einsum('ij,jkl->ikl', Wj, A([MW[ns[i]] for i in spine])); R0 = np.einsum('ijk,ik->ij', np.linalg.inv(BL), np.c_[P0, np.ones(len(P0))])[:, :3]
    for v, p in zip(me.vertices, R0): v.co = p
    jk.parent = arm; jk.matrix_parent_inverse = Matrix(); am = jk.modifiers.new('a', 'ARMATURE'); am.object = arm
    solid(gary, .006, .6); m = cloth(air_damping=2.5, bending_stiffness=2.); end = LEAD + PULL + LAST; sc.frame_end = end; m.point_cache.frame_start = 1; m.point_cache.frame_end = end; import time; t0 = time.time(); shots = [1, LEAD, end]
    for f_ in range(1, end + 1):
        sc.frame_set(f_)
        if f_ in shots:
            o_ = arm.matrix_world.translation.y; W = shape(jk) - [0, o_, 0]; print(f_, round(time.time() - t0, 1), 's', W.min(0).round(2), W.max(0).round(2), flush=True)
            for q_, (p_, t_, fv) in enumerate([((1.5, -.9, .75), (0, .05, .14), 36), ((-.5, 1.5, .95), (0, .1, .14), 36)]): look(f'j{shots.index(f_)}{q_}', (p_[0], p_[1] + o_, p_[2]), (t_[0], t_[1] + o_, t_[2]), fv, 560, 360, 8)
    R = np.einsum('ijk,ik->ij', np.linalg.inv(BL), np.c_[W, np.ones(len(W))])[:, :3]
    np.savez(D + '/worn.npz', R=R, W=Wj, names=[ns[i] for i in spine], P=W, F=A([list(q.vertices) + [-1] * (4 - len(q.vertices)) for q in me.polygons]), UV=A([list(me.uv_layers[0].data[l].uv) for q in me.polygons for l in q.loop_indices]), B=B, pose=POSE)
    Wd = Image.new('RGB', (1120, 360 * 3)); [Wd.paste(Image.open(f'{D}/j{a}{b_}.png').convert('RGB'), (b_ * 560, a * 360)) for a in range(3) for b_ in range(2)]; Wd.save(D + '/jw.png')
if WHAT == 'hook':
    # by the loop in its collar, with the back to everybody who walks by
    k2 = .985 / k; P0 = V * k2; bk = np.nonzero((np.abs(P0[:, 0]) < .030) & (P0[:, 1] > .0))[0]; i0 = bk[P0[bk][:, 2].argmax()]; P0 = P0 - P0[i0]
    for v, p in zip(me.vertices, P0): v.co = p
    hold = np.nonzero((np.abs(P0[:, 0]) < .034) & (P0[:, 2] > -.05) & (P0[:, 1] > -.05))[0]; print('held', len(hold)); [pin.add([int(i)], 1., 'REPLACE') for i in hold]; bw = np.interp(-P0[:, 2], [0, .08, .30, .46, .60], [.97, .95, .88, .55, .15]) * (np.abs(P0[:, 0]) < .135) * (P0[:, 1] > -.10) * (P0[:, 2] < -.03); [pin.add([int(i)], float(bw[i]), 'REPLACE') for i in np.nonzero(bw > 0)[0] if i not in set(hold.tolist())]; bpy.data.objects.remove(arm); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('gary', 'eye'))]; floor.location = (0, 0, -3)
    bpy.ops.mesh.primitive_plane_add(size=3, rotation=(-math.pi / 2, 0, 0)); wall = bpy.context.object; wall.location = (0, -.30, 0); wall.keyframe_insert('location', frame=4); wall.location = (0, -.045, 0); wall.keyframe_insert('location', frame=34); solid(wall, .004, 3.); end = 62; m = cloth(air_damping=3., bending_stiffness=1.6); m.collision_settings.distance_min = .005; sc.frame_end = end; m.point_cache.frame_start = 1; m.point_cache.frame_end = end
    for f_ in range(1, end + 1): sc.frame_set(f_)
    W = shape(jk); print('hangs', W.min(0).round(3), W.max(0).round(3)); wl = bpy.data.materials.new('w'); wl.use_nodes = True; wl.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .08, .05, 1); wall.data.materials.append(wl)
    look('h0', (.25, 2.6, -.25), (0, 0, -.38), 26, 420, 560, 12); look('h1', (1.9, 1.3, .1), (0, 0, -.38), 28, 420, 560, 12); Wd = Image.new('RGB', (840, 560)); [Wd.paste(Image.open(f'{D}/h{a}.png').convert('RGB'), (a * 420, 0)) for a in (0, 1)]; Wd.save(D + '/hook.png')
    np.savez(D + '/hook.npz', P=W)
if WHAT == 'pack':
    # Gary, his eyes, the jacket on him and the jacket on the hook, and how he moves
    OUT = sys.argv[4]; w = np.load(D + '/worn.npz'); h = np.load(D + '/hook.npz')['P']; hung = jk.copy(); hung.data = me.copy(); sc.collection.objects.link(hung); hung.name = 'hung'; jk.name = 'coat'; jk.vertex_groups.clear(); hung.vertex_groups.clear()
    for v, p in zip(me.vertices, w['R']): v.co = p
    for v, p in zip(hung.data.vertices, h): v.co = p
    gs = [jk.vertex_groups.new(name=str(n_)) for n_ in w['names']]
    for i, r in enumerate(w['W']):
        for q_, g_ in enumerate(gs):
            if r[q_] > .01: g_.add([i], float(r[q_]), 'REPLACE')
    jk.parent = arm; jk.matrix_parent_inverse = Matrix(); am = jk.modifiers.new('a', 'ARMATURE'); am.object = arm; me.update(); hung.data.update(); bpy.data.objects.remove(floor); arm.animation_data_create(); KEEP = ('sneak', 'eat', 'sit', 'stand', 'alert', 'trot'); arm.animation_data.action = None
    for a_ in list(bpy.data.actions):
        if a_.name not in KEEP: bpy.data.actions.remove(a_); continue
        t_ = arm.animation_data.nla_tracks.new(); t_.name = a_.name; t_.strips.new(a_.name, 1, a_); t_.mute = True
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for q in o.data.polygons: q.use_smooth = True
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='NONE', export_animation_mode='NLA_TRACKS', export_yup=True, export_skins=True, export_cameras=False, export_lights=False, export_optimize_animation_size=True, export_force_sampling=True); import os; print('packed', os.path.getsize(OUT) // 1024, 'KB')
