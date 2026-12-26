# polygonal-anime-modeling / scripts/02_body_cage/worst.py
# Origin: Frame (original file body2/worst.py).
# What: Lists the worst stretched faces.
# Local imports: skin (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P worst.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

from skin import *
d=np.load('cage.npz'); S=d['S']; H=d['H']; W=np.load('skin.npz')['W']; E=edges(H); E=E[REG['hip'](S.T)[E].all(1)]; P=lbs(S,W); L=np.linalg.norm(P[:,E[:,0]]-P[:,E[:,1]],axis=2)/np.linalg.norm(S[E[:,0]]-S[E[:,1]],axis=1); m=L.max(0); o=np.argsort(-m)[:14]
for i in o: print(FR[L[:,i].argmax()],round(m[i],1),np.round(S[E[i]],3).tolist(),[{BN[b]:round(W[v,b],2) for b in np.argsort(-W[v])[:3]} for v in E[i]])
