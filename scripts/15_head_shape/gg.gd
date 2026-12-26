# Godot scene that shows now and Guilty Gear
extends SceneTree
var bodies := []; var mats := {}; var D := {}
const CLOTH := ["14 Coat", "19 Sleeves_L", "19 Sleeves_R", "17 Train", "13 Stand collar"]
func _initialize() -> void: run()
func mat(base: BaseMaterial3D, line: String) -> ShaderMaterial:
	var k := "%d%s" % [base.get_instance_id(), line]
	if mats.has(k): return mats[k]
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/toon.gdshader"); var face := str(base.resource_name).begins_with("mat_")
	var p := {"albedo": base.albedo_color, "use_tex": base.albedo_texture != null, "metallic": 0.0, "roughness": 1.0 if face else 0.6, "rim": 0.1, "bands": 3.0, "shade": Color(0.55, 0.45, 0.6), "rim_hard": 0.0 if face else 0.55, "lift": 0.09, "key_fill": 1.25, "vivid": 0.4, "no_cut": true, "actor": true}
	for q in p: m.set_shader_parameter(q, p[q])
	if base.albedo_texture: m.set_shader_parameter("tex", base.albedo_texture)
	if line != "" and not str(base.resource_name) in ["mat_eyes", "mat_lens", "Cyber foldline", "hairline"]:
		var l := ShaderMaterial.new(); l.shader = load("res://shaders/%s.gdshader" % line); l.set_shader_parameter("albedo", base.albedo_color); l.set_shader_parameter("use_tex", base.albedo_texture != null)
		if base.albedo_texture: l.set_shader_parameter("tex", base.albedo_texture)
		m.next_pass = l
	mats[k] = m; return m
func shot(n: String) -> void:
	for i in 3: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://gg_%s.png" % n)
func run() -> void:
	var g := GLTFDocument.new(); var st := GLTFState.new(); g.append_from_file("res://cyber.glb", st); var s := g.generate_scene(st); root.add_child(s)
	D = JSON.parse_string(FileAccess.get_file_as_string("res://gg_cloth.json"))
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		bodies.append(mi); var nm := String(st.get_nodes().filter(func(x): return x.resource_name == mi.name)[0].original_name) if false else String(mi.name)
		for c in CLOTH:
			if nm.replace("_", " ").begins_with(c.replace("_", " ")) and not "lines" in nm:
				var arr := mi.mesh.surface_get_arrays(0); var uv := PackedVector2Array(); var w: Array = D[c].w; var b: Array = D[c].b
				if w.size() != arr[Mesh.ARRAY_VERTEX].size(): print("size differs ", nm, " ", w.size(), " ", arr[Mesh.ARRAY_VERTEX].size()); continue
				for i in w.size(): uv.append(Vector2(w[i], b[i]))
				arr[Mesh.ARRAY_TEX_UV2] = uv; var tn := PackedFloat32Array()
				for q in D[c].n: tn.append_array(PackedFloat32Array([q[0], q[1], q[2], 1.0]))
				arr[Mesh.ARRAY_TANGENT] = tn; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); am.surface_set_material(0, mi.mesh.surface_get_material(0)); mi.mesh = am; mi.set_meta("cloth", true); print("cloth ", nm)
	# fold lines: same skin as the cloth they lie on
	for mi: MeshInstance3D in bodies.duplicate():
		if not String(mi.name).replace("_", " ").begins_with("17 Train"): continue
		var a0 := mi.mesh.surface_get_arrays(0); var L: Dictionary = D["_lines"]; var vs := PackedVector3Array(); var ns := PackedVector3Array(); var bo := PackedInt32Array(); var we_ := PackedFloat32Array(); var per: int = a0[Mesh.ARRAY_BONES].size() / a0[Mesh.ARRAY_VERTEX].size()
		for q in L.pts:
			vs.append(Vector3(q.p[0], q.p[1], q.p[2])); ns.append(Vector3(q.n[0], q.n[1], q.n[2])); var sum := {}
			for c in 3:
				for j in per:
					var bi: int = a0[Mesh.ARRAY_BONES][int(q.t[c]) * per + j]; sum[bi] = sum.get(bi, 0.0) + float(q.b[c]) * a0[Mesh.ARRAY_WEIGHTS][int(q.t[c]) * per + j]
			var ks := sum.keys(); ks.sort_custom(func(x, y): return sum[x] > sum[y]); var tot := 0.0
			for j in 4: tot += sum[ks[j]] if j < ks.size() else 0.0
			for j in 4: bo.append(ks[j] if j < ks.size() else 0); we_.append(sum[ks[j]] / tot if j < ks.size() else 0.0)
		var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = vs; ar[Mesh.ARRAY_NORMAL] = ns; ar[Mesh.ARRAY_BONES] = bo; ar[Mesh.ARRAY_WEIGHTS] = we_; ar[Mesh.ARRAY_INDEX] = PackedInt32Array(L.idx)
		var am2 := ArrayMesh.new(); am2.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); var lm := MeshInstance3D.new(); lm.mesh = am2; lm.skin = mi.skin; mi.get_parent().add_child(lm); lm.skeleton = mi.skeleton; var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.albedo_color = Color(0.115, 0.045, 0.24); sm.cull_mode = BaseMaterial3D.CULL_DISABLED; lm.material_override = sm; lm.name = "gg_lines"
	var cam := Camera3D.new(); root.add_child(cam); cam.fov = 30
	var sun := DirectionalLight3D.new(); root.add_child(sun); sun.rotation = Vector3(-0.7, 0.6, 0); sun.light_energy = 1.2
	RenderingServer.global_shader_parameter_set("hemi_amount", 0.35); RenderingServer.global_shader_parameter_set("rim_light", 0.6)
	var we := WorldEnvironment.new(); we.environment = Environment.new(); we.environment.background_mode = Environment.BG_COLOR; we.environment.background_color = Color(0.78, 0.8, 0.86); root.add_child(we)
	var ap: AnimationPlayer = s.find_children("*", "AnimationPlayer", true, false)[0]; var names := Array(ap.get_animation_list()); print(names.size(), " clips ", names.slice(0, 90))
	var poses := [["stand", "", 0.0]]
	for want in ["sprint", "sword", "crouch"]:
		for n in names:
			if want in String(n).to_lower(): poses.append([want, n, 0.45]); break
	for p in poses:
		if p[1] != "": ap.play(p[1]); ap.seek(ap.get_animation(p[1]).length * p[2], true)
		for v in [["front", Vector3(0.9, 1.1, 3.6), Vector3(0, 0.85, 0)], ["back", Vector3(-1.4, 1.1, -3.4), Vector3(0, 0.85, 0)], ["close", Vector3(1.15, 0.75, 0.95), Vector3(0.1, 0.62, 0)], ["far", Vector3(3.0, 3.0, 10.0), Vector3(0, 0.85, 0)]]:
			cam.look_at_from_position(v[1], v[2])
			for line in ["cel_outline", "cel_outline_cloth"]:
				for mi: MeshInstance3D in bodies:
					for i in mi.mesh.get_surface_count(): mi.set_surface_override_material(i, mat(mi.mesh.surface_get_material(i), line if mi.has_meta("cloth") else "cel_outline"))
				var gl := s.find_children("gg_lines", "MeshInstance3D", true, false)
				for q in gl: q.visible = line.ends_with("cloth")
				await shot("%s_%s_%s" % [p[0], v[0], "gg" if line.ends_with("cloth") else "now"])
	quit()
