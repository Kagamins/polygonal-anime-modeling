# polygonal-anime-modeling / scripts/01_study/flowview.py
# Origin: Solia v3 (original file sol5/flowview.py).
# What: Side and 3/4 edge flow of three heads lined up by chin and eye.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P flowview.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""side and 3/4 edge flow of three heads, lined up by chin and eye height. flowview.py out.png a.blend b.blend c.blend (landmarks: see loops.py)"""
import sys,numpy as np,cairocffi as C,re,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'loops.py')).read(); exec(src[:src.index('for w in sys.argv[1:]')])
Z0=930; H=sys.argv[2:]; s=C.ImageSurface(C.FORMAT_RGB24,Z0*3,Z0*2); g=C.Context(s); g.set_source_rgb(1,1,1); g.paint()
for j,w in enumerate(H):
    bm,P=head(w); k=P['s']; bm.normal_update(); T=[(np.array([((v.co.x)/k,(v.co.y-P['y0'])/k-.068,(v.co.z-P['chin'])/k+1.4655) for v in f.verts]),np.array(f.normal)) for f in bm.faces]
    T=[t for t in T if t[0][:,2].min()>1.425 and t[0][:,2].max()<1.66 and t[0][:,0].max()>-.03]
    for r,(R,U,D) in enumerate((((0,1,0),(0,0,1),(1,0,0)),((.80,.60,0),(0,0,1),(.60,-.80,0)))):
        R,U,D=[np.array(q,float) for q in (R,U,D)]; ce=np.array((.0,.012,1.527)) if r==0 else np.array((.02,-.02,1.527)); f=Z0/.185; g.save(); g.rectangle(Z0*j,Z0*r,Z0-6,Z0-6); g.clip(); g.translate(Z0*(j+.5),Z0*(r+.5))
        for p,n in sorted(T,key=lambda t:t[0].mean(0)@D):
            if n@D<-.02: continue
            q=p-ce; a,b=q@R*f,-q@U*f; g.move_to(a[0],b[0]); [g.line_to(*t) for t in zip(a[1:],b[1:])]; g.close_path(); t=.74+.24*max(0,n@(D+.5*U)/1.12); g.set_source_rgb(t,t,t); g.fill_preserve(); g.set_source_rgb(.08,.12,.4); g.set_line_width(1.3); g.stroke()
        g.restore()
s.write_to_png(sys.argv[1])
