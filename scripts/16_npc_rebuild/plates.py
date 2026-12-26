"""plates.py: plate helpers shared by the bodies built from plates on lofts (first written for the envoy)"""
from kit import *;import jk
H=pi/2
flat=lambda *p:[(a,T(t)) for a,t in p]
mir=lambda P:[(2*pi-a,t) for a,t in P]
def lr(q,L,P,*a,**k):plate(q,L,P,*a,**k);plate(q,L,mir(P),*a,**k)
def band(q,L,up,lo,off,wall,colr,bev=2.2,step=9,smooth=.55,h=None,**k):
    """closed plate all round between two border lines, each a list of (angle, height)"""
    f,g=edges(pyof(up)),edges(pyof(lo));w=lambda P:sorted({(a if a<3*H else a-2*pi) for a,_ in pyof(P)});m=lambda S:[a for a in S if -H+.03<a<3*H-.03]
    plate(q,L,[(-H,T(f(-H)))]+[(a,T(f(a))) for a in m(w(up))]+[(3*H,T(f(-H))),(3*H,T(g(-H)))]+[(a,T(g(a))) for a in m(w(lo))[::-1]]+[(-H,T(g(-H)))],off,wall=wall,step=step,bev=bev,col=colr,ring=True,smooth=smooth,h=h,**k)
def ring(q,L,pts,w,off,wall,colr,**k):
    """a seam that runs all the way round, w wide"""
    f=edges(pyof(pts));a=sorted({(x if x<3*H else x-2*pi) for x,_ in pyof(pts)}|set(np.linspace(-H,3*H,17)[1:-1]));P=[(x,T(f(x))) for x in a if -H+.03<x<3*H-.03];band(q,L,P,[(x,t-w) for x,t in P],off,wall,colr,**k)
def strip(L,pts,w):
    """a line of (angle, height) made w wide"""
    q=np.array(pts,float);tm=np.linspace(q[:,1].min(),q[:,1].max(),5);x0,x1,zb,zf,_=L.row(tm);r=float(np.mean((x1-x0)/4+(zf-zb)/4));p=np.c_[q[:,0]*r,q[:,1]];d=np.diff(p,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.c_[-d[:,1],d[:,0]];m=np.r_[n[:1],n[:-1]+n[1:],n[-1:]];s=np.r_[n[:1],n];m/=np.maximum((m*s).sum(1),.45)[:,None];a,b=p+m*w/2,p-m*w/2;o=np.r_[a,b[::-1]];return [(u/r,t) for u,t in o]
def one(q,L,P,w,off,c,st=11,wall=4.,bev=1.,**k):plate(q,L,strip(L,P,w),off,wall=wall,step=st,bev=bev,col=c,smooth=.7,**k)
def seam(q,L,P,w,off,c,st=11,wall=4.,bev=1.):lr(q,L,strip(L,P,w),off,wall=wall,step=st,bev=bev,col=c,smooth=.7)
def slab(q,top,low,cl,b=1.6,side=None,bone=None):
    m=len(top);solid(q,list(low)+list(top),[list(range(m,2*m)),list(range(m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],[cl]+[side or cl]*(m+1),b=b,bone=bone)
can=lambda p,o,n,R,cl,k=18,b=1.4,bone=None:cyl(p,o,n,R,cl,k,b=b,bone=bone)
def grid(q,G,cl,under=None,th=3.,nrm=None,bone=None,closed=False):
    """a sheet from an n x m field of points with a thickness (away from its normal) and closed rims"""
    G=np.asarray(G,float);n,m=G.shape[:2];V=G.reshape(-1,3);F=[]
    for i in range(n-1):
        for j in range(m-1):a,b,c,d=i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j;F+=[(a,b,c),(a,c,d)]
    F=np.array(F);N=vnorm(V,F)
    if nrm is not None and (N@np.asarray(nrm,float)).sum()<0:F=F[:,::-1];N=-N
    W=V-N*th;rim=[(0,j) for j in range(m)]+[(i,m-1) for i in range(1,n)]+[(n-1,j) for j in range(m-2,-1,-1)]+[(i,0) for i in range(n-2,0,-1)];r=[i*m+j for i,j in rim];k=len(V);q.add(V,N,F,[cl]*len(F),bone);q.add(W,-N,F[:,::-1],[under or cl]*len(F),bone)
    a=V[r];b=W[r];E=np.r_[a,b];L_=len(r);S=[(i,(i+1)%L_,L_+(i+1)%L_) for i in range(L_)]+[(i,L_+(i+1)%L_,L_+i) for i in range(L_)];S=np.array(S);M=vnorm(E,S);ce=V.mean(0);
    if ((M*(E-ce)).sum(1)).sum()<0:S=S[:,::-1];M=-M
    q.add(E,M,S,[cl]*len(S),bone)
def cloth(q,L,ts,n,cl,h=None,capped=(0,0),bone=None,a0=0.,back=None,wall=0.):
    """a closed cloth tube on a loft with folds: h(angle, py) is how far it stands out; back = colour of an inner side"""
    A=np.linspace(0,2*pi,n,endpoint=False)+a0;R=[]
    for t in ts:
        P=L.at(A,np.full(n,t));N=L.nrm(A,np.full(n,t));R.append(P+N*(np.array([h(a if a<=pi else a-2*pi,G0-t) for a in A])[:,None] if h else 0.))
    V=np.concatenate(R);F=[];C=[];m=len(ts)
    for i in range(m-1):
        for j in range(n):
            a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j;F+=[(a,b,c),(a,c,d)];k=cl(i,j) if callable(cl) else cl;C+=[k,k]
    F=np.array(F);N=vnorm(V,F);ref=np.concatenate([L.nrm(A,np.full(n,t)) for t in ts])
    if (N*ref).sum()<0:F=F[:,::-1];N=-N
    q.add(V,N,F,C,bone)
    for e,on in((0,capped[0]),(m-1,capped[1])):
        if on:
            r=V[e*n:(e+1)*n];c=r.mean(0);u=nz(c-V[(1 if e==0 else e-1)*n:((1 if e==0 else e-1)+1)*n].mean(0));W=np.r_[r,[c]];f=np.array([(j,(j+1)%n,n) for j in range(n)]);g=np.cross(W[f[:,1]]-W[f[:,0]],W[f[:,2]]-W[f[:,0]])@u<0;f[g]=f[g][:,::-1];q.add(W,np.tile(u,(n+1,1)),f,[on if isinstance(on,str) else (cl(0 if e==0 else m-2,0) if callable(cl) else cl)]*n,bone)
    if back:W=V-N*max(wall,.8);q.add(W,-N,F[:,::-1],[back]*len(F),bone)
    return V,N
def rib(q,L,P_,w,off,th,c,bone=None,b=None,step=9,att=None):
    """a flat strap w wide lying on a loft along (angle, t) points; off = height above it (number or one per point)"""
    P_=[(float(a),float(t)) for a,t in P_];o=np.broadcast_to(np.asarray(off,float),(len(P_),));p=np.array([L.at(np.array(a),np.array(t))+L.nrm(np.array(a),np.array(t))*k for (a,t),k in zip(P_,o)]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=max(3,int(l[-1]/step));u=np.linspace(0,l[-1],n);ak=np.array(P_);a_=np.interp(u,l,ak[:,0]);t_=np.interp(u,l,ak[:,1]);p=np.stack([PI(l,p[:,i])(u) for i in range(3)],1);N=L.nrm(a_,t_);N=np.array([nz(N[max(0,i-2):i+3].mean(0)) for i in range(n)]);g=np.gradient(p,axis=0);S=np.cross(g,N);S/=np.linalg.norm(S,axis=1)[:,None]
    rings(q,[[p[i]+S[i]*w/2,p[i]+S[i]*w/2+N[i]*th,p[i]-S[i]*w/2+N[i]*th,p[i]-S[i]*w/2] for i in range(n)],c,b=min(1.6,th*.5) if b is None else b,flat=30,bone=bone)
