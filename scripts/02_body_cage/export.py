# polygonal-anime-modeling / scripts/02_body_cage/export.py
# Origin: Frame (original file body2/export.py).
# What: Exports the cage body onto the game armature as .glb.
# Local imports: pickle (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/body2/female_frame_poly.blend, work/body2/female_frame_poly.glb, project/game/assets/characters/base_female.glb
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P export.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import bpy,numpy as np,bmesh
bpy.ops.import_scene.gltf(filepath='project/game/assets/characters/base_female.glb'); arm=bpy.data.objects['Armature']; old=bpy.data.objects['part_body']
for o in list(bpy.data.objects):
    if o not in (arm,old): bpy.data.objects.remove(o)
d=np.load('cage.npz'); sk=np.load('skin.npz'); names=list(np.load('clips.npz')['names']); S,H,W=d['S'],d['H'],sk['W']
bm=bmesh.new(); bm.from_mesh(old.data); u=bm.loops.layers.uv[1]; bmesh.ops.delete(bm,geom=[f for f in bm.faces if round(f.loops[0][u].uv.x) in (2,3,4,7,8)],context='FACES'); bm.to_mesh(old.data); bm.free(); old.name='Head_Hands_Feet'
def mat(n,c): m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; return m
me=bpy.data.meshes.new('Body_Poly'); me.from_pydata(S.tolist(),[],H.tolist()); o=bpy.data.objects.new('Body_Poly',me); bpy.context.collection.objects.link(o)
for m in (mat('mat_skin_suit',(.62,.60,.585)),mat('mat_cloth',(.045,.047,.058)),mat('mat_joint',(.11,.11,.12))): me.materials.append(m)
import pickle; N,mp=pickle.load(open('names.pkl','rb')); inv={}
for k,v in N.items(): inv[v]=k; inv[mp[v]]=k
def cloth(q):      # by cage rows, so the edge follows the edge flow
    k=[inv[int(v)] for v in q]
    if any(x[0]=='Pb' for x in k) or any(x[0]=='Ps' for x in k): return 1
    if all(x[0] in ('K','T','L') and (x[0]!='L' or x[1]<=2) and (x[0]!='T' or x[1]<=5) for x in k): return 1      # shorts: from the waist row to the first level loop of the leg
    if any(x[0]!='T' for x in k): return 0
    r=[x[1] for x in k]; c=[x[2] for x in k]
    if min(r)>=7 and max(r)<=10: return 1
    if 10<=min(r) and max(r)<=13 and ((1<=min(c) and max(c)<=3) or (min(c)>=7 and max(c)<=9) ): return 1
    if 10<=min(r) and max(r)<=12 and min(c)>=9: return 1
    return 0
Gq=d['G']
for p in me.polygons: p.use_smooth=True; p.material_index=cloth(Gq[p.index//4])
for i,b in enumerate(names):
    ix=np.nonzero(W[:,i]>.001)[0]
    if len(ix):
        g=o.vertex_groups.new(name=b)
        for v in ix: g.add([int(v)],float(W[v,i]),'REPLACE')
o.parent=arm; md=o.modifiers.new('Armature','ARMATURE'); md.object=arm
bpy.ops.wm.save_as_mainfile(filepath='work/body2/female_frame_poly.blend')
bpy.ops.export_scene.gltf(filepath='work/body2/female_frame_poly.glb',export_format='GLB',export_yup=True,export_normals=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_apply=False)
print(len(me.polygons),'quads')
