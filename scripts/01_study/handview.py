# polygonal-anime-modeling / scripts/01_study/handview.py
# Origin: Solia v2 (original file sol5/handview.py).
# What: Wire+shade pictures of one hand in its own frame, coloured by stretch, at clip frames.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P handview.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""fast wire+shade pictures of one hand in its own frame, coloured by stretch. handview.py blend out.png [action:frac ...]"""
import bpy,sys,numpy as np,cairocffi as C
src,out,*P=sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=src); sc=bpy.context.scene; a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; o=bpy.data.objects['SM_Solia_Hands']
def use(A): a.animation_data_create() if not a.animation_data else None; a.animation_data.action=A; a.animation_data.action_slot=[s for s in A.slots if s.target_id_type=='OBJECT'][0]
me=o.data; rest=np.array([v.co[:] for v in me.vertices]); S=-1; keep=rest[:,0]*S>0; F=[list(p.vertices) for p in me.polygons if keep[p.vertices[0]]]
def co():
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); c=np.array([v.co[:] for v in m.vertices]); e.to_mesh_clear(); return c
Z=420; V3=lambda v:v/np.linalg.norm(v); rows=[]
B=a.data.bones; P=['rest:0']+P; surf=C.ImageSurface(C.FORMAT_RGB24,Z*4,Z*len(P)); x=C.Context(surf); x.set_source_rgb(1,1,1); x.paint()
s_='r' if S<0 else 'l'
def frame(M): # hand frame: along fingers, thumb side, palm normal from rest joints
    h,m,i,p=[np.array(M(n)) for n in (f'hand_{s_}',f'middle_01_{s_}',f'index_01_{s_}',f'pinky_01_{s_}')]; X=V3(m-h); Y=V3((i-p)-X*np.dot(i-p,X)); N=np.cross(X,Y)*S; return h+(m-h)*.9,X,Y,N
for r,p in enumerate(P):
    n,f=p.split(':')
    if n=='rest': a.data.pose_position='REST'; bpy.context.view_layer.update(); M=lambda b:B[b].head_local
    else: a.data.pose_position='POSE'; A=bpy.data.actions[n]; use(A); f0,f1=A.frame_range; sc.frame_set(int(f0+(f1-f0)*float(f))); M=lambda b:a.pose.bones[b].head
    c=co(); O,X,Y,N=frame(M)
    if r==0: L0=None
    for k,(R,U,D) in enumerate(((X,Y,N),(X,Y,-N),(X,N,-Y),(Y,N,X))):     # palm, back, thumb side, finger front; D points at the camera... depth
        q=c-O; u,v,d=q@R,q@U,q@D; w=2600
        if k==1: pass
        fs=sorted(F,key=lambda g:np.mean(d[g])); x.save(); x.rectangle(Z*k,Z*r,Z,Z); x.clip(); x.translate(Z*(k+.45),Z*(r+.5))
        for g in fs:
            if np.hypot(u[g].mean(),v[g].mean())>.12: continue
            G=c[g]; nn=np.cross(G[2]-G[0],G[3%len(g)]-G[1]) if len(g)>3 else np.cross(G[1]-G[0],G[2]-G[0]); nn=nn/(np.linalg.norm(nn)+1e-12); sh=nn@V3(D+.5*U+.3*R)
            if nn@D<0: continue
            red=me.materials[me.polygons[0].material_index]; t=.62+.36*max(0,sh); 
            e0=[np.linalg.norm(rest[g[i]]-rest[g[i-1]]) for i in range(len(g))]; e1=[np.linalg.norm(c[g[i]]-c[g[i-1]]) for i in range(len(g))]; st=max(max(b/max(a_,.0015) for a_,b in zip(e0,e1)),max(a_/max(b,.0005) for a_,b in zip(e0,e1) if a_>.0012) if max(e0)>.0012 else 1); h=min(1,max(0,(st-1.35)/1.2))
            x.move_to(u[g[0]]*w,-v[g[0]]*w); [x.line_to(u[j]*w,-v[j]*w) for j in g[1:]]; x.close_path(); x.set_source_rgb(t,t*(1-.75*h),t*(1-.85*h)); x.fill_preserve(); x.set_source_rgb(.1,.15,.4); x.set_line_width(.9); x.stroke()
        x.restore()
surf.write_to_png(out)
