# polygonal-anime-modeling / scripts/10_full_character_leon/final.py
# Origin: Leon C-E, 22-23 Dec 2026. Puts everything together: chains, parts, bevels, one atlas painted by place, baked shade, wardrobe groups, face.run, .blend and .glb. "python3 final.py 4096" takes about 1.5 minutes; 1024 is enough to look at shapes.
# Paths under work/leon are from the build machine: change them.
"""assemble: parts -> bevels, normals, one atlas painted by place, game armature with new coat and hair chains, glb + blend"""
import bpy,bmesh,sys,json,math,ctypes,numpy as np,cv2
from mathutils import Vector
from scipy.spatial import cKDTree
from pal import PAL
import body,outfit,hair,hairnorm,tones
from kit import pk
OFF=np.array([.004,0,0]);N_=int(sys.argv[1]) if len(sys.argv)>1 else 2048
bpy.ops.wm.open_mainfile(filepath='base2.blend')
import face;EAR=face.ears(__import__('os').path.abspath('base0.blend'),bpy.data.objects['head'])
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');col=arm.users_collection[0]
# ------------------------------------------------------------------ bones: old chains out, new ones in
bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');eb=arm.data.edit_bones
for b in [b for b in eb if b.name.startswith('Acc_')]:eb.remove(b)
def chain(base,pts,parent):
    prev=eb[parent]
    for k in range(len(pts)):
        b=eb.new(base+('_%d'%k if k<len(pts)-1 else '_tip'));b.head=Vector(pts[k]+OFF);d=(pts[k+1]-pts[k]) if k<len(pts)-1 else (pts[k]-pts[k-1])*.4
        b.tail=Vector(pts[k]+OFF+d);b.parent=prev;b.use_connect=False;prev=b
for c in range(4):
    P=outfit.CH[c]
    for s in (0,1):chain('Acc_Coat_%d_k12d50g40'%(c+1+4*s),[p*np.array([1-2*s,1,1]) for p in P],'pelvis')
for c in range(5):chain('Acc_Hair_%d_k30d80g35'%(c+1),hair.CHP[c],'head')
bpy.ops.object.mode_set(mode='OBJECT')
bones=set(b.name for b in arm.data.bones)
# ------------------------------------------------------------------ parts -> objects
GROUP={'Suit':'Body','Arms':'Body','Cuff':'Body','Legs':'Body','Knee':'Body','Hands':'Hands','Boots':'Boots','Toe':'Boots','Cuirass':'Armor','Sternum':'Armor','Belt':'Belt','Buckle':'Belt','Coat':'Coat','Lapel':'Coat','Collar':'Coat','Skirt':'Coat_Skirt','Pauldron':'Pauldrons','Cap':'Hair','Mantle':'Hair_Back','Locks':'Hair_Back','Fringe':'Hair'}
KEYS=list(PAL)+['edge'];mats={}
for k in KEYS:mats[k]=bpy.data.materials.new('tmp_'+k)
objs={};PARTN=[]
for mod in (body,outfit,hair):
    for name,M in mod.G.items():
        if not getattr(M,'mid',False):
            kp=[k for k,q in enumerate(M.f) if any(abs(M.v[i][0])>1e-6 for i in q)];M.f=[M.f[k] for k in kp];M.m=[M.m[k] for k in kp];M.uv=[M.uv[k] for k in kp]      # no caps on the middle plane
            M.mirror()
        if name in('Lapel','Pauldron'):pass
        elif name in('Coat','Collar'):                       # only the middle seam, so trims stay pieces of their own
            sv=[p.copy() for p in M.v];M.v=[p if abs(p[0])<1e-5 else p+np.array([0,0,5.+.01*i]) for i,p in enumerate(M.v)];M.weld(1e-5)
            M.v=[p if p[2]<4 else p-np.array([0,0,5.+.01*round((p[2]-5)/.01-0)]) for p in M.v] if 0 else M.v
            key={tuple(np.round(p+np.array([0,0,0 if abs(p[0])<1e-5 else 5.+.01*i]),6)):p for i,p in enumerate(sv)};M.v=[key[tuple(np.round(p,6))] for p in M.v]
        else:M.weld(1e-5)
        if name=='Mantle' or name in('Skirt',):pass
        me=bpy.data.meshes.new(name);me.from_pydata([p+OFF for p in M.v],[],M.f)
        for k in KEYS:me.materials.append(mats[k])
        me.polygons.foreach_set('material_index',[KEYS.index(k) for k in M.m]);me.polygons.foreach_set('use_smooth',[True]*len(M.f))
        o=bpy.data.objects.new(name,me);col.objects.link(o)
        g={}
        for i,w in enumerate(M.w):
            w=dict(sorted(w.items(),key=lambda q:-q[1])[:4]);t=sum(w.values())
            for b,x in w.items():
                assert b in bones,(name,b)
                if b not in g:g[b]=o.vertex_groups.new(name=b)
                g[b].add([i],x/t,'REPLACE')
        at=me.attributes.new('part','INT','FACE');at.data.foreach_set('value',[len(PARTN)]*len(M.f));PARTN.append(name)
        bpy.context.view_layer.objects.active=o
        for q in bpy.context.selected_objects:q.select_set(False)
        o.select_set(True)
        if getattr(M,'hard',0):
            bv=o.modifiers.new('bv','BEVEL');bv.width=M.hard;bv.segments=1;bv.limit_method='ANGLE';bv.angle_limit=.38;bv.material=KEYS.index('edge');bpy.ops.object.modifier_apply(modifier='bv')
        wn=o.modifiers.new('wn','WEIGHTED_NORMAL');wn.weight=60;wn.keep_sharp=False;bpy.ops.object.modifier_apply(modifier='wn')
        if mod is hair:print(name,'without normal',hairnorm.apply(o,hair.NRM,OFF))
        me.validate();objs[name]=o
# zero-area / degenerate check
for n,o in objs.items():
    a=np.zeros(len(o.data.polygons));o.data.polygons.foreach_get('area',a)
    if (a<1e-9).sum():print('zero area',n,int((a<1e-9).sum()))
# ------------------------------------------------------------------ one atlas: every part unwrapped by angle, packed together at one scale
for q in bpy.context.selected_objects:q.select_set(False)
for o in objs.values():o.select_set(True);o.data.uv_layers.new(name='UVMap')
bpy.context.view_layer.objects.active=objs['Coat'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0,area_weight=0,correct_aspect=True,scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT')
for o in objs.values():                                      # linings get a third of the texels
    me=o.data;mi=np.zeros(len(me.polygons),int);me.polygons.foreach_get('material_index',mi);L_=[KEYS.index('coat2'),KEYS.index('hair2')];uv=np.zeros(len(me.loops)*2,np.float32);uvl=me.uv_layers['UVMap'].data;uvl.foreach_get('uv',uv);uv=uv.reshape(-1,2);hit=False
    for p in me.polygons:
        if mi[p.index] in L_:uv[p.loop_start:p.loop_start+p.loop_total]*=.35;hit=True
    if n in('Cap','Mantle','Locks','Fringe'):uv*=1.35;hit=True
    if hit:uvl.foreach_set('uv',uv.ravel())
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0012,shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
# ------------------------------------------------------------------ gather triangles
TP,TN,TU,TM,TI=[],[],[],[],[]
for n,o in objs.items():
    me=o.data;me.calc_loop_triangles();nt=len(me.loop_triangles);tv=np.zeros(nt*3,int);tl=np.zeros(nt*3,int);tp=np.zeros(nt,int);me.loop_triangles.foreach_get('vertices',tv);me.loop_triangles.foreach_get('loops',tl);me.loop_triangles.foreach_get('polygon_index',tp)
    v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)-OFF.astype('f');cn=np.zeros(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
    uv=np.zeros(len(me.loops)*2,np.float32);me.uv_layers['UVMap'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);mi=np.zeros(len(me.polygons),int);me.polygons.foreach_get('material_index',mi)
    TP.append(v[tv].reshape(-1,9));TN.append(cn[tl].reshape(-1,9));TU.append(uv[tl].reshape(-1,6));TM.append(mi[tp]);TI.append(np.full(nt,PARTN.index(n)))
TP,TN,TU=[np.concatenate(x).astype(np.float32).copy(order='C') for x in (TP,TN,TU)];TM,TI=np.concatenate(TM),np.concatenate(TI)
C=ctypes.CDLL('./ras.so');fp=lambda a:a.ctypes.data_as(ctypes.c_void_p);f=ctypes.c_float
idm=np.zeros(N_*N_,np.int32);bc=np.zeros(N_*N_*3,np.float32);C.uvras(len(TU),fp(TU),N_,fp(idm),fp(bc));ok=np.where(idm>=0)[0];t=idm[ok];b=bc.reshape(-1,3)[ok]
P=np.einsum('nk,nkd->nd',b,TP[t].reshape(-1,3,3)).astype(np.float32).copy();Nn=np.einsum('nk,nkd->nd',b,TN[t].reshape(-1,3,3)).astype(np.float32);Nn=(Nn/(np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9)).astype(np.float32).copy();mt=TM[t];pt=TI[t]
print('texels used %.0f%%'%(100*len(ok)/N_**2),'mm per texel %.2f'%(1000*math.sqrt(0.5*np.linalg.norm(np.cross(TP[:,3:6]-TP[:,:3],TP[:,6:]-TP[:,:3]),axis=1).sum()/len(ok))))
# head as an occluder too
HP=[]
for o in bpy.data.objects:
    if o.name=='head':
        o.data.calc_loop_triangles()
        for tr in o.data.loop_triangles:HP.append(np.concatenate([np.array(o.data.vertices[i].co)-OFF for i in tr.vertices]))
OC=np.concatenate([TP,np.array(HP,np.float32)]).astype(np.float32).copy()
g=(1+5**.5)/2;nd=72;D=np.array([[math.cos(2*math.pi*i/g)*math.sqrt(1-z*z),math.sin(2*math.pi*i/g)*math.sqrt(1-z*z),z] for i in range(nd) for z in [1-(2*i+1)/nd]],np.float32)
out=np.zeros(len(P),np.float32);ws=np.zeros(len(P),np.float32);R=1100;buf=np.zeros(R*R,np.float32)
C.ao(len(OC),fp(OC),len(P),fp(P),fp(Nn),nd,fp(D),R,f(.055),f(.0025),fp(buf),fp(out),fp(ws));AO=out/np.maximum(ws,1e-6)
# ------------------------------------------------------------------ paint by place
PX=lambda a:(a-952)*.0010307;ZF=lambda y:(1886-y)*.0010307
x,y,z=P[:,0],P[:,1],P[:,2];ax=np.abs(x);col_=np.array([PAL[k] for k in PAL]+[(200,206,216)],float)[mt];pn=lambda *n:np.isin(pt,[PARTN.index(k) for k in n]);mk=lambda *n:np.isin(mt,[KEYS.index(k) for k in n])
ss=lambda a,b_,v:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b_-a),0,1))
def seg(px,py,L):                                            # distance to a polyline in 2D
    d=np.full(len(px),9.)
    for (a,b0),(c,d0) in zip(L,L[1:]):
        vx,vy=c-a,d0-b0;q=np.clip(((px-a)*vx+(py-b0)*vy)/(vx*vx+vy*vy+1e-12),0,1);d=np.minimum(d,np.hypot(px-a-q*vx,py-b0-q*vy))
    return d
def inside(px,py,L):
    r=np.zeros(len(px),bool);n=len(L)
    for i in range(n):
        (a,b0),(c,d0)=L[i],L[(i+1)%n];r^=((b0>py)!=(d0>py))&(px<(c-a)*(py-b0)/(d0-b0+1e-12)+a)
    return r
def mix(m,c,a):
    w=(np.asarray(m,float)*a)[:,None];col_[:]=col_*(1-w)+np.array(c,float)*w
AA=.0007;ln=lambda d,w:1-ss(w-AA,w+AA,d)
# bevels of hard parts: a lighter tone of what they belong to
ed=mt==KEYS.index('edge')
for n,c in (('Knee',(142,152,165)),('Cuff',(238,206,142)),('Toe',(92,180,204)),('Buckle',(240,210,146))):col_[ed&pn(n)]=c
# hips and thighs: dark suit in a V, navy outside, dark panel on the inner thigh
fr=y<-.045
FQ=lambda *L:[(abs(PX(a)),ZF(b0)) for a,b0 in L]
su=pn('Suit');v_line=np.interp(ax,[0,.022,.05,.085,.108,.20],[ZF(998),ZF(994),ZF(966),ZF(925),ZF(888),ZF(860)])
hip=su&(z<1.10);col_[hip]=np.where((z>v_line)[hip][:,None],PAL['suit'],PAL['thigh'])
inn=su&(z<v_line)&(z>.70);pan=np.interp(z,[ZF(1122),ZF(1070),ZF(988),ZF(960)],[.047,.081,.081,.112]);dk=inn&(z>ZF(1122))&(ax<pan);col_[dk]=PAL['dark'];mix(inn&(z>ZF(1122)),PAL['suit'],1)if 0 else None
m=su&(z<1.10);w=np.zeros(len(x));w[m]=ln(np.abs(z-v_line)[m]*.8,.0016);mix(w,(16,18,28),.9)
w=np.zeros(len(x));m=inn&(z>ZF(1122)-.004);w[m]=ln(np.minimum(np.abs(ax-pan)[m]*.95,seg(ax[m],z[m],FQ((873,1070),(905,1122),(935,1122)))),.0014);mix(w,(16,18,28),.9)
# panel lines and rivets
def lines(sel,px,py,L,wd=.0013,c=(18,22,36),a=.9):
    w=np.zeros(len(x));q=np.where(sel)[0];w[q]=ln(seg(px[q],py[q],L),wd);mix(w,c,a)
def rivet(sel,px,py,c0,r=.0042,c=(24,28,42)):
    q=np.where(sel)[0];d=np.hypot(px[q]-c0[0],py[q]-c0[1]);w=np.zeros(len(x));w[q]=ln(np.abs(d-r),.0009);mix(w,c,.9);w[:]=0;w[q]=ln(seg(px[q],py[q],[(c0[0]-r*.5,c0[1]-r*.4),(c0[0]+r*.5,c0[1]+r*.4)]),.0005);mix(w,c,.8)
fa=pn('Arms')&mk('navy')
for s in (fa&(y<-.034),fa&(y>=-.034)):
    lines(s,ax,z,[(.448,1.462),(.470,1.478),(.502,1.478),(.523,1.503),(.590,1.507)]);rivet(s,ax,z,(.575,1.486));lines(s,ax,z,[(.590,1.392),(.545,1.386),(.52,1.372)])
ua=pn('Arms')&mk('steel')
for s in (ua&(y<-.03),ua&(y>=-.03)):
    rivet(s,ax,z,(.315,1.452),.0036);rivet(s,ax,z,(.392,1.402),.0036)
lg=pn('Legs')&mk('navy')
for s in (lg&(y<-.04),lg&(y>=-.04)):
    pass
fl=lg&(y<-.04)
for a in ((700,1405),(760,1418),(795,1455),(858,1490),(660,1440)):
    X0,Z0=abs(PX(a[0])),ZF(a[1]);sg=1 if a[0]<760 else -1;lines(fl,ax,z,[(X0-.005*sg,Z0-.005),(X0+.004*sg,Z0+.005)],.0016)
bl=lg&(y>.0);lines(bl,ax,z,[(.13,.40),(.20,.392),(.262,.40)]);lines(bl,ax,z,[(.128,.30),(.20,.292),(.262,.30)])
F_=body.FT;q3=np.stack([ax,y,z],1)-F_.c;fd,fs=q3@F_.f,q3@F_.s;bt=pn('Boots')&mk('navy')
for sg in (-1,1):
    s=bt&(fs*sg>0)
    lines(s,fd,z,[(.215,.055),(.165,.105),(.150,.190)]);lines(s,fd,z,[(.165,.105),(.06,.100),(.045,.060)]);rivet(s,fd,z,(.195,.092),.0040)
lines(bt&(fd<-.10),fs,z,[(-.10,.115),(-.05,.105),(.05,.105),(.10,.115)])
kn=pn('Knee');lines(kn&(y<-.12),ax,z,[(abs(PX(785)),ZF(1186)),(abs(PX(791)),ZF(1200))],.0014);lines(kn&(y<-.12),ax,z,[(abs(PX(815)),ZF(1186)),(abs(PX(809)),ZF(1200))],.0014)
gp=pn('Belt')&(z<1.095)
for a in (928,976):
    for b0 in (835,871):
        rivet(gp,x,z,(PX(a if b0>850 else (912 if a<950 else 992)),ZF(b0)),.0030)
cu=pn('Cuirass')&mk('steel')
rivet(cu,ax,z,(.115,1.44),.003)
# coat: stitches that follow the gold edges
def stitch(sel,poly,off,dash=.0105,c=(160,148,130)):
    poly=np.array(poly);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(poly,axis=0),axis=1))];n=int(L[-1]/.0015);sp=np.linspace(0,L[-1],n);Q=np.stack([np.interp(sp,L,poly[:,i]) for i in range(3)],1)
    q=np.where(sel)[0];d,i=cKDTree(Q).query(np.stack([ax[q],y[q],z[q]],1),distance_upper_bound=.05);g_=np.isfinite(d);w=np.zeros(len(x));s=sp[np.minimum(i,n-1)];on=((s%dash)<dash*.62);w[q]=np.where(g_&on,ln(np.abs(d-off),.0010),0);mix(w,c,.85)
navy=mk('coat')
stitch(pn('Skirt')&navy,outfit.RP,.0185);stitch(pn('Pauldron')&navy,[outfit.pa(ff_,1.) for ff_ in np.linspace(0,1,80)],.0185);stitch(pn('Pauldron')&navy,[outfit.pa(0,q_) for q_ in np.linspace(0,1,9)],.0150)
stitch(pn('Lapel')&navy,[r_[-1] for r_ in outfit.rows],.0125)
bk=pn('Coat','Skirt')&navy&(y>.0);lines(bk&(z>.88),x,z,[(0,.88),(0,1.52)],.0010,(20,26,48),.8)
# cloth folds painted at the waist and hem
sk_=pn('Skirt')&navy;an=np.arctan2(ax,-(y-.02));h=(1.125-z)/.6;fo=np.sin(an*9+2.2*np.sin(an*3.1)+z*3);mix(np.where(sk_,ss(.45,.9,fo)*ss(.05,.5,h),0),PAL['coat2'],.42)
mix(np.where(sk_,ss(1.055,1.10,z)*ss(-.2,.5,np.sin(an*17)),0),PAL['coat2'],.5)
# hair: shade, shine and thin lines where the drawings have them (looked up by place in the front, side and back drawing)
hr=pn('Cap','Mantle','Locks','Fringe')&mk('hair');mix(np.where(hr,ss(1.30,.98,z),0),(50,104,168),.35)
for parts,front in ((('Fringe','Cap'),True),(('Mantle','Locks'),False)):
    q=np.where(hr&pn(*parts))[0];lg_,dk_,li_=tones.tone(P[q],Nn[q],front)
    for m_,lo,hi,c,a_ in ((dk_,.44,.56,(47,95,164),.86),(lg_,.42,.54,(130,192,234),.80),(li_,.26,.44,(26,50,102),.88)):
        w=np.zeros(len(x));w[q]=ss(lo,hi,m_);mix(w,c,a_)
# occlusion, tinted
k=ss(.10,.80,AO);k=np.where(hr,.55+.45*k,np.where(pn('Hands'),.62+.38*k,k));dark=np.where(hr[:,None],np.array([.52,.60,.80]),np.array([.46,.48,.60]));sh=dark+(1-dark)*k[:,None];gl=mk('glow','glow2')
sh=np.where(gl[:,None],1,sh);sh=np.where(mk('gold','gold2')[:,None]|(ed&pn('Cuff','Buckle'))[:,None],np.array([.66,.52,.42])+(1-np.array([.66,.52,.42]))*k[:,None],sh);col_*=sh
# metal: a soft sweep of light on grey, gold and cyan plates
met=mk('steel','steel2','steel3','gold','cyan')|ed;sw=np.sin((x*.8+z*1.0+y*.5)*52);col_*=np.where(met,1+.055*ss(.2,.7,sw),1)[:,None]
img=np.zeros((N_*N_,3),np.float32);img[ok]=np.clip(col_,0,255);assert np.isfinite(img).all();img=img.reshape(N_,N_,3);mask=(idm>=0).reshape(N_,N_).astype(np.uint8)
for _ in range(10):                                         # bleed outward
    kd=cv2.dilate(mask,np.ones((3,3),np.uint8));s=cv2.blur(img*mask[...,None],(3,3));w=cv2.blur(mask.astype(np.float32),(3,3));new=(kd==1)&(mask==0);img[new]=(s/np.maximum(w,1e-6)[...,None])[new];mask=kd
img[mask==0]=(43,56,92);im8=np.clip(img+.5,0,255).astype(np.uint8);cv2.imwrite('leon_outfit.png',im8[::-1,:,::-1])
# ------------------------------------------------------------------ materials
def texmat(name,image,emit=0,rough=1.0,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b_=nt.nodes['Principled BSDF'];tx=nt.nodes.new('ShaderNodeTexImage');tx.image=image;nt.links.new(tx.outputs[0],b_.inputs['Base Color']);b_.inputs['Roughness'].default_value=rough;b_.inputs['Specular IOR Level'].default_value=0;b_.inputs['Metallic'].default_value=metal
    if emit:nt.links.new(tx.outputs[0],b_.inputs['Emission Color']);b_.inputs['Emission Strength'].default_value=emit
    m.use_backface_culling=True;return m
I=bpy.data.images.load('//leon_outfit.png' if 0 else __import__('os').path.abspath('leon_outfit.png'));I.pack()
MO=texmat('mat_outfit',I);MG=texmat('mat_glow',I,1.0);MH=texmat('mat_hair',I);MD=texmat('mat_gold',I,0,.45)
CLS={k:(1 if k in('glow','glow2') else 2 if k in('hair','hair2') else 3 if k in('gold','gold2') else 0) for k in KEYS}
for n,o in objs.items():
    me=o.data;mi=np.zeros(len(me.polygons),int);me.polygons.foreach_get('material_index',mi);cl=np.array([CLS[k] for k in KEYS])[mi]
    if n in('Cuff','Buckle'):cl[mi==KEYS.index('edge')]=3
    me.materials.clear()
    for q in (MO,MG,MH,MD):me.materials.append(q)
    me.polygons.foreach_set('material_index',cl)
# join into the wardrobe groups
fin={}
for g_ in dict.fromkeys(GROUP.values()):
    L=[objs[n] for n in objs if GROUP[n]==g_]
    for q in bpy.context.selected_objects:q.select_set(False)
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1:bpy.ops.object.join()
    o=L[0];o.name=o.data.name=g_;o.data.attributes.remove(o.data.attributes['part']);bpy.ops.object.material_slot_remove_unused();fin[g_]=o
    o.parent=arm;md=o.modifiers.new('Armature','ARMATURE');md.object=arm
# head: a little sterner at rest, like the drawing (part of his own expressions mixed into the rest shape)
MIXK={'Fcl_BRW_Angry':.40,'Fcl_EYE_Angry':.30}
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        K=o.data.shape_keys.key_blocks;n=len(o.data.vertices);g0=np.zeros(n*3);K[0].data.foreach_get('co',g0);d=np.zeros(n*3)
        for k_,w in MIXK.items():
            q=np.zeros(n*3);K[k_].data.foreach_get('co',q);d+=w*(q-g0)
        for k_ in K:
            q=np.zeros(n*3);k_.data.foreach_get('co',q)
            soft=1.0 if ('EYE_Close' not in k_.name and 'EYE_Joy' not in k_.name and 'ALL_Joy' not in k_.name) else 0.0
            k_.data.foreach_set('co',q+d*soft);k_.value=0
        o.data.vertices.foreach_set('co',g0+d)
face.run(bpy.data.objects['head'],bpy.data.objects['Eyelashes'],bpy.data.objects['Eyebrows'],OFF,EAR)
for o in fin.values():o.data.name=o.name
for o in bpy.data.objects:
    if o.type=='MESH':
        cn=None if o.data.shape_keys else 1;bm=bmesh.new();bm.from_mesh(o.data);L=[v for v in bm.verts if not v.link_faces]
        if L:bmesh.ops.delete(bm,geom=L,context='VERTS');bm.to_mesh(o.data)
        bm.free()
bpy.data.objects['head'].name='Head'
for m in mats.values():bpy.data.materials.remove(m)
nf=0;rep={}
for o in bpy.data.objects:
    if o.type=='MESH':
        me=o.data;me.calc_loop_triangles();q=sum(len(p.vertices)==4 for p in me.polygons);rep[o.name]=dict(faces=len(me.polygons),quads=q,tris=len(me.loop_triangles),materials=[m.name for m in me.materials]);nf+=len(me.polygons)
rep['total']=dict(faces=nf,quads=sum(r['quads'] for r in rep.values()),tris=sum(r['tris'] for r in rep.values()));json.dump(rep,open('report.json','w'),indent=1)
for k_,v in rep.items():print(k_,v)
bpy.ops.wm.save_as_mainfile(filepath='work/leon/e5/Leon.blend',compress=True)
im2=cv2.resize(im8[::-1,:,::-1],(2048,2048),interpolation=cv2.INTER_AREA);cv2.imwrite('leon_outfit_2048.png',im2);I2=bpy.data.images.load(__import__('os').path.abspath('leon_outfit_2048.png'))
for m in (MO,MG,MH,MD):
    for n_ in m.node_tree.nodes:
        if n_.type=='TEX_IMAGE':n_.image=I2
bpy.ops.export_scene.gltf(filepath='work/leon/e5/Leon.glb',export_format='GLB',export_yup=True,export_normals=True,export_tangents=False,export_skins=True,export_morph=True,export_morph_normal=False,export_apply=False,export_animation_mode='ACTIONS',export_image_format='AUTO')
