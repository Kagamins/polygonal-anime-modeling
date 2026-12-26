# polygonal-anime-modeling / scripts/04_head_vroid/fit.py
# Origin: cast (original file cast/fit.py).
# What: Clears hair/helmet/ear guards from the new face.
# Local imports: cfgs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P fit.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""hair, helmet or ear guards cleared from the new face; what already lay under the old skin stays under -> hair.npz"""
import bpy,numpy as np,sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import *
from cfgs import D as DD
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath=DD+'head.blend'); me=bpy.data.objects['SM_Vicky_Head'].data; V=to_v(np.load(DD+'shape.npz')['K'][0]); face=[tuple(p.vertices) for p in me.polygons if me.materials[p.material_index].name in (('mat_skin','mat_suit') if c.get('fitneck') else ('mat_skin',))]; H=BVHTree.FromPolygons([tuple(v) for v in V],face)
bpy.ops.wm.open_mainfile(filepath=SRC); me=bpy.data.objects['part_body'].data; U=me.uv_layers[1].data if len(me.uv_layers)>1 else None; pid=np.array([round(U[p.loop_start].uv.x) if U else 0 for p in me.polygons]); W=np.array([v.co[:] for v in me.vertices]); FM0=facemask(me,pid); pv=lambda I:np.unique([v for p,k,f in zip(me.polygons,pid,FM0) if k in I and not f for v in p.vertices])
FM=facemask(me,pid); OF=[tuple(p.vertices) for p,k in zip(me.polygons,FM) if k]; OH=BVHTree.FromPolygons([tuple(v) for v in W],OF)
# which of the body's own skin would the new face cut through?
def sd(T,p,r):
    n=T.find_nearest(Vector(p),r)
    if n[0] is None: return None,None
    nr=np.array(n[1]); return float(np.dot(p-np.array(n[0]),nr)),nr
gap=c.get('gap',.0022); ids=pv(c['hair']); P=W[ids]; need=np.zeros((len(P),3)); raw=np.zeros(len(P)); ytop=c.get('ymax',Y0+.075)
for k,p in enumerate(P):
    if p[1]>ytop: continue
    s,nr=sd(H,p,.040)
    if s is None or s>=gap or abs(nr[2])>.85: continue
    so,_=sd(OH,p,.040); tgt=gap if so is None else min(gap,max(so,-.02)); q=tgt-s
    if q>.0004: raw[k]=q; h=np.array([nr[0],nr[1]*.6,0]); h/=np.linalg.norm(h)+1e-9; need[k]=h*min(.014,q)
m=np.linalg.norm(need,axis=1); T=cKDTree(P); D=need.copy(); r=c.get('soft',.013)
for k,nb in enumerate(T.query_ball_point(P,r*2.3)): nb=np.array(nb); w=np.exp(-(np.linalg.norm(P[nb]-P[k],axis=1)/r)**2); a=(w[:,None]*need[nb]).max(0)+(w[:,None]*need[nb]).min(0); D[k]=a if np.linalg.norm(a)>m[k] else need[k]
W2=W.copy(); W2[ids]=P+D; print('hair and gear',len(ids),'too close',(m>0).sum(),'most mm',(raw.max()*1000).round(1),'moved most mm',(np.linalg.norm(D,axis=1).max()*1000).round(1))
near=np.abs(W-B-(0,.04,.09)).max(1)<.22; hf=[q for p,k in zip(me.polygons,FM) if not k and near[p.vertices[0]] for q in ([p.vertices[0],p.vertices[i],p.vertices[i+1]] for i in range(1,len(p.vertices)-1))]
# the skin tone the character has now: middle of the lit face texels
im=[n.image for m_ in me.materials for n in m_.node_tree.nodes if n.type=='TEX_IMAGE' and n.outputs[0].links and 'olor' in n.outputs[0].links[0].to_socket.name]; im=im[0]; w,h=im.size; px=PX(im).reshape(h,w,-1)[...,:3]; uv=me.uv_layers[0].data; q=[]
for p,k in zip(me.polygons,pid):
    if k==c['fid'] and FM[p.index] and p.normal.y<-.3:
        u=np.mean([uv[l].uv[:] for l in p.loop_indices],0); z=p.center
        if abs(z.x-X0)<.055 and CHIN+.015<z.z<CHIN+.07: q.append(px[int(np.clip(u[1]*h,0,h-1)),int(np.clip(u[0]*w,0,w-1))])
q=np.array(q); L=q.mean(1); tone=np.median(q[(L>np.percentile(L,40))&(L<np.percentile(L,92))],0); print('skin tone now',tone.round(3).tolist())
# scalp and temples that would stick out of the hair or helmet go 4 mm under it
bvh=BVHTree.FromPolygons([tuple(v) for v in W2],hf); cc=to_v((0,.012,1.578)); sk_=sorted({v for f in face for v in f}); tk=np.zeros((len(V),3)); nt=0
for v in sk_:
    z=to_s(V[v])
    if z[2]<c.get('tuckz',1.560) or (z[1]<-.030 and z[2]<1.612 and abs(z[0])<.066): continue
    d=V[v]-cc; L_=np.linalg.norm(d); d/=L_; o=cc.copy(); far=0; pos=0.
    for _ in range(12):
        g=bvh.ray_cast(Vector(o),Vector(d),.40-pos)
        if g[0] is None: break
        pos+=g[3]+1e-5; far=pos; o=cc+d*pos
    if far>.05 and far-.0035<L_: tk[v]=d*(max(far-.0045,L_-.030)-L_); nt+=1
print('scalp points tucked',nt,'most mm',(np.linalg.norm(tk,axis=1).max()*1000).round(1))
np.savez(DD+'hair.npz',tuck=tk/K,v=W2,vs=to_s(W2),f=np.array(hf),ids=ids,tone=tone)
