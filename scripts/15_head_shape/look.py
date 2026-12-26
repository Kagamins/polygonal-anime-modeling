"""look.py [views] : the model in the drawing's own pixels, beside the drawing"""
import numpy as np,cv2,ctypes,sys
lib=ctypes.CDLL('work/jef/ras.so')
def ras(v,f,w,h):
    v=np.ascontiguousarray(v,np.float32);f=np.ascontiguousarray(f,np.int32);i=np.empty((h,w),np.int32);z=np.empty((h,w),np.float32);b=np.empty((h,w,3),np.float32);p=lambda a:a.ctypes.data_as(ctypes.c_void_p);lib.ras(p(v),p(f),len(f),w,h,p(i),p(z),p(b));return i,z,b
PAL=dict(rust=(146,86,56),sand=(196,168,126),gr=(124,113,103),gd=(84,76,72),dk=(62,61,62),dk2=(74,73,74),br=(136,108,88),ol=(118,94,66),so=(92,78,62),sod=(60,50,42),fg=(96,92,92),glow=(255,214,84),gdk=(120,62,24),skin=(236,186,144),hair=(58,46,42),hs=(76,60,52),bd=(66,48,40),brd=(96,70,52),rim=(70,52,34),gz=(110,84,60),tee=(250,248,244),lens=(240,196,120))
def rgb(c):
    k=c.split('+')[0];a=np.array(PAL.get(k,(255,0,255)),float);return np.minimum(a*1.22+8,255) if '+' in c else a
def gather(parts,sel=None):
    Vs,Ns,Fs,Cs,Is=[],[],[],[],[];n=0;k=0
    for p in parts:
        if sel and not sel(p.name):continue
        V,N,F,C,_=p.done();c=np.array([rgb(x) for x in C])
        for sg in((1,-1) if p.mirror else (1,)):Vs.append(V*(sg,1,1));Ns.append(N*(sg,1,1));Fs.append((F if sg>0 else F[:,::-1])+n);Cs.append(c);Is.append(np.full(len(F),k));n+=len(V);k+=1
    return [np.concatenate(q) for q in(Vs,Ns,Fs,Cs,Is)]
def view(G,M,s,ctr,size,key=(-.35,.55,.76),cull=True):
    """M rows: right, up, towards the viewer"""
    V,N,F,C,I=G;w,h=size;q=V@np.array(M,float).T;p=np.c_[(q[:,0]-ctr[0])*s+w/2,h/2-(q[:,1]-ctr[1])*s,q[:,2]*s]
    if cull:a=p[F];ar=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);keep=ar<0;F=F[keep];C=C[keep];I=I[keep]
    i,z,b=ras(p,F,w,h);m=i>=0;im=np.full((h,w,3),232.);n=np.einsum('hwk,hwkj->hwj',b,N[F[i]]@np.array(M,float).T);n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6);l=n@(np.array(key)/np.linalg.norm(key));t=np.where(l>.30,1.,np.where(l>-.05,.80,.62))+.05*l;im[m]=(C[i]*t[...,None])[m]
    pid=np.where(m,I[i],-1);d=np.zeros((h,w),bool)
    for ax in(0,1):
        a=np.roll(z,1,ax);e=(np.abs(a-z)>s*3.2)|((pid!=np.roll(pid,1,ax))&(np.abs(a-z)>s*.8));d|=e
    im[cv2.dilate(d.astype(np.uint8),np.ones((2,2),np.uint8))>0]=(24,18,18);return im.clip(0,255).astype(np.uint8)[...,::-1]
FR=[(1,0,0),(0,1,0),(0,0,1)];SI=[(0,0,1),(0,1,0),(1,0,0)];BK=[(-1,0,0),(0,1,0),(0,0,-1)]     # the side view looks at his left side turned to face right
SI=[(0,0,1),(0,1,0),(-1,0,0)]
if __name__=='__main__':
    import body_jef as b;P=b.build()
    try:
        import head_jef as hj;P=hj.build(P)
    except ImportError:pass
    G=gather(P);d=cv2.imread('d.jpg');s=1.5;H=int(830*s);A=[cv2.resize(d[40:870,20:650],None,fx=s,fy=s),cv2.resize(d[40:870,670:930],None,fx=s,fy=s),cv2.resize(d[40:870,950:1580],None,fx=s,fy=s)]
    B=[view(G,FR,s,(2,405),(int(630*s),H)),view(G,SI,s,(13,405),(int(260*s),H)),view(G,BK,s,(3,405),(int(630*s),H))]
    cv2.imwrite('look.jpg',np.vstack([np.hstack(A),np.hstack(B)]));cv2.imwrite('look_f.jpg',np.hstack([A[0],B[0]]));cv2.imwrite('look_b.jpg',np.hstack([A[2],B[2]]));cv2.imwrite('look_s.jpg',np.hstack([A[1],B[1],view(G,[(.77,0,-.64),(0,1,0),(.64,0,.77)],s,(2,405),(int(600*s),H))]))
