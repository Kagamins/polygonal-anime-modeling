# polygonal-anime-modeling / scripts/02_body_cage/sil.py
# Origin: Frame (original file body2/sil.py).
# What: Silhouette masks of the body for comparison.
# Local imports: skin (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P sil.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

from skin import *
d=np.load('cage.npz'); W=np.load('skin.npz')['W']; o=np.load('old.npz'); OW=json.load(open('oldW.json')); WO=np.zeros((len(OW),len(BN)))
for i,w in enumerate(OW):
    for b,v in w.items(): WO[i,bi[b]]=v
WO/=WO.sum(1,keepdims=True)
def ext(S,W,bone,sel):
    j=JOINT[bone]; k=np.nonzero(sel(S.T))[0]; q=lbs(S[k],W[k]); jp=np.einsum('fij,j->fi',MT[:,bi[bone],:3],np.r_[j,1]); r=np.linalg.norm(q-jp[:,None],axis=2); r0=np.linalg.norm(S[k]-j,axis=1); return np.sort(r,1)[:,-5:].mean(1)/np.sort(r0)[-5:].mean()
par=dict(calf_l='thigh_l',lowerarm_l='upperarm_l')
for nm,bone,sel in(('knee','calf_l',lambda p:(abs(p[2]-.554)<.03)&(p[0]>.03)&(p[1]<-.02)),('elbow','lowerarm_l',lambda p:(abs(p[0]-.366)<.02)&(p[1]>.075)&(p[2]>1.2))):
    A=MT[:,bi[par[bone]],:3,:3]; B=MT[:,bi[bone],:3,:3]; ang=np.degrees(np.arccos(np.clip((np.einsum('fij,fij->f',A,B)-1)/2,-1,1))); a,b=ext(o['V'],WO,bone,sel),ext(d['S'],W,bone,sel)
    for lo,hi in((0,40),(40,80),(80,110),(110,180)):
        m=(ang>=lo)&(ang<hi); print(nm,'bend %d-%d'%(lo,hi),m.sum(),'frames | now %.0f%%  new %.0f%%'%(100*a[m].mean(),100*b[m].mean()) if m.any() else '')
