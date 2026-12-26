# polygonal-anime-modeling / scripts/04_head_vroid/mask.py
# Origin: cast (original file cast/mask.py).
# What: Finds face skin by colour and place where it shares a part with hair or helmet.
# Local imports: cfgs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P mask.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""bodies whose face shares a part with hair or helmet: find the skin of the face by colour and place -> mask.npy (faces that go) + a picture of the choice"""
import bpy,numpy as np,sys,collections,cairocffi as C
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import *
from cfgs import D as DD
from mathutils.bvhtree import BVHTree
from mathutils import Vector
if 'split' not in c: sys.exit()
bpy.ops.wm.open_mainfile(filepath=DD+'head.blend'); me=bpy.data.objects['SM_Vicky_Head'].data; V=to_v(np.load(DD+'shape.npz')['K'][0]); H=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(p.vertices) for p in me.polygons if me.materials[p.material_index].name=='mat_skin'])
bpy.ops.wm.open_mainfile(filepath=SRC); me=bpy.data.objects['part_body'].data; U=me.uv_layers[1].data if len(me.uv_layers)>1 else None; pid=np.array([round(U[p.loop_start].uv.x) if U else 0 for p in me.polygons]); W=np.array([v.co[:] for v in me.vertices]); uv=me.uv_layers[0].data
im=[q.image for m_ in me.materials for q in m_.node_tree.nodes if q.type=='TEX_IMAGE' and q.outputs[0].links and 'olor' in q.outputs[0].links[0].to_socket.name][0]; w,h=im.size; px=PX(im).reshape(h,w,-1)[...,:3]
idx=np.array([p.index for p,k in zip(me.polygons,pid) if k in c['split'] and abs(p.center.x-X0)<.12 and CHIN-.12<p.center.z<CHIN+.22]); PV={i:tuple(me.polygons[i].vertices) for i in idx}; cen=np.array([me.polygons[i].center[:] for i in idx]); nrm=np.array([me.polygons[i].normal[:] for i in idx])
BW=np.array([(1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)]); col=[]
for i in idx:
    q=np.array([uv[l].uv[:] for l in me.polygons[i].loop_indices])[:3]; s=BW@q; col.append(np.median(px[np.clip((s[:,1]*h).astype(int),0,h-1),np.clip((s[:,0]*w).astype(int),0,w-1)],0))
col=np.array(col); T=BVHTree.FromPolygons([tuple(v) for v in W],[PV[i] for i in idx]); ref=[]
for x in (-.034,-.024,.024,.034):
    for z in (.040,.048,.056):
        g=T.ray_cast(Vector((X0+x*K,-2,CHIN+z*K)),Vector((0,1,0)))[2]
        if g is not None: ref.append(col[g])
ref=np.median(ref,0); ch=lambda q:q/(q.sum(-1,keepdims=True)+.12); dc=np.abs(ch(col)-ch(ref)).sum(1); lum=col.mean(1)/ref.mean(); skin=(dc<c.get('skin',.085))&(lum>.55)&(lum<1.35)
sd=[]
for p in cen: n_=H.find_nearest(Vector(p),.05); sd.append(np.dot(p-np.array(n_[0]),np.array(n_[1])) if n_[0] is not None else 9)
sd=np.array(sd); ys=cen[:,1]<Y0+c.get('back',.045); box=(np.abs(cen[:,0]-X0)<.070*K)&(cen[:,2]>CHIN+.010*K)&(cen[:,2]<CHIN+.118*K); m=skin&ys&(cen[:,2]>CHIN-.030); sat=(col.max(1)-col.min(1))/(col.max(1)+.01); m|=(lum>.95)&(sat<.16)&(np.abs(cen[:,0]-X0)<.070*K)&(cen[:,2]>CHIN+.060*K)&(cen[:,2]<CHIN+.140*K)&(np.abs(sd)<.022)&(nrm[:,1]<-.2)
# eyes, brows, mouth: whatever lies on the old face surface inside the eye-to-mouth box, reached from the skin without crossing a crease
E=collections.defaultdict(list)
for k,i in enumerate(idx):
    f=PV[i]; [E[frozenset(e)].append(k) for e in zip(f,f[1:]+f[:1])]
key=np.round(W,5); first={}; wm=np.array([first.setdefault(r.tobytes(),i) for i,r in enumerate(key)]); E=collections.defaultdict(list)
for k,i in enumerate(idx):
    f=[wm[v] for v in PV[i]]; [E[frozenset(e)].append(k) for e in zip(f,f[1:]+f[:1])]
nb=collections.defaultdict(set)
for v in E.values():
    for a in v: nb[a]|=set(v)-{a}
gear=c.get('gear'); gh=np.zeros(len(idx),bool)
for it in range(14):
    ad=[k for k in np.nonzero(~m&box&(np.abs(sd)<c.get('near',.016))&(nrm[:,1]<-.2))[0] if any(m[j] and nrm[j]@nrm[k]>.55 for j in nb[k])]
    if not ad: break
    m[ad]=True
# leftovers: small islands of other faces enclosed by the face go too; lone skin-coloured specks in the hair stay
def comps(sel):
    seen=set(); o=[]
    for s in np.nonzero(sel)[0]:
        if s in seen: continue
        st=[s]; seen.add(s); cc=[]
        while st:
            a=st.pop(); cc.append(a)
            for b in nb[a]:
                if sel[b] and b not in seen: seen.add(b); st.append(b)
        o.append(cc)
    return o
cs=comps(m); big=max(cs,key=len); m[:]=False; m[big]=True
for cc in cs:
    if cc is not big and (np.abs(sd[cc])<.014).all() and box[cc].mean()>.6: m[cc]=True
for cc in comps(~m):
    if len(cc)<c.get('isl',40) and box[cc].all() and (sd[cc]<.016).all(): m[cc]=True
hr=np.median(col[~m&~skin],0); dh=np.abs(ch(col)-ch(hr)).sum(1); fl=~m&(np.abs(cen[:,0]-X0)<.066*K)&(cen[:,2]>CHIN+.004*K)&(cen[:,2]<CHIN+.130*K)&(np.abs(sd)<.013)&(nrm[:,1]<-.1)&((dh>c.get('hd',.16))|skin); fl|=c.get('pale',False)&(~m)&(lum>.72)&(np.abs(cen[:,0]-X0)<.078*K)&(cen[:,2]>CHIN+.05*K)&(cen[:,2]<CHIN+.135*K)&(np.abs(sd)<.016); fl&=c.get('odd',True); m|=fl; print('odd pieces in front of the face',fl.sum(),'hair ref',hr.round(2))
if 'maskx' in c: m&=np.abs(cen[:,0]-X0)<c['maskx']
dg=0
for it in range(3 if c.get('dangle',True) else 0):
    q_=[k for k in np.nonzero(~m)[0] if abs(cen[k,0]-X0)<.085*K and CHIN<cen[k,2]<CHIN+.17*K and cen[k,1]<Y0+.03 and len(nb[k])>=2 and sum(not m[j] for j in nb[k])<=len(nb[k])-2 and abs(sd[k])<.035]
    m[q_]=True; dg+=len(q_)
print('dangling triangles removed',dg)
M=np.zeros(len(pid),bool); M[idx[m]]=True; np.save(DD+'mask.npy',M); print('face triangles found',m.sum(),'skin ref',ref.round(2),'islands',len(cs))
Z=700; s=C.ImageSurface(C.FORMAT_RGB24,Z*3,Z); g=C.Context(s); g.set_source_rgb(.6,.7,.9); g.paint(); W_=.30; ct=np.array((X0,Y0+.04,CHIN+.085)); allf=[(p.index,tuple(p.vertices)) for p in me.polygons if (np.abs(W[list(p.vertices)].mean(0)-ct)<.2).all()]; cm={i:q for i,q in zip(idx,col)}
for k,(R,dr,hide) in enumerate((((1,0,0),(0,-1,0),0),((1,0,0),(0,-1,0),1),((0,1,0),(1,0,0),1))):
    R=np.array(R,float); dr=np.array(dr,float); g.save(); g.rectangle(Z*k,0,Z-4,Z); g.clip(); g.translate(Z*k+Z/2,Z/2)
    for i,f in sorted(allf,key=lambda t:W[list(t[1])].mean(0)@dr):
        p=W[list(f)]-ct; nr=np.cross(p[1]-p[0],p[2]-p[0]); nr/=np.linalg.norm(nr)+1e-12
        if nr@dr<0 or (hide and M[i]): continue
        x,y=p@R*Z/W_,-p[:,2]*Z/W_; g.move_to(x[0],y[0]); [g.line_to(a,b) for a,b in zip(x[1:],y[1:])]; g.close_path(); q=cm.get(i,np.array((.5,.5,.5)))*(.6+.4*(nr@dr)); g.set_source_rgb(*q); g.fill_preserve(); g.set_source_rgba(*((1,0,0,.8) if M[i] else (0,0,0,.15))); g.set_line_width(.8); g.stroke()
    g.restore()
s.write_to_png(DD+'mask.png')
