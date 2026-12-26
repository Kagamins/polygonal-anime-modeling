# polygonal-anime-modeling / scripts/02_body_cage/sheet.py
# Origin: Frame 17 Dec (original file body2/sheet.py).
# What: Rebuild four sheet views from tiles and cut masks.
# Paths to set (relative to the folder you run from): /tmp/claude-tool-results/6aa690c6-7d6e-59f6-bc7e-ddaeddf1a8d1/mcp-remote-devices-blob-17975172
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P sheet.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""put the screen tiles back together: four views at 1024, then masks"""
import cv2,numpy as np,glob
G='/tmp/claude-tool-results/6aa690c6-7d6e-59f6-bc7e-ddaeddf1a8d1/mcp-remote-devices-blob-17975172'; f=lambda k:cv2.imread(glob.glob(G+k+'*')[0])[:468,:625]
S=1.28; up=lambda i:cv2.resize(i,(800,599),interpolation=cv2.INTER_CUBIC)
V={k:np.full((1024,1024,3),254,np.uint8) for k in('front','left','back','right')}
def put(v,i,x0,y0,a=0,w=800): i=up(i)[:,a:a+w]; h=min(1024-y0,i.shape[0]); V[v][y0:y0+h,x0:x0+w]=i[:h]
put('front',f('64561'),112,60); b=f('68379'); put('front',b,312,424,0,400); put('back',f('80518'),112,60); put('back',b,312,424,400,400)
t=f('72172'); b=f('76262'); put('left',t,312,0,0,400); put('left',b,312,424,0,400); put('right',t,312,0,400,400); put('right',b,312,424,400,400)
for k,v in V.items():
    cv2.imwrite(k+'.png',v); g=v.min(2); bg=(g>236).astype(np.uint8); n,l=cv2.connectedComponents(bg,connectivity=4); out=np.isin(l,np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]][np.r_[bg[0],bg[-1],bg[:,0],bg[:,-1]]>0])); m=(~out).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(s[1:,4])).astype(np.uint8)*255; cv2.imwrite('m_'+k+'.png',m); ys,xs=np.nonzero(m); print(k,xs.min(),xs.max(),ys.min(),ys.max())
cv2.imwrite('all.jpg',np.hstack([cv2.resize(np.where(cv2.imread('m_'+k+'.png')[...,:1]>0,V[k],(200,120,60)).astype(np.uint8),(480,480)) for k in V]))
