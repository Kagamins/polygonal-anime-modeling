extends SceneTree
# file.glb prefix clip:az:frames(list) ...   springs on, 60 steps a second, capsule colliders on legs and trunk
func _initialize(): call_deferred("go")
var m; var sk: Skeleton3D; var ap: AnimationPlayer; var cam: Camera3D
func caps(p, bone, r, h, off):
	var c = SpringBoneCollisionCapsule3D.new(); p.add_child(c); c.bone_name = bone; c.radius = r; c.height = h; c.position_offset = off
	return c
func go():
	var a = OS.get_cmdline_user_args(); var W = int(OS.get_environment("W")); var H = int(OS.get_environment("H"))
	root.size = Vector2i(W, H); root.msaa_3d = Viewport.MSAA_4X
	var env = WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color("e9edf4"); root.add_child(env)
	var st = GLTFState.new(); var ld = GLTFDocument.new(); ld.append_from_file(a[0], st); m = ld.generate_scene(st); root.add_child(m)
	var V = load("res://view_mat.gd").new(); V.dress(m)
	sk = m.find_children("*", "Skeleton3D", true, false)[0]; ap = m.find_children("*", "AnimationPlayer", true, false)[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var sim = SpringBoneSimulator3D.new(); sk.add_child(sim)
	var ch = {}
	for i in sk.get_bone_count():
		var n = sk.get_bone_name(i)
		if n.begins_with("Acc_") and n.ends_with("_0"): ch[n.trim_suffix("_0")] = 1
	sim.setting_count = ch.size(); var k = 0
	for n in ch:
		sim.set_root_bone_name(k, n + "_0"); sim.set_end_bone_name(k, n + "_tip"); var hair = n.contains("Hair")
		sim.set_stiffness(k, 3.0 if hair else 1.2); sim.set_drag(k, 0.8 if hair else 0.5); sim.set_gravity(k, 0.35 if hair else 0.4); sim.set_radius(k, 0.03 if hair else 0.035)
		sim.set_enable_all_child_collisions(k, true); k += 1
	for s in ["l", "r"]:
		caps(sim, "thigh_" + s, .105, .50, sk.get_bone_global_rest(sk.find_bone("thigh_" + s)).basis.inverse() * ((sk.get_bone_global_rest(sk.find_bone("calf_" + s)).origin - sk.get_bone_global_rest(sk.find_bone("thigh_" + s)).origin) * .5))
		caps(sim, "calf_" + s, .12, .46, sk.get_bone_global_rest(sk.find_bone("calf_" + s)).basis.inverse() * ((sk.get_bone_global_rest(sk.find_bone("foot_" + s)).origin - sk.get_bone_global_rest(sk.find_bone("calf_" + s)).origin) * .45))
	for c in sim.find_children("*", "SpringBoneCollisionCapsule3D", true, false):
		var b = sk.find_bone(c.bone_name); var d = (sk.get_bone_global_rest(b).basis.orthonormalized().inverse() * (sk.get_bone_global_rest(sk.find_bone(("calf_" if str(c.bone_name).begins_with("thigh") else "foot_") + str(c.bone_name).right(1))).origin - sk.get_bone_global_rest(b).origin)).normalized()
		c.rotation_offset = Quaternion(Vector3.UP, d)
	cam = Camera3D.new(); root.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.current = true
	var out = 0
	for q in a.slice(2):   # clip:az0:degrees per second:seconds:size
		var p = q.split(":"); ap.stop(); sk.reset_bone_poses(); ap.play(p[0]); var L = ap.current_animation_length; var N = int(float(p[3]) * 60); sim.reset()
		for f in range(-40, N):
			var tt = f / 60.0
			ap.seek(fposmod(tt, L) if p[0].contains("loop") else clampf(fposmod(maxf(tt, 0.0), L + .35), 0, L), true)
			var want = f >= 0 and f % 2 == 0
			if want:
				var az = deg_to_rad(float(p[1]) + float(p[2]) * tt); var pv = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("pelvis"))).origin; var c = Vector3(pv.x, float(p[4]) * .455, pv.z)
				cam.size = float(p[4]); cam.look_at_from_position(c + Vector3(sin(az), .08, cos(az)) * 5, c)
			await process_frame
			if want:
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [a[1], out], .92); out += 1
	quit()
