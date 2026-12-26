"""Blender scene audit for a single skinned character. Call audit(path) before GLB export."""
import json,bpy,bmesh
from pathlib import Path
def audit(path,limit=60000):
 out={};tris=quads=faces=errors=0
 for obj in bpy.context.scene.objects:
  if obj.type!='MESH':continue
  m=obj.data;bm=bmesh.new();bm.from_mesh(m)
  faces+=len(bm.faces)
  q=sum(len(f.verts)==4 for f in bm.faces);quads+=q
  t=sum(len(f.verts)-2 for f in bm.faces);tris+=t
  issues=dict(loose=sum(not v.link_faces for v in bm.verts),multi=sum(len(e.link_faces)>2 for e in bm.edges),zero=sum(f.calc_area()<1e-13 for f in bm.faces),weights=sum(not 1<=len([g for g in v.groups if g.weight>0])<=4 or abs(sum(g.weight for g in v.groups)-1)>.002 for v in m.vertices))
  errors+=sum(issues.values())
  out[obj.name]=dict(quads=q,triangles=t,other_faces=len(bm.faces)-q,materials=list(m.materials.keys()),shapes=list(m.shape_keys.key_blocks.keys())[1:] if m.shape_keys else [],boundary=sum(e.is_boundary for e in bm.edges),**issues)
  bm.free();print(obj.name,q,t,issues)
 report=dict(meshes=out,authored_faces=faces,quads=quads,triangles=tris,quad_equivalent=tris/2,limit=limit,issues=errors)
 Path(path).write_text(json.dumps(report,indent=2))
 print('AUDIT',faces,'faces',quads,'quads',tris,'triangles after tessellation',errors,'issues')
 if faces>limit or errors:raise ValueError('See mesh audit')
 return report
