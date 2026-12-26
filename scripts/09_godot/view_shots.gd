extends SceneTree
# One picture per shot. Shot = name:azimuth:height:size[:x[:clip:time[:depth[:shape keys[:tilt]]]]]. FOCUS=<bone> follows a bone (hands), KEY=x,y,z moves the light, HIDE=a,b hides meshes, W and H set the size. Needs cel.gdshader and ink.gdshader in the test project.
# args: file.glb outprefix shot shot ...   shot = name:azimuth:cz:height[:cx[:clip:time[:cy[:key=val]]]]
var cam: Camera3D
func _initialize(): call_deferred("go")
func go():
	var a = OS.get_cmdline_user_args()
	var W = int(OS.get_environment("W")) if OS.has_environment("W") else 1000
	var H = int(OS.get_environment("H")) if OS.has_environment("H") else 1000
	root.size = Vector2i(W, H); root.msaa_3d = Viewport.MSAA_4X
	var env = WorldEnvironment.new(); env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color(OS.get_environment("BG") if OS.has_environment("BG") else "e9edf4"); root.add_child(env)
	var st = GLTFState.new(); var ld = GLTFDocument.new()
	assert(ld.append_from_file(a[0], st) == OK)
	var m = ld.generate_scene(st); root.add_child(m)
	var ink = ShaderMaterial.new(); ink.shader = load("res://ink.gdshader")
	for o in m.find_children("*", "MeshInstance3D", true, false):
		var ex = OS.get_environment("HIDE") if OS.has_environment("HIDE") else ""
		if ex != "":
			for h in ex.split(","):
				if h != "" and str(o.name).contains(h): o.visible = false
		for i in o.mesh.get_surface_count():
			var b = o.mesh.surface_get_material(i); var s = ShaderMaterial.new(); s.shader = load("res://cel.gdshader"); var nm = str(b.resource_name) if b else ""
			if b:
				s.set_shader_parameter("flat_col", b.albedo_color)
				if b.albedo_texture: s.set_shader_parameter("use_tex", true); s.set_shader_parameter("paint", b.albedo_texture)
			if nm.contains("face") or nm.contains("skin"): s.set_shader_parameter("skin", 1.0)
			if OS.has_environment("KEY"):
				var kk = OS.get_environment("KEY").split(",")
				s.set_shader_parameter("key", Vector3(float(kk[0]), float(kk[1]), float(kk[2])))
			if nm.contains("glow") or nm.contains("eye") or nm.contains("lash") or nm.contains("brow") or nm.contains("mouth") or nm.contains("lid") or nm.contains("iris") or nm.contains("pupil"): s.set_shader_parameter("glow", 1.0)
			if nm.contains("gold") or nm.contains("metal"): s.set_shader_parameter("gloss", 1.0)
			if not (nm.contains("eye") or nm.contains("lash") or nm.contains("brow") or nm.contains("mouth") or nm.contains("lid") or nm.contains("iris") or nm.contains("pupil")): s.next_pass = ink
			o.set_surface_override_material(i, s)
	cam = Camera3D.new(); root.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.current = true; cam.near = .05; cam.far = 20
	var ap = m.find_children("*", "AnimationPlayer", true, false); ap = ap[0] if ap.size() else null
	for q in a.slice(2):
		var p = q.split(":"); var az = deg_to_rad(float(p[1])); var h = float(p[3]); var cx = float(p[4]) if p.size() > 4 else 0.0
		for o in m.find_children("*", "Skeleton3D", true, false): o.reset_bone_poses()
		if p.size() > 6 and p[5] != "" and ap:
			ap.play(p[5]); ap.seek(float(p[6]), true); ap.pause()
		elif ap: ap.stop()
		for o in m.find_children("*", "MeshInstance3D", true, false):
			if o.mesh is ArrayMesh:
				for k in o.get_blend_shape_count(): o.set_blend_shape_value(k, 0.0)
		if p.size() > 8:
			for kv in p[8].split(","):
				var e = kv.split("=")
				for o in m.find_children("*", "MeshInstance3D", true, false):
					var k = o.find_blend_shape_by_name(e[0])
					if k >= 0: o.set_blend_shape_value(k, float(e[1]))
		var tgt = Vector3(cx, float(p[2]), -float(p[7]) if p.size() > 7 and p[7] != "" else 0.0); var dir = Vector3(sin(az), 0.0 if p.size() < 10 else float(p[9]), cos(az)).normalized()
		if OS.has_environment("FOCUS"):
			var sk = m.find_children("*", "Skeleton3D", true, false)[0]; await process_frame
			tgt = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone(OS.get_environment("FOCUS")))).origin
		cam.size = h; cam.look_at_from_position(tgt + dir * 5.0, tgt, Vector3.UP)
		for i in 3: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s_%s.png" % [a[1], p[0]])
	quit()
