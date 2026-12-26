# Head shape: forehead, back of the head, simple ears

Three common faults: a forehead that sticks out, a back of the head that looks like a sphere stuck on with too many points, and ears with too much detail. Measured on five heads, repair tried on copies. **Silver, Scarlet and Cyber Agent came out clean as bare heads after the second round (jawline and cheeks below). Mike's ear is a shape test. Weights, paint, expressions, brows, lashes and hair still have to be fitted.** Scripts: `scripts/15_head_shape/`.

Unit **E** = chin to the middle of the iris. Heights are E above the chin.

## What was wrong

- The middle of the profile was fine. The fault sat at the **temples**: the forehead was a flat, wide slab and hung over the outer eye. It hardly shows from the front or in exact profile. Look at three-quarter view, hair off.
- All three heads came from the same fitting script. It bends the centre line to the drawing and carries the bend out to the sides. The hair hides the forehead in the drawing, so its numbers were guesses.
- The skull was a sphere of 2,472 triangles behind a mask. It had a gap at the seam and more faces than the whole face (2,182).

## Check every new head (`forehead_check.py`)

| Number | Meaning | Good | Silver | Cyber Agent | Scarlet | Mike | Solia |
|---|---|---|---|---|---|---|---|
| round | how far the skin has fallen back 0.6 E to the side, at height 1.35 E | .15-.30 | .055 | .075 | .140 | .158 | .285 |
| step | largest jump forward within 0.15 E of height above the outer eye | under .05 | .40 | .42 | .05-.13 | not read | .08 |

Under .10 round, or over .08 step, is a slab. The step can also pick up a deep lid, so judge it with the picture. Render bald: 0, 40, 90 and 150 degrees, clay with the light from the side.

## Build the forehead round

- Fall-back from the centre line, mean of the two good heads. Distance to the side in E: .2 / .4 / .5 / .6 / .7 / .8. Depth in E: .014 / .066 / .118 / .215 / .33 / .47.
- The centre line itself goes back above the brow. Height 1.5 / 1.6 / 1.7 / 1.8 / 1.9 / 2.0 E: .02 / .06 / .115 / .19 / .31 / .50 E.
- Where hair hides the forehead, use these curves. Never stretch the line of the visible part upward.
- Keep the forehead no wider in front view than the outer eye corners plus lashes. A temple strip that folds under the forehead cannot be smoothed out: cut it away and close the gap with new rows.
- Hold every point within 4 mm of the eye opening still, fade in to 11 mm. The first try rounded Scarlet's sharp eye corner. Move brows, lashes and lid lines by the same amount as the skin under them.

## Jawline and cheeks (`jawface.py`)

Order that worked: **cheek, then one clean edge on the drawn jawline, then new forehead rows, then the back grown from that edge.** Repairing the old ragged mask edge never did.

1. **Read the jaw off the drawing** as half widths by height, both in E, from the front view (`TARGET`). Silver: .03 .055 / .13 .24 / .32 .46 / .50 .59 / .69 .65 / 1.0 .69.
2. **Smooth the cheek on a grid** of radius by angle round the head's own axis and by height. Hold nose, mouth, lids and the centre line. Smoothing the mesh freely ran away at the chin.
3. **Scale each height** until the front outline equals the drawn half width. Start the change 12 degrees from the centre, full at 58.
4. **Chin tip: a small arc of radius .13 E, never a point,** with the lowest point .085 E behind the front of the chin. The first version followed the drawing's V to the end and looked like a beak from the side.
5. **Cut the old skin** .055 E inside that line and lay one fresh row of 45 points on it: chin, jaw corner (.42-.44 E), then up the side of the head at an even depth to the temple.
6. Under-jaw points stay .03 E inside the jawline seen from the front (`tuck`), or they show as a notch beside the chin.

| Bare head | triangles before -> after | dent beside the mouth, front | dent of the cheek at 40 degrees | round / step |
|---|---|---|---|---|
| Scarlet | 4,654 -> 1,581 | 4.7 -> 1.3 mm | 1.6 -> 0.5 mm | .20 / .03 |
| Silver | 2,354 -> 1,587 | 1.2 -> 0.5 mm | 1.2 -> 0.5 mm | .23 / .05 |
| Cyber Agent | 1,635 -> 1,534 | 1.6 -> 0.6 mm | 1.1 -> 0.7 mm | .44 / .14 |

- Cyber Agent's two numbers lie outside the good range: her head is narrow, so .6 E to the side is already past the temple. Judge her by the picture. Scarlet keeps fine creases above the inner brow.
- What the eye checks in three-quarter view: one unbroken line from cheekbone to chin, no hollow beside the mouth, a jaw corner you can point at. Flat clay shading shows all of it, toon light hides it.
- Brows, lashes and lid lines float 6-10 mm once the skin under them moves. Move them by the same amount.

## 2AM's head in numbers (his videos, seen frame by frame, 26 Dec)

- Face: a kite shield, one bend down the middle, chin corner cut off. Two subdivisions, then rows are taken out again. No third.
- Cheeks and forehead are pushed out in **three-quarter view**. The inner eye corner goes back into the face; the cheek stays flat beside the nose.
- Mouth: a diamond of edges holds the round lip loops. Corners sit below the middle of the lip line. Lip width a little under the gap between the eyes. Lips stay inside the line from nose tip to chin.
- Deepest point of the nose bridge at mid-eye height. Forehead rows thin out through triangles: it does not bend.
- Side strip runs back about as far as the lower lip; the under-jaw rises at about 20 degrees. A thin dark triangle from ear to chin under the jaw draws the jaw in profile.
- Skull: a cube sphere of three subdivisions, bottom quarter off, the back half moved back, flat sides seen from above. Chin-brow to brow-crown is 50:50 to 60:40.
- Neck ring 12 points, about half the head's width, leaning. Ear opening 3 faces, one thin row in front of it. Ear shell rows of 3-4-3-4 points.

## Redo a whole face from the drawing (Leon, Silver, Mike; tested in Godot Forward+)

Repairing the old skin failed: bumps in it survived every smoothing. What worked was **one clean head for everybody** (own cage after 2AM's layout), fitted to each drawing. Scripts: `scripts/15_head_shape/face_redo/` (`land.py`, `fit.py`, `build.py`).

1. Type in from the enlarged drawing: middle line, chin, iris height, both lid curves, iris size, lash, crease, brow above and below, mouth, jaw outline. Everything in E (chin to iris).
2. Move eyes, mouth and brow line of the clean head there with a thin-plate spline in front view, expressions along with it (move point + change, subtract moved point).
3. Set the width height by height. Below the jaw corner do not scale: lay the jaw edge itself on the drawn line, as one path of mesh edges found along the crease, one curve through the chin. Then relax the cheek beside it with the path held.
4. Behind the jaw edge add a narrow lip (up .022 E, back .085 E). Without it the ink line along the jaw breaks into dashes as soon as the neck is level with the jaw.
5. Skull: blend everything above the brow into one egg, then keep it under the hair.
6. Lash, crease, lower line, brow and mouth: closed strips between two drawn curves, laid on the skin. In every expression give them back their distance to the moved skin, or closed lashes sink into the lid. Closed lids must stand in front of the iris.
7. If the white covers the iris, push the white back, not the iris forward.
8. Keep the character's own iris mesh and picture. Keep names, skeleton and clips.

Measured: jaw outline .23-.36 mm off the drawing on average, face 9,512 -> 5,340 triangles (Leon). A wrong chin shows first in the numbers: print the error at .05, .1, .15, .2 E too, not only at the cheek.

**The rest of the cast (14 faces, 26 Dec).**
- Take the jaw path once on the clean head and mirror it. Searching it again on each fitted head leaked on some.
- Measure how far the brow stands in front of the iris on the live body and set the new head back by the difference, or it pushes through hair and helmet.
- Masks and visors have fixed holes: keep today's eye places there and redraw only lids, brows and jaw.
- Three bodies had eyes 10-20 % too far apart. Compare the pupil distance with the drawing before anything else.
- Limit the outline table to below the hairline and the eye-corner angle to 80 degrees, or the curves fold back.
- When packing, every part keeps its own skin and visibility. Giving all parts the first skin moved scarves and ear pieces.
- A part that vanishes in close-ups usually lacks its culling box, not its mesh.
- Masked and robot faces have nothing to redo. Say so instead of building.

## Back of the head: grown out of the face

- Trim the ragged sides of the mask, smooth the rim to one calm closed curve, and start the back from the **rim's own points**. No second shell, no gap, no overlap.
- One row of triangles takes the rim's 80-110 points down to **24 columns**. Then **4 rows** and a **6 x 6 block of quads** as the cap. No pole with a star of triangles.
- 108 quads plus the reducing row: 320-350 triangles. Scarlet's whole head skin went from 4,654 to 2,203.
- Shape: depth from brow to back about .90 of the height from chin to crown. Widest behind the ears, sides flatter than a ball, crown a little behind the forehead, underside rising to the nape. Keep it 4 mm inside the hair.
- Under hair that never comes off, spend nothing here. Under wardrobe hair a closed back is needed.
- Smooth the join without shrinking it (Taubin, `settle`), then take normals across the join.

## Simple ear: 44 quads

- Five rings of ten points: open base, back, rim, inner rim, bowl, closed by four quads laid **across** the bowl. Lengthwise quads gave corners of 11 degrees.
- 88 triangles instead of about 450. It reads as rim, bowl and lobe. Paint or model one inner fold only for a hero whose ear is free.
- Front edge lies on the cheek, back edge stands out about a quarter of the ear's width. Height from brow line to nose base.
- Cut a hole a third larger than the ear, join with one row of triangles, then smooth the join and three rows of skin, not the ear.
- Ear under a pod, headset or helmet: leave it out.

## Spacing of quads (`cage_quality.py`)

Run on the cage before smoothing. Reroute rows when a corner is under 30 or over 150 degrees, sides are 6:1, or a neighbour is four times as large. Look at 40 / 140 degrees, 4:1 and three times. Three flagged quads in a row are a fan: fix the flow, do not add rows. Thin flat strips such as an ear's rim may stay. The limits come from the study named in [github-modeling](github-modeling.md) and are a guard, not anatomy.
