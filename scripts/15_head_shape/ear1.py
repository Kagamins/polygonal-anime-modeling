# simple ear set into a finished head
import numpy as np,cv2,rim as R_;from headlib import *;from head_shape import *;exec(open('m1.py').read().split('for k,(p,g)')[0]);exec(open('shade.py').read())
S,F=Glb(U+H['mike'][0]).part('01 Skull');v,f,_=R_.weld(S,F);E,_=Glb(U+H['mike'][0]).part(H['mike'][1]);ey=E[:,1].mean();x0=(E[:,0].min()+E[:,0].max())/2
top,bot,front,h=ey+.030,ey-.038,.0225,.068;JOIN=[]
def stitch(A,B):
    """closed rings A (many) and B (few), both in order: one row of triangles; (0,i) = ring A, (1,j) = ring B"""
    c=B.mean(0);an=lambda P:np.arctan2(P[:,1]-c[1],P[:,2]-c[2]);a=np.unwrap(an(A));b=np.unwrap(an(B));s=np.sign(a[-1]-a[0]);assert s==np.sign(b[-1]-b[0]);j0=int(np.argmin(np.abs((b-a[0]+np.pi)%(2*np.pi)-np.pi)));b=np.roll(b,-j0);b=np.unwrap(b);b+=2*np.pi*np.round((a[0]-b[0])/(2*np.pi));T=[];i=j=0;n,m=len(A),len(B)
    while i<n or j<m:
        ni=s*((a[i+1] if i+1<n else a[0]+s*2*np.pi)) if i<n else 1e9;nj=s*((b[j+1] if j+1<m else b[0]+s*2*np.pi)) if j<m else 1e9
        if ni<=nj:T.append(((0,i%n),(1,(j+j0)%m),(0,(i+1)%n)));i+=1
        else:T.append(((0,i%n),(1,(j+j0)%m),(1,(j+j0+1)%m)));j+=1
    return T
V=v.copy();Fc=f.copy();n_old=0;hull=np.c_[front-EAR[:,0]*.64*h,bot+EAR[:,1]*h];c0=hull.mean(0);big=np.float32(c0+(hull-c0)*1.3)
for sgn in(1,-1):
    ce=V[Fc].mean(1);inn=np.array([cv2.pointPolygonTest(big,(float(z),float(y)),False)>=0 for y,z in ce[:,1:3]])&(sgn*(ce[:,0]-x0)>.055);n_old+=inn.sum();Fc=Fc[~inn]
    co=R_.comps(len(V),Fc)[Fc[:,0]];Fc=Fc[co==np.bincount(co).argmax()]
    Ls=[l for l in boundary(Fc) if len(l)>12 and sgn*(V[l][:,0].mean()-x0)>.05 and abs(V[l][:,1].mean()-(ey-.004))<.02 and abs(V[l][:,2].mean()-c0[0])<.02];L=max(Ls,key=len);P=V[L]
    ev,eq=ear(h);w=np.c_[x0+sgn*0*ev[:,0],bot+ev[:,1],front-ev[:,0]];
    from scipy.spatial import cKDTree
    k=cKDTree(P[:,1:]).query(w[:10,1:],k=4);bx=(P[k[1]][:,:,0]/np.maximum(k[0],1e-4)).sum(1)/(1/np.maximum(k[0],1e-4)).sum(1);base=np.tile(bx,5);w[:,0]=base+sgn*ev[:,2]
    A=P
    B=w[:10];o=np.arange(10)
    try:T=stitch(A,B)
    except AssertionError:o=o[::-1];T=stitch(A,B[::-1])
    b0=len(V);V=np.r_[V,w];mp=lambda q:L[q[1]] if q[0]==0 else b0+o[q[1]];new=[[mp(q) for q in t] for t in T];q=eq+b0;q2=[[a,b,c] for a,b,c,d in q]+[[a,c,d] for a,b,c,d in q]
    q2=np.array(q2);nr=np.cross(V[q2[:,1]]-V[q2[:,0]],V[q2[:,2]]-V[q2[:,0]]);inside=V[q2].mean(1)-(w.mean(0)-[sgn*.01,0,0]);
    if (nr*inside).sum(1).sum()<0:q2=q2[:,::-1]
    new=np.array(new);Fc=np.r_[Fc,new,q2];JOIN+=[*L,*range(b0,b0+10)];print('side',sgn,'hole',len(L),'join tris',len(new),'ear tris',len(q2))
W=np.zeros(len(V));ear_=np.arange(len(V))>=len(v);W[JOIN]=1;r=set(JOIN)
for g in(.9,.7,.4):
    a=np.unique(Fc[np.isin(Fc,list(r)).any(1)]);W[a]=np.maximum(W[a],g);r|=set(a.tolist())
W[ear_]=0;W[[j for j in JOIN if j>=len(v)]]=.5;V=settle(V,Fc,W,40)
print('old ear faces, both',n_old,'new, both',2*88,'head',len(f),'->',len(Fc))
def pic(V,F,yaw,c,half,mm,wire):
    im,D,I=shade(V,F,yaw,c=c,half=half,mm=mm)
    if wire:
        a=np.radians(yaw);ax=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);q=(V@ax.T)[:,:2];q=(q-np.array([(ax@c)[0],c[1]])+half)/mm
        for t in np.unique(I[I>=0]):
            p=q[F[t]].copy();p[:,1]=im.shape[0]-1-p[:,1];cv2.polylines(im,[np.int32(np.round(p*8))],True,(90,50,60),1,cv2.LINE_AA,3)
    return im
c=np.array([x0,ey-.004,.0]);rows=[]
for A_,B_ in((v,f),(V,Fc)):rows.append(np.hstack([pic(A_,B_,-90,c,.05,.0002,1),pic(A_,B_,-90,c,.05,.0002,0),pic(A_,B_,-50,c+[-.07,0,.01],.05,.0002,0),pic(A_,B_,0,c+[.085,0,0],.05,.0002,0)]))
cv2.imwrite('ear1.jpg',np.vstack(rows));np.savez('mike_ear.npz',v=V,f=Fc)
