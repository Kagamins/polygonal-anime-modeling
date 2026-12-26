# polygonal-anime-modeling / scripts/04_head_vroid/place.py
# Origin: cast (original file cast/place.py).
# What: Where the face goes: depth that puts cheeks and eyes at the old depth.
# Paths to set (relative to the folder you run from): work/cast/, work/cast/pl_, work/vk/base.blend
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P place.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""where the face goes: place.py name S CHIN face,ids -> Y0 that puts cheeks and eyes at the old depth; neck slices; overlay picture"""
import bpy,numpy as np,sys,cairocffi as C
from mathutils.bvhtree import BVHTree
from mathutils import Vector
n=sys.argv[1]; S=float(sys.argv[2]); CH=float(sys.argv[3]); FI=[int(i) for i in sys.argv[4].split(',')]; dy=float(sys.argv[5]) if len(sys.argv)>5 else 0; cov=[int(i) for i in sys.argv[6].split(',')] if len(sys.argv)>6 else []; W_=.30
bpy.ops.wm.open_mainfile(filepath='work/vk/base.blend'); me=bpy.data.objects['SM_Vicky_Head'].data; V=np.array([v.co[:] for v in me.vertices]); V=(V-(0,-.010,1.4655))*S/.93+(.0037,0,CH)
F=[(tuple(p.vertices),me.materials[p.material_index].name) for p in me.polygons]
bpy.ops.wm.open_mainfile(filepath=f'work/cast/{n}.blend'); me=bpy.data.objects['part_body'].data; U=me.uv_layers[1].data if len(me.uv_layers)>1 else None; pid=np.array([round(U[p.loop_start].uv.x) if U else 0 for p in me.polygons]); W=np.array([v.co[:] for v in me.vertices]); P=[tuple(p.vertices) for p in me.polygons]
old=BVHTree.FromPolygons([tuple(v) for v in W],[f for f,i in zip(P,pid) if i in FI]); new=BVHTree.FromPolygons([tuple(v) for v in V],[f for f,m in F if m=='mat_skin'])
d=[]
for x in np.linspace(-.045,.045,13):
    for z in np.linspace(CH+.035*S,CH+.105*S,12):
        a=old.ray_cast(Vector((x+.0037,-1,z)),Vector((0,1,0)))[0]; b=new.ray_cast(Vector((x+.0037,-1,z)),Vector((0,1,0)))[0]
        if a and b and abs(x)>.02: d.append(a.y-b.y)
Y0=float(np.median(d))+dy; V[:,1]+=Y0; print('Y0',round(Y0,4),'spread mm',np.round(np.percentile(d,[10,90])*np.array(1000)-np.median(d)*1000,1),'eye z',round(CH+.0857*S/.93,4))
q=W[np.unique([v for f,i in zip(P,pid) if i in FI for v in f])]
for z in np.arange(CH+.02,CH-.12,-.01):
    s=q[(abs(q[:,2]-z)<.006)&(q[:,1]>-1)]
    if len(s)>3: print('slice %.3f x %.3f %.3f  y %.3f %.3f  n %d'%(z,s[:,0].min(),s[:,0].max(),s[:,1].min(),s[:,1].max(),len(s)))
Z=900; s=C.ImageSurface(C.FORMAT_RGB24,Z*3,Z); g=C.Context(s); g.set_source_rgb(1,1,1); g.paint(); cen=np.array((.0037,Y0+.04,CH+.085))
col={'mat_skin':(.98,.80,.70),'mat_eyes':(1,1,1),'mat_iris':(.2,.5,.9),'mat_highlight':None,'mat_brow':(.35,.2,.1),'mat_lash':(.1,.05,.05),'mat_mouth':(.7,.2,.2),'mat_suit':None}
rest=[(f,i) for f,i in zip(P,pid) if i not in FI and abs(W[list(f)].mean(0)-cen).max()<.2]
for k,(R,dr,ov) in enumerate((((1,0,0),(0,-1,0),1),((1,0,0),(0,-1,0),0),((0,1,0),(1,0,0),0))):
    R=np.array(R,float); dr=np.array(dr,float); g.save(); g.rectangle(Z*k,0,Z-4,Z); g.clip(); g.translate(Z*k+Z/2,Z/2)
    T=[(V[list(f)],col[m],1) for f,m in F if col[m]]+[(W[list(f)],(.55,.75,.5) if i in cov else (.6,.65,.8),0) for f,i in rest]; T.sort(key=lambda t:t[0].mean(0)@dr)
    for q,c,isn in T:
        nr=np.cross(q[1]-q[0],q[2]-q[0]); nr/=np.linalg.norm(nr)+1e-12
        if nr@dr<0: continue
        if k==0 and not isn: continue
        p=q-cen; x,y=p@R*Z/W_,-p[:,2]*Z/W_; g.move_to(x[0],y[0]); [g.line_to(a,b) for a,b in zip(x[1:],y[1:])]; g.close_path(); g.set_source_rgba(*(np.array(c)*(.6+.4*(nr@dr))),1); g.fill_preserve(); g.set_source_rgba(0,0,0,.12); g.set_line_width(.5); g.stroke()
    g.set_line_width(.8); g.set_source_rgba(.85,0,.2,.45)
    if k!=1:
        for f,i in zip(P,pid):
            if i in FI:
                p=W[list(f)]-cen; nr=np.cross(p[1]-p[0],p[2]-p[0])
                if nr@dr<0 and k==0: continue
                x,y=p@R*Z/W_,-p[:,2]*Z/W_; g.move_to(x[0],y[0]); [g.line_to(a,b) for a,b in zip(x[1:],y[1:])]; g.close_path(); g.stroke()
    g.restore()
s.write_to_png(f'work/cast/pl_{n}.png')
