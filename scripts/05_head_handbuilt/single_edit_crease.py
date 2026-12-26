# polygonal-anime-modeling / scripts/05_head_handbuilt/single_edit_crease.py
# Origin: Leon (original file lk/edit2.py).
# What: Eyelid crease strip that rides half way with the lid.
# Paths to set (relative to the folder you run from): work/cast/tripo_leon.blend, work/lk/, work/lk/leon_body.blend, work/mk2/
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P single_edit_crease.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

s=open('cage.py').read()
s=s.replace("(ZE-.1165,ZE-.078,-.0185,.0535,.0610),(ZE-.1270,ZE-.098,-.0170,.0570,.0625),(ZE-.1420,ZE-.125,-.0150,.0620,.0640)","(ZE-.1165,ZE-.080,-.0270,.0530,.0540),(ZE-.1270,ZE-.099,-.0225,.0565,.0575),(ZE-.1420,ZE-.125,-.0180,.0620,.0620)")
open('cage.py','w').write(s)
s=open('shapes.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b)
r("ec=np.array((.0485,ZE+.001))","ec=np.array((EC[0]*mm,ZE+EC[1]*mm))"); r("/.024)**2","/.0215)**2"); r("/.018)**2; return bas","/.0100)**2; return bas"); r("+.0004-.0022*np.clip","+.0004-.0014*np.clip")
r("bow=-.0118+arch","bow=-.0078+arch"); r("-(inner*(1-s[k])**1.3+outer*s[k]**1.3)*mm","-(inner*(1-s[k])**1.3+outer*s[k]**1.3)*.58*mm"); r("+wide*mm*4","+wide*.7*mm*4"); r("(1-close)*low*mm","(1-close)*low*.6*mm"); r("/.006); q[1]","/.004); q[1]")
r("u=abs(p[0])/(.0179)","u=abs(p[0])/(MX[6]*Q*mm)"); r("JOY=dict(close=1.,arch=.0165)","JOY=dict(close=1.,arch=.0125)")
r("P0[f][:,2].min()>1.60)","P0[f][:,2].min()>ZE+.040)"); r("P0[f][:,2].min()>1.630)","P0[f][:,2].min()>ZE+.1050)")
open('shapes.py','w').write(s); print([l for l in s.split('\n') if l.startswith('low=')])
import re
s=open('build.py').read()
s=s.replace('tripo_protag','tripo_leon').replace("work/mk2/","work/lk/").replace('mike_poly','leon_poly').replace('work/cast/tripo_leon.blend','work/lk/leon_body.blend')
r("from cage import surf,ZE,ZM","from cage import surf,side,ZE,ZM,YC,px,zz,Q,MX")
r("/.024)**2","/.0215)**2"); r("/.018)**2; return bas","/.0100)**2; return bas"); r("+.0004-.0022*np.clip","+.0004-.0014*np.clip")
r("c0=np.array((.0487,ZE+.0012)); IC=np.array((.0459,ZE+.0004)); IRX,IRZ=.0126,.0158","PX=lambda a,b:(px(a,b)[0]*Q*mm,ZE+px(a,b)[1]*Q*mm); c0=np.array(PX(350,370.8)); IC=np.array(PX(347.8,366.8)); IRX,IRZ=.0103,.0108")
r("(q[0]-.020)*9000","(q[0]-.016)*9000"); r("(p[0]-.020)*9000","(p[0]-.016)*9000")
r("u_=np.abs(mr[0][:,0])/.0175","u_=np.abs(mr[0][:,0])/(MX[6]*Q*mm*.985)"); r("np.linspace(-.0135,.0135,9)","np.linspace(-.0170,.0170,9)"); r("s_*.0085*","s_*.0105*")
r("np.array([.6,2.2,3.6,4.1,4.2,3.5])","np.array([1.2,2.9,3.7,4.0,3.9,3.6])"); r("ext=[(.0032,.0023,-.0001),(.0062,.0007,0.)]","ext=[(.0036,.0022,-.0006),(.0072,.0005,.0001)]"); r("(NC-1,NC-6,.0021,.0001,6)","(NC-1,NC-7,.0056,.0002,6)"); r("(NC-5,3,.00045,.0002,9)","(NC-7,4,.00075,.0003,9)")
# eyelid crease: thin strip over the lid, rides half way with it
r("    LK.append(P)\n","""    for s,u in ((1,Z['up0']),(-1,Z['up1'])):
        c=crv(K[k][u],NC)-crv(K[0][u],NC); sx0=K[0][u][:,0]*s
        for a in (1,0):
            for (x,z),w_ in zip(CR,CW): j=np.interp(x,crv(K[0][u],NC)[:,0]*s,np.arange(NC)); d=np.array([np.interp(j,np.arange(NC),c[:,q_]) for q_ in (0,2)])*.5; X_,Z_=s*x+d[0],z+d[1]+a*w_; y=front(k,X_,Z_); P.append((X_,y-.0005,Z_))
    LK.append(P)
""")
r("LK=[];LF=[];LM=[]; NC=18","LK=[];LF=[];LM=[]; NC=18; NR=10; _c=np.array([PX(*p) for p in ((313,361.5),(319,355.5),(327,351.5),(338,349),(350,347.6),(361,346.6))]); _t=np.linspace(0,1,6); CR=np.stack([I(_t,_c[:,i])(np.linspace(0,1,NR)) for i in (0,1)],1); CW=np.sin(np.linspace(.25,pi-.1,NR))*.0010")
r("def outward(P,F_)","""for s in (0,1):
    o=2*per+s*2*NR
    for i in range(NR-1): LF.append([o+i,o+i+1,o+NR+i+1,o+NR+i]); LM.append(1)
def outward(P,F_)""")
a=s.index("pts,tn=BR["); b=s.index("NB=14;"); s=s[:a]+"_B=[(400,330.4,.8),(384,329.4,2.6),(372,330.2,4.2),(362,332.3,5.6),(352,334.8,7.2),(340,338.2,8.8),(325,343,10),(312,347.8,9.2),(303.5,352.6,4)]; bp=np.array([PX(a,b) for a,b,_ in _B]); "+s[b:]
r("I(t,np.array([2.4,7.4,8.8,7.4])*px/2)(u)","I(t,np.array([c for _,_,c in _B])*.622*Q*mm/2)(u)")
r("HA=(.080,.200,.470); CO=(.085,.085,.100)","HA=(.185,.420,.690); CO=tuple(ref['neck'])"); r("aY=.018","aY=YC")
r("40+(1.690-z)*den","40+(ZE+.125-z)*den")
a=s.index("hp=[(-pi"); b=s.index("g.move_to(*fu(*hp[0]))"); s=s[:a]+"_h=[(pi,-60),(1.98,-60),(1.95,0),(1.90,22),(1.62,34),(1.45,45),(1.25,52),(1.05,80),(.90,104)]; hp=[(-a,ZE+b*mm) for a,b in _h]+[(a,ZE+b*mm) for a,b in _h[::-1]]+[(pi,ZE+.14),(-pi,ZE+.14)]; "+s[b:]
r("(v_[1]-.030)*den,ear0[1]-(v_[2]-1.562)*den","(v_[1]+.026)*den,ear0[1]-(v_[2]-ZE+.016)*den")
# the ear drawing: shade inside the rim and the fold lines, traced from the sheet
a=s.index("g.save(); g.translate(*ear0)"); b=s.index("SWF={}")
s=s[:a]+"""EX=lambda a,b:(ear0[0]+((-169.9+(a-567)*.622+169.9)*Q*mm-.1699+.026)*den,ear0[1]-((369-b-6)*.622*Q*mm+.016)*den)
def poly(P,col,al): P=[EX(*p) for p in P]; n=len(P); g.new_path(); m=lambda p,q:((p[0]+q[0])/2,(p[1]+q[1])/2); g.move_to(*m(P[-1],P[0])); [(lambda p,e,c:g.curve_to(*[c[i]+(p[i]-c[i])*2/3 for i in (0,1)],*[e[i]+(p[i]-e[i])*2/3 for i in (0,1)],*e))(P[i],m(P[i],P[(i+1)%n]),m(P[i-1],P[i])) for i in range(n)]; g.close_path(); g.set_source_rgba(*col,al); g.fill()
poly([(781,375),(786,360),(795,350),(803,350),(811,360),(814,375),(811,392),(801,407),(790,414),(774,420),(772,411),(780,400),(779,388)],SK*(.90,.79,.76),.95); poly([(798,372),(806,371),(809,384),(806,395),(801,382)],SK*(1.,1.,1.),1.); poly([(780,395),(789,396),(790,408),(784,415),(774,419),(773,411)],SK*(.80,.64,.61),.9)
for P_,w_ in (([(780,376),(785,361),(797,350.5),(806,354),(813,366),(814,376)],[1,5,7,6,4,1]),([(781,375),(788,373.5),(796,379),(800,390),(799.5,400)],[1,4,5,4,1]),([(779,388),(781,396),(776,406),(773,413),(774,420),(785,415),(796,410),(806,398)],[1,5,6,6,6,6,4,1]),([(790,361),(793,366),(797,369)],[4,4,1]),([(779,380),(782,386),(786,390)],[4,4,1])): stroke([EX(*p) for p in P_],w_,tuple(SK*(.55,.42,.40)),.85)
"""+s[b:]
a=s.index("b.shape_key_clear(); pid="); b=s.index("for m_ in me.materials:")
s=s[:a]+"pid=np.array([round(me.uv_layers[1].data[p.loop_start].uv.x) for p in me.polygons]); _o=np.load(H+'oldneck.npz'); gn=[str(a) for a in _o['names']]; RP=_o['P']; RW=[{gn[i]:float(w[i]) for i in np.nonzero(w>1e-3)[0]} for w in _o['W']]\n"+s[b:]
a=s.index("for m_ in me.materials:"); b=s.index("hf=[tuple(p.vertices)"); s=s[:a]+s[b:]
r("if k==25]","if k==42]"); a=s.index("bm=bmesh.new(); bm.from_mesh(me)"); b=s.index("def mat(nm,img)"); s=s[:a]+s[b:]
r("'uv',(18.,0.)","'uv',(19.,0.)")
r("np.exp(-(P_[:,0]/.011)**2-((P_[:,2]-1.538)/.014)**2)","np.exp(-(P_[:,0]/.011)**2-((P_[:,2]-ZE+.046)/.016)**2)"); r("(.010-P_[:,1])/.030","(-.060-P_[:,1])/.025"); r("(P_[:,2]-1.474)/.010","(P_[:,2]-ZE+.118)/.010")
r("np.stack([P_[:,0]*.80,-np.full(len(P_),.085),(P_[:,2]-ZE)*.45],1)","np.stack([P_[:,0]*.85,-np.full(len(P_),.085),(P_[:,2]-ZE)*.45],1)"); r("np.abs(np.abs(P_[:,0])-.049)-.016","np.abs(np.abs(P_[:,0])-.045)-.014"); r("np.abs(P_[:,2]-ZE-.008)-.010","np.abs(P_[:,2]-ZE-.003)-.007"); r("*(P_[:,1]<.0)","*(P_[:,1]<-.06)")
r("V[0][v][2]>1.645","V[0][v][2]>ZE+.07"); r("np.array((0,.01,1.58))","np.array((0,-.045,ZE+.02))")
r("(.115,.215,.400)","(.120,.250,.440)")
open('build.py','w').write(s); print(re.findall(r'1\.[45]\d+',s)[:20])
