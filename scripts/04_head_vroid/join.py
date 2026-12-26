# polygonal-anime-modeling / scripts/04_head_vroid/join.py
# Origin: cast (original file cast/join.py).
# What: Joins in-game body, hair and accessories with the new head.
# Local imports: cfgs, land, refs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast, work/cast/out/
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P join.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""in-game body, hair and headphones + the VRoid head in Vicky's paint -> mix.blend"""
from refs import X as _R; import os; RXs=_R[os.environ['CH']]
import bpy,bmesh,numpy as np,sys,os
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import *
from scipy.spatial import cKDTree
from cfgs import D as DD
bpy.ops.wm.open_mainfile(filepath=SRC); arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; b=bpy.data.objects['part_body']; me=b.data
for o in list(bpy.data.objects):
    if o not in (arm,b): bpy.data.objects.remove(o)
pid=np.array([round(me.uv_layers[1].data[p.loop_start].uv.x) if len(me.uv_layers)>1 else 0 for p in me.polygons]); gn=[g.name for g in b.vertex_groups]
sv=sorted({v for p,k in zip(me.polygons,facemask(me,pid)|((pid==c['fid']) if 'split' in c else False)) if k and abs(p.center.z-CHIN)<.15 for v in p.vertices}); RP=np.array([me.vertices[v].co[:] for v in sv]); RW=[{gn[g.group]:g.weight for g in me.vertices[v].groups if g.weight>1e-3} for v in sv]
if c.get('clean'):
    import cv2; FM1=facemask(me,pid); im=[q.image for m_ in me.materials for q in m_.node_tree.nodes if q.type=='TEX_IMAGE' and q.outputs[0].links and 'olor' in q.outputs[0].links[0].to_socket.name][0]; w,hh=im.size; px=PX(im).reshape(hh,w,-1); M=np.zeros((hh,w),np.uint8); uv=me.uv_layers[0].data
    M0=M
    for G_,z0_,z1_,x0_,x1_,y1_ in [(tuple(q)+(0,9,9)[len(q)-3:]) if isinstance(q,tuple) else (q,)+tuple(c.get('cleanz',(-9,9)))+(0,9,9) for q in (c['clean'] if isinstance(c['clean'][0],(list,tuple)) else [c['clean']])]:
      M=M0*0
      for p,k in zip(me.polygons,pid):
        if k in G_ and not FM1[p.index] and z0_<p.center.z<z1_ and x0_<=abs(p.center.x-X0)<x1_ and p.center.y<y1_ and abs(p.center.x-X0)<c.get('cleanx',9) and p.center.y>Y0+c.get('cleany',-9): cv2.fillPoly(M,[np.array([(uv[l].uv[0]*w,uv[l].uv[1]*hh) for l in p.loop_indices]).round().astype(np.int32)],1)
      rgb=px[...,:3]; hm=np.median(rgb[M>0],0); ch=lambda q:q/(q.sum(-1,keepdims=True)+.15); dirt=(np.abs(ch(rgb)-ch(hm)).sum(-1)>c.get('dirt',.10))&(rgb[...,0]/(rgb[...,2]+.02)>c.get('warm',1.35)*hm[0]/(hm[2]+.02))&(M>0); lu_=rgb.mean(-1)
      if 'any' in c: dirt=(M>0)&((np.abs(ch(rgb)-ch(hm)).sum(-1)>c['any'])|(lu_>1.75*hm.mean())|(lu_<c.get('dark',.42)*hm.mean()))
      if c.get('skinclean'): tn=np.load(DD+'hair.npz')['tone']; dirt=(M>0)&(np.abs(ch(rgb)-ch(tn)).sum(-1)<.085)&(lu_>.45*tn.mean())
      dirt=dirt|((M>0)&(np.abs(ch(rgb)-ch(hm)).sum(-1)>c.get('also',9))); dirt=cv2.dilate(dirt.astype(np.uint8),np.ones((5,5),np.uint8))&M; ok=((M>0)&(dirt==0)).astype(np.uint8); _,lab=cv2.distanceTransformWithLabels(1-ok,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); yy,xx=np.nonzero(ok); lut=np.zeros((lab.max()+1,2),int); lut[lab[yy,xx]]=np.stack([yy,xx],1); nr_=lut[lab]; rgb[dirt>0]=rgb[nr_[...,0],nr_[...,1]][dirt>0]; px[...,:3]=rgb; print('hair colour',hm.round(2),'skin smudges repainted, texels',int(dirt.sum()),'of',int(M.sum()));
    im2=bpy.data.images.new('body_clean',w,hh); im2.pixels.foreach_set(px.ravel()); im2.filepath_raw=DD+'body.jpg'; im2.file_format='JPEG'; im2.save(quality=95); im2=bpy.data.images.load(DD+'body.jpg'); im2.name='body_basecolor'; im2.pack()
    for m_ in me.materials:
        for q in m_.node_tree.nodes:
            if q.type=='TEX_IMAGE' and q.image==im: q.image=im2
if me.shape_keys:
    kb=b.data.shape_keys.key_blocks; b.shape_key_clear()
nw=np.load(DD+'hair.npz'); W2=nw['v']; CN=np.array([x.vector[:] for x in me.corner_normals]); moved=np.zeros(len(me.vertices),bool); moved[nw['ids']]=np.linalg.norm(W2[nw['ids']]-np.array([v.co[:] for v in me.vertices])[nw['ids']],axis=1)>2e-4
me.vertices.foreach_set('co',W2.ravel().astype(np.float32)); me.update()
FM=facemask(me,pid); bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i,k in enumerate(FM) if k],context='FACES'); bm.to_mesh(me); bm.free(); print('body tris left',sum(len(p.vertices)-2 for p in me.polygons),'hair points moved',moved.sum(),'custom normals kept',me.has_custom_normals)
with bpy.data.libraries.load(DD+'painted.blend') as (s,d): d.objects=['SM_Vicky_Head']
h=bpy.data.objects['SM_Vicky_Head']; arm.users_collection[0].objects.link(h); hm=h.data; N=len(hm.vertices); sf=[a.value for a in hm.attributes['suit'].data]; suit={v for p in hm.polygons if sf[p.index] for v in p.vertices}; skin={v for p in hm.polygons if not sf[p.index] for v in p.vertices}; hm.attributes.remove(hm.attributes['suit'])
SH=np.load(DD+'shape.npz')['K']; TK=np.load(DD+'hair.npz')['tuck']
for i_,k in enumerate(hm.shape_keys.key_blocks): k.data.foreach_set('co',to_v(SH[i_]+TK).ravel())
lb=[a.value for a in hm.attributes['lb'].data]; hm.attributes.remove(hm.attributes['lb'])
a=np.empty(N*3); hm.shape_keys.key_blocks[0].data.foreach_get('co',a); hm.vertices.foreach_set('co',a); hm.update()
T=cKDTree(RP); W={}
for v in hm.vertices:
    w={'head':1.} if v.index not in suit or v.index in skin else {}
    if not w:
        dd,ii=T.query(v.co[:],4); dd=1/(dd+1e-4); dd/=dd.sum(); [w.__setitem__(a,w.get(a,0)+x*k) for i,k in zip(ii,dd) for a,x in RW[i].items()]; w=dict(sorted(w.items(),key=lambda t:-t[1])[:4]); s=sum(w.values()); w={a:x/s for a,x in w.items()}
    for a,x in w.items(): W.setdefault(a,[]).append((v.index,x))
print('neck bones',{a:len(l) for a,l in W.items()}); assert all(a in arm.data.bones for a in W)
for a,l in W.items(): g=h.vertex_groups.new(name=a); [g.add([i],x,'REPLACE') for i,x in l]
bm=bmesh.new(); bm.from_mesh(hm); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i,q in enumerate(lb) if q],context='FACES'); bm.to_mesh(hm); bm.free()
if RXs.get('softlight',1):      # light falls on a smoothed version of the face, so nose and lips throw no blotches
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    from land import feat as _ft; _NZ=_ft(n,to_s,X0)['nose']
    sv=np.unique([v for p in hm.polygons if hm.materials[p.material_index].name=='mat_face' for v in p.vertices]); P_=np.array([hm.vertices[v].co[:] for v in sv]); N_=np.array([hm.vertices[v].normal[:] for v in sv]); NA=np.array([v.normal[:] for v in hm.vertices]); T_=cKDTree(P_); sg=.016*K; PS=to_s(P_); fr=(1-RXs.get('nose_own',.42)*np.exp(-(PS[:,0]/.0085)**2-((PS[:,2]-_NZ)/.011)**2))*np.clip((.020-PS[:,1])/.030,0,1)*np.clip((PS[:,2]-1.452)/.012,0,1)
    M_=np.zeros_like(N_)
    for i,nb_ in enumerate(T_.query_ball_point(P_,sg*2.2)): nb_=np.array(nb_); w_=np.exp(-(np.linalg.norm(P_[nb_]-P_[i],axis=1)/sg)**2)*np.clip(N_[nb_]@np.array((0,-1.,0))+.35,.02,1); M_[i]=w_@N_[nb_]
    M_/=np.linalg.norm(M_,axis=1,keepdims=True); R_=N_*(1-fr[:,None])+M_*fr[:,None]; R_/=np.linalg.norm(R_,axis=1,keepdims=True)
    # closed lids: the skin rolled up under the brow gets the light of a plain round head, or it shows as a dark patch in a blink
    _F=_ft(n,to_s,X0); BL_=np.stack([PS[:,0]*.80,-np.full(len(PS),.085),(PS[:,2]-_F['eye'])*.45],1); BL_/=np.linalg.norm(BL_,axis=1,keepdims=True); we_=.94*np.exp(-(np.maximum(np.abs(np.abs(PS[:,0])-_F['h']-.004)-.012,0)/.017)**2-(np.maximum(np.abs(PS[:,2]-_F['eye']-.009)-.010,0)/.011)**2)*(PS[:,1]<.012); R_=R_*(1-we_[:,None])+BL_*we_[:,None]; NA[sv]=R_/np.linalg.norm(R_,axis=1,keepdims=True); hm.polygons.foreach_set('use_smooth',[True]*len(hm.polygons)); hm.normals_split_custom_set_from_vertices(NA.tolist()); print('soft light normals on',len(sv),'points')
# eyebrows, eyelashes and mouth line: own objects, own materials, all expressions, weighted to the head bone
SZ=np.load(DD+'shape.npz'); from refs import X as RX
def swatch(nm_,col):
    m_=bpy.data.materials.new(nm_); m_.use_nodes=True; nt=m_.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0; im_=bpy.data.images.new(n+'_'+nm_[4:],16,16); im_.pixels.foreach_set(np.tile(np.array([*col,1.],np.float32),256)); im_.filepath_raw='work/cast/out/'+n+'_'+nm_[4:]+'.png'; im_.file_format='PNG'; im_.save(); im_=bpy.data.images.load(im_.filepath_raw); im_.name=n+'_'+nm_[4:]; im_.pack(); tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=im_; nt.links.new(tx.outputs[0],bs.inputs['Base Color']); return m_
def piece(nm_,KV,FV,mats_,mi=None):
    me_=bpy.data.meshes.new(nm_); P0=to_v(KV[0]); me_.from_pydata(P0.tolist(),[],[list(map(int,q)) for q in FV]); ob=bpy.data.objects.new(nm_,me_); arm.users_collection[0].objects.link(ob); [me_.materials.append(x) for x in mats_]; me_.polygons.foreach_set('use_smooth',[True]*len(FV))
    if mi is not None: me_.polygons.foreach_set('material_index',[int(q) for q in mi])
    uu=me_.uv_layers.new(name='UVMap').data; lo_,hi_=P0.min(0),P0.max(0)
    for l_ in me_.loops: q=P0[l_.vertex_index]; uu[l_.index].uv=((q[0]-lo_[0])/(hi_[0]-lo_[0]),(q[2]-lo_[2])/(hi_[2]-lo_[2]))
    ob.shape_key_add(name='Basis')
    for s_,kv in zip(SZ['names'][1:],KV[1:]): sk_=ob.shape_key_add(name=str(s_),from_mix=False); sk_.data.foreach_set('co',to_v(kv).ravel()); sk_.value=0
    gr=ob.vertex_groups.new(name='head'); gr.add(list(range(len(me_.vertices))),1.,'REPLACE'); ob.parent=arm; ob.modifiers.new('Armature','ARMATURE').object=arm; return ob
piece('Eyebrows',SZ['BK'],SZ['BF'],[swatch('mat_brow',c['brow'])]); piece('Eyelashes',SZ['LK'],SZ['LF'],[swatch('mat_lash',(.062,.040,.052)),swatch('mat_lidline',tuple(np.clip(np.array(c.get('tone',(.95,.78,.68)))*(.62,.50,.50),0,1)))],SZ['LM']); piece('Mouth_Line',SZ['MK'],SZ['MF'],[swatch('mat_mouthline',(.270,.085,.095))])
h.parent=arm; h.modifiers.new('Armature','ARMATURE').object=arm; [setattr(m,'object',arm) for m in b.modifiers if m.type=='ARMATURE']
for a in bpy.data.actions: a.use_fake_user=True
print('clips',len(bpy.data.actions)); bpy.ops.wm.save_as_mainfile(filepath=DD+'mix.blend')
