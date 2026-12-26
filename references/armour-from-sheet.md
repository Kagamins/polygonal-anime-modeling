# A whole armoured fighter straight from the turnaround (Jef, 26 Dec 2026)

Tested outside the game: built, rigged and moved in Godot 4.7.2 (Forward+, software driver) with the game's clips. Scripts are in `scripts/15_head_shape/` (names below).

Use it for power armour, robots and anyone made mostly of plates. For cloth and bare bodies use [two-am-build](two-am-build.md).

## The idea: model in the pixels of the drawing

1. One pixel is one unit. x = pixels left of the middle, y = pixels above the ground, z = pixels in front of the spine from the side view. Keep the pose of the drawing, arms out as drawn.
2. Enlarge each part 4-8 times with a numbered pixel grid (`crop.py`) and type corner points off it. Front, side and back points go into the same outline.
3. Lay the render beside the drawing at the same scale after every round (`look.py`, about a second). Correct numbers, not meshes.
4. Only at the end set metres per pixel and move the points into the rest pose of the skeleton.

Read the middle line per view: a sheet is often turned a little (Jef's breastbone lies 5 pixels off the middle of his outline).

## Three building tools (`jk.py`)

| Tool | For | How |
|---|---|---|
| `solid`, `prism`, `rings` | knee caps, buckles, pouches, shoulder blocks, soles, collars | Type corner points and faces. Every hard edge gets a bevel with points of its own, faces keep flat normals. The outline shell stays closed |
| `Loft` + `plate` | breast, back, belly, thigh, shin and arm plates | A table gives left, right, back, front and roundness per height. A plate is an outline in (angle, height) with lift, rim, bevel and wall |
| `tube`, `hose` | under-suit, ribbed joints, cables, fingers | Rings along a loft or a path, ribs as a sine on the radius |

- Bevel only edges sharper than about 10 degrees. Tint the bevel lighter only where the edge is sharper than 25 degrees, or rounded parts get stripes.
- A plate that runs all the way round needs `ring=True`: both ends meet without a rim.
- Walls must reach the under-suit. A wall that stops short shows a see-through gap from above or below. Set it from the difference between the two lofts.
- Fill every opening: suit under the knee notch, a cap in the cuff, a shaft inside the shin.
- One table row too few shows as a flat spot, not as an error. Look at the side view.

## Paint by place (`tex.py`)

- Unwrap with `xatlas`, then ask of every texel where it lies on the body. Panel lines, lights and tones are typed in pixels of the drawing with a view (front, back, side, along the arm, boot). They stay sharp and do not depend on the mesh.
- Left and right share the picture: only one side is unwrapped.
- Colours: the toon shader brightens and reddens. Start 25-30 % darker than the drawing and less red, compare, correct once. Rust drawn as 158/100/66 needed 112/79/50.
- Lights: bright core, dark edge, warm halo on the plate, plus a small emission map.
- Baked shade comes from rays against the body in the pose of the drawing. Halve it on arms and shoulders, or dark patches stay when the arm moves.

## Skeleton with other proportions (`rig_jef.py`)

- Keep every bone's turn at rest from the donor, change only the lengths. Rotations of all clips then work at once.
- For each bone find the turn from rest to the drawing (smallest rotation; hands and feet from two directions). Blend those per point and invert: the points land in the rest pose, and the pose of the drawing comes back exactly.
- **Short or long legs: `Skeleton3D.motion_scale`.** The clips move the hips for 1.11 m. Setting it to about own hip height / 1.11 (Jef .7975) fits every library in the game without touching a clip. Measure the lowest foot in walk, run, idle, crouch and one blow of each weapon (`floor.gd`). It must sit inside a running scene, not in `_init`.
- Compressed animation tracks cannot be edited or removed. Build a new Animation, copy the keys over, compress again.
- A rigid shoulder block shared between upper arm and collar bone (.6 / .4) hangs better than on the arm alone when it is drawn with the arms out. It shrinks a little in high poses.
- Name parts by the wardrobe's number groups from the start: beard and moustache belong to the head (01), not to the hair (02).

## Face with beard and grin (`head_jef.py`)

- Start from the clean head of [face-redo](head-shape.md). Any body with the right expression names can lend its place.
- Resting grin: bake smile and a little open mouth into the rest shape, shorten those two keys, and let stern keys take the grin back.
- Give the grin its own curved row of teeth just behind the lips. The normal teeth leave a dark gap.
- Beard: the skin's own faces inside a curve, cut along it and lifted 2-3 mm, with the skin's expressions. Paint short strokes over the edge into the skin.
- Moustache and soul patch: outlines laid on the skin, moved by the nearest skin points.
- Glasses: one sheet as `mat_lens` (blended, both sides, no outline) and a thin rim. Keep the forehead behind the upper rim.

## Checks

Drawing and model in the same pose, front, side and back; faces from the front, three-quarter, side and back; idle, walk, run, sprint, crouch, a blow, a kick, an aim; both fists. Name what touches: Jef's wide shins do in a calm stand.
