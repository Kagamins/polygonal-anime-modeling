"""jk.py: the building kit (first made for Jef). K metres per unit and G0 the ground line come from conf.json in the working folder. Everything is modelled where the drawing shows it: x = pixels to his left of the middle, y = pixels above the ground (860 - py), z = pixels in front of the spine (side px - 787). One pixel = 2.4 mm.
solids   polyhedra typed as corner points, every hard edge gets a bevel of its own points, faces keep flat normals (the outline hull stays closed)
lofts    smooth surfaces from tables; plates are outlines typed in pixels, laid on a loft with a rim, a wall and a thickness"""
import numpy as np,math,triangle
from shapely.geometry import Polygon,Point
from scipy.interpolate import PchipInterpolator as PI
import json as _j;_c=_j.load(open("conf.json"));K=_c["K"];G0=_c["G0"];Z0=0.;X0=0.;D=math.radians
nz=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-12)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
PARTS=[]
class Part:
    """V points, F triangles, C colour key per triangle, N normals, W = {bone:weight} rows (function of the points)"""
    def __init__(s,name,bone,mirror=True,ink=1):s.name=name;s.bone=bone;s.mirror=mirror;s.ink=ink;s.V=[];s.N=[];s.F=[];s.C=[];s.B=[];s.n=0;PARTS.append(s)
    def add(s,V,N,F,C,bone=None):
        V=np.asarray(V,float).reshape(-1,3);s.V.append(V);s.N.append(np.asarray(N,float));s.F.append(np.asarray(F,int).reshape(-1,3)+s.n);s.C+=list(C);s.B+=[bone or s.bone]*len(V);s.n+=len(V)
    def done(s):return np.concatenate(s.V),np.concatenate(s.N),np.concatenate(s.F),s.C,s.B
def vnorm(V,F,w=None):
    n=np.zeros_like(V);c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);c=c if w is None else c*w[:,None]
    for i in range(3):np.add.at(n,F[:,i],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
BMIN=0.                                                   # bevels thinner than this are left out
def solid(P,V,F,col,b=1.6,bone=None,flat=10,out=None):
    b=0 if b<BMIN else b
    """V corner points, F faces (any number of corners, any winding if closed), col one colour or one per face"""
    V=np.asarray(V,float);F=[list(f) for f in F];col=[col]*len(F) if isinstance(col,str) else list(col)
    def fn(f):
        p=V[f];n=sum(np.cross(p[i]-p[0],p[i+1]-p[0]) for i in range(1,len(f)-1));return n
    # one winding for the whole piece
    ed={}
    for j,f in enumerate(F):
        for a,b_ in zip(f,f[1:]+f[:1]):ed.setdefault((min(a,b_),max(a,b_)),[]).append(j)
    seen={0};st=[0]
    while st or len(seen)<len(F):
        if not st:k=next(i for i in range(len(F)) if i not in seen);seen.add(k);st=[k]
        j=st.pop();f=F[j]
        for a,b_ in zip(f,f[1:]+f[:1]):
            for g in ed[(min(a,b_),max(a,b_))]:
                if g not in seen:
                    q=F[g]
                    if (a,b_) in zip(q,q[1:]+q[:1]):F[g]=q[::-1]
                    seen.add(g);st.append(g)
    c0=V[sorted({i for f in F for i in f})].mean(0) if out is None else np.asarray(out,float);vol=sum(fn(f)@(V[f].mean(0)-c0) for f in F)
    if vol<0:F=[f[::-1] for f in F]
    N=[nz(fn(f)) for f in F];he={}
    for j,f in enumerate(F):
        for a,b_ in zip(f,f[1:]+f[:1]):he[a,b_]=j
    def inset(a,b_,j):
        g=he.get((b_,a))
        return 0. if g is None or N[j]@N[g]>math.cos(D(flat)) else b
    PV=[];PN=[];PT=[];PC=[];cor={}
    def pt(p,n):PV.append(p);PN.append(n);return len(PV)-1
    for j,f in enumerate(F):
        q=[];m=len(f)
        for i,a in enumerate(f):
            p,nx=f[i-1],f[(i+1)%m];e1=V[p]-V[a];e2=V[nx]-V[a];l1,l2=np.linalg.norm(e1),np.linalg.norm(e2);e1/=l1;e2/=l2;s=np.cross(e2,e1)@N[j];d1=min(inset(p,a,j),.36*l2);d2=min(inset(a,nx,j),.36*l1);s=s if abs(s)>.2 else math.copysign(.2,s or 1);i_=pt(V[a]+(e1*d2+e2*d1)/s,N[j]);cor[j,a]=i_;q.append(i_)
        for t in tri([PV[i] for i in q],N[j]):PT.append([q[i] for i in t]);PC.append(col[j])
    for (a,b_),j in he.items():
        g=he.get((b_,a))
        if g is None or a>b_ or inset(a,b_,j)==0:continue
        q=[cor[j,b_],cor[j,a],cor[g,a],cor[g,b_]];c=col[j] if N[j][1]>=N[g][1] else col[g]
        for t in((0,1,2),(0,2,3)):PT.append([q[i] for i in t]);PC.append(c.split('+')[0]+('+' if N[j]@N[g]<.90 else ''))
    vf={}
    for (a,b_),j in he.items():vf.setdefault(a,{})[j]=he.get((F[j][F[j].index(a)-1],a)) and None
    for a in vf:                                            # the little face at every corner
        js=[j for j in vf[a]];o=[js[0]];
        for _ in range(len(js)-1):
            f=F[o[-1]];p=f[f.index(a)-1];g=he.get((a,p))
            if g is None or g in o:break
            o.append(g)
        if len(o)==len(js)>2:
            q=[cor[j,a] for j in o]
            for i in range(1,len(q)-1):PT.append([q[0],q[i],q[i+1]]);PC.append(col[o[0]].split('+')[0]+('+' if min(N[o[0]]@N[g] for g in o)<.90 else ''))
    PV=np.array(PV);PN=np.array(PN);PT=np.array(PT);ar=np.linalg.norm(np.cross(PV[PT[:,1]]-PV[PT[:,0]],PV[PT[:,2]]-PV[PT[:,0]]),axis=1);ok=ar>1e-4;PT=PT[ok];PC=[c for c,k in zip(PC,ok) if k]
    gn=np.cross(PV[PT[:,1]]-PV[PT[:,0]],PV[PT[:,2]]-PV[PT[:,0]]);fl=(gn*PN[PT].sum(1)).sum(1)<0;PT[fl]=PT[fl][:,::-1]
    # same place, nearly same direction: one point
    key={};mp=np.zeros(len(PV),int);NV=[];NN=[]
    for i,(v,n) in enumerate(zip(PV,PN)):
        k=tuple(np.round(v,2));r=next((q for q in key.get(k,[]) if NN[q]/np.linalg.norm(NN[q])@n>.94),None)
        if r is None:r=len(NV);NV.append(v);NN.append(n.copy());key.setdefault(k,[]).append(r)
        else:NN[r]+=n
        mp[i]=r
    NN=np.array(NN);NN/=np.linalg.norm(NN,axis=1,keepdims=True);P.add(NV,NN,mp[PT],PC,bone)
def tri(p,n):
    p=np.array(p);n=nz(n);m=len(p)
    if m==3:return [(0,1,2)]
    a=nz(np.cross(n,(0,1,0) if abs(n[1])<.9 else (1,0,0)));b=np.cross(n,a);q=np.c_[p@a,p@b];r=list(range(m));o=[]
    A=lambda i,j,k:(q[j]-q[i])[0]*(q[k]-q[i])[1]-(q[j]-q[i])[1]*(q[k]-q[i])[0]
    if m==4:
        s=[(0,1,2),(0,2,3)] if np.linalg.norm(p[0]-p[2])<=np.linalg.norm(p[1]-p[3]) else [(0,1,3),(1,2,3)]
        if all(A(*t)>0 for t in s):return s
    while len(r)>3:
        best=None
        for i in range(len(r)):
            a_,b_,c_=r[i-1],r[i],r[(i+1)%len(r)]
            if A(a_,b_,c_)<=1e-9:continue
            if any(A(a_,b_,k)>=0 and A(b_,c_,k)>=0 and A(c_,a_,k)>=0 for k in r if k not in(a_,b_,c_)):continue
            d=np.linalg.norm(q[a_]-q[c_])
            if best is None or d<best[0]:best=(d,i)
        if best is None:break
        i=best[1];o.append((r[i-1],r[i],r[(i+1)%len(r)]));r.pop(i)
    return o+[(r[0],r[i],r[i+1]) for i in range(1,len(r)-1)]
def prism(P,poly,fr,h0,h1,col,b=1.6,scale=1.,side=None,bone=None,back=False):
    """outline poly (2D) in frame fr=(origin,u,v,n), from height h0 (hidden) to h1; the top face scaled about its middle"""
    o,u,v,n=[np.asarray(q,float) for q in fr];p=np.array(poly,float);c=p.mean(0);t=c+(p-c)*scale;m=len(p);V=[o+u*a+v*b_+n*h0 for a,b_ in p]+[o+u*a+v*b_+n*h1 for a,b_ in t];F=[list(range(m,2*m))]+[[i,(i+1)%m,m+(i+1)%m,m+i] for i in range(m)]+([list(range(m))[::-1]] if back else []);solid(P,V,F,[col]+[side or col]*m+([side or col] if back else []),b,bone,out=o+u*c[0]+v*c[1]+n*(h0-3))
def rings(P,R,col,b=1.6,caps=(1,1),bone=None,closed=True,flat=10):
    """R rows of corner points, faces between them; col(row,column)"""
    n=len(R[0]);V=np.concatenate([np.asarray(r,float) for r in R]);F=[];C=[]
    for i in range(len(R)-1):
        for j in range(n if closed else n-1):F.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j]);C.append(col(i,j) if callable(col) else col)
    if caps[0]:F.append(list(range(n))[::-1]);C.append(col(-1,0) if callable(col) else col)
    if caps[1]:F.append([(len(R)-1)*n+j for j in range(n)]);C.append(col(len(R)-1,0) if callable(col) else col)
    solid(P,V,F,C,b,bone,flat=flat)
class Loft:
    """rows (t, side -, side +, back, front[, power]) round an axis. angle 0 = front, 90 = side + ; fr = (origin, lateral, axis, front) or None for the upright body"""
    def __init__(s,rows,fr=None,p=2.3,cz=None):
        r=np.array([list(q)+[p]*(6-len(q)) for q in sorted(rows)],float);s.t=r[:,0];s.f=[PI(s.t,r[:,i]) for i in range(1,6)];s.fr=fr;s.cz=cz
    def row(s,t):t=np.clip(t,s.t[0],s.t[-1]);return [f(t) for f in s.f]
    def loc(s,a,t):
        a=np.asarray(a,float);t=np.asarray(t,float);x0,x1,zb,zf,p=s.row(t);sa,ca=np.sin(a),np.cos(a);cx=(x0+x1)/2;hx=(x1-x0)/2;cz=(zb+zf)/2 if s.cz is None else np.clip(s.cz,zb+1,zf-1);r=(np.abs(sa)**p+np.abs(ca)**p)**(-1/p);return cx+hx*sa*r,t,cz+np.where(ca>0,zf-cz,cz-zb)*ca*r
    def at(s,a,t):
        x,t,z=s.loc(a,t);x,t,z=np.broadcast_arrays(x,t,z)
        if s.fr is None:return np.stack([x,t,z],-1)
        o,l,ax,f=s.fr;return o+x[...,None]*l+t[...,None]*ax+z[...,None]*f
    def nrm(s,a,t):
        e=1e-3;d=.05;t=np.asarray(t,float);u=s.at(a+e,t)-s.at(a-e,t);hi=np.minimum(t+d,s.t[-1]);lo=np.maximum(t-d,s.t[0]);w=s.at(a,hi)-s.at(a,lo);n=np.cross(w,u);n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9);c=s.at(a,t)-(s.at(0.*np.asarray(a),t)+s.at(0.*np.asarray(a)+np.pi,t))/2;return n*np.sign((n*c).sum(-1,keepdims=True)+1e-12)
    def ang(s,x,t,back=False):
        """angle at which the surface has the lateral place x, on the front or the back half"""
        g=np.linspace(-np.pi/2,np.pi/2,721);q=s.loc(g,np.full(721,t))[0];a=np.interp(x,q,g);return a if not back else (np.pi-a if a>=0 else -np.pi-a)
    def angz(s,z,t,inner=False):
        g=np.linspace(0,np.pi,721);q=s.loc(g,np.full(721,t))[2];a=np.interp(-z,-q,g);return -a if inner else a
def plate(P,L,poly,off,wall=6.,step=9.,bev=1.5,col='rust',bone=None,h=None,ring=False,rr=None,side=None,inner=None,smooth=None):
    """poly in (angle, t). off lift, wall how far the rim goes down, ring: the outline runs all the way round (first and last angle are the same place), h(angle,t) more height, inner: colour of a closed inside at -inner"""
    q=np.array(poly,float);tm=np.linspace(q[:,1].min(),q[:,1].max(),9);x0,x1,zb,zf,_=L.row(tm);rr=rr or float(np.mean((x1-x0)/4+(zf-zb)/4));p=np.c_[q[:,0]*rr,q[:,1]]
    p=p[[np.linalg.norm(p[i]-p[i-1])>.35 for i in range(len(p))]]
    if not Polygon(p).is_valid:from shapely.validation import explain_validity as ev;print('CROSSED',P.name,ev(Polygon(p)),'rr %.1f'%rr)
    if Polygon(p).exterior.is_ccw is False:p=p[::-1]
    B=[]                                                    # border points: corners kept, long sides divided
    for a,b in zip(p,np.roll(p,-1,0)):
        n=max(1,int(round(np.linalg.norm(b-a)/step)));B+=[a+(b-a)*i/n for i in range(n)]
    B=np.array(B);m=len(B);pr,nx=np.roll(B,1,0),np.roll(B,-1,0);e1=pr-B;e2=nx-B;e1/=np.linalg.norm(e1,axis=1)[:,None];e2/=np.linalg.norm(e2,axis=1)[:,None];s=e2[:,0]*e1[:,1]-e2[:,1]*e1[:,0];n1=np.c_[e1[:,1],-e1[:,0]];n2=np.c_[-e2[:,1],e2[:,0]];mi=n1+n2;mi/=np.maximum((mi*n2).sum(1),.5)[:,None]
    In=B+mi*bev
    pg=Polygon(In);x0_,y0_,x1_,y1_=pg.bounds;gx=np.arange(x0_+step*.6,x1_,step);gy=np.arange(y0_+step*.6,y1_,step);small=pg.buffer(-step*.42);pts=[(x,y) for i,y in enumerate(gy) for x in gx if small.contains(Point(x,y))]
    A=dict(vertices=np.r_[In,np.array(pts).reshape(-1,2)],segments=np.array([(i,(i+1)%m) for i in range(m)]));T=triangle.triangulate(A,'p');U=T['vertices'];F=T['triangles'];oU=lambda q_,o:L.at(q_[:,0]/rr,q_[:,1])+L.nrm(q_[:,0]/rr,q_[:,1])*np.reshape(o,(-1,1))
    of=(lambda q_:off+np.array([h(a/rr,t) for a,t in q_])) if h else (lambda q_:np.full(len(q_),float(off)))
    top=oU(U,of(U));n0=len(U);oB=of(B);lip=oU(B,oB-bev);low=oU(B,oB-wall);V=np.r_[top,lip,low];TT=[tuple(f) for f in F];CC=[col]*len(F);sd=side or col
    nt=vnorm(top,F);nt=nt*np.sign((nt*L.nrm(U[:,0]/rr,U[:,1])).sum(1,keepdims=True)+1e-9);nL=L.nrm(U[:,0]/rr,U[:,1]);N0=nt if smooth is None else np.array([nz(a*(1-smooth)+b*smooth) for a,b in zip(nt,nL)])
    nb=L.nrm(B[:,0]/rr,B[:,1]);d3=oU(B-mi*.5,oB)-oU(B,oB);d3/=np.maximum(np.linalg.norm(d3,axis=1,keepdims=True),1e-9);skip=np.zeros(m,bool)
    if ring:skip=(np.abs(B[:,0]-B[:,0].min())<1e-6)&(np.abs(nx[:,0]-B[:,0].min())<1e-6)|(np.abs(B[:,0]-B[:,0].max())<1e-6)&(np.abs(nx[:,0]-B[:,0].max())<1e-6)
    for i in range(m):
        j=(i+1)%m
        for t in((i,n0+i,n0+j),(i,n0+j,j)):TT.append(t);CC.append(col.split('+')[0]+'+')
        for t in((n0+i,n0+m+i,n0+m+j),(n0+i,n0+m+j,n0+j)):TT.append(t);CC.append(sd)
    N=np.r_[N0,d3*.75+nb*.66,d3];N/=np.linalg.norm(N,axis=1,keepdims=True)
    if ring:                                                # the seam: border points of both ends lie on each other, no bevel there
        for e in(B[:,0].min(),B[:,0].max()):
            k=np.where(np.abs(B[:,0]-e)<1e-6)[0];V[k]=oU(np.c_[np.full(len(k),e),U[k,1]],of(np.c_[np.full(len(k),e),U[k,1]]));N[k]=L.nrm(np.full(len(k),e/rr),U[k,1])
        keep=[];sk=set(np.where(skip)[0])
        for q_,(t,c) in enumerate(zip(TT,CC)):
            if q_>=len(F) and ((q_-len(F))//4) in sk:continue
            keep.append(q_)
        TT=[TT[i] for i in keep];CC=[CC[i] for i in keep]
    TT=np.array(TT);gn=np.cross(V[TT[:,1]]-V[TT[:,0]],V[TT[:,2]]-V[TT[:,0]]);fl=(gn*N[TT].sum(1)).sum(1)<0;TT[fl]=TT[fl][:,::-1];P.add(V,N,TT,CC,bone)
    return B
def tube(P,L,ts,n,col,off=0.,bone=None,a0=0.,rib=None,capped=(0,0)):
    """plain closed surface of a loft; rib(t) more radius"""
    a=np.linspace(0,2*np.pi,n,endpoint=False)+a0;V=[];N=[]
    for t in ts:nn=L.nrm(a,np.full(n,t));V.append(L.at(a,np.full(n,t))+nn*(off+(rib(t) if rib else 0)));N.append(nn)
    F=[];C=[]
    for i in range(len(ts)-1):
        for j in range(n):q=[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])];c=col(i,j) if callable(col) else col;C+=[c,c]
    V=np.concatenate(V);N=np.concatenate(N);F=np.array(F)
    if rib:N=vnorm(V,F);
    for e,on in((0,capped[0]),(len(ts)-1,capped[1])):
        if on:c=len(V);V=np.r_[V,[V[e*n:(e+1)*n].mean(0)]];N=np.r_[N,[nz(V[-1]-V[(1 if e==0 else e-1)*n:((1 if e==0 else e-1)+1)*n].mean(0))]];F=np.r_[F,[(c,e*n+j,e*n+(j+1)%n) for j in range(n)]];C+=[col(e,0) if callable(col) else col]*n
    ref=np.concatenate([L.nrm(a,np.full(n,t)) for t in ts]+[N[len(ts)*n:]]) ;gn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(gn*ref[F].sum(1)).sum(1)<0;F[fl]=F[fl][:,::-1]
    if rib:N=vnorm(V,F)
    P.add(V,N,F,C,bone)
def hose(P,path,r,col,n=8,rib=0.,bone=None,step=4.,flat=1.,up=(0,0,1)):
    p=np.array(path,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];m=max(4,int(l[-1]/step));t=np.linspace(0,l[-1],m);c=np.stack([PI(l,p[:,i])(t) for i in range(3)],1);d=np.gradient(c,axis=0);V=[];N=[]
    for i in range(m):
        a=nz(d[i]);u=nz(np.cross(a,up));v=np.cross(u,a);rr=(r(t[i]/l[-1]) if callable(r) else r)+(rib if i%2 else 0)
        for j in range(n):w=2*np.pi*j/n;q=u*math.cos(w)+v*math.sin(w)*flat;V.append(c[i]+q*rr);N.append(nz(q))
    F=[]
    for i in range(m-1):
        for j in range(n):q=[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    V=np.array(V);N=np.array(N);F=np.array(F);gn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(gn*N[F].sum(1)).sum(1)<0;F[fl]=F[fl][:,::-1];P.add(V,N,F,[col]*len(F),bone)
