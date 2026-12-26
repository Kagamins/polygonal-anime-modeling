# polygonal-anime-modeling / scripts/10_full_character_leon/body.py
# Origin: Leon C-E, 22-23 Dec 2026. Suit, arms, cuffs, legs, boots, armour and belt of Leon (runs hand.py).
# Paths under work/leon are from the build machine: change them.
from kit import *
G={}                                                    # part name -> Mesh (left half unless in MID)
def new(n): G[n]=Mesh(); return G[n]
# ------------------------------------------------------------------ measured on the sheets (z, x0, x1, y front, y back)
T=Loft([(.955,-.150,.150,-.165,.050),(1.00,-.150,.150,-.168,.050),(1.05,-.143,.143,-.170,.040),(1.10,-.143,.143,-.172,.030),(1.17,-.134,.134,-.168,.022),(1.235,-.137,.137,-.170,.026),(1.30,-.155,.155,-.180,.044),(1.36,-.172,.172,-.188,.056),(1.42,-.170,.170,-.180,.058),(1.47,-.140,.140,-.150,.050),(1.505,-.088,.088,-.112,.040),(1.53,-.074,.074,-.098,.038)],n=2.35)
C=Loft([(1.085,-.156,.156,-.180,.040),(1.13,-.150,.150,-.178,.034),(1.18,-.147,.147,-.180,.032),(1.235,-.151,.151,-.184,.036),(1.30,-.170,.170,-.195,.054),(1.36,-.187,.187,-.203,.067),(1.42,-.184,.184,-.196,.069),(1.465,-.160,.160,-.170,.062),(1.495,-.122,.122,-.143,.052),(1.515,-.104,.104,-.128,.046)],n=2.35)   # the coat's upper half
TH=Loft([(.955,.006,.176,-.158,.046),(.90,.014,.190,-.166,.034),(.80,.034,.203,-.155,.014),(.70,.066,.216,-.140,.008),(.62,.090,.226,-.130,.012),(.56,.092,.230,-.128,.014)],n=2.2)
SH=Loft([(.640,.078,.246,-.128,.050),(.60,.072,.262,-.140,.066),(.52,.067,.294,-.152,.082),(.44,.064,.322,-.158,.096),(.36,.063,.344,-.163,.108),(.28,.062,.360,-.168,.118),(.225,.074,.354,-.160,.112),(.15,.108,.336,-.130,.090)],n=2.4)
AR=Arm([(.165,-.018,1.452,.064,.062),(.20,-.018,1.449,.063,.061),(.27,-.022,1.443,.061,.060),(.34,-.026,1.441,.059,.059),(.405,-.030,1.441,.055,.055)],n=2.2)
FA=Arm([(.438,-.033,1.443,.060,.062),(.462,-.033,1.443,.076,.078),(.50,-.033,1.443,.085,.087),(.55,-.033,1.443,.090,.091),(.60,-.034,1.443,.089,.090)],n=2.3)
# ------------------------------------------------------------------ weights
SP=[('pelvis',1.10),('spine_01',1.20),('spine_02',1.25),('spine_03',1.29),('spine_04',1.35),('spine_05',9)]
def wt(p):
    z=p[2];Z=[1.06,1.19,1.25,1.29,1.35,1.44];B=['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05']
    if z<=Z[0]:return {'pelvis':1.}
    if z>=Z[-1]:return {'spine_05':1.}
    i=max(k for k in range(6) if Z[k]<=z);t=(z-Z[i])/(Z[i+1]-Z[i]);return {B[i]:1-t,B[i+1]:t}
def wsh(p):                                             # torso that meets the arm
    if p[2]<1.061:return wleg(p)
    w=wt(p);t=sstep(.135,.215,abs(p[0]))*sstep(1.33,1.42,p[2])
    if t<=0:return w
    s='_l' if p[0]>0 else '_r';o={k:v*(1-t) for k,v in w.items()};o['clavicle'+s]=t*.6;o['upperarm'+s]=t*.4;return o
def wleg(p):
    z=p[2];out=sstep(.03,.17,abs(p[0]));hip=sstep(.79+.08*out,.955+.105*out,z);k=sstep(.535,.69,z)
    L=1. if p[0]>1e-4 else 0. if p[0]<-1e-4 else .5;o={'pelvis':hip}
    for s,f in (('_l',L),('_r',1-L)):o['thigh'+s]=f*(1-hip)*k;o['calf'+s]=f*(1-hip)*(1-k)
    return {a:b for a,b in o.items() if b>1e-4}
def warm(p):
    s='_l' if p[0]>0 else '_r';x=abs(p[0]);k=sstep(.40,.475,x);c=1-sstep(.15,.215,x)
    return {a:b for a,b in {'clavicle'+s:c,'upperarm'+s:(1-c)*(1-k),'lowerarm'+s:(1-c)*k}.items() if b>1e-4}
def wfoot(p):
    s='_l' if p[0]>0 else '_r';return FT.w(p,s)
W=lambda b:(lambda p:{b+('_l' if p[0]>=0 else '_r'):1.})
fx=lambda x,z,S=T:(S.ux(x,z),z)                         # a point seen from the front -> (u, z) on the surface
# ================================================================== suit: torso and legs as one skin per side (dark), mostly under armour
M=new('Suit')
nu=16;zs=[1.53,1.505,1.47,1.42,1.36,1.30,1.235,1.17,1.12,1.075,1.035,1.00,.965]
V=[];F=[]
for z in zs:
    for i in range(nu+1): V.append(T(pi*i/nu,z))
for j in range(len(zs)-1):
    for i in range(nu): F.append((j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i))
for p in V:
    if abs(p[0])<1e-6:p[0]=0
M.add(V,F,'suit',wsh,[(math.atan2(p[0],-p[1]-.06)*.15,p[2]) for p in V],out=lambda c:c-A(0,-.06,c[2]))
# hip rows: from the last torso ring down into the leg ring; the crotch is a strip of 4 quads on the middle plane
nl=nu+4
def legring(z,t):
    R=[]
    for i in range(nl):
        if i<=nu:u=-.62+(pi+1.24)*i/nu
        else: u=pi+.62+(2*pi-(pi+1.24))*(i-nu)/4
        R.append(TH(u,z))
    return R
top=[T(pi*i/nu,.965) for i in range(nu+1)];y0,y1=top[0][1],top[-1][1]
cr=[A(0,y1+(y0-y1)*k/4,.965-.050*math.sin(pi*k/4)**.8) for k in range(1,4)]
R0=[A(0,y0,.965)]+top[1:nu]+[A(0,y1,.965)]+cr
def mixr(a,b,t):return [p*(1-t)+q*t for p,q in zip(a,b)]
tgt=[legring(z,0) for z in (.90,.85,.80,.75,.70,.665,.635,.605,.575,.55)]
def align(L):                                             # order leg ring like R0: starts front-inner, goes round the outside, returns through the crotch
    return L[:nu+1]+L[nu+1:]
tgt=[align([*l]) for l in tgt]
R=[R0,mixr(R0,tgt[0],.55)]+tgt
R=[r[:nu+1]+r[nu+1:nu+4] for r in R]
n=nu+4
for r in R: assert len(r)==n
V=[p for r in R for p in r];F=[]
for j in range(len(R)-1):
    for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
UV=[(i*.032,-j*.05) for j in range(len(R)) for i in range(n)]
M.add(V,F,'thigh',wleg,UV,out=lambda c:c-A(.105+(.95-c[2])*.12,-.06,c[2]))
# ================================================================== arms: grey upper arm, dark elbow, navy forearm, gold cuff
M=new('Arms')
def tube(M,S,xs,mat,w,n=20,cap0=False,cap1=False):
    return loft(M,[[S(2*pi*i/n,x) for i in range(n)] for x in xs],mat,w,cap0=cap0,cap1=cap1)
tube(M,AR,[.150,.185,.225,.262,.268],'steel',warm); tube(M,Arm([(.262,-.022,1.443,.0575,.0565),(.30,-.022,1.443,.0575,.0565)]),[.264,.274],'suit',warm)
tube(M,AR,[.270,.276,.305,.335,.365,.398,.404],lambda j,i:'suit' if j==5 else 'steel',warm)
EL=Arm([(.39,-.030,1.441,.047,.047),(.47,-.033,1.442,.047,.047)],n=2.0)
rr=[]
for x,k in [(.392,.98),(.404,1.0),(.408,.92),(.414,.92),(.418,1.02),(.430,1.03),(.434,.93),(.440,.93),(.444,1.03),(.456,1.02),(.460,.92),(.470,.92)]:
    rr.append([EL(2*pi*i/20,x)*A(1,1,1)+ (EL(2*pi*i/20,x)-A(x,-.032,1.4415))*(k-1) for i in range(20)])
loft(M,rr,lambda j,i:'suit' if j in(1,2,3,5,6,7,9,10) else 'dark',warm)
FArows=[.446,.452,.470,.495,.525,.560,.598]
ra=[[FA(2*pi*i/24,.462)*1 for i in range(24)]]
R=[[FA(2*pi*i/24,x) for i in range(24)] for x in FArows]
inner=[[A(.462,-.033,1.443)+(p-A(p[0],-.033,1.443))*.80 for p in R[0]]]
loft(M,inner+R,lambda j,i:'suit' if j==0 else 'navy',W('lowerarm'))
CU=new('Cuff');CU.hard=.0022
cu=lambda x,r,n=24:[A(x,-.034-r*math.cos(2*pi*i/n),1.443+r*math.sin(2*pi*i/n)) for i in range(n)]
loft(CU,[cu(.592,.078),cu(.592,.088),cu(.601,.098),cu(.630,.0985),cu(.634,.1005),cu(.668,.1005),cu(.680,.090),cu(.680,.068),cu(.655,.060)],lambda j,i:'gold' if j<6 else 'gold2' if j<7 else 'suit',W('lowerarm'))
M=G['Arms']
# shoulder plate of the upper arm, seen under the pauldron, and the hinge caps
AO_=Fn(lambda u,x:AR(-u,x))                              # same surface, normals to the outside
plate(M,AO_,[(-2.52,.215),(-.62,.215)],[(-.62,.215),(-.69,.290),(-1.05,.348)],[(-1.95,.348),(-1.05,.348)],[(-2.52,.215),(-2.45,.290),(-1.95,.348)],6,5,'steel2',warm,h=.011,bev=.004,dome=.003)
for s,y in ((-1,-.082),(1,.018)):
    turned(M,A(.432,y,1.442),(0,s,0),[(-.01,.030),(0,.030),(.004,.027),(.004,.021),(.001,.019),(.001,.010),(.004,.008)],['dark','steel','steel','suit','suit','steel'],warm,n=16,pw=3.2)
sline(M,AO_,[(-.98,.396),(-.98,.362),(-.62,.335),(-.45,.290)],.0085,.0035,'glow',warm,step=.02)
sline(M,AO_,[(-2.16,.396),(-2.16,.362),(-2.52,.335),(-2.69,.290)],.0085,.0035,'glow',warm,step=.02)
_ns=dict(globals());_ns['HINGE']=[];exec(compile(open('hand.py').read(),'hand.py','exec'),_ns)      # own names, so nothing here is overwritten
# ================================================================== legs: armour on the thigh, knee guard, boot shaft
M=new('Legs')
fT=lambda x,z:(TH.ux(x,z),z)
sline(M,TH,[fT(.109,.985),fT(.118,.93),fT(.1555,.735)],.0105,.004,'glow',wleg,step=.03)
sline(M,TH,[(pi-.55,.985),(pi-.45,.86),(pi-.35,.70)],.0095,.0035,'glow',wleg,step=.03)
wk=W('calf')
def wknee(p):
    s='_l' if p[0]>0 else '_r';return {'thigh'+s:.45,'calf'+s:.55}
# shaft
nS=28;zz=[.632,.626,.60,.56,.52,.47,.42,.37,.32,.27,.215,.15]
def shz(u,z):                                              # the mouth dips to a V in front, under the knee guard
    k=max(0,math.cos(u-.05))**3;return z-.105*k*sstep(.36,.632,z)
Rs=[[SH(2*pi*i/nS,shz(2*pi*i/nS,z)) for i in range(nS)] for z in zz]
cenl=lambda z:A((SH.t(z)[0]+SH.t(z)[1])/2,(SH.t(z)[2]+SH.t(z)[3])/2,z)
lip=[[p+(cenl(min(.63,p[2]))*A(1,1,0)+A(0,0,p[2])-p)*.10+A(0,0,-.0) for p in Rs[0]]];deep=[[p+(cenl(min(.63,p[2]))*A(1,1,0)+A(0,0,p[2])-p)*.30-A(0,0,.05) for p in Rs[0]]]
loft(M,deep+lip+Rs,lambda j,i:'suit' if j==0 else 'navy2' if j==1 else 'navy',wk)
fS=lambda x,z:(SH.ux(x,z),z)
# shin lines: outer and inner, front; the same on the back
z_=lambda py:(1886-py)*.0010307
X_=lambda px:(952-px)*.0010307
sline(M,SH,[fS(X_(654),z_(1405)),fS(X_(662),z_(1455)),fS(X_(632),z_(1590))],.0095,.004,'glow',wk,step=.03)
sline(M,SH,[(-.95,z_(1405)),fS(X_(886),z_(1430)),fS(X_(842),z_(1475)),fS(X_(806),z_(1620))],.0095,.004,'glow',wk,step=.03)
bS=lambda x,z:(SH.ux(x,z,True),z)
sline(M,SH,[bS(.306,.478),bS(.268,.425),bS(.262,.25)],.0095,.004,'glow',wk,step=.03)
sline(M,SH,[bS(.082,.468),bS(.128,.425),bS(.122,.25)],.0095,.004,'glow',wk,step=.03)
# cyan shin window with a dark frame
win=[(708,1490),(757,1492),(764,1600),(676,1600)];Wp=[fS(X_(a),z_(b)) for a,b in win]
wf=[(700,1480),(764,1482),(772,1604),(666,1604)];Wf=[fS(X_(a),z_(b)) for a,b in wf]
plate(M,SH,[Wf[0],Wf[1]],[Wf[1],Wf[2]],[Wf[3],Wf[2]],[Wf[0],Wf[3]],3,4,'navy2',wk,h=.0045,bev=.002)
plate(M,SH,[Wp[0],Wp[1]],[Wp[1],Wp[2]],[Wp[3],Wp[2]],[Wp[0],Wp[3]],3,4,'glow2',wk,h=.0105,bev=.003,base=.002)
# knee guard: a faceted shell. outline in the front view, depth from the side view
KN=new('Knee');KN.hard=.0026
kx=lambda px:X_(px);kz=lambda py:z_(py)
KP=lambda z:float(np.interp(z,[.515,.640,.745],[-.182,-.212,-.166]))
def kq(L,dy,sx=1,sz=1):return [A(.176+(kx(a)-.176)*sx,KP(.640+(kz(b)-.640)*sz)+dy,.640+(kz(b)-.640)*sz) for a,b in L]
rimF=[(764,1168),(832,1170),(850,1236),(853,1290),(829,1386),(745,1376),(720,1292),(727,1226)]      # clockwise from the top left
rim=kq(rimF,.036);bk=[A(.176+(p[0]-.176)*.86,-.112,.632+(p[2]-.632)*.95) for p in rim]
fr=kq([(770,1184),(824,1185),(820,1236),(818,1290),(806,1372),(764,1366),(752,1292),(758,1226)],.0)
V=bk+rim+fr;n=8;F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)];b=2*n
F+=[(b+0,b+1,b+2,b+7),(b+7,b+2,b+3,b+6),(b+6,b+3,b+4,b+5)]
KN.add(V,F,['steel3']*n+['steel3']*n+['steel2']*3,wknee,[(p[0],p[2]) for p in V],out=lambda c:c-A(.176,-.10,.63))
q=[(766,1300),(800,1300),(792,1378),(752,1374)];up_=kq(q,-.012);lo_=kq([(760,1294),(806,1294),(797,1385),(746,1380)],.006)
V=lo_+up_;KN.add(V,[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]+[(4,5,6,7)],'steel',wknee,[(p[0]+.2,p[2]) for p in V],out=lambda c:c-A(.170,-.17,.56))
# hinge discs on both sides of the knee
for s,x in ((1,.243),(-1,.092)):
    turned(M,A(x,-.070,.622),(s,0,0),[(-.03,.034),(.004,.034),(.010,.030),(.010,.022),(.006,.020),(.006,.010),(.010,.008)],['steel3','steel3','steel','suit','steel2','steel2'],wknee,n=16)
# segmented guard behind the knee
SKB=Loft([(.70,.092,.222,-.12,.018),(.50,.088,.240,-.12,.078)],n=2.6)
for a,b,m in ((.692,.664,'suit'),(.658,.628,'suit'),(.622,.590,'suit')):
    plate(M,SKB,[(pi-.62,a),(pi+.62,a)],[(pi+.62,a),(pi+.62,b)],[(pi-.62,b),(pi+.62,b)],[(pi-.62,a),(pi-.62,b)],6,2,'dark',wknee,h=.010,bev=.004,base=-.01)
# ================================================================== boot: its own frame. d along the foot (heel negative), s to the outside, h up
class FT:
    c=A(.236,-.018,0);a=math.radians(12.5);f=A(math.sin(a),-math.cos(a),0);s=A(math.cos(a),math.sin(a),0)
    @staticmethod
    def P(d,s,h):return FT.c+FT.f*d+FT.s*s+A(0,0,h)
    @staticmethod
    def w(p,sfx):
        q=A(abs(p[0]),p[1],p[2])-FT.c;d=q@FT.f;t=sstep(.10,.20,d-.25*max(0,p[2]-.05));k=sstep(.17,.27,p[2])*(1-sstep(.02,.12,d))
        return {a:b for a,b in {'calf'+sfx:k,'foot'+sfx:(1-k)*(1-t),'ball'+sfx:(1-k)*t}.items() if b>1e-4}
M=new('Boots')
# upper: arches from the inner sole edge over the top to the outer one. d, half width, top height, squareness, sideways shift
UP=[(-.160,.062,.120,2.6),(-.152,.086,.170,2.7),(-.134,.104,.215,2.7),(-.095,.118,.250,2.6),(-.045,.126,.262,2.5),(.010,.129,.262,2.4),(.055,.128,.258,2.35),(.095,.125,.240,2.3),(.130,.122,.212,2.3),(.165,.118,.180,2.35),(.200,.114,.150,2.45),(.232,.108,.126,2.6),(.262,.100,.106,2.8),(.286,.090,.088,3.0),(.298,.080,.070,3.0)]
nA=16;Ru=[]
for d,w,h,pw in UP:
    r=[]
    for i in range(nA+1):
        a=pi*i/nA;e=2/pw;ca,sa=math.cos(a),math.sin(a);r.append(FT.P(d,-.945*w*math.copysign(abs(ca)**e,ca),.046+(h-.046)*abs(sa)**e))
    Ru.append(r)
V=[p for r in Ru for p in r];F=[]
for j in range(len(Ru)-1):
    for i in range(nA):F.append((j*(nA+1)+i,j*(nA+1)+i+1,(j+1)*(nA+1)+i+1,(j+1)*(nA+1)+i))
UV=[(i*.02,j*.03) for j in range(len(Ru)) for i in range(nA+1)]
M.add(V,F,'navy',wfoot,UV,out=lambda c:c-FT.P(np.clip((c-FT.c)@FT.f,-.10,.24),0,.05))
for r_,sg in ((Ru[0],-1),(Ru[-1],1)):
    F=[(i,i+1,nA-1-i,nA-i) for i in range(nA//2-1)]+[(nA//2-1,nA//2,nA//2+1)];M.add(r_,F,'navy',wfoot,[(p[0],p[2]) for p in r_],out=lambda c,sg=sg:FT.f*sg)
# sole: toe part and heel part, welted rim, gap under the arch
def outline(d0,d1,wf,n,pw0,pw1,grow=0):
    """closed outline; wf(d) half width; ends squared by pw"""
    o=[]
    for i in range(n):
        a=2*pi*i/n;ca,sa=math.cos(a),math.sin(a);m,h=(d0+d1)/2,(d1-d0)/2+grow;pw=pw1 if ca>0 else pw0;e=2/pw
        d=m+h*math.copysign(abs(ca)**e,ca);s=(wf(min(d1,max(d0,d)))+grow)*math.copysign(abs(sa)**e,sa);o.append((d,s))
    return o
wsole=lambda d:np.interp(d,[-.165,-.08,.0,.10,.20,.27,.325],[.112,.129,.131,.130,.129,.122,.102])
for d0,d1,p0,p1,hh in ((.066,.322,6.,4.6,.062),(-.172,.046,3.2,7.,.062)):
    O=[outline(d0,d1,wsole,28,p0,p1,g) for g in (-.010,.0,.0,-.004,-.016)];hs=[0,.006,hh-.008,hh,hh+.004]
    R=[[FT.P(d,s,h) for d,s in o] for o,h in zip(O,hs)]
    loft(M,R,'cyan',wfoot,cap0=True,cap1=False,out=lambda c,m=FT.P((d0+d1)/2,0,.02):(c-m))
# black arch between them
loft(M,[[FT.P(d,s,h) for s in (-.106,-.04,.04,.106) for h in ((.014,) )]+[FT.P(d,s,.075) for s in (.106,.04,-.04,-.106)] for d in (.02,.05,.09)],'suit',wfoot)
# toe cap: three facets in cyan, gold insert
def topz(d,s):                                            # height of the upper at (d, s)
    r=np.array(UP);w,h,pw=[np.interp(d,r[:,0],r[:,k]) for k in (1,2,3)];k=min(.999,abs(s)/w);return .046+(h-.046)*(1-k**pw)**(1/pw)
ST=Fn(lambda s,d:FT.P(d,s,max(.040,topz(min(d,.297),s*(1-.0*d)))-max(0,d-.29)*2.2))
cap_=[[(-.100,.034,.243),(-.104,.052,.262),(-.045,.110,.262),(.045,.110,.262),(.104,.052,.262),(.100,.034,.243)]]
def poly(M,rows,mat,out):
    n=len(rows[0]);V=[FT.P(*[r[1],r[0],r[2]]) if 0 else r for q in rows for r in q];F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n-1)]
    return M.add(V,F,mat,wfoot,[(p[0],p[2]+p[1]) for p in V],out=out)
P=FT.P;TOE=new('Toe');TOE.hard=.0028
def row(d,L):return [P(dd+d,s,h) for dd,s,h in L]+[P(dd+d,-s,h) for dd,s,h in L[::-1]]
K=[row(.0,[(.222,-.116,.050),(.240,-.108,.068),(.244,-.066,.096),(.247,-.040,.112)]),
   row(.0,[(.226,-.125,.050),(.247,-.117,.074),(.262,-.071,.102),(.268,-.042,.118)]),
   row(.0,[(.284,-.117,.050),(.288,-.108,.070),(.310,-.064,.094),(.315,-.040,.105)]),
   row(.0,[(.320,-.092,.044),(.324,-.084,.054),(.338,-.058,.062),(.342,-.042,.066)]),
   row(.0,[(.322,-.092,.0),(.326,-.084,.0),(.340,-.058,.0),(.344,-.042,.0)])]
poly(TOE,K,'cyan',lambda c:c-P(.20,0,.0))
g0=[P(.3415,-.043,.060),P(.3415,.043,.060),P(.3425,.052,.0),P(.3425,-.052,.0)];g1=[P(.354,-.038,.054),P(.354,.038,.054),P(.360,.047,.002),P(.360,-.047,.002)]
V=g0+g1;TOE.add(V,[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]+[(4,5,6,7)],'gold',wfoot,[(p[0],p[2]) for p in V],out=lambda c:c-P(.33,0,.03))
M=G['Boots']
# grey instep plate
SI=Fn(lambda s,d:P(d,s,topz(d,s)))
plate(M,SI,[(-.056,.085),(.056,.085)],[(.056,.085),(.070,.125),(.046,.200)],[(-.046,.200),(.046,.200)],[(-.056,.085),(-.070,.125),(-.046,.200)],4,4,'steel2',wfoot,h=.011,bev=.004,ref=lambda s,d:P(d,s*.3,0))
# gold strap: a band round the ankle, high in front and behind, low at the sides, with an inner face
AK=Loft([(.08,.026,.408,-.262,.170),(.14,.036,.404,-.232,.166),(.20,.046,.396,-.205,.160),(.26,.054,.386,-.190,.152),(.32,.058,.374,-.180,.142)],n=2.5)
def band(u):
    c=math.cos(u);k=abs(c)**1.35;bk=c<0
    hi=.180+(.140 if not bk else .125)*k;lo=.098+(.142 if not bk else .125)*k;return hi,lo
nB=40;rowsB=[]
prof=[(.10,-.012),(.0,-.004),(.0,.007),(.10,.011),(.5,.011),(.90,.011),(1.,.007),(1.,-.004),(.90,-.012)]
for t,o_ in prof:
    r=[]
    for i in range(nB):
        u=2*pi*i/nB;hi,lo=band(u);z=hi+(lo-hi)*t;n=normal(AK,u,z);r.append(AK(u,z)+n*o_)
    rowsB.append(r)
wband=lambda p:{'calf'+('_l' if p[0]>0 else '_r'):.40,'foot'+('_l' if p[0]>0 else '_r'):.60}
loft(M,rowsB,lambda j,i:'gold' if j<7 else 'gold2',wband,out=lambda c:c-A(.22,-.02,c[2]))
for u,ax,x in ((pi/2,(1,0,0),.398),(-pi/2,(-1,0,0),.044)):
    turned(M,A(x,.0,.170),ax,[(-.02,.066),(.012,.066),(.022,.058),(.026,.050),(.024,.042),(.014,.039),(.014,.031),(.022,.028),(.024,.018)],['cyan','cyan2','cyan','cyan','suit','suit','gold','gold'],wband,n=20)
for u in (-.30,.34):                                      # strap screws
    for t in (.26,.76):
        hi,lo=band(u);z=hi+(lo-hi)*t;n=normal(AK,u,z);turned(M,AK(u,z)+n*.010,n,[(0,.0062),(.0025,.0055),(.003,.003)],['gold2','gold2'],wband,n=8)
