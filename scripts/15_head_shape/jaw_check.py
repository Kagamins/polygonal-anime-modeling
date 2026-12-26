# outline and dent numbers of a head, front and at 40 degrees
"""jaw_check.py: front outline and three-quarter cheek line. Heights in E above the chin, widths in E. dent = deepest inward dent of the outline between cheekbone and chin against its own convex hull, in mm."""
import sys;from head_shape import *;from headlib import *;import rim as R_
from scipy.spatial import ConvexHull
hs=np.arange(.06,1.21,.02)
def outline(v,f,fr,yaw,mm=.0005):
    a=np.radians(yaw);ax=[[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]];lo=np.array([-.16,fr['chin']-.01]);D,_=raster(v-[fr['x0'],0,0],f,ax,lo,lo+[.32,.2],mm);o=[]
    for h in hs:
        r=np.where(np.isfinite(D[int((h*fr['e']+.01)/mm)]))[0];o.append((r.min()*mm-.16,r.max()*mm-.16) if len(r) else (np.nan,np.nan))
    return np.array(o)/fr['e']
def dent(w,e):
    p=np.c_[w,hs];k=(hs>=.06)&(hs<=.95);p=p[k];H=ConvexHull(np.r_[p,[[-1,p[0,1]],[-1,p[-1,1]]]]);x=[max(0,-max(q[0]*a+q[1]*b+c for a,b,c in H.equations if a>1e-6)) for q in p];i=int(np.argmax(x));return x[i]*e*1000,p[i,1]
def rep(name,v,f,E,fr=None):
    fr=fr or fc.frame(v,f,E);o=outline(v,f,fr,0);w=(o[:,1]-o[:,0])/2;q=outline(v,f,fr,-40);c=np.maximum(q[:,1],0);c2=-outline(v,f,fr,40)[:,0];c=(c+c2)/2;at=lambda a,h:round(float(np.interp(h,hs,a)),2);g=[.1,.2,.3,.4,.5,.6,.7,.8,.9,1.0,1.1]
    print('%-14s E %.0f mm | front half width'%(name,fr['e']*1000),[at(w,h) for h in g],'dent %.1f mm at %.2f'%dent(w,fr['e']),'| cheek line at 40 deg',[at(c,h) for h in g],'dent %.1f mm at %.2f'%dent(c,fr['e']));return w,c,fr
if __name__=='__main__':
    print('heights',[.1,.2,.3,.4,.5,.6,.7,.8,.9,1.0,1.1]);exec(open('m1.py').read().split('for k,(p,g)')[0])
    for k in H:
        G=Glb(U+H[k][0]);S,F=G.part('01 Skull');E,_=G.part(H[k][1]);v,f,_=R_.weld(S,F);rep(k+' now',v,f,E)
    for k,q in(('silver','c1'),('cyber','c2'),('scarlet','')):
        z=np.load(f'{k}_head2_{q}.npz' if q else 'scarlet_head.npz');rep(k+' test',z['v'],z['f'],Glb(U+H[k][0]).part(H[k][1])[0])
