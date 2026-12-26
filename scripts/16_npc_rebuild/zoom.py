"""zoom.py out.jpg view x0 y0 x1 y1 scale [view ...] : the model beside the drawing. views f b s(the drawn side) q r(3/4) t(top) i(other side). Reads view.json in the working folder: module names, reference picture, its scale and the middles of the views"""
import sys,os,json,importlib,numpy as np,cv2;sys.path[:0]=[os.getcwd(),os.path.dirname(os.path.abspath(__file__))];from look import *
C=json.load(open('view.json'))
def model(head=True):
    b=importlib.import_module(C['body']);P=b.build()
    if head:P=importlib.import_module(C['head']).build(P)
    return b,P
def run(out,shots,head=True,sel=None):
    b,P=model(head);G=gather(P,sel,b.posed);c,s_=np.cos,np.sin;R=[];G0=b.G0;sd=C.get('sdir',1)
    M=dict(f=FR,b=BK,s=[(0,0,sd),(0,1,0),(-sd,0,0)] if C.get('sfrom',1)<0 else [(0,0,-1),(0,1,0),(1,0,0)] if sd<0 else [(0,0,1),(0,1,0),(-1,0,0)],q=[(c(.7),0,-s_(.7)),(0,1,0),(s_(.7),0,c(.7))],p=[(c(-.7),0,-s_(-.7)),(0,1,0),(s_(-.7),0,c(-.7))],r=[(c(2.5),0,-s_(2.5)),(0,1,0),(s_(2.5),0,c(2.5))],t=[(1,0,0),(0,0,-1),(0,1,0)],i=[(0,0,1),(0,1,0),(-1,0,0)])
    D=cv2.imread(C['ref']);k=C['k']
    for v,x0,y0,x1,y1,s in shots:
        s=float(s);x0,y0,x1,y1=[float(q) for q in(x0,y0,x1,y1)];w,h=int((x1-x0)*s),int((y1-y0)*s);off=C.get('zoff',0) if v=='s' else 0
        a=view(G,M[v],s,((x0+x1)/2-off,G0-(y0+y1)/2) if v!='t' else ((x0+x1)/2,-(y0+y1)/2),(w,h));L=[a]
        if v in C['mid']:ox=C['mid'][v];im=D[int(y0*k):int(y1*k),max(0,int((x0+ox)*k)):int((x1+ox)*k)];L=[cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)]+L
        R.append(np.hstack(L))
    H=max(r.shape[0] for r in R);R=[cv2.copyMakeBorder(r,0,H-r.shape[0],0,6,cv2.BORDER_CONSTANT) for r in R];cv2.imwrite(out,np.hstack(R),[1,90])
if __name__=='__main__':
    a=sys.argv[2:];run(sys.argv[1],[a[i:i+6] for i in range(0,len(a),6)],head='NOHEAD' not in os.environ)
