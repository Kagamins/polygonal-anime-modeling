"""kit.py: helpers shared by every body built in the pixels of its drawing. Front view: x to the left of the figure is +, py runs down; z + is the front."""
from jk import *;import jk
QS=[1.,1.,1.]      # coarser plates (step), hoses (step), turned parts (sides)
_pl,_ho=jk.plate,jk.hose
def plate(*a,step=9.,**k):return _pl(*a,step=step*QS[0],**k)
def hose(P,path,r,col,n=8,step=4.,**k):return _ho(P,path,r,col,n=max(5,round(n*min(1,QS[2]*1.02))),step=step*QS[1],**k)
T=lambda py:G0-py;pi=np.pi
rows=lambda R:[(T(r[0]),*r[1:]) for r in R]
w2=lambda q:(q[0] if q[0]>0 else q[0]+2*pi,q[1])
def fa(L,*a):return [(L.ang(x,T(py)),T(py)) for x,py in a]
def ba(L,*a):return [w2((L.ang(x,T(py),True),T(py))) for x,py in a]
def sa(L,*a):return [(L.angz(z,T(py)),T(py)) for z,py in a]
def ia(L,*a):return [(2*pi+L.angz(z,T(py),True),T(py)) for z,py in a]
def full(half):return half+[((-a if abs(a)<3.1415 else a),t) for a,t in half[::-1] if abs(a)>1e-6 and abs(abs(a)-pi)>1e-6]
def fullb(half):return half+[(2*pi-a,t) for a,t in half[::-1] if abs(a-pi)>1e-6]
def ringp(top,low,n=36):
    a=np.linspace(-pi/2,3*pi/2,n+1);return [(q,T(top(q))) for q in a]+[(q,T(low(q))) for q in a[::-1]]
def ringt(t0,t1,n=20):
    """ring on a limb: from t0 to t1, numbers or functions of the angle"""
    f=lambda t:t if callable(t) else (lambda q:t);a=np.linspace(-pi/2,3*pi/2,n+1);return [(q,f(t0)(q)) for q in a]+[(q,f(t1)(q)) for q in a[::-1]]
def edges(pts):
    a=np.array(pts,float);a=a[np.argsort(a[:,0])];a=np.r_[a[-1:]-[2*pi,0],a,a[:1]+[2*pi,0]];return lambda q:float(np.interp(q%(2*pi),a[:,0],a[:,1]))
def pyof(L):return [((a%(2*pi)),G0-t) for a,t in L]
def symedge(L):o=pyof(L);return edges(o+[(2*pi-a,y) for a,y in o if 1e-3<a<2*pi-1e-3 and abs(a-pi)>1e-3])
def P_(name,bone,mirror=True):return Part(name,bone,mirror)
def box2(p,poly,x0,x1,col,b=1.4,side=None,scale=.94):
    """outline in (z,py), from x0 (hidden) to x1; both numbers or functions of py"""
    q=np.array(poly,float);c=q.mean(0);f=lambda x,y:x(y) if callable(x) else x;t=c+(q-c)*scale;m=len(q);V=[(f(x0,y),T(y),z) for z,y in q]+[(f(x1,y),T(y),z) for z,y in t];solid(p,V,[list(range(m,2*m)),list(range(m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],[col,side or col]+[side or col]*m,b,out=((f(x0,c[1])+f(x1,c[1]))/2,T(c[1]),c[0]))
def boxz(p,poly,z0,z1,col,b=1.4,side=None,scale=.94,bone=None):
    """outline in (x,py), from z0 (hidden) to z1"""
    q=np.array(poly,float);c=q.mean(0);f=lambda z,x,y:z(x,y) if callable(z) else z;t=c+(q-c)*scale;m=len(q);V=[(x,T(y),f(z0,x,y)) for x,y in q]+[(x,T(y),f(z1,x,y)) for x,y in t];solid(p,V,[list(range(m,2*m)),list(range(m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],[col,side or col]+[side or col]*m,b,bone,out=(c[0],T(c[1]),(f(z0,*c)+f(z1,*c))/2))
def cyl(p,o,n,R,col,k=12,b=1.4,ph=0.,bone=None):
    k=max(6,round(k*QS[2])) if k>7 else k
    n=nz(n);u=nz(np.cross((0,1.,0),n)) if abs(n[1])<.9 else np.array((1.,0,0));v=np.cross(n,u);o=np.asarray(o,float);rings(p,[[o+n*h+(u*math.cos(2*pi*j/k+ph)+v*math.sin(2*pi*j/k+ph))*r for j in range(k)] for h,r in R],col,b=b,bone=bone,flat=8 if k<10 else 34)
def bolt(p,L,at,off,r=5.,c=('gd','st'),k=None,bone=None):
    k=k or (9 if r>3.5 else 7)
    """a round bolt on a loft at (angle, t): dark ring, bright middle"""
    a,t=at;o=L.at(np.array(a),t);n=L.nrm(np.array(a),t);cyl(p,o,n,[(off-3,r),(off+1.3,r*.92)],c[0],k,b=0,bone=bone);cyl(p,o,n,[(off,r*.52),(off+2.2,r*.42)],c[1],6,b=0,bone=bone)
def fbolt(p,o,n,r=5.,c=('gd','st'),k=9,bone=None):cyl(p,o,n,[(-3,r),(1.3,r*.92)],c[0],k,b=.5,bone=bone);cyl(p,o,n,[(0,r*.52),(2.2,r*.42)],c[1],7,b=.4,bone=bone)
def flipb(b):
    f=lambda k:k[:-2]+'_r' if k.endswith('_l') else k[:-2]+'.R' if k.endswith('.L') else k
    return {f(k):v for k,v in b.items()} if isinstance(b,dict) else ({'~':b} if not (isinstance(b,str) and (b.endswith('_l') or b.endswith('.L'))) else f(b))
def two(fn):
    """fn(sg) builds the left side with its own colours; the right side is built again and turned over, so both sides can differ"""
    for sg in(1,-1):
        n0=len(jk.PARTS);fn(sg)
        for p in jk.PARTS[n0:]:
            p.mirror=False;p.absx=True;p.name+='_L' if sg>0 else '_R'
            if sg<0:p.V=[v*(-1,1,1) for v in p.V];p.N=[n*(-1,1,1) for n in p.N];p.F=[f[:,::-1] for f in p.F];p.B=[flipb(b) for b in p.B]
def frame_(a,b,F=(0,0,1.)):
    x=nz(np.asarray(b,float)-a);l=nz(np.cross(x,F));l=l if l[0]>0 else -l;f=np.cross(l,x);f=f if f[2]>0 else -f;return (np.asarray(a,float),l,x,nz(f))
class HP(Part):
    def raw(s,V,N,F,C,S=None,uv=None,uv2=None,mat=None,W=None):s.add(V,N,F,C);s.S=S or {};s.uv=uv;s.uv2=uv2;s.mat=mat;s.W=W;return s
# ------------------------------------------------ faces
def loadface(R):
    import json;J=json.load(open(R+'pack.json'));O={}
    for p in J['parts'][:7]:
        r=lambda e,t,c:np.fromfile(R+p['f']+e,t).reshape(-1,c)
        O[p['name']]=dict(v=r('.v','f4',3).astype(float),n=r('.n','f4',3).astype(float),uv=r('.uv','f4',2),uv2=r('.uv2','f4',2) if p['name']=='01 Skull' else None,f=r('.i','i4',3)[:,::-1],b=r('.b','i4',4),w=r('.w','f4',4).astype(float),s={a:r('.s%02d'%i,'f4',3).astype(float) for i,a in enumerate(p['shapes'])},mat=p['mat'])
    return O
def face(R,q0,warp,tilt=None,rest=None,calm=('Frown','Resolve','Doubt','Surprise'),soft=dict(Smile=.45,MouthWide=.75)):
    """the clean face, moved by warp() into the drawing. rest: {expression: (share left, share right)} it wears all the time"""
    O=loadface(R);out={};rest=rest or {}
    for n,p in O.items():
        v=(p['v']-[q0['x0'],q0['chin'],q0['z']])/q0['e'];s={a:d/q0['e'] for a,d in p['s'].items()};r=v.copy();sd=ss(-.30,.34,v[:,0])[:,None];back=0
        for a,(l_,r_) in rest.items():
            if a in s:g=(l_*(1-sd)+r_*sd)*s[a];r=r+g;back=back+g
        S_={}
        for a,d in s.items():
            t=r+d*(soft.get(a,1.) if rest else 1.)
            if rest and a in calm and n!='01 Brows':t=r+d-back*dict(Frown=1.,Resolve=1.,Doubt=.8,Surprise=.3)[a]
            S_[a]=tilt(t) if tilt else t
        if tilt:r=tilt(r)
        V=warp(r);out[n]=dict(V=V,N=p['n'],F=p['f'],uv=p['uv'],uv2=p['uv2'],mat=p['mat'],S={a:warp(t)-V for a,t in S_.items()},b=p['b'],w=p['w'])
    return out
class Skin:
    """depth of the face from the front, and the expressions at any point near it"""
    def __init__(s,k,x0,py0,w=560,h=720,f=4):
        from look import ras;from scipy.spatial import cKDTree;V,F=k['V'],k['F'];s.k=k;s.x0=x0;s.p0=py0;s.f=f;fr=(k['N'][F].mean(1)[:,2]>.0);s.g=ras(np.c_[(V[:,0]-x0)*f,(T(py0)-V[:,1])*f,V[:,2]],F[fr],w,h)[1];s.t=cKDTree(V)
    def z(s,x,py):return s.g[np.clip(((np.asarray(py)-s.p0)*s.f).astype(int),0,s.g.shape[0]-1),np.clip(((np.asarray(x)-s.x0)*s.f).astype(int),0,s.g.shape[1]-1)]
    def move(s,p):
        d,i=s.t.query(p,k=5);w=1/(d+.4)**2;w/=w.sum(1,keepdims=True);return {a:(q[i]*w[...,None]).sum(1) for a,q in s.k['S'].items()}
def patch(name,sk,poly,lift,thick,col,mirror=False,step=2.2,round_=4.,bone='head',deep=None):
    """a closed little shape lying on the skin, outline in front pixels; it follows every expression"""
    pg=Polygon(poly);B=np.array(pg.exterior.coords)[:-1];n=[]
    for a,b in zip(B,np.roll(B,-1,0)):m=max(1,int(round(np.linalg.norm(b-a)/step)));n+=[a+(b-a)*i/m for i in range(m)]
    B=np.array(n);m=len(B);x0,y0,x1,y1=pg.bounds;pts=[(x,y) for i,y in enumerate(np.arange(y0+.9,y1,step*.87)) for x in np.arange(x0+(i%2)*step/2+.7,x1,step) if pg.buffer(-step*.45).contains(Point(x,y))];A=triangle.triangulate(dict(vertices=np.r_[B,np.array(pts).reshape(-1,2)],segments=np.array([(i,(i+1)%m) for i in range(m)])),'p');U=A['vertices'];F=np.array(A['triangles']);d=np.array([pg.exterior.distance(Point(*u)) for u in U]);h=lift+thick*np.sqrt(np.clip(1-(1-np.clip(d/round_,0,1))**2,0,1));z=sk.z(U[:,0],U[:,1]);z=z if deep is None else np.maximum(z,z.max()-deep);V=np.c_[U[:,0],T(U[:,1]),z+h];n0=len(V);V=np.r_[V,V[:m]-[0,0,lift+1.2]];c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,2]<0;F[c]=F[c][:,::-1]
    e={(a,b) for f in F for a,b in zip(f,(f[1],f[2],f[0]))};W=[]
    for i in range(m):
        j=(i+1)%m;a,b=(i,j) if (i,j) in e else (j,i);W+=[(b,a,n0+a),(b,n0+a,n0+b)]
    F=np.r_[F,W]
    for sg in((1,-1) if mirror else (1,)):Q=HP(name,bone,False);v=V*(sg,1,1);f=F if sg>0 else F[:,::-1];Q.raw(v,vnorm(v,f),f,[col]*len(f),sk.move(v))
# ------------------------------------------------ hair
def hairshell(name,HL,low,top,n=56,wave=1.5,span=50,floor=70,col=('hair','hrd'),tipz=-20.,cen=None,U=None):
    P=Part(name,'head',False);a=np.linspace(0,2*pi,n,endpoint=False);lo=np.array([low(q) for q in a]);U=U or [0,.05,.12,.21,.32,.44,.57,.70,.83,1.];wv=lambda q,py:wave*math.sin(q*7+py*.05)*float(ss(top+6,top+24,py))
    def pt(q,py,off):t=np.array(T(py));return HL.at(np.array(q),t)+HL.nrm(np.array(q),t)*(wv(q,py)+off)
    V=[pt(q,top+(l-top)*u,0) for u in U for q,l in zip(a,lo)];m=len(U);V+=[pt(q,l+1,-3) for q,l in zip(a,lo)]+[pt(q,l-2,-9) for q,l in zip(a,lo)]+[pt(q,max(l-span,floor),-11) for q,l in zip(a,lo)];F=[]
    for i in range(m+2):
        for j in range(n):q=[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    c=len(V);V.append(np.mean(V[:n],0)+(0,1.,0));F+=[(c,(j+1)%n,j) for j in range(n)];V=np.array(V);F=np.array(F);cen=np.array(cen if cen is not None else V[:n*4].mean(0)-(0,20,0));x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);k=2*n*(m-1)
    if ((V[F[:k]].mean(1)-cen)*x[:k]).sum()<0:F[:-n]=F[:-n][:,::-1]
    t=np.arange(len(F)-n,len(F));fl=np.cross(V[F[t,1]]-V[F[t,0]],V[F[t,2]]-V[F[t,0]])[:,1]<0;F[t[fl]]=F[t[fl]][:,::-1];P.add(V,vnorm(V,F),F,[col[0] if i<k or i>=len(F)-n else col[1] for i in range(len(F))]);P.att=np.zeros((len(V),5));P.shell=True;return P
PROF=([0,.12,.32,.55,.75,.9,1.],[.62,.84,1.,.88,.60,.28,.0])
def lock(C_,w,pts,br,th,face=0.,prof=PROF,n=13,flick=None):
    """a closed lock: root to tip (x, py, z). face: how far its broad side turns to the front. returns points, normals, faces, (t, side, streak, 1 top / 2 under)"""
    p=np.array(pts,float);p[:,1]=T(p[:,1]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=1-(1-np.linspace(0,1,n))**1.12;c=np.stack([PI(l/l[-1],p[:,i])(t) for i in range(3)],1)
    for _ in range(2):c[1:-1]=c[1:-1]*.5+(c[:-2]+c[2:])*.25
    d=np.gradient(c,axis=0);V=[];A=[];prev=None;m=6;C_=np.asarray(C_,float)
    for i in range(n):
        x=nz(d[i]);o=c[i]-C_;o=o-x*(o@x);o=nz(o) if np.linalg.norm(o)>1e-3 else prev;f=(t[i] if flick is None else flick)*face
        if face:o=nz(o*(1-f)+np.array((0,.3,1.))*f);o=nz(o-x*(o@x))
        if prev is not None:o=nz(o*.6+prev*.4);o=nz(o-x*(o@x))
        prev=o;s=np.cross(o,x);q=float(np.interp(t[i],*prof));hw=w/2*q+.12;h=max(hw*2*th*(1 if t[i]>.1 else .7),.10)
        for a,b in((-1,0),(-.52,.66),(0,1.),(.52,.66),(1,0),(0,-.55)):V.append(c[i]+s*hw*a+o*h*b);A.append((t[i],a,br,1 if b>=0 else 2))
    F=[]
    for i in range(n-1):
        for j in range(m):q=[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    V=np.array(V);F=np.array(F);x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if ((V[F].mean(1)-c[np.minimum(F.min(1)//m,n-1)])*x).sum()<0:F=F[:,::-1]
    cap=np.array([(0,k,k+1) for k in range(1,5)]);e=np.cross(V[cap[:,1]]-V[0],V[cap[:,2]]-V[0]).sum(0)@d[0];F=np.r_[F,cap[:,::-1] if e>0 else cap]
    N=vnorm(V,F);o=V-C_;o/=np.linalg.norm(o,axis=1,keepdims=True);k=np.array(A);up=k[:,3]==1;N[up]=N[up]*.72+o[up]*.28;N/=np.linalg.norm(N,axis=1,keepdims=True);return V,N,F,k
def locks(L,C_,col=('hair','hrd')):
    """L rows: name, bone token, width, points, streak, thickness[, face]"""
    by={}
    for r in L:
        nm,ch,w,pts,br,th=r[:6];key=(nm,ch);P=by.get(key)
        if P is None:P=by[key]=Part(nm,('hair',ch),False);P.at_=[]
        V,N,F,A=lock(C_,w,pts,br,th,r[6] if len(r)>6 else 0.);P.add(V,N,F,[col[0] if (A[f,3]==1).all() else col[1] for f in F]);P.at_.append(np.c_[A,np.full(len(A),len(P.at_)+sum(map(ord,nm))%7)])
    for P in by.values():P.att=np.concatenate(P.at_)
def strap(p,arc,inn,x0,x1,col,b=2.):
    """a strap over the shoulder: outer and inner line in (z,py)"""
    n=len(arc);V=[(x,T(y),z) for x in(x0,x1) for z,y in arc]+[(x,T(y),z) for x in(x0,x1) for z,y in inn];F=[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[(i,i+1,2*n+i+1,2*n+i) for i in range(n-1)]+[(n+i,n+i+1,3*n+i+1,3*n+i) for i in range(n-1)]+[(2*n+i,2*n+i+1,3*n+i+1,3*n+i) for i in range(n-1)]+[(0,n,3*n,2*n),(n-1,2*n-1,4*n-1,3*n-1)];c=np.mean(V,0);solid(p,V,F,col,b=b,out=c)
class SkinS:
    """the face from his left side: how far out it stands at (z, py); mirrored for the other side"""
    def __init__(s,k,z0,py0,w=640,h=720,f=4):
        from look import ras;from scipy.spatial import cKDTree;V,F=k['V'],k['F'];s.k=k;s.x0=z0;s.p0=py0;s.f=f;fr=(k['N'][F].mean(1)[:,0]>.0);s.g=ras(np.c_[(V[:,2]-z0)*f,(T(py0)-V[:,1])*f,V[:,0]],F[fr],w,h)[1];s.t=cKDTree(V)
    z=Skin.z;move=Skin.move
def patchs(name,sk,poly,lift,thick,col,step=2.6,round_=5.,bone='head'):
    """like patch(), outline in side pixels (z, py), lying on the cheek; both sides"""
    pg=Polygon(poly);B=np.array(pg.exterior.coords)[:-1];n=[]
    for a,b in zip(B,np.roll(B,-1,0)):m=max(1,int(round(np.linalg.norm(b-a)/step)));n+=[a+(b-a)*i/m for i in range(m)]
    B=np.array(n);m=len(B);x0,y0,x1,y1=pg.bounds;pts=[(x,y) for i,y in enumerate(np.arange(y0+.9,y1,step*.87)) for x in np.arange(x0+(i%2)*step/2+.7,x1,step) if pg.buffer(-step*.45).contains(Point(x,y))];A=triangle.triangulate(dict(vertices=np.r_[B,np.array(pts).reshape(-1,2)],segments=np.array([(i,(i+1)%m) for i in range(m)])),'p');U=A['vertices'];F=np.array(A['triangles']);d=np.array([pg.exterior.distance(Point(*u)) for u in U]);h=lift+thick*np.sqrt(np.clip(1-(1-np.clip(d/round_,0,1))**2,0,1));sx=sk.z(U[:,0],U[:,1]).copy();ok=sx>0;sx[~ok]=np.median(sx[ok])
    for _ in range(3):                                      # calm the ground a little
        q=np.zeros(len(U));c=np.zeros(len(U))
        for a,b in((0,1),(1,2),(2,0)):np.add.at(q,F[:,a],sx[F[:,b]]);np.add.at(c,F[:,a],1);np.add.at(q,F[:,b],sx[F[:,a]]);np.add.at(c,F[:,b],1)
        sx=np.maximum(sx*.5+q/np.maximum(c,1)*.5,sx)
    V=np.c_[sx+h,T(U[:,1]),U[:,0]];n0=len(V);V=np.r_[V,V[:m]-[lift+3.,0,0]];c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,0]<0;F[c]=F[c][:,::-1];e={(a,b) for f in F for a,b in zip(f,(f[1],f[2],f[0]))};W=[]
    for i in range(m):
        j=(i+1)%m;a,b=(i,j) if (i,j) in e else (j,i);W+=[(b,a,n0+a),(b,n0+a,n0+b)]
    F=np.r_[F,W]
    for sg in(1,-1):Q=HP(name,bone,False);v=V*(sg,1,1);f=F if sg>0 else F[:,::-1];Q.raw(v,vnorm(v,f),f,[col]*len(f),sk.move(v))

def lining(P,L,a0,a1,top,low,off,col,n=20,m=3,bone=None):
    """the inside of an open plate: angles a0..a1, top and low as numbers or functions of the angle (py), facing inwards"""
    f=lambda t,a:t(a) if callable(t) else t;A=np.linspace(a0,a1,n);V=[];N=[]
    for i in range(m):
        for a in A:t=np.array(T(f(top,a)+(f(low,a)-f(top,a))*i/(m-1)));q=np.array(a);u=L.nrm(q,t);V.append(L.at(q,t)+u*off);N.append(-u)
    F=[]
    for i in range(m-1):
        for j in range(n-1):q=[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    V=np.array(V);N=np.array(N);F=np.array(F);g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(g*N[F].sum(1)).sum(1)<0;F[fl]=F[fl][:,::-1];P.add(V,N,F,[col]*len(F),bone)
