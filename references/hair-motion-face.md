# Moving hair and face topology

The examples below come from a cast of 20 playable characters. Use the current roster and rig inventory before applying them elsewhere. A mesh number, component index or motion preset from one export is unsafe on a reordered file.

## Movement and combat

1. Enumerate actual nonzero influences of the visible hair. Check the names and time samples of those bones. A constant channel can be a placeholder for a spring. A moving chain without the Acc prefix may already have keyed motion. Keep rigid helmets separate. Phoenix has a driven flame.
2. Evaluate the baseline and revision at a fixed rate with the same clips, camera, movement speed, settle time and warm start. Include a full sprint cycle, guard, crouch, attack and recovery. Test the heavy combo for native rigs. Capture bone globals on `skeleton_updated` after modifiers. Godot can restore the animation pose after evaluation.
3. Compute posed vertices using the actual joint indices, inverse binds and weights. Compare hair triangles with named, posed equipment and body triangles. Use a broad phase followed by triangle intersection. Preserve the list of hit frames, surfaces and hair triangles. Count each affected frame once regardless of the number of crossings. A concealed contact under a collar counts here. Inspect the view to decide whether it is visible.
4. Resolve rest collisions by checking both sides of the interface. Shorten the hidden liner, ease the collar, or reroute the outer locks before increasing stiffness. Keep the face clear. Use a smooth upper-spine contribution where hair passes a back plate, normalize the remaining weights and check the result from behind.
5. For keyed chains, keep quaternion samples on one hemisphere before integrating damped motion. Warm up closed cycles and reconcile the seam. Leave step keys and action duration alone. For simulated chains, attach once after tree entry, limit local bend relative to rest, and advance the filter once per frame even when queried twice. Keep the free ends more mobile than the root.
6. Check every integration frame once broad passes are clean. A 15 Hz sweep missed three contacts on Vicky’s 60 Hz sword combo. Compare full-speed and stepped shots from the same poses. A guard that moves a hand needs a separate weapon, hitbox and gameplay check. Restrict such a correction to the failing action.

## Silver Agent · recorded weapon sweeps

In one armour clearance pass (Silver), the original 56 flagged pose IDs came from a five-pose sample per weapon with cropped sleeves. Retain the actual ID and zero-based frame as a regression test. Preserve the old per-pair labels even if the replacement mesh is split. Recheck those frames independently in Blender.

1. Use the actual Godot skeleton order and the playback transform for each held part. Read signed hip and hair weights before skinning. Check hair groups 40–43 against all body meshes 10–39 and the full held triangle sets. Fit bounds again after deformation. Record hair triangle IDs, mesh pair and frame. Count distinct frames across pairs. In the expanded test, 3,259 of 6,343 frames had at least one contact before correction. The revised export had zero at 60 Hz over 38 recordings.
2. Check whether accessory transforms differ from the head. Silver’s recorded chains followed the head rigidly. Apply small signed bends at two distances along each lock, blend neighboring poses and retest each proposed blend. A skirt of long hair can trap a sleeve. Correct the shoulder or elbow arc when a rigid object passes through the roots. Rebuild the prop transform with the same pivot rotation and check its hand-relative matrix. Recheck gameplay reach separately if deploying.
3. Treat face-mounted equipment as a separate fit. Silver’s original glasses intersected the fringe throughout the clip. Shortened hooks and a lower bridge corrected the review proxy. Check both the visual asset and its gameplay representation when integrating.
4. Reopen the exported GLB, verify morph names, normalized weights and corrected channels, then replay the same data the viewer uses. Verify motion at the intended playback rate. The sample result excludes hair self-contact, scalp and face, headpiece, interpolation between samples, live physics and gameplay hitboxes.

## Findings by rig

| Actors | Practical correction |
|---|---|
| Mike, Solia, Purple Hunter | Check the hidden cap against the gorget and back plate on a deep bend. Keep the visible fringe length independent. |
| Jokerina and Joker | Follow the scarf through the cascade. Jokerina needed the streamer rerouted. Joker needed clearance along the back of the scarf. |
| Cyber Agent | Separate the bob liner, cheek tips and inner collar. Check them again with the high coat visible. |
| Leon | Moving the cheek locks too far forward made them project like rods. A smaller forward curve plus lapel relief preserved a better profile. |
| Silver and Vicky | Limit spring excursions. Balance the heavy-combo turn across neck and head, then check the elbow and forearm near the cheek. Vicky’s scarf can swing back into the fan between two apparently clear frames. |
| Griffena and Corvus | Route hair through the space between the wing roots and share distal motion with the chest. Check the wings, mounts and pack as separate obstacles. |
| Blonde Hunter and Phoenix | The blonde darts already cleared the suit. Preserve the visor. Check the moving flame base against Phoenix’s neck. |
| Scorpio, Golden Ram, Queen of Hearts, Jack of Clubs and Ace of Diamonds | Preserve antennae, metal horns, shells and solid plumes. Evaluate the Queen’s exposed face separately. |
| Griffens and King of Spades | Compare front, profile and three-quarter views. Keep the original art beside any generated clarification. Griffens uses a shared beaked chassis and a distinct gold crown. The King’s tall S horns and shorter ear pair need separate curves. |

## Face, neck, nose and mouth

Inspect the skin alone. Eyelid strips and a separate mouth line can make an ordinary horizontal loft look looped. Vicky and Silver already have native loops. Nine studio heads had latitude rows over the eye and mouth landmarks.

On a regular loft, identify the existing grid from connectivity. Keep the outer patch boundary and form nested rounded rings around each eye and the mouth. Match the perimeter sample count, fill the central surface, remove unused interior vertices and interpolate UVs, normals, weights and every morph delta. Validate that each ring edge has two incident faces. Keep the interior skin intact for layered eyes and lip strokes. True apertures, a mouth bag and teeth require separate modeling.

Check the throat taper in true profile and in a crouch. Match the jaw, nose tip, lip break and chin to the character’s own profile. Move the separate nose and lip surfaces with the skin. Protect the original lashes and brows. Compare neutral and expression views, check winding and area at intermediate weights, then check combined expressions separately if used.

A clean result applies to the named mesh pairs and sampled actions. It does not establish continuous clearance, self-collision, mixed outfits, other frame rates or networked gameplay.
