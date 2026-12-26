# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Godot: writes new rests, binds, bone names, points, normals and weights into the .scn. args: srcdir patchdir outdir ids...
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
extends SceneTree
# apply.gd srcdir patchdir outdir ids... : puts the corrected hands into the scenes, everything else untouched
func tf(a): return Transform3D(Vector3(a[0],a[1],a[2]),Vector3(a[3],a[4],a[5]),Vector3(a[6],a[7],a[8]),Vector3(a[9],a[10],a[11]))
func rd(p,k):
	var b=FileAccess.get_file_as_bytes(p); return b.to_float32_array() if k else b.to_int32_array()
func _init():
	var a=OS.get_cmdline_user_args()
	for id in a.slice(3): one(a[0]+"/"+id+".scn",a[1]+"/"+id,a[2]+"/"+id+".scn",id)
	quit()
func oct(n:Vector3)->Vector2:
	var s=absf(n.x)+absf(n.y)+absf(n.z); n/=s; var o=Vector2(n.x,n.y) if n.z>=0. else Vector2((1.-absf(n.y))*(1. if n.x>=0. else -1.),(1.-absf(n.x))*(1. if n.y>=0. else -1.)); return o*.5+Vector2(.5,.5)
func one(src,pat,dst,id):
	var J=JSON.parse_string(FileAccess.get_file_as_string(pat+"/patch.json")); var ps=load(src); var s=ps.instantiate(); var sk:Skeleton3D=s.find_children("*","Skeleton3D",true,false)[0]
	var rest={}; for n in J.rest: rest[n]=tf(J.rest[n])
	# parents before children
	for i in sk.get_bone_count():
		var n=sk.get_bone_name(i)
		if rest.has(n) or (sk.get_bone_parent(i)>=0 and rest.has(sk.get_bone_name(sk.get_bone_parent(i)))):
			var g=rest.get(n,sk.get_bone_global_rest(i)); var p=sk.get_bone_parent(i); var pg=rest.get(sk.get_bone_name(p),null); if pg==null: pg=sk.get_bone_global_rest(p)
			if not rest.has(n): print("CHILD LEFT ",id," ",n)
			var loc=pg.affine_inverse()*g; set_meta("l%d"%i,loc)
	for i in sk.get_bone_count():
		if has_meta("l%d"%i):
			var l=get_meta("l%d"%i); remove_meta("l%d"%i); sk.set_bone_rest(i,l); sk.reset_bone_pose(i)
	var skins={}
	for m in s.find_children("*","MeshInstance3D",true,false):
		if m.skin and not skins.has(m.skin):
			skins[m.skin]=1
			for i in m.skin.get_bind_count():
				var n=str(m.skin.get_bind_name(i))
				if n=="": n=sk.get_bone_name(m.skin.get_bind_bone(i))
				if J.bind.has(n): m.skin.set_bind_pose(i,tf(J.bind[n]))
				if J.rename.has(n) and m.skin.get_bind_name(i)!=&"": m.skin.set_bind_name(i,J.rename[n])
	for n in J.rename: sk.set_bone_name(sk.find_bone(n),J.rename[n])
	var by={}
	for m in s.find_children("*","MeshInstance3D",true,false): by[str(m.name)]=m
	var worst=0.
	for q in J.surf:
		var m=by[q.name]; var S=m.mesh.get("_surfaces"); var d=S[int(q.surf)]; assert(int(d.vertex_count)==int(q.nv))
		var v=rd(pat+"/"+q.f+".v",true); var nn=rd(pat+"/"+q.f+".n",true); var n=int(q.nv); var vd:PackedByteArray=d.vertex_data; var tang=vd.size()-n*20; assert(tang==0)
		var A=m.mesh.surface_get_arrays(int(q.surf)); var lo=Vector3.INF; var hi=-Vector3.INF
		for k in n:
			var p=Vector3(v[k*3],v[k*3+1],v[k*3+2]); lo=lo.min(p); hi=hi.max(p)
			var old=Vector2(vd.decode_u16(n*12+k*8)/65535.,vd.decode_u16(n*12+k*8+2)/65535.); worst=maxf(worst,(old-oct(A[1][k])).length())
			vd.encode_float(k*12,p.x); vd.encode_float(k*12+4,p.y); vd.encode_float(k*12+8,p.z)
			var o=oct(Vector3(nn[k*3],nn[k*3+1],nn[k*3+2]).normalized()); vd.encode_u16(n*12+k*8,int(round(clampf(o.x,0,1)*65535))); vd.encode_u16(n*12+k*8+2,int(round(clampf(o.y,0,1)*65535)))
		d.vertex_data=vd; var had:AABB=d.aabb; d.aabb=AABB(lo,hi-lo)
		if q.bones:
			var b=rd(pat+"/"+q.f+".b",false); var sd:PackedByteArray=d.skin_data; assert(sd.size()==n*16)
			for k in n:
				for j in 4: sd.encode_u16(k*16+j*2,b[k*4+j])
			d.skin_data=sd
		if d.has("bone_aabbs"):
			var BA=[]; for x in m.mesh.surface_get_arrays(0).size(): pass
			var nb=d.bone_aabbs.size(); var lo2=[]; var hi2=[]; var mx=nb
			var bb=rd(pat+"/"+q.f+".b",false)
			for k in n*4: if A[11][k]>0.: mx=maxi(mx,bb[k]+1)
			for k in mx: lo2.append(Vector3.INF); hi2.append(-Vector3.INF)
			for k in n:
				var p=Vector3(v[k*3],v[k*3+1],v[k*3+2])
				for j in 4: if A[11][k*4+j]>0.: var z=bb[k*4+j]; lo2[z]=lo2[z].min(p); hi2[z]=hi2[z].max(p)
			for k in mx: BA.append(AABB(lo2[k],hi2[k]-lo2[k]) if lo2[k].x<1e9 else AABB(Vector3.ZERO,Vector3(-1,-1,-1)))
			d.bone_aabbs=BA
		S[int(q.surf)]=d; var nm=m.mesh.get_blend_shape_count(); assert(nm==0 or not d.has("blend_shapes") or d.blend_shapes.size()==0,"shapes on hand")
		m.mesh.set("_surfaces",S)
	var out=PackedScene.new(); assert(out.pack(s)==OK); assert(ResourceSaver.save(out,dst,ResourceSaver.FLAG_COMPRESS)==OK); print("A ",id," oct check ",worst," surfs ",J.surf.size()); s.free()
