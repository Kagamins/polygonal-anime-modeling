# polygonal-anime-modeling / scripts/02_body_cage/clips.py
# Origin: Frame (original file body2/clips.py).
# What: Samples the game clips (16 clips x 5 frames) into clips.npz.
# Paths to set (relative to the folder you run from): project/game/assets/characters/base_female.glb
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P clips.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import bpy,numpy as np
bpy.ops.import_scene.gltf(filepath='project/game/assets/characters/base_female.glb'); arm=bpy.data.objects['Armature']; B=[b.name for b in arm.data.bones]; R={b:np.array(arm.data.bones[b].matrix_local) for b in B}; D={}
C='idle_loop jog_fwd_loop sprint_loop walk_loop crouch_idle_loop crouch_fwd_loop sitting_idle_loop sword_heavy_combo sword_regular_combo punch_cross jump_start roll fixing_kneeling climbup_1m overhandthrow idle_foldarms_loop'.split()
for c in C:
    a=bpy.data.actions[c+'_fit']; arm.animation_data_create(); arm.animation_data.action=a
    try: arm.animation_data.action_slot=a.slots[0]
    except Exception as e: print(e)
    f0,f1=a.frame_range
    for k,f in enumerate(np.linspace(f0,f1,6)[:-1]):
        bpy.context.scene.frame_set(int(f),subframe=float(f%1)); bpy.context.view_layer.update(); D[c+'|%d'%k]=np.array([np.array(arm.pose.bones[b].matrix)@np.linalg.inv(R[b]) for b in B])
np.savez('clips.npz',names=np.array(B),**D); print(len(D),arm.matrix_world)
old=np.load('old.npz')['V']
for z in np.arange(1.28,1.52,.02): q=old[(abs(old[:,2]-z)<.012)&(abs(old[:,0])<.03)]; q2=old[(abs(old[:,2]-z)<.012)&(abs(old[:,0])<.12)]; print('%.2f y %.3f %.3f halfw %.3f'%(z,q[:,1].min(),q[:,1].max(),q2[:,0].max()))
