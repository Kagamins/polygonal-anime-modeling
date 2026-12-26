# polygonal-anime-modeling / scripts/02_body_cage/skin.py
# Origin: Frame (original file body2/skin.py).
# What: Joint weights as fields (turning line differs on stretch and fold side).
# Local imports: cage, pickle (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P skin.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""joint weights as a field: every joint has a turning line that sits elsewhere on the stretching side than on the folding side. Tuned on the game's clips"""
import numpy as np,json,math,sys
from cage import fitted,I,TR,RA
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
CL=np.load('clips.npz'); BN=list(CL['names']); bi={b:i for i,b in enumerate(BN)}; FR=[k for k in CL.files if k!='names']; MT=np.stack([CL[k] for k in FR])      # frames x bones x 4 x 4
def field(s,e,p):      # s: distance past the joint towards the child, e: +1 stretching side .. -1 folding side, p: (middle,half width) on both
    t=(np.asarray(e)+1)/2; m=p[2]+(p[0]-p[2])*t; h=p[3]+(p[1]-p[3])*t; return ss(m-h,m+h,s)
P0=dict(hip=(.0,.07,.0,.05),knee=(-.03,.05,0,.025),shoulder=(.0,.05,.0,.03),elbow=(-.02,.04,0,.02))
class Skin:
    def __init__(s,C,N,mp):      # C: positions of the cage points on the smooth surface (or any points with coordinates)
        s.C=C; x=np.abs(C[:,0]); y,z=C[:,1],C[:,2]; s.x,s.y,s.z=x,y,z; n=len(C); s.kind=np.array(['']*n,object); s.row=np.full(n,-1)
        for k,i in N.items():
            for j in (i,mp[i]): s.kind[j]=k[0]; s.row[j]=(k[1] if k[0] in 'TLAK' else 2 if k[0]=='Ps' else 8 if k[0]=='Pb' else 99)
        s.left=np.array([c[0]>=0 for c in C])
    def weights(s,P):
        x,y,z=s.x,s.y,s.z; n=len(x); W=np.zeros((n,len(BN))); arm=np.isin(s.kind,('A','CA')); leg=np.isin(s.kind,('L','CL')); tor=~arm&~leg; D=lambda a,b:a+'_'+b
        nodes=[('pelvis',1.0),('spine_01',1.085),('spine_02',1.175),('spine_03',1.275),('spine_03',1.405),('neck_01',1.46),('head',1.52)]
        B={b:np.zeros(n) for b in('pelvis','spine_01','spine_02','spine_03','neck_01','head')}
        zz=np.where(leg|(s.kind=='K'),.9,z); zz=np.where(arm,np.minimum(zz,1.40),zz)
        for (a,za),(b,zb) in zip(nodes,nodes[1:]):
            m=(zz>=za)&(zz<zb); t=ss(0,1,(zz[m]-za)/(zb-za)); B[a][m]+=1-t; B[b][m]+=t
        B['pelvis'][zz<1.0]=1; B['head'][zz>=1.52]=1
        for sd,m in(('l',s.left),('r',~s.left)):
            cl=.85*ss(.02,.12,x)*ss(1.30,1.39,np.where(arm,1.39,z))*(z<1.46)*m
            # shoulder
            ax=I(x,[.12,.18,.3],[1.350,1.350,1.338]); ay=.063; r=np.hypot(z-ax,y-ay)+1e-9; e=(z-ax)/r; near=(z>1.22)&(z<1.435)&m&(tor&(s.row>=RA-3)|arm); sh=np.where(near,field(x-.138,e,P['shoulder']),0)*np.where(arm,1,ss(1.23,1.30,z))
            # elbow, wrist
            e=np.clip((y-I(x,[.30,.46],[.061,.055]))/.04,-1,1); el=np.where(arm&m,field(x-.366,e,P['elbow']),0); wr=np.where(arm&m,ss(.545,.60,x),0)
            # hip: distance below a V shaped line
            e=np.clip((y-.018)/.085,-1,1); zv=.885+np.clip(x/.17,0,1)*.085-.02*e; hp=np.where((tor&(s.row<=4)|leg|(s.kind=='K'))&m,field(zv-z,e,P['hip'])*np.where(leg,1,ss(.0,.07,x)),0); inn=np.where(leg,np.clip(1.15-x/.075,0,1),0); hp=hp*(1-inn*(1-ss(.0,.115,.848-z))); hp=np.where(s.kind=='K',0,hp); hp=np.where(leg&(z<.74),1,hp)
            e=np.clip(-(y-I(z,[.48,.556,.62],[.045,.012,.012]))/.06,-1,1); kn=np.where(leg&m,field(.554-z,e,P['knee']),0); an=np.where(leg&m,ss(-.075,.02,.104-z),0)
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
REG=dict(knee=lambda p:(p[2]>.36)&(p[2]<.75),elbow=lambda p:(abs(p[0])>.21)&(abs(p[0])<.53)&(p[2]>1.2),hip=lambda p:(p[2]>.66)&(p[2]<1.16)&(abs(p[0])<.25),shoulder=lambda p:(p[2]>1.24)&(abs(p[0])>.02)&(abs(p[0])<.28))
TIP=dict(knee=(('calf_l','calf_r'),lambda x,y,z:(abs(z-.554)<.03)&(x>.03)&(y<-.02)),elbow=(('lowerarm_l','lowerarm_r'),lambda x,y,z:(abs(x-.366)<.02)&(y>.075)&(z>1.2)),hip=(('thigh_l','thigh_r'),lambda x,y,z:(x>.04)&(x<.15)&(y>.08)&(z>.86)&(z<.95)),shoulder=(('upperarm_l','upperarm_r'),lambda x,y,z:(x>.13)&(x<.20)&(z>1.385)))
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
JOINT=dict(calf_l=(.144,.010,.554),calf_r=(-.138,.010,.554),lowerarm_l=(.366,.057,1.347),lowerarm_r=(-.359,.057,1.347),thigh_l=(.097,.017,.937),thigh_r=(-.091,.017,.937),upperarm_l=(.138,.057,1.367),upperarm_r=(-.131,.057,1.367)); JOINT={k:np.array(v) for k,v in JOINT.items()}
score=lambda q:q['squash']+q['stretch']+3*q['fold']+1.2*max(0,98-q['cap'])+3*max(0,q['worst']-1.8)
if __name__=='__main__':
    d=np.load('cage.npz'); X=d['X']; S=d['S']; H=d['H']; n=len(d['W'])
    import pickle,os
    if not os.path.exists('names.pkl'): B,S_,G_,H_,X_,N,mp=fitted(log=False); pickle.dump((N,mp),open('names.pkl','wb'))
    N,mp=pickle.load(open('names.pkl','rb')); sk=Skin(S[:n],N,mp); E=edges(H); full=lambda P:four(X@sk.weights(P))
    o=np.load('old.npz'); OW=json.load(open('oldW.json')); WO=np.zeros((len(OW),len(BN)))
    for i,w in enumerate(OW):
        for b,v in w.items(): WO[i,bi[b]]=v
    WO/=WO.sum(1,keepdims=True); OV,OF=o['V'],o['F']; key=np.round(OV,5); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); OV,WO,OF=OV[fi],WO[fi],inv.reshape(-1)[OF]; OF=np.array([f for f in OF if len(set(f))==3])
    sh=lambda q:'  '.join('%s %.1f'%(k,v) for k,v in q.items())
    P=dict(P0); rng=np.random.default_rng(2); lim=dict(hip=((-.06,.03,-.04,.03),(.07,.13,.06,.12)),knee=((-.06,.02,-.02,.012),(.05,.08,.03,.055)),shoulder=((-.05,.03,-.03,.02),(.03,.10,.04,.08)),elbow=((-.055,.015,-.02,.008),(.03,.05,.015,.035)))
    for reg in('knee','elbow','hip','shoulder'):
        print(reg.upper()); print('  current game body ',sh(measure(OV,OF,WO,reg))); q=measure(S,H,full(P),reg,E); print('  cage, even weights',sh(measure(S,H,full({**P,reg:(0,.03,0,.03)}),reg,E))); best=(score(q),P[reg],q); lo,hi=map(np.array,lim[reg])
        for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 120):
            p=np.clip(np.array(best[1])+rng.normal(0,1,4)*(hi-lo)*(.25 if i<60 else .08),lo,hi); q=measure(S,H,full({**P,reg:tuple(p)}),reg,E); c=score(q)
            if c<best[0]: best=(c,tuple(p),q)
        P[reg]=best[1]; print('  cage, tuned       ',sh(best[2]),np.round(best[1],3))
    json.dump(P,open('joints.json','w')); np.savez('skin.npz',W=full(P))
