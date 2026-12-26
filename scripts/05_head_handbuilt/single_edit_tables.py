# polygonal-anime-modeling / scripts/05_head_handbuilt/single_edit_tables.py
# Origin: Leon (original file lk/edit1.py).
# What: Measured tables from a bald-head turnaround (with ears).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P single_edit_tables.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

s=open('cage.py').read()
a=s.index('mm=1e-3; ZE='); b=s.index('ga=lambda x,z')
new='''mm=1e-3; ZE=1.664; Q=1.026; ZM=ZE-73.7*Q*mm      # Q: the tables below were read off the sheet at .622 mm per pixel, his real size is .638
zz=lambda h:ZE+np.asarray(h,float)*Q*mm; yy=lambda y:(-169.9+(np.asarray(y,float)+169.9)*Q)*mm
# ---- measured on Leon's bald-head turnaround (the sheet with ears): half width, front without the nose, back, by height above the eye line
_t=lambda T:(zz([a for a,_ in T]),np.array([b for _,b in T],float))
_w=_t([(-123,5),(-118,9),(-115,12.5),(-110.8,19.5),(-100.7,31.7),(-90.5,42.5),(-81,52.6),(-71,60.4),(-61,65.5),(-50.8,69),(-41.5,71.8),(-31.4,74.7),(-21,77.5),(-11,80),(0,82.3),(8.5,84.7),(18.6,87),(28.8,88.8),(39,89.8),(48,90.4),(68.5,89.4),(80,87),(92,82.5),(105,74),(112,67)])
W=I(_w[0],_w[1]*Q*mm)
_b=_t([(-123,-109),(-118,-121),(-114,-129),(-109,-133.5),(-104,-135),(-96,-136.8),(-88,-139.5),(-82,-144),(-78,-145.6),(-74,-145.6),(-70.5,-149.5),(-66,-151.6),(-55,-151),(-40,-149.5),(-20,-148.7),(0,-149.5),(8,-153),(18,-156),(36,-155),(56.7,-153),(76,-149),(86,-145.5),(96.5,-140.7),(106.6,-134),(112,-129)])
B=I(_b[0],yy(_b[1]))
PE=I(zz([-123,-90,-60,-35,0,35,112]),np.array([1.9,2.0,2.2,2.4,2.5,2.6,2.4])); YC=-.045; DB=I(zz([-125,-60,-30,0,35,70,112]),np.array([62,70,82,94,102,102,92])*Q*mm)
'''
s=s[:a]+new+s[b:]
a=s.index('def sculpt(x,z):'); b=s.index('def surf(x,z):')
s=s[:a]+'''def sculpt(x,z):      # sockets, cheek, brow, lips on top of the plain section (+ = back)
    g=lambda cx,h,sx,sz:ga(x,z,cx*Q*mm,zz(h),sx*Q*mm,sz*Q*mm)
    return (8.0*g(25.5,-3,11.5,11)+5.5*g(44,-1,17,10)+2.2*g(62,0,12,11)-1.8*g(41,-30,17,11)-1.0*g(42,26,24,7)-.7*g(0,-69,13,3.6)-.8*g(0,-80,11,3.6))*mm
'''+s[b:]
s=s.replace("def vf(name,x,z,dy=0): return v(name,(x*mm,surf(x*mm,z)+dy*mm,z))","def vf(name,x,h,dy=0): x=x*Q*mm; z=float(zz(h)); return v(name,(x,surf(x,z)+dy*mm,z))      # x and height in sheet mm\ndef vp(name,x,y,h): return v(name,(x*Q*mm,float(yy(y)),float(zz(h))))")
a=s.index('X={-3:'); b=s.index("C=lambda r,a=0,b=7")
s=s[:a]+'''X={-3:([0,10,20.5,31,42,52,61,68.5],[105]*8),-2:([0,10.5,22,34.5,47.5,60,71.5,80],[62]*8),-1:([0,8,19.5,32.5,46,59,71,79.5],[27.5,27.5,29,32,34.5,35.5,35,33]),0:([0,6.3,15.8,28.5,42.5,57,69.5,78.5],[7.5,7.5,8.3,13.5,17.2,18.6,18.4,16.5])}
for r,(xs,zs) in X.items():
    for i,(x,z) in enumerate(zip(xs,zs)): vf(f'c{i}r{r}',x,z)
'''+s[b:]
a=s.index('NB={1:'); b=s.index("q('tip','t1'")
s=s[:a]+'''NB={1:[(0,1.5,-150.6),(5.2,1.5,-148.2),(15.2,1.3,None)],2:[(0,-9.5,-152),(4.8,-9.5,-148.8),(14.8,-10,None)],3:[(0,-22,-157.3),(4.5,-22,-153.4),(15.6,-23.5,None)],4:[(0,-32,-163.5),(4.2,-32.3,-159.3),(11,-34,-150)],5:[(0,-39.5,-168.8),(3.6,-40,-165.4),(9.2,-46,-151.8)]}
for r,P in NB.items():
    for i,(x,z,y) in enumerate(P): (vf(f'c{i}r{r}',x,z) if y is None else vp(f'c{i}r{r}',x,y,z))
for r in range(5): row(['bridge','yellow'] if r<4 else ['lav','lav'],C(r,0,2),C(r+1,0,2))
vp('tip',0,-170.6,-43.5); vp('t1',3.1,-167.2,-45.5); vp('nb',0,-152.6,-57); vp('s1',6.4,-151.8,-54)
'''+s[b:]
a=s.index("for i,(x,z) in enumerate([(28,1.5432)"); b=s.index("for r in (3,4,5): N[f'u0r{r}']")
s=s[:a]+'''for r,T in {3:[(26.5,-20.5),(38.5,-22.5),(50.5,-22.5),(62,-20.5)],4:[(23.5,-36),(35,-41),(46.5,-44),(56.5,-44.5)],5:[(19.8,-51.5),(30,-58.5),(39.5,-63.5),(47.5,-66)]}.items():
    for i,(x,z) in enumerate(T,1): vf(f'u{i}r{r}',x,z)
'''+s[b:]
a=s.index("ZS={-3:1.655"); b=s.index("SC=lambda r,a=0,b=6")
s=s[:a]+'''ZF={-3:105,-2:62,-1:33,0:16.5,1:7.5,2:-1.5,3:-16,4:-41,5:-64}; ZR={-3:105,-2:62,-1:30,0:10,1:0,2:-12,3:-25,4:-40,5:-64}      # height at the front edge, height from the ear on
AN={1:[70,80],2:[70,80],3:[67.5,79],4:[66,79.5],5:[66,82]}; TS=[70,80,89,95,101,116,133]; ZS={r:float(zz(h)) for r,h in ZR.items()}
for r in ZF:
    for k,t in enumerate(TS):
        if k==0 and r<=0: N[f's0r{r}']=N[f'c7r{r}']; continue
        f=min(1,k/2); v(f's{k}r{r}',side(AN.get(r,TS)[k] if k<2 else t,float(zz(ZF[r]*(1-f)+ZR[r]*f))))
'''+s[b:]
a=s.index("LID=[("); b=s.index("for k in range(16):\n    j=(k+1)%16")
s=s[:a]+'''px=lambda a,b:((a-279.5)*.622,(369-b)*.622)      # pixel of the sheet (2000 wide) -> sheet mm from the middle and above the eye line
LID=[px(*p) for p in ((331,362),(339,359.2),(349,357.6),(359,357.1),(368,357.5),(376,358.6),(381.8,360.3),(378.6,368),(373.2,375.8),(365.2,381.4),(355,383.8),(343,383.8),(332,382.2),(324.2,378.6),(319.3,372.4),(324,367))]; EC=np.array(px(350,370.5))*Q
for k,(x,z) in enumerate(LID):
    rr=V[N[RECT[k]]]; p=np.array((x,z)); rx=np.array((rr[0]/mm,(rr[2]-ZE)/mm))/Q; d=rx-p; L=np.linalg.norm(d); a=p+d*min(.32,2.3/L); b=p+d*.62
    vf(f'e0k{k}',x,z,-.9); vf(f'e1k{k}',a[0],a[1],-.9); vf(f'e2k{k}',b[0],b[1],-.2)
    e=V[N[f'e0k{k}']]; c_=(p*Q-EC); v(f'eik{k}',(e[0]+c_[0]*.012*mm,e[1]+2.2*mm,e[2]+c_[1]*.012*mm))
'''+s[b:]
a=s.index("JY=[(38.5"); b=s.index("N['yr5']=N['u4r5']")
s=s[:a]+'''JY=[(43.5,None,-78),(32.5,None,-88.5),(20.5,None,-99.5),(9.3,None,-106.8),(0,None,-108.8)]; JG=[(49.8,-84,-80.5),(36.6,-101,-92.6),(23,-116.5,-104.8),(10,-128,-112.8),(0,-131,-114.6)]; JR=[(51.6,-63,-83.6),(37.8,-82,-96),(23.8,-101.5,-107.9),(10.4,-117,-115.3),(0,-121.5,-117)]; JB=[(48,-47,-82),(35.5,-67,-93.5),(22.2,-85,-104),(10.4,-98,-110),(0,-102,-112)]
for i,(a,b,c,d) in enumerate(zip(JY,JG,JR,JB),6):
    vf(f'yr{i}',a[0],a[2]); [vp(f's{k}r{i}',*p) for k,p in enumerate((b,c,d))]
'''+s[b:]
s=s.replace("MX=[0,3.0,6.6,10.6,14.4,17.0,17.9,16.4,13.0,8.8,4.4,0]","MX=[a*1.26 for a in (0,3.0,6.6,10.6,14.4,17.0,17.9,16.4,13.0,8.8,4.4,0)]; HM=-73.7")
s=s.replace("L1=[(0,2.0),(3.1,2.15),(7,1.9),(11.4,1.45),(15.6,.95),(18.7,.6),(19.9,-.05),(18,-1.3),(14,-2.2),(9.3,-2.7),(4.6,-2.9),(0,-3.0)]","L1=[(a*1.25,b*1.1) for a,b in ((0,2.0),(3.1,2.15),(7,1.9),(11.4,1.45),(15.6,.95),(18.7,.6),(19.9,-.05),(18,-1.3),(14,-2.2),(9.3,-2.7),(4.6,-2.9),(0,-3.0))]")
s=s.replace("vf(f'm0k{i}',MX[i],ZM+MH[i]*mm); vf(f'm1k{i}',L1[i][0],ZM+L1[i][1]*mm,-.5 if i!=6 else 0); b=V[N[n]]; a=np.array((L1[i][0]*mm,ZM+L1[i][1]*mm)); e=np.array((b[0],b[2]))","vf(f'm0k{i}',MX[i],HM+MH[i]); vf(f'm1k{i}',L1[i][0],HM+L1[i][1],-.5 if i!=6 else 0); b=V[N[n]]; a=np.array((L1[i][0],HM+L1[i][1])); e=np.array((b[0]/mm,(b[2]-ZE)/mm))/Q")
s=s.replace("vf(f'm{k}k{i}',p[0]/mm,p[1])","vf(f'm{k}k{i}',p[0],p[1])")
s=s.replace("side(149+31*i/NBK,ZS[r])","side(133+47*i/NBK,ZS[r])")
a=s.index("mid=np.array((0,P('k0y0')[1]"); b=s.index("for j in range(6):\n    for i in range(7): q(f'k{i}y{j}'")
s=s[:a]+'''zt=float(zz(105)); mid=np.array((0,P('k0y0')[1]*(1-t)+P('k0y6')[1]*t,zt)); p=((1-s)*mid+s*w+e)/2
        p[2]=zt+.043*np.clip(1-((p[0]/.073)**2+((p[1]+.043)/.094)**2),0,1)**.62; v(f'k{i}y{j}',p)
'''+s[b:]
a=s.index("OUT=[(14,37)"); b=s.index("def gridfill(")
s=s[:a]+'''EP=[(779,349,86),(795,336.5,90),(812,341.5,95),(821.5,357,100),(826.5,379,102.5),(820.5,401,99.5),(806.5,421,91.5),(791,437,81.5),(775,440,75),(772.5,418,77.5),(775,393,81.5),(775.5,369,84.5)]      # rim: pixel of the side view, sideways distance from the front view (mm)
def ep(a,b,x): return np.array((x*Q*mm,float(yy(-169.9+(a-567)*.622)),float(zz((369-b-6)*.622))))
R_=np.array([ep(*p) for p in EP]); oc=ep(794,386,84); INNER=[(781,361,83),(793,350,86.5),(806,349.5,90),(813,359,93.5),(816,377,95.5),(812,393,93),(801,405,86.5),(787,415,79),(774.5,420,74.5),(777,406,75.5),(780,395,79),(778.5,379,81.5)]      # the groove inside the rim
for k in range(12):
    r=R_[k]; i_=ep(*INNER[k]); fr=k in (8,9,10,11); v(f'ra{k}',oc+(r-oc)*np.array((1,.93,.94))+np.array((-(4.5 if not fr else 1.2)*mm,0,0))); v(f'rb{k}',r); v(f'rc{k}',r*.45+i_*.55+np.array((.9*mm if not fr else .2*mm,0,0))); v(f'rd{k}',i_+np.array((-3.4*mm if not fr else -1.6*mm,0,0)))
'''+s[b:]
s=s.replace("gridfill([f'rd{k}' for k in range(12)],2,4,'ear',np.array((-2.5*mm,0,0)))","gridfill([f'rd{k}' for k in range(12)],2,4,'ear',np.array((-1.5*mm,0,0)))")
a=s.index("for lv,(z0,z1,cy,rx,ry)"); b=s.index("    for i in range(n): a=np.pi*(i/(n-1)); v(f'n{lv}i{i}'")
s=s[:a]+'''for lv,(z0,z1,cy,rx,ry) in enumerate(((ZE-.1165,ZE-.078,-.0185,.0535,.0610),(ZE-.1270,ZE-.098,-.0170,.0570,.0625),(ZE-.1420,ZE-.125,-.0150,.0620,.0640),(1.494,1.494,-.0140,.0665,.0640))):
'''+s[b:]
open('cage.py','w').write(s)
v_=open('view.py').read().replace("c=(0,-.01,1.553)","c=(0,-.055,1.664-.02)").replace("s=4300","s=3600"); open('view.py','w').write(v_)
