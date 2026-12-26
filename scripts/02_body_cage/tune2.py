# polygonal-anime-modeling / scripts/02_body_cage/tune2.py
# Origin: Frame (original file body2/tune2.py).
# What: Random-search tuning of the joint fields on the game clips (outline kept, worst stretch, folds).
# Local imports: pickle, skin (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P tune2.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

from skin import *
import pickle
d=np.load('cage.npz'); X=d['X']; S=d['S']; H=d['H']; n=len(d['W']); N,mp=pickle.load(open('names.pkl','rb')); sk=Skin(S[:n],N,mp); E=edges(H); P=json.load(open('joints.json')); P=P.get('P',P); G=d['G']
nb=[set() for _ in range(n)]
for f in G:
    for a,b in zip(f,np.roll(f,-1)): nb[a].add(b); nb[b].add(a)
Am=np.zeros((n,n))
for i,q in enumerate(nb): Am[i,list(q)]=1/len(q)
def smooth(W,hip,sho,it):      # weights settle between neighbours round hip and shoulder only
    C=S[:n]; x=np.abs(C[:,0]); z=C[:,2]; g=lambda v,m,s:np.exp(-.5*((v-m)/s)**2); s=hip*np.where((z>.70)&(z<1.10),g(z,.88,.07),0)+sho*g(x,.135,.05)*g(z,1.33,.07)*(z>1.2); s=np.clip(s,0,.9)[:,None]
    for _ in range(it): W=W+(Am@W-W)*s
    return W
full=lambda P,a:four(X@smooth(sk.weights(P),*a))
sh=lambda q:'  '.join('%s %.1f'%(k,v) for k,v in q.items())
rng=np.random.default_rng(5); lim=dict(hip=((-.08,.03,-.05,.03),(.09,.15,.08,.14)),shoulder=((-.06,.03,-.04,.02),(.04,.12,.05,.10)))
a=[0,0,4]
for reg,ix in(('hip',0),('shoulder',1)):
    lo,hi=map(np.array,lim[reg]); best=None
    for i in range(260):
        p=np.array(P[reg]) if i==0 else np.clip(np.array(best[1])+rng.normal(0,1,4)*(hi-lo)*(.22 if i<130 else .07),lo,hi); aa=list(a); aa[ix]=0 if i==0 else float(np.clip((best[3][ix] if best else .4)+rng.normal(0,.25),0,.9)); q=measure(S,H,full({**P,reg:tuple(p)},aa),reg,E); c=score(q)+1.5*q['fold']
        if best is None or c<best[0]: best=(c,tuple(p),q,aa)
    P[reg]=best[1]; a=best[3]; print(reg,sh(best[2]),np.round(best[1],3),np.round(a,2),flush=True)
W=full(P,a); json.dump(dict(P=P,smooth=a),open('joints.json','w')); np.savez('skin.npz',W=W)
for r in REG: print(r,sh(measure(S,H,W,r,E)))
