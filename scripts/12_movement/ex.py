"""100STYLE: cut the heading out, rank stride cycles, measure them"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from st import *
from scipy.ndimage import gaussian_filter1d as gf
def head(P,ix):
    H=gf(P[:,ix['Hips']][:,[0,2]],20,axis=0);v=np.gradient(H,axis=0)*60/100;return np.linalg.norm(v,axis=1),np.unwrap(np.arctan2(v[:,0],v[:,1]))
def derot(P,ix,a,b,hd):
    X=P[a:b].copy();H=X[:,ix['Hips']].copy();H[:,1]=0;X=X-H[:,None];c,s=np.cos(-hd[a:b])[:,None],np.sin(-hd[a:b])[:,None];x=X[...,0]*c+X[...,2]*s;z=-X[...,0]*s+X[...,2]*c;X[...,0]=x;X[...,2]=z;return X
def meas2(n,X,ix):
    g=lambda q:X[:,ix[q]];d=lambda p,q:g(q)-g(p);h=170;pi=lambda x:np.degrees(np.arctan2(x[:,2],x[:,1])).mean()
    rl=lambda x:np.degrees(np.arctan2(x[:,1],np.hypot(x[:,0],x[:,2])));yw=lambda x:np.degrees(np.arctan2(-x[:,2],x[:,0]));rg=lambda x:(np.percentile(x,97)-np.percentile(x,3))/2
    hp=d('RightHip','LeftHip');sh=d('RightShoulder','LeftShoulder');f=d('RightAnkle','LeftAnkle')
    return dict(trunk=pi(d('Hips','Neck')),neck=pi(d('Neck','Head')),hiproll=rg(rl(hp)),hipyaw=rg(yw(hp)),shroll=rg(rl(sh)),shyaw=rg(yw(sh)),feet=np.mean(np.abs(f[:,0])),wrist=np.mean([np.abs(g(q+'Wrist')[:,0]).mean() for q in('Left','Right')]),bob=np.ptp(g('Hips')[:,1]))
def cycles(P,Q,ix,sp,hd,lo,hi):
    X=derot(P,ix,0,len(P),hd);keys=[ix[k] for k in ix if 'End' not in k];Y=X[:,keys].reshape(len(P),-1);V=np.gradient(Y,axis=0)*6
    rate=np.abs(np.gradient(gf(hd,10)))*60;med=np.median(sp[sp>.3*sp.max()]);res=[]
    # start at left foot strike: left ankle farthest ahead
    z=X[:,ix['LeftAnkle'],2]-X[:,ix['RightAnkle'],2]
    pk=[i for i in range(60,len(z)-200) if z[i]==z[i-15:i+16].max() and z[i]>15]
    for a,b in zip(pk,pk[1:]):
        if not lo<=b-a<=hi: continue
        s=sp[a:b]
        if s.min()<.75*med: continue
        best=min(range(b-4,b+5),key=lambda e:np.linalg.norm(Y[e]-Y[a]))
        cost=np.sqrt(((Y[best]-Y[a])**2).mean()*3)+np.sqrt(((V[best]-V[a])**2).mean()*3);res.append((cost+8*rate[a:b].mean(),a,best,cost,rate[a:b].mean(),s.mean()))
    return X,sorted(res)
if __name__=='__main__':
    for p in sys.argv[1:]:
        n,P,Q,RP=load(p);ix={x:i for i,x in enumerate(n)};sp,hd=head(P,ix);run='_FR' in p;X,res=cycles(P,Q,ix,sp,hd,*((30,60) if run else (45,110)))
        M=[meas2(n,X[a:b],ix) for _,a,b,*_ in res]
        print('%-13s cyc=%3d spd %.2f len %.2fs'%(p[:-4],len(M),np.median([r[5] for r in res]),np.median([r[2]-r[1] for r in res])/60),' '.join('%s %.1f'%(k,np.median([m[k] for m in M])) for k in M[0]));print('   best',[(r[1],r[2],round(r[3],1),round(r[4],2),round(r[5],2)) for r in res[:4]])
