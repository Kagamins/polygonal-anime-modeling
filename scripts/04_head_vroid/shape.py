# polygonal-anime-modeling / scripts/04_head_vroid/shape.py
# Origin: cast 17 Dec (original file cast/shape.py).
# What: Wraps the VRoid face onto the character own face in all 57 expressions; brows, lashes, mouth line as meshes.
# Local imports: brows, cfgs, land, refs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast, work/cast/
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P shape.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""head.blend -> shape.npz: the VRoid mesh wrapped onto the character's own face (all 57 expressions), plus eyebrows, eyelashes and mouth line as meshes of their own. Painting frame."""
import bpy,numpy as np,sys,cv2,collections
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import *
from cfgs import D as DD
from refs import X as RX
from land import feat
from brows import B as BR
from scipy.interpolate import PchipInterpolator as I
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc_
from mathutils.bvhtree import BVHTree
from mathutils import Vector
r=RX[n]; f=feat(n,to_s,X0); ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(v,float)-a)/(b-a),0,1)); E=1.5512; MZ=1.4967; NZ=1.5205; CZ=1.4655; zb=to_s((0,0,c['neck'][3]))[2]; ES=f['ds']/.081
print('eye line',round(f['eye'],4),'nose',round(f['nose'],4),'mouth',round(f['mouth'],4),'chin',round(f['chin'],4),'R',round(f['R'],2),'eye scale',round(ES,2)); dE=f['eye']-E; lo=min(zb,f['chin']-.012)
zmap=I([lo-.2,lo,CZ,MZ,NZ,E-.014,E+.012,1.625,1.70,2],[lo-.2,lo,f['chin'],f['mouth'],f['nose'],E-.014+dE,E+.012+dE,1.625+dE*.5,1.70,2]); zside=I([lo-.2,lo,CZ,E-.014,E+.012,1.625,1.70,2],[lo-.2,lo,f['chin'],E-.014+dE,E+.012+dE,1.625+dE*.5,1.70,2]); SM=r.get('smirk',0)*1e-3; MWX=min(1.75,f['mw']/.0138)
def warp(P,wf=None):
    P=np.array(P,float); x,y,z=P[:,0].copy(),P[:,1],P[:,2].copy(); sg=np.where(x<0,-1.,1.); ax=np.abs(x)
    w=(1-ss(1,2.6,np.sqrt((ax/.0165)**2+((z-MZ)/.0105)**2)))*(1-ss(-.03,-.01,y)); w2=(1-ss(.0150,.049,ax))*(1-ss(.0075,.030,np.abs(z-MZ)))*(1-ss(-.03,-.01,y)); z=z+w*r['mc']*1e-3*(np.clip(ax/.0126,0,1.25)**2-.35)+w*SM*np.clip(x/.0126,-.35,1.2); ax=ax*(1+w2*(MWX-1))
    cx,cz=.0405,1.5490; q=np.sqrt(((ax-cx)/.0285)**2+((z-cz)/.0170)**2); w=(1-ss(1,2.0,q))*(y<.005); we=(1-(ss(.8,2.6,q) if r['ez']>1.45 else ss(.9,1.75,q)))*(y<.005); a=np.radians(r['tilt']); u,v=(ax-cx)*r['ex']*ES,(z-cz)*r['ez']*ES; nx=cx+(f['h']-.0369)+u*np.cos(a)-v*np.sin(a); nz=cz+u*np.sin(a)+v*np.cos(a); lim=ss(.0,.010,ax); w=we if r['ez']>1.45 else w; ax=ax+(nx-ax)*w*lim; z=z+(nz-z)*w
    wy=1-ss(-.005,.050,y); sd_=ss(.016,.046,ax); z2=z+(zmap(z)*(1-sd_)+zside(z)*sd_-z)*wy
    ez_=ss(f['mouth']+.004,f['eye']-.008,z2) if r.get('sheet') else 0.      # at eye height only the temples move in
    if wf is not None: ax=ax*(1+(wf(z2)-1)*(1-(ss(.055,.095,y) if r.get('sheet') else ss(.0,.045,y)))*((1-ez_)+ez_*ss(.040,.086,ax)))
    return np.stack([sg*ax,y,z2],1)
bpy.ops.wm.open_mainfile(filepath=DD+'head.blend'); me=bpy.data.objects['SM_Vicky_Head'].data; N=len(me.vertices); KB=me.shape_keys.key_blocks; nm=[k.name for k in KB]; K_=[]
for k in KB: a=np.empty(N*3); k.data.foreach_get('co',a); K_.append(a.reshape(-1,3))
B0=K_[0]; mats=[me.materials[p.material_index].name for p in me.polygons]; PV=[tuple(p.vertices) for p in me.polygons]; UV=[[tuple(me.uv_layers[0].data[l].uv) for l in p.loop_indices] for p in me.polygons]; pick=lambda m:[p for p,k in zip(PV,mats) if k==m]; sf=pick('mat_skin')
pose=np.zeros_like(B0)
for k,w in (r.get('pose') or {}).items(): pose=pose+(K_[nm.index(k)]-B0)*w
out=[]
for i,k in enumerate(K_): mv=np.linalg.norm(k-B0,axis=1); keep=1-ss(.0003,.0012,mv)*(.55 if 'Angry' in nm[i] else 1.); out.append(k+pose*(keep[:,None] if i else 1))
# ---- the character's own face: outline and depth
bpy.ops.wm.open_mainfile(filepath=c['old'][0] if 'old' in c else SRC); m2=bpy.data.objects['part_body'].data; U=m2.uv_layers[1].data if len(m2.uv_layers)>1 else None; pid=np.array([round(U[p.loop_start].uv.x) if U else 0 for p in m2.polygons]); OV=to_s(np.array([v.co[:] for v in m2.vertices]))
try: FM=np.isin(pid,c['old'][1]) if 'old' in c else facemask(m2,pid)
except FileNotFoundError: FM=None
wf=None
def sil(T,zs,yf):
    o=[]
    for z in zs:
        xs=[]
        for s in (-1,1):
            b=0
            for x in np.arange(.003,.112,.0006):
                g=T.ray_cast(Vector((s*x,-1,z)),Vector((0,1,0)))[0]
                if g is not None and g.y<yf: b=x
                elif b and x>.070: break      # the openings of the eyes lie further in
            xs.append(b)
        o.append(np.mean(xs))
    return np.array(o)
if r.get('sheet'):
    FM=None; TN=np.load('work/cast/'+r['sheet']); ds=f['ds']; zs=np.r_[f['chin']+.0025,np.linspace(f['chin']+.005,f['eye']+.010,18)]; want=np.interp((f['eye']-zs)/ds,TN['z'],TN['w'])*ds; ratio=np.ones(len(zs))
    for it in range(9):
        W0=warp(out[0],wf); cy=W0[(np.abs(W0[:,0])<.004)&(np.abs(W0[:,2]-f['chin']-.006)<.006),1].min(); have=sil(BVHTree.FromPolygons([tuple(v) for v in W0],sf),zs,cy+.080); ratio=np.clip(ratio*np.clip(want/np.maximum(have,1e-3),.7,1.4)**.7,np.interp(zs,[f['nose'],f['eye']],[.45,.86]),1.2); ratio=gf(np.r_[ratio[0],ratio,ratio[-1]],.45)[1:-1]; wf=I(np.r_[lo-.2,lo,zs[0]-.004,zs,zs[-1]+.040,2],np.r_[1,1,ratio[0],ratio,1,1])
    print('outline off, mm',((have-want)*1000).round(1).tolist())
if FM is not None:
    OF=[tuple(p.vertices) for p,k in zip(m2.polygons,FM) if k]; OT=BVHTree.FromPolygons([tuple(v) for v in OV],OF)
    def outline(T,zs,yf,skip=None):
        o=[]
        for z in zs:
            xs=[]
            for s in (-1,1):
                hit=[x for x in np.arange(.004,.112,.0008) if (lambda g:g is not None and g.y<yf)(T.ray_cast(Vector((s*x,-1,z)),Vector((0,1,0)))[0])]; b=0
                for x in hit:      # first unbroken run from the middle
                    if b and x-b>.004: break
                    b=x
                xs.append(b)
            o.append(np.mean(xs))
        return np.array(o)
    W0=warp(out[0]); NT=BVHTree.FromPolygons([tuple(v) for v in W0],sf); g=OT.ray_cast(Vector((0,-1,f['chin']+.006)),Vector((0,1,0)))[0]; yc=g.y if g is not None else -.06; zt=f['nose']+.30*(f['eye']-f['nose']); zs=np.linspace(f['chin']+.005,zt,12); a,b=outline(OT,zs,yc+.060),outline(NT,zs,yc+.060); q=np.where((a>.005)&(b>.005),a/np.maximum(b,1e-4),1.); q=np.clip(q,.84,1.22); q=gf(np.r_[q,[q[-3:].mean()]*3],1.6)[:12]; top=np.clip(q[-1],.90,1.06); print('outline old/new %',(q*100).round().astype(int).tolist()); wf=I(np.r_[lo-.2,lo,zs[0]-.005,zs,f['eye']+.004,f['eye']+.040,2],np.r_[1,1,q[0],q,(top+1)/2,1,1])
W=[warp(k,wf) for k in out]
if r.get('sheet'):      # profile of the turnaround, carried sideways: narrow at the nose, wide on forehead and chin
    for it in range(2):
        T=BVHTree.FromPolygons([tuple(v) for v in W[0]],sf); zz=np.arange(f['chin']+.003,f['eye']+1.0*ds,.0012); hv=np.array([(lambda g:g.y if g is not None else np.nan)(T.ray_cast(Vector((.0004,-1,z)),Vector((0,1,0)))[0]) for z in zz]); wt=np.interp(-(zz-f['eye'])/ds,TN['pz'],gf(TN['py'],1.2))*ds; ok=np.isfinite(hv); zz,hv,wt=zz[ok],hv[ok],wt[ok]
        if not it: an=np.median((hv-wt)[(zz>f['eye']-.1*ds)&(zz<f['eye']+.75*ds)])
        dl=gf(wt+an-hv,1.5); print('profile off before, mm',np.percentile(dl*1000,[0,10,50,90,100]).round(1).tolist()); P=W[0]; u=(f['eye']-P[:,2])/ds; sg_=np.interp(u,[-1,-.35,0,.3,.5,.66,.9,1.2,1.4],[.060,.050,.020,.010,.0085,.012,.020,.026,.030]); off=np.interp(P[:,2],zz,dl)*np.exp(-(P[:,0]/sg_)**2)*(1-ss(-.045,-.015,P[:,1]))*ss(lo,f['chin']+.001,P[:,2])
        for k in W: k[:,1]+=off
if FM is not None:      # depth: the smooth difference between his own face and the wrapped one, front only
    NT=BVHTree.FromPolygons([tuple(v) for v in W[0]],sf); st=.0015; gx=np.arange(-.090,.0901,st); gz=np.arange(f['chin']-.004,1.665,st); DY=np.zeros((len(gz),len(gx))); M=np.zeros_like(DY)
    for i,z in enumerate(gz):
        for j,x in enumerate(gx):
            a,na,_,_=OT.ray_cast(Vector((x,-1,z)),Vector((0,1,0))); b,nb,_,_=NT.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
            if a is not None and b is not None and abs(na.y)>.35 and abs(nb.y)>.35 and abs(a.y-b.y)<.022: DY[i,j]=a.y-b.y; M[i,j]=1
    am=r.get('depth',.85 if n.startswith('tripo_') else .55); s=r.get('sig',.0062)/st; F_=gf(DY*M,s)/np.maximum(gf(M,s),.02)*np.clip(gf(M,s)*1.6,0,1)**2; med=np.median(DY[M>0]); F_=np.clip(F_-med,-.0055,.0055)*am+med*np.clip(gf(M,s)*1.6,0,1); F_=(F_+F_[:,::-1])/2; print('depth: whole face moved mm',round(med*1000,1),'shape change mm',(np.percentile(F_-med,[2,98])*1000).round(1),'cover',M.mean().round(2)); med_=med
    F_=F_-med
    for k in W:
        u=np.stack([(k[:,2]-gz[0])/st,(k[:,0]-gx[0])/st]); d=mc_(F_,u,order=1,mode='constant'); k[:,1]+=med_*ss(lo,f['chin']+.004,k[:,2])+d*(1-ss(-.030,.010,k[:,1]))
    np.save(DD+'dy.npy',med_)
W=np.array(W); f3=np.array([p[:3] for p in sf]); nn=lambda V:np.cross(V[f3[:,1]]-V[f3[:,0]],V[f3[:,2]]-V[f3[:,0]]); a0,a1=nn(B0),nn(W[0]); print('folded faces at rest',((np.einsum('ij,ij->i',a0,a1)<0)&(np.linalg.norm(a0,axis=1)>1e-9)).sum())
# ---- eyebrows: a solid, tapered strip of quads each, drawn from the reference, riding on the skin in every expression
px=f['ds']/150; bo=np.unique([v for p in pick('mat_brow') for v in p]); pts,th=BR[n]; p=np.array([((a-300)*px,f['eye']-(b-270)*px) for a,b in pts]); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; NC=14; u=np.linspace(0,t[-1],NC); C0=np.stack([I(t,p[:,i])(u) for i in (0,1)],1); T0=I(t,np.array(th)*px/2)(u); tg=np.gradient(C0,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); nr=np.stack([-tg[:,1],tg[:,0]],1); nr*=np.sign(nr[:,1:2]); T0[-1]*=.82
rows=[(1.0,-.0002),(.55,.0010),(-.55,.0010),(-1.0,-.0002)]; q2=np.array([[C0[i]+nr[i]*T0[i]*a for i in range(NC)] for a,_ in rows]); lift=np.array([b for _,b in rows]); BQ=[]; BF=[]
for s in (1,-1):
    o=len(BQ)
    for j in range(4):
        for i in range(NC): BQ.append((q2[j,i,0]*s,q2[j,i,1],lift[j]))
    for j in range(3):
        for i in range(NC-1): q=[o+j*NC+i,o+j*NC+i+1,o+(j+1)*NC+i+1,o+(j+1)*NC+i]; BF.append(q[::-1] if s>0 else q)
BQ=np.array(BQ); BK=[]
w=np.exp(-((BQ[:,None,0]-W[0][bo][None,:,0])/.006)**2-((BQ[:,None,1]-W[0][bo][None,:,2])/.02)**2)+1e-9; w/=w.sum(1,keepdims=True)
for k in W:
    dl=w@(k[bo]-W[0][bo]); T=BVHTree.FromPolygons([tuple(v) for v in k],sf); q=np.stack([BQ[:,0]+dl[:,0],np.zeros(len(BQ)),BQ[:,1]+dl[:,2]],1)
    for j in range(len(q)): g=T.ray_cast(Vector((q[j,0],-1,q[j,2])),Vector((0,1,0)))[0]; q[j,1]=(g.y if g is not None else W[0][:,1].min()+.02)-.0012-BQ[j,2]
    BK.append(q)
BK=np.array(BK)
# ---- eyelashes: outlines of the VRoid lash art turned into quads, carried by the VRoid lash strip through every expression
LT=[(p,u) for p,u,m in zip(PV,UV,mats) if m=='mat_lash']; LU=np.array([u for _,u in LT]); LU=np.stack([LU[...,0]*1600,(1-LU[...,1])*800],-1); LP=np.array([p for p,_ in LT])
def locate(P):
    P=np.atleast_2d(P).astype(float); a,b,d_=LU[:,0],LU[:,1],LU[:,2]; de=(b[:,1]-d_[:,1])*(a[:,0]-d_[:,0])+(d_[:,0]-b[:,0])*(a[:,1]-d_[:,1]); o=[]
    for x,y in P: w0=((b[:,1]-d_[:,1])*(x-d_[:,0])+(d_[:,0]-b[:,0])*(y-d_[:,1]))/de; w1=((d_[:,1]-a[:,1])*(x-d_[:,0])+(a[:,0]-d_[:,0])*(y-d_[:,1]))/de; w_=np.stack([w0,w1,1-w0-w1],1); side=(LU[:,:,0].mean(1)<800)==(x<800); sc=np.where(side,w_.min(1),-99); i=sc.argmax(); o.append((i,w_[i]))
    return o
fem=not c['male']; lh=r.get('lash',1.28 if fem else 1.0)
TOP=[(158,243),(178,266),(205,280),(258,262),(320,249),(390,240),(460,236),(530,239),(592,254),(642,280),(692,311),(744,334)]; BOT=[(166,254),(178,322),(206,352),(262,349),(322,349),(390,349),(460,349),(530,349),(594,349),(634,346),(692,340),(742,339)]
def ribbon(T,B,nc):
    f_=lambda Q:np.stack([I(np.linspace(0,1,len(Q)),np.array(Q,float)[:,k])(np.linspace(0,1,nc)) for k in (0,1)],1); return f_(T),f_(B)
def cut(T,B): T=np.array(T,float); B=np.array(B,float); return (B+(T-B)*lh).tolist(),B.tolist()
strips=[(*ribbon(*cut(TOP,BOT),22),.0007,'lash'),(*ribbon([(178,322),(176,352),(184,392),(204,446)],[(206,352),(206,372),(206,404),(207,449)],5),.0003,'lash'),(*ribbon([(456,386),(500,386),(560,386),(620,386),(668,386)],[(462,392),(500,397),(560,398),(620,397),(660,391)],8),.0002,'line'),(*ribbon([(526,124),(560,106),(600,92),(632,84),(652,108),(676,160)],[(528,128),(562,114),(602,104),(626,104),(640,124),(674,164)],12),.0002,'line')]
if c['male'] or r.get('noline'): strips=strips[:3]
if fem: strips+=[(*ribbon([(214,284),(204,262),(190,236)],[(236,274),(216,256),(192,236.5)],4),.0003,'lash'),(*ribbon([(252,266),(244,246),(234,222)],[(272,259),(256,243),(236,222.5)],4),.0003,'lash'),(*ribbon([(302,388),(300,410),(301,434)],[(324,388),(310,410),(303,435)],4),.0002,'lash'),(*ribbon([(350,388),(343,408),(342,432)],[(370,388),(352,408),(344,433)],4),.0002,'lash')]
LQ=[]; LF=[]; LM=[]; LL=[]
for s in (0,1):
    for T,B_,lf,kd in strips:
        o=len(LQ); nc=len(T); mid=(T+B_)/2
        for q,l_ in ((T,0),(mid,lf),(B_,0)):
            for x,y in q: LQ.append((x if not s else 1600-x,y)); LL.append(l_)
        for j in range(2):
            for i in range(nc-1): q=[o+j*nc+i,o+j*nc+i+1,o+(j+1)*nc+i+1,o+(j+1)*nc+i]; LF.append(q if s else q[::-1]); LM.append(kd=='line')
spk0=sum(3*len(t[0]) for t in strips if len(t[0])!=4); eyev=np.unique([v for m in ('mat_eyes','mat_iris','mat_highlight') for p in pick(m) for v in p]); lc=locate(LQ); LK=[]
for k in W:
    q=np.array([w@k[LP[i]] for i,w in lc]); q[:,1]-=.0004+np.array(LL)
    T=BVHTree.FromPolygons([tuple(v) for v in k],sf); P0_=LK[0] if LK else q.copy(); hN=len(q)//2      # when the lid closes, the lash keeps its own thickness along the lid line, the corner piece folds away, and all of it stays in front of the skin
    for s_ in (0,1):
        o_=s_*hN; nc=22; t_,m_,b_=[np.arange(o_+a*nc,o_+(a+1)*nc) for a in range(3)]; nd=o_+3*nc; c1=np.arange(nd,nd+15); ra=(q[c1,2].max()-q[c1,2].min())/(P0_[c1,2].max()-P0_[c1,2].min()); cl=float(np.clip((.9-ra)/.45,0,1)); cl=cl*cl*(3-2*cl); sd_x=np.sign(q[m_,0].mean())
        if cl<=.02: continue
        EV=[v for v in eyev if W[0][v,0]*sd_x>0]; k[EV,1]+=.0065*cl
        C=(q[t_]+q[b_])/2; C=C[:,[0,2]]
        for _ in range(6): C[1:-1]=.25*C[:-2]+.5*C[1:-1]+.25*C[2:]
        fr=lambda C_:(lambda t:(lambda n:n*np.sign(n[:,1:2]+1e-9))(np.stack([-t[:,1],t[:,0]],1)))((lambda g_:g_/(np.linalg.norm(g_,axis=1,keepdims=True)+1e-9))(np.gradient(C_,axis=0)))
        nr_=fr(C); hw_=np.linalg.norm((P0_[t_]-P0_[b_])[:,[0,2]],axis=1)/2*.80; C0_=((P0_[t_]+P0_[b_])/2)[:,[0,2]]; n0_=fr(C0_)
        for a0 in range(spk0,hN,12) if fem else ():      # single lashes above the lid keep their place on it
            if a0-spk0>=24: break
            ix=np.arange(o_+a0,o_+a0+12); p0=P0_[ix][:,[0,2]]; a_=np.argmin(np.linalg.norm(C0_-p0[np.argmin(((p0[:,None]-C0_[None])**2).sum(-1).min(1))],axis=1)); d0=p0-C0_[a_]; tx0=np.array((n0_[a_][1],-n0_[a_][0])); tx1=np.array((nr_[a_][1],-nr_[a_][0])); N_=C[a_]+.85*((d0@n0_[a_])[:,None]*nr_[a_]+(d0@tx0)[:,None]*tx1); q[ix,0]=q[ix,0]*(1-cl)+N_[:,0]*cl; q[ix,2]=q[ix,2]*(1-cl)+N_[:,1]*cl
        for ix,a in ((t_,1.),(m_,0.),(b_,-1.)): N_=C+nr_*hw_[:,None]*a; q[ix,0]=q[ix,0]*(1-cl)+N_[:,0]*cl; q[ix,2]=q[ix,2]*(1-cl)+N_[:,1]*cl
        cc=q[m_[4]].copy(); q[c1]=q[c1]*(1-cl)+cc*cl
    for j in range(len(q)):
        g_=T.ray_cast(Vector((q[j,0],-1,q[j,2])),Vector((0,1,0)))[0]
        if g_ is not None and q[j,1]-.016<g_.y<q[j,1]+.0005+LL[j]: q[j,1]=g_.y-.0005-LL[j]
    LK.append(q)
LK=np.array(LK); g=lambda V,F:np.array([np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]])[1] for q in F]); sgn=g(LK[0],LF)
for i,q in enumerate(LF):
    if sgn[i]>0: LF[i]=q[::-1]
sgn=g(BK[0],BF); BF=[q[::-1] if s_>0 else q for q,s_ in zip(BF,sgn)]
# ---- mouth: a thin line of its own along the upper lip edge, so nothing has to be painted on the face
ec=collections.Counter(frozenset(e) for p in sf for e in zip(p,p[1:]+p[:1])); bd=np.unique([v for e,k in ec.items() if k==1 for v in e]); mv=[v for v in bd if abs(B0[v,0])<.02 and 1.493<B0[v,2]<1.500 and B0[v,1]<-.055]; zm=B0[mv,2].mean(); opn=K_[nm.index('Fcl_MTH_A')]-B0; up=sorted([v for v in mv if opn[v,2]>np.median(opn[mv,2])],key=lambda v:B0[v,0]); ux=np.unique(B0[up,0].round(5)); MX=np.linspace(-1,1,17)*np.abs(B0[up,0]).max(); hw=f['mw']/.0150; tw=r.get('line',.00085 if c['male'] else .00066)*ES; MK=[]
for k in W:
    o=np.argsort(B0[up,0]); uu=np.array(up)[o]; xs=B0[uu,0]+np.arange(len(uu))*1e-9; q=np.stack([np.interp(MX,xs,k[uu,j]) for j in range(3)],1); T=BVHTree.FromPolygons([tuple(v) for v in k],sf); tp=tw*(np.clip(1-np.abs(np.linspace(-1,1,17))**5,0,1)*.85+.15); R_=[]
    for s_,l_ in ((1,.0001),(0,.0005),(-1,.0001)):
        a=q.copy(); a[:,2]+=s_*tp; a[:,1]-=.0005+l_
        for a_ in a:      # never behind the lips, whatever the expression
            g_=T.ray_cast(Vector((a_[0],-1,a_[2])),Vector((0,1,0)))[0]
            if g_ is not None and g_.y<a_[1]+.0006+l_ and g_.y>a_[1]-.012: a_[1]=g_.y-.0006-l_
        R_.append(a)
    MK.append(np.vstack(R_))
MK=np.array(MK); MF=[[j*17+i,(j+1)*17+i,(j+1)*17+i+1,j*17+i+1] for j in range(2) for i in range(16)]; sgn=g(MK[0],MF); MF=[q[::-1] if s_>0 else q for q,s_ in zip(MF,sgn)]
print('quads: brows',len(BF),'lashes',len(LF),'mouth line',len(MF)); np.savez(DD+'shape.npz',K=W,names=nm,BK=BK,BF=np.array(BF),LK=LK,LF=np.array(LF),LM=np.array(LM),MK=MK,MF=np.array(MF))
