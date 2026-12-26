# polygonal-anime-modeling / scripts/10_full_character_leon/hair.py
# Origin: Leon C-E, 22-23 Dec 2026. Hair of version D: two closed sheets that part into sharp tips, edges typed in as pixels of the drawings (Pf front, Bx/Bz back, Ps side). sheet() is the reusable part; blade() makes a flat flick.
# Paths under work/leon are from the build machine: change them.
"""Leon D hair: two wide sheets that part into sharp tips, their edges traced from the drawings.
front sheet: 9 points (flick, side lock, bang, bang, middle, and the same on his left); back sheet: 11 points of uneven width; 3 flat flicks a side, two tufts on the crown.
A sheet is given by the lines between its points: a shared run from the root to where they part, then one edge for each neighbour."""
from kit import *
G={}
D=Loft([(1.560,-.104,.104,-.130,.100),(1.60,-.112,.112,-.140,.094),(1.66,-.121,.121,-.152,.086),(1.70,-.126,.126,-.163,.081),(1.74,-.1215,.1215,-.170,.075),(1.78,-.107,.107,-.166,.060),(1.81,-.086,.086,-.150,.036),(1.830,-.062,.062,-.128,.010),(1.8425,-.036,.036,-.098,-.018),(1.8475,-.014,.014,-.074,-.042)],n=2.05)
hd=lambda p:{'head':1.}
X=lambda px:(px-952)*.0010307;Zf=lambda py:(1886-py)*.0010307          # front drawing: here +x is the picture's right = his left
Y=lambda px:(px-1055)*.00192;Zs=lambda py:(1057-py)*.00192               # side drawing
def outd(p):
    c=A(0,-.045,min(p[2],1.70));v=p-c
    if p[2]<1.62:v=A(p[0]*.8,p[1]+.02,0)
    return nz(v)
NRM=[]                                                       # (position, shading normal) for final.py
# ------------------------------------------------------------------ cap: front and sides of the skull, welded, columns from the pole
M=G['Cap']=Mesh();M.mid=True;M.hard=0
us=np.linspace(-1.95,1.95,29);low=lambda u:float(np.interp(abs(u),[0,.10,.24,.45,.9,1.35,1.6,1.95],[1.741,1.752,1.758,1.748,1.722,1.690,1.676,1.655]))
rows=[];nr=9
for j in range(nr):
    t=j/(nr-1);rows.append([(lambda p:p+outd(p)*-.005*sstep(1.842,1.815,p[2]))(D(u,1.8465-(1.8465-low(u))*(1-(1-t)**1.0)**1.7)) for u in us])
V=[p for r in rows for p in r];k=len(us);k_cap=k;F=[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(nr-1) for i in range(k-1)]
UV=[(i*.02,-j*.02) for j in range(nr) for i in range(k)];oc=lambda c:c-A(0,-.045,1.68)
M.add(V,F,['hair2' if abs(sum(V[q][0] for q in f)/4)<.075 and sum(V[q][2] for q in f)/4<1.800 and sum(V[q][1] for q in f)/4<-.10 else 'hair' for f in F],hd,UV,out=oc)
inn=[A(0,-.045,1.68)+(p-A(0,-.045,1.68))*A(.90,.90,.95) for p in V];M.add(inn,F,'hair2',hd,UV,out=lambda c:-oc(c))
eg=rows[-1];ei=inn[(nr-1)*k:];M.add(eg+ei,[(i,i+1,k+i+1,k+i) for i in range(k-1)],'hair2',hd,[(i*.02,j*.02) for j in (0,1) for i in range(k)],out=A(0,0,-1))
# ------------------------------------------------------------------ mantle
sk=[0,.25,.5,.75,1.]
LOW=[(1.66,[(0,.0865),(.046,.081),(.086,.060),(.113,.026),(.118,-.008)]),(1.60,[(0,.103),(.052,.098),(.098,.080),(.126,.054),(.131,.030)]),(1.53,[(0,.130),(.062,.127),(.115,.118),(.150,.107),(.150,.099)]),
 (1.45,[(0,.166),(.072,.164),(.138,.153),(.186,.133),(.186,.104)]),(1.377,[(0,.202),(.082,.200),(.158,.186),(.218,.157),(.216,.108)]),(1.30,[(0,.232),(.090,.230),(.172,.213),(.244,.176),(.240,.108)]),
 (1.20,[(0,.247),(.094,.243),(.180,.223),(.260,.182),(.250,.098)]),(1.10,[(0,.232),(.088,.226),(.168,.203),(.246,.164),(.230,.085)])]
zd=[1.8465,1.836,1.815,1.785,1.745,1.70]
def path(s):                                               # one column of the mantle, crown to z 1.10
    a=abs(s);sg=1 if s>=0 else -1;P=[]
    for z in zd:
        u=pi-a*lerp(1.60,1.42,(1.8465-z)/.15);p=D(u,z);P.append(A(sg*abs(p[0]),p[1]-.0,z)+(A(0,.004,.002)))
    for z,r in LOW:P.append(A(sg*np.interp(a,sk,[q[0] for q in r]),pk.PchipInterpolator(sk,[q[1] for q in r])(a),z))
    return catmull(P,120)
def hbone(n,k):return 'Acc_Hair_%d_k30d80g35_%d'%(n,k)
# chains: 5 on the mantle, 3 swinging bones each (18 cm), roots on the head at the nape
CHS=[-.82,-.42,0,.42,.82];CHZ=[1.58,1.41,1.24,1.06]
CHP=[]
for s in CHS:
    c=path(s);CHP.append([c[int(np.argmin(abs(c[:,2]-z)+(np.arange(120)<40)*9))] for z in CHZ[:3]]+[A(*(np.interp(abs(s),[0,.42,.82],[.02,.10,.215])*(1 if s>=0 else -1),np.interp(abs(s),[0,.42,.82],[.165,.15,.12]),1.05))])
def along(z):
    Z=CHZ
    if z>=Z[0]+.03:return {-1:1.}
    if z>Z[0]-.04:t=(Z[0]+.03-z)/.07;return {-1:1-t,0:t}
    for k in (0,1):
        if z>Z[k+1]+.045:return {k:1.}
        if z>Z[k+1]-.045:t=(Z[k+1]+.045-z)/.09;return {k:1-t,k+1:t}
    return {2:1.}
def whair(p):
    zq=max(p[2],1.10);r=next((q for q in LOW if q[0]<=zq),LOW[-1])
    s=np.clip(np.interp(abs(p[0]),[q[0] for q in r[1]][:4]+[r[1][3][0]+.03],[0,.25,.5,.75,1.]),0,1)*(1 if p[0]>=0 else -1)
    if s<=CHS[0]:cc=[(0,1.)]
    elif s>=CHS[-1]:cc=[(4,1.)]
    else:
        k=max(i for i in range(4) if CHS[i]<=s);f=(s-CHS[k])/(CHS[k+1]-CHS[k]);cc=[(k,1-f),(k+1,f)]
    o={}
    for k,w in along(p[2]).items():
        if k<0:o['head']=o.get('head',0)+w*.75;o['spine_05']=o.get('spine_05',0)+w*.25*(1 if p[2]<1.62 else 0);o['head']+=w*.25*(0 if p[2]<1.62 else 1);continue
        for c,f in cc:
            if w*f>1e-3:o[hbone(c+1,k)]=o.get(hbone(c+1,k),0)+w*f
    return {k:v for k,v in o.items() if v>1e-3}

# ------------------------------------------------------------------ pictures -> places
def Pf(u,v,y=None):                                          # front drawing crop rf.png
    x=(u/2-392)*.0010307;z=(1846-v/2)*.0010307
    if y is None:p=D(D.ux(x,z),z);y=p[1]-.004
    return A(x,y,z)
Bx=lambda u:-(u-972)*.000499;Bz=lambda v:1.914-v*.000499      # back drawing
def Ps(u,v,sg,o=.004):                                        # side drawing: x comes from the dome
    y,z=(u-500)*.00048,1.914-v*.00048;p=D(D.uy(y,z),z);return A(sg*(abs(p[0])+o),y,z)
# ring tables of the back: x and y by |s| and height
SS=np.linspace(0,1,33);PT=np.array([path(q) for q in SS])     # 33 x 120 x 3
WZ=PT[0,:,2]
def onw(s,w):
    a=min(1,abs(s))*32;i=min(31,int(a));f=a-i;k=min(118,max(0,int(w)));g=w-k
    p=(PT[i,k]*(1-f)+PT[i+1,k]*f)*(1-g)+(PT[i,k+1]*(1-f)+PT[i+1,k+1]*f)*g;return p*A(1 if s>=0 else -1,1,1)
w_of=lambda z:float(np.interp(-z,-WZ,np.arange(120)))
def s_of(x,z):
    w=w_of(max(z,1.10));xs=np.array([onw(q,w)[0] for q in SS]);m=int(np.argmax(xs));return math.copysign(float(np.interp(abs(x),xs[:m+1],SS[:m+1])),x)
onm=lambda s,z,o=0.:(lambda p:p+outd(p)*o)(onw(s,w_of(z)))
def spl(P,n):
    C=catmull(np.array(P,float),max(40,n*8));L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];t=np.linspace(0,L[-1],n+1);return np.stack([np.interp(t,L,C[:,i]) for i in range(3)],1)
ln_=lambda C:float(np.linalg.norm(np.diff(np.array(C),axis=0),axis=1).sum())
def sheet(M,B,R,ncs,mat='hair',weight=hd,lift=None,push=None,th=.008,hk=.11,h0=.0022,skew=None,root=True,isl=0.,arc=None,flat=.35,face=None):
    """B: lines between the points. outer ones: dict(c=[3D ... tip]); inner ones: dict(sh=[root ... parting], r=[... tip of the point before], l=[... tip of the point after])"""
    N=len(B)-1;E={};js=[0]*(N+1)
    for b,q in sorted(enumerate(B),key=lambda t:t[0] in (0,N)):
        if 'cont' in q:                                      # open edge of a lifted sheet: its rows keep level with the line beside it
            j=js[1 if b==0 else N-1];S=np.array([lift(q['s'],w) for w in np.linspace(0,q['w'],j+1)]);C=catmull(np.array([S[-2],S[-1]]+q['cont'],float),240);i=int(np.argmin(np.linalg.norm(C-S[-1],axis=1)));C=C[i:];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];t=np.linspace(0,L[-1],R-j+1)
            E[b,'l']=E[b,'r']=np.vstack([S,np.stack([np.interp(t,L,C[:,i]) for i in range(3)],1)[1:]]);js[b]=-1;continue
        if 'c' in q:
            c=spl(q['c'],R);E[b,'l']=E[b,'r']=c;js[b]=-1;continue
        Ls=q.get('sl') or ln_(q['sh']);Lc=(ln_([q['sh'][-1]]+q['r'])+ln_([q['sh'][-1]]+q['l']))/2;j=int(np.clip(round(R*Ls/(Ls+Lc)),2,R-3));js[b]=j
        S=spl(q['sh'],j) if lift is None else np.array([lift(q['s'],w) for w in np.linspace(0,q['w'],j+1)])
        d=S[-1]-S[-2]
        for k in 'rl':
            C=catmull(np.array([S[-1]-d*2,S[-1]]+q[k],float),240);i=int(np.argmin(np.linalg.norm(C-S[-1],axis=1)));C=C[i:];C[0]=S[-1]
            L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];n=R-j;a=np.linalg.norm(d);t=np.linspace(0,1,n+1);g=min(1.6,max(.75,L[-1]/(a*n+1e-9)));t=t*(1/g)+t*t*(1-1/g) if g>1 else t      # first steps as long as the last shared ones
            E[b,k]=np.vstack([S,np.stack([np.interp(t*L[-1],L,C[:,i]) for i in range(3)],1)[1:]])
    V=[];F=[];FM=[];UV=[];NV=[];cols=0;KEEP=[]
    for k in range(N):
        nc=ncs[k];el,er=E[k,'l'],E[k+1,'r'];fl=np.arange(nc+1)/nc;sl=js[k];sr=js[k+1];G=np.zeros((R+1,nc+1,3))
        both=min(sl if sl>=0 else 10**6,sr if sr>=0 else 10**6)
        for j in range(R+1):
            for i,f in enumerate(fl):G[j,i]=el[j]*(1-f)+er[j]*f
        if lift is not None:                                 # wrapped round the back while the edges are shared
            jb=both if both<10**6 else 0;sa,sb=[B[q].get('s') for q in (k,k+1)]
            jb=min(jb,R);cor=None
            for j in range(jb+1):
                for i,f in enumerate(fl):
                    wa=w_of(el[j][2]);wb=w_of(er[j][2]);G[j,i]=onw(sa*(1-f)+sb*f,wa*(1-f)+wb*f)
            cor=G[jb]-np.array([el[jb]*(1-f)+er[jb]*f for f in fl])
            for j in range(jb+1,R+1):G[j]+=cor*(1-(j-jb)/(R-jb))**1.2
        if push is not None:
            for j in range(R+1):
                for i in range(nc+1):G[j,i]=push(G[j,i],j/R)
        # base normals
        gj=np.gradient(G,axis=0);gi=np.gradient(G,axis=1);N0=np.cross(gj,gi);N0[-1]=N0[-2];l=np.linalg.norm(N0,axis=2,keepdims=True);N0=N0/np.maximum(l,1e-12)
        if np.sum(N0[R//2]*(np.array(face,float) if face is not None else np.array([outd(p) for p in G[R//2]])))<0:N0=-N0
        qa=[(G[j,i+1]-G[j,i],G[j+1,i]-G[j,i],N0[j,i]) for j in range(1,R-1) for i in range(nc)];wind=sum(np.sign(np.cross(a_,b_)@n_) for a_,b_,n_ in qa)>0
        wd=np.linalg.norm(er-el,axis=1);T=np.array([nz(v) for v in np.gradient((el+er)/2,axis=0)])
        pk_=.5 if skew is None else skew[k];prof=np.array([math.sin(pi*(f**(math.log(.5)/math.log(pk_)) if 0<f<1 else f))**.9 if 0<f<1 else 0. for f in fl])
        top=G.copy();low_=G.copy();NT=np.zeros_like(G);NL=np.zeros_like(G)
        free=lambda j,s_:(s_<0) or j>=s_                      # is this edge an open one at row j
        for j in range(R+1):
            a=sstep(max(1,both if both<10**6 else R*.3)-R*.28,(both if both<10**6 else R*.3)+R*.15,j)
            h=lerp(h0*sstep(0,R*.3,j),hk*wd[j],a);tk=th*sstep(0,3,j)*(min(1,wd[j]/.016) if j>=max(sl,sr) else 1)
            for i,f in enumerate(fl):
                n=N0[j,i];top[j,i]=G[j,i]+n*h*prof[i]
                ol=0 if free(j,sl) else sstep(0,3,sl-j);or_=0 if free(j,sr) else sstep(0,3,sr-j)
                e=min(1,lerp(ol,1,min(1,f*2.2)) ,lerp(or_,1,min(1,(1-f)*2.2)));e=e if 0<i<nc else (ol if i==0 else or_)
                low_[j,i]=G[j,i]-n*tk*e
            if j==R:top[j]=G[j];low_[j]=G[j]
        gj=np.gradient(top,axis=0);gi=np.gradient(top,axis=1);N1=np.cross(gj,gi);N1[-1]=N1[-2];N1=N1/np.maximum(np.linalg.norm(N1,axis=2,keepdims=True),1e-12)
        N1=np.where(np.sum(N1*N0,2,keepdims=True)<0,-N1,N1)
        for j in range(R+1):
            sd=nz(er[j]-el[j]) if wd[j]>1e-4 else nz(er[j-1]-el[j-1])
            for i in range(nc+1):
                n=nz(N0[j,i]*(1-flat)+N1[j,i]*flat);m=-N0[j,i]
                if i==0 and free(j,sl):n=m=nz(n*.86-sd*.5)
                if i==nc and free(j,sr):n=m=nz(n*.86+sd*.5)
                if j==R:n=m=nz(N0[j-1,nc//2]*.6+T[-1]*.8)
                NT[j,i]=n;NL[j,i]=m
        KEEP.append([top,low_,NT,NL,N0,wd,wind,nc,fl])
    for k in range(N-1):                                     # the lining is one piece too: neighbours share their line until they part
        for j in range(js[k+1]+1):
            p=(KEEP[k][1][j,-1]+KEEP[k+1][1][j,0])/2;KEEP[k][1][j,-1]=KEEP[k+1][1][j,0]=p;n=nz(KEEP[k][3][j,-1]+KEEP[k+1][3][j,0]);KEEP[k][3][j,-1]=KEEP[k+1][3][j,0]=n
    for top,low_,NT,NL,N0,wd,wind,nc,fl in KEEP:
        base=len(V);W_=nc+1
        for X,Nn,o_ in ((top,NT,0),(low_,NL,-1.)):
            for j in range(R+1):
                for i in range(nc+1):V.append(np.round(X[j,i],6)+2.3e-6);NV.append(Nn[j,i]);UV.append((cols+fl[i]*max(.02,wd.max()),-j*.03+o_))
        cols+=wd.max()+.01
        o2=base+(R+1)*W_
        for j in range(R):
            for i in range(nc):
                q=(base+j*W_+i,base+j*W_+i+1,base+(j+1)*W_+i+1,base+(j+1)*W_+i);ok=wind
                F.append(q if ok else q[::-1]);FM.append(mat);q=tuple(z_-base+o2 for z_ in q);F.append(q[::-1] if ok else q);FM.append('hair2')
    for p,n in zip(V,NV):NRM.append((np.array(p),n))
    M.add(V,F,FM,weight,UV)
def blade(M,a,b,R=12,nc=4,weight=hd,th=.004,hk=.12,sk=.5,mat='hair',face=None):sheet(M,[dict(c=a),dict(c=b)],R,[nc],mat,weight,th=th,hk=hk,h0=.0,skew=[sk],flat=.5,face=face)
# ------------------------------------------------------------------ back sheet
M=G['Mantle']=Mesh();M.mid=True;M.hard=0
YT={'S':.055,2:.206,3:.150,4:.122,5:.150,6:.150,7:.134,8:.120,9:.156,10:.204}
def back(k,zs,L):                                            # picture points of one edge, depth eases from the bell to the tip
    zt=Bz(L[-1][1]);o=[]
    for u,v in L:
        x,z=Bx(u),Bz(v);t=min(1,max(0,(zs-z)/(zs-zt)));y0=onw(s_of(x,z),w_of(max(z,1.16)))[1];o.append(A(x,lerp(y0,YT[k],t**1.5),z))
    return o
def bd(k0,k1,sp,r,l):
    x,z=Bx(sp[0]),Bz(sp[1]);s=s_of(x,z);return dict(s=s,w=w_of(z),sh=[onm(s,1.84),onm(s,1.6),onm(s,z)],sl=ln_([onw(s,w) for w in np.linspace(0,w_of(z),40)]),r=back(k0,z,r),l=back(k1,z,l))
def side(sg):
    ta=A(sg*.206,.044,1.098);tb=A(sg*.176,.108,1.046);z=1.335;za=1.31;s=sg*.78;sa=sg*.90
    out=[A(sg*.246,.078,1.19),A(sg*.232,.060,1.145),ta]
    ra=[onm(sg*.905,1.25)+A(0,-.004,0),A(sg*.250,.112,1.19),A(sg*.236,.080,1.14),ta];lb=[onm(sg*.90,1.25)+A(0,.004,0),A(sg*.244,.128,1.185),A(sg*.216,.118,1.11),tb]
    ins=[onm(sg*.80,1.27),A(sg*.242,.158,1.20),A(sg*.216,.142,1.12),tb]
    ring=lambda q,zz,**k:dict(s=q,w=w_of(zz),sh=[onm(q,zz)]*2,sl=ln_([onw(q,w) for w in np.linspace(0,w_of(zz),40)]),**k)
    return dict(cont=out,s=sg*1.,w=w_of(za-.01)),ring,sa,za,ra,lb,s,z,ins
T2=(500,1670);T3=(680,1815);T4=(775,1755);T5=(858,1775);T6=(912,1885);T7=(1075,1810);T8=(1212,1760);T9=(1252,1815);T10=(1445,1670)
oL,rL,aL,yL,raL,lbL,sL,zL,iL=side(1);oR,rR,aR,yR,raR,lbR,sR,zR,iR=side(-1)
B=[oL,rL(aL,yL,r=raL,l=lbL),rL(sL,zL,r=iL,l=back(2,zL,[(447,1290),(438,1430),(455,1560),T2])),
 bd(2,3,(543,1275),[(500,1380),(478,1500),(482,1600),T2],[(526,1380),(526,1500),(570,1650),(625,1750),T3]),
 bd(3,4,(622,1290),[(607,1450),(610,1560),(640,1700),T3],[(620,1450),(650,1600),(710,1700),T4]),
 bd(4,5,(697,1310),[(688,1450),(705,1580),(740,1690),T4],[(695,1430),(718,1560),(780,1690),T5]),
 bd(5,6,(798,1310),[(795,1450),(800,1580),(825,1690),T5],[(805,1450),(850,1590),(925,1730),(938,1810),T6]),
 bd(6,7,(1155,1290),[(1145,1450),(1100,1600),(1000,1780),T6],[(1150,1450),(1145,1560),(1115,1700),T7]),
 bd(7,8,(1277,1310),[(1270,1450),(1235,1600),(1165,1725),T7],[(1275,1450),(1280,1560),(1250,1680),T8]),
 bd(8,9,(1322,1330),[(1325,1450),(1310,1600),(1265,1700),T8],[(1328,1450),(1330,1580),(1300,1720),T9]),
 bd(9,10,(1413,1290),[(1420,1420),(1415,1540),(1350,1700),T9],[(1450,1400),(1468,1520),(1465,1620),T10]),
 rR(sR,zR,r=back(10,zR,[(1497,1290),(1506,1430),(1492,1560),T10]),l=iR),rR(aR,yR,r=lbR,l=raR),oR]
sheet(M,B,26,[2,2,4,4,4,4,8,4,4,4,4,2,2],'hair',whair,lift=onw,th=.010,hk=.10,h0=.0015,flat=.35)
# ------------------------------------------------------------------ flat flicks on the back sheet
M=G['Locks']=Mesh();M.mid=True;M.hard=0
bp=lambda u,v,y,sg:A(sg*Bx(u),y,Bz(v))
for sg in (1,-1):
    t=A(sg*.166,.118,1.660)
    blade(M,[onm(sg*.84,1.80,-.0035),onm(sg*.84,1.75,-.001),A(sg*.1315,.050,1.712),A(sg*.146,.086,1.687),t],[onm(sg*.72,1.80,-.003),onm(sg*.64,1.75,-.001),onm(sg*.60,1.695,.008),A(sg*.127,.094,1.670),t],11)
    t=bp(410,970,.256,sg)
    blade(M,[onm(sg*.78,1.62,-.0035),onm(sg*.80,1.565,.000),bp(628,790,.118,sg),bp(560,868,.150,sg),bp(480,930,.200,sg),t],[onm(sg*.67,1.62,-.003),onm(sg*.60,1.565,.000),bp(668,805,.162,sg),bp(605,884,.196,sg),bp(500,946,.236,sg),t],14,weight=whair)
    t=bp(282,1335,.215,sg)
    blade(M,[onm(sg*.84,1.47,-.0035),onm(sg*.85,1.42,.000),bp(545,1080,.152,sg),bp(470,1195,.168,sg),bp(385,1280,.190,sg),t],[onm(sg*.73,1.46,-.003),onm(sg*.67,1.40,.000),bp(565,1130,.190,sg),bp(498,1215,.190,sg),bp(400,1303,.200,sg),t],14,weight=whair)
# ------------------------------------------------------------------ front sheet
M=G['Fringe']=Mesh();M.mid=True;M.hard=0
def out(p,t):                                                # keep the part on the skull outside the dome
    k=sstep(1.738,1.772,p[2])*sstep(.0,.14,t)
    if k<=0:return p
    c=A(0,-.045,min(p[2],1.70));v=p-c;lo,hi=.2,2.5
    def ins(q):
        if q[2]>=1.8475:return False
        x0,w,y0,d,n=D.par(q[2]);return (abs(q[0]-x0)/w)**n+(abs(q[1]-y0)/d)**n<1
    for _ in range(26):
        m=(lo+hi)/2;lo,hi=(m,hi) if ins(c+v*m) else (lo,m)
    r=c+v*hi;r=r+nz(v)*.004
    return p if np.linalg.norm(p-c)>np.linalg.norm(r-c) else p*(1-k)+r*k
Rt=[(-.040,-.080,1.833),(-.036,-.092,1.832),(-.029,-.104,1.829),(-.019,-.113,1.827),(-.007,-.118,1.826)];mx=lambda p:A(-p[0],p[1],p[2])
def flick(sg):
    t=A(sg*.139,.034,1.684);o=lambda u,v,d:Ps(u,v,sg,d)
    r=A(*Rt[0]) if sg<0 else mx(Rt[0]);r1=A(*Rt[1]) if sg<0 else mx(Rt[1])
    top=[r,o(330,215,.004),o(370,258,.005),o(405,305,.007),o(438,360,.010),o(478,412,.015),o(520,455,.022),t]
    sh=[r1,o(300,235,.004),o(340,290,.005),o(375,345,.006),o(402,382,.006)];low=[o(436,428,.010),o(476,462,.015),o(522,481,.022),t]
    C=[A(sg*.1180,-.044,1.700),A(sg*.1105,-.048,1.660),A(sg*.098,-.058,1.615),A(sg*.080,-.084,1.577),A(sg*.060,-.113,1.546)]
    return top,sh,low,C
tR,sR_,lR,cR=flick(-1);tL,sL_,lL,cL=flick(1);tipC=cR[-1];tipCl=cL[-1]
tB=Pf(678,555,-.144);tA=Pf(745,415,-.194);tV=Pf(780,285,-.176);tA2=Pf(805,410,-.194);tB2=Pf(930,435,-.134)
B=[dict(c=tR),dict(sh=sR_,r=lR,l=cR),
 dict(sh=[A(*Rt[2]),Pf(645,190),Pf(604,260),Pf(584,350,-.120),Pf(586,430,-.108),Pf(603,490,-.106)],r=[Pf(640,590,-.110),Pf(660,645,-.115),tipC],l=[Pf(616,508,-.121),Pf(646,536,-.135),tB]),
 dict(sh=[A(*Rt[3]),Pf(698,178,-.158),Pf(680,235,-.174),Pf(668,290,-.181)],r=[Pf(655,345,-.173),Pf(641,405,-.163),Pf(648,480,-.154),tB],l=[Pf(680,340,-.189),Pf(708,388,-.194),tA]),
 dict(sh=[A(*Rt[4]),Pf(748,180,-.163),Pf(735,238,-.180)],r=[Pf(722,300,-.194),Pf(727,355,-.198),Pf(738,390,-.197),tA],l=[Pf(755,262,-.178),tV]),
 dict(sh=[mx(Rt[4]),Pf(816,180,-.163),Pf(828,235,-.180)],r=[Pf(805,262,-.178),tV],l=[Pf(838,300,-.194),Pf(832,355,-.198),Pf(820,388,-.197),tA2]),
 dict(sh=[mx(Rt[3]),Pf(862,178,-.158),Pf(882,235,-.174),Pf(893,298,-.181)],r=[Pf(880,340,-.189),Pf(850,385,-.194),tA2],l=[Pf(908,350,-.166),Pf(913,395,-.150),tB2]),
 dict(sh=[mx(Rt[2]),Pf(915,190),Pf(945,255),Pf(953,320,-.136),Pf(946,390,-.124)],r=[Pf(943,412,-.128),tB2],l=[Pf(938,450,-.113),Pf(925,540,-.107),Pf(906,640,-.110),tipCl]),
 dict(sh=sL_,r=cL,l=lL),dict(c=tL)]
sheet(M,B,20,[4,4,4,4,2,4,4,4,4],'hair',hd,push=out,th=.007,hk=.13,h0=.002,flat=.4)
# ------------------------------------------------------------------ crown: a small round lid over the place where all sheets start
def topz(x,y):
    lo,hi=1.70,1.8475
    def ins(z):
        x0,w,y0,d,n=D.par(z);return (abs(x-x0)/w)**n+(abs(y-y0)/d)**n<1
    if ins(hi-1e-5):x0,w,y0,d,n=D.par(hi);return hi+.0018*(1-(((x-x0)/w)**2+((y-y0)/d)**2))
    for _ in range(30):
        m=(lo+hi)/2;lo,hi=(m,hi) if ins(m) else (lo,m)
    return lo
n_=8;V=[]
for j in range(n_+1):
    for i in range(n_+1):
        a,b=2*i/n_-1,2*j/n_-1;u,v=a*math.sqrt(1-b*b/2),b*math.sqrt(1-a*a/2);x,y=u*.052,-.056+v*.056;V.append(A(x,y,topz(x,y)+.0045*(1-(u*u+v*v)**1.5)-.0035*(u*u+v*v)))
M.add(V,[(j*(n_+1)+i,j*(n_+1)+i+1,(j+1)*(n_+1)+i+1,(j+1)*(n_+1)+i) for j in range(n_) for i in range(n_)],'hair',hd,[(p[0],p[1]) for p in V],out=A(0,0,1))
for p in V:NRM.append((p,nz(A(p[0]*6,(p[1]+.056)*6,1))))
# ------------------------------------------------------------------ two tufts on the crown
t=A(-.0145,-.096,1.879)
blade(M,[A(-.058,-.100,1.806),Pf(660,178,-.128),Pf(647,150,-.146),Pf(640,118,-.160),Pf(662,82,-.146),Pf(703,57,-.121),t],[A(-.030,-.100,1.812),Pf(712,170,-.126),Pf(696,140,-.136),Pf(692,112,-.139),Pf(704,86,-.132),Pf(726,63,-.115),t],14,sk=.5,hk=.16,th=.007,face=(-.3,-1,.2))
t=A(.0855,.017,1.860)
blade(M,[A(-.010,-.090,1.835),A(.012,-.062,1.8475),A(.036,-.034,1.848),A(.060,-.010,1.8485),t],[A(.040,-.104,1.822),A(.052,-.072,1.834),A(.066,-.040,1.836),A(.077,-.010,1.842),t],12,sk=.45,hk=.10,face=(.1,-.4,1))

# ------------------------------------------------------------------ calm shading: the broad form of the neighbourhood instead of every ridge
from scipy.spatial import cKDTree
def calm(r=.034,a=.8):
    P_=np.array([p for p,_ in NRM]);N_=np.array([n for _,n in NRM]);T=cKDTree(P_);O=N_.copy()
    for i,(p,n) in enumerate(zip(P_,N_)):
        k=np.array(T.query_ball_point(p,r));d=N_[k]@n;k=k[d>.35];q=np.linalg.norm(P_[k]-p,axis=1);w=np.exp(-(q/(r*.5))**2);m=nz((N_[k]*w[:,None]).sum(0));O[i]=nz(m*a+n*(1-a))
    for i in range(len(NRM)):NRM[i]=(P_[i],O[i])
calm()
def domen(p):
    x0,w,y0,d,n=D.par(min(1.842,max(1.60,p[2])));e=2e-3;x1,w1,y1,d1,_=D.par(min(1.8465,max(1.60,p[2]+e)));gx=(p[0]-x0)/w**2;gy=(p[1]-y0)/d**2;f0=((p[0]-x0)/w)**2+((p[1]-y0)/d)**2;f1=((p[0]-x1)/w1)**2+((p[1]-y1)/d1)**2
    return nz(A(2*gx,2*gy,(f1-f0)/e))
for i,(p,n) in enumerate(NRM):                               # on the skull all sheets share the round head's shading
    k=sstep(1.66,1.74,p[2])
    if k>0 and p[2]<1.840 and n@domen(p)>.25:
        q=np.linalg.norm(p-A(0,-.045,min(p[2],1.70)));NRM[i]=(p,nz(n*(1-.8*k)+domen(p)*.8*k))
calm(.05,.75)
for i,p in enumerate(G['Cap'].v[:len(rows)*k_cap]):NRM.append((p,domen(p)))
for p in G['Cap'].v[len(rows)*k_cap:]:NRM.append((p,-domen(p)))
