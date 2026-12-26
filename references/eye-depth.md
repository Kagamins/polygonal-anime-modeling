# Solid lashes, brows and blink checks

Use this procedure for stylized character faces with visible eyes. Keep each character's own aperture, corner tilt, brow arch, pigment, lens and expression timing. A character with a mechanical sensor, faceted lens or sealed visor can keep that design. Review the eye region in a turn before deciding.

## Inspect the actual model

1. Resolve the current body and variant. Read the active roster plus registered additions. Match the source to the installed version. Record any deliberate use of a newer standalone variant. An older thumbnail showed Griffena in a closed mask, while the current V4 mesh had an open coronet, eyes and five expressions.
2. Isolate the brow, lash band, lid crease, corner and tips. Check the cross-section at the inner end, arch, outer turn and tip. A curved, single-sided strip can look thick from the front. An existing sweep may have side walls and two open ends. A painted highlight gives no evidence of volume.
3. Inspect movement under a single left blink and a brow pose. Identify components by position, colour, geometry and the keys that move them. Index ranges from another actor are unsafe. Silver's stations run in rows across the whole strip. Vicky's rails are interleaved. Purple Hunter used open strips and tubes in the same portrait.
4. Preserve earlier sources. For a focused pass, document the borrowed construction and leave unrelated face geometry and equipment intact. Keep the two objects named Eyebrows and Eyelashes, separate from each other and from the skin. A lid crease can share the lash object with its own material.

## Construct the sections

- Work in the mesh's bind space and confirm the forward axis. Blender -Y mapped to glTF +Z in this study. Compare the model with the character's own front and profile. Maintain brow-to-crease separation and the original corner angle.
- For rails, sample both edges at the same stations, interpolate across them and give the strip a rounded return. Use a fine nonzero terminal section. Cap the ends, preserve the eye-side curvature, and put tapered lash points into the band far enough to stay anchored as it moves. An arch section on Vicky V8 measured 1.77 mm in depth and an upper lash section 3.53 mm. These are samples at two positions on one character. Fit the other faces individually.
- For existing sweeps, recover the ring centres and section axes. Preserve the curve in each expression. Round the section, limit the radius near tight returns, cap the ends and preserve the atlas seam. Retain materials, skin weights, bind transforms, all target names and ordering. Duplicate relevant expression channels to new nodes and make sure the game driver addresses every split mesh.
- A UV seam can create two coincident vertices per station in glTF. Pair only the known seam after checking position and every morph delta. Count each undirected edge twice with opposite directions on that logical surface. Avoid welding coincident points on unrelated layers. Check signed volume, nonzero triangle areas and self-intersections within each shell. Record intentional overlap at attached tips separately.

## Check expressions in motion

Render front, three-quarter, profile and an isolated view with matched cameras. Compare the source and result in neutral, 25%, 50%, 75% and full closure, plus focus, raised brows and smile where available. Check one-sided winks, combined expressions, hair and headgear clearance before gameplay approval. Inspect contour readability with and without the final outline and under the actual visor.

- A projected turn can fold as the outer end doubles back on itself. Mike and Blonde Hunter needed a tighter radius around the turn and some remaining drop during closure. Solia's short outer hook worked best moving with its root. Test intermediate weights and measure the triangle pairs at the bend.
- Inspect the iris at half closure. Four studio faces retracted the entire eye insert roughly 18–26 mm by full blink, hiding the iris early. Cyber Agent, Queen of Hearts, Blonde Hunter and Purple Hunter retained visible irises at half blink with respective end travel of 3.0, 4.0, 3.7 and 3.2 mm. Check full closure again before keeping this change. A horizontal lash across Jokerina's angled mask needed a curved path tucked behind the outer rim.
- Use the original rest and expression states to compare. Preserve short lower accents, brow highlights and distinct eyeliners. Check visor refraction and depth sorting separately from mesh closure. Report a pass only for the sampled states.

## Worked example · 20 December 2026

The roster contained 17 base entries and three registry additions. Nine studio faces had their eye pieces separated, Silver received fitted sections and Vicky used the existing V8 study. Nine masked characters retained byte-identical models. The studio audit tested 742 shell and pose combinations across nine actors. Silver and Vicky each had 109 sampled states per object. A rest pose and four weights per individual key comprise those 109 states.

The file checks and isolated Godot captures do not establish approval for live installation, combined morphs, all equipment, runtime part switching or hair simulation. For a game release, repeat the import through the active part mapping, test the blink driver on the split objects and check the frame budget in a populated scene.
