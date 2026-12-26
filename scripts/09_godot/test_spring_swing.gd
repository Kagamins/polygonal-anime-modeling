# polygonal-anime-modeling / scripts/09_godot/test_spring_swing.gd
# Origin: 18-19 Dec (original file gt/t14.gd).
# What: Spring chain swing per clip (angles) and frames; run with --fixed-fps 60. Env SHOTS, HAIR=k,d,g.
# Paths to set (relative to the folder you run from): work/gt/out/
# Run with Godot 4.x: godot --path <project> -s res://test_spring_swing.gd -- args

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
var mx = {}
var fr = 0
var sm = {}
var sk: Skeleton3D
var JB = []
var pmin: Vector3
var pmax: Vector3
var plast: Vector3
var pstep = 0.0
func measured():
	for b in JB:
		var i = sk.find_bone(b)
		var gp: Transform3D = sk.get_bone_global_pose(i); var rest: Transform3D = sk.get_bone_global_pose(sk.get_bone_parent(i)) * sk.get_bone_rest(i)
		var a = rad_to_deg(gp.basis.y.normalized().angle_to(rest.basis.y.normalized()))
		if fr >= 45: mx[b] = max(mx.get(b, 0.0), a); sm[b] = sm.get(b, 0.0) + a / 105.0
func tests():
	var R = load("res://scripts/rig.gd")
	var args = OS.get_cmdline_user_args(); var id = args[0]; var clips = args.slice(1)
	light(0.0); sun.light_energy = .5; sun.light_color = Color(1, .97, .92); env.environment.ambient_light_color = Color(.8, .84, .95); env.environment.ambient_light_energy = .5
	env.environment.background_color = Color(.36, .41, .5); env.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.environment.adjustment_enabled = false
	Engine.max_fps = 60
	for on in [true, false]:
		var r = R.new(); root3.add_child(r); r.setup("characters/" + id); r.set_process(false)
		sk = r.skel
		var ap: AnimationPlayer = r.find_children("*", "AnimationPlayer", true, false)[0]
		if on: print("T: ", id, " clips ", ap.get_animation_list().size(), " bones ", sk.get_bone_count(), "")
		JB = []
		for i in sk.get_bone_count():
			var bn = sk.get_bone_name(i)
			if (bn.begins_with("Acc_Bust") or bn.begins_with("Acc_Seat") or bn.begins_with("Acc_Hair")) and (bn.ends_with("_0") or bn.ends_with("_2")) and (not bn.begins_with("Acc_Hair") or bn.contains("Hair_4") or bn.contains("Hair_1_") or bn.contains("Hair_8")): JB.append(bn)
		var sim: SpringBoneSimulator3D = null
		for c in sk.get_children(): if c is SpringBoneSimulator3D: sim = c
		if sim == null: sim = load("res://scripts/rig/acc_springs.gd").attach(r)
		await process_frame
		if on: print("T: jiggle bones ", JB, " spring node ", sim.name if sim else "none", " chains ", sim.setting_count if sim else 0)
		var e = OS.get_environment("JIG").split(",", false)
		if sim and e.size() == 4:
			for k in sim.setting_count:
				var bust = sim.get_root_bone_name(k).begins_with("Acc_Bust"); sim.set_stiffness(k, float(e[0] if bust else e[2])); sim.set_drag(k, float(e[1] if bust else e[3]))
		var eh = OS.get_environment("HAIR").split(",", false)
		if sim and eh.size() == 3:
			for k2 in sim.setting_count:
				if sim.get_root_bone_name(k2).begins_with("Acc_Hair"):
					sim.set_stiffness(k2, float(eh[0])); sim.set_drag(k2, float(eh[1])); sim.set_gravity(k2, float(eh[2]))
		if on and sim: print("T: feel of chain 0: stiffness ", sim.get_stiffness(0), " drag ", sim.get_drag(0), " gravity ", sim.get_gravity(0))
		if not on: sim.influence = 0.0
		else: sk.skeleton_updated.connect(measured)
		if on and OS.get_environment("INFL") != "": sim.influence = float(OS.get_environment("INFL"))
		for cl in clips:
			var n = cl
			for k in ap.get_animation_list(): if str(k).ends_with(cl): n = k
			if not ap.has_animation(n): print("T: no ", n); continue
			mx = {}; sm = {}
			var L = ap.get_animation(n).length; ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR; ap.stop(); ap.play(n)
			for f in 150:
				fr = f
				ap.advance(1.0 / 60.0)
				if on and f >= 45:
					var pp: Vector3 = sk.get_bone_global_pose(sk.find_bone("pelvis")).origin
					if f == 45: pmin = pp; pmax = pp; plast = pp
					pmin = pmin.min(pp); pmax = pmax.max(pp); pstep = max(pstep, (pp - plast).length()); plast = pp
				await process_frame
				if f >= 90 and f % 10 == 0 and OS.get_environment("SHOTS") != "":
					var c: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("spine_02")).origin
					for v in [[55.0, "f"], [150.0, "b"]]:
						var a = deg_to_rad(v[0]); cam.global_position = c + Vector3(sin(a), .12, -cos(a)) * 2.3; sun.global_position = c + Vector3(sin(a - .6), .9, -cos(a - .6)) * 5; sun.look_at(c); cam.look_at(c)
						await RenderingServer.frame_post_draw
						root.get_texture().get_image().save_jpg("res://out/J_%s_%s_%s_%03d.jpg" % [cl, "on" if on else "off", v[1], f], .9)
			if on:
				var o = ""
				print("T: pelvis moved within ", pmax - pmin, " largest step in one frame ", snapped(pstep, .001)); pstep = 0.0
				for b in mx: o += "%s %.1f (avg %.1f)  " % [b, mx[b], sm[b]]
				print("T: ", cl, " playing ", ap.is_playing(), " at ", snapped(ap.current_animation_position, .01), " | swing in degrees, largest and average: ", o)
		r.free()
