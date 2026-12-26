# polygonal-anime-modeling / scripts/03_cage_transfer/clips.py
# Origin: Cyber Agent (original file ca/clips.py).
# What: Samples the character clips into clips.npz and bones.json.
# Paths to set (relative to the folder you run from): work/ca/tripo_cyberagent.glb
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P clips.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='work/ca/tripo_cyberagent.glb'); arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; B=[b.name for b in arm.data.bones]; R={b:np.array(arm.data.bones[b].matrix_local) for b in B}; D={}
C='idle_loop jog_fwd_loop sprint_loop walk_loop crouch_idle_loop crouch_fwd_loop sitting_idle_loop sword_heavy_combo sword_regular_combo punch_cross jump_start roll fixing_kneeling climbup_1m overhandthrow idle_foldarms_loop'.split()
W=np.array(arm.matrix_world); Wi=np.linalg.inv(W)
for c in C:
    a=bpy.data.actions.get(c+'_fit')
    if a is None: print('missing',c); continue
    arm.animation_data_create(); arm.animation_data.action=a
    try: arm.animation_data.action_slot=a.slots[0]
    except Exception as e: print(e)
    f0,f1=a.frame_range
    for k,f in enumerate(np.linspace(f0,f1,6)[:-1]):
        bpy.context.scene.frame_set(int(f),subframe=float(f%1)); bpy.context.view_layer.update(); D[c+'|%d'%k]=np.array([W@np.array(arm.pose.bones[b].matrix)@np.linalg.inv(R[b])@Wi for b in B])
np.savez('clips.npz',names=np.array(B),**D); print(len(D),'frames; armature matrix',np.round(W,3).tolist())
