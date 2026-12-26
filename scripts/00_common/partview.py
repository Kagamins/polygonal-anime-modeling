# polygonal-anime-modeling / scripts/00_common/partview.py
# Origin: body cage checks (original file sv/partview.py).
# What: Wire pictures of any masked part of a cage from chosen views.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P partview.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""fast wire pictures of any part of the cage. partview.py blend out.png 'mask on x,y,z' scale cx,cy,cz view[,view..] ; views: front side inner back top bottom q34"""
import bpy,sys,numpy as np,cairocffi as C
src,out,mask,w,ce,vs=sys.argv[1:7]; names=sys.argv[7].split(',') if len(sys.argv)>7 else None; bpy.ops.wm.open_mainfile(filepath=src); w=float(w); ce=np.array(eval(ce)); Z=760; vs=vs.split(',')
D_={'front':((1,0,0),(0,0,1),(0,-1,0)),'back':((-1,0,0),(0,0,1),(0,1,0)),'side':((0,1,0),(0,0,1),(1,0,0)),'inner':((0,-1,0),(0,0,1),(-1,0,0)),'top':((1,0,0),(0,1,0),(0,0,1)),'bottom':((1,0,0),(0,-1,0),(0,0,-1)),'q34':((.62,.78,0),(-.35,.28,.9),(.70,-.56,.45)),'i34':((.62,-.78,0),(.35,.28,.9),(-.70,-.56,.45))}
T=[]
for o in bpy.data.objects:
    if o.type!='MESH' or (names and not any(n in o.name for n in names)): continue
    V=np.array([o.matrix_world@v.co for v in o.data.vertices]); x,y,z=V.T; k=eval(mask)
    for p in o.data.polygons:
        if all(k[i] for i in p.vertices): m=o.data.materials[p.material_index]; n=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED']; c=n[0].inputs[0].default_value[:3] if n else (.8,.8,.8); T.append((V[list(p.vertices)],np.array(p.normal),np.clip(np.array(c)**.45*.55+.42,0,1) if not n[0].inputs[0].is_linked else np.array([.9]*3)))
s=C.ImageSurface(C.FORMAT_RGB24,Z*len(vs),Z); g=C.Context(s); g.set_source_rgb(1,1,1); g.paint(); cm=np.array([t[0].mean(0) for t in T])
for k,v in enumerate(vs):
    R,U,D=[np.array(q,float)/np.linalg.norm(q) for q in D_[v]]; g.save(); g.rectangle(Z*k,0,Z,Z); g.clip(); g.translate(Z*(k+.5),Z*.5); f=Z/w
    for i in np.argsort(cm@D):
        P,n,c=T[i]
        if n@D<-.02: continue
        q=P-ce; a,b=q@R*f,-q@U*f; g.move_to(a[0],b[0]); [g.line_to(*t) for t in zip(a[1:],b[1:])]; g.close_path(); g.set_source_rgb(*(c*(.72+.28*max(0,n@(D+.6*U)/1.17)))); g.fill_preserve(); g.set_source_rgb(.08,.12,.35); g.set_line_width(1); g.stroke()
    g.restore()
s.write_to_png(out)
