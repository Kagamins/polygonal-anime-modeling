"""head_oc.py: the oracle's head: his face (moves), dark helmet with teal frame and ridge, glowing crescent, crown rings, ear discs, monocle with chain and clear lens"""
from plates import *;import jk,json,cv2;import body_oc as bj;from body_oc import Q,sy,ro,P3,fA,bA,sA,iA,TT,neg
R='../face/n_oracle/';q0=json.load(open('place.json'));EE=74.;ZF=39.*Q
def warp(v):v=v.copy();z=v[:,2];v[:,2]=np.where(z<-.5,-.5+(z+.5)*.82,z);y=v[:,1];v[:,1]=np.where(y>1.15,1.15+(y-1.15)*.75,y);return v*EE+np.array((0,TT(206),ZF))
def dense(R,n=26):
    from scipy.interpolate import PchipInterpolator as PC
    R=np.array(R,float);u=np.sqrt(R[:,0]-R[0,0]+.6);f=PC(u,R[:,1:]);v=np.linspace(u[0],u[-1],n);return [(float(q*q-.6+R[0,0]),*[float(z) for z in f(q)]) for q in v]
HE=Loft(sy(dense([(84.6,6,-4,8),(87.6,22,-19,27),(92.4,31,-28.6,38),(100,40,-38,49),(110,46.6,-45,56.6),(120,50.4,-50.4,61),(135,52.8,-53.6,64),(150,52.4,-51.4,64.6),(162,50.8,-47,63),(175,47.4,-41,58),(188,40,-34.6,51),(200,31,-29,44)])),p=2.1)
def ANG(z,y):return sA(HE,(z,y))[0][0]
def low(q):
    a=abs(q if q<=pi else q-2*pi);f=lambda x,y:fA(HE,(x,y))[0][0];K_=[(0,161),(f(8,156),156),(f(20,149),149),(f(33,141.4),141.4),(ANG(26,146),146),(ANG(18,160),168),(ANG(14,190),196),(ANG(0,196),196),(ANG(-16,190),192),(pi-.75,190),(pi-.40,197),(pi-.22,197),(pi-.12,190),(pi,190)];return Q*float(np.interp(a,[k[0] for k in K_],[k[1] for k in K_]))
def skin(k,out='mat_face.png'):
    a=cv2.imread(R+'face.png').astype(np.float32);cv2.imwrite(out,np.clip(a*np.array((.95,.965,.99)),0,255).astype(np.uint8))
def eyes(out='mat_eyes.png'):
    """pale silver-violet irises with a dark pupil"""
    a=cv2.imread(R+'eyes.png').astype(np.float32);H_,W=a.shape[:2];x0,x1,y0,y1=int(W*.25),int(W*.5),0,int(H_*.5);t=a[y0:y1,x0:x1];g=t.mean(2);yy=np.linspace(0,1,t.shape[0])[:,None];r=[0,30,55,95,140,200,235];c=np.stack([np.interp(g,r,v) for v in((26,34,74,128,176,214,250),(20,26,58,104,150,196,250),(22,28,60,108,156,204,250))],2);k=np.clip((.42-yy)/.25,0,1)[...,None]*(g[...,None]<200);c=c*(1-.45*k)+np.array((62,42,46.))*.45*k;a[y0:y1,x0:x1]=c;cv2.imwrite(out,np.clip(a,0,255).astype(np.uint8))
def face_():
    fc=face(R,q0,warp);p=fc['01 Skull'];V=p['V'];y=(T(0)-V[:,1])/Q;z=V[:,2]/Q;k=np.maximum(np.maximum(ss(204.6,207.4,y),ss(200,204.6,y)*ss(38,28,z)),ss(188,194,y)*ss(18,10,z))[:,None];U=V*(1-k)+(np.array((0,0,2.))+(V-np.array((0,0,2.)))*np.array((.62,1,.58)))*k;U[:,1]=V[:,1];p['V']=U
    for n,p in fc.items():tag={'01 Skull':'skin','01 Eyes and mouth':'whi','01 Gaze':'sil'}.get(n,'lash');HP(n,'head',False).raw(p['V'],p['N'],p['F'],[tag]*len(p['F']),p['S'],p['uv'],p['uv2'],p['mat'],(p['b'],p['w']))
    return fc
def ridge(q,L_,w,h,c,b=1.8):
    """a raised bar along the middle of the helmet, from the brow over the crown to the nape; L_ = (z, y), w = half width, h = height"""
    p=np.array([(z*Q,T(y*Q)) for z,y in L_]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=22;u=np.linspace(0,l[-1],n);p=np.stack([PI(l,p[:,k])(u) for k in(0,1)],1);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];N=np.c_[t[:,1],-t[:,0]];c0=np.array((4*Q,T(120*Q)));N*=np.sign(((p-c0)*N).sum(1))[:,None];v=u/l[-1];R_=[]
    for i in range(n):
        W=float(np.interp(v[i],*w))*Q;H_=float(np.interp(v[i],*h))*Q;f=lambda x,k:np.array((x,p[i,1]+N[i,1]*k,p[i,0]+N[i,0]*k));R_.append([f(W,-5),f(W*.96,H_*.62),f(W*.74,H_),f(-W*.74,H_),f(-W*.96,H_*.62),f(-W,-5)])
    rings(q,R_,c,b=b,flat=26)
def helmet():
    s=hairshell('02 Shell',HE,low,84.9*Q,n=72,wave=0.,span=20*Q,floor=100*Q,col=('nvc','nv2'),cen=(0,T(140*Q),6.),U=[0,.03,.07,.12,.18,.25,.34,.45,.57,.70,.85,1.]);s.B=['head']*len(s.B)
    q=P_('02 Crown ridge','head',False);ridge(q,[(64,133),(61.6,120),(56.6,109),(49,99.6),(38,92),(27,87.4),(12,84.4),(2,84.4),(-10,86),(-20,88.4),(-29,92.6),(-38,100),(-45,110),(-50,121),(-53.4,134),(-53.6,140)],([0,.2,.45,.6,1],[8.4,11,13,13,10]),([0,.06,.4,.93,1],[1.6,3.4,3.6,3.2,1.2]),lambda i,j:'nav' if i>=20 else 'te2' if j in(1,3) else 'tea')
    # teal frame round the face: peak over the temple, brow edge running to the point between the eyes, cheek guard
    q=P_('02 Frame','head');L=HE;P=fA(L,(1.4,161.6),(10,155),(21.6,148.4),(33.6,141))+sA(L,(27,146),(20.6,153),(19.4,166),(22.6,184),(29,198),(14,200),(2,193),(-2,176),(-2,150),(0,142),(16,128))+fA(L,(35,116.4),(20,136.6),(5,157));plate(q,L,P,3.6,wall=8,step=8,bev=2.4,col='tea',smooth=.7)
    plate(q,L,sA(L,(24,122.6),(8,136))+fA(L,(46.6,131),(37.4,118.4)),4.6,wall=4,step=8,bev=1.2,col='teh',smooth=.7) if 0 else None
    q=P_('02 Nape guard','head',False);plate(q,L,fullb(bA(L,(0,174),(14,175),(18,190.6),(0,190.6))),2.6,wall=6,step=9,bev=2.,col='tea',smooth=.7)
def ears():
    q=P_('03 Temple','head');ax=nz((1.,0,.02));o=P3(45,163,-10);c=lambda R_,cl,k=30,b=1.6:can(q,o,ax,[(h*Q,r*Q) for h,r in R_],cl,k,b);c([(-6,21),(7.6,21),(13.6,17.4),(15.4,15)],'cha',32,2.2);c([(14,14.4),(14.8,13.6),(13.4,12.2)],'ch2',28,.6);c([(12,10.4),(16.8,9.6),(18.4,7.2)],'red',24,1.);c([(18,6.4),(18.6,5.6)],'rdd',20,.4)
def crest():
    """the crescent moon on his brow"""
    q=P_('04 Lunar crest','head',False);o=[(3,90),(-7,91),(-16.6,96),(-23.4,104.6),(-26.4,116),(-24.6,127.4),(-17.6,136.6),(-7.6,142),(3,143),(13,139.6),(21,132.6),(25.4,123.6),(26,116),(24.4,108.4)];i=[(1,92.4),(-7.4,97.6),(-12.4,106),(-13.4,115.6),(-9.6,124.4),(-2,129.8),(6.4,131),(14.4,128),(20.4,121.4),(23.6,113.4)]
    m=22;rs=lambda A:(lambda l:np.stack([np.interp(np.linspace(0,l[-1],m),l,A[:,k]) for k in(0,1)],1))(np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]);U=rs(np.array(o,float));W=rs(np.array([o[0]]+i+[o[-1]],float));W[0]=U[0]+nz(np.r_[W[1]-U[1],0])[:2]*.7;W[-1]=U[-1]+nz(np.r_[W[-2]-U[-2],0])[:2]*.7;z=lambda x,y,k:64+(y-116)*.20-(x/26.)**2*4+k;S=[]
    for k in range(m):
        a,c=U[k],W[k];d=a*.45+c*.55;h=4.2*min(1,np.linalg.norm(a-c)/9.)+.8;S.append([P3(*(a*.97+d*.03),z(*a,-h*.6)),P3(*a,z(*a,h*.3)),P3(*d,z(*d,h)),P3(*c,z(*c,h*.3)),P3(*(c*.97+d*.03),z(*c,-h*.6))])
    rings(q,S,lambda i,j:'goh' if j in(1,2) else 'gold',b=0,flat=24);boxz(q,[(x*Q,y*Q) for x,y in((-20,112),(-13,112),(-9,124),(2,131),(2,139),(-12,135),(-20,124))],54*Q,64*Q,'gol2',1.)
def crown():
    q=P_('05 Crown ring','head',False);g=np.linspace(-.42,pi+.42,40);hose(q,[P3(56*math.cos(a),123.6-55.4*math.sin(a),1.+.8*math.sin(a)) for a in g],lambda t:5.,'gold',n=10,step=7.)
    hose(q,[P3(0,84,1.8),P3(0,76,1.8),P3(0,69,1.8)],lambda t:4.6,'gold',n=10,step=6);o=P3(0,63.6,1.8);jk_=[(-5.4,6.),(-1.,8.6),(3.4,7.4),(6.4,3.4)];can(q,o,(0,1.,0),jk_,'gold',16,1.)
    hose(q,[P3(52.6*math.cos(a),109+22.6*math.sin(a),-20+22.*math.sin(a)) for a in np.linspace(0,2*pi,48)],lambda t:3.7,'gold',n=8,step=7.)
def monocle(fc):
    q=P_('06 Monocle','head',False);c=P3(-21.4,158.4,44.6);n=nz((-.30,.02,.95));u=nz(np.cross((0,1.,0),n));v=np.cross(n,u);r=lambda g,k,h:c+(u*math.cos(g)*1.+v*math.sin(g)*1.04)*k*Q+n*h;k=36;rings(q,[[r(2*pi*j/k,rr,h) for j in range(k)] for rr,h in((12.4,-1.6),(12.4,1.6),(13.2,2.8),(14.8,2.8),(15.6,1.2),(15.6,-1.6),(12.4,-1.6))],lambda i,j:'gold',b=0,caps=(0,0),flat=60)
    can(q,c-u*15.8*Q-v*7*Q,n,[(-2,2.6),(2,2.6),(3.2,1.8)],'gold',12,.6);hose(q,[c-u*15.8*Q-v*8*Q,P3(-34.6,171,37),P3(-35.4,180,33),P3(-33.6,190,30),P3(-28.6,197,29),P3(-22,200,27)],lambda t:1.25,'gol2',n=6,step=6)
    m=30;V=[c+n*1.8]+[r(2*pi*j/m,12.8,.2) for j in range(m)];V=np.array(V);F=np.array([(0,1+j,1+(j+1)%m) for j in range(m)]);N=np.tile(n,(m+1,1));g=np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])
    if g@n<0:F=F[:,::-1]
    uv=np.array([(.75,.25)]+[(.75+.24*math.cos(2*pi*j/m),.25-.24*math.sin(2*pi*j/m)) for j in range(m)]);HP('01 Monocle lens','head',False).raw(V,N,F,['gls']*len(F),{},uv.astype(np.float32),None,'mat_lens')
def build(P=None):
    fc=face_();helmet();ears();crest();crown();monocle(fc);return jk.PARTS
