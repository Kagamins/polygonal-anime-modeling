"""look.py [views] : the model in the drawing's own pixels, beside the drawing"""
import numpy as np,cv2,ctypes,sys,os
lib=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ras.so'))  # gcc -O3 -march=native -shared -fPIC ras.c -o ras.so -lm
def ras(v,f,w,h):
    v=np.ascontiguousarray(v,np.float32);f=np.ascontiguousarray(f,np.int32);i=np.empty((h,w),np.int32);z=np.empty((h,w),np.float32);b=np.empty((h,w,3),np.float32);p=lambda a:a.ctypes.data_as(ctypes.c_void_p);lib.ras(p(v),p(f),len(f),w,h,p(i),p(z),p(b));return i,z,b
PAL=dict(rust=(146,86,56),sand=(196,168,126),gr=(124,113,103),gd=(84,76,72),dk=(62,61,62),dk2=(74,73,74),br=(136,108,88),ol=(118,94,66),so=(92,78,62),sod=(60,50,42),fg=(96,92,92),glow=(255,214,84),gdk=(120,62,24),skin=(236,186,144),hair=(58,46,42),hs=(76,60,52),bd=(66,48,40),brd=(96,70,52),rim=(70,52,34),gz=(110,84,60),tee=(250,248,244),lens=(240,196,120))
def rgb(c):
    k=c.split('+')[0];a=np.array(PAL.get(k,(255,0,255)),float);return np.minimum(a*1.22+8,255) if '+' in c else a
def gather(parts,sel=None,pose=None):
    Vs,Ns,Fs,Cs,Is=[],[],[],[],[];n=0;k=0
    for p in parts:
        if sel and not sel(p.name):continue
        V,N,F,C,_=p.done()
        if pose:V,N=pose(p,V,N)
        c=np.array([rgb(x) for x in C])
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
PAL.update({'or':(232,110,32),'or2':(190,82,30),'bk':(62,68,72),'bk2':(78,84,90),'su':(96,96,102),'st':(150,156,172),'st2':(120,126,142),'red':(226,52,40),'rd':(150,28,30),'lamp':(255,64,44),'lampd':(190,70,70),'br':(122,110,100),'br2':(104,86,76),'br3':(136,124,106),'bn':(206,194,190),'wh':(226,232,228),'hz':(226,176,40),'gr':(118,114,112),'gr2':(98,102,106),'skin':(250,204,176),'hair':(120,48,58),'hr2':(190,52,66),'hrd':(70,30,44)})
PAL.update({'vis':(150,210,220),'gi':(48,48,58),'gi2':(58,58,68),'red2':(176,44,66),'mar':(112,28,58),'lil':(150,146,166),'lil2':(190,190,204),'wh2':(196,192,206),'cre':(236,230,214),'ban':(222,212,194),'jade':(44,214,216),'gold':(226,164,56),'pk':(92,92,106),'pk2':(112,112,126),'pk3':(104,104,118),'cy':(120,240,250),'gl_o':(255,150,96),'bk3':(74,78,92),'met':(140,138,150),'yel':(224,170,56),'yo':(176,120,46),'yo2':(196,130,56),'red':(178,74,60),'rv':(132,64,56),'tr':(120,84,72),'trd':(96,62,56),'tr2':(130,104,94),'lab':(120,130,140),'st':(112,112,126),'gp':(146,142,142),'gb':(140,138,152),'gb2':(150,128,118),'go':(128,82,74),'tan':(176,146,124),'stp':(140,122,108),'stp2':(116,98,86),'ord':(150,100,48),'orb':(168,96,50),'or':(212,106,52),'or2':(190,100,58),'orr':(196,92,60),'wir':(70,60,60),'ho':(138,74,58),'hos':(190,130,96),'blu':(86,130,158),'be':(112,76,56),'be2':(134,90,66),'lo':(128,112,100),'ol':(112,104,78),'old':(88,80,62),'ol2':(130,120,88),'su':(64,64,80),'su2':(84,84,98),'su3':(92,92,108),'pa':(80,78,82),'pa2':(96,94,98),'wh':(196,188,186),'wk':(190,176,172),'wy':(166,150,120),'bo':(120,100,82),'bo2':(136,116,94),'bo3':(150,130,106),'bod':(92,78,70),'la':(140,120,100),'so':(100,82,70),'so2':(130,108,92),'gl':(108,86,66),'gl2':(80,62,50),'gf':(140,98,66),'wr':(130,126,142),'wrd':(96,92,108),'gd':(52,48,52),'sod':(60,50,44),'hair':(110,74,58),'hrd':(78,52,44),'gs':(116,114,116),'rim':(200,196,190),'gog':(110,110,118),'gog2':(82,82,92),'len':(200,170,80),'jaw':(200,194,192)})
