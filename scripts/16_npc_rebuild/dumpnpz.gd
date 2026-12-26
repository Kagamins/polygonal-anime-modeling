extends SceneTree
# dump a studio scene: out dir with meta.json + raw float/int arrays, textures png
func _init():
	var a=OS.get_cmdline_user_args(); var out=a[1]; DirAccess.make_dir_recursive_absolute(out)
	var s=load(a[0]).instantiate(); var sk:Skeleton3D=s.find_children("*","Skeleton3D",true,false)[0]
	var J={"bones":[],"meshes":[],"mats":[]}
	for i in sk.get_bone_count():
		J.bones.append([sk.get_bone_name(i),sk.get_bone_parent(i),xf(sk.get_bone_global_rest(i))])
	var mats=[]; var k=0
	for m in s.find_children("*","MeshInstance3D",true,false):
		var binds=[]
		for i in m.skin.get_bind_count():
			var n=m.skin.get_bind_name(i)
			binds.append([n if n!=&"" else sk.get_bone_name(m.skin.get_bind_bone(i)),xf(m.skin.get_bind_pose(i))])
		for si in m.mesh.get_surface_count():
			var A=m.mesh.surface_get_arrays(si); var f="m%03d"%k; k+=1
			put(out+"/"+f+".v",A[0].to_byte_array()); put(out+"/"+f+".n",A[1].to_byte_array())
			if A[4]!=null: put(out+"/"+f+".uv",A[4].to_byte_array())
			if A[5]!=null: put(out+"/"+f+".uv2",A[5].to_byte_array())
			put(out+"/"+f+".b",PackedInt32Array(A[10]).to_byte_array()); put(out+"/"+f+".w",A[11].to_byte_array())
			put(out+"/"+f+".i",A[12].to_byte_array())
			var bs=[]; var B=m.mesh.surface_get_blend_shape_arrays(si)
			for i in B.size(): bs.append(m.mesh.get_blend_shape_name(i)); put(out+"/"+f+".s%02d"%i,B[i][0].to_byte_array())
			var mt=m.mesh.surface_get_material(si); var mi=mats.find(mt)
			if mi<0: mi=mats.size(); mats.append(mt)
			J.meshes.append({"name":m.name,"f":f,"shapes":bs,"mode":m.mesh.blend_shape_mode,"mat":mi,"binds":binds,"stride":A[10].size()/A[0].size()})
	var tx={}
	for i in mats.size():
		var t=mats[i]; var r={"name":t.resource_name,"cull":t.cull_mode,"transp":t.transparency,"rough":t.roughness,"metal":t.metallic}
		for p in ["albedo_texture","normal_texture","roughness_texture","metallic_texture","emission_texture"]:
			var x=t.get(p)
			if x:
				if not tx.has(x):
					tx[x]="t%d.png"%tx.size(); var im=x.get_image(); 
					if im.is_compressed(): im.decompress()
					im.save_png(out+"/"+tx[x])
				r[p]=tx[x]
		J.mats.append(r)
	J["id"]=str(s.get_meta("studio_id",""))
	J["pm"]=sk.get_meta("playable_motion",{})
	put(out+"/meta.json",JSON.stringify(J).to_utf8_buffer()); quit()
func put(p,b): FileAccess.open(p,FileAccess.WRITE).store_buffer(b)
func xf(t): return [t.basis.x.x,t.basis.x.y,t.basis.x.z,t.basis.y.x,t.basis.y.y,t.basis.y.z,t.basis.z.x,t.basis.z.y,t.basis.z.z,t.origin.x,t.origin.y,t.origin.z]
