extends "res://meas.gd"
# measures every fem clip: posture vs rest, feet, slide, seam
func go():
	var F="work/fem/"
	for id in ["tripo_silver","tripo_solia","tripo_vicky","tripo_jokerina","tripo_cyberagent","tripo_griffena","royal_heart"]:
		var n=load_body(id); sk.reset_bone_poses(); sk.force_update_all_bone_transforms(); var rt=tilt(P("pelvis"),P("neck_01")); var rn=tilt(P("neck_01"),P("head"))
		var ry=[P("foot_l").y,P("ball_l").y]; var lib=load(F+id+"_fem.res"); ap.add_animation_library("f",lib); var spd=lib.get_meta("speed")
		for c in ["fem_idle","fem_walk","fem_jog","fem_run","fem_sprint"]:
			var L=lib.get_animation(c).length; ap.play("f/"+c); var N=int(round(L*60)); var t=0.0; var ne=0.0; var hr=[]; var lo=[9.,9.]; var sl=[]; var pv=[null,null]; var seam=0.0; var jump=0.0; var jb=""; var last={}; var first={}; var fx=0.0; var sy=[]; var kn=[]
			for i in N+1:
				ap.seek(min(L*i/N,L-.0001),true); sk.force_update_all_bone_transforms()
				t+=(tilt(P("pelvis"),P("neck_01"))-rt)/(N+1); ne+=(tilt(P("neck_01"),P("head"))-rn)/(N+1); hr.append(roll(P("thigh_r"),P("thigh_l"))); fx+=abs(P("foot_l").x-P("foot_r").x)*100/(N+1)
				var ua=P("upperarm_l")-P("upperarm_r"); sy.append(rad_to_deg(atan2(ua.z,ua.x)))
				for s in 2:
					var q=["_l","_r"][s]; lo[0]=min(lo[0],P("foot"+q).y-ry[0]); lo[1]=min(lo[1],P("ball"+q).y-ry[1])
					var b=P("ball"+q); if pv[s]!=null and b.y-ry[1]<.012 and pv[s].y-ry[1]<.012: sl.append(abs((pv[s].z-b.z)*60-spd[c])*100)
					pv[s]=b
				for b in ["pelvis","spine_03","head","upperarm_l","lowerarm_r","thigh_l","calf_r","foot_l"]:
					var q=sk.get_bone_global_pose(sk.find_bone(b)).basis.get_rotation_quaternion(); 
					if i==0: first[b]=q
					if last.has(b) and rad_to_deg(last[b].angle_to(q))>jump: jump=rad_to_deg(last[b].angle_to(q)); jb=b+"@"+str(i)
					last[b]=q
			for b in first: seam=max(seam,rad_to_deg(last[b].angle_to(first[b])))
			sl.sort(); print("C: %-18s %-10s trunk %5.1f neck %5.1f | hips roll ±%4.1f shoulders turn ±%4.1f feet apart %4.1f | lowest ankle %4.1f toe %4.1f cm | slide %.0f cm/s of %.2f | seam %.1f° fastest %.0f°/frame %s"%[id,c,t,ne,(hr.max()-hr.min())/2,(sy.max()-sy.min())/2,fx,lo[0]*100,lo[1]*100,sl[sl.size()/2] if sl.size() else -1,spd[c],seam,jump,jb])
		n.free()
	if OS.has_environment("HOLD"):
		for pr in [["tripo_silver","tripo_silver_kv"],["tripo_solia","tripo_protag_kv"]]:
			load_body(pr[0]); sk.reset_bone_poses(); sk.force_update_all_bone_transforms(); var rt=tilt(P("spine_02"),P("neck_01")); var rn=tilt(P("neck_01"),P("head")); ap.add_animation_library("k",load(KD+pr[1]+".res"))
			for c in ["kv_melee_combatidle1h01","kv_melee_weaponhold2h01","kv_melee_weaponholdpolearm01","kv_soldier_weaponhold_rifle01","kv_archer_bowidle01","kv_melee_run01_forward","kv_spell_run01_forward"]:
				ap.play("k/"+c); ap.seek(.2,true); sk.force_update_all_bone_transforms(); print("C: HOLD ",pr[1]," ",c," upper lean ",snapped(tilt(P("spine_02"),P("neck_01"))-rt,.1)," neck ",snapped(tilt(P("neck_01"),P("head"))-rn,.1))
	quit()
