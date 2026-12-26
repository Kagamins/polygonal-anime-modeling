# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_cage.py
# Origin: cast of 32, 17 Dec (original file hb/cage.py).
# What: The same 913-point cage carried to any character from its own measurements.
# Local imports: cfgsneck, specs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/hb/, /tmp/cg_
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_cage.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""the hand-built cage (Silhouette type) carried to any character: same 913 points and loops as Mike and Leon, placed from that character's own measurements"""
import numpy as np,os; from scipy.interpolate import PchipInterpolator as I; from scipy.ndimage import gaussian_filter1d as g1
from cast_specs import n as CH,r as R_,adult,eye,new; H_='work/hb/'; mm=1e-3
M=None if new else dict(np.load(H_+f'm_{CH}.npz')); ds=float(R_['ds'] if new else M['ds']); ZE=float(R_['ez'] if new else M['ez']); U=ds/150; es=U/5.785e-4      # U: metres per drawing unit, es: size against Leon
Bs=[dict(np.load(H_+f'base_{k}.npz')) for k in ('mk2','lk')]; nm=[str(a) for a in Bs[0]['names']]; IX={a:int(i) for a,i in zip(nm,Bs[0]['idx'])}; F=[[int(i) for i in f] for f in Bs[0]['F']]; G=[str(g) for g in Bs[0]['G']]
(xi,zi),(xp,zp),(xo,zo),(xl,zl),iris,lash=eye
chin=-float(R_['R'])*150 if new else (float(M['chin'])-ZE)/U; mou=-float(R_['m'])*150 if new else (float(M['mouth'])-ZE)/U; nos=-float(R_['n'])*150 if new else (float(M['nose'])-ZE)/U
tip=nos+3; nb=tip+(mou-tip)*.33; top1=max(zp+28,58); LZ=[chin-12,chin,chin+14,mou,nb,tip,min(zl-10,(zl+tip)/2),zl,0,zp,top1,top1+44,top1+96]
def land(b):      # the same landmarks on a base, in its own units
    P=b['P']; u=b['ds']/150; z=lambda a:(P[IX[a]][2]-b['ZE'])/u; c=z('s1r10'); return [c-12,c,z('yr10'),(b['ZM']-b['ZE'])/u,z('nb'),z('tip'),z('u2r3'),z('e0k10'),0,max(z('e0k3'),z('e0k4')),z('c3r-1'),z('c3r-2'),z('c3r-3')]
ZM=ZE+mou*U; YC=0.; V=[None]*len(Bs[0]['P']); sm=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(v,float)-a)/(b-a),0,1))
def mono(a): a=np.array(a,float); return np.maximum.accumulate(a+np.arange(len(a))*1e-6)
Zm=[(lambda l:(I(mono(l),mono(LZ),extrapolate=True),I(mono(LZ),mono(l),extrapolate=True)))(land(b)) for b in Bs]      # base height -> his height and back
sil=[]      # outline of each base cage
for b in Bs:
    P=b['P']/ (b['ds']/150); E_=sorted({tuple(sorted(e)) for f,g in zip(F,G) if g not in ('ear','neck','under','inner','lid') for e in zip(f,f[1:]+f[:1])}); E_=np.array(E_); h=P[:,2]-b['ZE']/(b['ds']/150); zs=np.linspace(h[IX['s1r10']]+1,h[IX['c3r-3']]-1,160); w=[]
    for z in zs: a,c=E_.T; m=(h[a]-z)*(h[c]-z)<=0; t=(z-h[a[m]])/(h[c[m]]-h[a[m]]+1e-9); w.append((P[a[m],0]+t*(P[c[m],0]-P[a[m],0])).max())
    sil.append((zs,np.array(w)))
hz=np.linspace(chin+1,LZ[-1]-1,240)
if new: j=np.array(sorted(R_['jaw'])); own=I(np.r_[chin,j[:,0],LZ[-1]],np.r_[max(6,j[0,1]*.5),j[:,1],j[-1,1]*.80])(hz)
else:
    ok=np.isfinite(M['W']); z=(M['zs'][ok]-ZE)/U; w=g1(M['W'][ok]/U,1.5); own=np.interp(hz,z,w); k=hz>z[-1]-3; own[k]=w[-3]*np.sqrt(np.clip(1-((hz[k]-z[-1]+3)/170)**2,.2,1))
if 'jawref' in R_:      # the drawn jaw line, stretched to his chin; above the eyes the measured head
    j=np.array(sorted(R_['jawref'])); fz=chin/(j[0,0]-4); jz=I(np.r_[chin,j[:,0]*fz],np.r_[j[0,1]*.55,j[:,1]]); w0=float(np.interp(0,hz,own)); q=np.clip(j[-1,1]/w0,.90,1.06); own=np.where(hz<0,jz(np.clip(hz,chin,0)),own*(q+(1-q)*np.clip(hz/60,0,1)))
k=hz<chin+42; A=[1-adult,adult]; bw=[np.interp(Zm[i][1](hz),*sil[i]) for i in (0,1)]; cwf=1+.45*(float(R_.get('cw',1.))-1); rat=[g1(np.where(k,np.interp(chin+42,hz,own/bw[i])*(1+(cwf-1)*np.clip((chin+42-hz)/30,0,1)),own/bw[i]) if not (new or 'jawref' in R_) else np.where(hz<chin+14,np.interp(chin+14,hz,own/bw[i]),own/bw[i]),3) for i in (0,1)]; own=A[0]*bw[0]*rat[0]+A[1]*bw[1]*rat[1]
zU=np.linspace(chin-11,LZ[-1]+6,400); _W=sum(A[i]*np.interp(Zm[i][1](zU),(Bs[i]['zs'])/(Bs[i]['ds']/150),Bs[i]['W']/(Bs[i]['ds']/150))*np.interp(zU,hz,rat[i]) for i in (0,1))
# front profile without the nose, in metres: the bases' shape, his own measured depth where there is one
bd=[Bs[i]['B']/(Bs[i]['ds']/150) for i in (0,1)]; bz=[Bs[i]['zs']/(Bs[i]['ds']/150) for i in (0,1)]; prof=sum(A[i]*(np.interp(Zm[i][1](zU),bz[i],bd[i])-np.interp(0,bz[i],bd[i])) for i in (0,1))      # 0 at the nose bridge
if new:
    _m=np.load(H_+f'm_{CH}.npz'); YB=float(_m['ym'])-float(np.interp(mou,zU,prof))*U+.001; YB=float(_m['lf'])+.016 if not np.isfinite(YB) else YB; YB=max(YB,float(_m['lf'])+.012) if np.isfinite(_m['lf']) else YB; YB+=float(R_.get('back',0))
if new: _B=YB+prof*U*R_.get('dp',1.)
else:
    ok=np.isfinite(M['B']); z=(M['zs'][ok]-ZE)/U; b_=g1(M['B'][ok],1.5); m=((z<nb+2)|(z>4))&(z>chin+7); m&=(z<z[m].max()-2); raw=np.interp(zU,z[m],b_[m]); base=prof*U; d=raw-base; d=g1(d,6); d[zU<chin+9]=np.interp(chin+9,zU,d); d[zU>z[m].max()-4]=np.interp(z[m].max()-4,zU,d); _B=base+d; YB=float(np.interp(0,zU,_B))
Dp=sum(A[i]*(-(Bs[i]['YC'])*-1-0+(Bs[i]['YC']-np.interp(0,bz[i],Bs[i]['B']))/(Bs[i]['ds']/150)-Bs[i]['YC']) for i in (0,1)); WE=float(np.interp(0,zU,_W)); Dp=sum(A[i]*(Bs[i]['YC']-np.interp(0,bz[i],Bs[i]['B']))/np.interp(0,bz[i],Bs[i]['W']) for i in (0,1))*WE*U      # depth from the bridge to the widest section
YC=YB+Dp; zz=lambda h:ZE+np.asarray(h,float)*U; W=I(zz(zU),_W*U,extrapolate=True); B=I(zz(zU),_B,extrapolate=True)
DB=lambda z:sum(A[i]*np.interp(Zm[i][1]((np.asarray(z,float)-ZE)/U),bz[i],Bs[i]['DB'])/(Bs[i]['ds']/150) for i in (0,1))*U*(WE/sum(A[i]*np.interp(0,bz[i],Bs[i]['W'])/(Bs[i]['ds']/150) for i in (0,1)))
PE=I(zz([chin-12,chin+20,mou,tip,0,60,top1+100]),np.array([1.95,2.05,2.25,2.35,2.3,2.5,2.5])); ga=lambda x,z,cx,cz,sx,sz:np.exp(-((x-cx)/sx)**2-((z-cz)/sz)**2); ew=(xo-xi)/62; eh=(zp-zl)/45
def sculpt(x,z):
    g=lambda cx,h,sx,sz:ga(x,z,cx*U,zz(h),sx*U,sz*U); return es*(7.8*g(xi+2,min(0,zi),20,19)+(4.0+2.5*adult)*g((xi+xo)/2+1,(zp+zl)/2,30*ew,18*max(1,eh))+(1.5+2.5*adult)*g(xo,2,23,20)-1.6*g(72,(zl+tip)/2-4,30,18)-1.0*g(74,zp+18,42,12)-.7*g(0,mou+8,23,6.5)-.9*g(0,mou-11,19,6.5))*mm
def surf(x,z): w,b,p=W(z),B(z),PE(z); u=np.clip(np.abs(x)/w,0,.9995); return YC-(YC-b)*np.sqrt(1-u**p)+sculpt(np.abs(x),z)
def side(t,z): a=np.radians(t); w,b,p=W(z),B(z),PE(z); s,c=np.sin(a),np.cos(a); x=w*s**(2/p); y=YC-(YC-b)*c if c>=0 else YC+DB(z)*(-c)**.85; return np.array((x,y+(sculpt(x,z) if c>0 else 0),float(z)))
N=dict(IX); P_=lambda a:V[N[a]]
def xmap(i,x,h):      # base x (units) at his height h -> his x: the eye corners land on his eye corners, the outline on his outline
    b=Bs[i]; u=b['ds']/150; bi,bo=b['P'][IX['e0k14']][0]/u,b['P'][IX['e0k6']][0]/u; wb=np.interp(Zm[i][1](h),*sil[i]); wc=np.interp(h,hz,own) if h>chin+10 else wb*np.interp(chin+10,hz,rat[i]); f=float(sm(tip,(tip+zl)/2,h)); s=wc/wb
    g=np.interp(x,[0,bi,bo,max(wb,bo+4)],[0,xi,min(xo,wc-9),max(wc,xo+4)]); return f*g+(1-f)*x*s
def carry(a):
    p=[]; 
    for i in (0,1): b=Bs[i]; u=b['ds']/150; q=b['P'][IX[a]]/u; h=float(Zm[i][0](q[2]-b['ZE']/u)); p.append(np.array((xmap(i,q[0],h),h)))
    return A[0]*p[0]+A[1]*p[1]
off=lambda a:sum(A[i]*(Bs[i]['P'][IX[a]][1]-np.interp((Bs[i]['P'][IX[a]][2]-Bs[i]['ZE']),Bs[i]['zs'],Bs[i]['B']))/(Bs[i]['ds']/150) for i in (0,1))      # how far a nose or jaw point stands off the profile, units
NOSE=[f'c{i}r{r}' for i in (0,1) for r in (1,2,3,4,5)]+['c2r4','c2r5','tip','t1','nb','s1']; nk=float(R_.get('nosek',.92 if not R_.get('female') and adult>.6 else .80))
for a in nm:
    if a[0]=='c' or a[0] in 'u' or a.startswith('yr'): x,h=carry(a); V[N[a]]=np.array((x*U,surf(x*U,float(zz(h))),float(zz(h))))
for a in NOSE:
    x,h=carry(a); o=off(a); o=o*nk if o<0 else o; V[N[a]]=np.array((x*U*(.94 if adult<.6 else 1.),float(B(zz(h)))+o*U+(0 if a not in ('c2r4','c2r5','s1') else 0),float(zz(h))))
TS=[[A[0]*a+A[1]*b for a,b in zip(p,q)] for p,q in (([72,80.5,89,101,115,131,149],[70,80,89,95,101,116,133]),)][0]; EAR=R_.get('ear',True)
for a in nm:
    if a[0]=='s' and 'r' in a and a!='s1':
        k,r=int(a[1:a.index('r')]),int(a[a.index('r')+1:])
        if r<6 and not (k==0 and r<=0):
            h=sum(A[i]*float(Zm[i][0]((Bs[i]['P'][IX[a]][2]-Bs[i]['ZE'])/(Bs[i]['ds']/150))) for i in (0,1)); t=TS[k]-({3:2.5,4:4,5:6.5}.get(r,0) if k==0 else {4:1,5:1}.get(r,0) if k==1 else 0); V[N[a]]=side(t,float(zz(h)))
        elif r>=6:      # jaw: on his outline, depth between chin and jaw corner
            x,h=carry(a); y=[]
            for i in (0,1): b=Bs[i]; q=b['P'][IX[a]]; c0=b['P'][IX['s1r10']][1]; c1=b['P'][IX['s1r5']][1]; y.append((q[1]-c0)/(c1-c0))
            V[N[a]]=np.array((x*U,0.,float(zz(h)),A[0]*y[0]+A[1]*y[1]))
c1=float(V[N['s1r5']][1]); c0=float(B(zz(chin+5)))+sum(A[i]*(Bs[i]['P'][IX['s1r10']][1]-np.interp(Bs[i]['P'][IX['yr10']][2]-Bs[i]['ZE'],Bs[i]['zs'],Bs[i]['B']))/(Bs[i]['ds']/150) for i in (0,1))*U
for a in nm:
    if V[N[a]] is not None and len(V[N[a]])==4: q=V[N[a]]; V[N[a]]=np.array((q[0],c0+(c1-c0)*q[3],q[2]))
NBK=7
for r in range(-3,6):
    z=P_(f's6r{r}')[2]
    for i in range(1,NBK+1): N[f'b{i}r{r}']=IX[f'b{i}r{r}']; V[IX[f'b{i}r{r}']]=side(TS[6]+(180-TS[6])*i/NBK,z)
# ---- eye ring from the drawn lid: 16 points, upper lid k15..k6, lower k7..k14
def lidline():
    up=lambda s:(lambda a,b,c:(1-s)**2*np.array(a)+2*s*(1-s)*np.array(b)+s*s*np.array(c))
    def arc(a,p,c,rise):      # from corner over the peak to corner, flat at the peak
        a,p,c=map(np.array,(a,p,c)); k=.62; L=np.linspace(0,1,40)[:,None]; bz_=lambda q0,q1,q2,q3:(1-L)**3*q0+3*(1-L)**2*L*q1+3*(1-L)*L*L*q2+L**3*q3
        s1=bz_(a,a+np.array((.18*(p[0]-a[0]),.72*(p[1]-a[1]))),p-np.array((k*(p[0]-a[0]),0)),p); s2=bz_(p,p+np.array((k*(c[0]-p[0]),0)),c+np.array((-.16*(c[0]-p[0]),.60*(p[1]-c[1]))),c); return np.vstack([s1,s2[1:]])
    a,p,c,l=(xi,zi),(xp,max(zp,zo+.5,zi+1)),(xo,zo),(xl,zl); return arc(a,p,c,1),arc(a,l,c,-1)
up_,lo_=lidline()
def at(L,f): t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; return np.array([np.interp(f*t[-1],t,L[:,j]) for j in (0,1)])
LID=[None]*16; LID[14]=np.array((xi,zi)); LID[6]=np.array((xo,zo))
for k,f in zip((15,0,1,2,3,4,5),(.105,.24,.375,.51,.645,.775,.895)): LID[k]=at(up_,f)
for k,f in zip((13,12,11,10,9,8,7),(.125,.25,.375,.51,.645,.78,.895)): LID[k]=at(lo_,f)
RECT=['c2r0','c3r0','c4r0','c5r0','c6r0','c7r0','s0r1','s0r2','s0r3','u4r3','u3r3','u2r3','u1r3','c2r3','c2r2','c2r1']; EC=np.array(((xi+xo)/2,(zi+zo)/4+(zp+zl)/4))
for k,p in enumerate(LID):
    rr=P_(RECT[k]); rx=np.array((rr[0],rr[2]-ZE))/U; d=rx-p; L=np.linalg.norm(d); a=p+d*min(.34,4.1/L); b=p+d*.64
    for nm_,q,dy in (('e0',p,-.9),('e1',a,-.9),('e2',b,-.2)): x,z=q[0]*U,float(zz(q[1])); V[N[f'{nm_}k{k}']]=np.array((x,surf(x,z)+dy*es*mm,z))
    e=P_(f'e0k{k}'); c_=(p-EC)*U; V[N[f'eik{k}']]=np.array((e[0]+c_[0]*.012,e[1]+2.2*es*mm,e[2]+c_[1]*.012))
# ---- mouth rings
NM=['nb','s1','c2r5','u1r5','u2r5','u3r5','u4r5','yr6','yr7','yr8','yr9','yr10']; mw=float(R_['mw'])*(75 if not new else 75); MX=[a/17.9*mw*.98 for a in (0,3.0,6.6,10.6,14.4,17.0,17.9,16.4,13.0,8.8,4.4,0)]; MH=[.25]*6+[0]+[-.25]*5; mcu=float(R_.get('mc',0)); LP=float(R_.get('lips',1.))
bend=lambda x:mcu*1.75*(abs(x)/mw)**2.0
L1=[(a/19.9*(mw+3.5),b*1.8) for a,b in ((0,2.0),(3.1,2.15),(7,1.9),(11.4,1.45),(15.6,.95),(18.7,.6),(19.9,-.05),(18,-1.3),(14,-2.2),(9.3,-2.7),(4.6,-2.9),(0,-3.0))]
def pf(name,x,h,dy=0): x=x*U; z=float(zz(h)); V[N[name]]=np.array((x,surf(x,z)+dy*es*mm,z))
for i,a_ in enumerate(NM):
    pf(f'm0k{i}',MX[i],mou+MH[i]+bend(MX[i])); pf(f'm1k{i}',L1[i][0],mou+L1[i][1]+bend(min(L1[i][0],mw)),-.5 if i!=6 else 0); b=P_(a_); a=np.array((L1[i][0],mou+L1[i][1]+bend(min(L1[i][0],mw)))); e=np.array((b[0],b[2]-ZE))/U
    for k,t in ((2,.33),(3,.64)): p=a+(e-a)*t; pf(f'm{k}k{i}',p[0],p[1])
    z=P_(f'm0k{i}'); V[N[f'mik{i}']]=np.array((z[0]*.97,z[1]+5*es*mm,z[2]))
# ---- ear: shape of the sheet with ears, scaled to his head; where headgear covers the ear the hole is closed flat
HO=['s2r0','s3r0','s4r0','s4r1','s4r2','s4r3','s4r4','s3r4','s2r4','s2r3','s2r2','s2r1']; mid=np.mean([P_(h) for h in HO],0); he=P_('s2r0')[2]-P_('s2r4')[2]
for nm_ in ('ra','rb','rc','rd'):
    for k in range(12):
        b=Bs[1]; q=b['P'][IX[f'{nm_}{k}']]; hb=b['P'][[IX[h] for h in HO]]; s=he/(hb[0][2]-hb[8][2])*1.0; V[N[f'{nm_}{k}']]=np.array((P_('s3r2')[0]+(q[0]-b['P'][IX['s3r2']][0])*s*float(R_.get('earout',.85)),mid[1]+(q[1]-hb.mean(0)[1])*s,mid[2]+(q[2]-hb.mean(0)[2])*s))
for k in (8,9,10,11): v=V[N[f'rb{k}']]; v[0]=float(W(v[2]))+(.0012 if k==8 else .0004)
NR=sorted(a for a in nm if a.startswith('rd') and '_' in a); EARMAP=(mid[1],mid[2],(lambda b,hb:he/(hb[0][2]-hb[8][2]))(Bs[1],Bs[1]['P'][[IX[h] for h in HO]]),Bs[1]['P'][[IX[h] for h in HO]].mean(0)); from cast_neck_rings import ears
for a in NR: b=Bs[1]; q=b['P'][IX[a]]; hb=b['P'][[IX[h] for h in HO]]; s=he/(hb[0][2]-hb[8][2]); V[N[a]]=np.array((P_('s3r2')[0]+(q[0]-b['P'][IX['s3r2']][0])*s*float(R_.get('earout',.85)),mid[1]+(q[1]-hb.mean(0)[1])*s,mid[2]+(q[2]-hb.mean(0)[2])*s))
if not ears(CH,new):      # headgear over the ear: the same loops lie flat on the side of the head
    from scipy.interpolate import Rbf
    for nm_,s_ in (('ra',.80),('rb',.60),('rc',.42),('rd',.26)):
        for k in range(12): h=P_(HO[k]); V[N[f'{nm_}{k}']]=mid+(h-mid)*s_
    ring=[P_(f'rd{k}') for k in range(12)]
    for a in NR:
        _,i,j=a.split('_'); i,j=int(i),int(j); s_,t_=i/2,j/4; top=ring[0]*(1-s_)+ring[2]*s_; bot=ring[8]*(1-s_)+ring[6]*s_; V[N[a]]=top*(1-t_)+bot*t_
# ---- neck: leaning tube into the collar
nc=R_.get('neck_at') or (None if new else True); HB=[f's2r{r}' for r in range(10,4,-1)]+[f's{k}r5' for k in (3,4,5,6)]+[f'b{i}r5' for i in range(1,8)]; nn=len(HB)
from cast_neck_rings import neck; nx,ny,nr,nz=neck(CH)
zc=float(zz(chin)); yc0=float(YC); rw=float(min(nx*1.0,np.interp(chin+30,hz,own)*U*.80))
for lv,t in enumerate((0.,.30,.65,1.)):
    rx=rw+(nx-rw)*t; ry=rw*1.02+(nr-rw*1.02)*t; cy=(yc0+rw*.10)*(1-t)+ny*t; z0=(zc+.002*es)*(1-t)+nz*t; z1=float(zz(chin+58))*(1-t)+nz*t
    for i in range(nn): a=np.pi*(i/(nn-1)); V[N[f'n{lv}i{i}']]=np.array((rx*np.sin(a),cy-ry*np.cos(a),z0+(z1-z0)*(1-np.cos(a))/2))
for j in range(1,6):      # crown, under the hair
    for i in range(7):
        a=f'k{i}y{j}'
        if a in N: s,t=i/7,j/6; zt=P_('c0r-3')[2]; f0=P_('c0r-3')[1]*(1-t)+P_('b7r-3')[1]*t; w=P_(f's{j}r-3'); e=P_(f'c{i}r-3')*(1-t)+P_(f'b{7-i}r-3')*t; p=((1-s)*np.array((0,f0,zt))+s*w+e)/2; V[N[a]]=p
miss=[a for a in nm if V[N[a]] is None]; assert not miss,miss[:20]; V=np.array(V); HALF=len(V)
for i in range(HALF): 
    if abs(Bs[0]['P'][i,0])<1e-7: V[i,0]=0.
def mirror():
    mid=np.abs(Bs[0]['P'][:,0])<1e-7; tw=np.arange(HALF); k=HALF; ex=[]
    for i in range(HALF):
        if not mid[i]: tw[i]=k; ex.append(V[i]*(-1,1,1)); k+=1
    return np.vstack([V,ex]),[list(f) for f in F]+[[int(tw[i]) for i in f][::-1] for f in F],G+G,tw
if __name__=='__main__':
    import cv2; from view import draw
    P,FF,GG,tw=mirror(); c=(0,YC-.02,ZE-.02); s=3600/(es**.9); n_=np.array([np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]]) for f in FF]); fr=np.array([g in ('green','yellow','lav','cheek','mouth','bridge','socket','eyered','lip') for g in GG]); print(CH,'front faces turned',int(((n_[:,1]>0)&fr).sum()),'Dp %.1f WE %.1f YB %.1f'%(Dp*1e3,WE*U*1e3,YB*1e3),'chin %.0f mouth %.0f nose %.0f'%(chin,mou,nos))
    cv2.imwrite(f'/tmp/cg_{CH}.png',np.hstack([draw(P,FF,GG,a,Z=600,s=s*.667,c=c) for a in (0,32,90)]))
