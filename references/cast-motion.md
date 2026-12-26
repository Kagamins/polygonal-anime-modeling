# Humanoid remodeling and motion review

For the women's walks, runs and idles use [women-movement](women-movement.md); for chest, seat and hips use [soft-jiggle](soft-jiggle.md). Both are newer than the spring values below.

## Establish the reference set

Index by asset ID and role. Resolve aliases, alternate bodies, optional bosses and custom replacements. Keep unique designs even where two actors share a skeleton. Record any omitted nonhumanoid forms. For each asset keep the concept or turnaround, front, side and back, an unobstructed head and hair view where possible, and a map of the regions to change. Label source renders separately from concept art. A finished model from another character is a construction example. Its proportions and facial landmarks belong to that character.

Compare the neutral silhouette and line of action first. Give each face its own jaw, cheek planes, eye apertures and fringe. Carry offsets through every expression. For a sealed helmet, model the visor, brow and recesses. Honor rigid crests, masks and bald designs. Match skin in a common color space across body and face. Place hard trim on the fitted surface and transfer its weights. Verify the active UV set, part IDs and morphs after export. Keep raised details clear of lenses and moving lids.

## Motion design

Start with the rig's existing clips, bind matrices, influence counts and named groups. Check which bones actually carry the mesh. Keep original clips and add an alternate walk as a separate action. Prefer a matching actor-specific take, then a compatible character build. Check generated or licensed clip libraries and their metadata first. Export a closed stride, preserve foot contact timing and record speed. For a different rig transfer rotation relative to the rest pose, fit pelvis translation to leg length and check foot slide. Do not force a shared walk onto guards, creatures or characters with unusual legs.

For a suitable adult body, separate left and right response on the upper chest, lateral hips and rear pelvis. Keep child and teen models on standard skeletal and costume motion. Use ordinary articulation and equipment motion on rigid mechanical bodies. Do not attach soft tissue springs to hard components by default.

| Region | Parent | Weighting and restraint |
| --- | --- | --- |
| Chest | upper spine | Keep collar, shoulder sockets and center fastenings stable. Use lighter motion for fitted plate. |
| Hip | pelvis | Place pivot inside each outer thigh. Fade across waist and upper leg loops. |
| Glute | pelvis | Spread support over the rear contour. Ease at center, belt and thigh fold. |
| Clothing | underlying region | Share broad movement. Preserve separate skirt and coat motion at free edges. |
| Hair | head | Keep roots and fringe stable. Vary the free length, drag and stiffness across locks. Blend long outside strands toward the upper spine where they pass the arms. |

For a human-scale rig, start with a 14–16 cm pivot-to-tip lever for the torso or hips. Scale to the actual build. A live chain needs both a weighted root and a terminal bone. For example Acc_Hip_1_k112d74g0_0 and Acc_Hip_1_k112d74g0_tip select stiffness 11.2, drag 0.74 and zero gravity. Give each side its own chain. Smooth weight masks at the boundaries, preserve existing leg support and normalize the strongest four influences. Seek small settling movement. Verify the displacement of the surface in millimeters as well as the rotation.

## Prove the result

Instantiate the GLB in Godot, attach AccSprings once, advance the clip manually and call drive with actual movement at a fixed 60 Hz. Let springs settle before sampling. A generic GLB viewer lacks this runtime. Check the whole walk and sprint cycle, a strike with recovery, and representative deep bends. Sample the modified skeleton after spring evaluation. Compare hair vertices with moving upper-arm and forearm capsules, inspect the glove guard and back silhouette, and review skirt and plate collisions. Scale the proxies to the rig. Contact-free samples only establish clearance for those samples and proxies.

Show previous and updated builds at the same framing. Include front three-quarter, side and rear angles, slow playback and frame stepping when movement is the focus. Report the source, animation names, weighted chains, rig differences, triangle budget, missing checks and remaining deviations per actor. Keep the game files unchanged unless installation is requested.

## Check a batch of exports

Run `python scripts/00_common/audit_cast.py PATH_TO_CAST` with NumPy installed. The cast folder must contain `models/ID.glb` and `roster.json`, an array of objects such as `{"id":"actor","source":"reference/actor.glb"}`. An optional `extras.json` uses the same format. Keep the IDs unique. The script replaces `catalog.json` in that folder. Review each entry's issues, added motion names and weighted accessory roots. For the four-influence single-skin GLBs in this project, it checks joint names, animation names and lengths, morph names and data, index ranges, finite positions, inverse binds, weight sums and a 90,000 triangle ceiling (above the current game limit, see Phase 2 in SKILL.md). Adapt for other budgets, compressed meshes, multiple skins or non-triangle geometry. Check silhouette, expression, clipping and motion separately in the engine.
