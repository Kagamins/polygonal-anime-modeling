"""head_jef.py: Jef's head in the pixels of his drawing: the clean face (redo/build.py, numbers "jef" in cast.py), resting in his grin, beard and moustache as own meshes that follow every expression, hair, ear pieces, head band, glasses"""
from jk import *;import jk,json,cv2
import body_jef as bj;from body_jef import T,S,rows
from hv import load,R
from scipy.spatial import cKDTree
from look import ras
q0=json.load(open('work/jef/place.json'));EE=66.5;HD='head'
GRIN={'Smile':.95,'MouthWide':.78}
def warp(v):
    """head of the clean mesh -> the drawing: shorter skull, back of the head where his is"""
    v=v.copy();y,z=v[:,1],v[:,2];v[:,1]=np.where(y>1.05,1.05+(y-1.05)*.79,y);k=ss(.15,.6,y);b=np.where(z<-.45,-.45+(z+.45)*.80,z);v[:,2]=z*(1-k)+b*k-.035*ss(1.0,1.3,y)*(z>-.6);return v*EE+np.array((0,T(197),56.))
def face():
    O=load();out={}
    for n,p in O.items():
        v=(p['v']-[q0['x0'],q0['chin'],q0['z']])/q0['e'];s={a:d/q0['e'] for a,d in p['s'].items()};r=v.copy()
        for a,w in GRIN.items():
            if a in s:r=r+w*s[a]
        S_={}
        for a,d in s.items():
            w=dict(Smile=.35,MouthWide=.45).get(a,1.);t=r+d*w
            if a in('Frown','Resolve','Doubt','Surprise'):                      # a stern face closes the grin again
                back=sum(w_*s[g] for g,w_ in GRIN.items() if g in s) if any(g in s for g in GRIN) else 0;t=r+d-(back*dict(Frown=1.,Resolve=1.,Doubt=.8,Surprise=.2)[a] if n!='01 Brows' else 0)
            S_[a]=t
        V=warp(r);out[n]=dict(V=V,N=p['n'],F=p['f'],uv=p['uv'],uv2=p['uv2'],mat=p['mat'],S={a:warp(t)-V for a,t in S_.items()},b=p['b'],w=p['w'])
    e=out['01 Eyes and mouth'];tx=cv2.imread(R+'eyes.png');h,w=tx.shape[:2];c=tx[np.clip((e['uv'][:,1]*h).astype(int),0,h-1),np.clip((e['uv'][:,0]*w).astype(int),0,w-1)].astype(int);tee=(np.abs(c-[247,249,252]).max(1)<4)&(e['V'][:,1]<T(152));e['V'][tee,2]-=5
    xs=np.linspace(-15.5,15.5,13);ys=np.array([160.6,164.5,168.5,172.5]);gx,gy=np.meshgrid(xs,ys);z_=65.4-(np.abs(gx)/14)**2.2*6.2-(gy-160.6)*.09;g=np.c_[gx.ravel(),T(gy.ravel()+(np.abs(gx.ravel())/15.5)**2*-1.6),z_.ravel()];m=len(e['V']);q4=[(r*13+c_,(r+1)*13+c_,(r+1)*13+c_+1,r*13+c_+1) for r in range(3) for c_ in range(12)];tf=np.array([t for q in q4 for t in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]);tu=np.array((.5625,.51953125));k0=e['V'][tee].mean(0)
    e['F']=np.r_[e['F'],tf+m];e['V']=np.r_[e['V'],g];e['N']=np.r_[e['N'],np.tile((0,0,1.),(len(g),1))];e['uv']=np.r_[e['uv'],np.tile(tu,(len(g),1))].astype(np.float32);e['b']=np.r_[e['b'],np.tile(e['b'][:1],(len(g),1))];e['w']=np.r_[e['w'],np.tile((1.,0,0,0),(len(g),1))];e['S']={a:np.r_[d,np.zeros((len(g),3))+((0,0,-3.) if a in('Frown','Resolve','Focus') else 0)] for a,d in e['S'].items()}
    k=out['01 Skull'];t=ss(178,190,G0-k['V'][:,1])*(k['V'][:,2]<40);k['V'][:,0]*=1-.13*t;k['V'][:,2]+=(-3-k['V'][:,2])*.13*t;k['N']=nrm(k);return out
def nrm(k):
    V=np.round(k['V'],2);_,i=np.unique(V,axis=0,return_inverse=True);i=i.ravel();u=np.zeros((i.max()+1,3));np.add.at(u,i,k['V']);u/=np.bincount(i)[:,None];return vnorm(u,i[k['F']])[i]
class HP(Part):
    def raw(s,V,N,F,C,S=None,uv=None,uv2=None,mat=None,W=None):s.add(V,N,F,C);s.S=S or {};s.uv=uv;s.uv2=uv2;s.mat=mat;s.W=W;return s
class Skin:
    def __init__(s,k):
        s.k=k;V,F=k['V'],k['F'];front=(k['N'][F].mean(1)[:,2]>.0);s.g=ras(np.c_[V[:,0]*4+260,(T(60)-V[:,1])*4,V[:,2]],F[front],520,640)[1];s.t=cKDTree(V)
    def z(s,x,py):return s.g[np.clip(((np.asarray(py)-60)*4).astype(int),0,639),np.clip((np.asarray(x)*4+260).astype(int),0,519)]
    def move(s,p):
        d,i=s.t.query(p,k=5);w=1/(d+.4)**2;w/=w.sum(1,keepdims=True);return {a:(q[i]*w[...,None]).sum(1) for a,q in s.k['S'].items()}
def patch(name,sk,poly,lift,thick,col,mirror=True,step=2.2,round_=4.):
    """a closed little shape lying on the skin, outline in front pixels (x from the middle, py)"""
    pg=Polygon(poly).buffer(.6).buffer(-.6);B=np.array(pg.exterior.coords)[:-1];n=[];
    for a,b in zip(B,np.roll(B,-1,0)):
        m=max(1,int(round(np.linalg.norm(b-a)/step)));n+=[a+(b-a)*i/m for i in range(m)]
    B=np.array(n);m=len(B);x0,y0,x1,y1=pg.bounds;pts=[(x,y) for i,y in enumerate(np.arange(y0+.9,y1,step*.87)) for x in np.arange(x0+(i%2)*step/2+.7,x1,step) if pg.buffer(-step*.45).contains(Point(x,y))];A=triangle.triangulate(dict(vertices=np.r_[B,np.array(pts).reshape(-1,2)],segments=np.array([(i,(i+1)%m) for i in range(m)])),'p');U=A['vertices'];F=A['triangles'];d=np.array([pg.exterior.distance(Point(*u)) for u in U]);h=lift+thick*np.sqrt(np.clip(1-(1-np.clip(d/round_,0,1))**2,0,1));V=np.c_[U[:,0],T(U[:,1]),sk.z(U[:,0],U[:,1])+h];low=V[:m]-[0,0,lift+1.2];n0=len(V);V=np.r_[V,low];F=[tuple(f) for f in F]+[t for i in range(m) for t in((i,n0+i,n0+(i+1)%m),(i,n0+(i+1)%m,(i+1)%m))];F=np.array(F);c=V.mean(0)
    x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);k=len(A['triangles']);up=x[:k,2]<0;F[:k][up]=F[:k][up][:,::-1]
    if up.mean()>.5:pass
    # walls: outward from the outline
    for j in range(k,len(F)):
        q=V[F[j]].mean(0);i=(j-k)//2;e=B[(i+1)%m]-B[i];o=np.array((e[1],-e[0]));o=o*np.sign(o@(B[i]-np.array(pg.representative_point().coords[0]))+1e-9);out=pg.contains(Point(*(np.array(B[i]+B[(i+1)%m])/2+nz(np.r_[o,0])[:2]*.3)));o=-o if out else o
        if np.cross(V[F[j,1]]-V[F[j,0]],V[F[j,2]]-V[F[j,0]])@np.array((o[0],-o[1],0))<0:F[j]=F[j][::-1]
    for sg in((1,-1) if mirror else (1,)):
        P=HP(name,HD,False);v=V*(sg,1,1);f=F if sg>0 else F[:,::-1];P.raw(v,vnorm(v,f),f,[col]*len(f),sk.move(v))
def clip(V,F,A,g):
    """keep g>0; A carried along"""
    V=list(V);A=list(A);g=list(g);ed={};G=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in ed:t=g[k[0]]/(g[k[0]]-g[k[1]]);ed[k]=len(V);V.append(V[k[0]]+(V[k[1]]-V[k[0]])*t);A.append(A[k[0]]+(A[k[1]]-A[k[0]])*t);g.append(0.)
        return ed[k]
    for f in F:
        o=[]
        for a,b in zip(f,(f[1],f[2],f[0])):
            if g[a]>0:o.append(a)
            if (g[a]>0)!=(g[b]>0):o.append(mid(a,b))
        for i in range(1,len(o)-1):G.append((o[0],o[i],o[i+1]))
    G=np.array(G);u=np.unique(G);m=np.full(len(V),-1);m[u]=np.arange(len(u));return np.array(V)[u],m[G],np.array(A)[u],np.array(g)[u]
BUP=[(0,190.5),(8,189.6),(15,187),(21,182.5),(26,176.5),(30.5,169),(35,160.5),(38.5,152),(41,143)]     # upper edge of the beard, front pixels
def beard(sk):
    k=sk.k;V=np.round(k['V'],3);u,i=np.unique(V,axis=0,return_inverse=True);i=i.ravel();F=i[k['F']];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];keys=list(k['S']);D_=np.zeros((len(u),3*len(keys)))
    for j,a in enumerate(keys):D_[i,3*j:3*j+3]=k['S'][a]
    x=np.abs(u[:,0]);py=G0-u[:,1];z=u[:,2];b=np.array(BUP);edge=np.interp(x,b[:,0],b[:,1])
    dn=(py-edge)*.8;low=(z-7)*(36/31.)+165-py;side=z-2.;g=np.minimum(np.minimum(dn,low),np.minimum(side,60.));g=np.where(py<140,-5,g);ear=x>50;g[ear]=-5
    v,f,A,gg=clip(u,F,np.c_[D_,vnorm(u,F)],g);n=A[:,-3:];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6);h=.5+2.4*np.sqrt(np.clip(1-(1-np.clip(gg/7,0,1))**2,0,1));w=v+n*h[:,None]
    P=HP('01 Beard',HD,False);P.raw(w,vnorm(w,f),f,['bd']*len(f),{a:A[:,3*j:3*j+3] for j,a in enumerate(keys)});print('beard',len(f))
HL=Loft(rows([(60.5,-9,12,4,26),(62.5,-20,19,-4,37),(66,-29,26,-13,46),(70,-35,31,-19,54),(76,-39,36,-24,60.5),(82,-41.5,40,-28,64),(88,-43.5,42.5,-33,65.5),(95,-45,45,-37,64),(105,-45.8,45.8,-39.5,60),(115,-46,46,-40,56),(130,-46,46,-38.5,52),(145,-45,45,-35,50),(158,-42,42,-30,46),(168,-40,40,-29,44)]),p=2.25)
def low(a):
    a=abs((a+math.pi)%(2*math.pi)-math.pi)*57.2958;return float(np.interp(a,[0,14,28,36,43,50,56,59,62,67,72,77,82,86,112,117,122,128,138,150,165,180],[88.3,88,87.5,88.5,90,91,94.5,100,108,130,150,152,128,114,113,122,142,155,160,163.5,165,165]))
def hair():
    P=Part('02 Hair',HD,False);a=np.concatenate([np.linspace(0,40,9),[45,50,54,57,60,63,67,71,75,79,83,87],np.linspace(94,108,3),[113,117,121,126],np.linspace(133,180,7)]);a=np.r_[a,360-a[::-1][1:-1]]*pi_/180;n=len(a);R=[];lo=np.array([low(q) for q in a]);U=[0,.04,.10,.18,.28,.40,.53,.67,.80,.91,1.]
    def pt(q,py,off):
        r=1.3*math.sin(q*9+math.sin(py*.09)*2.2)*float(ss(63,72,py))*(1 if py<100 else .35);t=np.array(T(py));return HL.at(np.array(q),t)+HL.nrm(np.array(q),t)*(r+off)
    V=[];
    for u in U:V+=[pt(q,61+(l-61)*u,0) for q,l in zip(a,lo)]
    m=len(U);V+=[pt(q,l+1.2,-1.8) for q,l in zip(a,lo)];V+=[pt(q,l-.5,-9) for q,l in zip(a,lo)];F=[]
    for i in range(m+1):
        for j in range(n):q=[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    c=len(V);V.append(np.array((1.5,T(60),14.)));F+=[(c,(j+1)%n,j) for j in range(n)];V=np.array(V);F=np.array(F);cen=np.array((0,T(105),8.));x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);k=2*n*(m-1)
    if ((V[F[:k]].mean(1)-cen)*x[:k]).sum()<0:F[:-n]=F[:-n][:,::-1]
    t=np.arange(len(F)-n,len(F));fl=x[t][:,1]<0;F[t[fl]]=F[t[fl]][:,::-1];P.add(V,vnorm(V,F),F,['hair']*len(F))
    # loose ends at the crown and over the forehead: small flat blades, root ... tip, width
    Q=Part('02 Hair ends',HD,False)
    for r_,m_,t_,w,up in(((-10,69,22),(-30,62,24),(-41,76,24),11,(0,.7,.7)),((2,65,10),(-12,57,10),(-19,62,10),9,(0,.5,.8)),((22,72,6),(33,66,2),(36.5,71,0),9,(0,.4,1)),((30,80,-6),(39,75,-8),(41.5,82,-9),8,(0,.4,-1)),((4,70,-10),(3,64,-22),(2,69,-24),9,(1,0,0)),((-6,80,-18),(-6,75,-33),(-7,87,-39),10,(1,0,0)),((14,75,-16),(14,69,-28),(15,79,-32),9,(1,0,0)),((-14,70,0),(-20,60,-12),(-27,69,-19),9,(.6,0,-.8))):
        p=np.array([r_,m_,t_],float);p[:,1]=T(p[:,1]);u=np.linspace(0,1,7);c=np.outer((1-u)**2,p[0])+np.outer(2*u*(1-u),p[1])+np.outer(u**2,p[2]);d=np.gradient(c,axis=0);V=[];up=nz(up)
        for i in range(7):
            s_=nz(np.cross(nz(d[i]),up));nn=nz(np.cross(s_,nz(d[i])));wd=w/2*(1-u[i])**.8+.15;th=wd*.42;V+=[c[i]+s_*wd,c[i]+nn*th,c[i]-s_*wd,c[i]-nn*th]
        V=np.array(V);F=[]
        for i in range(6):
            for j in range(4):q=[i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
        F+=[(24,25,26),(24,26,27)];F=np.array(F);x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);k=((V[F].mean(1)-c[np.minimum(F.min(1)//4,6)])*x).sum(1)<0;F[k]=F[k][:,::-1];Q.add(V,vnorm(V,F),F,['hair']*len(F))
pi_=math.pi
def gear():
    X=np.array((1.,0,0));q=Part('03 Ear piece',HD);o=np.array([(772,114),(790,114),(800,123),(808,139),(806,150),(796,162),(786,161),(771,152),(762,132),(765,121)],float);i=np.array([(771,121),(785,121),(792,130),(799,141),(796,147),(790,155),(783,152),(774,147),(768,132),(769,126)],float);P3=lambda p,x:[(x+(.0 if x<50 else -.05*abs(y-133)*.6),T(y),S(z)) for z,y in p];c=o.mean(0);m=10
    V=P3(o,43)+P3(c+(o-c)*1.0,49.5)+P3(c+(o-c)*.92,56)+P3(c+(i-c)*1.06,58)+P3(i,55.4);F=[(k*m+j,k*m+(j+1)%m,(k+1)*m+(j+1)%m,(k+1)*m+j) for k in range(4) for j in range(m)]+[tuple(range(4*m,5*m))];C=['gr']*(3*m)+['gd']*m+['brd'];solid(q,V,F,C,b=.9,out=(46,T(137),S(785)))
    d=nz((0,T(146)-T(129),13.));g=Part('03 Ear light',HD);prism(g,[(-1.5,-10.5),(1.5,-10.5),(1.5,10.5),(-1.5,10.5)],(np.array((55.0,T(137.5),S(781.5))),np.cross(d,X),d,X),-1,2.2,'glow',b=.5)
    p=[(793,118),(811,117),(816,129),(809,136.5),(803,137.5)];V=[(41 if z>805 else 45,T(y),S(z)) for z,y in p]+[(48.5 if z>805 else 52.5,T(y),S(z)) for z,y in p];solid(q,V,[(5,6,7,8,9)]+[(j,(j+1)%5,5+(j+1)%5,5+j) for j in range(5)],'gr',b=1.,out=(44,T(127),S(805)))
    bl=Loft(rows([(108,-47,47,-41.5,40),(125,-47,47,-41,40),(142,-46,46,-38.5,40)]),p=2.3);b=Part('03 Head band',HD,False);h=[(1.72,T(116)),(2.1,T(117)),(2.62,T(116)),(2.75,T(121)),(pi_,T(121))];lo_=[(pi_,T(133)),(2.6,T(134)),(2.1,T(136)),(1.72,T(134))];plate(b,bl,h+[(2*pi_-a,t) for a,t in h[::-1][1:]]+[(2*pi_-a,t) for a,t in lo_[::-1]]+lo_[1:],4.2,wall=6,step=8,bev=1.2,col='gr',smooth=.7);g=Part('03 Band light',HD,False);plate(g,bl,[(2.78,T(119)),(2*pi_-2.78,T(119)),(2*pi_-2.83,T(124.5)),(2.83,T(124.5))],5.0,wall=5,step=8,bev=.7,col='glow')
LN=Loft(rows([(105,-46.5,46.5,-40,74),(120,-46.5,46.5,-40,74.5),(150,-45.5,45.5,-40,73)]),p=2.5,cz=6.)
def lens():
    f=lambda x,py:(LN.ang(x,T(py)),T(py));s=lambda px,py:(LN.angz(S(px),T(py)),T(py));h=[f(0,113.5),f(20,114),f(36,116.2),s(825,116),s(812,117),s(816,129),s(810,136.5),s(826,139),f(36,140.5),f(19,146),f(12.5,143.8),f(6.5,138.6),f(0,137)];poly=h+[(-a,t) for a,t in h[::-1][1:-1]]
    for a,b,name in((None,None,'03 Glasses'),):
        P=HP(name,HD,False);q=np.array(poly);rr=46.;p=np.c_[q[:,0]*rr,q[:,1]];B=[]
        for u,v in zip(p,np.roll(p,-1,0)):m=max(1,int(round(np.linalg.norm(v-u)/5)));B+=[u+(v-u)*i/m for i in range(m)]
        B=np.array(B);pg=Polygon(B);x0,y0,x1,y1=pg.bounds;pts=[(x,y) for y in np.arange(y0+4,y1,6) for x in np.arange(x0+3,x1,6) if pg.buffer(-2.5).contains(Point(x,y))];A=triangle.triangulate(dict(vertices=np.r_[B,pts],segments=np.array([(i,(i+1)%len(B)) for i in range(len(B))])),'p');U=A['vertices'];F=A['triangles'];V=LN.at(U[:,0]/rr,U[:,1]);N=LN.nrm(U[:,0]/rr,U[:,1]);x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(x*N[F].sum(1)).sum(1)<0;F[fl]=F[fl][:,::-1];P.raw(V,N,F,['lens']*len(F),mat='mat_lens',uv=np.c_[(U[:,0]-x0)/(x1-x0),1-(U[:,1]-y0)/(y1-y0)]);P.lens=(x0,y0,x1,y1,rr)
        R_=Part('03 Glasses rim',HD,False);E_=LN.at(B[:,0]/rr,B[:,1]);hose(R_,np.r_[E_,E_[:2]],.75,'rim',n=5,step=3.2)
def build(P):
    fc=face();
    for n,k in fc.items():
        tag={'01 Skull':'skin','01 Eyes and mouth':'tee','01 Gaze':'gz'}.get(n,'hair');HP(n,HD,False).raw(k['V'],k['N'],k['F'],[tag]*len(k['F']),k['S'],k['uv'],k['uv2'],k['mat'],(k['b'],k['w']))
    sk=Skin(fc['01 Skull']);beard(sk)
    patch('01 Moustache',sk,[(-2.4,155.4),(4,154.2),(11,155),(18,156.6),(24.6,157),(25.6,161),(24.6,166),(22.8,171.5),(21.3,168),(20.4,164.6),(15,162.4),(8,160.6),(-2.4,160.8)],.3,2.6,'bd',round_=3.2)
    patch('01 Soul patch',sk,[(-8.6,172.8),(8.6,172.8),(5.6,179),(-5.6,179)],.2,1.6,'bd',False,round_=2.6)
    hair();gear();lens();return jk.PARTS
