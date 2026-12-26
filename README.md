# polygonal-anime-modeling

An agent skill for building **anime and cel-shaded 3D characters** in Blender and bringing them into Godot 4: from a turnaround sheet to a rigged, game-ready `.glb`.

It is a set of written methods with numbers, plus more than 200 scripts. It was built up while making the cast of a real game, and most rules carry a note on what they were tested on and what still looked wrong.

![Twelve finished characters in two rows](gallery/lineup.jpg)

## What it covers

- **Bodies**: a named cage placed on the turnaround, joint loops, weights as fields, loop reductions
- **Heads**: face topology types, hand-built cages, a VRoid route, jawline, ears, eyes, expressions
- **Hair**: whorls, welded sheets, branching locks, long hair with bone chains, sheets traced from the drawing
- **Hands**: proportions, fist checks, repairs that keep your clips, armoured hands
- **Outfits**: armour lifted off the body, coats, shoes, plates from a sheet
- **Whole characters from one drawing**: a kit that works in the pixels of the sheet, with two complete examples
- **Shading**: toon shader tests, cloth outlines after the Guilty Gear method, face shadow maps
- **Checks**: exported file audits, stretch over clips, turnarounds, springs and poses in Godot

## Gallery

Characters built with these methods, as they look in the game: real-time toon shader in Godot 4.7, each one standing in its idle clip. Click a picture for full size.

| <a href="gallery/jef.jpg"><img src="gallery/jef.jpg" width="100%" alt="Jef: front, back and head"></a> | <a href="gallery/joe_tire.jpg"><img src="gallery/joe_tire.jpg" width="100%" alt="Joe Tire: front, back and head"></a> | <a href="gallery/leon.jpg"><img src="gallery/leon.jpg" width="100%" alt="Leon: front, back and head"></a> |
|---|---|---|
| <a href="gallery/scarlet.jpg"><img src="gallery/scarlet.jpg" width="100%" alt="Scarlet: front, back and head"></a> | <a href="gallery/vicky.jpg"><img src="gallery/vicky.jpg" width="100%" alt="Vicky: front, back and head"></a> | <a href="gallery/jokerina.jpg"><img src="gallery/jokerina.jpg" width="100%" alt="Jokerina: front, back and head"></a> |
| <a href="gallery/griffena.jpg"><img src="gallery/griffena.jpg" width="100%" alt="Griffena: front, back and head"></a> | <a href="gallery/mike.jpg"><img src="gallery/mike.jpg" width="100%" alt="Mike: front, back and head"></a> | <a href="gallery/blacksmith.jpg"><img src="gallery/blacksmith.jpg" width="100%" alt="Blacksmith: front, back and head"></a> |
| <a href="gallery/innkeeper.jpg"><img src="gallery/innkeeper.jpg" width="100%" alt="Innkeeper: front, back and head"></a> | <a href="gallery/tailor.jpg"><img src="gallery/tailor.jpg" width="100%" alt="Tailor: front, back and head"></a> | <a href="gallery/sensei.jpg"><img src="gallery/sensei.jpg" width="100%" alt="Sensei: front, back and head"></a> |
| <a href="gallery/quartermaster.jpg"><img src="gallery/quartermaster.jpg" width="100%" alt="Quartermaster: front, back and head"></a> | <a href="gallery/riftkeeper.jpg"><img src="gallery/riftkeeper.jpg" width="100%" alt="Riftkeeper: front, back and head"></a> | <a href="gallery/warden.jpg"><img src="gallery/warden.jpg" width="100%" alt="Warden: front, back and head"></a> |

The drawings and models themselves are not in this repository. The characters and these pictures belong to their owner and may not be reused.

## Install

**Claude Code**

```bash
git clone https://github.com/Kagamins/polygonal-anime-modeling ~/.claude/skills/polygonal-anime-modeling
```

**Other agents** that read skill folders: clone it into their skills folder and keep the folder name.

**Claude app**: download the repository as a ZIP and upload it as a skill. If the app refuses it for having too many files, remove script folders you do not need (`05_head_handbuilt` and `15_head_shape` are the largest) and zip it again.

Then ask in plain words:

> Model this character from the attached turnaround.
>
> The hair looks like ropes. Rebuild it as traced sheets.
>
> Check the hands of this .glb in a fist, both sides.

## What is inside

| Path | |
|---|---|
| [`SKILL.md`](SKILL.md) | Start page: workflow, house rules, which file to read for which job |
| [`references/`](references) | The methods, one topic a file |
| [`scripts/`](scripts/README.md) | Blender, Python and Godot scripts with an index and run order |
| [`gallery/`](gallery) | Pictures of finished characters |
| [`CREDITS.md`](CREDITS.md) | Every video, article, paper, dataset and repository studied |
| [`CHANGELOG.md`](CHANGELOG.md) | Versions |
| [`LICENSE`](LICENSE) | MIT, for the text and scripts |

## Requirements

Blender 4.2 or later (tested with 5.3), Python 3.11+, Godot 4.x (tested with 4.7.2).

```bash
pip install -r requirements.txt
```

## Good to know

- **The scripts are templates, not a one-click tool.** They were written for particular characters. Expect to change paths and number tables.
- **No models are included.** Example names (Solia, Silver, Leon, Mike, Jef and others) are the characters the methods were tested on.
- **Known gaps:** two small helpers were never kept. `view.py` is needed by `05_head_handbuilt/pics.py` and by the preview at the end of `cast_cage.py`. `m2.py` (a table of heads to load, like `m1.py`) is needed by `forehead_new.py`, `see.py`, `t1j.py` and the comparison at the end of `face_redo/fit.py` in `15_head_shape`.
- **Respect other people's work.** Study finished models for method and proportion. Do not copy or ship their meshes, and check the licence of every VRM, motion file and texture you use.

## Credits

This skill stands on the teaching of others, above all [2AM](https://www.youtube.com/@2amgoodnight) and [Noggi](https://www.youtube.com/@Noggi_3D). All 60 videos and every other source are in **[CREDITS.md](CREDITS.md)**. If your work is missing or credited wrongly, please open an issue.

## Licence

The text and scripts are under the [MIT licence](LICENSE): use, change and share them, also commercially, as long as you keep the copyright notice.

Not covered: the characters and the pictures in `gallery/`, which stay with their owner and may not be reused, and the works listed in [CREDITS.md](CREDITS.md), which belong to their owners and keep their own licences.
