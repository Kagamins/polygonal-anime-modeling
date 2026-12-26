extends SceneTree
# pair.gd outdir seg... ; seg = body|libA|clipA|speedA|libB|clipB|speedB|seconds|az0|azspeed|size[|holdA|holdB]   renders A (now) left, B (new) right, hair springs on, floor moving at the clip's speed
const W=540; const H=720
func _initialize(): call_deferred("go")
func vp():
	var v=SubViewport.new(); v.size=Vector2i(W,H); v.own_world_3d=true; v.msaa_3d=Viewport.MSAA_4X; v.render_target_update_mode=SubViewport.UPDATE_ALWAYS; root.add_child(v)
	var env=WorldEnvironment.new(); env.environment=Environment.new(); env.environment.background_mode=Environment.BG_COLOR; env.environment.background_color=Color("e9edf4"); env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color=Color(.8,.82,.9); env.environment.ambient_light_energy=.9; v.add_child(env)
	var sun=DirectionalLight3D.new(); v.add_child(sun); sun.rotation_degrees=Vector3(-40,35,0); sun.light_energy=.8
	var g=MeshInstance3D.new(); var pm=PlaneMesh.new(); pm.size=Vector2(40,40); g.mesh=pm; var sh=Shader.new(); sh.code="shader_type spatial; render_mode unshaded; uniform float off; varying vec3 w; void vertex(){w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;} void fragment(){float c=mod(floor(w.x*2.)+floor((w.z+off)*2.),2.); float d=smoothstep(2.,7.,length(w.xz)); ALBEDO=mix(mix(vec3(.60,.65,.74),vec3(.70,.75,.83),c),vec3(.81,.846,.905),d);}"
	var m=ShaderMaterial.new(); m.shader=sh; g.material_override=m; v.add_child(g)
	var cam=Camera3D.new(); v.add_child(cam); cam.fov=24; cam.current=true
	return [v,m,cam]
func springs(sk):
	var ch=[]
	for i in sk.get_bone_count():
		var n=sk.get_bone_name(i)
		if n.begins_with("Acc_") and n.ends_with("_0") and sk.find_bone(n.trim_suffix("_0")+"_tip")>=0: ch.append([n,n.trim_suffix("_0")+"_tip",n])
		for w in ["Fan","Side","Peak","Sickle","Flick"]:
			if n.begins_with(w) and n.ends_with("0") and sk.find_bone(n.left(-1)+"2")>=0: ch.append([n,n.left(-1)+"2",""])
	if ch.is_empty(): return null
	var sim=SpringBoneSimulator3D.new(); sk.add_child(sim); sim.setting_count=ch.size()
	for k in ch.size():
		sim.set_root_bone_name(k,ch[k][0]); sim.set_end_bone_name(k,ch[k][1]); var st=3.0; var dr=.8; var gr=.3
		var m=RegEx.create_from_string("k(\\d+)d(\\d+)g(\\d+)").search(ch[k][2])
		if m: st=float(m.get_string(1))/10; dr=float(m.get_string(2))/100; gr=float(m.get_string(3))/100
		sim.set_stiffness(k,st); sim.set_drag(k,dr); sim.set_gravity(k,gr); sim.set_radius(k,.03)
	return sim
func go():
	var a=OS.get_cmdline_user_args(); var V=[vp(),vp()]; var out=0
	for e in a.slice(1):
		var q=e.split("|"); var S=[]
		for s in 2:
			var n=load("res://data/studio_cast/%s.scn"%q[0]).instantiate(); V[s][0].add_child(n); var sk=n.find_children("*","Skeleton3D",true,false)[0]; var ap=n.find_children("*","AnimationPlayer",true,false)[0]
			ap.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.add_animation_library("x",load(q[1+s*3])); ap.play("x/"+q[2+s*3]); springs(sk)
			var hold=null; if q.size()>11+s and q[11+s]!="": hold=ap.get_animation("x/"+q[11+s])
			S.append([n,sk,ap,ap.current_animation_length,float(q[3+s*3]),hold])
		var N=int(float(q[7])*60)
		for f in range(-45,N):
			var t=f/60.0
			for s in 2:
				var r=S[s]; r[2].seek(fposmod(t,r[3]),true); V[s][1].set_shader_parameter("off",-t*r[4] if false else t*r[4])
				if r[5]!=null:
					for i in r[5].get_track_count():
						if r[5].track_get_type(i)!=Animation.TYPE_ROTATION_3D: continue
						var b=str(r[5].track_get_path(i)).get_slice(":",1); var w=0.0
						if RegEx.create_from_string("clav|arm|hand|thumb|index|middle|ring|pinky").search(b): w=.95
						elif b=="spine_03": w=.65*.7
						elif b.begins_with("spine"): w=.35*.7
						elif b=="neck_01": w=.4*.7
						elif b=="head": w=.25*.7
						if w>0: var bi=r[1].find_bone(b); r[1].set_bone_pose_rotation(bi,r[1].get_bone_pose_rotation(bi).slerp(r[5].rotation_track_interpolate(i,fposmod(t,r[5].length)),w))
				var az=deg_to_rad(float(q[8])+float(q[9])*t); var c=Vector3(0,float(q[10])*.47,0); V[s][2].look_at_from_position(c+Vector3(sin(az),.16,cos(az))*float(q[10])*2.75,c)
			for s in 2: V[s][0].render_target_update_mode=SubViewport.UPDATE_ONCE if (f>=0 and f%2==0) else SubViewport.UPDATE_DISABLED
			await process_frame
			if f>=0 and f%2==0:
				await RenderingServer.frame_post_draw
				for s in 2: V[s][0].get_texture().get_image().save_jpg("%s/%s%04d.jpg"%[a[0],["a","b"][s],out],.92)
				out+=1
		print("T: ",q[0]," ",out)
		for r in S: r[0].free()
	quit()
