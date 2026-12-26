# polygonal-anime-modeling / scripts/01_study/eyedepth.py
# Origin: Solia face fix (original file mix/eyedepth.py).
# What: Skin depth behind the nose bridge over the eye region, in mm (socket table).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P eyedepth.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""depth of the skin behind the nose bridge, in mm, over the eye region: rows = height, columns = distance from the middle"""
import sys,numpy as np
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'loops.py')).read(); exec(src[:src.index('for w in sys.argv[1:]')])
xs=[0,.004,.008,.012,.016,.020,.024,.030,.036,.042,.048,.054,.060,.066,.072]; zs=[1.596,1.588,1.580,1.574,1.568,1.562,1.556,1.550,1.544,1.538,1.532,1.526,1.518]
for w in sys.argv[1:]:
    bm,P=head(w); T=BVHTree.FromBMesh(bm); s=P['s']; D=[]
    for z in zs:
        r=[]
        for x in xs: h=T.ray_cast(Vector((x*s,-1,P['chin']+(z-1.4655)*s)),Vector((0,1,0))); r.append(np.nan if h[0] is None else ((h[0].y-P['y0'])/s-.068)*1000)
        D.append(r)
    D=np.array(D); b=D[7,0]; print('==',w.split('/')[-1],'bridge y at 1.550: %.1f'%b); print('  z\\x  '+' '.join(f'{x*1000:5.0f}' for x in xs))
    for z,r in zip(zs,D): print(f' {z:.3f} '+' '.join('    .' if np.isnan(v) else f'{v-b:5.1f}' for v in r))
