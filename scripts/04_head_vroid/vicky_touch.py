# polygonal-anime-modeling / scripts/04_head_vroid/vicky_touch.py
# Origin: Vicky 17 Dec (original file vk/touch.py).
# What: Body texture redrawn by material colour, borders smoothed in 3D across seams.
# Paths to set (relative to the folder you run from): work/vk/body.blend, work/vk/ras.so
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P vicky_touch.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Vicky's body texture redrawn: every texel gets a clean material colour, borders smoothed in 3D space (so they run on across texture seams), folds and panel lines kept.
vk_tex.png (2048) -> out/vicky_body.png (4096)"""
import numpy as np, cv2, time
from scipy.spatial import cKDTree
t0=time.time(); log=lambda *a:print(round(time.time()-t0),*a,flush=True)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(v,np.float32)-a)/(b-a),0,1))
N=2048; pos=np.load('pos2048.npy'); pid=np.load('pid2048.npy').astype(int); src=np.load('src.npy'); lab=cv2.cvtColor(src.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
DK,GR,MG,GD,RD,CR=range(6); NL=6
PAL=np.array([(33,30,39),(124,120,133),(140,48,113),(224,180,92),(166,48,55),(220,212,199)],np.float32)      # suit, armour, magenta, gold, scarf, hair
ok=lambda *l:[i in l for i in range(NL)]
allow={35:ok(DK,GR,CR),5:ok(CR),39:ok(GR),40:ok(GR),45:ok(RD),46:ok(RD),47:ok(RD),57:ok(DK),60:ok(DK),61:ok(DK),62:ok(DK),63:ok(DK),48:ok(DK,GR),33:ok(DK,GR),34:ok(DK,GR),53:ok(DK,MG),54:ok(DK,MG),21:ok(DK,GR,MG),64:ok(DK,GR,MG),19:ok(DK,GR,MG),20:ok(DK,GR,MG),7:ok(DK,GR,MG,GD),8:ok(DK,GR,MG,GD),17:ok(DK,GR,MG,GD),18:ok(DK,GR,MG,GD)}
for i in (1,2,3,4): allow[i]=ok(GR,GD,DK)
for i in (49,50,51,52): allow[i]=ok(MG)
AL=np.ones((100,NL),bool); AL[:,[CR,RD]]=0
for k,v in allow.items(): AL[k]=v
I=np.nonzero(pid>0); p=pos[I]; k=pid[I]; l=lab[I]; n=len(k); C=np.hypot(l[:,1],l[:,2]); log('texels',n)
# how much each texel looks like each material
D=np.zeros((n,NL),np.float32); D[:,DK]=np.maximum(0,l[:,0]-14)*1.0+np.maximum(0,C-8)*1.6; D[:,GR]=abs(l[:,0]-51)*.75+np.maximum(0,C-8)*1.6; D[:,MG]=np.maximum(0,11-np.minimum(l[:,1],40))*2.2+np.maximum(0,l[:,2]-0)*1.2; D[:,GD]=np.maximum(0,20-l[:,2])*1.6+np.maximum(0,60-l[:,0])*.3; D[:,RD]=np.maximum(0,30-l[:,1])*1.2+np.maximum(0,8-l[:,2]); D[:,CR]=np.maximum(0,78-l[:,0])*.9+np.maximum(0,C-14)*.6
RAW=D.argmin(1); D[~AL[k]]=1e3; D[(k==48)&(p[:,2]<.800),DK]=1e3; D[(k==64)&(p[:,2]<1.052),MG]=1e3; D[np.isin(k,(7,8))&(p[:,2]>.655),MG]=1e3; H=np.zeros((n,NL),np.float32); H[np.arange(n),D.argmin(1)]=1
# drawn by rule rather than by picture: skirt and jacket hems, thigh straps, headphone rings (functions of a point, so they can be asked for at any resolution)
cx,cy=-.0015,-.14; F_=lambda t,J=4:np.stack([np.ones_like(t)]+[f(j*t) for j in range(1,J+1) for f in (np.cos,np.sin)],-1); ang=lambda p:np.arctan2(p[:,0]-cx,-(p[:,1]-cy)); outw=lambda p:(p[:,3]*(p[:,0]-cx)+p[:,4]*(p[:,1]-cy))
a_=np.radians(np.arange(-170,180,20)); z_=np.array([.867,.872,.879,.879,.873,.868,.857,.843,.838,.838,.843,.852,.865,.874,.878,.873,.872,.872]); co=np.linalg.lstsq(F_(a_),z_,rcond=None)[0]
sd_hem=lambda p,k:np.where((k==57)&(outw(p)>0),.0050-abs(p[:,2]-F_(ang(p))@co),-.02)
mj=(k==21)&(p[:,2]<1.185)&(abs(p[:,0])<.17)&(outw(p)>.2*0)&(l[:,1]>7)&(l[:,2]<2)&(l[:,0]>13); tj=ang(p[mj]); zj=p[mj,2]; edge=(k==21)&(abs(p[:,0])<.17)&(p[:,2]<1.2); te=ang(p[edge]); ze=p[edge,2]; bins=np.radians(np.arange(-180,180,12)); lo=np.array([np.percentile(ze[abs((te-b+np.pi)%(2*np.pi)-np.pi)<.12],1) if (abs((te-b+np.pi)%(2*np.pi)-np.pi)<.12).sum()>40 else np.nan for b in bins]); g_=np.isfinite(lo); off=np.array([np.median(zj[abs((tj-b+np.pi)%(2*np.pi)-np.pi)<.12])-v if (abs((tj-b+np.pi)%(2*np.pi)-np.pi)<.12).sum()>25 else np.nan for b,v in zip(bins,lo)]); log('jacket hem above its edge, mm',(off*1000).round(0).tolist(),'edge z',lo.round(3).tolist())
OFF=float(np.nanmedian(off)); cj=np.linalg.lstsq(F_(bins[g_],5),lo[g_],rcond=None)[0]
sd_jac=lambda p,k:np.where((k==21)&(abs(p[:,0])<.17)&(p[:,2]<1.2)&(outw(p)>0)&(abs(p[:,5])<.75),.0040-abs(p[:,2]-F_(ang(p),5)@cj-OFF),-.02)
zone_=lambda p,k:(k==48)&(p[:,2]>.69)&(p[:,2]<.800); zone=zone_(p,k); SP={}
for s in (1,-1):
    m=zone&(p[:,0]*s>0); q=p[m]; dk=(l[m][:,0]<30); c=q[:,:2].mean(0); best=(-1e9,)
    for z0 in np.arange(.735,.782,.002):
        for bx in np.arange(-.30,.31,.05):
            for by in np.arange(-.30,.31,.05):
                d=abs(q[::7,2]-(z0+bx*(q[::7,0]-c[0])+by*(q[::7,1]-c[1])))<.0185; sc=dk[::7][d].sum()-1.2*(~dk[::7][d]).sum()
                if sc>best[0]: best=(sc,z0,bx,by)
    SP[s]=(best,c)
def sd_strap(p,k):
    r=np.full(len(p),-.02,np.float32); zn=zone_(p,k)
    for s,(b,c) in SP.items(): m=zn&(p[:,0]*s>0); r[m]=.0175-abs(p[m,2]-(b[1]+b[2]*(p[m,0]-c[0])+b[3]*(p[m,1]-c[1])))
    return r
cup_=lambda p,k:(k==35)&(abs(p[:,0])>.085)&(p[:,2]<1.585)&(p[:,2]>1.44)&(p[:,1]>-.20)&(p[:,1]<-.02)&(abs(p[:,3])>.55)
crad=lambda p:np.hypot(p[:,1]+.112,p[:,2]-1.520)
def rules(P,p,k,w):      # w: width of the soft edge in m
    q=lambda sd:np.clip(.5+sd/w,0,1).astype(np.float32)
    m=k==57; P[m]=0; a=q(sd_hem(p,k)); P[m,MG]=a[m]; P[m,DK]=1-a[m]
    m=(k==21)&(abs(p[:,0])<.17)&(p[:,2]<1.2); a=q(sd_jac(p,k)); low=m&(p[:,2]<F_(ang(p),5)@cj+OFF+.014)&(outw(p)>0)&(abs(p[:,0])>.045); P[low]*=0; P[low,DK]=1; P[m]*=(1-a[m])[:,None]; P[m,MG]+=a[m]
    m=zone_(p,k); a=q(sd_strap(p,k)); P[m]=0; P[m,DK]=a[m]; P[m,GR]=1-a[m]
    m=cup_(p,k)&(crad(p)<.0375)&(P[:,CR]<.5); a=q(.0036-abs(crad(p)-.0325)); P[m]=0; P[m,MG]=a[m]; P[m,GR]=1-a[m]
    return P
# borders: the material shares averaged over a few mm of surface, twice; thin trims keep their width, zigzags go
X=np.concatenate([p[:,:3],p[:,3:]*.010],1).astype(np.float32); X[:,0]+=k*5.
def smooth(W,sig,kn,pts=None,val=None,chunk=400000):
    r=np.zeros((len(X),W.shape[1]),np.float32); T=cKDTree(pts) if pts is not None else TR; v=val if val is not None else W
    for a in range(0,len(X),chunk):
        d,j=T.query(X[a:a+chunk],kn,workers=2); w=np.exp(-.5*(d/sig)**2).astype(np.float32); r[a:a+chunk]=(w[...,None]*v[j]).sum(1)/np.maximum(w.sum(1),1e-9)[:,None]
    return r
rs=np.random.RandomState(1); key=np.floor(X/np.array([.0016]*3+[.006]*3)).astype(np.int64); h_=(key*np.array([73856093,19349663,83492791,39916801,6972593,2097593])).sum(1); u,idx=np.unique(h_,return_index=True); log('cloud',len(idx)); TR=cKDTree(X[idx])
P=smooth(None or H,.0022,24,X[idx],H[idx]); log('pass 1')
sym=np.isin(k,(21,64)); si_=np.nonzero(sym)[0]; mir=X[si_].copy(); mir[:,0]=(2*-.0005-(mir[:,0]-k[si_]*5.))+k[si_]*5.; mir[:,3]*=-1; cs=idx[np.isin(k[idx],(21,64))]; Tm=cKDTree(X[cs]); dm,jm=Tm.query(mir,12,workers=2); wm=np.exp(-.5*(dm/.003)**2).astype(np.float32)+1e-9; near_=(dm[:,0]<.012)
for it,(sg,kn) in enumerate(((.0026,28),(.0030,28),(.0026,28))):
    if it<2: M_=(wm[...,None]*P[cs][jm]).sum(1)/wm.sum(1)[:,None]; P[si_[near_]]=.5*P[si_[near_]]+.5*M_[near_]      # jacket and bodice: both sides carry the same design
    H2=np.zeros_like(P); H2[np.arange(n),P.argmax(1)]=1; H2=.6*H2+.4*P; H2[:,MG]*=1.12; P=smooth(H2,sg,kn,X[idx],H2[idx]); P/=P.sum(1)[:,None]; log('pass',it+2)
    if it==1:      # small stray spots of magenta go
        ii=idx[(P[idx].argmax(1)==MG)&np.isin(k[idx],(21,7,8,17,18,64))]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; pr_=cKDTree(X[ii]).query_pairs(.0045,output_type='ndarray'); cl=connected_components(coo_matrix((np.ones(len(pr_)),pr_.T),shape=(len(ii),)*2))[1]; ar=np.bincount(cl)*1.6**2; log('magenta pieces mm2',np.sort(ar).round()[-14:].tolist()); bad=ii[ar[cl]<np.where(k[ii]==64,200,900)]
        if len(bad): d,_=cKDTree(X[bad]).query(X,1,workers=2,distance_upper_bound=.006); g0=d<.006; P[g0,DK]+=P[g0,MG]; P[g0,MG]=0
for it in range(3):      # long borders between suit and magenta: straighter
    two=(P[:,GR]+P[:,GD]<.06)&(P[:,MG]>.02)&(P[:,DK]>.02)&np.isin(k,(7,8,17,18,21,64,53,54,19,20)); q_=P[idx]; hh=np.zeros_like(q_); hh[np.arange(len(q_)),q_.argmax(1)]=1; hh=.75*hh+.25*q_; hh[:,MG]*=1.10; T_2=X[two]; r_=np.zeros((len(T_2),NL),np.float32)
    d,j=TR.query(T_2,60,workers=2); w=np.exp(-.5*(d/.0048)**2).astype(np.float32); r_=(w[...,None]*hh[j]).sum(1)/w.sum(1)[:,None]; P[two]=r_/r_.sum(1)[:,None]
log('borders straightened'); P=rules(P,p,k,.0066); lb=P.argmax(1); pur=P.max(1); cup=cup_(p,k); DI=0
# colour: the same material's own average nearby, pulled towards one palette; detail: light and dark against that average
rgb=src[I].astype(np.float32); base=np.zeros((n,3),np.float32); Ls=cv2.cvtColor(src,cv2.COLOR_RGB2GRAY)[I].astype(np.float32)+4; LM=np.zeros(n,np.float32); same=(RAW==lb)&(pur>.75); key2=np.floor(X/np.array([.005]*3+[.008]*3)).astype(np.int64); h2=(key2*np.array([73856093,19349663,83492791,39916801,6972593,2097593])).sum(1)
for L_ in range(NL):
    m=lb==L_; s_=same&m
    if m.sum()==0: continue
    _,i2=np.unique(h2[s_],return_index=True); j0=np.nonzero(s_)[0]; inv=np.unique(h2[s_],return_inverse=True)[1].ravel(); cnt=np.bincount(inv); val=np.stack([np.bincount(inv,rgb[j0,c])/cnt for c in range(3)]+[np.bincount(inv,np.log(Ls[j0]))/cnt],1).astype(np.float32); T=cKDTree(X[j0[i2]]); d,j=T.query(X[m],16,workers=2); w=np.exp(-.5*(d/.012)**2)+1e-9; r=(w[...,None]*val[j]).sum(1)/w.sum(1)[:,None]; base[m]=r[:,:3]; LM[m]=r[:,3]
    print(L_,m.sum(),'mean',np.median(r[:,:3],0).round())
log('colours'); mixp=np.array([.45,.45,.93,.80,.70,.65],np.float32)[lb][:,None]; lum=lambda c:c@np.array((.3,.59,.11),np.float32)
pal=PAL[lb]; shade=(lum(base)/np.maximum(np.array([lum(base[lb==i]).mean() if (lb==i).any() else 1 for i in range(NL)])[lb],1)); col=base*(1-mixp)+pal*np.clip(shade,.75,1.2)[:,None]*mixp
fl=np.isin(k,(5,35,39,40))&(lb!=DK); det=np.log(Ls)-LM; th_=np.where(lb==DK,.16,.07); det=np.sign(det)*np.maximum(0,abs(det)-th_); det=np.clip(det,-1.0,.30)*ss(.66,.90,pur); det[fl]=np.clip(det[fl],-.25,.06)*.5; det[(k==48)&(p[:,2]>.655)&(p[:,2]<.80)|(cup&(crad(p)<.040))|(k==57)&(abs(sd_hem(p,k))<.009)]=0; sc_=np.isin(k,(45,46,47)); det[sc_]=np.clip(det[sc_]*.8,-.32,.2)
small=np.isin(k,(6,9,10,11,12,13,14,15,16,22,23,30,31,43,44,55,56,58,59,65,66,67,68)); col[small]=rgb[small]; det[small]=0; pur[small]=1
# the new layout: every texel asks the cloud around it
import bpy,ctypes
bpy.ops.wm.open_mainfile(filepath='work/vk/body.blend'); me=bpy.data.objects['part_body'].data; M=4096; nv=len(me.vertices); V=np.empty(nv*3,np.float32); me.attributes['p0'].data.foreach_get('vector',V); V=V.reshape(-1,3); NR=np.empty(nv*3,np.float32); me.vertices.foreach_get('normal',NR); NR=NR.reshape(-1,3); Fc=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',Fc); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); u2=np.empty(len(me.loops)*2,np.float32); me.uv_layers[1].data.foreach_get('uv',u2); ids=np.round(u2.reshape(-1,3,2)[:,0,0]).astype(np.int32)
q=np.stack([uv[:,0]*M,(1-uv[:,1])*M],1).reshape(-1,6).astype(np.float32); at=np.ascontiguousarray(np.concatenate([V[Fc],NR[Fc]],1).astype(np.float32)); out=np.zeros((M*M,6),np.float32); oid=np.zeros(M*M,np.int32); c_=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t)); L=ctypes.CDLL('work/vk/ras.so'); L.ras(M,len(ids),c_(q,ctypes.c_float),c_(at,ctypes.c_float),6,c_(ids,ctypes.c_int),c_(out,ctypes.c_float),c_(oid,ctypes.c_int))
W=np.nonzero(oid>0)[0]; log('texels on the new layout',len(W)); res=np.zeros((M*M,3),np.float32); Tfull=cKDTree(X); TL={}
for L_ in range(NL):
    m=lb==L_
    if m.any(): inv=np.unique(h2[m],return_inverse=True)[1].ravel(); j0=np.nonzero(m)[0]; cnt=np.bincount(inv); f=lambda a:np.bincount(inv,a[j0])/cnt; TL[L_]=(cKDTree(np.stack([f(X[:,i]) for i in range(6)],1)),np.stack([f(col[:,i]) for i in range(3)],1).astype(np.float32))
light=np.array([0,1,1,1,0,0],bool)
for a in range(0,len(W),500000):
    w_=W[a:a+500000]; p_=out[w_]; k_=oid[w_]; x_=np.concatenate([p_[:,:3],p_[:,3:]*.010],1); x_[:,0]+=k_*5.
    d,j=TR.query(x_,14,workers=2); w=np.exp(-.5*(d/.0016)**2).astype(np.float32)+1e-9; w/=w.sum(1)[:,None]; P_=(w[...,None]*P[idx][j]).sum(1); P_=rules(P_,p_,k_,.0030)
    d,j=Tfull.query(x_,5,workers=2); w=np.exp(-.5*(d/.0008)**2).astype(np.float32)+1e-9; w/=w.sum(1)[:,None]; dt=(w*det[j]).sum(1); sm_=small[j[:,0]]; s_c=(w[...,None]*rgb[j]).sum(1)
    b1=P_.argmax(1); pb=P_.max(1); Q=P_.copy(); Q[np.arange(len(Q)),b1]=-1; b2=Q.argmax(1); ps=Q.max(1); g=pb-ps; w1=ss(0,.20,g)*.5+.5; C_=np.zeros((len(w_),2,3),np.float32)
    for L_,(T,vv) in TL.items():
        for s_,bb in ((0,b1),(1,b2)):
            m=(bb==L_)&((s_==0)|(g<.45))
            if m.any(): d,j=T.query(x_[m],5,workers=2); w=np.exp(-.5*(d/.006)**2)+1e-9; C_[m,s_]=(w[...,None]*vv[j]).sum(1)/w.sum(1)[:,None]
    inkw=(light[b1]&light[b2]&(ps>.15))*(1-ss(.16,.40,g)); r=C_[:,0]*w1[:,None]+C_[:,1]*(1-w1)[:,None]*(g<.45)[:,None]+C_[:,0]*((1-w1)*(g>=.45))[:,None]
    r*=np.exp(dt)[:,None]*(1-.60*inkw)[:,None]; cp=cup_(p_,k_)&(b1!=CR); dd=ss(-.0004,.0004,.0289-crad(p_))*cp; r=r*(1-dd[:,None])+np.array((58,50,66),np.float32)*dd[:,None]; r[sm_]=s_c[sm_]; res[w_]=r
log('painted'); V4=(oid>0).reshape(M,M); res=np.clip(res,0,255); _,lb4=cv2.distanceTransformWithLabels((~V4).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); yy,xx=np.nonzero(V4); lu=np.zeros(lb4.max()+1,np.int64); lu[lb4[yy,xx]]=yy*M+xx; res=res[lu[lb4]]
cv2.imwrite('out/vicky_body.png',(res+.5).astype(np.uint8)[...,::-1]); cv2.imwrite('out/vicky_body.jpg',(res+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); log('DONE')
