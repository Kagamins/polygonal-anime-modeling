# Soft parts with a limit (`soft_jiggle.gd`)

Tested on Silver and Cyber Agent, December 2026. **Adult characters only.**

- Godot's spring bones have no limit and change with the frame rate. At the game's old values the chest stopped after about four frames without a bounce, yet was thrown up to 94 mm in the heavy sword combo.
- `scripts/09_godot/soft_jiggle.gd` treats each part as one damped weight with a soft limit, in steps of 1/120 s: same at 30 and 60 frames a second.

| Part | Bounces a second | Damping | Limit side / up-down / in-out (mm) |
|---|---|---|---|
| Bust | 4.8 | .32 | 8 / 16 / 6 |
| Seat | 6.4 | .42 | 5 / 9 / 5 |
| Hips | 7.6 | .50 | 3 / 5 / 3 |

Sword combo peak now 19 mm, walk 11, standing under 1. `amount` scales everything.

- Bones: `Acc_Bust_1_...`, `Acc_Seat_...`, `Acc_Hip_...` with `_0` and `_tip`, on spine_03 and pelvis. A body without them gets them in the pack step (`bones` in `pack.json`).
- **Switch it on per body.** The skeleton carries the metadata `soft_jiggle`. Let your spring script leave these chains out and attach the node only where it is set, so every other body behaves as before.
- A piece lent to another character swings on the wearer's ordinary springs.
- A modifier is asked twice a frame when a pose changed, the second time with no time passed: keep the last answer then.
