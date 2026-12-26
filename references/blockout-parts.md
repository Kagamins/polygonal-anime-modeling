# Blockout, armour, hands, shoes, coats, neck

## Phase 2: Blockout and Topology

**Budget** (worked example from one real-time game; use your own project's limits).

| Stage | Limit |
|---|---|
| Body as it ships in the game | **35,000 faces**, everything included (the 87 studio bodies have 22,062-35,000) |
| Blender source of a hero | 30,000-60,000 faces, then reduced for the game |
| Quadruped monster | 80,000 quad equivalents, 160,000 triangles ([quadruped monsters](from-art.md)) |
| Weapon or prop | 1,000-6,000 triangles; the combo weapons in the game use 4,900-9,600 |

- Count every polygon once, triangles too, after the modifiers: face parts, linings, hands, gear and a modelled outline. Report faces, quads and the triangles of the .glb separately.
- Do not add loops to fill the budget. Spend it on outline, expressions and joints.
- `audit_astra.py` stops at 60,000 faces and `audit_cast.py` warns above 90,000 triangles: change those numbers for a stricter limit. 

**Checks on the Blender file.** With only the rigged character in the scene, call `audit(path)` from `scripts/00_common/audit_astra.py` before export. It counts faces, checks weights and lists open edges. Also look at it with backface culling on: inverted fingers passed the area test. Check armour panels for faces without area where their last two rows meet.

**Faces in the game.** Every visible human face moves by its own shape keys (blink, brows, mouth), also after a head swap. Fully covered faces stay rigid. A speaking character that only has a smile key needs jaw and lip shapes first.

- **Body:** one connected cage, placed on the turnaround sheet like a hand-built head. See "Body Cage and Joints" below.
- **Armour:** 4-sided plates laid on the body surface, offset 8-12 mm, with a 3-4 mm bevel and walls that go down into the body. Leave real gaps between plates: the dark suit beneath reads as the panel line.
  - One quad size for the whole suit (about 21 mm on a 1.75 m character). Set the column and row counts from edge length, not by hand.
  - Relax the inside of each plate, keeping the rim and bevel loops fixed. Otherwise a V-shaped edge runs as a zigzag through the whole plate. (tested)
  - The surface under the plates must be smooth. A jump in it (the edge of a bust, for example) tangles any plate that crosses it. Two plates may never cover the same area.
  - **Plates lifted off the body** (tested on Silver): where a plate hugs the body (chest piece, thigh band, shin plate), take the body's own faces inside a line, slide the rim points onto that line, lift them 4-8 mm along the normals, lower the rim a little and add a wall into the body. The plate keeps the body's weights, so it never comes through in a pose and swings with a jiggle bone under it. Round parts that stand off (bracer, cuff, ring, pauldron, knee guard) are turned tubes or caps of an ellipsoid on one bone.
  - A pauldron rides on the upper arm alone. Shared with the collar bone it drifts off the shoulder when the arm comes down.
  - Close the back of every stand-off part (crest, ear piece). An open back shows the outline hull as a brown patch from the side.
  - Paint by place: bake the rest position into the atlas and decide every texel's colour from where it lies (suit line, trim, skin, band). Edges are then lines in space and do not depend on the topology. Match whites and skin to the values in the game's other body textures (white about 0.75, skin about 0.80, 0.67, 0.63): the toon shader lifts the lit side, and 0.94 comes out as flat white.
  - Better still, read the median colour of each region of the old game texture and use those (Cyber Agent: violet .32/.08/.53, magenta .48/.07/.63, white .83/.81/.87). Judge colours in the game's own toon pass, never a neutral shader: it adds gain and saturation, reds go orange and greys go white. (tested on the cast)
  - Guard every masked numpy step against NaN: a fractional power of a negative number (`(z0 - z) ** 1.4` above z0) is NaN even where the mask is off, and one NaN spreads through blurs until the atlas has large black areas. Clip first: `np.clip(z0 - z, 0, None) ** 1.4`, then check `np.isfinite(img).all()` before saving. (tested on Cyber Agent)
- **Face:** never a grid with holes cut for the eyes and mouth: cheeks and nose then have no flow. Use the block layout under Head and Face. Then relax the free vertices, and check in the front view that no quad is folded. A fold shows up as a stray outline, most often beside the outer eye corner. Proportions and parts: see Head and Face.
- **Armoured or robot hands** (tested on Leon E): a dark inner hand plus one rigid plate per finger bone and a ball in every joint, not one mesh with painted joints. See [armoured hand](leon-sheets-plates-shade.md). The rules below are for bare hands and soft gloves.
- **Hands:** proportions, fist check and repairs are in [hand anatomy](hand-anatomy.md); read it before any hand. The end faces of the palm are the finger roots, 2 x 2 quads each, so glove and fingers are one mesh. Centre every finger on its bones: 17 mm off and it bends wrongly (tested).
  - Finger joints: three loops, wide on **both** sides. Put the outer loops about 0.5 of the finger's radius from the joint on the back and about 0.7 on the palm side (7 and 10.5 mm on a finger of 15 mm radius). Never pinch them together on the palm side. (tested on a bare 12-point hand in 8 game clips, 24 Dec 2026: in a punch the two halves of a joint cut 0.2 mm into each other instead of 5.0, worst stretch 2.9 instead of 9.3)
  - Taper each finger by 11-12 % per joint, with a flatter back, a fuller pad and a pointed tip. Even tubes look like sausages. Pull the web between the fingers back 7 mm and raise the knuckle row 2 mm.
  - Where a finger leaves the palm: four loops with weights of about .30, .58, .82 and .97, apart on the back and together in the palm. One loop there stretches into a single long band in every fist. (tested)
  - The thumb grows from a fleshy base at the wrist, not from the side of the palm. Its hole takes nearly half the palm edge (8 points). Set the web well behind the thumb's knuckle.
  - Thumb base: five loops that fan round the web, wide apart outside and close together in the web. Share the turn over them with weights of about .26, .46, .66, .84, .96, and let the palm beside it follow by up to 24 %. (tested)
  - Thumb joints: five loops each (a finger needs three), up to 13 mm apart on the outside. Keep each bend under about 57 degrees.
  - At rest the thumbnail points nearly the same way as the back of the hand. With a wrong nail direction the thumb has to twist about 100 degrees for a fist; with the right one 55-80. Try several directions and keep the one with the least twist. (tested)
  - If the thumb sticks out of a fist, play the clip on the old model too. The clip itself may hold it open; then correct the thumb tracks only, in proportion to how far the fingers are curled (tested).
- **Shoes:** build each in its own frame: a point under the ankle, a toe-out angle, distances along the foot.
  - Read from the concept before modelling: length, width at the ball, toe-out, heel and sole height, strap height in front and at the back. Solia: 305 mm long, 124 mm wide, 12 degrees, heel 94 mm, sole 36 mm.
  - The upper is one cage from heel to toe. A raised strap or toe cap is a fold in that cage, never a second shell over it.
  - Squared toe: 16 points round the last ring, closed by a 4 x 4 grid with its corners at 45 degrees. Rings that shrink to the tip pinch there.
  - Three loops at the ball joint, at the same places in upper and sole. Weight blend about 20 mm either side at the sole and nearly 60 mm on top, because the top of the foot closes up most. (tested)
  - The inner edge runs straight to the big toe, the outer one curves. The instep climbs steeply (about 50 degrees) behind the toe cap.
  - Add a welted sole edge and a real gap under the arch between sole and heel.
- **Straps, cuffs, garters, collars:** separate closed bands with their own thickness, lying over the limb. Don't cut them into the body's loops (Lyney).
- **Legs (Lyney):** 13-14 points round thigh and knee. Rows about 2 cm apart across the knee, 5-8 cm apart on the thigh: spend loops only where it bends.
- **Coats, capes, bows:** a front sheet and a separately coloured lining that meet at the rim, with an even quad grid running down the cloth. Columns follow the hang, so each can take a bone chain.
  - **Long coat, in two parts** (tested on Cyber Agent, 19 Dec 2026):
    - Top (shoulders, torso, sleeves to the cuff): the body's own faces lifted 6-10 mm along their normals, with the front opening cut along a curve. It keeps the body's weights, so it never comes through in a pose.
    - Skirt (waist to hem): a loft of level rings, wider than the body all the way down: at the hip wider than the seat, then a gentle flare. Its top row tucks up under the coat top by 2-3 cm, so no seam shows. 22 rows, 16 columns a side, lined 6 mm inside, open edges walled.
    - Columns hang straight, rows stay level. 8 chains of 4 bones (`Acc_Coat_<n>_k12d50g40`), parented to the pelvis, points at waist, thigh, knee, shin and hem. Weights: across, a blend between the two nearest chains; along, the same scheme as long hair.
    - Make it wide enough at the back that the body's seat never pokes out in walk and sprint; check from behind with springs on. Plates under it (tassets) must stay inside it too.
    - Stand-up collar: rings flaring outward, lined, on spine_03 and neck, larger than the hair at the back or they z-fight.
    - Frozen poses without springs show the skirt through bent thighs (sitting, kneeling). Only the springs with the game's capsule colliders push it out: test with them running.
- **Neck:** slim and leaning forward along the neck bone. Navia: half width about 30 mm, depth about 65 mm. Rows stand square to the lean, at least four between jaw and collar, 8 columns from front to back. Halve the columns just under the jaw with the 4 to 2 pattern (see Reducing loops; a row of triangles also works), and space them evenly on the way down. The top edge climbs from throat to nape.
- **Knee caps:** walls at least 50 mm deep into the leg. A shallow cap floats off the knee when it bends. (tested)
- **Mirroring parts with numbered chains per side:** list them in `SIDE_CHAINS` (`polykit.py`) first. Otherwise the mirrored half hangs on the left chains and bunches up in every sprint. (tested on Leon's coat)
- Hygiene: no non-manifold edges, zero-area faces, loose vertices or inverted normals (`bpy.ops.mesh.normals_make_consistent(inside=False)`). Count them by script and print the counts.
