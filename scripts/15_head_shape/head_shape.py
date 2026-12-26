# forehead, trim, back of the head, ear, smoothing
"""head_shape.py: (1) rolls a flat forehead slab back at the temples, (2) closes a face mask with a low back of the head that grows out of the mask's own rim.
Works on plain arrays in bind space: front = +z, up = +y. E = chin to the middle of the iris."""
import numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
import forehead_check as fc
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
FALL=([0,.2,.4,.5,.6,.7,.8,1.],[0,.014,.066,.118,.215,.33,.47,.9])   # how far the skin lies behind the centre line, by distance to the side (both in E): mean of the two good heads
CROWN=([1.35,1.5,1.6,1.7,1.8,1.9,2.0,2.08],[0,.02,.06,.115,.19,.31,.50,.80])   # how far the centre line itself has gone back, by height
def forehead(S,F,E,lo=1.05,hi=1.27,keep=.9,crown=1.0):
    """displacement in z for every skin point. The centre line stays; heights under `lo` stay."""
    fr=fc.frame(S,F,E);e=fr['e'];x=np.abs(S[:,0]-fr['x0'])/e;h=(S[:,1]-fr['chin'])/e;hs=np.arange(.9,2.3,.01);c=fc.depth(fr,0,hs);ok=np.isfinite(c);c=np.interp(hs,hs[ok],c[ok])
    # what the brow line already does at the temple is kept, if it falls back more than the mean
    xs=np.arange(.3,.72,.05);own=np.array([(fc.depth(fr,0,1.2)-fc.depth(fr,q,1.2))/e for q in xs]);own=np.where(np.isfinite(own),own,0);T=np.interp(x,*FALL);T=np.maximum(T,np.interp(x,xs,np.minimum(own,np.interp(xs,*FALL)+.05),left=0,right=0)*keep)
    c0=np.interp(1.35,hs,c);cc=np.interp(h,hs,c);cc=np.where(h>1.35,np.minimum(cc,c0-crown*e*np.interp(h,*CROWN)),cc);zt=cc-e*T*(1+.25*np.clip(h-1.35,0,None))
    k=.002;d=S[:,2]-zt;soft=np.where(d>4*k,d,k*np.log1p(np.exp(np.clip(d/k,-30,30))));w=ss(lo,hi,h);dz=-soft*w;side=ss(.56,.68,x)*ss(1.0,1.18,h)*(1-ss(1.6,1.9,h));dent=np.clip(-d,0,.03)*(1-ss(.72,.84,x));dz=dz+dent*side
    dz[(S[:,2]<fr['D'][np.isfinite(fr['D'])].max()-e*1.6)]=0;return dz,fr
def trim(S,F,fr,depth,temple=None):
    """drop the ragged sides of a mask: everything further back than `depth` E behind the brow (`temple` E above the eye, where a folded strip has to go)"""
    brow=np.nanmax(fc.depth(fr,0,np.arange(1.2,1.45,.02)));h=(S[:,1]-fr['chin'])/fr['e'];lim=depth+((temple if temple else depth)-depth)*ss(1.0,1.22,h);return F[((S[:,2]>brow-lim*fr['e'])[F]).all(1)]
EAR=np.array([(.14,.86),(.44,1.),(.80,.94),(1.,.72),(.93,.47),(.68,.23),(.37,0),(.13,.05),(.05,.33),(.02,.60)])     # (towards the back, up), front edge first
def ear(h,w=.64,flare=.27,depth=.055):
    """44 quads, five rings of ten. Local axes: x = towards the back, y = up, z = out of the head; h = height in metres. Ring 0 is the open base."""
    o=EAR*[w,1];c=np.array([.40*w,.50]);z=flare*w*(EAR[:,0]**1.2)+.05;ring=lambda k,dz,cc=c:np.c_[cc+(o-cc)*k,dz];b=np.array([.30*w,.48])
    R=[ring(.74,0*z,b),ring(.90,z*.55,b),ring(1.,z),ring(.80,z+.010),ring(.55,z*.75-depth+.02)];V=np.concatenate(R)*h;n=10;Q=[(r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i) for r in range(4) for i in range(n)];Q+=[tuple(40+a for a in t) for t in((0,1,2,9),(9,2,3,8),(8,3,4,7),(7,4,5,6))]
    return V,np.array(Q)
def settle(V,F,w,it=10):
    """Taubin smoothing (no shrinking) of points with weight w: takes the edge out of the join"""
    from scipy.sparse import coo_matrix,diags
    e=np.r_[F[:,:2],F[:,1:],F[:,[2,0]]];e=np.unique(np.r_[e,e[:,::-1]],axis=0);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A;V=V.copy();w=np.where(np.asarray(A.sum(1)).ravel()>0,w,0)[:,None]
    for _ in range(it):
        for k in(.55,-.57):V+=k*w*(A@V-V)
    return V
def smooth(dz,F,n,it=6):
    N=[[] for _ in range(n)]
    for f in F:
        for a,b in((0,1),(1,2),(2,0)):N[f[a]].append(f[b]);N[f[b]].append(f[a])
    for _ in range(it):dz=np.array([.5*dz[i]+.5*np.mean(dz[N[i]]) if N[i] and dz[i]!=0 else dz[i] for i in range(n)])
    return dz
def boundary(F):
    c=set()
    for f in F:c|={(f[0],f[1]),(f[1],f[2]),(f[2],f[0])}
    nx=defaultdict(list)
    for a,b in c:
        if(b,a) not in c:nx[a].append(b)
    L=[]
    while nx:
        s=next(iter(nx));l=[s];v=s
        while v in nx:
            w=nx[v].pop()
            if not nx[v]:del nx[v]
            if w==s:break
            l.append(w);v=w
        L.append(l)
    return L
def lowpass(P,n):
    """closed curve through P, evenly fine, only its first n waves"""
    d=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1))];t=np.arange(256)/256*d[-1];Q=np.c_[[np.interp(t,d,np.r_[P[:,i],P[:1,i]]) for i in range(3)]].T;f=np.fft.fft(Q,axis=0);f[n+1:-n]=0;return np.fft.ifft(f,axis=0).real,d[:-1]/d[-1]
def back(V,rim,fr,cols=24,rows=4,top=2.08,deep=.90,side=.05,hair=None,gap=.004):
    """rim: ordered point numbers of the open edge. Returns new points (rim first), faces, and the snapped rim positions."""
    P=V[rim];e=fr['e'];Q,u=lowpass(P,7);snap=np.array([Q[int(round(a*256))%256] for a in u])
    # columns: even angle round the axis that runs through the head from front to back
    C=np.array([fr['x0'],fr['chin']+1.02*e]);ang=lambda p:np.arctan2(p[:,1]-C[1],p[:,0]-C[0]);aQ=np.unwrap(ang(Q));sg=np.sign(aQ[-1]-aQ[0]);A=aQ[0]+sg*np.arange(cols)*2*np.pi/cols;R=np.c_[[np.interp(sg*(A-aQ[0]),np.maximum.accumulate(sg*(np.r_[aQ,aQ[0]+sg*2*np.pi]-aQ[0])),np.r_[Q[:,i],Q[0,i]]) for i in range(3)]].T
    brow=np.nanmax(fc.depth(fr,0,np.arange(1.2,1.45,.02)));zb=brow-deep*top*e;up=np.sin(A);crown=fr['chin']+top*e;ytop=R[np.argmax(up),1]
    lift=max(crown-ytop,0);rows_=[];th=np.linspace(0,np.pi/2,rows+2)[1:-1]*.93
    for t in th:
        s,cz=np.sin(t),np.cos(t);xy=R[:,:2]-C
        f=cz**.80;g=1+side*np.sin(2*t)*np.abs(np.cos(A));xy=xy*np.c_[f*g,f*np.where(up<0,1-.10*np.sin(2*t)*-up,1)]
        xy[:,1]+=np.clip(up,0,1)**1.5*lift*np.sin(np.clip(2.2*t,0,np.pi))*1.0+ .10*e*s*s     # the back of the head sits a little higher than its middle
        zz=R[:,2]+(zb-R[:,2])*s+np.clip(-up,0,1)*.10*e*s*cz;rows_.append(np.c_[xy+C,zz])
    # closing grid: the last ring of 24 becomes a 6 x 6 block of quads, no star of triangles
    n=cols//4;ring=rows_[-1];G=np.zeros((n+1,n+1,3));o=[(0,j) for j in range(n)]+[(i,n) for i in range(n)]+[(n,n-j) for j in range(n)]+[(n-i,0) for i in range(n)];k0=int(np.argmin(np.abs(((A-3*np.pi/4)+np.pi)%(2*np.pi)-np.pi)))
    idx={o[i]:(k0+i)%cols for i in range(cols)}
    for i in range(1,n):
        for j in range(1,n):
            a,b=i/n,j/n;G[i,j]=(1-a)*ring[idx[0,j]]+a*ring[idx[n,j]]+(1-b)*ring[idx[i,0]]+b*ring[idx[i,n]]-((1-a)*(1-b)*ring[idx[0,0]]+(1-a)*b*ring[idx[0,n]]+a*(1-b)*ring[idx[n,0]]+a*b*ring[idx[n,n]]);G[i,j,2]-= (ring[:,2].min()-zb)*16*a*(1-a)*b*(1-b)*1.0
    m=len(rim);N=[*snap];off=lambda r,c:m+r*cols+c%cols
    for r in rows_:N+=[*r]
    base=len(N);inner={}
    for i in range(1,n):
        for j in range(1,n):inner[i,j]=len(N);N.append(G[i,j])
    N=np.array(N);faces=[]
    # one row of triangles takes the rim's many points down to the few columns
    ar=np.unwrap(ang(snap));ar=sg*(ar-A[0]);a0=ar[0];i=j=0;ca=lambda q:q*2*np.pi/cols;j0=int(round(ar[0]/(2*np.pi/cols)));
    while i<m or j<cols:
        ni=(ar[i+1] if i+1<m else ar[0]+2*np.pi) if i<m else 1e9;nj=ca(j0+j+1) if j<cols else 1e9
        if ni<=nj:faces.append((i%m,off(0,j0+j),(i+1)%m));i+=1
        else:faces.append((i%m,off(0,j0+j),off(0,j0+j+1)));j+=1
    quads=[]
    for r in range(rows-1):
        for c in range(cols):quads.append((off(r,c),off(r+1,c),off(r+1,c+1),off(r,c+1)))
    at=lambda i,j:off(rows-1,idx[i,j]) if (i,j) in idx else inner[i,j]
    for i in range(n):
        for j in range(n):quads.append((at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)))
    for q in quads:faces+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    faces=np.array([f for f in faces if len(set(f))==3]);cen=np.array([C[0],C[1],(brow+zb)/2]);fn=np.cross(N[faces[:,1]]-N[faces[:,0]],N[faces[:,2]]-N[faces[:,0]]);bad=((N[faces].mean(1)-cen)*fn).sum(1)<0
    if bad.mean()>.5:faces=faces[:,::-1];bad=~bad
    if hair is not None:
        t=cKDTree(hair);  # keep under the hair
        for i in range(m,len(N)):
            d=N[i]-cen;L=np.linalg.norm(d);u_=d/L;w=hair-cen;pr=w@u_;off2=np.linalg.norm(w-pr[:,None]*u_,axis=1);near=(off2<.008)&(pr>.03)
            if near.any():
                lim=pr[near].min()-gap
                if L>lim:N[i]=cen+u_*lim
        t=np.zeros(len(N),bool)
    return N,faces,dict(quads=len(quads),tris=len(faces),turned=int(bad.sum()),m=m)
