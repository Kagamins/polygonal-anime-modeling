# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_meas.py
# Origin: cast (original file hb/meas.py).
# What: Numbers from the fitted head of the last pass.
# Local imports: cfgs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast, work/hb/b_, out/cast_ref_faces_v2/blend/
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_meas.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""numbers from the fitted head of the last pass (outline, profile, eye line, pupils) and the same body without any head"""
import os,sys; n=sys.argv[1]; os.environ['CH']=n; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import bpy,bmesh,numpy as np
from cfgs import to_s,to_v,K as KK,X0 as CX; from land import feat
f=feat(n,to_s,CX); ez=float(to_v((CX,0,f['eye']))[2]); ds=f['ds']*KK; chin=float(to_v((CX,0,f['chin']))[2]); mo=float(to_v((CX,0,f['mouth']))[2]); no=float(to_v((CX,0,f['nose']))[2])
bpy.ops.wm.open_mainfile(filepath=f'out/cast_ref_faces_v2/blend/{n}.blend'); b=bpy.data.objects['part_body']
P=lambda o:np.array([v.co[:] for v in bpy.data.objects[o].data.vertices]); L=P('Eyelashes'); r,l=L[L[:,0]>L[:,0].mean()],L[L[:,0]<L[:,0].mean()]; X0=(r[:,0].mean()+l[:,0].mean())/2
me=b.data; mf=[p for p in me.polygons if me.materials[p.material_index].name.startswith('mat_face')]; V=np.array([v.co[:] for v in me.vertices]); V[:,0]-=X0; T=[]
for p in mf:
    q=list(p.vertices); T+=[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]
T=np.array(T); E=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0); zs=np.arange(chin-.004,ez+.125,.0015); W=[];B=[];H=[]
for z in zs:
    a,c=V[E[:,0]],V[E[:,1]]; m=(a[:,2]-z)*(c[:,2]-z)<0; t=((z-a[m,2])/(c[m,2]-a[m,2]))[:,None]; p=a[m]+t*(c[m]-a[m]); fr=p[p[:,1]<np.median(V[T].reshape(-1,3)[:,1])+.05] if len(p) else p
    W.append(np.abs(fr[:,0]).max() if len(fr) else np.nan); c0=p[np.abs(p[:,0])<.006]; B.append(c0[:,1].min() if len(c0) else np.nan); H.append(p[:,1].max() if len(p) else np.nan)
for nme in ('Eyebrows','Eyelashes','Mouth_Line'): bpy.data.objects.remove(bpy.data.objects[nme])
b.shape_key_clear(); gn=[g.name for g in b.vertex_groups]; hd=[i for i,m in enumerate(me.materials) if m.name.startswith(('mat_face','mat_eyes'))]; ids=sorted({round(me.uv_layers[1].data[p.loop_start].uv.x) if len(me.uv_layers)>1 else 0 for p in me.polygons if p.material_index in hd})
bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.active; hv={v for f_ in bm.faces if f_.material_index in hd for v in f_.verts}; old=[v for v in hv if v.co.z<chin+.03]; np.savez(f'm_{n}_neck.npz',P=np.array([v.co[:] for v in old]),W=np.array([[v[dl].get(i,0) for i in range(len(gn))] for v in old]),names=gn)
bmesh.ops.delete(bm,geom=[f_ for f_ in bm.faces if f_.material_index in hd],context='FACES'); bm.to_mesh(me); bm.free()
for i in sorted(hd,reverse=True): me.materials.pop(index=i)
[setattr(a,'use_fake_user',True) for a in bpy.data.actions]; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f'work/hb/b_{n}.blend')
np.savez(f'm_{n}.npz',ez=ez,ds=ds,X0=X0,chin=chin,mouth=mo,nose=no,zs=zs,W=W,B=B,H=H,fid=ids[0])
print('M',n,'eye %.4f ds %.1f X0 %.4f chin %.4f mouth %.4f ids %s'%(ez,ds*1e3,X0,chin,mo,ids),[m.name for m in me.materials],'W eye %.1f'%(W[int(np.argmin(abs(zs-ez)))]*1e3),'B eye %.1f'%(B[int(np.argmin(abs(zs-ez)))]*1e3),flush=True)
