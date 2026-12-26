# Feminine movement

Tested on seven women of the cast, 24 December 2026. Scripts: `scripts/12_movement/`.

## Why women in a shared cast walk badly
- They play a man's clip library, attacks included. Give each body type its own walk, run and idle.
- A library made before the skeleton changed height sits too low or too high (13 cm in one case).
- Many run clips lean: trunk 14-21 degrees in a run, 34-42 in a sprint, head thrown back in the idle.

## Targets (measured on the [Bandai Namco Research motion dataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset), CC BY-NC 4.0; none of it is included)

| | Feminine | Neutral |
|---|---|---|
| Run, trunk forward | 2-3 degrees | 8 |
| Run, hips roll | 10 | 3 |
| Run, shoulders turn | 26 | 15 |
| Dash, trunk forward | 5 | 36 |

Feet almost on one line, elbows close to the body, weight on one hip when standing.

## `fem_bake.gd`
Takes a clip, carries it onto a body as turns away from the rest pose, then rebuilds posture, hips, shoulders, arms and feet from one table. `fem_bodies.gd` holds each woman's manner. A bake takes a second and writes `<id>_fem.res`; load it only for bodies that have the file.

- Arms take the chest's turn but hardly its tilt. Both limb bones share one hinge axis, or the forearm flips. Clamp the ankle by the toe height, or toes sink.
- Fingers come from the body's own relaxed hand.
- Check: seam under 0.1 degree, feet within 1.5 cm of the floor, slide under 15 cm/s at the clip's own speed.

## 100STYLE
Motion capture by Ian Mason, 100 styles x walk, run, idle, sideways, backwards. **CC BY 4.0: commercial use is fine with credit** ("The 100STYLE Dataset", Ian Mason) and a note that it was changed. Put it in your game's credits when a clip made from it ships.

- Page: ianxmason.com/100style. Single BVH files sit on Google Drive; a Drive connector can fetch them by the ID in the link.
- The actor walks in circles. `ex.py` takes the smoothed heading out frame by frame and ranks stride cycles by how well they close. `out.py` closes the best one and writes a small file that `fem_bake.gd` reads as `"src": "sty:<Style>_FW"`.

| Style | Walk speed | What it gives |
|---|---|---|
| Proud | 1.15 m/s | Upright, long clean stride. **Silver's walk** (hips roll raised to about 8 degrees) |
| Strutting | 0.77 | Leans back, shoulders roll; slow |
| WiggleHips | 0.59 | Hips turn 28 degrees: a joke at full size |
| GracefulArms | 1.07 | Arms held out sideways |

- Its runs are jogs of 1.5-1.9 m/s. The game runs at 3-7 m/s, so runs and sprints still come from the KevDev clips.
