# Head and face

## Head and Face

Use these rules when reviewing a VRoid-based head, fitting one to a reference, or building a face by hand.

**Proportions first.** Most "it doesn't look anime" problems are the outline, not the details. H = chin to top of hair. Targets measured on Navia (Genshin Impact, HoYoverse; see CREDITS.md); a concept sheet or the person's wish overrides them.

| Height above chin | Landmark | Half width of face | Side profile, forward (+) of the nose bridge |
|---|---|---|---|
| .05 H | chin | .105 H | -2.4% H |
| .10-.12 H | mouth line at .12 | .17 H | about 0 |
| .15 H | upper lip | .21 H | +2.7% H |
| .23 H | nose tip | .25 H | +6.7% H |
| .30 H | middle of the eyes | .28 H | +1% H |
| .33 H | nose bridge, deepest point | .285 H | 0 |
| .40 H | brows | .30 H | +1.6% H |
| .50-.55 H | widest point, fullest forehead | .32 H | +3.1% H |
| .60 H | forehead turns back | .31 H | +2.1% H |

- Signs of a wrong head: eyes too high, long lower face, jaw narrowing in a straight line, chin set back, flat forehead.
- Relaxing the mesh pulls the jaw in by up to 9 mm. After relaxing, push it back out to the outline curve, height by height, and bend the centre line onto the profile curve. The bend is narrow at the nose and wide on forehead and chin. (tested)
- **Side view:** rows run level from eye and cheek to the ear, columns stand upright. Each row must end in front of the ear at the height where it starts at the eye: set those end heights from the eye ring, don't space them evenly. Navia's rows climb 0-8 degrees. Solia's went from 22 to 7-13 this way; moving the jaw corner alone changed almost nothing. (tested)
- The line in front of the ear runs down, then along the back of the jaw to its angle. The border between jaw and neck is a diagonal from throat to ear lobe.
- Jaw and chin: the lowest loop runs low and nearly level from the chin, then turns up at the jaw angle (about 75-80 degrees round from the front). Chin: small round pad, slight dip under the lip, soft lower edge, never a sharp V.
- When the eyes move down, move bangs, blush and ear with them.

**Sockets and cheeks: depth behind the nose bridge, in mm** (chin to eye middle = 84.5 mm; scale for other heads)

| Place (mm from centre, height) | Navia | Lyney | Solia before | Solia now |
|---|---|---|---|---|
| Inner eye corner (20, eye middle) | 11.9 | 10.3 | 4.7 | 11.0 |
| Skin just under it (24, 12 below) | 9.3 | 13.1 | 0.7 | 9.2 |
| Under the pupil (36, 12 below) | 14.9 | 17.0 | 6 | 14.3 |

- A socket that is too shallow is invisible from the front and the first thing wrong in side view: the eye seems stuck on the nose. The lids slant back further to the outer corner, 23-26 mm.
- Fix it with a smooth depth field: the measured difference, limited (about -7 to +11 mm), blurred over 3-4 mm, applied at full strength only where the skin faces forward and faded out at the sides, hairline and chin. The front outline then stays put (0.4 mm off on average). (tested)
- Cheekbone: highest just below and outside the pupil, then one even roll back to the ear. Where the skin turns sideways, push it along its own normal, never past the front outline. Check with light from the side: the shade border must be one clean curve.
- The brow area easily ends up too far forward: Solia's was, by up to 8 mm. The usual cause is the temple, not the centre line: measure it with `forehead_check.py`.

**Loop counts, same paths over both heads.** Stay within 2 of Navia on a hero face.

| Path | Navia | Lyney | Solia |
|---|---|---|---|
| Under the eye, lid to jaw | 16 | 15 | 18 |
| Brow to nose tip | 8 | 9 | 9 |
| Nose tip to upper lip | 11 | 10 | 11 |
| Lower lip to chin | 8 | 10 | 9 |
| Nose ridge to inner eye | 6 | 6 | 7 |
| Nose tip to cheek | 14 | 12 | 11 |
| Outer eye to ear | 8 | 6 | 7 |
| Mouth height, cheek to back of jaw | 6 | 5 | 9 |
| Brow to jaw, just before the ear | 12 | - | 15 |
| Neck, front to back | 8 | - | 8 |

The two study models have nearly the same counts: treat them as the standard. Lyney's face needs only about 1,800 triangles, eye parts included about 2,900.

**Edge flow for a hand-built face: the colour-band layout** (the Silhouette type; tested on Mike and Leon, all quads)

Colour the bands in the cage and compare them with the chart before shaping anything. Counts are for the half face unless marked.

1. Green: brow band, 7 quads wide, from the middle over the eye. It turns down the side of the face as one column and runs to the chin.
2. Red: ring round the eye, 16 points. It sits in a rectangular block whose edge also has 16 points: 6 under the brow band, 3 down the green column, then back under the eye and up the nose. Four rings from block to lid.
3. Yellow, inner: one column beside the nose bridge. It curls under the tip to the centre line.
4. Lavender: one row from the nose bridge across the cheek, under one plain row below the eye.
5. Yellow, outer: last cheek column under the outer eye. It runs on round the chin.
6. Red, outer: jaw loop just outside green, in front of the ear and under the jaw. Yellow, green and red reach the chin side by side, in 5 rows.
7. Mouth: 22 points round the whole mouth, rings lips, 3 between, then the surrounding bands. The bands round the mouth must offer the same number of points (12 per half, middle points included): nose base, inner yellow, lavender's lower edge, outer yellow down to the chin.
8. Ear: 12-point hole behind the red loop, four rings, closed by a 2 x 4 grid.

Build order (tested):

- Measure the character's old head only as numbers: half width, front and back depth, at up to 19 heights. Make one smooth surface function from them, with soft bumps for socket, cheek and lips, and place every cage point on it by name. Only nose and lids leave the surface.
- Mike's cage for the whole head: 913 points, 872 quads, no triangles, 11 five-way points a side. Check by script: no edge with three faces, no turned faces, holes only where meant.
- Make the expressions on the cage: move lids, brows, lips and jaw, hold crown, ear and neck, and let the rest settle smoothly over the loops.
- Then one Catmull-Clark step, written as a matrix and applied to the rest shape and every expression alike. Delete the crown and upper back where hair covers them, and check from outside that nothing is missing.
- Light, newer way (tested on Leon E): directions made from a simple front, side and underside, with the nose wedge and lip shade as distance ramps. It keeps its shape in a moving light, where the blend below gives a slanted cheek shadow. See [face shade](leon-sheets-plates-shade.md).
- Light: blend the face normals about 90% toward a smoothed copy (radius 13 mm), about a quarter less on the nose. A nose that keeps its own normals shows a dark blotch from the front. Round the eyes use the normals of a plain round head, so closed lids have no dark patch.
- Scripts: `scripts/05_head_handbuilt/single_cage.py`, `single_shapes.py`, `single_build.py`; `cageblend.py` saves the coloured cage.
- **Next character:** copy the scripts and change only the measured tables. The same 913 points fitted Leon's long adult face: front outline 0.3 mm off the sheet on average. For a whole cast, `cast_cage.py`, `cast_shapes.py` and `cast_build.py` take each character's numbers from `cast_specs.py` (32 heads built this way). Type the tables in sheet pixels and convert with one scale.
- Lay the bald head over the sheet, front and side, half transparent. It shows every error at once. (tested)

**Older layout: blocks between named corners** (denser, counts used on Solia)

1. Eye: 22 points round it (9 over, 4 outer corner, 6 under, 3 inner corner), 5 rings out to an oval. The four corners of that oval are the five-way points.
2. Nose: 3 loops a side start across the bridge between the eyes, run down beside the ridge and turn under the tip to the centre line. Rows cross the bridge as arches. At the tip itself use two triangles a side.
3. Upper lip and cheek: 5 rings go from the mouth to the nose base and the inner eye corner, and open out into the cheek. The points under the eye carry on down as columns.
4. Mouth corner: 2 rows run from the corner to the jaw. Chin: 6 evenly spaced rows from the mouth rings to the jaw.
5. Temple: 4 columns from the outer eye to the ear line. Forehead: two fine rows over the brows, then every second column ends in a triangle.
6. Ear: leave a hole of 14 points in the side of the head and grow the ear out of it.

Relax in 3D: move each free point to the middle of its neighbours, then snap it to a dense copy of the surface. Keep rings, jaw loop and ear line fixed. Keep the chin rows evenly spaced and the first row at least 2.7 mm from the mouth ring.

**Parts**

- Forehead: few, large quads. Density belongs round eyes, nose and mouth.
- Brow: a ridge on the face, and on it a separate mesh, a strip of 3-4 rows by 11-16 columns. Blunt at the nose, thickest there, tapering outward.
- Upper lash, its own mesh: a solid three-cornered bar standing 4-7 mm off the lid, thin at the inner corner, ending in a wing. It turns the outer corner and runs a short way along the lower lid. Add 2 spikes above and 1 below, swept outward along the lid: spikes that stand straight up look like thorns. A fine brown line finishes the rest of the lower lid.
- Blink: keep the lash's thickness when the lid closes and slide the eye white back behind the lid, or lashes crumple and white shows through. (tested on 19 heads)
- Eyelid crease: a thin modelled strip that rides half way with the lid. Don't paint it: paint stays behind when the eye closes.
- Eye, from front to back: lid edge only about 2 mm thick, then the white, starting exactly at that edge and running back as a bowl, then the dished iris 3-6 mm behind the lids, then the white again 3 mm or more behind the iris. A wide skin-coloured shelf between lid and white is the usual mistake in side view. (tested)
  - Build iris and white on the same smooth curve (a fit through the lid depths), not on the face surface, whose bumps push the white through the pupil. Run the rings of the white along rays from the pupil: lid, two between, rim of the iris, then the hidden part. (tested)
  - Check the eye from the side, from 3/4 and from the nose side, as a wireframe in part colours: no hole between lid and white, no white in the iris.
- Inner corner: the caruncle is a pink almond, about 5 x 3 mm, raised 1 mm, with a thin darker rim and a small wet highlight. The tear duct is a short thin line (about 4 mm) where the lids meet, running towards the nose and a little down, with soft pink round it. The study models only hint at both, so keep them small.
- Iris and pupil as meshes of their own (tested on Solia, Blender and Godot): copy the head object, delete everything but the iris faces in the copy and the iris faces in the head, so both keep every shape key. Build each pupil as a small fan on the iris surface, 0.5 mm in front, by looking up each point of an ellipse in the iris's UV triangles; its shape keys are the same mix of the iris points' keys. Paint the pupil out of the iris picture. Add the look keys (4 mm sideways, 3.2 mm up, 3.4 mm down) to both and the size keys (0.6 and 1.42 times) to the pupils. A copy of an object that is hidden for a bake stays hidden in renders: switch it back on.
- Iris paint: dark rim, warm middle, bright lower crescent, soft gradients. The lid's shadow must follow the lid's curve and run on across the white. A hard straight band looks cheap. Put the highlights on the same side in both eyes: flip the texture on the mirrored eye. Give each iris 250 px or more.
- Eye whites: no brighter than the skin, slightly warm grey, or they glare and swallow the highlight. Here 212,204,209 with a shade of 178,172,190 (sRGB) replaced 247,247,249 and 204,209,230. (tested on Scarlet in the game's toon shader, 26 Dec 2026)
- Lashes, brows, lid line and make-up share one palette with the hair or iris. (from a 2AM video on NTE's Zankou, not tested here)
- Nose: short tip, concave bridge. Put one vertex exactly on the tip.
- Mouth: 20-24 points round the lips in 4-6 rings, with real teeth and a tongue. When it opens, solve the motion over about 10 rings so it falls evenly from the lips (full) to chin and cheek (none), rather than choosing fade values by hand. The rings must be evenly spaced. A quad that turns over shows as a black line round the mouth, so check the sign of every face quad's area in each expression. (tested)
- Ear position from the sheet: height from the front and side views, depth from the side view, how far it stands out from the front view. (tested on Leon)
  - The front edge lies flush with the cheek and takes the cheek's normals, or it shows as a bright strip.
  - Keep the back of the ear at least 2 mm behind the bowl, or the outline hull breaks through as a brown patch.
  - The fold lines and the shade inside the ear may be painted, traced from the side view.
  - Hair that covers the ear: move the strands behind it back with a smooth fade, then check by script that no hair face touches the ear or turns over.
- Ear: part of the head mesh. **Default is the simple ear of 44 quads** ([head shape](head-shape.md)): base, back, rim, inner rim, bowl. Rolled edge, groove and inner fold only for a hero with a free ear in close-ups. Narrow at the lobe, close to the head, well behind the eye.
- **Details as mesh, not paint** (tested on 32 cast heads, 17 Dec 2026). Moustache, scars, freckles, face paint lines, headbands go into `Face_Marks` and `Face_Details`, separate objects with the head's expressions. Draw each as an outline in front view, in units of the pupil distance; make rings inset from the rim with a small lift, close the middle with rows of quads, and hang every point on the face triangle under it (barycentric weights per triangle), so it follows every expression. Script: `scripts/05_head_handbuilt/cast_details_build.py`.
- **See-through lenses** (visor, goggles, glasses, monocle; tested on 13 characters):
  - A face that sat behind painted glass gets a real face and a separate `Lens` object. Cut the helmet's opening along a smoothed curve, drop the painted face and the old glass, keep the old glass surface as numbers.
  - Lens: the outline from the drawing, a curved shell whose depth grows toward the sides (about `(|x|/x_edge)^2.3`), at least 6.5 mm in front of the face everywhere (9.5 for a monocle), pushed out where it is closer. A frame band round the rim in the helmet's colour.
  - Material `mat_lens`: tint and alpha from the drawing (alpha .28-.60), alpha blended, no backface culling. In Godot: unshaded, alpha transparency, culling off, no outline pass, no shadow (`scripts/05_head_handbuilt/mat_lens.gd`).
  - A dark lining inside the helmet beside the face, or the inside shows through the glass.
- **Helmets and cut heads** (tested on the cast): the ink pass draws a line wherever two surfaces cross, so jagged leftover triangles of an old head show as cracks. Cut along a smooth curve and finish with a band. A one-sheet helmet shows the outline hull from inside: add an inward sheet.

**Face texture** (all tested)

- Give the face its own 2048 texture, so it has several times the texels it gets in a body atlas.
- Paint shapes as vectors in front view, in metres, and project them, so they stay on the geometry when it moves. Trace lids from the same function that builds them.
- Leave out nose shade, mouth and fringe shadow, and clean them off any old texture that is reused. Skin gets its tone, a light blush and soft colour at the eye corners only.
- Take eye and brow colours from the character sheet.
- Fill each island's colour outward before blurring, or seams and hard bands appear.
- With the mouth closed, teeth and tongue sit 7 mm further back, or they show through the lips.

**Putting a new head on an existing body** (tested)

- Both need the same skeleton and rest pose. Take the old head's faces out by part id and give the new head that id.
- Push locks clear of the new cheeks, and match the skin tone to the body.
- Need only the points of another .blend? Load its mesh, never the object: the object brings its skeleton and all clips along (tested, 84 became 168).
- After joining, delete duplicate clips (the count doubles) and protect the game's own with a fake user before saving.
