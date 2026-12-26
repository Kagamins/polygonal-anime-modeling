# polygonal-anime-modeling / scripts/02_body_cage/even.py
# Origin: Frame (original file body2/even.py).
# What: Evens point spacing along rows.
# Local imports: pickle, skin (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P even.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

from skin import *
import pickle
d=np.load('cage.npz'); N,mp=pickle.load(open('names.pkl','rb')); n=len(d['W']); sk=Skin(d['S'][:n],N,mp); P=json.load(open('joints.json'))['P']; S=d['S']
for nm,Q in(('tuned',P),('even',{**P,'knee':(0,.03,0,.03),'elbow':(0,.03,0,.03)})):
    W=four(d['X']@sk.weights(Q))
    for reg,bone,sel in(('knee','calf_l',lambda p:(abs(p[2]-.554)<.03)&(p[0]>.03)&(p[1]<-.02)),('elbow','lowerarm_l',lambda p:(abs(p[0]-.366)<.02)&(p[1]>.075)&(p[2]>1.2))):
        j=JOINT[bone]; k=np.nonzero(sel(S.T))[0]; q=lbs(S[k],W[k]); jp=np.einsum('fij,j->fi',MT[:,bi[bone],:3],np.r_[j,1]); r=np.sort(np.linalg.norm(q-jp[:,None],axis=2),1)[:,-5:].mean(1)/np.sort(np.linalg.norm(S[k]-j,axis=1))[-5:].mean(); print(nm,reg,'deepest 10%% frames %.0f%%'%(100*np.sort(r)[:8].mean()))
W=np.load('skin.npz')['W']; print('bones per point max',(W>1e-4).sum(1).max(),'sum ok',np.allclose(W.sum(1),1))
