"""Cyber Agent's body colours, greatcoat (top from the body's own faces, skirt as a loft of level rings) and the collar"""
from cyber5 import *
TR_=['Train%d_%s%d'%(k,s,j) for s in 'LR' for k in range(3) for j in range(3)];NT=NB+18
CW=lp([(.25,.284),(.50,.263),(.73,.2445),(.96,.215),(1.154,.176),(1.25,.158),(1.35,.165),(1.42,.176),(1.5,.176)]);CF=lp([(.25,-.140),(.5,-.135),(.93,-.128),(1.10,-.122),(1.25,-.118),(1.34,-.122),(1.42,-.112),(1.5,-.10)]);CB=lp([(.25,.238),(.5,.213),(.93,.170),(1.10,.142),(1.18,.118),(1.25,.108),(1.33,.108),(1.42,.106),(1.5,.10)])
XE=lp([(.25,.173),(.5,.1715),(.73,.1695),(.96,.168),(1.154,.148),(1.25,.138),(1.33,.133),(1.41,.130),(1.46,.120),(1.50,.106)])
def sec(a,z,o=0.):
    """the coat's outline at one height: a 0 front, 90 her left, 180 back"""
    w,yf,yb=CW(z)+o,CF(z)-o,CB(z)+o;yc=(yf*.45+yb*.55);s,c=math.sin(D(a)),math.cos(D(a));d=(yc-yf) if c>0 else (yb-yc);q=2.5 if c>0 else 2.25;f=(abs(s/w)**q+abs(c/d)**q)**(-1/q);return np.array((s*f,yc-c*f,z))
def aedge(z):                                            # the angle of the front edge
    a=np.linspace(5,88,200);x=np.array([sec(v,z)[0] for v in a]);return float(np.interp(XE(z),x,a))
def shellpart(P,V,W,F,C,N,th,inn,wall=None):
    """outside, inside and the walls between them along every open edge"""
    k=len(P.V);n=len(V)
    for i in range(n):P.v(V[i],W[i])
    tt=np.full(n,th) if wall is None else np.where(wall(V),th,.0004)
    for i in range(n):P.v(V[i]-N[i]*tt[i],W[i],.5)
    for f,c in zip(F,C):P.F.append([k+i for i in f]);P.C.append(c)
    for f in F:P.F.append([k+n+i for i in f[::-1]]);P.C.append(inn)
    e={}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):e[(a,b)]=1
    for (a,b) in e:
        if (b,a) not in e:P.F.append([k+b,k+a,k+n+a,k+n+b]);P.C.append('vi')
def coat():
    x=np.abs(S[:,0]);y,z=S[:,1],S[:,2];n=vnorm(S,H);
    for _ in range(3):                                    # calm normals to lift along
        m=np.zeros_like(n);c=np.zeros(len(n))
        for f in H:
            q=n[f].sum(0)
            for i in f:m[i]+=q;c[i]+=1
        n=np.array([nz(v) for v in m])
    V=S+n*np.where(x>.17,.0085,.0110)[:,None]
    for i in range(len(V)):
        if 1.10<z[i]<1.47 and x[i]<.20:
            yc=.45*CF(z[i])+.55*CB(z[i]);a=np.degrees(math.atan2(x[i],-(y[i]-yc)));p=sec(a,z[i]);t=float(ss(1.465,1.395,z[i])*(1-ss(.150,.185,x[i])*ss(1.37,1.41,z[i])));r0=np.hypot(V[i,0],V[i,1]-yc);r1=np.hypot(p[0],p[1]-yc)
            if r1>r0 or z[i]<1.40:p=np.array((math.copysign(p[0],S[i,0]),p[1],z[i]));V[i]=V[i]*(1-t)+p*t
    # sleeves hang a little wider than the arm
    A=np.c_[WB,V];G,A2,F=S,A,H
    ax_=lambda P:np.abs(P[:,0])
    def edge(P):yc=.45*CF(P[:,2])+.55*CB(P[:,2]);return np.maximum(ax_(P)-XE(P[:,2]),(P[:,1]-yc+.01)*2)
    cuts=[lambda P,Q:edge(Q),lambda P,Q:Q[:,2]-1.150,lambda P,Q:.3900-ax_(Q),lambda P,Q:np.where(Q[:,2]>1.455,np.hypot(Q[:,0],(Q[:,1]-.004)*.95)-.0790,.05)]
    P_=S
    for f in cuts:
        P_,A2,F,sd,_=cut(P_,F,A2,f(P_,A2[:,NB:]));keep=[i for i,s in enumerate(sd) if s];F=[F[i] for i in keep]
    u=sorted({i for f in F for i in f});mp={a:b for b,a in enumerate(u)};V=A2[u,NB:];W=A2[u,:NB];F=[[mp[i] for i in f] for f in F]
    nb=[set() for _ in V]
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):nb[a].add(b);nb[b].add(a)
    ed={}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):ed[(a,b)]=1
    rim={i for (a,b) in ed if (b,a) not in ed for i in(a,b)}
    for _ in range(5):
        Q=V.copy()
        for i in range(len(V)):
            if i not in rim and abs(V[i,0])<.24:Q[i]=V[i]*.5+np.mean([V[j] for j in nb[i]],0)*.5
        V=Q
    N=vnorm(V,F);W=np.c_[W,np.zeros((len(W),18))]
    c=np.array([V[f].mean(0) for f in F]);sl=np.abs(c[:,0])>.172
    for nm,sel in(('14 Coat',~sl),('19 Sleeves',sl)):
        if nm[0:2]=='19':
            for sg,q in((1,'_L'),(-1,'_R')):
                s2=[i for i in np.where(sel)[0] if c[i,0]*sg>0];sub(nm+q,V,W,[F[i] for i in s2],N,'vi','vd',.0045)
        else:sub(nm,V,W,[F[i] for i in np.where(sel)[0]],N,'vi','vd',.0055,lambda Q:Q[:,2]>1.156)
def sub(nm,V,W,F,N,c,inn,th,wall=None):
    u=sorted({i for f in F for i in f});m={a:b for b,a in enumerate(u)};P=Part(nm,False);shellpart(P,V[u],W[u],[[m[i] for i in f] for f in F],[c]*len(F),N[u],th,inn,wall);P.N0=np.r_[N[u],-N[u]];return P
HEM=lambda a:.258+.012*float(ss(60,20,a))*0
def skirt():
    P=Part('17 Train',False);nr,nc=22,17;zt=1.186;V=[];W=[];us=np.linspace(0,1,nc)
    zs=[zt,1.165,1.14]+list(np.linspace(1.105,.258,nr-3));ctr=[];
    ang=[];
    for k,(px,py) in enumerate(((.156,-.090),(.206,.039),(.053,.157))):yc=.45*CF(.97)+.55*CB(.97);ang.append(np.degrees(math.atan2(px,-(py-yc))))
    def wt(p,a,z,sg):
        w=np.zeros(NT);b=B.near((sg*min(abs(p[0]),.12),p[1]*.8,max(z,1.10)))[2];t=float(ss(1.175,1.055,z));w[:NB]=b*(1-t)
        j=float(ss(1.017,.917,z)+ss(.632,.512,z));al=[max(0,1-j),1-abs(j-1),max(0,j-1)];al=np.clip(al,0,1);s0=0 if sg>0 else 9
        if a<=ang[0]:cr=[(0,1.,s0)]
        elif a<=ang[1]:q=(a-ang[0])/(ang[1]-ang[0]);q=float(ss(0,1,q));cr=[(0,1-q,s0),(1,q,s0)]
        elif a<=ang[2]:q=float(ss(0,1,(a-ang[1])/(ang[2]-ang[1])));cr=[(1,1-q,s0),(2,q,s0)]
        else:q=.5*float(ss(0,1,(a-ang[2])/(180-ang[2])));cr=[(2,1-q,s0),(2,q,9-s0)]
        for k,c,o in cr:
            for m in range(3):w[NB+o+k*3+m]+=c*al[m]*t
        return w/w.sum()
    grid=[]
    for z in zs:
        ae=aedge(z);row=[]
        for sg in(1,-1):
            for u in (us if sg>0 else us[:-1][::-1]):
                a=ae+(180-ae)*u;f=float(ss(1.02,.55,z));o=-.0022*float(ss(1.13,1.152,z))-.004*float(ss(1.160,1.185,z))+f*(.0075*math.sin(D(a*7+20))*float(ss(0,.10,u))*float(ss(1,.90,u)))-f*.010*math.exp(-((a-180)/5)**2)
                p=sec(a,z,o)*(sg,1,1)
                if z<.30:p=p+Z*.0
                row.append(len(V));V.append(p);W.append(wt(p,a,z,sg))
        grid.append(row)
    F=[]
    for r,(a,b) in enumerate(zip(grid,grid[1:])):
        for c in range(len(a)-1):F.append([a[c],a[c+1],b[c+1],b[c]])
    V=np.array(V);N=vnorm(V,F);c0=V[F[200]].mean(0)
    if N[F[200][0]]@(c0-np.array((0,0,c0[2])))<0:F=[f[::-1] for f in F];N=-N
    # centre back row: the two halves are one sheet
    shellpart(P,V,W,F,['vi']*len(F),N,.0060,'vd');P.N0=np.r_[N,-N];return P
def collar():
    P=Part('13 Stand collar',False);nb,nh=25,7;V=[];W=[];R=[];w0=np.r_[one(spine_03=.75,neck_01=.25),np.zeros(18)]
    for h in np.linspace(0,1,nh):
        r=[]
        for u in np.linspace(-1,1,nb):
            a=180-abs(u)*151;s,c=math.sin(D(a)),math.cos(D(a));e=h**.85;bx=.100+(.150-.100)*e+.010*math.sin(math.pi*h)*0;by=.098+(.166-.098)*e;fy=.070+(.100-.070)*e
            p=np.array((math.copysign(bx*abs(s)**.85,u if u else 1)*(1 if s>1e-9 else 0),(.006-c*(by if c<0 else fy)),0));z0=I(abs(u),[0,.5,.8,1],[1.470,1.470,1.466,1.455]);z1=I(abs(u),[0,.4,.75,1],[1.640,1.636,1.626,1.612]);p[2]=mid(z0,z1,h)
            if abs(u)>.85:k=(abs(u)-.85)/.15;p[0]+=math.copysign(.026*k*h,u)
            r.append(len(V));V.append(p);W.append(w0)
        R.append(r)
    F=[[a[c],a[c+1],b[c+1],b[c]] for a,b in zip(R,R[1:]) for c in range(nb-1)];V=np.array(V);N=vnorm(V,F);k=R[3][nb//2]
    if N[k][1]<0:F=[f[::-1] for f in F];N=-N
    shellpart(P,V,W,F,['vi']*len(F),N,.0055,'vd');P.N0=np.r_[N,-N];P.surf=(V,F)
def coatlines():
    L=Part('14 Coat lines',False,ink=0,back=1);co=[p for p in PARTS if p.name=='14 Coat'][0];n=len(co.V)//2;V=np.array(co.V[:n]);F=[f for f in co.F if max(f)<n];t=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(f) for f in F]);W=np.array(co.W[:n]);N=vnorm(V,F)
    def hit(o,d):
        h=t.ray_cast(Vector(o),Vector(d),1.)
        if h[0] is None:h=t.find_nearest(Vector(o));
        p=np.array(h[0]);f=F[h[2]];q=np.array([1/(np.linalg.norm(V[i]-p)+1e-4) for i in f]);q/=q.sum();return p,nz(q@N[f]),q@W[f]
    bk=lambda x,z:hit((x,.5,z),(0,-1,0));fr_=lambda x,z:hit((x,-.5,z),(0,1,0))
    for s in(1,-1):line(L,bk,[(s*.004,1.462),(s*.064,1.392),(s*.135,1.440)],.0022,taper=False)
    line(L,bk,[(0,1.385),(0,1.170)],.0016)
    for s in(1,-1):
        line(L,bk,[(s*.050,1.272),(s*.010,1.258)],.0018);line(L,fr_,[(s*(float(XE(z))+.012),z) for z in(1.42,1.36,1.30,1.24,1.18)],.0013)
    # pipings of the suit
    Q=Part('10 Inset band',True,ink=0,back=0);f=lambda x,z:(lambda q:q)(B.ray((x,-.42,z),(0,1,0),.6));line(Q,f,[(.0725,1.312),(.0705,1.270),(.0690,1.235),(.0740,1.195),(.0850,1.160)],.0062,'wh',lift=.0014,taper=False);
    M=Part('05 Suit lines',False,ink=0,back=1);line(M,lambda x,z:B.ray((x,-.42,z),(0,1,0),.6),[(0,1.275),(0,1.165)],.0018,'vd');line(M,lambda x,z:B.ray((x,-.42,z),(0,1,0),.6),[(0,1.455),(0,1.372)],.0026,'sd')
def body():
    from scipy.spatial import cKDTree
    x=np.abs(S[:,0]);Q,ac,w_=build_['HL'];KT=cKDTree(Q)
    def hip(P):M=np.c_[np.abs(P[:,0]),P[:,1:]];i=KT.query(M)[1];return ((M-Q[i])*ac[i]).sum(1)-w_[i]*.5
    stock=lambda P:np.where(P[:,2]<1.0,P[:,2]-(.846),.05)
    def chest(P):xx=np.abs(P[:,0]);return np.minimum.reduce([.142-xx,P[:,2]-np.array([zband(v) for v in xx])+.006,1.500-P[:,2],-.030-P[:,1]])
    pip=lp([(1.10,.090),(1.160,.085),(1.195,.074),(1.235,.069),(1.27,.0705),(1.33,.073)]);side=lambda P:np.where((P[:,1]<-.02)&(P[:,2]>1.05)&(P[:,2]<1.40),np.abs(P[:,0])-pip(P[:,2]),np.where(P[:,1]<-.02,-.05,.05))
    V=S.copy();M=np.c_[np.abs(V[:,0]),V[:,1:]];r=np.linalg.norm((M-CC)/CR,axis=1);zb=np.array([zband(v) for v in M[:,0]]);q=(V[:,1]<-.015)&(r<1.10)&(V[:,2]<zb+.006)&(M[:,0]>.004);In=CC+(M-CC)*(.88/np.maximum(r,1e-6))[:,None];t=(q*(1-ss(1.04,1.10,r))*ss(-.015,-.035,V[:,1])*(r>.88))[:,None];M=M+(In-M)*t;V=np.c_[M[:,0]*np.sign(np.where(S[:,0]==0,1,S[:,0])),M[:,1:]]
    A,F=WB,H
    for f in(hip,stock,chest,side):V,A,F,sd,_=cut(V,F,A,f(V))
    c=np.array([V[f].mean(0) for f in F]);hp,st,ch,sdv=hip(c),stock(c),chest(c),side(c);leg_=(hp<0)&(c[:,2]<1.25);ax,zz=np.abs(c[:,0]),c[:,2]
    col=np.where(leg_,np.where(st>0,'sk','st'),np.where(ch>0,'sk',np.where((sdv>0)&(c[:,1]<-.02),'vs','vi')));far=np.array([np.abs(V[f][:,0]).max() for f in F])>.215;hid=far|((zz>.215)&(zz<.44)&leg_)|(zz<.215)|(ax>.215)|(zz>1.545)
    N=vnorm(V,F)
    for nm,sel in(('05 Underlayer',~leg_&~hid),('23 Upper leg',leg_&~hid)):
        ii=np.where(sel)[0];u=sorted({i for k in ii for i in F[k]});m={a:b for b,a in enumerate(u)};p=Part(nm,False,jig=True);p.V=[V[i] for i in u];p.W=[A[i] for i in u];p.K=[1.]*len(u);p.B=[0.]*len(u);p.F=[[m[i] for i in F[k]] for k in ii];p.C=[str(col[k]) for k in ii];p.N0=N[u]
def build():
    PARTS.clear();cups();gem();bib();legline();legs();arms();coat();skirt();collar();coatlines();body();return PARTS
