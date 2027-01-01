# For every pixel of a car's pictures: where it sits on the finished car (metres, y = forwards) and which way it faces -> kit/cars/X_<name>_points.npz     Blender -b -P blender/cars_points.py
import bpy, os, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit/cars'); N = 2048; W = dict(sedan=(1.346, -1.311), taxi_b=(1.220, -1.343), taxi_a=(1.159, -1.261), van=(1.258, -1.304), truck=(1.844, -1.410))      # wheel centres
for n in W:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{R}/X_{n}.fbx'); o = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = o.data; me.transform(o.matrix_world); me.calc_loop_triangles()
    bi = [i for i, m in enumerate(me.materials) if m.name.startswith('body')][0]; uv = me.uv_layers[0].data; T = [t for t in me.loop_triangles if t.material_index == bi]; M, Q = np.full((N, N, 3), np.nan, 'f'), np.zeros((N, N, 3), 'f')
    U = np.array([[tuple(uv[l].uv) for l in t.loops] for t in T]); P = np.array([[tuple(me.vertices[v].co) for v in t.vertices] for t in T]); NR = np.array([tuple(t.normal) for t in T])
    for u,p,nr in zip(U,P,NR):
        q=np.c_[u[:,0]*N-.5,(1-u[:,1])*N-.5]; x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+2,N)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9: continue
        v=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d; w=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d; e=-1.2/max(1,abs(d)**.5); k=(v>=e)&(w>=e)&(v+w<=1-e)
        M[y0:y1,x0:x1][k]=(p[0]+v[...,None]*(p[1]-p[0])+w[...,None]*(p[2]-p[0]))[k]; Q[y0:y1,x0:x1][k]=nr
    np.savez_compressed(f'{R}/X_{n}_points.npz', M=M, Q=Q, W=W[n]); print('POINTS', n)
