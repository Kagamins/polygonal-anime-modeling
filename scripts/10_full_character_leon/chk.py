# polygonal-anime-modeling / scripts/10_full_character_leon/chk.py
# Origin: Leon C-E, 22-23 Dec 2026. Scene audit, rest pose and clip count against the old body, stretch over ten clips.
# Paths under work/leon are from the build machine: change them.
import bpy,bmesh,numpy as np,json
bpy.ops.wm.open_mainfile(filepath='Leon.blend')
import audit_astra
try:audit_astra.audit('audit.json')
except ValueError as e:print(e)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');names=[b.name for b in arm.data.bones]
bpy.ops.wm.open_mainfile(filepath='project/models/leon_hand_built_face/leon_poly_parts.blend')
a0=next(o for o in bpy.data.objects if o.type=='ARMATURE');r0={b.name:np.array(b.matrix_local) for b in a0.data.bones};n0=len(bpy.data.actions)
bpy.ops.wm.open_mainfile(filepath='Leon.blend');arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');r1={b.name:np.array(b.matrix_local) for b in arm.data.bones}
core=[k for k in r0 if not k.startswith('Acc_')];print('core bones',len(core),'missing',[k for k in core if k not in r1],'rest diff',max(abs(r0[k]-r1[k]).max() for k in core),'clips',n0,len(bpy.data.actions),'bones',len(r1),'new chains',sum(k.endswith('_0') and k.startswith('Acc') for k in r1))
# hands: one closed piece each?
o=bpy.data.objects['Hands'];bm=bmesh.new();bm.from_mesh(o.data);seen=set();cs=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=0
    while st:
        x=st.pop();c+=1
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    cs.append(c)
print('hand pieces',cs,'open edges',sum(e.is_boundary for e in bm.edges),'nonmanifold',sum(len(e.link_faces)>2 for e in bm.edges))
# stretch over clips, thigh/hip/knee suit and fingers
o=bpy.data.objects['Body'];sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
res={}
for on in ('Body','Hands','Coat_Skirt'):
    o=bpy.data.objects[on];E=np.array([e.vertices[:] for e in o.data.edges]);V0=np.array([v.co[:] for v in o.data.vertices]);L0=np.linalg.norm(V0[E[:,0]]-V0[E[:,1]],axis=1);sel=np.ones(len(E),bool)
    if on=='Body':sel=(V0[E].mean(1)[:,2]<1.12)&(V0[E].mean(1)[:,2]>.56)
    lo=hi=tot=0;worst=(0,)
    for c in ('idle_loop_fit','walk_loop_fit','sprint_loop_fit','crouch_idle_loop_fit','sword_regular_a_fit','sword_heavy_combo_fit','punch_cross_fit','sitting_idle_loop_fit','roll_fit','idle_foldarms_loop_fit'):
        act=bpy.data.actions[c];arm.animation_data_create();arm.animation_data.action=act
        if act.slots:arm.animation_data.action_slot=act.slots[0]
        f0,f1=act.frame_range
        for k in range(5):
            sc.frame_set(int(f0+(f1-f0)*k/5));dg.update();ev=o.evaluated_get(dg);V=np.zeros(len(V0)*3);ev.data.vertices.foreach_get('co',V);V=V.reshape(-1,3);r=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)/L0
            w=L0*sel;lo+=(w*(r<.5)).sum();hi+=(w*(r>1.5)).sum();tot+=w.sum();q=np.where(sel&(L0>.004),r,0);
            if q.max()>worst[0]:worst=(q.max(),c,k)
    res[on]=(round(100*lo/tot,2),round(100*hi/tot,2),worst)
print('stretch: % under half, % over 1.5x, worst',res)
