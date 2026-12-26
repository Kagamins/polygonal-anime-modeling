"""body_jef.py: every part of Jef below the head. Numbers are pixels of his drawing (front middle 333, back middle 1262, side 787, ground 860)."""
from jk import *
T=lambda py:G0-py;S=lambda px:px-Z0;pi=np.pi
rows=lambda R,p=None:[(T(r[0]),*r[1:]) for r in R]
CHEST='spine_03'
# ------------------------------------------------ lofts of the trunk: py, side-, side+, back, front, power
suit=Loft(rows([(205,-60,60,-50,40),(222,-76,76,-60,50),(250,-92,92,-74,66),(285,-98,98,-80,80),(320,-96,96,-72,88),(345,-90,90,-64,90),(380,-88,88,-60,92),(420,-90,90,-60,92),(455,-92,92,-64,84),(482,-84,84,-64,70),(505,-66,66,-60,58),(522,-42,42,-48,46),(533,-20,20,-24,28)]),p=2.4)
chest=Loft(rows([(212,-82,82,-62,44),(225,-88,88,-74,58),(240,-95,95,-84,72),(262,-100,100,-91,88),(280,-103,103,-93,98),(297,-107,107,-91,101),(318,-108,108,-84,97),(340,-102,102,-74,90),(364,-88,88,-62,84)]),p=2.5)
belly=Loft(rows([(300,-86,86,-66,84),(335,-88,88,-64,92),(360,-88,88,-61,102),(385,-87,87,-60,107),(410,-87,87,-60,105),(432,-88,88,-60,99),(440,-88,88,-60,96)]),p=2.3)
belt=Loft(rows([(405,-91,91,-62,92),(430,-92,92,-64,90),(465,-94,94,-68,86)]),p=2.5)
hip=Loft(rows([(436,-91,91,-66,88),(460,-94,94,-71,84),(480,-90,90,-72,78),(498,-80,80,-68,70),(512,-66,66,-60,60),(522,-48,48,-50,50),(532,-22,22,-30,32)]),p=2.5)
def fa(L,x,py):return (L.ang(x,T(py)),T(py))
def ba(L,x,py):return (L.ang(x,T(py),True),T(py))
def sa(L,px,py,inner=False):return (L.angz(S(px),T(py),inner),T(py))
def full(half):                                             # half outline from the middle, top to bottom -> both sides
    return half+[((-a if abs(a)<3.1415 else a),t) for a,t in half[::-1] if abs(a)>1e-6 and abs(abs(a)-pi)>1e-6]
def fullb(half):
    return half+[(2*pi-a,t) for a,t in half[::-1] if abs(a-pi)>1e-6]
def P_(name,bone,mirror=True):return Part(name,bone,mirror)
# ------------------------------------------------ trunk
def trunk():
    p=P_('04 Suit','torso',False);ts=[T(y) for y in(205,214,224,236,250,265,280,295,310,325,338,350,362,376,390,404,418,432,446,458,470,482,494,505,514,522,528,533)];tube(p,suit,ts,36,'dk',capped=(0,1))
    # hoses beside the belly
    q=P_('05 Hose','torso');hose(q,[(48,T(334),82),(58,T(345),84),(64,T(358),86),(60,T(372),92),(52,T(388),98),(49,T(405),98),(47,T(424),93),(46,T(434),88)],6.6,'dk2',n=9,rib=.9,step=3.6)
    # belly plates
    g=lambda *a:[fa(belly,x,y) for x,y in a]
    for nm,bone,poly in(('a',dict(spine_02=.5,spine_03=.5),[(0,306),(18,308),(30,318),(56,340),(33,345),(20,360),(0,360)]),
        ('b',dict(spine_01=.35,spine_02=.65),[(0,369),(15,369),(23,361),(35,349),(57,344),(59,361),(54,375),(32,383),(18,394),(0,394)]),
        ('c',dict(spine_01=.85,spine_02=.15),[(0,403),(14,402),(20,396),(34,386),(51,380),(50,405),(31,414),(26,430),(18,440),(0,440)]),):
        q=P_('05 Belly',bone,False);plate(q,belly,full(g(*poly)),5.,wall=8,step=9,col='sand',smooth=.55)
    q=P_('05 Belly',dict(spine_01=.85,spine_02=.15));plate(q,belly,g((34,418),(48,411),(46,436),(30,436)),4.2,wall=7,step=9,col='sand')
    q=P_('05 Belly',dict(spine_01=.35,spine_02=.65),False);plate(q,belly,full(g((0,360),(22,360),(16,371),(0,371))),2.6,wall=6,col='gr');q=P_('05 Belly',dict(spine_01=.85,spine_02=.15),False);plate(q,belly,full(g((0,393),(20,393),(14,405),(0,405))),2.6,wall=6,col='gr')
    # lower back plates
    g=lambda *a:fullb([ba(suit,x,y) for x,y in a])
    for bone,poly in((dict(spine_02=.6,spine_03=.4),[(0,326),(18,326),(30,324),(46,336),(36,342),(21,354),(0,354)]),(dict(spine_01=.4,spine_02=.6),[(0,361),(21,361),(33,350),(48,343),(41,366),(33,368),(19,380),(0,380)]),(dict(spine_01=.9,spine_02=.1),[(0,387),(19,387),(33,374),(41,372),(39,392),(31,394),(20,408),(12,420),(0,420)])):
        q=P_('05 Back plates',bone,False);plate(q,suit,g(*poly),5.,wall=8,step=9,col='sand',smooth=.5)
    # chest: two halves
    q=P_('06 Chest',CHEST);c=lambda *a:[fa(chest,x,y) for x,y in a]
    plate(q,chest,c((4.5,249),(8,245),(50,225),(66,230),(86,241))+[sa(chest,814,243),sa(chest,809,262),sa(chest,812,296)]+c((97,297),(66,320),(50,314),(6,298),(4.5,294)),8.,wall=12,step=10,bev=2.6,col='rust',smooth=.6,h=lambda a,t:3.*float(ss(T(318),T(292),t))*float(ss(T(222),T(245),t))-3)
    q=P_('06 Sternum',CHEST,False);plate(q,chest,full(c((0,236),(11,236),(11,300),(0,300))),2.,wall=8,col='gr')
    solid(q,[(17,T(300),82),(31,T(313),76),(19,T(334),76),(-19,T(334),76),(-31,T(313),76),(-17,T(300),82),(13,T(303),103),(15,T(318),108),(12,T(331),99),(-12,T(331),99),(-15,T(318),108),(-13,T(303),103)],[(6,7,10,11),(7,8,9,10),(0,1,7,6),(1,2,8,7),(5,4,10,11),(4,3,9,10),(0,6,11,5),(2,3,9,8)],['gr','gd','gr','gd','gr','gd','gr','gd'],b=1.6,out=(0,T(317),70))
    q=P_('06 Sternum',CHEST);plate(q,chest,c((27,312),(35,309),(69,321),(67,331),(60,341),(29,325)),2.5,wall=9,col='gr')
    # collar bone piece
    q=P_('06 Collar bone',CHEST,False);solid(q,[(-40,T(212),44),(-17,T(221),58),(17,T(221),58),(40,T(212),44),(44,T(229),54),(20,T(243),74),(-20,T(243),74),(-44,T(229),54),(-39,T(214),14),(39,T(214),14)],[(1,2,5,6),(0,1,6,7),(2,3,4,5),(8,0,1,2,3,9)],['sand','sand','sand','sand+'],b=1.6,out=(0,T(250),0))
    # flank and back in one plate
    q=P_('07 Back',CHEST,False);b=lambda *a:[ba(chest,x,y) for x,y in a]
    half=b((0,232),(24,234),(40,212),(66,218),(86,227),(93,262))+[(1.72,T(292)),(1.60,T(303)),(1.35,T(303))]+c((98,300),(80,316),(68,322),(62,331),(65,344))+[sa(chest,826,356),sa(chest,790,364),sa(chest,765,362)]+b((84,363),(32,328),(20,316),(0,312))
    half[0]=(pi,T(232));half[-1]=(pi,T(312));plate(q,chest,half+[(2*pi-a,t) for a,t in half[::-1][1:-1]],6.5,wall=11,step=11,bev=2.6,col='rust',smooth=.6)
    a_=chest.ang(71,T(321),True);n_=chest.nrm(np.array(a_),T(321));o_=chest.at(np.array(a_),T(321))+n_*6.5;u_=nz(np.cross((0,1,0),n_));q=P_('07 Back bolt',CHEST);prism(q,[(math.cos(k*pi/4+.39)*8.6,math.sin(k*pi/4+.39)*8.6) for k in range(8)],(o_,u_,np.cross(n_,u_),n_),-3,2.6,'gd',b=.8);prism(q,[(0,-6.6),(6.6,0),(0,6.6),(-6.6,0)],(o_,u_,np.cross(n_,u_),n_),1,5,'gr',b=.9,scale=.7)
    # hexagon on the upper back and the grey step below
    q=P_('07 Back pack',CHEST,False);solid(q,[(-25,T(191),-52),(25,T(191),-52),(42,T(210),-58),(22,T(236),-70),(-22,T(236),-70),(-42,T(210),-58),(-23,T(194),-79),(23,T(194),-79),(38,T(210),-85),(20,T(229),-93),(-20,T(229),-93),(-38,T(210),-85)],[(6,7,8,9,10,11),(0,1,7,6),(1,2,8,7),(2,3,9,8),(3,4,10,9),(4,5,11,10),(5,0,6,11)],['rust','rust','rust','gd','gd','gd','rust'],b=1.8,out=(0,T(212),-60))
    solid(q,[(-22,T(317),-74),(22,T(317),-74),(27,T(324),-72),(16,T(338),-62),(-16,T(338),-62),(-27,T(324),-72),(-19,T(319),-86),(19,T(319),-86),(14,T(334),-79),(-14,T(334),-79)],[(6,7,8,9),(0,1,7,6),(1,2,7),(2,3,8,7),(3,4,9,8),(4,5,6,9),(5,0,6)],'gr',b=1.4,out=(0,T(326),-66))
    # shoulder straps
    arc=[(-83,240),(-74,216),(-60,201),(-38,193),(-6,193),(15,203),(31,219),(41,238)];inn=[(-68,240),(-60,222),(-48,212),(-30,206),(-6,206),(8,214),(20,226),(28,240)];q=P_('08 Strap',CHEST);n=len(arc)
    V=[(x,T(y+(3 if x>80 else 0)),z) for x in(61,91) for z,y in arc]+[(x,T(y),z) for x in(61,91) for z,y in inn];F=[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[(i,i+1,2*n+i+1,2*n+i) for i in range(n-1)]+[(n+i,n+i+1,3*n+i+1,3*n+i) for i in range(n-1)]+[(0,n,3*n,2*n),(n-1,2*n-1,4*n-1,3*n-1)];solid(q,V,F,'rust',b=2.2,out=(76,T(222),-15))
    for zz,yy,n_,w in((35,225,(0,.60,.80),1),(-80,224,(0,.50,-.87),-1)):            # light windows at both ends of the strap
        n_=nz(n_);u=np.array((1.,0,0));v=np.cross(n_,u)*(1 if n_[2]>0 else -1);v=v*np.sign(v[1]);o=np.array((76.,T(yy),zz))-n_*1.;q=P_('08 Strap light',CHEST);prism(q,[(-13,-6),(12,-6),(9,6),(-9,6)],(o,u,v,n_),0,2.4,'gdk',b=.8);prism(q,[(-10,-4),(9,-4),(6.5,4),(-6.5,4)],(o,u,v,n_),1,3.4,'glow',b=.7)
    # collar: an open ring
    q=P_('08 Collar',CHEST,False);A=np.array([-180,-158,-136,-114,-92,-70,-52,-38,38,52,70,92,114,136,158,180])*pi/180;top=lambda z:168+(z+46)*.44;V=[];R=[]
    def cr(a,k):
        s_,c_=math.sin(a),math.cos(a);r=(abs(s_)**2.4+abs(c_)**2.4)**(-1/2.4);wx,zf,zb=((55,52,-47),(63,56,-60),(47,44,-39),(54,48,-52))[k];z=c_*r*(zf if c_>0 else -zb);x=s_*r*wx;zt=c_*r*(52 if c_>0 else 47);return (x,T(top(zt)+(0 if k in(0,2) else (33 if c_<.2 else 33-6*c_))),z)
    for sg in(1,-1):
        aa=[a for a in A if a*sg>0];aa=sorted(aa,key=abs);m=len(aa);V=[cr(a,k) for k in(0,1,2,3) for a in aa];F=[];C=[];tone=['gr','gr','gr','br','br','rust','rust','rust']
        for i in range(m-1):F+=[(i,i+1,m+i+1,m+i),(i,i+1,2*m+i+1,2*m+i),(2*m+i,2*m+i+1,3*m+i+1,3*m+i)];C+=[tone[i],tone[i]+'+','gd']
        F+=[(0,m,3*m,2*m)];C+=['gr'];solid(q,V,F,C,b=1.8,out=(sg*47,T(205),0),flat=32)
    nk=Loft(rows([(180,-41,41,-38,30),(192,-41.5,41.5,-38,33),(205,-42,42,-38,37),(225,-47,47,-41,45)]),p=2.2);q=P_('08 Neck ribs','neck',False);tube(q,nk,[T(y) for y in np.linspace(186,226,12)],24,'dk',rib=lambda t:1.2*math.sin(t*1.25))
# ------------------------------------------------ belt, pouches, seat
def hips():
    zc=lambda a:440-13*(1-math.cos(a))/2
    q=P_('09 Belt','pelvis',False);aa=np.linspace(-pi,pi,33);poly=[(a,T(zc(a)-16.5)) for a in aa]+[(a,T(zc(a)+16.5)) for a in aa[::-1]];plate(q,belt,poly,4.5,wall=6,step=12,bev=1.6,col='gr',ring=True,smooth=.7)
    p=P_('09 Belt gear','pelvis')
    fr=lambda x,py,o=0.:(lambda a:(belt.at(a,T(py))+belt.nrm(a,T(py))*o,nz(np.cross((0,1,0),belt.nrm(a,T(py)))),np.array((0.,1,0)),belt.nrm(a,T(py))))(belt.ang(x,T(py)))
    prism(p,[(-9,-16),(8,-16),(10,-10),(10,10),(6,16),(-8,16),(-11,8),(-11,-10)],fr(43,441),0,12,'sand',b=2.,scale=.86)
    prism(p,[(-6,-11),(6,-11),(6,11),(-6,11)],fr(28,443),0,9,'gd',b=1.4,scale=.9)
    q=P_('09 Buckle','pelvis',False);solid(q,[(-20,T(430),88),(20,T(430),88),(32,T(440),86),(33,T(453),84),(17,T(471),80),(-17,T(471),80),(-33,T(453),84),(-32,T(440),86),(-15,T(433),106),(15,T(433),106),(22,T(441),110),(14,T(461),109),(-14,T(461),109),(-22,T(441),110),(13,T(469),98),(-13,T(469),98)],[(8,9,10,11,12,13),(0,1,9,8),(1,2,10,9),(2,3,4,14,11,10),(7,6,5,15,12,13),(0,7,13,8),(11,12,15,14),(14,15,5,4)],['sand','sand','sand','sand','sand','sand','gr','gd'],b=1.7,out=(0,T(450),88))
    q=P_('09 Belt rear','pelvis',False);solid(q,[(-25,T(407),-62),(25,T(407),-62),(35,T(415),-62),(38,T(438),-62),(21,T(459),-64),(-21,T(459),-64),(-38,T(438),-62),(-35,T(415),-62),(-20,T(411),-79),(20,T(411),-79),(30,T(436),-80),(17,T(453),-79),(-17,T(453),-79),(-30,T(436),-80)],[(8,9,10,11,12,13),(0,1,9,8),(1,2,3,10,9),(3,4,11,10),(4,5,12,11),(5,6,13,12),(6,7,0,8,13)],['rust','rust','rust','rust','gd','rust','rust'],b=1.9,out=(0,T(432),-66))
    p=P_('09 Pouch','pelvis');box=lambda x0,x1,y0,y1,z0,z1,c,b,cx=4.:solid(p,[(x0,T(y0),z0),(x0,T(y0),z1),(x0,T(y1),z1),(x0,T(y1),z0),(x1-cx,T(y0),z0+2),(x1-cx,T(y0),z1-2),(x1,T(y0+cx),z1-3),(x1,T(y1-cx),z1-3),(x1-cx,T(y1),z1-2),(x1-cx,T(y1),z0+2),(x1,T(y1-cx),z0+3),(x1,T(y0+cx),z0+3)],[(0,1,5,4),(4,5,6,11),(11,6,7,10),(10,7,8,9),(9,8,2,3),(1,2,8,7,6,5),(0,3,9,10,11,4)],c,b,out=(x0+3,T((y0+y1)/2),(z0+z1)/2))
    box(82,110,416,470,-58,40,'rust',2.);box(82,115,402,437,-62,45,'rust',2.4,6)
    solid(p,[(96,T(431),46),(96+5,T(426),46),(96,T(421),46),(91,T(426),46),(96,T(429),49),(99,T(426),49),(96,T(423),49),(93,T(426),49)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'gd',b=.7,out=(96,T(426),40))
    # seat and hip shell, olive
    q=P_('10 Hip shell','pelvis',False);f=lambda *a:[fa(hip,x,y) for x,y in a];b=lambda *a:[ba(hip,x,y) for x,y in a]
    half=[(0,T(452))]+f((60,452))+[(1.57,T(446)),(pi,T(436))]+[(pi,T(527))]+b((26,522),(46,508),(66,493),(82,474))+[(1.9,T(466)),(1.5,T(464))]+f((86,464),(58,475),(40,486),(27,502),(17,522),(0,527))
    top=half[:4];low=half[4:];ring_=top+[(2*pi-a,t) for a,t in top[::-1][1:]]+[(2*pi-a,t) for a,t in low[::-1]]+low[1:];plate(q,hip,ring_,4.,wall=8,step=11,bev=1.8,col='ol',ring=True,smooth=.7)
    q=P_('10 Crotch','pelvis',False);solid(q,[(-24,T(470),76),(24,T(470),76),(32,T(487),64),(24,T(508),56),(14,T(531),36),(-14,T(531),36),(-24,T(508),56),(-32,T(487),64),(-18,T(473),91),(18,T(473),91),(22,T(488),94),(16,T(500),90),(9,T(526),62),(-9,T(526),62),(-16,T(500),90),(-22,T(488),94)],[(8,9,10,15),(15,10,11,14),(14,11,12,13),(0,1,9,8),(1,2,10,9),(2,3,11,10),(3,4,12,11),(4,5,13,12),(5,6,14,13),(6,7,15,14),(7,0,8,15)],'rust',b=1.9,out=(0,T(495),60))
# ------------------------------------------------ legs (her left = right side of the front view)
leg=Loft(rows([(466,6,98,-52,70),(484,10,102,-50,70),(505,13,104,-47,68),(540,19,103,-42,64),(575,28,102,-36,56),(605,36,100,-34,48),(620,39,99,-37,46),(640,40,100,-41,44),(662,41,103,-42,44),(672,38,114,-48,46),(690,37,124,-52,46)]),p=2.2)
thigh=Loft(rows([(470,6,104,-50,72),(500,12,109,-50,73),(520,15,113,-49,73),(545,18,115,-47,70),(565,18,112,-44,66),(585,20,110,-41,61),(605,28,108,-36,54),(628,38,104,-32,46)]),p=2.6)
shin=Loft(rows([(640,32,122,-42,46),(655,33,125,-47,49),(680,30,133,-57,49),(705,29,141,-66,49),(730,30,149,-74,49),(752,33,155,-79,50),(775,37,159,-77,54),(800,42,160,-70,60),(815,44,160,-66,62)]),p=2.7)
def legs():
    p=P_('11 Leg suit','leg');rb=lambda t:1.9*math.sin((T(604)-t)*2*pi/9.6)*float(ss(T(597),T(606),t));ts=[T(y) for y in(470,482,494,506,520,535,550,566,582,594)]+[T(y) for y in np.arange(601,672,2.4)]+[T(678),T(688)];tube(p,leg,ts,24,'dk',rib=rb)
    f=lambda *a:[fa(thigh,x,y) for x,y in a];b=lambda *a:[(lambda q:(q[0] if q[0]>0 else q[0]+2*pi,q[1]))(ba(thigh,x,y)) for x,y in a]
    q=P_('12 Thigh plate','thigh_l');poly=[(-pi/2,T(586))]+f((26,572),(43,560),(43,517),(80,499),(87,487),(98,478))+[(1.45,T(474)),(1.75,T(474))]+b((98,478),(90,491),(84,509),(68,522),(31,533),(33,565),(24,578))+[(3*pi/2,T(586)),(3*pi/2,T(620))]+b((38,623),(46,606),(80,603),(88,617))+[(1.72,T(616)),(1.45,T(616))]+f((100,613),(93,598),(65,600),(57,626),(44,622))+[(-pi/2,T(620))]
    plate(q,thigh,poly,5.5,wall=15,step=11,bev=2.2,col='sand',ring=True,smooth=.65)
    q=P_('12 Thigh panel','thigh_l');s=lambda *a:[sa(thigh,x,y) for x,y in a];plate(q,thigh,s((812,480),(814,540),(808,558),(792,574),(772,574),(757,557),(755,480)),12.,wall=9,step=10,bev=4.,col='sand',smooth=.6)
    # knee cap
    q=P_('13 Knee cap',dict(calf_l=.55,thigh_l=.45));V=[(103,T(607),40),(98,T(606),57),(71,T(611),58),(65,T(615),42),(116,T(641),24),(107,T(643),68),(80,T(648),70),(59,T(651),26),(112,T(673),30),(107,T(674),54),(84,T(680),56),(78,T(677),32),(110,T(615),6),(60,T(618),8),(116,T(655),8),(62,T(658),8)]
    solid(q,V,[(0,1,2,3),(1,5,6,2),(0,4,5,1),(3,2,6,7),(5,9,10,6),(4,8,9,5),(7,6,10,11),(8,11,10,9),(12,14,8,4,0),(13,3,7,11,15)][:8],['sand+','sand','sand','sand','sand','sand','sand','sand'],b=1.9,out=(87,T(645),20))
    pass
    # shin
    tp=lambda a:np.interp((a%(2*pi))*57.2958,[0,18,42,62,118,140,162,190,214,238,298,322,346,360],[741,742,772,781,784,781,761,759,761,779,781,772,748,741]);bt=lambda a:np.interp((a%(2*pi))*57.2958,[0,18,46,66,116,142,164,190,212,240,296,320,346,360],[765,766,794,807,811,808,783,781,783,808,808,798,770,765])
    q=P_('14 Shin','calf_l');f=lambda *a:[fa(shin,x,y) for x,y in a];b=lambda *a:[(lambda q:(q[0] if q[0]>0 else q[0]+2*pi,q[1]))(ba(shin,x,y)) for x,y in a]
    poly=[(-pi/2,T(657))]+f((40,657),(57,657),(80,682),(108,676),(115,645))+[(1.25,T(642)),(1.75,T(645))]+b((112,647),(98,651),(90,665),(48,668),(40,657))+[(3*pi/2,T(657))]+[(a,T((tp(a)+bt(a))/2)) for a in[D(x) for x in(270,238,212,190,164,142,118,90,64,42,18,0,-14,-38,-62,-90)]]
    plate(q,shin,poly,5.,wall=10,step=13,bev=2.4,col='rust',ring=True,smooth=.7)
    q=P_('15 Ankle band','calf_l');aa=[D(x) for x in(-90,-62,-38,-14,0,18,42,62,90,118,140,162,190,214,238,270)];ab=[D(x) for x in(-90,-64,-40,-14,0,18,46,66,90,116,142,164,190,212,240,270)];plate(q,shin,[(a,T(tp(a))) for a in aa]+[(a,T(bt(a))) for a in ab[::-1]],11.,wall=12,step=13,bev=3.2,col='sand',ring=True,smooth=.55)
    q=P_('13 Knee light','calf_l');plate(q,shin,f((57,657),(80,682),(108,676),(115,650),(119,651),(111,681),(79,687.5),(53,659)),5.6,wall=4,step=9,bev=.8,col='glow')
    q=P_('14 Shin vent','calf_l');bb=lambda x,py:(lambda q:(q[0] if q[0]>0 else q[0]+2*pi,q[1]))(ba(shin,x,py));plate(q,shin,[bb(66,741),bb(86,741),bb(90,762),bb(62,762)],6.6,wall=5,col='gd')
    boots()
TOE=D(16);AN=np.array((99.,0,-12.));FW=np.array((math.sin(TOE),0,math.cos(TOE)));LT=np.array((math.cos(TOE),0,-math.sin(TOE)));foot=lambda l,py,s:AN+LT*l+FW*s+np.array((0,T(py),0))
def boots():
    q=P_('17 Sole','foot_l')
    def block(plan,y0,y1,col,b,scale=1.,bone=None,part=q):
        m=len(plan);c=np.mean(plan,0);V=[foot(l,y1,s) for l,s in plan]+[foot(c[0]+(l-c[0])*scale,y0 if np.isscalar(y0) else y0(l,s),c[1]+(s-c[1])*scale) for l,s in plan];solid(part,V,[list(range(m)),list(range(m,2*m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],[col+'d',col]+[col]*m,b,bone,out=foot(c[0],(y1+840)/2,c[1]))
    block([(-46,-52),(-34,-70),(-14,-75),(14,-75),(34,-70),(46,-52),(46,-26),(30,-6),(-30,-6),(-46,-26)],820,858,'so',2.6,.97,'foot_l')
    block([(-34,10),(34,10),(50,24),(55,58),(55,72),(-55,72),(-55,58),(-50,24)],834,858,'so',2.6,.98,'foot_l')
    tube(P_('16 Boot','foot'),Loft([(T(800),-40,40,-34,40),(T(775),-39,39,-34,40),(T(748),-37,37,-33,38)],(np.array((AN[0],0,AN[2])),LT,np.array((0,1.,0)),FW),p=2.3),[T(800),T(775),T(748)],20,'sand',capped=(0,1))
    block([(-55,72),(55,72),(54,102),(42,126),(26,136),(-26,136),(-42,126),(-54,102)],lambda l,s:834 if s<80 else (830 if s<110 else 823),858,'so',2.6,.97,'ball_l')
    q=P_('17 Sole hinge','foot_l')
    for sg in(1,-1):prism(q,[(-17,-14),(-6,-20),(8,-20),(18,-10),(20,6),(10,17),(-8,17),(-19,4)],(foot(sg*38,835,2),FW*sg,np.array((0,1.,0)),LT*sg),0,8,'gr',b=2.,scale=.82)
    solid(q,[foot(l,y,s) for s in(-10,16) for l,y in((-36,824),(36,824),(36,850),(-36,850))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'dk',b=1.5)
    up=[(-70,26,812,822),(-66,38,798,822),(-48,45,783,822),(-20,46,772,824),(8,46,762,834),(28,48,762,836),(48,50,766,836),(66,52,776,836),(82,52,789,836),(98,50,798,834),(112,44,804,832),(122,35,811,830),(127,22,819,830)]
    fr=(AN,LT,FW,np.array((0,1.,0)));L=Loft([(s,-w,w,T(b+14),T(t)) for s,w,t,b in up],fr,p=2.5,cz=18.);n=21;a=np.linspace(-1.75,1.75,n);p=P_('16 Boot','foot')
    ss_=[-70,-68,-62,-54,-44,-32,-20,-6,8,20,32,44,54,62,70,80,90,100,110,118,124,127];V=[];N=[]
    for s in ss_:V.append(L.at(a,np.full(n,s)));N.append(L.nrm(a,np.full(n,s)))
    F=[];C=[]
    for i in range(len(ss_)-1):
        for j in range(n-1):
            q_=[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j];c='rust' if ss_[i]<-20 else 'sand';F+=[(q_[0],q_[1],q_[2]),(q_[0],q_[2],q_[3])];C+=[c,c]
    V=np.concatenate(V);N=np.concatenate(N)
    for e,sg in((0,-1),(len(ss_)-1,1)):
        k=len(V);V=np.r_[V,[V[e*n:(e+1)*n].mean(0)]];N=np.r_[N,[FW*sg]];F+=[(k,e*n+j,e*n+j+1) for j in range(n-1)];C+=['rust']*(n-1)
    F=np.array(F);gn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(gn*N[F].sum(1)).sum(1)<0;F[fl]=F[fl][:,::-1];p.add(V,vnorm(V,F),F,C)
# ------------------------------------------------ arms
SHO=np.array((120.,T(245),-22.));ELB=np.array((170.,T(341),-22.));WRI=np.array((235.,T(425),-18.));FZ=np.array((0,0,1.))
def frame_(a,b):x=nz(b-a);l=nz(np.cross(x,FZ));l=l*np.sign(l[1]);return (a,l,x,nz(np.cross(l,x))*np.sign(np.cross(l,x)[2]))
UA=frame_(SHO,ELB);LA=frame_(ELB,WRI);UL=np.linalg.norm(ELB-SHO);LL=np.linalg.norm(WRI-ELB)
uarm=Loft([(28,-26,24,-31,31),(45,-28,27,-34,34),(65,-31,28,-36,36),(85,-32,27,-35,35),(105,-31,25,-32,32)],UA,p=2.5)
usuit=Loft([(-10,-26,24,-30,30),(20,-25,23,-28,28),(60,-24,22,-26,26),(86,-26,24,-26,26),(100,-25,23,-25,25),(125,-23,23,-24,24)],UA,p=2.2)
farm=Loft([(0,-33,28,-32,32),(15,-36,33,-36,36),(32,-36,36,-38,38),(50,-32,34,-37,37),(68,-28,31,-34,34),(85,-27,30,-32,32),(108,-26,29,-31,31)],LA,p=2.5)
fsuit=Loft([(-8,-20,20,-21,21),(12,-21,22,-23,23),(40,-24,25,-26,26),(88,-24,25,-27,27),(100,-22,23,-25,25),(108,-14,15,-20,20)],LA,p=2.2)
def lt(fr,x,py,zz=None):                                     # a front pixel (px-333, py) in the frame of the limb
    q=np.array((x,T(py),fr[0][2]))-fr[0];return q@fr[1],q@fr[2]
def af(L,x,py,back=False):l,t=lt(L.fr,x,py);return (L.ang(l,t,back),t)
def arms():
    p=P_('18 Arm suit','arm');rb=lambda t:1.7*math.sin(t*2*pi/8.)*float(ss(78,84,t));tube(p,usuit,[-6,10,28,45,62,76]+list(np.arange(82,125,2.)),20,'dk',rib=rb);tube(p,fsuit,[-4,6,16,28,45,70,88,98,107],20,'dk',capped=(0,1))
    # shoulder block: rows from the body outwards
    R=[]
    for x,tp,bt,d in((99,203,266,46),(103,201,270,49),(118,201,282,49),(137,203,272,46),(149,210,249,41),(169,225,243,28)):
        h=bt-tp;zc=-27;R.append([(x,T(y),zc+k*d) for k,y in((-.34,tp),(.34,tp),(.80,tp+.32*h),(1.,tp+.66*h),(.86,bt),(-.86,bt),(-1.,tp+.66*h),(-.80,tp+.32*h))])
    q=P_('19 Shoulder',dict(upperarm_l=.60,clavicle_l=.40));rings(q,R,lambda i,j:'dk' if i<0 or j==4 else ('gr' if (j==0 and i<3) else 'gr'),b=2.3,caps=(1,1),flat=7)
    # the lower outer guard
    V=[(147,T(247),-54),(147,T(247),0),(150,T(283),16),(150,T(293),2),(150,T(293),-56),(150,T(283),-70),(164,T(246),-48),(164,T(246),-6),(172,T(281),10),(170,T(291),-2),(170,T(291),-52),(172,T(281),-64)];solid(q,V,[(6,7,8,9,10,11),(0,1,7,6),(1,2,8,7),(2,3,9,8),(3,4,10,9),(4,5,11,10),(5,0,6,11)],'gr',b=2.,out=(150,T(270),-27))
    for sg,z in((1,21.5),(-1,-75.5)):
        q=P_('19 Bolt',dict(upperarm_l=.60,clavicle_l=.40));o=np.array((116,T(259),z-sg*1.5));n=nz((0,-.05,sg));prism(q,[(math.cos(k*pi/5)*8,math.sin(k*pi/5)*8) for k in range(10)],(o,np.array((1.,0,0)),np.cross(n,(1,0,0)),n),-3,4,'gr',b=1.2);prism(q,[(-6,-1.7),(6,-1.7),(6,1.7),(-6,1.7)],(o,nz((1,1,0)),nz(np.cross(n,nz((1,1,0)))),n),2,5.2,'gd',b=.5)
    # upper arm shell
    q=P_('20 Upper arm','upperarm_l');A=[(-pi/2,44),(-1.1,46),(-.4,40),(.3,33),(.9,33),(pi/2,34),(2.2,33),(2.8,33),(3.5,40),(4.2,46),(3*pi/2,44)];B=[(3*pi/2,110),(4.25,109),(4.0,100),(3.45,88),(2.75,85),(2.3,95),(pi/2,92),(.85,95),(.4,85),(-.3,88),(-.86,100),(-1.1,109),(-pi/2,110)];plate(q,uarm,A+B,4.5,wall=15,step=11,bev=2.,col='sand',ring=True,smooth=.6)
    u=lambda x,y,bk=False:af(uarm,x,y,bk);plate(q,uarm,[u(124,292),u(139,281),u(145,295),u(133,304)],7.,wall=5,bev=1.4,col='gr');plate(q,uarm,[(pi-a,t) for a,t in[u(124,292),u(139,281),u(145,295),u(133,304)]],7.,wall=5,bev=1.4,col='gr');plate(q,uarm,[(1.05,36),(2.1,36),(1.98,54),(1.17,54)],7.5,wall=5,bev=1.6,col='gr')
    # elbow pin and cap
    q=P_('21 Elbow',dict(upperarm_l=.5,lowerarm_l=.5));o=ELB;l=nz(UA[1]+LA[1]);ax=nz(UA[2]+LA[2])
    for sg in(1,-1):prism(q,[(math.cos(k*pi/4+.39)*8.5,math.sin(k*pi/4+.39)*10) for k in range(8)],(o+l*sg*14,FZ,ax,l*sg),0,17,'gd',b=2.,scale=.85)
    n=np.array((0,0,-1.));prism(q,[(-21,-14),(2,-30),(23,-15),(22,14),(5,28),(-21,20)],(o+n*14,l,ax,n),0,19,'gr',b=2.2,scale=.56)
    # forearm shell with its open front, grey inlay, light
    q=P_('22 Gauntlet','lowerarm_l');f=lambda x,y,bk=False:af(farm,x,y,bk)
    a1=[(-pi/2,4),(-1.15,6)]+[f(163,362),f(180,377),f(197,378),f(206,358)]+[f(196,342)]+[(1.2,2),(pi/2,-3),(1.9,2)];a2=[(pi-a,t) for a,t in[(1.2,2),f(196,342),f(206,358),f(197,378),f(180,377),f(163,362),(-1.15,6)]][1:]+[(3*pi/2,4)];plate(q,farm,a1+a2+[(3*pi/2,88)]+[(a,88) for a in(3.6,2.6,1.57,.5,-.5)]+[(-pi/2,88)],4.5,wall=18,step=11,bev=2.2,col='rust',ring=True,smooth=.6)
    plate(q,farm,[f(168,360),f(193,344),f(205,358),f(196,376),f(181,375)],1.5,wall=6,bev=1.5,col='gr');
    plate(q,farm,[(pi/2-.62,30),(pi/2-.50,-8),(pi/2-.2,-22),(pi/2+.2,-22),(pi/2+.50,-8),(pi/2+.62,30),(pi/2+.3,46),(pi/2-.3,46)],10.,wall=9,step=11,bev=3.,col='rust',smooth=.4,h=lambda a,t:2.5*float(ss(46,8,t))*float(ss(-24,0,t)))
    plate(q,farm,[(-pi/2-.6,26),(-pi/2-.45,-6),(-pi/2,-14),(-pi/2+.45,-6),(-pi/2+.6,26),(-pi/2+.25,44),(-pi/2-.25,44)],8.5,wall=8,step=11,bev=2.6,col='rust',smooth=.4)
    aa=np.linspace(-pi/2,3*pi/2,17);q=P_('23 Cuff','lowerarm_l');plate(q,farm,[(a,78-4.5*float(ss(.35,0,abs(((a-pi/2+pi)%(2*pi))-pi)-.45))) for a in aa]+[(a,101) for a in aa[::-1]],11.,wall=13,step=13,bev=3.,col='rust',ring=True,smooth=.6)
    hand()
# ------------------------------------------------ hand: along the forearm line, then a little steeper
HX=nz((57.,-T(425)+T(500),0));HX=nz((58,-74,0));HU=nz(np.cross(HX,FZ));HU=HU*np.sign(HU[1]);HF=FZ                    # along the fingers, back of the hand, thumb side
hp=lambda t,f,u:WRI+HX*t+HF*f+HU*u
#        root along, thumb side, height ; lengths ; radius
FI=dict(index=(43,21,1.5,(17.5,13,11.5),6.9),middle=(45,7,2.8,(19,14.5,12),7.1),ring=(43,-7,2.,(17.5,13.5,11.5),6.8),pinky=(39,-20,.0,(14.5,10.5,10),6.2),thumb=(11,22,-5,(18,15,13),7.6))
JT={}                                                       # joints of the fingers in the drawing
def fingers():
    for k,(t,f,u,L,r) in FI.items():
        p=hp(t,f,u)
        if k=='thumb':d=[nz(HX*.72+HF*.55-HU*.42),nz(HX*.88+HF*.28-HU*.38),nz(HX*.95+HF*.05-HU*.32)]
        else:
            s=dict(index=.06,middle=.01,ring=-.03,pinky=-.09)[k];d=[nz(HX+HF*s-HU*b) for b in(.08,.24,.42)]
        q=[p]
        for a,l in zip(d,L):q.append(q[-1]+a*l)
        JT[k]=q
fingers()
def hand():
    q=P_('24 Hand','hand_l');pl=Loft([(-4,-17,17,-10,9),(8,-22,22,-11,10),(22,-27,27,-12,11),(36,-28.5,29,-11.5,11),(45,-28,28.5,-9,9),(49,-26,26.5,-6,6)],(WRI,HF,HX,HU),p=2.8);tube(q,pl,[-4,4,12,20,28,36,42,46,49],22,'fg',capped=(1,1))
    hose(q,[hp(4,12,-4),hp(12,19,-6),hp(20,25,-8),JT['thumb'][1]-HF*2],lambda t:11-2.5*t,'fg',n=10,step=4,bone={'hand_l':1})
    # rust plate on the back of the hand with a grey tab
    g=lambda t,f,u:hp(t,f,u);V=[g(-2,-22,3),g(-2,22,3),g(18,30,3),g(47,29,1),g(47,-29,1),g(18,-30,3),g(1,-17,15),g(1,17,15),g(18,23,17),g(43,23,14),g(43,-23,14),g(18,-23,17)];p=P_('24 Hand plate','hand_l');solid(p,V,[(6,7,8,11),(8,9,10,11),(0,1,7,6),(1,2,8,7),(2,3,9,8),(3,4,10,9),(4,5,11,10),(5,0,6,11)],'rust',b=1.9,out=hp(22,0,0))
    solid(p,[g(0,-12,13),g(0,12,13),g(13,9,14),g(13,-9,14),g(2,-10,18),g(2,10,18),g(11,7,19),g(11,-7,19)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'gr',b=1.,out=hp(6,0,12))
    for k,j in JT.items():
        r=FI[k][4]
        for i in range(3):
            a,b=j[i],j[i+1];x=nz(b-a);l=np.linalg.norm(b-a);sd=nz(HF-x*(HF@x)) if k!='thumb' else nz(np.cross(x,nz(HU+HF*.6)));up=nz(np.cross(sd,x));up=up*np.sign(up@HU+1e-9);e=r*(1-.07*i);bn=f'{k}_0{i+1}_l'
            f_=P_('25 Fingers',bn);last=i==2
            w=[(-.16,.80),(-.06,.97),(.20,1.03),(.62,.97),(.88,.90),(.97,.72)] if not last else [(-.16,.80),(-.06,.97),(.25,1.02),(.62,.93),(.84,.78),(.96,.52),(1.02,.22)]
            Lf=Loft([(t*l,-e*q_,e*q_,-e*.92*q_-(1.1 if .1<t<.7 else 0),e*.86*q_) for t,q_ in w],(a,sd,x,up),p=2.7);tube(f_,Lf,[t*l for t,_ in w],10,'fg',capped=(1,1))
            if i:hose(f_,[a-sd*e*.86,a+sd*e*.86],e*.66,'dk',n=8,step=e*.6)
def build():
    PARTS.clear();trunk();hips();legs();arms();return PARTS
if __name__=='__main__':
    P=build();n=0
    for p in P:V,N,F,C,B=p.done();n+=len(F)*(2 if p.mirror else 1);print('%-18s %5d tris  x %4.0f..%4.0f y %4.0f..%4.0f z %4.0f..%4.0f'%(p.name,len(F),V[:,0].min(),V[:,0].max(),G0-V[:,1].max(),G0-V[:,1].min(),V[:,2].min(),V[:,2].max()),'NaN' if not np.isfinite(V).all() or not np.isfinite(N).all() else '')
    print('triangles',n)
