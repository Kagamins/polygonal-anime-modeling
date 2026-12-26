# polygonal-anime-modeling / scripts/01_study/loops.py
# Origin: Solia v2 (original file sol5/loops.py).
# What: Counts quads crossed on the same paths over two heads (loop-count table).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P loops.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""count the quads crossed on the same paths over two heads. loops.py a.blend b.blend (landmarks in a.json, b.json)"""
import bpy,bmesh,sys,os,json,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def head(w):
    """w = file.blend. Beside it file.json: object, chin, bridge (heights in m), s (scale to a 1.75 m body), y0 (depth of the head axis), skip (material names)"""
    P=json.load(open(os.path.splitext(w)[0]+'.json')); bpy.ops.wm.open_mainfile(filepath=w); o=bpy.data.objects[P['object']]; bm=bmesh.new(); bm.from_mesh(o.data); nm=[m.name for m in o.data.materials]
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if nm and nm[f.material_index] in P.get('skip',())],context='FACES'); return bm,P
def walk(T,pts):
    """pts: list of (origin, direction) rays; count face changes"""
    last=None; n=0
    for o,d in pts:
        h=T.ray_cast(Vector(o),Vector(d)); 
        if h[0] is None: continue
        if h[2]!=last: n+=1; last=h[2]
    return n
for w in sys.argv[1:]:
    bm,P=head(w); T=BVHTree.FromBMesh(bm); s=P['s']; Z=lambda z:P['chin']+(z-1.4655)*s; Y=lambda y:P['y0']+(y+.068)*s; X=lambda x:x*s; L=lambda a,b,n=900:np.linspace(a,b,n)
    F=lambda x,z:((X(x),-1,Z(z)),(0,1,0)); Sd=lambda y,z:((1,Y(y),Z(z)),(-1,0,0))
    print('==',w.split('/')[-1]); R={}
    R['under the eye, lid to jaw (pupil line)']=walk(T,[F(.0402,z) for z in L(1.5365,1.4885)])
    R['centre: brow level to nose tip']=walk(T,[F(.0015,z) for z in L(1.570,1.5305)]); R['centre: nose tip to upper lip']=walk(T,[F(.0015,z) for z in L(1.5290,1.5025)]); R['centre: lower lip to chin']=walk(T,[F(.0015,z) for z in L(1.4965,1.4700)])
    R['across: nose ridge to inner eye, bridge height']=walk(T,[F(x,1.552) for x in L(.0003,.0185)]); R['across: nose tip to cheek below pupil']=walk(T,[F(x,1.526) for x in L(.0003,.040)])
    R['side: outer eye to ear, eye height']=walk(T,[Sd(y,1.552) for y in L(-.030,.024)]); R['side: mouth height, cheek to jaw back']=walk(T,[Sd(y,1.503) for y in L(-.040,.012)])
    R['side: brow level to jaw, half way to the ear']=walk(T,[Sd(0.0,z) for z in L(1.580,1.490)]); R['side: brow level to jaw, just before the ear']=walk(T,[Sd(.016,z) for z in L(1.580,1.500)])
    R['neck: jaw to collar at the side']=walk(T,[Sd(.040,z) for z in L(1.500,1.442)]); R['neck: front to back, half way down']=walk(T,[Sd(y,1.462) for y in L(.006,.070)])
    for k,v in R.items(): print(f'  {v:3d}  {k}')
