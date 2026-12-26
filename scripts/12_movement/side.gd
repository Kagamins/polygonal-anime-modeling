extends SceneTree
# one row per entry: body|lib.res or -|clip ; columns = frames, side view then a front view
const KD="project/game/assets/characters/"
func _initialize(): call_deferred("go")
func go():
	var a=OS.get_cmdline_user_args(); var out=a[0]; var W=300; var H=460
	root.size=Vector2i(W,H); root.msaa_3d=Viewport.MSAA_4X
	var env=WorldEnvironment.new(); env.environment=Environment.new(); env.environment.background_mode=Environment.BG_COLOR; env.environment.background_color=Color("e9edf4")
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color=Color(.8,.82,.9); env.environment.ambient_light_energy=.9; root.add_child(env)
	var sun=DirectionalLight3D.new(); root.add_child(sun); sun.rotation_degrees=Vector3(-40,35,0); sun.light_energy=.8
	var gl=MeshInstance3D.new(); var bm=BoxMesh.new(); bm.size=Vector3(3,.004,3); gl.mesh=bm; gl.position.y=-.002; var gm=StandardMaterial3D.new(); gm.albedo_color=Color("b8c2d0"); gm.shading_mode=0; gl.material_override=gm; root.add_child(gl)
	var cam=Camera3D.new(); root.add_child(cam); cam.projection=Camera3D.PROJECTION_ORTHOGONAL; cam.current=true; cam.size=2.15
	var r=0
	for e in a.slice(1):
		var q=e.split("|"); var n; var idle=q[2].contains("idle")
		if q[0].ends_with(".glb"):
			var st=GLTFState.new(); var ld=GLTFDocument.new(); ld.append_from_file(q[0],st); n=ld.generate_scene(st)
		else: n=load("res://data/studio_cast/%s.scn"%q[0]).instantiate()
		root.add_child(n)
		var sk=n.find_children("*","Skeleton3D",true,false)[0]; var ap=n.find_children("*","AnimationPlayer",true,false)[0]
		ap.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		var c=q[2]
		if q[1]!="-":
			var p=q[1] if q[1].contains("/") else KD+q[1]
			ap.add_animation_library("x",load(p)); c="x/"+c
		var L=ap.get_animation(c).length; ap.play(c)
		var lo=9.0; var rl=sk.get_bone_global_rest(sk.find_bone("ball_l")).origin.y
		for i in 40:
			ap.seek(L*i/40,true); sk.force_update_all_bone_transforms()
			lo=min(lo,min(sk.get_bone_global_pose(sk.find_bone("ball_l")).origin.y,sk.get_bone_global_pose(sk.find_bone("ball_r")).origin.y))
		print("T: ",e," lowest toe joint vs rest ",snapped((lo-rl)*100,.1),"cm  rest pelvis ",snapped(sk.get_bone_global_rest(sk.find_bone("pelvis")).origin.y,.001))
		for k in 6:
			ap.seek(L*(k%4)/4.0 if k<4 else L*(k-4)*.25,true)
			var az=[0.0,.7,PI/2,PI,-.7,.35][k] if OS.has_environment("TURN") else (PI/2 if k<4 else (0.0 if k==4 else PI))
			cam.look_at_from_position(Vector3(sin(az)*5,.93,cos(az)*5),Vector3(0,.93,0))
			await process_frame; await process_frame; await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s_%02d_%d.png"%[out,r,k])
		n.free(); r+=1
	quit()
