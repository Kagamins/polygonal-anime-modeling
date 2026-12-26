# Body cage, joints and weights

## Body Cage and Joints

Same method as the hand-built head: measure the outlines on the sheet, make one surface function from them, place every cage point on it by name, then bend the result back onto the sheet. (tested on the female Frame, neck to wrist and ankle, 17 Dec 2026)

Flow comes from body topology charts (torso, back, hip, knee, elbow, hand). Use charts for the flow only, never copy a mesh.

**1. Project the sheet**

- Use front, both sides and back in T-pose or A-pose. Cut each view out as a mask.
- Find the scale from total height. Then shift the side view until the drawn knee, hip and ankle joints land on the skeleton's joints. They should agree within about 1 cm; if not, the sheet and the skeleton don't belong together.
- Every 1-3 cm of height, read: half width, inner and outer edge of each leg, front and back line (mean of both side views). For arms: top and bottom edge along the length.
- What the sheet can't show: arm depth (near round: about the same as its height) and neck and chest sides behind the raised arm. Set those by hand or from numbers measured on the old model, and say so.
- Point = height + angle round the limb, on a slightly squared ellipse (exponent 2.1-2.35). Add soft bumps for bust, spine furrow and cleft.

**2. Cage** (the whole body: 1,359 points, 1,324 quads, no triangles)

- Torso: a plain grid, 10 quads from front centre to back centre, 17 rows from groin to neck. A torso in a regular grid is far easier to weight than one full of muscle loops.
- Arm hole: 4 columns by 2 rows on the side, so the arm ring has 12 points. Leg ring: the 11 points of the lowest torso row plus 5 crotch points on the middle plane, 16 in all.
- Hip rows are V shaped: low at the groin and under the buttock, high at the hip bone. They level out by mid thigh and by the waist. One loop lies exactly on the fold under the buttock.
- Back: the columns beside the spine swing out to the shoulder blades and come back in at the waist.
- Neck to shoulder: neck rows open into the collarbone strip in front and the trapezius behind. Keep them apart from the arm hole by one full row.
- Place rows by a height for each column, not one height per row: that is how loops fan.
- **Closed rings where a round form sits on the body.** Cut a block out of the torso grid, put a ring of quads inside its edge and a rounded grid in the middle. (tested)
  - Breast: block of 3 x 3 quads. Its lower edge lies on the level ring under the bust.
  - Seat: block from the pelvis ring down to the first level ring of the thigh, 3 columns wide, 6 rows high. It crosses the line where the leg begins.
  - The form needs its own dome in the surface function: take the depth out of the plain rib cage and pelvis, and let the dome carry it. Gather the columns towards the dome by up to 10-12 degrees. At 20 degrees the quads beside it skew.
  - Rings alone, without the dome, changed nothing: the chest stayed one straight shelf.
  - With the seat ring and its dome, the hip outline in deep bends went from 94 to 98 %, worst stretch 2.8 to 2.7, folded skin 0.6 to 0.4 %. The dent under the seat when sitting was gone.
- **Flow map to check against.** Colour the cage by loop and lay it beside the chart before shaping:
  - Green, level rings all the way round: neck base, under the bust, waist or pelvis, top of the thigh just under the crotch, above and below the knee, ankle, above and below the elbow, wrist. Also the ring round the arm hole.
  - White, V rows: they fan from the groin up to the side of the hip, between the pelvis ring and the thigh ring.
  - Orange: rings round kneecap, elbow tip and seat. Pink: ring round the breast.
  - Side of the torso and thigh between the green rings: a plain even grid, with strips running unbroken lengthwise.
- Clothes end on a green ring. An edge through a closed ring comes out scalloped. (tested on shorts)
- From charts, not built here yet:
  - Navel: a ring of 8 quads.
  - Knee: instead of a full ring, a U of two rows under the kneecap.
  - Ankle: a tall level ring of 2-3 rows, and a U round the ankle bone on each side. One loop runs from the instep down in front of the heel and under the foot; from there rows fan to the toes.
  - Neck: a strip from behind the ear to the collarbone, and two columns down the throat.

**3. Joint loops**

- Five full loops at knee and elbow. On the stretching side they stand about 2-3.5 cm apart, on the folding side about 1-1.5 cm.
- Cap: over the two middle strips on the stretching side (6 columns at the knee, 4 at the elbow), a ring of quads round a small island, pushed out 4 mm. All quads.
- Hip: the rows spread over the buttock and close up in the groin. Shoulder: rows spread over the top and close up in the armpit.

**4. Weights as a field, not loop by loop**

- For each joint, weight = smooth step along the limb. Give it a middle and a half width on the stretching side, another pair on the folding side, and blend between them round the limb.
- Values that worked (cm past the joint towards the hand or foot, middle / half width):

| Joint | Stretching side | Folding side |
|---|---|---|
| Knee | +4.5 / 8 (the cap goes with the thigh) | +1 / 5.5 |
| Elbow | -4.7 / 5 (the tip goes with the forearm) | -2 / 3.5 |
| Shoulder | -4.6 / 3 (top) | +0.5 / 10 (armpit) |
| Hip, below the V line | -7 / 3 (buttock) | +3.5 / 14 (groin) |

- The rule behind them: points on the tip of a knee or elbow belong to one bone. A half-and-half point there sinks in as the joint bends: the elbow kept 81 % of its outline with even weights and 99 % with these.
- Inner thigh: let the weight grow slowly over the first 11 cm below the crotch, or the strip between the legs tears in wide stances.
- Shoulder: smooth the weights between neighbours a few times round the arm hole. It halved the folding in the armpit.
- At most four bones per point. Set weights on the cage and carry them to the smooth mesh with the same Catmull-Clark matrix.
- Tune by random search on the game's own clips (16 clips, 5 frames each). Score: outline kept, worst stretch, share of folded faces. Watch for cheating: keep the measured area wider than the area where the search may put the bend.
- Measure "outline kept" on the points farthest from the joint, never as a mean over nearby points. Hidden inner faces make an old model look far worse than it is.

**5. Reducing loops** (templates checked by script)

| Drop | How | Result |
|---|---|---|
| 4 to 2 | The outer two inner edges stop on a short cross edge, its ends run diagonally to the corners, the middle edge goes straight through | 6 quads. The way to halve a whole ring (24 to 12) |
| 3 to 1 | Same, without a middle edge | 4 quads. Fast, but a round limb gets visibly thinner (7 %) |
| 5 to 3 | Same, with two middle edges that spread | 8 quads, gentle |
| 3 to 2 | One edge stops, a short row runs out to the side | 4 quads, but that extra row goes on into the neighbour |
| 2 to 1 | The middle edge ends at the tip of a triangle | 3 triangles |

- Dropping by two closes inside the patch in quads. Dropping by one always costs a row at the side or triangles.
- For halving use 4 to 2. It needs a column count that divides by 4; otherwise mix in one 3 to 1, or triangles.
- After one smoothing step, 4 to 2 and the triangle row are equally smooth and have the same face count. The gain is clean quads for editing and loop selection, not a better look.
- Use them at the neck under the jaw, crown of the hair, forehead, and thigh or forearm. In a plain tube test a reduction close to the bend did not measure worse, but keep it out of the joint's own five loops, which need full rings.
- Templates: `scripts/02_body_cage/reduce_templates.py`.

**6. Fit and check**

- Relax the joins (hip, arm hole) strongly, the rest lightly. Then move the cage so that its smooth surface passes through the named points, compare masks with the sheet, correct the tables, and repeat 4 times. Reached: 0.7 mm in front, 1.0 at the back, 2.8 from the side on average.
- Lay the smooth body half transparent over all views, and the cage beside it.
- Colour clothes by cage rows, so their edges follow the flow. By position they come out jagged.
- In Godot, look at crouch, sitting, punch, folded arms and sprint in plain grey beside the current body. White toon light hides dents.
- Result against the old Tripo body, over 80 frames: knee outline 90 -> 99 %, elbow 88 -> 99 %, hip 96 -> 98 %, shoulder 100 -> 98 %. Worst stretch lower at all four joints. Folded skin at the hip 1.5 -> 0.4 %, at the shoulder slightly more (1.1 -> 1.3 %).

**Low-poly order** (box first, for small characters or a quick blockout): box torso with one cut down the middle, legs from its lower faces, arms, head. Then 2-3 loops per joint, then the cap. Hand: palm box, thumb pulled from the side face, two cuts lengthwise for the four fingers, then fingers as six-sided tubes. From the charts, not built here.

**Scripts:** `scripts/02_body_cage/` (`sheet.py`, `measure.py`, `cage.py`, `look.py`, `skin.py`, `tune2.py`, `export.py`, `flow.py` for the colour map, `reduce_templates.py`; order in `scripts/README.md`). For the next character copy them and change the sheet pictures, the four calibration numbers, the hand-set chest and neck rows, and the joint positions.

Head, hands and feet still come from their own rules above; hide the seams under cuffs or joint rings.

**Putting the cage on another character** (tested on Solia, 18 Dec 2026)

- Keep the named points and loops. Change only the measured tables and a short list of landmark pairs (Frame height -> her height): ankle, knee, crotch, hip joint, waist, under the bust, bust, shoulder, neck base. Map every row height through that list, and arm rows through shoulder, elbow, wrist.
- A character in armour hides her body on the sheet. Take the body outline from tables read for the armour build, not from the masks, and skip the bend-back-onto-the-sheet loop.
- Write the weight fields once, in the Frame's heights. Read the new character's points there through the inverse of the same landmark list, then tune again on her own clips. 250 tries per joint take about a minute and a half.
- Ship the cage level in the game: its points moved onto the fitted surface, 16 round the leg and 12 round the arm, like the study models. Joint numbers stay close to the smoothed mesh. Smoothing costs four times the faces: keep it for a body that is mostly bare, or for close-ups.
- Check that the body stays under the plates: measure how far every body point lies outside the body the plates were laid on. A dome for the seat must fit under the back plate: lower the plain surface there by about as much as the dome adds.
- Boots and gloves: the leg and arm end in level rings inside greave and cuff. The bare-foot loops are only for bare feet.
- Solia this way: 36,200 triangles (armour 19,600, head and hair 10,500, gloves 3,500, body 2,650). Tools: `scripts/03_cage_transfer/` and `scripts/06_full_character_solia/`.

**Fuller forms and jiggle bones** (tested on Solia, 18 Dec 2026; only for adult characters)

- Bust and seat are two domes (x, z, height, half widths) on a plain rib cage and pelvis. Change those numbers, not the tables. Move what is worn over them by the same difference, faded by how much a point faces front or back, or the body comes through the plates.
- Two rings of quads round each form (the patch's inner grid, then rings at about 55 % and 80 % of its size), so the form keeps a round outline when it swings.
- One bone per form, on spine_03 for the bust and on the pelvis for the seat, its head inside the body behind the form, plus a tip bone. No clip keys them.
- Solia's 92% chest and 80% seat influences are specific to that cage. Fade to zero around each region and normalize four influences. Use separate lateral hip controls where appropriate. Reduce motion on hard plates and preserve fastening points.
- Bone names in the examples follow `Acc_<Piece>_<n>_<feel>_0` and `..._tip`, so a spring script can find every chain and read its feel from the name (a minimal one: `scripts/09_godot/jiggle.gd`): `k100d50g0` is stiffness 10, drag 0.5, gravity 0.
- Make the bone about twice as long as the form is deep (16 cm). Godot's spring lags one frame behind its parent whatever the stiffness, so a short bone swings 30 degrees in a sprint. A long one turns the same lag into a small sway.
- Measure the swing per clip: the angle between the bone and where its parent would hold it. Solia: idle under 1 degree, walk about 4, sprint about 15, which is about 5 mm and 2 cm at the front of the bust. A clip played as a loop gives a false jolt where it wraps.
- Test with a fixed 60 frames a second (`--fixed-fps 60`) and `AnimationPlayer.advance`: the Rig drives the player by hand, and under a software renderer real frame times make springs overshoot.
- Elbow rows: wide over the point of the elbow (3.4 and 1.9 cm from the joint), close in the fold (1.8 and 0.7 cm). A deeper V than that stretched more. Try four or five spacings and keep the one with the least skin stretched over 1.5x.
