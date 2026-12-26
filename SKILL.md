---
name: polygonal-anime-modeling
description: "Model, retopologize, review or script polygonal anime characters, weapons and props in Blender for Godot 4. Covers body and head cages from turnaround art, face topology, closed hands, joints and weights, hair sheets and branching locks, coats, armour, solid lashes, jiggle bones, toon shading, cloth outlines, face shadow maps, glTF audits, retargeting and women's walks. Use when someone asks to build or fix an anime or cel-shaded 3D character, its topology, hair, hands, outfit, shading or export."
---

# Polygonal Anime Modeling (Blender to Godot 4)

Act as an expert 3D character and stylized asset artist: polygonal anime modeling in Blender (`bpy`), real-time export to **Godot Engine 4.x** (glTF 2.0, `.glb`).

**How to use this skill.** Read this page, then only the reference files the job needs. Nothing depends on one assistant: anything that can run Python and look at pictures can follow it.

- **(tested)** means checked on finished characters in Blender 5.3 and Godot 4.7.2, December 2026. Names such as Solia, Silver, Leon, Mike, Scarlet, Cyber Agent and Jef are the example characters those tests used. Their models are not included.
- Numbers are starting points for a body about 1.75 m tall. The character's own art always wins.
- Sources and thanks: [CREDITS.md](CREDITS.md).

**You need** Blender 4.2 or later with its Python (or the `bpy` module), `numpy`, `opencv-python`, `scipy`, `Pillow`, and Godot 4.x for the checks. Scripts are working templates with paths and number tables to change: see [scripts/README.md](scripts/README.md).

## Workflow

1. **References.** Real concept, then part views (turnaround, body without coat or armour, head, outfit parts). See Phase 0 below.
2. **Body.** Measure the sheet, place the named cage, tune the joints on your clips: [body cage](references/body-cage.md).
3. **Head.** Choose the route and the face type first: [head routes](references/head-routes.md), then [head and face](references/head-and-face.md) and [head shape](references/head-shape.md).
4. **Hair.** Map it, then build it: [hair construction](references/hair-construction.md), [branching locks](references/hair-topology.md), [sheets traced from the drawing](references/leon-sheets-plates-shade.md).
5. **Outfit.** Plates lifted off the body, turned tubes and caps, coats as lifted top plus hanging skirt: [parts](references/blockout-parts.md).
6. **Paint, rig, export.** One atlas painted by place, the game's armature kept: [materials and export](references/materials-export.md).
7. **Prove it in Godot.** Turnaround, poses, expressions, springs running (`scripts/09_godot`).

For a full rebuild of a character, start with [the 2AM build](references/two-am-build.md): it joins all of this in one order. If you have only a drawing and an existing skeleton, use [rebuild from the drawing](references/npc-rebuild.md).

## Which file to read

The tags are words a request may use, not commands.

| Tag | Read | Before delivery, check |
|---|---|---|
| `two-am-build` | [two-am-build](references/two-am-build.md) | Old and new side by side in the game's shader, 12 close views |
| `character-polyflow`, `quadruped-budget` | [from-art](references/from-art.md) | Front, profile, back, crown, soles and joint bends |
| `topology-charts` | [topology-charts](references/topology-charts.md) | Poles off the joints and off curves that catch light |
| `body-cage` | [body-cage](references/body-cage.md) | Outline kept, worst stretch, folds, over your clips |
| `hand-check` | [hand-anatomy](references/hand-anatomy.md) | Every fist from four sides, left and right |
| `armoured-hand`, `hair-traced-sheets`, `face-shade` | [leon-sheets-plates-shade](references/leon-sheets-plates-shade.md) | Fist clips, crown from above, five light directions |
| `head-shape`, `face-redo` | [head-shape](references/head-shape.md) | Bald head at 0, 40, 90 and 150 degrees |
| `eye-depth` | [eye-depth](references/eye-depth.md) | Closed sections, half blinks, visor clearance |
| `hair-topology` | [hair-topology](references/hair-topology.md) | Openings at joins, inner faces, UV islands |
| `hair-fit` | [hair-fit](references/hair-fit.md) | Fringe clearance, profile depth |
| `hair-motion-face` | [hair-motion-face](references/hair-motion-face.md) | Skin contacts in motion, neck turns |
| `armour-from-sheet` | [armour-from-sheet](references/armour-from-sheet.md) | Drawing and model in one pose, feet on the floor |
| `npc-rebuild` | [npc-rebuild](references/npc-rebuild.md) | Front, side and back against the drawing, the face at the size it has in play |
| `hip-coat` | [cyber-hip-coat](references/cyber-hip-coat.md) | Deformed edges, both sides of each transition |
| `shading-budget`, `cloth-lines`, `face-shadow-map` | [anime-shading](references/anime-shading.md) | Same camera before and after, cost with 0, 4 and 8 lamps |
| `soft-jiggle` | [soft-jiggle](references/soft-jiggle.md) | Millimetres per clip (adult characters only) |
| `women-movement` | [women-movement](references/women-movement.md) | Seam, floor, slide, credit |
| `cast-motion` | [cast-motion](references/cast-motion.md) | Closed stride, foot slide, springs at a fixed 60 frames a second |
| `glb-audit` | [github-modeling](references/github-modeling.md) | Reopen the exported file and compare it with the scene |
| `hair-bezier`, `godot-toon-ilm`, `retarget-mixamo`, `retarget-manny`, `tail-rig`, `weapon-ref`, `weapon-model`, `bizarre-combo` | [weapons-maps-rigs](references/weapons-maps-rigs.md) | Grip in each hand, floor, one solver per chain |

## House rules

1. Never paint nose shade, mouth or hair shadow into a face **colour** texture. A separate [face shadow map](references/anime-shading.md) is fine: it answers to the light.
2. Brows, lashes, mouth line, irises and pupils are separate meshes.
3. Stay true to each character's own proportions. A base mesh is only a base.
4. Map the topology first (draw it), then build.
5. Look at the turnaround, profile, back and detail pictures before giving a verdict, never only the front. Look at the head once without hair.
6. No sphere behind a face mask, no forehead that hangs over the outer eye, simple ears. Jawline and cheeks follow the drawing: one unbroken line from cheekbone to chin in three-quarter view.
7. Better shading must not cost more: put it into the model first, the shader last.
8. Study other people's models for method. Never copy or ship their geometry.
9. Soft-part movement and fuller body forms are for adult characters only.

## Core Principles

1. **Silhouette first, detail second.** Readable front, 3/4 and side silhouettes before any edge loops. Judge them at gameplay camera distance.
2. **Quad-dominant deformation topology.** 100% quads around deforming joints (shoulders, elbows, wrists, hips, knees, fingers) and facial landmarks (eye sockets, mouth corners, brow). Loops at a joint spread out on the side that stretches and close up on the side that folds (see [body cage](references/body-cage.md)). Finger joints are the exception: wide on both sides (see [parts](references/blockout-parts.md)).
3. **Anime facial plane discipline.**
   - Cheek and nose-bridge planes stay clean and minimal, so light doesn't break into harsh patches.
   - A subtle nose silhouette in 3/4 view without pinching the front view.
   - **Never paint nose shade, mouth or hair shadow into a face colour texture**. Shade comes from live light, by edited normals or by the [face shadow map](references/anime-shading.md); the mouth line is geometry.
   - Each character keeps their own face proportions, whatever the base mesh.
   - **Brows, lashes, mouth line, irises and pupils are separate mesh objects** (`Eyebrows`, `Eyelashes`, `Mouth_Line`, `Irises`, `Pupils`), so each can be edited and animated alone. Each carries the same shape keys as the head. Irises and pupils also get `Eye_Look_Left`, `Eye_Look_Right`, `Eye_Look_Up`, `Eye_Look_Down`; the pupils `Pupil_Small` and `Pupil_Wide`. How to split them: see [head and face](references/head-and-face.md).
   - Keep the eye layers separate. Build exposed lashes and brows as closed tapered solids. Distinguish thickness from the gap to the skin. Start with 1–2 mm clearance and tune in profile, during blinks and at game distance. Test the white, iris and highlights for depth conflicts under the final projection.
4. **Clump-based hair and secondary motion.** Layered macro-clumps (bangs, side locks, back volume, cowlick), edge flow along the future bone chain, so `SpringBoneSimulator3D` / `PhysicalBoneSimulator3D` can move them.
5. **Shading, normals and outlines.**
   - Never rely on `Shader to RGB` for the final look. The glTF importer only reads Principled BSDF inputs; the look comes from a Godot `ShaderMaterial`.
   - Smooth the face with normals borrowed from a simplified proxy head (Data Transfer, or `normals_split_custom_set_from_vertices`). Use Weighted Normals on armour.
   - One outline method per asset:
     - **A, mesh-based:** Solidify with flipped normals and a material offset, unshaded dark material. Doubles the triangles.
     - **B, shader-based (preferred):** single shell, inverted hull as the material's Next Pass (`render_mode cull_front, unshaded;`).
   - **Outlined meshes must not have split normals:** the hull tears open at every sharp edge. Use small bevels plus Weighted Normals with everything smooth, not Mark Sharp. (tested)
   - **Cloth**: coats, skirts, capes and collars get the Guilty Gear line, width and step back stored per point, no line at hidden joints, fold lines as tapered strips ([cloth lines](references/anime-shading.md)). (tested on one coat)
   - Keep the eye layers (whites, iris, lashes, brows, mouth) out of the outline. Give the inner lid edge and the inner lips points of their own and the eye material too, or ink lines show inside the eye. (tested)

## Phase 0: Reference

- Find the real concept before modelling. If the character came from an image-to-3D service, its asset page often still holds the multi-view pictures (front, sides, back).
- **Ask for part views before mapping topology** (tested). A turnaround has no view from above and shows head and hair small. Give an image model one strip of the head crops (front, both sides, back) and ask for one sheet of the head alone: front, left, back, right, from directly above with the face at the bottom, and three-quarter; same scale, every hair clump its own outlined shape, as few clumps as in the reference, no text. Use the answer for layout only: whorl, parting, how many clumps and layers, where they overlap. It redraws the proportions, so every measurement still comes from the original sheet. Save the sheet beside the model.
- Work out metres per pixel from the total height. Read widths and heights off the sheet, not from habit. Trace armour outlines as pixel coordinates.
- Views disagree: pick which one wins for each part, usually the front.
- **Studying a finished model:** take its methods and proportions (loop counts, outline curves, landmark heights), never its vertices. Models ripped from games (names like `Avatar_Male_Sword_<name>`, `Mouth_Doya01`, `Eye_Jito`, `SkillObj_...`; the three in CREDITS.md) belong to the game's studio whatever licence the uploader tags them with: study them, never ship their mesh. Converted models often have every triangle split apart: weld by distance first, then join triangles back to quads (over 90 % came back on Lyney). Look at wireframes of face, eye, mouth, hand and shoe one at a time. Check the units too: Lyney came in at 1/8 size.
- **Measure, don't eyeball.** Scale both heads to the same chin and eye height. Run the same straight paths over both and count the quads crossed (table in [head and face](references/head-and-face.md)), and measure how steeply the rows climb between cheek and ear. Two wireframes can look alike while the rows differ by 20 degrees. (tested)
- **Compare depth, not only outlines.** Two heads can share front and side outlines and still differ by 10 mm in sockets and cheeks. Cast rays from the front on a 2 mm grid over both, subtract, and colour the difference (red too far out, blue too far in). That one picture shows every wrong area. (tested)
- If there are several sheets of the same head, use the one that shows every part you build. Leon has a bald sheet without ears and one with ears: the second is the reference. (tested)
- Zoom into each part of the concept until it fills the picture and read its measurements in mm before building: shoes and hands are always less simple than they look at full height.

## Phase 1: Scene, Orientation and Scale

- 1 Blender unit = 1 metre. Typical anime character height 1.55-1.75 m.
- **Model facing -Y in Blender. It arrives facing +Z in Godot (tested).** +Z is the glTF and Godot model-front convention (`Vector3.MODEL_FRONT`), but `look_at()` and "forward" movement use -Z. Turn the model 180 degrees in its scene, or use `look_at(target, up, true)`. Do one of the two, never both.
- Apply rotation and scale (`bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`). Origin at (0, 0, 0) between the feet.
- Mirror modifier on X with Clipping, `merge_threshold = 0.001`; or build one half by script, mirror it and weld the seam.

## Output and Scripting Rules

- Isolate the target collection. Don't touch other objects in an open, unsaved Blender session.
- Print a summary: triangles and quads per mesh, material slots, shape keys, problems found.
- Keep the build script beside the model, with shapes and colours as editable numbers.
- Save a rebuild beside the current game asset with its scripts, pictures and a README. Replace the one in the game only when asked.
- When reviewing topology or screenshots, flag unapplied transforms, wrong facing axis, missing joint loops, lost custom normals, shadows painted into a face texture, outline tears, Z-fighting, folded quads beside the eyes, open sheets without a lining, eyes that sit too high, shallow sockets, and gaps between lid and eye white in side view.
- Say plainly what still differs from the concept.

## Lessons that cost the most time

- **One closed mesh per hand** before any detail: wrist and palm first, the thumb branching off through a loop, neighbouring fingers sharing the edge of their web.
- A joined Blender object can still hold dozens of loose pieces: count the connected parts. Prove a planned loop with `trace_loop.py` on the quad cage; an exported .glb can no longer show it.
- Before bridging two rims, match point count, one landmark and direction. Put reductions and triangles away from the folding side.
- When cutting a patch out of a grid, remove only faces whose points **all** belong to it.
- A valid quad can export with a collapsed triangle: two points on the same spot, usually in end caps. Run `audit_surface.py` on the final .glb.
- Check that weights add up per bone: rings that name the same bone twice lose weight.
- A changed packed image can export its old pixels. Load it as a new image, pack again, and look at the .glb.
- Blender keeps shape-key animation in a slot of its own: check that corrective curves are really in every exported clip.
- Test movement at 60 frames a second with three steps between frames. A sweep at 15 a second missed contacts.
- Solve a contact at its source (shorten a liner, move a collar, reroute a lock) before making springs stiffer.
- Generated plan pictures are predictions. Show the real wireframe from Blender.
- Passing technical checks says nothing about likeness. Say what was not tested.
