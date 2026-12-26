# Rebuild a whole character from its drawing

Tested on 14 characters of one game cast in December 2026; twelve of them replaced older models whose details had melted away. Finished examples: [gallery](../README.md#gallery). Not tested: a graphics card, a phone.

Scripts and two complete examples are in `scripts/16_npc_rebuild/`: the innkeeper (one front view) and the oracle (front, side, back). The idea and the first tools are in [armour from the sheet](armour-from-sheet.md); the face comes from [face redo](head-shape.md).

## Why a rebuild and not a repair
Compare the drawing, the current model and the model before it, and list what is missing: seams, bolts, scratches, the back, the feet, the character of the face. A repair of a melted model costs more than new meshes. Keep only skeleton, rest pose, clips, expression names and wardrobe slots.

## Order of work
1. **Measure the skeleton first.** Print the rest places of all bones. Find metres per unit (K) and the ground line (G0) from two joints that the drawing shows clearly: knee and elbow, or ankle and shoulder. Check a third.
2. **Unit size.** The kit's bevels and steps suit about 2 mm per unit. A small sheet (oracle: 3 mm per pixel) is typed in pixels and multiplied by 1.5 in small wrappers (`fA`, `sA`, `ro`, `P3`).
3. **Numbered crops.** Enlarge every part 3-8 times. Add a pixel grid when the sheet is small. Type corner points from there.
4. **Lofts, then plates.** One table per limb (height, left, right, back, front). Everything else lies on those tables: `plate`, `one` (a line with width), `band` (all the way round), `slab`, `can`, `rib`, `rings`, `hose`.
5. **Look** with `zoom.py`: the drawing and the model side by side at the same scale, front, side, back, three-quarter. One to three rounds are enough when the numbers come from the grid.
6. **Face**: one row of typed curves in the cast file, then `head_<x>.py` places it. Its scale is the distance chin to eye middle, not the width.
7. **Paint by place**, weights by place, pack, pictures in the game's shader, then the far-away version, `.glb` and your game's own face tests.
8. Install with backup, one character at a time.

## A drawing with one view only
- Side and back are your own design. Say so in your notes.
- Take depth from the old body's size and from the skeleton. Repeat motifs of the front at the back: trims, straps, seams.
- The innkeeper, the tailor and the warden in the gallery were made this way.

## Lessons by part
- **Neck.** The shared face brings a broad neck. Draw it in below the jaw (`k` in `face_()`) and let the collar reach the jaw. This one change turned a hard face into the drawn girl.
- **Hair with a parting.** A shell for the mass, plates for the sweeps, and the long tip between the eyes as its own plate with a small bevel. A bevel larger than the tip eats it. Lift tips 6-9 units off the face or they pass through the eye. Loose locks need their roots inside the shell, or they look like leaves stuck on.
- **Shell lining.** Its lower limit (`floor`) must lie above the front edge of the hair, or a dark triangle covers the forehead.
- **Crowns.** Give a shell more rows near the top (`U`), and space loft rows by the square root of the height.
- **Skirts.** Jacket hem outside, skirt inside. Pleats are plates over a dark under skirt whose gaps show the second colour. Weights: spring bones by angle, plus 34-90 % of the thighs (most in front), shared left and right over a wide band. A narrow band tears the front hem when the legs stand apart.
- **Clear cloth and glass** use `mat_lens` (blended, both sides, no outline). A thin dark hose along the edge gives clear cloth its drawn line. Leave these parts out of the baked shade.
- **Rigid things on the shoulder** (crescents, epaulettes) go on their own bone if the skeleton has one. Shared with the arm they bend.
- **Rings that turn** need their middle on the bone.
- **Thin tips.** Two points on one place give a broken normal (NaN). Keep a small width at the very end and print a check for NaN per part.
- **Colours.** The toon shader brightens and saturates blue, gold and orange most. Start navy at about 60 % of the drawing's brightness and with less blue, gold at about 75 %.
- **Shade that stays behind.** Baked shade between sleeve and jacket is a dark patch once the arm comes down. Give those two parts half of it.
- **One pattern in two views.** If the front and the side view show the same constellation, paint it from one view only.

## Specks of ink on a fine face
At town distance the ink hull left specks beside the nose and at the mouth. Cause: the hull pushes every point the full line width, also where the skin looks at the camera; on small triangles neighbours cross over.

- `cel_outline.gdshader` (in `scripts/16_npc_rebuild/`) has a uniform `calm`: the push grows with how far the surface leans away, and the hull lies 8 mm deeper. 0 is the old behaviour.
- In your toon setup code set it to .5 only for materials with the meta `calm_line`: `if base.has_meta("calm_line"): outline.set_shader_parameter("calm", 0.5)`. `pack_cf.gd` puts the mark on `mat_face`; `calm.gd` adds it to a finished body.
- **Always look at the face at the size it has in play**, not only in close-up. Close-ups were clean while the town view was not.

## Putting it in a game

- Keep skeleton, rest pose, clip names, expression names and outfit slots, and nothing else in the game has to change.
- Back up the old body first. Replace one character at a time.
- Compare drawing against game and before against after, and write down what still differs.

## Checks used

Idle, talk, walk, sprint, crouch, sit, folded arms, reach, punch, hook, sword; front, three-quarter, side, back; every expression. 42,000-59,000 triangles, far away 4,400-5,800. Twelve rebuilt bodies together have 607,392 triangles, the old ones 623,865: the detail came from better placed shapes, not from more triangles.
