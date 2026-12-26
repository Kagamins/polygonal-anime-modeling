# polygonal-anime-modeling / scripts/10_full_character_leon/ear.py
# Origin: Leon C-E, 22-23 Dec 2026. Modelled ear welded into the head (base.blend -> base2.blend).
# Paths under work/leon are from the build machine: change them.
"""new ear: modelled rim, bowl, Y ridge, notch. Takes the old ear out of the head's hole and welds the new one in. base.blend -> base2.blend
Side drawing px (crop of sheet_head, 10x): y = -.0386+(px-200)*S back is +, z = 1.6805-(py-215)*S"""
import bpy,bmesh,numpy as np,cv2,math,sys
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
S=8.2e-5;OX=.004;A=lambda *a:np.array(a,float);pi=math.pi
nz=lambda v:v/(np.linalg.norm(v)+1e-12)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# outline of the ear and edge of the opening, same point count, read off the drawing
O=[(160,700),(166,540),(205,385),(300,268),(420,215),(520,270),(590,400),(622,560),(602,680),(525,810),(435,930),(370,1000),(280,1027),(195,1012),(166,870)]
I=[(268,690),(250,590),(268,500),(340,385),(430,318),(492,372),(522,460),(527,560),(495,665),(435,748),(365,803),(305,832),(248,858),(212,866),(212,785)]
N=52
def per(P,n):
    P=np.array(P+[P[0]],float);return CubicSpline(np.arange(len(P)),P,bc_type='periodic')(np.linspace(0,len(P)-1,n,endpoint=False))
def even(P,Q,n):                                          # columns evenly spaced along the opening, matched on the outline
    p,q=per(P,1500),per(Q,1500);w=np.r_[0,np.cumsum(.5*np.linalg.norm(np.diff(np.r_[p,p[:1]],axis=0),axis=1)+.5*np.linalg.norm(np.diff(np.r_[q,q[:1]],axis=0),axis=1))];t=np.interp(np.linspace(0,w[-1],n,endpoint=False),w,np.arange(1501));i=t.astype(int)%1500;return p[i],q[i]
Oc,Ic=even(O,I,N)
def pd(p,L):                                              # distance to a polyline
    d=9e9
    for a,b in zip(L,L[1:]):
        a,b=A(*a),A(*b);t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1);d=min(d,np.linalg.norm(p-a-(b-a)*t))
    return d
STEM=[(392,752),(440,660),(458,575),(440,505)];UP=[(440,505),(462,430),(440,365)];LOW=[(440,505),(390,478),(330,492),(285,505)]
CRUS=[(262,540),(290,590),(322,640)];BOWL=np.array([(290,530),(350,518),(395,575),(412,650),(375,735),(300,800),(226,850),(218,790),(285,690),(262,600)],np.float32)
def height(p):                                            # inside the opening, mm below the rim's crest
    d=cv2.pointPolygonTest(BOWL,(float(p[0]),float(p[1])),True);h=-3.6
    h-=4.2*ss(-22,42,d);r=lambda L,w:math.exp(-(pd(p,L)/w)**2)
    h+=3.5*max(r(STEM,30),r(UP,22),.95*r(LOW,22))*(1-.6*ss(0,40,d));h+=3.0*r(CRUS,19)
    return h
def crest(p):                                             # height of the rim band itself
    return 0
plane=lambda y:.1078+.74*(y+.0043)
def P3(p,h,front=None):
    y=-.0386+(p[0]-200)*S;z=1.6805-(p[1]-215)*S;x=plane(y)-.0035*ss(1.640,1.616,z)-.0016*ss(1.670,1.681,z)
    n=nz(A(1,-.62,0));return A(x,y,z)+n*h*.001
bpy.ops.wm.open_mainfile(filepath='base.blend')
o=bpy.data.objects['head'];me=o.data;uvn=me.uv_layers[0].name;TX=2048
cn=np.zeros(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',cn);la=me.attributes.new('keepn','FLOAT_VECTOR','CORNER');la.data.foreach_set('vector',cn)
bm=bmesh.new();bm.from_mesh(me);uvl=bm.loops.layers.uv[uvn];kn=bm.loops.layers.float_vector['keepn'];dl=bm.verts.layers.deform.verify();sh=[bm.verts.layers.shape[k.name] for k in me.shape_keys.key_blocks];vg=o.vertex_groups['head'].index
# image px -> uv, the free corner of the face texture
def UV(p):return (1420+(p[0]-60)*1.02)/TX,1-(1085+(p[1]-90)*.86)/TX
newf=[];SOFT={}
for sd in(1,-1):
    F=[f for f in bm.faces if all(l[uvl].uv.x<.25 and l[uvl].uv.y<.30 for l in f.loops) and (f.calc_center_median().x-OX)*sd>0 and f.material_index==0]
    bmesh.ops.delete(bm,geom=F,context='FACES');bm.verts.ensure_lookup_table()
    be=[e for e in bm.edges if len(e.link_faces)==1 and all(.070<(v.co.x-OX)*sd<.105 and 1.605<v.co.z<1.70 and -.055<v.co.y<.0 for v in e.verts)]
    nb={}
    for e in be:
        a,b=e.verts;nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
    assert all(len(v)==2 for v in nb.values()),[len(v) for v in nb.values()]
    st=next(iter(nb));ring=[st];prev=None
    while True:
        n_=[v for v in nb[ring[-1]] if v is not prev];prev=ring[-1]
        if n_[0] is st or (len(ring)>2 and st in nb[ring[-1]]):break
        ring.append(n_[0])
    m=len(ring);B=np.array([v.co[:] for v in ring])*A(1,1,1);B[:,0]=(B[:,0]-OX)*sd
    if len(newf)==0:print('hole ring',m,'of',len(nb),'x',B[:,0].min().round(4),B[:,0].max().round(4),'y',B[:,1].min().round(4),B[:,1].max().round(4),'z',B[:,2].min().round(4),B[:,2].max().round(4))
    px=np.stack([(B[:,1]+.0386)/S+200,215+(1.6805-B[:,2])/S],1)
    # direction like the outline (clockwise in the picture)
    ar=lambda q:.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])
    if ar(px)*ar(Oc)<0:ring=ring[::-1];B=B[::-1];px=px[::-1]
    c0=px.mean(0);ab=np.unwrap(np.arctan2(px[:,1]-c0[1],px[:,0]-c0[0]));c1=A(385,620);ao=np.arctan2(Oc[:,1]-c1[1],Oc[:,0]-c1[0])
    # base ring, resampled at the ear's columns: each column gets a place along the hole
    def base(ang):
        k=np.argsort(np.mod(ab,2*pi));a_=np.mod(ab,2*pi)[k];q=np.mod(ang,2*pi);aa=np.r_[a_[-1]-2*pi,a_,a_[0]+2*pi];kk=np.r_[k[-1],k,k[0]];return np.array([np.interp(q,aa,B[kk,i]) for i in range(3)])
    bs=np.array([base(a) for a in ao])
    fr=ss(330,215,Oc[:,0])*ss(330,400,Oc[:,1])*ss(1035,960,Oc[:,1])       # 1 where the ear runs flat into the cheek
    fr=np.maximum(fr,ss(260,190,Oc[:,0])*(Oc[:,1]>350)*ss(1035,985,Oc[:,1]))
    R=[];RP=[]
    def add(fn,pf):R.append([fn(i) for i in range(N)]);RP.append([pf(i) for i in range(N)])
    cen=A(385,620)
    ed=[P3(Oc[i],-1.9) for i in range(N)]
    out=lambda i,k:Oc[i]+(Oc[i]-cen)*k
    # behind the ear: from the hole out to the rim (squeezed flat at the front, where there is no back)
    bk=[P3(Oc[i]*.90+cen*.10,-4.6) for i in range(N)]
    add(lambda i:bs[i]*.55+(bk[i]*(1-fr[i])+(bs[i]*.5+ed[i]*.5)*fr[i])*.45,lambda i:out(i,.17))
    add(lambda i:bk[i]*(1-fr[i])+(bs[i]*.35+ed[i]*.65)*fr[i],lambda i:out(i,.09))
    add(lambda i:ed[i]*(1-fr[i])+(bs[i]*.15+ed[i]*.85)*fr[i],lambda i:Oc[i])
    mix=lambda i,t:Oc[i]*(1-t)+Ic[i]*t
    add(lambda i:P3(mix(i,.16),-.45-.25*fr[i]),lambda i:mix(i,.16));add(lambda i:P3(mix(i,.48),.35-.2*fr[i]),lambda i:mix(i,.48));add(lambda i:P3(mix(i,.80),.10),lambda i:mix(i,.80));add(lambda i:P3(Ic[i],-.9),lambda i:Ic[i])
    K0=[A(395,430),A(388,520),A(372,610),A(330,700),A(268,790)]                         # spine the inner rings shrink to
    def inner(i,t):
        q=Ic[i];j=np.clip((q[1]-330)/(850-330),0,1)*4;a=int(min(3,j));sp=K0[a]*(1-(j-a))+K0[a+1]*(j-a);return q*(1-t)+sp*t
    for t in(.07,.24,.42,.60):add(lambda i,t=t:P3(inner(i,t),min(height(inner(i,t)),-1.2) if t>.1 else -2.6-.6*0),lambda i,t=t:inner(i,t))
    V=[[None]*N for _ in R];
    def nv(p):
        v=bm.verts.new((OX+sd*p[0],p[1],p[2]));v[dl][vg]=1.
        for l in sh:v[l]=v.co
        return v
    for j,r in enumerate(R):
        for i,p in enumerate(r):V[j][i]=nv(p)
    for j,k_ in ((0,1),(1,1),(2,1),(3,.85),(4,.5)):
        for i in range(N):SOFT[V[j][i]]=(k_*max(fr[i],1. if j==0 else 0),ring[int(np.argmin(np.linalg.norm(B-bs[i],axis=1)))])
    def face(vs,ps):
        k=[a for a in range(len(vs)) if vs[a] is not vs[a-1]];vs=[vs[a] for a in k];ps=[ps[a] for a in k]
        if sd<0:vs,ps=vs[::-1],ps[::-1]
        f=bm.faces.new(vs);f.material_index=0;f.smooth=True;newf.append(f)
        for l,p in zip(f.loops,ps):l[uvl].uv=UV(p)
        return f
    # weld: every hole point owns a run of columns
    own=[int(np.argmin(np.linalg.norm(B-bs[i],axis=1))) for i in range(N)]
    s0=next(i for i in range(N) if own[i]!=own[i-1])
    wp=lambda k,i:out(i,.26)
    cu=own[s0]
    for q in range(N):
        i=(s0+q)%N;i2=(i+1)%N;a,b=own[i],own[i2]
        if a==b:face([ring[a],V[0][i],V[0][i2]],[out(i,.26),RP[0][i],RP[0][i2]])
        else:
            st_=(b-a)%m;st_=st_ if st_<m/2 else st_-m;seq=[ring[(a+z)%m] for z in range(0,st_+1)] if st_>0 else [ring[(a-z)%m] for z in range(0,-st_+1)]
            if len(seq)==2:face([seq[0],V[0][i],V[0][i2],seq[1]],[out(i,.26),RP[0][i],RP[0][i2],out(i2,.26)])
            else:
                face([seq[-2],V[0][i],V[0][i2],seq[-1]],[out(i,.26),RP[0][i],RP[0][i2],out(i2,.26)])
                for z in range(len(seq)-2):face([seq[z],V[0][i],seq[z+1]],[out(i,.26),RP[0][i],out(i,.26)])
    for j in range(len(R)-1):
        for i in range(N):k=(i+1)%N;face([V[j][i],V[j+1][i],V[j+1][k],V[j][k]],[RP[j][i],RP[j+1][i],RP[j+1][k],RP[j][k]])
    # floor: 8 x 18 grid that closes the last ring
    L=V[-1];LP=[A(*p) for p in RP[-1]];top=int(np.argmin([p[1] for p in LP]));a_,b_=8,18;s=(top-a_//2)%N;G={}
    idx=lambda q:(s+q)%N
    for u in range(a_+1):G[u,0]=idx(u);G[u,b_]=idx(a_+b_+a_-u)
    for w in range(b_+1):G[a_,w]=idx(a_+w);G[0,w]=idx(N-w)
    GV={k:L[i] for k,i in G.items()};GP={k:LP[i] for k,i in G.items()}
    for u in range(1,a_):
        for w in range(1,b_):
            fu,fw=u/a_,w/b_;p=(1-fw)*GP[u,0]+fw*GP[u,b_]+(1-fu)*GP[0,w]+fu*GP[a_,w]-((1-fu)*(1-fw)*GP[0,0]+fu*(1-fw)*GP[a_,0]+(1-fu)*fw*GP[0,b_]+fu*fw*GP[a_,b_]);GP[u,w]=p
    for (u,w),p in list(GP.items()):
        if (u,w) not in GV:GV[u,w]=nv(P3(p,height(p)))
    for u in range(a_):
        for w in range(b_):face([GV[u,w],GV[u,w+1],GV[u+1,w+1],GV[u+1,w]],[GP[u,w],GP[u,w+1],GP[u+1,w+1],GP[u+1,w]])
bm.normal_update()
# facing: the rim must look outward
t=[f for f in newf if f.calc_center_median().x>.100]
if sum(f.normal.x for f in t)<0:bmesh.ops.reverse_faces(bm,faces=newf);print('flipped')
for v in [v for v in bm.verts if not v.link_faces]:bm.verts.remove(v)
ns={f for f in newf};bm.normal_update();HN={}
for f in bm.faces:
    if f not in ns:
        for l in f.loops:
            if any(g in ns for g in l.vert.link_faces):HN[l.vert]=l[kn].copy()
for f in bm.faces:
    if f in ns:
        for l in f.loops:
            q=[g for g in l.vert.link_faces if g not in ns]
            if q:l[kn]=HN[l.vert]
            elif l.vert in SOFT:
                w_,bv=SOFT[l.vert];l[kn]=(l.vert.normal*(1-w_)+HN[bv]*w_).normalized()
            else:l[kn]=l.vert.normal
mult=sum(len(e.link_faces)>2 for e in bm.edges);op=sum(1 for e in bm.edges if len(e.link_faces)==1 and any(f in ns for f in e.link_faces));sm=sum(f.calc_area()<1e-10 for f in newf)
print('ear faces',len(newf),'quads',sum(len(f.verts)==4 for f in newf),'non-manifold',mult,'open',op,'zero',sm)
bm.to_mesh(me);bm.free();kk=me.attributes['keepn'];q=np.zeros(len(me.loops)*3,np.float32);kk.data.foreach_get('vector',q);q=q.reshape(-1,3);me.normals_split_custom_set([tuple(v) for v in q]);me.attributes.remove(me.attributes['keepn'])
# ------------------------------------------------------------------ paint: soft shade in the bowl and grooves, thin lines where the drawing has them
im=next(n.image for n in me.materials[0].node_tree.nodes if n.type=='TEX_IMAGE');a=np.array(im.pixels[:],np.float32).reshape(TX,TX,4);T=a[::-1].copy();skin=T[1200,1500,:3].copy()
q=4;x0,y0,x1,y1=1400,1070,2040,2040;W_,H_=(x1-x0),(y1-y0);tp=lambda p:((1420+(p[0]-60)*1.02-x0),(1085+(p[1]-90)*.86-y0))
can=np.tile(skin,(H_,W_,1)).astype(np.float32);yy,xx=np.mgrid[0:H_,0:W_];ux=(xx+x0-1420)/1.02+60;uy=(yy+y0-1085)/.86+90
def poly(P,soft):
    m=np.zeros((H_*2,W_*2),np.uint8);cv2.fillPoly(m,[np.round(np.array([tp(p) for p in P])*2).astype(np.int32)],255,cv2.LINE_AA);m=cv2.resize(m,(W_,H_),interpolation=cv2.INTER_AREA).astype(np.float32)/255;return cv2.GaussianBlur(m,(0,0),soft) if soft else m
def lay(m,c,k):global can;can=can*(1-m[...,None]*k)+np.array(c,np.float32)*m[...,None]*k
sh1=skin*A(.905,.80,.76);sh2=skin*A(.84,.69,.64);ln=skin*A(.56,.37,.33)
op_=poly(per(I,200),1.2);lay(op_,sh1,.92);lay(poly(per([tuple(p) for p in BOWL],160),5)*op_,sh2,.80)
pl=poly([(398,500),(440,478),(470,490),(487,560),(470,640),(452,662),(440,600)],3.5);lay(pl*op_,skin,.95)
def pen(P,w):                                             # tapered line
    c=CubicSpline(np.arange(len(P)),np.array(P,float))(np.linspace(0,len(P)-1,220));m=np.zeros((H_*q,W_*q),np.uint8);wd=np.interp(np.linspace(0,1,220),np.linspace(0,1,len(w)),w)
    for p,r in zip(c,wd):u=tp(p);cv2.circle(m,(int(u[0]*q),int(u[1]*q)),max(1,int(r*q/2)),255,-1)
    lay(cv2.resize(m,(W_,H_),interpolation=cv2.INTER_AREA).astype(np.float32)/255,ln,.95)
pen([(216,866),(206,800),(262,715),(268,670),(243,608)],[8,9,9,8,3]);pen([(320,640),(270,585),(262,530),(300,450),(360,360),(430,318),(480,335)],[3,8,9,9,9,7,2])
pen([(400,340),(470,372),(515,440),(527,520)],[3,8,7,2]);pen([(275,518),(340,508),(395,570),(420,680)],[7,8,7,2]);pen([(342,396),(370,440),(396,470)],[7,7,3]);pen([(216,866),(290,838),(370,800),(440,735),(472,685)],[8,9,8,6,2])
T[y0:min(y1,TX),x0:x1,:3]=can[:min(y1,TX)-y0];a=T[::-1];im.pixels.foreach_set(a.ravel());im.update();im.pack()
bpy.ops.wm.save_as_mainfile(filepath='work/leon/c3/base2.blend',compress=True)
bpy.ops.object.select_all(action='DESELECT')
for n in('head','Eyebrows','Eyelashes','Mouth_Line','Armature'):bpy.data.objects[n].select_set(True)
bpy.ops.export_scene.gltf(filepath='work/leon/c3/head2.glb',export_format='GLB',use_selection=True,export_animations=False,export_morph=True)
cv2.imwrite('eartex.png',(np.clip(can,0,1)*255).astype(np.uint8)[:,:,::-1])
