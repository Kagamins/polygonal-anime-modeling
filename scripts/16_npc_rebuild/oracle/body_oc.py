"""body_oc.py: the oracle. All places are typed in the pixels of his sheet (front middle 241, back middle 1164, side middle 708, ground 745) and turned into units of 2/3 pixel (one unit 2.04 mm). x to his left, z = front."""
import sys,json;sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..'))
from plates import *;import kit,jk,gio,pal_oc;from arms import *
kit.QS[:]=[1.2,1.15,1.];jk.BMIN=1.0;Q=1.5
P3=lambda x,py,z:np.array((x*Q,T(py*Q),z*Q),float)
sy=lambda R:[(T(r[0]*Q),-r[1]*Q,r[1]*Q,r[2]*Q,r[3]*Q,*r[4:]) for r in R];ro=lambda R:[(T(r[0]*Q),r[1]*Q,r[2]*Q,r[3]*Q,r[4]*Q,*r[5:]) for r in R]
fA=lambda L,*a:fa(L,*[(x*Q,y*Q) for x,y in a]);bA=lambda L,*a:ba(L,*[(x*Q,y*Q) for x,y in a]);sA=lambda L,*a:sa(L,*[(z*Q,y*Q) for z,y in a]);iA=lambda L,*a:ia(L,*[(z*Q,y*Q) for z,y in a])
TT=lambda y:T(y*Q);neg=lambda P:[(-a,t) for a,t in P];inn=lambda P:[(a+2*pi,t) for a,t in P]
SC=gio.Scene('old');BP=lambda n:SC.rest[n][:3,3]/K
SHO,ELB,WRI=P3(74,232,0),P3(102,307.7,-2),P3(148,391,4)
A=Arm(SC,SHO,ELB,WRI,HANG=('15','17','27'),HAND=('18',),SHOULDER=(),bend=12);LU,LF=A.LU,A.LF
# ------------------------------------------------ lofts
ch=Loft(sy([(208.6,26,-23,23),(212,38,-32,29),(217,49,-40,34),(225,57.4,-46,40),(235,61,-50,47),(250,63,-52,53),(265,64,-52,55),(280,63.4,-50,54),(292,59,-46,51),(302,51,-41,47),(311,43,-36,43)]),p=2.25)
co=Loft(sy([(199,24,-25,23),(205,29,-29,29),(213,37,-34,37),(222,43.6,-39,44),(231,48,-42,49)]),p=2.4)
nk=Loft(sy([(186,20,-20,20),(200,20.6,-21,22),(215,24,-24,26),(222,27,-26,28)]),p=2.1)
wa=Loft(sy([(284,40,-34,42),(300,43,-35,45),(315,41,-33,46),(328,40,-33,47),(342,42,-35,48),(352,44,-37,49)]),p=2.2)
be=Loft(sy([(328,43,-37,48),(340,47,-41,51),(352,50,-44,54),(366,51,-45,56),(382,49,-44,56)]),p=2.3)
hi=Loft(sy([(344,44,-38,48),(362,48,-43,51),(382,50,-45,50),(398,47,-42,44),(410,36,-34,31),(419,16,-16,11),(422,7,-7,4)]),p=2.2)
le=Loft(ro([(382,14,36,-28,32),(394,7,46,-35,40),(405,4,56.6,-37,42.6),(418,6,64,-34,43),(438,13,70.6,-29,42),(460,21,75,-25,40),(480,28,77.6,-22,36),(498,33.6,79,-21,33),(512,36,80,-21,31),(524,38,81,-20,30)]),p=2.2)
sh=Loft(ro([(502,31,85,-25,33),(512,30,89,-27,36),(524,28,97,-32,42),(540,25.6,109,-41,47),(560,24,119.6,-51,49),(580,23,128.6,-58,49.6),(600,23,134.6,-63,50),(625,24.6,139,-67,50),(650,27.6,142.6,-70,51),(672,30,146,-73,53),(692,32,148,-74,55),(708,33,148,-74,56)]),p=2.3)
FW=nz((.29,0,.957));LT=np.array((FW[2],0,-FW[0]));OF=P3(97.6,0,0)*(1,0,1);fp=lambda l,f,py:OF+LT*l*Q+FW*f*Q+np.array((0,T(py*Q),0))
sho=Loft([(f*Q,-w*Q,w*Q,T(b*Q),T(t*Q)) for f,w,b,t in((-75,20,742,706),(-68,31,743,692),(-46,37,743,678),(-12,39,743,664),(28,40,743,653),(48,41,743,659),(66,41.6,743,676),(84,40.6,743,697),(98,36,743,712),(109,28,743,724),(116,18,742,733))],(OF,LT,FW,np.array((0,1.,0))),p=2.4)
ar=lambda R:[(T(r[0]*Q),r[1]*Q,r[2]*Q,r[3]*Q,r[4]*Q) for r in R]
uar=Loft(ar([(8,-20,20,-18,18),(24,-21,21,-18.6,18.6),(44,-21.4,21.4,-19,19),(64,-21,21,-18.6,18.6),(82,-20,20,-18,18),(96,-18,18,-16,16)]),p=2.2)
TE=80.7
bra=Loft(ar([(TE+t,-a,b,-c,d) for t,a,b,c,d in((-6,20,26,24,25),(4,24,29.6,29,30),(16,28,31.6,33,34),(34,31.4,33,36.4,37),(56,32,32.6,37,37.4),(78,30,30.6,34.6,35),(98,26.4,27.6,31,31.6),(116,23,24.6,27.6,28),(136,20,21.4,24,24.4),(146,19,20,23,23))]),p=2.25)
pad=Loft(ro([(203.4,90,98,-9,-1),(205,80,106.6,-18,8),(208,73,112,-25,14),(213,67.6,116,-31,20),(222,63,119.4,-36,25),(236,61,121,-38,27),(250,62,119.6,-37,26),(262,65,114.6,-33,22),(271,69,108,-29,18)]),p=2.1)
def gband(q,L,up,lo,off=2.6,wall=6,c='gold',bev=2.2,step=10):band(q,L,up,lo,off,wall,c,bev=bev,step=step,smooth=.68)
def star(L,P,off=1.6,r=4.6):
    """a four pointed star of light on a loft at (angle, t)"""
    a,t=P;o=L.at(np.array(a),np.array(t));n=L.nrm(np.array(a),np.array(t));return o+n*off,n
# ------------------------------------------------ body
def torso():
    q=P_('07 Neck','neck',False);tube(q,nk,[TT(y) for y in(189,195,202,210,220)],22,'cha',capped=(1,1));q=P_('07 Underlayer','torso',False)
    cloth(q,wa,[TT(y) for y in(286,296,306,316,326,336,346,351)],34,'cha',lambda a,y:-1.2*math.exp(-((a if a<pi else 2*pi-a)/.12)**2),capped=(1,1));lr(q,wa,strip(wa,fA(wa,(30.6,296),(24,308),(18.4,321),(20.4,333),(22.4,343)),3.),1.,wall=3,step=8,bev=.8,col='cya',smooth=.8);lr(q,wa,strip(wa,bA(wa,(26,306),(19,321),(20.6,340)),3.),1.,wall=3,step=8,bev=.8,col='cya',smooth=.8)
    q=P_('08 Plate','torso',False);L=ch;up=[(a,TT(210)) for a in np.linspace(-H,3*H,17)[:-1]];lf=fA(L,(0,285),(18,286.6),(29,297.6),(40,308.6))+sA(L,(28,309.4),(0,306),(-24,308))+bA(L,(34,310),(0,309));lo=lf+mir(lf[1:-1])[::-1];band(q,L,up,lo,0.,8,'nav',bev=2.6,step=12,smooth=.8);tube(q,L,[TT(y) for y in(208.8,210.4,214)],30,'nav',capped=(1,1),off=-1.)
    plate(q,L,full(fA(L,(0,281),(17,283),(23.6,291),(24.6,297),(14.6,308.6),(0,308.6))),2.4,wall=7,step=9,bev=2.2,col='nv2',smooth=.7);one(q,L,fA(L,(-20,288),(-12.4,300),(0,300.6),(12.4,300),(20,288)),3.2,4.2,'cya',st=8,wall=4,bev=.9)
    q=P_('11 Collar','torso',False);L=co;u=fA(L,(0,215.6),(8.4,215.6),(21,211),(26,206))+sA(L,(8,203.6),(-12,202.4))+bA(L,(14,201.6),(0,201.6));l=fA(L,(0,229),(14.6,229),(32,214))+sA(L,(10,214),(-14,213.6))+bA(L,(20,215),(0,215.4));gband(q,L,u+mir(u[1:-1])[::-1],l+mir(l[1:-1])[::-1],2.,7,'gold',2.4,9)
    q=P_('26 Breastplate socket','torso',False);o=P3(0,262,0);n=nz((0,.05,1.));can(q,o,n,[(44*Q,25*Q),(52.6*Q,24.6*Q),(55*Q,22.6*Q),(54*Q,20.4*Q)],'gold',40,1.6);q=P_('09 Jewel','torso',False);can(q,o,n,[(h*Q,r*Q) for h,r in((51,20.8),(55,20.2),(59.4,18.2),(63.4,14.4),(66.4,9.2),(68,3.4))],'gem',34,0)
    q=P_('12 Module','torso',False);B=lambda P,z0,z1,c,b=2.:boxz(q,[(x*Q,y*Q) for x,y in P],z0*Q,z1*Q,c,b,scale=.93);B([(-15,227),(15,227),(18.6,233),(18.6,287),(-18.6,287),(-18.6,233)],-44,-61,'tea',3.);B([(-11.6,236),(11.6,236),(14,241),(14,282),(-14,282),(-14,241)],-56,-63.6,'ch2',1.8)
    for y in(248,259,270):B([(-9,y),(9,y),(9,y+3),(-9,y+3)],-60,-65,'te2',.9)
    q=P_('14 Belt','pelvis',False);L=be;u=fA(L,(0,346),(14,345.6),(24,343),(44,333.6))+sA(L,(14,335),(-10,336))+bA(L,(30,339.6),(0,341));l=fA(L,(0,366),(20,363),(48,351.6))+sA(L,(14,352.6),(-10,353))+bA(L,(30,357.4),(0,359));gband(q,L,u+mir(u[1:-1])[::-1],l+mir(l[1:-1])[::-1],2.6,7)
    plate(q,L,full(fA(L,(0,364),(7.6,363),(13.6,346),(21,343.4),(24.6,345),(20.6,363),(10.6,378),(0,378))),6.4,wall=9,step=8,bev=2.6,col='gold',smooth=.65);plate(q,L,fullb(bA(L,(0,351),(13.6,351.6),(8.4,376),(0,376))),6.,wall=9,step=8,bev=2.4,col='gold',smooth=.65);plate(q,L,full(fA(L,(0,345),(12.4,345.6),(7,361.6),(0,362))),3.6,wall=5,step=8,bev=1.2,col='cha',smooth=.7)
    q=P_('14 Hip suit','pelvis',False);cloth(q,hi,[TT(y) for y in(346,358,370,382,392,401,409,415,420)],32,'cha',capped=(1,'ch2'));q=P_('28 Hip band','leg');plate(q,le,fA(le,(33,388),(43,396),(28,408),(10.6,420),(8,417.6),(23,403)),3.,wall=4,step=8,bev=1.4,col='tea',smooth=.7)
def orbit():
    """three golden rings that turn about one middle behind his back"""
    c0=SC.rest['Orbit0'][:3,3]/K;C=np.array((0,c0[1],c0[2]))+np.array((0,-15.,34.))
    def ringg(nm,tok,n,R,w=10.,d=7.6):
        q=P_(nm,tok,False);n=nz(n);u=nz(np.cross((0,1.,0) if abs(n[1])<.9 else (1.,0,0),n));v=np.cross(n,u);k=46;r=lambda g,a,b:C+(u*math.cos(g)+v*math.sin(g))*(R*Q+a)+n*b;S=[]
        for i in range(k):g=2*pi*i/k;S.append([r(g,-w/2,-d/2),r(g,-w/2,d/2),r(g,-.5,d/2-.0),r(g,0,d/2-1.),r(g,.5,d/2),r(g,w/2,d/2),r(g,w/2,-d/2),r(g,.5,-d/2),r(g,0,-d/2+1.),r(g,-.5,-d/2)])
        S.append(S[0]);rings(q,S,lambda i,j:'gol2' if j in(2,3,7,8) else 'gold',b=0,caps=(0,0),flat=60)
    s,c=math.sin,math.cos;ringg('13 Ring 0','Orbit0',(0,s(.30),c(.30)),78.);t=1.10;ringg('13 Ring 1','Orbit1',(-.46*s(t),.89*s(t),-c(t)),66.);t=.84;ringg('13 Ring 2','Orbit2',(.61*s(t),.79*s(t),c(t)),66.)
# ------------------------------------------------ the star veil
VI=[(0,350,-37),(0,374,-44),(.6,404,-61),(2,440,-86),(10,486,-108),(20,526,-128),(31,556,-137)];VM=[(27,350,-36),(38,374,-45),(50,404,-60),(62,440,-78),(76,492,-99),(87,540,-114),(95,582,-120)];VO=[(49,347,-8),(58,372,-9),(76,404,-15),(103,440,-27),(136,504,-46),(158,580,-64),(171,650,-81)]
def veil():
    n,m=17,13;G=np.zeros((n,m,3));v=np.linspace(0,1,n);u=np.linspace(0,1,m);r=np.linspace(0,1,7);path=[np.stack([PI(r,np.array(V,float)[:,k])(v) for k in range(3)],1) for V in(VI,VM,VO)]
    for i in range(n):
        for j,a in enumerate(u):
            p=path[0][i]*(2*(a-.5)*(a-1))+path[1][i]*(4*a*(1-a))+path[2][i]*(2*a*(a-.5));w=v[i]**.8*(3.4*math.sin(a*11.+.5)+1.6*math.sin(a*19+v[i]*3))*(1-.55*a);G[i,j]=P3(p[0]+w*.35,p[1],p[2]-abs(w)*.2+w)
    V=G.reshape(-1,3);F=[]
    for i in range(n-1):
        for j in range(m-1):a,b,c,d=i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j;F+=[(a,b,c),(a,c,d)]
    F=np.array(F);N=vnorm(V,F)
    if (N@np.array((.2,0,-1.))).sum()<0:F=F[:,::-1];N=-N
    uv=np.array([(.005+.49*u[j],.005+.99*v[i]) for i in range(n) for j in range(m)]);at=np.array([(v[i],u[j]) for i in range(n) for j in range(m)])
    q=HP('10 Star veil','train',True);q.raw(V,N,F,['veil']*len(F),{},uv.astype(np.float32),None,'mat_lens');q.att=at
    # a fine dark hem keeps the drawn line round the clear cloth
    q=P_('25 Veil hem','train');E=[(i,m-1) for i in range(1,n)]+[(n-1,j) for j in range(m-2,-1,-1)]+[(i,0) for i in range(n-2,int(n*.34),-1)];k0=len(q.V);H_=[G[i,j] for i,j in E];At=[(v[i],u[j]) for i,j in E];S=[];T_=np.gradient(np.array(H_),axis=0)
    for p,t in zip(H_,T_):t=nz(t);b=nz(np.cross(t,(0,0,1.)));e=np.cross(b,t);S.append([p+(b*math.cos(g)+e*math.sin(g))*1.5 for g in np.linspace(0,2*pi,6)[:-1]])
    rings(q,S,'hemc',b=0,flat=60);q.hem=(np.array(H_),np.array(At))
# ------------------------------------------------ legs
def legs():
    q=P_('20 Leg','leg');tube(q,le,[TT(y) for y in(385,393,403,415,428,444,460,476,490,502,512,522)],24,'cha',capped=('ch2','ch2'))
    q=P_('28 Shin socket','calf_l');gband(q,le,[(a,TT(499)) for a in np.linspace(-H,3*H,15)[:-1]],[(a,TT(511)) for a in np.linspace(-H,3*H,15)[:-1]],3.4,6,'tea',1.8,10)
    q=P_('22 Shin','calf_l');L=sh;tube(q,L,[TT(y) for y in(508,514,522,532,546,562,580,600,622,646,668,686,696)],28,'nav',capped=('nv2',1))
    q=P_('30 Knee band','calf_l');u=fA(L,(40,512),(62,512),(84,512))+sA(L,(16,506),(-8,508.6),(-22,511))+bA(L,(66,511),(46,511))+iA(L,(-22,511),(-8,508.6),(16,508));l=fA(L,(40,532),(62,540),(86,536))+sA(L,(17,527),(-8,520),(-22,519))+bA(L,(66,519),(46,519))+iA(L,(-22,519),(-8,520),(16,526));gband(q,L,u,l,2.2,6,'gol2',2.,10)
    q=P_('21 Knee','knee');V=[(75,468,45),(53,474,42),(46,500,39),(48.6,531,36),(71,555.6,46),(92.4,551,40),(95.4,522,33),(93,498,34),(68,501,57),(69.4,522,59.4),(89.6,519,51.6),(87,499,49)];R_=V[:8];O=[P3(*p) for p in V]+[P3(69+(x-69)*.94,511+(y-511)*.94,14) for x,y,z in R_]
    solid(q,O,[(0,1,8,11),(1,2,8),(2,3,9,8),(3,4,9),(4,5,10,9),(5,6,10),(6,7,11,10),(7,0,11),(8,9,10,11)]+[(i,(i+1)%8,12+(i+1)%8,12+i) for i in range(8)]+[tuple(range(19,11,-1))],['gold','gol2','gol2','gol2','gol2','gol2','gold','gold','gold']+['gol2']*9,b=2.4,flat=8,out=P3(69,511,30))
    q=P_('29 Shin trim','calf_l');L=sh
    u=fA(L,(82,634),(97,625),(120,624.4),(131,629))+sA(L,(24,650),(6,675),(-10,687),(-44,690),(-66,672))+bA(L,(128,678),(104,661),(80,655),(52,657),(36,669))+iA(L,(-30,676),(0,668),(16,668))+inn(fA(L,(44,678),(60,678)))
    l=fA(L,(91,657),(103,650),(124,650),(135,656))+sA(L,(24,676),(6,699),(-9,706.4),(-50,707),(-70,694))+bA(L,(126,703),(104,682),(80,673.6),(52,678),(37,699))+iA(L,(-30,696),(0,690),(16,689))+inn(fA(L,(44,697),(64,697)));gband(q,L,u,l,3.4,8,'gold',2.6,11)
def boots():
    q=P_('23 Boot','foot');L=sho;tube(q,L,[f*Q for f in(-74,-66,-52,-34,-14,6,24,40,54,66,78,90,101,110,115.4)],28,'nav',capped=(1,1))
    q=P_('24 Toe','ball_l');c=[(0,90*Q),(.42,89*Q),(.74,85*Q),(1.02,80*Q),(1.34,75*Q),(1.62,72*Q)];l=[(1.7,112*Q),(1.2,115*Q),(.6,115.6*Q),(0,115.6*Q)];plate(q,L,c+l+neg(l[::-1][1:])+neg(c[::-1][:-1]),3.6,wall=8,step=9,bev=2.6,col='gold',smooth=.65)
    wd=lambda f,s:float(sho.f[1 if s>0 else 0](np.array(min(f,115.)*Q)))/Q
    def sole(q,fs,Y,c,b=2.):rings(q,[[fp(wd(f,1)+o,f+(o if f>112 else -o if f<-72 else 0),y+(0 if f>-60 else 0)) for f in fs]+[fp(wd(f,-1)-o,f+(o if f>112 else -o if f<-72 else 0),y) for f in fs[::-1]] for y,o in Y],c,b=b,flat=20)
    Y=[(730.6,.8),(732.6,2.6),(741.6,2.8),(745,.4)];sole(P_('31 Boot sole','ball_l'),[64,74,84,94,103,111,115],Y,'gold');sole(P_('31 Boot sole','foot_l'),[-74,-67,-52,-30,-6,18,42,68],Y,'gol2')
# ------------------------------------------------ arms
def cres(q,s):
    """one golden crescent; s = 1 in front of the shoulder, -1 behind it"""
    o=[(122.4,191.4),(111,189),(101,192),(92,198),(85,207),(81,218),(79.6,230),(82,242),(87.6,252),(96,259.4),(107,263.4),(118,263),(129,258.6),(141,249)];i=[(130,251.4),(119,250.6),(108.6,246.4),(101,238.6),(97.4,227),(98.6,214.6),(103.4,205),(110,197.6)]
    P=np.array(o+i,float);z=lambda x,y,k:-5+s*(31.6+k-26*np.clip(((x-88)/52),0,2)**2*(1. if y>220 else .5))*(1-.42*np.clip((216-y)/26,0,1)**1.7);f=[P3(x,y,z(x,y,4.6)) for x,y in P];b=[P3(x,y,z(x,y,-3.6)) for x,y in P];n=len(o)
    m=14;ou=np.array(o,float);ii=np.array([o[-1]]+i+[o[0]],float)[::-1];rs=lambda A:(lambda l:np.stack([np.interp(np.linspace(0,l[-1],m),l,A[:,k]) for k in(0,1)],1))(np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]);U,W=rs(ou),rs(ii);W[0]=U[0]+nz(np.r_[W[1]-U[1],0])[:2]*.7;W[-1]=U[-1]+nz(np.r_[W[-2]-U[-2],0])[:2]*.7;R=[]
    for k in range(m):
        a,c=U[k],W[k];d=(a+c)/2;t=np.linalg.norm(a-c)/16.;h=4.8*min(1,t*1.6)+1.6;R.append([P3(*(a*.96+d*.04),z(*a,-h*.5)),P3(*(a*.985+c*.015),z(*a,h*.35)),P3(*(a*.60+c*.40),z(*d,h)),P3(*(a*.03+c*.97),z(*c,h*.35)),P3(*(c*.96+d*.04),z(*c,-h*.5))])
    rings(q,R,lambda i,j:'gold' if j in(1,2) else 'gol2',b=0,flat=26)
def arms():
    q=P_('16 Shoulder','Cap.L');L=pad;tube(q,L,[TT(y) for y in(203.8,205,207.6,211,217,226,236,246,256,264,270)],26,'nav',capped=(1,1));lr_=lambda P:plate(q,L,P,1.8,wall=4,step=8,bev=1.6,col='gold',smooth=.7)
    lr_(fA(L,(63.4,252),(88,243),(88,250),(65,259.6)));lr_(bA(L,(65,259.6),(88,250),(88,243),(63.4,252)))
    q=P_('19 Shoulder crescent','Cap.L');cres(q,1);cres(q,-1);rings(q,[[P3(114.4+1.*k*(1-abs(zz)/27.)*0,191.-2.4*(1-(zz/17.)**2),-5+zz)+np.array((math.cos(g)*5.6*r,math.sin(g)*3.6*r,0)) for g in np.linspace(0,2*pi,11)[:-1]] for k,(zz,r) in enumerate(((-17,.7),(-13,.9),(-7,1.),(0,1.05),(7,1.),(13,.9),(17,.7)))],'gold',b=0,flat=60)
    q=P_('15 Upper','arm');L=uar;tube(q,L,[TT(y) for y in(10,20,32,44,56,68,78,86,94)],22,'cha',capped=(1,1));gband(q,L,[(a,TT(37)) for a in np.linspace(-H,3*H,15)[:-1]],[(a,TT(46)) for a in np.linspace(-H,3*H,15)[:-1]],3.,6,'tea',1.8,9)
    q=P_('17 Bracer','lowerarm_l');L=bra;e=lambda *p:[(a,TT(TE+t)) for a,t in p];tp=e((-H,13),(-.8,8),(0,3),(.8,-3),(H,-5),(pi-.8,-2),(pi,3),(pi+.8,9));lo=e((-H,78),(-.7,82),(0,86),(.55,96),(1.1,116),(H,131),(2.05,118),(2.7,102),(pi,98),(pi+.8,86));band(q,L,tp,lo,0.,9,'nav',bev=2.8,step=12,smooth=.75);tube(q,L,[TT(TE+t) for t in(1,8,20)],24,'ch2',capped=(1,0),off=-5.);tube(q,L,[TT(TE+t) for t in(60,84,110)],22,'ch2',capped=(0,1),off=-6.)
    r1=e((-H,8),(-.8,3),(0,-2),(.4,-4));band(q,L,e((-H,11),(-.8,6),(0,1),(.8,-5),(H,-7),(pi-.8,-4),(pi,1),(pi+.8,7)),e((-H,21),(-.8,15),(0,8),(.8,1),(H,-2),(pi-.8,2),(pi,8),(pi+.8,16)),1.8,6,'te2',bev=1.8,step=10,smooth=.7)
    E=[(pi+.62*math.cos(g),TT(TE+27+23*math.sin(g))) for g in np.linspace(0,2*pi,17)[:-1]];plate(q,L,E,3.,wall=6,step=10,bev=2.6,col='nav',smooth=.8)
    q=P_('27 Bracer trim','lowerarm_l');u=e((-H,75),(-.62,76),(-.05,72),(.5,86),(1.05,107),(H,121),(2.05,111),(2.7,94),(pi+.1,87),(pi+.8,78));l=e((-H,92),(-.62,94),(-.05,90),(.5,104),(1.05,125),(H,139),(2.05,128),(2.7,111),(pi+.1,104),(pi+.8,95));gband(q,L,u,l,3.4,8,'gold',2.6,10)
JT=A.joints(dict(index=20,middle=22,ring=20,pinky=17,thumb=20))
def hand():
    HX,HF,HU=A.HX,A.HF,A.HU;c=A.HA+HF*3;hp=lambda t,f,u:c+HX*t+HF*f+HU*u;q=P_('18 Glove','hand_l');pl=Loft([(-26,-17,19,-16,16),(-10,-19,22,-16,16),(10,-26,28,-16,14.6),(32,-30,30,-14.6,13),(52,-30,29,-12,11),(66,-26,24,-9,9)],(c,HF,HX,HU),p=2.3);tube(q,pl,[-26,-10,8,26,42,56,66],20,'whi',capped=(1,1));t0,t1=JT['thumb'][:2];hose(q,[hp(-2,12,-4),hp(14,22,-7),t0*.5+t1*.5,t1-nz(t1-t0)*2],lambda t:14-3.6*t,'whi',n=12,step=8,flat=.95)
    A.fingers('18 Glove fingers',JT,dict(index=9.4,middle=9.8,ring=9.4,pinky=8.4,thumb=10.),'whi','wh2',10)
shw=lambda V:ss(60*Q,92*Q,np.abs(np.asarray(V)[:,0]))*.35+.45
def posed(p,V,N):return A.posed(p,V,N)
def build():
    PARTS.clear();torso();orbit();veil();legs();boots();arms();hand();return PARTS
if __name__=='__main__':
    P=build();n=0
    for p in P:V,N,F,C,B=p.done();k=len(F)*(2 if p.mirror else 1);n+=k;print('%-22s %5d'%(p.name,k),'NaN' if not np.isfinite(V).all() or not np.isfinite(N).all() else '',end=' ')
    print('\ntriangles',n)
