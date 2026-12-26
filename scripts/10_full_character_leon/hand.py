# polygonal-anime-modeling / scripts/10_full_character_leon/hand.py
# Origin: Leon C-E, 22-23 Dec 2026. Armoured hand of version E: dark inner hand, one plate per finger bone, ball joints, wrapped back plate, knuckle guard. Run by body.py with its own names (exec), so nothing in body.py is overwritten.
# Paths under work/leon are from the build machine: change them.
# ================================================================== hand (his left; the kit mirrors it): dark inner hand, one closed mesh, and hard plates, each riding on one bone
M=new('Hands')
FN=[('index',-.0848,1.4575,.0166,[.8191,.8717,.9138,.9520]),('middle',-.0474,1.4600,.0170,[.8250,.8776,.9255,.9665]),('ring',-.0111,1.4585,.0166,[.8250,.8752,.9197,.9570]),('pinky',.0239,1.4540,.0150,[.8156,.8612,.8998,.9312])]
ZJ={'index':(1.4571,1.4536,1.4512,1.4489),'middle':(1.4571,1.4571,1.4559,1.4547),'ring':(1.4559,1.4547,1.4536,1.4524),'pinky':(1.4559,1.4512,1.4489,1.4465)}
UPF=.0030                                                  # plates sit a little above the bones, as drawn
ys=[f[1] for f in FN];edges=[ys[0]-.0168,(ys[0]+ys[1])/2,(ys[1]+ys[2])/2,(ys[2]+ys[3])/2,ys[3]+.0152]
def palmring(x,t):                                         # t 0 wrist .. 1 knuckles; 20 points: 0-8 top (index to pinky), 9 pinky side, 10-18 bottom, 19 index side
    w0=[-.0750,-.0535,-.0330,-.0125,.0080];E=[w0[i]*(1-t)+edges[i]*t for i in range(5)];zt=1.4430*(1-t)+1.4560*t;up=lerp(.0345,.0150,t**1.3);dn=lerp(.0345,.0170,t**.9)
    top=[];bot=[]
    for i in range(9):
        y=E[i//2] if i%2==0 else (E[i//2]+E[i//2+1])/2;e=1-abs((i-4)/4)**3.0*lerp(.55,.36,t)
        pad=.0045*math.sin(pi*min(1,t*1.1))*(1 if i in(6,7,8) else .4 if i==5 else -.6 if i in(3,4) else 0)      # heel of the hand and hollow palm
        top.append(A(x,y,zt+up*e));bot.append(A(x,y,zt-dn*e-pad))
    return top+[A(x,E[4]+.0035,zt)]+bot[::-1]+[A(x,E[0]-.0040,zt-.002)]
xs=[.656,.676,.698,.722,.746,.768,.790,.808];Rg=[palmring(x,sstep(.67,.812,x)*.999) for x in xs]
def whand(p):
    s='_l' if p[0]>0 else '_r';t=sstep(.655,.70,abs(p[0]));return {k:v for k,v in {'hand'+s:t,'lowerarm'+s:1-t}.items() if v>1e-4}
HV=[];HW=[];HF=[];HM=[];HU=[]
def hv(p,w,uv):HV.append(np.asarray(p,float));HW.append(w);HU.append(uv);return len(HV)-1
hf=lambda f,m:(HF.append(tuple(f)),HM.append(m))
idx=[[hv(p,whand(p),(i*.014,xs[j])) for i,p in enumerate(r)] for j,r in enumerate(Rg)]
for j in range(len(Rg)-1):
    for i in range(20):hf((idx[j+1][i],idx[j+1][(i+1)%20],idx[j][(i+1)%20],idx[j][i]),'dark')
last=idx[-1];mid=[last[19],None,None,None,last[9]]
for k in range(1,4):
    a,b=HV[last[2*k]],HV[last[18-2*k]];mid[k]=hv((a+b)/2-A(.005,0,0),whand(a),(0,0))
def ang(c,u,v,ru,rv,al,pw):
    e=2/pw;ca,sa=math.cos(al),math.sin(al);return c+u*ru*math.copysign(abs(ca)**e,ca)+v*rv*math.copysign(abs(sa)**e,sa)
A8=[3*pi/4,pi/2,pi/4,0,-pi/4,-pi/2,-3*pi/4,pi]
def core(root,name,J,rad,updir):                          # the dark inner finger, bends at the joints
    B=[name+'_0%d_l'%(q+1) for q in range(3)];J=[np.asarray(q,float) for q in J];prev=root;rows=[]
    for s in range(3):
        a,b=J[s],J[s+1];d=nz(b-a);L=np.linalg.norm(b-a)
        for t in ((.10,.22,.55,.86,.94) if s<2 else (.08,.22,.60,.86)):rows.append((a+d*L*t,d,rad*(1-.05*s)*(.62 if (s==2 and t>.8) else 1),s,t))
    for q,(c,d,r,s,t) in enumerate(rows):
        v=nz(np.asarray(updir,float)-d*(np.asarray(updir,float)@d));u=np.cross(v,d)
        if s and t<.2:w={B[s-1]:.42,B[s]:.58}
        elif s and t<.3:w={B[s-1]:.14,B[s]:.86}
        elif s<2 and t>.9:w={B[s]:.72,B[s+1]:.28}
        elif s==0 and t<.2:w={'hand_l':.45,B[0]:.55}
        elif s==0 and t<.3:w={'hand_l':.15,B[0]:.85}
        else:w={B[s]:1.}
        cur=[hv(ang(c,u,v,r,r,al,2.4),w,(k*.01,c[0])) for k,al in enumerate(A8)]
        for k in range(8):hf((cur[k],cur[(k+1)%8],prev[(k+1)%8],prev[k]),'dark')
        prev=cur
    hf((prev[3],prev[2],prev[1],prev[0]),'dark');hf((prev[7],prev[4],prev[3],prev[0]),'dark');hf((prev[7],prev[6],prev[5],prev[4]),'dark')
SH=[]
def shell(bone,a,b,up,rows,ry,rz,pw=2.8,n=14,lift=0.,cut0=0.,cut1=0.,mat='steel',tip=False,ph=0.):
    """hard plate round one bone from a to b. rows: (share of the length, scale, lift in m). cut: how much shorter it is on the palm side at either end"""
    a,b=np.asarray(a,float),np.asarray(b,float);d=nz(b-a);L=np.linalg.norm(b-a);v=nz(np.asarray(up,float)-d*(np.asarray(up,float)@d));u=np.cross(v,d);R=[]
    for t,k,h in rows:
        r=[]
        for i in range(n):
            al=pi/2-2*pi*(i+ph)/n;p=ang(a+d*L*t+v*(lift+h),u,v,ry*k,rz*k,al,pw);low=(1-math.sin(al))/2;r.append(p+d*(cut0*low*(1-min(1,t*2)) - cut1*low*max(0,min(1,t*2-1))))
        R.append(r)
    SH.append((R,bone,mat,tip))
def finish_shells():
    for R,bone,mat,tip in SH:loft(M,R,mat if callable(mat) else (lambda j,i,m=mat:m),W(bone[:-2]),cap0=False,cap1=tip)
ED=[(0,.74,0),(.004,.93,0),(.030,.985,0)]                 # an end that turns in towards the inner finger
def phal(L,g0,g1,k0,k1,l0=0,l1=0):                         # rows of one finger plate: g0,g1 gaps in m at both ends, k0,k1 size there
    e=.0016;q=lambda m:m/L
    return [(q(g0),k0*.76,l0),(q(g0),k0*.955,l0),(q(g0+e),k0,l0),(.5*(q(g0)+1-q(g1)),(k0+k1)/2*1.012,(l0+l1)/2),(1-q(g1+e),k1,l1),(1-q(g1),k1*.955,l1),(1-q(g1),k1*.76,l1)]
for k,(nm,y,z,rad,X) in enumerate(FN):
    root=[last[2*k],last[2*k+1],last[2*k+2],mid[k+1],last[18-2*k-2],last[18-2*k-1],last[18-2*k],mid[k]]
    J=[A(x,y,ZJ[nm][i]) for i,x in enumerate(X)];core(root,nm,[p+A(0,0,UPF*.6) for p in J],rad*.80,(0,0,1))
    P=[p+A(0,0,UPF) for p in J];ln_=[np.linalg.norm(P[i+1]-P[i]) for i in range(3)];g=.0024
    shell(nm+'_01_l',P[0],P[1],(0,0,1),phal(ln_[0],-.0030,g,1.03,1.0,.0004,0),rad*1.03,rad,cut0=.011,cut1=.007)
    shell(nm+'_02_l',P[1],P[2],(0,0,1),phal(ln_[1],g,g,.985,.945,0,0),rad*1.03,rad,cut0=.006,cut1=.006)
    q=ln_[2]                                               # fingertip: flat on top, belly rounded, blunt end
    shell(nm+'_03_l',P[2],P[3],(0,0,1),[(g/q,.71,0),(g/q,.89,0),((g+.0016)/q,.93,0),(.36,.925,0),(.64,.84,.0003),(.85,.68,.0004),(.965,.45,.0002),(1.0,.21,0)],rad*1.03,rad,cut0=.006,tip=True)
    for s in (0,1):                                        # little dark hinge caps on top of the joints
        c=P[s+1];d=nz(P[s+2]-P[s]);b=nm+'_0%d_l'%(s+1);w=rad*.36
        pts=[c+d*sx*.0050+A(0,sy*w,rad*(.985 if s==0 else .94)*.90) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
        pts=[(pts[i]*(1-f)+pts[(i+1)%4]*f) for i in range(4) for f in (.18,.82)];HINGE.append((pts,b))
# ------------------------------------------------------------------ thumb: a big round base on the first bone, then two plates
T=[A(.7314,-.0755,1.4208),A(.7770,-.1141,1.3998),A(.8156,-.1351,1.3846),A(.8500,-.1539,1.3711)];TU=nz(A(-.35,-.55,.75))
def tcore():
    B=['thumb_01_l','thumb_02_l','thumb_03_l'];prev=None
    for s,t,r in ((0,.55,.0165),(0,.93,.0155),(1,.10,.0150),(1,.24,.0150),(1,.60,.0145),(1,.92,.0140),(2,.10,.0138),(2,.30,.0130),(2,.62,.0105)):
        a,b=T[s],T[s+1];d=nz(b-a);c=a+(b-a)*t;v=nz(TU-d*(TU@d));u=np.cross(v,d);w={B[s]:.74,B[s+1]:.26} if t>.9 and s<2 else {B[s-1]:.42,B[s]:.58} if s and t<.2 else {B[s]:1.}
        cur=[hv(ang(c,u,v,r,r,al,2.4),w,(k*.01,c[0])) for k,al in enumerate(A8)]
        if prev is None:q=cur;hf((q[0],q[1],q[2],q[3]),'dark');hf((q[0],q[3],q[4],q[7]),'dark');hf((q[4],q[5],q[6],q[7]),'dark')
        else:
            for k in range(8):hf((cur[k],cur[(k+1)%8],prev[(k+1)%8],prev[k]),'dark')
        prev=cur
    hf((prev[3],prev[2],prev[1],prev[0]),'dark');hf((prev[7],prev[4],prev[3],prev[0]),'dark');hf((prev[7],prev[6],prev[5],prev[4]),'dark')
tcore();L0=np.linalg.norm(T[1]-T[0])
shell('thumb_01_l',T[0],T[1],TU,[(-.62,.30,0),(-.52,.62,0),(-.32,.88,0),(-.05,1.0,0),(.25,1.0,0),(.52,.93,0),(.78,.825,0),(.915,.775,0),(.94,.735,0),(.94,.56,0)],.0300,.0315,pw=2.1,n=16)
l1=np.linalg.norm(T[2]-T[1]);shell('thumb_02_l',T[1],T[2],TU,phal(l1,.0016,.0024,1.0,.90),.0208,.0212,pw=2.5,cut0=.004,cut1=.004)
l2=np.linalg.norm(T[3]-T[2]);shell('thumb_03_l',T[2],T[3],TU,[(.0024/l2,.68,0),(.0024/l2,.85,0),(.0040/l2,.885,0),(.40,.89,0),(.70,.80,0),(.88,.63,0),(.975,.41,0),(1.0,.20,0)],.0208,.0212,pw=2.4,cut0=.004,tip=True)
# ------------------------------------------------------------------ hand over to the mesh
M.v=HV;M.f=[tuple(f) for f in HF];M.m=HM;M.w=HW;M.tag=[None]*len(HV);M.uv=[[(HU[i][0],HU[i][1],0) for i in f] for f in M.f];M.isl=1
finish_shells()
def ball(c,d,r,b,n=12):                                    # dark ball in every joint: it fills the open ends of the plates when the finger bends
    d=nz(d);u=nz(np.cross(d,A(.1,.3,1.)));v=np.cross(d,u);R=[[c+d*r*math.cos(t)+(u*math.cos(2*pi*i/n)+v*math.sin(2*pi*i/n))*r*math.sin(t) for i in range(n)] for t in np.radians([22,50,76,104,130,158])]
    loft(M,R,'dark',W(b),cap0=True,cap1=True,out=lambda q:q-c)
for nm,y,z,rad,X in FN:
    J=[A(x,y,ZJ[nm][i]+UPF) for i,x in enumerate(X)]
    for s_,k_ in ((0,.95),(1,.945),(2,.900)):ball(J[s_],J[s_+1]-J[s_],rad*k_,nm+'_0%d'%(s_+1))
ball(T[1],T[2]-T[1],.0186,'thumb_02');ball(T[2],T[3]-T[2],.0178,'thumb_03')
for pts,b in HINGE:slab(M,pts,.0026,'suit',W(b[:-2]),n=(0,0,1),bev=.0012,base=.004,rows=1)
s_=nz(T[2]-T[1]);v_=nz(TU-s_*(TU@s_));u_=np.cross(v_,s_);c_=T[2]
pts=[c_+s_*sx*.0060+v_*sy*.0062-u_*.0168 for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))];pts=[(pts[i]*(1-f)+pts[(i+1)%4]*f) for i in range(4) for f in (.18,.82)];slab(M,pts,.0026,'suit',W('thumb_02'),n=-u_,bev=.0012,base=.004,rows=1)
# ------------------------------------------------------------------ back plate: over the back and down both sides; knuckle guard in front of it
def back(s,x,o=0.):                                        # s -1 index side edge .. +1 little finger side edge, x along the hand
    t=sstep(.67,.812,x);yc=lerp(-.0335,-.0305,t);w=lerp(.0445,.0730,t);zt=lerp(1.4430,1.4560,t);h=lerp(.0385,.0205+.004,t);al=pi/2-s*lerp(1.36,1.30,t)
    e=2/3.0;ca,sa=math.cos(al),math.sin(al);return A(x,yc-(w+o)*math.copysign(abs(ca)**e,ca),zt+(h+o)*math.copysign(abs(sa)**e,sa))
def skin(M,f,ns,nr,h,mat,w,inn=.0060,bev=.0016):
    """closed plate from a map f(a,b,offset): a across -1..1, b along 0..1"""
    aa=np.linspace(-1,1,ns+1);bb=np.linspace(0,1,nr+1);ab=lambda q,m:np.r_[q[0],q[0]+m*(q[1]-q[0]),q[1:-1],q[-1]-m*(q[-1]-q[-2]),q[-1]]
    aa=ab(aa,.16);bb=ab(bb,.16);na,nb=len(aa),len(bb);rim=lambda i,j:i in(0,na-1) or j in(0,nb-1)
    V=[f(a,b,h-(bev if rim(i,j) else 0)) for j,b in enumerate(bb) for i,a in enumerate(aa)];F=[(j*na+i,j*na+i+1,(j+1)*na+i+1,(j+1)*na+i) for j in range(nb-1) for i in range(na-1)]
    ed=[(0,i) for i in range(na)]+[(j,na-1) for j in range(1,nb)]+[(nb-1,i) for i in range(na-2,-1,-1)]+[(j,0) for j in range(nb-2,0,-1)];o=len(V);V+=[f(aa[i],bb[j],-inn) for j,i in ed];m=len(ed)
    for q in range(m):(j,i),(j2,i2)=ed[q],ed[(q+1)%m];F.append((j*na+i,o+q,o+(q+1)%m,j2*na+i2))
    UV=[(a*.05,b*.1) for b in bb for a in aa]+[(aa[i]*.055,bb[j]*.11) for j,i in ed]
    c0=f(0,.5,-.05);q=F[(nb//2)*(na-1)+na//2];p=[V[z] for z in q]
    if np.dot(np.cross(p[2]-p[0],p[3]-p[1]),p[0]-c0)<0:F=[g[::-1] for g in F]
    M.add(V,F,mat,w,UV)
front=lambda a:.7860+.0125*np.interp(abs(a),[0,.55,.80,1],[0,.12,1,.05])       # the point at the side of the drawn plate
skin(M,lambda a,b,o:back(a,.672+(front(a)-.672)*b,o),12,5,.0022,'steel2',W('hand_l' if 0 else 'hand'))
def guard(a,b,o):                                          # over the four knuckles, sloping down to the fingers
    y=lerp(-.1005,.0385,(a+1)/2);x=lerp(.7895,.8330-.0050*abs(a)**2-.004*max(0,a),b);k=np.interp(y,[-.10,-.0474,.04],[0,.0022,-.0040])
    e=1-abs(a)**4.0*.42;z=1.4560+(.0245+k)*e-(.0065*max(0,(b-.55)/.45)**1.4);return A(x,y*(1+0*o)+o*a*.5,z+o)
skin(M,guard,12,3,.0030,'steel',W('hand'),inn=.0095)
