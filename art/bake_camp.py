"""bake_camp.py <camp|rooms|shell9|ground|verts|trees|candle>, or pack: the light at Camp Loon Lake. red is the moon, green the fire, blue every lamp.
everything is grey while it is measured: a red wall would make the moon look stronger next to it, because red is the moon"""
import sys, pickle, time, struct, json
from kit import *
what = sys.argv[1]; T0 = time.time(); bpy.ops.wm.open_mainfile(filepath='/tmp/camp.blend'); D = pickle.load(open('/tmp/camp.pkl', 'rb')); O = bpy.data.objects; S = bpy.context.scene; A = np.array; VS = ('wood', 'bits', 'door4', 'door9', 'double', 'decal'); MAPS = dict(camp=(2048, 48), rooms=(2048, 64), shell9=(1024, 48))
if what != 'pack':
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else ()):
            i = n.inputs.get('Base Color') if n.type == 'BSDF_PRINCIPLED' else n.inputs.get('Color') if n.type == 'BSDF_DIFFUSE' else None
            if i: [m.node_tree.links.remove(l) for l in list(i.links)]; i.default_value = (.34, .34, .34, 1)
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Roughness'].default_value = 1.; [setattr(n.inputs[k], 'default_value', 0.) for k in ('Specular IOR Level', 'Metallic') if k in n.inputs]
def points(ps, e, spp):
    """how bright it is at a place in the air: a tiny eight-sided stone hangs there and is looked at from all sides"""
    oc = A([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * e; fc = A([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); V = (ps[:, None] + oc[None]).reshape(-1, 3); F = (fc[None] + np.arange(len(ps))[:, None, None] * 6).reshape(-1, 3); px = mesh_obj('proxy', V, F, np.ones((len(V), 3)), mat=vcol_material('pm')); px.visible_shadow = False; px.visible_diffuse = False
    L = bake_vertex(px, 'DIFFUSE', spp, pass_filter={'DIRECT', 'INDIRECT'}).reshape(-1, 6, 3); O.remove(px); return L
if what in MAPS: r, n = MAPS[what]; bake_map(O[what], r, n, f'{ASSETS}/camp_{what if what != "camp" else "out"}.webp', split=True); baked('camp', what, O[what])
elif what == 'candle':                                           # next to the lantern the candle got lost in the grain. once more, alone in the old cabin, and its part of the picture is put over what was there
    import bmesh; from PIL import Image; o = O['rooms']; c = o.copy(); c.data = o.data.copy(); S.collection.objects.link(c); inside = lambda p: p.x < -39 and p.y < -17
    for q, keep in ((o, False), (c, True)): bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if inside(f.calc_center_median()) != keep], context='FACES'); bm.to_mesh(q.data); bm.free()
    for l in O:
        if l.type == 'LIGHT' and not (l.location.x < -39 and l.data.color[1] > .5 and l.data.color[2] < .5): l.hide_render = True
    c9 = O['shell9']; bake_map(c9, 1024, 220, '/tmp/candle9.webp'); G9 = np.asarray(Image.open('/tmp/candle9.webp').convert('RGB')); P = f'{ASSETS}/camp_shell9.webp'; R = np.array(Image.open(P).convert('RGB')); R[..., 1] = G9[..., 1]; Image.fromarray(R).save(P, quality=93, method=6)      # and on the outside of it, what gets out between the boards
    print('left on:', [l.name for l in O if l.type == 'LIGHT' and not l.hide_render]); bake_map(c, 2048, 160, '/tmp/candle.webp'); A_ = np.asarray(Image.open('/tmp/candle.webp').convert('RGB')); P = f'{ASSETS}/camp_rooms.webp'; R = np.array(Image.open(P).convert('RGB')); me = c.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['LM'].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2); from PIL import ImageDraw; im = Image.new('L', (2048, 2048)); d = ImageDraw.Draw(im); [d.polygon([(uv[i, 0] * 2048, (1 - uv[i, 1]) * 2048) for i in f.loop_indices], fill=255, outline=255) for f in me.polygons]; from scipy.ndimage import binary_dilation; m = binary_dilation(np.asarray(im) > 0, iterations=2); R[..., 1] = np.where(m, A_[..., 1], R[..., 1]); Image.fromarray(R).save(P, quality=93, method=6)
elif what == 'ground': bake_map(O['ground'], 2048, 32, f'{ASSETS}/camp_ground.webp', split=True)
elif what == 'verts': np.savez('/tmp/camp_verts.npz', leaf=points(A([c[0] for c in D['cards']]), .06, 48), **{n: bake_vertex(O[n], 'DIFFUSE', 48, pass_filter={'DIRECT', 'INDIRECT'}) for n in VS})
elif what == 'trees':                                            # two places on every branch: near the trunk, and near its tip
    P = []
    for p, a, el, L, w, ro, c, near, g, v in D['BR']: d = A([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)]); d2 = A([math.cos(a) * math.cos(el - .28), math.sin(a) * math.cos(el - .28), math.sin(el - .28)]); m = p + d * L * .5; P += [p + d * L * .28 + [0, 0, .06], m + d2 * L * .38 + [0, 0, .06]]
    np.save('/tmp/camp_trees.npy', points(A(P), .05, 20))
elif what == 'pack':
    still_fits('camp', {n: O[n] for n in MAPS}); R = np.load('/tmp/camp_verts.npz'); enc = lambda L: np.clip(np.sqrt(np.clip(L, 0, None) / SCALE), 0, 1)
    def give(o, L):                                              # moon and fire ride along as a second pair of picture coordinates, the lamps as what is usually how see-through something is
        me = o.data; q = enc(L); uv = me.uv_layers.get('LM') or me.uv_layers.new(name='LM'); ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', ix); uv.data.foreach_set('uv', np.stack([q[ix, 0], 1 - q[ix, 1]], 1).ravel().astype(np.float32)); n = len(me.vertices); c = np.empty(n * 4, np.float32); at = me.color_attributes['Col']; at.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, 3] = q[:, 2]; at.data.foreach_set('color', c.ravel())
    def mul(o, k): n = len(o.data.vertices); c = np.empty(n * 4, np.float32); at = o.data.color_attributes['Col']; at.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = np.clip(c[:, :3] * k, 0, 1); at.data.foreach_set('color', c.ravel())
    for n in VS: give(O[n], R[n])
    P = R['leaf']; n = A([c[3] for c in D['cards']]); w = np.stack([n[:, 0], -n[:, 0], n[:, 1], -n[:, 1], n[:, 2], -n[:, 2]], 1).clip(0) + .16; w /= w.sum(1, keepdims=True); L = (P * w[..., None]).sum(1) * .65 + P.mean(1) * .35; print('leaf light', L.mean(0)); give(O['leaves'], np.repeat(L, 4, 0)); mul(O['glow'], 1 / SCALE); mul(O['flat'], 1.)
    export_glb([O[n] for n in ('camp', 'rooms', 'shell9', 'leaves', 'glow', 'flat', 'glass') + VS], ASSETS + '/camp.glb')
    # ---- the pines: one line for every branch, and the game grows them
    T = np.load('/tmp/camp_trees.npy'); k = A([1, 1, 1, 1, 1.5, .8]); T = enc((T * k[None, :, None]).sum(1) / k.sum()).reshape(-1, 2, 3); B = D['BR']; gs = sorted({b[8] for b in B}); out = []; head = []
    for g in gs:
        ix = [i for i, b in enumerate(B) if b[8] == g]; ix.sort(key=lambda i: not B[i][7]); q = np.zeros((len(ix), 20), np.uint8); p = A([B[i][0] for i in ix]); lo, hi = p.min(0), p.max(0); u = np.round((p - lo) / (hi - lo) * 65535).astype('<u2'); q[:, :6] = u.view(np.uint8).reshape(-1, 6)
        for j, i in enumerate(ix): _, a, el, L_, w_, ro, c, near, _, v = B[i]; q[j, 6:] = [int(a % TAU / TAU * 256) % 256, np.clip(round((el + 1.6) / 3.2 * 255), 0, 255), np.clip(round(L_ / 5 * 255), 0, 255), np.clip(round(w_ / L_ * 255), 0, 255) if L_ else 0, np.clip(round((ro + 1) / 2 * 127), 0, 127) + 128 * int(v), *[np.clip(round(math.sqrt(max(0, x)) * 255), 0, 255) for x in c], *np.round(T[i].ravel() * 255).astype(int)]
        head.append(dict(n=len(ix), near=sum(1 for i in ix if B[i][7]), lo=[round(float(x), 4) for x in lo], hi=[round(float(x), 4) for x in hi], name=g)); out.append(q.tobytes())
    h = json.dumps(head).encode(); h += b' ' * (-len(h) % 4); open(ASSETS + '/camp_trees.bin', 'wb').write(struct.pack('<I', len(h)) + h + b''.join(out)); print('trees', len(B), 'branches', os.path.getsize(ASSETS + '/camp_trees.bin') // 1024, 'KB', 'longest', max(b[3] for b in B))
print('BAKED', what, round(time.time() - T0), 's')
