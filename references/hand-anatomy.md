# Hands: anatomy, checks and repairs

Tested on Scarlet (24 Dec 2026) and on 66 game bodies (25 Dec 2026), Godot 4.7.2.

## Numbers to model from

| Measure | Value |
|---|---|
| Hand length | .11 of body height. This game's thick handles suit .12-.14 |
| Breadth at the knuckles | .45 of hand length |
| Wrist width | .66 of hand breadth |
| Wrist to middle knuckle | about .41 of hand length (.47 on armoured gloves) |
| Finger bones, first / middle / last (cm) | index 4.9 / 2.7 / 2.4, middle 5.3 / 3.1 / 2.5, ring 4.8 / 3.2 / 2.5, little 4.0 / 2.5 / 2.3 |
| Girth | 12 % thinner at the middle bone, 8 % more at the last |

Sources: PMC9225906, PMC5702813, PMC10308009, PMC3609902.

- The middle finger lies in line with the forearm. The knuckles form an arc, the little finger furthest back.
- The thumb starts at the wrist, a little to the palm side. The web reaches half way to the first joint.
- Closed fingers lie side by side. From the front, let the first bones lean toward the thumb by about 0 / 2 / 5 / 9 degrees (index to little finger).

## What to look at

1. **The fist, not the open hand.** Most clips hold one closed hand all the time. A hand can be perfect open and broken closed.
2. Four views with a colour per finger: palm, side, front, back. Left and right.
3. Sample the clips by writing the tracks onto the bones (`poses.gd`). `AnimationPlayer.seek` in a headless script left the rest pose, so every fist looked open.
4. Print for each finger bone how far its piece of mesh lies from it. More than .13 of the palm length is a fault.
5. Compare the bone names with the names in the clips. A finger called `I0.L` or `pinky0.L` gets no track and never moves.
6. Measure the grips before and after with your game's own grip test: 414 weapon holds stayed the same or became slightly better.

## Faults found in the cast

| Fault | Seen as | Repair |
|---|---|---|
| Palm beside the forearm line (Silver, 25 degrees) | crooked wrist | bend the palm back, move the finger bones with it |
| Little finger weighted to the ring finger's bones (13 bodies) | two fingers twisted into one lump | split by the mesh pieces, give it its own three bones, name them `pinky_01_l`... |
| Finger bones with names that no clip knows (Maverick) | fingers stay straight in every pose | rename, set the usual rest turns |
| Whole hand mesh 50 mm beside its bones (Revenant, Harlequin) | fingers go through the hand or fold backwards | fit the mesh onto the bones by one move, turn and scale |
| Bones beside the finger joints, modelled closed (Joker, Corvus) | open hand fans, tips bend | read joints from the axes of the finger pieces, lay them on the usual rest hand |
| Clips lean ring and little finger 25-35 degrees over their neighbours (nearly all) | untidy fist | turn the rest of those bones (below) |

## Moving a hand without touching the clips

- The clips key **rotations only** on fingers. Finger roots and bone lengths may move in the rest pose, with new binds: `bind = inverse(new rest) * mesh space`.
- Sliding only the mesh does not work: fingertips came through the back of the hand.
- Carry each point by its own weights: finger bones move, turn and stretch their part; the palm gets one smooth map from wrist to knuckles.
- **Straighten the closed fingers:** the clip gives the bone's turn, so the picture depends on how the mesh sits in the bone. With G the bone's turn in the fist and Q the wanted small turn, use `new rest = rest * transpose(transpose(G) * Q * G)`. The open hand stays as it was, every clip gets the tidier fist.
- Use the knuckle row that the clips expect, not the one of the crooked hand: Joker's was turned 29 degrees.
- Edit the raw vertex and skin bytes of the surface (`_surfaces`), keep counts and indices. Then materials, wardrobe slots and far-away versions stay valid.
- Some fighters show an open free hand beside a pistol. Look at that one too.

Left alone on purpose: three-fingered claws, clamps, rigid tool hands, and gloves that are large because the armour is.

Scripts: `scripts/14_hands/` (`doit.sh` runs the order).
