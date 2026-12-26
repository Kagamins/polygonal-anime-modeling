# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_shapes.py
# Origin: cast (original file hb/shapes.py).
# What: Expressions and parts for any character.
# Local imports: cage (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_shapes.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""cage -> expressions -> one Catmull-Clark step -> eyes, lashes, brows, mouth pieces. -> mesh.npz"""
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,collections
from single_cage import *
import single_cage as cage; mm=1e-3*es; hh=(zp-zl)*U; FE=float(np.clip(hh/.0317/es,.45,1.1)); from scipy.interpolate import PchipInterpolator as I, CubicSpline as CS
import bpy
P0,FF,GG,tw=mirror(); P0=P0.copy(); n0=len(P0); inv={}
for k,i in N.items(): inv.setdefault(i,k)
L=lambda k:N[k]; Rr=lambda k:int(tw[N[k]]); both=lambda k:(L(k),Rr(k))
# ---- graph for spreading a movement smoothly over the edge loops
E=sorted({tuple(sorted(e)) for f in FF for e in zip(f,f[1:]+f[:1])}); E=np.array(E); le=np.linalg.norm(P0[E[:,0]]-P0[E[:,1]],axis=1); w=1/np.maximum(le,.0015); A=sp.coo_matrix((np.r_[w,w],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n0,n0)).tocsr(); LAP=sp.diags(np.asarray(A.sum(1)).ravel())-A+1e-9*sp.eye(n0)
def spread(fix):      # fix: {vertex: displacement}; the rest settles between (harmonic over the loops)
    k=np.array(sorted(fix)); D=np.zeros((n0,3)); D[k]=[fix[i] for i in k]; fr=np.setdiff1d(np.arange(n0),k); X=sl.spsolve(LAP[fr][:,fr].tocsc(),-(LAP[fr][:,k]@D[k])); D[fr]=X; return D
# ---- eyeball behind the lids: one smooth bowl through the lid edge
e0=np.array([P0[N[f'e0k{k}']] for k in range(16)]); ei=np.array([P0[N[f'eik{k}']] for k in range(16)]); ec=np.array((EC[0]*U,ZE+EC[1]*U)); RX_,RZ_=(xo-xi)*U*.54,hh*.585; bas=lambda x,z:np.stack([np.ones_like(x),x-ec[0],z-ec[1],(x-ec[0])**2*30,(x-ec[0])*(z-ec[1])*30,(z-ec[1])**2*30],-1); cf=np.linalg.lstsq(np.vstack([bas(ei[:,0],ei[:,2]),np.array([0,0,0,0,0,.004])]),np.r_[ei[:,1],0],rcond=None)[0]
def eyey(x,z): x=np.abs(np.asarray(x,float)); z=np.asarray(z,float); r2=((x-ec[0])/RX_)**2+((z-ec[1])/RZ_)**2; return bas(x,z)@cf+.0004*es-.0016*es*np.clip(1-r2,0,1)
print('eye surface off the lid edge, mm',((eyey(ei[:,0],ei[:,2])-ei[:,1])*1000).round(1).tolist())
UP=[15,0,1,2,3,4,5]; LO=[7,8,9,10,11,12,13]; I_,O_=14,6
def lids(side,close=0.,arch=0.,sq=0.,inner=0.,outer=0.,wide=0.,low=0.):
    """close 0..1, arch>0 = closed line bends up (smile), inner/outer = upper lid lowered at that end (mm), low = lower lid raised (mm)"""
    d={}; p=np.array([P0[N[f'e0k{k}']] for k in range(16)]); a,b=p[I_],p[O_]; s=np.clip((p[:,0]-a[0])/(b[0]-a[0]),0,1); bow=max(-(.0045*es+.23*hh),(zl+2.5-(zi+zo)/2)*U)+arch; cz=a[2]+(b[2]-a[2])*s+bow*4*s*(1-s)*(1+.25*(s-.5)); idx=tw if side else np.arange(len(tw)); sx=-1 if side else 1
    for k in range(16):
        q=p[k].copy()
        if k in UP: t=close; q[2]+=(cz[k]-q[2])*t+(1-t)*(-(inner*(1-s[k])**1.3+outer*s[k]**1.3)*FE*mm*min(1,4*s[k]*(1-s[k])*1.6+.15)+wide*FE*mm*4*s[k]*(1-s[k]))
        elif k in LO: q[2]+=(cz[k]-q[2]-.0003)*close+(1-close)*low*FE*mm*4*s[k]*(1-s[k])
        if k in UP+LO: ye=eyey(q[0],q[2])-.0024*es; t_=min(1,np.abs(q[2]-p[k][2])/(.006*FE*es)); q[1]=q[1]*(1-t_)+ye*t_
        for nm,f,dy in (('e0',1.,0.),('ei',1.,0.),('e1',.97,0.)):
            m=(q-p[k])*f*np.array((sx,1,1)); d[int(idx[N[f'{nm}k{k}']])]=m
        e2=P0[N[f'e2k{k}']]; m=(q-p[k])*.52; z=e2+m; yy=eyey(z[0],z[2])-.0030*es; m[1]=(min(z[1],yy)-e2[1]) if abs(m[2])>.002 else m[1]; d[int(idx[N[f'e2k{k}']])]=m*np.array((sx,1,1))
    return d
FIXN=[n for n in N if n[0] in 'kbnr' and n not in ('nb',)]; hold={i for n in FIXN for i in both(n)}|{i for r in range(-3,5) for k in range(0,7) if f's{k}r{r}' in N for i in both(f's{k}r{r}')}|{i for r in range(-3,0) for c in range(8) for i in both(f'c{c}r{r}')}|{i for k in range(2,7) if f's{k}r5' in N for i in both(f's{k}r5')}
ZERO=np.zeros(3)
def brow(side,inner=0.,mid=0.,outer=0.):      # the brow row of the skin goes along, half as far as the brows
    ix=tw if side else np.arange(len(tw)); z=dict(zip(['c2r0','c3r0','c4r0','c5r0','c6r0','c7r0'],[inner,(inner+mid)/2,mid,(mid+outer)/2,outer,outer*.6])); return {int(ix[N[k]]):np.array((0,0,v_*.5*mm)) for k,v_ in z.items()}
def face(lid=None,br=None,mouth=None):
    fx={i:ZERO for i in hold}
    for i in range(len(P0)):
        pass
    for s in (0,1):
        ix=tw if s else np.arange(len(tw)); l=lid[s] if isinstance(lid,(list,tuple)) else lid; b=br[s] if isinstance(br,(list,tuple)) else br
        fx.update(lids(s,**l) if l else {int(ix[N[f'{a}k{k}']]):ZERO for a in ('e0','e1','e2','ei') for k in range(16)}); fx.update(brow(s,**b) if b else {int(ix[N[k]]):ZERO for k in ('c2r0','c3r0','c4r0','c5r0','c6r0','c7r0')})
        for k in ('tip','t1','c0r1','c1r1','c0r2','c1r2','c0r3','c1r3','c0r4','c1r4','c2r4','c0r5','c1r5'): fx[int(ix[N[k]])]=ZERO
        m=mouth or {}; W_,op,up,cz,fwd,jaw=[m.get(k,d) for k,d in (('w',1.),('open',0.),('up',0.),('corner',0.),('fwd',0.),('jaw',None))]; jaw=op*.46 if jaw is None else jaw; sx=-1 if s else 1; R=np.array((sx,1,1))
        if m:
            for k in range(12):
                p=P0[N[f'm0k{k}']]; u=abs(p[0])/(MX[6]*U); prof=(1-u**2.6)**.62 if u<1 else 0.; dx=p[0]*(W_-1); dz=cz*mm*u**1.8+(up*mm*prof if k<6 else -op*mm*prof if k>6 else 0); dy=-fwd*mm*(1-u*.6)+(op*.10*mm*prof if k>6 else 0); back=(abs(p[0]*W_)**2-p[0]**2)*9; d=np.array((dx,dy+back,dz)); fx[int(ix[N[f'm0k{k}']])]=d*R; fx[int(ix[N[f'mik{k}']])]=d*R; fx[int(ix[N[f'm1k{k}']])]=d*R*np.array((.97,1,.95))
            for r,f in ((10,1.),(9,.97),(8,.85)):
                for a in ('yr','s0r','s1r','s2r'): fx[int(ix[N[f'{a}{r}']])]=np.array((0,jaw*.20*mm,-jaw*mm))*f
            fx[int(ix[N['nb']])]=ZERO; fx[int(ix[N['s1']])]=np.array((sx*max(0,W_-1)*2*mm,0,0))
        else:
            for k in range(12):
                for a in ('m0','m1','mi'): fx[int(ix[N[f'{a}k{k}']])]=ZERO
            for r in range(5,11):
                for a in ('yr','s0r','s1r','s2r'): fx[int(ix[N[f'{a}{r}']])]=ZERO
            fx[int(ix[N['nb']])]=ZERO
    return P0+spread(fx)
CL=dict(close=1.); ANG=dict(inner=6.5,outer=.5,low=2.2); SOR=dict(inner=1.0,outer=6.5,low=1.2); JOY=dict(close=1.,arch=1.5*(.0045*es+.23*hh))
bA=dict(inner=-5,mid=-1.5,outer=3); bS=dict(inner=5,mid=1.5,outer=-3.5); bJ=dict(inner=2,mid=3.5,outer=2); bU=dict(inner=5,mid=6,outer=4.5)
mA=dict(w=.92,open=15,up=1.2); mI=dict(w=1.16,open=4.5,up=1.2,corner=.8); mU=dict(w=.50,open=5.5,up=1.6,fwd=3.2); mE=dict(w=1.06,open=8.5,up=1.4); mO=dict(w=.66,open=12,up=1.8,fwd=2); mJ=dict(w=1.30,open=12,up=.6,corner=3.6,jaw=4.5); mAn=dict(w=1.06,corner=-2.6,up=.0,open=0); mSo=dict(w=.90,corner=-2.4); mFu=dict(w=1.22,corner=3.0); mSu=dict(w=.60,open=8,up=1.4,fwd=1)
SH=[('Basis',{},None),('Fcl_ALL_Neutral',{},None),('Fcl_ALL_Angry',dict(lid=ANG,br=bA,mouth=mAn),bA),('Fcl_ALL_Fun',dict(lid=dict(inner=1,outer=1.5,low=3.5),br=bJ,mouth=mFu),bJ),('Fcl_ALL_Joy',dict(lid=JOY,br=bJ,mouth=mJ),bJ),('Fcl_ALL_Sorrow',dict(lid=SOR,br=bS,mouth=mSo),bS),('Fcl_ALL_Surprised',dict(lid=dict(wide=3.5,low=-1.5),br=bU,mouth=mSu),bU),
('Fcl_BRW_Angry',dict(br=bA),bA),('Fcl_BRW_Joy',dict(br=bJ),bJ),('Fcl_BRW_Sorrow',dict(br=bS),bS),('Fcl_BRW_Surprised',dict(br=bU),bU),('Fcl_EYE_Close',dict(lid=CL),None),('Fcl_EYE_Close_L',dict(lid=[CL,None]),None),('Fcl_EYE_Close_R',dict(lid=[None,CL]),None),('Fcl_EYE_Joy',dict(lid=JOY),None),('Fcl_EYE_Angry',dict(lid=ANG),None),('Fcl_EYE_Sorrow',dict(lid=SOR),None),('Fcl_EYE_Surprised',dict(lid=dict(wide=3.5,low=-1.5)),None),
('Fcl_MTH_Angry',dict(mouth=mAn),None),('Fcl_MTH_Fun',dict(mouth=mFu),None),('Fcl_MTH_Joy',dict(mouth=mJ),None),('Fcl_MTH_Sorrow',dict(mouth=mSo),None),('Fcl_MTH_Surprised',dict(mouth=mSu),None),('Fcl_MTH_A',dict(mouth=mA),None),('Fcl_MTH_I',dict(mouth=mI),None),('Fcl_MTH_U',dict(mouth=mU),None),('Fcl_MTH_E',dict(mouth=mE),None),('Fcl_MTH_O',dict(mouth=mO),None)]
K0=[face(**a) if a else P0.copy() for _,a,_ in SH]
SK_=float(R_.get('skew',0.))      # a one-sided smile: the mouth region leans, in every expression
if SK_:
    q=P0; f=SK_*U*np.clip(q[:,0]/(mw*U),-1.25,1.25)*np.exp(-((q[:,2]-ZM)/(20*U))**2)*np.exp(-(q[:,0]/(mw*1.75*U))**4); K0=[np.c_[k[:,:2],k[:,2]+f] for k in K0]
# ---- crown and upper back lie under the hair and are left out of the game mesh; unused points too
def subd(P,FF):      # Catmull-Clark as a matrix, so every expression gets exactly the same step
    n=len(P); E_={}; ef=collections.defaultdict(list)
    for i,f in enumerate(FF):
        for a,b in zip(f,f[1:]+f[:1]): e=(min(a,b),max(a,b)); E_.setdefault(e,len(E_)); ef[e].append(i)
    ne,nf=len(E_),len(FF); M=sp.lil_matrix((n+ne+nf,n)); vf_=collections.defaultdict(list); ve=collections.defaultdict(list)
    for i,f in enumerate(FF):
        for a in f: M[n+ne+i,a]+=1/len(f); vf_[a].append(i)
    Fp=M[n+ne:].tocsr()
    for e,k in E_.items():
        ve[e[0]].append(e); ve[e[1]].append(e)
        if len(ef[e])==2: r=sp.lil_matrix((1,n)); r[0,e[0]]=.25; r[0,e[1]]=.25; M[n+k]=(r.tocsr()+.25*(Fp[ef[e][0]]+Fp[ef[e][1]])).tolil()
        else: M[n+k,e[0]]=.5; M[n+k,e[1]]=.5
    for a in range(n):
        bd=[e for e in ve[a] if len(ef[e])==1]
        if not ve[a]: M[a,a]=1; continue
        if bd:
            M[a,a]=.75
            for e in bd[:2]: M[a,e[0] if e[1]==a else e[1]]+=.125
            continue
        m=len(vf_[a]); r=sum(Fp[i] for i in vf_[a])/m/m; q_=sp.lil_matrix((1,n))
        for e in ve[a]: q_[0,e[0]]+=1/m/m; q_[0,e[1]]+=1/m/m
        q_[0,a]+=(m-3)/m; M[a]=(r+q_.tocsr()).tolil()
    FN=[]; src=[]
    for i,f in enumerate(FF):
        for j,a in enumerate(f): b=f[(j+1)%len(f)]; c_=f[j-1]; k=lambda x,y:n+E_[(min(x,y),max(x,y))]; FN.append([a,k(a,b),n+ne+i,k(c_,a)]); src.append(i)
    return M.tocsr(),FN,src,{e:n+k for e,k in E_.items()}
low=lambda f,g:(g=='back' and P0[f][:,2].min()>ZE+75*U) or (g=='skull' and P0[f][:,2].min()>ZE+(top1+30)*U and P0[f][:,1].min()>YC-.02*es)
kp=[i for i,(f,g) in enumerate(zip(FF,GG)) if not low(f,g)]; FC=[FF[i] for i in kp]; GC=[GG[i] for i in kp]; S,FN,src,EM=subd(P0,FC); GN=[GC[i] for i in src]
# the step rounds things off: the cage is pushed out first, so the smooth face passes (nearly) through the points placed by hand
So=S[:n0]; used=np.unique([v_ for f in FC for v_ in f]); 
def keep(K):
    Q=K.copy()
    for _ in range(3): d=K-So@Q; m=np.zeros(n0,bool); m[used]=True; Q[m]+=.70*d[m]
    return S@Q
KS=np.array([keep(k) for k in K0]); print('smooth face passes the hand-placed points within mm (mean, 98 %)',(np.linalg.norm(KS[0][used]-P0[used],axis=1)*1000).mean().round(2),np.percentile(np.linalg.norm(KS[0][used]-P0[used],axis=1)*1000,98).round(2))
uv_=np.unique([v_ for f in FN for v_ in f]); re=-np.ones(KS.shape[1],int); re[uv_]=np.arange(len(uv_)); KS=KS[:,uv_]; FN=[[int(re[v_]) for v_ in f] for f in FN]
def chain(names,s):      # points of a cage line and the midpoints between, on the smooth mesh
    ix=tw if s else np.arange(len(tw)); c_=[int(ix[N[a]]) for a in names]; o=[re[c_[0]]]
    for a,b in zip(c_,c_[1:]): o+=[re[EM[(min(a,b),max(a,b))]],re[b]]
    return np.array(o)
np.savez(H_+f's_{CH}.npz',K=KS,F=np.array(FN),G=np.array(GN),names=[a for a,_,_ in SH],cageP=P0,cageK=np.array(K0),
 up0=chain([f'e0k{k}' for k in (14,15,0,1,2,3,4,5,6)],0),up1=chain([f'e0k{k}' for k in (14,15,0,1,2,3,4,5,6)],1),lo0=chain([f'e0k{k}' for k in (14,13,12,11,10,9,8,7,6)],0),lo1=chain([f'e0k{k}' for k in (14,13,12,11,10,9,8,7,6)],1),
 mu0=chain([f'm0k{k}' for k in range(7)],0),mu1=chain([f'm0k{k}' for k in range(7)],1),ml0=chain([f'm0k{k}' for k in range(11,5,-1)],0),ml1=chain([f'm0k{k}' for k in range(11,5,-1)],1),mi0=chain([f'mik{k}' for k in range(12)],0),mi1=chain([f'mik{k}' for k in range(12)],1),cf=cf,ec=ec,RX_=RX_,RZ_=RZ_)
print('game mesh quads',len(FN),'points',KS.shape[1]); g=lambda V_:np.array([np.cross(V_[f[2]]-V_[f[0]],V_[f[3]]-V_[f[1]]) for f in FN]); n_=g(KS[0]); fr=np.array([x in ('green','yellow','lav','cheek','mouth','bridge','socket','eyered','lip') for x in GN]); 
for nm,k in zip([a for a,_,_ in SH],KS): m_=g(k); b=(np.einsum('ij,ij->i',n_,m_)<0)&fr; print(nm,'turned',b.sum(),end=' | ')
