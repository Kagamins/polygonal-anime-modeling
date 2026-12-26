extends SceneTree
# godot -s t.gd -- <mode> : heads under a light that walks round
var mats := {}
func _initialize() -> void: run()
func tex(p: String) -> ImageTexture: return ImageTexture.create_from_image(Image.load_from_file(p))
var fmap: ImageTexture
func mat(base: BaseMaterial3D, on: bool, skull: bool) -> ShaderMaterial:
	var k := "%d%s%s" % [base.get_instance_id(), on, skull]
	if mats.has(k): return mats[k]
	var m := ShaderMaterial.new(); var nm := str(base.resource_name); var face := nm.begins_with("mat_"); m.shader = load("res://shaders/toon_face.gdshader" if on else "res://shaders/toon.gdshader")
	var p := {"albedo": base.albedo_color, "use_tex": base.albedo_texture != null, "metallic": 0.0, "roughness": 1.0 if face else 0.6, "rim": 0.1, "bands": 3.0, "shade": Color(0.55, 0.45, 0.6), "rim_hard": 0.0 if face else 0.55, "lift": 0.1, "key_fill": 1.25, "vivid": 0.2 if face else 0.4, "no_cut": true}
	for q in p: m.set_shader_parameter(q, p[q])
	if base.albedo_texture: m.set_shader_parameter("tex", base.albedo_texture)
	if on and skull: m.set_shader_parameter("face_on", true); m.set_shader_parameter("face_map", fmap)
	if not nm in ["mat_eyes", "mat_lens", "mat_mouthline", "mat_lash", "mat_brow", "Cyber foldline", "hairline"] and not "foldline" in nm and not "line" in nm.to_lower() and base.cull_mode != BaseMaterial3D.CULL_DISABLED:
		var l := ShaderMaterial.new(); l.shader = load("res://shaders/cel_outline.gdshader"); l.set_shader_parameter("albedo", base.albedo_color); l.set_shader_parameter("use_tex", base.albedo_texture != null); l.set_shader_parameter("width", 1.5)
		if base.albedo_texture: l.set_shader_parameter("tex", base.albedo_texture)
		m.next_pass = l
	mats[k] = m; return m
func run() -> void:
	fmap = tex("res://face_shade.png")
	var a := OS.get_cmdline_user_args(); var who := a[0].split(","); var degs := []
	for d in a[1].split(","): degs.append(float(d))
	var clip := a[2] if a.size() > 2 else ""; var yaw := float(a[3]) if a.size() > 3 else 0.0; var shadows := a.size() > 4 and a[4] == "shadow"
	var cam := Camera3D.new(); root.add_child(cam); cam.fov = 14
	var sun := DirectionalLight3D.new(); root.add_child(sun); sun.light_energy = 1.2; sun.light_color = Color(1, 0.95, 0.88); sun.shadow_enabled = shadows; load("res://face_head.gd").sun = sun; sun.directional_shadow_max_distance = 12
	RenderingServer.global_shader_parameter_set("hemi_amount", 0.35); RenderingServer.global_shader_parameter_set("rim_light", 0.6)
	var we := WorldEnvironment.new(); we.environment = Environment.new(); we.environment.background_mode = Environment.BG_COLOR; we.environment.background_color = Color(0.78, 0.8, 0.86); root.add_child(we)
	var envm := a[5] if a.size() > 5 else ""; var expr := a[6] if a.size() > 6 else ""
	if envm == "night":
		sun.light_energy = 0.55; sun.light_color = Color(0.62, 0.7, 1.0); we.environment.background_color = Color(0.07, 0.08, 0.16)
		for q in [[Vector3(1.6, 2.6, 1.2), Color(1.0, 0.35, 0.75)], [Vector3(-1.8, 2.4, 0.8), Color(0.25, 0.8, 1.0)]]:
			var l := OmniLight3D.new(); l.omni_range = 6.0; l.light_energy = 1.6; l.light_color = q[1]; root.add_child(l); l.position = q[0]
	var wall := MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3(2.5, 2.5, 0.2); wall.mesh = bx; wall.visible = false; root.add_child(wall)
	RenderingServer.render_loop_enabled = false   # drawn only for the shots
	for w in who:
		var g := GLTFDocument.new(); var st := GLTFState.new(); g.append_from_file("res://%s.glb" % w, st); var s := g.generate_scene(st); root.add_child(s); var bodies := s.find_children("*", "MeshInstance3D", true, false)
		var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]; var hb := -1
		for i in sk.get_bone_count():
			if sk.get_bone_name(i).to_lower() in ["head", "head_01"]: hb = i
		var ap: AnimationPlayer = s.find_children("*", "AnimationPlayer", true, false)[0]
		if clip != "":
			for n in ap.get_animation_list():
				if clip in String(n).to_lower(): ap.play(n); ap.seek(ap.get_animation(n).length * 0.45, true); print(w, " ", n); break
		for mi in bodies:
			if "Skull" in String(mi.name): load("res://face_head.gd").attach(mi)
		await process_frame
		await process_frame
		var hx := sk.global_transform * sk.get_bone_global_pose(hb); var rest := sk.get_bone_global_rest(hb)
		var skin: Skin = null
		for mi in bodies:
			if "Skull" in String(mi.name): skin = mi.skin
		var turn := Basis.IDENTITY
		for i in skin.get_bind_count():
			if skin.get_bind_bone(i) == hb or skin.get_bind_name(i) == sk.get_bone_name(hb): turn = (sk.global_transform * sk.get_bone_global_pose(hb) * skin.get_bind_pose(i)).basis.orthonormalized()
		var f := turn.z; var r := turn.x; var u := turn.y; var c := hx.origin + u * 0.085 + f * 0.05
		var fwd := (f * cos(deg_to_rad(yaw)) + r * sin(deg_to_rad(yaw))).normalized()
		cam.look_at_from_position(c + fwd * 1.45, c, u)
		for d in degs:
			var fl := Vector3(f.x, 0, f.z).normalized() if clip == "" else f; var rl := r
			var dir := (fl * cos(deg_to_rad(d)) + rl * sin(deg_to_rad(d))) * 0.9 + Vector3.UP * 0.42; sun.look_at_from_position(dir.normalized() * 5.0 + c, c, Vector3.UP if absf(dir.normalized().y) < 0.99 else Vector3.RIGHT)
			wall.look_at_from_position(c + dir.normalized() * 2.2, c, Vector3.UP); wall.visible = envm == "wall"
			if expr != "":
				for mi in bodies:
					for e in expr.split("+"):
						var bi: int = maxi(mi.find_blend_shape_by_name(e), mi.find_blend_shape_by_name(e.replace(".", "_")))
						if bi >= 0: mi.set_blend_shape_value(bi, 1.0)
			for on in [false, true]:
				for mi in bodies:
					for i in mi.mesh.get_surface_count():
						if mi.mesh.surface_get_material(i) is BaseMaterial3D: mi.set_surface_override_material(i, mat(mi.mesh.surface_get_material(i), on, "Skull" in String(mi.name)))
					if String(mi.name).begins_with("Shadow_"): mi.visible = false
				RenderingServer.render_loop_enabled = true
				for i in 3: await process_frame
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png("res://o_%s_%d_%s.png" % [w, int(d), "map" if on else "now"]); RenderingServer.render_loop_enabled = false
		s.queue_free(); await process_frame
	quit()
