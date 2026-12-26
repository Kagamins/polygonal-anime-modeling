# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_tint.py
# Origin: cast (original file hb/tint.py).
# What: Texels of one kind inside chosen faces take the colour of the rest of their face.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_tint.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""texels of one kind inside chosen faces take the colour of the rest of their face"""
import numpy as np,cv2
def swap(me,faces,test,default=None,uvn=0):
    im=[q.image for m in me.materials for q in m.node_tree.nodes if q.type=='TEX_IMAGE'][0]; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); uv=me.uv_layers[uvn].data; n=0; B=test(a[...,:3]); B=cv2.dilate(B.astype(np.uint8),np.ones((5,5),np.uint8))>0; G=[]
    J=[]
    for p in faces:
        q=np.array([uv[l].uv[:] for l in p.loop_indices])%1*(w,h); x0,y0=np.floor(q.min(0)-2).astype(int).clip(0); x1,y1=np.ceil(q.max(0)+3).astype(int); x1,y1=min(x1,w),min(y1,h)
        if x1-x0>w*.4 or y1-y0>h*.4 or x1<=x0 or y1<=y0: continue
        M=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillConvexPoly(M,((q-(x0,y0))*16).round().astype(np.int32),1,cv2.LINE_8,4); M=cv2.dilate(M,np.ones((3,3),np.uint8))>0; b=B[y0:y1,x0:x1]&M; g=M&~B[y0:y1,x0:x1]; t=a[y0:y1,x0:x1]; c=np.median(t[g][:,:3],0) if g.sum()>12 else None
        if c is not None: G.append(c)
        if b.any(): J.append((x0,y0,x1,y1,b,c))
    d=np.array(default if default is not None else np.median(G,0))
    for x0,y0,x1,y1,b,c in J: a[y0:y1,x0:x1,:3][b]=d if c is None else c; n+=int(b.sum())
    im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); return n

def scale(me,faces,test,src,dst,k=1.3):
    """texels of the faces that pass the test keep their shading but move from one colour to another"""
    im=[q.image for m in me.materials for q in m.node_tree.nodes if q.type=='TEX_IMAGE'][0]; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); uv=me.uv_layers[0].data; M=np.zeros((h,w),np.uint8)
    for p in faces: q=np.array([uv[l].uv[:] for l in p.loop_indices])%1*(w,h); (np.ptp(q,0).max()<w*.3) and cv2.fillConvexPoly(M,(q*16).round().astype(np.int32),1,cv2.LINE_8,4)
    M=(cv2.dilate(M,np.ones((3,3),np.uint8))>0)&test(a[...,:3]); L=cv2.cvtColor(a[...,:3].copy(),cv2.COLOR_RGB2Lab); A,B=[cv2.cvtColor(np.array([[c]],np.float32),cv2.COLOR_RGB2Lab)[0,0] for c in (src,dst)]; T=L.copy(); T[...,0]=np.clip(B[0]+(L[...,0]-A[0])*k,8,98); T[...,1:]=B[1:]; m=cv2.GaussianBlur(M.astype(np.float32),(0,0),.8)[...,None]; L=L*(1-m)+T*m
    a[...,:3]=np.clip(cv2.cvtColor(L.astype(np.float32),cv2.COLOR_Lab2RGB),0,1); im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); return int(M.sum())
