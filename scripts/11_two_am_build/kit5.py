"""parts as clean grids: surfaces of her body, plates on them, turned rings, lines. Blender axes, metres, her left side is +x, mirrored later"""
import bpy,numpy as np,math,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import smeasure as sm
I=np.interp;D=math.radians;ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
d=np.load('cage.npz');S=d['S'];H=[list(map(int,f)) for f in d['H']];SF=np.load('flat.npz')['S'];WB=np.load('skin.npz')['W'];BN=[str(b) for b in np.load('clips.npz')['names']];bi={b:i for i,b in enumerate(BN)};NB=len(BN)
TR=np.array([[f[0],f[i],f[i+1]] for f in H for i in(1,2)])
def vnorm(V,F):
    N=np.zeros_like(V)
    for f in F:
        p=V[f];n=np.zeros(3)
        for i in range(1,len(f)-1):n+=np.cross(p[i]-p[0],p[i+1]-p[0])
        N[f]+=n
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-15)
class Surf:
    def __init__(s,V):s.V=V;s.N=vnorm(V,H);s.t=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(map(int,t)) for t in TR])
    def at(s,k,p):
        a,b,c=s.V[TR[k]];m=np.linalg.lstsq(np.stack([a,b,c]).T,p,rcond=None)[0];m=np.clip(m,0,1);m/=m.sum();return nz(m@s.N[TR[k]]),m@WB[TR[k]]
    def ray(s,o,r,far=1.):
        h=s.t.ray_cast(Vector(o),Vector(nz(r)),far)
        if h[0] is None:return s.near(np.asarray(o)+nz(r)*.05)
        p=np.array(h[0]);n,w=s.at(h[2],p);return p,n,w
    def near(s,p):h=s.t.find_nearest(Vector(p));q=np.array(h[0]);n,w=s.at(h[2],q);return q,n,w
B=Surf(S);FL=Surf(SF)
def leg(a,z,off=0.,su=B):                               # a: 0 front, 90 outside, 180 back, -90 inside
    xi,xo,yf,yb=sm.body(min(z,.925));o=((xi+xo)/2,(yf+yb)/2,z);p,n,w=su.ray(o,(math.sin(D(a)),-math.cos(D(a)),0),.2);return p+n*off,n,w
def torso(a,z,off=0.,su=FL):
    _,xo,yf,yb=sm.body(max(z,.965));p,n,w=su.ray((0,(yf+yb)/2,z),(math.sin(D(a)),-math.cos(D(a)),0),.4);return p+n*off,n,w
def one(**k):
    w=np.zeros(NB)
    for b,x in k.items():w[bi[b]]=x
    return w
PARTS=[]
class Part:
    def __init__(s,name,mirror=True,ink=1.,back=0.,jig=False):s.name=name;s.mirror=mirror;s.V=[];s.F=[];s.C=[];s.W=[];s.K=[];s.B=[];s.ink=ink;s.back=back;s.jig=jig;PARTS.append(s)
    def v(s,p,w,k=None,b=None):s.V.append(np.asarray(p,float));s.W.append(w);s.K.append(s.ink if k is None else k);s.B.append(s.back if b is None else b);return len(s.V)-1
    def f(s,q,c):
        q=[x for i,x in enumerate(q) if x!=q[i-1]]
        if len(q)>2:s.F.append(q);s.C.append(c)
    def grid(s,R,col,closed=False,flip=False):           # R: rows of point numbers, col(row,column)
        for r,(a,b) in enumerate(zip(R,R[1:])):
            n=len(a)
            for c in range(n if closed else n-1):
                q=[a[c],a[(c+1)%n],b[(c+1)%n],b[c]];s.f(q[::-1] if flip else q,col(r,c) if callable(col) else col)
    def orient(s,i0,out):                               # turn the faces from i0 on so that they look along out(centre)
        k=0
        for i in range(i0,len(s.F)):
            p=np.array([s.V[j] for j in s.F[i]]);n=sum(np.cross(p[j]-p[0],p[j+1]-p[0]) for j in range(1,len(p)-1));k+=float(n@np.asarray(out(p.mean(0))))
        if k<0:
            for i in range(i0,len(s.F)):s.F[i]=s.F[i][::-1]
def plate(P,fn,us,vs,off,col,closed=False,lip=.0016,wall=.006,rim=(1,1,1,1),cn=None,out=None,ink=None):
    """fn(u,v)->(point on the surface,normal,weights). A sheet lifted by off, its border a small bevel and a wall down into the body. rim: v0,v1,u0,u1"""
    i0=len(P.F);R=[];of=off if callable(off) else (lambda u,v:off);nu,nv=len(us),len(vs)
    pt=[[fn(u,v) for u in us] for v in vs]
    def row(k,h):return [P.v(pt[k][c][0]+pt[k][c][1]*h(c),pt[k][c][2],ink) for c in range(nu)]
    rows=[]
    if rim[0]:rows+=[row(0,lambda c:-wall),row(0,lambda c:of(us[c],vs[0])-lip)]
    for k in range(nv):
        e=(k==0 and rim[0]) or (k==nv-1 and rim[1])
        if e:                                            # the bevel: the border itself steps in by the lip
            j=1 if k==0 else nv-2;q=[]
            for c in range(nu):
                p0,n0,w0=pt[k][c];p1=pt[j][c][0];q.append(P.v(p0+nz(p1-p0)*lip+n0*of(us[c],vs[k]),w0,ink))
            rows.append(q)
        else:rows.append(row(k,lambda c:of(us[c],vs[k])))
    if rim[1]:rows+=[row(nv-1,lambda c:of(us[c],vs[-1])-lip),row(nv-1,lambda c:-wall)]
    o=2 if rim[0] else 0;last=len(vs)-2
    P.grid(rows,lambda r,c:col(min(max(r-o,0),last),c) if callable(col) else col,closed)
    if not closed:
        for sd,c in((2,0),(3,nu-1)):
            if rim[sd]:
                w=[P.v(pt[k][c][0]-pt[k][c][1]*wall,pt[k][c][2],ink) for k in range(nv)];r=[q[c] for q in rows[o:o+nv]]
                g=[w[0]]*o+w+[w[-1]]*(2 if rim[1] else 0);g=[rows[0][c]]+g[1:-1]+[rows[-1][c]] if rim[0] and rim[1] else w;rr=[q[c] for q in rows] if rim[0] and rim[1] else r
                i1=len(P.F);P.grid([rr,g] if c==0 else [g,rr],lambda r_,c_:col(0,c) if callable(col) else col)
    P.orient(i0,out or (lambda c,q=np.mean([[x[0] for x in y] for y in pt],(0,1)):c-q*np.array((1,1,0))-np.array((0,0,1))*c[2]*0-np.array((0,0,c[2]))))
    return rows
def tube(P,rings,col,w,n=16,closed=(0,0),pw=2.,start=0.,ink=None,out=None):
    """rings: (centre, axis u, axis v, ru, rv[, power])"""
    i0=len(P.F);R=[];wf=w if callable(w) else (lambda p:w)
    for c,u,v,ru,rv,*q in rings:
        p_=q[0] if q else pw;r=[]
        for i in range(n):
            a=2*math.pi*(i+start)/n;ca,sa=math.cos(a),math.sin(a);p=np.asarray(c,float)+np.asarray(u,float)*ru*math.copysign(abs(ca)**(2/p_),ca)+np.asarray(v,float)*rv*math.copysign(abs(sa)**(2/p_),sa);r.append(P.v(p,wf(p),ink))
        R.append(r)
    P.grid(R,col,True)
    for on,r,cc in((closed[0],R[0],0),(closed[1],R[-1],len(R)-2)):
        if on:                                           # quad cap
            k=n//2;q=[[r[i],r[i+1],r[n-2-i],r[n-1-i]] for i in range(k-1)]
            for x in q:P.f(x if cc else x[::-1],col(cc,0) if callable(col) else col)
    C=np.array([np.asarray(r[0],float) for r in rings]);ax=nz(np.cross(rings[0][1],rings[0][2]))
    P.orient(i0,out or (lambda c:c-C[np.argmin(np.linalg.norm(C-c,axis=1))]));return R
def frame(n):n=nz(n);a=np.cross((0,0,1.),n);a=nz(a) if np.linalg.norm(a)>1e-6 else np.array((1.,0,0));return a,np.cross(n,a),n
def orb(P,c,n,R,r,h,w,seg=20,dome=.30,base=.0,spot=True):
    """silver disc with a red gem: c on the surface, n outward, R the disc, r the gem, h how far the disc stands out"""
    a,b,n=frame(n);c=np.asarray(c,float);q=lambda k,rad:(c+n*k,a,b,rad,rad)
    band=['m1','m0','m1','m2','m2','m1','m0','m1','m2','m2'];mt=lambda c_:band[int((c_/seg*10+.3)%10)]
    rg=[q(-base-.012,R*.97),q(h*.35,R),q(h*.62,R*.975),q(h,R*.80),q(h*1.02,r*1.22),q(h*.86,r*1.13),q(h*.72,r*1.04),q(h*.86,r*.99),q(h*.92+r*dome*.45,r*.84),q(h*.92+r*dome*.82,r*.55),q(h*.92+r*dome,r*.26)]
    co=lambda k,c_:[mt(c_),mt(c_),mt(c_+seg*.1),mt(c_+seg*.45),'m2','md','md','g2','g1','g0'][k]
    tube(P,rg,co,w,n=seg,closed=(0,1),out=lambda p:nz(p-(c-n*R*.6)))
    P.C[-(seg//2-1):]=['g0']*(seg//2-1)
    if spot:                                             # the painted glint
        for ang,rd,sz in((128,.58,.17),(-38,.60,.09)):
            i0=len(P.F);u=math.cos(D(ang))*rd*r;v=math.sin(D(ang))*rd*r;pts=[]
            for i in range(8):
                t=2*math.pi*i/8;x,y=u+math.cos(t)*sz*r*1.15,v+math.sin(t)*sz*r;e=min(1,math.hypot(x,y)/r);z=h*.92+r*dome*(1-e**2.2)+.0024;pts.append(P.v(c+a*x+b*y+n*z,w(c) if callable(w) else w,0.,1.))
            for i in range(3):P.f([pts[i],pts[i+1],pts[6-i],pts[7-i]],'gl')
            P.orient(i0,lambda p:n)
def line(P,fn,pts,w=.0011,col='ln',lift=.0006,step=.010,taper=True):
    """a thin drawn line on a surface fn(u,v) through the points (u,v)"""
    pts=np.array(pts,float);Q=[]
    for a,b in zip(pts,pts[1:]):
        L=np.linalg.norm(fn(*b)[0]-fn(*a)[0]);m=max(1,int(round(L/step)));Q+=[a+(b-a)*i/m for i in range(m)]
    Q.append(pts[-1]);X=[fn(*q) for q in Q];n=len(X);R=[[],[]];i0=len(P.F)
    for i,(p,nn,ww) in enumerate(X):
        t=nz(X[min(i+1,n-1)][0]-X[max(i-1,0)][0]);s=nz(np.cross(nn,t));k=w*(min(1,.15+1.2*min(i,n-1-i)/max(1,(n-1)*.35)) if taper else 1)/2
        for j,g in enumerate((-1,1)):R[j].append(P.v(p+s*g*k+nn*lift,ww,0.,1.))
    P.grid(R,col);k=sum(np.dot(np.cross(P.V[f[1]]-P.V[f[0]],P.V[f[2]]-P.V[f[0]]),X[min(i,n-1)][1]) for i,f in enumerate(P.F[i0:]))
    if k<0:P.F[i0:]=[f[::-1] for f in P.F[i0:]]
def cut(V,F,A,f):
    """split the faces along f=0. V points, A more columns carried along; gives back points, columns, faces and the side of each face"""
    V=list(V);A=list(A);f=list(f);ed={};G=[];sd=[];src=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in ed:t=f[a]/(f[a]-f[b]);ed[k]=len(V);V.append(V[a]+(V[b]-V[a])*t);A.append(A[a]+(A[b]-A[a])*t);f.append(0.)
        return ed[k]
    for j,q in enumerate(F):
        s=[f[i]>0 for i in q]
        if all(s) or not any(s):G.append(q);sd.append(s[0]);src.append(j);continue
        for w in(True,False):
            o=[]
            for a,b in zip(q,q[1:]+q[:1]):
                if (f[a]>0)==w:o.append(a)
                if (f[a]>0)!=(f[b]>0):o.append(mid(a,b))
            if len(o)>2:G.append(o);sd.append(w);src.append(j)
    return np.array(V),np.array(A),G,np.array(sd),np.array(src)
