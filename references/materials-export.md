# Materials, UVs, rigging prep, export and proof

## Phase 3: Materials, UVs, Rigging Prep

- **Materials:** named slots (`mat_skin`, `mat_hair`, `mat_eyes`, `mat_outfit` or `mat_armor`, `mat_suit`), Principled, Roughness 1.0, Specular IOR Level 0.0. They may share one atlas. Fewer surfaces means fewer draw calls.
- **UVs:** non-overlapping in 0-1 (`UVMap`). Hair strips straight and vertical. Give the face more texels than the hidden scalp, chin and lips included. Keep both halves of the face joined at the centre line: as two islands, painted details split down the middle. (tested) The bake margin must be smaller than half the gap between islands, or colours bleed into neighbours.
- **Baked shade:** bake occlusion into the atlas for depth, but not round the eyes, lids and brows: it stays behind as a dark patch when they move. (tested)
- **Jaw shadow:** paint the underside of the jaw one shade darker, starting exactly at the jaw loop: it draws the jawline from every angle. Lay out the UVs there by distance along the skin, not by height, or the edge turns into a saw. Give the edge about 2 mm of softness, and no baked shade on top of it. (tested)
- **Skeleton:** for a character already in the game, import its current GLB and keep its armature untouched. Same bone names and rest pose means every clip still works. For a new one: a single root, `Root > Hips > Spine > Chest > Neck > Head`, no orphan bones.
- **Weights:** armour follows one bone or a fixed two-bone mix; the suit blends across joints. Below the crotch the inner thigh belongs to the thigh bone only, or the legs web together in wide stances. (tested)
- **Cloth bones, as on Lyney:** cape 10 chains of 9 bones, coat tails 19 bones a side, big bow 11 a side, short hair only about 10 in all. At most 4 bones per point, mostly 2 on cloth. The face follows the head bone alone.
- **Expressions:** shape keys on the head mesh: blink, angry, sad, happy, A/I/U/E/O. Reuse the game's existing key names. Set each key's `value = 0` after adding it: recent Blender adds new keys switched on. (tested)
- Rigid weapons and accessories stay separate meshes or use attachment markers; don't merge them into the skin.
- **Replacing parts that had chains** (tested on Silver and Cyber Agent): delete the old `Acc_<Piece>_*` bones, their vertex groups and the fcurves that key them in every clip (30,240 keys on Cyber Agent), or the clips warn and the old bones still pull. Then add the new chains with their own names. Delete the old mesh parts by part id or name, keep the hand-built head and its face meshes.


## Phase 4: Export and Validation

```python
bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True,
    export_normals=True, export_tangents=False, export_skins=True,
    export_morph=True, export_morph_normal=False, export_apply=False)
```

- **Never use `export_apply=True` on a mesh with shape keys and a modifier besides Armature: the expressions are dropped without an error (tested).** Apply Mirror, Solidify, Subdivision and Weighted Normal before creating the keys, and export with `export_apply=False`.
- `export_tangents=True` only when the asset has a normal map.
- `export_morph_normal=False` keeps the smooth proxy normals on the face during expressions.
- Armature and meshes at scale (1, 1, 1).

Then prove it:

1. Render front, side and back in the sheet's framing and tile them with the concept. Fix the biggest difference first: proportions, then silhouette, then colour, then detail.
2. Play real clips: idle, sprint, wide sword swing, crouch. Look at hips, shoulders and knees.
3. Measure the joints (see Body Cage and Joints) and the stretch: for every clip at five frames, compare each edge's length with its rest length, weighted by that length, for thumb, toe bend, neck, knees. Report the share below half and above 1.5 times, plus the worst edge. Colour the worst faces red in a picture: it shows at once which loop is missing. (tested)
4. Render every expression, front and 3/4, in Godot as well as Blender. Blender bends custom normals with the shape keys, so it can show jagged shade beside an open mouth that Godot doesn't have. (tested)
   - Check that eyeballs, irises and teeth face outward. Blender shows them either way; Godot drops them and the eyes go empty. (tested)
   - Judge small ink marks in Godot. Black specks at the mouth corners in a Blender outline preview did not appear there. (tested)
5. Measure the bare face against the outline and profile curves and print the error in mm. Under 0.5 mm on average is reachable.
6. Run every check on the exported file itself. A cage saved by an earlier step can be out of date, and a failed build leaves the old picture in place: check the file's time before trusting it.
7. Run the springs: walk, sprint and idle at a fixed 60 frames a second, from behind and in front; print the swing of every chain (`scripts/09_godot/test_spring_swing.gd`). Look at the frames, not only the numbers.
8. Import in Godot headless. Check bone count, names and rest pose against the old model, the clip list, the blend shape names and the facing axis. View it with the game's own toon and outline shaders beside the current model.


## Additional checks for an existing skinned character

Tested with Silver in Blender 5.3.1 and Godot 4.7.2 on Windows. Adapt the measurements, names and vertex groups to the recipient character.

1. Keep the source file intact. Make a fresh turnaround and detail sheets, then draw the surface plan. Check the profile directions and crown view visually. For an existing rig, scale distances from the main turnaround and keep the skeleton landmarks fixed. Use the other sheets for shape and overlap.
2. To follow an irregular band, cast rays from the centre of each leg at the required height and angle. Use the hit triangle's barycentric coordinates to blend the three sets of bone weights. Retain four influences and normalize them. Line the curved shell with intermediate return rings following the underlying limb. A single straight closing span can emerge through the outer shin when outlined.
3. Match the stocking texture boundary to the same height function as the plate. If changing a packed image, save and load the new pixels as a fresh datablock, remap users and pack again. Reopen the file and inspect the GLB in the engine for stale pixels.
4. To reduce arm contact, move the curtain and its guide chains together. Try a gradual blend into the upper spine below the nape, leaving the fringe on the head. Test both ends of the motion range. Silver uses a maximum spine contribution of 0.79, which reduces independent swing and raises the tips in a sprint. Tune this value per character. Record sampled contact against upper arm and forearm capsules with springs active. Check front and rear renders for folding and armor intersections too.
5. When replacing spring chains, remove only curves targeting missing accessory bones. Compare animation names, durations, joint names, rest transforms and morphs to the donor. Document intentional changes.
6. With a Blender GLB and a matching audit, run the two checks below. The first checks embedded buffers, totals and compatibility. The second samples five times per clip and writes stretch.json with length-weighted percentages and extreme edge IDs. It targets Silver's body, hand and armor meshes and ignores runtime springs. Retarget those group filters before testing another model.

~~~text
python scripts/00_common/check_export.py new.glb donor.glb mesh_report.json
python scripts/00_common/stretch_glb.py new.glb
~~~
