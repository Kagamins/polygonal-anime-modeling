extends RefCounted
func dress(m):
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
			if nm.contains("glow") or nm.contains("eye") or nm.contains("lash") or nm.contains("brow") or nm.contains("mouth") or nm.contains("lid") or nm.contains("iris") or nm.contains("pupil"): s.set_shader_parameter("glow", 1.0)
			if nm.contains("gold") or nm.contains("metal"): s.set_shader_parameter("gloss", 1.0)
			if not (nm.contains("eye") or nm.contains("lash") or nm.contains("brow") or nm.contains("mouth") or nm.contains("lid") or nm.contains("iris") or nm.contains("pupil")): s.next_pass = ink
			o.set_surface_override_material(i, s)
