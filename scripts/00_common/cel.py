# polygonal-anime-modeling / scripts/00_common/cel.py
# Origin: all characters (original file sv/cel.py).
# What: Cel (toon) preview renders of a .blend or .glb from Blender, any shape key on.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cel.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""cel preview: python cel.py file.(blend|glb) outprefix views [res] [zoom: cx,cz,height] [key=value shape keys]"""
import bpy, sys, math
from mathutils import Vector
src, out, views = sys.argv[1:4]; res = int(sys.argv[4]) if len(sys.argv) > 4 else 900
zoom = [float(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 and sys.argv[5] != '-' else (0, .877, 1.90)
keys = dict(a.split('=') for a in sys.argv[6:] if '=' in a and not a.startswith(('clay', 'ink')))
clay = 'clay' in sys.argv; ink = 0.0 if 'noink' in sys.argv else .0021
if src.endswith('.glb'): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
else: bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene; ms = [o for o in sc.objects if o.type == 'MESH' and not o.name.startswith('Icosphere')]
for o in sc.objects:
    if o.type == 'MESH' and o not in ms: o.hide_render = True
    if o.type == 'ARMATURE' and 'pose' not in sys.argv: o.data.pose_position = 'REST'
for o in ms:
    if o.data.shape_keys:
        for k, v in keys.items():
            if k in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[k].value = float(v)
def N(nt, t, **k):
    n = nt.nodes.new(t); [setattr(n, a, b) for a, b in k.items()]; return n
LIGHT = []
def cel(m):
    if m.get('cel'): return
    m['cel'] = 1; nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; src_ = b.inputs['Base Color']; col = tuple(src_.default_value); lk = src_.links[0].from_socket if src_.is_linked else None
    out_ = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; geo = N(nt, 'ShaderNodeNewGeometry'); L = N(nt, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); L.inputs[1].default_value = (0, 0, 1); LIGHT.append(L)
    nt.links.new(geo.outputs['Normal'], L.inputs[0]); r = N(nt, 'ShaderNodeValToRGB'); r.color_ramp.interpolation = 'LINEAR'; nt.links.new(L.outputs['Value'], r.inputs[0])
    flat = m.name.startswith(('mat_eyes', 'mat_iris', 'mat_pupil', 'mat_lash', 'mat_brow', 'mat_mouth', 'mat_teeth', 'mat_tongue', 'mat_crease')); e = r.color_ramp.elements; sh = (.80, .62, .64, 1) if m.name.startswith('mat_skin') else (.50, .42, .50, 1)
    e[0].position, e[0].color = .16, sh; e[1].position, e[1].color = .20, (1, 1, 1, 1)
    if not m.name.startswith('mat_skin'): x = r.color_ramp.elements.new(.93); x.color = (1, 1, 1, 1); x = r.color_ramp.elements.new(.965); x.color = (1.28, 1.28, 1.28, 1) if not m.name.startswith('mat_suit') else (1.7, 1.7, 1.75, 1)
    mx = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 0 if flat else 1; mx.inputs[6].default_value = col if not clay else (.8, .8, .8, 1)
    if lk and not clay: nt.links.new(lk, mx.inputs[6])
    nt.links.new(r.outputs[0], mx.inputs[7]); em = N(nt, 'ShaderNodeEmission'); nt.links.new(mx.outputs[2], em.inputs[0]); nt.links.new(em.outputs[0], out_.inputs[0])
if 'IRISDBG' in sys.argv:
    for o in ms:
        for i, m in enumerate(o.data.materials):
            if m.name == 'mat_iris': o.data.materials[i] = bpy.data.materials['mat_eyes']
for o in ms:
    for m in o.data.materials: cel(m)
im = bpy.data.materials.new('ink'); im.use_nodes = True; nt = im.node_tree; nt.nodes.clear(); o_ = N(nt, 'ShaderNodeOutputMaterial'); g = N(nt, 'ShaderNodeNewGeometry'); a = N(nt, 'ShaderNodeEmission'); a.inputs[0].default_value = (.012, .006, .010, 1); t = N(nt, 'ShaderNodeBsdfTransparent'); x = N(nt, 'ShaderNodeMixShader')
nt.links.new(g.outputs['Backfacing'], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(a.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o_.inputs[0])
if ink and not clay:
    import bmesh
    FL = ('mat_eyes', 'mat_iris', 'mat_pupil', 'mat_lash', 'mat_brow', 'mat_mouth', 'mat_teeth', 'mat_tongue', 'mat_crease')
    for o in ms:                                  # separate inverted hull, without the floating eye layers
        h = o.copy(); h.data = o.data.copy(); sc.collection.objects.link(h); names = [m.name.split('.')[0] for m in h.data.materials]; bm = bmesh.new(); bm.from_mesh(h.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[f.material_index] in FL], context='FACES'); bmesh.ops.reverse_faces(bm, faces=bm.faces) if 0 else None; bm.to_mesh(h.data); bm.free()
        for k in range(len(h.data.materials)): h.data.materials[k] = im
        d = h.modifiers.new('ink', 'DISPLACE'); d.strength = ink * (.6 if 'Head' in o.name else 1); d.mid_level = 0
        ng = None; h['hull'] = 1
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'Standard'
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
cx, cz, h = zoom; wide = 'wide' in sys.argv; asp = 1.0 if wide else .62; sc.render.resolution_y = res; sc.render.resolution_x = int(res * asp); c.ortho_scale = h * max(asp, 1)
AZ = {'front': 0, 'q34': 35, 'q34r': -35, 'side': 90, 'side1': 90, 'side2': -90, 'back': 180, 'b34': 145}
for v in views.split(','):
    a = math.radians(AZ[v]); d = Vector((math.sin(a), -math.cos(a), 0)); r = Vector((math.cos(a), math.sin(a), 0)); co.location = d * 6 + r * cx + Vector((0, 0, cz)); co.rotation_euler = (math.radians(90), 0, a)
    l = (d * .78 - r * .42 + Vector((0, 0, .62))).normalized()
    for n in LIGHT: n.inputs[1].default_value = l
    sc.render.filepath = f'{out}_{v}.png'; bpy.ops.render.render(write_still=True)
