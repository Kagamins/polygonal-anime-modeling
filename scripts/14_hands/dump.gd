# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Godot: skeleton and every surface that touches the hands, as raw arrays. args: srcdir outdir ids...
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
extends SceneTree
# dump.gd srcdir outdir ids... : skeleton, every surface that touches a hand or finger bone, and a few clip poses
const F=["index","middle","ring","pinky","thumb"]
func hb(n): 
	for f in F: if n.begins_with(f+"_0"): return true
	return n.begins_with("hand_") or HB.has(n)
var HB={}
func _init():
	var a=OS.get_cmdline_user_args()
	for id in a.slice(2): one(a[0]+"/"+id+".scn",a[1]+"/"+id)
	quit()
func one(p,out):
	DirAccess.make_dir_recursive_absolute(out); var s=load(p).instantiate(); var sk:Skeleton3D=s.find_children("*","Skeleton3D",true,false)[0]
	var J={"bones":[],"meshes":[],"poses":[],"clips":[]}
	for i in sk.get_bone_count(): J.bones.append([sk.get_bone_name(i),sk.get_bone_parent(i),xf(sk.get_bone_global_rest(i))])
	HB={}
	for i in sk.get_bone_count():
		var q=i
		while q>=0:
			if sk.get_bone_name(q) in ["hand_l","hand_r","palm.L","palm.R"]: HB[sk.get_bone_name(i)]=1; break
			q=sk.get_bone_parent(q)
	var k=0
	for m in s.find_children("*","MeshInstance3D",true,false):
		if m.skin==null: continue
		var binds=[]; var any=false; var hs={}
		for i in m.skin.get_bind_count():
			var n=str(m.skin.get_bind_name(i)); if n=="": n=sk.get_bone_name(m.skin.get_bind_bone(i))
			binds.append([n,xf(m.skin.get_bind_pose(i))]); if hb(n): hs[i]=1
		for si in m.mesh.get_surface_count():
			var A=m.mesh.surface_get_arrays(si); var hit=false
			for q in A[10].size(): if A[11][q]>0.05 and hs.has(A[10][q]): hit=true; break
			var f="m%03d"%k; k+=1
			if hit:
				put(out+"/"+f+".v",A[0].to_byte_array()); put(out+"/"+f+".n",A[1].to_byte_array()); put(out+"/"+f+".b",PackedInt32Array(A[10]).to_byte_array()); put(out+"/"+f+".w",A[11].to_byte_array()); put(out+"/"+f+".i",A[12].to_byte_array())
			J.meshes.append({"name":m.name,"surf":si,"f":f,"hit":hit,"nv":A[0].size(),"nt":A[12].size()/3,"shapes":m.mesh.get_blend_shape_count(),"stride":A[10].size()/A[0].size(),"binds":binds,"xf":xf(m.transform)})
	put(out+"/meta.json",JSON.stringify(J).to_utf8_buffer()); print("D ",p.get_file()," meshes ",k); s.free()
func put(p,b): FileAccess.open(p,FileAccess.WRITE).store_buffer(b)
func xf(t): return [t.basis.x.x,t.basis.x.y,t.basis.x.z,t.basis.y.x,t.basis.y.y,t.basis.y.z,t.basis.z.x,t.basis.z.y,t.basis.z.z,t.origin.x,t.origin.y,t.origin.z]
