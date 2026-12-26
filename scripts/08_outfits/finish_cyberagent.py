# polygonal-anime-modeling / scripts/08_outfits/finish_cyberagent.py
# Origin: Cyber Agent (original file ca/fin_ca.py).
# What: Finish: replaces old hair/coat chains and their clip keys, builds objects, atlas, checks, glTF.
# Local imports: cyber, paint_ca, parts, pickle (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/ca/tripo_cyberagent.glb
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P finish_cyberagent.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Cyber Agent: builds every object on her own armature (taken from her model in the game with its clips), one atlas painted by place, checks, glTF"""
import bpy,bmesh,sys,os,math,json,re,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(HERE)
import outfit_coat_cyberagent as cyber,forms,smeasure as sm,hair_bob as hs
from parts import BN,bi,J
GAME=os.environ.get('GAME','work/ca/tripo_cyberagent.glb'); OUT='out'; SIZE=int(os.environ.get('SIZE',2048)); SPP=int(os.environ.get('SPP',12)); HEADPART=22
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','00_common','jiggle_bones.py')).read(); a=src.index('def add_jiggle(arm,obs):'); b=len(src); exec(src[a:b])      # add_jiggle and split_eyes, as written for Solia: they read forms.py from this folder
lin=lambda c:tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in c)+(1,)
KIND=dict(body=(.36,.20,.62),chest=(.86,.30,.80),yoke=(.10,.09,.12),armor=(.88,.88,.92),metal=(.60,.61,.66),orb=(.95,.35,.65),boot=(.86,.30,.80),heel=(.92,.92,.95),hand=(.86,.30,.80),trim=(.92,.92,.95),coat=(.50,.25,.75),lining=(.30,.15,.48),cuff=(.86,.30,.80),pad=(.86,.30,.80),ear=(.86,.30,.80))
SKIN=(.992,.855,.790); RED=(.78,.08,.11); BLK=(.08,.08,.095); WHT=(.93,.93,.95)
def act(objs): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]
def obj(name,plist,arm,coll,mt):
    V=[];F=[];K=[];W=[];SM=[];WD=[];o=0
    for p in plist:
        for sx in ((1,-1) if p['mirror'] else (1,)):
            V.append(p['V']*(sx,1,1)); F+=[[i+o for i in (f if sx>0 else f[::-1])] for f in p['F']]; K+=(p['kinds'] if 'kinds' in p else [p['kind']]*len(p['F']))
            if p['W'] is None: WD.append((o,p['wdict'])); w=np.zeros((len(p['V']),len(BN)),np.float32)
            else: w=p['W'].copy()
            o+=len(p['V'])
            if sx<0:
                w2=np.zeros_like(w)
                for b,i in bi.items(): j=bi.get(b[:-2]+'_r' if b.endswith('_l') else b[:-2]+'_l' if b.endswith('_r') else b,i); w2[:,j]=w[:,i]
                w=w2
            W.append(w)
    V=np.concatenate(V); W=np.concatenate(W); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F); ob=bpy.data.objects.new(name,me); coll.objects.link(ob); kinds=list(dict.fromkeys(K))
    for k in kinds: me.materials.append(mt[k])
    me.polygons.foreach_set('material_index',[kinds.index(k) for k in K]); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.uv_layers.new(name='UVMap')
    for b,i in bi.items():
        ix=np.nonzero(W[:,i]>.002)[0]
        if len(ix):
            g=ob.vertex_groups.new(name=b)
            for v in ix: g.add([int(v)],float(W[v,i]),'REPLACE')
    for o_,wd in WD:
        for b_,d in wd.items():
            g=ob.vertex_groups.get(b_) or ob.vertex_groups.new(name=b_)
            for v,w_ in d.items(): g.add([int(v)+o_],float(w_),'ADD')
    # weld what coincides (mirror seams, shared rims), then make the faces of each piece agree
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(me); bm.free(); me.validate(); me.update()
    ob.parent=arm; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm; return ob
def make_chains(arm,chains,parent):
    from mathutils import Vector
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); eb=arm.data.edit_bones; inv=arm.matrix_world.inverted()
    for base,pts in chains.items():
        par=eb[parent]
        for i in range(len(pts)-1):
            e=eb.new('%s_%s'%(base,'tip' if i==len(pts)-2 else i)); e.head=inv@Vector(tuple(pts[i])); e.tail=inv@Vector(tuple(pts[i+1])); e.parent=par; e.use_connect=i>0; par=e
    bpy.ops.object.mode_set(mode='OBJECT')
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=GAME)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; coll=arm.users_collection[0]
    for n in ('part_body','Icosphere','Face_Details'):
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    head=bpy.data.objects['Face_Head']; head.name='part_body'; head.data.name='part_body'
    # the old coat chains go: the new coat brings its own, and so does the new hair
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); eb=arm.data.edit_bones; old=[e for e in eb if e.name.startswith(('Acc_Coat_','Acc_Hair_'))]; print('CHAINS old bones removed',len(old))
    for e in old: eb.remove(e)
    bpy.ops.object.mode_set(mode='OBJECT')
    nfc=0
    for act in bpy.data.actions:
        try: curves=list(act.fcurves); src=act
        except Exception: curves=[c for l in act.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
        for c in curves:
            if 'Acc_Coat_' in c.data_path or 'Acc_Hair_' in c.data_path:
                try:
                    try: act.fcurves.remove(c)
                    except Exception:
                        for l in act.layers:
                            for st in l.strips:
                                for cb in st.channelbags:
                                    if c in list(cb.fcurves): cb.fcurves.remove(c)
                    nfc+=1
                except Exception as e: pass
    print('CHAINS old keys removed from the clips',nfc)
    for o in bpy.data.objects:
        if o.type=='MESH':
            for gname in [g.name for g in o.vertex_groups if g.name.startswith(('Acc_Coat_','Acc_Hair_'))]: o.vertex_groups.remove(o.vertex_groups[gname])
    mt={}
    for k,c in KIND.items(): m=bpy.data.materials.new('k_'+k); m.use_nodes=True; bs=m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=lin(c); bs.inputs['Roughness'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0; mt[k]=m
    P=cyber.build(); obs={}
    ch=[p for p in P if 'chains' in p][0]['chains']; make_chains(arm,ch,'pelvis'); print('COAT chains',len(ch),'bones',sum(len(v)-1 for v in ch.values()))
    global HAIR; HAIR=hs.build(); make_chains(arm,HAIR['chains'],'head'); print('HAIR chains',len(HAIR['chains']),'bones',sum(len(v)-1 for v in HAIR['chains'].values()))
    obs['SM_CyberAgent_Body']=obj('SM_CyberAgent_Body',[p for p in P if p['kind']=='body'],arm,coll,mt)
    obs['SM_CyberAgent_Hands']=obj('SM_CyberAgent_Hands',[p for p in P if p['kind']=='hand'],arm,coll,mt)
    obs['SM_CyberAgent_Coat']=obj('SM_CyberAgent_Coat',[p for p in P if p['name'] in ('coat_top','coat_skirt','collar','sleeve_cuff','cuff_white','shoulder_pad')],arm,coll,mt)
    obs['SM_CyberAgent_Armor']=obj('SM_CyberAgent_Armor',[p for p in P if p['kind'] not in('body','hand') and p['name'] not in ('coat_top','coat_skirt','collar','sleeve_cuff','cuff_white','shoulder_pad')],arm,coll,mt)
    for ob in obs.values():
        me=ob.data; a=me.color_attributes.new('mask','FLOAT_COLOR','POINT')
        for v in me.vertices: a.data[v.index].color=(0,0,0,1)
    if not os.environ.get('NOJIG'): add_jiggle(arm,[obs['SM_CyberAgent_Body'],obs['SM_CyberAgent_Armor']])
    # the old head keeps its face, eyes and expressions; what the new hair covers at the top goes
    bm=bmesh.new(); bm.from_mesh(head.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(v.co.z for v in f.verts)>1.646],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(head.data); bm.free(); head.data.update()
    return arm,coll,obs,head
def add_hair(arm,coll):
    import pickle
    h=HAIR; hs.texture(OUT+'/ca_hair.png'); V,F,UV,W=h['V'],h['F'],h['UV'],h['W']; me=bpy.data.meshes.new('SM_CyberAgent_Hair'); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]); ob=bpy.data.objects.new('SM_CyberAgent_Hair',me); coll.objects.link(ob)
    m=bpy.data.materials.new('mat_hair'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(OUT+'/ca_hair.png'),check_existing=False); t.image.name='ca_hair'; t.image.pack(); m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); m.use_backface_culling=True; me.materials.append(m)
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth=True
        for k,l in enumerate(p.loop_indices): uv.data[l].uv=UV[p.index][k]
    me.update()
    for b_,d in W.items():
        g=ob.vertex_groups.new(name=b_)
        for v,w in d.items(): g.add([int(v)],float(w),'REPLACE')
    n=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('normal',n); n=n.reshape(-1,3); k=h['nk'][:,None]; n=n*(1-k)+h['nt']*k; n/=np.linalg.norm(n,axis=1,keepdims=True); me.normals_split_custom_set_from_vertices([tuple(x) for x in n])
    ob.parent=arm; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm; return ob
if __name__=='__main__':
    arm,coll,od,head=build(); obs=list(od.values()); sc=bpy.context.scene
    for o in obs: act([o]); m=o.modifiers.new('wn','WEIGHTED_NORMAL'); m.keep_sharp=False; m.weight=80; o.modifiers.move(1,0); bpy.ops.object.modifier_apply(modifier='wn')
    for o,kk in zip(obs,(.80,1.7,.62,1.0)):
        act([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        me=o.data; uv=me.uv_layers[0].data; a3=sum(p.area for p in me.polygons); a2=0
        for p in me.polygons: q=[uv[l].uv for l in p.loop_indices]; a2+=abs(sum(q[i].x*q[(i+1)%len(q)].y-q[(i+1)%len(q)].x*q[i].y for i in range(len(q))))/2
        k=math.sqrt(a3/a2)*kk
        for l in uv: l.uv=(l.uv[0]*k,l.uv[1]*k+obs.index(o)*40)
    act(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.context.tool_settings.use_uv_select_sync=True
    bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',margin_method='FRACTION',margin=.003,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; arm.data.pose_position='REST'
    KN=list(KIND); NM=['k_'+k for k in KN]; others=[o for o in sc.objects if o.type=='MESH' and o not in obs]
    for o in others: o.hide_render=True
    def bake(name,setup,spp):
        im=bpy.data.images.new(name,SIZE,SIZE,float_buffer=True,alpha=True); im.colorspace_settings.name='Non-Color'; undo=[]
        for m in [bpy.data.materials[n] for n in NM]:
            nt=m.node_tree; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; oldl=out.inputs[0].links[0].from_socket; new=[]
            t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t; e=nt.nodes.new('ShaderNodeEmission'); setup(nt,e,m,new); nt.links.new(e.outputs[0],out.inputs[0]); undo.append((nt,out,oldl,[t,e]+new))
        sc.cycles.samples=spp; act(obs); bpy.ops.object.bake(type='EMIT',margin=2,margin_type='EXTEND',use_clear=True)
        for nt,out,oldl,ns in undo: nt.links.new(oldl,out.inputs[0]); [nt.nodes.remove(n) for n in ns]
        a=np.empty(SIZE*SIZE*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(SIZE,SIZE,4)
    def s_pos(nt,e,m,new): g=nt.nodes.new('ShaderNodeNewGeometry'); new.append(g); a=nt.nodes.new('ShaderNodeVectorMath'); a.inputs[1].default_value=(2,2,2); new.append(a); nt.links.new(g.outputs['Position'],a.inputs[0]); nt.links.new(a.outputs[0],e.inputs[0])
    def s_ao(nt,e,m,new): a=nt.nodes.new('ShaderNodeAmbientOcclusion'); a.samples=4; a.inputs['Distance'].default_value=.05; new.append(a); nt.links.new(a.outputs['AO'],e.inputs[0])
    def s_id(nt,e,m,new): e.inputs[0].default_value=(NM.index(m.name)/20,0,0,1)
    def s_mask(nt,e,m,new): a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='mask'; new.append(a); nt.links.new(a.outputs['Color'],e.inputs[0])
    P=bake('pos',s_pos,1)[...,:3]-2; AO=bake('ao',s_ao,SPP)[...,0]; ID=np.rint(bake('id',s_id,1)[...,0]*20).astype(int); MK=bake('mask',s_mask,1)[...,0]
    np.savez_compressed(OUT+'/bake.npz',P=P.astype(np.float32),AO=AO,ID=ID.astype(np.int8),MK=MK)
    fimg=[n.image for n in bpy.data.materials['mat_face'].node_tree.nodes if n.type=='TEX_IMAGE'][0]; fp=np.array(fimg.pixels[:],np.float32).reshape(-1,4)[:,:3]; skin=np.median(fp,axis=0); print('SKIN from the face texture',skin.round(3))
    import paint_cyberagent as paint_ca; img=paint_ca.paint(P,AO,ID,MK,KN,tuple(skin)); cv2.imwrite(OUT+'/ca_basecolor.png',img[::-1,:,::-1])
    tex=bpy.data.images.load(os.path.abspath(OUT+'/ca_basecolor.png'),check_existing=False); tex.name='ca_basecolor'
    mat=bpy.data.materials.new('mat_cyberagent'); mat.use_nodes=True; bs=mat.node_tree.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0; t=mat.node_tree.nodes.new('ShaderNodeTexImage'); t.image=tex; mat.node_tree.links.new(t.outputs[0],bs.inputs['Base Color']); mat.use_backface_culling=True
    for o in obs:
        me=o.data; me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set('material_index',[0]*len(me.polygons)); me.color_attributes.remove(me.color_attributes['mask'])
    for o in others: o.hide_render=False
    hair=add_hair(arm,coll); obs.append(hair); eyes=split_eyes(arm,coll); obs+=list(eyes)
    for o in eyes: print('EYES',o.name,len(o.data.vertices),'points',len(o.data.polygons),'faces',len(o.data.shape_keys.key_blocks)-1,'keys')
    bad=0
    for o in obs:
        bm=bmesh.new(); bm.from_mesh(o.data); dl=bm.verts.layers.deform.active
        nw=sum(1 for v in bm.verts if sum(v[dl].values())<.99); many=max(len([w for w in v[dl].values() if w>0]) for v in bm.verts); nm=sum(len(e.link_faces)>2 for e in bm.edges); za=sum(f.calc_area()<1e-10 for f in bm.faces); lv=sum(not v.link_edges for v in bm.verts); bm.free()
        print(f'CHECK {o.name}: unweighted {nw}, most bones per vertex {many}, edges with >2 faces {nm}, zero-area faces {za}, loose verts {lv}'); bad+=nw+nm+za+lv+(many>4)
    tot=0
    for o in sorted([o for o in sc.objects if o.type=='MESH'],key=lambda o:o.name):
        me=o.data; tr=sum(len(p.vertices)-2 for p in me.polygons); tot+=tr; print('MESH %-18s tris %6d quads %5d verts %5d keys %d mats %s'%(o.name,tr,sum(len(p.vertices)==4 for p in me.polygons),len(me.vertices),len(me.shape_keys.key_blocks)-1 if me.shape_keys else 0,[m.name for m in me.materials]))
    print('TOTAL triangles',tot,'| bones',len(arm.data.bones),'| actions',len(bpy.data.actions),'| problems',bad); tex.pack(); arm.data.pose_position='POSE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT+'/cyber_agent_rebuild.blend'),compress=True)
    allm=[o for o in sc.objects if o.type=='MESH']; act([arm]+allm); arm.select_set(True)
    kw=dict(export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_tangents=False,export_skins=True,export_morph=True,export_morph_normal=False,export_apply=False,export_image_format='AUTO')
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT+'/cyber_agent_rebuild.glb'),export_animations=True,export_animation_mode='ACTIONS',**kw); print('EXPORTED')
