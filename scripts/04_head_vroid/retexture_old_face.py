# polygonal-anime-modeling / scripts/04_head_vroid/retexture_old_face.py
# Origin: Mike 17 Dec (original file mike/retex.py).
# What: Repaints an old face on the parts the mesh really has (eyeballs, lash strips, brow ridge) on its own 2048 texture.
# Local imports: refs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast, work/cast/tripo_protag.blend, work/cast/tripo_protag_body.jpg
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P retexture_old_face.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Mike's old in-game face, geometry untouched: own 2048 texture (mat_face) painted on the parts the mesh really has - eyeballs, lash strips, brow ridge, lips. retex.py out.blend [soft]"""
import os,sys; os.environ['CH']='tripo_protag'; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import pal,PX
from refs import X as RX; import bpy,numpy as np,cv2,math,cairocffi as C
out=sys.argv[1]; soft='soft' in sys.argv; N=2048; X0=.0037; pi=math.pi
bpy.ops.wm.open_mainfile(filepath='work/cast/tripo_protag.blend'); o=bpy.data.objects['part_body']; me=o.data; uv=me.uv_layers[0].data
pid=np.array([round(me.uv_layers[1].data[p.loop_start].uv.x) for p in me.polygons]); FI=np.nonzero(pid==18)[0]; V=np.array([v.co[:] for v in me.vertices]); F=[tuple(me.polygons[i].vertices) for i in FI]
im=bpy.data.images['body_basecolor']; w,h=im.size[:]; px=PX(im).reshape(h,w,4)[...,:3]; R=lambda a,b:set(range(a,b+1))
def old(i):
    q=np.array([uv[l].uv[:] for l in me.polygons[FI[i]].loop_indices]); B=np.array([(1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)])@q; return px[np.clip((B[:,1]*h).astype(int),0,h-1),np.clip((B[:,0]*w).astype(int),0,w-1)]
LASH=R(1179,1231)|R(816,820)|R(1280,1292)|R(1020,1067)|R(915,923)|R(79,83)|R(905,912); BROW=R(540,551)|R(1175,1178)|R(186,190)|{195,196,844}|R(1380,1390); EYE=R(821,826)|{831,835,836,837}|R(497,505)|{94,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,117,118,119,120,122,123,924,925}; MOUTH=(R(860,898)-{893,894})
# ---------- paint
S=C.ImageSurface(C.FORMAT_RGB24,N,N); g=C.Context(S); ref=RX['tripo_protag']; SK=np.array(ref['skin']); BR=(.115,.215,.400); LA=(.062,.040,.052); HA=(.080,.200,.470); CO=(.085,.085,.100); MO=(.40,.105,.125)
fx=lambda x:690+(x-X0)*6400; fz=lambda z:20+(1.680-z)*6400
def curve(P,close=True):
    n=len(P); P=[np.array(p,float) for p in P]; g.move_to(*P[0])
    for i in range(n if close else n-1): a=P[(i-1)%n] if close or i else P[0]; b,c=P[i],P[(i+1)%n]; d=P[(i+2)%n] if close or i+2<n else c; g.curve_to(*(b+(c-a)/6),*(c-(d-b)/6),*c)
def taper(P,wd,col,al=1.):
    from scipy.interpolate import PchipInterpolator as I
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,t[-1],60); Q=np.stack([I(t,P[:,i])(u) for i in (0,1)],1); W=I(t,np.array(wd,float))(u)[:,None]/2; T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); M=np.stack([-T[:,1],T[:,0]],1); A=np.vstack([Q+M*W,(Q-M*W)[::-1]]); g.move_to(*A[0]); [g.line_to(*p) for p in A[1:]]; g.close_path(); g.set_source_rgba(*col,al); g.fill()
g.set_source_rgb(*SK); g.paint()
iR=lambda a,b:(.050+(a-750)/20000,1.560+(750-b)/20000)        # read off the id picture of the right eye
LOW=[iR(*p) for p in ((335,850),(400,925),(470,932),(640,930),(823,893),(918,838),(1010,745))]; BRW=[iR(*p) for p in ((118,425),(390,295),(680,165),(970,45),(1190,-25),(1330,-45))]
for s in (1,-1):
    m=lambda p:(fx(X0+s*(p[0]-X0)),fz(p[1]))
    taper([m(p) for p in LOW],[3,10,12,12,11,9,3],tuple(SK*(.86,.66,.62)),.55); taper([m(p) for p in LOW[1:6]],[2,5,5,4,2],tuple(SK*(.60,.42,.42)),.9)
    g.save(); a,b=m(iR(300,800)); g.translate(a,b); g.scale(26,20); g.arc(0,0,1,0,7); g.restore(); gr=C.RadialGradient(a,b,0,a,b,26); gr.add_color_stop_rgba(0,*(SK*(.93,.70,.68)),.8); gr.add_color_stop_rgba(1,*(SK*(.93,.70,.68)),0); g.set_source(gr); g.fill()
    taper([m(p) for p in BRW],[30,30,25,17,9,2],BR)
MZ=1.5097; taper([(fx(X0+x),fz(MZ+dz)) for x,dz in ((-.0165,.0003),(-.010,-.0001),(0,-.0002),(.010,-.0001),(.0165,.0003))],[2,5.5,6.5,5.5,2],(.270,.085,.095))
# eyeballs: white, lid shadow along the lid, iris
def eye(cu,cv,s,k):
    e=lambda p:(cu+s*(p[0]-.050)*13000,cv+(1.566-p[1])*13000); g.save(); g.rectangle(cu-325,cv-215,650,430); g.clip(); g.set_source_rgb(.965,.965,.975); g.paint()
    TOP=[iR(*p) for p in ((240,640),(333,560),(455,470),(660,380),(860,335),(1110,322),(1230,330))]
    a,b=e((.0496,1.5665)); rx,rz=163,205; D1,D2,M1,M2,B1,B2,RG,PU,PI,GL,RM=pal(ref['iris'][0]); g.save(); g.translate(a,b); g.scale(2*rx,2*rz); g.translate(-.5,-.5)
    def ell(X,Y,r1,r2,col,rot=0): g.save(); g.translate(X,Y); g.rotate(rot); g.scale(r1,r2); g.arc(0,0,1,0,7); g.restore(); g.set_source_rgba(*col,1); g.fill()
    def lin(y0,y1,st): q=C.LinearGradient(0,y0,0,y1); [q.add_color_stop_rgb(t,*c_) for t,c_ in st]; return q
    ell(.5,.5,.5,.5,RM); g.save(); g.arc(.5,.5,.462,0,7); g.clip(); g.set_source(lin(.06,.62,((0,D1),(.55,D2),(1,M1)))); g.paint()
    g.move_to(0,.53); g.curve_to(.16,.47,.20,.585,.30,.555); g.curve_to(.40,.53,.60,.53,.70,.555); g.curve_to(.80,.585,.84,.47,1,.53); g.line_to(1,1); g.line_to(0,1); g.close_path(); g.set_source(lin(.50,.95,((0,M2),(1,B1)))); g.fill()
    for i in range(44): t=2*pi*(i+.5)/44+.05*math.sin(i*2.3); l0,l1=.28,.36+.06*math.sin(i*1.7); g.set_source_rgba(*((*GL,.38) if math.sin(t)>.12 else (*D1,.40))); g.move_to(.5+l0*math.cos(t-.02),.5+l0*math.sin(t-.02)); g.line_to(.5+l1*math.cos(t),.5+l1*math.sin(t)); g.line_to(.5+l0*math.cos(t+.02),.5+l0*math.sin(t+.02)); g.fill()
    g.restore(); ell(.5,.83,.215,.085,B2); ell(.5,.485,.155,.20,RG); ell(.5,.475,.120,.165,PU); g.restore()
    P=[e(p) for p in TOP]; curve(P,False); [g.line_to(*p) for p in [(x+ (6 if s>0 else -6),y+46) for x,y in P][::-1]]; g.close_path(); g.set_source_rgba(.20,.22,.42,.34); g.fill()
    taper([(x,y+(8 if 0<i<6 else 0)) for i,(x,y) in enumerate(P)],[18,40,56,60,58,46,26],LA)
    g.save(); g.translate(a,b); g.scale(2*rx,2*rz); g.translate(-.5,-.5); ell(.325,.335,.125,.100,(1,1,1),-.45); ell(.690,.690,.055,.036,GL,-.75); g.restore(); g.restore()
eye(1715,235,1,0); eye(1715,680,-1,1)
OPEN=np.array([iR(*p) for p in ((333,580),(455,470),(660,375),(860,332),(1110,322),(1175,340),(1140,545),(1012,715),(918,836),(823,892),(638,930),(470,931),(352,850),(318,765))],np.float32)
inside=lambda c:cv2.pointPolygonTest(OPEN,(float(X0+abs(c[0]-X0)),float(c[2])),True)
# side layer: skin, hair at the back and top
g.save(); g.rectangle(1390,925,520,830); g.clip(); sy=lambda y:1400+(y+.085)*3000; sz=lambda z:930+(1.680-z)*3000; g.set_source_rgb(*SK); g.paint(); g.set_source_rgb(*HA); g.move_to(sy(-.10),sz(1.632)); [g.line_to(sy(a),sz(b)) for a,b in ((-.045,1.630),(-.020,1.610),(.000,1.598),(.030,1.596),(.036,1.560),(.040,1.520),(.10,1.500),(.10,1.70),(-.10,1.70))]; g.close_path(); g.fill(); g.restore()
g.set_source_rgb(*HA); g.rectangle(0,0,1385,fz(1.634)); g.fill()
SW={}
for i,(k,c_) in enumerate(dict(lash=LA,brow=BR,collar=CO,hair=HA,mouth=MO,skin=tuple(SK)).items()): g.set_source_rgb(*c_); g.rectangle(20+110*i,1860,110,110); g.fill(); SW[k]=(75+110*i,1915)
S.flush(); T=np.frombuffer(S.get_data(),np.uint8).reshape(N,S.get_stride()//4,4)[:,:N,:3].copy(); cv2.imwrite('mike_old_face.png',T)
# ---------- which face takes which paint
m=bpy.data.materials.new('mat_face'); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath('mike_old_face.png')); t.image.name='tripo_protag_face'; t.image.pack(); nt.links.new(t.outputs[0],bs.inputs['Base Color']); me.materials.append(m); mi=len(me.materials)-1; cnt={}
def isneck(i):
    P=V[list(F[i])]; c=P.mean(0); n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)+1e-12; dark=(old(i).max(1)<.22).mean(); r_=math.hypot(c[0]-X0,c[1]-.020); return c[2]<1.497 and c[1]>-.052 and r_<.060 and (dark>.30 or abs(n[2])<.45)
NK=np.array([isneck(i) for i in range(len(F))]); kk={}; wm=[[kk.setdefault(tuple(np.round(V[v],5)),v) for v in f] for f in F]; ed={}
for i,f in enumerate(wm): [ed.setdefault(frozenset(e),[]).append(i) for e in zip(f,f[1:]+f[:1])]
nb_=[[j for e in zip(f,f[1:]+f[:1]) for j in ed[frozenset(e)] if j!=i] for i,f in enumerate(wm)]
for _ in range(4):
    for i in range(len(F)):
        z=V[list(F[i])][:,2].mean()
        if z<1.500 and len(nb_[i]) and not NK[i] and sum(NK[j] for j in nb_[i])*2>len(nb_[i]): NK[i]=True
        elif NK[i] and not any(NK[j] for j in nb_[i]): NK[i]=False
for i,f in enumerate(F):
    p=me.polygons[FI[i]]; P=V[list(f)]; c=P.mean(0); n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)+1e-12; O=old(i); dark=(O.max(1)<.22).mean(); k=None
    r_=math.hypot(c[0]-X0,c[1]-.020); neck=NK[i]
    if i in LASH and c[2]<1.597: k='lash'
    elif i in BROW: k='brow'
    elif i in MOUTH: k='mouth'
    elif i in EYE or (n[1]<-.2 and inside(c)>.0012 and c[1]>-.070): k='eye'
    elif neck: k='collar'
    p.material_index=mi; cnt[k]=cnt.get(k,0)+1
    if k=='eye': s=1 if c[0]>X0 else -1; q=[(1715+(s*(x-X0)+X0-.050)*13000*s,(235 if s>0 else 680)+(1.566-z)*13000) for x,_,z in P]
    elif k: q=[(SW[k][0]+dx,SW[k][1]+dy) for dx,dy in ((0,0),(6,0),(0,6))]
    elif n[1]<-.30: q=[(fx(x),fz(z)) for x,_,z in P]; cnt['front']=cnt.get('front',0)+1
    else: q=[(sy(y),sz(z)) for _,y,z in P]
    for l,(a,b) in zip(p.loop_indices,q): uv[l].uv=(a/N,1-b/N)
print('faces',cnt)
if soft:      # light on a smoothed copy of the face, as on the new heads
    from scipy.spatial import cKDTree
    sv=np.unique([v for i,f in enumerate(F) if i not in LASH|BROW|EYE|MOUTH for v in f]); ps=V[sv]; NV=np.zeros((len(V),3)); 
    for f in F: a=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]); [NV.__setitem__(v,NV[v]+a) for v in f]
    kk={}; 
    for v in {v for f in F for v in f}: kk.setdefault(tuple(np.round(V[v],5)),[]).append(v)
    for g_ in kk.values(): NV[g_]=NV[g_].sum(0)
    NV/=np.linalg.norm(NV,axis=1,keepdims=True)+1e-12; ns=NV[sv]; T_=cKDTree(ps); M_=np.zeros_like(ns); sg=.017
    for i,nb in enumerate(T_.query_ball_point(ps,sg*2.2)): nb=np.array(nb); w_=np.exp(-(np.linalg.norm(ps[nb]-ps[i],axis=1)/sg)**2)*np.clip(ns[nb]@np.array((0,-1.,0))+.35,.02,1); M_[i]=w_@ns[nb]
    M_/=np.linalg.norm(M_,axis=1,keepdims=True); fr=(1-.42*np.exp(-((ps[:,0]-X0)/.009)**2-((ps[:,2]-1.530)/.011)**2))*np.clip((.020-ps[:,1])/.030,0,1)*np.clip((ps[:,2]-1.470)/.010,0,1); R_=ns*(1-fr[:,None])+M_*fr[:,None]; R_/=np.linalg.norm(R_,axis=1,keepdims=True); NW=np.array([x.vector[:] for x in me.corner_normals]); mp=dict(zip(sv.tolist(),R_)); fs=set(FI.tolist())
    for j,i in enumerate(FI):
        if j in LASH|BROW: continue
        for l in me.polygons[i].loop_indices: v=me.loops[l].vertex_index; NW[l]=mp.get(v,(0,-1,0) if j in EYE else NW[l])
    me.normals_split_custom_set(NW.tolist()); print('soft normals')
for q in [q for m_ in me.materials if m_.name!='mat_face' for q in m_.node_tree.nodes if q.type=='TEX_IMAGE' and q.image==im]: q.image=bpy.data.images.load('work/cast/tripo_protag_body.jpg'); q.image.pack(); q.image.name='tripo_protag_body'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
