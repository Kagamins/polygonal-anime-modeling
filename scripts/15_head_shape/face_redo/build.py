"""build.py: python build.py leon silver protag  -> gd/new_<k>.scn : the redone face on the character's own body (same skeleton, clips, expression names)."""
import os,cv2,shutil,subprocess;import cast;from fit import *;import fit;from warp import step1;from facemap import frames,ANGLE;import facemap as fm
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
KEYS={'Blink.L':[('Fcl_EYE_Close_L',1)],'Blink.R':[('Fcl_EYE_Close_R',1)],'HalfLid':[('Fcl_EYE_Close',.42)],'Resolve':[('Fcl_BRW_Angry',.7),('Fcl_EYE_Angry',.6)],'Focus':[('Fcl_BRW_Angry',.7),('Fcl_EYE_Angry',.6)],'Doubt':[('Fcl_BRW_Sorrow',.9),('Fcl_EYE_Sorrow',.6)],'Surprise':[('Fcl_BRW_Surprised',1),('Fcl_EYE_Surprised',.8)],'Smile':[('Fcl_MTH_Fun',1)],'Frown':[('Fcl_MTH_Sorrow',1)],'Shout':[('Fcl_MTH_A',1),('Fcl_BRW_Angry',.8)],'MouthWide':[('Fcl_MTH_I',.6),('Fcl_MTH_A',.7)],'MouthNarrow':[('Fcl_MTH_U',1)]}
IN=dict(leon=.04,silver=.13,protag=.06)     # below the chin the neck draws in under the collar of the suit
# --- the rest of the cast: ear, colour of the scalp, colour of the neck under the jaw, part of the old neck that goes
CF={'leon':dict(ear=1,scalp=1,dk=(56,50,48),ns=None),'silver':dict(ns='02 Neck',drop=['02 Neck']),'protag':dict(ear=1,scalp=1,dk=(40,32,30),ns='02 Neck seal')}
K_=(28,24,24);W2=(228,222,220)
CF.update(oracle=dict(scalp=1,dk=(38,42,46)),innkeeper=dict(ear=1,scalp=1,dk=(98,106,116)),solia=dict(ear=1,scalp=1,dk=K_),vicky=dict(scalp=1,dk=K_),jokerina=dict(dk=K_,mask=1),griffena=dict(dk=K_,mask=1),cyber=dict(scalp=1),spike=dict(dk=K_,mask=1),hermes=dict(ear=1,scalp=1,dk=(70,60,52),mask=1),scarlet=dict(scalp=1,dk=(38,37,36),stick=['01 Cheek plate_L','01 Cheek plate_R']),queen=dict(dk=K_,mask=1),male=dict(),female=dict(),jef=dict(ear=1),joe=dict(scalp=1,dk=(40,42,50)),envoy=dict(scalp=1,dk=(72,68,92)),warden=dict(scalp=1,dk=(58,48,38)),tailor=dict(scalp=1,dk=(64,46,78)),convict=dict(scalp=1,dk=(54,54,58)),blacksmith=dict(scalp=1,dk=(58,58,72)),sensei=dict(scalp=1,dk=(48,46,56)))
NECK.update(oracle=(.50,-1.2,-.42),innkeeper=(.33,-1.1,-.50),tailor=(.33,-1.1,-.50),warden=(.52,-1.28,-.42),sensei=(.56,-1.25,-.42),blacksmith=(.42,-1.25,-.44),jef=(.55,-1.28,-.42),joe=(.50,-1.28,-.42),envoy=(.42,-1.25,-.42),convict=(.34,-1.2,-.46),solia=(.33,-1.12,-.44),vicky=(.375,-1.30,-.44),jokerina=(.375,-1.30,-.44),griffena=(.34,-1.2,-.50),cyber=(.30,-1.0,-.33),spike=(.375,-1.2,-.48),hermes=(.35,-1.25,-.52),scarlet=(.34,-1.1,-.42),queen=(.33,-1.2,-.48),male=(.33,-1.0,-.50),female=(.32,-1.1,-.56))
BROWC=dict(oracle=(58,44,38),innkeeper=(38,48,78),tailor=(66,48,80),warden=(72,58,40),sensei=(40,34,34),blacksmith=(40,46,74),jef=(24,28,40),joe=(26,34,50),envoy=(110,96,104),convict=(40,28,66),solia=(38,30,110),vicky=(196,204,226),jokerina=(150,160,190),griffena=(70,60,58),cyber=(92,80,78),spike=(60,150,215),hermes=(110,60,90),scarlet=(60,44,56),queen=(120,80,150),male=(60,52,50),female=(70,66,70))
AUTO=[]
def prepare(k):
    """what can be measured on the live body: hair and helmet round the skull, how far the brow stands in front of the iris, the profile"""
    if k in('leon','silver','protag'):return 0.
    l=L(k);o=np.array([l.x0,l.chin,l.gr[:,2].mean()]);face={q for q in l.b.P if q in('01 Eyes and mouth','01 Brows','01 Lashes','01 Lid line','01 Mouth line') or q in NM[k]};H_=[]
    for n,p in l.b.P.items():
        if n in face:continue
        q=(p['v']-o)/l.e;m=(q[:,1]>1.45)&(np.hypot(q[:,0],q[:,2]+.8)<1.3)
        if m.sum()>25:H_.append((m.sum(),n))
    HAIR[k]=tuple(n for _,n in sorted(H_)[::-1]);O=fit.proto.load();H=O['Head'];pv=H['v'];pf=H['f'][H['mat']=='skin'];lo=np.array([-.3,-.3]);cl=lambda v,f:raster(v,f,[[1,0,0],[0,1,0],[0,0,1]],lo,[.3,1.9],.005)[0];a=cl(pv,pf);c=cl((l.v-o)/l.e,l.f);rd=lambda G,h:np.nanmedian(G[int((h+.3)/.005)-4:int((h+.3)/.005)+5,56:65]);ba,bc=rd(a,1.22),rd(c,1.22);hs=[-.1,.10,.27,.46,.64,.74,.95,1.1];dz=[]
    for h in hs[1:-1]:dz.append(np.clip((rd(c,h)-bc)-(rd(a,h)-ba),-.09,.09))
    dz=np.nan_to_num(dz);dz[3]*=.5;dz[2]=(dz[2]+dz[1]+dz[3])/3;DZ[k]=(hs,[dz[0],*dz,0]);sh=np.clip(ba-bc,-.05,.20)*(1. if CF[k].get('mask') else .75);BROW[k]=BROWC[k];JAWSH[k]=-.35 if CF[k].get('dk') else -.17;COL[k]=(-.04,-.02,.05,.08) if CF[k].get('dk') else None;IN[k]=.05 if k not in('male','female') else .16;print(k,'round the skull',HAIR[k],'head set back %.3f'%sh,'profile',np.round(dz,3));return sh
TOP_=.20      # the lowest fifth of the map belongs to the neck
BROW=dict(leon=(150,104,62),silver=(214,196,196),protag=(118,78,48))   # BGR, from the drawings
COL=dict(leon=(-.13,-.08,.02,.06),protag=(-.05,-.02,.05,.08))   # upper edge of the black collar: front ... back
JAWSH=dict(leon=-.42,silver=-.17,protag=-.30)   # how far down the neck the jaw's shadow reaches in the middle
def vnorm(v,f):
    n=np.zeros_like(v)
    for i in range(3):
        a,b,c=v[f[:,i]],v[f[:,(i+1)%3]],v[f[:,(i+2)%3]];x=np.cross(b-a,c-a);l=np.linalg.norm(x,axis=1);an=np.arctan2(l,((b-a)*(c-a)).sum(1));np.add.at(n,f[:,i],x/np.maximum(l,1e-12)[:,None]*an[:,None])
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
prepare_shift={}
def iris0(b):
    """the character's own iris, moved and scaled to the drawing"""
    k=b.k;l=b.l;p=b.b[NM[k][1]];v=p['v'];q=v.copy();S={a:c.copy() for a,c in p['s'].items()};ti=E(k,[D[k]['iris'][:2]])[0];hh=np.array(D[k]['iris'][2:])/(SH[k][1]-SH[k][2])
    for sg in(-1,1):
        m=np.sign(v[:,0]-l.x0)==sg;c=(v[m].min(0)+v[m].max(0))/2;g=hh*l.e/(np.ptp(v[m],axis=0)[:2]/2);t=np.array([l.x0+sg*ti[0]*l.e,l.chin+ti[1]*l.e]);f=lambda a:np.c_[(a[:,:2]-c[:2])*g+t,a[:,2]];q[m]=f(v[m])
        for a in S:S[a][m]=f(p['s'][a][m])
    return dict(p,v=q,s=S)
class Body:
    def __init__(s,k):
        prepare_shift[k]=prepare(k);s.k=k;s.F=F=Fit(k);s.l=F.l;s.b=F.l.b;s.back=prepare_shift[k];s.o=np.array([s.l.x0,s.l.chin,s.l.gr[:,2].mean()-s.back*s.l.e]);s.e=s.l.e;O=F.O;H=O['Head'];sk=s.b[NM[k][0]];s.names=[m for m in KEYS if m in sk['s'] or m in s.b['01 Lashes']['s'] or m in s.b['01 Mouth line']['s']]
        # which of the two blinks is on which side in the live file
        q=sk['s']['Blink.L']-sk['v'];s.left=np.sign((np.abs(q).sum(1)*(sk['v'][:,0]-s.l.x0)).sum());d=H['s']['Fcl_EYE_Close_L'];s.pl=np.sign((np.abs(d).sum(1)*H['v'][:,0]).sum());print(k,'blink side live/base',s.left,s.pl)
        # ---- skin
        sf=H['f'][H['mat']=='skin'];self_=s;s.fitw=lambda n,v,nk=None:{a:F(v+d,nk)-F(v,nk) for a,d in s.mix(O[n]['s'],v).items()}
        fv=F(H['v'],H['neck']);t=np.clip((.02-fv[:,1])/.12,0,1)*np.clip(H['neck'],0,1)*IN[k];cz=(NECK[k][1]+NECK[k][2])/2;fv[:,0]*=1-t;fv[:,2]+=(cz-fv[:,2])*t;w0,f0,inv=R_.weld(H['v'],sf);first=np.zeros(len(w0),int);first[inv]=np.arange(len(inv));v=fv[first];nw=np.zeros(len(w0));np.maximum.at(nw,inv,H['neck']);D_=s.fitw('Head',H['v'],H['neck'])
        hair=(np.concatenate([s.b[n]['v'] for n in HAIR[k]])-s.o)/s.e;n0=len(v);v,f,b0=cap(v,f0,hair=hair);nw=np.r_[nw,np.zeros(len(v)-n0)];S={a:np.r_[d[first],np.zeros((len(v)-n0,3))] for a,d in D_.items()};vb=v.copy();vb[:len(w0)]=w0;U,P=under(vb,f,nw,-9,mirror=cKDTree(w0).query(w0*[-1,1,1])[1]);pp=np.unique(np.concatenate(P));dp=cKDTree(v[pp]).query(v)[0];inU=np.zeros(len(v),bool);inU[f[U]]=True;inU[f[~U]]=False;we=((1-ss(.22,.40,dp))*inU*ss(.10,.2,-v[:,2])*ss(-.12,.02,v[:,1]))[:,None]
        from scipy.sparse import coo_matrix,diags
        e_=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]];e_=np.unique(np.r_[e_,e_[:,::-1]],axis=0);A_=coo_matrix((np.ones(len(e_)),(e_[:,0],e_[:,1])),(len(v),)*2).tocsr();A_=diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_      # the groove behind the jawline is filled: no loose ink dashes
        for _ in range(80):v=v+.6*we*(A_@v-v)
        mc=E(k,[(D[k]['mouth'][1],D[k]['mouth'][2])])[0];lps=np.concatenate([q for q in map(np.array,boundary(f)) if 28<len(q)<40 and v[q][:,1].mean()>.2]);rr_=np.hypot((np.abs(v[:,0])-mc[0]-.02)/1.0,v[:,1]-mc[1]);wm=(1-ss(.05,.13,rr_))*(v[:,2]>-.3);wm[lps]=0;wm=wm[:,None]     # no fold at the corners of the mouth
        for _ in range(25):v=v+.6*wm*(A_@v-v)
        # the finished outline against the drawing. Below the jaw corner the jaw edge is laid straight on the drawn line (one curve through the chin), above it each height is widened or narrowed
        T_=out(k);hs=np.arange(.04,1.16,.04);from scipy.ndimage import gaussian_filter1d as gf
        one=np.r_[P[0],P[1][::-1][1:]];q=v[one].copy()
        for _ in range(14):q[1:-1]+=.5*((q[:-2]+q[2:])/2-q[1:-1])
        hd=np.r_[np.linspace(0,.08,60)**1.0,np.linspace(.081,.62,200)];cu=np.c_[T_(hd),hd];cu=np.r_[cu[::-1]*[-1,1],cu[1:]];di,ii=cKDTree(cu).query(q[:,:2]);tb=(1-ss(.50,.64,q[:,1]));q[:,:2]+=(cu[ii]-q[:,:2])*tb[:,None];zq=q[:,2].copy()
        for _ in range(6):zq[1:-1]+=.5*((zq[:-2]+zq[2:])/2-zq[1:-1])
        q[:,2]=zq;v[one]=q
        dq=cKDTree(v[one]).query(v)[0];wf=(1-ss(.10,.26,dq))*(~inU)*(1-(1-ss(.10,.20,rr_)));wf[one]=0;wf=wf[:,None]
        for it in range(3):
            for _ in range(14):v=v+.5*wf*(A_@v-v)
            fr_=(~inU)&(v[:,1]<.60)&(v[:,2]>-1.0);fr_[one]=False;lim_=np.maximum(T_(np.clip(v[:,1],0,1))-.002,.0);v[fr_,0]=np.clip(v[fr_,0],-lim_[fr_],lim_[fr_])
            G,_=raster(v,f[~U],[[1,0,0],[0,1,0],[0,0,1]],np.array([-1.,-.1]),[1.,1.5],.004);w=[]
            for h in hs:r=np.where(np.isfinite(G[int((h+.1)/.004)]))[0];w.append((r.max()-r.min()+1)*.002 if len(r)>3 else T_(h))
            w=np.array(w);gg=gf(np.clip(T_(hs)/w,.85,1.2),1.5);g=1+(np.interp(v[:,1],np.r_[hs,1.35],np.r_[gg,1.])-1)*ss(.46,.62,v[:,1]);wx=np.abs(v[:,0])/np.interp(v[:,1],hs,w);nq=np.where(dq<.12,0,np.clip(nw,0,1));v[:,0]*=1+(g-1)*ss(.30,.92,wx)*(1-ss(.95,1.25,-v[:,2]))*(1-nq)
        for _ in range(80):v=v+.6*we*(A_@v-v)
        # a narrow lip behind the jaw edge: skin turns under and back, so the ink shell always shows as a line along the jaw
        m_=len(one);fade=np.clip(np.minimum(np.arange(m_),np.arange(m_)[::-1])/6,0,1)[:,None];lp_=v[one]+fade*np.c_[-np.sign(v[one][:,0])*.03*np.clip(np.abs(v[one][:,0])/.15,0,1),np.full(m_,.022),np.full(m_,-.085)];n1=len(v);mp=np.arange(len(v));mp[one]=n1+np.arange(m_);f=f.copy();f[U]=mp[f[U]];v=np.r_[v,lp_];nw=np.r_[nw,nw[one]];S={a:np.r_[d,d[one]] for a,d in S.items()}
        q4=np.array([(one[i],one[i+1],n1+i+1,n1+i) for i in range(m_-1)]);lt=np.r_[q4[:,[0,1,2]],q4[:,[0,2,3]]];e0=set(map(tuple,np.r_[f[~U][:,:2],f[~U][:,1:],f[~U][:,[2,0]]].tolist()))
        if (int(one[0]),int(one[1])) in e0:lt=lt[:,::-1]
        f=np.r_[f,lt];U=np.r_[U,np.ones(len(lt),bool)]
        s.path=P;print('  underside faces',U.sum(),'jaw path',[len(p_) for p_ in P],'top of path %.2f'%v[np.concatenate(P)][:,1].max());s.skin=(v,f,U,nw,S);s.full=(fv,D_)
        used=np.unique(f);s.loop=[v[q] for q in map(np.array,boundary(f)) if 15<len(q)<30 and v[q][:,1].mean()>.8];li=[q for q in map(np.array,boundary(f)) if 15<len(q)<30 and v[q][:,1].mean()>.8];s.lp=np.concatenate(s.loop);s.ld={a:d[np.concatenate(li)] for a,d in S.items()}
        # front surface for ribbons
        fr=f[~U];lo=np.array([-1.,-.1]);G,_=raster(v,fr,[[1,0,0],[0,1,0],[0,0,1]],lo,[1.,1.9],.005);yy,xx=np.where(np.isfinite(G)&(np.nan_to_num(G,nan=-9)>-.75));s.zs=LinearNDInterpolator(np.c_[xx*.005-1,yy*.005-.1][::3],G[yy,xx][::3]);s.zn=NearestNDInterpolator(np.c_[xx*.005-1,yy*.005-.1][::3],G[yy,xx][::3])
        s.vt=cKDTree(v[used]);s.vu=used
    def mix(s,S,v):
        out={}
        for a in s.names:
            d=np.zeros_like(v)
            for b,w in KEYS[a]:
                if a in('Blink.L','Blink.R') and s.left!=s.pl:b={'Fcl_EYE_Close_L':'Fcl_EYE_Close_R','Fcl_EYE_Close_R':'Fcl_EYE_Close_L'}[b]
                if b in S:d=d+w*S[b]
            out[a]=d
        return out
    def z(s,p):
        z=s.zs(p[:,:2]);b=~np.isfinite(z);z[b]=s.zn(p[b,:2]);return z
    def lid(s,p):
        """movement of the nearest lid edge"""
        d,i=cKDTree(s.lp[:,:2]).query(p[:,:2],k=4);w=1/(d+.004)**3;w/=w.sum(1,keepdims=True);return {a:(q[i]*w[...,None]).sum(1) for a,q in s.ld.items()}
    def skinmove(s,p):
        v,_,_,_,S=s.skin;d,i=s.vt.query(p,k=4);i=s.vu[i];w=1/(d+.01)**2;w/=w.sum(1,keepdims=True);return {a:(q[i]*w[...,None]).sum(1) for a,q in S.items()}
def ribbon(b,a,c,lift,thick,side,n):
    """closed strip between two drawn curves a and c (E, right-hand eye); lift: clearance over the skin, thick: height of the ridge"""
    A=curve(a,n)*[side,1];C=curve(c,n)*[side,1];M=(A+C)/2;put=lambda p,l:np.c_[p,b.z(p)+l];w=np.clip(np.linalg.norm(A-C,axis=1)/.03,0,1)*np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/(n*.3),0,1);V=np.r_[put(A,lift),np.c_[M,b.z(M)+lift+thick*w],put(C,lift),np.c_[M,b.z(M)+lift*.3]];F=[]
    for i in range(n-1):
        for r,t in((0,1),(1,2),(2,3),(3,0)):q=(r*n+i,r*n+i+1,t*n+i+1,t*n+i);F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    F=np.array(F);x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ar=np.linalg.norm(x,axis=1)>1e-8;F=F[ar]
    for j in range(len(F)):   # outward: front faces look forward, back faces backward
        q=V[F[j]];nz=np.cross(q[1]-q[0],q[2]-q[0])[2];back=(F[j]>=3*n).any()
        if (nz<0)!=back:F[j]=F[j][::-1]
    return V,F
def join(L):
    V=[];F=[];o=0;t=[]
    for i,(v,f) in enumerate(L):V.append(v);F.append(f+o);t+=[i]*len(v);o+=len(v)
    return np.concatenate(V),np.concatenate(F),np.array(t)
def uvmap(b):
    """place on the map for skin points: landmarks at fixed spots (facemap.py)"""
    k=b.k;v,f,U,nw,S=b.skin;ir=E(k,[D[k]['iris'][:2]])[0];tipz=v[np.abs(v[:,0])<.05][:,2].max();zc=tipz-.92;ph=lambda p:np.degrees(np.arctan2(p[:,0],p[:,2]-zc));at=lambda x,y:np.degrees(np.arctan2(x,b.z(np.array([[x,y]]))[0]-zc));cor=E(k,D[k]['top'])[-1];pe=at(ir[0],.93);pc=min(at(cor[0],.92),80.);pe=min(pe,pc-8);my=E(k,[(0,D[k]['mouth'][2])])[0,1];by=E(k,D[k]['brow']['lo'])[:,1].mean()
    fu=PchipInterpolator([0,pe,pc,90,180],[0,fm.U['pupil'],fm.U['corner'],fm.U['side'],1.]);gv=PchipInterpolator([-.6,0,my,.64,ir[1],by,2.05,2.6],[0,fm.V['chin'],fm.V['mouth'],fm.V['nose'],fm.V['eye'],fm.V['brow'],fm.V['crown'],1.])
    face=lambda p:np.c_[np.sign(ph(p))*fu(np.abs(ph(p)))*.5+.5,TOP_+(1-TOP_)*gv(np.clip(p[:,1],-.6,2.6))]
    hw,zb,zf=NECK[k];zm=(zb+zf)/2;neck=lambda p:np.c_[np.degrees(np.arctan2(p[:,0],p[:,2]-zm+.12))/360+.5,np.interp(p[:,1],[-.5,.62],[.004,.160])]
    return face,neck
def maps(b,face,neck,path,N=1024):
    """R,G: how far round the light must stand (left/right); B: fixed hard shade (under .5 = never lit)"""
    k=b.k;fm.S=N;m=fm.build(2.);h=int(round(N*(1-TOP_)));q=cv2.resize(m,(N,h),interpolation=cv2.INTER_AREA);im=np.ones((N,N,3),np.float32);im[:h,:,2]=q;im[:h,:,1]=q[:,::-1]
    u=(np.arange(N)+.5)/N;a=(u-.5)*360;y=np.interp(1-(np.arange(h,N)+.5)/N,[.004,.160],[-.5,.62]);need=(np.cos(np.radians(np.clip(a+82,0,180)))+1)/2;im[h:,:,2]=need;im[h:,:,1]=need[::-1]
    B_=np.full((N*2,N*2),255,np.uint8);P=lambda uv:np.round(np.c_[uv[:,0]*2*N,(1-uv[:,1])*2*N]*16).astype(np.int32)
    def shape(pts,sides=(1,)):
        for sg in sides:p=curve(np.r_[pts,pts[:1]],len(pts)*10)*[sg,1] if False else np.array(pts)*[sg,1];p3=np.c_[p,b.z(p)];cv2.fillPoly(B_,[P(face(p3))],0,shift=4)
    dense=lambda e_:np.concatenate([np.linspace(e_[i],e_[(i+1)%len(e_)],8,endpoint=False) for i in range(len(e_))])
    shape(dense(E(k,D[k]['lip'])))
    if D[k]['sock']:shape(dense(E(k,D[k]['sock'])),(1,-1))
    # underside of the jaw: a smooth line laid through the points where the skin turns down
    v,f,U,nw,S=b.skin;pt=np.concatenate([v[p] for p in b.path]);pu=np.abs(face(pt)[:,0]-.5)*2;o_=np.argsort(pu);uu=np.linspace(0,1,200);g_=np.linspace(pu.min(),pu.max(),16);gm=np.array([np.average(pt[:,1],weights=np.exp(-((pu-c)/.03)**2/2)+1e-9) for c in g_]);hl=np.interp(uu,g_,gm);from scipy.ndimage import gaussian_filter1d;hl=gaussian_filter1d(hl,5)+.022*ss(.12,.3,uu);vj=np.interp(hl,np.linspace(-.5,1,300),face(np.c_[np.zeros(300),np.linspace(-.5,1,300),np.full(300,.2)])[:,1])
    pts=np.r_[np.c_[.5-uu[::-1]/2,vj[::-1]],np.c_[.5+uu/2,vj],[[1,TOP_-.02],[0,TOP_-.02]]];cv2.fillPoly(B_,[P(pts)],0,shift=4)
    # neck: shade of the jaw, a clean V in front, the hollow of the nape behind
    A=np.radians(np.abs(a));x=NECK[k][0]*np.sin(np.clip(A,0,np.pi/2));yc=np.where(A<np.pi/2,JAWSH[k]+.62*x+.10*ss(.9,1.5,A),JAWSH[k]+.62*NECK[k][0]+.10+(.42-JAWSH[k]-.62*NECK[k][0]-.10)*ss(1.6,2.5,A));vy=np.interp(yc,[-.5,.62],[.004,.160]);pts=np.r_[np.c_[u,vy],[[1,.175],[0,.175]]];cv2.fillPoly(B_,[P(pts)],0,shift=4);cv2.rectangle(B_,(0,int(2*N*(1-.199))),(2*N,int(2*N*(1-.176))),0,-1)
    im[...,0]=cv2.resize(cv2.GaussianBlur(B_,(0,0),1.6),(N,N),interpolation=cv2.INTER_AREA)/255.;cv2.imwrite(path,(im*255+.5).astype(np.uint8));return im
def ear(b,sx):
    """44 quads (head_shape.ear), set on the side of the head; the bowl is always in shade"""
    from head_shape import ear as mk
    V,Q=mk(.50);v,f,U,nw,S=b.skin;m=(v[:,1]>.65)&(v[:,1]<1.05)&(v[:,2]<-.75)&(v[:,2]>-.95);xs=np.abs(v[m][:,0]).max();p=np.c_[sx*(xs-.075+V[:,2]*1.0),.60+V[:,1],-.72-V[:,0]*1.05];tri=np.array([t for q in Q for t in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]);ring=np.array([max(q)//10 for q in Q]).repeat(2);dark=np.r_[[False]*60,[True]*(len(tri)-60)]
    q=v[(np.sign(v[:,0])==sx)&(v[:,1]>.4)&(v[:,2]<-.45)];sf=lambda y,z:(lambda di:(np.abs(q[di[1],0])/(di[0]+.01)).sum(1)/(1/(di[0]+.01)).sum(1))(cKDTree(q[:,1:]).query(np.c_[y,z],k=5));p[:,0]=sx*(sf(p[:,1],p[:,2])-.02+V[:,2]*1.0);dd_=np.abs(p[:,0])-sf(p[:,1],p[:,2]);p[20:,0]=sx*(sf(p[20:,1],p[20:,2])+np.maximum(dd_[20:],.02));xs=np.abs(p[:,0]).mean()
    n=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]])
    if (n[-8:,0]*sx).sum()<0:tri=tri[:,::-1]
    return p,tri,dark
def main(k):
    b=Body(k);l=b.l;out=f'n_{k}/';shutil.rmtree(out,ignore_errors=True);os.makedirs(out);live=b.b;old=live[NM[k][0]];face,neck=uvmap(b);maps(b,face,neck,f'gd/face_shade_new_{k}.png')
    top=old['v'][:,1]>l.eye;hb=np.bincount(old['b'][top].ravel(),old['w'][top].ravel()).argmax();ns=live[CF[k]['ns']] if CF[k].get('ns') else old;ny=ns['v'][:,1]<l.chin-.10*l.e if not CF[k].get('ns') else np.ones(len(ns['v']),bool);cnt=np.bincount(ns['b'][ny].ravel(),ns['w'][ny].ravel(),minlength=hb+1).copy();cnt[hb]=0;nb=cnt.argmax();print('  bones head',hb,'neck',nb)
    parts=[];tot={}
    def add(name,v,f,uv,mat,S=None,uv2=None,nw=None,n=None,m=True):
        i='p%02d'%len(parts);p=out+i;P=(v*b.e+b.o) if m else v;n=vnorm(P,f) if n is None else n;nw=np.zeros(len(P)) if nw is None else nw
        P.astype(np.float32).tofile(p+'.v');n.astype(np.float32).tofile(p+'.n');np.asarray(uv,np.float32).tofile(p+'.uv');f[:,::-1 if FLIP else 1].astype(np.int32).tofile(p+'.i');np.tile([hb,nb,0,0],(len(P),1)).astype(np.int32).tofile(p+'.b');np.c_[1-nw,nw,nw*0,nw*0].astype(np.float32).tofile(p+'.w')
        if uv2 is not None:np.asarray(uv2,np.float32).tofile(p+'.uv2')
        S=S or {}
        for j,q in enumerate(S.values()):(q*(b.e if m else 1)).astype(np.float32).tofile(p+'.s%02d'%j)
        parts.append(dict(f=i,name=name,mat=mat,shapes=list(S)));tot[name]=len(f)
    # winding of the live file
    q=old;x=np.cross(q['v'][q['f'][:,1]]-q['v'][q['f'][:,0]],q['v'][q['f'][:,2]]-q['v'][q['f'][:,0]]);FLIP=(x*q['n'][q['f'][:,0]]).sum()<0;print('  winding flipped',FLIP)
    ir0=E(k,[D[k]['iris'][:2]])[0];rr0=np.array(D[k]['iris'][2:])/(SH[k][1]-SH[k][2]);v,f,U,nw,S=b.skin;zi=b.lp[:,2].max()
    for a in S:
        if 'link' in a or a=='HalfLid':
            for sg in(-1,1):
                p=v+S[a];r=np.hypot((p[:,0]-sg*ir0[0])/rr0[0]/1.25,(p[:,1]-ir0[1])/rr0[1]/1.25);mv=np.linalg.norm(S[a],axis=1)>.01;near=mv&(r<1.6)&(p[:,2]>-.35);top_=b.z(np.array([[sg*ir0[0],ir0[1]-rr0[1]*1.1]]))[0];tg_=top_+.030-.10*np.clip(r-.3,0,None)**2;S[a][near,2]+=np.clip(tg_-p[:,2],0,.12)[near]*(1-ss(1.1,1.6,r[near]))
    b.shz={}
    def surf(a):
        if a not in b.shz:
            lo=np.array([-1.,.2]);G,_=raster(v+S[a] if a else v,f[~U],[[1,0,0],[0,1,0],[0,0,1]],lo,[1.,1.6],.006);b.shz[a]=G
        return b.shz[a]
    def look(a,p):
        G=surf(a);i=np.clip(np.round((p[:,1]-.2)/.006).astype(int),0,G.shape[0]-1);j=np.clip(np.round((p[:,0]+1)/.006).astype(int),0,G.shape[1]-1);return G[i,j]
    def ride(mv,V_):
        out={}
        for a,q in mv.items():
            q=q.copy()
            if a in S and np.abs(S[a]).max()>1e-4:
                z1=look(a,V_+q);c0=np.minimum(np.where(np.isfinite(look(None,V_)),V_[:,2]-look(None,V_),.02),.05);c0=np.maximum(c0,.006);n_=np.isfinite(z1)&(np.linalg.norm(q,axis=1)>1e-3);q[n_,2]=np.maximum(q[n_,2],(z1+c0-V_[:,2])[n_])
            out[a]=q
        return out
    nn=vnorm(v,f);keep=lambda d,names:{a:d[a] for a in names if a in d}
    # skin: face and neck faces get their own copies of the border points (same normals, so the outline stays closed)
    V=[];Fs=[];uv=[];src=[];o=0;NN=[]
    for g,fn_ in((~U,face),(U,neck)):
        q=np.unique(f[g]);mp=np.full(len(v),-1);mp[q]=np.arange(len(q))+o;Fs.append(mp[f[g]]);V.append(v[q]);t=fn_(v[q]);
        # the seam at the back of the head: points of faces that cross it
        uv.append(t);src.append(q);NN.append(nn[q]);o+=len(q)
    V,Fs,uv,src,NN=[np.concatenate(q) for q in(V,Fs,uv,src,NN)];wide=np.where(np.ptp(uv[Fs][:,:,0],axis=1)>.5)[0]
    for i in wide:
        for j in range(3):
            q=Fs[i,j]
            if uv[q,0]<.5:V=np.r_[V,V[q:q+1]];uv=np.r_[uv,[[uv[q,0]+1,uv[q,1]]]];src=np.r_[src,src[q]];NN=np.r_[NN,NN[q:q+1]];Fs[i,j]=len(V)-1
    SS={a:d[src] for a,d in S.items()};nw_=nw[src]
    if CF[k].get('ear'):
        for sx in(-1,1):
            p,t,dk=ear(b,sx);en=vnorm(p,t)
            for g in(~dk,dk):
                q=np.unique(t[g]);mp=np.full(len(p),-1);mp[q]=np.arange(len(q))+len(V);Fs=np.r_[Fs,mp[t[g]]];uu=face(p[q]*[1,1,1]);uu=np.tile([.5+.02*sx,.187],(len(q),1)) if g is dk else np.c_[np.full(len(q),.5+sx*.36),np.full(len(q),TOP_+.8*.56)];V=np.r_[V,p[q]];uv=np.r_[uv,uu];NN=np.r_[NN,en[q]];nw_=np.r_[nw_,np.zeros(len(q))];SS={a:np.r_[d,np.zeros((len(q),3))] for a,d in SS.items()}
    gd=np.c_[uv[:,0],1-uv[:,1]];add(NM[k][0],V,Fs,gd,'mat_face',keep(SS,old['s']),gd,nw_,NN)
    # skin picture: one tone, pink at the inner corner of the eye, scalp in the colour of the hair
    fi=[m for m in live.J['mats'] if m['name']=='mat_face'][0];img=cv2.imread(live.d+fi['albedo_texture']);tone=np.median(img[1100:1300,900:1100].reshape(-1,3),axis=0);N=1024;T=np.full((N*2,N*2,3),tone,np.uint8);pk=np.clip(tone*[.80,.76,.94],0,255);PX=lambda p:np.round(np.c_[face(p)[:,0],1-face(p)[:,1]]*2*N*16).astype(np.int32);inn=E(k,D[k]['top'])[0]
    for sg in(-1,1):
        c=np.array([(-.030,.010),(-.004,.030),(.02,.04),(.030,-.01),(.022,-.04),(-.004,-.030)])+inn;c=c*[sg,1];cv2.fillPoly(T,[PX(np.c_[c,b.z(c)])],tuple(map(float,pk)),shift=4)
    if CF[k].get('scalp'):
        hp=live[HAIR[k][0]];ot=cv2.imread(live.d+hp['mat']['albedo_texture']);hu=hp['uv'][::7];hc=np.median(ot[np.clip((hu[:,1]*ot.shape[0]).astype(int),0,ot.shape[0]-1),np.clip((hu[:,0]*ot.shape[1]).astype(int),0,ot.shape[1]-1)],axis=0)
        yl=lambda deg:np.interp(np.abs(deg),[0,30,52,66,80,95,105,180],[1.80,1.80,1.70,1.40,1.12,1.10,.55,.50]);vv,uu=np.mgrid[0:2*N,0:2*N];# height and angle back from the map
        us=np.linspace(-.5,.5,2*N);ph=np.linspace(-180,180,721);tz=v[np.abs(v[:,0])<.05][:,2].max()-.92;pp=np.c_[np.sin(np.radians(ph)),ph*0,np.cos(np.radians(ph))+tz];ua=face(pp)[:,0];deg=np.interp((np.arange(2*N)+.5)/2/N,ua,ph);hs=np.linspace(-.5,2.6,600);va=face(np.c_[hs*0,hs,hs*0+tz+1])[:,1];hh=np.interp(1-(np.arange(2*N)+.5)/2/N,va,hs);M=hh[:,None]>yl(deg)[None];M[int(2*N*(1-TOP_)):]=False;T[M]=hc
    if CF[k].get('dk'):   # the black collar of the suit is part of the neck
        dk=CF[k]['dk'];a_=np.abs((np.arange(2*N)+.5)/2/N-.5)*360;top_=np.interp(a_,[0,60,120,180],COL[k]);yy_=np.interp(1-(np.arange(2*N)+.5)/2/N,[.004,.160],[-.5,.62]);M=(yy_[:,None]<top_[None]);M[:int(2*N*(1-TOP_))]=False;T[M]=dk
    cv2.imwrite(out+'face.png',cv2.resize(T,(N,N),interpolation=cv2.INTER_AREA))
    # ---- eyes: white with the hard shade of the lid, mouth inside, teeth, tongue
    ei=[m for m in live.J['mats'] if m['name']=='mat_eyes'][0];ey=cv2.imread(live.d+ei['albedo_texture']);R0=ey.shape[0];wide=k not in('leon','silver','protag');ey=np.hstack([ey,np.full_like(ey,247)]) if wide else ey;UX=.5 if wide else 1.;up=curve(E(k,D[k]['top']),80);ln=E(k,D[k]['bot']);x0,x1=up[:,0].min()-.02,up[:,0].max()+.02;y0,y1=ln[:,1].min()-.03,up[:,1].max()+.03
    X0,Y0,W_=(1044,20,460) if wide else (20,520,300) if k!='silver' else (20,300,300);X0,Y0,W_=[int(q*R0/1024) for q in(X0,Y0,W_)];tile=np.full((W_*4,W_*4,3),(249,247,247),np.uint8);sh=(226,206,203);lim=lambda x:np.interp(x,up[:,0],up[:,1])-(.052+.045*ss(.55,1.,(x-up[0,0])/(up[-1,0]-up[0,0]))+.03*(1-ss(0,.3,(x-up[0,0])/(up[-1,0]-up[0,0]))));xs=np.linspace(x0,x1,200);poly=np.r_[np.c_[xs,lim(xs)],[[x1,y1+.2],[x0,y1+.2]]];cv2.fillPoly(tile,[np.round(np.c_[(poly[:,0]-x0)/(x1-x0),(y1-poly[:,1])/(y1-y0)]*W_*4*16).astype(np.int32)],sh,shift=4);ey[Y0:Y0+W_,X0:X0+W_]=cv2.resize(tile,(W_,W_),interpolation=cv2.INTER_AREA)
    pal={'brow':BROW[k],'mouthin':(28,20,92),'teeth':(247,249,252),'tongue':(112,118,226)};PY=Y0+W_+int(40*R0/1024);cu={}
    for i,(a,c) in enumerate(pal.items()):s_=int(24*R0/1024);ey[PY:PY+s_,X0+i*s_*2:X0+i*s_*2+s_]=c;cu[a]=((X0+i*s_*2+s_/2)/ey.shape[1],(PY+s_/2)/R0)
    cv2.imwrite(out+'eyes.png',ey);H=b.F.O['Head'];fv,DD=b.full;L=[]
    for g in('white','mouthin'):
        t=H['f'][H['mat']==g];q=np.unique(t);mp=np.full(len(fv),-1);mp[q]=np.arange(len(q));p=fv[q];uvv=np.c_[(X0+np.clip((np.abs(p[:,0])-x0)/(x1-x0),.01,.99)*W_)/ey.shape[1],(Y0+np.clip((y1-p[:,1])/(y1-y0),.01,.99)*W_)/R0] if g=='white' else np.tile(cu[g],(len(q),1));L.append((p,mp[t],uvv,{a:d[q] for a,d in DD.items()}))
    for g,n in(('teeth','Teeth'),('tongue','Tongue')):o_=b.F.O[n];L.append((b.F(o_['v']),o_['f'],np.tile(cu[g],(len(o_['v']),1)),b.fitw(n,o_['v'])))
    # ---- irises: the character's own, set on the new eye
    g=iris0(b);gv=(g['v']-b.o)/b.e;PI=b.F.O['Irises']['v'];ir=E(k,[D[k]['iris'][:2]])[0];rr=np.array(D[k]['iris'][2:])/(SH[k][1]-SH[k][2])
    for sg in(-1,1):
        m=np.sign(gv[:,0])==sg;q=PI[np.sign(PI[:,0])==sg];c=(q.min(0)+q.max(0))/2;h=np.ptp(q,axis=0)[:2]/2;nq=(q[:,:2]-c[:2])/h;ng=(gv[m][:,:2]-ir*[sg,1])/rr;A_=lambda n:np.c_[n[:,0]**2,n[:,1]**2,n[:,0]*n[:,1],n,np.ones(len(n))];co,*_=np.linalg.lstsq(A_(nq),q[:,2],rcond=None);cg,*_=np.linalg.lstsq(A_(ng),gv[m][:,2],rcond=None);cz=np.array([[c[0],c[1]]]);tz=(ir*[sg,1])[None];az=lambda a:np.c_[np.abs(a[:,0]),a[:,1]];sh_=(b.F.z(az(tz))-b.F.z(az(cz)))[0]+np.interp(ir[1],*DZ[k])*.5;gv[m,2]=A_(ng)@co+sh_+(gv[m][:,2]-A_(ng)@cg)
    we_=L[0][0];wz=LinearNDInterpolator(we_[:,:2],we_[:,2]);dl=cKDTree(b.lp[:,:2]).query(we_[:,:2])[0]
    for sg in(-1,1):
        m=np.sign(gv[:,0])==sg;dz=wz(gv[m][:,:2])+.014-gv[m][:,2];dz=max(0,np.nanmax(dz));f_=min(dz,.012);gv[m,2]+=f_;mw=np.sign(we_[:,0])==sg;we_[mw,2]-=(dz-f_)*1.15*ss(.015,.06,dl[mw]);print('  iris forward %.3f white back %.3f E'%(f_,dz-f_))
    vv,ff,_=join([(a,c) for a,c,_,_ in L]);add('01 Eyes and mouth',vv,ff,np.concatenate([q[2] for q in L]),'mat_eyes',keep({a:np.concatenate([q[3][a] for q in L]) for a in b.names},live['01 Eyes and mouth']['s']))
    add(NM[k][1],gv,g['f'][:,::-1] if FLIP else g['f'],g['uv']*[UX,1],'mat_eyes',{a:(q-g['v'])/b.e for a,q in g['s'].items()})
    # ---- lines: lash, crease, lower line, brow: strips between the drawn curves
    d=D[k];uvo=lambda n:np.median(live[n]['uv'],axis=0)*[UX,1];la=[];cr=[];br=[];rm=[];loS=E(k,d['top'])
    for sg in(-1,1):
        q=ribbon(b,E(k,d['lash']['up']),np.r_[loS[:1]+[-.004,-.004],loS[1:-1]-[0,.006],loS[-1:]+[.004,0]],.008,.022,sg,22);la.append(q);t=E(k,d['lash']['tail']);tail_in=.62*curve(t,3)+.38*np.array([loS[-1]+[.0,.012],E(k,d['bot'])[-1]*.6+E(k,d['bot'])[-2]*.4,t[-1]]);la.append(ribbon(b,t,tail_in,.010,.022,sg,9))
        lw=E(k,d['low'])+[0,.010];la.append(ribbon(b,lw,lw-np.c_[[0]*len(lw),[.002]+[.012]*(len(lw)-2)+[.002]],.008,.004,sg,10));c=E(k,d['crease']);cr.append(ribbon(b,c,c-np.c_[[0]*len(c),[.003]+[.011]*(len(c)-2)+[.002]],.008,.004,sg,12))
        u_,o_=E(k,d['brow']['up']),E(k,d['brow']['lo']);br.append(ribbon(b,u_,o_,.022,.018,sg,16))
        if 1:
            u2=curve(u_,16);o2=curve(o_,16);w=.008 if k not in('silver','vicky') else .005;nrm=np.gradient((u2+o2)/2,axis=0);nrm=np.c_[-nrm[:,1],nrm[:,0]]/np.linalg.norm(nrm,axis=1)[:,None];tg=np.c_[nrm[:,1],-nrm[:,0]];e0=np.zeros((16,1));e0[0]=-w;e0[-1]=w*.6;br_o=ribbon(b,u2+nrm*w+tg*e0,o2-nrm*w+tg*e0,.010,.004,sg,16);rm.append(br_o)
    v_,f_,t_=join(la);add('01 Lashes',v_,f_,np.tile(uvo('01 Lashes'),(len(v_),1)),'mat_eyes',keep(ride(b.lid(v_),v_),live['01 Lashes']['s']))
    v_,f_,t_=join(cr);mv=b.lid(v_);sm=b.skinmove(v_);mv={a:(.35*mv[a] if 'link' in a or 'Half' in a else sm[a]) for a in mv};add('01 Lid line',v_,f_,np.tile(uvo('01 Lid line'),(len(v_),1)),'mat_eyes',keep(ride(mv,v_),live['01 Lid line']['s']))
    BR=b.F.O['Eyebrows'];bv=BR['v'];bd=b.mix(BR['s'],bv);v_,f_,t_=join(br+rm);mv={}
    pos=lambda x:np.clip((np.abs(x)-np.abs(x).min())/np.ptp(np.abs(x)),0,1)
    for a in b.names:
        q=np.zeros_like(v_)
        for sg in(-1,1):
            m=np.sign(bv[:,0])==sg;n_=np.sign(v_[:,0])==sg;pb=pos(bv[m][:,0]);pn=pos(v_[n_][:,0]);bins=np.linspace(0,1,9);me=np.array([bd[a][m][np.argsort(np.abs(pb-c))[:12]].mean(0) for c in bins]);q[n_]=np.c_[[np.interp(pn,bins,me[:,i]) for i in range(3)]].T
        q2=v_+q;q[:,2]=b.z(q2)-b.z(v_);mv[a]=q
    un=np.array([np.array(cu['brow']) if i<len(br) else uvo('01 Lashes') for i in t_]);add('01 Brows',v_,f_,un,'mat_eyes',keep(ride(mv,v_),live['01 Brows']['s']))
    M=b.F.O['Mouth_Line'];mv0=b.F(M['v']);md=b.fitw('Mouth_Line',M['v']);mp_=E(k,[(d['mouth'][1],d['mouth'][2])])[0];gap=.035 if k in('leon','silver','hermes','male','female') else .0;ml=[];sm_=d.get('smile',0.);sm_=sm_ if isinstance(sm_,tuple) else (sm_,sm_)
    for sg in(-1,1):
        xs=np.linspace(mp_[0]*1.02,gap,9);yc=np.interp(xs,[0,mp_[0]*.6,mp_[0]],[.004-sm_[(sg+1)//2]*.5,.004,-.004+sm_[(sg+1)//2]])+mp_[1];hw=np.interp(xs,[gap,gap+.05,mp_[0]*.8,mp_[0]*1.02],[.0015 if gap else .005,.004,.006,.0035]);ml.append(ribbon(b,np.c_[xs,yc+hw],np.c_[xs,yc-hw],.020,.004,sg,14))
    v_,f_,t_=join(ml);di,ii=cKDTree(mv0).query(v_,k=3);w=1/(di+.004)**2;w/=w.sum(1,keepdims=True);add('01 Mouth line',v_,f_,np.tile(uvo('01 Mouth line'),(len(v_),1)),'mat_eyes',keep({a:(q[ii]*w[...,None]).sum(1) for a,q in md.items()},live['01 Mouth line']['s']))
    stick={}
    for n_ in CF[k].get('stick',[]):
        p=live[n_];q=(p['v']-b.o)/b.e;ov=(old['v']-b.o)/b.e;on=old['n'];di,ii=cKDTree(ov).query(q);of=((q-ov[ii])*on[ii]).sum(1);vn_=vnorm(v,f);base=ov[ii]
        for _ in range(3):dj,jj=cKDTree(v[np.unique(f[~U])]).query(base,k=4);jj=np.unique(f[~U])[jj];w=1/(dj+.01)**2;w/=w.sum(1,keepdims=True);sf_=(v[jj]*w[...,None]).sum(1);nf_=(vn_[jj]*w[...,None]).sum(1);nf_/=np.linalg.norm(nf_,axis=1)[:,None];base=base-((base-sf_)*nf_).sum(1)[:,None]*nf_
        stick[n_]=((base+nf_*np.maximum(of,.012)[:,None])*b.e+b.o).astype(np.float32)
    new=len(parts);skip={p['name'] for p in parts}|set(CF[k].get('drop',[]))
    for n,p in live.P.items():
        if n in skip:continue
        i='p%02d'%len(parts)
        for e_ in('.v','.n','.uv','.b','.w','.i'):shutil.copy(live.d+p['m']['f']+e_,out+i+e_)
        if n in stick:stick[n].tofile(out+i+'.v')
        for j,(a,q) in enumerate(p['s'].items()):(q-p['v']).astype(np.float32).tofile(out+i+'.s%02d'%j)
        parts.append(dict(f=i,name=n,mat=p['mat']['name'],shapes=list(p['s'])))
    mats={m['name']:dict(tex=os.path.abspath(out+'face.png') if m['name']=='mat_face' else os.path.abspath(out+'eyes.png') if m['name']=='mat_eyes' else live.d+m['albedo_texture'],rough=m['rough']) for m in live.J['mats']};json.dump(dict(parts=parts,mats=mats,drop=[],set={}),open(out+'pack.json','w'));was=sum(len(p['f']) for n,p in live.P.items() if n in skip);print('  face triangles',was,'->',sum(tot.values()),tot)
    r=subprocess.run(['work/godot/Godot_v4.7.2-stable_linux.x86_64','--headless','--path','gd','-s','res://pack2.gd','--',f'res://{cast.FILE[k][0] if k in cast.FILE else "tripo_"+k}.scn',os.path.abspath(out),f'res://new_{k}.scn'],capture_output=True,text=True,timeout=200);print('  ',[q for q in (r.stdout+r.stderr).split('\n') if 'pack' in q or 'ERR' in q][:6])
import json
if __name__=='__main__':
    for k in sys.argv[1:]:main(k)
