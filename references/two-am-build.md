# Full character by the 2AM methods (Silver V5, Cyber Agent V5)

Read from 2AM's (Avrelina's) public videos, retold in our own words, then built and checked on Leon, Spike, Solia, Mike, Silver and Cyber Agent, 23-24 December 2026. **(tested)** means looked at in Godot 4.7.2, for Silver and Cyber Agent through the game's own rig and toon shader. Scripts: `scripts/11_two_am_build/`.

## Order
1. Measure the drawing: metres per pixel, one table per outline.
2. Body cage: carry a finished body over by landmarks instead of building a new one.
3. Colours by cutting faces, armour and cloth as clean grids laid on the body.
4. Head, hair, hands.
5. Weights, soft parts, then the game's shader. Judge nothing before that last step.

## Carry a finished body to the next character (tested, `warp.py`)
- A list of height pairs (floor, ankle, knee, crotch, hip, waist, under the bust, bust, shoulder, neck), a width factor and a depth shift per height, the leg axis, and a separate map along the arm. Blend torso and arm between the neck and the arm joint.
- Points keep their weights. Cyber Agent's joints are up to 12 cm off Silver's in the trunk, and skin stretched over 1.5x still fell from 0.47 to 0.19 % against the body before.
- Work in the **bind pose**. In some game bodies the rest pose is a different size (Cyber Agent: 1.89 m at rest, 1.81 m bound). Read joints from the inverse binds, not from the nodes.

## Colours without paint (tested)
- Cut the faces along the line where the colour changes (`cut()` in `kit5.py`): suit line, stocking top, chest window. The edge is then as sharp as the drawing at any distance.
- Every face points at one swatch of a tiny palette. A redesign of a colour is one number.
- Drawn lines (seams, panel lines, pipings) are thin strips 0.4-1.4 mm above the surface. Put each strip in the **wardrobe slot of the piece it lies on**, or loose lines float in the creator's pictures.

## Plates and cloth as grids
- `plate(fn, us, vs, offset)`: a function gives point, normal and weights for any place on the body (a ray from the limb's axis, or from the front). The plate gets a small bevel and a wall into the body, and the body's own weights.
- Where a plate crosses the bust, take whichever surface stands further out, the plain chest or the full one. Otherwise only its corners show.
- Where the body would poke through a cup or band, push the body's points inside, not the cup outward.
- **Long coat** (tested): top = the body's own faces, lifted 8-11 mm, pushed out to a measured outline below the arms, cut at front edge, neck and sleeve end. Skirt = level rings on the same outline function, tucked 2 mm under the top with no wall there. Lining and walls come from one helper (`shellpart`) for every open edge. Stand collar = its own flaring sheet that starts below the coat's neck edge.
- Keep the game's cloth bones and their names; weight the skirt across by angle between the chains and along by height between the joints. Match the share of pelvis and chains of the coat already in the game.

## Head and face
- Lids, brow, lash and mouth as separate meshes with the same expressions. Face lines step back 3 cm from the camera so no stray ink shows; nose ridge and bare chin keep 0.
- A shadow sheet under the fringe (the face's own triangles cut by the hair outline, 0.35 mm above) works with a special shader only. **Leave it out of the game file.**

## Hair
- Top as one closed cap in two halves. Strands are boxes: two sides, one ridge in front, one or two edges behind; wider in the middle; 10-15 rows a section; twist from the root.
- Back hair goes out before it goes down. Side strands grow from an opening in the parent strand.
- Three layers at most: big masses, a few locks across them, very few strays. Crossing locks on a character drawn with few big locks turned scratchy and were thrown out.
- Shade from one round shape over the whole hair. The shine ring that moves with the camera needs its own shader; for the game bake it into a texture laid out by place (round the head x height).

## Hands
- 12 points round each finger and each hole in the palm. The bridges between the holes become the webbing.
- Two joints, three loops each. On a real hand in eight game clips, loops wide on **both** sides were best: about 0.5 of the finger's radius on the back, 0.7 on the palm side. This replaces "pinched together on the palm side" in SKILL.md.
- Thumb: open the side of the palm until it matches the thumb's ring; thick base.

## Rigging ("How I Rig", part 1)
- Mark the loops where joints bend first. Put each bone end in the middle of its loop.
- Hip, knee and ankle on one straight line from the front.
- 100 % to one bone first, then blur over both sides of the joint; fingers and elbows little.
- Seat keeps a good share on the pelvis. Belt line stays straight.
- Extreme bends need corrective bones or shapes, not more weight painting.

## Compare
Same light, same rig, old and new side by side: front, 35 degrees, side, back, close views of chest, hip, knee, foot, collar, shoulder, then run, sprint, stop and four weapons (`scripts/09_godot/view_shots.gd`).

## Second pass over all 12 playlist videos, frame by frame (26 Dec)

Stepped every two seconds, unchanged frames dropped. Read and seen, **not built here unless marked**. Head and face numbers: [head shape](head-shape.md). Lines and hair shade: [anime shading](anime-shading.md).

**Body**
- Cube to pelvis box, bottom split into two leg openings. Rows arch over the inner thigh and run diagonally over the hip. One subdivision gives the density of the games he studies.
- Shoulder: cap faces and an arm opening at 45 degrees, modelled in A-pose. Breast: a round fan set into a square block, one sharp loop underneath, the chest line running into the armpit.
- Seat: a crease row, its extra loops merged at the side of the hip. Knee: rows dense in front, merged behind. Calf leans back.
- A tilted pelvis is turned back with a soft falloff, not remodelled. Relax rows level, then columns upright.

**Feet**
- Six-sided base with four cuts for five toes. Toes 12 points, little toe half size, the line where toes start is curved. Ankle ring of 8 leans 22 degrees. 16 points at the ankle become 14 on the leg by merging two. The ankle bone is one face moved.

**Hands**
- 12 points a finger, bridges become the webbing, thumb loop merged by four. A slight crook in one finger takes the stiffness out. The side seam runs through the finger middles and round into the thumb.

**Hair**
- One closed mesh: half sphere, strands grown out of openings in it. Out from the head first, then down. 10-15 rows a section, more at a tip that curls.
- A side strand starts from a **deleted face** in its parent, not from a strand pushed through it. Close the inside faces, or they show as black slits.
- Mix chopped and pointed ends, some insertion points higher, some strands against the flow. Keep pieces apart until sculpting is done. After mirroring, change sizes on one side.
- Seam each strand at the root and front from back while building. Fill the scalp near the face with an inner strand. Then merge doubles, recalculate outside, search non-manifold.

**Colour texture**
- 2K sheet. Seams: arm opening, wrist, under the breast, waist, thigh, inner arm and leg, hands and feet top from sole. Some games leave the back unmirrored.
- Order: palette, soft light from above, occlusion tinted and turned down, shade, highlight, line, blush. Knee: shade between two short lines, one small highlight, blush. Middle line of the back: broken, changing width.

**Folds and fabric**
- Folds as a normal map: press soft-edged creases, smear their ends into branches, then a fabric pattern as a second layer on straightened UVs. Preview as displacement. Strong only at waist, under the bust and elbow. In our game a normal map costs a texture and tangents: first choice stays drawn strips.

**Face shade by map**
- Eight drawn light positions blended into one grey picture; the shade may never come back where it has left. Own centred UV set, light direction taken from the head bone. Built and tested as [face shadow map](anime-shading.md).

**Rigging**
- Mark weight borders like seams. Place each bone from the middle of its loop. Hard weights first, then blur both bones of a joint, in the bent pose. Waist: loop by loop. Test a split, a squat and a raised arm while painting: hip, seat, shoulder and elbow need corrective bones after that. Neck may not move when the arms rise.
