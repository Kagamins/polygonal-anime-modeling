# polygonal-anime-modeling / scripts/05_head_handbuilt/single_build.py
# Origin: Leon (original file lk/build.py).
# What: mesh.npz + the in-game body -> blend and glb.
# Local imports: cage, refs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast, work/lk/, work/lk/leon_body_ear.blend
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P single_build.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""mesh.npz + Mike's in-game body -> leon_poly.blend, tripo_leon_poly.glb"""
import os,sys; os.environ['CH']='tripo_leon'; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import pal
from refs import X as RX; from brows import B as BR; import bpy,bmesh,numpy as np,cv2,math,cairocffi as C
from scipy.interpolate import PchipInterpolator as I; from scipy.spatial import cKDTree; from mathutils.bvhtree import BVHTree; from mathutils import Vector
from single_cage import surf,side,ZE,ZM,YC,px,zz,Q,MX
H='work/lk/'; Z=np.load(H+'mesh.npz'); K=Z['K']; F=[list(map(int,f)) for f in Z['F']]; G=list(Z['G']); NM=[str(a) for a in Z['names']]; X0=.0037; mm=1e-3; pi=math.pi; nk=len(K); cf,ec=Z['cf'],Z['ec']
bas=lambda x,z:np.stack([np.ones_like(x),x-ec[0],z-ec[1],(x-ec[0])**2*30,(x-ec[0])*(z-ec[1])*30,(z-ec[1])**2*30],-1)
def eyey(x,z): x=np.abs(np.asarray(x,float)); z=np.asarray(z,float); r2=((x-ec[0])/.0215)**2+((z-ec[1])/.0100)**2; return bas(x,z)@cf+.0004-.0014*np.clip(1-r2,0,1)
V=[K.copy()]; nv=K.shape[1]; _d={}; _e=[]
def _dup(v):      # inner lids and inner lips get points of their own and the unlined eye material, so no ink line leaks out of them
    global nv
    if v not in _d: _d[v]=nv; _e.append(v); nv+=1
    return _d[v]
FA=[([_dup(v) for v in f],'eye',[((40+80*(5 if g=='lid' else 6)+dx)/1024,1-(700+dy)/1024) for dx,dy in ((0,0),(8,0),(8,8),(0,8))]) if g in ('lid','inner') else (f,g,None) for f,g in zip(F,G)]; V.append(K[:,_e].copy())       # faces: verts, group, uv (or None)
def add(P): global nv; P=np.asarray(P,float); P=np.broadcast_to(P,(nk,)+P.shape[-2:]) if P.ndim==2 else P; V.append(P.copy()); a=np.arange(nv,nv+P.shape[1]); nv+=P.shape[1]; return a
# ---- eyeballs and irises
EY=1024; E0=K[0][Z['up0']],K[0][Z['lo0']]; ring=np.vstack([E0[0],E0[1][-2:0:-1]])[:, [0,2]]; PX=lambda a,b:(px(a,b)[0]*Q*mm,ZE+px(a,b)[1]*Q*mm); c0=np.array(PX(350,370.8)); IC=np.array(PX(347.8,366.8)); IRX,IRZ=.0103,.0108
def disc(outline,centre,rads,y,uvf,g,s):
    n=len(outline); rs=[]
    for r in rads: p=centre+(outline-centre)*r; rs.append((add(np.stack([s*p[:,0],y(p[:,0],p[:,1],r),p[:,1]],1)),p))
    cc=add(np.array([[s*centre[0],float(y(centre[0],centre[1],0.)),centre[1]]]))[0]
    for (a,pa),(b,pb) in zip(rs,rs[1:]):
        for i in range(n): j=(i+1)%n; f=[a[i],a[j],b[j],b[i]]; u=[uvf(q) for q in (pa[i],pa[j],pb[j],pb[i])]; u=[((1536/EY-a_) if (s<0 and uvf is iu) else a_,b_) for a_,b_ in u]; FA.append((f if s<0 else f[::-1],g,u if s<0 else u[::-1]))
    a,pa=rs[-1]
    for i in range(0,n,2): j,k=(i+1)%n,(i+2)%n; f=[a[i],a[j],a[k],cc]; u=[uvf(q) for q in (pa[i],pa[j],pa[k],centre)]; u=[((1536/EY-a_) if (s<0 and uvf is iu) else a_,b_) for a_,b_ in u]; FA.append((f if s<0 else f[::-1],g,u if s<0 else u[::-1]))
wu=lambda q:((20+(q[0]-.016)*9000)/EY,1-(260+(c0[1]-q[1])*9000)/EY); iu=lambda q:((768+(q[0]-IC[0])/IRX*236)/EY,1-(256-(q[1]-IC[1])/IRZ*236)/EY)
th=np.linspace(0,2*pi,33)[:-1]; io=np.stack([IC[0]+IRX*np.cos(th),IC[1]+IRZ*np.sin(th)],1)
if (ring[:,0]*np.roll(ring[:,1],-1)-np.roll(ring[:,0],-1)*ring[:,1]).sum()<0: ring=ring[::-1]
for s in (1,-1):
    disc(ring,c0,(1.09,.80,.45),lambda x,z,r:eyey(x,z)+.0010,wu,'eye',s); disc(io,IC,(1.,.62,.30),lambda x,z,r:eyey(x,z)-.0010+.0007*(1-np.asarray(r,float)),iu,'eye',s)
TURN=list(range(len(F),len(FA)))
# ---- inside of the mouth, upper teeth, tongue
sw=lambda i:[((40+80*i+dx)/EY,1-(700+dy)/EY) for dx,dy in ((0,0),(8,0),(8,8),(0,8))]
R0=np.r_[Z['mi0'],Z['mi1'][-2:0:-1]]; mr=K[:,R0]; nR=len(R0); op=K[:,Z['ml0'][0],2]-K[0,Z['ml0'][0],2]; up_=np.where(np.arange(nR)<=12,1,0)|np.where(np.arange(nR)>=nR-12,1,0); u_=np.abs(mr[0][:,0])/(MX[6]*Q*mm*.985); pr=np.sqrt(np.clip(1-u_**2,0,1)); r1=mr.copy(); r1[...,1]+=.009; r1[...,2]+=np.where(up_>0,1,-1)*pr*.0045; r2=mr.copy(); r2[...,0]*=.85; r2[...,1]+=.022; r2[...,2]+=np.where(up_>0,1,-1)*pr*.0035; a1,a2=add(r1),add(r2); cc=add(r2.mean(1,keepdims=True))[0]
for A,B in ((R0,a1),(a1,a2)):
    for i in range(nR): j=(i+1)%nR; FA.append(([A[j],A[i],B[i],B[j]][::-1],'eye',sw(2)))
for i in range(0,nR,2): j,k=(i+1)%nR,(i+2)%nR; FA.append(([a2[k],a2[j],a2[i],cc][::-1],'eye',sw(2)))
tx=np.linspace(-.0170,.0170,9); T=np.array([[(x,surf(abs(x),ZM)+.0052+dy,ZM+dz) for x in tx] for dz,dy in ((.0042,0),(-.0012,0),(-.0012,.003))]); ta=add(T.reshape(-1,3)); TURN+=list(range(len(FA),len(FA)+8))
for r in range(2):
    for i in range(8): FA.append(([ta[(r+1)*9+i],ta[(r+1)*9+i+1],ta[r*9+i+1],ta[r*9+i]],'eye',sw(3)))
tq=[]
for k in range(nk):
    o_=min(0,op[k]); g_=[]
    for j in range(5):
        for i in range(6): s_,t_=(i-2.5)/2.5,j/4; g_.append((s_*.0105*(1-.25*(1-t_)**2),surf(0,ZM)+.0085+.016*t_,ZM-.0052+o_*.72+.0028*(1-s_**2)*(1-.5*(1-t_)**2)+.002*t_-(.0016*(1-t_)**3)))
    tq.append(g_)
ta=add(np.array(tq))
for j in range(4):
    for i in range(5): FA.append(([ta[j*6+i],ta[j*6+i+1],ta[(j+1)*6+i+1],ta[(j+1)*6+i]],'eye',sw(4)))
V=np.concatenate(V,1)
def _fl(i):      # eyeballs, irises and teeth must face the viewer
    f,g,u=FA[i]; q=V[0][list(f)]; n=np.cross(q[2]-q[0],q[-1]-q[1]); return (list(f)[::-1],g,list(u)[::-1]) if n[1]>0 else FA[i]
for i in TURN: FA[i]=_fl(i)
skin=[f for f,g,_ in FA if g!='eye']; BV=[BVHTree.FromPolygons([tuple(p) for p in V[k]],skin) for k in range(nk)]
def front(k,x,z): h=BV[k].ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0]; return h.y if h is not None else np.nan
# ---- eyelashes: a solid bar along the lid edge with a wing, a short lower corner, a fine lower line; follows the lid in every expression
def crv(P,n): t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return np.stack([I(t+np.arange(len(t))*1e-9,P[:,i])(np.linspace(0,t[-1],n)) for i in range(3)],1)
LK=[];LF=[];LM=[]; NC=18; NR=10; LH0=np.ptp(K[0][np.r_[Z['up0'],Z['lo0']],2]); _c=np.array([PX(*p) for p in ((313,361.5),(319,355.5),(327,351.5),(338,349),(350,347.6),(361,346.6))]); _t=np.linspace(0,1,6); CR=np.stack([I(_t,_c[:,i])(np.linspace(0,1,NR)) for i in (0,1)],1); CW=np.sin(np.linspace(.25,pi-.1,NR))*.0010
tk=I([0,.10,.30,.55,.80,1.0],np.array([1.3,3.4,4.4,4.6,4.3,3.9])*mm)(np.linspace(0,1,NC))
for k in range(nk):
    P=[]
    for s,u,l in ((1,Z['up0'],Z['lo0']),(-1,Z['up1'],Z['lo1'])):
        c=crv(K[k][u],NC); lo=crv(K[k][l],NC); d=np.gradient(c[:,[0,2]],axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); n_=np.stack([-d[:,1],d[:,0]],1); n_*=np.sign(n_[:,1:2]+1e-9); w=d[-1]*np.sign(1) ; wd=w*.72+n_[-1]*.69*.55; wd/=np.linalg.norm(wd); o=c[-1]
        opn=float(np.clip(1.25*abs(c[NC//2,2]-lo[NC//2,2])/LH0,0,1)); top=np.stack([c[:,0]+n_[:,0]*tk,c[:,1],c[:,2]+n_[:,1]*tk],1); bot=np.stack([c[:,0]-n_[:,0]*.0004,c[:,1],c[:,2]-n_[:,1]*.0004],1); ext=[(.0036,.0022,-.0006),(.0072,.0005,.0001)]; T_=list(top);B_=list(bot)
        for e,a,b in [(e_*(.4+.6*opn),a_,b_) for e_,a_,b_ in ext]: T_.append(np.array((o[0]+wd[0]*e+n_[-1][0]*a,o[1]+e*.55,o[2]+wd[1]*e+n_[-1][1]*a))); B_.append(np.array((o[0]+wd[0]*e+n_[-1][0]*b,o[1]+e*.55,o[2]+wd[1]*e+n_[-1][1]*b)))
        T_,B_=np.array(T_),np.array(B_); M_=(T_+B_)/2
        ox=.0016*(1-opn)
        for q,lf in ((T_,.0004+ox),(M_,.0016+ox),(B_,.0007+ox)):
            for p in q: y=front(k,p[0],p[2]); P.append((p[0],(min(y,p[1]+.002) if np.isfinite(y) and abs(y-p[1])<.008 else p[1])-lf,p[2]))
        dl=np.gradient(lo[:,[0,2]],axis=0); dl/=np.linalg.norm(dl,axis=1,keepdims=True); nl=np.stack([-dl[:,1],dl[:,0]],1); nl*=-np.sign(nl[:,1:2]+1e-9)
        for (i0,i1,w0,w1,nc) in ((NC-1,NC-7,.0068,.0002,6),(NC-7,4,.00075,.0003,9)):
            ii=np.linspace(i0,i1,nc); q0=np.stack([np.interp(ii,np.arange(NC),lo[:,j]) for j in range(3)],1); nn=np.stack([np.interp(ii,np.arange(NC),nl[:,j]) for j in range(2)],1); ww=np.linspace(max(.0004,w0*opn),w1,nc) if nc==6 else w0*np.sin(np.linspace(.35,pi-.2,nc))
            for a in (-.12,1.):
                for qi,(p,m_,w_) in enumerate(zip(q0,nn,ww)):
                    x,z=p[0]+m_[0]*w_*a,p[2]+m_[1]*w_*a
                    if nc==6 and a==1. and qi==0 and opn>.25: x,z=B_[NC][0],B_[NC][2]
                    y=front(k,x,z); P.append((x,(min(y,p[1]) if np.isfinite(y) and abs(y-p[1])<.006 else p[1])+(.004 if nc==6 and opn<.25 else -.0005),z))
    for s,u in ((1,Z['up0']),(-1,Z['up1'])):
        c=crv(K[k][u],NC)-crv(K[0][u],NC); sx0=K[0][u][:,0]*s
        for a in (1,0):
            for (x,z),w_ in zip(CR,CW): t_=(x-CR[0,0])/(CR[-1,0]-CR[0,0]); d=np.array([0,c[NC//2,2]])*.42*np.sin(pi*np.clip(t_*.86+.02,0,1))**.8; X_,Z_=s*x+d[0],z+d[1]+a*w_; y=front(k,X_,Z_); P.append((X_,y-.0005,Z_))
    LK.append(P)
LK=np.array(LK); nl_=NC+2; per=3*nl_+12+18
for s in (0,1):
    o=s*per
    for r in range(2):
        for i in range(nl_-1): LF.append([o+(r+1)*nl_+i,o+(r+1)*nl_+i+1,o+r*nl_+i+1,o+r*nl_+i]); LM.append(0)
    for st,nc,mt in ((3*nl_,6,0),(3*nl_+12,9,1)):
        for i in range(nc-1): LF.append([o+st+nc+i,o+st+nc+i+1,o+st+i+1,o+st+i]); LM.append(mt)
for s in (0,1):
    o=2*per+s*2*NR
    for i in range(NR-1): LF.append([o+i,o+i+1,o+NR+i+1,o+NR+i]); LM.append(1)
def outward(P,F_): return [f if np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])[1]<0 else f[::-1] for f in F_]
LF=outward(LK[0],LF)
# ---- eyebrows as drawn in his reference, on the skin
bd={'Angry':(-5,-1.5,3),'Sorrow':(5,1.5,-3.5),'Joy':(2,3.5,2),'Fun':(2,3.5,2),'Surprised':(5,6,4.5)}; _B=[(400,330.4,.8),(384,329.4,2.6),(372,330.2,4.2),(362,332.3,5.6),(352,334.8,7.2),(340,338.2,8.8),(325,343,10),(312,347.8,9.2),(303.5,352.6,4)]; bp=np.array([PX(a,b) for a,b,_ in _B]); NB=14; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(bp,axis=0),axis=1))]; u=np.linspace(0,t[-1],NB); C0=np.stack([I(t,bp[:,i])(u) for i in (0,1)],1); TH=I(t,np.array([c for _,_,c in _B])*.622*Q*mm/2)(u); BK=[];BF=[]
for k,nm in enumerate(NM):
    e=next((v for a,v in bd.items() if nm in ('Fcl_ALL_'+a,'Fcl_BRW_'+a)),(0,0,0)); dz=np.interp(np.linspace(0,1,NB),(0,.5,1),e[::-1])*mm; c=C0.copy(); c[:,1]+=dz; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); n_=np.stack([-d[:,1],d[:,0]],1); n_*=np.sign(n_[:,1:2]); P=[]
    for s in (1,-1):
        for a,lf in ((1,.0007),(.45,.0016),(-.45,.0016),(-1,.0007)):
            for p,m_,w_ in zip(c,n_,TH): x,z=p[0]+m_[0]*w_*a,p[1]+m_[1]*w_*a; P.append((s*x,front(k,s*x,z)-lf,z))
    BK.append(P)
BK=np.array(BK); BF=outward(BK[0],[[s*4*NB+(r+1)*NB+i,s*4*NB+(r+1)*NB+i+1,s*4*NB+r*NB+i+1,s*4*NB+r*NB+i] for s in (0,1) for r in range(3) for i in range(NB-1)])
# ---- mouth line: follows the upper lip edge
ML=np.r_[Z['mu1'][::-1],Z['mu0'][1:]]; MK=[]; NL=21
for k in range(nk):
    q=crv(K[k][ML],NL); lw=.00046*(np.clip(1-np.abs(np.linspace(-1,1,NL))**5,0,1)*.85+.15); P=[]
    for a,lf in ((1,.0003),(0,.0007),(-1,.0003)):
        for p,w_ in zip(q,lw): z=p[2]+a*w_-.0001; y=front(k,p[0],z); P.append((p[0],(min(y,p[1]) if np.isfinite(y) and abs(y-p[1])<.004 else p[1])-lf,z))
    MK.append(P)
MK=np.array(MK); MF=outward(MK[0],[[(r+1)*NL+i,(r+1)*NL+i+1,r*NL+i+1,r*NL+i] for r in range(2) for i in range(NL-1)]); assert np.isfinite(BK).all() and np.isfinite(LK).all() and np.isfinite(MK).all()
# ---- textures
ref=RX['tripo_leon']; SK=np.array(ref['skin']); HA=(.185,.420,.690); CO=tuple(ref['neck']); N=2048; den=3950.; R_=N*.985/(2*pi*den); aY=YC
def flat(p): a=math.atan2(p[0],-(p[1]-aY)); return a
fu=lambda a,z:(N/2+a*R_*den,40+(ZE+.125-z)*den)
S=C.ImageSurface(C.FORMAT_RGB24,N,N); g=C.Context(S); g.set_source_rgb(*SK); g.paint()
def stroke(P,wd,col,al):
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]+np.arange(len(P))*1e-6; u=np.linspace(0,t[-1],70); Q=np.stack([I(t,P[:,i])(u) for i in (0,1)],1); W_=np.interp(np.linspace(0,1,70),np.linspace(0,1,len(wd)),wd)[:,None]/2; T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); M=np.stack([-T[:,1],T[:,0]],1); A=np.vstack([Q+M*W_,(Q-M*W_)[::-1]]); g.move_to(*A[0]); [g.line_to(*p) for p in A[1:]]; g.close_path(); g.set_source_rgba(*col,al); g.fill()
for u,l in ((Z['up0'],Z['lo0']),(Z['up1'],Z['lo1'])):
    f_=lambda ix:[fu(flat(p),p[2]) for p in K[0][ix]]; stroke(f_(l),[3,11,13,13,11,4],tuple(SK*(.90,.72,.68)),.50); stroke(f_(u)[:6],[6,9,4],tuple(SK*(.86,.62,.58)),.55); a,b=f_(l)[0]; gr=C.RadialGradient(a,b,0,a,b,16); gr.add_color_stop_rgba(0,*(SK*(.92,.66,.64)),.75); gr.add_color_stop_rgba(1,*(SK*(.92,.66,.64)),0); g.arc(a,b,16,0,7); g.set_source(gr); g.fill()
g.set_source_rgb(*HA); _h=[(pi,-72),(2.35,-72),(2.10,-30),(2.0,0),(1.90,22),(1.62,34),(1.45,45),(1.25,52),(1.05,80),(.90,104)]; hp=[(-a,ZE+b*mm) for a,b in _h]+[(a,ZE+b*mm) for a,b in _h[::-1]]+[(pi,ZE+.14),(-pi,ZE+.14)]; g.move_to(*fu(*hp[0])); [g.line_to(*fu(*p)) for p in hp[1:]]; g.close_path(); g.fill(); g.rectangle(0,0,N,38); g.fill()
ear0=(300,1640); EX=lambda a,b:(ear0[0]+((-169.9+(a-567)*.622+169.9)*Q*mm-.1699+.026)*den,ear0[1]-((369-b-6)*.622*Q*mm+.016)*den)
def poly(P,col,al): P=[EX(*p) for p in P]; n=len(P); g.new_path(); m=lambda p,q:((p[0]+q[0])/2,(p[1]+q[1])/2); g.move_to(*m(P[-1],P[0])); [(lambda p,e,c:g.curve_to(*[c[i]+(p[i]-c[i])*2/3 for i in (0,1)],*[e[i]+(p[i]-e[i])*2/3 for i in (0,1)],*e))(P[i],m(P[i],P[(i+1)%n]),m(P[i-1],P[i])) for i in range(n)]; g.close_path(); g.set_source_rgba(*col,al); g.fill()
poly([(781,375),(786,360),(795,350),(803,350),(811,360),(814,375),(811,392),(801,407),(790,414),(777,417),(775,410),(780,400),(779,388)],SK*(.90,.79,.76),.95); poly([(798,372),(806,371),(809,384),(806,395),(801,382)],SK*(1.,1.,1.),1.); poly([(780,395),(789,396),(790,408),(784,415),(777,417),(776,411)],SK*(.80,.64,.61),.9)
for P_,w_ in (([(780,376),(785,361),(797,350.5),(806,354),(813,366),(814,376)],[1,5,7,6,4,1]),([(781,375),(788,373.5),(796,379),(800,390),(799.5,400)],[1,4,5,4,1]),([(779,388),(781,396),(776,406),(773,413),(774,420),(785,415),(796,410),(806,398)],[1,5,6,6,6,6,4,1]),([(790,361),(793,366),(797,369)],[4,4,1]),([(779,380),(782,386),(786,390)],[4,4,1])): stroke([EX(*p) for p in P_],w_,tuple(SK*(.55,.42,.40)),.85)
SWF={}
for i,(k,c) in enumerate(dict(skin=SK,collar=CO,lid=SK*(.93,.74,.70),lip=(.45,.13,.14)).items()): g.set_source_rgb(*c); g.rectangle(900+120*i,1500,120,120); g.fill(); SWF[k]=(960+120*i,1560)
S.flush(); cv2.imwrite(H+'leon_poly_face.png',np.frombuffer(S.get_data(),np.uint8).reshape(N,S.get_stride()//4,4)[:,:,:3].copy())
S=C.ImageSurface(C.FORMAT_RGB24,EY,EY); g=C.Context(S); g.set_source_rgb(.965,.965,.975); g.paint(); P=[(20+(p[0]-.016)*9000,260+(c0[1]-p[2])*9000) for p in K[0][Z['up0']]]; g.move_to(*P[0]); [g.line_to(*p) for p in P[1:]]; [g.line_to(x+4,y+34) for x,y in P[::-1]]; g.close_path(); g.set_source_rgb(.80,.82,.90); g.fill(); g.move_to(*P[0]); [g.line_to(*p) for p in P[1:]]; g.line_to(P[-1][0],0); g.line_to(P[0][0],0); g.close_path(); g.fill()
D1,D2,M1,M2,B1,B2,RG,PU,PI,GL,RM=pal((.28,.56,.86)); g.set_source_rgb(*RM); g.rectangle(512,0,512,512); g.fill(); g.save(); g.translate(768,256); g.scale(472,472); g.translate(-.5,-.5)
def ell(X,Y,a,b,col,rot=0): g.save(); g.translate(X,Y); g.rotate(rot); g.scale(a,b); g.arc(0,0,1,0,7); g.restore(); g.set_source_rgb(*col); g.fill()
def lin(y0,y1,st): q=C.LinearGradient(0,y0,0,y1); [q.add_color_stop_rgb(t,*c) for t,c in st]; return q
g.save(); g.arc(.5,.5,.462,0,7); g.clip(); g.set_source(lin(.06,.62,((0,D1),(.55,D2),(1,M1)))); g.paint(); g.move_to(0,.53); g.curve_to(.16,.47,.20,.585,.30,.555); g.curve_to(.40,.53,.60,.53,.70,.555); g.curve_to(.80,.585,.84,.47,1,.53); g.line_to(1,1); g.line_to(0,1); g.close_path(); g.set_source(lin(.50,.95,((0,M2),(1,B1)))); g.fill()
for i in range(44): t=2*pi*(i+.5)/44+.05*math.sin(i*2.3); l0,l1=.28,.36+.06*math.sin(i*1.7); g.set_source_rgba(*((*GL,.38) if math.sin(t)>.12 else (*D1,.40))); g.move_to(.5+l0*math.cos(t-.02),.5+l0*math.sin(t-.02)); g.line_to(.5+l1*math.cos(t),.5+l1*math.sin(t)); g.line_to(.5+l0*math.cos(t+.02),.5+l0*math.sin(t+.02)); g.fill()
g.restore(); ell(.5,.83,.215,.085,B2); ell(.5,.485,.155,.20,RG); ell(.5,.475,.120,.165,PU); ell(.325,.335,.125,.100,(1,1,1),-.45); ell(.690,.690,.055,.036,GL,-.75); g.restore()
for i,c in ((2,(.36,.095,.115)),(3,(.985,.975,.965)),(4,(.90,.47,.45)),(5,tuple(SK*(.80,.58,.55))),(6,(.45,.13,.14))): g.set_source_rgb(*c); g.rectangle(5+80*i,665,78,78); g.fill()
S.flush(); cv2.imwrite(H+'leon_poly_eyes.png',np.frombuffer(S.get_data(),np.uint8).reshape(EY,S.get_stride()//4,4)[:,:,:3].copy())
# ---- his body from the game, without the old head part; hair texture already cleaned
bpy.ops.wm.open_mainfile(filepath='work/lk/leon_body_ear.blend'); arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; b=bpy.data.objects['part_body']; me=b.data
for o in list(bpy.data.objects):
    if o not in (arm,b): bpy.data.objects.remove(o)
pid=np.array([round(me.uv_layers[1].data[p.loop_start].uv.x) for p in me.polygons]); _o=np.load(H+'oldneck.npz'); gn=[str(a) for a in _o['names']]; RP=_o['P']; RW=[{gn[i]:float(w[i]) for i in np.nonzero(w>1e-3)[0]} for w in _o['W']]
hf=[tuple(p.vertices) for p,k in zip(me.polygons,pid) if k==42]; HV=np.array([v.co[:] for v in me.vertices])
def mat(nm,img):
    m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0; t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.links.new(t.outputs[0],bs.inputs['Base Color']); return m
def load(p,nm): i=bpy.data.images.load(p); i.name=nm; i.pack(); return i
def sws(nm,col): i=bpy.data.images.new('tripo_leon_'+nm[4:],16,16); i.pixels.foreach_set(np.tile(np.array([*col,1.],np.float32),256)); i.filepath_raw=H+nm+'.png'; i.file_format='PNG'; i.save(); return mat(nm,load(H+nm+'.png','tripo_leon_'+nm[4:]))
sh=np.array((X0,0,0)); hm=bpy.data.meshes.new('head'); hm.from_pydata((V[0]+sh).tolist(),[],[list(map(int,f)) for f,_,_ in FA]); hm.materials.append(mat('mat_face',load(H+'leon_poly_face.png','tripo_leon_face'))); hm.materials.append(mat('mat_eyes',load(H+'leon_poly_eyes.png','tripo_leon_eyes'))); ul=hm.uv_layers.new(name='UVMap').data
for p,(f,gr,uv) in zip(hm.polygons,FA):
    p.use_smooth=True; p.material_index=int(gr=='eye'); q=V[0][f]
    if uv is None:
        if gr=='neck' or gr in ('under','lid','inner'): sx,sy=SWF[dict(neck='collar',under='skin',lid='lid',inner='lip')[gr]]; uv=[(sx+dx,sy+dy) for dx,dy in ((0,0),(6,0),(6,6),(0,6))][:len(f)]
        elif gr=='ear': uv=[(ear0[0]+(v_[1]+.026)*den,ear0[1]-(v_[2]-ZE+.016)*den) for v_ in q]
        else:
            a=np.array([flat(v_) for v_ in q]); m_=math.atan2(q[:,0].mean(),-(q[:,1].mean()-aY)); a=a+2*pi*np.round((m_-a)/(2*pi)); uv=[fu(x,v_[2]) for x,v_ in zip(a,q)]
        uv=[(x/N,1-y/N) for x,y in uv]
    for l,c in zip(p.loop_indices,uv): ul[l].uv=c
hm.update(); h=bpy.data.objects.new('head',hm); arm.users_collection[0].objects.link(h); h.shape_key_add(name='Basis')
for k in range(1,nk): s_=h.shape_key_add(name=NM[k],from_mix=False); s_.data.foreach_set('co',(V[k]+sh).astype(np.float32).ravel()); s_.value=0
# weights: the head bone; the neck takes what the old neck had
T=cKDTree(RP); ng={v for f,gr,_ in FA if gr in ('neck',) for v in f}; W={}; zc=V[0][:,2]
for v in range(V.shape[1]):
    w={'head':1.}
    if v in ng:
        dd,ii=T.query(V[0][v]+sh,4); dd=1/(dd+1e-4); dd/=dd.sum(); w={}
        for i,x in zip(ii,dd):
            for a,y in RW[i].items(): w[a]=w.get(a,0)+x*y
        w=dict(sorted(w.items(),key=lambda t:-t[1])[:4]); s_=sum(w.values()); w={a:x/s_ for a,x in w.items()}
    for a,x in w.items(): W.setdefault(a,[]).append((v,x))
for a,l in W.items(): g_=h.vertex_groups.new(name=a); [g_.add([i],x,'REPLACE') for i,x in l]
# light: smoothed copy of the face for the normals; the nose keeps most of its own shape, closed lids the light of a plain round head
sv=np.array(sorted({v for f,gr,_ in FA if gr not in ('eye','inner','lid') for v in f})); P_=V[0][sv]; N_=np.array([hm.vertices[v].normal[:] for v in sv]); TT=cKDTree(P_); sg=.016; NA=np.array([v.normal[:] for v in hm.vertices]); M_=np.zeros_like(N_)
for i,nb in enumerate(TT.query_ball_point(P_,sg*2.2)): nb=np.array(nb); w_=np.exp(-(np.linalg.norm(P_[nb]-P_[i],axis=1)/sg)**2)*np.clip(N_[nb]@np.array((0,-1.,0))+.35,.02,1); M_[i]=w_@N_[nb]
M_/=np.linalg.norm(M_,axis=1,keepdims=True); fr=(1-.25*np.exp(-(P_[:,0]/.011)**2-((P_[:,2]-ZE+.046)/.016)**2))*np.clip((-.030-P_[:,1])/.035,0,1)*np.clip((P_[:,2]-ZE+.118)/.010,0,1)*.92; M2=np.array([(np.exp(-(np.linalg.norm(P_[nb]-P_[i],axis=1)/.015)**2)[:,None]*N_[nb]).sum(0) for i,nb in enumerate(TT.query_ball_point(P_,.030))]); M2/=np.linalg.norm(M2,axis=1,keepdims=True); eset={v for f,gr,_ in FA if gr=='ear' for v in f}; q_=np.array([.92*float(np.clip((-.0335-V[0][v][1])/.006,0,1)) if v in eset else .85 for v in sv]); NB_=N_*(1-q_[:,None])+M2*q_[:,None]; R=NB_*(1-fr[:,None])+M_*fr[:,None]; BL=np.stack([P_[:,0]*.85,-np.full(len(P_),.085),(P_[:,2]-ZE)*.45],1); BL/=np.linalg.norm(BL,axis=1,keepdims=True); we=.92*np.exp(-(np.maximum(np.abs(np.abs(P_[:,0])-.045)-.014,0)/.012)**2-(np.maximum(np.abs(P_[:,2]-ZE-.003)-.007,0)/.011)**2)*(P_[:,1]<-.06); R=R*(1-we[:,None])+BL*we[:,None]; NA[sv]=R/np.linalg.norm(R,axis=1,keepdims=True); hm.normals_split_custom_set_from_vertices(NA.tolist())
def piece(nm,KV,FV,ms,mi=None):
    m=bpy.data.meshes.new(nm); P0=KV[0]+sh; m.from_pydata(P0.tolist(),[],[list(map(int,f)) for f in FV]); o=bpy.data.objects.new(nm,m); arm.users_collection[0].objects.link(o); [m.materials.append(x) for x in ms]; m.polygons.foreach_set('use_smooth',[True]*len(FV)); (mi is not None) and m.polygons.foreach_set('material_index',mi); uu=m.uv_layers.new(name='UVMap').data; lo,hi=P0.min(0),P0.max(0)
    for l in m.loops: q=P0[l.vertex_index]; uu[l.index].uv=((q[0]-lo[0])/(hi[0]-lo[0]),(q[2]-lo[2])/(hi[2]-lo[2]))
    o.shape_key_add(name='Basis')
    for k in range(1,nk): s_=o.shape_key_add(name=NM[k],from_mix=False); s_.data.foreach_set('co',(KV[k]+sh).astype(np.float32).ravel()); s_.value=0
    g_=o.vertex_groups.new(name='head'); g_.add(list(range(len(m.vertices))),1.,'REPLACE'); o.parent=arm; o.modifiers.new('Armature','ARMATURE').object=arm; return o
piece('Eyebrows',BK,BF,[sws('mat_brow',(.120,.250,.440))]); piece('Eyelashes',LK,LF,[sws('mat_lash',(.062,.040,.052)),sws('mat_lidline',tuple(SK*(.62,.46,.46)))],LM); piece('Mouth_Line',MK,MF,[sws('mat_mouthline',(.270,.085,.095))])
h.parent=arm; h.modifiers.new('Armature','ARMATURE').object=arm; hm.uv_layers[0].name='UVMap'; u2=hm.uv_layers.new(name='UVMap.001'); [setattr(l,'uv',(19.,0.)) for l in u2.data]; me.uv_layers[0].name='UVMap'; me.uv_layers[1].name='UVMap.001'
# what of the new face sticks out of the hair at the crown?
HB=BVHTree.FromPolygons([tuple(p) for p in HV],hf); out=[v for v in sv if V[0][v][2]>ZE+.07 and HB.ray_cast(Vector(V[0][v]+sh),Vector((V[0][v]-np.array((0,-.045,ZE+.02)))/np.linalg.norm(V[0][v]-np.array((0,-.045,ZE+.02)))))[0] is None]; print('crown points not under hair',len(out))
for a in bpy.data.actions: a.use_fake_user=True
tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons); print('head tris',tri(hm),'non-quads',sum(len(p.vertices)!=4 for p in hm.polygons),'shapes',nk-1,'weights',{a:len(l) for a,l in W.items()}); bpy.ops.wm.save_as_mainfile(filepath=H+'leon_poly_parts.blend')
for o in (b,h): o.data.uv_layers.active_index=0
bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active=b; bpy.ops.object.join(); print('JOINED tris',tri(b.data),[m.name for m in b.data.materials],'clips',len(bpy.data.actions)); [setattr(m,'object',arm) for m in b.modifiers if m.type=='ARMATURE']
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys: [setattr(k,'value',0) for k in o.data.shape_keys.key_blocks]
bpy.ops.wm.save_as_mainfile(filepath=H+'leon_poly.blend',compress=True)
if 'noexp' not in sys.argv:
    bpy.ops.object.select_all(action='DESELECT'); [bpy.data.objects[q].select_set(True) for q in ('part_body','Eyebrows','Eyelashes','Mouth_Line')]; arm.select_set(True); bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.gltf(filepath=H+'tripo_leon_poly.glb',export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_tangents=False,export_skins=True,export_morph=True,export_morph_normal=False,export_apply=False,export_image_format='AUTO',export_animations=True,export_animation_mode='ACTIONS')
