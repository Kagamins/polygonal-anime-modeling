"""Cyber Agent: suit, armour, coat and boots from her drawing. Numbers are read off the turnaround (3.26 mm a pixel). Blender axes, her left is +x"""
from kit5 import *
X,Y,Z=np.eye(3);build_={}
lp=lambda t:(lambda a,q=np.array(t,float):I(a,q[:,0],q[:,1]))
def spl(P,n,closed=False):
    from scipy.interpolate import splprep,splev
    P=np.array(P,float);P=np.vstack([P,P[:1]]) if closed else P;tk,_=splprep(P.T,s=0,k=3,per=closed);q=np.array(splev(np.linspace(0,1,2000),tk)).T;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,L[-1],n+1 if closed else n)[:n];return np.c_[[np.interp(t,L,q[:,i]) for i in range(3)]].T
mid=lambda a,b,t:a+(b-a)*t
fr=lambda x,z,su=B:su.ray((x,-.02,z),(0,-1,0),.3) if abs(x)<.0 else su.ray((x,-.42,z),(0,1,0),.6)
def lift(fn,h):
    def g(*a):p,n,w=fn(*a);return p+n*h,n,w
    return g
# ------------------------------------------------ cups
CC=np.array((.0660,-.0730,1.3860));CR=np.array((.0660,.0980,.0560))
TOP=[(.0040,1.3700),(.0170,1.3850),(.0330,1.4020),(.0500,1.4190),(.0660,1.4310),(.0800,1.4370),(.0980,1.4300),(.1130,1.4130)]
def fd(x,z):
    a,c=(x-CC[0])/CR[0],(z-CC[2])/CR[2];r=a*a+c*c
    if r>.985:a,c=a*.9925/math.sqrt(r),c*.9925/math.sqrt(r)
    return np.array((a,-math.sqrt(max(0,1-a*a-c*c)),c))
Tdir=[nz(q) for q in spl([fd(*p) for p in TOP]+[nz((.95,-.02,.20)),nz((.74,.66,.08))],60)]
Bdir=[nz(q) for q in spl([nz((-.90,-.42,-.30)),nz((-.84,-.20,-.52)),nz((-.62,.05,-.78)),nz((-.22,.14,-.97)),nz((.28,.18,-.94)),nz((.66,.34,-.66)),nz((.80,.52,-.28)),nz((.84,.54,-.02))],60)]
def slerp(a,b,t):w=math.acos(np.clip(a@b,-1,1));return (math.sin((1-t)*w)*a+math.sin(t*w)*b)/math.sin(w) if w>1e-6 else a
def zband(x):return float(I(abs(x),[p[0] for p in TOP],[p[1] for p in TOP]))
def cups():
    C=Part('09 Cups',jig=True);nT,nB=18,14;U=[nz(Tdir[int(round(i*59/nT))]) for i in range(nT+1)]+[nz(Bdir[int(round(i*59/nB))]) for i in range(nB-1,0,-1)];n=len(U);PO=nz((.06,-1.,-.10));bnd=[i<=nT for i in range(n)]
    def at(d_,o):p=CC+d_*CR;nn=nz(d_/CR);return p+nn*o,FL.near(p)[2]
    def ring(i,m,o):L=np.linalg.norm((U[i]-PO)*CR)*1.08;return C.v(*at(slerp(U[i],PO,min(m/L,.9)),o))
    bw=lambda i:.0100*(.7+.3*ss(0,3,i));rows=[]
    for f,o in((0,None),(0,.0016),(.12,.0034),(.5,.0038),(.9,.0034),(1.,.0014),(1.06,.0002)):rows.append([ring(i,(bw(i) if bnd[i] else .0100)*f,(-.018 if o is None else o) if bnd[i] else (-.014 if o is None else min(o,.0006))) for i in range(n)])
    def shell(i,t):a=slerp(U[i],PO,min(.0106/(np.linalg.norm((U[i]-PO)*CR)*1.08),.9));return C.v(*at(slerp(a,PO,t),.0002))
    for t in(.12,.26,.42,.58,.74,.88):rows.append([shell(i,t) for i in range(n)])
    C.grid(rows,lambda r,c:('wh' if r<6 and c<nT else 'mg'),True);q=rows[-1];e=C.v(*at(PO,.0002))
    for i in range(n):C.f([q[i],q[(i+1)%n],e],'mg')
    C.orient(0,lambda c:c-CC)
    # the round white line drawn on each cup, and the seam towards the arm
    L=Part('09 Cup lines',True,ink=0,back=1,jig=True);f=lambda x,z:(lambda d_:at(d_,.0010)[:1]+(nz(d_/CR),at(d_,0)[1]))(fd(x,z))
    ar=[(.0400+.0,1.4120),(.0560,1.4080),(.0760,1.4040),(.0880,1.3930),(.0920,1.3790),(.0860,1.3640),(.0740,1.3520),(.0600,1.3440)];line(L,f,ar,.0030,'wh',taper=False)
def gem():
    # white wings under the bust, a yellow V and the magenta point on them
    W=Part('12 Clasps',jig=False)
    up=lp([(0,1.340),(.02,1.342),(.05,1.338),(.075,1.334),(.105,1.338)]);dn=lp([(0,1.300),(.016,1.308),(.045,1.322),(.066,1.316),(.085,1.300),(.100,1.268)]);xs=[0,.012,.026,.040,.054,.068,.080,.090,.098]
    f=lambda x,v:(lambda a,b:a if a[0][1]<b[0][1] else b)(fr(x,mid(dn(x),up(x),v),FL),fr(x,mid(dn(x),up(x),v),B));plate(W,f,xs,[0,.33,.66,1],.0072,'wh',lip=.0014,wall=.008,rim=(1,1,0,1),out=lambda c:-Y)
    V=Part('12 Gem',False,jig=False);dv=lambda u,v,h0,h1,w:(u*w*(1-v),)
    def dia(x0,zt,zm,zb,w,off,col,part):
        i0=len(part.F);g=lambda x,z:(lambda q:(q[0]+(0,-off,0),q[1],q[2]))(FL.ray((x,-.42,z),(0,1,0),.6));pt=[(x0,zt),(x0+w,zm),(x0,zb),(x0-w,zm)];c=part.v(*[(lambda a:a[0]+(0,-.0022,0))(g(x0,(zt+zb)/2)),g(x0,zm)[2]]);r=[part.v(g(*p)[0],g(*p)[2]) for p in pt];b=[part.v(g(*p)[0]+(0,.012,0),g(*p)[2]) for p in pt]
        for i in range(4):j=(i+1)%4;part.f([r[i],r[j],c],col);part.f([r[i],b[i],b[j],r[j]],col)
        part.orient(i0,lambda c_:-Y+c_*(3,0,0)-np.array((x0*3,0,0)))
    dia(0,1.366,1.336,1.291,.0370,.0215,'wh',V);dia(0,1.366,1.336,1.2975,.0320,.0255,'ye',V);dia(0,1.374,1.350,1.3170,.0205,.0315,'mg',V);pass
# ------------------------------------------------ bib: the dark collar piece with the red stone
def bib():
    P=Part('07 Chest insert',False);lo=lp([(0,1.462),(14,1.474),(30,1.492),(50,1.482),(72,1.468),(95,1.466),(180,1.47)]);hi=lp([(0,1.520),(40,1.532),(90,1.548),(180,1.560)])
    def f(a,v):z=mid(lo(abs(a)),hi(abs(a)),v);p,n,w=B.ray((0,-.005,z),(math.sin(D(a)),-math.cos(D(a)),0),.4);return p,n,w
    us=[-180,-160,-140,-120,-104,-90,-76,-63,-52,-42,-33,-24,-16,-8,0,8,16,24,33,42,52,63,76,90,104,120,140,160];vs=[0,.16,.30,.60,.86,1.]
    def col(r,c):a=abs(us[c]+6);return 'nk' if r==0 or a<17 else 'mg' if r in(2,3) and 28<a<60 else 'vi'
    plate(P,f,us,vs,.0050,col,closed=True,lip=.0014,wall=.006,out=lambda c:nz(c*(1,1,0))+Z*.3)
    N_=Part('06 Neck ring',False);t=nz((0,-.10,1.));c=np.array((0,-.004,1.541));u,v=X,np.cross(t,X)
    tube(N_,[(c+t*k,u,v,rx,ry) for k,rx,ry in((-.030,.050,.052),(-.0290,.0580,.0590),(-.0240,.0590,.0600),(.000,.0520,.0540),(.0190,.0500,.0530),(.0215,.0480,.0510),(.0215,.0430,.0460))],'nk',one(neck_01=.6,spine_03=.4),n=28)
    for i,p in enumerate(N_.V):
        a=math.atan2(p[0],-(p[1]-c[1]));k=np.clip(1-abs(a)/.7,0,1);N_.V[i]=p-Z*.016*k*(p[2]>1.535)-Z*.012*k*(p[2]<1.52)
    G=Part('12 Stone',False)
    def dia(zt,zm,zb,w,off,col):
        i0=len(G.F);y0=B.ray((0,-.42,1.482),(0,1,0),.6)[0][1]-.009;yy=lambda z:y0+(z-1.482)*.32-off;pt=[(0,zt),(w,zm),(0,zb),(-w,zm)];ww=one(spine_03=1.);c=G.v((0,yy(zm)-.003,zm),ww);r=[G.v((x,yy(z),z),ww) for x,z in pt];b=[G.v((x,yy(z)+.018,z),ww) for x,z in pt]
        for i in range(4):j=(i+1)%4;G.f([r[i],r[j],c],col);G.f([r[i],b[i],b[j],r[j]],col)
        G.orient(i0,lambda c_:-Y+c_*(3,0,0))
    dia(1.535,1.499,1.4600,.0340,.000,'nk');dia(1.522,1.499,1.4740,.0165,.0045,'pk')
# ------------------------------------------------ belt, leg line, garters
HIP=[(.0300,-.150,1.000),(.0540,-.150,1.046),(.0780,-.150,1.092),(.104,-.120,1.140),(.124,-.070,1.172),(.128,-.010,1.170),(.112,.050,1.135),(.086,.090,1.085),(.058,.105,1.045),(.038,.105,1.014),(.0235,.090,.992),(.0150,.075,.980),(.0095,.050,.966),(.0095,.020,.960),(.0095,-.010,.960),(.0095,-.040,.962),(.0130,-.068,.968),(.0190,-.090,.980)]
def loop(P,n,it=3):
    q=spl(P,n,True)
    def on(p):
        if p[2]<.985 and -.062<p[1]<.080:return B.ray((min(p[0],.0070),p[1],.90),(0,0,1),.3)[0]
        if p[2]<1.01:o=np.array((0,.004,1.045));d=nz((0,p[1]-o[1],p[2]-o[2]));return B.ray(np.array((p[0],0,0))+o*(0,1,1)+d*.25,-d,.4)[0]
        return B.near(p)[0]
    for _ in range(it):q=np.array([on(p) for p in q]);q=spl(q,n,True)
    return np.array([on(p) for p in q])
def legline():
    T=Part('11 Hip trim',jig=True);n=60;Q=loop(HIP,n);X_=[B.near(p) for p in Q];acr=[]
    for i in range(n):acr.append(nz(np.cross(X_[i][1],nz(X_[(i+1)%n][0]-X_[i-1][0]))))
    acr=np.array(acr);acr*=np.sign(np.sum(acr[:,2]))
    for _ in range(4):acr=np.array([nz(acr[i-1]+2*acr[i]+acr[(i+1)%n]) for i in range(n)])
    wr=lambda z:I(z,[.955,.98,1.02,1.17],[.0100,.0130,.0095,.0085]);rows=[[] for _ in range(6)]
    for i in range(n):
        p=X_[i][0];b=wr(p[2]);h=.0032
        for k,(s,o) in enumerate(((0,-.004),(0,h-.0012),(.0012,h),(b-.0012,h),(b,h-.0012),(b,-.004))):q,n2,w2=B.near(p+acr[i]*s);rows[k].append(T.v(q+n2*o,w2))
    T.grid(rows,'wh',True);T.orient(0,lambda c_:c_-np.array((.05,0,c_[2])));build_["HL"]=(np.array([x[0] for x in X_]),acr,np.array([wr(x[0][2]) for x in X_]))
    # belt: a slanted magenta strap with a white border, from the diamond end in front round the hip to the back
    Bt=Part('11 Hip belt',jig=False);sh=lambda s:(16+s*150);zt=lp([(0,1.128),(.04,1.148),(.20,1.196),(.35,1.214),(.7,1.205),(1,1.19)]);h=lp([(0,.034),(.10,.066),(.25,.060),(1,.056)])
    def fb(s,v):a=46+s*132;z=zt(s)+(v-.5)*h(s);return torso(a,z,0.,B)
    us=[0,.05,.10,.16,.24,.33,.43,.54,.66,.78,.9,1.];plate(Bt,fb,us,[0,.13,.5,.87,1.],.0062,lambda r,c:'wh' if r in(0,3) or c==0 else 'mg',lip=.0014,wall=.006,out=lambda c:nz(c*(1,1,0)))
    # garter strap and its clip
    G=Part('24 Garters',jig=False);xc=lambda z:float(I(z,[.80,.95,1.10,1.13],[.104,.108,.0995,.0965]))
    def gs(u,z):
        x=xc(z)+u*.0145;p,n,w=B.ray((x,-.42,z),(0,1,0),.6);return p,n,w
    zs=[.935,.965,1.0,1.03,1.06,1.09,1.118];plate(G,gs,[-1,-.33,.33,1],zs,.0040,'st',lip=.0012,wall=.004,rim=(0,0,1,1),out=lambda c:-Y)
    hw=lp([(0,.0130),(.45,.0355),(1,.0245)]);zz=lambda v:mid(.802,.946,v)
    def clip(u,v):p,n,w=B.ray((xc(.87)+u*hw(v),-.42,zz(v)),(0,1,0),.6);p2,n2,_=B.ray((xc(.87),-.42,zz(v)),(0,1,0),.6);return p*(1,.35,1)+p2*(0,.65,0),nz(n*.4+n2),w
    plate(G,clip,[-1,-.5,0,.5,1],[0,.22,.45,.72,1.],.0105,'wh',lip=.0018,wall=.022,out=lambda c:-Y)
    p,n,w=clip(0,.42);i0=len(G.F);c=G.v(p+n*.0145,w);r=[G.v(p+n*.0112+X*a+Z*b,w) for a,b in((0,.036),(.0165,0),(0,-.036),(-.0165,0))]
    for i in range(4):G.f([r[i],r[(i+1)%4],c],'ye')
    G.orient(i0,lambda c_:n);r2=[G.v(p+n*.0104+X*a*1.16+Z*b*1.12,w) for a,b in((0,.036),(.0165,0),(0,-.036),(-.0165,0))];r3=[G.v(p+n*.0108+X*a+Z*b,w) for a,b in((0,.036),(.0165,0),(0,-.036),(-.0165,0))];i0=len(G.F);G.grid([r2,r3],'ln',True);G.orient(i0,lambda c_:n)
    H_=Part('23 Stocking band',jig=False);fn=lambda a,z:leg(a,z);us=[i*360/20-180 for i in range(20)];zl=lambda a:.852+.006*math.cos(D(a-40))
    plate(H_,lambda a,v:leg(a,mid(zl(a)-.024,zl(a),v)),us,[0,.5,1.],.0030,'st',closed=True,lip=.0012,wall=.004,out=lambda c_:c_-np.array((.095,0,c_[2])))
# ------------------------------------------------ legs
def legs():
    ax=lambda z:np.array(((lambda q:(q[0]+q[1])/2)(sm.body(z)),(lambda q:(q[2]+q[3])/2)(sm.body(z)),z));kw=lambda p:(lambda k:one(thigh_l=1-k,calf_l=k))(float(ss(.66,.56,p[2])))
    # white pieces at the sides of the knee, under the plates
    S=Part('26 Knee socket');r=lambda z:float(I(z,[.44,.50,.56,.60,.625],[.0605,.0640,.0610,.0560,.0480]))
    rg=[(ax(z),X,Y,r(z)*.98,r(z)*1.02,2.1) for z in(.440,.445,.47,.50,.53,.56,.585,.605,.620,.625)];tube(S,rg,'wh',lambda p:one(calf_l=1.) if p[2]<.56 else kw(p),n=24)
    # greave: closed round the lower leg, pointed at the front
    G=Part('27 Greave');us=[i*360/24-180 for i in range(24)];top=lp([(-180,.505),(-130,.470),(-75,.468),(-46,.497),(-26,.535),(26,.535),(46,.497),(75,.468),(130,.470),(180,.505)]);bot=.190
    w0=lp([(.19,.0365),(.24,.0385),(.30,.0400),(.36,.0440),(.42,.0520),(.47,.0585),(.50,.0600),(.54,.0560)]);d0=lp([(.19,.0400),(.24,.0415),(.30,.0450),(.36,.0520),(.42,.0600),(.47,.0640),(.50,.0650),(.54,.0600)])
    def gv(a,v):
        z=mid(bot,top(a),v);c=ax(z);s,k=math.sin(D(a)),math.cos(D(a));q=2.2;f=(abs(s)**q+abs(k)**q)**(-1/q);edge=.0045*max(0,1-abs(abs(a)-34)/14)*float(ss(.30,.46,z));p=c+np.array((s*f*(w0(z)+edge),-k*f*(d0(z)+edge+.006*max(0,k)**3),0));n=nz((s/w0(z),-k/d0(z),0));return p,n,one(calf_l=1.)
    plate(G,gv,us,[0,.03,.12,.24,.37,.50,.62,.73,.83,.92,1.],.0045,'mg',closed=True,lip=.0020,wall=.010,out=lambda c_:c_-ax(c_[2]))
    L=Part('27 Greave lines',True,ink=0,back=1);gl=lambda a,z:(lambda q:(q[0]+q[1]*.0046,q[1],q[2]))(gv(a,(z-bot)/(top(a)-bot)))
    for s in(1,-1):line(L,gl,[(s*35,.505),(s*33,.440),(s*27,.360),(s*24,.200)],.0016)
    line(L,gl,[(180,.500),(180,.200)],.0014)
    # knee plate: a six-sided shield with a raised middle
    K=Part('27 Knee plate');cx=ax(.60)[0];hw=lp([(.538,.0300),(.550,.0330),(.619,.0500),(.640,.0480),(.672,.0350)]);py=lambda z:float(I(z,[.538,.57,.60,.64,.672],[-.0740,-.0800,-.0840,-.0870,-.0850]))
    zs=[.538,.556,.578,.600,.619,.640,.657,.672];uu=[-1,-.78,-.60,-.30,0,.30,.60,.78,1]
    def kp(u,z,k=0.):w_=hw(z);dep=.0 if abs(u)<=.6 else .044*((abs(u)-.6)/.4)**1.25;return np.array((cx+u*w_*(1-.10*k),py(z)+dep+k*.006,z+(.003*k if z<.6 else -.003*k)))
    kw1=one(calf_l=.62,thigh_l=.38);o=[[K.v(kp(u,z),kw1) for u in uu] for z in zs];K.grid(o,'mg');K.orient(0,lambda c:-Y);i0=len(K.F);n_=[[K.v(kp(u,z,1.),kw1,.6) for u in uu] for z in zs];K.grid(n_,'nk');K.orient(i0,lambda c:Y)
    m=len(uu);loop_=lambda R:R[0]+[r[-1] for r in R[1:-1]]+R[-1][::-1]+[r[0] for r in R[1:-1]][::-1];i0=len(K.F);a,b=loop_(o),loop_(n_);K.grid([a,b],'mg',True);K.orient(i0,lambda c:c-np.array((cx,c[1],.605)))
    KL=lambda u,z:(kp(u,z),nz((u*.3,-1,0)),kw1)
    for s in(1,-1):line(L,KL,[(s*.60,.670),(s*.60,.619),(s*.62,.540)],.0016)
    line(L,KL,[(-.95,.668),(.95,.668)],.0014)
    boot(ax)
def boot(ax):
    """the shoe cage of Silver's boot (one tube from toe to shaft), moved to her foot: white toe cap, pink upper, dark sole, white heel"""
    P=Part('28 Short boot');cx=.114;dy=.0220
    R=[((-.2150,.0170),(-.2145,.0110),.018,2.),((-.2115,.0330),(-.2095,.0095),.0330,2.1),((-.2030,.0480),(-.1960,.0090),.0445,2.5),((-.1880,.0600),(-.1720,.0090),.0520,2.9),((-.1640,.0720),(-.1300,.0090),.0550,3.1),((-.1370,.0835),(-.0940,.0090),.0540,3.),
       ((-.1235,.1000),(-.0720,.0115),.0490,2.3),((-.1120,.1180),(-.0480,.0390),.0445,2.2),((-.0990,.1360),(-.0220,.0660),.0415,2.15),((-.0880,.1540),(.0100,.0880),.0395,2.1),((-.0800,.1700),(.0420,.1080),.0390,2.1),((-.0740,.1840),(.0460,.1330),.0385,2.05),((-.0690,.2000),(.0440,.1700),.0385,2.),((-.0660,.2120),(.0420,.2060),.0385,2.),((-.0600,.2110),(.0360,.2050),.0330,2.)]
    fw=lambda p:(lambda k:one(foot_l=1-k,ball_l=k))(float(ss(-.068,-.112,p[1])))
    rg=[]
    for a,b,w,pw in R:a,b=np.array((cx,a[0]+dy,a[1])),np.array((cx,b[0]+dy,b[1]));rg.append(((a+b)/2,X,(a-b)/np.linalg.norm(a-b),w*.97,np.linalg.norm(a-b)/2,pw))
    tube(P,rg,'mg',fw,n=20,closed=(1,0),out=lambda c:c-np.array((cx,np.clip(c[1],-.17,.02),.03+.10*ss(-.14,-.01,c[1]))))
    V=np.array(P.V);low=V[:,1]<-.044;V[low,2]=np.maximum(V[low,2],.0085);P.V=list(V)
    P.cutline=lambda p:p[:,2]-(.030+.42*np.maximum(-p[:,1]-.118,0)+.10*np.abs(p[:,0]-cx)*0-.55*np.maximum(p[:,1]+.118,0))-1e-5;P.cutcol=('mg','wh')
    LB=[q for q in PARTS if q.name=='27 Greave lines'][0];BL=Part('28 Boot lines',True,ink=0,back=1)
    def cap(a,_,k=5):r=rg[k];c=r[0]+r[1]*(r[3]+.0008)*math.copysign(abs(math.cos(D(a)))**(2/r[5]),math.cos(D(a)))+r[2]*(r[4]+.0008)*math.copysign(abs(math.sin(D(a)))**(2/r[5]),math.sin(D(a)));return c,nz(c-r[0]),fw(c)
    line(BL,cap,[(12,0),(50,0),(90,0),(130,0),(168,0)],.0018,'ln',lift=.0004,taper=False)
    So=Part('30 Heel');ys=np.array([-.2175,-.2150,-.2070,-.1910,-.1650,-.1370,-.1080,-.0840,-.0690])+dy;hw=lp([(-.2175+dy,.014),(-.2150+dy,.0205),(-.2070+dy,.0340),(-.1910+dy,.0460),(-.1650+dy,.0535),(-.1370+dy,.0545),(-.1080+dy,.0505),(-.0840+dy,.0440),(-.0660+dy,.0380)]);rows=[]
    for y in ys:h=float(hw(y));up=.0135;zl=.0015 if y<ys[1]-1e-4 else 0.;rows.append([So.v((cx+s*h,y,z),fw((0,y,0))) for s,z in((-1.,zl),(-1.,up),(-.5,up),(.5,up),(1.,up),(1.,zl),(.5,zl),(-.5,zl))])
    So.grid(rows,'nk',True);[So.f([r[i] for i in q][::d_],'nk') for r,d_ in((rows[0],-1),(rows[-1],1)) for q in((0,1,2,7),(7,2,3,6),(6,3,4,5))];So.orient(0,lambda c:c-np.array((cx,np.clip(c[1],-.18,-.06),.007)))
    H_=[(.000,.0050,.0650,.0300),(.004,.0040,.0660,.0310),(.012,.0040,.0660,.0310),(.0125,.0035,.0665,.0315),(.040,.0010,.0670,.0320),(.072,-.0060,.0690,.0335),(.092,-.0180,.0700,.0345),(.112,-.0100,.0660,.0330)]
    tube(So,[((cx,(a+b)/2,z),X,Y,w,(b-a)/2,3.8) for z,a,b,w in H_],lambda r,c:'nk' if r<2 else 'wh',one(foot_l=1),n=16,closed=(1,0),out=lambda c:c-np.array((cx,.034,np.clip(c[2],.01,.1))))
    # the wide white strap, lower at the heel side, with a dark disc on both sides
    A=Part('29 Canted strap');aw=one(calf_l=.35,foot_l=.65);t=nz((0,.22,1.));u,v=X,np.cross(t,X);c=np.array((cx,-.008,.170));bz=lambda k:I(k,[-.034,0,.034],[1.04,1.,.97])
    tube(A,[(c+t*k,u,v,rx,ry,2.3) for k,rx,ry in((-.0330,.040,.050),(-.0332,.0490,.0600),(-.0312,.0512,.0625),(0.,.0500,.0615),(.0312,.0505,.0620),(.0332,.0485,.0600),(.0330,.038,.048))],'wh',aw,n=24)
    for s in(1,-1):
        cc=np.array((cx+s*.0490,.004,.168));a_,b_,n_=frame((s*1.,0,0));q=lambda k,rd:(cc+n_*k,a_,b_,rd,rd);tube(A,[q(-.010,.0190),q(.0045,.0190),q(.0065,.0175),q(.0065,.0125),q(.0040,.0115),q(.0040,.004)],['nk','nk','nk','vi','vi'].__getitem__ and (lambda r,c_:['nk','nk','nk','vd','vi'][r]),aw,n=16,closed=(0,1),out=lambda p:nz(p-(cc-n_*.02)))
        A.C[-7:]=['vi']*7
# ------------------------------------------------ arms
def arms():
    ac=lambda x:np.array((x,sm.arm(x)[0],sm.arm(x)[1]));el=one(lowerarm_l=1.);up=one(upperarm_l=1.);TW=lambda rs:[(ac(x),Y,Z,r,r,2.15) for x,r in rs]
    mx=lambda p:(lambda k:one(upperarm_l=1-k,lowerarm_l=k))(float(ss(.355,.392,p[0])))
    P=Part('21 Elbow ring');tube(P,TW([(.3830,.0360),(.3832,.0440),(.3850,.0462),(.3940,.0466),(.4030,.0462),(.4050,.0440),(.4052,.0360)]),'wh',el,n=20)
    C=Part('21 Long cuff');BR=[(.4040,.0360),(.4042,.0440),(.4080,.0470),(.4300,.0520),(.4600,.0570),(.5000,.0600),(.5400,.0600),(.5640,.0585)];tube(C,TW(BR),'mg',el,n=24)
    W=Part('21 White cuff');tube(W,TW([(.5580,.0540),(.5582,.0640),(.5610,.0665),(.5800,.0672),(.6060,.0688),(.6240,.0700),(.6275,.0690),(.6285,.0660),(.6260,.0600),(.6000,.0500),(.5990,.0280)]),lambda r,c:'wh' if r<7 else 'ws',el,n=24)
    L=Part('21 Cuff lines',True,ink=0,back=1);bs=lambda a,x:(lambda r:(ac(x)+np.array((0,math.sin(D(a))*r,math.cos(D(a))*r)),np.array((0,math.sin(D(a)),math.cos(D(a)))),el))(float(I(x,[q[0] for q in BR[1:]],[q[1] for q in BR[1:]]))+.0004)
    line(L,bs,[(-128,.410),(-140,.470),(-132,.553)],.0014);line(L,bs,[(40,.412),(52,.470),(40,.553)],.0014)
    # shoulder caps: two flared pieces that open outward and up, white with a magenta field
    w=one(upperarm_l=.35,clavicle_l=.65);A=Part('20 Auricle')
    def cap(x0,r0,x1,r1,tip,az,cols,sq=.10):
        """a: 0 on top, + to the back. The outer edge comes to a point on top"""
        aa=np.linspace(-az,az,17);hs=[0,.16,.5,.84,1.]
        def pt(a,h,k=0.):q=1-abs(a)/az;x=x0+(x1-x0)*(.30+.70*q**.8)*h;r=r0+(mid(r0*1.12,r1,q**.7)-r0)*h**1.15+tip*q**3*h;c=ac(x);c[1]=0.;return c+np.array((k*.8,math.sin(D(a))*(r-k*.6)*1.05,math.cos(D(a))*(r-k)))
        i0=len(A.F);o=[[A.v(pt(a,h),w) for a in aa] for h in hs];A.grid(o,lambda r,c:cols(r,c));f=lambda c_:c_-ac(c_[0])+(-.03,0,0);A.orient(i0,f);i0=len(A.F);n_=[[A.v(pt(a,h,.0055),w,.6) for a in aa] for h in hs];A.grid(n_,'ws');A.orient(i0,lambda c_:-f(c_));i0=len(A.F)
        a_=o[0]+[r[-1] for r in o[1:-1]]+o[-1][::-1]+[r[0] for r in o[1:-1]][::-1];b_=n_[0]+[r[-1] for r in n_[1:-1]]+n_[-1][::-1]+[r[0] for r in n_[1:-1]][::-1];A.grid([a_,b_],'wh',True);A.orient(i0,lambda c_:nz(c_-np.array((.16,0,1.50))))
    cap(.112,.0640,.205,.0800,.0160,118,lambda r,c:'mg' if r in(1,2) and 2<=c<=13 else 'wh');cap(.158,.0530,.244,.0560,.0080,100,lambda r,c:'wh')
