# Reconstruction from artwork

Pick your two best finished models as the standard and compare against them at planning, modeling and visual review. Keep a separate source record, design and review for each ID. A contact sheet helps compare the group. Inspect each character within it.

For `character-polyflow` and `glb-audit`, use [the cage and surface checks](github-modeling.md). Trace planned joint loops before skinning. After export check individual triangles for collapsed geometry, UV area and directional stretch, even when the source polygons pass.

1. Inventory the drawings by role and variant. Search every reference folder, including dated subfolders and contact sheets. Record the correct panel for shared sheets. Classify a portrait, model render and multi-view drawing separately. State where missing views require interpretation.
2. Use the original skeleton, rest transforms and actions only for compatibility. Start a new set of visible mesh nodes, materials and UV coordinates. Keep the source intact for comparison. Subdivision, warping or recoloring a source body is a refinement.
3. Measure the silhouette in the same pose. Place the jaw, brow, nose, mouth and eye line from the head views. Build eyelids, brows, irises, pupils and mouth separately with named expression controls where applicable. Treat unique masks as individual constructions. Do not reuse a face with only a palette change.
4. Mark hair part, crown clearance, fringe overlap, strand crossings, side locks, rear length and the negative spaces between tips. Model swept locks with stable roots and tapered silhouettes. Compare from front, profile and behind. Check the result at thumbnail scale.
5. Build continuous joint loops where practical. Fit separate outfit layers, contrasting bands, trim and closures to their own reference. Measure the width of the sleeves and boots against the torso. Adjust hems in rest and stride. Follow cast-motion.md for the solver and motion.
6. Compare new and old primitive position buffers. Reject identical visible primitives for a full rebuild. Check materials separately. Compare bind matrices, actions and duration, target names and active accessory roots. Reopen the Blender file. Test movement in the engine. A passing technical audit gives no measure of likeness.
7. Show artwork first. Offer the previous pass and original model as separate comparisons. Identify shared templates, missing views, clipping and other differences. Report any unresolved mismatches before game integration.

The bundled `audit_cast.py` checks rig compatibility for one roster format. Adapt its bone list to yours.

## Quadruped monsters

For new quadrupeds, spend extra geometry on silhouettes, armour bevels, claw profiles, joints, wing vanes and distinctive facial details. Use the artwork at model scale and verify a close-up as well as the whole figure. Keep micro-scratches in a height-derived normal map and soft light in emissive falloff. Avoid subdividing flat or hidden faces just to raise the count.

Cap a complete quadruped at 80,000 quads, including both sides, glass, weapons and glow geometry. The monster studio exporter counts after welding. It budgets each triangle as half a quad and each n-gon as n − 2 triangles. Report actual quads, residual triangles and final triangles separately. Check the exported GLB stays within 160,000 triangles. Birds and humanoids keep their own budgets.

For an individual rebuild, keep earlier versions intact, use fresh geometry from the painting and approved studies, and show each retained build from a consistent viewing angle. Check movement in addition to the bind pose.
