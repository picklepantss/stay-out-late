"""rb.py <Assets/Animations> <out> <part> <of> clip... : reads what the animators of Microsoft Rocketbox (MIT) recorded -> one small file for each clip: how every bone lies, frame by frame, and where hips, ankles, toes and hands are.
three.js axes (x her left, y up, z forward). bones: tailor.BONES"""
import bpy, os, sys, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../josie'); from tailor import MAP, BONES
AN, OUT, part, of = sys.argv[1] + '/', sys.argv[2] + '/', int(sys.argv[3]), int(sys.argv[4]); C = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]); NM = {v: 'Bip01 ' + k for k, v in MAP.items()}; PTS = ['hips', 'footL', 'footR', 'toeL', 'toeR', 'handL', 'handR', 'head', 'shinL', 'shinR', 'thighL', 'thighR']
def quats(M):
    """many at once, w last, and no jumps of sign from one frame to the next"""
    m = M; t = np.stack([m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], m[..., 1, 1] - m[..., 0, 0] - m[..., 2, 2], m[..., 2, 2] - m[..., 0, 0] - m[..., 1, 1], m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]], -1); K = np.zeros(m.shape[:-2] + (4, 4)); K[..., [0, 1, 2, 3], [0, 1, 2, 3]] = t
    for i, j, v in ((0, 1, m[..., 0, 1] + m[..., 1, 0]), (0, 2, m[..., 0, 2] + m[..., 2, 0]), (1, 2, m[..., 1, 2] + m[..., 2, 1]), (0, 3, m[..., 2, 1] - m[..., 1, 2]), (1, 3, m[..., 0, 2] - m[..., 2, 0]), (2, 3, m[..., 1, 0] - m[..., 0, 1])): K[..., i, j] = K[..., j, i] = v
    q = np.linalg.eigh(K / 3)[1][..., -1]; q[0] *= np.where(q[0, :, 3:] < 0, -1, 1)
    for f in range(1, len(q)): q[f] *= np.where((q[f] * q[f - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    return q
for k, c in enumerate(sys.argv[5:]):
    if k % of != part or os.path.exists(OUT + c.replace(' ', '_') + '.npz'): continue
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); f = sorted(glob.glob(AN + '*/' + glob.escape(c) + '.max.fbx'))[-1]; bpy.ops.import_scene.fbx(filepath=f, use_custom_normals=False, use_image_search=False); a = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
        for o in list(bpy.data.objects):
            if o.type == 'MESH': bpy.data.objects.remove(o)
        sc = bpy.context.scene; f0, f1 = map(int, a.animation_data.action.frame_range); st = 1 if any(x in c for x in ('walk', 'run', 'turn')) else 2; ps = [a.pose.bones.get(NM[b]) for b in BONES]; Q, P = [], []
        for q in range(f0, f1 + 1, st): sc.frame_set(q); W = np.array(a.matrix_world); M = np.array([np.array(p.matrix) if p else np.eye(4) for p in ps]); G = W @ M; Q.append(G[:, :3, :3] / np.linalg.norm(G[:, :3, :3], axis=1, keepdims=True)); P.append(G[:, :3, 3])
        Q = C @ np.array(Q); P = np.array(P) @ C.T; np.savez_compressed(OUT + c.replace(' ', '_') + '.npz', q=quats(Q).astype(np.float32), p=P[:, [BONES.index(n) for n in PTS]].astype(np.float32), fps=30 / st, src=os.path.basename(os.path.dirname(f))); print(c, len(P), 'frames', os.path.basename(os.path.dirname(f))[-8:], 'goes', (P[-1, 0] - P[0, 0]).round(3), flush=True)
    except Exception as e: print('FAILED', c, repr(e)[:200], flush=True)
