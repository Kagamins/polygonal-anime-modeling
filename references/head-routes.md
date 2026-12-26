# Choosing how to build a head

## Choosing the Head Route

| Route | Use it when | Gives |
|---|---|---|
| VRoid base (default) | Nothing else is said, or a whole cast is due | 57 expressions, about 7,300 triangles |
| Hand-built cage | No VRoid is wanted, or for a given edge flow | Clean flow from a chart, 27 expressions, about 6,800 triangles with eyes and teeth |

Both follow the face rules under Core Principles. The VRoid mesh has a fixed flow, so if the style sheet calls for a type that it can't give, take the hand-built route.

**Outline-first blockout** (after Noggi's follow-along "My New Process For Modeling Heads"; read from its transcript, not yet built here). Use its order when a hand-built head does not look like the drawing:

- Read the sheet first: is the front view level? Compare the height of the eyes with the top of the ears, and the chin-to-lip distance between front and side view. A head tipped a little down changes both.
- Cut the front outline of the head out of a flat plane and the side profile out of a second one. N-gons are fine at this stage. Move the front outline's points only in depth until they meet the profile: the front view does not change.
- Round the volume one edge at a time: first the back of the head, seen from below, then the edge that makes the cheek's outline in three-quarter view, placed from the three-quarter drawing.
- Features exist as cut shapes before they get volume: lips, nose, eye openings, brows. Then push points for volume.
- Iris: a flat disc of its own, turned outward a little, not sheared, so it shows from the side. Lashes: first a full ring of points round the eye that matches the eye's points.
- Judge against the drawing as lines: a camera matched to the reference and a line-art pass, with the edges that must always draw marked. Fix proportions while the mesh is still coarse.
- Topology comes last and follows the shapes: rings round eye and mouth, then join the big shapes at points that already exist.
- Where front and side of a stylised eye cannot both match, pick the main view and correct the other with shape keys.

**Reading a face from the drawing** (tested on Scarlet, 24 Dec 2026)

- Read the eye tilt off an enlarged crop. One inner eye corner typed too high turned a fierce face mild.
- Fierce look: inner eye corners lower, brows starting low at the nose and thinning to a tail, darker iris, straight mouth.
- Stray ink strokes on the skin: search for triangles that lie turned over in the front view and unfold them. Changing normals does not help.
- A brow ridge that hangs over the temple also draws stray lines. Narrow it and move the brows with it.
- Look at the head without hair: the wardrobe can swap it. Round the forehead into the crown.


## Choosing the Face Topology Type

Four types, after animecglab.com ("4 Categories of Face Topology in Anime 3D Model"). Pick one from the style sheet **before** placing any point. Only the Silhouette type is tested here (Mike, Leon). For the other three, build and test one head first.

| Style sheet shows | Type | What it gives |
|---|---|---|
| Cel shading, big eyes, a cheek and jaw with a clear corner in 3/4 view, small simple mouth | **Silhouette** | Crisp outline, few polygons, shadows easy to place |
| Small eyes, strong bones, adult or old face, round cheeks, smile lines, soft shading | **Real** | Skin that moves like muscle, natural cheeks |
| Simple cute or chibi face, round eyes, a mouth that opens very wide, squash and stretch | **Deformed** | Big mouth shapes without breaking |
| Flat manga look, eyes and mouth drawn on top, swapped symbols (x eyes, o eyes, lines) | **Symbol** | Graphic expressions, parts that can be swapped |

How to pick:

1. Look at the 3/4 view first (cheek corner or round cheek), then eye size, then the widest mouth drawn on the expression sheet, then the shading.
2. Let the hardest expression decide when the cues disagree: a huge open mouth means Deformed round the mouth, whatever the cheeks say.
3. Mixing is normal. Name the main type and the borrowed part, for example "Silhouette, with the Real mouth".
4. Say the choice and the reason in one line before building. Ask only if two types fit equally well.
5. Keep one type for a cast in the same style, so expressions and lighting match. A chibi or mascot may differ.
6. No style sheet: use Silhouette, the look of this game's cast.

**Silhouette type**

- The bands of "Edge flow for a hand-built face" below. The strips that run from the temple down the cheek to the chin make the diagonal outline in 3/4 view, also when seen from behind.
- The loop along the jaw is the chin's outline. The skin under it is one area that is easy to put in shadow.
- Light mouth: no smile-line loop. Edit normals to place shadows.
- Weak spot: the cheek edge shows under soft gradient shading or patterns on the cheek.

**Real type**

- Forehead: one block that arches over both eyes and comes down at the temples.
- Eyes: a wide mask of rings out to brow and cheekbone, round lids that wrap an eyeball. A short block on the bridge joins the two masks.
- Muzzle loop: from the bridge down beside the nose, round the mouth and under the lip to the chin.
- Inside it, the smile-line loop: from the wing of the nose round the mouth corner and under the lower lip. Then a ring round the lips, then the lips. Model the nose wings.
- Side of the cheek: plain columns from the outer eye straight down to the jaw. The jaw has its own strip.
- The cheek is a round volume, so there is no ready shadow border: get cel shadows from the shader or edited normals, never from paint on the face.
- Smile, sneer and talk move the whole muzzle loop, not only the lips.

**Deformed type**

- Round eye holes with two or three even rings. Simple flow everywhere else, with parts attached.
- Mouth: closed ovals that widen outward, one area above the lip and one over the chin, with the lip ring between them.
- Cheek, nose sides and jaw all flow **toward the mouth corners**, so the cheek can feed a wide mouth.
- Use an even grid and more rings round the mouth than on the Silhouette type. Too few edges and the open mouth loses its outline.
- Test the widest mouth first, before any other expression. Add rings until the contour stays round.

**Symbol type**

- The face is one closed surface, no eye holes: a shallow dip for the eye and a ridge for the brow.
- Keep highlights and irises on their own layers. For exposed eyes, use separate solid Eyelashes and Eyebrows meshes with capped ends and matching expression keys. Follow the facial contours and preserve each character's own eye opening.
- Every part follows the face surface in each expression. Bind it to the head bone and shape it with its own keys.
- Spare symbols (x eyes, o eyes, tears, anger lines) wait inside the head and come out by shape key or visibility.
- Decide the list of symbols from the expression sheet before building.
- Check from 3/4 and the side: floating parts drift off the face there first.

Blink and mouth keys keep the same names in every type (`Fcl_EYE_Close`, `Fcl_MTH_A`, ...), so the game doesn't need to know which type a head is.


## VRoid Face as the Base Mesh

Start from a VRoid face you made yourself, vertex by vertex: its topology, eye layers and 57 expressions come ready to use. It is only a base: fit it to the character's own proportions. (tested on Leon and 18 more, 17 Dec 2026)

- **Source:** a VRM you made yourself in VRoid Studio and exported with settings that allow what you plan (modification, commercial use). The licence fields sit in the VRM meta: read them. Never use a VRM by another author unless its meta allows modification and your use. No VRM is included here.
- **Import:** copy it to `.glb` and use `import_scene.gltf` (the VRM extensions are ignored). VRM 1.0 already faces -Y in Blender.
  - `Face` holds the head skin (face, ears, front of the skull, open at the back), the mouth with teeth and tongue, and the eye white, iris, highlight, brow and eyeline.
  - `Body` holds the neck. Hair is separate.
- **Materials and textures** (512-1024 px): FaceMouth `_01`, EyeIris `_02`, EyeHighlight `_03`, Face skin `_04`, EyeWhite `_06`, FaceBrow `_07`, FaceEyeline `_09`. Rename them to `mat_mouth`, `mat_iris`, `mat_highlight`, `mat_skin`, `mat_eyes`, `mat_brow`, `mat_lash`.
- **Expressions:** 57 shape keys: `Fcl_ALL_*`, `Fcl_BRW_*`, `Fcl_EYE_*`, `Fcl_MTH_*` (A, I, U, E, O, ...), `Fcl_HA_*`. The game's own keys (`Fcl_EYE_Close`, `Fcl_ALL_Angry`, `Fcl_ALL_Sorrow`, `Fcl_ALL_Joy`, `Fcl_MTH_A`) are among them. Keep all 57.
- **Fit to the character (the default):**
  - Read feature positions off the character's reference art: eye height, width and slant, brow angle, nose tip, mouth width, chin height, jaw outline at several heights.
  - Take the jaw from a clean turnaround if there is one. An old Tripo mesh gave Leon a boxy jaw.
  - Move the features there, then wrap the skin to that jaw outline and side profile. Apply the whole chain to every shape key.
  - Split brows, lashes with lid line, and mouth line into their own meshes.
  - Scripts: `scripts/04_head_vroid/` (`land.py`, `refs.py`, `shape.py`). Build at most two at a time in the cloud.
- **As is (only when asked):** keep the face's shape. Only scale it uniformly and move it onto the character's neck and under the hair, and apply the same transform to every shape key. Leon: scale 1.15, chin 1.5238 -> 1.5500, y = y x 1.15 - 0.0731 (forehead under the bangs).
- **Change only the textures** for each character:
  - Skin: multiply toward the character's tone, matching the median of the face centre in sRGB values as Blender stores them (not linearised, or it comes out dark orange).
  - Paint out marks with `cv2.inpaint`: Joker has a beauty mark at (370, 305) of 512. Blender's image rows run bottom-up.
  - Male characters: cut the blush and pink lid shadow by about 75%.
  - Brows and lashes: recolour to the character's hair or lash colour, keeping the alpha and the white highlight strokes. Recolour the iris if needed.
- **Neck:** take the VRoid Body's skin faces from the collar bottom up to z 1.556 (VRoid frame). Above that the Body skin is the back of the head: leave it. Transform it the same way and weld it to the face seam with the face vertices winning, since they carry the expressions. Make the whole neck one material (skin or collar): a material split across VRoid's triangles gives a sawtooth edge.
- **Quads:** join triangles on the skin and neck (`bmesh.ops.join_triangles`, 40 degrees): about 2,000 quads come back out of 7,300 triangles. The eye parts stay triangles.
- **Budget:** the VRoid head is about 7,300 triangles (1,700 of them inside the mouth): more than a hand-built head (about 2,900), or about 3,650 quad equivalents in the whole-character budget.
- **Fitting by a depth field**, when a good reference surface exists:
  - Steps: global scale from eye-to-mouth, a height warp for the nose, a similarity warp of the eye corners, a brow move, then a radial depth field.
  - The depth field is low-pass(reference surface) minus low-pass(VRoid surface), sigma 3 mm, held below the jaw line. Apply the whole chain to every shape key.
- **Check:** judge the eyes in Cycles, Eevee or Godot. Workbench ignores texture alpha, so the eyeline and highlight look wrong there. In Godot, check the blend shape names.
