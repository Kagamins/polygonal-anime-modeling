"""Silver: body, armour and boots from her drawings. Numbers are read off the turnaround (2.393 mm a pixel) and the armour sheet"""
from kit5 import *
import forms
X,Y,Z=np.eye(3)
lp=lambda t:(lambda a,q=np.array(t,float):float(I(a,q[:,0],q[:,1])))
def spl(P,n,closed=False):                               # even points along a smooth curve
    from scipy.interpolate import splprep,splev
    P=np.array(P,float);P=np.vstack([P,P[:1]]) if closed else P;tk,_=splprep(P.T,s=0,k=3,per=closed);q=np.array(splev(np.linspace(0,1,2000),tk)).T;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,L[-1],n+1 if closed else n);r=np.stack([I(t,L,q[:,i]) for i in range(q.shape[1])],1);return r[:-1] if closed else r
# ------------------------------------------------ cups: hard half shells over the breast forms
CC=np.array((.0660,-.1100,1.3300));CR=np.array((.0760,.1140,.0745))
def cdir(p):return nz((np.asarray(p,float)-CC)/CR)
def fd(x,z):                                             # direction of a point of the front view on the cup
    a,c=(x-CC[0])/CR[0],(z-CC[2])/CR[2];r=a*a+c*c
    if r>.985:a,c=a*.9925/math.sqrt(r),c*.9925/math.sqrt(r)
    return np.array((a,-math.sqrt(max(0,1-a*a-c*c)),c))
TOP=[(.0060,1.3090),(.0200,1.3240),(.0370,1.3430),(.0560,1.3610),(.0760,1.3735),(.0950,1.3770),(.1140,1.3710),(.1300,1.3580)]
Tdir=[nz(q) for q in spl([fd(*p) for p in TOP]+[nz((.95,-.02,.20)),nz((.74,.66,.08))],60)]
Bdir=[nz(q) for q in spl([nz((-.88,-.44,-.36)),nz((-.84,-.20,-.52)),nz((-.62,.05,-.78)),nz((-.22,.14,-.97)),nz((.28,.18,-.94)),nz((.66,.34,-.66)),nz((.80,.52,-.28)),nz((.84,.54,-.02))],60)]
def slerp(a,b,t):w=math.acos(np.clip(a@b,-1,1));return (math.sin((1-t)*w)*a+math.sin(t*w)*b)/math.sin(w) if w>1e-6 else a
def cupS(u,v):
    k=u*59;i=min(int(k),58);f=k-i;a=nz(Tdir[i]*(1-f)+Tdir[i+1]*f);b=nz(Bdir[i]*(1-f)+Bdir[i+1]*f);q=slerp(a,b,v);p=CC+q*CR;n=nz(q/CR);_,_,w=FL.near(p);return p,n,w
def zband(x):return float(I(abs(x),[p[0] for p in TOP],[p[1] for p in TOP]))      # upper edge of the red band, front view
def chestskin():
    """the body with the full form of her earlier model: two round forms that meet in the middle, running on softly above the band; flat where the plate covers it"""
    x,y,z=np.abs(S[:,0]),S[:,1],S[:,2];V=SF.copy();e=1-((x-CC[0])/CR[0])**2-((z-CC[2])/CR[2])**2;f=np.where(e>0,CC[1]-CR[1]*.982*np.sqrt(np.maximum(e,0)),9.)
    k=.012;y0=SF[:,1];h=np.clip(.5+.5*(y0-f)/k,0,1);ny=y0*(1-h)+f*h-k*h*(1-h);on=(y0<-.070)&(x<.140)&(z>1.24)&(f<8);w=ss(-.070,-.090,y0)*(1-ss(.122,.140,x));V[:,1]=np.where(on,y0+(ny-y0)*w,y0)
    zb=np.array([zband(v) for v in x]);M=np.c_[np.abs(V[:,0]),V[:,1:]];r=np.linalg.norm((M-CC)/CR,axis=1);q=ss(.001,-.012,z-zb)*(y0<-.07)*(r>.90)*(x>.004)*on;In=CC+(M-CC)*(.90/np.maximum(r,1e-6))[:,None];M=M+(In-M)*q[:,None];V=np.c_[M[:,0]*np.where(S[:,0]<0,-1,1),M[:,1:]]
    t=np.where(y0>-.07,1,ss(1.276,1.300,z));return SF+(V-SF)*t[:,None]
SK=Surf(chestskin())
def strapline():
    q=spl([(.083,-.052,1.424),(.0925,-.085,1.411),(.1030,-.115,1.397),(.1140,-.140,1.381),(.1225,-.148,1.363),(.1280,-.146,1.346)],11);X_=[SK.near(p) for p in q];Q=np.array([x[0] for x in X_]);N=np.array([x[1] for x in X_])
    for _ in range(4):
        A=Q.copy();A[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4;Q=A;A=N.copy();A[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4;A[0]=(N[0]+N[1])/2;A[-1]=(N[-1]+N[-2])/2;N=np.array([nz(n) for n in A])
    T=np.gradient(Q,axis=0);S_=np.array([nz(np.cross(t,n)) for t,n in zip(T,N)]);S_*=np.sign(S_[:,:1]);return Q,N,S_
STRAP=strapline()
# ------------------------------------------------ leg opening of the suit, as a loop round the left hip
HIP=[(.0300,-.150,.971),(.053,-.150,1.001),(.083,-.150,1.043),(.112,-.125,1.092),(.130,-.085,1.128),(.138,-.055,1.136),(.132,-.015,1.130),(.112,.030,1.108),(.084,.060,1.078),(.056,.066,1.042),(.036,.066,1.012),(.0215,.056,.984),(.0150,.043,.962),(.0095,.025,.940),(.0095,-.010,.936),(.0095,-.050,.936),(.0095,-.090,.940),(.0170,-.118,.952),(.0245,-.135,.962)]
def loop(P,n,it=3):
    q=spl(P,n,True)
    def on(p):
        if p[2]<.966 and -.112<p[1]<.040:return B.ray((min(p[0],.0070),p[1],.86),(0,0,1),.3)[0]     # from below, between the thighs
        if p[2]<.99:                                     # towards the crotch: from outside, keeping x
            o=np.array((0,-.045,1.02));d=nz((0,p[1]-o[1],p[2]-o[2]));return B.ray(np.array((p[0],0,0))+o*(0,1,1)+d*.25,-d,.4)[0]
        return B.near(p)[0]
    for _ in range(it):q=np.array([on(p) for p in q]);q=spl(q,n,True)
    return np.array([on(p) for p in q])
# ------------------------------------------------ thigh band
UP=lp([(-180,.853),(-90,.853),(-72,.858),(-52,.878),(-35,.908),(-20,.937),(-6,.964),(46,.964),(66,.925),(82,.892),(98,.868),(114,.857),(130,.853),(180,.853)])
RD=lp([(-180,.829),(-90,.829),(-68,.834),(-48,.853),(-32,.880),(-17,.906),(-3,.930),(43,.930),(62,.893),(80,.861),(98,.841),(114,.832),(130,.829),(180,.829)])
WH=lp([(-180,.791),(-90,.791),(-60,.795),(-40,.811),(-20,.842),(0,.873),(36,.873),(58,.840),(80,.813),(98,.799),(114,.793),(130,.791),(180,.791)])
LOWf=lp([(0,1.272),(11,1.270),(22,1.219),(27,1.222),(45,1.262),(75,1.264),(110,1.252),(180,1.246)])
HIf=lp([(0,1.318),(12,1.325),(30,1.338),(80,1.336),(100,1.338),(116,1.362),(128,1.398),(140,1.432),(152,1.452),(180,1.454)])
def build():
    PARTS.clear();mid=lambda a,b,t:a+(b-a)*t
    # ============ chest plate (white), under the cups, round the back
    P=Part('22 • Cuirass',False)
    LOW,HI=LOWf,HIf
    ha=[0,5.5,11,16.5,22,27,33,39,45,52,60,68,76,84,92,100,108,116,124,132,141,150,160,170,180];us=[-a for a in ha[:0:-1]]+ha[:-1]
    fn=lambda a,v:torso(a,mid(LOW(abs(a)),HI(abs(a)),v))
    plate(P,fn,us,[0,.10,.25,.42,.6,.8,1.],.0075,'wh',closed=True,lip=.002,wall=.010)
    cs=lambda a,z:(lambda q:(q[0]+q[1]*.0075,q[1],q[2]))(torso(a,z))
    L=Part('Panel lines',False,ink=0,back=1)
    for s in(1,-1):
        line(L,cs,[(s*40,1.318),(s*40,1.292),(s*33,1.280),(s*32,1.250)],.0013);line(L,cs,[(s*62,1.330),(s*66,1.300),(s*98,1.296)],.0012);line(L,cs,[(s*98,1.330),(s*98,1.256)],.0012)
    line(L,cs,[(180,1.40),(180,1.262)],.0012)
    # ============ keel: the red wedge between the cups
    K=Part('25 • Keel',False);fr=lambda x,z:(lambda q:q)(FL.ray((x,-.08,z),(0,-1,0),.3))
    kw=lp([(0,.0165),(.8,.0225),(1,.0205)]);plate(K,lambda u,v:fr(u*kw(v),mid(1.261,1.324,v)-.006*(1-abs(u))*(v>.99)),[-1,-.5,0,.5,1],[0,.35,.8,1],lambda u,v:.0205+.0135*v,'r1',lip=.002,wall=.0,out=lambda c:-Y)
    # ============ cups with the red band as their upper edge
    C=Part('25 • Chevron',jig=True);nT,nB=18,14;U=[nz(Tdir[int(round(i*59/nT))]) for i in range(nT+1)]+[nz(Bdir[int(round(i*59/nB))]) for i in range(nB-1,0,-1)];n=len(U);PO=nz((.06,-1.,-.10));bnd=[i<=nT for i in range(n)]
    def at(d_,o):p=CC+d_*CR;nn=nz(d_/CR);return p+nn*o,FL.near(p)[2]
    def ring(i,m,o):                                     # m metres in from the edge
        L=np.linalg.norm((U[i]-PO)*CR)*1.08;return C.v(*at(slerp(U[i],PO,min(m/L,.9)),o))
    bw=lambda i:.0265*(.80+.20*ss(0,3,i))*(1-.25*ss(nT-4,nT,i))
    rows=[]
    for f,o in((0,None),(0,.0016),(.06,.0036),(.5,.0042),(.94,.0036),(1.,.0016),(1.02,.0002)):rows.append([ring(i,(bw(i) if bnd[i] else .0265)*f,((-.007-.020*ss(.55,.80,i/nT)) if o is None else o) if bnd[i] else (-.007 if o is None else min(o,.0002))) for i in range(n)])
    def shell(i,t):a=slerp(U[i],PO,min((bw(i) if bnd[i] else .0265)*1.02/(np.linalg.norm((U[i]-PO)*CR)*1.08),.9));return C.v(*at(slerp(a,PO,t),.0002))
    for t in(.22,.44,.66,.86):rows.append([shell(i,t) for i in range(n)])
    C.grid(rows,lambda r,c:('ws' if r==0 and c>nT*.5 else 'r1') if r<6 and c<nT else 'wh',True);q=rows[-1];k=n//2
    e=C.v(*at(PO,.0002))
    for i in range(n):C.f([q[i],q[(i+1)%n],e],'wh')
    C.orient(0,lambda c:c-CC)
    LC=Part('Panel lines cups',True,ink=0,back=1,jig=True);line(LC,lambda x,z:(lambda d_:at(d_,.0004)[:1]+(nz(d_/CR),at(d_,0)[1]))(fd(x,z)),[(.118,1.350),(.108,1.334),(.108,1.308),(.100,1.288)],.0012)
    # ============ yoke: white collar piece on the shoulders
    Yk=Part('26 • Yoke',False);nk=np.array((0.,-.012))
    def yoke(a,v):
        ca,sa=math.cos(D(a)),math.sin(D(a));r0=.043;aa=abs(a);zt=I(aa,[0,14,30,48,62,120,180],[1.408,1.414,1.424,1.428,1.4,1.4,1.385]);rm=I(aa,[0,40,62,78,95],[.09,.088,.088,.082,.066])
        g=lambda r:SK.ray((nk[0]+sa*r,nk[1]-ca*r*1.0,1.62),(0,0,-1),.5)
        lo,hi=r0,rm
        if g(hi)[0][2]<zt:
            for _ in range(14):
                m=(lo+hi)/2
                if g(m)[0][2]<zt:hi=m
                else:lo=m
        return g(r0+(hi-r0)*v)
    ya=[0,8,16,26,38,50,62,74,85,95];us=[-a for a in ya[:0:-1]]+ya
    plate(Yk,yoke,us,[0,.33,.66,1.],.0045,'wh',lip=.0016,wall=.006,out=lambda c:Z*.6+nz(c*(1,1,0)))
    # shoulder straps from the yoke down to the outer end of the band
    St=Part('26 • Strap');Qs,Ns,Ss=STRAP;m=len(Qs)-1
    def strap(u,v):i=int(round(v*m));p,n=Qs[i],Ns[i];return p+Ss[i]*u*.0098-n*.0016*u*u,nz(n+Ss[i]*u*.18),SK.near(p)[2]
    plate(St,strap,[-1,-.4,.4,1],[i/m for i in range(m+1)],.0058,'wh',lip=.0014,wall=.007,rim=(0,0,1,1),out=lambda c:np.array((.3,-1,.5)))
    # ============ drawn lines on suit and skin
    Ls=Part('Panel lines body',False,ink=0,back=1,jig=True);bs_=lambda x,z:B.ray((x,-.4 if z<9 else 0,z),(0,1,0),.6)
    line(Ls,lambda x,z:B.ray((0,-.06,z),(0,-1,0),.3),[(0,1.176),(0,1.150)],.0030,'nk');line(Ls,lambda x,z:SK.ray((0,-.06,z),(0,-1,0),.3),[(0,1.392),(0,1.328)],.0030,'sd')
    for s in(1,-1):
        line(Ls,lambda a,z,s=s:B.ray((0,-.06,z),(math.sin(D(a)),-math.cos(D(a)),0),.3),[(s*52,1.255),(s*50,1.215),(s*58,1.200),(s*56,1.165)],.0014,'nk')
        line(Ls,lambda x,z:B.ray((x,-.03,z),(0,1,0),.3),[(s*.026,.962),(s*.050,.9555),(s*.080,.9560),(s*.112,.9640)],.0022,'sd')
        line(Ls,lambda x,z:SK.ray((x,-.06,z),(0,-1,0),.3),[(s*.018,1.415),(s*.046,1.410),(s*.076,1.414)],.0015,'sd')
    # ============ choker
    Ck=Part('21 • Collar',False);c=np.array((0,-.0165,1.468));t=nz((0,-.16,1.));u,v=X,np.cross(t,X)
    dip=lambda q:q
    tube(Ck,[(c+t*k,u,v,rx,ry) for k,rx,ry in((-.018,.040,.043),(-.0175,.0455,.0485),(-.0145,.0470,.0500),(.0135,.0462,.0490),(.0165,.0448,.0475),(.017,.039,.042))],'r1',one(neck_01=.6,spine_03=.4),n=24)
    for i,p in enumerate(Ck.V):                            # it dips to a blunt V in front
        a=math.atan2(p[0],-(p[1]-c[1]));k=np.clip(1-abs(a)/.62,0,1);Ck.V[i]=p-Z*.0075*k*(p[2]<c[2])
    # ============ leg opening: red over white, one raised strip
    T=Part('23 • Hip trim',jig=True);n=64;Q=loop(HIP,n);X_=[B.near(p) for p in Q]
    wr=lambda z,y:I(z,[.945,.965,1.0,1.08,1.13],[.0055,.0085,.011,.0165,.0195]) if y<-.05 else I(z,[.945,.965,1.0,1.08,1.13],[.0055,.0080,.0095,.0125,.0185])
    ww=lambda z,y:I(z,[.965,1.0,1.05,1.10,1.14],[.0005,.010,.021,.031,.036]) if y<-.05 else I(z,[.965,1.0,1.06,1.10,1.14],[.0005,.008,.017,.022,.034])
    acr=[]
    for i in range(n):
        p,nn,w=X_[i];t=nz(X_[(i+1)%n][0]-X_[i-1][0]);s=nz(np.cross(nn,t));acr.append(s)
    acr=np.array(acr);acr*=np.sign(np.sum(acr[:,2]));
    for _ in range(4):acr=np.array([nz(acr[i-1]+2*acr[i]+acr[(i+1)%n]) for i in range(n)])
    rows=[[] for _ in range(11)]
    for i in range(n):
        p,nn,w=X_[i];a,b=wr(p[2],p[1]),ww(p[2],p[1]);h=.0042
        for k,(dst,o) in enumerate(((0,-.004),(0,h-.0014),(.0014,h),(a*.5,h+.0006),(a-.0008,h),(a+.0003,h-.0012),(a+.0010,h-.0014),(a+b*.35,h-.0008),(a+b*.7,h-.0008),(a+b,h-.0022),(a+b+.0006,-.004))):
            q,n2,w2=B.near(p+acr[i]*dst);rows[k].append(T.v(q+n2*o,w2))
    T.grid(rows,lambda r,c_:'r1' if r<5 else 'wh',True);T.orient(0,lambda c_:c_-np.array((.05,-.05,c_[2])));build.HIPLOOP=(np.array([x[0] for x in X_]),acr,np.array([wr(x[0][2],x[0][1]) for x in X_]))
    # ============ thigh band
    Th=Part('30 • Thigh band');us=[-180,-165,-150,-135,-120,-105,-90,-78,-66,-55,-44,-35,-27,-20,-13,-6,-1.5,9,20,30,40,46,54,62,70,78,87,96,106,117,130,146,163]
    e=[(0,0),(0,.05),(0,.5),(0,.94),(1,0),(1,.10),(1,.55),(1,1)]
    def th(a,k):
        s,f=e[int(k)];z=mid(UP(a),RD(a),f) if s==0 else mid(RD(a),WH(a),f);return leg(a,z)
    plate(Th,th,us,list(range(8)),lambda u,k:[.0056,.0062,.0064,.0062,.0046,.0044,.0044,.0044][int(k)],lambda r,c_:'r1' if r<4 else 'wh',closed=True,lip=.0018,wall=.006,out=lambda c_:c_-np.array((.093,-.05,c_[2])))
    Lb=Part('Panel lines legs',True,ink=0,back=1);ts=lambda a,z:(lambda q:(q[0]+q[1]*.0046,q[1],q[2]))(leg(a,z))
    for a in(-2,44):line(Lb,ts,[(a,RD(a)-.002),(a*1.0,WH(a)+.002)],.0012)
    # ============ shin
    Sh=Part('32 • Shin');TOPZ=lp([(-180,.566),(-160,.574),(-135,.590),(-90,.588),(-40,.572),(0,.566),(40,.572),(90,.588),(135,.590),(160,.574),(180,.566)]);BOT=lp([(-180,.212),(-150,.200),(-90,.180),(-30,.198),(0,.206),(30,.198),(90,.180),(150,.200),(180,.212)]);so=lambda a,v:I(v,[0,.3,.7,1],[.0065,.0075,.0055,.0085])
    us=[i*360/24-180 for i in range(24)];fn=lambda a,v:leg(a,mid(BOT(a),TOPZ(a),v));plate(Sh,fn,us,[0,.05,.16,.28,.40,.52,.63,.73,.82,.90,.96,1.],so,'wh',closed=True,lip=.0022,wall=.008,out=lambda c_:c_-np.array((.093,-.03,c_[2])))
    ssf=lambda a,z:(lambda q:(q[0]+q[1]*so(a,(z-BOT(a))/(TOPZ(a)-BOT(a))),q[1],q[2]))(leg(a,z))
    line(Lb,ssf,[(0,.555),(0,.225)],.0013)
    for s in(1,-1):line(Lb,ssf,[(s*42,.560),(s*42,.450),(s*66,.405)],.0013)
    line(Lb,ssf,[(62,.565),(62,.470),(98,.395),(128,.420),(140,.540)],.0013);line(Lb,ssf,[(180,.552),(180,.420)],.0012);line(Lb,ssf,[(150,.440),(180,.420),(210,.440)],.0012)
    # ============ knee guard
    G=Part('31 • Floating knee');cx=.0925;Hw=lp([(0,.002),(.05,.0145),(.14,.0270),(.27,.0385),(.42,.0460),(.55,.0475),(.68,.0435),(.80,.0335),(.90,.0205),(.97,.0085),(1,.002)]);Zt=lambda t:.6965-.168*t;yf=lp([(0,-.1420),(.2,-.1500),(.38,-.1525),(.55,-.1480),(.75,-.1330),(.9,-.1160),(1,-.1050)]);yr=lp([(0,-.1390),(.12,-.1200),(.3,-.0960),(.45,-.0840),(.6,-.0840),(.75,-.0920),(.9,-.1010),(1,-.1030)])
    kw=one(calf_l=.62,thigh_l=.38)
    def knee(s,t,k=0.):                                    # s -1..1 across, t 0 top .. 1 bottom
        th_=s*math.pi/2;w=Hw(t)*(1-k*.10);y0,y1=yf(t)+k*.0055,yr(t);return np.array((cx+w*math.copysign(abs(math.sin(th_))**.92,s),y0+(y1-y0)*(1-math.cos(th_)**.86 if abs(s)<1 else 1),Zt(t)-(.004*k if t<.5 else -.004*k)))
    ts_=[0,.045,.12,.22,.34,.46,.58,.70,.80,.89,.96,1];sr=np.linspace(-1,1,11);o=[[G.v(knee(s,t),kw) for s in sr] for t in ts_];G.grid(o,'wh');G.orient(0,lambda c_:c_-np.array((cx,-.06,c_[2])));i0=len(G.F)
    inn=[[G.v(knee(s,t,1.),kw,.6) for s in sr] for t in ts_];G.grid(inn,'bk');G.orient(i0,lambda c_:np.array((cx,-.06,c_[2]))-c_)
    for sd in(0,-1):i1=len(G.F);G.grid([[r[sd] for r in o],[r[sd] for r in inn]],lambda r,c_:'bk' if c_>5 else 'ws');G.orient(i1,lambda c_,sd=sd:np.array((0,1.,0)))
    Lk=lambda s,t:(knee(s,t),nz((knee(s,t)-np.array((cx,-.075,Zt(t))))*(1,1,.3)),kw)
    for s in(1,-1):line(Lb,Lk,[(s*.62,.13),(s*.40,.16),(s*.42,.24),(s*.62,.26)],.0012);line(Lb,Lk,[(s*.66,.72),(s*.40,.70),(s*.34,.78),(s*.52,.86)],.0012)
    # black rim under the guard, as drawn
    i0=len(G.F);rim=[(-.999,t) for t in(.62,.72,.81,.90,.965)]+[(0,1.)]+[(.999,t) for t in(.965,.90,.81,.72,.62)];rr=[[],[]]
    orb(G,(cx+.0410,-.040,.604),(1,-.06,0),.050,.0300,.0225,kw);orb(G,(cx-.0410,-.040,.604),(-1,-.06,0),.050,.0300,.0195,kw,dome=.18)
    # ============ ankle discs and strap
    A=Part('33 • Ankle');aw=one(calf_l=.5,foot_l=.5);orb(A,(.0915+.036,-.0075,.175),(1,0,0),.0555,.0300,.0225,aw);orb(A,(.0915-.036,-.0075,.175),(-1,0,0),.0555,.0300,.0195,aw,dome=.18)
    i0=len(A.F);ax=nz((0,-.024,-.041));rows=[[] for _ in range(9)]
    for i in range(13):
        q=math.pi*i/12;cp=np.array((.0915+.0425*math.cos(q),-.030-.0665*math.sin(q)**.9,.1905+.0310*math.sin(q)));tn=nz((-.0425*math.sin(q),-.0665*math.cos(q),.0310*math.cos(q)));nn=nz(np.cross(tn,ax));nn=nn if nn@np.array((cp[0]-.0915,cp[1]+.02,0.0))>0 else -nn
        for k,(s,o_) in enumerate(((-.021,-.005),(-.021,0),(-.0190,.0018),(-.007,.0022),(.007,.0022),(.0190,.0018),(.021,0),(.021,-.005),(-.021,-.005))):rows[k].append(A.v(cp+ax*s+nn*o_,aw))
    A.grid(rows,lambda r,c_:'m2' if r in(0,6,7) else ['m1','m0','m1','m1','m0','m0','m1','m2','m1','m0','m1','m1'][c_]);A.orient(i0,lambda c_:c_-np.array((.0915,-.03,.205)))
    boot();pauldron(L);arm(L);return PARTS
def boot():
    P=Part('34 • Boot');cx=.0925
    R=[((-.2150,.0150),(-.2145,.0080),.018,2.),((-.2115,.0300),(-.2095,.0065),.0330,2.1),((-.2030,.0455),(-.1960,.0060),.0445,2.5),((-.1880,.0585),(-.1720,.0060),.0520,2.9),((-.1640,.0710),(-.1300,.0060),.0555,3.1),((-.1370,.0815),(-.0940,.0060),.0550,3.),
       ((-.1355,.0800),(-.0925,.0060),.0530,2.8),((-.1235,.1020),(-.0720,.0085),.0490,2.3),((-.1120,.1225),(-.0480,.0360),.0445,2.2),((-.0990,.1440),(-.0220,.0660),.0405,2.15),((-.0880,.1640),(.0100,.0880),.0380,2.1),((-.0800,.1760),(.0500,.1080),.0370,2.1),((-.0760,.1810),(.0535,.1330),.0365,2.05),((-.0720,.1850),(.0490,.1680),.0355,2.),((-.0690,.1880),(.0430,.2020),.0350,2.),((-.0600,.1870),(.0360,.2010),.0300,2.),((-.0580,.1700),(.0340,.1800),.0290,2.)]
    fw=lambda p:(lambda k:one(foot_l=1-k,ball_l=k))(float(ss(-.092,-.132,p[1])))
    rg=[]
    for a,b,w,pw in R:a,b=np.array((cx,)+a),np.array((cx,)+b);rg.append(((a+b)/2,X,(a-b)/np.linalg.norm(a-b),w,np.linalg.norm(a-b)/2,pw))
    Q=tube(P,rg,'wh',fw,n=20,closed=(1,0),out=lambda c:c-np.array((cx,np.clip(c[1],-.19,.0),.03+.10*ss(-.16,-.03,c[1]))))
    # a flat sole: nothing under the tread line
    V=np.array(P.V);low=V[:,1]<-.066;V[low,2]=np.maximum(V[low,2],.0055);P.V=list(V)
    P.cutline=lambda p:p[:,2]-(.0475+1.087*(p[:,1]+.092))-1e-5+np.where(p[:,1]>-.029,-.5,0)
    LB=[q for q in PARTS if q.name=='Panel lines legs'][0]
    # seam of the toe cap
    def cap(a,_):r=rg[5];c=r[0]+r[1]*(r[3]+.0008)*math.copysign(abs(math.cos(D(a)))**(2/r[5]),math.cos(D(a)))+r[2]*(r[4]+.0008)*math.copysign(abs(math.sin(D(a)))**(2/r[5]),math.sin(D(a)));return c,nz(c-r[0]),fw(c)
    line(LB,cap,[(-30,0),(20,0),(90,0),(160,0),(210,0)],.0022,'bk',lift=.0004,taper=False)
    # sole: a black slab under the front of the foot, and the shank
    So=Part('35 • Heel');ys=[-.2165,-.2140,-.2060,-.1900,-.1650,-.1370,-.1080,-.0840,-.0690];hw=lp([(-.2165,.013),(-.2140,.0195),(-.2060,.0330),(-.1900,.0455),(-.1650,.0535),(-.1370,.0555),(-.1080,.0515),(-.0840,.0450),(-.0660,.0390),(-.0500,.0330)]);rows=[]
    for y in ys:h=hw(y);up=.0105;zl=.0015 if y<-.2145 else .003 if y>-.075 else 0.;rows.append([So.v((cx+s*h,y,z),fw((0,y,0))) for s,z in((-1.,zl),(-1.,up),(-.5,up),(.5,up),(1.,up),(1.,zl),(.5,zl),(-.5,zl))])
    So.grid(rows,'bk',True);[So.f([r[i] for i in q][::d_],'bk') for r,d_ in((rows[0],-1),(rows[-1],1)) for q in((0,1,2,7),(7,2,3,6),(6,3,4,5))]
    So.orient(0,lambda c:c-np.array((cx,np.clip(c[1],-.2,-.08),.005)))
    # heel block
    H_=[(.000,-.0100,.0370,.0205),(.004,-.0105,.0380,.0212),(.035,-.0110,.0420,.0222),(.066,-.0140,.0462,.0246),(.088,-.0240,.0485,.0262),(.112,-.0150,.0470,.0235)]
    tube(So,[((cx,(a+b)/2,z),X,Y,w,(b-a)/2,3.6) for z,a,b,w in H_],'bk',one(foot_l=1),n=16,closed=(1,0),out=lambda c:c-np.array((cx,.014,np.clip(c[2],.01,.1))))
import os
PAUL=float(os.environ.get('PAUL','.35'))
def pauldron(L):
    P=Part('27 • Pauldron');c=np.array((.160,-.025,1.4425));R=(.0680,.0765,.0695);w=one(upperarm_l=PAUL,clavicle_l=1-PAUL);zl=lambda a:1.3765+.052*abs(math.sin(D(a)))**1.5
    def su(a,z,k=0.):
        h=(z-c[2])/R[2];r=max(0,1-min(1,max(0,h))**2.15)**(1/2.15) if h>0 else 1-.24*min(1.2,-h)**1.7;s_,c_=math.sin(D(a)),math.cos(D(a));q=2.25;f=(abs(s_)**q+abs(c_)**q)**(-1/q);p=c+np.array((s_*f*(R[0]-k)*r,-c_*f*(R[1]-k)*r,(z-c[2])-k*max(0,h)));return p
    def full(a,z):p=su(a,z);e=1e-3;n=np.cross(su(a+.5,z)-su(a-.5,z),su(a,z+e)-su(a,z-e));n=nz(n);n=n if n@(p-c+1e-9)>0 else -n;return p,n,w
    n=28;an=[i*360/n for i in range(n)];hs=[.985,.94,.86,.74,.60,.44,.26,.06]
    top=c[2]+R[2];rows=[]
    for h in hs:rows.append([P.v(su(a,c[2]+R[2]*h),w) for a in an])
    for f in(.12,.36,.62,.86,.985,1.):rows.append([P.v(su(a,mid_(c[2]+R[2]*.06,zl(a),f))-(np.array((math.sin(D(a)),-math.cos(D(a)),0))*(.0014 if f==1 else 0)),w) for a in an])
    for f,k in((1.,.0065),(.7,.0060),(0.,.0060)):rows.append([P.v(su(a,mid_(c[2]+R[2]*.06,zl(a),f),k),w,.5) for a in an])
    P.grid(rows,lambda r,c_:'wh' if r<13 else 'bk',True);k=n//2;q=rows[0]
    for i in range(k-1):P.f([q[i],q[i+1],q[n-2-i],q[n-1-i]][::-1],'wh')
    P.orient(0,lambda x:(x-c) );  # outer and lining turn the same way round the rim
    for s,az in((1,0),(-1,180)):
        p,nn,_=full(az,1.437);orb(P,p-nn*.004,np.array((.0,-s*1.,.03)),.0372,.0240,.0105,w)
    ln=lambda a,z:full(a,z)
    for az in(0,180):
        line(L_(L),ln,[(az,1.508),(az,1.478)],.0012);line(L_(L),ln,[(az,1.402),(az,1.380)],.0012)
        for s in(1,-1):line(L_(L),ln,[(az+s*27,1.428),(az+s*60,1.430),(az+s*90,1.446)],.0012);line(L_(L),ln,[(az+s*20,1.412),(az+s*30,1.394)],.0012)
mid_=lambda a,b,t:a+(b-a)*t
def L_(L):
    for q in PARTS:
        if q.name=='Panel lines arms':return q
    return Part('Panel lines arms',True,ink=0,back=1)
def arm(L):
    ac=lambda x:np.array((x,sm.arm(x)[0],sm.arm(x)[1]));el=one(lowerarm_l=1.);up=one(upperarm_l=1.);TW=lambda rs,**k:[(ac(x),Y,Z,r,r,2.15) for x,r in rs]
    P=Part('28 • Vambrace')
    tube(P,TW([(.3170,.0300),(.3172,.0372),(.3190,.0386),(.3300,.0392),(.3420,.0398),(.3440,.0386),(.3442,.0300)]),'wh',up,n=20)
    BR=[(.3800,.0300),(.3802,.0405),(.3830,.0432),(.3930,.0490),(.4080,.0540),(.4260,.0565),(.4500,.0572),(.4800,.0558),(.5100,.0538),(.5330,.0520)]
    tube(P,TW(BR),'wh',el,n=24);M=Part('29 • Steel cuffs')
    band=['m1','m0','m0','m1','m1','m2','m2','m1','m1','m0','m1','m1'];mt=lambda r,c:'m2' if r in(0,5) else 'md' if r>5 else band[(c//2)%12]
    tube(M,TW([(.5290,.0500),(.5292,.0572),(.5312,.0594),(.5550,.0598),(.5752,.0594),(.5775,.0572),(.5777,.0470),(.5640,.0440),(.5630,.0260)]),mt,el,n=24)
    # the fin on the back of the forearm: a thick plate from the cuff back towards the elbow
    i0=len(M.F);rows=[];xs=[.4905,.4925,.5000,.5200,.5420,.5600,.5740,.5770];tp=[.0615,.0655,.0672,.0668,.0662,.0655,.0636,.0600];hw=[.026,.030,.0325,.034,.0345,.0345,.0335,.031]
    for x,t,h in zip(xs,tp,hw):
        o=ac(x);r=[]
        for j in range(7):q=(j/6*2-1)*h/.060;r.append(M.v(o+np.array((0,math.sin(q)*t,math.cos(q)*t)),el))
        for j in range(6,-1,-1):q=(j/6*2-1)*h/.060;r.append(M.v(o+np.array((0,math.sin(q)*(.0535),math.cos(q)*.0535)),el))
        rows.append(r)
    M.grid(rows,lambda r,c:'m2' if 5<c or r==0 or r==6 else ['m1','m0','m0','m1','m1','m2'][c],True)
    for r in(rows[0],rows[-1]):
        for i in range(6):M.f([r[i],r[i+1],r[12-i],r[13-i]],'m2')
    M.orient(i0,lambda c:c-(ac(.533)+Z*.058));cut_=len(M.F)
    bs=lambda a,x:(lambda r:(ac(x)+np.array((0,math.sin(D(a))*r,math.cos(D(a))*r)),np.array((0,math.sin(D(a)),math.cos(D(a)))),el))(float(I(x,[q[0] for q in BR[1:]],[q[1] for q in BR[1:]])))
    q=L_(L);line(q,bs,[(-100,.386),(-104,.440),(-98,.480),(-98,.528)],.0012);line(q,bs,[(-40,.497),(-62,.503),(-80,.516),(-86,.528)],.0012);line(q,bs,[(75,.386),(75,.440),(50,.470),(50,.528)],.0012);line(q,bs,[(150,.500),(130,.512),(122,.528)],.0012)
