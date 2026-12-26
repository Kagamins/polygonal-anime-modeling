"""tex.py: unwraps every part into one atlas, then paints by place: each texel knows where on the figure it lies. The character's module (paint_<x>.py) gives COL (colours), lines(MOD) (seams, marks, scratches typed in the pixels of the drawing), WEAR (how worn each colour is) and HAIR (streak colours)."""
import numpy as np,cv2,xatlas,json,sys,math
from jk import *;import jk
from look import ras
from scipy.ndimage import distance_transform_edt as edt
S_=2048
BASE={'ink':(26,20,24),'gd':(54,50,54),'sod':(40,36,38),'dk':(42,42,50)}
def noise(P,s,seed=0):
    """smooth value noise in space, 0..1"""
    q=P/s+seed*17.3;i=np.floor(q).astype(np.int64);f=q-i;f=f*f*(3-2*f);o=0
    def h(a):n=(a[:,0]*73856093)^(a[:,1]*19349663)^(a[:,2]*83492791)^(seed*2654435761);n=(n^(n>>13))*1274126177;return ((n^(n>>16))&0xffff)/65535.
    for d in range(8):
        e=np.array((d&1,(d>>1)&1,(d>>2)&1));w=np.prod(np.where(e,f,1-f),axis=1);o=o+w*h(i+e)
    return o
def views(P,N,p,G0):
    x,y,z=P.T;py=G0-y;s=N[:,0];r=p.name.endswith('_R') and not p.mirror;x=np.abs(x) if p.mirror else x
    return {'F':(x,py,N[:,2]>.06),'B':(x,py,N[:,2]<-.06),'S':(z,py,(-s if r else s)>.10),'I':(z,py,(-s if r else s)<-.10),'T':(x,-z,N[:,1]>.3)}
def sdist(kind,pts,a,b):
    p=np.array(pts,float);d=np.full(len(a),1e9);n=len(p);q=np.c_[a,b]
    for i in range(n if kind in('poly','soft','fade') else n-1):
        u,v=p[i],p[(i+1)%n];e=v-u;t=np.clip(((q-u)@e)/max(e@e,1e-9),0,1);d=np.minimum(d,np.linalg.norm(q-u-t[:,None]*e,axis=1))
    if kind in('poly','soft','fade'):
        ins=np.zeros(len(a),bool)
        for i in range(n):
            u,v=p[i],p[(i+1)%n];c=((u[1]>b)!=(v[1]>b));ins^=c&(a<(v[0]-u[0])*(b-u[1])/(v[1]-u[1]+1e-12)+u[0])
        d=np.where(ins,-d,d)
    return d
def ao(P,N,parts,posed,far=34.,rays=48,skip=()):
    from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
    V=[]
    for p in parts:
        if p.name in skip:continue
        v,n,f,_,_=p.done();v,_=posed(p,v,n)
        for sg in((1,-1) if p.mirror else (1,)):V.append((v*(sg,1,1))[f])
    sc=rs.EmbreeScene();TriangleMesh(sc,np.concatenate(V).astype(np.float32));rn=np.random.RandomState(1);acc=np.zeros(len(P));t=np.cross(N,np.where(np.abs(N[:,1:2])<.9,(0,1.,0),(1.,0,0)));t/=np.linalg.norm(t,axis=1,keepdims=True);b=np.cross(N,t)
    for k in range(rays):
        r=math.sqrt((k+.5)/rays);ph=k*2.39996+rn.rand(len(P))*6.283;d=t*(r*np.cos(ph))[:,None]+b*(r*np.sin(ph))[:,None]+N*math.sqrt(1-r*r);h=sc.run((P+N*.5).astype(np.float32),d.astype(np.float32),query='DISTANCE');acc+=np.where(h<far,1-h/far,0)
    return acc/rays
def run(parts,M,bm):
    """parts: everything built; M: paint module; bm: body module (posed, G0)"""
    G0=bm.G0;COL={**BASE,**M.COL};body=[p for p in parts if getattr(p,'uv',None) is None];at=xatlas.Atlas();D_=[]
    for p in body:V,N,F,C,B=p.done();D_.append([V,N,F,C,B,getattr(p,'att',None)]);at.add_mesh((V*K*10*getattr(M,'SCALE',lambda n:1.)(p.name)).astype(np.float32),F.astype(np.uint32),N.astype(np.float32))
    co=xatlas.ChartOptions();co.max_cost=3.;co.normal_seam_weight=1.;co.straightness_weight=3.;po=xatlas.PackOptions();po.resolution=S_;po.padding=5;po.bilinear=True;po.rotate_charts=True;at.generate(co,po);print('atlas',at.width,at.height,'charts',at.chart_count,'use %.2f'%at.utilization,'pages',at.atlas_count)
    im=np.zeros((S_,S_,3),np.float32);cov=np.zeros((S_,S_),bool);out=[];LN=M.lines();al=[]
    for i,p in enumerate(body):
        vm,ix,uv=at[i];q=uv.astype(np.float64);out.append((p,vm,ix.astype(int),q));xy=np.c_[q[:,0]*S_,q[:,1]*S_,np.zeros(len(q))];id_,_,bc=ras(xy,ix.astype(np.int32),S_,S_);yy,xx=np.where((id_>=0)&~cov);al.append((i,yy,xx,id_[yy,xx],bc[yy,xx].astype(float)));cov[yy,xx]=True
    P_=[];N_=[];A_=[];B_=[]
    for i,yy,xx,t,b in al:
        V,N,F=D_[i][:3];P=np.einsum('nk,nkj->nj',b,V[F[t]]);n=np.einsum('nk,nkj->nj',b,N[F[t]]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6);P_.append(P);N_.append(n);a,c=bm.posed(body[i],P,n);A_.append(a);B_.append(c)
    AA=np.concatenate(A_);NN=np.concatenate(B_);sub=np.arange(0,len(AA),5);o_=ao(AA[sub],NN[sub],parts,bm.posed,skip=getattr(M,'NOAO',()));AO=np.zeros((S_,S_),np.float32);w=np.zeros((S_,S_),np.float32);Y=np.concatenate([a[1] for a in al]);X=np.concatenate([a[2] for a in al]);AO[Y[sub],X[sub]]=o_;w[Y[sub],X[sub]]=1;AO=cv2.GaussianBlur(AO,(0,0),2.6)/np.maximum(cv2.GaussianBlur(w,(0,0),2.6),1e-4)
    # how far every texel is from the rim of its own piece of colour (for worn edges)
    used=set();GL=np.zeros((S_,S_),np.uint8);WEAR=getattr(M,'WEAR',{});GLOW=getattr(M,'GLOW',());HC=getattr(M,'HAIR',None)
    for (i,yy,xx,t,b),P,N in zip(al,P_,N_):
        p=body[i];C=D_[i][3];keys=sorted(set(C));kc=np.array([keys.index(c) for c in C]);cc=np.array([np.array(COL[k.split('+')[0]],float) for k in keys]);pl=np.array(['+' in k for k in keys]);col=cc[kc[t]];hi=pl[kc[t]];gl=np.array([k.split('+')[0] in GLOW for k in keys])[kc[t]];y=G0-P[:,1]
        col=col*(1+.05*N[:,1:2]-.10*np.clip(-N[:,1:2]-.35,0,1));col=np.where(hi[:,None],col*1.17+6,col)
        wr=np.array([WEAR.get(k.split('+')[0],(0,0))[0] for k in keys])[kc[t]];ch=np.array([WEAR.get(k.split('+')[0],(0,0))[1] for k in keys])[kc[t]]
        if wr.max()>0 or ch.max()>0:
            a=noise(P,26.,1)*.6+noise(P,11.,2)*.4;c=noise(P,4.2,3)*.55+noise(P,1.7,4)*.45;g=np.clip((a-.50)/.16,0,1)*np.clip((c-.40)/.12,0,1)*wr;col=col*(1-g[:,None]*.30)+np.array(getattr(M,'GRIME',(86,58,44)),float)*g[:,None]*.30
            low=np.clip((noise(P,38.,5)-.42)/.3,0,1)*wr;col=col*(1-.16*low[:,None]);e=np.clip((c-(.70-.16*hi))/.03,0,1)*np.clip((noise(P,17.,6)-.46)/.08,0,1)*ch;col=col*(1-e[:,None]*.75)+np.array(getattr(M,'CHIP',(120,100,92)),float)*e[:,None]*.75
        if D_[i][5] is not None and HC and D_[i][5].shape[1]>=4:
            A=np.einsum('nk,nkj->nj',b,D_[i][5][D_[i][2][t]]);tt,s2,br,kd,li=[A[:,q] if q<A.shape[1] else np.zeros(len(A)) for q in range(5)];li=np.round(li);mainc=np.array([k.split('+')[0]==HC['key'] for k in keys])[kc[t]];st=0
            if getattr(p,'shell',False):
                wx,wz,h0,h1=HC['whorl'],HC.get('whorlz',-24.),*HC['band'];a=np.arctan2(P[:,0]-wx,P[:,2]-wz);sw=np.abs(((a*6.5+.3)%1)*2-1);sw2=np.abs(((a*6.5+.62)%1)*2-1);on=(y>h0+13*sw)&(y<h1+15*sw2)&(np.sin(a*4.1+1)>-.25)&(N[:,1]>-.2)&mainc;st=on.astype(float);gr=np.abs(((a*9+np.sin(y*.05)*.4)%1)*2-1);col=col*(1-.30*np.clip((gr-.84)/.08,0,1)*ss(h0-6,h0+6,y))[:,None]
            else:
                top=kd<1.3;sw=np.abs(((s2*1.55+li*.37+.2)%1)*2-1);sw2=np.abs(((s2*1.55+li*.37+.55)%1)*2-1);h0=.27+.05*np.sin(li*2.1);on=(tt>h0+.13*sw)&(tt<h0+.09+.17*sw2)&(np.abs(s2)<.86)&top;st=on.astype(float)*.9
                if 'streak' in HC:e=s2*br;c1=np.clip((e-.42)/.05,0,1)*np.clip((.97-e)/.05,0,1)*ss(.10,.30,tt)*(np.abs(br)>.5)*top;col=col*(1-c1[:,None]*.95)+np.array(HC['streak'],float)*c1[:,None]*.95
                dkk=np.clip((-s2*np.where(np.abs(br)>.5,br,1)-.55)/.06,0,1)*top*ss(.18,.4,tt);col=col*(1-.24*dkk[:,None])
                for q_,l0 in((.0,.42),(.42,.3),(-.45,.5)):li_=np.clip(1-np.abs(s2+q_+.18*np.sin(li*1.7+q_*9))/.075,0,1)*ss(l0,l0+.18,tt)*ss(1.,.9,tt)*top*(np.sin(li*3.3+q_*20)>-.35);col=col*(1-.40*li_[:,None])
            col=col*(1-st[:,None]*.80)+np.array(HC['shine'],float)*st[:,None]*.80
        if hasattr(M,'fx'):col=M.fx(p.name,P,N,np.array([k.split('+')[0] for k in keys])[kc[t]],col)      # the character's own pattern (weave, warning stripes, sheen)
        vw=views(P,N,p,G0);halo=np.zeros(len(P))
        for ln_ in LN:
            nm,v,kind,pts,wd,what=ln_[:6];lim=ln_[6] if len(ln_)>6 else None
            if not p.name.startswith(nm):continue
            if isinstance(v,tuple):                         # ('A', middle x, middle z, radius): points in degrees round an upright axis (0 = front, 90 = outwards) and py
                _,cx,cz,ra=v;xs=P[:,0]*(-1 if p.name.endswith('_R') and not p.mirror else 1);a=np.degrees(np.arctan2(xs-cx,P[:,2]-cz))*ra/57.2958;b_=y;ok=np.ones(len(P),bool);pts=[(u*ra/57.2958,w_) for u,w_ in pts]
            elif v not in vw:continue
            else:a,b_,ok=vw[v]
            if lim is not None:e3=np.abs(P[:,0]) if v in('S','I') else P[:,1] if v=='T' else P[:,2];ok=ok&(e3>lim[0])&(e3<lim[1])
            q=np.array(pts,float);m=ok&(a>q[:,0].min()-9)&(a<q[:,0].max()+9)&(b_>q[:,1].min()-9)&(b_<q[:,1].max()+9)
            if not m.any():continue
            used.add((nm,str(v)));d=sdist(kind,pts,a[m],b_[m]);d=d-wd/2 if kind=='line' else d;k=np.clip(.5-d/.40*.5,0,1)[:,None]
            if kind=='poly' and not isinstance(what,str):k=np.clip(.5-d/1.0*.5,0,1)[:,None]
            if kind=='fade':k=np.clip(.5-d/max(wd,.1),0,1)[:,None];k=k*k*(3-2*k)
            if kind=='soft':                                # soft, broken border: old paint, dirt
                g=noise(P[m],3.2,7)*.6+noise(P[m],1.4,8)*.4;k=np.clip((-d/max(wd,.1)+.5+(g-.5)*2.2)/.5,0,1)[:,None]
            if isinstance(what,str):
                c=np.array(COL[what],float)*np.ones((m.sum(),1))
                if what[:4]=='glow':core=np.clip(-d/1.3,0,1)[:,None];c=np.array(COL[what],float)*(1-core)+np.array(COL[what+'2'],float)*core;h=np.exp(-np.clip(d,0,None)/2.6)*.62;halo[m]=np.maximum(halo[m],h);HK=np.array(COL.get(what+'h',COL['halo']),float);k_=np.clip(.5-(d-1.0)/.4*.5,0,1)[:,None];col[m]=col[m]*(1-k_*.45)
                col[m]=col[m]*(1-k)+c*k;gl[m]|=(k[:,0]>.5) if what[:4]=='glow' else False
            else:col[m]=col[m]*(1-k)+np.clip(col[m]*what,0,255)*k
        h=(halo*(~gl))[:,None]
        if h.max()>0:col=col*(1-h*.55)+np.minimum(col*.55+HK,255)*h*.55
        a=AO[yy,xx]*getattr(M,'AOK',lambda n:1.)(p.name);a=np.where(gl,0,a);GL[yy,xx]=np.where(gl,255*np.array([getattr(M,'GLOWK',{}).get(k.split('+')[0],1.) for k in keys])[kc[t]],0);col=col*(1-np.clip(a*.62,0,.46))[:,None]*np.where(gl,1.,1.02)[:,None];im[yy,xx]=col
    for nm,v in {(l[0],str(l[1])) for l in LN}-used:print('not used',nm,v)
    i_=edt(~cov,return_distances=False,return_indices=True);im=im[i_[0],i_[1]];assert np.isfinite(im).all();im=np.clip(im,0,255).astype(np.uint8);cv2.imwrite('outfit.png',im[...,::-1]);gm=np.clip(im*(cv2.dilate(GL,np.ones((3,3),np.uint8))/255.)[...,None],0,255).astype(np.uint8);cv2.imwrite('glow.png',cv2.resize(gm,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1]);return parts,out,D_
def facepaint(fc,src,dst,marks,G0,tone=None,mark=(96,52,40),neck=None):
    """small marks on the skin (scars, scratches, freckles) laid on the face texture from the front view: (points, width, strength). never shade, mouth or hair shadow"""
    im=cv2.imread(src)[...,::-1].astype(np.float32);h,w=im.shape[:2];k=fc['01 Skull'];uv=k['uv'];xy=np.c_[uv[:,0]*w,uv[:,1]*h,np.zeros(len(uv))]
    if tone is not None:im=im*np.array(tone,np.float32)
    id_,_,b=ras(xy,k['F'].astype(np.int32),w,h);yy,xx=np.where(id_>=0);t=id_[yy,xx];b=b[yy,xx];P=np.einsum('nk,nkj->nj',b,k['V'][k['F'][t]]);N=np.einsum('nk,nkj->nj',b,k['N'][k['F'][t]])
    if neck is not None:
        f,c=neck;a=f(P,N,G0-P[:,1])[:,None];im[yy,xx]=im[yy,xx]*(1-a)+np.array(c,float)*a
    for pts,wd,s in marks:
        q=np.array(pts,float);y=G0-P[:,1];m=(N[:,2]>.2)&(P[:,0]>q[:,0].min()-4)&(P[:,0]<q[:,0].max()+4)&(y>q[:,1].min()-4)&(y<q[:,1].max()+4);d=sdist('line',pts,P[m,0],y[m])-wd/2;a=(np.clip(.5-d/.7,0,1)*s)[:,None];im[yy[m],xx[m]]=im[yy[m],xx[m]]*(1-a)+np.array(mark,float)*a
    cv2.imwrite(dst,np.clip(im,0,255).astype(np.uint8)[...,::-1])
