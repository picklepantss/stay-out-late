"""A set-builder's kit: boxes, walls with holes in them, tubes, leaf cards; and the light, measured in Cycles and kept."""
from sculpt import *
import sculpt, json
rng = np.random.default_rng(1989)
sculpt.GAIN.update(goods=1.0, signs=1.0, boards2=1.5, siding=1.5, roof=1.6, concrete=1.5, asphalt=1.7, shag=1.7, panel=1.6, wallpaper=1.25, plaid=1.7, webbing=1.35, leafcard=1.6, grass=1.0, dirt=1.0, wood=1.45, bark=1.3, brick=1.3)
CARD.add('leafcard')
class Kit:
    def __init__(s): s.g = {}; s.lamps = []; s.cards = []; s.anchor = {}
    def add(s, grp, part, mat, smooth=True): 
        v, f, u, c = part; f = np.asarray(f)
        if f.shape[1] == 3: v, f, u, c = tri4(v, f, u, c)
        if smooth and grp not in ('double', 'cloth', 'glass', 'flat', 'water'): f, u = outward(v, f, u)
        s.g.setdefault(grp, []).append((np.asarray(v, float), f, np.asarray(u, float), np.broadcast_to(np.asarray(c, float), (len(v), 3)), mat, smooth))
    # a box. grain runs along its longest side. rot turns it about its middle
    def box(s, grp, c, size, mat, col, rot=None, sc=.6, skip='', jitter=0., up=False):
        h = np.array(size, float) / 2; c = np.array(c, float); V, F, U = [], [], []; o = rng.uniform(0, 1, 2)
        for ax in range(3):
            for sg in (1, -1):
                if ('xyz'[ax] + ('+' if sg > 0 else '-')) in skip: continue
                a, b = [(1, 2), (2, 0), (0, 1)][ax]; q = np.zeros((4, 3)); q[:, ax] = sg * h[ax]; e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; e = e if sg > 0 else e[::-1]
                for k, (i, j) in enumerate(e): q[k, a] = i * h[a]; q[k, b] = j * h[b]
                uv = (q[:, [a, b]] if b == 2 else q[:, [b, a]]) if up else q[:, [a, b]] if h[b] >= h[a] else q[:, [b, a]]; F.append(np.arange(4) + len(V) * 4); V.append(q); U.append(uv * sc + o)
        V = np.concatenate(V); V = V if rot is None else V @ np.asarray(rot).T; col = np.asarray(col, float) * (1 + (rng.uniform(-jitter, jitter) if jitter else 0)); s.add(grp, (V + c, np.array(F), np.array(U), col), mat, False)
    def quad(s, grp, p, mat, col, sc=1., n=(1, 1)):
        """four corners, anticlockwise from outside; divided n ways"""
        p = np.array(p, float); fn = lambda u, v: (p[0] * (1 - u) + p[1] * u) * (1 - v) + (p[3] * (1 - u) + p[2] * u) * v
        s.add(grp, sheet(fn, n[0] + 1, n[1] + 1, col, (math.dist(p[0], p[1]) * sc, math.dist(p[0], p[3]) * sc)), mat, False)
    def wall(s, grp, o, d, L, z0, z1, holes, mat, col, sc=1., res=2.):
        """o: corner, d: direction along it (its outside is to the right of d turned up: d x z). holes: (a0,a1,z0,z1)"""
        o = np.array(o, float); d = np.array(d, float); A = sorted({0, L, *[h[0] for h in holes], *[h[1] for h in holes]}); Zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
        for a0, a1 in zip(A, A[1:]):
            for b0, b1 in zip(Zs, Zs[1:]):
                m = ((a0 + a1) / 2, (b0 + b1) / 2)
                if any(h[0] < m[0] < h[1] and h[2] < m[1] < h[3] for h in holes): continue
                P = [o + d * a0 + [0, 0, b0], o + d * a1 + [0, 0, b0], o + d * a1 + [0, 0, b1], o + d * a0 + [0, 0, b1]]; v, f, u, c = sheet(lambda u, v: (P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v, 2, 2, col); u = np.array([[(a0, b0), (a1, b0), (a1, b1), (a0, b1)]]) * sc; s.add(grp, (v, f, u, c), mat, False)
    def tube(s, grp, P, R, mat, col, seg=8, sc=(2, 2), **k): s.add(grp, tube(np.array(P, float), np.full(len(P), R) if np.ndim(R) == 0 else R, seg, col, sc, **k), mat)
    def clay(s, grp, cl, lo, hi, res, tris, mat, sc=2.): v, f, c = cl.mesh(lo, hi, res, tris); s.add(grp, (v, f, uv_box(v, f, sc), c), mat)
    def lamp(s, p, e, col, r=.08): s.lamps.append((p, e, col, r))
    def card(s, p, size, col, n=None, grp='leaves'): s.cards.append((np.array(p, float), size, np.array(col, float), n, grp))
    def object(s, name, parts=None):
        parts = parts or s.g[name]; V, C, FF, UU, MM, SM = [], [], [], [], [], []; k = 0; mats = []
        for v, f, u, c, m, sm in parts:
            if m not in mats: mats.append(m)
            for face, uv in zip(f, u):
                n = 3 if face[2] == face[3] else 4; FF.append(tuple(int(i) + k for i in face[:n])); UU.append(uv[:n]); MM.append(mats.index(m)); SM.append(sm)
            V.append(v); C.append(c); k += len(v)
        ob = mesh_obj(name, np.concatenate(V), FF, np.concatenate(C)); me = ob.data; ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', np.concatenate(UU).ravel().astype(np.float32)); me.polygons.foreach_set('material_index', MM); me.polygons.foreach_set('use_smooth', SM)
        for m in mats: me.materials.append(tex_material(m))
        return ob

SCALE = 4.
# the light is measured once and kept, so the model must still be the one it was measured on. move one box, and every face lies somewhere else on the picture: black patches all over the street
BAKED = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'baked.json')
def face_of(ob):
    """a few numbers that say where everything is, and where on the light picture"""
    me = ob.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); d = me.uv_layers['LM'].data; uv = np.empty(len(d) * 2, np.float32); d.foreach_get('uv', uv); r = np.random.default_rng(5)
    return [len(co), len(uv)] + [round(float(a.astype(np.float64) @ r.uniform(-1, 1, len(a))), 3) for a in (co, uv) for _ in range(5)]
def baked(place, name, ob): d = json.load(open(BAKED)) if os.path.exists(BAKED) else {}; d.setdefault(place, {})[name] = face_of(ob); json.dump(d, open(BAKED, 'w'), indent=1)
def still_fits(place, obs):
    d = json.load(open(BAKED)).get(place, {}); bad = [n for n, ob in obs.items() if n not in d or d[n][:2] != (f := face_of(ob))[:2] or max(abs(a - b) for a, b in zip(d[n], f)) > .05]
    if bad: raise SystemExit(f'the light of {", ".join(bad)} in {place} was measured on another model: bake it again first')
def unwrap(ob, margin=.0016, angle=66):
    me = ob.data; me.uv_layers.new(name='LM'); me.uv_layers.active = me.uv_layers['LM']; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=0., correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
def bake_map(ob, res, spp, path, floor=0., split=False):
    """light alone, no paint: one square picture for the whole object. split: red, green and blue are three different lights, and each is cleaned by itself"""
    s = bpy.context.scene; im = bpy.data.images.new('lm', res, res, float_buffer=True, alpha=True); a = np.zeros(res * res * 4, np.float32); im.pixels.foreach_set(a); add = []
    for m in ob.data.materials: nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; add.append((nt, t))
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; ob.data.uv_layers.active = ob.data.uv_layers['LM']; s.cycles.samples = spp
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True, target='IMAGE_TEXTURES')
    im.pixels.foreach_get(a); a = a.reshape(res, res, 4)[::-1].astype(float); [nt.nodes.remove(t) for nt, t in add]; m = a[..., 3] > .5; L = a[..., :3] * m[..., None]
    def clean(L):
        for st, tol in ((1, .9), (2, .45), (1, .3), (3, .2), (1, .2)):    # take the grain off, coarser and finer in turn, without going over an edge
            l = L.mean(-1); lb = sum(np.roll(l * m, d, (0, 1)) for d in ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))) / np.maximum(sum(np.roll(m * 1., d, (0, 1)) for d in ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))), 1); num = np.zeros_like(L); den = np.zeros(l.shape)
            for dy in (-st, 0, st):
                for dx in (-st, 0, st): b = np.roll(L, (dy, dx), (0, 1)); w = np.roll(m, (dy, dx), (0, 1)) * (2 - (dy != 0)) * (2 - (dx != 0)) * np.exp(-((np.roll(lb, (dy, dx), (0, 1)) - lb) / (.012 + tol * lb)) ** 2); num += b * w[..., None]; den += w
            L = np.where(m[..., None], num / np.maximum(den, 1e-6)[..., None], L)
        return L
    L = np.concatenate([clean(L[..., k:k + 1]) for k in range(3)], -1) if split else clean(L)
    for _ in range(6):                                           # and run the edges outwards a little
        num = sum(np.roll(L * m[..., None], d, (0, 1)) for d in ((0, 1), (1, 0), (0, -1), (-1, 0))); den = sum(np.roll(m.astype(float), d, (0, 1)) for d in ((0, 1), (1, 0), (0, -1), (-1, 0))); L = np.where(m[..., None], L, num / np.maximum(den, 1)[..., None]); m = m | (den > 0)
    L = np.maximum(L, floor); save_img(path, srgb(L / SCALE), 93); print('LIGHTMAP', os.path.basename(path), res, 'mean', L[m].mean().round(3), 'max', L.max().round(2), os.path.getsize(path) // 1024, 'KB', flush=True); return L
def bake_verts(ob, spp=64, k=1., floor=0.):
    L = np.maximum(bake_vertex(ob, 'DIFFUSE', spp, pass_filter={'DIRECT', 'INDIRECT'}), floor); n = len(ob.data.vertices); c = np.empty(n * 4, np.float32); at = ob.data.color_attributes['Col']; at.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = np.clip(c[:, :3] * L * k / SCALE, 0, 1); at.data.foreach_set('color', c.ravel()); return L
