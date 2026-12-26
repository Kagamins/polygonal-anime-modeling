# polygonal-anime-modeling / scripts/03_cage_transfer/skin_s.py
# Origin: Solia/Silver/Cyber Agent (original file ca/skin_s.py).
# What: Joint weight fields read through the landmark map, tuned again on her clips: python skin_s.py N (tries per joint). START=joints.json to start from tuned values.
# Local imports: pickle, smeasure (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P skin_s.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""joint weights as a field: every joint has a turning line that sits elsewhere on the stretching side than on the folding side. Tuned on the game's clips"""
import numpy as np,json,math,sys
import smeasure as sm
I=np.interp; RA=10
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
CL=np.load('clips.npz'); BN=list(CL['names']); bi={b:i for i,b in enumerate(BN)}; FR=[k for k in CL.files if k!='names']; MT=np.stack([CL[k] for k in FR])      # frames x bones x 4 x 4
def field(s,e,p):      # s: distance past the joint towards the child, e: +1 stretching side .. -1 folding side, p: (middle,half width) on both
    t=(np.asarray(e)+1)/2; m=p[2]+(p[0]-p[2])*t; h=p[3]+(p[1]-p[3])*t; return ss(m-h,m+h,s)
P0=dict(hip=(.0,.07,.0,.05),knee=(-.03,.05,0,.025),shoulder=(.0,.05,.0,.03),elbow=(-.02,.04,0,.02))
class Skin:
    def __init__(s,C,N,mp):      # C: positions of the cage points on the smooth surface (or any points with coordinates)
        s.C=C; x=np.abs(C[:,0]); y,z=C[:,1],C[:,2]; s.zr=z; n=len(C); s.kind=np.array(['']*n,object); s.row=np.full(n,-1)
        for k,i in N.items():
            for j in (i,mp[i]): s.kind[j]=k[0]; s.row[j]=(k[1] if k[0] in 'TLAK' else 2 if k[0] in('Ps','Qs') else 8 if k[0] in('Pb','Qb') else 99)
        s.left=np.array([c[0]>=0 for c in C]); arm=np.isin(s.kind,('A','CA'))
        s.x=np.where(arm,sm.XINV(x),x); s.z=sm.ZINV(z); s.y=y+np.where(arm,.088,.058)+.008      # the fields were written in the Frame's heights and lengths: read Solia's points there
    def weights(s,P):
        x,y,z=s.x,s.y,s.z; n=len(x); W=np.zeros((n,len(BN))); arm=np.isin(s.kind,('A','CA')); leg=np.isin(s.kind,('L','CL')); tor=~arm&~leg; D=lambda a,b:a+'_'+b
        nodes=[('pelvis',JOINT['pelvis'][2]),('spine_01',JOINT['spine_01'][2]),('spine_02',JOINT['spine_02'][2]),('spine_03',JOINT['spine_03'][2]),('spine_03',JOINT['neck_01'][2]-.02),('neck_01',JOINT['neck_01'][2]+.02),('head',JOINT['head'][2])]; zt=s.zr
        B={b:np.zeros(n) for b in('pelvis','spine_01','spine_02','spine_03','neck_01','head')}
        zz=np.where(leg|(s.kind=='K'),.9,zt); zz=np.where(arm,np.minimum(zz,JOINT['neck_01'][2]-.03),zz)
        for (a,za),(b,zb) in zip(nodes,nodes[1:]):
            m=(zz>=za)&(zz<zb); t=ss(0,1,(zz[m]-za)/(zb-za)); B[a][m]+=1-t; B[b][m]+=t
        B['pelvis'][zz<nodes[0][1]]=1; B['head'][zz>=nodes[-1][1]]=1
        for sd,m in(('l',s.left),('r',~s.left)):
            cl=.85*ss(.02,.12,x)*ss(1.30,1.39,np.where(arm,1.39,z))*(z<1.46)*m
            # shoulder
            ax=I(x,[.12,.18,.3],[1.350,1.350,1.338]); ay=.063; r=np.hypot(z-ax,y-ay)+1e-9; e=(z-ax)/r; near=(z>1.22)&(z<1.435)&m&(tor&(s.row>=RA-3)|arm); sh=np.where(near,field(x-.138,e,P['shoulder']),0)*np.where(arm,1,ss(1.23,1.30,z))
            # elbow, wrist
            e=np.clip((y-I(x,[.30,.46],[.061,.055]))/.04,-1,1); el=np.where(arm&m,field(x-.366,e,P['elbow']),0); wr=np.where(arm&m,ss(.575,.62,x),0)
            # hip: distance below a V shaped line
            e=np.clip((y-.018)/.085,-1,1); zv=.885+np.clip(x/.17,0,1)*.085-.02*e; hp=np.where((tor&(s.row<=4)|leg|(s.kind=='K'))&m,field(zv-z,e,P['hip'])*np.where(leg,1,ss(.0,.07,x)),0); inn=np.where(leg,np.clip(1.15-x/.075,0,1),0); hp=hp*(1-inn*(1-ss(.0,.115,.848-z))); hp=np.where(s.kind=='K',0,hp); hp=np.where(leg&(z<.74),1,hp)
            e=np.clip(-(y-I(z,[.48,.556,.62],[.045,.012,.012]))/.06,-1,1); kn=np.where(leg&m,field(.554-z,e,P['knee']),0); an=np.where(leg&m,ss(-.17,-.11,-s.zr),0)
            base={b:B[b]*m for b in B}; cs=base['spine_03']*cl; base['spine_03']=base['spine_03']-cs
            rest=(1-sh)*(1-hp)
            for b in base: W[:,bi[b]]+=base[b]*rest
            W[:,bi[D('clavicle',sd)]]+=cs*rest; W[:,bi[D('upperarm',sd)]]+=sh*(1-el)*m; W[:,bi[D('lowerarm',sd)]]+=sh*el*(1-wr)*m; W[:,bi[D('hand',sd)]]+=sh*el*wr*m
            W[:,bi[D('thigh',sd)]]+=hp*(1-kn)*m; W[:,bi[D('calf',sd)]]+=hp*kn*(1-an)*m; W[:,bi[D('foot',sd)]]+=hp*kn*an*m
        W/=W.sum(1,keepdims=True); return W
def four(W):      # at most 4 bones a point
    o=np.argsort(-W,1)[:,4:]; W=W.copy(); np.put_along_axis(W,o,0,1); return W/W.sum(1,keepdims=True)
def lbs(S,W,M=MT):
    h=np.c_[S,np.ones(len(S))]; b=np.nonzero(W.any(0))[0]; return np.einsum('fbij,vj,vb->fvi',M[:,b,:3],h,W[:,b],optimize=True)
def edges(F): return np.array(sorted({(min(a,b),max(a,b)) for f in F for a,b in zip(list(f),list(f[1:])+[f[0]])}))
REG=dict(knee=lambda p:(p[2]>.42)&(p[2]<.82),elbow=lambda p:(abs(p[0])>.21)&(abs(p[0])<.53)&(p[2]>1.2),hip=lambda p:(p[2]>.74)&(p[2]<1.24)&(abs(p[0])<.26),shoulder=lambda p:(p[2]>1.30)&(abs(p[0])>.02)&(abs(p[0])<.28))
TIP=dict(knee=(('calf_l','calf_r'),lambda x,y,z:(abs(z-.588)<.03)&(x>.03)&(y<-.090)),elbow=(('lowerarm_l','lowerarm_r'),lambda x,y,z:(abs(x-.366)<.02)&(y>-.004)&(z>1.2)),hip=(('thigh_l','thigh_r'),lambda x,y,z:(x>.04)&(x<.15)&(y>.037)&(z>.935)&(z<1.035)),shoulder=(('upperarm_l','upperarm_r'),lambda x,y,z:(x>.10)&(x<.17)&(z>1.418)))
JT={}
def joints():
    import bpy
def measure(S,F,W,reg,E=None,detail=False):
    m=REG[reg](S.T); E=edges(F) if E is None else E; E=E[m[E[:,0]]&m[E[:,1]]]; u=np.unique(E); ix=np.full(len(S),-1); ix[u]=np.arange(len(u)); P=lbs(S[u],W[u]); e=ix[E]; L0=np.linalg.norm(S[E[:,0]]-S[E[:,1]],axis=1); ok=L0>.0015; L=np.linalg.norm(P[:,e[:,0]]-P[:,e[:,1]],axis=2)[:,ok]/L0[ok]; w=L0[ok]/L0[ok].sum()
    sq=((L<.5)*w).sum(1); st=((L>1.5)*w).sum(1); 
    T=np.array([f for f in F if all(ix[list(f)]>=0)]); tr=np.r_[T[:,:3],T[:,[0,2,3]]] if T.shape[1]==4 else T; a=ix[tr]; A=lambda Q:np.cross(Q[...,a[:,1],:]-Q[...,a[:,0],:],Q[...,a[:,2],:]-Q[...,a[:,0],:]); n0=A(S[u]); ar=np.linalg.norm(n0,axis=1)
    # folded faces: normal turned away from where the skinned rest normal points
    b=np.nonzero(W.any(0))[0]; wn=W[tr].mean(1)[:,b]; NR=np.einsum('fbij,vj,vb->fvi',MT[:,b,:3,:3],n0,wn,optimize=True); n1=A(P); fold=(((n1*NR).sum(2)<0)*ar/ar.sum()).sum(1)
    cp=[]
    for bone in TIP[reg][0]:      # outline: the five points farthest from the joint on the stretching side, bent against at rest (a plain mean would count hidden inner faces)
        j=JOINT[bone]; sg=1 if j[0]>0 else -1; k=np.nonzero(TIP[reg][1](S[:,0]*sg,S[:,1],S[:,2]))[0]; q=lbs(S[k],W[k]); jp=np.einsum('fij,j->fi',MT[:,bi[bone],:3],np.r_[j,1]); cp.append(np.sort(np.linalg.norm(q-jp[:,None],axis=2),1)[:,-5:].mean(1)/np.sort(np.linalg.norm(S[k]-j,axis=1))[-5:].mean())
    cp=np.array(cp); wst=np.sort(cp.min(0))[:8].mean()
    return dict(squash=100*sq.mean(),stretch=100*st.mean(),worst=float(np.percentile(L,99.8)),fold=100*fold.mean(),cap=100*wst)
JOINT={k:np.array(v) for k,v in json.load(open('bones.json')).items()}
score=lambda q:q['squash']+q['stretch']+3*q['fold']+1.2*max(0,98-q['cap'])+3*max(0,q['worst']-1.8)
import pickle
d=np.load('cage.npz'); X=d['X']; S=d['S']; H=d['H']; G=d['G']; n=len(d['W']); N,mp=pickle.load(open('names.pkl','rb')); sk=Skin(S[:n],N,mp); E=edges(H)
nb=[set() for _ in range(n)]
for f in G:
    for a,b in zip(f,np.roll(f,-1)): nb[a].add(b); nb[b].add(a)
Am=np.zeros((n,n))
for i,q in enumerate(nb): Am[i,list(q)]=1/len(q)
def smooth(W,hip,sho,it):      # weights settle between neighbours round hip and shoulder only
    C=S[:n]; x=np.abs(C[:,0]); z=C[:,2]; g=lambda v,m,s:np.exp(-.5*((v-m)/s)**2); s=hip*np.where((z>.72)&(z<1.13),g(z,.91,.07),0)+sho*g(x,.135,.05)*g(z,1.365,.07)*(z>1.23); s=np.clip(s,0,.9)[:,None]
    for _ in range(int(it)): W=W+(Am@W-W)*s
    return W
full=lambda P,a:four(X@smooth(sk.weights(P),*a))
sh=lambda q:'  '.join('%s %.1f'%(k,v) for k,v in q.items())
if __name__=='__main__':
    import os; J=json.load(open(os.environ.get('START','../body2/joints.json'))); P=J['P']; a=J['smooth']; it=int(sys.argv[1]) if len(sys.argv)>1 else 0
    for nm in('old',):
        o=np.load(nm+'.npz')
        for reg in REG: print(nm,reg,sh(measure(o['V'],o['F'],o['W'],reg)),flush=True)
    for reg in REG: print('new, Frame values',reg,sh(measure(S,H,full(P,a),reg,E)),flush=True)
    rng=np.random.default_rng(5); lim=dict(hip=((-.08,.03,-.05,.03),(.09,.15,.08,.14)),shoulder=((-.06,.03,-.04,.02),(.04,.12,.05,.10)),knee=((-.06,.02,-.02,.012),(.05,.08,.03,.055)),elbow=((-.055,.015,-.02,.008),(.03,.05,.015,.035)))
    for reg,ix in(('knee',None),('elbow',None),('hip',0),('shoulder',1)):
        lo,hi=map(np.array,lim[reg]); best=None
        for i in range(it):
            p=np.array(P[reg]) if i==0 else np.clip(np.array(best[1])+rng.normal(0,1,4)*(hi-lo)*(.20 if i<it//2 else .07),lo,hi); aa=list(a)
            if ix is not None and i: aa[ix]=float(np.clip(best[3][ix]+rng.normal(0,.2),0,.9))
            q=measure(S,H,full({**P,reg:tuple(p)},aa),reg,E); c=score(q)+1.5*q['fold']
            if best is None or c<best[0]: best=(c,tuple(p),q,aa)
        if best: P[reg]=best[1]; a=best[3]; print(reg,sh(best[2]),np.round(best[1],3),np.round(a,2),flush=True)
    W=full(P,a); json.dump(dict(P=P,smooth=a),open('joints.json','w')); np.savez('skin.npz',W=W)
    for r_ in REG: print('new',r_,sh(measure(S,H,W,r_,E)))
