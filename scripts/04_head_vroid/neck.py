# polygonal-anime-modeling / scripts/04_head_vroid/neck.py
# Origin: cast (original file cast/neck.py).
# What: VRoid face + nape patch + collar welded to the jaw seam in every expression.
# Local imports: cfgs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast, work/vk/base.blend
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P neck.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""base.blend -> head.blend: the VRoid face untouched, plus a small nape patch (skin) and Solia's black turtleneck, welded to the jaw seam in every expression"""
import bpy, numpy as np, collections, sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import *
from cfgs import D as DD
c_=c
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath='work/vk/base.blend'); o=bpy.data.objects['SM_Vicky_Head']; m=o.data; N=len(m.vertices)
KN=[k.name for k in m.shape_keys.key_blocks]; K=[]
for k in m.shape_keys.key_blocks: a=np.empty(N*3); k.data.foreach_get('co',a); K.append(a.reshape(-1,3))
mats=[x.name for x in m.materials]; uvl=m.uv_layers[0].data; F=[]; MI=[]; UV=[]
for p in m.polygons:
    if mats[p.material_index]=='mat_suit': continue
    F.append(list(p.vertices)); MI.append(mats[p.material_index]); UV.append([tuple(uvl[l].uv) for l in p.loop_indices])
B=K[0]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
E_=np.array([(a,b) for f,n in zip(F,MI) if n=='mat_skin' for a,b in zip(f,f[1:]+f[:1])]); lab=connected_components(coo_matrix((np.ones(len(E_)),E_.T),shape=(N,N)))[1]; main=lab[min((v for v in E_.ravel()),key=lambda v:np.linalg.norm(K[0][v]-(0,-.08,1.52)))]
kp=[c_['ears'] or not(n=='mat_skin' and lab[f[0]]!=main) for f,n in zip(F,MI)]; print('ear faces left out, hidden',kp.count(False)); F=[f for f,k in zip(F,kp) if k]; MI=[f for f,k in zip(MI,kp) if k]; UV=[f for f,k in zip(UV,kp) if k]
if c_.get('earflat',1)<1:      # ears lie closer to the head, so the hair covers them
    ev=sorted({v for f,n in zip(F,MI) if n=='mat_skin' and lab[f[0]]!=main for v in f}); x=B[ev,0]; q=np.abs(x); w=np.clip((B[ev,1]-.000)/.018,0,1); dx=np.sign(x)*(np.minimum(q,c_.get('earbase',.083)+(q-c_.get('earbase',.083))*c_['earflat'])-q)*w; print('ears laid flatter, most mm',(np.abs(dx).max()*1000).round(1))
    for k in K: k[ev,0]+=dx
S=sorted({v for f,n in zip(F,MI) if n=='mat_skin' for v in f}); key=np.round(np.concatenate([k[S] for k in K],1),5); first={}; mp={}
for s,r in zip(S,key): mp[s]=first.setdefault(r.tobytes(),s)
F=[[mp.get(v,v) for v in f] for f in F]; print('ear seams welded',len(S)-len(first))
ec=collections.Counter(); 
for f,n in zip(F,MI):
    if n=='mat_skin':
        for a,b in zip(f,f[1:]+f[:1]): ec[frozenset((a,b))]+=1
adj=collections.defaultdict(list)
for e,c in ec.items():
    if c==1: a,b=e; adj[a].append(b); adj[b].append(a)
start=min((v for v in adj if abs(B[v,0])<1e-4 and B[v,2]<1.48),key=lambda v:B[v,2])
def walk(sg):
    c=[start]; nx=[v for v in adj[start] if B[v,0]*sg>0][0]; pr=start
    while True:
        c.append(nx); q=[v for v in adj[nx] if v!=pr]; pr=nx; nx=max(q,key=lambda v:B[v,1]) if q else None
        if nx is None or B[pr,2]>1.5185 or len(c)>60: return c
R,L=walk(1),walk(-1); print('seam',len(R),len(L),B[R].round(4).tolist()[::3],B[R[-1]].round(4)); assert len(R)==len(L)
ka=min(range(len(R)),key=lambda i:abs(B[R[i],2]-1.4905)); kb=len(R)-1        # collar leaves the jaw at ka; the patch runs on to kb behind the ear
X=[]; add=lambda p:(X.append(np.array(p,float)),N+len(X)-1)[1]; newF=[]; newM=[]; newU=[]
def cr(pts,n):      # even points along a smooth curve
    P=np.array(pts,float); from scipy.interpolate import PchipInterpolator as I; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,t[-1],n); return np.stack([I(t,P[:,i])(u) for i in range(3)],1)
def side(ch,sg,cen):
    g=lambda p:(p[0]*sg,p[1],p[2]); a=ch[ka]; T=ch[ka:]+[]; nT=4; A=B[a]*[sg,1,1]; E=B[ch[kb]]*[sg,1,1]
    top=cr([E,(.0570,.0440,1.5240),(.0370,.0700,1.5280),(0,.0820,1.5300)],nT+1); T+= [add(g(p)) for p in top[1:-1]]+[cen['t']]; n=len(T)-1
    low=cr([A,(.0440,.0180,1.4880),(.0405,.0420,1.4850),(.0240,.0610,1.4840),(0,.0675,1.4840)],n+1); C=[a]+[add(g(p)) for p in low[1:-1]]+[cen['c']]
    M=[a]+[add(g((np.array(low[j])+(np.array(top[j-(n-nT)]) if j>=n-nT else B[T[j]]*[sg,1,1]))/2+np.array((0,.002,0)))) for j in range(1,n)]+[cen['m']]
    for Q,W in ((C,M),(M,T)):
        for j in range(n): f=[Q[j],Q[j+1],W[j+1],W[j]]; f=[v for i,v in enumerate(f) if v not in f[:i]]; newF.append(f if sg>0 else f[::-1]); newM.append('mat_suit' if c_.get('nape') else 'mat_skin'); newU.extend([0] if c_.get('nape') else [])
    ring=ch[:ka]+C; rows=[ring]; nr=6; P0=np.array([(X[v-N] if v>=N else B[v]) for v in ring]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P0,axis=0),axis=1))]; th=np.pi*s/s[-1]; nk=c_['neck']; bot=to_s(np.stack([X0+sg*nk[0]*np.sin(th),nk[1]-nk[2]*np.cos(th),np.full(len(th),nk[3])],1))
    for r in range(1,nr+1):
        t=r/nr; wy=1-(1-t)**2.2; P=np.stack([P0[:,0]*(1-wy)+bot[:,0]*wy,P0[:,1]*(1-wy)+bot[:,1]*wy,P0[:,2]*(1-t)+bot[:,2]*t],1); row=[]
        for j,p in enumerate(P): row.append(cen['r'].setdefault((r,j),add(p)) if j in (0,len(P)-1) and (r,j) not in cen['r'] else cen['r'][(r,j)] if (r,j) in cen['r'] else add(p))
        rows.append(row)
    for ri,(a_,b_) in enumerate(zip(rows,rows[1:])):
        for j in range(len(ring)-1): f=[b_[j],b_[j+1],a_[j+1],a_[j]]; newF.append(f if sg>0 else f[::-1]); newM.append('mat_suit'); newU.append(ri)
cen=dict(t=add((0,.0820,1.5300)),c=add((0,.0675,1.4840)),m=add((0,.0768,1.5070)),r={}); side(R,1,cen); side(L,-1,cen)
# the closed mouth has a 0.6 mm slit that shows the teeth as a white line: the two lip edges meet in the middle, and let go as soon as it opens
slit=[v for v in adj if abs(B[v,0])<.02 and 1.494<B[v,2]<1.499 and B[v,1]<-.06]; zm=B[slit,2].mean(); upv=[v for v in slit if B[v,2]>=zm]; lov=[v for v in slit if B[v,2]<zm]; print('lip edge points',len(upv),len(lov))
tk=cKDTree(B[lov][:,:1]); pr=tk.query(B[upv][:,:1])[1]; tk2=cKDTree(B[upv][:,:1]); pr2=tk2.query(B[lov][:,:1])[1]
for k in K:
    nz={}
    for v,j in zip(upv,pr): g=k[v,2]-k[lov[j],2]; nz[v]=k[v,2]-max(0,g)/2*max(0,1-max(0,g-.0007)/.002)-.00004*(g<.0027)
    for v,j in zip(lov,pr2): g=k[upv[j],2]-k[v,2]; nz[v]=k[v,2]+max(0,g)/2*max(0,1-max(0,g-.0007)/.002)+.00004*(g<.0027)
    for v,q in nz.items(): k[v,2]=q
# brows ride 1.2 mm in front of the skin in every expression (in some they sank into the forehead)
from mathutils.bvhtree import BVHTree
from mathutils import Vector
br=sorted({v for f,m_ in zip(F,MI) if m_=='mat_brow' for v in f}); sf_=[f for f,m_ in zip(F,MI) if m_=='mat_skin']; worst={}
for nm,k in zip(KN,K):
    T=BVHTree.FromPolygons([tuple(v) for v in k],sf_); d=0
    for v in br:
        hh=T.ray_cast(Vector((k[v,0],-1,k[v,2])),Vector((0,1,0)))[0]
        if hh is not None: q=min(k[v,1],hh.y-.0012); d=max(d,k[v,1]-q); k[v,1]=q
    if d>.0015: worst[nm]=round(d*1000,1)
print('brows lifted, mm',worst)
X=np.array(X); V0=np.vstack([B,X])
qi=iter(newU)
for f,n in zip(newF,newM): F.append(f); MI.append(n); UV.append([(.235+.02*(i%2),.018+.01*(i//2)) for i in range(len(f))] if n=='mat_skin' else [((next(qi) if i==0 else 0)+.5,.5) for i in range(len(f))])
used=sorted({v for f in F for v in f}); re={v:i for i,v in enumerate(used)}; F=[[re[v] for v in f] for f in F]; ML=['mat_skin','mat_eyes','mat_iris','mat_highlight','mat_brow','mat_lash','mat_mouth','mat_suit']
me=bpy.data.meshes.new('SM_Vicky_Head'); me.from_pydata(V0[used].tolist(),[],F); byn={x.name:x for x in m.materials}; [me.materials.append(byn[n]) for n in ML]; me.polygons.foreach_set('material_index',[ML.index(n) for n in MI]); me.polygons.foreach_set('use_smooth',[True]*len(F))
ul=me.uv_layers.new(name='UVMap').data; i=0
for p,u in zip(me.polygons,UV):
    assert p.loop_start==i; 
    for q in u: ul[i].uv=q; i+=1
h=bpy.data.objects.new('SM_Vicky_Head_',me); bpy.context.scene.collection.objects.link(h); bpy.data.objects.remove(o); h.name='SM_Vicky_Head'; h.shape_key_add(name='Basis')
for n,k in zip(KN[1:],K[1:]): s=h.shape_key_add(name=n,from_mix=False); s.data.foreach_set('co',np.vstack([k,X])[used].ravel()); s.value=0
import bmesh; bm=bmesh.new(); bm.from_mesh(me); print('HEAD',len(me.vertices),'quads',sum(len(f.verts)==4 for f in bm.faces),'tris',sum(len(f.verts)==3 for f in bm.faces),'=',sum(len(f.verts)-2 for f in bm.faces),'edges>2',sum(len(e.link_faces)>2 for e in bm.edges),'zero area',sum(f.calc_area()<1e-12 for f in bm.faces),'bad winding',sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous),'keys',len(me.shape_keys.key_blocks))
bpy.ops.wm.save_as_mainfile(filepath=DD+'head.blend')
