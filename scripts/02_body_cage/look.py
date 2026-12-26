# polygonal-anime-modeling / scripts/02_body_cage/look.py
# Origin: Frame (original file body2/look.py).
# What: Draws cage or smooth body over the sheet and prints the outline error.
# Local imports: cage (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P look.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""draw cage or smooth body over the sheet, and print the outline error"""
import sys,numpy as np,cv2
from cage import *
def shade(W,F,view,k=K,size=1024,wire=None,col=None):
    ax=dict(front=(0,2,1,1),back=(0,2,-1,-1),left=(1,2,0,1),right=(1,2,0,-1))[view]
    c={'front':XC,'back':XC,'left':497.,'right':None}[view]
    u=W[:,0]/k*(1 if view=='front' else -1)+XC if view in('front','back') else (W[:,1]/k+497 if view=='left' else -W[:,1]/k+RXC)
    v=Y0-W[:,2]/k; P=np.stack([u,v],1); T=[]
    img=np.full((size,size,3),255,np.uint8); n=np.array([np.cross(W[f[2]]-W[f[0]],W[f[3]]-W[f[1]]) for f in F]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    d=dict(front=(0,-1,0),back=(0,1,0),left=(1,0,0),right=(-1,0,0))[view]; d=np.array(d,float); L=d*.6+np.array((0,0,.5)); L+=np.array((.35,0,0)) if view in('front','back') else np.array((0,-.35,0)); L/=np.linalg.norm(L)
    z=np.array([W[f].mean(0)@d for f in F]); m=n@d
    for i in np.argsort(z):
        if m[i]<=0: continue
        g=.45+.55*max(0,n[i]@L); cc=np.array(col[i] if col is not None else (205,200,196))*g; p=np.round(P[F[i]]*16).astype(np.int32); cv2.fillPoly(img,[p],cc.tolist(),cv2.LINE_AA,4); 
        if wire: cv2.polylines(img,[p],True,wire,1,cv2.LINE_AA,4)
    return img
rr=[q for q in runs(M['right'][int(Y0-1.11/K)])][0]; ll=[q for q in runs(M['left'][int(Y0-1.11/K)])][0]; RXC=sum(rr)/2+((ll[0]+ll[1])/2-497)
def err(W,F):
    o={}
    for v in('front','back','left','right'):
        a=(shade(W,F,v)!=255).any(2); e=[]
        for z in np.arange(.17,1.40,.01):
            y=int(round(Y0-z/K)); A=[r for r in runs(a[y]) if r[1]-r[0]>3]; Bq=[r for r in runs(M[v][y]) if r[1]-r[0]>3]
            if not A: continue
            if v in('front','back') and z>1.27: continue
            if v in('left','right') and (z>1.26 or z<.24): continue
            A=[min(x[0] for x in A),max(x[1] for x in A)]; Bq=[min(x[0] for x in Bq),max(x[1] for x in Bq)]; e+=[abs(A[0]-Bq[0])*K*1000,abs(A[1]-Bq[1])*K*1000]
        o[v]=(np.mean(e),np.max(e))
    return o
if __name__=='__main__':
    W,S,G,H,X,N,mp=fitted(); print(len(W),'points',len(G),'quads',len(H),'after one step'); np.savez('cage.npz',W=W,S=S,G=np.array(G),H=np.array(H),X=X)
    R=[]
    for v in('front','left','back'):
        im=shade(W,G,v,wire=(60,60,60)); s=shade(S,H,v); sh=cv2.imread(v+'.png'); mix=np.where((s!=255).any(2)[...,None],cv2.addWeighted(s,.5,sh,.5,0),sh); a,b=(290,735) if v!='left' else (330,670)
        R+=[im[130:1000,a:b],mix[130:1000,a:b]]
    cv2.imwrite('look.jpg',np.hstack(R))
