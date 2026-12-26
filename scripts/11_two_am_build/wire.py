import sys,cv2,numpy as np;sys.path.insert(1,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from outc5 import *
import coat5
coat5.build();DONE={id(p):finish(p) for p in PARTS};S=1150;H_=1.86
def draw(az,skip=()):
    im=np.full((int(H_*S/1.0)//1*1,1500,3),245,np.uint8);h=im.shape[0];ca,sa=math.cos(az),math.sin(az);Q=[]
    for p in PARTS:
        if 'line' in p.name or 'Inset' in p.name or p.name in skip:continue
        V,W,F,C,N=DONE[id(p)]
        for sg in((1,-1) if p.mirror else (1,)):
            v=V*(sg,1,1);x=v[:,0]*ca+v[:,1]*sa;d=-v[:,0]*sa+v[:,1]*ca
            for f,c in zip(F,C):
                f=f if sg>0 else f[::-1];P=np.c_[x[f],v[f,2]];a=0.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])
                if a<=0:continue
                Q.append((d[f].mean(),np.c_[750+P[:,0]*S,h-12-P[:,1]*S],COL[c]))
    Q.sort(key=lambda q:-q[0])
    for _,P,c in Q:P=np.int32(P*16);col=tuple(int(170+.33*k) for k in c[::-1]);cv2.fillPoly(im,[P],col,cv2.LINE_AA,4);cv2.polylines(im,[P],True,(60,45,60),1,cv2.LINE_AA,4)
    return im
a=[draw(0),draw(math.pi),draw(0,('14 Coat','19 Sleeves_L','19 Sleeves_R','17 Train','13 Stand collar'))]
cv2.imwrite(sys.argv[1],cv2.resize(np.hstack([x[300:] for x in a]),None,fx=.6,fy=.6,interpolation=3),[1,90])
