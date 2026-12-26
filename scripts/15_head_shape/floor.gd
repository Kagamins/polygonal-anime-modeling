extends SceneTree
# lowest foot-bone height over whole clips, Jef and Mike side by side
func _initialize(): run()
func run():
	var L=["idle_loop","walk","jog","sprint","km_idle","km_walk","km_run","kv_melee_combatidle1h01","kv_basic_walk01_forward","kv_basic_run01_forward","kv_basic_sprint01_forward","kv_basic_idle01","crouch_idle","km_blade_h1","km_g_great_AT1","kv_soldier_rifle_aim01","death01"]
	for w in ["tripo_protag","jefnew"]:
		var s=load("res://%s.scn"%w).instantiate(); root.add_child(s); await process_frame; var ap=s.find_children("*","AnimationPlayer",true,false)[0]; var sk=s.find_children("*","Skeleton3D",true,false)[0]
		for lb in ["kv","km"]: ap.add_animation_library(lb,load("res://tripo_protag_%s.res"%lb))
		var r0={}
		for b in ["foot_l","foot_r","ball_l","ball_r"]: r0[b]=sk.get_bone_global_rest(sk.find_bone(b)).origin.y
		print(w," ankle at rest ",r0.foot_l)
		for c in L:
			for an in ap.get_animation_list():
				if String(an).get_file().begins_with(c):
					ap.play(an); var A=ap.get_animation(an); var lo=9.0; var hi=-9.0
					for i in 24:
						ap.seek(A.length*i/24.0,true); await process_frame; var m=9.0
						for b in r0: m=min(m,sk.get_bone_global_pose(sk.find_bone(b)).origin.y-r0[b])
						lo=min(lo,m); hi=max(hi,m)
					print("  %-32s lowest %.3f .. %.3f"%[an,lo,hi]); break
	quit()
