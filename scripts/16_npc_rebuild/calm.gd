extends SceneTree
# calm.gd in.scn out.scn : marks mat_face so that the ink line stays calm inside the face (toon.gd reads "calm_line"); nothing else changes
func _init():
	var a=OS.get_cmdline_user_args(); var r=load(a[0]).instantiate(); var n=0; var done={}
	for m in r.find_children("*","MeshInstance3D",true,false):
		for i in m.mesh.get_surface_count():
			var k=m.mesh.surface_get_material(i)
			if k!=null and k.resource_name=="mat_face" and not done.has(k): k.set_meta("calm_line",true); done[k]=1; n+=1
	var ps=PackedScene.new(); assert(ps.pack(r)==OK); assert(ResourceSaver.save(ps,a[1],ResourceSaver.FLAG_COMPRESS)==OK); print("calm ",a[1]," ",n); quit()
