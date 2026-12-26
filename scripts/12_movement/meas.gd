# helpers to measure posture and feet of a clip on a body
extends SceneTree
const KD="project/game/assets/characters/"
var sk:Skeleton3D; var ap:AnimationPlayer
func P(b): 
	return sk.get_bone_global_pose(sk.find_bone(b)).origin
func load_body(id):
	var n=load("res://data/studio_cast/%s.scn"%id).instantiate(); root.add_child(n)
	sk=n.find_children("*","Skeleton3D",true,false)[0]
	ap=n.find_children("*","AnimationPlayer",true,false)[0]
	ap.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	return n
func tilt(a,b): # forward lean deg (+ = forward) in the side plane; model faces +Z
	var d=b-a; return rad_to_deg(atan2(d.z,d.y))
func roll(a,b):
	var d=b-a; return rad_to_deg(atan2(d.y,abs(d.x)))
func m(tag,clip):
	if not ap.has_animation(clip): print("   -- no ",clip); return
	var L=ap.get_animation(clip).length; ap.play(clip)
	var s={"trunk":0.0,"upper":0.0,"neck":0.0,"headfwd":0.0,"knee":0.0,"elbowout":0.0}; var hr=[]; var hx=[]; var hy=[]; var sr=[]; var fx=[]; var py=[]; var N=40
	var wr=[]; var kn=[]
	for i in N:
		ap.seek(L*i/N,true); sk.force_update_all_bone_transforms()
		s.trunk+=tilt(P("pelvis"),P("neck_01"))/N; s.upper+=tilt(P("spine_02"),P("neck_01"))/N; s.neck+=tilt(P("neck_01"),P("head"))/N
		s.headfwd+=(P("head").z-P("pelvis").z)*100/N
		hr.append(roll(P("thigh_r"),P("thigh_l"))); hy.append(rad_to_deg(atan2((P("thigh_l")-P("thigh_r")).z,abs((P("thigh_l")-P("thigh_r")).x)))); hx.append(P("pelvis").x*100); py.append(P("pelvis").y*100)
		sr.append(roll(P("upperarm_r"),P("upperarm_l")))
		fx.append(abs(P("foot_l").x-P("foot_r").x)*100)
		wr.append((abs(P("hand_l").x-P("pelvis").x)+abs(P("hand_r").x-P("pelvis").x))*50)
		for q in ["l","r"]:
			var a=P("thigh_"+q)-P("calf_"+q); var b=P("foot_"+q)-P("calf_"+q); kn.append(180-rad_to_deg(a.angle_to(b)))
	var avg=func(x): var t=0.0; for v in x: t+=v
	var ff=0.0; for v in fx: ff+=v/fx.size()
	var ww=0.0; for v in wr: ww+=v/wr.size()
	print("   %-26s trunk %5.1f upper %5.1f neck %5.1f head-fwd %5.1fcm | hip roll ±%.1f yaw ±%.1f sway ±%.1fcm bob %.1f | shoulder roll ±%.1f | feet apart avg %.1f min %.1f | wrists %.1f | knee min %.0f | hipY %.1f L %.2f"%[tag,s.trunk,s.upper,s.neck,s.headfwd,(hr.max()-hr.min())/2,(hy.max()-hy.min())/2,(hx.max()-hx.min())/2,py.max()-py.min(),(sr.max()-sr.min())/2,ff,fx.min(),ww,kn.min(),py.max(),L])
func _initialize(): call_deferred("go")
func go():
	var ref={}
	for id in ["tripo_protag","tripo_solia","tripo_jokerina","tripo_cyberagent","tripo_griffena","tripo_vicky","tripo_silver","royal_heart","new_blonde_hunter","new_purple_hunter","base_female"]:
		var n=load_body(id)
		var w=0.0; var o=0.0; var wb=""
		for i in sk.get_bone_count():
			var b=sk.get_bone_name(i); var r=sk.get_bone_rest(i)
			if id=="tripo_protag": ref[b]=r
			elif ref.has(b) and not b.begins_with("Acc"):
				var a=rad_to_deg(ref[b].basis.get_rotation_quaternion().angle_to(r.basis.get_rotation_quaternion())); if a>w: w=a; wb=b
				o=max(o,ref[b].origin.distance_to(r.origin))
		print(id," bones ",sk.get_bone_count()," rest vs Mike: turn ",snapped(w,.1)," ",wb," offset ",snapped(o,.001))
		sk.reset_bone_poses(); print("   REST trunk %.1f upper %.1f neck %.1f"%[tilt(P("pelvis"),P("neck_01")),tilt(P("spine_02"),P("neck_01")),tilt(P("neck_01"),P("head"))])
		for src in ([id,"tripo_protag"] if id!="tripo_protag" else [id]):
			for lib in ["km","kv"]:
				var p=KD+src+"_"+lib+".res"
				if not FileAccess.file_exists(p): continue
				if ap.has_animation_library(lib+src): continue
				ap.add_animation_library(lib+src,load(p))
				for c in (["km_idle","km_walk","km_runc","km_run2","km_run"] if lib=="km" else ["kv_basic_idle01","kv_basic_walk01_forward","kv_basic_run01_forward","kv_basic_sprint01_forward"]):
					m(src.replace("tripo_","").left(8)+":"+c.replace("_forward",""),lib+src+"/"+c)
		for c in ["idle_loop_fit","walk_loop_fit","sprint_loop_fit"]:
			for l in ap.get_animation_list():
				if l.ends_with(c) and not l.contains("km") : m("own:"+c,l); break
		n.free()
	quit()
