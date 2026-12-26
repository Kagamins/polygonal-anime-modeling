# polygonal-anime-modeling / scripts/05_head_handbuilt/cageblend.py
# Origin: Mike/Leon (original file lk/cageblend.py).
# What: Saves the coloured low cage as a .blend.
# Local imports: cage (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cageblend.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import bpy,numpy as np,sys
from single_cage import *
bpy.ops.wm.read_factory_settings(use_empty=True); P,FF,GG,tw=mirror(); use=sorted({i for f in FF for i in f}); ix={v:i for i,v in enumerate(use)}
C=dict(green=(.1,.6,.1),red=(.65,.06,.03),eyered=(.65,.06,.03),yellow=(.7,.6,.08),lav=(.4,.4,.8)); m=bpy.data.meshes.new('Leon_Cage'); m.from_pydata((P[use]+np.array((.0037,0,0))).tolist(),[],[[ix[i] for i in f] for f in FF]); names=['other']+list(C)
for n in names: t=bpy.data.materials.new('flow_'+n); t.diffuse_color=(*C.get(n,(.5,.5,.5)),1); t.use_nodes=True; t.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*C.get(n,(.5,.5,.5)),1); m.materials.append(t)
m.polygons.foreach_set('material_index',[names.index(g) if g in names else 0 for g in GG]); m.update(); o=bpy.data.objects.new('Leon_Cage',m); bpy.context.scene.collection.objects.link(o); print(m.validate(),len(m.vertices),len(m.polygons)); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
