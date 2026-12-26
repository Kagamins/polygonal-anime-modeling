class_name SoftJiggle
extends SkeletonModifier3D
## Soft body parts of adult characters (Acc_Bust_*, Acc_Seat_*, Acc_Hip_*) as damped springs with a limit.
## Each part is one weight that hangs on a point of the body. It is set in plain terms: how many times a second it would
## bounce, how quickly that dies away, and how far it may go. It works the same at 30, 60 or 120 frames a second.
## Add it to the Skeleton3D (attach) and leave these chains out of the usual spring bones.

## part -> [bounces a second, damping (0 rings on, 1 no bounce), limit in metres: sideways, up and down, in and out]
const FEEL := {
	"bust": [4.8, 0.32, Vector3(0.008, 0.016, 0.006)],
	"seat": [6.4, 0.42, Vector3(0.005, 0.009, 0.005)],
	"hip": [7.6, 0.50, Vector3(0.003, 0.005, 0.003)],
}
const REACH := 0.10      ## metres from the bone's root to the middle of the form
const STEP := 1.0 / 120.0
const JUMP := 1.0        ## moved further than this in one frame: a warp, not a movement
@export_range(0.0, 1.5) var amount := 1.0
var parts: Array = []
var _fresh := true

static func is_soft(bone: String) -> bool:
	return bone.begins_with("Acc_") and FEEL.has(bone.get_slice("_", 1).to_lower())

static func attach(sk: Skeleton3D) -> SkeletonModifier3D:
	for i in sk.get_bone_count():
		var n := sk.get_bone_name(i)
		if is_soft(n) and n.ends_with("_0"):
			var j: SkeletonModifier3D = new()
			j.name = "SoftJiggle"
			sk.add_child(j)
			return j
	return null

func _ready() -> void:
	var sk := get_skeleton()
	for i in sk.get_bone_count():
		var n := sk.get_bone_name(i)
		if not is_soft(n) or not n.ends_with("_0"):
			continue
		var tip := sk.find_bone(n.trim_suffix("_0") + "_tip")
		if tip < 0:
			continue
		var f: Array = FEEL[n.get_slice("_", 1).to_lower()]
		var par := sk.get_bone_parent(i)
		var axis := sk.get_bone_rest(tip).origin.normalized()
		var front := (sk.get_bone_global_rest(i).basis * axis).normalized()        # which way the form points, body axes
		parts.append({"bone": i, "par": par, "rest": sk.get_bone_rest(i), "at": axis * REACH, "w": TAU * float(f[0]), "z": float(f[1]), "lim": f[2], "body": sk.get_bone_global_rest(par).basis.inverse(), "front": front, "p": Vector3.ZERO, "v": Vector3.ZERO, "a": Vector3.ZERO, "off": Vector3.ZERO})

func reset() -> void:
	_fresh = true

func _process_modification_with_delta(delta: float) -> void:
	var sk := get_skeleton()
	if sk == null:
		return
	var world := sk.global_transform
	for q in parts:
		var hold: Transform3D = sk.get_bone_global_pose(q.par) * (q.rest as Transform3D)
		var a: Vector3 = world * (hold * (q.at as Vector3))
		if _fresh or a.distance_to(q.a) > JUMP:
			q.p = a; q.v = Vector3.ZERO; q.a = a
		var seen: Vector3 = q.off
		if delta > 0.0:      # (the skeleton also asks for a second pass with no time in it when a pose changed: the last answer stands)
			# the weight is pulled to its place on the body and slowed against it
			var n := maxi(1, ceili(delta / STEP)); var h := delta / n; var av: Vector3 = (a - q.a) / delta
			var w: float = q.w; var c: float = 2.0 * float(q.z) * w; var p: Vector3 = q.p; var v: Vector3 = q.v
			for k in n:
				var at: Vector3 = (q.a as Vector3).lerp(a, float(k + 1) / n)
				v += (w * w * (at - p) + c * (av - v)) * h
				p += v * h
			# how far it is from its place, in the body's own directions (x side, y up, z front), softly limited
			var turn: Basis = (world.basis * sk.get_bone_global_pose(q.par).basis * (q.body as Basis)).orthonormalized()
			var o: Vector3 = turn.inverse() * (p - a); var lim: Vector3 = q.lim; var over := false
			if absf((q.front as Vector3).x) > 0.7:
				lim = Vector3(lim.z, lim.y, lim.x)                 # a form that points sideways
			for k in 3:
				seen[k] = lim[k] * tanh(o[k] / lim[k]) * amount
				if absf(o[k]) > lim[k] * 1.6:
					o[k] = signf(o[k]) * lim[k] * 1.6; over = true
			if over:                                               # at the limit the body carries it along
				p = a + turn * o; v = av + (v - av) * 0.5
			q.p = p; q.v = v; q.a = a; q.off = seen
		var g: Transform3D = sk.get_bone_global_pose(q.par) * (q.rest as Transform3D)
		var push: Vector3 = sk.get_bone_global_pose(q.par).basis.orthonormalized() * (q.body as Basis) * seen
		var arm: Vector3 = g * (q.at as Vector3) - g.origin; var along := arm.normalized() * push.dot(arm.normalized())
		var to := arm + push - along
		var r := Quaternion(arm.normalized(), to.normalized()) if arm.cross(to).length_squared() > 1e-14 else Quaternion.IDENTITY
		sk.set_bone_global_pose(q.bone, Transform3D(Basis(r) * g.basis, g.origin + along))
	_fresh = false
