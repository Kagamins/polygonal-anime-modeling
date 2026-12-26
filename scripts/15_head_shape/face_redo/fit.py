"""fit.py: lays the clean head (proto.py) on one character's drawing and body. Everything in unit E, z from the iris plane.
1 eyes, mouth and brows to the places of the drawing (thin-plate spline, front view); 2 every height is widened or narrowed to the drawn outline; 3 centre line bent to the character's profile; 4 neck to the body's neck; 5 crown closed with rows of quads."""
from land import *;import proto,pickle,sys
from warp import curve,resample,R_ss as ss
from scipy.interpolate import RBFInterpolator,PchipInterpolator
from scipy.spatial import cKDTree
from head_shape import lowpass
from headlib import raster
SIL=([0,.03,.077,.133,.225,.317,.41,.50,.686,.87,1.0,1.2],[0,.055,.15,.244,.36,.46,.54,.59,.65,.68,.69,.70])
def out(k):
    if k=='silver':h,w=np.array(SIL)
    elif D[k].get('table'):h,w=np.array(D[k]['table'])
    elif D[k].get('like'):return out(D[k]['like'])
    else:q=E(k,D[k]['out']);q[0]=[0,0];w,h=q.T
    top={'leon':(.735,.73,.70),'silver':(.70,.695,.66),'protag':(.765,.76,.72)}.get(k) or tuple(w[-1]*q for q in(1.005,1.,.95));ok=h<1.38;h,w=np.array(h)[ok],np.array(w)[ok];return PchipInterpolator(np.r_[h,1.42,1.6,1.8],np.r_[w,top])
DZ=dict(leon=([0,2],[0,0]),silver=([-.1,.1,.35,.5,.6,.72,.95,1.1],[.085,.085,.085,.06,.03,.015,.01,0]),protag=([-.1,.1,.35,.5,.6,.72,.95,1.1],[.01,.01,-.005,-.02,-.025,-.02,-.01,0]))
HAIR=dict(leon=('03 Part and fringe','04 Mantle of hair'),silver=('41 Hair',),protag=('03 Electric crest','04 Swept layers'))
NECK=dict(leon=(.485,-1.50,-.50),silver=(.372,-1.20,-.36),protag=(.385,-1.30,-.52))   # half width, back, front at the bottom of the neck
DEEP=dict(leon=.0,silver=.0,protag=.0)
class Fit:
    def __init__(s,k):
        s.k=k;s.l=l=L(k);O=s.O=proto.load();H=O['Head'];d=D[k];v=H['v'];sk=H['mat']=='skin';w_,f_,inv=R_.weld(v,H['f'][sk]);s.eyes=[]
        s.zi=(l.gr[:,2].mean())/l.e;A=[];T=[];top=curve(E(k,d['top']),60);bot=curve(E(k,d['bot']),60)
        ey=[np.array(q) for q in boundary(f_) if 15<len(q)<40 and w_[q][:,1].mean()>.8];assert len(ey)==2;s.loop=[w_[q] for q in ey]
        for q in ey:
            p=w_[q][:,:2].copy();sg=np.sign(p[:,0].mean());p*=[sg,1];n=len(q);i=int(np.argmin(p[:,0]));o=int(np.argmax(p[:,0]));a=[(i+j)%n for j in range((o-i)%n+1)];b=[(i-j)%n for j in range((i-o)%n+1)]
            if p[a][:,1].mean()<p[b][:,1].mean():a,b=b,a
            for arc,t,c in((a,top,0),(b,bot,1)):u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[arc],axis=0),axis=1))];A.append((p[arc]*[sg,1])[c:len(arc)-c]);T.append((resample(t,u/u[-1])*[sg,1])[c:len(arc)-c])
        m=O['Mouth_Line']['v'];mx=np.abs(m[:,0]).max();my=np.median(m[:,1]);mt=E(k,[(d['mouth'][1],d['mouth'][2])])[0];A.append([[-mx,my],[mx,my],[0,my]]);T.append([[-mt[0],mt[1]],mt,[0,mt[1]]])
        # brows: the ridge goes with them
        B_=O['Eyebrows']['v'];r=B_[B_[:,0]>0];bx=np.linspace(r[:,0].min()+.01,r[:,0].max()-.01,5);by=np.array([r[np.argsort(np.abs(r[:,0]-x))[:8],1].mean() for x in bx]);up,lo=curve(E(k,d['brow']['up']),30),curve(E(k,d['brow']['lo']),30);md=(up+lo)/2;tb=resample(md,np.linspace(.02,.98,5))
        for sg in(-1,1):A.append(np.c_[sg*bx,by]);T.append(tb*[sg,1])
        fix=[(0,.64),(.08,.62),(-.08,.62),(0,.52),(0,0),(0,.16),(.12,.0),(-.12,.0)]+[(x,y) for x in(-1.,1.) for y in(-.3,.1,.5,.9,1.3,1.7)]+[(x,y) for x in(-.6,-.3,0,.3,.6) for y in(1.55,1.9,-.4)];A.append(fix);T.append(fix);A=np.concatenate(A);T=np.concatenate(T);s.rbf=RBFInterpolator(A,T-A,kernel='thin_plate_spline',smoothing=1e-4);print(k,'features moved up to %.1f mm'%(np.linalg.norm(T-A,axis=1).max()*l.e*1000))
        s.wo=PchipInterpolator(np.arange(0,2.0,.04),np.ones(50));s.tgt=out(k);s.outline(w_[np.unique(f_)],f_,w_)
        n=np.zeros_like(w_);c=np.cross(w_[f_[:,1]]-w_[f_[:,0]],w_[f_[:,2]]-w_[f_[:,0]]);[np.add.at(n,f_[:,i],c) for i in range(3)];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;p=w_;de=cKDTree(np.concatenate(s.loop)[:,:2]).query(p[:,:2])[0];ok=(n[:,2]>.15)&(de>.05)&~((np.abs(p[:,0])<.16)&(p[:,1]>.45)&(p[:,1]<.95))&(p[:,1]>.02)&(p[:,1]<1.75);s.z=RBFInterpolator(np.c_[np.abs(p[ok,0]),p[ok,1]],p[ok,2],kernel='thin_plate_spline',smoothing=.01)
    def jaw(s,p,z):
        """1 where a point belongs to the face and skull, 0 on neck and under the jaw"""
        return 1.
    def outline(s,V,f,W_):
        """front half width of the moved head at each height, without the neck"""
        nk=s.O['Head']['neck'];H=s.O['Head'];t=cKDTree(H['v']);nw=nk[t.query(W_)[1]];keep=~(((nw>.02)|(W_[:,2]<-.72)&(W_[:,1]<.5))[f].any(1));P=W_.copy();P[:,:2]+=s.rbf(P[:,:2]);lo=np.array([-1.2,-.2]);D_,_=raster(P,f[keep],[[1,0,0],[0,1,0],[0,0,1]],lo,[1.2,2.1],.004);hs=np.arange(.0,1.75,.03);w=[]
        for h in hs:
            r=np.where(np.isfinite(D_[int((h+.2)/.004)]))[0];w.append((r.max()-r.min())*.002 if len(r) else np.nan)
        w=np.array(w);ok=np.isfinite(w)&(w>.02);g=np.where(ok,s.tgt(hs)/np.where(ok,w,1),np.nan);g[hs<.07]=np.nan;ok=np.isfinite(g);g=np.interp(hs,hs[ok],g[ok]);g=np.convolve(np.pad(g,2,mode='edge'),[.1,.2,.4,.2,.1],'valid');s.g=PchipInterpolator(hs,g);s.w=PchipInterpolator(hs,np.interp(hs,hs[np.isfinite(w)],w[np.isfinite(w)]));print('  width x',np.round(g[::6],3))
    def __call__(s,P,neck=None):
        P=np.asarray(P,float);k=s.k;n=np.zeros(len(P)) if neck is None else neck;p=P[:,:2];back=-P[:,2];w=(1-ss(.62,1.0,back))*ss(-.35,-.05,p[:,1]);q=p+s.rbf(p)*w[:,None];h=np.clip(q[:,1],0,1.7);x=np.abs(q[:,0]);r=ss(.35,.95,x/np.maximum(s.w(h),.05));low=1-ss(.10,.30,h);r=np.maximum(r,low*ss(0,.7,x/np.maximum(s.w(h),.05)));sc=1+(s.g(h)-1)*r;o=P.copy();o[:,0]=q[:,0]*sc;o[:,1]=q[:,1]
        az=lambda a:np.c_[np.abs(a[:,0]),np.clip(a[:,1],0,1.75)];o[:,2]+=np.clip(s.z(az(q))-s.z(az(p)),-.12,.12)*w
        o[:,2]+=np.interp(q[:,1],*DZ[k])*(1-ss(.25,.75,x))*(1-ss(.5,.9,back))*(1-np.clip(n,0,1))
        hw,zb,zf=NECK[k];dz=(s.l.gr[:,2].mean())/s.l.e*0
        bot=np.clip((.36-P[:,1])/.55,0,1);t=np.maximum(n,0)*bot;o[:,0]*=1+(hw/.475-1)*t;o[:,2]+=((zb+(P[:,2]+1.45)/(1.45-.45)*(zf-zb))-P[:,2])*t;return o
def under(v,f,nw,ny=-.42,mirror=None):
    """faces of the neck and of the underside of the jaw. The border is one path of edges along the crease of the jawline, from the middle of the chin to the back end of the jaw on both sides"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;E_={}
    for i,t in enumerate(f):
        for a,b in((0,1),(1,2),(2,0)):E_.setdefault(tuple(sorted((t[a],t[b]))),[]).append(i)
    ed=[(a,b,q) for (a,b),q in E_.items() if len(q)==2];ab=np.array([(a,b) for a,b,_ in ed]);cr=np.array([1-n[q[0]]@n[q[1]] for _,_,q in ed]);m=(v[ab[:,0]]+v[ab[:,1]])/2;low=np.array([min(n[q[0]][1],n[q[1]][1]) for _,_,q in ed]);L_=np.linalg.norm(v[ab[:,0]]-v[ab[:,1]],axis=1);bad=(m[:,1]>.75)|(np.minimum(nw[ab[:,0]],nw[ab[:,1]])>.5);co=L_*(.04+np.exp(-9*cr))*np.where(bad,50,1);N=len(v);W=coo_matrix((np.r_[co,co],(np.r_[ab[:,0],ab[:,1]],np.r_[ab[:,1],ab[:,0]])),(N,N)).tocsr()
    mid=np.where((np.abs(v[:,0])<.02)&(v[:,1]<.2)&(v[:,2]>-.42)&(nw<.01))[0];st=mid[np.argmin(v[mid,1])];wall=set();P=[]
    for sg in(-1,1):
        near=np.zeros(len(v),bool);near[f[nw[f].max(1)>.01]]=True;c=np.where(near&(sg*v[:,0]>.2)&(v[:,2]>-1.12)&(v[:,2]<-.8))[0];en=c[np.argmax(v[c,1])];_,pr=dijkstra(W,indices=st,return_predecessors=True);q=en;pth=[q]
        while q!=st:wall.add(tuple(sorted((q,pr[q]))));q=pr[q];pth.append(q)
        P.append(pth)
    if mirror is not None:      # same way on both sides
        P[1]=[int(mirror[i]) for i in P[0]];wall={tuple(sorted(q)) for p in P for q in zip(p[:-1],p[1:])}
    U=nw[f].max(1)>.6;todo=list(np.where(U)[0]);nb={}
    for e_,q in E_.items():
        if e_ in wall:continue
        for a in q:
            for b in q:
                if a!=b:nb.setdefault(a,[]).append(b)
    up=v[f].mean(1)[:,1]
    while todo:
        i=todo.pop()
        for j in nb.get(i,[]):
            if not U[j] and (nw[f[j]].max()>.01 or (v[f[j],2].mean()>-1.05 and up[j]<.6)):U[j]=True;todo.append(j)
    ct=v[f].mean(1);cand=(n[:,1]<ny)&(ct[:,1]<.52)&(ct[:,2]<-.24)
    todo=list(np.where(U)[0]);nb2={}
    for q in E_.values():
        for a in q:
            for b in q:
                if a!=b:nb2.setdefault(a,[]).append(b)
    while todo:
        i=todo.pop()
        for j in nb2.get(i,[]):
            if not U[j] and cand[j]:U[j]=True;todo.append(j)
    for _ in range(2):
        for i in range(len(f)):
            if not U[i] and sum(U[j] for j in nb2.get(i,[]))>=2 and ct[i,1]<.5 and ct[i,2]<-.24:U[i]=True
    return U,P
def cap(v,f,n0=None,hair=None,cols=24,rows=4,top=2.08):
    """crown: cut along a tilted plane, rim smoothed, four rows of quads and a 6 x 6 block"""
    pl=lambda p:p[:,1]-(1.72+(p[:,2]+.25)*.42);f=f[(pl(v)[f]<0).all(1)];cc=R_.comps(len(v),f)[f[:,0]];f=f[cc==np.bincount(cc).argmax()];Lp=max((q for q in boundary(f) if v[q][:,1].mean()>1),key=len);Lp=np.array(Lp);Q,u=lowpass(v[Lp],6);v=v.copy();v[Lp]=np.array([Q[int(round(a*256))%256] for a in u]);c=Q.mean(0);A=np.array([0,top,-.78]);ang=lambda p:np.arctan2(p[:,2]-c[2],p[:,0]-c[0]);aQ=np.unwrap(ang(Q));sg=np.sign(aQ[-1]-aQ[0]);aa=aQ[0]+sg*np.arange(cols)*2*np.pi/cols;R=np.c_[[np.interp(sg*(aa-aQ[0]),np.maximum.accumulate(sg*(np.r_[aQ,aQ[0]+sg*2*np.pi]-aQ[0])),np.r_[Q[:,i],Q[0,i]]) for i in range(3)]].T
    ring=[c+(R-c)*np.cos(t)**.62+(A-c)*np.sin(t)**.92+.05*np.sin(2*t)*np.clip(-(R[:,2]-c[2])/.5,0,1)[:,None]*np.array([0,.8,-.6]) for t in np.linspace(0,np.pi/2,rows+2)[1:-1]*.90];n=cols//4;last=ring[-1];G=np.zeros((n+1,n+1,3));o=[(0,j) for j in range(n)]+[(i,n) for i in range(n)]+[(n,n-j) for j in range(n)]+[(n-i,0) for i in range(n)];idx={o[i]:i for i in range(cols)}
    for i in range(1,n):
        for j in range(1,n):a,b=i/n,j/n;G[i,j]=(1-a)*last[idx[0,j]]+a*last[idx[n,j]]+(1-b)*last[idx[i,0]]+b*last[idx[i,n]]-((1-a)*(1-b)*last[idx[0,0]]+(1-a)*b*last[idx[0,n]]+a*(1-b)*last[idx[n,0]]+a*b*last[idx[n,n]]);G[i,j]+=(A-last.mean(0))*16*a*(1-a)*b*(1-b)
    b0=len(v);N=[*np.concatenate(ring)];off=lambda r,c_:b0+r*cols+c_%cols;inner={}
    for i in range(1,n):
        for j in range(1,n):inner[i,j]=b0+len(N);N.append(G[i,j])
    fs=[];ar=sg*(np.unwrap(ang(v[Lp]))-aa[0]);ar=ar if ar[-1]>ar[0] else ar[::-1];Lq=Lp if sg*(np.unwrap(ang(v[Lp]))[-1]-np.unwrap(ang(v[Lp]))[0])>0 else Lp[::-1];m=len(Lq);i=j=0;ca=2*np.pi/cols;j0=int(round(ar[0]/ca))
    while i<m or j<cols:
        ni=(ar[i+1] if i+1<m else ar[0]+2*np.pi) if i<m else 1e9;nj=(j0+j+1)*ca if j<cols else 1e9
        if ni<=nj:fs.append((Lq[i%m],off(0,j0+j),Lq[(i+1)%m]));i+=1
        else:fs.append((Lq[i%m],off(0,j0+j),off(0,j0+j+1)));j+=1
    at=lambda i,j:off(rows-1,idx[i,j]) if (i,j) in idx else inner[i,j];qd=[(off(r,c_),off(r+1,c_),off(r+1,c_+1),off(r,c_+1)) for r in range(rows-1) for c_ in range(cols)]+[(at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)) for i in range(n) for j in range(n)];fs+=[t for q in qd for t in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]
    v=np.r_[v,np.array(N)];fs=np.array(fs);ce=np.array([0,1.1,-.65]);nn=np.cross(v[fs[:,1]]-v[fs[:,0]],v[fs[:,2]]-v[fs[:,0]]);bad=((v[fs].mean(1)-ce)*nn).sum(1)<0;fs[bad]=fs[bad][:,::-1]
    from head_shape import settle
    v=settle(v,np.r_[f,fs],ss(1.35,1.65,v[:,1]-.25*np.clip(-v[:,2]-.2,-1,0)+.35*np.clip(-v[:,2]-.5,0,1)),25)
    # one round skull for every head: the crown and the upper back follow an egg
    hw=np.abs(v[(v[:,1]>1.15)&(v[:,1]<1.5)][:,0]).max();o_=np.array([0,1.10,-.80]);d=v-o_;r=np.linalg.norm(d,axis=1);u_=d/r[:,None];ax_=np.c_[np.full(len(v),hw),np.full(len(v),.99),np.where(u_[:,2]>0,1.035,.74)];p_=2.25;R_e=1/((np.abs(u_)/ax_)**p_).sum(1)**(1/p_);wb=np.clip(-u_[:,2],0,1);we=ss(1.45-.30*wb,1.85-.45*wb,v[:,1])[:,None];v=v+(o_+u_*R_e[:,None]-v)*we
    v=settle(v,np.r_[f,fs],ss(1.22,1.40,v[:,1])*(1-ss(1.75,1.95,v[:,1])),20)
    if hair is not None:   # stay under the hair
        for i in range(len(v)):
            if v[i,1]<1.2 or v[i,2]>-.15 and i<b0:continue
            d=v[i]-ce;Ln=np.linalg.norm(d);u_=d/Ln;w=hair-ce;pr=w@u_;m_=(np.linalg.norm(w-pr[:,None]*u_,axis=1)<.07)&(pr>.3)
            if m_.any() and Ln>pr[m_].max()-.06:v[i]=ce+u_*max(pr[m_].max()-.06,.3)
    return v,np.r_[f,fs],b0
if __name__=='__main__':
    import cv2;exec(open('m2.py').read().split('R={}')[0]);rows=[]
    for k in(sys.argv[1:] or NM):
        s=Fit(k);H=s.O['Head'];sk=H['mat']=='skin';v,f,inv=R_.weld(s(H['v'],H['neck']),H['f'][sk]);l=s.l;hn=HAIR[k];hair=(np.concatenate([l.b[n]['v'] for n in hn])-[l.x0,l.chin,l.gr[:,2].mean()])/l.e;v,f,b0=cap(v,f,hair=hair);print('  points',len(v),'tris',len(f),'open',[len(q) for q in boundary(f)]);old=(l.v-[l.x0,l.chin,l.gr[:,2].mean()])/l.e;c=np.array([0,1.,-.4])
        for a,b in((old,l.f),(v,f)):rows.append(np.hstack([shade(a,b,y,c=c,half=1.45,mm=2.9/420)[0][:419,:419] for y in(0,-40,-90,-150)]))
    cv2.imwrite('p.jpg',np.vstack(rows))
