"""arms.py: arms typed as if they hung straight down (x outwards, py along the arm, 0 at the shoulder), laid on the skeleton's rest pose or into the pose of the drawing; shoulder pieces typed where they are drawn and carried back to rest through their own weights; gloves and hands on the finger bones"""
from kit import *;import gio
def rot_(a,b):a,b=nz(a),nz(b);v=np.cross(a,b);c=a@b;x=np.array([(0,-v[2],v[1]),(v[2],0,-v[0]),(-v[1],v[0],0)]);return np.eye(3)+x+x@x/(1+c)
def fram(x,z):x=nz(x);z=nz(np.asarray(z,float)-x*(np.asarray(z,float)@x));return np.stack([x,np.cross(z,x),z],1)
class Arm:
    def __init__(s,SC,SHO,ELB,WRI,HANG,HAND,SHOULDER=(),RH=(),bend=13.):
        s.SC=SC;BP=s.BP=lambda n:SC.rest[n][:3,3]/K;s.D=[np.asarray(q,float) for q in(SHO,ELB,WRI)];s.R=[BP('upperarm_l'),BP('lowerarm_l'),BP('hand_l')];s.LU=float(np.linalg.norm(s.D[1]-s.D[0]));s.LF=float(np.linalg.norm(s.D[2]-s.D[1]));s.HANG=HANG;s.HAND=HAND;s.SH=SHOULDER;s.RH=RH;s.bend=bend
        s.HR=fram(s.D[2]-s.D[1],(0,0,1.))@fram(s.R[2]-s.R[1],(0,0,1.)).T;s.UR=fram(s.D[1]-s.D[0],(0,0,1.))@fram(s.R[1]-s.R[0],(0,0,1.)).T
        s.HA=BP('hand_l');fing='middle_01_l' in SC.rest;M1=BP('middle_01_l') if fing else s.HA+(s.R[2]-s.R[1]);s.HX=nz(M1-s.HA);d=BP('index_01_l')-BP('pinky_01_l') if fing else np.array((0,0,1.));s.HF=nz(d-s.HX*(d@s.HX));u=nz(np.cross(s.HF,s.HX));s.HU=u*np.sign(u[1])
    def lay(s,V,N,P):
        A,B,C=P;V=np.asarray(V,float);t=G0-V[:,1]
        def fr(a,b):x=nz(b-a);l=nz(np.array((-x[1],x[0],0.)));f=np.cross(x,-l);return l,x,nz(f*np.sign(f[2]))
        f1,f2=fr(A,B),fr(B,C);k=ss(s.LU-s.bend,s.LU+s.bend,t)[:,None];a=lambda f,v:v[:,:1]*f[0]-v[:,1:2]*f[1]+v[:,2:]*f[2]
        q=V.copy();q[:,1]=0;P1=A+(t/s.LU)[:,None]*(B-A)+q[:,:1]*f1[0]+q[:,2:]*f1[2];P2=B+((t-s.LU)/s.LF)[:,None]*(C-B)+q[:,:1]*f2[0]+q[:,2:]*f2[2];n=a(f1,N)*(1-k)+a(f2,N)*k;return P1*(1-k)+P2*k,n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    def place(s,V,N):return s.lay(V,N,s.R)
    def drawn(s,V,N):return s.lay(V,N,s.D)
    def hand(s,V,N,sg=1):
        S=np.diag((sg,1,1));M=S@s.HR@S;return (np.asarray(V)-s.R[2]*(sg,1,1))@M.T+s.D[2]*(sg,1,1),np.asarray(N)@M.T
    def torest(s,V,N,w):
        """typed in the drawing, w = share of the upper arm: back to rest through the blend"""
        V=np.asarray(V,float);sg=np.sign(V[:,0].mean());V=V*(sg,1,1);N=np.asarray(N)*(sg,1,1);w=np.asarray(w)[:,None,None];M=w*s.UR+(1-w)*np.eye(3);t=w[:,0]*(s.D[0]-s.UR@s.R[0]);I=np.linalg.inv(M);v=np.einsum('vij,vj->vi',I,V-t);n=np.einsum('vji,vj->vi',M,N);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);return v*(sg,1,1),n*(sg,1,1)
    def posed(s,p,V,N):
        k=p.name[:2]
        if k in s.HANG:
            r=p.name.endswith('_R') and not p.mirror;m=(-1,1,1) if r else (1,1,1);a,b=s.drawn(np.asarray(V)*m,np.asarray(N)*m);return a*m,b*m
        if k in s.HAND:return s.hand(V,N,-1 if p.name.endswith('_R') and not p.mirror else 1)
        if k in s.RH:return s.hand(V,N,-1)
        return V,N
    def rest(s,p,V,N,shw=None):
        k=p.name[:2]
        if k in s.HANG:
            r=p.name.endswith('_R') and not p.mirror;m=(-1,1,1) if r else (1,1,1);a,b=s.place(np.asarray(V)*m,np.asarray(N)*m);return a*m,b*m
        if k in s.SH:return s.torest(V,N,shw(V))
        return V,N
    def joints(s,tips):
        J={}
        for k,l in tips.items():q=[s.BP(f'{k}_0{i}_l') for i in(1,2,3)];q.append(q[2]+nz(q[2]-q[1])*l);J[k]=q
        return J
    def fingers(s,name,J,R,col,dark,sides=8,thumbup=None,p=2.6,first=None):
        for k,j in J.items():
            r=R[k];TU=s.HU*.75-s.HF*.62 if thumbup is None else thumbup
            for i in range(3):
                a,b=j[i],j[i+1];x=nz(b-a);l=np.linalg.norm(b-a);sd=nz(s.HF-x*(s.HF@x)) if k!='thumb' else nz(np.cross(x,nz(TU)));up=nz(np.cross(sd,x));up=up*np.sign(up@(s.HU if k!='thumb' else TU)+1e-9);e=r*(1-.07*i);f_=Part(name,f'{k}_0{i+1}_l',True);last=i==2;g0=-3. if i==0 and k!='thumb' else (1.2 if i else -1)
                w=[(g0,.80),(g0+1.4,.96),(l*.5,1.),(l-1.6,.93),(l+.6,.76)] if not last else [(g0,.80),(g0+1.4,.96),(l*.42,.95),(l*.72,.82),(l*.92,.55),(l,.22)]
                L=Loft([(t,-e*q_,e*q_,-e*.95*q_,e*.90*q_) for t,q_ in w],(a,sd,x,up),p=p);tube(f_,L,[t for t,_ in w],sides,(first or col) if i==0 else col,capped=(1,1))
                u=Loft([(-e*.6,-e*.78,e*.78,-e*.78,e*.74),(e*.7,-e*.78,e*.78,-e*.78,e*.74)],(a,sd,x,up),p=2.2);tube(f_,u,[-e*.6,e*.7],max(6,sides-2),dark,capped=(1,1))
def sphere(p,o,r,col,n=12,m=8,bone=None,ax=(0,1.,0)):
    """a smooth ball"""
    a=nz(ax);u=nz(np.cross(a,(0,0,1.) if abs(a[2])<.9 else (1.,0,0)));v=np.cross(a,u);V=[];
    for i in range(1,m):
        h=math.pi*i/m
        for j in range(n):q=2*math.pi*(j+(i%2)*.5)/n;V.append(a*math.cos(h)+(u*math.cos(q)+v*math.sin(q))*math.sin(h))
    V+=[a,-a];V=np.array(V);F=[]
    for i in range(m-2):
        for j in range(n):
            k=(j+1)%n;b=i*n;c=(i+1)*n
            F+=[(b+j,b+k,c+j),(b+k,c+k,c+j)] if i%2 else [(b+j,c+k if False else b+k,c+j),(b+k,c+k,c+j)]
    t=len(V)-2;F+=[(t,(j+1)%n,j) for j in range(n)]+[(t+1,(m-2)*n+j,(m-2)*n+(j+1)%n) for j in range(n)];F=np.array(F);x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);f=(x*V[F].mean(1)).sum(1)<0;F[f]=F[f][:,::-1];p.add(np.asarray(o,float)+V*r,V,F,[col]*len(F),bone)
def ribbon(p,path,w,nrm,cols,th=1.2,bone=None,end=0.,step=14.,att=None):
    """a flat band with two colours: path of middle points, w width (number or function of 0..1), nrm its flat direction (vector or list along the path); end: how far the tip slants. att: keeps (t) per point"""
    P=np.array(path,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(3,int(l[-1]/step)+1);t=np.linspace(0,1,n);c=np.stack([PI(l/l[-1],P[:,i])(t) for i in range(3)],1);d=np.gradient(c,axis=0);Q=np.array(nrm,float);Q=np.tile(Q,(n,1)) if Q.ndim==1 else np.stack([np.interp(t,np.linspace(0,1,len(Q)),Q[:,i]) for i in range(3)],1);V=[];N=[];A=[]
    for i in range(n):
        x=nz(d[i]);f=nz(Q[i]-x*(Q[i]@x));s=np.cross(x,f);W=(w(t[i]) if callable(w) else w)/2;e=x*end*max(0,(t[i]-.80)/.20)
        for a,b in((-1,1),(1,1),(1,-1),(-1,-1)):V.append(c[i]+s*W*a+f*th*b+e*a);N.append(nz(f*b+s*a*.35));A.append(t[i])
    F=[];C=[]
    for i in range(n-1):
        b=i*4
        for j,cc in((0,cols[0]),(1,cols[0]),(2,cols[1]),(3,cols[1])):q=[b+j,b+(j+1)%4,b+4+(j+1)%4,b+4+j];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])];C+=[cc,cc]
    e=(n-1)*4;F+=[(0,2,1),(0,3,2),(e,e+1,e+2),(e,e+2,e+3)];C+=[cols[0]]*4;V=np.array(V);N=np.array(N);F=np.array(F);g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);f=(g*N[F].sum(1)).sum(1)<0;k=np.arange(len(F))<len(F)-4;F[f&k]=F[f&k][:,::-1]
    for q in range(len(F)-4,len(F)):
        x_=nz(d[0])*-1 if q<len(F)-2 else nz(d[-1])
        if g[q]@x_<0:F[q]=F[q][::-1]
    p.add(V,N,F,C,bone);p.att_=getattr(p,'att_',[])+[np.array(A)];p.att=np.concatenate(p.att_)[:,None]
