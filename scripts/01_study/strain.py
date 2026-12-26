# polygonal-anime-modeling / scripts/01_study/strain.py
# Origin: Solia v2 (original file sol5/strain.py).
# What: Edge stretch over all clips for a region (share <0.5x and >1.5x, worst edge).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P strain.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""how badly a region stretches or collapses over all clips. strain.py file.blend"""
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc=bpy.context.scene; a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; a.data.pose_position='POSE'
def use(A): a.animation_data_create() if not a.animation_data else None; a.animation_data.action=A; a.animation_data.action_slot=[s for s in A.slots if s.target_id_type=='OBJECT'][0]
def grab(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); e.to_mesh_clear(); return c.reshape(-1,3)
R=[]
for nm,ob,keep in (('thumb and its base','SM_Solia_Hands',lambda p:(p[:,0]>.585)&(p[:,0]<.72)&(p[:,1]<.034)&(p[:,2]<1.372)),('toe bend of the shoe','SM_Solia_Armor',lambda p:(p[:,2]<.13)&(p[:,0]>0)&(p[:,1]<-.02)),('neck','SM_Solia_Head',lambda p:(p[:,2]<1.51)&(p[:,1]>-.03))):
    o=bpy.data.objects[ob]; rest=np.array([v.co[:] for v in o.data.vertices]); k=keep(rest); E=np.array([e.vertices[:] for e in o.data.edges]); E=E[k[E[:,0]]&k[E[:,1]]]; L0=np.linalg.norm(rest[E[:,0]]-rest[E[:,1]],axis=1); ok=L0>.0012; E,L0=E[ok],L0[ok]; R.append((nm,o,E,L0,[]))
for A in bpy.data.actions:
    use(A); f0,f1=A.frame_range
    for t in (0,.2,.4,.6,.8):
        sc.frame_set(int(f0+(f1-f0)*t))
        for nm,o,E,L0,out in R: c=grab(o); out.append(np.linalg.norm(c[E[:,0]]-c[E[:,1]],axis=1)/L0)
for nm,o,E,L0,out in R:
    q=np.array(out); print(f'{nm}: {len(E)} edges, {len(q)} poses; by rest length: squeezed below half {100*((q<.5)*L0).sum()/(L0.sum()*len(q)):.2f} %, stretched over 1.5x {100*((q>1.5)*L0).sum()/(L0.sum()*len(q)):.2f} %, 99.9th percentile {np.percentile(q,99.9):.2f}, worst {q.min():.2f} / {q.max():.2f}, worst pose mean change {np.abs(q-1).mean(1).max():.3f}')
