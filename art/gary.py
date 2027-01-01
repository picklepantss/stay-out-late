"""Gary. A raccoon, made from the fox of the mesh2motion library (CC0): the same bones and the same movements, a fatter body, another face, and a picture painted here.
python3 gary.py <folder with the unpacked fox: model.glb and its movements> <out folder> [look]"""
import bpy, sys, math, numpy as np
from mathutils import Vector
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt
from PIL import Image
SRC, OUT = sys.argv[1], sys.argv[2]; LOOK = 'look' in sys.argv; N = 1024; A = np.array
MOVES = dict(sneak='sneak', fetch='eat', sit='sit', idle='stand', walk='walk', trot='trot', **{'idle-alert': 'alert', 'scratch-ear': 'scratch'})
hx = lambda s: A([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); ip = lambda x, pts: np.interp(x, [p[0] for p in pts], [p[1] for p in pts]); mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(t) else t)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC + '/model.glb')
for o in list(bpy.data.objects):
    if o.name.startswith('Ico'): bpy.data.objects.remove(o)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); fox = next(o for o in bpy.data.objects if o.type == 'MESH'); me = fox.data; act = lambda o: (bpy.ops.object.select_all(action='DESELECT'), o.select_set(True), setattr(bpy.context.view_layer.objects, 'active', o))
# ---- one skin, without the cuts that its old picture needed
act(fox); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
M = A(fox.matrix_world); V = A([v.co for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]; G = {g.index: g.name for g in fox.vertex_groups}; W = np.zeros((len(V), len(G)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
W /= np.maximum(W.sum(1, keepdims=True), 1e-6); part = lambda *names: W[:, [i for i, n in G.items() if any(n.startswith(k) for k in names)]].sum(1)
head, ear, tail, legs = part('head', 'nose', 'mouth'), part('ear'), part('tail'), part('front_leg_lower', 'front_leg_ankle', 'front_leg_foot', 'front_leg_tip', 'back_leg_lower', 'back_leg_ankle', 'back_leg_foot', 'back_leg_toe', 'back_leg_tip'); x, y, z = V.T.copy(); X, Y, Z = V.T.copy()
# ---- what a raccoon has and a fox does not: a belly, a broad behind, cheeks, a short nose, round ears, a thick tail
body = np.clip(1 - legs - tail - head - ear, 0, 1); zc = ip(y, [(-1.0, 1.28), (-.6, 1.10), (0, 1.02), (.9, 1.05)]); X = x * (1 + body * (ip(y, [(-1.05, .42), (-.8, .50), (-.4, .46), (0, .74), (.45, .90), (.8, .66), (.95, .2)])))
dz = z - zc; Z = zc + dz * (1 + body * np.where(dz > 0, ip(y, [(-.9, -.10), (-.5, -.22), (0, .06), (.4, .18), (.75, .12), (.95, -.05)]), ip(y, [(-.9, .26), (-.5, .46), (0, .74), (.35, .70), (.7, .36), (.95, .05)]))); Z -= body * ip(y, [(-1.0, .05), (-.5, .03), (0, 0)])
side = np.sign(x); cx = np.where(y < 0, .150, .160) * side; fat = legs * ip(z, [(0, .22), (.12, .30), (.35, .62), (.7, .55)]); X += (x - cx) * fat + side * legs * .03; cy = np.where(y < .1, ip(z, [(0, -.45), (.13, -.40), (.5, -.39), (.9, -.53)]), ip(z, [(0, .70), (.11, .756), (.35, .803), (.69, .538)])); Y += (y - cy) * fat * .8
hd = np.clip(head + ear, 0, 1); X += x * hd * ip(y, [(-1.40, -.12), (-1.28, .10), (-1.18, .42), (-1.02, .46), (-.9, .36)]); Y = np.where(hd > .4, np.where(y < -1.18, -1.18 + (y + 1.18) * .80, Y), Y); Z += hd * (z - 1.30) * ip(z, [(1.1, .04), (1.3, 0), (1.5, -.10)])
E_ = (ear > .30) & (z > 1.475); P = np.c_[np.abs(x[E_]), y[E_], z[E_]]; up = np.clip((P[:, 2] - 1.48) / .21, 0, 1); ax_ = np.c_[.150 + .08 * up, -1.015 - .06 * up]; wide = ip(up, [(0, 1.25), (.4, 1.5), (.8, 2.3), (1, 2.9)]); k = (ss(1.47, 1.53, P[:, 2]) * ss(.05, .12, P[:, 0]))[:, None]
Q = np.c_[.212 + .030 * up + (P[:, 0] - ax_[:, 0]) * wide, -1.000 - .03 * up + (P[:, 1] - ax_[:, 1]) * ip(up, [(0, 1.1), (1, 1.6)]), 1.475 + .150 * np.sin(up * 1.45)]; X[E_], Y[E_], Z[E_] = (np.c_[X[E_], Y[E_], Z[E_]] * (1 - k) + np.c_[Q[:, 0] * np.sign(x[E_]), Q[:, 1:]] * k).T
Z += hd * .045 * np.clip(1 - (x / .16) ** 2, 0, 1) * ss(1.42, 1.54, z) * ss(-1.25, -1.1, y); jw = part('mouth'); a_ = -.30 * jw; hy, hz = -1.165, 1.165; Y, Z = np.where(jw > .05, hy + (Y - hy) * np.cos(a_) - (Z - hz) * np.sin(a_), Y), np.where(jw > .05, hz + (Y - hy) * np.sin(a_) + (Z - hz) * np.cos(a_), Z)
T = .83; Y = np.where(tail > .3, T + (y - T) * .80, Y); tc = ip(y, [(.83, 1.09), (1.5, 1.09), (2.1, 1.14)]); tk = tail * ip(y, [(.83, .05), (1.1, .12), (1.5, .10), (1.86, .28), (2.05, 1.1), (2.13, 1.3)]); X += x * tk; Z += (z - tc) * tk
Mi = np.linalg.inv(M)
for v, p in zip(me.vertices, np.c_[X, Y, Z] @ Mi[:3, :3].T + Mi[:3, 3]): v.co = p
sub = fox.modifiers.new('s', 'SUBSURF'); sub.levels = 1; sub.subdivision_type = 'CATMULL_CLARK'; act(fox)
while fox.modifiers[0] != sub: bpy.ops.object.modifier_move_up(modifier=sub.name)
bpy.ops.object.modifier_apply(modifier=sub.name); me = fox.data
for p in me.polygons: p.use_smooth = True
# ---- eyes: two beads
V = A([v.co for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); EY = []
from mathutils.bvhtree import BVHTree
tree = BVHTree.FromPolygons([Vector(p) for p in V], [list(p.vertices) for p in me.polygons])
for s in (-1, 1): h = tree.ray_cast(Vector((s * .136, -3, 1.372)), Vector((0, 1, 0))); EY.append(A(h[0]))
print('eyes', EY)
eyes = []
for s, p in zip((-1, 1), EY):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.037, location=p + [0, .022, 0]); e = bpy.context.object; e.name = 'eye' + 'rl'[s > 0]; eyes.append(e)
# ---- where every dot of the picture lies on him
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='UVMap'); act(fox); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.006, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); me.calc_loop_triangles(); uv = A([l.uv for l in me.uv_layers[0].data]); nrm = A([v.normal for v in me.vertices])
PX = np.zeros((N, N, 3)); HIT = np.zeros((N, N), bool); WT = np.zeros((N, N, 3)); NS = np.zeros((N, N))
Gi = {g.name: g.index for g in fox.vertex_groups}; WW = np.zeros((len(V), 3)); WJ = np.zeros(len(V))
for v in me.vertices:
    WJ[v.index] = sum(g.weight for g in v.groups if fox.vertex_groups[g.group].name.startswith('mouth'))
    for g in v.groups: n = fox.vertex_groups[g.group].name; WW[v.index, 0 if n.startswith(('head', 'nose', 'mouth')) else 1 if n.startswith('ear') else 2 if n.startswith('tail') else 0] += g.weight if n.startswith(('head', 'nose', 'mouth', 'ear', 'tail')) else 0
for t in me.loop_triangles:
    q = uv[list(t.loops)] * [N, N]; vi = list(t.vertices); a, b, c = q; lo = np.maximum(np.floor(q.min(0)).astype(int), 0); hi = np.minimum(np.ceil(q.max(0)).astype(int) + 1, N); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(d) < 1e-9 or (hi <= lo).any(): continue
    cn = V[vi].mean(0); jaw_ = np.mean([WJ[i] for i in vi]); nz_ = t.normal[2]; ins = cn[1] < -1.17 and abs(cn[0]) < .125 and ((jaw_ > .5 and nz_ > .35) or (jaw_ < .5 and nz_ < -.45 and cn[2] < 1.19)); gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); w1 = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / d; w2 = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2; m = (w0 > -.02) & (w1 > -.02) & (w2 > -.02); B = np.stack([w0, w1, w2], -1)[m]; PX[lo[1]:hi[1], lo[0]:hi[0]][m] = B @ V[vi]; WT[lo[1]:hi[1], lo[0]:hi[0]][m] = B @ WW[vi]; HIT[lo[1]:hi[1], lo[0]:hi[0]] |= m; NS[lo[1]:hi[1], lo[0]:hi[0]][m] = ins
j = edt(~HIT, return_distances=False, return_indices=True); PX = PX[tuple(j)]; WT = WT[tuple(j)]; INS = gf(NS[tuple(j)], 1.); x, y, z = np.moveaxis(PX, -1, 0); hd, er, tl = np.moveaxis(WT, -1, 0)
# ---- fur. every hair runs from the nose to the tail, a little downwards
rg = np.random.default_rng(4); B3 = gf(rg.normal(size=(64, 64, 64)).astype(np.float32), .8, mode='wrap'); B3 /= B3.std(); nz = lambda sx, sy, sz, o=0: mc(B3, [(x * sx + o) % 64, (y * sy + o * 1.7) % 64, (z * sz + o * 2.3) % 64], order=1, mode='wrap')
hair = .6 * nz(95, 14, 95) + .5 * nz(190, 22, 190, 9) + .35 * nz(48, 9, 48, 5); patch = nz(7, 5, 7, 3); ax = np.abs(x)
dark, mid, light, black, white = hx('#342d27'), hx('#6a5f52'), hx('#a59680'), hx('#171412'), hx('#e2dacb')
f = np.clip(.44 + .25 * hair + .08 * patch + .20 * ss(.10, .42, ax) - .26 * ss(1.10, 1.42, z) * (1 - ss(.0, .25, ax)) + .22 * (1 - ss(.45, .95, z)), 0, 1); C = np.where((f < .5)[..., None], mix(dark, mid, f * 2), mix(mid, light, f * 2 - 1))
lg = (1 - ss(.16, .46, z + .05 * nz(20, 20, 20, 2))) * (1 - tl); C = mix(C, black * 1.25 + .035 * np.clip(hair, -1, 2)[..., None], lg)
# the tail: five black rings and a black end
u = (y - .86) / (1.87 - .86) + .018 * nz(30, 6, 30, 7) + .010 * hair; ring = ss(-.25, .25, np.sin(2 * np.pi * (u * 5.15 - .05)) + .05); ring = np.maximum(ring, ss(.90, .94, u)) * ss(.07, .13, u); tcol = mix(hx('#8a7c69'), hx('#b8aa92'), np.clip(.5 + .3 * hair, 0, 1)); C = mix(C, mix(tcol, black + .03 * np.clip(hair, -1, 2)[..., None], ring), ss(.35, .65, tl) * ss(.0, .05, u))
# the face: white round the nose and over the eyes, and the mask
H = ss(.45, .75, np.maximum(hd, er)); wob = .012 * nz(60, 60, 60, 11) + .006 * hair; muz = 1 - ss(-1.275, -1.215, y + .55 * np.maximum(0, z - 1.27) + wob); eyex, eyez = .132, 1.372; ex, ez = (ax - eyex), (z - eyez); ca, sa = math.cos(-.62), math.sin(-.62); r1, r2 = ex * ca + ez * sa, -ex * sa + ez * ca
mask = 1 - ss(.82, 1.12, np.hypot((r1 - .055) / .165, (r2 + .004) / .070) + wob * 4); mask *= ss(-.93, -1.00, y); brow = np.exp(-(((z - (1.462 - .55 * np.maximum(0, ax - .10) + .05 * np.minimum(1, ax / .1))) + wob) / .030) ** 2) * ss(.028, .06, ax) * (1 - ss(.27, .33, ax)) * ss(-.93, -1.02, y); cheek = np.exp(-(((z - (1.255 - .25 * (ax - .15))) + wob) / .05) ** 2) * ss(.06, .12, ax) * ss(-.95, -1.03, y)
stripe = (1 - ss(.018, .040, ax + wob)) * ss(1.315, 1.345, z) * ss(-1.0, -1.08, y); F = C * .95 + .02; F = mix(F, white * (.93 + .05 * np.clip(hair, -2, 2)[..., None]), np.clip(np.maximum(muz, np.maximum(brow * .95, cheek * .75)), 0, 1)); F = mix(F, black + .03 * np.clip(hair, -1, 2)[..., None], np.clip(np.maximum(mask, stripe * .8), 0, 1)); tip = 1 - ss(.026, .040, np.sqrt(x ** 2 + ((y + 1.405) * .8) ** 2 + ((z - 1.222) * 1.25) ** 2)); F = mix(F, hx('#0c0a0a'), tip); F = mix(F, hx('#241412'), ss(.25, .55, INS)); C = mix(C, F, H)
e1 = ss(1.485, 1.52, z + wob) * ss(.12, .16, ax) * ss(-1.2, -1.15, y); rim = ss(1.575, 1.60, z + wob); C = mix(C, mix(hx('#4a4238'), white * .9, rim), e1)
C = np.clip(C, 0, 1); im = Image.fromarray((C[::-1] * 255 + .5).astype(np.uint8)); im.save(OUT + '/gary.png')
mat = bpy.data.materials.new('gary'); mat.use_nodes = True; nt = mat.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(OUT + '/gary.png'); pb = nt.nodes['Principled BSDF']; nt.links.new(tx.outputs[0], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = .95; me.materials.clear(); me.materials.append(mat); fox.name = 'gary'
em = bpy.data.materials.new('eye'); em.use_nodes = True; em.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.006, .005, .005, 1); em.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .12
for e in eyes:
    e.data.materials.append(em); g = e.vertex_groups.new(name='head'); g.add(list(range(len(e.data.vertices))), 1., 'REPLACE'); e.parent = arm; md = e.modifiers.new('a', 'ARMATURE'); md.object = arm
    for p in e.data.polygons: p.use_smooth = True
print('corners', len(me.vertices), 'triangles', len(me.loop_triangles))
acts = {}
for src, name in MOVES.items():
    have = set(bpy.data.actions); objs = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{SRC}/{src}.glb'); a = next(a for a in bpy.data.actions if a not in have); a.name = name; acts[name] = a; a.use_fake_user = True
    for o in set(bpy.data.objects) - objs: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/gary.blend')
if LOOK:
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 14; s.cycles.use_denoising = False; s.render.resolution_x = 560; s.render.resolution_y = 420; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .65, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.6; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, .3, .5); s.collection.objects.link(lo); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co
    arm.scale = (1, 1, .84); arm.animation_data_create(); shots = [('sneak', 8, (5, -2.0, 1.4), (0, .25, .62), 40), ('sit', 0, (2.2, -4.6, 1.5), (0, -.2, .75), 34), ('eat', 5, (4.5, -3.6, 1.6), (0, 0, .55), 36), ('stand', 0, (.35, -4.2, 1.35), (0, -1.1, 1.08), 15)]
    for i, (a, fr, p, t, fv) in enumerate(shots):
        arm.animation_data.action = acts[a]; arm.animation_data.action_slot = acts[a].slots[0]; s.frame_set(fr); co.location = p; co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(fv); s.render.filepath = f'{OUT}/look_{i}.png'; bpy.ops.render.render(write_still=True)
    W_ = Image.new('RGB', (1120, 840)); [W_.paste(Image.open(f'{OUT}/look_{i}.png').convert('RGB'), (i % 2 * 560, i // 2 * 420)) for i in range(4)]; W_.save(OUT + '/look.png')
