# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Godot: proves that nothing but the hands changed. Paths inside.
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
extends SceneTree
func _init():
	var tot=0
	for id in OS.get_cmdline_user_args():
		var a=load("work/hf/orig/"+id+".scn").instantiate(); var b=load("work/hf/new/"+id+".scn").instantiate(); var bad=[]
		var A=[a]+a.find_children("*","",true,false); var B=[b]+b.find_children("*","",true,false)
		if A.size()!=B.size(): bad.append("nodes")
		for i in mini(A.size(),B.size()):
			if str(a.get_path_to(A[i]))!=str(b.get_path_to(B[i])) or A[i].get_class()!=B[i].get_class() or str(A[i].get_meta_list())!=str(B[i].get_meta_list()): bad.append("node "+A[i].name)
			if A[i] is Node3D and not A[i].transform.is_equal_approx(B[i].transform): bad.append("xf "+A[i].name)
			if A[i] is MeshInstance3D:
				var x=A[i].mesh.get("_surfaces"); var y=B[i].mesh.get("_surfaces"); var ch=false
				for s in x.size():
					for k in x[s]:
						if k in ["vertex_data","skin_data","aabb","bone_aabbs"]:
							if x[s][k]!=y[s][k]: ch=true
						elif k=="material":
							var ta=x[s][k]; var tb=y[s][k]
							if (ta==null)!=(tb==null): bad.append("mat")
							elif ta:
								for p in ta.get_property_list():
									if p.usage&PROPERTY_USAGE_STORAGE and not (ta.get(p.name) is Object) and ta.get(p.name)!=tb.get(p.name) and p.name!="resource_scene_unique_id" and p.name!="resource_path": bad.append("mat "+p.name)
									elif ta.get(p.name) is Texture2D and (ta.get(p.name).get_size()!=tb.get(p.name).get_size()): bad.append("tex "+p.name)
						elif x[s][k]!=y[s][k]: bad.append(str(A[i].name)+" "+k)
				if ch: tot+=1; if not (str(A[i].name)[-2]=="_" ): bad.append("changed "+A[i].name)
			if A[i] is Skeleton3D:
				for k in A[i].get_bone_count():
					if A[i].get_bone_parent(k)!=B[i].get_bone_parent(k): bad.append("par")
					var g=A[i].get_bone_global_rest(k); var h=B[i].get_bone_global_rest(k); var n=str(B[i].get_bone_name(k)).to_lower()
					if not g.is_equal_approx(h):
						var ok=false
						for f in ["index","middle","ring","pinky","thumb","guard","dispatch","blade","lefthand","righthand"]: if n.contains(f): ok=true
						if not ok: bad.append("bone "+n)
			if A[i] is AnimationPlayer:
				if str(A[i].get_animation_list())!=str(B[i].get_animation_list()): bad.append("clips")
				var c=A[i].get_animation_list()[3]; if A[i].get_animation(c).get_track_count()!=B[i].get_animation(c).get_track_count() or not is_equal_approx(A[i].get_animation(c).length,B[i].get_animation(c).length): bad.append("tracks")
		if bad: print("X ",id," ",bad.size()," ",bad.slice(0,6))
		a.free(); b.free()
	print("X done, changed surfaces ",tot); quit()
