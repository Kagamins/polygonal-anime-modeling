# polygonal-anime-modeling / scripts/01_study/slope.py
# Origin: Solia v3 (original file sol5/slope.py).
# What: Mean slope of the cheek-to-ear rows by height (side-view flow check).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P slope.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""how level the rows on the side of the face are: mean slope of the near-horizontal edges between cheek and ear, by height. slope.py head ..."""
import sys,numpy as np,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'loops.py')).read(); exec(src[:src.index('for w in sys.argv[1:]')])
for w in sys.argv[1:]:
    bm,P=head(w); k=P['s']; out={}
    for e in bm.edges:
        a,b=[np.array((v.co.x/k,(v.co.y-P['y0'])/k-.068,(v.co.z-P['chin'])/k+1.4655)) for v in e.verts]; m=(a+b)/2; d=b-a; d=d if d[1]>0 else -d
        if len(e.link_faces)<2 or m[0]<.03 or not -.028<m[1]<.018 or not 1.49<m[2]<1.57: continue
        s=np.degrees(np.arctan2(d[2],d[1]))
        if abs(s)<45: out.setdefault(int((m[2]-1.49)/.02),[]).append((s,np.hypot(d[1],d[2])))
    print(w.split('/')[-1],{f'{1.49+.02*i:.2f}-{1.51+.02*i:.2f}':round(float(np.average([s for s,_ in v],weights=[l for _,l in v])),1) for i,v in sorted(out.items())})
