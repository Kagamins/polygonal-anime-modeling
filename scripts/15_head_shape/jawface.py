# cheeks and jawline from the drawing; TARGET holds the half widths
"""jawface.py: cheeks and jawline of a face mask.
1 The skin is read as radius(angle round the head's axis, height). 2 The cheek part is smoothed on that grid; mouth, nose, eyes and the centre line stay. 3 Each height is scaled so that the front outline equals the drawn jawline. 4 The skin below the jaw corner is cut off exactly at the jawline: the under-jaw and the back grow from that edge."""
from head_shape import *;from headlib import *;import rim as R_
from scipy.sparse import coo_matrix,diags,kron,identity;from scipy.sparse.linalg import splu
from scipy.interpolate import PchipInterpolator,LinearNDInterpolator,RegularGridInterpolator
TARGET=dict(silver=([0,.03,.077,.133,.225,.317,.41,.50,.686,.87,1.0,1.2],[0,.055,.15,.244,.36,.46,.54,.59,.65,.68,.69,.70]),
            scarlet=([0,.023,.07,.165,.26,.355,.45,.64,.83,1.0,1.2],[0,.06,.14,.30,.45,.535,.63,.71,.735,.77,.79]),
            cyber=([0,.03,.077,.156,.236,.396,.556,.715,.875,1.0,1.2],[0,.08,.17,.29,.37,.47,.53,.58,.61,.62,.64]))
CORNER=dict(silver=.42,scarlet=.44,cyber=.42)
ROUND=.13   # radius of the chin tip, in E: the drawn jaw runs into a small arc, never into a point
def outline(k):
    T=PchipInterpolator(*TARGET[k])
    def g(h):
        h=np.asarray(h,float);u=np.clip(h,0,ROUND);arc=np.sqrt(np.clip(2*ROUND*u-u*u,0,None))*(1-ss(.05,.16,h));a=T(np.clip(h,0,None));return np.where(h<.16,(np.maximum(a,0)**6+arc**6)**(1/6),a)
    return g
def tuck(k,v,fr,idx,room=.03):
    """under-jaw points may not show beside the jawline from the front"""
    e=fr['e'];T=outline(k);h=(v[idx,1]-fr['chin'])/e;x=(v[idx,0]-fr['x0'])/e;lim=np.maximum(T(h)-room,.01);w=1-ss(CORNER[k]-.02,CORNER[k]+.12,h);nx=np.sign(x)*np.minimum(np.abs(x),lim);v=v.copy();v[idx,0]=fr['x0']+(x+(nx-x)*w)*e;
    if room>0:v[idx,1]=np.maximum(v[idx,1],fr['chin']+.012*e)
    return v
PH=np.radians(np.arange(-96,96.1,3));HH=np.arange(.02,1.2001,.02)
def grid(v,f,fr,zc):
    """outer radius on the grid, by casting from the axis"""
    e=fr['e'];o=np.full((len(PH),len(HH)),np.nan)
    for i,p in enumerate(PH):
        c,s=np.cos(p),np.sin(p);ax=np.array([[c,0,-s],[0,1,0],[s,0,c]]);q=v-[fr['x0'],0,zc];lo=np.array([-.003,fr['chin']]);D,_=raster(q,f,ax,lo,lo+[.006,1.22*e],.0005)
        for j,h in enumerate(HH):
            k=int(h*e/.0005);d=np.nanmax(D[k,4:8]) if np.isfinite(D[k,4:8]).any() else np.nan;o[i,j]=d/e if d>.2*e else np.nan
    return o
def second(n):return coo_matrix((np.r_[np.ones(n-2),-2*np.ones(n-2),np.ones(n-2)],(np.r_[range(n-2),range(n-2),range(n-2)],np.r_[range(n-2),range(1,n-1),range(2,n)])),(n-2,n))
def jawface(k,v,f,fr,weak=2.5e-3,axis=.80,side=.50,top=.98,count=45,inner=.055):
    e=fr['e'];T=outline(k);front=np.nanmax(fc.depth(fr,0,np.arange(1.2,1.45,.02)));zc=front-axis*e;R=grid(v,f,fr,zc);Rs=np.nanmean([R,R[::-1]],axis=0)
    P,Hh=np.meshgrid(PH,HH,indexing='ij');x=np.abs(np.nan_to_num(Rs,nan=.8)*np.sin(P));ey=[l for l in boundary(f) if 15<len(l)<40];ep=v[np.concatenate(ey)];eg=np.c_[np.abs(ep[:,0]-fr['x0'])/e,(ep[:,1]-fr['chin'])/e];de=cKDTree(eg).query(np.c_[x.ravel(),Hh.ravel()])[0].reshape(x.shape)
    front_=np.abs(P)<np.radians(70);hold=np.maximum.reduce([(1-ss(.13,.24,x))*ss(.27,.33,Hh)*(1-ss(.47,.53,Hh)),(1-ss(.17,.30,x))*ss(.44,.50,Hh),(1-ss(.0,.16,x))*(.35+.35*ss(.30,.45,Hh)),(1-ss(.05,.13,de)),ss(.95,1.10,Hh)])*front_;hold=np.maximum(hold,ss(1.05,1.15,Hh))
    # where the cheek hangs over the fold the data itself is the fault: trust it little
    W=np.where(np.isfinite(Rs),weak*(1/weak)**hold,0.);n,m=R.shape;A=kron(second(n),identity(m));B=kron(identity(n),second(m));K=A.T@A+B.T@B;S=splu((K+diags(W.ravel()+1e-9)).tocsc()).solve((W*np.nan_to_num(Rs)).ravel()).reshape(n,m)
    # outline
    cur=(S*np.sin(np.abs(P))).max(0);sc=T(HH)/cur;ramp=ss(np.radians(12),np.radians(58),np.abs(P));lowchin=1-ss(.10,.26,Hh);ramp=np.maximum(ramp,lowchin*ss(np.radians(0),np.radians(40),np.abs(P)));S2=S*(1+(sc-1)*ramp)
    for _ in range(4):cur=(S2*np.sin(np.abs(P))).max(0);S2=S2*(1+(T(HH)/cur-1)*ramp)
    # chin: one round section per height, as wide as the drawing and as deep as the jaw edge lies back
    i0=len(PH)//2;edge=np.argmax(S2*np.sin(np.abs(P)),axis=0);z0=S2[i0];ze=S2[edge,range(m)]*np.cos(PH[edge]);D=np.clip(z0-ze,.55*T(HH),1.5*T(HH));t=np.linspace(0,1,60)*np.pi/2
    for j in range(m):
        a=1-ss(.24,.40,HH[j])
        if a<=0:continue
        cx=T(HH[j])*np.sin(t)**.92;cz=z0[j]-D[j]*(1-np.cos(t));pc=np.arctan2(cx,cz);rc=np.hypot(cx,cz);r_=np.interp(np.abs(PH),pc,rc);lipfree=1-(1-ss(.13,.24,x[:,j]))*ss(.27,.33,HH[j]);S2[:,j]+=(r_-S2[:,j])*a*lipfree
    dl=np.where(np.isfinite(Rs),S2-Rs,np.nan);
    for j in range(m):
        ok=np.isfinite(dl[:,j]);dl[:,j]=np.interp(PH,PH[ok],dl[ok,j])
    dl*=(1-ss(.98,1.14,Hh));fd=RegularGridInterpolator((PH,HH),dl,bounds_error=False,fill_value=None)
    q=v-[fr['x0'],0,zc];ph=np.arctan2(q[:,0],q[:,2]);h=(v[:,1]-fr['chin'])/e;r=np.hypot(q[:,0],q[:,2]);d=fd(np.c_[np.clip(ph,PH[0],PH[-1]),np.clip(h,HH[0],HH[-1])])*e;new=np.maximum(r+d,.05*e);v2=v.copy();v2[:,0]=fr['x0']+np.sin(ph)*new;v2[:,2]=zc+np.cos(ph)*new
    # the edge: drawn jawline up to the corner, then up the side of the head at an even depth
    jm=np.argmax(S2*np.sin(np.abs(P)),axis=0);pj=np.abs(PH)[jm];ps=np.array([np.interp(-(axis-side),-(S2[i0:,j]*np.cos(PH[i0:])),PH[i0:]) for j in range(m)]);t=ss(CORNER[k]-.10,CORNER[k]+.16,HH);pe=np.minimum(pj,ps)*(1-t)+ps*t;pe=np.where(HH<.05,pj,pe)
    for _ in range(6):pe[2:-1]=(pe[1:-2]+2*pe[2:-1]+pe[3:])/4
    sf=RegularGridInterpolator((PH,HH),S2,bounds_error=False,fill_value=None);hh=np.linspace(.03,top,60);half=np.c_[np.interp(hh,HH,pe),hh];cur_=np.r_[np.c_[-half[::-1,0],half[::-1,1]],[[s_*np.interp(.03,HH,pe),q_] for s_,q_ in((-.8,.018),(-.55,.008),(-.28,.002),(0,.0),(.28,.002),(.55,.008),(.8,.018))],half]
    def place(c):
        r_=sf(np.c_[c[:,0],np.clip(c[:,1],HH[0],HH[-1])]);return np.c_[fr['x0']+np.sin(c[:,0])*r_*e,fr['chin']+c[:,1]*e,zc+np.cos(c[:,0])*r_*e]
    C=place(cur_);xl=np.abs(C[:,0]-fr['x0'])/e;hc=cur_[:,1];wl=1-ss(CORNER[k]-.16,CORNER[k]-.02,hc);xt=np.sign(cur_[:,0])*T(np.clip(hc,.0,None));zt=np.interp(hc,HH,z0-D);zt=np.where(hc<HH[0],z0[0]-D[0]*T(np.clip(hc,.0,None))/T(HH[0]),zt);C[:,0]+=wl*(fr['x0']+xt*e-C[:,0]);C[:,2]+=wl*(zc+zt*e-C[:,2])-.085*e*(1-ss(.0,.15,hc))
    dd=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];C=np.c_[[np.interp(np.linspace(0,dd[-1],count),dd,C[:,i]) for i in range(3)]].T
    # keep only skin well inside that edge
    poly=np.r_[cur_*[.8,1],[[.8*pe[-1],1.7],[-.8*pe[-1],1.7]]];from matplotlib.path import Path;pq=np.c_[ph*.8,h];ins=Path(poly).contains_points(pq);edge_=np.r_[cur_*[.8,1]];ds=cKDTree(np.c_[[np.interp(np.linspace(0,1,2000),np.linspace(0,1,len(edge_)),edge_[:,i]) for i in(0,1)]].T).query(pq)[0]
    ro=RegularGridInterpolator((PH,HH),np.where(np.isfinite(Rs),Rs,0),bounds_error=False,fill_value=None)(np.c_[np.clip(ph,PH[0],PH[-1]),np.clip(h,HH[0],HH[-1])]);under=(h<.34)&(r/e<ro-.045)&(np.abs(ph)>.25)
    keep=ins&(ds>inner)&~under&(h>.10);f2=f[keep[f].all(1)];cc=R_.comps(len(v),f2)[f2[:,0]];f2=f2[cc==np.bincount(cc).argmax()];L=np.array(max(boundary(f2),key=lambda l:np.ptp(v2[l],axis=0).sum()))
    # the inner rim from temple to temple
    a=int(np.argmin(((v2[L]-C[0])**2).sum(1)));b=int(np.argmin(((v2[L]-C[-1])**2).sum(1)));n_=len(L);r1=[(a+i)%n_ for i in range((b-a)%n_+1)];r2=[(a-i)%n_ for i in range((a-b)%n_+1)];rim=L[r1] if h[L[r1]].min()<h[L[r2]].min() else L[r2]
    base=len(v2);v3=np.r_[v2,C];A=list(rim);B=list(range(base,base+len(C)));tr=[];i=j=0
    while i<len(A)-1 or j<len(B)-1:
        if j==len(B)-1 or(i<len(A)-1 and np.linalg.norm(v3[A[i+1]]-v3[B[j]])<=np.linalg.norm(v3[A[i]]-v3[B[j+1]])):tr.append((A[i],B[j],A[i+1]));i+=1
        else:tr.append((A[i],B[j],B[j+1]));j+=1
    tr=np.array(tr);fn=np.cross(v3[tr[:,1]]-v3[tr[:,0]],v3[tr[:,2]]-v3[tr[:,0]]);bad=((v3[tr].mean(1)-[fr['x0'],fr['chin']+.6*e,zc])*fn).sum(1)<0;tr[bad]=tr[bad][:,::-1];f3=np.r_[f2,tr]
    return v3,f3,dict(S=S2,R=Rs,moved=np.abs(d).max()*1000,held=np.abs(dl[hold>.97]).max()*e*1000,edge=np.arange(base,base+len(C)))
