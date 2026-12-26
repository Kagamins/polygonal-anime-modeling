# polygonal-anime-modeling / scripts/03_cage_transfer/bcage.py
# Origin: Solia/Silver/Cyber Agent (original file ca/bcage.py).
# What: The cage builder used by scage.py (copy of the Frame cage with hooks for tables).
# Local imports: smeasure (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P bcage.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""body cage, neck to wrist and ankle, placed on the surface measured off the sheet. Every point has a name: T(row,col), L(row,i), A(row,i)"""
import numpy as np,math
from smeasure import width,side,M,runs,K,XC,Y0,CRZ,ZINV
I=np.interp; D=math.radians
Z=np.arange(.10,1.43,.01); tab={k:[] for k in('xi','xo','yf','yb')}
for z in Z:
    w=width(z); a=[]
    for v in w:
        r=[q for q in v if abs(q[0]+q[1])/2<.30]; R=[q for q in r if q[1]>.03 and q[0]>-.02]; Lf=[(-q[1],-q[0]) for q in r if q[0]<-.03 and q[1]<.02]
        if z>CRZ and r: t=max(r,key=lambda q:q[1]-q[0]); a.append((0,(t[1]-t[0])/2))
        elif R and Lf: a.append(((R[-1][0]+Lf[0][0])/2,(R[-1][1]+Lf[0][1])/2))
    if not a: a=[(np.nan,np.nan)]
    s=side(z); tab['xi'].append(np.mean([q[0] for q in a])); tab['xo'].append(np.mean([q[1] for q in a])); tab['yf'].append((s[0][0]+s[1][0])/2); tab['yb'].append((s[0][1]+s[1][1])/2)
for k in tab: v=np.array(tab[k],float); ok=np.isfinite(v); tab[k]=np.interp(Z,Z[ok],v[ok])
G=np.exp(-.5*(np.arange(-3,4)/1.2)**2); G/=G.sum(); tab={k:np.convolve(np.pad(v,3,mode='edge'),G,'valid') for k,v in tab.items()}
for k,v in(('yf',-.004),('yb',.104)): tab[k][Z<.215]=I(Z[Z<.215],[.10,.215],[v+(.006 if k=='yf' else .004),I(.22,Z,tab[k])])      # the foot starts here: hold the shin's line
YBASE=True
tor=lambda k,z:I(z,[.85,.87,.90,.93,.96,.99,1.02,1.05,1.08,1.11,1.14,1.17,1.20,1.23,1.26,1.29,1.32,1.35,1.38,1.405,1.425,1.45,1.475,1.50],k)
TZ0=(.85,.87,.90,.93,.96,.99,1.02,1.05,1.08,1.11,1.14,1.17,1.20,1.23,1.26,1.29,1.32,1.35,1.38,1.405,1.425,1.45,1.475,1.50)
HW=[I(z,Z,tab['xo']) for z in (.85,.87,.90,.93,.96,.99,1.02,1.05,1.08,1.11,1.14,1.17,1.20,1.23)]+[.137,.138,.137,.135,.131,.122,.078,.0505,.0485,.048]
YF=[I(z,Z,tab['yf']) for z in (.85,.87,.90,.93,.96,.99,1.02,1.05,1.08,1.11,1.14,1.17,1.20,1.23,1.26)]+[-.100,-.072,-.044,-.022,-.004,.002,.000,-.006,-.012]
for i,z in enumerate((1.20,1.23,1.26,1.29,1.32)): YF[12+i]=(-.079,-.080,-.079,-.072,-.060)[i]
YB=[I(z,Z,tab['yb']) for z in (.85,.87,.90,.93,.96,.99,1.02,1.05,1.08,1.11,1.14,1.17,1.20,1.23,1.26)]+[.130,.134,.131,.126,.118,.106,.096,.090,.084]
for i,z in enumerate(TZ0): YB[i]-=.020*math.exp(-.5*((z-.905)/.055)**2)
tab['yb']-=.020*np.exp(-.5*((Z-.905)/.055)**2)
sp=lambda v,e:math.copysign(abs(v)**e,v)
def sect(a,hw,yf,yb,n=2.35,ym=None):      # a: 0 front, 90 outside, 180 back
    ym=(yf+yb)/2 if ym is None else ym; c,s=math.cos(a),math.sin(a); return hw*sp(s,2/n),(ym+(yf-ym)*sp(c,2/n)) if c>0 else (ym+(yb-ym)*sp(-c,2/n))
g=lambda x,m,s:math.exp(-.5*((x-m)/s)**2)
BUST=[.066,1.243,.040,.037,.034]; SEAT=[.076,.900,.030,.046,.052]      # x, z, height, half widths: two round forms on a plain rib cage and pelvis
dome=lambda x,z,d:d[2]*math.exp(-.5*(((x-d[0])/d[3])**2+((z-d[1])/(d[4]*(1.25 if z>d[1] else .8)))**2)**1.15)
def Pt(z,c):      # torso
    zf=ZINV(z)
    sw=I(c,range(11),(0,0,0,0,0,0,-2,-6,-13,-12,0))*g(zf,1.35,.075)+I(c,range(11),(0,0,0,0,0,0,0,2,5,5,0))*g(zf,1.12,.06)      # the columns beside the spine swing out to the shoulder blade and back in at the waist
    sw+=I(c,range(11),(0,-4,-9,-12,-11,-3,0,0,0,0,0))*g(zf,1.245,.05)+I(c,range(11),(0,0,0,0,0,2,6,9,9,5,0))*g(zf,.90,.06)      # columns gather round the breast and the seat
    a=D(c*18+sw); hw,yf,yb=tor(HW,z),tor(YF,z),tor(YB,z); x,y=sect(a,hw,yf,yb,2.3 if zf<1.42 else 2.05)
    fr=max(0,math.cos(a)); bk=max(0,-math.cos(a)); y+=.006*g(zf,1.12,.07)*g(c,0,.7)-dome(x,z,BUST)*fr**.5+dome(x,z,SEAT)*bk**.5      # belly line, breasts, seat
    y-=.010*g(zf,1.2,.12)*g(c,10,.9)           # cleft, spine furrow
    return np.array((x,y,z))
def Pl(z,i,wide=0):      # leg; i 0..15, outer side i=5, front i=1
    a=D(90+(i-5)*22.5+I(i%16,(4,5,6,7,8,9,10,11,12),(0,2,6,9,10,9,6,3,0))*(1-min(1,max(0,(CRZ-z)/.12)))); xi,xo,yf,yb=[I(z,Z,tab[k]) for k in('xi','xo','yf','yb')]; xi=max(xi,.006) if z>CRZ-.06 else xi
    if z>CRZ: xi=.004
    x,y=sect(a,(xo-xi)/2+wide,yf-wide,yb+wide,2.15); x+=(xi+xo)/2; y+=dome(x,z,SEAT)*max(0,-math.cos(a))**.5; return np.array((x,y,z))
top=lambda x:I(x,[.12,.14,.18,.22,.26,.30,.34,.38,.42,.46,.50,.54,.58,.62],[1.412,1.41,1.404,1.386,1.379,1.377,1.378,1.380,1.383,1.378,1.370,1.365,1.360,1.358])
bot=lambda x:I(x,[.12,.14,.18,.22,.26,.30,.34,.38,.42,.46,.50,.54,.58,.62],[1.290,1.292,1.297,1.297,1.295,1.295,1.289,1.288,1.284,1.291,1.298,1.301,1.304,1.302])
ym_=lambda x:I(x,[.12,.18,.30,.46,.62],[.066,.068,.061,.055,.044]); dep=lambda x:I(x,[.12,.18,.22,.30,.42,.50,.58,.62],[.058,.052,.046,.041,.041,.038,.034,.033])      # the sheet has no view along the arm's depth: near round
def Pa(x,j):      # arm; j 0..11, 0 top, 3 back, 6 under, 9 front
    a=D(j*30); zc,h=(top(x)+bot(x))/2,(top(x)-bot(x))/2; return np.array((x,ym_(x)+dep(x)*sp(math.sin(a),.92),zc+h*sp(math.cos(a),.92)))
# rows: height per column (fan: rows spread where the skin stretches, close up where it folds)
def R(*v): return lambda c:I(c,range(0,11,2) if len(v)==6 else (0,5,10),v)
TR=[R(.862,.895,.955,.968,.905,.862),R(.893,.926,.982,1.0,.950,.905),R(.930,.958,1.004,1.024,.995,.962),R(.975,.990,1.026,1.044,1.030,1.012),R(1.030,1.065,1.058),R(1.080,1.105,1.102),R(1.132,1.146,1.146),R(1.182,1.188,1.19),R(1.226,1.229,1.234),R(1.268,1.270,1.276),R(1.308,1.298,1.318),R(1.350,1.350,1.360),R(1.392,1.402,1.398),R(1.414,1.424,1.418),R(1.436,1.448,1.444),R(1.462,1.470,1.474),R(1.486,1.492,1.502)]
RA=10; NT=len(TR)      # the arm hole: columns 3..7, rows RA..RA+2
def lr(f,o,b,n):      # leg row heights: front i=1, outer 5, back 9, inner 13
    return lambda i:I(i%16,[1,5,9,13,17],[f,o,b,n,f]) if i%16>=1 else I(16,[1,5,9,13,17],[f,o,b,n,f])
KN=.556; LR=[lr(.822,.905,.812,.812),lr(.785,.840,.765,.775),lr(.735,.755,.725,.732),lr(.680,.688,.678,.680),lr(.634,.634,.622,.630),
 lr(KN+.056,KN+.040,KN+.024,KN+.040),lr(KN+.034,KN+.021,KN+.010,KN+.021),lr(KN,KN,KN,KN),lr(KN-.034,KN-.021,KN-.010,KN-.021),lr(KN-.056,KN-.040,KN-.024,KN-.040),
 lr(.462,.468,.480,.468)]+[lr(z,z,z,z) for z in (.405,.345,.285,.225,.175,.138)]
KL=5
def ar(t,b,u,f): return lambda j:I(j%12,[0,3,6,9,12],[t,b,u,f,t])
import os as _os
EB=[float(v) for v in _os.environ.get('ELB','.034,.019,.018,.007,.027,.014').split(',')]      # elbow rows: how far the two rows each side sit from the joint over the point of the elbow, in the fold, and on top and underneath
EX=.366; AR=[ar(.158,.163,.158,.160),ar(.186,.186,.170,.180),ar(.216,.212,.190,.205),ar(.255,.255,.245,.250),ar(.298,.296,.298,.302),
 ar(EX-EB[4],EX-EB[0],EX-EB[4],EX-EB[2]),ar(EX-EB[5],EX-EB[1],EX-EB[5],EX-EB[3]),ar(EX,EX,EX,EX),ar(EX+EB[5],EX+EB[1],EX+EB[5],EX+EB[3]),ar(EX+EB[4],EX+EB[0],EX+EB[4],EX+EB[2])]+[ar(x,x,x,x) for x in (.440,.490,.540,.580,.612)]
KA=5
from scipy.interpolate import RectBivariateSpline
import os
ON=os.environ.get('RINGS','bust,seat').split(',')
GR=dict(bust=[[('T',r,c) for c in range(1,5)] for r in range(7,11)],seat=[[('T',r,c) for c in range(6,10)] for r in (4,3,2,1,0)]+[[('L',r,c) for c in range(6,10)] for r in (0,1)])
KEEP=dict(bust=(.80,.54),seat=(.82,.56))      # two rings round each form, then the grid in the middle
def skipq(q):      # a quad of the plain grid that a ring patch replaces
    for k in ON:
        if k in GR:
            S_={n for l in GR[k] for n in l}
            if all(n in S_ for n in q): return True
    return False
def patch(V,N,F,nm):
    A=GR[nm]; m,n=len(A)-1,len(A[0])-1; P=np.array([[V[N[q]] for q in l] for l in A]); sp_=[RectBivariateSpline(range(m+1),range(n+1),P[...,i],kx=min(3,m),ky=min(3,n)) for i in range(3)]; ks=KEEP[nm] if isinstance(KEEP[nm],(tuple,list)) else (KEEP[nm],); tags=[('P','Q','U')[i]+nm[0] for i in range(len(ks))]
    for tag,k in zip(tags,ks):
        for r in range(m+1):
            for c in range(n+1):
                u,v=(r/m*2-1),(c/n*2-1); d=max(abs(u),abs(v))+1e-9; q=math.hypot(u,v)+1e-9; f=1+(d/q-1)*.7; rr,cc=m/2*(1+u*f*k),n/2*(1+v*f*k); N[tag,r,c]=len(V); V.append(np.array([float(x(rr,cc)[0,0]) for x in sp_]))
    B=[(0,c) for c in range(n+1)]+[(r,n) for r in range(1,m+1)]+[(m,c) for c in range(n-1,-1,-1)]+[(r,0) for r in range(m-1,0,-1)]; s=1 if nm=='bust' else -1; nm_=lambda t,a:A[a[0]][a[1]] if t is None else (t,)+a
    for t0,t1 in zip([None]+tags[:-1],tags):
        for i in range(len(B)): a,b=B[i],B[(i+1)%len(B)]; F.append([nm_(t0,a),nm_(t0,b),nm_(t1,b),nm_(t1,a)][::s])
    t=tags[-1]
    for r in range(m):
        for c in range(n): F.append([(t,r,c),(t,r,c+1),(t,r+1,c+1),(t,r+1,c)][::s])
def build():
    V=[];N={};F=[]
    def add(n,p): N[n]=len(V); V.append(np.array(p,float))
    for r in range(NT):
        for c in range(11):
            if r==RA+1 and 3<c<7: continue
            p=Pt(TR[r](c),c); p[0]=0 if c in (0,10) else p[0]; add(('T',r,c),p)
    for r in range(NT-1):
        for c in range(10):
            if RA<=r<RA+2 and 3<=c<7: continue
            F.append([('T',r,c),('T',r,c+1),('T',r+1,c+1),('T',r+1,c)])
    # crotch: five points on the middle plane close the leg ring
    y0,y1=V[N['T',0,10]][1],V[N['T',0,0]][1]
    for k in range(5): t=(k+1)/6; add(('K',k),(0,y0+(y1-y0)*t,CRZ-.022*math.sin(math.pi*t)))
    ring=[('T',0,c) for c in range(11)]+[('K',k) for k in range(5)]; prev=ring
    for r,f in enumerate(LR):
        cur=[]
        for i in range(16): n=('L',r,i); add(n,Pl(f(i),i)); cur.append(n)
        capr=r in (KL+2,KL+3)
        for i in range(16):
            if capr and (i in range(0,4) or i in (14,15)): continue
            F.append([cur[i],cur[(i+1)%16],prev[(i+1)%16],prev[i]])
        prev=cur
    cap(V,N,F,'L',KL+1,[14,15,0,1,2,3,4],lambda n:Pl,'leg')
    hole=[('T',RA+2,5),('T',RA+2,6),('T',RA+2,7),('T',RA+1,7),('T',RA,7),('T',RA,6),('T',RA,5),('T',RA,4),('T',RA,3),('T',RA+1,3),('T',RA+2,3),('T',RA+2,4)]; prev=hole
    for r,f in enumerate(AR):
        cur=[]
        for j in range(12): n=('A',r,j); add(n,Pa(f(j),j)); cur.append(n)
        capr=r in (KA+2,KA+3)
        for j in range(12):
            if capr and j in (1,2,3,4): continue
            F.append([cur[j],cur[(j+1)%12],prev[(j+1)%12],prev[j]])
        prev=cur
    cap(V,N,F,'A',KA+1,[1,2,3,4,5],None,'arm')
    F=[f for f in F if not skipq(f)]
    for k in ON:
        if k in GR: patch(V,N,F,k)
    F=[[N[k] for k in f] for f in F]; u=sorted({i for f in F for i in f}); m={a:b for b,a in enumerate(u)}; return np.array(V)[u],{k:m[v] for k,v in N.items() if v in m},[[m[i] for i in f] for f in F]
def cap(V,N,F,k,r0,cols,_,kind):      # knee / elbow cap: a ring of quads round an island, over two strips
    m=len(cols); P=np.array([[V[N[k,r0+r,c]] for c in cols] for r in range(3)]); ctr=P[1].mean(0)
    for r in range(3):
        for c in range(m):
            q=P[1][m//2]+(P[r][c]-P[1][m//2])*.62
            if kind=='leg': z=q[2]; i=cols[m//2]+(c-m//2)*.62; q=Pl(z,i); q[1]-=.004
            else: j=cols[m//2]+(c-m//2)*.62; q=Pa(q[0],j); q[1]+=.004
            N['C'+k,r,c]=len(V); V.append(q)
    B=[(0,c) for c in range(m)]+[(1,m-1),(2,m-1)]+[(2,c) for c in range(m-2,-1,-1)]+[(1,0)]; o=lambda a:(k,r0+a[0],cols[a[1]]); s=1
    for i in range(len(B)): a,b=B[i],B[(i+1)%len(B)]; F.append([o(a),('C'+k,)+a,('C'+k,)+b,o(b)][::s])
    for r in range(2):
        for c in range(m-1): F.append([('C'+k,r,c),('C'+k,r+1,c),('C'+k,r+1,c+1),('C'+k,r,c+1)][::s])
def mirror(V,F):
    n=len(V); mp={}; W=list(V)
    for i,p in enumerate(V):
        if abs(p[0])<1e-6: mp[i]=i
        else: mp[i]=len(W); W.append(p*(-1,1,1))
    return np.array(W),F+[[mp[i] for i in f][::-1] for f in F],mp
def catmull(n,F):      # one Catmull-Clark step as a matrix, open borders kept
    import collections; E={}; 
    for fi,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]): E.setdefault((min(a,b),max(a,b)),[]).append(fi)
    el=list(E); ei={e:i for i,e in enumerate(el)}; N_=n+len(el)+len(F); M_=np.zeros((N_,n)); fp=np.zeros((len(F),n))
    for i,f in enumerate(F): fp[i,f]=1/len(f)
    M_[n+len(el):]=fp; vf=collections.defaultdict(list); ve=collections.defaultdict(list)
    for i,f in enumerate(F): [vf[v].append(i) for v in f]
    for e in el: ve[e[0]].append(e); ve[e[1]].append(e)
    for i,e in enumerate(el):
        r=M_[n+i]
        if len(E[e])==2: r[list(e)]+=.25; r+=.25*(fp[E[e][0]]+fp[E[e][1]])
        else: r[list(e)]+=.5
    for v in range(n):
        be=[e for e in ve[v] if len(E[e])==1]; r=M_[v]
        if be:
            r[v]+=.75
            for e in be: r[e[0] if e[1]==v else e[1]]+=.125
            continue
        k=len(vf[v]); r+=fp[vf[v]].sum(0)/k/k
        for e in ve[v]: r[list(e)]+=.5*2/k/k
        r[v]+=(k-3)/k
    G_=[]
    for i,f in enumerate(F):
        for a,b,c in zip(f,f[1:]+f[:1],f[-1:]+f[:-1]): G_.append([a,n+ei[min(a,b),max(a,b)],n+len(el)+i,n+ei[min(a,c),max(a,c)]])
    return M_,G_
TZ=[.85,.87,.90,.93,.96,.99,1.02,1.05,1.08,1.11,1.14,1.17,1.20,1.23,1.26,1.29,1.32,1.35,1.38,1.405,1.425,1.45,1.475,1.50]
def relax(W,F,N,mp,it=6):      # the joins (hip, arm hole) settle between their neighbours; everything else only a little
    n=len(W); nb=[set() for _ in range(n)]; cnt={}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]): nb[a].add(b); nb[b].add(a); e=(min(a,b),max(a,b)); cnt[e]=cnt.get(e,0)+1
    s=np.full(n,.12); bd={i for e,c in cnt.items() if c==1 for i in e}
    for k,i in N.items():
        t=k[0]; v=None
        if t=='T': v={0:.6,1:.6,2:.5,3:.35}.get(k[1]) or (.5 if RA-1<=k[1]<=RA+3 and 2<=k[2]<=8 else None)
        if t=='L': v={0:.7,1:.6,2:.4,3:.2}.get(k[1])
        if t=='A': v={0:.6,1:.45,2:.25}.get(k[1])
        if t=='K': v=.5
        if t in('Ps','Pb','Qs','Qb'): v=.5 if t in('Ps','Qs') else .3
        if v: s[i]=s[mp[i]]=v
    s[list(bd)]=0; W=W.copy()
    for _ in range(it): A=np.array([W[list(q)].mean(0) if q else W[i] for i,q in enumerate(nb)]); W=W+(A-W)*s[:,None]*.6
    return W
def fitted(steps=4,inner=3,log=True):
    """cage whose smooth surface goes through the named points, and whose outlines are bent back onto the sheet"""
    if steps: import look
    for st in range(steps+1):
        V,N,F=build(); W,G_,mp=mirror(V,F); W=relax(W,G_,N,mp); X,H=catmull(len(W),G_); n=len(W); B=W.copy(); bd={i for i in range(n) if W[i][2]>1.48 or W[i][2]<.145 or abs(W[i][0])>.605}
        for _ in range(inner): d=W-(X@B)[:n]; d[np.linalg.norm(d,axis=1)>.02]*=.5; B=B+.6*d
        S=X@B
        if log: print(st,{k:'%.1f / %.1f mm'%v for k,v in look.err(S,H).items()})
        if st==steps: return B,S,G_,H,X,N,mp
        im={v:(look.shade(S,H,v)!=255).any(2) for v in('front','left')}
        def ext(v,z,leg): y=int(round(Y0-z/K)); a=[q for q in runs(im[v][y]) if q[1]-q[0]>3]; b=[q for q in runs(M[v][y]) if q[1]-q[0]>3]; return a,b
        for zs,which in((Z,'leg'),(TZ,'tor')):
            for i,z in enumerate(zs):
                if z<.19 or z>1.275 or (which=='leg' and z>.95) : continue
                a,b=ext('left',z,0); a0,a1,b0,b1=min(q[0] for q in a),max(q[1] for q in a),(min(q[0] for q in b)),max(q[1] for q in b)
                sr=side(z); t0,t1=(sr[0][0]+sr[1][0])/2,(sr[0][1]+sr[1][1])/2; df,db=np.clip(t0-(a0-497)*K,-.015,.015),np.clip(t1-(a1-497)*K,-.015,.015)
                df=0 if 1.16<z<1.33 else df; db=0 if .83<z<.99 else db
                (tab['yf'] if which=='leg' else YF)[i]+=.8*df; (tab['yb'] if which=='leg' else YB)[i]+=.8*db
                a,b=ext('front',z,0); dw=np.clip(((b[-1][1]-b[0][0])-(a[-1][1]-a[0][0]))/2*K,-.012,.012); (tab['xo'] if which=='leg' else HW)[i]+=.8*dw
                if which=='leg' and len(a)==2 and len(b)==2: tab['xi'][i]+=.8*np.clip(((b[1][0]-b[0][1])-(a[1][0]-a[0][1]))/2*K,-.01,.01)
        if st<steps:
            for d_,v_,col_,z_,zs_ in((BUST,'left',0,1.24,(1.22,1.24,1.26)),(SEAT,'left',1,.90,(.88,.90,.92))):      # what is missing there belongs to the round form, not to the base
                e=[]
                for z in zs_:
                    a,b=ext('left',z,0); sr=side(z); t=(sr[0][0]+sr[1][0])/2 if col_==0 else (sr[0][1]+sr[1][1])/2; q_=(min(q[0] for q in a) if col_==0 else max(q[1] for q in a)); e.append((q_-497)*K-t if col_==0 else t-(q_-497)*K)
                d_[2]=float(np.clip(d_[2]+.7*np.mean(e),.012,.060))
        for k in tab: tab[k][:]=np.convolve(np.pad(tab[k],3,mode='edge'),G,'valid')
if __name__=='__main__':
    V,N,F=build(); W,G2,mp=mirror(V,F); import collections
    E=collections.Counter(tuple(sorted((a,b))) for f in G2 for a,b in zip(f,f[1:]+f[:1])); d=collections.Counter((a,b) for f in G2 for a,b in zip(f,f[1:]+f[:1])); print('cage',len(W),'points',len(G2),'quads','open edges',sum(v==1 for v in E.values()),'over 2',sum(v>2 for v in E.values()),'turned',sum(v>1 for v in d.values()))
    val=collections.Counter(i for e,v in E.items() for i in e); b={i for e,v in E.items() if v==1 for i in e}; print('valence',collections.Counter(val[i] for i in range(len(W)) if i not in b))
    vol=sum(np.dot(W[f[0]],np.cross(W[f[i]],W[f[i+1]])) for f in G2 for i in (1,2))/6; print('volume sign',vol)
