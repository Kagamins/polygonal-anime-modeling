# polygonal-anime-modeling / scripts/04_head_vroid/export.py
# Origin: cast (original file cast/export.py).
# What: One mesh like the game bodies, part ids in UV2, shapes and clips.
# Paths to set (relative to the folder you run from): work/cast
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P export.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""one mesh like the game's bodies: part ids kept in the second UV set (the head is part 9), five face shapes + mouths, all clips"""
import bpy,sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import c,D as DD,n as NM
bpy.ops.wm.open_mainfile(filepath=DD+'mix.blend'); b=bpy.data.objects['part_body']; h=bpy.data.objects['SM_Vicky_Head']; arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in (b,h): print('OBJ',o.name,[u.name for u in o.data.uv_layers],[m.name for m in o.data.materials],[k.name for k in (o.data.shape_keys.key_blocks if o.data.shape_keys else [])],[g.name for g in o.vertex_groups][:3],o.parent.name if o.parent else None,[ (m.type,m.object.name) for m in o.modifiers if m.type=='ARMATURE'])
two=len(b.data.uv_layers)>1; h.data.uv_layers[0].name='UVMap'; u=h.data.uv_layers.new(name='UVMap.001') if two else None
for l in (u.data if two else []): l.uv=(float(c['fid']),0.0)
b.data.uv_layers[0].name='UVMap'; [setattr(q,'name','UVMap.001') for q in b.data.uv_layers[1:2]]
for o in (b,h):
    o.data.uv_layers.active_index=0
    for k in (o.data.shape_keys.key_blocks if o.data.shape_keys else []): k.value=0
bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active=b; bpy.ops.object.join(); me=b.data
print('JOINED',len(me.vertices),sum(len(p.vertices)-2 for p in me.polygons),[m.name for m in me.materials],[k.name for k in me.shape_keys.key_blocks],[u.name for u in me.uv_layers],'custom normals',me.has_custom_normals,'mods',[m.type for m in b.modifiers])
pid={}
for p in (me.polygons if two else []): i=round(me.uv_layers[1].data[p.loop_start].uv.x)-1; pid[i]=pid.get(i,0)+1
print('PARTS',sorted(pid.items())[:12],len(pid))
assert len(bpy.data.actions)==84
for o in bpy.data.objects:
    if o.type=='ARMATURE' and o is not arm: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=DD+'joined.blend',compress=True)
bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); arm.select_set(True); [bpy.data.objects[q].select_set(True) for q in ('Eyebrows','Eyelashes','Mouth_Line')]; bpy.context.view_layer.objects.active=arm
kw=dict(export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_tangents=False,export_skins=True,export_morph=True,export_morph_normal=False,export_apply=False,export_image_format='AUTO')
bpy.ops.export_scene.gltf(filepath=DD+'vroid.glb',export_animations=True,export_animation_mode='ACTIONS',**kw)
print('ACTIONS',len(bpy.data.actions))
