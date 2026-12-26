# polygonal-anime-modeling / scripts/00_common/jiggle_bones.py
# What: add_jiggle(arm, obs) adds the soft-part bones and shares the weights. Read by 08_outfits/finish_*.py, which define the names it uses.

def add_jiggle(arm,obs):
    """four bones that no clip moves: two on the chest, two on the pelvis, each with a tip bone, named the way the game names chains it swings by itself (Acc_Bust_1.._0 / _tip, Acc_Seat_..). The middle of each form hangs on its bone, its edge stays on the body"""
    import forms; from mathutils import Vector
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); eb=arm.data.edit_bones; inv=arm.matrix_world.inverted()
    for b,(h,t,par) in forms.BONES.items():
        for sg,sx in ((1,'_l'),(-1,'_r')):
            nm=forms.NAMES[b[:-2]+sx]+'_0'; e=eb.new(nm); e.head=inv@Vector((h[0]*sg,h[1],h[2])); e.tail=inv@Vector((t[0]*sg,t[1],t[2])); e.parent=eb[par]; e.use_connect=False
            q=eb.new(nm[:-2]+'_tip'); d=Vector(t)-Vector(h); q.head=e.tail; q.tail=inv@Vector(((t[0]+d[0]*.2)*sg,t[1]+d[1]*.2,t[2]+d[2]*.2)); q.parent=e; q.use_connect=True
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in obs:
        me=ob.data; P=np.array([v.co[:] for v in me.vertices]); J=forms.jiggle(P); tot=sum(J.values()); ix=np.nonzero(tot>.02)[0]; gi={g.index:g for g in ob.vertex_groups}
        for i in ix:
            v=me.vertices[int(i)]; k=1-min(tot[i],.95)
            for g in v.groups: gi[g.group].add([int(i)],g.weight*k,'REPLACE')
        for b,w in J.items():
            g=ob.vertex_groups.get(forms.NAMES[b]+'_0') or ob.vertex_groups.new(name=forms.NAMES[b]+'_0')
            for i in ix:
                if w[i]>.01: g.add([int(i)],float(min(w[i],.95)),'REPLACE')
        gi={g.index:g for g in ob.vertex_groups}; many=0
        for i in ix:                                   # at most four bones a point
            v=me.vertices[int(i)]; q=sorted(((g.weight,g.group) for g in v.groups),reverse=True)
            for w_,gg in q[4:]: gi[gg].remove([int(i)]); many+=1
            s_=sum(w_ for w_,_ in q[:4])
            for w_,gg in q[:4]: gi[gg].add([int(i)],w_/s_,'REPLACE')
        print('JIGGLE',ob.name,len(ix),'points on the jiggle bones, heaviest %.2f'%max(float(w.max()) for w in J.values()),'| dropped a fifth bone on',many)
def split_eyes(arm,coll):
    """iris and pupil leave the head mesh and become objects of their own (`Irises`, `Pupils`), like brows and lashes. Both keep every expression of the head,
    and get keys of their own: the eyes can look round and the pupils can narrow or widen without touching the face"""
    import math
    head=bpy.data.objects['part_body']; me=head.data; mi=[m.name for m in me.materials].index('mat_eyes'); bm=bmesh.new(); bm.from_mesh(me); uv=bm.loops.layers.uv[0]; seen=set(); idx=set()
    for f in bm.faces:
        if f.material_index!=mi or f in seen: continue
        st=[f]; seen.add(f); c=[]
        while st:
            g=st.pop(); c.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen and h.material_index==mi: seen.add(h); st.append(h)
        U=np.array([l[uv].uv[:] for g in c for l in g.loops])
        if len(c)>=100 and U[:,0].min()>.5 and U[:,1].min()>.5: idx|={g.index for g in c}
    bm.free(); assert len(idx)==320,len(idx)
    ob=head.copy(); ob.data=me.copy(); ob.name='Irises'; ob.data.name='Irises'; coll.objects.link(ob)
    for o,keep in ((ob,True),(head,False)):
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if (f.index in idx)!=keep],context='FACES'); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); b.to_mesh(o.data); b.free(); o.data.update()
    m2=ob.data; mat=bpy.data.materials['mat_eyes'].copy(); mat.name='mat_iris'; m2.polygons.foreach_set('material_index',[0]*len(m2.polygons)); m2.materials.clear(); m2.materials.append(mat)
    while len(m2.uv_layers)>1: m2.uv_layers.remove(m2.uv_layers[-1])
    # the painted pupil goes out of the iris picture: it is geometry now
    img=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'][0]; W,H=img.size; px=np.array(img.pixels[:],np.float32).reshape(H,W,4); yy,xx=np.mgrid[0:H,0:W]; cx,cy,rx,ry=.75*W,(1-243/1024)*H,57/1024*W,79/1024*H
    ring=px[int(cy),int(cx+66/1024*W)].copy(); k=np.clip((1-np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2))*14,0,1)[...,None]; hl=(px[...,:3].min(axis=2)>.82)[...,None]; px[...,:3]=np.where(hl,px[...,:3],px[...,:3]*(1-k)+ring[:3]*k); img.pixels.foreach_set(px.ravel()); img.update(); img.pack()
    co=np.array([v.co[:] for v in m2.vertices]); kb=m2.shape_keys.key_blocks; K={k.name:np.array([d.co[:] for d in k.data])-co for k in kb[1:]}; ul=m2.uv_layers[0].data
    tris=[]
    for p in m2.polygons:
        vs=list(p.vertices); us=[np.array(ul[l].uv[:]) for l in p.loop_indices]
        for i in range(1,len(vs)-1): tris.append(((vs[0],vs[i],vs[i+1]),(us[0],us[i],us[i+1])))
    def lift(q,T):
        best=None
        for vs,us in T:
            a,b,c=us; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(d)<1e-12: continue
            w0=((b[1]-c[1])*(q[0]-c[0])+(c[0]-b[0])*(q[1]-c[1]))/d; w1=((c[1]-a[1])*(q[0]-c[0])+(a[0]-c[0])*(q[1]-c[1]))/d; w=np.array([w0,w1,1-w0-w1]); e=-min(w.min(),0)
            if best is None or e<best[0]: best=(e,vs,w)
            if e==0: break
        return best[1],best[2]
    PV=[]; PF=[]; PB=[]; cen={}; N=18; uc,vc,ru,rv=.75,1-243/1024,55/1024,77/1024
    for sg in (1,-1):
        T=[t for t in tris if co[t[0][0]][0]*sg>0]; nn=np.zeros(3)
        for vs,_ in T: nn+=np.cross(co[vs[1]]-co[vs[0]],co[vs[2]]-co[vs[0]])
        nn/=np.linalg.norm(nn); nn*=-1 if nn[1]>0 else 1; base=len(PV); q=[(uc,vc)]+[(uc+ru*math.cos(2*math.pi*i/N),vc+rv*math.sin(2*math.pi*i/N)) for i in range(N)]+[(uc+ru*.5*math.cos(2*math.pi*(i+.5)/N),vc+rv*.5*math.sin(2*math.pi*(i+.5)/N)) for i in range(N)]
        for u in q: vs,w=lift(u,T); PV.append(co[list(vs)].T@w+nn*.0005); PB.append((vs,w))
        P=np.array(PV[base:]); fs=[[base+1+N+i,base+1+N+(i+1)%N,base] for i in range(N)]+[[base+1+i,base+1+(i+1)%N,base+1+N+i] for i in range(N)]+[[base+1+(i+1)%N,base+1+N+(i+1)%N,base+1+N+i] for i in range(N)]
        a,b,c=[np.array(PV[i]) for i in fs[N]]
        if np.cross(b-a,c-a)@nn<0: fs=[f[::-1] for f in fs]
        PF+=fs; cen[sg]=(base,base+len(q),np.array(PV[base]),nn)
    PV=np.array(PV); pm=bpy.data.meshes.new('Pupils'); pm.from_pydata(PV.tolist(),[],PF); po=bpy.data.objects.new('Pupils',pm); coll.objects.link(po); mp=bpy.data.materials.new('mat_pupil'); mp.use_nodes=True; bs=mp.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(.012,.006,.005,1); bs.inputs['Roughness'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0; pm.materials.append(mp)
    for p in pm.polygons: p.use_smooth=True
    pm.uv_layers.new(name='UVMap'); g=po.vertex_groups.new(name='head'); g.add(list(range(len(PV))),1.0,'REPLACE'); po.parent=arm; md=po.modifiers.new('Armature','ARMATURE'); md.object=arm
    po.shape_key_add(name='Basis',from_mix=False)
    for name,d in K.items():
        k=po.shape_key_add(name=name,from_mix=False); dd=np.array([d[list(vs)].T@w for vs,w in PB]); k.data.foreach_set('co',(PV+dd).ravel()); k.value=0
    look={'Eye_Look_Left':(.0040,.0,.0),'Eye_Look_Right':(-.0040,.0,.0),'Eye_Look_Up':(0,.0,.0032),'Eye_Look_Down':(0,.0,-.0034)}
    for name,d in look.items():
        for o_,P_ in ((ob,co),(po,PV)):
            dd=np.tile(np.array(d),(len(P_),1)); dd[:,1]=np.abs(dd[:,0])*.22*np.sign(P_[:,0]*dd[:,0])          # looking outward, the eye turns back a little with the head's curve
            k=o_.shape_key_add(name=name,from_mix=False); k.data.foreach_set('co',(P_+dd).ravel()); k.value=0
    for name,s_ in (('Pupil_Small',.60),('Pupil_Wide',1.42)):
        Q=PV.copy()
        for sg,(a,b,c0,nn) in cen.items(): Q[a:b]=c0+(PV[a:b]-c0)*s_
        k=po.shape_key_add(name=name,from_mix=False); k.data.foreach_set('co',Q.ravel()); k.value=0
    ob.hide_render=False; ob.hide_viewport=False; ob.hide_set(False) if ob.name in bpy.context.view_layer.objects else None      # the head may be hidden for a bake when this runs: its copy must not stay so
    pm.update(); return ob,po
