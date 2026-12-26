"""body_ik.py: the innkeeper in the pixels of her drawing (one picture, front, arms out; middle 512, ground 989, one unit 2.115 mm). x to her left. Depth is not drawn: taken from the size of the old body. z = front."""
import sys,json;sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..'))
from plates import *;import kit,jk,gio,pal_ik;from arms import *
kit.QS[:]=[1.15,1.1,1.];jk.BMIN=.9
P3=lambda x,py,z:np.array((x,T(py),z),float)
sy=lambda R:[(T(r[0]),-r[1],r[1],r[2],r[3],*r[4:]) for r in R];ro=lambda R:[(T(r[0]),*r[1:]) for r in R]
SF=lambda L,*a:sa(L,*[(z,py) for z,py in a]);IF=lambda L,*a:ia(L,*[(z,py) for z,py in a])
neg=lambda P:[(-a,t) for a,t in P]
SC=gio.Scene('old');BP=lambda n:SC.rest[n][:3,3]/K
SHO,ELB,WRI=(74.2,T(266.5),0.),(188.,T(281.7),-3.),(309.7,T(290.6),4.)
A=Arm(SC,SHO,ELB,WRI,HANG=('20','22','23','24'),HAND=('25',),SHOULDER=(),bend=10);LU,LF=A.LU,A.LF;AR=lambda R:[(T(r[0]),*r[1:]) for r in R]
# ------------------------------------------------ lofts
jkt=Loft(sy([(222,26,-33,18,2.1),(232,41,-39,25,2.1),(240,56,-43,32,2.2),(250,66,-46,38),(262,69,-48,44),(278,71,-48,52),(294,73,-47,58),(310,74.5,-46,62),(325,73,-44,62),(338,67.5,-41,57),(350,62,-38,50),(366,57,-36,45),(387,54,-36,43),(400,59,-39,45),(412,65,-44,48),(426,75,-54,54),(440,84,-62,58),(452,89,-65,61),(470,92,-66,64),(486,94,-66,67)]),p=2.2)
col=Loft(sy([(210,23,-30,21),(222,26,-33,25),(232,31,-36,31),(242,36,-39,37),(252,41,-42,43),(266,47,-44,50)]),p=2.1)
nk=Loft(sy([(198,21,-26,17),(212,21.3,-27,18),(226,22,-28,19),(242,27,-30,23)]),p=2.1)
hip=Loft(sy([(440,72,-50,40),(462,77,-57,42),(484,80,-59,42),(505,80,-55,39),(522,70,-45,31),(534,44,-30,18),(540,16,-16,4)]),p=2.2)
sk=Loft(sy([(428,66,-50,40),(443,73,-55,43),(455,79,-60,46),(482,93,-72,53),(520,110,-88,71),(555,125,-101,87),(586,131.5,-107,97),(596,133,-109,100)]),p=2.15)
leg=Loft(ro([(494,8,72,-46,24),(506,4,83,-51,32),(520,3,91,-51,39),(548,4,95,-48,43),(576,6.5,94.7,-46,44),(600,9,90,-43,43),(633,13,82,-39,41),(660,16.4,77,-36,39),(682,18.4,73,-34,37),(694,21,70,-32,34)]),p=2.2)
kne=Loft(ro([(670,24,67,-28,29),(684,20,72.4,-31,32),(697,19.5,73.4,-32,33),(710,20,72.4,-32,32),(724,24,67,-29,28)]),p=2.2)
cal=Loft(ro([(698,21,70,-34,31),(712,18,75,-40,32),(730,16.4,80,-45,33),(755,15.6,84,-47,33),(785,18.6,81,-44,32),(811,23,77,-38,31),(832,25,75,-34,30)]),p=2.15)
gre=Loft(ro([(764,16,84,-46,36),(785,17.6,82.5,-45,36),(811,21.4,78.5,-40,35),(831,22,76.5,-37,36),(850,20,79,-38,38),(870,16,83,-41,41),(893,12,87.5,-45,46),(911,10,90,-48,49),(930,8.4,92,-49,53),(951,8,93.4,-49,56),(970,8,94,-50,58)]),p=2.25)
uar=Loft(AR([(-32,-22,18,-19,21),(-20,-29,27,-25,27),(-6,-32,31,-27,28),(10,-32,29,-27,27),(26,-31,23,-25,26),(42,-30,18.5,-24,24.5),(60,-28,17.5,-23,23),(80,-25.5,17,-21.5,21.5),(100,-22,16.5,-20,20),(114,-19.6,16,-18,18)]),p=2.12)
hng=Loft(AR([(84,-17,15,-16,16),(98,-18,17,-17,17),(114,-20,19,-19,19),(130,-18,17,-17,17),(144,-17,15,-16,16)]),p=2.2)
far=Loft(AR([(114,-18,18,-17,17),(122,-22,22,-21,21),(136,-25,25,-24,24),(160,-26,27,-25,26),(190,-26,28.6,-26,26),(212,-26,29,-26,26),(230,-25.5,28.5,-25.5,25.5)]),p=2.15)
# ------------------------------------------------ neck, shirt, cravat
def neck():
    q=P_('09 Neck coupling','neck',False);L=nk;tube(q,L,[T(y) for y in(202,208,215,222,230,238)],22,'gun',capped=(1,1));lr(q,L,fa(L,(12.6,208),(17.4,208),(18.6,234),(14.2,234)),1.6,wall=3,step=7,bev=.8,col='cya',smooth=.8)
    for y in(209,219):band(q,L,[(a,T(y+3*math.cos(a))) for a in np.linspace(-H,3*H,13)[:-1]],[(a,T(y+3+3*math.cos(a))) for a in np.linspace(-H,3*H,13)[:-1]],.9,3,'gu2',bev=.9,step=8,smooth=.8)
def shirt():
    q=P_('14 Shirt collar','torso',False);cloth(q,jkt,[T(y) for y in(232,246,262,282,304,326,344)],24,'whi',lambda a,y:-6.,capped=(1,1))
    L=col;lr(q,L,fa(L,(20,217),(4.4,231.6),(12,246),(21.4,260),(31.6,245))+SF(L,(8,240),(-20,236))+ba(L,(20,235),(0,234))+ba(L,(0,212),(18,213))+SF(L,(-18,214),(4,216)),2.4,wall=4,step=8,bev=1.7,col='whi',smooth=.75)
    q=P_('13 Cravat','torso',False);L=jkt;plate(q,L,full(fa(L,(0,248),(7,249),(14,261),(21,279),(12,296),(0,312))),-1.,wall=5,step=8,bev=2.4,col='red',smooth=.8,h=lambda a,t:3.4*math.exp(-(a/.16)**2)*float(ss(312,280,G0-t)))
    plate(q,L,full(fa(L,(0,254),(3.4,255),(3.2,268),(0,283))),4.6,wall=6,step=6,bev=1.2,col='re2',smooth=.7);L=col;plate(q,L,full(fa(L,(0,231.6),(6.8,232.4),(12.4,243),(7,254),(0,255.6))),8.6,wall=9,step=6,bev=3.2,col='red',smooth=.7)
# ------------------------------------------------ jacket
VL=[(0,330),(14,304),(24,283),(31,262),(31,246),(27,234)];HEM=[(84,443),(68,455),(53,465),(24,481.4),(0,454)]
def jacket():
    q=P_('10 Tailored jacket','torso',False);L=jkt;f=lambda a,y:-1.8*math.exp(-((abs(a)-pi)/.2)**2)*float(ss(250,300,y))
    lr(q,L,fa(L,*VL)+ba(L,(26,226),(0,226),(0,440),(36,441),(70,442))+SF(L,(-20,441),(16,441))+fa(L,*HEM),0.,wall=6,step=10,bev=1.7,col='blu',smooth=.8,h=f)
    # her left front lies under, her right front crosses over it
    plate(q,L,fa(L,(-4,322),(14,300),(48,302),(48.6,316),(45.6,336),(37,352),(35,378),(35.6,404),(44,436),(53.4,464),(24,482),(-2,452),(-10,400)),1.5,wall=4,step=10,bev=1.3,col='whi',smooth=.8)
    plate(q,L,fa(L,(-48,300),(-19,314),(14,332),(33.6,347),(33,372),(31,398),(28.6,416),(1,453),(-24,482.4),(-53.4,464),(-44,436),(-35.6,404),(-35,378),(-37,352),(-45.6,336),(-48.6,316)),3.4,wall=5,step=10,bev=1.5,col='whi',smooth=.8)
    one(q,L,fa(L,(33.4,344),(33.6,360),(32.6,382),(31,400),(28.8,415)),4.6,5.,'gold',st=9,wall=5,bev=1.2)
    # back: waist strap, centre vent
    plate(q,L,fullb(ba(L,(0,383),(30,384),(33,389),(30,395),(0,396))),2.,wall=4,step=9,bev=1.5,col='bl2',smooth=.7)
    q=P_('12 Buttons','torso',False)
    for x,y in((-24.5,361),(23,361),(-21,405),(20,405)):
        a,t=fa(L,(x,y))[0];o=L.at(np.array(a),np.array(t));n=L.nrm(np.array(a),np.array(t));can(q,o,n,[(2,5.6),(5.4,5.6),(7.4,4.2)],'gold',16,1.1)
    for x in(-24,24):a,t=ba(L,(x,389.6))[0];o=L.at(np.array(a),np.array(t));n=L.nrm(np.array(a),np.array(t));can(q,o,n,[(1,4.4),(4.2,4.4),(5.8,3.4)],'gold',14,1.)
    q=P_('11 Side tabs','torso',False);lr(q,L,fa(L,(55.4,400.6),(43.4,409),(48.4,420.4),(64,411)),2.6,wall=4,step=8,bev=1.6,col='gol2',smooth=.7);lr(q,L,fa(L,(51.6,403.4),(43.4,409),(48.4,420.4),(57.4,415)),3.6,wall=4,step=8,bev=1.5,col='gold',smooth=.7)
def lapels():
    q=P_('15 Lapels','torso',False);L=jkt
    # her left one, under
    plate(q,L,fa(L,(31,262),(41.4,270),(58,283),(45,298),(23,315),(8,327),(-6,318),(2,309),(12,296),(22,280)),3.,wall=5,step=9,bev=1.7,col='blu',smooth=.75);one(q,L,fa(L,(32,263),(41.4,270.4),(57,283),(45,297),(23,314),(4,328)),4.4,4.4,'gold',st=8,wall=5,bev=1.2)
    # her right one, over
    plate(q,L,fa(L,(-31,262),(-41.4,270),(-58,283),(-46,297),(-19,315),(14,333),(34,347.6),(28,345),(0,313.6),(-12,296),(-21.6,280)),5.,wall=6,step=9,bev=1.7,col='blu',smooth=.75);one(q,L,fa(L,(-32,263),(-41.4,270.4),(-57,283),(-46,296),(-19,314),(14,332.4),(33,346.4)),4.6,6.4,'gold',st=8,wall=6,bev=1.2)
    for g in(1,-1):
        s=(lambda P:P) if g>0 else neg;plate(q,L,s(fa(L,(30,234),(42,236),(61,264),(41.4,271),(30,263),(31,246))),3.8,wall=5,step=9,bev=1.7,col='blu',smooth=.75);one(q,L,s(fa(L,(43,237.6),(59.6,263.4),(41.4,270))),4.4,5.2,'gold',st=8,wall=5,bev=1.2)
    plate(q,L,fullb(ba(L,(0,224),(28,226),(40,235),(41,244),(0,250))),3.2,wall=5,step=9,bev=1.8,col='blu',smooth=.75);b=ba(L,(41,243),(20,248),(0,249));one(q,L,b+mir(b)[::-1][1:],3.8,4.4,'gold',st=9,wall=4,bev=1.)
def badge():
    q=HP('16 Credential','torso',False);L=jkt;n=9;V=[];U=[]
    for j,y in enumerate((291.6,312.6)):
        for i in range(n):x=20.4+(68-20.4)*i/(n-1);a,t=fa(L,(x*.94+2.,302))[0];p=L.at(np.array(a),np.array(t));V.append((x,T(y),float(p[2])+8.6));U.append((i/(n-1),float(j)))
    F=[]
    for i in range(n-1):F+=[(i,n+i,n+i+1),(i,n+i+1,i+1)]
    V=np.array(V);N=np.tile(nz((.25,0,1.)),(len(V),1));q.raw(V,N,np.array(F),['tea']*len(F),{},np.array(U,np.float32),None,'mat_lens')
def boards():
    q=P_('21 Epaulette','Board.L');S=lambda x0,x1,z,y0,y1,c,b:slab(q,[P3(x0,y0,z),P3(x1,y0,z),P3(x1+3,y0+.6,0),P3(x1,y0,-z),P3(x0,y0,-z)],[P3(x0,y1,z),P3(x1,y1,z),P3(x1+3,y1,0),P3(x1,y1,-z),P3(x0,y1,-z)],c,b=b)
    S(44,88,15,237.6,246,'gold',2.4);S(47,82,9.6,236.4,240,'gol2',1.2);can(q,P3(77,238,0),(0,1.,0),[(-1,6.6),(2,6.4),(4,4.4)],'gold',16,1.4)
    for i in range(9):hose(q,[P3(88.6-.10*(i-4)**2*.6,240,-13+i*3.25),P3(90.6-.10*(i-4)**2*.6,245,-13+i*3.25),P3(90.6-.10*(i-4)**2*.6,250,-13+i*3.25)],lambda t:1.5,'gold',n=6,step=5) if 0 else None
# ------------------------------------------------ skirt
def skirt():
    """box pleats: broad front panel, a golden fold at each side of it, two pleats at the hip, two behind and a broad back panel, over a dark under skirt"""
    q=P_('18 Box pleats','skirt',False);L=sk;hem=lambda a:586-25*(1-math.cos(a))/1.2 if abs(a)<pi/2 else 565.2+13*(-math.cos(a));an=lambda x,y,b=False:(ba if b else fa)(L,(x,y))[0][0]
    n=60;AA=np.linspace(0,2*pi,n,endpoint=False);gz=lambda a,y:(lambda aa,e:e[0]<=aa<=e[1] or e[2]<=aa<=e[3])(min(a,2*pi-a),(an(44+(y-455)*.128,y)-.04,an(46+(y-455)*.27,y)+.05,2.50,2.72))
    R=[437,455,476,500,524,546,562];TS=[[T(y if k<6 else hem(a if a<pi else a-2*pi)-4) for a in AA] for k,y in enumerate(R)];V=[];F=[];C=[]
    for r in TS:
        t=np.array(r);V.append(L.at(AA,t)-L.nrm(AA,t)*1.2)
    V=np.concatenate(V)
    for i in range(6):
        for j in range(n):
            a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j;F+=[(a,b,c),(a,c,d)];k='gold' if gz(AA[j]+pi/n,(R[i]+R[i+1])/2) and i>0 else 'sk2';C+=[k,k]
    F=np.array(F);N=vnorm(V,F)
    if (N*(V-(0,0,-5))*(1,0,1)).sum()<0:F=F[:,::-1];N=-N
    q.add(V,N,F,C);q.add(V-N*1.2,-N,F[:,::-1],['sk2']*len(F))
    def panel(tl,bl,br,tr,o,c='sk',full_=False,back=False):
        """top and bottom angles of both edges"""
        m=6;P=[(tl+(bl-tl)*u,T(439+(hem(bl)-439)*u)) for u in np.linspace(0,1,m)]+[(bl+(br-bl)*u,T(hem(bl+(br-bl)*u))) for u in np.linspace(0,1,7)[1:]]+[(br+(tr-br)*u,T(hem(br)+(439-hem(br))*u)) for u in np.linspace(0,1,m)[1:]]+[(tr+(tl-tr)*u,T(439)) for u in np.linspace(0,1,5)[1:-1]]
        plate(q,L,P,o,wall=3.6,step=12,bev=1.3,col=c,smooth=.8,h=lambda a,t:0.)
    f0,f1=an(43,446),an(60,582);g0,g1=an(45.5,446),an(75.5,570);h0,h1=an(68,452),an(108.6,566)
    panel(-f0,-f1,f1,f0,3.2)
    for s in(1,-1):
        z=lambda *a:[s*v for v in a] if s>0 else [2*pi-v for v in a]
        w=lambda a,b,c,d,o,cc='sk':panel(*(([a,b,c,d]) if s>0 else ([-d,-c,-b,-a] if max(a,b,c,d)<3.0 else [2*pi-d,2*pi-c,2*pi-b,2*pi-a])),o,cc)
        w(g0,g1,h1,h0,3.);w(h0+.03,h1+.03,1.60,1.60,1.2);w(1.63,1.63,2.10,2.10,3.);w(2.13,2.13,2.50,2.54,1.2)
    panel(2.62,2.70,2*pi-2.70,2*pi-2.62,3.)
def legs():
    q=P_('17 Hip joint','pelvis',False);cloth(q,hip,[T(y) for y in(442,456,470,484,498,510,522,532,538)],28,'gun',capped=(1,'gu2'))
    q=P_('27 Thigh','thigh');L=leg;tube(q,L,[T(y) for y in(498,508,520,536,556,576,598,620,642,662,680,693)],24,'leg',capped=('gun','gun'))
    one(q,L,fa(L,(44.6,560),(44.8,600),(45.4,640),(45.8,664)),4.4,1.2,'cya',st=10,wall=3,bev=.9);one(q,L,fa(L,(72.6,611),(76.6,619))+SF(L,(12,630)),4.,1.2,'cya',st=6,wall=3,bev=.9)
    band(q,L,[(a,T(684)) for a in np.linspace(-H,3*H,17)[:-1]],[(a,T(693.4)) for a in np.linspace(-H,3*H,17)[:-1]],1.2,4,'le2',bev=1.4,step=9,smooth=.7)
    q=P_('28 Knee joint','kjoint');tube(q,kne,[T(y) for y in(672,682,692,700,710,722)],20,'gu2',capped=(1,1))
    for x,g in((70,1),(23,-1)):o=P3(x,697,1);ax=np.array((g*1.,0,0));can(q,o,ax,[(-5,13),(5.4,13),(8,10.6)],'gun',18,1.5);can(q,o,ax,[(7,6.4),(9.2,5.6)],'le2',14,.7)
    q=P_('29 Knee plate','knee');z=lambda k:(lambda x,y:k-((x-46)/21.)**2*4-((y-697)/38.)**2*3);hx=lambda s,t=0:[(46+(x-46)*s,697+(y-697)*s) for x,y in((33.6,661),(56.4,661),(66.4,693),(57,735.4),(35.4,735.4),(25.6,693))]
    boxz(q,hx(1.),6,z(39),'gu2',2.6,scale=.97);U=hx(.80);m=[(46+(x-46)*.60,697+(y-697)*.56) for x,y in((33.6,661),(56.4,661),(66.4,699),(57,712),(35.4,712),(25.6,699))]
    V=[P3(x,y,z(37)(x,y)) for x,y in U]+[P3(x,y,z(42)(x,y)) for x,y in U]+[P3(x,y,45.4) for x,y in m];solid(q,V,[(12,13,14,15,16,17),(6,7,13,12),(7,8,14,13),(8,9,15,14),(9,10,16,15),(10,11,17,16),(11,6,12,17)]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(5,4,3,2,1,0)],['leg','leg','leg','le2','le2','le2','leg']+['leg']*7,b=1.5,flat=8,out=P3(46,697,30))
    q=P_('26 Calf','calf_l');L=cal;tube(q,L,[T(y) for y in(701,712,726,742,758,776,794,812,828)],24,'leg',capped=('gun',1));one(q,L,fa(L,(47.4,734),(47.2,756),(47,776)),4.4,1.2,'cya',st=9,wall=3,bev=.9);band(q,L,[(a,T(702)) for a in np.linspace(-H,3*H,17)[:-1]],[(a,T(711)) for a in np.linspace(-H,3*H,17)[:-1]],.9,4,'le2',bev=1.4,step=9,smooth=.7)
    back=lambda L,y0,y1,o=0:SF(L,(10,y0),(-14,y1))+ba(L,(66,y1+1),(33,y1+1))+IF(L,(-14,y1),(10,y0))
    q=P_('31 Greave','calf_l');L=gre;inn=lambda *P:[(a+2*pi,t) for a,t in fa(L,*P)]
    up=fa(L,(26,812),(38,782),(59.4,782),(72.6,813))+back(L,820,810);lo=fa(L,(9,946),(23,919),(36,906.4),(65,906.4),(78.6,919),(92.4,946))+SF(L,(24,946),(-12,951))+ba(L,(74,960),(50,962),(28,960))+IF(L,(-12,951),(24,946));band(q,L,up,lo,0.,7,'blu',bev=2.2,step=11,smooth=.7)
    r=fa(L,(26,812),(37.6,777.6),(60,777.6),(72.6,813))+back(L,820,810);r2=fa(L,(24.4,819),(38,785),(59.4,785),(74.2,820))+back(L,827,817);r1=fa(L,(24.4,810),(35,772.4),(62.6,772.4),(74.2,811))+back(L,816,806);band(q,L,r1,r2,2.2,5,'whi',bev=1.8,step=9,smooth=.7)
    # golden arch over the instep
    a1=[(8.6,951),(17.6,909),(27,895),(35.4,888),(65.6,888),(74.4,895),(84,909),(93,951)];a2=[(89.6,953),(78,924),(66,909.6),(35,909.6),(23.4,924),(12,953)];plate(q,L,fa(L,*a1)+fa(L,*a2),3.,wall=7,step=8,bev=2.2,col='gol2',smooth=.6);plate(q,L,fa(L,(37,889.6),(64,889.6),(73,897),(82,911),(75,915),(65,904.6),(36,904.6),(26.6,915),(19.6,911),(28.4,897)),4.8,wall=5,step=8,bev=1.8,col='gold',smooth=.65)
    one(q,L,SF(L,(14,945),(-12,950))+ba(L,(74,957.6),(50,959.6),(28,957.6))+IF(L,(-12,950),(14,945)),6,1.8,'gol2',st=9,wall=5,bev=1.4)
    for x,g in((88,1),(13,-1)):o=P3(x,917,2);ax=np.array((g*1.,0,0));d=0 if g>0 else -4.6;can(q,o,ax,[(-7,26),(5+d,26),(11+d,22)],'whi',26,2.4);can(q,o,ax,[(10+d,15),(12.8+d,14.4)],'gun',22,.8);can(q,o,ax,[(12+d,12.6),(14+d,11),(15+d,6)],'cya',20,0)
FW=nz((.05,0,1.));LT=np.array((FW[2],0,-FW[0]));OF=np.array((50.8,0,0.));fp=lambda l,f,py:OF+LT*l+FW*f+np.array((0,T(py),0))
sho=Loft([(-43,-15,15,T(976),T(960)),(-36,-23,23,T(978),T(948)),(-20,-30,30,T(978),T(922)),(0,-35,35,T(978),T(903)),(22,-37.4,37.4,T(978),T(906)),(42,-39.6,39.6,T(978),T(916)),(62,-41,41,T(978),T(930)),(78,-40.6,40.6,T(978),T(942)),(92,-37,37,T(978),T(951)),(102,-30,30,T(978),T(958)),(109,-20,20,T(977),T(965))],(OF,LT,FW,np.array((0,1.,0))),p=2.35)
def boots():
    q=P_('33 Boot leather','foot');L=sho;tube(q,L,[-42,-35,-24,-12,4,20,34,46,56,66,76,86,95,102,108],26,'whi',capped=(1,'blu'));q=P_('35 Tongue','foot');plate(q,L,[(0,18),(.46,18),(.42,36),(.34,52),(.27,58),(0,58.6),(-.27,58),(-.34,52),(-.42,36),(-.46,18)],3.,wall=6,step=8,bev=2.2,col='gun',smooth=.7);one(q,L,[(0.,36),(0.,53)],5.,4.2,'cup',st=7,wall=3,bev=1.2)
    q=P_('34 Toe shield','ball_l');cp=[(0,70),(.35,71.4),(.70,76),(1.05,84),(1.4,93),(1.75,100)];lo_=[(2.1,104),(1.9,107.6),(1.4,108.4),(.8,108.6),(0,108.6)];plate(q,L,cp+lo_+[(-a,x) for a,x in lo_[::-1][1:]]+[(-a,x) for a,x in cp[::-1][:-1]],2.6,wall=6,step=7,bev=2.4,col='blu',smooth=.75)
    wd=lambda f,s:float(sho.f[1 if s>0 else 0](np.array(min(f,109.))))
    def sole(q,fs,Y,c,b=1.6):rings(q,[[fp(wd(f,1)+o,f+(o if f>107 else -o if f<-41 else 0),y) for f in fs]+[fp(wd(f,-1)-o,f+(o if f>107 else -o if f<-41 else 0),y) for f in fs[::-1]] for y,o in Y],c,b=b,flat=20)
    s=P_('32 Boot sole','ball_l');sole(s,[40,54,68,80,92,102,109],[(972.6,1.),(975,2.4),(985,2.4),(988.8,-.6)],'gold');h=P_('32 Boot sole','foot_l');sole(h,[-42,-35,-24,-10,8,26,44],[(972.6,1.),(975,2.4),(985,2.4),(988.8,-.6)],'gold')
# ------------------------------------------------ arms
def arms():
    q=P_('20 Jacket sleeve','arm');L=uar;tube(q,L,[T(y) for y in(-30,-22,-12,-2,8,20,32,44,58,72,86,98,109)],22,'blu',capped=(1,'bl2'));L=far;tube(q,L,[T(y) for y in(119,126,136,150,166,182,198,212)],22,'blu',capped=('bl2',1))
    q=P_('22 Hinge','elbow');L=hng;tube(q,L,[T(y) for y in(88,98,106,114,122,130,140)],20,'gu2',capped=(1,1))
    R_=lambda t,rx0,rx1,z,k=22:[np.array(((rx0+rx1)/2+(rx1-rx0)/2*math.cos(g),T(t),z*math.sin(g))) for g in np.linspace(0,2*pi,k+1)[:-1]]
    rings(q,[R_(103.6,-20,19,19.4),R_(105,-22,21.4,21.6),R_(123,-22,21.4,21.6),R_(124.4,-20,19,19.4)],'leg',b=1.2,caps=(0,0));rings(q,[R_(112,-22,21,21),R_(112.4,-23,22.4,22.6),R_(115.6,-23,22.4,22.6),R_(116,-22,21,21)],'gun',b=.6,caps=(0,0))
    for g in(1,-1):
        z=lambda x,y,k=22.:g*(k-(x/22.)**2*7);hx=lambda s:[(x*s,114+(y-114)*s) for x,y in((-9,91),(9,91),(16,103),(16,125),(9,137),(-9,137),(-16,125),(-16,103))]
        for s,k,c in((1.,20.4,'gun'),(.76,23.,'leg')):
            P=hx(s);slab(q,[np.array((x,T(y),z(x,y,k))) for x,y in P],[np.array((x*1.04,T(y),z(x,y,k-7))) for x,y in P],c,b=1.6)
        cc=np.array((0,T(114),g*22.));hose(q,[cc+np.array((-13,0,-g*2.)),cc+np.array((0,0,g*2.4)),cc+np.array((13,0,-g*2.))],lambda t:6.4,'le2',n=10,step=6)
    q=P_('23 Cuff shell','lowerarm_l');L=far;rg=lambda y0,y1,o,c,b=1.6:band(q,L,[(a,T(y0)) for a in np.linspace(-H,3*H,15)[:-1]],[(a,T(y1)) for a in np.linspace(-H,3*H,15)[:-1]],o,5,c,bev=b,step=9,smooth=.7)
    S_=lambda t,k:[np.array((1.4*(k/26.)+k*1.04*math.cos(g),T(t),k*math.sin(g))) for g in np.linspace(0,2*pi,25)[:-1]];rings(q,[S_(211,24),S_(212,26.),S_(228,26.6),S_(230,24.),S_(228,19)],'blu',b=1.4,caps=(0,0));rings(q,[S_(222,20),S_(222,22.4),S_(235.4,21.8),S_(236.6,20),S_(236,15)],'whi',b=1.5,caps=(0,0))
    q=P_('24 Braided cuff','lowerarm_l');rg(199.4,207.6,1.6,'gold');rg(212.6,228.6,1.8,'gold',2.)
JT=A.joints(dict(index=16,middle=17,ring=16,pinky=14,thumb=16))
def hand():
    HX,HF,HU=A.HX,A.HF,A.HU;c=A.HA+HF*2;hp=lambda t,f,u:c+HX*t+HF*f+HU*u;q=P_('25 Gloves','hand_l');pl=Loft([(-18,-10,12,-10,10),(-4,-13,15,-11,11),(12,-18,19,-11,10),(28,-20,20,-10,9),(42,-20,19,-8,7.5),(52,-17,16,-6,6)],(c,HF,HX,HU),p=2.3);tube(q,pl,[-18,-6,6,18,30,42,52],18,'whi',capped=(1,1));t0,t1=JT['thumb'][:2];hose(q,[hp(-2,8,-3),hp(10,15,-5),t0*.5+t1*.5,t1-nz(t1-t0)*2],lambda t:10-2.8*t,'whi',n=12,step=7,flat=.95)
    A.fingers('25 Gloves',JT,dict(index=6.3,middle=6.5,ring=6.2,pinky=5.5,thumb=7.),'whi','wh2',10)
def posed(p,V,N):return A.posed(p,V,N)
def build():
    PARTS.clear();neck();shirt();jacket();lapels();badge();boards();skirt();legs();boots();arms();hand();return PARTS
if __name__=='__main__':
    P=build();n=0
    for p in P:V,N,F,C,B=p.done();k=len(F)*(2 if p.mirror else 1);n+=k;print('%-22s %5d'%(p.name,k),'NaN' if not np.isfinite(V).all() or not np.isfinite(N).all() else '',end=' ')
    print('\ntriangles',n)
