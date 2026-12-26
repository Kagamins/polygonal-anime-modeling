extends SceneTree
# -- names  light-degrees  yaws  states(now,new...)  options: night,wall,expr:<A+B>,clip:<x>,bald,pitch:<deg>
# <name>.scn or <name>.glb ; state "map" turns the face shadow map on for the skull
var mats := {}
var fmap: ImageTexture
func _initialize() -> void: run()
func tex(p: String) -> ImageTexture: return ImageTexture.create_from_image(Image.load_from_file(p))
func skull(mi: Node) -> bool: return "Skull" in String(mi.name) or String(mi.name).replace("_", " ") == "01 Face"
func mat(base: BaseMaterial3D, on: bool, sk: bool) -> ShaderMaterial:
	var k := "%d%s%s" % [base.get_instance_id(), on, sk]
	if mats.has(k): return mats[k]
	var m := ShaderMaterial.new(); var nm := str(base.resource_name); var face := nm.begins_with("mat_"); m.shader = load("res://shaders/toon_face.gdshader" if on else "res://shaders/toon.gdshader")
	var p := {"albedo": base.albedo_color, "use_tex": base.albedo_texture != null, "metallic": 0.0, "roughness": 1.0 if face else 0.6, "rim": 0.1, "bands": 3.0, "shade": Color(0.55, 0.45, 0.6), "rim_hard": 0.0 if face else 0.55, "lift": 0.1, "key_fill": 1.25, "vivid": 0.2 if face else 0.4, "no_cut": true}
	for q in p: m.set_shader_parameter(q, p[q])
	if base.albedo_texture: m.set_shader_parameter("tex", base.albedo_texture)
	if on and sk: m.set_shader_parameter("face_on", true); m.set_shader_parameter("face_map", fmap)
	if not nm in ["mat_eyes", "mat_lens", "mat_mouthline", "mat_lash", "mat_brow", "mat_shade"] and not "line" in nm.to_lower() and base.cull_mode != BaseMaterial3D.CULL_DISABLED:
		var l := ShaderMaterial.new(); l.shader = load("res://shaders/cel_outline.gdshader"); l.set_shader_parameter("albedo", base.albedo_color); l.set_shader_parameter("use_tex", base.albedo_texture != null); l.set_shader_parameter("width", 1.5)
		if base.albedo_texture: l.set_shader_parameter("tex", base.albedo_texture)
		m.next_pass = l
	if base.emission_enabled and base.emission_texture != null: m.set_shader_parameter("emission", base.emission); m.set_shader_parameter("emission_energy", base.emission_energy_multiplier); m.set_shader_parameter("use_emission_tex", true); m.set_shader_parameter("emission_tex", base.emission_texture)
	mats[k] = m; return m
func run() -> void:
	# names  list of clip@part:yaw[:height:size]  tag
	var a := OS.get_cmdline_user_args(); var cam := Camera3D.new(); root.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	var sun := DirectionalLight3D.new(); root.add_child(sun); sun.light_energy = 1.2; sun.light_color = Color(1, 0.95, 0.88); sun.shadow_enabled = true; load("res://face_head.gd").sun = sun; sun.directional_shadow_max_distance = 14; sun.look_at_from_position(Vector3(-2.2, 3.6, 4.2), Vector3.ZERO, Vector3.UP)
	RenderingServer.global_shader_parameter_set("hemi_amount", 0.35); RenderingServer.global_shader_parameter_set("rim_light", 0.6)
	var we := WorldEnvironment.new(); we.environment = Environment.new(); we.environment.background_mode = Environment.BG_COLOR; we.environment.background_color = Color(0.78, 0.8, 0.86); root.add_child(we); RenderingServer.render_loop_enabled = false; var tag: String = a[2] if a.size() > 2 else ""
	for w in a[0].split(","):
		var s: Node3D = (load("res://%s.scn" % w) as PackedScene).instantiate(); root.add_child(s); var on := "new" in w; mats.clear()
		if FileAccess.file_exists("res://face_shade_%s.png" % w): fmap = tex("res://face_shade_%s.png" % w)
		for mi in s.find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				if mi.mesh.surface_get_material(i) is BaseMaterial3D and mi.mesh.surface_get_material(i).resource_name != "mat_lens": mi.set_surface_override_material(i, mat(mi.mesh.surface_get_material(i), on, skull(mi)))
			mi.extra_cull_margin = 2.0
			if String(mi.name).begins_with("Shadow_"): mi.visible = false
			if on and skull(mi): load("res://face_head.gd").attach(mi)
		var ap: AnimationPlayer = s.find_children("*", "AnimationPlayer", true, false)[0]; var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]; var n := 0
		for lb in ["kv", "km"]:   # libs
			if FileAccess.file_exists("res://tripo_protag_%s.res" % lb): ap.add_animation_library(lb, load("res://tripo_protag_%s.res" % lb))
		for q in a[1].split(","):
			var z := q.split(":"); var c := z[0].split("@")
			if c[0] == "rest": ap.stop(); sk.reset_bone_poses()
			elif c[0] == "drawn":
				ap.stop(); var pj = JSON.parse_string(FileAccess.get_file_as_string("res://pose_%s.json" % w))
				for bn in pj: var r = pj[bn]; sk.set_bone_pose(sk.find_bone(bn), Transform3D(Basis(Vector3(r[0], r[1], r[2]), Vector3(r[3], r[4], r[5]), Vector3(r[6], r[7], r[8])), Vector3(r[9], r[10], r[11])))
			else:
				for an in ap.get_animation_list():
					if String(an).to_lower().get_file().begins_with(c[0]): ap.play(an); ap.seek(ap.get_animation(an).length * float(c[1]), true); ap.pause(); break
			for mi in s.find_children("*", "MeshInstance3D", true, false):
				for bi in mi.get_blend_shape_count(): mi.set_blend_shape_value(bi, 1.0 if z.size() > 6 and mi.mesh.get_blend_shape_name(bi) in z[6].split("+") else 0.0)
			for i in 3: await process_frame
			var ya := deg_to_rad(float(z[1])); var hy := float(z[2]) if z.size() > 2 else 1.0; cam.size = float(z[3]) if z.size() > 3 else 2.3; var hb := sk.find_bone(z[4]) if z.size() > 4 else -1; var o := Vector3(0, hy, 0)
			if hb >= 0: o = sk.global_transform * sk.get_bone_global_pose(hb).origin
			cam.look_at_from_position(o + Vector3(sin(ya), float(z[5]) if z.size() > 5 else 0.12, cos(ya)) * 5.0, o, Vector3.UP); RenderingServer.render_loop_enabled = true
			for i in 3: await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("res://b_%s%s_%d.png" % [w, tag, n]); n += 1; RenderingServer.render_loop_enabled = false
		s.queue_free(); await process_frame
	quit()
