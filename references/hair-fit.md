# Front and side hair fitting

Use this pass on an existing character whose hairstyle already has depth. For building new locks, see the curve and sheet examples in `scripts/07_hair`. Use [eye-depth](eye-depth.md) to inspect the lash and brow geometry beneath the fringe.

## Establish the target

1. Check the playable ID, source rig and approved design. A shared chassis, a portrait, an archive model and a turnaround can describe different versions. Record which image sets the crown, fringe and length. Mark unknown angles as inferred.
2. Compare a true front and a true side in the same facing direction as the art. Use an orthographic camera. Hold the framing, pose and lighting fixed between the two exports. Leave a margin above the tallest tip and below the longest strand. Use a close second view where the full length makes the fringe small.
3. Use the eye line, chin, ear center, headband and collar as landmarks. Check the part, the tip relative to the nose bridge, the gaps over each lash, the cheek points, the outer fan and the lowest nape tip. In profile, inspect the gap to the forehead, the crest lean, the arc behind the ear and the turn at the bottom.
4. Inspect the head without the coat and wings, then restore them. Also render the hair alone. A gap in that silhouette can be hidden by the skull. A bob that looks clean beside the collar can cover the mouth in profile. Check both the face and the isolated mesh.

## Edit and prove the change

- Read the source construction and material assignment. Named pieces can describe body locations. Joker’s Nape is a neck sleeve. Queen of Hearts’ Obsidian is a helmet shell.
- Change the crown, bangs, temples and back separately. Anchor the roots. Use a smooth falloff into each tip and stagger the bends. Keep existing face, brow, lash, ear, visor and headset surfaces fixed during hair fitting.
- On a baked mesh, identify whole connected locks including UV seam duplicates. A large displacement across a mirrored seam can split a lock. Transform normals by the inverse transpose of the local deformation gradient, renormalize and refresh bounds. Rebuild tangents and propagate morphs when present. The example pass only handles selected pieces without tangents or morph targets.
- Test for local inversion, collapsed faces, reversed winding and unrelated binary changes. Inspect the dressed and isolated images again. Show the common projected area and the two directional differences in distinct colors. This measures the change between models. It cannot score fidelity to a drawing.
- Inspect three-quarter and rear views, then sample movement. Editing long locks can shift tips away from their spring pivots even with intact weights. Before deployment test head turns, sprint, attack and recovery with the actual spring solver and costume collisions.

## Findings from the 20 playable models

| Character | What guided the edit or decision |
|---|---|
| Mike | The labeled portrait sets the fork and diagonal point. The archived side render helps with the temple length but has different bangs. |
| Jokerina | Narrow the windblown fan from the front while keeping the profile cascade clear of the scarf. |
| Cyber Agent | Keep one brow exposed. Over-tucking the cheek pieces hid the mouth. Restore stepped ends beneath the ear cup and check without the high coat. |
| Silver Cyborg | The full-body turnaround shows more length than the head sheet. Use the first for the waist fan and the second for the split beneath the red jewel. |
| Leon | Separate the central hooks, extend the two framing pieces and turn the lower mantle inward. Inspect it around both pauldrons. |
| Solia | Use two distinct outward tiers. Lift the nape independently of the long points beside the jaw. |
| Vicky | Match the asymmetrical spokes to the lower head studies. Bring the fringe closer to the brow, lean the upper fan back and lift the bottom without moving the band or ear cups. |
| Joker | Preserve the horn silhouette. Raise the offset crest and taper the lower sweep toward the spine. |
| Griffena | The selected open-face image shows ivory hair. The older sealed profile cannot resolve its depth. Check the inferred arc with the wings hidden. |
| Phoenix | Treat the flame as a separate crest. Widen the front fan and rake the tongues back without changing the beak. |
| Corvus | His shorter mane leaves room for the wing roots. Check the side layers without the wings as well. |
| Blonde Hunter | Use the diamond as the fixed root landmark. Sweep the tallest point back and keep the temple darts above the ear hardware. |
| Purple Hunter | Preserve the small opening at the ear and the separate tips over the visor. Moving the entire cap forward closed that opening. |
| Scorpio, Golden Ram, King of Spades, Queen of Hearts, Jack of Clubs, Ace of Diamonds, Griffens | Retain their mechanical shells, horns, antennae and fins. Griffens shares a beaked chassis guide. The open-face Griffena hair does not belong on him. |

Keep the source crops, the script for each mesh edit, one page with all views and a binary comparison of the exports together. A review of standalone animated exports does not cover live springs: check those separately.
