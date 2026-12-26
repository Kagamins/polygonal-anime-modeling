# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Godot: real clip poses (tracks written onto the bones; AnimationPlayer.seek alone left the rest pose).
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
extends SceneTree
# poses.gd scn out : global bone matrices of 14 clips x 5 frames
func _init():
	var a=OS.get_cmdline_user_args()
	for id in a.slice(2): one([a[0]+"/"+id+".scn",a[1]+"/"+id])
	quit()
func one(a):
	var s=load(a[0]).instantiate(); root.add_child(s); var sk:Skeleton3D=s.find_children("*","Skeleton3D",true,false)[0]; var ap:AnimationPlayer=s.find_children("*","AnimationPlayer",true,false)[0]
	var f=PackedFloat32Array(); var lab=[]
	for c in ["idle_loop_fit","walk_loop_fit","jog_fwd_loop_fit","sprint_loop_fit","crouch_idle_loop_fit","crouch_fwd_loop_fit","punch_cross_fit","sword_heavy_combo_fit","sword_regular_a_fit","roll_fit","sitting_idle_loop_fit","jump_start_fit","idle_foldarms_loop_fit","pistol_aim_neutral_fit"] if ap.has_animation("idle_loop_fit") else ap.get_animation_list():
		if not ap.has_animation(c): continue
		var an=ap.get_animation(c)
		for k in 2:
			sk.reset_bone_poses()
			for t in an.get_track_count():
				var b=sk.find_bone(str(an.track_get_path(t)).get_slice(":",1)); if b<0: continue
				var tm=an.length*(.1+.4*k)
				if an.track_get_type(t)==Animation.TYPE_ROTATION_3D: sk.set_bone_pose_rotation(b,an.rotation_track_interpolate(t,tm))
				elif an.track_get_type(t)==Animation.TYPE_POSITION_3D: sk.set_bone_pose_position(b,an.position_track_interpolate(t,tm))
			lab.append(c+"@"+str(k))
			for b in sk.get_bone_count():
				var x=sk.get_bone_global_pose(b); f.append_array([x.basis.x.x,x.basis.x.y,x.basis.x.z,x.basis.y.x,x.basis.y.y,x.basis.y.z,x.basis.z.x,x.basis.z.y,x.basis.z.z,x.origin.x,x.origin.y,x.origin.z])
	FileAccess.open(a[1]+"/poses.f",FileAccess.WRITE).store_buffer(f.to_byte_array()); FileAccess.open(a[1]+"/poses.json",FileAccess.WRITE).store_string(JSON.stringify(lab)); s.free()
