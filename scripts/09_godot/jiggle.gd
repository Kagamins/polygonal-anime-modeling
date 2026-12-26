# polygonal-anime-modeling / scripts/09_godot/jiggle.gd
# Origin: 18 Dec (original file gt/jiggle.gd).
# What: SpringBoneSimulator3D setup for four jiggle bones (breast and glute), as a child node of a character.
# Run with Godot 4.x: godot --path <project> -s res://jiggle.gd -- args

extends Node
## Springs for Solia's four jiggle bones (breast_l, breast_r, glute_l, glute_r). No clip moves these bones: the springs do.
## Add this node as a child of the character. It finds the Skeleton3D under its parent and adds one SpringBoneSimulator3D to it.
@export var breast_stiffness := 0.9   ## lower = swings further and longer
@export var breast_drag := 0.22       ## lower = keeps moving longer
@export var glute_stiffness := 1.5
@export var glute_drag := 0.35
@export var gravity := 0.0            ## the forms are modelled as they hang at rest, so no extra pull
@export_range(0.0, 1.0) var amount := 1.0
var sim: SpringBoneSimulator3D
func _ready() -> void:
	var found := get_parent().find_children("*", "Skeleton3D", true, false)
	if found.is_empty(): return
	var sk: Skeleton3D = found[0]
	var chains := [["breast_l", breast_stiffness, breast_drag], ["breast_r", breast_stiffness, breast_drag], ["glute_l", glute_stiffness, glute_drag], ["glute_r", glute_stiffness, glute_drag]]
	sim = SpringBoneSimulator3D.new(); sim.name = "Jiggle"; sk.add_child(sim)
	var n := 0
	for c in chains:
		if sk.find_bone(c[0]) < 0 or sk.find_bone(c[0] + "_end") < 0: continue
		sim.setting_count = n + 1
		sim.set_root_bone_name(n, c[0]); sim.set_end_bone_name(n, c[0] + "_end")
		sim.set_stiffness(n, c[1]); sim.set_drag(n, c[2]); sim.set_gravity(n, gravity)
		n += 1
	sim.influence = amount
