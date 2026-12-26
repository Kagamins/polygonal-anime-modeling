# polygonal-anime-modeling / scripts/02_body_cage/flow.py
# Origin: Frame (original file body2/flow.py).
# What: Colour flow map of the cage (green rings, white V rows, orange/pink rings).
# Local imports: look (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P flow.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""colour map of the cage: which loop does what (same colours as the reference chart)"""
import numpy as np,cv2,pickle,look
from look import K
d=np.load('cage.npz'); W,G=d['W'],[list(map(int,f)) for f in d['G']]; N,mp=pickle.load(open('names.pkl','rb')); inv={}
for k,v in N.items(): inv.setdefault(v,k); inv.setdefault(mp[v],k)
WH,GN,OR,PK,BL,RD=(235,238,240),(120,175,95),(70,170,245),(215,165,225),(190,145,95),(70,105,225)
def col(f):
    k=[inv[i] for i in f]; t={x[0] for x in k}
    if t=={'Pb'}: return WH
    if 'Pb' in t: return PK
    if t=={'Ps'}: return RD
    if 'Ps' in t: return OR
    if t&{'CL','CA'}: return WH if t in({'CL'},{'CA'}) else OR
    if 'L' in t:
        r=sorted(x[1] for x in k if x[0]=='L'); r=(r[0],r[-1])
        if t=={'L'} and r in((1,2),(4,5),(9,10)): return GN
        if t=={'L'} and r[0]>=3 : return WH
        return WH
    if 'A' in t:
        r=sorted(x[1] for x in k if x[0]=='A'); r=(r[0],r[-1]); return GN if 'T' in t or r in((4,5),(9,10)) else WH
    if t=={'T'}:
        r=(min(x[1] for x in k),max(x[1] for x in k)); c=(min(x[2] for x in k),max(x[2] for x in k))
        if r in((6,7),(4,5),(13,14)): return GN
        if c[0]>=8 and r[0]>=5 : return BL
        return WH
    return WH
C=[col(f) for f in G]; look.XC*=2; look.Y0*=2; look.RXC*=2
o=[]
for v in('front','left','back'):
    im=look.shade(W,G,v,k=K/2,size=2048,wire=(45,45,50),col=C); m=(im!=255).any(2); x=np.nonzero(m.any(0))[0]; y=np.nonzero(m.any(1))[0]; a,b=x[0],x[-1]
    if v!='left': c=(a+b)//2; a,b=c-430,c+430
    else: a-=40; b+=40
    o.append(im[y[0]-30:y[-1]+30,max(0,a):b])
h=min(i.shape[0] for i in o); o=[i[:h] for i in o]; cv2.imwrite('flow.jpg',np.hstack(o),[1,90]); print(np.hstack(o).shape)
