# Topology rules read from charts

Read from topology charts and finished wireframes (sources in CREDITS.md). They are rules for the flow, not meshes to copy. Not yet all tested here.

**Poles and fills**
- Every pole (a point with 3 or 5+ edges) is a decision. A single 3- or 5-pole can only be moved by changing loops across the whole mesh; a 3-5 pair moves locally (slide it up, down or diagonally inside its own quads). Merging two points of valence A and B gives A + B - 4.
- Put poles on flat areas or where two parts meet, never on a curve that catches light or on a deforming joint.
- Filling a ring of n points: an even count closes in quads, an odd count needs one triangle. A ring of 4k points closes with a k x k grid (8 -> 2 x 2, 12 -> 3 x 3, 16 -> 4 x 4), its corners at 45 degrees round the ring.
- Flat panels and plates: rows run parallel to each edge of the outline. Where the outline turns about 90 degrees the rows simply meet (a quad corner). Just inside each concave (inner) corner put one 3-pole. Fill what is left with a plain grid.

**Hard surface on game characters**
- A round boss, socket, orb or bolt on a surface sits in a square block of the base grid: an 8-sided boss in 2 x 2 quads, 12-sided in 3 x 3, with one ring of quads from the boss out to the block's square edge. Give a curved base enough rows to stay round, but not so many that they bunch against the boss: both read as bad shading.
- Plate rims: the rim edge, one support loop 2-3 mm inside it, and the wall. The rim then draws a clean dark outline in the toon shader. Layered parts (pauldron lames, bracer rings) are separate closed bands, each with its own rim.
- A panel line on one continuous surface is a groove: two loops close together with the faces between them pushed in, never a painted line alone.
- Lace or ornament lying on skin: copy the faces under it, lift them slightly, cut the see-through shape out in alpha. Give it its own texture, about twice as dense as the skin's, laid out flat so the pattern stays even. (from a 2AM video on Snowbreak, not tested here)
- Cyborg and robot bodies: split the shell along anatomy (high-cut hip line, a narrow waist ring so the torso can twist, chest shell), round joint hubs of concentric 8- or 12-sided rings at shoulder, elbow and hip, and a dark gap at each fold that shows inner parts. Panels follow the muscle forms underneath.

**Body**
- Breast: rings round the nipple with 8 spokes. The loop under the breast runs on round the side of the rib cage and down as the oblique line to the groin.
- A rectus loop from the sternum down beside the abdomen, round the navel area, to the pubis. Navel: 8 spokes.
- Seat: rings round the middle of each buttock. The row on the fold under it runs on round the leg as the thigh ring. Shoulder blades: an oval loop each. Lats: rows run diagonally from the armpit to the lower back.
- Leave long columns unbroken from hip to ankle on the inside and outside of the leg, and from shoulder to wrist on the front and back of the arm. Breaks belong only at the rings round joints.

**Hands and feet**
- Back of the hand: a ring island over each knuckle, linked in a row, and a small island (two points inside a ring) on the back of each finger joint, like an elbow cap.
- Palm side: a crease band at each finger joint and at the finger roots, a strip for the main palm crease, and a ring round the thumb pad. The wrist is a level band of two rows.
- Foot: 16 points round the ankle, a ring round each ankle bone, columns fanning over the instep into the toes, a heel column down the back and under the foot, and a band across the foot behind the toes.
- A foot in a high heel starts as an 8-sided ankle tube bent into an L: instep down to a flat-bottomed toe block, and the heel block behind. Strap and sole are separate pieces.

**Anime face, detailed charts**
- Mouth as a radial fan: spokes from the mouth slit out to a heart- or shield-shaped patch whose top runs level under the nose and whose point lies on the chin. It allows a very wide mouth (the Deformed type) without changing the rest of the face.
- Eye mask: one large rounded region from the brow down beside the nose bridge to the cheekbone, holding lids, lash line and socket. Iris: a separate disc of 24-32 spokes round the pupil.
- The forehead band runs round the head above the brows and turns down in front of the ear to the jaw.

**Hair and cloth**
- Spiky or shaggy styles: the cuts between clumps run as V creases far up the sheet, nearly to the crown, not only over the last third.
- Long straight hair can also be built as overlapping ribbon strands, 2-3 columns each, laid like shingles, each on its own chain. Strands swing on their own; one wide sheet folds on itself in fast moves.
- Fishtail braid: each lobe an almond patch of about 6 x 10 quads whose edges meet the next, finished with a few thin stray strands. (from a 2AM video on Snowbreak, not tested here)
- Bare or tightly dressed male torso: make chest and abdomen slightly uneven left and right, so do not mirror the torso's UVs. Tight cloth shows pull lines from chest to waist. (from a 2AM video on NTE, not tested here)
- Seams (centre back, shoulder, arm hole, cuff) are tight double loops.
- A coat or skirt below the waist: columns hang straight down, rows run level, and every few columns can take a chain. Where it flares, double the columns at one row with a row of poles; roll the hem with a thickness edge; push alternate columns in and out at the hem for folds.
