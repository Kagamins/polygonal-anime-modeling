# polygonal-anime-modeling / scripts/02_body_cage/reduce_pictures.py
# Origin: 17 Dec (original file reduce/pic.py).
# What: Pictures of the reduction templates.
# Local imports: red, tube (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/body2, work/reduce, work/reduce/reduce.png
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P reduce_pictures.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import sys; sys.path[:0]=['work/body2','work/reduce']
import numpy as np,cairocffi as C
from reduce_templates import T
from reduce_tube_test import tube,catmull
NM=[('4 to 2','all quads: use this to halve loops'),('3 to 1','all quads: fastest drop'),('5 to 3','all quads: gentle drop'),('3 to 2, row leaves left','all quads, but one row runs out at the side'),('2 to 1, triangle','three triangles: when 4 to 2 does not fit')]
W,H=1500,1010; s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); c.set_source_rgb(1,1,1); c.paint(); c.select_font_face('DejaVu Sans')
def tx(x,y,t,z,col=(.1,.1,.12),b=0):
    c.select_font_face('DejaVu Sans',0,b); c.set_font_size(z); c.set_source_rgb(*col); e=c.text_extents(t); c.move_to(x-e[2]/2-e[0],y); c.show_text(t)
def wrap(x,y,t,z,w):
    l=''; 
    for q in t.split():
        if len(l+q)>w: tx(x,y,l.strip(),z,(.35,.35,.4)); y+=z*1.35; l=''
        l+=q+' '
    tx(x,y,l.strip(),z,(.35,.35,.4))
def poly(q,fill):
    c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path(); c.set_source_rgb(*fill); c.fill_preserve(); c.set_source_rgb(.2,.2,.25); c.set_line_width(2); c.stroke()
for i,(k,d) in enumerate(NM):
    x0=40+i*292; w=250; tx(x0+w/2,48,k.split(',')[0],30,b=1); t=T[k]; nt=sum(abs(p[1]-1)<1e-9 for p in t['p'].values())-1; nb=sum(abs(p[1])<1e-9 for p in t['p'].values())-1; X=lambda p:(x0+p[0]*w,170+(1-p[1])*190)
    for a in range(nt): poly([(x0+a/nt*w,70),(x0+(a+1)/nt*w,70),(x0+(a+1)/nt*w,170),(x0+a/nt*w,170)],(.93,.94,.96))
    for a in range(nb): poly([(x0+a/nb*w,360),(x0+(a+1)/nb*w,360),(x0+(a+1)/nb*w,460),(x0+a/nb*w,460)],(.93,.94,.96))
    for f in t['f']: q=f.split(); poly([X(t['p'][n]) for n in q],(.62,.82,.72) if len(q)==4 else (.98,.75,.55))
    wrap(x0+w/2,494,d,17,27)
# limbs
L=np.array([.35,-.45,.82]); L/=np.linalg.norm(L)
for i,(nm,reps,t) in enumerate((('4 to 2',6,'24 loops to 12 with 4 to 2, smoothed'),('3 to 1',8,'24 loops to 8 with 3 to 1, smoothed'),('2 to 1, triangle',12,'24 loops to 12 with triangles, smoothed'))):
    V,F=tube(nm,reps,up=3,dn=3); Xm,G=catmull(len(V),F); S=Xm@V; cx=260+i*490; cy=790; a=.35
    R=np.array([[0,1,0],[1,0,0],[0,0,1]])@np.eye(3); P=S@R.T; P=np.stack([P[:,0],P[:,1]*np.cos(a)+P[:,2]*np.sin(a),-P[:,1]*np.sin(a)+P[:,2]*np.cos(a)],1)
    Q=[]
    for f in G:
        q=P[f]; n=np.cross(q[2]-q[0],q[3]-q[1]); n/=np.linalg.norm(n)+1e-9; n=n if n@np.array([0,0,1])*1>0 else n; o=q.mean(0)-P.mean(0); n=n*np.sign(n[0]*o[0]+n[2]*q.mean(0)[2]+1e-9)
        if n[2]>0: Q.append((q[:,2].mean(),q,max(0,n@L)))
    for z,q,l in sorted(Q,key=lambda e:e[0]):
        g=.45+.5*l; c.move_to(cx+q[0][0]*98,cy-q[0][1]*98); [c.line_to(cx+p[0]*98,cy-p[1]*98) for p in q[1:]]; c.close_path(); c.set_source_rgb(g*.95,g*.97,g); c.fill_preserve(); c.set_line_width(.8); c.set_source_rgb(g*.72,g*.74,g*.78); c.stroke()
    tx(cx,990,t,19)
s.write_to_png('work/reduce/reduce.png')
