# needs both shaders in res://shaders, cel_outline.gdshader, a body as scarlet.glb and the game's shader globals
extends SceneTree
# frames are timed with the shaders taking turns, so a slow moment of the machine hits both
const N := 3
var lamps: Array = []; var bodies: Array = []; var mats := {}
func mk(sh: String, base: BaseMaterial3D, line: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh)
	var face := str(base.resource_name).begins_with("mat_")
	var p := {"albedo": base.albedo_color, "use_tex": base.albedo_texture != null, "metallic": 0.0, "roughness": 1.0 if face else 0.6, "rim": 0.1, "bands": 3.0, "shade": Color(0.55, 0.45, 0.6),
		"rim_hard": 0.0 if face else 0.55, "lift": 0.1 if face else 0.09, "key_fill": 1.25, "vivid": 0.2 if face else 0.4, "boost_dark_paint": not face}
	if sh == "toon": p["no_cut"] = true
	for k in p: m.set_shader_parameter(k, p[k])
	if base.albedo_texture: m.set_shader_parameter("tex", base.albedo_texture)
	if line and not str(base.resource_name) in ["mat_eyes", "mat_lens"]:
		var l := ShaderMaterial.new(); l.shader = load("res://shaders/cel_outline.gdshader"); l.set_shader_parameter("albedo", base.albedo_color); l.set_shader_parameter("use_tex", base.albedo_texture != null)
		if base.albedo_texture: l.set_shader_parameter("tex", base.albedo_texture)
		m.next_pass = l
	return m
func use(sh: String, line := true) -> void:
	for mi in bodies:
		for s in mi.mesh.get_surface_count():
			var base: BaseMaterial3D = mi.mesh.surface_get_material(s); var k := "%s%d%s" % [sh, base.get_instance_id(), line]
			if not mats.has(k): mats[k] = mk(sh, base, line)
			mi.set_surface_override_material(s, mats[k])
func _initialize() -> void:
	var d := GLTFDocument.new(); var st := GLTFState.new(); d.append_from_file("res://scarlet.glb", st)
	var src := d.generate_scene(st); var root3 := Node3D.new(); root.add_child(root3)
	for i in N:
		var c: Node3D = src.duplicate(); root3.add_child(c); c.position = Vector3((i - 1) * 0.62, 0, 0); c.rotation.y = 0.5 - i * 0.5
		for mi in c.find_children("*", "MeshInstance3D", true, false): bodies.append(mi)
	var cam := Camera3D.new(); root3.add_child(cam); cam.fov = 30; cam.position = Vector3(0, 1.25, 2.7); cam.look_at_from_position(cam.position, Vector3(0, 1.2, 0))
	var sun := DirectionalLight3D.new(); root3.add_child(sun); sun.rotation = Vector3(-0.7, 0.6, 0); sun.light_energy = 1.2
	RenderingServer.global_shader_parameter_set("hemi_amount", 0.35); RenderingServer.global_shader_parameter_set("rim_light", 0.6)
	for i in 8:
		var o := OmniLight3D.new(); root3.add_child(o); o.omni_range = 6; o.light_energy = 0.5; o.light_color = Color.from_hsv(i / 8.0, 0.6, 1); o.position = Vector3(cos(i * 0.8) * 2.2, 1 + (i % 3) * 0.7, 1.2 + sin(i * 1.7)); lamps.append(o)
	run()
func shot(n: String) -> Image:
	for i in 3: await process_frame
	await RenderingServer.frame_post_draw
	var im := root.get_texture().get_image(); im.save_png("res://out_%s.png" % n); return im
func run() -> void:
	for i in 5: await process_frame
	for n in [0, 4, 8]:
		for i in 8: lamps[i].visible = i < n
		var t := {}
		for sh in ["toon", "toon_actor"]:
			use(sh); await shot("%s_%d" % [sh, n]); t[sh] = []
		for r in 6:
			for sh in ["toon", "toon_actor"]:
				use(sh); await process_frame; await process_frame
				var a := Time.get_ticks_usec()
				for f in 5: await process_frame
				t[sh].append((Time.get_ticks_usec() - a) / 5000.0)
		for sh in t: t[sh].sort()
		print("lamps %d  toon %.1f ms  toon_actor %.1f ms" % [n, t["toon"][2], t["toon_actor"][2]])
	quit()
