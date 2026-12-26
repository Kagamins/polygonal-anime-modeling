extends SceneTree
## fem_bake.gd · Feminine movement for the women of the cast.
## Takes a source clip (world space), carries it onto a body, then rebuilds posture, hips, shoulders,
## arms and feet from the numbers in GAIT / BODY, and saves <body>_fem.res (an AnimationLibrary).
##   godot --headless --path . -s res://fem_bake.gd -- <out dir> <body,body,...>
## Angles: degrees in the character's own axes. pitch + = forward, yaw + = to her left, roll + = left side up.
const FPS := 30.0
const TRUNK := ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head"]
const POINT := {"pelvis": "spine_01", "spine_01": "spine_02", "spine_02": "spine_03", "spine_03": "neck_01", "neck_01": "head",
	"clavicle_l": "upperarm_l", "clavicle_r": "upperarm_r", "upperarm_l": "lowerarm_l", "upperarm_r": "lowerarm_r",
	"lowerarm_l": "hand_l", "lowerarm_r": "hand_r", "hand_l": "middle_01_l", "hand_r": "middle_01_r",
	"thigh_l": "calf_l", "thigh_r": "calf_r", "calf_l": "foot_l", "calf_r": "foot_r", "foot_l": "ball_l", "foot_r": "ball_r"}
const U := "project/"
const SRC := {
	"kim": [U + "motion/tripo_solia_km.glb", ""],
	"kev": ["res://data/studio_cast/tripo_silver.scn", U + "game/assets/characters/tripo_silver_kv.res"],
	"skm": ["res://data/studio_cast/tripo_silver.scn", U + "game/assets/characters/tripo_silver_km.res"]}
## pitch: mean of each trunk bone; gp / gy / gr: how much of the source's own pitch / yaw / roll swing stays, per bone
## stance: half the distance between the feet (cm); arm: [adduct, forward, elbow, hand flare]; clav: [back, down]
const GAIT := {
	"fem_idle":   {"src": "kim", "clip": "km_idle", "pitch": [4, 0, -3, -5, 4, 1], "gp": 1.0, "gy": [1,1,1,1,1,1], "gr": [1,1,1,1,1,1], "still": true,
		"pose_y": [-7, -4, 0, 4, 2, 2], "pose_r": [-6.5, -2.0, 2.5, 4.5, 0, -2.5], "shift": [-3.6, 0], "feet": [[9.5, 7.0, 14], [-6.5, -4.5, -10]], "breath": 1.0,
		"clav": [5, 4], "arm": [4, -6, 8, 8], "arm_gain": 1.0, "knee_in": .35, "hip_hand": [-1, 19.0, 9.0, 0.0]},
	"fem_walk":   {"src": "kim", "clip": "km_walk", "pitch": [4, 0, -3, -5, 5, 0], "gp": .8, "gy": [.95,.6,.5,1.0,.3,.1], "gr": [.80,.5,.35,.75,.2,.1], "sway": 1.25,
		"stance": 1.6, "clav": [6, 4], "arm": [2, -13, 4, 10], "arm_gain": 1.7, "knee_in": .8, "toe": 4.0},
	"fem_jog":    {"src": "skm", "clip": "km_run", "pitch": [7, 4, 1, 0, 5, 0], "gp": .7, "gy": [1.6,1.0,1.0,1.6,.3,.05], "gr": [1.25,.7,.4,.8,.2,.1], "sway": 1.6,
		"stance": 1.6, "clav": [6, 4], "arm": [0, -14, 0, 0], "arm_gain": 1.25, "knee_in": .8, "toe": 4.0},
	"fem_run":    {"src": "kev", "clip": "kv_basic_run01_forward", "pitch": [9, 6, 3, 2, 6, 0], "gp": .7, "gy": [.75,.6,.8,1.1,.3,.05], "gr": [.85,.5,.3,.6,.2,.1], "sway": 6.0,
		"stance": 1.6, "clav": [5, 4], "arm": [11, -6, 26, 0], "arm_gain": .66, "knee_in": .8, "toe": 4.0},
	"fem_sprint": {"src": "kev", "clip": "kv_basic_sprint01_forward", "pitch": [14, 12, 9, 7, 8, 0], "gp": .6, "gy": [.6,.55,.8,.9,.25,.05], "gr": [2.4,1.2,.4,.4,.15,.08], "sway": 6.0,
		"stance": 1.6, "clav": [5, 4], "arm": [10, -4, 30, 0], "arm_gain": .68, "knee_in": .8, "toe": 4.0}}
## weapon poses of the KevDev pack, straightened: same arms and legs, the back and neck upright. Kept under their own names.
const HOLDS := ["kv_melee_combatidle1h01", "kv_melee_combatidle01", "kv_melee_combatidle2h01", "kv_melee_combatidlepolearm01", "kv_melee_weaponhold2h01",
	"kv_melee_weaponholdpolearm01", "kv_soldier_weaponhold_rifle01", "kv_soldier_weaponhold_assaultrifle01", "kv_soldier_weaponhold_bazooka01",
	"kv_archer_bowidle01", "kv_spell_castingidle01", "kv_throw_combatidle01"]
const HOLD := {"src": "kev", "pitch": [4, 2, 0, -1, 5, 0], "gp": 1.0, "gy": [1,1,1,1,1,1], "gr": [1,1,1,1,1,1], "still": true, "keep": true,
	"clav": [2, 2], "arm": [3, 0, 0, 0], "arm_pitch": .75, "wrist": 1.0, "knee_in": .35}
const BODY := {}   # body: {gait or "*": {key: value}} (overrides), read from fem_bodies.gd when it is there
var rigs := {}
var FING := {}

class Rig:
	var J = null   # a 100STYLE cycle (style/out.py): {len, n, rest, q, p}
	var node: Node; var sk: Skeleton3D; var ap: AnimationPlayer; var rest := {}; var lib := ""

func _initialize() -> void: call_deferred("go")

func open(path: String, lib: String) -> Rig:
	var r := Rig.new()
	if path.ends_with(".glb"):
		var st := GLTFState.new(); var ld := GLTFDocument.new(); ld.append_from_file(path, st); r.node = ld.generate_scene(st)
	else: r.node = (load(path) as PackedScene).instantiate()
	root.add_child(r.node)
	r.sk = r.node.find_children("*", "Skeleton3D", true, false)[0]; r.ap = r.node.find_children("*", "AnimationPlayer", true, false)[0]
	r.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if lib != "": r.ap.add_animation_library("x", load(lib)); r.lib = "x/"
	for i in r.sk.get_bone_count():
		var g := r.sk.get_bone_global_rest(i); g.basis = g.basis.orthonormalized(); r.rest[r.sk.get_bone_name(i)] = g
	return r

## one 100STYLE stride cycle as a source rig (T-pose rest, heading taken out, loop closed)
func open_style(p: String) -> Rig:
	var r := Rig.new(); r.J = JSON.parse_string(FileAccess.get_file_as_string(p))
	for b in r.J.rest: var o: Array = r.J.rest[b]; r.rest[b] = Transform3D(Basis.IDENTITY, Vector3(o[0], o[1], o[2]))
	return r

func spose(S: Rig, b: String, k: int) -> Transform3D:
	if S.J == null: return S.sk.get_bone_global_pose(S.sk.find_bone(b))
	var o: Array = S.J.p[b][k]; var q: Array = S.J.q[b][k]
	return Transform3D(Basis(Quaternion(q[0], q[1], q[2], q[3]).normalized()), Vector3(o[0], o[1], o[2]))

func child_of(b: String) -> String:
	if POINT.has(b): return POINT[b]
	var m := RegEx.create_from_string("^(.*)_0([12])_([lr])$").search(b)
	return "%s_0%d_%s" % [m.get_string(1), int(m.get_string(2)) + 1, m.get_string(3)] if m else ""

func ypr(b: Basis) -> Vector3: return b.get_euler(EULER_ORDER_YXZ) * (180.0 / PI)
func rot(p: float, y: float, r: float) -> Basis: return Basis.from_euler(Vector3(p, y, r) * (PI / 180.0), EULER_ORDER_YXZ)
func frame_basis(dir: Vector3, pole: Vector3) -> Basis:
	var d := dir.normalized(); var x := pole.cross(d).normalized(); return Basis(x, d, x.cross(d))

func scaled(b: Basis, g: float) -> Basis:
	var q := b.orthonormalized().get_rotation_quaternion(); if q.w < 0: q = -q
	var an := q.get_angle(); return Basis(q.get_axis().normalized(), an * g) if an > 1e-5 else Basis.IDENTITY

## finger pose: the body's own relaxed hand, read from the clips the game already plays on it
func fingers(T: Rig, name: String) -> Dictionary:
	var own := name if name in ["tripo_silver", "tripo_vicky"] or name.begins_with("silver") else "tripo_protag"
	if name.begins_with("silver"): own = "tripo_silver"
	var l: AnimationLibrary = load(U + "game/assets/characters/" + own + "_km.res"); var a: Animation = l.get_animation("km_walk"); var d := {}
	for i in a.get_track_count():
		var b := str(a.track_get_path(i)).get_slice(":", 1)
		if RegEx.create_from_string("^(thumb|index|middle|ring|pinky)_").search(b) and a.track_get_type(i) == Animation.TYPE_ROTATION_3D: d[b] = a.rotation_track_interpolate(i, 0.0)
	return d

## a limb bone's frame from its joint's hinge line (shared by both bones, so it cannot flip)
func hinge(dir: Vector3, h: Vector3) -> Basis:
	var d := dir.normalized(); var x := (h - d * h.dot(d)).normalized(); return Basis(x, d, x.cross(d))

func go() -> void:
	var a := OS.get_cmdline_user_args(); var out := a[0]
	for id in a[1].split(","):
		var T := open("res://data/studio_cast/%s.scn" % id if not id.ends_with(".glb") else id, "")
		var name := id.get_file().get_basename()
		var lib := AnimationLibrary.new(); var speed := {}; FING = fingers(T, name)
		var TAB: Dictionary = load("res://fem_try.gd").GAIT if a.size() > 2 else GAIT
		for g in TAB:
			var cfg: Dictionary = TAB[g].duplicate(true)
			if ResourceLoader.exists("res://fem_bodies.gd"):
				var B: Dictionary = load("res://fem_bodies.gd").BODY
				for k in ["*", g]:
					if B.get(name, {}).has(k): cfg.merge(B[name][k], true)
			var res := make(T, cfg, g)
			lib.add_animation(g, res[0]); speed[g] = res[1]
		rigs.kev = rigs.get("kev", open(SRC.kev[0], SRC.kev[1]))
		for h in HOLDS:
			if rigs.kev.ap.has_animation("x/" + h):
				var cfg := HOLD.duplicate(true); cfg.clip = h; lib.add_animation(h, make(T, cfg, h)[0])
		lib.set_meta("speed", speed); lib.set_meta("from", "fem_bake.gd")
		var err := ResourceSaver.save(lib, out + "/" + name + "_fem.res", ResourceSaver.FLAG_COMPRESS)
		print("FEM ", name, " saved ", err, " speeds ", speed)
		T.node.free()
	quit()

func make(T: Rig, c: Dictionary, gname: String) -> Array:
	if not rigs.has(c.src): rigs[c.src] = open_style("res://sty_%s.json" % str(c.src).substr(4)) if str(c.src).begins_with("sty:") else open(SRC[c.src][0], SRC[c.src][1])
	var S: Rig = rigs[c.src]
	var clip: String = S.lib + str(c.get("clip", "")); var L: float = S.J.len if S.J != null else S.ap.get_animation(clip).length; var N: int = int(S.J.n) if S.J != null else int(round(L * FPS))
	if S.J == null: S.sk.reset_bone_poses(); S.ap.play(clip)
	L /= float(c.get("tempo", 1.0))
	var bones := []
	for i in T.sk.get_bone_count():
		var b := T.sk.get_bone_name(i)
		if S.rest.has(b) and (S.J == null or S.J.q.has(b)) and (b in TRUNK or child_of(b) != "" or RegEx.create_from_string("^(ball|(thumb|index|middle|ring|pinky)_03)_[lr]$").search(b)): bones.append(b)
	var A := {}
	for b in bones:
		var ch := child_of(b); A[b] = Basis.IDENTITY
		if b.begins_with("foot"): ch = ""      # each shoe stands flat in its own rest pose
		if ch != "" and S.rest.has(ch) and T.rest.has(ch):
			A[b] = Basis(Quaternion((T.rest[ch].origin - T.rest[b].origin).normalized(), (S.rest[ch].origin - S.rest[b].origin).normalized()))
	# --- 1. the source, as turns away from this body's own rest pose
	var E := []; var hip := []; var ank := [[], []]; var knee := [[], []]
	var ratio: float = (T.rest.pelvis.origin.y - T.rest.foot_l.origin.y) / (S.rest.pelvis.origin.y - S.rest.foot_l.origin.y)
	for k in N:
		if S.J == null: S.ap.seek(L * float(c.get("tempo", 1.0)) * k / N, true); S.sk.force_update_all_bone_transforms()
		var e := {}
		for b in bones:
			e[b] = spose(S, b, k).basis.orthonormalized() * S.rest[b].basis.inverse() * A[b]
		E.append(e)
		hip.append((spose(S, "pelvis", k).origin) * ratio)
		for s in 2:
			var q: String = ["_l", "_r"][s]
			var f := spose(S, "foot" + q, k).origin; var kn := spose(S, "calf" + q, k).origin; var th := spose(S, "thigh" + q, k).origin
			ank[s].append(Vector3(f.x * ratio, T.rest["foot" + q].origin.y + (f.y - S.rest["foot" + q].origin.y) * ratio, f.z * ratio))
			var ax := (f - th).normalized(); var kp := (kn - th) - ax * (kn - th).dot(ax); knee[s].append(kp)
	# --- 2. trunk: mean posture from the table, the swing kept by its share
	var ang := {}
	for j in TRUNK.size():
		var b: String = TRUNK[j]; var v := []; var mean := Vector3.ZERO
		for k in N: v.append(ypr(E[k][b])); mean += v[k] / N
		var gp: float = c.gp; var gy: float = c.gy[j]; var gr: float = c.gr[j]; ang[b] = []
		for k in N:
			var d: Vector3 = v[k] - mean
			var my := mean.y if c.get("still", false) else 0.0; var mr := mean.z if c.get("still", false) else 0.0
			if c.has("keep") and j >= 4: my *= .7; mr *= .5
			if c.has("pose_y"): my = float(c.pose_y[j]); mr = float(c.pose_r[j])
			var br := 0.0
			if c.has("breath"): br = sin(TAU * 2.0 * k / N - j * .25) * float(c.breath) * [0, .2, -.7, -1.0, .8, .3][j]
			ang[b].append(rot(float(c.pitch[j]) + d.x * gp + br, my + d.y * gy, mr + d.z * gr))
	# --- 3. pelvis path
	var hm := Vector3.ZERO
	for h in hip: hm += h / N
	var path := []
	for h in hip: path.append(Vector3(0 if not c.get("still", false) else h.x, h.y, 0) + Vector3((h.x - hm.x) * float(c.get("sway", 1.0)) if not c.get("still", false) else 0.0, 0, (h.z - hm.z) * .7))
	# feet: the standing line brought under her, the swing foot keeps its small outward arc
	for s in 2:
		var lo := 99.0; for p in ank[s]: lo = minf(lo, p.y)
		var sx := 0.0; var n := 0; for p in ank[s]: if p.y < lo + .035: sx += p.x; n += 1
		sx /= maxi(n, 1); var want: float = (float(c.stance) / 100.0 * (1 if s == 0 else -1)) if c.has("stance") else sx
		for k in N:
			ank[s][k].x += (want - sx) * (1.0 - .75 * smoothstep(.01, .16, ank[s][k].y - lo))
			if not c.get("still", false): ank[s][k].z -= hm.z
			var out: float = ank[s][k].x * (1 if s == 0 else -1); var most: float = absf(want) + .07
			if c.has("stance") and out > most: ank[s][k].x = (most + (out - most) * .35) * (1 if s == 0 else -1)
	var FR := [[], []]
	for s in 2:
		var q: String = ["_l", "_r"][s]; var side := 1.0 if s == 0 else -1.0; var lo := 99.0; for p in ank[s]: lo = minf(lo, p.y)
		var flat := []; var ys := Vector3.ZERO
		for k in N:
			if ank[s][k].y < lo + .010: flat.append(ypr(E[k]["foot" + q]).x); ys += E[k]["foot" + q] * Vector3.BACK
		flat.sort(); var bias: float = flat[flat.size() / 2]; var ym := rad_to_deg(atan2(ys.x, ys.z))
		var toe0: Vector3 = T.rest["ball" + q].origin - T.rest["foot" + q].origin
		for k in N:
			# flat while it stands; the whole turn is kept, so a high back kick cannot flip it
			var F: Basis = rot(0, (side * float(c.toe) if c.has("toe") else ym), 0) * rot(-bias, 0, 0) * rot(0, -ym, 0) * E[k]["foot" + q]
			if c.has("feet"): F = rot(0, float(c.feet[s][2]), 0)
			FR[s].append(F)
			if not c.has("feet"): ank[s][k].y = maxf(ank[s][k].y - lo + T.rest["foot" + q].origin.y, T.rest["ball" + q].origin.y - (F * toe0).y)
	if c.has("feet"):
		var fc := [Vector3.ZERO, Vector3.ZERO]
		for s in 2:
			for k in N: fc[s] += ank[s][k] / N
			var ft: Array = c.feet[s]
			for k in N: ank[s][k] = Vector3(float(ft[0]) / 100.0, T.rest[["foot_l", "foot_r"][s]].origin.y, float(ft[1]) / 100.0)
		for k in N: path[k] = Vector3((float(c.shift[0]) + 1.1 * sin(TAU * k / N)) / 100.0, path[k].y, float(c.shift[1]) / 100.0)
	# --- 4. hip height: legs long on the standing foot, never past their length
	var LT := []; for q in ["_l", "_r"]: LT.append([T.rest["thigh" + q].origin.distance_to(T.rest["calf" + q].origin), T.rest["calf" + q].origin.distance_to(T.rest["foot" + q].origin)])
	var room := 9.0
	for k in N:
		for s in 2:
			var q: String = ["_l", "_r"][s]
			var off: Vector3 = ang.pelvis[k] * (T.rest["thigh" + q].origin - T.rest.pelvis.origin); var hj: Vector3 = path[k] + off
			var d: Vector3 = ank[s][k] - hj; var full: float = (LT[s][0] + LT[s][1]) * float(c.get("reach", .994)); var flat := Vector2(d.x, d.z).length()
			if flat < full: room = minf(room, sqrt(full * full - flat * flat) - (hj.y - ank[s][k].y))
	for k in N: path[k].y += room
	# arms: a steady middle and a swing of its own size
	if c.has("arm_gain"):
		for b in bones:
			if not (b.begins_with("upperarm") or b.begins_with("lowerarm") or b.begins_with("hand")): continue
			var m := Vector4.ZERO; var q0: Quaternion = E[0][b].get_rotation_quaternion()
			for k in N:
				var q: Quaternion = E[k][b].get_rotation_quaternion()
				if q.dot(q0) < 0: q = -q
				m += Vector4(q.x, q.y, q.z, q.w)
			var qm := Quaternion(m.x, m.y, m.z, m.w).normalized()
			for k in N: E[k][b] = Basis(qm) * scaled(Basis(qm).inverse() * E[k][b], float(c.arm_gain))
	for k in N:
		for q in ["_l", "_r"]: E[k]["hand" + q] = E[k]["lowerarm" + q].slerp(E[k]["hand" + q], float(c.get("wrist", .45)))
	# --- 5. write
	var an := Animation.new(); an.length = L; an.loop_mode = Animation.LOOP_LINEAR
	var pre := "Armature/Skeleton3D"
	var tr := {}; for b in bones: tr[b] = an.add_track(Animation.TYPE_ROTATION_3D); an.track_set_path(tr[b], NodePath(pre + ":" + b))
	var hp := an.add_track(Animation.TYPE_POSITION_3D); an.track_set_path(hp, NodePath(pre + ":pelvis"))
	var prevq := {}
	for k in N + 1:
		var kk := k % N; var W := {}     # world basis + origin
		for i in T.sk.get_bone_count():
			var b := T.sk.get_bone_name(i); var pi := T.sk.get_bone_parent(i); var par: Transform3D = W[T.sk.get_bone_name(pi)] if pi >= 0 else Transform3D.IDENTITY
			var w: Transform3D = par * T.sk.get_bone_rest(i); w.basis = w.basis.orthonormalized()
			if not tr.has(b): W[b] = w; continue
			if FING.has(b) and not c.has("keep"):
				w.basis = par.basis * Basis(FING[b]); W[b] = w
				an.rotation_track_insert_key(tr[b], L * k / N, FING[b]); continue
			var side := 1.0 if b.ends_with("_l") else -1.0
			if ang.has(b): w.basis = ang[b][kk] * T.rest[b].basis
			elif b.begins_with("thigh") or b.begins_with("calf") or b.begins_with("foot") or b.begins_with("ball"): pass
			else:
				var C: Basis = ang.spine_03[kk] * E[kk].spine_03.inverse()     # what the chest was turned by
				var own: Basis = E[kk][b]
				if b.begins_with("clavicle"): own = E[kk][b]; w.basis = C * own * T.rest[b].basis; w.basis = ang.spine_03[kk] * rot(0, -side * float(c.clav[0]), -side * float(c.clav[1])) * ang.spine_03[kk].inverse() * w.basis
				else:
					var ar: Array = c.arm; var cv := ypr(C); var X := rot(cv.x * float(c.get("arm_pitch", .2)), cv.y, cv.z * .6)   # arms hang: they take the chest's turn, hardly its tilt
					# upper arm: nearer the body and turned with the chest; the forearm's own bend stays
					X = rot(-float(ar[1]), 0, -side * float(ar[0])) * X
					if not b.begins_with("upperarm"):
						var ax: Vector3 = (X * E[kk]["lowerarm" + b.right(2)] * T.rest["lowerarm" + b.right(2)].basis).x if true else Vector3.RIGHT
						if float(ar[2]) != 0.0:
							var ua: Vector3 = X * E[kk]["upperarm" + b.right(2)] * (T.rest["lowerarm" + b.right(2)].origin - T.rest["upperarm" + b.right(2)].origin); var fa: Vector3 = X * E[kk]["lowerarm" + b.right(2)] * (T.rest["hand" + b.right(2)].origin - T.rest["lowerarm" + b.right(2)].origin)
							var hx := ua.cross(fa); if hx.length() > 1e-5: X = Basis(hx.normalized(), deg_to_rad(float(ar[2]))) * X
						if not b.begins_with("lowerarm") and float(ar[3]) != 0.0: X = Basis(Vector3.BACK, side * deg_to_rad(float(ar[3]))) * X
					w.basis = X * own * T.rest[b].basis
			if b == "pelvis": w.origin = path[kk]
			W[b] = w
			if c.has("hip_hand") and b.begins_with("upperarm") and side == float(c.hip_hand[0]):
				var q := b.right(2); var hh: Array = c.hip_hand; var pel: Basis = ang.pelvis[kk]
				var P: Vector3 = path[kk] + pel * Vector3(side * float(hh[1]), float(hh[2]), float(hh[3])) / 100.0
				var l1: float = T.rest[b].origin.distance_to(T.rest["lowerarm" + q].origin); var l2: float = T.rest["lowerarm" + q].origin.distance_to(T.rest["hand" + q].origin)
				var d: Vector3 = P - w.origin; var D := clampf(d.length(), .08, (l1 + l2) * .995); var dir := d.normalized()
				var pole := Vector3(side * 1.0, 0, -.55); pole = (pole - dir * pole.dot(dir)).normalized()
				var ca := (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D); var kp: Vector3 = w.origin + dir * (l1 * ca) + pole * (l1 * sqrt(maxf(0, 1 - ca * ca)))
				var r0: Vector3 = T.rest["lowerarm" + q].origin - T.rest[b].origin; var r1: Vector3 = T.rest["hand" + q].origin - T.rest["lowerarm" + q].origin
				# rest arms point sideways: the elbow's hinge looks back there
				var hg := pole.cross(dir).normalized(); W[b].basis = hinge(kp - w.origin, hg) * frame_basis(r0, Vector3.FORWARD).inverse() * T.rest[b].basis
				var FB := hinge(w.origin + dir * D - kp, hg)
				W["_low" + q] = FB * Basis(Vector3.UP, side * deg_to_rad(float(c.get("hip_twist", 50)))) * frame_basis(r1, Vector3.FORWARD).inverse()
			elif c.has("hip_hand") and W.has("_low" + b.right(2)) and b.begins_with("lowerarm"): W[b].basis = W["_low" + b.right(2)] * T.rest[b].basis
			elif c.has("hip_hand") and W.has("_low" + b.right(2)) and b.begins_with("hand"): W[b].basis = Basis(Vector3.BACK, side * deg_to_rad(float(c.get("hip_wrist", -25)))) * W["_low" + b.right(2)] * T.rest[b].basis
			if b.begins_with("thigh"):
				var s := 0 if side > 0 else 1; var q := b.right(2); var H: Vector3 = w.origin; var P: Vector3 = ank[s][kk]; var l1: float = LT[s][0]; var l2: float = LT[s][1]
				var d := P - H; var D := clampf(d.length(), .2, (l1 + l2) * .9995); var dir := d.normalized()
				var pole: Vector3 = knee[s][kk]; pole.x *= 1.0 - float(c.knee_in); pole += Vector3(0, 0, .03); pole = (pole - dir * pole.dot(dir)).normalized()
				var ca := (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D); var kp := H + dir * (l1 * ca) + pole * (l1 * sqrt(maxf(0, 1 - ca * ca)))
				var r0: Vector3 = T.rest["calf" + q].origin - T.rest[b].origin; var r1: Vector3 = T.rest["foot" + q].origin - T.rest["calf" + q].origin
				var hg := pole.cross(dir).normalized(); W[b].basis = hinge(kp - H, hg) * frame_basis(r0, Vector3.BACK).inverse() * T.rest[b].basis
				W["_calf" + q] = hinge(H + dir * D - kp, hg) * frame_basis(r1, Vector3.BACK).inverse() * T.rest["calf" + q].basis
			elif b.begins_with("calf"): W[b].basis = W["_calf" + b.right(2)]
			elif b.begins_with("foot") or b.begins_with("ball"):
				var F: Basis = FR[0 if side > 0 else 1][kk]
				if b.begins_with("ball"): var rel: Basis = E[kk]["foot" + b.right(2)].inverse() * E[kk][b]; F = F * rel
				W[b].basis = F * T.rest[b].basis
			var loc: Basis = par.basis.inverse() * W[b].basis; var qn := loc.get_rotation_quaternion()
			if prevq.has(b) and prevq[b].dot(qn) < 0: qn = -qn
			prevq[b] = qn
			an.rotation_track_insert_key(tr[b], L * k / N, qn)
			if b == "pelvis": an.position_track_insert_key(hp, L * k / N, par.affine_inverse() * W[b].origin)
	# --- ground speed: how fast the loaded foot travels back
	var sp := []
	for s in 2:
		var lo := 99.0; for p in ank[s]: lo = minf(lo, p.y)
		for k in N:
			var p0: Vector3 = ank[s][k]; var p1: Vector3 = ank[s][(k + 1) % N]
			if p0.y < lo + .012 and p1.y < lo + .012 and p1.z < p0.z: sp.append((p0.z - p1.z) * N / L)
	sp.sort(); return [an, snappedf(sp[sp.size() / 2], .01) if sp.size() > 0 and not c.get("still", false) else 0.0]
