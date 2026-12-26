# polygonal-anime-modeling / scripts/04_head_vroid/sheet.py
# Origin: cast (original file cast/sheet.py).
# What: Head close-ups front and 3/4.
# Paths to set (relative to the folder you run from): project/game/assets/characters/
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P sheet.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""head close-ups: sheet.py name... -> s_<name>.png (front, 3/4 side by side)"""
import sys,runpy,bpy,json
G='project/game/assets/characters/'
import subprocess
for n in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=G+n+'.glb'); A=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; hb=[b for b in A.data.bones if b.name.lower() in('head','mixamorig:head')] or [b for b in A.data.bones if 'head' in b.name.lower()]; h=A.matrix_world@hb[0].head_local; ms=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Ico')]
    print('INFO',n,'bones',len(A.data.bones),'head',[round(x,3) for x in h],'meshes',[(o.name,len(o.data.polygons),[m.name for m in o.data.materials],len(o.data.shape_keys.key_blocks)-1 if o.data.shape_keys else 0,[u.name for u in o.data.uv_layers]) for o in ms],'images',[(i.name,tuple(i.size)) for i in bpy.data.images],flush=True)
    subprocess.run(['python3','cel.py',G+n+'.glb',f'h_{n}','front,q34','420',f'{h.x:.3f},{h.z+.085:.3f},.40','wide'],capture_output=True)
