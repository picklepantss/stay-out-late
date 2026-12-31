"""quick pictures: python3 look.py out.png [face|body]"""
import sys, bpy, numpy as np, math
sys.path.insert(0, '.'); from body import *
def mesh(n, v, f, uv=None, fuv=None, img=None, alpha=False, col=(1, 1, 1), rough=.6, smooth=True):
    m = bpy.data.meshes.new(n); m.from_pydata(v.tolist(), [], [list(map(int, q)) for q in f]); o = bpy.data.objects.new(n, m); bpy.context.collection.objects.link(o)
    if uv is not None: l = m.uv_layers.new(); l.data.foreach_set('uv', uv[np.asarray(fuv).ravel()].astype(np.float32).ravel())
    m.polygons.foreach_set('use_smooth', [smooth] * len(m.polygons)); mt = bpy.data.materials.new(n); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Base Color'].default_value = (*col, 1); m.materials.append(mt)
    if img:
        t = mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); mt.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
        if alpha: mt.node_tree.links.new(t.outputs[1], b.inputs['Alpha'])
    return o, b
def scene(cams, out, res=(700, 800), spp=24, strength=1.0):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.transparent_max_bounces = 32; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'AgX'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .67, .70, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8 * strength
    for d, e, c in ((( -.5, -.8, 1.0), 2.2, (1, .93, .84)), ((.9, .3, .6), 1.4, (.85, .92, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.angle = .5; l.color = c; o = bpy.data.objects.new('s', l); from_ = __import__('mathutils').Vector(d); o.rotation_euler = from_.to_track_quat('Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
    import mathutils
    for i, (p, t, f) in enumerate(cams): c = bpy.data.cameras.new('c'); c.angle = math.radians(f); o = bpy.data.objects.new('c', c); o.location = p; o.rotation_euler = (mathutils.Vector(p) - mathutils.Vector(t)).to_track_quat('Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); s.camera = o; s.render.filepath = f'{out}{i}.png'; bpy.ops.render.render(write_still=True)
def everyone(B, clothes=True):
    f = np.array(BF[BG['body']]); hide = set()
    if clothes:
        for c, col in (('male_casualsuit05/male_casualsuit05', None), ('shoes01/shoes01', None)):
            v, W, dele, _ = B.wear(D + 'clothes/' + c + '.mhclo'); fv, uv, fu = npz(D + 'clothes/' + c + '.npz'); hide |= set(dele); mesh(c, v, fv, uv, fu, D + 'clothes/' + c + '_diffuse.png', rough=.85)
    ok = [i for i, q in zip(BG['body'], f) if not all(x in hide for x in q)]; mesh('skin', B.v, BF[ok], BT, BFT[ok], D + 'skins/textures/young_lightskinned_female_diffuse2.png', rough=.5)
    v, W, _, _ = B.wear(D + 'eyes/low-poly/low-poly.mhclo'); fv, uv, fu = npz(D + 'eyes/low-poly/low-poly.npz'); mesh('eye', v, fv, uv, fu, D + 'eyes/materials/brownlight_eye.png', True, rough=.05)
    for n in ('eyelashes/eyelashes01/eyelashes01', 'eyebrows/eyebrow001/eyebrow001'): v, W, _, _ = B.wear(D + n + '.mhclo'); fv, uv, fu = npz(D + n + '.npz'); mesh(n, v, fv, uv, fu, D + n + '.png', True)
def hair_(B, coat):
    import hair, os; V, F, U, N, T, D_ = hair.build(B, coat); T_ = '/home/user/stay-out-late/game/assets/tex/'; o, b = mesh('hair', V, F, U, F, '/tmp/j_curls.png', True, rough=.6); m = o.data; m.normals_split_custom_set_from_vertices(N.tolist()); a = m.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[D_, D_, D_, np.ones(len(D_))].astype(np.float32).ravel()); nt = o.data.materials[0].node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'c'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; l = b.inputs['Base Color'].links[0]; nt.links.new(l.from_socket, mx.inputs[6]); nt.links.new(at.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); print('hair', len(V), len(F) * 2, 'tris')
def dressed(B):
    import paint, hair; T_ = '/home/user/stay-out-late/game/assets/tex/'; [__import__('PIL.Image', fromlist=['x']).open(T_ + n + '.webp').save('/tmp/' + n + '.png') for n in ('j_skin', 'j_coat', 'j_shoes', 'j_eye', 'j_lash')]
    f = np.array(BF[BG['body']]); hide = set(); coat = None
    for c, im in (('male_casualsuit05', 'j_coat'), ('shoes01', 'j_shoes')): v, W, dele, _ = B.wear(D + f'clothes/{c}/{c}.mhclo'); fv, uv, fu = npz(D + f'clothes/{c}/{c}.npz'); hide |= set(dele); mesh(c, v, fv, uv, fu, f'/tmp/{im}.png', rough=.9); coat = coat or (v, fv)
    ok = [i for i, q in zip(BG['body'], f) if not all(x in hide for x in q)]; uv2, hit = paint.where(BT); print('outside the cut pieces:', (~hit[BFT[ok]]).any(1).sum(), 'of', len(ok)); o, b = mesh('skin', B.v, BF[ok], uv2, BFT[ok], '/tmp/j_skin.png', rough=.5)
    P = B.v - B.J['head']; k = hair.scalp(P)[:, None] * (P[:, 2:] > -.08); c = 1 - k * (1 - np.array([[.20, .15, .12]])); a = o.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); nt = o.data.materials[0].node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'c'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; l = b.inputs['Base Color'].links[0]; nt.links.new(l.from_socket, mx.inputs[6]); nt.links.new(at.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    v, W, _, _ = B.wear(D + 'eyes/low-poly/low-poly.mhclo'); fv, uv, fu = npz(D + 'eyes/low-poly/low-poly.npz'); mesh('eye', v, fv, uv, fu, '/tmp/j_eye.png', True, rough=.05)
    for n, x0 in (('eyelashes/eyelashes01/eyelashes01', .5), ('eyebrows/eyebrow002/eyebrow002', 0)): v, W, _, _ = B.wear(D + n + '.mhclo'); fv, uv, fu = npz(D + n + '.npz'); mesh(n, v, fv, uv * [.5, 1] + [x0, 0], fu, '/tmp/j_lash.png', True)
    __import__('PIL.Image', fromlist=['x']).open(T_ + 'j_curls.webp').save('/tmp/j_curls.png'); hair_(B, coat)
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); B = Body(); H = B.J['head']; print({k: np.round(v, 3).tolist() for k, v in B.J.items() if k[-1] != 'R' and not k[:-2] in FING}); (dressed(B) if 'new' in sys.argv else everyone(B, 'body' in sys.argv))
    h = H + [0, 0, .09]
    if 'body' in sys.argv: scene([((1.3, -3.2, 1.25), (0, 0, .82), 32), ((-3.2, -.5, 1.2), (0, 0, .82), 32)], sys.argv[1], (520, 860), 16)
    elif 'back' in sys.argv: scene([(h + [-1.3, -.25, .0], h - [0, 0, .05], 24), (h + [.35, 1.3, .1], h - [0, 0, .05], 24)], sys.argv[1], (620, 700), 20)
    elif 'new' in sys.argv: scene([(h + [0, -1.25, .0], h - [0, 0, .05], 24), (h + [.85, -.95, .03], h - [0, 0, .05], 24)], sys.argv[1], (620, 700), 20)
    else: scene([(h + [0, -.9, .02], h, 24), (h + [.65, -.65, .03], h, 24)], sys.argv[1], (620, 700))
