# polygonal-anime-modeling / scripts/03_cage_transfer/look_s.py
# Origin: Cyber Agent (original file ca/look_s.py).
# What: Cage beside and over the turnaround; outline in green on the sheet.
# Local imports: zr (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): /tmp/cg.jpg, /tmp/ov.jpg
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P look_s.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""the cage beside and over the turnaround: wire pictures, and its outline in green on the part-view sheet"""
import numpy as np,cv2,sys
from zr import render
T=cv2.imread('ref/gemini_2_no_coat.png'); SC=1.72/557.; ZY=685.; XF=254.5; XB_=1085.5
def wire(V,F,view,k=.00125,size=(560,1460),z0=1.75,col=(225,222,218),lw=1,xc=None):
    img,zb,P,dp=render(V,F,[col]*len(F),view,k=k,size=size,z0=z0,xc=xc,full=True); H,W=img.shape[:2]; seen=set()
    for f in F:
        for i in range(len(f)):
            e=(min(f[i],f[(i+1)%len(f)]),max(f[i],f[(i+1)%len(f)]))
            if e in seen: continue
            seen.add(e); q=(P[e[0]]+P[e[1]])/2; x,y=int(q[0]),int(q[1])
            if 0<=x<W and 0<=y<H and (dp[e[0]]+dp[e[1]])/2<=zb[y,x]+.004: cv2.line(img,tuple(np.round(P[e[0]]*8).astype(int)),tuple(np.round(P[e[1]]*8).astype(int)),(60,45,45),lw,cv2.LINE_AA,3)
    return img
def over(V,F,view,q=2):
    xc={'front':XF,'back':XB_,'left':None}[view]; big=cv2.resize(T,None,fx=q,fy=q,interpolation=cv2.INTER_CUBIC)
    if view=='left': xc=SIDEX
    m=render(V,F,[(0,0,255)]*len(F),view,k=SC/q,size=(big.shape[1],big.shape[0]),z0=ZY*SC,xc=xc*q,flat=True); hm=((m[...,2]>200)&(m[...,1]<50)).astype(np.uint8); cnt,_=cv2.findContours(hm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); o=big.copy(); cv2.drawContours(o,cnt,-1,(0,200,0),2); return o
SIDEX=616+.232/SC      # her toe tip (y -0.20 in the model, a little further on the sheet) at the left edge of the side figure
if __name__=='__main__':
    d=np.load('cage.npz'); S,H=d['S'],[list(f) for f in d['H']]; G=[list(f) for f in d['G']]; n=len(d['W'])
    a=[wire(S[:n],G,v) for v in('front','left','back')]; cv2.imwrite('/tmp/cg.jpg',np.hstack(a),[1,88])
    o=[over(S,H,'front')[:,0:1040],over(S,H,'left')[:,1180:1480],over(S,H,'back')[:,1640:2700]]; cv2.imwrite('/tmp/ov.jpg',cv2.resize(np.hstack(o),None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA),[1,88])
