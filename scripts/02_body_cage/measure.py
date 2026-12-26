# polygonal-anime-modeling / scripts/02_body_cage/measure.py
# Origin: Frame (original file body2/measure.py).
# What: Numbers off the sheet in metres: half widths, arm top/bottom, front/back line, calibrated on drawn joints.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P measure.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""numbers off the sheet, in metres. front: half widths and arm top/bottom; side: front and back line; calibrated on the drawn joints"""
import cv2,numpy as np,json
K=.0019; Y0=988.; XC=511.5; SX=497.
M={k:cv2.imread('m_%s.png'%k,0)>0 for k in('front','left','back','right')}
def runs(a): d=np.diff(np.r_[0,a.astype(int),0]); return list(zip(np.nonzero(d==1)[0],np.nonzero(d==-1)[0]))
row=lambda z:int(round(Y0-z/K)); T={}
# legs and torso from the front
def width(z):
    o=[]
    for v,c in(('front',XC),('back',XC)):
        rr=[(a,b) for a,b in runs(M[v][row(z)]) if b-a>6]; o.append([((a-c)*K,(b-c)*K) for a,b in rr])
    return o
def side(z):
    a=runs(M['left'][row(z)]); b=runs(M['right'][row(z)]); f=min(x[0] for x in a); e=max(x[1] for x in a); rf=max(x[1] for x in b); rb=min(x[0] for x in b); mid=(rf+rb)/2; ml=(f+e)/2
    return ((f-SX)*K,(e-SX)*K),((ml-(rf-mid)-SX)*K,(ml+(mid-rb)-SX)*K)
if __name__=='__main__':
    for z in np.arange(.06,1.60,.03):
        w=width(z); s=side(z); print('%.2f'%z,'front',' '.join('[%.3f %.3f]'%x for x in w[0]),'| side L [%.3f %.3f] R [%.3f %.3f]'%(s[0]+s[1]))
    print('arm'); 
    for x in np.arange(.06,.74,.04):
        o=[]
        for sg in(1,-1):
            c=M['front'][:,int(round(XC+sg*x/K))]; r=[q for q in runs(c) if q[1]<560 or x>.2]; r=r[0]; o+=[(Y0-r[0])*K,(Y0-r[1])*K]
        print('%.2f'%x,np.round(o,3))
