# polygonal-anime-modeling / scripts/09_godot/test_turnaround.gd
# Origin: 19 Dec (original file gt/t15.gd).
# What: T-pose turnaround and head views with reset_bone_poses().
# Paths to set (relative to the folder you run from): work/gt/out/
# Run with Godot 4.x: godot --path <project> -s res://test_turnaround.gd -- args

extends SceneTree
# args: ids  -> work/gt/out/<id>_<shot>.png through the game's own Rig
var cam: Camera3D
var root3: Node3D
var env: WorldEnvironment
var sun: DirectionalLight3D
var INK
func light(d: float):
	var P = load("res://data/daynight.tres")
	var e = env.environment
	var dir := Vector3(.45, .75, -.6).normalized()
	sun.look_at_from_position(dir * 50.0, Vector3.ZERO, Vector3.UP)
	sun.light_color = P.moon_color.lerp(P.sun_color, d); sun.light_energy = lerpf(P.moon_energy, P.sun_energy, d)
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(.12,.11,.2).lerp(Color(.5,.56,.66), d)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = P.ambient_night.lerp(P.ambient_day, d)
	e.ambient_light_energy = lerpf(P.ambient_energy_night, P.ambient_energy_day, d)
	e.tonemap_mode = Environment.TONE_MAPPER_ACES; e.tonemap_exposure = lerpf(P.exposure_night, P.exposure_day, d)
	e.adjustment_enabled = true; e.adjustment_saturation = 1.28; e.adjustment_contrast = 1.1
	load("res://scripts/fx/post_fx.gd").apply_day(dir, sun.light_color * sun.light_energy, d, 0.0, P.ambient_night, null, 700.0)
	INK.material_override.set_shader_parameter("strength", lerpf(P.ink_night, P.ink_day, d))
func shot(n):
	for i in 3: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg("res://out/%s.jpg" % n, .93)
func _initialize():
	DirAccess.make_dir_recursive_absolute("res://out")
	root.size = Vector2i(560, 640)
	root3 = Node3D.new(); root.add_child(root3)
	env = WorldEnvironment.new(); env.environment = Environment.new(); root3.add_child(env)
	sun = DirectionalLight3D.new(); sun.shadow_enabled = true; root3.add_child(sun)
	cam = Camera3D.new(); cam.fov = 22; root3.add_child(cam); cam.current = true
	var ink = load('res://scripts/toon.gd').ink_quad(1.0); cam.add_child(ink); INK = ink
	light(1.0)
	await process_frame
	await tests()
	quit()
func names(r):
	var o = []
	for m in r.find_children("*", "MeshInstance3D", true, false):
		if m.visible: o.append(str(m.name) + (":" + m.get_active_material(0).get_class().left(8) if m.mesh.get_surface_count() else ""))
	return o
func view(r, nm, dist := 1.5, dy := .05):
	for i in 4: await process_frame
	var sk = r.find_children("*", "Skeleton3D", true, false)[0]
	var h: Vector3 = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("head"))).origin + Vector3(0, dy, 0)
	var fw: Vector3 = -Vector3.FORWARD if r.has_meta("flip") else Vector3.FORWARD
	cam.global_position = h + fw * dist + Vector3(.35, .05, 0); cam.look_at(h)
	await shot(nm)
func tests():
	var R = load("res://scripts/rig.gd")
	var ids = OS.get_cmdline_user_args()
	light(0.0); sun.light_energy = .5; sun.light_color = Color(1, .97, .92); env.environment.ambient_light_color = Color(.8, .84, .95); env.environment.ambient_light_energy = .5
	env.environment.background_color = Color(.36, .41, .5); env.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.environment.adjustment_enabled = false
	for id in ids:
		var r = R.new(); root3.add_child(r); r.setup("characters/" + id); r.set_process(false)
		var ap: AnimationPlayer = r.find_children("*", "AnimationPlayer", true, false)[0]
		print("T: ", id, " clips ", ap.get_animation_list().size(), " bones ", r.skel.get_bone_count(), " meshes ", names(r))
		for q in SHOTS:
			var n = q[0]
			for k in ap.get_animation_list(): if str(k).ends_with(q[0]): n = k
			ap.stop(); r.skel.reset_bone_poses()
			for i in 3: await process_frame
			var a = deg_to_rad(q[2]); var sk = r.skel; var c: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone(q[3])).origin + Vector3(0, q[5], 0)
			cam.global_position = c + Vector3(sin(a), .02, -cos(a)) * q[4]; sun.global_position = c + Vector3(sin(a - .6), .9, -cos(a - .6)) * 5; sun.look_at(c); cam.look_at(c); await shot("S_%s_%s" % [id, q[6]])
		r.free()
var SHOTS = [["-", 0, 0.0, "spine_01", 6.4, -.22, "tf"], ["-", 0, 90.0, "spine_01", 6.4, -.22, "ts"], ["-", 0, 180.0, "spine_01", 6.4, -.22, "tb"], ["-", 0, 35.0, "spine_01", 6.4, -.22, "tq"], ["-", 0, 0.0, "head", 1.5, -.06, "hf"], ["-", 0, 90.0, "head", 1.5, -.06, "hs"], ["-", 0, 180.0, "head", 1.5, -.06, "hb"], ["-", 0, 35.0, "head", 1.5, -.06, "hq"]]
