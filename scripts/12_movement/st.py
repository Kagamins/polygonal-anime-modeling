"""100STYLE: read a .bvh, world places and turns of every joint"""
import numpy as np,sys,json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from scipy.spatial.transform import Rotation as R
def load(p):
    L=open(p).read().split('\n');names=[];par=[];off=[];ch={};i=0;st=[]
    while 'MOTION' not in L[i]:
        t=L[i].split()
        if t and t[0] in('ROOT','JOINT','End'):
            names.append(t[1] if t[0]!='End' else names[st[-1]]+'End');par.append(st[-1] if st else -1);pend=len(names)-1
        elif t and t[0]=='{': st.append(pend)
        elif t and t[0]=='}': st.pop()
        elif t and t[0]=='OFFSET': off.append([float(x) for x in t[1:]])
        elif t and t[0]=='CHANNELS': ch[len(names)-1]=t[2:]
        i+=1
    n=int(L[i+1].split()[1]);D=np.array([np.fromstring(l,sep=' ') for l in L[i+3:i+3+n]]);off=np.array(off);c=0
    P=np.zeros((n,len(names),3));Q=[None]*len(names);RP=np.zeros((len(names),3))
    for j in range(len(names)):
        pos=np.tile(off[j],(n,1));rot=R.identity(n)
        if j in ch:
            rc=[k for k in ch[j] if 'rot' in k]
            for k in ch[j]:
                if 'pos' in k: pos[:,'XYZ'.index(k[0])]=D[:,c+ch[j].index(k)]
            s=ch[j].index(rc[0]);rot=R.from_euler(''.join(k[0] for k in rc),D[:,c+s:c+s+3],degrees=True);c+=len(ch[j])
        a=par[j];RP[j]=off[j]+(RP[a] if a>=0 else 0)
        if a<0:P[:,j]=pos;Q[j]=rot
        else:P[:,j]=P[:,a]+Q[a].apply(pos);Q[j]=Q[a]*rot
    return names,P,Q,RP
def ang(names,P):
    ix={a:i for i,a in enumerate(names)};g=lambda b:P[:,ix[b]]
    return g
def straight(P,ix,fps=60,win=90):
    H=P[:,ix['Hips']][:,[0,2]];v=np.zeros_like(H);k=20;v[k:-k]=(H[2*k:]-H[:-2*k])*fps/(2*k)/100
    sp=np.linalg.norm(v,axis=1);hd=np.unwrap(np.arctan2(v[:,0],v[:,1]));return sp,hd
def meas(names,P,a,b,hd):
    ix={x:i for i,x in enumerate(names)};c,s=np.cos(-hd),np.sin(-hd);X=P[a:b].copy();x=X[...,0]*c+X[...,2]*s;z=-X[...,0]*s+X[...,2]*c;X[...,0]=x;X[...,2]=z
    g=lambda q:X[:,ix[q]];d=lambda p,q:g(q)-g(p);h=np.median(g('HeadEnd')[:,1]);pi=lambda x:np.degrees(np.arctan2(x[:,2],x[:,1])).mean()
    rl=lambda x:np.degrees(np.arctan2(x[:,1],np.hypot(x[:,0],x[:,2])));yw=lambda x:np.degrees(np.arctan2(x[:,2],x[:,0]));rg=lambda x:(np.percentile(x,97)-np.percentile(x,3))/2
    hp=d('RightHip','LeftHip');sh=d('RightShoulder','LeftShoulder');f=d('RightAnkle','LeftAnkle');w=np.mean([np.abs(g(q+'Wrist')[:,0]-g('Hips')[:,0]) for q in('Left','Right')])/h*100
    t=np.arange(b-a);y=g('Hips')[:,0];y=y-np.polyval(np.polyfit(t,y,1),t)
    return dict(trunk=pi(d('Hips','Neck')),neck=pi(d('Neck','Head')),hiproll=rg(rl(hp)),hipyaw=rg(yw(hp)),shroll=rg(rl(sh)),shyaw=rg(yw(sh)),sway=rg(y),feet=np.mean(np.abs(f[:,0]))/h*100,wrist=w,h=h)
if __name__=='__main__':
    for p in sys.argv[1:]:
        n,P,Q,RP=load(p);ix={x:i for i,x in enumerate(n)};sp,hd=straight(P,ix);med=np.percentile(sp,70)
        out=[]
        for a in range(100,len(P)-220,30):
            b=a+120
            if sp[a:b].min()>.75*med and np.ptp(hd[a:b])<.12: out.append((np.median(sp[a:b]),a,hd[a:b].mean()))
        M=[meas(n,P,a,a+120,h) for _,a,h in out]
        if M: print('%-16s n=%3d spd %.2f '%(p[:-4],len(M),np.median([o[0] for o in out])),' '.join('%s %.1f'%(k,np.median([m[k] for m in M])) for k in M[0]))
        else: print(p,'no straight',med)
