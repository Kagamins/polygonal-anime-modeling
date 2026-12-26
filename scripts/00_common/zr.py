# polygonal-anime-modeling / scripts/00_common/zr.py
# Origin: hair and outfit checks (original file ca/zr.py).
# What: Tiny numpy z-buffer renderer (no Blender): correct overlaps, per-face colours, wire overlay.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P zr.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""small z-buffer renderer, so overlapping locks are judged as they really are"""
import numpy as np
def render(V,F,col,view,k=.0005,size=(700,700),z0=1.79,xc=None,bg=255,flat=None,full=False):
    W,H=size; xc=W/2 if xc is None else xc; ax={'front':(0,1,1),'back':(0,1,-1),'left':(1,0,1),'right':(1,0,-1),'top':(0,2,1)}
    if view=='front': u=V[:,0]/k+xc; v=(z0-V[:,2])/k; dp=V[:,1]; d=np.array((0,-1.,0))
    elif view=='back': u=-V[:,0]/k+xc; v=(z0-V[:,2])/k; dp=-V[:,1]; d=np.array((0,1.,0))
    elif view=='left': u=V[:,1]/k+xc; v=(z0-V[:,2])/k; dp=-V[:,0]; d=np.array((1.,0,0))
    elif view=='right': u=-V[:,1]/k+xc; v=(z0-V[:,2])/k; dp=V[:,0]; d=np.array((-1.,0,0))
    elif view=='top': u=V[:,0]/k+xc; v=(V[:,1]+.2)/k; dp=-V[:,2]; d=np.array((0,0,1.))
    elif view=='q34': a=np.radians(35); u=(V[:,0]*np.cos(a)-V[:,1]*np.sin(a))/k+xc; v=(z0-V[:,2])/k; dp=V[:,0]*np.sin(a)+V[:,1]*np.cos(a); d=np.array((-np.sin(a),-np.cos(a),0))
    elif view=='b34': a=np.radians(145); u=(V[:,0]*np.cos(a)-V[:,1]*np.sin(a))/k+xc; v=(z0-V[:,2])/k; dp=V[:,0]*np.sin(a)+V[:,1]*np.cos(a); d=np.array((-np.sin(a),-np.cos(a),0))
    L=d*.62+np.array((0,0,.55))+np.cross(d,(0,0,1.))*.35; L/=np.linalg.norm(L)
    img=np.full((H,W,3),bg,np.uint8); zb=np.full((H,W),1e9,np.float32); T=[]; C=[]
    for f,c in zip(F,col):
        f=list(f)
        for i in range(1,len(f)-1): T.append((f[0],f[i],f[i+1])); C.append(c)
    T=np.array(T); C=np.array(C,float); P=np.stack([u,v],1); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; sh=.42+.58*np.clip(np.abs(n@L),0,1)
    for t in range(len(T)):
        a,b,c=P[T[t]]; x0=max(int(min(a[0],b[0],c[0])),0); x1=min(int(max(a[0],b[0],c[0]))+1,W-1); y0=max(int(min(a[1],b[1],c[1])),0); y1=min(int(max(a[1],b[1],c[1]))+1,H-1)
        if x1<x0 or y1<y0: continue
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-9: continue
        xs,ys=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); w0=((b[1]-c[1])*(xs-c[0])+(c[0]-b[0])*(ys-c[1]))/den; w1=((c[1]-a[1])*(xs-c[0])+(a[0]-c[0])*(ys-c[1]))/den; w2=1-w0-w1; m=(w0>=-1e-4)&(w1>=-1e-4)&(w2>=-1e-4)
        if not m.any(): continue
        z=w0*dp[T[t,0]]+w1*dp[T[t,1]]+w2*dp[T[t,2]]; zz=zb[y0:y1+1,x0:x1+1]; m&=z<zz; zz[m]=z[m]; img[y0:y1+1,x0:x1+1][m]=(C[t]*(1 if flat else sh[t])).astype(np.uint8)
    return (img,zb,P,dp) if full else img
