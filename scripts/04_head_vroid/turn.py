# polygonal-anime-modeling / scripts/04_head_vroid/turn.py
# Origin: Leon v2 (original file cast/turn.py).
# What: Traces a bald-head turnaround: jaw outline, profile, jaw line.
# Paths to set (relative to the folder you run from): project/sheets/sheet_head_v2.png, /tmp/tr.png
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P turn.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Leon's bald-head turnaround traced: jaw outline (front), profile and jaw line (side). Units: pupil distances, measured from the eye line. -> turn_leon.npz"""
import cv2,numpy as np
from scipy.ndimage import gaussian_filter1d as g1
a=cv2.imread('project/sheets/sheet_head_v2.png'); k=a.shape[1]/2000.; H=a.shape[0]
PL,PR,EY=211*k,347*k,369*k; d=PR-PL; cx=279.5*k
line=(a.max(2)<130)   # dark outline ink
ink=lambda y,x0,x1:[x for x in range(int(x0),int(x1)) if line[int(y),x]]
zs=[];hw=[]
for y in np.arange(EY-110*k,557*k,2*k):      # front: outermost ink either side; under the jaw corner follow the V, not the neck
    t=y/k
    if t<486: l=ink(y,120*k,250*k); r=ink(y,310*k,440*k); xl,xr=(min(l),max(r)) if l and r else (None,None)
    else:
        f=lambda q,s:(cx+s*(95-(q-486)/71*95)*k); L=ink(y,cx-98*k,cx-2*k); R=ink(y,cx+2*k,cx+98*k)
        L=[x for x in L if a[int(y),min(int(x+6*k),a.shape[1]-1)].max()>150]; R=[x for x in R if a[int(y),int(x-6*k)].max()>150]
        # jaw line = ink nearest to the previous height, moving inward
        pl,pr=cx-hw[-1]*d,cx+hw[-1]*d; L=[x for x in L if pl-2*k<=x<=pl+16*k*(1+(t>540)*2)]; R=[x for x in R if pr-16*k*(1+(t>540)*2)<=x<=pr+2*k]; xl,xr=(min(L),max(R)) if L and R else (None,None)
    if xl is None: continue
    zs.append((y-EY)/d); hw.append((xr-xl)/2/d)
zs,hw=np.array(zs),np.array(hw); chin=557*k; 
# side view (faces left): front-most ink per height
pz=[];py=[]
for y in np.arange(150*k,547*k,2*k):
    l=ink(y,555*k,700*k)
    if l: pz.append((y-EY)/d); py.append(min(l)/d)
py=np.array(py); pz=np.array(pz); br=py[np.argmin(abs(pz-0.0))]; py=py-br
np.savez('turn_leon.npz',z=zs,w=hw,R=(chin-EY)/d,pz=pz,py=py)
print('R',round((chin-EY)/d,3)); print('half width',[(round(float(z),2),round(float(w),2)) for z,w in zip(zs[::7],hw[::7])]); print('profile',[(round(float(z),2),round(float(w),2)) for z,w in zip(pz[::10],py[::10])])
o=a.copy()
for z,w in zip(zs,hw):
    for s in(-1,1): cv2.circle(o,(int(cx+s*w*d),int(EY+z*d)),int(3*k),(0,0,255),-1)
for z,y in zip(pz,py): cv2.circle(o,(int((y+br)*d),int(EY+z*d)),int(3*k),(0,160,0),-1)
cv2.imwrite('/tmp/tr.png',cv2.resize(o[int(120*k):int(640*k),int(80*k):int(960*k)],(1500,int(1500*520/880))))
