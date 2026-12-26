# polygonal-anime-modeling / scripts/05_head_handbuilt/hairfix.py
# Origin: Leon (original file lk/hairfix.py).
# What: Tucks back hair behind the ears (points only).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P hairfix.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""tuck his back hair behind the ears, as on the full-body sheet: hair points only, skeleton, weights and paint untouched"""
import bpy,numpy as np,collections,sys
bpy.ops.wm.open_mainfile(filepath='leon_body.blend'); b=bpy.data.objects['part_body']; me=b.data; V=np.array([v.co[:] for v in me.vertices]); X0=.0037; pid=np.array([round(me.uv_layers[1].data[p.loop_start].uv.x) for p in me.polygons]); H=[i for i in np.nonzero(pid==42)[0]]
key={}; par={}
def fd(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for i in H:
    k=[tuple(np.round(V[v],4)) for v in me.polygons[i].vertices]
    for a in k: par.setdefault(a,a)
    for a in k[1:]: par[fd(a)]=fd(k[0])
C=collections.defaultdict(list)
for a in par: C[fd(a)].append(a)
C=sorted(C.values(),key=len,reverse=True)
for c in C[:14]: p=np.array(c); print(len(c),p.min(0).round(3),p.max(0).round(3))
ss=lambda a,b_,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b_-a),0,1))
Hv=sorted({v for i in H for v in me.polygons[i].vertices}); D=np.zeros_like(V)
for v in Hv:
    x,y,z=V[v]-np.array((X0,0,0)); ax=abs(x)
    if ax<.055 or y<-.0625: continue
    if z<1.695 and ax<.135:      # the back strands
        w=ss(1.695,1.672,z)*ss(1.49,1.585,z); t=np.clip((y+.052)/.150,0,1); D[v,1]=.050*(1-t)**1.2*w; D[v,0]=-np.sign(x)*.012*w*(1-t)*ss(.09,.11,ax)
for v in Hv:      # inner tips that stuck through the ear go inside the head
    x,y,z=V[v]-np.array((X0,0,0)); ax=abs(x)
    if .068<ax<.104 and -.0625<y<.012 and 1.540<z<1.6845: D[v,0]=np.sign(x)*(.067-ax)*ss(1.545,1.605,z)
V2=V+D
# what still touches the ear goes up (above it) or back and in (behind it)
from mathutils.bvhtree import BVHTree
Z=np.load('mesh.npz'); K=Z['K'][0]+np.array((X0,0,0)); EF=[tuple(map(int,f)) for f,g in zip(Z['F'],Z['G']) if g=='ear']; ET=BVHTree.FromPolygons([tuple(p) for p in K],EF,epsilon=.0022); hf=[tuple(me.polygons[i].vertices) for i in H]
kk=lambda v:tuple(np.round(V[v],4)); ids={}; wid={v:ids.setdefault(kk(v),len(ids)) for v in Hv}; nw=len(ids); P0=np.zeros((nw,3)); Dw=np.zeros((nw,3))
for v in Hv: P0[wid[v]]=V[v]; Dw[wid[v]]=V2[v]-V[v]
TF=[tuple(wid[v] for v in f) for f in hf]; nb=[set() for _ in range(nw)]
for f in TF:
    for a_,b_ in zip(f,f[1:]+f[:1]): nb[a_].add(b_); nb[b_].add(a_)
nr=lambda P:np.array([np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]) for f in TF]); N0=nr(P0); N0/=np.linalg.norm(N0,axis=1,keepdims=True)+1e-12
for it in range(400):
    P=P0+Dw; n=nr(P); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; fl=[i for i in np.nonzero((n*N0).sum(1)<.25)[0] if len(set(TF[i]))==len(TF[i])]; bad=sorted({b_ for _,b_ in ET.overlap(BVHTree.FromPolygons([tuple(p) for p in P],TF))})
    if it%50==0: print('pass',it,'turned hair faces',len(fl),'touching the ear',len(bad))
    if not fl and not bad: break
    S=sorted({v for i in fl for v in TF[i]}); Dn=Dw.copy()
    for v in S: Dn[v]=.5*Dw[v]+.5*np.mean([Dw[u] for u in nb[v]],axis=0)
    Dw=Dn
    for v in sorted({v for i in bad for v in TF[i]}):
        p=P0[v]+Dw[v]; s_=np.sign(p[0]-X0); ax=abs(p[0]-X0)
        Dw[v]+=np.array((0,.0022,0)) if (p[1]>.004 or (p[2]<1.655 and p[1]>-.012)) else np.array((0,0,.0016)) if p[2]>1.672 else np.array((-s_*.0020,0,0)) if ax<.092 else np.array((0,.0022,.0004))
print('end',it,'turned',len(fl),'touching',len(bad))
for v in Hv: V2[v]=V[v]+Dw[wid[v]]
D=V2-V; print('moved',(np.linalg.norm(D,axis=1)>1e-4).sum(),'max mm',(np.linalg.norm(D,axis=1).max()*1000).round(1)); me.vertices.foreach_set('co',V2.astype(np.float32).ravel())
nn=None; me.update(); bpy.ops.wm.save_as_mainfile(filepath='leon_body_ear.blend')
