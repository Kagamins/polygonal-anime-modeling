extends SceneTree
# pack.gd: old.scn packdir out.scn  - keep skeleton, clips and metadata of the installed scene, replace every mesh
func _init():
	var a=OS.get_cmdline_user_args(); var J=JSON.parse_string(FileAccess.get_file_as_string(a[1]+"/pack.json"))
	var root=load(a[0]).instantiate(); var sk:Skeleton3D=root.find_children("*","Skeleton3D",true,false)[0]
	var skin:Skin; var old=root.find_children("*","MeshInstance3D",true,false); skin=old[0].skin; var holder=old[0].get_parent(); var spath=old[0].skeleton
	var vis={}
	for m in old: vis[String(m.name)]=[m.visible,m.skin,m.get_meta_list().map(func(q): return [q,m.get_meta(q)])]
	for m in old: m.get_parent().remove_child(m); m.free()
	for b in J.get("bones",[]):
		sk.add_bone(b.name); var i=sk.find_bone(b.name); sk.set_bone_parent(i,sk.find_bone(b.parent)); sk.set_bone_rest(i,tf(b.rest)); sk.reset_bone_pose(i)
		skin.add_named_bind(b.name,tf(b.bind))
	var mats={}
	for k in J.mats:
		var d=J.mats[k]; var m=StandardMaterial3D.new(); m.resource_name=k
		if d.has("tex"):
			var im=Image.load_from_file(d.tex); im.convert(Image.FORMAT_RGBA8 if d.get("alpha",false) else Image.FORMAT_RGB8); im.generate_mipmaps(); m.albedo_texture=ImageTexture.create_from_image(im)
		if d.has("glow"):
			var gi=Image.load_from_file(d.glow); gi.convert(Image.FORMAT_RGB8); gi.generate_mipmaps(); m.emission_enabled=true; m.emission=Color(1,1,1); m.emission_energy_multiplier=0.6; m.emission_texture=ImageTexture.create_from_image(gi)
		if d.has("color"): m.albedo_color=Color(d.color[0],d.color[1],d.color[2])
		m.roughness=d.get("rough",1.0); m.metallic=0.0
		if d.get("cut",false): m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; m.alpha_scissor_threshold=.5
		if d.get("lens",0.0)>0: m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color.a=d.lens; m.cull_mode=BaseMaterial3D.CULL_DISABLED
		if k=="mat_face": m.set_meta("calm_line",true)
		mats[k]=m
	for p in J.parts:
		var f=a[1]+"/"+p.f; var A=[]; A.resize(Mesh.ARRAY_MAX)
		A[0]=vec(f+".v"); A[1]=vec(f+".n"); var u=fl(f+".uv"); var uv=PackedVector2Array(); uv.resize(u.size()/2)
		for i in uv.size(): uv[i]=Vector2(u[2*i],u[2*i+1])
		A[4]=uv
		if FileAccess.file_exists(f+".uv2"):
			var u2=fl(f+".uv2"); var w2=PackedVector2Array(); w2.resize(u2.size()/2)
			for i in w2.size(): w2[i]=Vector2(u2[2*i],u2[2*i+1])
			A[5]=w2
		A[10]=FileAccess.get_file_as_bytes(f+".b").to_int32_array(); A[11]=fl(f+".w"); A[12]=FileAccess.get_file_as_bytes(f+".i").to_int32_array()
		var am=ArrayMesh.new(); am.blend_shape_mode=Mesh.BLEND_SHAPE_MODE_NORMALIZED; var B=[]
		for i in p.shapes.size():
			am.add_blend_shape(p.shapes[i]); var d=vec(f+".s%02d"%i); var s=[]; s.resize(Mesh.ARRAY_MAX)
			for j in d.size(): d[j]+=A[0][j]
			s[0]=d; s[1]=A[1].duplicate(); B.append(s)
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A,B); am.surface_set_material(0,mats[p.mat]); am.surface_set_name(0,p.mat)
		var mi=MeshInstance3D.new(); mi.name=p.name
		if vis.has(p.name):
			mi.visible=vis[p.name][0]
			for q in vis[p.name][2]: mi.set_meta(q[0],q[1])
		mi.mesh=am; mi.skin=vis[p.name][1] if vis.has(p.name) else skin; holder.add_child(mi); mi.owner=root; mi.skeleton=spath
	for k in J.drop: if sk.has_meta(k): sk.remove_meta(k)
	for k in J.get("set",{}): sk.set_meta(k,J.set[k])
	if FileAccess.file_exists(a[1]+"/duo.bin"): sk.set_meta("duo",fl(a[1]+"/duo.bin"))
	var ps=PackedScene.new(); assert(ps.pack(root)==OK); assert(ResourceSaver.save(ps,a[2],ResourceSaver.FLAG_COMPRESS)==OK)
	print("packed ",a[2]," parts ",J.parts.size()); quit()
func tf(r): return Transform3D(Basis(Vector3(r[0],r[1],r[2]),Vector3(r[3],r[4],r[5]),Vector3(r[6],r[7],r[8])),Vector3(r[9],r[10],r[11]))
func fl(p): return FileAccess.get_file_as_bytes(p).to_float32_array()
func vec(p):
	var x=fl(p); var o=PackedVector3Array(); o.resize(x.size()/3)
	for i in o.size(): o[i]=Vector3(x[3*i],x[3*i+1],x[3*i+2])
	return o
