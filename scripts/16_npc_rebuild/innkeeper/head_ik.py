"""head_ik.py: the innkeeper's head: her face (moves), side-parted brown hair with a low rolled chignon, flight cap with gold piping, headset with boom at her left ear"""
from plates import *;import jk,json,cv2;import body_ik as bj;from body_ik import sy,ro,P3,SF,IF,neg
R='../face/n_innkeeper/';q0=json.load(open('place.json'));EE=59.6;ZF=48.
def warp(v):v=v.copy();z=v[:,2];v[:,2]=np.where(z<-.5,-.5+(z+.5)*.82,z);y=v[:,1];v[:,1]=np.where(y>1.15,1.15+(y-1.15)*.75,y);return v*EE+np.array((0,T(220.6),ZF))
def dense(R,n=26):
    from scipy.interpolate import PchipInterpolator as PC
    R=np.array(R,float);u=np.sqrt(R[:,0]-R[0,0]+.6);f=PC(u,R[:,1:]);v=np.linspace(u[0],u[-1],n);return [(float(q*q-.6+R[0,0]),*[float(z) for z in f(q)]) for q in v]
HL=Loft(sy(dense([(60,20,-34,24),(70,36,-48,40),(82,47,-57,51),(96,53,-63,56.4),(110,59,-67,58.6),(124,62.6,-69,59),(138,64.4,-69,57),(152,63.4,-67,53),(166,59.6,-63,46),(180,53,-58,38),(196,45,-50,26)])),p=2.12)
CL=Loft(sy([(48,40,-50,42),(62,48.5,-59,51),(76,51,-64,56),(92,54,-68,60.4),(104,56,-70,63),(118,57,-71,64)]),p=2.1)
DM=Loft(sy([(50.6,6,-14,8),(52.6,20,-32,20),(56,31,-45,31),(60,39,-54,40),(64,46.4,-59,47),(70,48.4,-61,50),(80,50,-62,53),(94,51,-65,57),(108,53,-67,60)]),p=2.1)
def low(q):
    a=abs(q if q<=pi else q-2*pi);return float(np.interp(a,[0,.70,.84,.96,1.10,1.28,1.45,1.62,1.80,2.05,2.4,2.8,pi],[100,102,118,146,167,163,152,154,170,188,193,194,194]))
def skin(k,out='mat_face.png'):
    a=cv2.imread(R+'face.png').astype(np.float32);cv2.imwrite(out,np.clip(a*np.array((.95,.965,.99)),0,255).astype(np.uint8))
def eyes(out='mat_eyes.png'):
    """brown irises: the grey iris of the shared eye sheet recoloured by its own light and dark, highlight and pupil kept"""
    a=cv2.imread(R+'eyes.png').astype(np.float32);H_,W=a.shape[:2];x0,x1,y0,y1=int(W*.25),int(W*.5),0,int(H_*.5);t=a[y0:y1,x0:x1];g=t.mean(2);yy=np.linspace(0,1,t.shape[0])[:,None];r=[0,30,55,95,140,200,235];c=np.stack([np.interp(g,r,v) for v in((22,24,30,50,84,140,250),(20,22,40,74,118,172,250),(28,34,62,106,158,206,250))],2);k=np.clip((.42-yy)/.25,0,1)[...,None]*(g[...,None]<200);c=c*(1-.50*k)+np.array((26,26,46.))*.50*k;a[y0:y1,x0:x1]=c;cv2.imwrite(out,np.clip(a,0,255).astype(np.uint8))
def face_():
    fc=face(R,q0,warp,rest={'Smile':(.16,.16)});p=fc['01 Skull'];V=p['V'];y=(T(0)-V[:,1]);k=np.maximum(np.maximum(ss(219,222.5,y),ss(214.5,219,y)*ss(49,37,V[:,2])),ss(200,206,y)*ss(22,12,V[:,2]))[:,None];p['V']=V*(1-k)+(np.array((0,0,-3.))+(V-np.array((0,0,-3.)))*np.array((.66,1,.60)))*k;p['V'][:,1]=V[:,1]
    p=fc['01 Lid line'];p['V']=p['V']+np.array((0,0,.8))*ss(24,15,np.abs(p['V'][:,0]))[:,None]
    for n,p in fc.items():tag={'01 Skull':'skin','01 Eyes and mouth':'whi','01 Gaze':'gol2'}.get(n,'lash');HP(n,'head',False).raw(p['V'],p['N'],p['F'],[tag]*len(p['F']),p['S'],p['uv'],p['uv2'],p['mat'],(p['b'],p['w']))
    return fc
def hair():
    s=hairshell('02 Hair mass',HL,low,60.6,n=60,wave=.7,span=34,floor=86,cen=(0,T(130),-8.),U=[0,.08,.18,.28,.40,.52,.64,.76,.88,1.]);s.B=['head']*len(s.B)
    q=P_('05 Parting','head',False);L=HL;k_=lambda y0,y1,d:(lambda a,t:-d*(1-float(ss(y0,y1,G0-t))))
    lf=fa(L,(-24.4,92),(-24,110),(-29.6,118),(-36.6,128),(-42,140),(-43.6,152),(-42.4,163),(-41.6,174.6),(-47.6,163),(-53,149))+neg(SF(L,(34,140),(18,118),(4,100),(0,90)))+fa(L,(-44,86));plate(q,L,lf,1.8,wall=5,step=6,bev=2.,col='hair',smooth=.86)
    P=fa(L,(-24.6,92),(-23.8,110),(-17.6,121),(-8,132.6),(2,142),(12.8,151.6),(6.6,142),(1.6,133.4),(-2.4,126),(6,133.4),(16,138.6),(30,143.4),(43.6,150),(48.6,156.6),(53.4,161),(57.6,148))+SF(L,(18,140),(6,118),(-2,100),(-4,90))+fa(L,(44,86),(10,88));plate(q,L,P,3.,wall=6,step=6,bev=2.4,col='hair',smooth=.88,h=lambda a,t:6.*float(ss(138,152,G0-t))*float(ss(.75,.45,abs(a))))
    S=fa(L,(-24.4,98),(-23.6,110),(-17,121.6),(-7.8,133.4),(2,143.4),(9,150),(16,155),(11.4,145),(6,136),(1.4,127),(-2.6,119),(-6,112),(-9,100));plate(q,L,S,4.6,wall=5,step=3.6,bev=.6,col='hair',smooth=.9,h=lambda a,t:9.*float(ss(136,156,G0-t)))
    # the low chignon: two rolls laid over each other at the nape
    q=P_('03 Nape','head',False)
    for g,dy,dz in((1,0,0),(-1,2.4,-3.)):
        hose(q,[P3(g*47,186,-20),P3(g*50.6,195,-32),P3(g*43,204+dy,-46+dz),P3(g*24,208+dy,-57+dz),P3(-g*2,208+dy,-61+dz),P3(-g*22,204+dy,-55+dz),P3(-g*33,197,-44)],lambda t:float(np.interp(t,[0,.12,.3,.55,.8,1],[6,12.6,16.4,17.4,12,4])),'hair',n=16,step=5)
def ear():
    """her right ear, free under the hair (the left one is under the headset): rim, bowl and lobe"""
    q=P_('04 Ear','head',False);o=P3(-45.6,0,1.);w=nz((-.80,0,-.60));n=nz((-.60,0,.80));p=lambda a,y,k:np.array((o[0],0,o[2]))+w*a+np.array((0,T(y),0))+n*k
    O=[(-3,163),(2,155.6),(10,152.6),(17.6,155),(21.6,162),(20.4,171),(15,179.6),(8.4,187),(2,187.6),(-3,182)];slab(q,[p(a,y,3.4+.10*a) for a,y in O],[p(a,y,-3.) for a,y in O],'skn',b=2.6)
    hose(q,[p(1,166,3),p(2.4,159,4.6),p(9.6,155.4,5.8),p(16.4,157.6,6.4),p(18.6,163,6.4),p(17.4,170.4,6.),p(12.6,178,5.)],lambda t:2.2-.5*t,'skn',n=8,step=4);I=[(3.4,164),(8.6,160.4),(13.4,163),(12.6,170.6),(7.6,176.6),(3.6,175)];slab(q,[p(a,y,5.) for a,y in I],[p(a,y,1.) for a,y in I],'skd',b=.8)
def cap():
    q=P_('06 Flight cap','head',False);tube(q,DM,[T(y) for y in(51,53.4,57,61.6,68,78,90,104)],34,'blu',capped=(1,1));L=CL
    back=SF(L,(11,62),(-10,61),(-40,63.6))+ba(L,(30,65.4),(0,67));bot=ba(L,(0,101),(30,100))+SF(L,(-40,97),(0,95),(30,98))
    a=fa(L,(-7,112.8),(-8,100),(-6,91),(2.4,89),(12,83.4),(28.7,74),(42,65.4))+back+bot+fa(L,(46,100.6),(27,107),(8,112.4));plate(q,L,neg(a),1.2,wall=5,step=9,bev=1.8,col='blu',smooth=.75)
    b=fa(L,(-14.4,111.6),(-9,99.4),(-2.5,90),(5,84.6),(17.5,77.6),(33,69.6),(44,64.4))+back+bot+fa(L,(46,100.6),(25.5,108),(6,113.8));plate(q,L,b,3.6,wall=6,step=9,bev=1.8,col='blu',smooth=.75)
    q=P_('07 Piping','head',False);bk=SF(L,(11,64.4),(-10,63.2),(-40,65.8))+ba(L,(30,67.6),(0,69.2))
    one(q,L,neg(fa(L,(3,91),(12,85.4),(28.7,76),(42,67.6))+bk),4.4,2.8,'gold',st=8,wall=4,bev=1.2);one(q,L,fa(L,(-12.6,111.6),(-7.4,100),(-.8,91.4),(6.4,86.4),(18.4,79.6),(33.4,71.8),(43.6,66.8))+bk,4.4,5.2,'gold',st=8,wall=5,bev=1.2)
    plate(q,L,fa(L,(22,91.4),(30.6,89.4),(42,84),(51.4,79))+SF(L,(-6,74.6),(-6,79))+fa(L,(51.6,83),(42,88.4),(33,92.8),(30.6,97.6),(23.8,99.2)),4.7,wall=3,step=6,bev=.9,col='cya',smooth=.7)
def headset():
    q=P_('08 Receiver','head',False);ax=nz((1.,0,.22));o=np.array((50.,T(165),-3.));u=nz(np.cross((0,1.,0),ax));v=np.cross(ax,u)
    can(q,o,ax,[(-10,17),(2,20.4),(9,20.6),(15,16)],'cup',24,2.);can(q,o,ax,[(-4,22.4),(3,23),(4.6,21.6)],'gun',24,1.2);can(q,o,ax,[(13.4,12.4),(16.6,11.4),(18.2,7)],'cya',20,.6)
    f=lambda a,b,h:o+u*a+T(0)*0+np.array((0,1.,0))*b+ax*h
    # antenna
    slab(q,[f(-4,12,17),f(5,12,17),f(4,24,19),f(1.6,55,23.4),f(-.9,55,23.4),f(-3.4,24,19)],[f(-4,12,9),f(5,12,9),f(4,24,12),f(1.6,55,20.4),f(-.9,55,20.4),f(-3.4,24,12)],'le2',b=1.1)
    slab(q,[f(-8,7,17),f(9,7,17),f(6.6,21,19),f(-5.6,21,19)],[f(-8,7,3),f(9,7,3),f(6.6,21,7),f(-5.6,21,7)],'cup',b=1.8)
    # boom and its microphone
    hose(q,[f(6,-9,8),P3(55,178,20),P3(50.6,187,33),P3(42,195,46),P3(31,200.6,56.6)],lambda t:3.-.7*t,'leg',n=10,step=4.4);hose(q,[P3(35,199,53.6),P3(30.6,201,57),P3(25,203,61),P3(20.6,204,64)],lambda t:[3.4,5.,5.2,3.2][min(3,int(round(t*3)))],'tea',n=12,step=2.4)
def build(P=None):
    face_();hair();ear();cap();headset();return jk.PARTS
