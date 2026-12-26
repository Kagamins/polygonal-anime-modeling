# in the game: scripts/rig/face_head.gd; change the path in attach() to match
extends Node
## Tells the face shader how the head stands, once a frame. Add it under a face mesh ("01 Skull").
## Two instance parameters (rotation, and the place where shade from other things is looked up): the material stays shared.
var _mi: MeshInstance3D
var _sk: Skeleton3D
var _bone := -1
var _bind := Transform3D.IDENTITY
static var sun: DirectionalLight3D      # the scene's key light (the game's Moon)
const AHEAD := 0.42                     # metres from the middle of the head toward the sun: past fringe and hat

static func attach(mi: MeshInstance3D) -> void:
	if mi.skin == null or mi.get_node_or_null("FaceHead") != null:
		return
	var n: Node = (load("res://face_head.gd") as GDScript).new()
	n.name = "FaceHead"
	mi.add_child(n)

func _ready() -> void:
	_mi = get_parent() as MeshInstance3D
	_sk = _mi.get_node_or_null(_mi.skeleton) as Skeleton3D
	if _sk == null:
		return
	for i in _mi.skin.get_bind_count():
		var b := _mi.skin.get_bind_bone(i)
		if b < 0:
			b = _sk.find_bone(_mi.skin.get_bind_name(i))
		if b >= 0 and _sk.get_bone_name(b).to_lower() in ["head", "head_01"]:
			_bone = b
			_bind = _mi.skin.get_bind_pose(i)
	process_priority = 100     # after the clips
	_process(0.0)

func _process(_d: float) -> void:
	if _bone < 0 or not _mi.is_visible_in_tree():
		return
	var pose := _sk.global_transform * _sk.get_bone_global_pose(_bone)
	var q := (pose * _bind).basis.orthonormalized().get_rotation_quaternion()
	_mi.set_instance_shader_parameter("head_q", Vector4(q.x, q.y, q.z, q.w))
	var at := pose.origin + (pose * _bind).basis.orthonormalized() * Vector3(0.0, 0.08, 0.05)
	if is_instance_valid(sun):
		at += sun.global_transform.basis.z.normalized() * AHEAD
	_mi.set_instance_shader_parameter("head_at", Vector4(at.x, at.y, at.z, 1.0))
