# polygonal-anime-modeling / scripts/05_head_handbuilt/single_cage.py
# Origin: Mike/Leon 17 Dec (original file lk/cage.py).
# What: Hand-built Silhouette-type head cage, 913 points, 872 quads, colour bands; tables for one character.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P single_cage.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Mike's face built vertex by vertex in the edge flow of the chart (anime heads 3 and 4). Half head, mirrored. x from the middle of his face, metres, facing -y.
Loops: green = brow band + side of the face down to the chin; red = ring round the eye, next loop outside; yellow = side of the nose, curling under the tip, and outer eye -> chin; lavender = nose bridge -> cheek"""
import numpy as np
from scipy.interpolate import PchipInterpolator as I
mm=1e-3; ZE=1.664; Q=1.026; ZM=ZE-73.7*Q*mm      # Q: the tables below were read off the sheet at .622 mm per pixel, his real size is .638
zz=lambda h:ZE+np.asarray(h,float)*Q*mm; yy=lambda y:(-169.9+(np.asarray(y,float)+169.9)*Q)*mm
# ---- measured on Leon's bald-head turnaround (the sheet with ears): half width, front without the nose, back, by height above the eye line
_t=lambda T:(zz([a for a,_ in T]),np.array([b for _,b in T],float))
_w=_t([(-123,5),(-118,9),(-115,12.5),(-110.8,19.5),(-100.7,31.7),(-90.5,42.5),(-81,52.6),(-71,60.4),(-61,65.5),(-50.8,69),(-41.5,71.8),(-31.4,74.7),(-21,77.5),(-11,80),(0,82.3),(8.5,84.7),(18.6,87),(28.8,88.8),(39,89.8),(48,90.4),(68.5,89.4),(80,87),(92,82.5),(105,74),(112,67)])
W=I(_w[0],_w[1]*Q*mm)
_b=_t([(-123,-109),(-118,-121),(-114,-129),(-109,-133.5),(-104,-135),(-96,-136.8),(-88,-139.5),(-82,-144),(-78,-145.6),(-74,-145.6),(-70.5,-149.5),(-66,-151.6),(-55,-151),(-40,-149.5),(-20,-148.7),(0,-149.5),(8,-153),(18,-156),(36,-155),(56.7,-153),(76,-149),(86,-145.5),(96.5,-140.7),(106.6,-134),(112,-129)])
B=I(_b[0],yy(_b[1]))
PE=I(zz([-123,-90,-60,-35,0,35,112]),np.array([1.9,2.0,2.15,2.2,2.15,2.3,2.4])); YC=-.045; DB=I(zz([-125,-60,-30,0,35,70,112]),np.array([62,70,82,94,102,102,92])*Q*mm)
ga=lambda x,z,cx,cz,sx,sz:np.exp(-((x-cx)/sx)**2-((z-cz)/sz)**2)
def sculpt(x,z):      # sockets, cheek, brow, lips on top of the plain section (+ = back)
    g=lambda cx,h,sx,sz:ga(x,z,cx*Q*mm,zz(h),sx*Q*mm,sz*Q*mm)
    return (8.0*g(25.5,-3,11.5,11)+7.0*g(44,-1,17,11)+5.0*g(62,1,13,13)-1.8*g(41,-30,17,11)-1.0*g(42,26,24,7)-.7*g(0,-69,13,3.6)-.8*g(0,-80,11,3.6))*mm
def surf(x,z):
    w,b,p=W(z),B(z),PE(z); u=np.clip(np.abs(x)/w,0,.9995); return YC-(YC-b)*np.sqrt(1-u**p)+sculpt(np.abs(x),z)
def side(t,z):        # t: 0 front, 90 side, 180 back
    a=np.radians(t); w,b,p=W(z),B(z),PE(z); s,c=np.sin(a),np.cos(a); x=w*s**(2/p); y=YC-(YC-b)*c if c>=0 else YC+DB(z)*(-c)**.85; return np.array((x,y+(sculpt(x,z) if c>0 else 0),z))
V=[];N={};F=[];G=[]
def v(name,p): N[name]=len(V); V.append(np.array(p,float)); return N[name]
def vf(name,x,h,dy=0): x=x*Q*mm; z=float(zz(h)); return v(name,(x,surf(x,z)+dy*mm,z))      # x and height in sheet mm
def vp(name,x,y,h): return v(name,(x*Q*mm,float(yy(y)),float(zz(h))))
def q(a,b,c,d,g): F.append([N[k] if isinstance(k,str) else k for k in (a,b,c,d)]); G.append(g)
def row(g,A,B_):      # strip between two lines of names, A above B
    for i in range(len(A)-1): q(B_[i],B_[i+1],A[i+1],A[i],g if isinstance(g,str) else g[i])
# ---- forehead and brow band: columns c0 (middle) .. c7
X={-3:([0,10,20.5,31,42,52,61,68.5],[105]*8),-2:([0,10.5,22,34.5,47.5,60,71.5,80],[62]*8),-1:([0,8,19.5,32.5,46,59,71,79.5],[27.5,27.5,29,32,34.5,35.5,35,33]),0:([0,6.3,15.8,28.5,42.5,57,69.5,78.5],[7.5,7.5,8.3,13.5,17.2,18.6,18.4,16.5])}
for r,(xs,zs) in X.items():
    for i,(x,z) in enumerate(zip(xs,zs)): vf(f'c{i}r{r}',x,z)
C=lambda r,a=0,b=7:[f'c{i}r{r}' for i in range(a,b+1)]
row('skull',C(-3),C(-2)); row('skull',C(-2),C(-1)); row('green',C(-1),C(0))
# ---- nose bridge: ridge column and the yellow column beside it, rows 1..3, then the lavender row
NB={1:[(0,1.5,-150.6),(5.2,1.5,-148.2),(15.2,1.3,None)],2:[(0,-9.5,-152),(4.8,-9.5,-148.8),(14.8,-10,None)],3:[(0,-22,-157.3),(4.5,-22,-153.4),(15.6,-23.5,None)],4:[(0,-32,-163.5),(4.2,-32.3,-159.3),(11,-34,-150)],5:[(0,-39.5,-168.8),(3.6,-40,-165.4),(9.2,-46,-151.8)]}
for r,P in NB.items():
    for i,(x,z,y) in enumerate(P): (vf(f'c{i}r{r}',x,z) if y is None else vp(f'c{i}r{r}',x,y,z))
for r in range(5): row(['bridge','yellow'] if r<4 else ['lav','lav'],C(r,0,2),C(r+1,0,2))
vp('tip',0,-170.6,-43.5); vp('t1',3.1,-167.2,-45.5); vp('nb',0,-152.6,-57); vp('s1',6.4,-151.8,-54)
q('tip','t1','c1r5','c0r5','bridge'); q('t1','s1','c2r5','c1r5','yellow'); q('nb','s1','t1','tip','yellow')
# ---- under the eye: U (edge of the eye block), U' and U'' = lavender, ending on the second yellow loop
for r,T in {3:[(26.5,-20.5),(38.5,-22.5),(50.5,-22.5),(62,-20.5)],4:[(23.5,-36),(35,-41),(46.5,-44),(56.5,-44.5)],5:[(19.8,-51.5),(30,-58.5),(39.5,-63.5),(47.5,-66)]}.items():
    for i,(x,z) in enumerate(T,1): vf(f'u{i}r{r}',x,z)
for r in (3,4,5): N[f'u0r{r}']=N[f'c2r{r}']
# ---- side of the head: s0 = inner edge of green (= c7), s1 green/red, s2 outer edge of red ... s6 behind the ear
ZF={-3:105,-2:62,-1:33,0:16.5,1:7.5,2:-1.5,3:-16,4:-41,5:-64}; ZR={-3:105,-2:62,-1:30,0:10,1:0,2:-12,3:-25,4:-40,5:-64}      # height at the front edge, height from the ear on
AN={1:[70,80],2:[70,80],3:[67.5,79],4:[66,79.5],5:[66,82]}; TS=[70,80,89,95,101,116,133]; ZS={r:float(zz(h)) for r,h in ZR.items()}
for r in ZF:
    for k,t in enumerate(TS):
        if k==0 and r<=0: N[f's0r{r}']=N[f'c7r{r}']; continue
        f=min(1,k/2); v(f's{k}r{r}',side(AN.get(r,TS)[k] if k<2 else t,float(zz(ZF[r]*(1-f)+ZR[r]*f))))
SC=lambda r,a=0,b=6:[f's{k}r{r}' for k in range(a,b+1)]; COL=['green','red','side','side','side','side']
for r in (-3,-2,-1): row('skull' if r<-1 else ['green','red','skull','skull','skull','skull'],SC(r),SC(r+1))
for r in (0,1,2,3,4):
    for k in range(6):
        if 2<=k<=3 and r<=3: continue        # the hole the ear grows out of
        q(f's{k}r{r+1}',f's{k+1}r{r+1}',f's{k+1}r{r}',f's{k}r{r}',COL[k])
# ---- eye: ring of 16, from the brow corner over the outer corner, under the eye and back up beside the nose
RECT=['c2r0','c3r0','c4r0','c5r0','c6r0','c7r0','s0r1','s0r2','s0r3','u4r3','u3r3','u2r3','u1r3','c2r3','c2r2','c2r1']
px=lambda a,b:((a-279.5)*.622,(369-b)*.622)      # pixel of the sheet (2000 wide) -> sheet mm from the middle and above the eye line
LID=[px(*p) for p in ((331,362),(339,359.2),(349,357.6),(359,357.1),(368,357.5),(376,358.6),(381.8,360.3),(378.6,368),(373.2,375.8),(365.2,381.4),(355,383.8),(343,383.8),(332,382.2),(324.2,378.6),(319.3,372.4),(324,367))]; EC=np.array(px(350,370.5))*Q
for k,(x,z) in enumerate(LID):
    rr=V[N[RECT[k]]]; p=np.array((x,z)); rx=np.array((rr[0]/mm,(rr[2]-ZE)/mm))/Q; d=rx-p; L=np.linalg.norm(d); a=p+d*min(.32,2.3/L); b=p+d*.62
    vf(f'e0k{k}',x,z,-.9); vf(f'e1k{k}',a[0],a[1],-.9); vf(f'e2k{k}',b[0],b[1],-.2)
    e=V[N[f'e0k{k}']]; c_=(p*Q-EC); v(f'eik{k}',(e[0]+c_[0]*.012*mm,e[1]+2.2*mm,e[2]+c_[1]*.012*mm))
for k in range(16):
    j=(k+1)%16
    for a,b,g in ((RECT,'e2','socket'),('e2','e1','socket'),('e1','e0','eyered'),('e0','ei','lid')):
        A=lambda n:(a[n] if isinstance(a,list) else f'{a}k{n}'); q(A(k),f'{b}k{k}',f'{b}k{j}',A(j),g)
# ---- cheek rows: grey row under the eye block, lavender, with the yellow loop as last column
for r,g in ((3,'cheek'),(4,'lav')):
    for i in range(4): q(f'u{i}r{r+1}',f'u{i+1}r{r+1}',f'u{i+1}r{r}',f'u{i}r{r}',g)
    q(f'u4r{r+1}',f's0r{r+1}',f's0r{r}',f'u4r{r}','yellow')
# ---- jaw: yellow, green and red run on to the chin together
JY=[(43.5,None,-78),(32.5,None,-88.5),(20.5,None,-99.5),(9.3,None,-106.8),(0,None,-108.8)]; JG=[(49.8,-84,-80.5),(36.6,-101,-92.6),(23,-116.5,-104.8),(10,-128,-112.8),(0,-131,-114.6)]; JR=[(51.6,-63,-83.6),(37.8,-82,-96),(23.8,-101.5,-107.9),(10.4,-117,-115.3),(0,-121.5,-117)]; JB=[(48,-47,-82),(35.5,-67,-93.5),(22.2,-85,-104),(10.4,-98,-110),(0,-102,-112)]
for i,(a,b,c,d) in enumerate(zip(JY,JG,JR,JB),6):
    vf(f'yr{i}',a[0],a[2]); [vp(f's{k}r{i}',*p) for k,p in enumerate((b,c,d))]
N['yr5']=N['u4r5']
for r in range(5,10): q(f'yr{r+1}',f's0r{r+1}',f's0r{r}',f'yr{r}','yellow'); q(f's0r{r+1}',f's1r{r+1}',f's1r{r}',f's0r{r}','green'); q(f's1r{r+1}',f's2r{r+1}',f's2r{r}',f's1r{r}','red')
# ---- mouth: rings opening from the lips to the nose base, the lavender band and the yellow loop
NM=['nb','s1','c2r5','u1r5','u2r5','u3r5','u4r5','yr6','yr7','yr8','yr9','yr10']; MX=[a*1.26 for a in (0,3.0,6.6,10.6,14.4,17.0,17.9,16.4,13.0,8.8,4.4,0)]; HM=-73.7; MH=[.15]*6+[0]+[-.15]*5
L1=[(a*1.25,b*1.1) for a,b in ((0,2.0),(3.1,2.15),(7,1.9),(11.4,1.45),(15.6,.95),(18.7,.6),(19.9,-.05),(18,-1.3),(14,-2.2),(9.3,-2.7),(4.6,-2.9),(0,-3.0))]
for i,n in enumerate(NM):
    vf(f'm0k{i}',MX[i],HM+MH[i]); vf(f'm1k{i}',L1[i][0],HM+L1[i][1],-.5 if i!=6 else 0); b=V[N[n]]; a=np.array((L1[i][0],HM+L1[i][1])); e=np.array((b[0]/mm,(b[2]-ZE)/mm))/Q
    for k,t in ((2,.33),(3,.64)): p=a+(e-a)*t; vf(f'm{k}k{i}',p[0],p[1])
    z=V[N[f'm0k{i}']]; v(f'mik{i}',(z[0]*.97,z[1]+5*mm,z[2]))
for i in range(11):
    for a,b,g in ((None,3,'mouth'),(3,2,'mouth'),(2,1,'mouth'),(1,0,'lip'),(0,'i','inner')):
        A=lambda n:NM[n] if a is None else f'm{a}k{n}'; q(f'm{b}k{i}',f'm{b}k{i+1}',A(i+1),A(i),g)
# ---- back of the head and the crown
NBK=7
for r in ZS:
    N[f'b0r{r}']=N[f's6r{r}']
    for i in range(1,NBK+1): v(f'b{i}r{r}',side(133+47*i/NBK,ZS[r])); 
for r in range(-3,5): row('back',[f'b{i}r{r}' for i in range(NBK+1)],[f'b{i}r{r+1}' for i in range(NBK+1)])
for i in range(8): N[f'k{i}y0']=N[f'c{i}r-3']; N[f'k{i}y6']=N[f'b{7-i}r-3']
for j in range(7): N[f'k7y{j}']=N[f's{j}r-3']
for j in range(1,6):
    for i in range(7):
        s,t=i/7,j/6; P=lambda n:V[N[n]]; c=(1-s)*(1-t)*P('k0y0')+s*(1-t)*P('k7y0')+(1-s)*t*P('k0y6')+s*t*P('k7y6'); e=(1-t)*P(f'k{i}y0')+t*P(f'k{i}y6'); w=P(f'k7y{j}'); zt=float(zz(105)); mid=np.array((0,P('k0y0')[1]*(1-t)+P('k0y6')[1]*t,zt)); p=((1-s)*mid+s*w+e)/2
        p[2]=zt+.043*np.clip(1-((p[0]/.073)**2+((p[1]+.043)/.094)**2),0,1)**.62; v(f'k{i}y{j}',p)
for j in range(6):
    for i in range(7): q(f'k{i}y{j}',f'k{i+1}y{j}',f'k{i+1}y{j+1}',f'k{i}y{j+1}','skull')
# ---- ear: grown out of the hole, outline, rolled rim, bowl
HO=['s2r0','s3r0','s4r0','s4r1','s4r2','s4r3','s4r4','s3r4','s2r4','s2r3','s2r2','s2r1']; EP=[(779,349,86),(795,336.5,90),(812,341.5,95),(821.5,357,100),(826.5,379,102.5),(820.5,401,99.5),(806.5,421,91.5),(791,437,81.5),(775,440,75),(772.5,418,77.5),(775,393,81.5),(775.5,369,84.5)]      # rim: pixel of the side view, sideways distance from the front view (mm)
def ep(a,b,x): return np.array((x*Q*mm,float(yy(-169.9+(a-567)*.622)),float(zz((369-b-6)*.622))))
R_=np.array([ep(*p) for p in EP]); 
for k in (8,9,10,11): R_[k,0]=W(R_[k,2])+(.0012 if k==8 else .0004)
oc=ep(794,386,84); INNER=[(781,361,83),(793,350,86.5),(806,349.5,90),(813,359,93.5),(816,377,95.5),(812,393,93),(801,405,86.5),(787,415,79),(774.5,420,74.5),(777,406,75.5),(780,395,79),(778.5,379,81.5)]      # the groove inside the rim
for k in range(12):
    r=R_[k]; fr=k in (8,9,10,11); i_=ep(*INNER[k])+np.array((0 if fr else 2.0*mm,0,0)); v(f'ra{k}',oc+(r-oc)*np.array((1,.93,.94))+np.array((-(8.0 if not fr else .6)*mm,0,0))); v(f'rb{k}',r); v(f'rc{k}',r*.45+i_*.55+np.array((.9*mm if not fr else .2*mm,0,0))); v(f'rd{k}',i_+np.array((-2.6*mm if not fr else -2.0*mm,0,0)))
def gridfill(ring,a,b,g,lift=None,flip=False):      # ring of 2(a+b) names closed by an a x b grid of quads
    top=ring[:a+1]; right=ring[a:a+b+1]; bot=ring[a+b:2*a+b+1][::-1]; left=[ring[0]]+ring[2*a+b:][::-1]; P=lambda n:V[N[n]]; gr={}
    for i in range(a+1):
        for j in range(b+1):
            if j==0: gr[i,j]=top[i]
            elif j==b: gr[i,j]=bot[i]
            elif i==0: gr[i,j]=left[j]
            elif i==a: gr[i,j]=right[j]
            else: s,t=i/a,j/b; p=(1-t)*P(top[i])+t*P(bot[i])+(1-s)*P(left[j])+s*P(right[j])-((1-s)*(1-t)*P(top[0])+s*(1-t)*P(top[a])+(1-s)*t*P(bot[0])+s*t*P(bot[a])); p=p+(lift if lift is not None else 0); nm_=f'{ring[0]}_{i}_{j}'; v(nm_,p); gr[i,j]=nm_
    for i in range(a):
        for j in range(b): f=(gr[i,j+1],gr[i+1,j+1],gr[i+1,j],gr[i,j]); q(*(f[::-1] if flip else f),g)
for k in range(12):
    j=(k+1)%12
    for a,b in ((None,'ra'),('ra','rb'),('rb','rc'),('rc','rd')): A=lambda n:HO[n] if a is None else f'{a}{n}'; q(A(j),A(k),f'{b}{k}',f'{b}{j}','ear')
gridfill([f'rd{k}' for k in range(12)],2,4,'ear',np.array((-.8*mm,0,0)))
# ---- under the jaw and neck
HB=[f's2r{r}' for r in range(10,4,-1)]+[f's{k}r5' for k in (3,4,5,6)]+[f'b{i}r5' for i in range(1,8)]; n=len(HB); NR=[]
for lv,(z0,z1,cy,rx,ry) in enumerate(((ZE-.1165,ZE-.080,-.0270,.0530,.0540),(ZE-.1270,ZE-.099,-.0225,.0565,.0575),(ZE-.1420,ZE-.125,-.0180,.0620,.0620),(1.494,1.494,-.0140,.0665,.0640))):
    for i in range(n): a=np.pi*(i/(n-1)); v(f'n{lv}i{i}',(rx*np.sin(a),cy-ry*np.cos(a),z0+(z1-z0)*(1-np.cos(a))/2))
    top=HB if lv==0 else [f'n{lv-1}i{i}' for i in range(n)]; row('under' if lv==0 else 'neck',top,[f'n{lv}i{i}' for i in range(n)])
V=np.array(V); HALF=len(V)
def mirror():
    """whole head: vertex list, faces, groups, and for each half vertex its twin"""
    mid=np.abs(V[:,0])<1e-7; tw=np.arange(HALF); k=HALF; ex=[]
    for i in range(HALF):
        if not mid[i]: tw[i]=k; ex.append(V[i]*(-1,1,1)); k+=1
    return np.vstack([V,ex]),[list(f) for f in F]+[[int(tw[i]) for i in f][::-1] for f in F],G+G,tw
if __name__=='__main__':
    import collections
    P,FF,GG,tw=mirror(); ec=collections.Counter(frozenset(e) for f in FF for e in zip(f,f[1:]+f[:1])); di=collections.Counter(e for f in FF for e in zip(f,f[1:]+f[:1])); used={i for f in FF for i in f}
    print('vertices',len(used),'quads',len(FF),'triangles',2*len(FF),'open edges',sum(c==1 for c in ec.values()),'edges with 3+',sum(c>2 for c in ec.values()),'turned faces',sum(c>1 for c in di.values()),'degenerate',sum(len(set(f))<4 for f in FF),'unused',len(P)-len(used))
    val=collections.Counter(i for e in ec for i in e); inv={i:n for n,i in N.items()}; print('poles',collections.Counter(val[i] for i in used if i<HALF),[ (inv[i],val[i]) for i in range(HALF) if i in used and val[i]>=5])
    n_=np.array([np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]]) for f in FF]); print('faces turned inward by group',collections.Counter(g for g,f,a in zip(GG,FF,n_) if a@(P[f].mean(0)-np.array((0,.02,max(1.50,min(1.60,P[f].mean(0)[2])))))<0))
