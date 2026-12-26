# Polygon modeling from blockout to exported triangles

Use the section that matches the failure. The linked GitHub skills inform these techniques. Both [cage](../scripts/00_common/trace_loop.py) and [surface](../scripts/00_common/audit_surface.py) checks are local implementations. No external skill, add-on or service is needed. Keep the project's budget, solid hair, facial keys, skeleton and approval workflow.

## Match the form and the join

- **Drifting likeness.** In the same orthographic framing, overlay the primary silhouette and measure widths at three named heights. For a helmet use the brow, widest cheek and jaw. Check profile depth at those heights, then compare the exposed negative space in three-quarter view. Correct the first failing section in the cage before bevels. Keep inferred depths labeled. [CheshireJCat · create-3d-model](https://github.com/CheshireJCat/blender/blob/main/skills/create-3d-model/SKILL.md)
- **Floating attachment.** Derive corresponding points on the two actual rims, such as the upper and lower hinge lips. Compare each pair in world space in rest and full flexion. Convert a measured displacement back through the inverse linear part of the object's world matrix before moving local vertices. A fitted hinge should preserve its intended clearance. Compare a tight underside view with the whole silhouette. [ifBars · asset validation](https://github.com/ifBars/blender-agent-studio/blob/main/plugins/blender-agent-studio/skills/blender-asset-validation/SKILL.md)
- **Twisted bridge.** Give each rim a landmark vertex, traversal direction and count. Match the landmark and a second asymmetric feature, such as thumb side and palm crease. Traverse both rims in corresponding spatial order, then check face winding after bridging. Resolve unequal counts on a broad, quiet patch before the hinge. A 16-to-12 transition needs four fewer edges on the denser side for a one-to-one bridge. Keep reductions away from the grip crease. [YILING0013 · quad retopology](https://github.com/YILING0013/quad-retopology/blob/main/SKILL.md)

## Prove the intended loops before skinning

Record closed paths separately from open feature arcs. On a lid or lip, match upper and lower intervals between the corners. Follow a full row around the opening. If it spirals onto another row, reroute the faces first. When the path is correct but a highlight pinches, pin the corners and slide the intermediate vertices along the surface. Compare the final smoothed section to the drawing, especially around concave sockets. A global outward offset can close a recess. [Scenario · retopology](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-retopology/SKILL.md)

With `scripts/00_common` on the Python path, use the face lists already produced by the builder. Save each planned ring as an ordered list of vertex IDs without repeating the start.

```python
from trace_loop import CageLoops

loops = CageLoops(cage.f)  # or CageLoops(p.vertices for p in obj.data.polygons)
for ring in knuckle_rings:
    loops.check(ring)
```

The strict check follows opposite edges through interior vertices with four incident quads and consistent winding. It raises at a broken path, pole, boundary, non-quad or mismatch with the intended list. Use `loops.trace(a, b)` to inspect the route from a known edge. Index again after changing connectivity. Inspect deliberate poles, end fans, mirror boundaries and open arcs separately. A triangulated GLB cannot supply the original quad paths. A closed loop can still be poorly spaced or weighted. Test the grip, blink or bend.

## Fix the first layer that fails

| Symptom | Local modeling decision | GitHub skill |
|---|---|---|
| A highlight ripples around a visor opening | On an editable copy keep the cutter live, check the cut for tiny leftover edges, then bevel. If the width pinches, check scale and the narrowest gap before increasing segments. Sweep a reflective matcap across the rim, then inspect the toon outline. | [ProkStudio · hard surface](https://github.com/ProkStudio/skills/blob/main/skills/blender/blender-hard-surface-modeling/SKILL.md) |
| A lip, ear, or finger web sticks to the opposite wall | Restrict the projection target to the intended side. Inspect a section through the thinnest gap. Preserve the rim while relaxing only the interior. Verify both walls in the evaluated result. | [EL4CTEO · retopology and UVs](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-retopology-uv/SKILL.md) |
| Clothing clips only in a bend | Compare weights on both sides of the fold and check for double deformation. For a tight cuff follow the underlying sleeve. For a flared cuff draw a separate outer profile and return lip. If the rest fit fails, adjust the local pattern before tuning weights. | [EL4CTEO · clothing](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-clothing/SKILL.md) |
| Hair lifts from the scalp | Record each broad guide's root triangle, barycentric position and intended gap. Compare the deformed root with that same moving anchor. Rebind after changes to scalp topology, then regenerate the solid lock and inspect the part. | [EL4CTEO · hair grooming](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-hair-grooming/SKILL.md) |
| A cheek appears dented only when shaded | Hold the camera and pose. Compare silhouette, neutral material with geometric normals, custom normals, normal map, then the face shadow. If two layers describe the same hollow, reduce one and reverse the light. Keep the jaw and nose profile intact. | [Andy294753951 · anime look development](https://github.com/Andy294753951/stylized-character-rendering-rnd/blob/main/skills/blender-anime-npr-pbr-lookdev/SKILL.md) |

## Second round: repositories and studio articles, 26 December 2026

Read as text, retold in our words. **Not tested here unless it says so.**

| Source | Worth taking |
|---|---|
| [GrinningStudios · blender-character-workflow](https://github.com/GrinningStudios/blender-character-workflow) (MIT for the skill) and its [study of one head](https://github.com/GrinningStudios/blender-character-workflow/blob/main/docs/Study.md) | Its owner calls the result not worth the cost. The useful part is why: scores of 98 out of 100 passed a wrong jaw. Feedback that worked named **one edge, the direction it misses and the view that shows it**. Break a control on purpose and see that the check notices. Limits for quad spacing: tested, see [head-shape](head-shape.md) |
| [codepawl · creator-generalist](https://github.com/codepawl/creator-generalist/tree/main/plugins/3d-generalist/skills/model-characters) (MIT) | A numbered list of faults with cause and repair. Knees bent 2 cm forward and elbows 2 cm back at rest, so IK knows the way |
| [EL4CTEO · blender-skills](https://github.com/EL4CTEO/blender-skills) (MIT), face keys | Empty keys look finished in a list: print how far each one moves. Look at combinations, such as blink with squint and open jaw with smile |
| [80.lv · Nicolas Poppek](https://80.lv/articles/creating-a-2d-looking-fantasy-anime-style-character-using-an-n-gon-first-modeling-approach) | Flat shape first, then cut one edge and pull it out for volume. **Pose the blockout before refining:** he found the thighs too thin only then |
| [CGWORLD · Granblue Fantasy: Relink](https://cgworld.jp/article/202405-cgw309-relink01.html) | One shared male and one female base mesh. Helper bones at every joint, driven by the main bones in the tool and in the game alike. The face changes shape with the camera angle: less cheek from below, forehead and jaw corrected from above |
| [Autodesk Area · lower body](https://area.autodesk.jp/column/tutorial/maya-rigging-basic/08-setup-lower-body/) | Which helper bones: one at hip, knee and ankle taking **half** the turn, without the twist at the hip; three or four along thigh and shin for the twist; one behind the knee for deep bends |
| [signyamo · arms of finished models](https://signyamo.blog/3d_arm/) | 12-15 points round a game arm. More divisions outside the elbow, fewer inside. The forearm's columns run a quarter turn round between elbow and wrist, so a turned palm does not wring it |
| [Kimura Motoharu · body](https://note.com/kimura_motoharu/n/n9b8a76c4a3b1) | Bend the skeleton before fixing proportions: he shortened the legs after a kneeling test. Wrists hang at crotch height |

**Next tests, best first**
1. Half-turn helper bones at knee, elbow and hip instead of more corrective shapes. Godot 4.7 has `CopyTransformModifier3D` and `BoneTwistDisperser3D`. Each costs processor time per fighter: measure a crowd first.
2. Forearm columns turned a quarter, against the present straight ones, with the palm-up clips.
3. **Elbow loops, still open.** Gibbs and signyamo want the density outside. Our cap already adds rows there, while the full rings stand wider apart. Compare on one real arm.

## Check the actual triangles and UVs

For tangent-space bakes split the UV chart at hard normal breaks. Keep the bake and export diagonals identical. Inspect a checker at the intended texture dimensions. If a neighboring shell projects into a plate, isolate the high and low pair for the bake and inspect again assembled. [Scenario · UV and baking](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-uv-baking/SKILL.md)

Run from the skill folder with Python and NumPy. Supply the real map width and height. Omit `--mesh` to list all primitives. If maps differ in size, interpret each primitive with its own map dimensions.

```text
python -B scripts/00_common/audit_surface.py path/to/character.glb --size 2048 2048 --mesh Hand
```

Read JSON on stdout. A successful run means the measurement completed. Triangle IDs are zero-based within each exported mesh primitive. Locate a suspect by its vertex triplet or UV center where supplied. Export can split vertices and reorder faces.

- **Zero 3D area.** Inspect both triangles of the source quad. If a whole row shrinks to one point, stop at a finite final section and close with an intentional cap. If two columns coincide, correct the section sampling. Preserve corner UVs, split normals, weights and shape deltas. Avoid a global weld.
- **Zero UV area on a solid face.** Check whether the cap was projected edge-on or all three corners share a V coordinate. Give the end its own planar island with padding, then rebake. Record deliberate flat-color sampling separately. Check the normal map even on a uniformly colored part.
- **Thin triangles and stretched paint.** Triangle quality runs from near zero for a sliver to one for equilateral. UV stretch is the ratio of maximum to minimum pixels per local unit on one triangle. One means isotropic. Compare the worst triangle with the surface-area-weighted 95th percentile. A single tip and a distorted full sleeve merit different repairs. Median density is also area weighted. Compare like regions at the same scale. A whole mirrored island can have perfect stretch.
- **Limits.** This measures raw mesh-local positions and UV0 on packed, uncompressed Blender GLBs. It ignores node transforms, texture transforms, other UV sets, skins and morph motion. It reports exact collapses and excludes those triangles from density and stretch. Check overlaps, flipped islands, gutters, poses and Godot shading separately.

## Local evidence from 21 December 2026

Read-only measurements on four finished characters. All referenced UVs were within the unit square. Zero area in geometry and UVs occurred on disjoint triangles.

| Character | GLB triangles | Zero 3D area | Affected geometry | Zero UV area |
|---|---:|---:|---|---:|
| GoldenRam | 83,372 | 720 | Visor and both horn journals | 176 |
| Griffena | 90,284 | 192 | Open coronet | 644 |
| Joker | 86,632 | 704 | Head chassis | 1,150 |
| Scorpio | 78,236 | 400 | Cranium | 176 |

Blender 5.3.1 reproduced the geometry counts on the source loop triangles. Every collapsed 3D triangle had two coincident positions. On GoldenRam, left elbow hinge triangle 480 had three identical V coordinates despite distinct positions. Inspect the generators before revising a model. These results establish no visible defect by themselves.

In one hand builder, the first 14 of 15 rows per digit are interior 16-edge rings. The last meets the tip fan. All 532 interior rings on the eight saved hands traced correctly from two starting edges each. These counts describe this particular build.
