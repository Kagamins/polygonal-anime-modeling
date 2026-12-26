# Scripts

Working tools from the builds this skill was written from (Solia, the female Frame, Mike, Leon, a cast of 32 heads, Silver, Cyber Agent). Each file has a header: origin, what it does, local imports, hard-coded paths. They are templates: copy a folder for a new character, change the paths and the number tables, keep the structure.

## Setup

- Python 3.11+ with `numpy`, `opencv-python`, `scipy`, `Pillow`.
- Blender as a module (`pip install bpy` matching your Python) or run inside Blender: `blender -b -P script.py -- args`. Tested with Blender 5.3.
- Godot 4.x for `09_godot` (tested 4.7.2). `run.sh` and `runf.sh` show the headless call (`xvfb-run`, `--rendering-method gl_compatibility`, `--fixed-fps 60` for springs). They expect a Godot project with the game's character scenes; change the paths at the top.
- Scripts read and write `.npz` files in the current folder (`cage.npz`, `skin.npz`, `clips.npz`, `bones.json`, `mesh.npz`). Run each group from one working folder.

## Order for a new character (body cage route, as for Silver and Cyber Agent)

1. `03_cage_transfer/clips.py` on the old game .glb -> `clips.npz`, `bones.json`.
2. `03_cage_transfer/msec.py` (old model sections) and `smeasure.py` (tables on her bones; edit landmark heights) -> tables.
3. `03_cage_transfer/scage.py` -> `cage.npz`; check with `look_s.py` over the turnaround.
4. `START=joints.json python 03_cage_transfer/skin_s.py 150` -> `skin.npz` (prints outline kept, worst stretch, folds per joint).
5. `03_cage_transfer/forms.py` numbers for bust and seat (adult characters only).
6. Write her outfit file from `08_outfits/outfit_coat_cyberagent.py` or `outfit_silver_armour.py` (uses `00_common/parts.py`), her hair from `07_hair/`, her paint from `paint_*.py`.
7. `08_outfits/finish_*.py`: builds on the game armature, replaces old chains, bakes, paints, checks, exports .glb and .blend.
8. `09_godot`: `test_turnaround.gd`, `test_poses.gd`, `test_head_eyes.gd`, then `runf.sh test_spring_swing.gd <id> idle_loop_fit walk_loop_fit sprint_loop_fit`.

## Order for the Frame body from scratch

`02_body_cage/`: `sheet.py` -> `measure.py` -> `cage.py` -> `flow.py` (check the map) -> `look.py` (fit, repeat) -> `clips.py` -> `skin.py` + `tune2.py` -> `export.py`.

## Order for heads

- VRoid base: `04_head_vroid/` `refcut.py` (aligned crops) -> `land.py` + `refs.py` + `cfgs.py` -> `neck.py` -> `shape.py` -> `fit.py` -> `paint.py` -> `join.py` -> `export.py`.
- Hand-built, one character: `05_head_handbuilt/single_cage.py` (tables from `single_edit_tables.py`) -> `single_shapes.py` -> `single_build.py`.
- Hand-built, a cast: `cast_specs.py`, `cast_looks.py`, `cast_neck_rings.py`, `cast_lens_spec.py`, `cast_details_spec.py` hold the numbers; `cast_cage.py` -> `cast_shapes.py` -> `cast_build.py` (calls `cast_details_build.py`, `cast_helmet_cut.py`) -> `cast_pack.py`.

## Paths

Every path in these files is relative to the folder you run from: `project/` holds your game project and source sheets, `work/` the intermediate files, `out/` the results. `game/` stands for a Godot project folder. Godot itself runs from its `--path` folder, so give the `.gd` files absolute paths. The names after that (`tripo_silver.glb`, `base_female.glb`) are the example characters: put your own there. No model, sheet or motion file is included.

## Folders to put on PYTHONPATH

Scripts import their neighbours by file name. These also need files from other folders, for example `PYTHONPATH=scripts/00_common:scripts/03_cage_transfer python scripts/08_outfits/finish_silver.py`.

| Folder | Script | Also needs |
|---|---|---|
| `00_common` | `jiggle_bones.py`, `parts.py` | `03_cage_transfer` |
| `01_study` | `reduce_pictures.py` | `02_body_cage` |
| `03_cage_transfer` | `look_s.py` | `00_common` |
| `05_head_handbuilt` | `cast_build.py`, `cast_meas.py`, `cast_specs.py`, `single_build.py` | `04_head_vroid` |
| `06_full_character_solia` | `solia_build.py` | `00_common` |
| `07_hair` | `hair_bob.py`, `hair_long_chains.py`, `hair_long_map.py`, `hair_map_draw.py` | `00_common` |
| `08_outfits` | `outfit_coat_cyberagent.py`, `outfit_silver_armour.py` | `00_common`, `03_cage_transfer`, `06_full_character_solia` |
| `08_outfits` | `finish_cyberagent.py`, `finish_silver.py` | `00_common`, `03_cage_transfer`, `07_hair` |
| `08_outfits` | `quick_views.py` | `00_common`, `07_hair` |
| `08_outfits` | `paint_cyberagent.py`, `paint_silver.py` | `03_cage_transfer` |
| `10_full_character_leon` | `chk.py`, `kit.py` | `00_common` |
| `15_head_shape` | `rig_jef.py` | `10_full_character_leon` |
| `15_head_shape` | `hv.py` | `15_head_shape/face_redo` |
| `15_head_shape/face_redo` | `land.py` | `10_full_character_leon`, `15_head_shape` |
| `15_head_shape/face_redo` | `cast.py` | `11_two_am_build` |
| `15_head_shape/face_redo` | `build.py`, `fit.py` | `11_two_am_build`, `15_head_shape` |
| `15_head_shape/face_redo` | `proto.py` | `15_head_shape` |

## Index

### 00_common: Shared tools

| File | What | From |
|---|---|---|
| [trace_loop.py](00_common/trace_loop.py) | Check an ordered interior ring on an authored quad cage. [Usage and limits](../references/github-modeling.md#prove-the-intended-loops-before-skinning) | Shells hands, 21 Dec |
| [audit_surface.py](00_common/audit_surface.py) | Read a packed Blender GLB with NumPy and glbio.py. Locate collapsed triangles and measure UV stretch and density. [Usage and limits](../references/github-modeling.md#check-the-actual-triangles-and-uvs) | Shells exports, 21 Dec |
| `polykit.py` | Quad-modelling kit: rings, lofts, bridge, caps, mirror+weld, relax, Catmull-Clark matrix, checks. Used by the Solia builds. | Solia v1-v4, 16-17 Dec |
| `cel.py` | Cel (toon) preview renders of a .blend or .glb from Blender, any shape key on. | all characters |
| `zr.py` | Tiny numpy z-buffer renderer (no Blender): correct overlaps, per-face colours, wire overlay. | hair and outfit checks |
| `partview.py` | Wire pictures of any masked part of a cage from chosen views. | body cage checks |
| `parts.py` | Generic outfit parts as numbers: body at smooth level, plates lifted off it (shell), turned tubes, caps, orbs, frames, hands, weights. Reads cage.npz, skin.npz, clips.npz, bones.json from the working folder. | Silver 19 Dec, Cyber Agent 19 Dec |
| `thumbs.py` | Rewrites only the thumb tracks of clips so the thumb folds over a closing fist. | Solia v2 |
| `glbio.py` | Read and write a .glb directly (swap an embedded image) without Blender. | Solia face repaint |

### 01_study: Studying models and measuring heads

| File | What | From |
|---|---|---|
| `loops.py` | Counts quads crossed on the same paths over two heads (loop-count table). | Solia v2 |
| `slope.py` | Mean slope of the cheek-to-ear rows by height (side-view flow check). | Solia v3 |
| `flowview.py` | Side and 3/4 edge flow of three heads lined up by chin and eye. | Solia v3 |
| `strain.py` | Edge stretch over all clips for a region (share <0.5x and >1.5x, worst edge). | Solia v2 |
| `handview.py` | Wire+shade pictures of one hand in its own frame, coloured by stretch, at clip frames. | Solia v2 |
| `eyedepth.py` | Skin depth behind the nose bridge over the eye region, in mm (socket table). | Solia face fix |
| `joint_knee_test.py` | Knee test: the same limb with different joint loops bent by two bones; measures outline kept. | body cage trial 17 Dec |
| `joint_loops.py` | Joint loop builder: loop heights front/back, weights, cap ring and island. | body cage trial |

### 02_body_cage: Body cage from a turnaround sheet (the female Frame)

| File | What | From |
|---|---|---|
| `sheet.py` | Rebuild four sheet views from tiles and cut masks. | Frame 17 Dec |
| `measure.py` | Numbers off the sheet in metres: half widths, arm top/bottom, front/back line, calibrated on drawn joints. | Frame |
| `cage.py` | The named body cage (neck to wrist and ankle): torso grid, arm hole, V hip rows, rings for breast and seat, joint loops. | Frame |
| `flow.py` | Colour flow map of the cage (green rings, white V rows, orange/pink rings). | Frame |
| `look.py` | Draws cage or smooth body over the sheet and prints the outline error. | Frame |
| `skin.py` | Joint weights as fields (turning line differs on stretch and fold side). | Frame |
| `tune2.py` | Random-search tuning of the joint fields on the game clips (outline kept, worst stretch, folds). | Frame |
| `clips.py` | Samples the game clips (16 clips x 5 frames) into clips.npz. | Frame |
| `export.py` | Exports the cage body onto the game armature as .glb. | Frame |
| `even.py` | Evens point spacing along rows. | Frame |
| `sil.py` | Silhouette masks of the body for comparison. | Frame |
| `worst.py` | Lists the worst stretched faces. | Frame |
| `reduce_templates.py` | Loop reduction templates (4-2, 3-1, 5-3, 3-2, 2-1) built, checked and smoothed. | 17 Dec |
| `reduce_tube_test.py` | Tube test of a reduction row near a bend. | 17 Dec |
| `reduce_pictures.py` | Pictures of the reduction templates. | 17 Dec |

### 03_cage_transfer: Cage carried onto another character

| File | What | From |
|---|---|---|
| `smeasure.py` | Body tables for a new character, carried from a measured one onto her bones (landmark map). | Solia 18 Dec -> Silver -> Cyber Agent 19 Dec |
| `scage.py` | Places the Frame cage on the new character: same names and loops, her surfaces and heights -> cage.npz. | Solia/Silver/Cyber Agent |
| `bcage.py` | The cage builder used by scage.py (copy of the Frame cage with hooks for tables). | Solia/Silver/Cyber Agent |
| `skin_s.py` | Joint weight fields read through the landmark map, tuned again on her clips: python skin_s.py N (tries per joint). START=joints.json to start from tuned values. | Solia/Silver/Cyber Agent |
| `forms.py` | Bust and seat domes (x, z, height, half widths) and their jiggle bone placement. | Solia/Silver/Cyber Agent |
| `msec.py` | Cross-sections of the old game model (widths and depths by height) as numbers. | Cyber Agent |
| `look_s.py` | Cage beside and over the turnaround; outline in green on the sheet. | Cyber Agent |
| `clips.py` | Samples the character clips into clips.npz and bones.json. | Cyber Agent |

### 04_head_vroid: Head from the VRoid face

| File | What | From |
|---|---|---|
| `land.py` | Feature positions of each character read off a front render of the original model. | cast 17 Dec |
| `refs.py` | What each reference drawing asks for, in pupil distances (chin, mouth, nose, eye size, slant); softlight option. | cast 17 Dec |
| `shape.py` | Wraps the VRoid face onto the character own face in all 57 expressions; brows, lashes, mouth line as meshes. | cast 17 Dec |
| `cfgs.py` | One settings block per character (CH=<name>). | cast 17 Dec |
| `fit.py` | Clears hair/helmet/ear guards from the new face. | cast |
| `neck.py` | VRoid face + nape patch + collar welded to the jaw seam in every expression. | cast |
| `join.py` | Joins in-game body, hair and accessories with the new head. | cast |
| `paint.py` | Face and eye textures for the VRoid face recoloured per character (no nose/mouth/hair shadow). | cast |
| `mask.py` | Finds face skin by colour and place where it shares a part with hair or helmet. | cast |
| `marks.py` | Lines and marks of each reference drawing in the aligned crop. | cast |
| `brows.py` | Eyebrows as drawn: centre line and thickness. | cast |
| `place.py` | Where the face goes: depth that puts cheeks and eyes at the old depth. | cast |
| `turn.py` | Traces a bald-head turnaround: jaw outline, profile, jaw line. | Leon v2 |
| `refcut.py` | Crops a reference aligned on the pupils (150 px apart, eye line 330 of 600). | cast |
| `export.py` | One mesh like the game bodies, part ids in UV2, shapes and clips. | cast |
| `sheet.py` | Head close-ups front and 3/4. | cast |
| `look2.py` | Model beside its reference at the same pupil distance. | cast |
| `vicky_uv.py` | Old face kit out, UV seams welded, one even texture layout. | Vicky 17 Dec |
| `vicky_touch.py` | Body texture redrawn by material colour, borders smoothed in 3D across seams. | Vicky 17 Dec |
| `retexture_old_face.py` | Repaints an old face on the parts the mesh really has (eyeballs, lash strips, brow ridge) on its own 2048 texture. | Mike 17 Dec |

### 05_head_handbuilt: Hand-built heads, details and lenses

| File | What | From |
|---|---|---|
| `single_cage.py` | Hand-built Silhouette-type head cage, 913 points, 872 quads, colour bands; tables for one character. | Mike/Leon 17 Dec |
| `single_shapes.py` | Cage -> 27 expressions -> one Catmull-Clark step -> eyes, lashes, brows, mouth parts -> mesh.npz. | Mike/Leon |
| `single_build.py` | mesh.npz + the in-game body -> blend and glb. | Leon |
| `single_edit_tables.py` | Measured tables from a bald-head turnaround (with ears). | Leon |
| `single_edit_crease.py` | Eyelid crease strip that rides half way with the lid. | Leon |
| `hairfix.py` | Tucks back hair behind the ears (points only). | Leon |
| `cageblend.py` | Saves the coloured low cage as a .blend. | Mike/Leon |
| `pics.py` | Comparison pictures. | Leon |
| `cast_cage.py` | The same 913-point cage carried to any character from its own measurements. | cast of 32, 17 Dec |
| `cast_shapes.py` | Expressions and parts for any character. | cast |
| `cast_build.py` | Cage + expressions + own body -> blend and glb (CH=<name>). | cast |
| `cast_specs.py` | What each drawing shows (eye corners, lid peak, iris, lash) in 1/150 pupil distance. | cast |
| `cast_looks.py` | Colours and small choices per character. | cast |
| `cast_meas.py` | Numbers from the fitted head of the last pass. | cast |
| `cast_neck_rings.py` | Neck ring of each body. | cast |
| `cast_details_spec.py` | Face details (moustache, scars, marks) as mesh specs read off each drawing. | cast |
| `cast_lens_spec.py` | Lens outlines, tint, alpha, frame and helmet openings per character. | cast |
| `cast_details_build.py` | Builds details and see-through lenses; every point hangs on a face triangle so it follows all expressions. | cast |
| `cast_helmet_cut.py` | Cuts the drawn opening into an old helmet shell, drops painted face and glass, keeps the glass surface for the new lens. | cast |
| `cast_helmet_rim.py` | Cuts a one-piece helmet along a smoothed painted edge and adds a real rim. | cast |
| `cast_tint.py` | Texels of one kind inside chosen faces take the colour of the rest of their face. | cast |
| `cast_recolour.py` | Moves drifted texture colours back to the drawing. | cast |
| `cast_pack.py` | Packs the glb as the game wants it (body first, jpeg texture, small face pictures). | cast |
| `cast_part_map.py` | Part map of a game head by part id and texture. | cast |
| `mat_lens.gd` | Godot: lens surface unshaded, alpha blended, no culling, no outline, no shadow. | cast |

### 06_full_character_solia: A complete hand-built character (Solia)

| File | What | From |
|---|---|---|
| `solia_build.py` | Full hand-built character: surfaces from the sheet, body, armour plates, gloves with fingers and thumb, shoes. Uses polykit. | Solia v1-v4 |

### 07_hair: Hair

| File | What | From |
|---|---|---|
| `hair_whorl_locks.py` | Hair as locks from one whorl over a closed inner cap (one line of numbers per lock). | Solia 18 Dec |
| `hair_map_sheets.py` | Hair built from its topology map: welded bell sheets parting into points, pleats. | Solia 18 Dec |
| `hair_map_draw.py` | Draws the hair topology map from the same list hair_map_sheets.py builds from. | Solia 18 Dec |
| `hair_long_chains.py` | Long hair: welded sheet, fringe, locks, back sheet, lining and walls; chains and weights. | Silver 19 Dec |
| `hair_long_map.py` | Map for the long hair. | Silver 19 Dec |
| `hair_bob.py` | Short bob: side parting, 4-point fringe, welded bob of 9 points, 5 short chains. | Cyber Agent 19 Dec |

### 08_outfits: Outfits, paint and finish

| File | What | From |
|---|---|---|
| `outfit_silver_armour.py` | Armour character example: plates lifted off the body, pauldrons, orbs, crest, boots. | Silver 19 Dec |
| `paint_silver.py` | Paint by place example (baked rest position -> colour per texel). | Silver |
| `finish_silver.py` | Builds every object on the game armature, chains, atlas, checks, glTF. | Silver |
| `outfit_coat_cyberagent.py` | Coat example: top lifted from body faces, skirt loft of level rows tucked under, collar, cuffs, pads, plates, boots, ear pods, coat chains. | Cyber Agent 19 Dec |
| `paint_cyberagent.py` | Paint by place with colours matched to the old texture medians. | Cyber Agent |
| `finish_cyberagent.py` | Finish: replaces old hair/coat chains and their clip keys, builds objects, atlas, checks, glTF. | Cyber Agent |
| `quick_views.py` | Quick z-buffer views of all parts without Blender. | Cyber Agent |

### 09_godot: Godot checks

| File | What | From |
|---|---|---|
| `test_poses.gd` | Poses (idle, sprint, crouch, sit, sword, punch, fold, roll) rendered with the game shaders. | 18-19 Dec |
| `test_head_eyes.gd` | Head views and eye/expression keys. | 18 Dec |
| `test_spring_swing.gd` | Spring chain swing per clip (angles) and frames; run with --fixed-fps 60. Env SHOTS, HAIR=k,d,g. | 18-19 Dec |
| `test_turnaround.gd` | T-pose turnaround and head views with reset_bone_poses(). | 19 Dec |
| `test_jiggle.gd` | Jiggle bone check. | 18 Dec |
| `jiggle.gd` | Minimal AccSprings-like spring chain driver for tests. | 18 Dec |
| `test_import_checks.gd` | Import checks: bones, rest pose, clips, blend shapes, facing. | 17 Dec |
| `view_shots.gd` | Any view, clip time, expression or light in one call; `FOCUS=<bone>` follows a bone. Needs `cel.gdshader` and `ink.gdshader` in the project. | Leon, 23 Dec |
| `view_mat.gd` | The same views with the materials of the .glb. | Leon, 23 Dec |
| `record_springs.gd` | Frames of a clip with springs running and capsule colliders, 60 steps a second. | Leon, 22 Dec |
| `cel.gdshader`, `ink.gdshader` | Simple cel and outline shaders for test pictures, not the game's look. | Leon, 22 Dec |

`09_godot/run.sh`, `runf.sh`: headless Godot runners (paths to change).

### 10_full_character_leon: armour, coat, traced hair, plated hands

Order: `ear.py` once, then `python3 final.py 4096` (it loads `outfit.py`, `body.py` with `hand.py`, `hair.py`, `hairnorm.py`, `tones.py` and `face.py`), then `chk.py` and `ex.py`. Compile `ras.c` first (`gcc -O3 -march=native -shared -fPIC -o ras.so ras.c`). `polykit.py` comes from `00_common`. Drawings, the old body and the head .blend are not included. Method: [leon-sheets-plates-shade](../references/leon-sheets-plates-shade.md).

| File | What | From |
|---|---|---|
| `final.py` | Assembly: chains, parts, atlas, baked shade, groups, export | Leon C-E |
| `body.py`, `outfit.py`, `kit.py`, `pal.py` | Suit, armour, legs, coat; strips and slabs; colours | Leon C-E |
| `hand.py` | Plated hand over a dark inner hand | Leon E |
| `hair.py`, `hairnorm.py`, `tones.py` | Traced hair sheets, their shading directions, tones read from the drawing | Leon D |
| `face.py` | Lashes, eye corners, jaw corner, shading directions | Leon E |
| `ear.py` | Modelled ear | Leon C |
| `chk.py`, `ex.py` | Checks on mesh, rest pose, clips, stretch; expression sheet | Leon C-E |
| `ras.c` | Fast triangle rasteriser used for the atlas | Leon C |

### 11_two_am_build: Silver V5 and Cyber Agent V5 (24 Dec)

Silver: `all5.sh` (cage `bcage.py`, `scage.py`, `flat.py`, weights `skin_s.py`, parts `silver5.py`, export `out5.py`, checks `chk5.py`). Cyber Agent: copy `smeasure_cyber.py` as `smeasure.py`, run `warp.py`, then `python outc5.py head_and_hands.glb out.glb` (parts in `cyber5.py`, coat, collar and body colours in `coat5.py`). Tools for both: `kit5.py` (surfaces, plates, tubes, lines, cuts), `glb.py` (edit a .glb without Blender), `wire.py` (wireframe board of the new parts). Needs `bpy` for its ray tree only. Drawings and the .npz tables are not included. Paths to change: `work/s5`, `work/cy5`, `work/c3`.

### 12_movement (24 Dec)

| File | What |
|---|---|
| `fem_bake.gd`, `fem_bodies.gd` | Bake idle, walk, jog, run, sprint and 12 weapon holds for one body; each woman's manner |
| `st.py`, `ex.py`, `out.py` | Read 100STYLE .bvh, find and measure stride cycles, write a closed one for `fem_bake.gd` |
| `check.gd` (on `meas.gd`) | Posture, floor, slide and seam of every baked clip |
| `side.gd`, `pic.sh`, `pair.gd` | Picture rows; old and new side by side as film frames with springs |

`09_godot/soft_jiggle.gd`: the soft-part modifier ([soft-jiggle](../references/soft-jiggle.md)).

### 14_hands (24-25 Dec)

Compile `wires.c`, copy the bodies to `orig/`, run `dump.gd` and `poses.gd`, look with `sheet.py`, measure with `meas.py`, then `doit.sh ids...` (fix, apply, read back) and look with `ba.py`. `seat.py` first when a hand lies beside its bones (then `NOFIX=1 ./doit.sh id`). `same.gd` proves the rest is unchanged. Method: [hand-anatomy](../references/hand-anatomy.md).

### 15_head_shape (26 Dec)

Face shadow map: `facemap.py`, `face_uv.py in.glb out.glb`, `face_head.gd`, `toon_face_part.txt`, `face_test.gd`.

Jawline and cloth lines: `jawface.py` (jawline and cheeks), `t1j.py` and `build3.py` (whole order), `gg_weights.py`, `cel_outline_cloth.gdshader`, `gg.gd` (cloth lines).

`forehead_check.py body.glb "01 Skull" "01 Gaze"` measures any head. `t1.py` shows the order for a whole head: weld, forehead, trim, back, settle. `ear1.py` sets a simple ear into a finished head. `bench.gd` times two shaders by turns. Method: [head-shape](../references/head-shape.md), [anime-shading](../references/anime-shading.md).

**Also here:** the face builder as used for the whole cast, and Jef: `jk.py` (kit), `body_jef.py`, `head_jef.py`, `tex.py` (unwrap and paint), `rig_jef.py` (own bone lengths, pack folder), `look.py` with `ras.c` (render beside the drawing), `t3.gd` (any clip, view, expression), `floor.gd` (feet against the floor). Needs `xatlas triangle shapely embreex` from pip.

### 16_npc_rebuild (26 Dec)

The kit for a character typed in the pixels of its drawing. Method: [npc-rebuild](../references/npc-rebuild.md). Needs `numpy`, `scipy`, `opencv-python`, `shapely`, `triangle`, `xatlas`, `embreex`. Compile the drawing helper first: `gcc -O3 -march=native -shared -fPIC ras.c -o ras.so -lm`.

| File | What |
|---|---|
| `jk.py`, `kit.py`, `plates.py`, `arms.py` | Bevelled solids, lofts, plates, bands, cloth, straps, hoses; faces and locks; arms typed hanging and laid on the skeleton, gloves on the finger bones |
| `tex.py`, `rig.py`, `pack_cf.gd` | One atlas painted by place; weights by place into the kept skin; the scene for the game |
| `dumpnpz.gd`, `gio.py` | Write out and read the skeleton and skin of the body you replace (folder `old/`) |
| `look.py`, `zoom.py`, `ras.c` | Model beside the drawing at the same scale: `python3 ../zoom.py out.jpg f -150 0 150 700 1` in the character's folder |
| `calm.gd`, `cel_outline.gdshader` | No specks of ink inside a fine face. The shader reads the global shader parameters `cel_line` and `storybook` |
| `innkeeper/`, `oracle/` | Two complete characters: `body_*`, `head_*`, `paint_*`, `pal_*` (colours), `rig_*`, `conf.json`, `view.json`, `go.sh` |

Not included, because they come from the project: the drawing `d.png`, the folder `old/`, and the head parts, which you make with the face builder in `15_head_shape/face_redo` (rows `innkeeper` and `oracle`; looked for in `16_npc_rebuild/face/n_<name>/`, with their place in `place.json`). Without them the body still builds: set `NOHEAD=1` for `zoom.py`.
