# polygonal-anime-modeling / scripts/05_head_handbuilt/mat_lens.gd
# Origin: cast (original file hb/mat_lens.gd).
# What: Godot: lens surface unshaded, alpha blended, no culling, no outline, no shadow.
# Run with Godot 4.x: godot --path <project> -s res://mat_lens.gd -- args

# How the lens surface is set up in Godot (tested in 4.7.2, gl_compatibility).
# Call this on the loaded character before the game's toon material pass, and skip "mat_lens" in that pass.
static func lens(mi: MeshInstance3D) -> void:
	for i in mi.mesh.get_surface_count():
		var b := mi.mesh.surface_get_material(i)
		if b and b.resource_name == "mat_lens":
			var g: StandardMaterial3D = b.duplicate()
			g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			g.cull_mode = BaseMaterial3D.CULL_DISABLED
			mi.set_surface_override_material(i, g)   # no outline pass on glass
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
