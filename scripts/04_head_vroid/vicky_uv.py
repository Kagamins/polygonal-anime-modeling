# polygonal-anime-modeling / scripts/04_head_vroid/vicky_uv.py
# Origin: Vicky 17 Dec (original file vk/uv.py).
# What: Old face kit out, UV seams welded, one even texture layout.
# Local imports: xatlas (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/vk/body.blend, work/vk/vk.blend
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P vicky_uv.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""vk.blend -> body.blend: old face kit out, hair cleared from the new face, UV seams welded, one even texture layout (hair at 60 %)"""
import bpy,bmesh,numpy as np,math
bpy.ops.wm.open_mainfile(filepath='work/vk/vk.blend'); b=bpy.data.objects['part_body']; me=b.data; n=len(me.vertices)
p0=np.empty(n*3); me.vertices.foreach_get('co',p0); nr=np.array([v.normal[:] for v in me.vertices]); b.shape_key_clear(); z=np.load('hair.npz'); p1=p0.reshape(-1,3).copy(); p1[z['ids']]=z['v'][z['ids']]
me.attributes.new('p0','FLOAT_VECTOR','POINT').data.foreach_set('vector',p0); me.attributes.new('n0','FLOAT_VECTOR','POINT').data.foreach_set('vector',nr.ravel()); me.vertices.foreach_set('co',p1.ravel())
KILL={24,25,26,27,28,29,32,36,37,38,41,42}; pid=[round(me.uv_layers[1].data[p.loop_start].uv.x) for p in me.polygons]
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if pid[f.index] in KILL],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); a=len(bm.verts); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); print('welded',a,'->',len(bm.verts),'faces',len(bm.faces)); bm.to_mesh(me); bm.free()
me.normals_split_custom_set_from_vertices([tuple(d.vector) for d in me.attributes['n0'].data]); me.attributes.remove(me.attributes['n0'])
import xatlas
F=np.array([p.vertices[:] for p in me.polygons],np.uint32); V=np.array([v.co for v in me.vertices],np.float32); Nn=np.array([v.normal for v in me.vertices],np.float32); pid=np.array([round(me.uv_layers[1].data[p.loop_start].uv.x) for p in me.polygons]); A3=np.linalg.norm(np.cross(V[F][:,1]-V[F][:,0],V[F][:,2]-V[F][:,0]),axis=1)/2
at=xatlas.Atlas(); groups=[(np.nonzero(pid==35)[0],.62),(np.nonzero(pid!=35)[0],1.)]; maps=[]
for fi,s in groups: vs,inv=np.unique(F[fi],return_inverse=True); at.add_mesh(V[vs]*s*10,inv.reshape(-1,3).astype(np.uint32),Nn[vs]); maps.append((fi,vs))
co=xatlas.ChartOptions(); co.max_iterations=3; co.max_cost=3.0; po=xatlas.PackOptions(); po.resolution=4096; po.padding=4; po.bilinear=True; po.create_image=False
import sys
tp=float(sys.argv[1]) if len(sys.argv)>1 else 0
po.texels_per_unit=tp; at.generate(co,po,False); print('atlas',at.width,at.height,'sheets',at.atlas_count,'charts',at.chart_count,'use',at.utilization if not hasattr(at.utilization,'__call__') else '', 'texels per unit',at.texels_per_unit)
u=np.zeros((len(F),3,2)); W_=max(at.width,at.height)
for g,(fi,vs) in enumerate(maps): vm,ix,uv=at[g]; u[fi]=uv[ix]*[at.width/W_,at.height/W_]
me.uv_layers[0].data.foreach_set('uv',u.ravel()); d1,d2=u[:,1]-u[:,0],u[:,2]-u[:,0]; A2=abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/2; print('uv',u.min().round(4),u.max().round(4),'used',A2.sum().round(3),'texels per mm, rest',(4096*np.sqrt(A2[pid!=35].sum()/A3[pid!=35].sum())/1000).round(2),'hair',(4096*np.sqrt(A2[pid==35].sum()/A3[pid==35].sum())/1000).round(2))
bpy.ops.wm.save_as_mainfile(filepath='work/vk/body.blend')
