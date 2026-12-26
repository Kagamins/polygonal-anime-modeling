# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_recolour.py
# Origin: cast (original file hb/recol.py).
# What: Moves drifted texture colours back to the drawing.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_recolour.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""colours of the game texture that had drifted from the drawing, moved back: (from, to, reach in a/b, lightness from..to)"""
import numpy as np,cv2
R=dict(convict_f=[((.375,.137,.173),(.42,.130,.168),16,(8,60))],tripo_solia=[((.559,.130,.202),(.575,.112,.155),22,(12,70))],crowd_office=[((.379,.317,.289),(.386,.300,.262),9,(14,52))],tripo_silver=[((.566,.570,.588),(.70,.705,.73),9,(40,90))])
def fix(n,me):
    if n not in R: return
    im=[q.image for m in me.materials for q in m.node_tree.nodes if q.type=='TEX_IMAGE'][0]; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); L=cv2.cvtColor(a[...,:3].copy(),cv2.COLOR_RGB2Lab)
    for s,d,tol,(l0,l1) in R[n]:
        A,B=[cv2.cvtColor(np.array([[c]],np.float32),cv2.COLOR_RGB2Lab)[0,0] for c in (s,d)]; k=np.clip(L[...,0:1]/max(A[0],1),.35,1.5); D=np.linalg.norm(L[...,1:]-A[1:]*np.clip(k,.5,1.3),axis=-1); m=np.clip(1.6-D/tol,0,1)*np.clip((L[...,0]-l0)/6+1,0,1)*np.clip((l1-L[...,0])/8+1,0,1); m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]
        T=L.copy(); T[...,0:1]=np.minimum(L[...,0:1]*(B[0]/A[0]),97 if B[0]>80 else 99); T[...,1:]=L[...,1:]+(B[1:]-A[1:])*np.clip(k,.4,1.2); L=L*(1-m)+T*m; print('recoloured share',float((m>.5).mean().round(3)))
    a[...,:3]=np.clip(cv2.cvtColor(L.astype(np.float32),cv2.COLOR_Lab2RGB),0,1); im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
