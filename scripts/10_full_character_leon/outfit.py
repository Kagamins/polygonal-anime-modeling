# polygonal-anime-modeling / scripts/10_full_character_leon/outfit.py
# Origin: Leon C-E, 22-23 Dec 2026. Coat, lapels, collar, skirt with eight chains, pauldrons.
# Paths under work/leon are from the build machine: change them.
"""torso armour, belt, coat, collar, lapels, pauldrons"""
from kit import *
import body
from body import T,C,wt,W,X_,z_,fx
G={}
def new(n,mid=False,hard=0): G[n]=Mesh();G[n].mid=mid;G[n].hard=hard;return G[n]
tp=lambda a,b:fx(X_(a),z_(b))                              # pixel on the front drawing -> torso surface
wc=lambda p:{'spine_05':1.}
# ================================================================== chest armour (left half)
M=new('Cuirass')
q=lambda *L:[tp(a,b) for a,b in L]
# pecs: top edge under the collar bone, cyan line runs in the gap between the two halves
plate(M,T,q((932,470),(900,452),(860,446),(824,448)),q((824,448),(808,500),(806,560)),q((944,580),(900,592),(850,590),(806,560)),q((932,470),(944,500),(944,580)),7,6,'steel',wt,h=.010,bev=.004,dome=.004)
plate(M,T,q((944,592),(904,604),(884,602)),q((884,602),(888,628)),q((944,606),(910,608),(888,628)),q((944,592),(944,606)),3,1,'steel3',wt,h=.010,bev=.003)
for z0,z1,o in ((616,672,884),(677,732,886),(737,790,892)):       # abdominal plates
    plate(M,T,q((943,z0),(906,z0),(o+6,z0+10)),q((o+6,z0+10),(o,(z0+z1)/2),(o+6,z1-9)),q((943,z1),(906,z1),(o+6,z1-9)),q((943,z0),(943,z1)),3,3,'steel',wt,h=.013,bev=.005,dome=.004)
for z0,z1 in ((616,676),(682,744),(750,800)):                      # flank plates, mostly under the coat
    plate(M,T,q((876,z0+4),(850,z0-6),(826,z0-12)),q((826,z0-12),(832,z1-12)),q((880,z1),(852,z1-4),(832,z1-12)),q((876,z0+4),(880,z1)),3,3,'dark',wt,h=.007,bev=.004)
sline(M,T,q((884,452),(914,462),(938,490),(938,562),(892,582),(850,580)),.0085,.0185,'glow',wt,step=.012)
# (back plates left out: the coat never opens there)
bq=lambda *L:[(T.ux(x,z,True),z) for x,z in L]
M=new('Sternum',True)                                      # what lies on the middle
P,N=on(T,[(0,z_(610)),(0,z_(800))],.02);strip(M,P,N,.0085,.0125,'glow',wt)
S0=Fn(lambda u,v:T(T.ux(u,v),v))
gem=[(-34,436),(-22,419),(22,419),(34,436),(20,462),(-20,462)];g3=[S0(a*.0010307,z_(b))+A(0,-.004,0) for a,b in gem]
slab(M,g3,.020,'steel2',wc,bev=.007,rows=1)
P,N=[],[]
for x in np.linspace(-.070,.070,9):
    z=1.507+.0*x-.012*(1-(x/.07)**2);p=T(T.ux(x,min(z,1.52)),z);P.append(p+A(0,-.002,0));N.append(nz(A(x*4,-1,.45)))
strip(M,P,N,.016,.008,'steel3',wc)
# groin plate and belt
M=new('Belt',True)
gp=[(897,824),(952,824),(1007,824),(1000,856),(985,889),(952,889),(919,889),(904,856)];slab(M,[S0(X_(a),z_(b)) for a,b in gp],.011,'steel',W0:=(lambda p:{'pelvis':1.}),bev=.005,rows=1)
BL=Loft([(1.09,-.166,.166,-.190,.066),(1.136,-.164,.164,-.189,.062),(1.18,-.162,.162,-.189,.060)],n=2.5)
nB=44;pr=[(1.101,-.012),(1.101,.004),(1.105,.008),(1.110,.0085),(1.112,.0065),(1.162,.0065),(1.164,.0085),(1.169,.008),(1.173,.004),(1.173,-.012)]
loft(M,[[BL(2*pi*i/nB,z)+normal(BL,2*pi*i/nB,z)*o for i in range(nB)] for z,o in pr],lambda j,i:'steel3' if j in(2,3,5,6) else 'steel',lambda p:{'pelvis':.6,'spine_01':.4},out=lambda c:c-A(0,-.06,c[2]))
wb=lambda p:{'pelvis':.6,'spine_01':.4}
bk=[(902,790),(916,761),(952,761),(988,761),(1002,790),(985,825),(952,825),(919,825)];bs=[BL(BL.ux(X_(a),1.136),z_(b))*A(1,0,1)+A(0,-.196,0) for a,b in bk]
G['Belt'].hard=.0
M2=new('Buckle',True,.0022);n=8;inn=[A(p[0]*.80,p[1]-.016,1.137+(p[2]-1.137)*.76) for p in bs];low=[p+A(0,.022,0) for p in bs];mid_=[p+A(0,-.008,0) for p in bs]
V=low+mid_+inn;F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)];b=2*n;F+=[(b+0,b+1,b+2,b+7),(b+7,b+2,b+6,b+6)[:3]+(b+6,),(b+2,b+3,b+4,b+5)] if 0 else [(b+0,b+1,b+2,b+7),(b+2,b+6,b+7,b+7)[:3],(b+2,b+3,b+4,b+5),(b+2,b+5,b+6)]
M2.add(V,F,'gold',wb,[(p[0],p[2]) for p in V],out=lambda c:c-A(0,-.17,1.137))
def beltbox(x,w,z0,z1,h,mat,back=False,bv=.0015):
    u=BL.ux(x,1.137,back);cx=BL(u,1.137);nn=normal(BL,u,1.137);t=nz(np.cross((0,0,1),nn));P=[cx+t*a+A(0,0,b-1.137)+nn*.004 for a,b in ((-w/2,z0),(w/2,z0),(w/2,z1),(-w/2,z1))];slab(M,P,h,mat,wb,n=nn,bev=.0025,rows=1)
for s in (-1,1):
    beltbox(s*.125,.017,1.097,1.177,.013,'steel2');beltbox(s*.076,.011,1.121,1.151,.0085,'glow');beltbox(s*.158,.019,1.099,1.175,.011,'steel2')
    beltbox(s*.12,.019,1.099,1.175,.011,'steel2',True)
beltbox(0,.06,1.103,1.171,.012,'steel3',True)
# ================================================================== coat, upper half: body of the coat from the front edge round to the back seam (left half)
CT=new('Coat')
XE=lambda z:float(np.interp(z,[1.085,1.16,1.24,1.34,1.44,1.515],[.0655,.0655,.0635,.0635,.066,.070]))
zc=[1.515,1.497,1.47,1.44,1.405,1.37,1.335,1.295,1.255,1.215,1.18,1.145,1.12]
nC=17
def cu(i,z):
    a=C.ux(XE(z),z);t=i/(nC-1);return a+(pi-a)*t
def hole(p): return ((p[1]+.014)/.054)**2+((p[2]-1.437)/.052)**2<1 and p[0]>.10
def wcoat(p):
    w=wt(p);t=.35*sstep(.13,.18,abs(p[0]))*sstep(1.40,1.48,p[2]);s='_l' if p[0]>0 else '_r'
    o={k:v*(1-t) for k,v in w.items()};o['clavicle'+s]=o.get('clavicle'+s,0)+t;return o
g=[[C(cu(i,z),z) for i in range(nC)] for z in zc]
V=[p for r in g for p in r];F=[]
for r in g:
    if abs(r[-1][0])<1e-6:r[-1][0]=0
for j in range(len(zc)-1):
    for i in range(nC-1):
        f=(j*nC+i,j*nC+i+1,(j+1)*nC+i+1,(j+1)*nC+i)
        if not hole(sum(V[k] for k in f)/4):F.append(f)
UV=[(i*.024,z) for z in zc for i in range(nC)]
CT.add(V,F,'coat',wcoat,UV,out=lambda c:c-A(0,-.06,c[2]))
# lining, 5 mm inside, joined along the front edge by the trim
CT.add([p+(A(0,-.06,p[2])-p)*.055 for p in V],F,'coat2',wcoat,UV,out=lambda c:A(0,-.06,c[2])-c)
fe=[(C.ux(XE(z)+.004,z),z) for z in np.linspace(1.515,1.10,22)]
sline(CT,C,fe,.0125,.0065,'gold',wcoat,step=.025,base=.008)
# circuit lines on the coat's flank
cq=lambda *L:[(C.ux(X_(a),z_(b)),z_(b)) for a,b in L]
sline(CT,C,cq((783,545),(806,585),(846,602),(850,655),(878,690)),.0085,.0045,'glow',wcoat,step=.02)
sline(CT,C,[(2.35,1.248),(1.85,1.248)]+cq((818,674),(850,716),(853,748)),.0085,.0045,'glow',wcoat,step=.02)
sline(CT,C,[(C.ux(X_(783),z_(545)),z_(545)),(1.75,1.372),(1.95,1.30),(2.2,1.285),(2.55,1.285)],.0085,.0045,'glow',wcoat,step=.025) if 0 else None
sline(CT,C,[(1.30,z_(680)),(1.75,z_(672)),(2.25,z_(672)),(2.45,z_(660)),(pi,z_(660))],.0085,.0045,'glow',wcoat,step=.025) if 0 else None
# lapel: folded back flap, navy with a gold rim
Lp=[(884,430),(799,436),(815,492),(842,565),(872,640),(890,690)]
top=cq((886,430),(842,433),(799,437));outer=cq((799,437),(818,497),(845,567),(873,636),(887,684));inner=cq((886,430),(889,560),(889,684));bot=cq((889,684),(887,684))
CL=Fn(lambda u,v:C(u,v))
def lap(off,mat,ins=0):
    pass
LPM=new('Lapel')
zl=[z_(b) for b in (430,452,480,515,550,585,620,655,684)]
def lapx(z):return float(np.interp(z,[z_(684),z_(636),z_(567),z_(497),z_(437),z_(425)],[X_(884),X_(873),X_(845),X_(818),X_(799),X_(797)]))
def lapy(x,z):
    z=min(z,1.478);w=C.t(z)[1]*.80;xc=min(x,w);return float(C(C.ux(xc,z),z)[1]+max(0,x-w)*.75)
rows=[]
for z in zl:
    a,b=X_(889),lapx(z);r=[]
    for i in range(6):
        x=a+(b-a)*i/5;r.append(A(x,lapy(x,z)-.010-.005*math.sin(pi*i/5)-.004*(i/5),z))
    rows.append(r)
V=[p for r in rows for p in r];F=[(j*6+i,j*6+i+1,(j+1)*6+i+1,(j+1)*6+i) for j in range(len(zl)-1) for i in range(5)]
UV=[(i*.016,z) for z in zl for i in range(6)]
LPM.add(V,F,'coat',wcoat,UV,out=A(0,-1,0));LPM.add([p+A(0,.006,0) for p in V],F,'coat2',wcoat,UV,out=A(0,1,0))
rim=[rows[0][0]]+rows[0][1:]+[r[-1] for r in rows[1:]]
rn=[nz(A(p[0]*2.2,-1,.05)) for p in rim];strip(LPM,rim,rn,.0125,.0055,'gold',wcoat,base=.008,side=.32)
def button(M,x,z,off):
    n=nz(A(.25,-1,.12));turned(M,A(x,lapy(x,z)-.015,z),n,[(0,.0092),(.004,.0092),(.0065,.0070),(.0075,.0045)],['gold2','gold','gold'],wcoat,n=12)
button(LPM,X_(838),z_(461),.016)
# collar: stands up and leans out; open in front
CO=new('Collar')
def col(t,k):                                              # t 0 front edge .. 1 back middle; k 0 base .. 1 top
    a=lerp(.62,pi,t);h=lerp(1.492,1.598+.016*sstep(.1,.8,t),k);rx=lerp(.104,.132,k**1.2);yf,yb=lerp(-.128,-.150,k),lerp(.046,.062,k)
    cy,ry=(yf+yb)/2,(yb-yf)/2;x=rx*math.sin(a)**.86 if math.sin(a)>0 else 0;return A(x,cy-ry*math.cos(a),h)
nT=13;kk=[0,.2,.45,.72,1.]
gr=[[col(i/(nT-1),k) for i in range(nT)] for k in kk]
for r in gr:r[-1][0]=0
V=[p for r in gr for p in r];F=[(j*nT+i,j*nT+i+1,(j+1)*nT+i+1,(j+1)*nT+i) for j in range(len(kk)-1) for i in range(nT-1)]
wco=lambda p:{'spine_05':.85,'neck_01':.15};UV=[(i*.022,k*.1) for k in kk for i in range(nT)]
CO.add(V,F,'coat',wco,UV,out=lambda c:c-A(0,-.045,c[2]))
CO.add([p+(A(0,-.045,p[2])-p)*.07 for p in V],F,'coat2',wco,UV,out=lambda c:A(0,-.045,c[2])-c)
rim=[r[0] for r in gr]+gr[-1][1:];rn=[nz(A(p[0],(p[1]+.045)*1.2,.0)) for p in rim]
rim=dens(rim[:5],.02)+rim[5:];rn=[nz(A(p[0],(p[1]+.045)*1.2,.0)) for p in rim]
strip(CO,rim,rn,.014,.005,'gold',wco,base=.012,side=-.30 if 0 else .0)
p=(gr[2][1]+gr[2][0]+gr[3][1]+gr[3][0])/4+A(.006,0,.004);nn=nz(A(p[0],(p[1]+.045)*1.2,0));turned(CO,p+nn*.001,nn,[(0,.0088),(.004,.0088),(.0065,.0066),(.0075,.004)],['gold2','gold','gold'],wco,n=12)
# ================================================================== pauldron: a cap sleeve that rides on the upper arm
PD=new('Pauldron')
def pa(f,t):                                               # f 0 front bottom .. 1 back bottom over the top; t 0 inner .. 1 outer
    a=lerp(-.62,pi+.62,f);k=math.sin(a);xi=.150+.004*(1-max(0,k));top=max(0,min(1,(k+.58)/1.50))
    xo=lerp(.196,.300,sstep(0,.42,top)) if 0 else float(np.interp(k,[-.60,-.10,.05,.45,1.],[.186,.262,.274,.288,.302]))
    x=xi+(xo-xi)*t;ry=lerp(.088,.110,t**.8);rz=lerp(.086,.116,t**.8);e=2/2.25
    return A(x,-.018-ry*math.copysign(abs(math.cos(a))**e,math.cos(a)),1.447+rz*math.copysign(abs(k)**e,k)+.004*math.sin(pi*t))
PS=Fn(lambda f,t:pa(f,t))
nf,nt=26,7;ff=[i/nf for i in range(nf+1)];tt=[0,.12,.30,.50,.70,.86,1.]
V=[pa(f,t) for t in tt for f in ff];nw=nf+1;F=[(j*nw+i,j*nw+i+1,(j+1)*nw+i+1,(j+1)*nw+i) for j in range(nt-1) for i in range(nf)]
wp=lambda p:{('upperarm' if 1 else '')+('_l' if p[0]>0 else '_r'):.72,'clavicle'+('_l' if p[0]>0 else '_r'):.28}
ax=lambda c:c-A(c[0],-.018,1.43);UV=[(f*.55,t*.14) for t in tt for f in ff]
PD.add(V,F,'coat',wp,UV,out=ax);PD.add([p+(A(p[0],-.018,1.435)-p)*.075 for p in V],F,'coat2',wp,UV,out=lambda c:-ax(c))
# inner side closed down to the shoulder
i0=[pa(f,0) for f in ff];i1=[A(.158,-.018+(p[1]+.018)*.70,1.44+(p[2]-1.44)*.70) for p in i0]
PD.add(i1+i0,[(i,i+1,nw+i+1,nw+i) for i in range(nf)],'coat',wp,[(f*.55,k*.02) for k in (0,1) for f in ff],out=A(-1,0,.2))
rm=[pa(0,t) for t in (0,.3,.6)]+[pa(f,1) for f in ff]+[pa(1,t) for t in (.6,.3,0)];rn=[]
rm=dens([pa(0,0),pa(0,1)],.018)[:-1]+[pa(f,1) for f in ff]+dens([pa(1,1),pa(1,0)],.018)[1:]
for p in rm:rn.append(nz(A(.12,p[1]+.018,p[2]-1.44)))
strip(PD,rm,rn,.0165,.007,'gold',wp,base=.012,side=.0)
# ================================================================== coat skirt: four guide lines from belt to hem, columns hang straight
SK=new('Skirt')
Gd={'F':[(.086,-.168,1.125),(.104,-.160,1.030),(.150,-.150,.945),(.214,-.140,.850),(.276,-.126,.748),(.336,-.088,.620),(.368,-.040,.500)],
    'D':[(.158,-.070,1.125),(.182,-.056,1.030),(.226,-.040,.940),(.280,-.022,.848),(.334,.000,.752),(.386,.024,.640),(.402,.052,.560)],
    'E':[(.120,.034,1.125),(.140,.056,1.030),(.166,.092,.940),(.200,.128,.850),(.236,.162,.760),(.268,.196,.672),(.282,.214,.630)],
    'B':[(.0,.062,1.125),(.0,.076,1.030),(.002,.108,.942),(.006,.146,.852),(.016,.186,.764),(.026,.220,.690),(.032,.234,.655)]}
nR,nK=19,17
g4={k:catmull(v,nR) for k,v in Gd.items()}
def srow(j):
    P=[g4[k][j] for k in 'FDEB'];m=catmull(P,61);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(m,axis=0),axis=1))];t=np.linspace(0,L[-1],nK);return [A(*[np.interp(q_,L,m[:,i]) for i in range(3)]) for q_ in t]
S_=[srow(j) for j in range(nR)]
for j in range(nR):                                         # soft folds that grow toward the hem
    for i in range(nK):
        k=(j/(nR-1))**1.6;c=A(0,.0,0);out=nz(A(S_[j][i][0],S_[j][i][1]+.03,0));S_[j][i]=S_[j][i]+out*(.010*k*math.sin(i/(nK-1)*pi*5+.6)*sstep(0,2,i)*sstep(0,1.5,nK-1-i))
SLIT=9                                                     # rows above this are closed at the back
for j in range(SLIT+1):
    S_[j][-1][0]=0
CH=[]                                                      # chains: 4 a side, 4 swinging bones
for c in range(4):
    i=round((c+.5)/4*(nK-1));CH.append([S_[r][i] for r in (1,5,10,14,18)])
def wskirt(p):
    s='_l' if p[0]>=0 else '_r';q_=A(abs(p[0]),p[1],p[2])
    d=[(np.linalg.norm(S_[j][i]-q_),j,i) for j in range(nR) for i in range(nK)];_,j,i=min(d)
    a=i/(nK-1)*4-.5;c0=int(max(0,min(3,math.floor(a))));f=min(1,max(0,a-c0));c1=min(3,c0+1)
    r=[1,5,10,14,18];o={}
    if j<=1:along={-1:1.}
    else:
        k=max(m for m in range(4) if r[m]<=j) if j<18 else 3
        t=(j-r[k])/(r[k+1]-r[k]);along={k:1.};
        if t<.3 : along={k-1:.5-t/.6,k:.5+t/.6}
        elif t>.7 and k<3: along={k:1-(t-.7)/.6,k+1:(t-.7)/.6}
    for c,wc_ in ((c0,1-f),(c1,f)):
        for k,w in along.items():
            n='pelvis' if k<0 else 'Acc_Coat_%d_k12d50g40_%d'%((c+1) if s=='_l' else (c+5),k);o[n]=o.get(n,0)+wc_*w
    return {k:v for k,v in o.items() if v>1e-3}
_c={}
def ws(p):
    k=tuple(np.round(p,4))
    if k not in _c:_c[k]=wskirt(p)
    return _c[k]
V=[p for r in S_ for p in r];F=[(j*nK+i,j*nK+i+1,(j+1)*nK+i+1,(j+1)*nK+i) for j in range(nR-1) for i in range(nK-1)]
UV=[(i*.026,-j*.036) for j in range(nR) for i in range(nK)]
SK.add(V,F,'coat',ws,UV,out=lambda c:c-A(0,-.02,c[2]))
VN=pk.Mesh();Nn=np.zeros((len(V),3))
for f in F:
    a,b,c,d=[V[k] for k in f];n=np.cross(c-a,d-b)
    if n@(((a+c)/2)-A(0,-.02,a[2]))<0:n=-n
    for k in f:Nn[k]+=n
Nn=np.array([nz(n) for n in Nn]);
for j in range(SLIT+1):Nn[j*nK+nK-1][0]=0
IN=[p-n*.007 for p,n in zip(V,Nn)]
for j in range(SLIT+1):IN[j*nK+nK-1][0]=0
_c2=dict()
def wi(p):
    d=np.linalg.norm(np.array(IN)-A(abs(p[0]),p[1],p[2]),axis=1);return SKW[int(d.argmin())]
SKW=[{(b):w for b,w in ws(p).items()} for p in V]
SK.add(IN,F,'coat2',wi,UV,out=lambda c:A(0,-.02,c[2])-c)
rim=[(j,0) for j in range(1,nR)]+[(nR-1,i) for i in range(1,nK)]+[(j,nK-1) for j in range(nR-2,SLIT-1,-1)]
RP=[V[j*nK+i] for j,i in rim];RN=[Nn[j*nK+i] for j,i in rim]
strip(SK,RP,RN,.0175,.004,'gold',ws,base=.0105,side=.42)
