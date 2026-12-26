# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_helmet_cut.py
# Origin: cast (original file hb/cut.py).
# What: Cuts the drawn opening into an old helmet shell, drops painted face and glass, keeps the glass surface for the new lens.
# Local imports: importlib, matplotlib, tint (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/hb/b_
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_helmet_cut.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""open the helmet: cut the drawn opening into the old shell, drop the painted face and glass, keep the glass surface as numbers for the new lens"""
import os,sys; n=sys.argv[1]; os.environ['CH']=n; import bpy,bmesh,numpy as np; from cast_part_map import load; from cast_specs import r as R; from cast_lens_spec import G; from mathutils import Vector; from mathutils.bvhtree import BVHTree
g=G[n]; ez,ds=R['ez'],R['ds']; U=ds/150; X0=.0037; o,V,F,pid,UV,C,hz=load(n); me=o.data; o.name='part_body'; me.name='part_body'; o.shape_key_clear() if me.shape_keys else None
full=lambda L:np.array([(x,z) for x,z in L]+[(-x,z) for x,z in L[::-1] if x>0],float)
T=BVHTree.FromPolygons([tuple(v) for v in V],F); front=lambda x,z:(lambda h:h.y if h else np.nan)(T.ray_cast(Vector((x*U+X0,-3,ez+z*U)),Vector((0,1,0)))[0])
d={}; 
if g['lens']:      # smooth glass through the old one
    sel=[f for f,p in zip(F,pid) if p in g['parts']] if g['parts'] else F; TL=BVHTree.FromPolygons([tuple(v) for v in V],sel); L=full(g['lens']); pts=[]
    import matplotlib.path as mp; path=mp.Path(L*.93)
    for x in np.arange(-145,146,8):
        for z in np.arange(-100,90,6):
            if path.contains_point((x,z)):
                h=TL.ray_cast(Vector((x*U+X0,-3,ez+z*U)),Vector((0,1,0)))[0]
                if h: pts.append((x,z,h.y))
    P=np.array(pts); A=lambda x,z:np.stack([np.ones_like(x),(x/100)**2,(x/100)**4,z/100,(z/100)**2,(x/100)**2*z/100],-1); w=np.ones(len(P))
    for _ in range(6): cf=np.linalg.lstsq(A(P[:,0],P[:,1])*w[:,None],P[:,2]*w,rcond=None)[0]; e=P[:,2]-A(P[:,0],P[:,1])@cf; w=1/(1+(e/(6*U*1))**2)
    d['lens']=cf; print(n,'glass samples',len(P),'fit off mm',(np.abs(e).mean()*1e3).round(2))
# depth of the face: upper lip and chin of the old one
import importlib; ys=[]
mo,ch=-R['m']*150,-R['R']*150
for z in ((mo+14,mo-6,mo-22) if n not in ('crowd_heavy',) else (-72,-85)):
    y=[front(x,z) for x in (-18,0,18)]; ys.append((z,np.nanmedian(y)))
base=np.load('base_mk2.npz'); b2=np.load('base_lk.npz'); d['ys']=np.array(ys)
gn=[v.name for v in o.vertex_groups]; bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.active; uv2=bm.loops.layers.uv[1] if len(bm.loops.layers.uv)>1 else None; pf=lambda f:round(f.loops[0][uv2].uv.x) if uv2 else 0
old=[v for v in bm.verts if abs(v.co.x-X0)<.07 and ez+(ch-70)*U<v.co.z<ez+(ch+10)*U]; np.savez(f'm_{n}_neck.npz',P=np.array([v.co[:] for v in old]),W=np.array([[v[dl].get(i,0) for i in range(len(gn))] for v in old]),names=gn)
kill=[f for f in bm.faces if pf(f) in g['parts']]; bmesh.ops.delete(bm,geom=kill,context='FACES')
yb=float(np.nanmedian([y for _,y in ys])); 
def inside(L):
    import matplotlib.path as mp; return mp.Path(L).contains_points
brim=lambda f:n=='crowd_mechanic' and pf(f)!=2
def opening(L,ymax):
    L=full(L); m=len(L)
    for i in range(m):
        a,b=L[i],L[(i+1)%m]; t=b-a; l=np.linalg.norm(t); 
        if l<1e-6: continue
        t/=l; lo=np.minimum(a,b)-6; hi=np.maximum(a,b)+6; w2=lambda p:Vector((p[0]*U+X0,0,ez+p[1]*U)); fs=[]
        for f in bm.faces:
            c=[v.co for v in f.verts]; x=[(p.x-X0)/U for p in c]; z=[(p.z-ez)/U for p in c]
            if max(x)<lo[0] or min(x)>hi[0] or max(z)<lo[1] or min(z)>hi[1] or f.calc_center_median().y>ymax or f.normal.y>.25 or brim(f): continue
            fs.append(f)
        ge=list({e for f in fs for e in f.edges}|{v for f in fs for v in f.verts}|set(fs)); bmesh.ops.bisect_plane(bm,geom=ge,plane_co=w2(a),plane_no=Vector((-t[1],0,t[0])),dist=1e-6)
    inn=inside(L); fs=[f for f in bm.faces if f.calc_center_median().y<ymax and f.normal.y<.35 and abs(f.calc_center_median().x)<.25]; q=np.array([((f.calc_center_median().x-X0)/U,(f.calc_center_median().z-ez)/U) for f in fs]); k=inn(q) if len(q) else []
    return [f for f,i in zip(fs,k) if i and not brim(f)]
import matplotlib; matplotlib.use('Agg')
if g['face']:
    D=opening(g['face'],yb+105*U)
    if 'skin' in g:      # hair hangs in the opening: only skin goes above this height
        im=[q.image for m_ in me.materials for q in m_.node_tree.nodes if q.type=='TEX_IMAGE'][0]; a=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],-1)[...,:3]; uv=bm.loops.layers.uv[0]
        def skin(f): u=np.mean([l[uv].uv[:] for l in f.loops],0)%1; c=a[int(u[1]*im.size[1])%im.size[1],int(u[0]*im.size[0])%im.size[0]]; return c[0]>.62 and c[0]>c[2]*1.12
        D=[f for f in D if (f.calc_center_median().z-ez)/U<g['skin'] or skin(f)]; D=[f for f in D if skin(f) or f.calc_center_median().y>yb-30*U]
    print(n,'faces cut out',len(D)); bmesh.ops.delete(bm,geom=D,context='FACES')
# old skin round the opening goes too: the new head brings its own
im=[q.image for m_ in me.materials for q in m_.node_tree.nodes if q.type=='TEX_IMAGE'][0]; a=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],-1)[...,:3]; uv=bm.loops.layers.uv[0]
def col(f): u=np.mean([l[uv].uv[:] for l in f.loops],0)%1; return a[int(u[1]*im.size[1])%im.size[1],int(u[0]*im.size[0])%im.size[0]]
def isskin(c): return c[0]>.45 and .45<c[2]/c[0]<.86 and .58<c[1]/c[0]<.90 and c[0]>c[1]*1.10
def allskin(f):      # a face that is only partly skin stays and is repainted, so the edge of the shell keeps its shape
    u=[np.array(l[uv].uv[:]) for l in f.loops]; m=np.mean(u,0); k=[isskin(a[int((q%1)[1]*im.size[1])%im.size[1],int((q%1)[0]*im.size[0])%im.size[0]]) for q in [m]+[m+(p-m)*.75 for p in u]]
    return all(k) if n in ('crowd_elder','crowd_mechanic','cast_monk','npc_sensei','crowd_tech') else k[0]
S=[f for f in bm.faces if abs((f.calc_center_median().x-X0)/U)<165 and ch-70<(f.calc_center_median().z-ez)/U<(max(z_ for _,z_ in g['face'])+2 if g['face'] else 60) and f.calc_center_median().y<yb+170*U and allskin(f) and not brim(f)]; KEEP=n in ('crowd_elder','crowd_mechanic'); S=[] if KEEP else S
bmesh.ops.delete(bm,geom=S,context='FACES')
if 'drop' in g:      # what is left of the old painted glass
    S=[f for f in bm.faces if abs((f.calc_center_median().x-X0)/U)<175 and g['drop'][1]<(f.calc_center_median().z-ez)/U<g['drop'][2] and (lambda c:c[1]>c[0]*1.7 and c[2]>c[0]*1.7 and c[1]>.2)(col(f))]; print(n,'old glass out',len(S)); bmesh.ops.delete(bm,geom=S,context='FACES')
if n=='crowd_scientist':
    S=[f for f in bm.faces if abs((f.calc_center_median().x-X0)/U)<112 and 50<(f.calc_center_median().z-ez)/U<190 and f.calc_center_median().y<yb+60*U and (lambda c:c.max()-c.min()<.16 or c[0]<.16)(col(f))]; print(n,'grey scraps',len(S)); bmesh.ops.delete(bm,geom=S,context='FACES')
if g['face']:      # loose scraps in and near the opening
    L_=full(g['face'])*1.04; seen=set(); kill=[]
    for f0 in list(bm.faces):
        if f0 in seen: continue
        isl=[f0]; seen.add(f0)
        for f in isl:
            for e in f.edges:
                for q in e.link_faces:
                    if q not in seen: seen.add(q); isl.append(q)
        if len(isl)<40 and not any(brim(f) for f in isl):
            c=np.array([v.co[:] for f in isl for v in f.verts]); q=np.stack([(c[:,0]-X0)/U,(c[:,2]-ez)/U],1); lim=.6 if len(isl)<25 else .95
            if c[:,1].min()<yb+100*U and inside(L_)(q).mean()>lim: kill+=isl
    print(n,'skin out',len(S),'scraps out',len(kill)); bmesh.ops.delete(bm,geom=kill,context='FACES')
    # wall: the cut edge turns inward and back, so the shell has thickness
    LL=full(g['face']); seg=np.array([(LL[i],LL[(i+1)%len(LL)]) for i in range(len(LL))]); nu=0
    def dist(p): a_,b_=seg[:,0],seg[:,1]; t=np.clip(((p-a_)*(b_-a_)).sum(1)/((b_-a_)**2).sum(1).clip(1e-9),0,1); return np.linalg.norm(a_+(b_-a_)*t[:,None]-p,axis=1).min()
    for e in [e for e in bm.edges if len(e.link_faces)==1 and not KEEP]:
        p=[np.array(((v.co.x-X0)/U,(v.co.z-ez)/U)) for v in e.verts]
        if max(dist(q) for q in p)<1.5 and e.verts[0].co.y<yb+110*U and e.verts[0].co.z<9:
            f=e.link_faces[0]; l=[l for l in f.loops if l.edge==e][0]; v1,v2=l.vert,l.link_loop_next.vert; w=[bm.verts.new((v.co.x-(v.co.x-X0)*-.02,v.co.y+16*U,v.co.z)) for v in (v1,v2)]; nf=bm.faces.new([v2,v1,w[0],w[1]]); nf.material_index=f.material_index; nf.smooth=False; nu+=1
            for lay in bm.loops.layers.uv:
                m_=sum((q[lay].uv for q in f.loops),Vector((0,0)))/len(f.loops)
                for q in nf.loops: q[lay].uv=m_
            for v,w_ in ((v1,w[0]),(v2,w[1])):
                for k_,x_ in v[dl].items(): w_[dl][k_]=x_
    print(n,'wall',nu)
lo=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=lo,context='VERTS'); bm.to_mesh(me); bm.free(); me.update()
if n!='crowd_scientist' and not KEEP:      # painted skin that ran onto the shell
    from cast_tint import swap
    ztop=max(z_ for _,z_ in g['face']) if g['face'] else 60; fs=[p for p in me.polygons if abs((p.center.x-X0)/U)<(175 if (p.center.z-ez)/U>ch+25 else 95) and ch-25<(p.center.z-ez)/U<ztop+22 and p.center.y<yb+190*U]; t=lambda c:(c[...,0]>.42)&(c[...,2]/c[...,0].clip(1e-3)<.88)&(c[...,2]/c[...,0].clip(1e-3)>.50)&(c[...,0]>c[...,1]*1.08)&(c[...,1]/c[...,0].clip(1e-3)>.55); print(n,'skin texels off the shell',swap(me,fs,t))
for q in list(bpy.data.objects):
    if q.type=='MESH' and q is not o: bpy.data.objects.remove(q)
[setattr(a_,'use_fake_user',True) for a_ in bpy.data.actions]; print(n,'front depth',[(int(z),round(float(y)*1e3,1)) for z,y in ys],'mats',[m.name for m in me.materials],'actions',len(bpy.data.actions),'loc',o.location[:],o.parent and o.parent.matrix_world.to_scale()[:])
arm=[q for q in bpy.data.objects if q.type=='ARMATURE'][0]; nb_=arm.matrix_world@arm.data.bones['neck_01'].head_local if 'neck_01' in arm.data.bones else None
YM={'police_f_riot':None,'crowd_heavy':None}.get(n,yb); pr=(-133-mo)*0
if d.get('lens') is not None: le=d['lens']; lf=float(le[0]-.2*le[3]+.04*le[4])
d['ym']=np.nan if YM is None else yb; d['lf']=lf if g['lens'] else np.nan; d['nb']=np.array(nb_ if nb_ is not None else (0,0,0)); print(n,'neck bone',np.round(d['nb'],3),[b.name for b in arm.data.bones if 'eck' in b.name.lower()][:3]); d['yb_raw']=yb; np.savez(f'm_{n}.npz',yb=yb,ez=ez,**d); bpy.ops.wm.save_as_mainfile(filepath=f'work/hb/b_{n}.blend')
