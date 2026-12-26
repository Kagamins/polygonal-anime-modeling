# Leon C to E: traced hair sheets, armoured hands, face shade (22-23 Dec 2026)

Built and checked in Blender 5.3 and Godot 4.7.2 with a simple cel and ink shader. Code: `scripts/10_full_character_leon/`.

Tags: `hair-traced-sheets`, `armoured-hand`, `face-shade`.

## Hair from the drawing's own edges (`hair.py`)

Use it when the art shows calm broad hair with sharp uneven tips. Version C had tubes side by side: every tube brought its own ink line and shadow, and the back looked like ropes.

1. **Trace, don't invent.** Read the lines between the points off the drawing, in pixels: front view for the fringe, back view for the long hair. Convert with one scale. The side view gives the depth of each point.
2. **Two sheets.** The front one from the crown to nine points (flick, side lock, bangs, middle). The back one from the crown to thirteen. Each sheet is described by the lines between its points: a shared run from the root to the parting, then one edge for each neighbour.
3. **Part late and unevenly.** Read where each gap starts. Leon's middle point at the back is 18 cm wide, his narrow ones 3 cm. Equal points read as a comb.
4. **Lens section.** Top and lining are the same grid. The lining sits 7-10 mm inside and meets the top at every open edge, so the edge is sharp. Where neighbours are still joined, both must use the same lining points: average them, or black slits show from inside.
5. **Outer strips keep their rows level** with the strip beside them. Rows spaced by length on one edge and by height on the other turned faces over.
6. **Flicks** are flat blades of their own. Sink the root 3 mm and keep it narrow (about .1 of the half width of the sheet), or it cuts through the curved sheet to the inside. Both edges must stay on the same side of each other in the back view and in the side view, or the flick twists.
7. **Look from above.** Sheets that start on one ring leave a hole at the crown. A small round lid, sunk 3 mm at its rim, closes it without a line.
8. **Side check:** the front lock may not cover the eye in profile unless the art shows it. Move its inner edge back in depth; the front view does not change.

**Shading directions** (`hairnorm.py`, end of `hair.py`): on the skull all sheets take the round head's normals (80 %), below it each point takes the mean of its neighbours within 35-50 mm. An edge point leans only 30 degrees outward. A full average of top and lining there is what makes a lock look like a tube.

**Shade, shine and lines** (`tones.py`): sort the hair pixels of each drawing into base, shade, shine and thin line, fill outward past the ink outline, smooth, and look them up by place when painting the atlas. Back view where the surface faces back, side view where it faces sideways, blended between. Cut the eyes out first, and keep the top of the head plain: no drawing shows it. A zigzag band all the way round looks wrong; a few broken streaks look right.

Leon D: 5,228 faces, 10,228 triangles, swing chains unchanged.

## Armoured hand (`hand.py`)

For gauntlets, robot gloves and plated fingers. For bare hands and cloth gloves keep the one-mesh hand.

- **Inner hand:** one closed dark mesh, wrist to fingertips, normal joint weights, 80 % of the plate size.
- **Plates:** one closed shell per finger bone, weighted to that bone alone. Nothing stretches, and fists stay hard. Leave 2.4 mm at each end and cut the palm side 6-11 mm shorter so the finger can fold.
- **Ball joints:** a dark ball of 90-95 % of the plate's radius in every joint. Without it a bent finger shows the hollow end of the plate.
- **Back plate:** wraps over both sides, with a separate knuckle guard on the hand bone in front of it. A flat plate laid on top floats and shows a gap.
- **Thumb:** a big round shell on the first bone, a quarter turn from the fingers, then two plates.
- **Length:** joints stay on the bones, so only the last piece can be shortened. Thicker fingers bring the proportion closer to a stubby drawing: Leon's went from 26 to 34 mm.
- Bake little shade on the plates (about 40 % strength). Shade baked in an open hand turns into smudges in a fist.
- Check with a camera on the finger bone (`FOCUS=middle_01_l`, `scripts/09_godot/view_shots.gd`), four fist clips, from the back and the palm side.
- Leon E: 6,978 faces for both hands. Weapon grips with the thicker fingers are not tested yet.

## Face shade without paint (`face.py`)

The nose wedge, the shade under the lip and the jaw edge are **directions of the surface** (custom normals), so they follow the light and keep the rule against painted shade.

1. **Front and side meet at a definite edge.** Map the angle round the head to a flatter shading angle: 25 -> 6, 40 -> 14, 50 -> 25, 58 -> 42, 66 -> 60, 80 -> 80 degrees. The front stays one tone and the shade becomes a thin rim, as drawn. The old even roundness gave a slanted shadow across the cheek that slid with the light.
2. **Shapes come from distance, not from picking points.** For each shape write the signed distance to its drawn line, and turn the direction evenly with it: at the line it stands exactly at the angle where light turns to shade (66 degrees sideways, 53.5 downward for a key from upper left), 4 mm further in it is fully turned. Picking points inside the shape gave ragged edges.
3. **Jaw:** everything below the jaw line turns downward, so the neck stays in shade with one clean edge.
4. **Order:** last of all, after every change of the points. Moving points afterwards bends custom normals.
5. **Test five light directions** (`KEY=x,y,z`), not one. Leon E held in four. A hard light straight from the side still frays the nose.

**Fitting changes on a finished head:** give the rest shape and every expression the same shift. Leon's 27 expressions survived wider eyes, slimmer lashes and a relaxed jaw that way.

- **Eyes too tall?** Measure the lid opening before moving lids. Leon's was right; the lashes were 5 mm thick and the corners 3 mm too close. Leave the iris alone when widening.
- **Lashes:** pull the outer row toward the lid by about half at the inner corner, a quarter in the middle, nothing at the wing.
- **Jaw corner:** relax only the neck and the notch, at most 7 mm. Without the limit points under the cheek moved 25 mm and showed as dotted ink marks beside the mouth.

## Traps met on the way

- **Mirrored side chains.** `Mesh.mirror` in `polykit.py` swapped only `_l` and `_r`. Chains with a number per side stayed on the left, and the coat bunched up in every sprint. Fixed: list them in `SIDE_CHAINS` before mirroring.
- **Doubled clips.** Loading an old head *object* from another .blend brought its skeleton and 84 clips along (168 in the file). Load the *mesh* only, and count the clips in the .blend and the .glb.
- **Names shared by scripts.** Run a part script in its own names if it is executed inside another one.
- A build that fails leaves the old picture in place. Check the time of the file.

## Studies behind it

Read for method, nothing copied: [Tressform](https://github.com/Lynays/tressform) (stylised hair sheets; its licence does not allow bundling, so none of it is here), note.com/rikuhayasaka (fringe: front first, few cuts), note.com/m_0039 (four face planes, definite edge between front and side), the Guilty Gear Xrd talk (hand-made face normals), toshihiko-kato.com (thumb a quarter turn), topologyguides.com (equal loops per finger).
