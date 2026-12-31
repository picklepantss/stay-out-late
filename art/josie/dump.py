"""python3 dump.py : everything about the seven Rocketbox avatars whose clothes our four wear, in metres (x her left, -y front, z up) -> <RAW>/<name>.npz
AV = the avatars folder of github.com/microsoft/Microsoft-Rocketbox (MIT)"""
import bpy, sys, os, glob, numpy as np
AV = os.environ.get('AV', '/tmp/rocketbox/Assets/Avatars') + '/'; OUT = os.environ.get('RAW', '/tmp/rocketbox_bodies/'); os.makedirs(OUT, exist_ok=True)
for n in sys.argv[1:] or ('Female_Adult_01', 'Female_Adult_04', 'Female_Adult_08', 'Female_Adult_12', 'Male_Adult_09', 'Male_Adult_12', 'Male_Adult_14'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=glob.glob(f'{AV}*/{n}/Export/{n}.fbx')[0]); o=[o for o in bpy.data.objects if o.type=='MESH'][0]; a=[a for a in bpy.data.objects if a.type=='ARMATURE'][0]; m=o.data; M=np.array(o.matrix_world); X=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',X); X=X.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    uv=np.empty(len(m.loops)*2); m.uv_layers[0].uv.foreach_get('vector',uv); uv=uv.reshape(-1,2); T=np.array([q.vertices[:] for q in m.polygons]); L=np.array([list(q.loop_indices) for q in m.polygons]); mi=np.array([q.material_index for q in m.polygons])
    bn=[b.name for b in a.data.bones]; Wm=np.array(a.matrix_world); J=np.array([Wm[:3,:3]@np.array(b.head_local)+Wm[:3,3] for b in a.data.bones]); R=np.array([(lambda q:q/np.linalg.norm(q,axis=0))(Wm[:3,:3]@np.array(b.matrix_local)[:3,:3]) for b in a.data.bones]); par=np.array([bn.index(b.parent.name) if b.parent else -1 for b in a.data.bones])
    W=np.zeros((len(X),len(bn)),'f4'); gi={g.index:bn.index(g.name) for g in o.vertex_groups if g.name in bn}
    for v in m.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index,gi[g.group]]+=g.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-9)
    # corner normals the artist gave
    m.corner_normals; N=np.empty(len(m.loops)*3); m.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3)@M[:3,:3].T; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    np.savez_compressed(OUT+n+'.npz',X=X,T=T,UV=uv[L],N=N[L],mi=mi,mats=[k.name for k in m.materials],bones=bn,J=J,R=R,par=par,W=W); print(n,len(X),len(T),[k.name for k in m.materials],X.min(0).round(3),X.max(0).round(3))
