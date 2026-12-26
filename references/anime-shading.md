# Anime shading that stays cheap

Study and test, 26 Dec 2026. Goal: better anime shading **and** fewer shader calculations. Test shader and bench: `scripts/15_head_shape/` (`toon_actor.gdshader`, `bench.gd`).

## What costs

- In Godot `light()` runs **for every pixel, once per lamp** in reach. Anything there is paid again for each street lamp. Work that does not depend on the lamp belongs in `fragment()`, handed over by a `varying`.
- One shader for everything makes every fighter carry the city's code. The example game's shared toon shader (19 KB) held puddles, seasons, roads and facades. The characters' part was 8 KB.
- The ink hull draws every mesh a second time. Merging meshes and dropping the hull far away saves more than trimming its few lines.
- `unshaded` skips lighting altogether: eyes, mouth line, ink lines, glass.

## Test: a shader for characters only

Same uniform names. City code out, paint tint and gloss worked out once per pixel, lamps reduced to one soft band with its fill. The sun or moon keeps bands, highlight and rim.

| Scarlet close up, software renderer | toon | toon_actor |
|---|---|---|
| sun only | 51.2 ms | 48.9 ms |
| sun and 4 lamps | 69.6 ms | 58.4 ms |
| sun and 8 lamps | 87.6 ms | 67.2 ms |

- A lamp costs half. Three fighters in view: 163 to 137 ms with 8 lamps.
- **Read these as proportions.** They come from a processor drawing the picture, in the Compatibility renderer. No graphics card, no Forward+, no phone was measured.
- Picture: 0.3 % of the figure differs by more than 8 of 255 with the sun alone, 6.5 % with 8 lamps. The difference is small lamp highlights on the suit that are gone.
- To install: give it to characters only, cover the double-sided, sheer and mapped variants too, then run your own frame test and look at day, night and storm.

## Put the look in the data, not in the shader

Each of these is worked out once in Blender and costs nothing or next to nothing per frame:

1. **Face shade from edited normals** ([face shade](leon-sheets-plates-shade.md)): a calm face without a face map or extra textures.
2. **Shade bias in vertex colour:** a point under the jaw or inside a collar turns dark sooner. One number added to `dot(normal, light)`. Replaces cast shadows on the figure. Not built here yet.
3. **Shade colour with its own hue**, not a darker base: skin toward red, white armour toward blue-violet, black toward navy. Put it in a second swatch or tint, never grey.
4. **Drawn lines as geometry or swatches** ([two-am-build](two-am-build.md)), so no line texture is needed.
5. **Hair shine baked by place** in a second hue, few broad pieces with a clean edge.
6. **Line width in vertex colour alpha**: thin at lips and lids, thick at the outline.

## Cloth lines by the Guilty Gear method (`gg_weights.py`, `cel_outline_cloth.gdshader`)

The hull stays, but **every point of the cloth says how wide its line is and how far it steps back.** Tested on Cyber Agent's coat, standing, sprint, sword and crouch, in a small test scene with the game's toon shader. Not tested: the game itself, springs, Forward+, phones, far-away versions.

| Place on the cloth | Width (UV2.x: 0 none, .5 normal, 1 double) | Step back (UV2.y) |
|---|---|---|
| plain cloth | .50 | 0 |
| fold ridge | up to .70 | 0 |
| fold floor | down to .10 | up to .6, or the line floats in front of the dent |
| lining | .12 | 1, or its black hull breaks through where the sheet twists |
| rim of a sleeve or glove opening | 0 on the inner side | 1 |
| hem, front edge, collar edge | .62 | -1 to -4: the line also goes out of the sheet |
| hidden joint, such as a skirt tucked under a coat top | **0** | 0 |

- A joint without the 0 draws a black belt across the coat in every sprint. That was the worst line on today's coat.
- A sheet's hem has no line by itself: hull points move along the normal, and at a hem that is still the flat of the cloth. Send **both** sides of the edge outward. If only the outer side moves, the strip turns over and is culled.
- Godot keeps TANGENT only at a right angle to NORMAL. A free second normal is bent without a warning. Store the level direction round the cloth there and the outward side as the number -1 to -4 (along cross(NORMAL, TANGENT), against it, along TANGENT, against it).
- **Inner fold lines are geometry**: tapered strips 5.6 mm wide at the hem and 0 at the top, 1.1 mm above the cloth, with the cloth's own weights (`strips()`). Eight on a long coat: uneven lengths, spacing and bends, a third of them short. Colour: the cloth's own hue, very dark, not black. 224 triangles.
- Cut widths also thin the line toward the waist and make it heavier at the hem.
- A mesh without UV2 gets no line at all from this shader. Use it only on parts that carry the numbers.
- Judge with old and new from behind in a sprint, then a crouch, then ten metres away.

## Face shadow map (`facemap.py`, `face_uv.py`, `face_head.gd`, `toon_face_part.txt`)

After 2AM's "How to Get Perfect 3D Shadows". Tested on Scarlet, Silver, Cyber Agent, Solia and Mike in a small scene with the game's toon shader, in Forward+ and Mobile on a software driver. No graphics card or phone measured.

**The frames, light walking from behind to the front** (degrees between face and light)

| Frame | Degrees | Lit |
|---|---|---|
| a, b, c | 150, 125, 104 | a strip on the light's side that grows inward, plus a small diamond on the near side of the nose |
| d | 80 | exactly half, plus the light triangle under the far eye |
| e | 66 | the light runs over the nose bridge into the triangle |
| e1, e2 | 56, 48 | triangle widens to the cheek, then only the far edge stays dark; diamond of shade on the far side of the nose |
| f, g, h | 38, 23, 9 | shade leaves the far cheek; the nose diamond shrinks and stays |

- Extra frames c2 (91), e1 and e2 are ours. Without them the blend bulges beside the nose and under the eye. Light that has come never goes again from one frame to the next.
- Blend by distance to the nearest edge of the frame before and after, stored as (cos + 1) / 2, so the shader needs no arc functions. One 512 picture: R for light on one side, G mirrored.
- **One map for every face.** Each face's nose, mouth, eye middle, brows, chin and eye corners are laid on the same spots of the map (second UV set, by angle round the head and height). A new face needs only `face_uv.py`.
- Under the jaw: bottom strip of the map, never lit. Ears are not handled yet (2AM keeps them dark).
- **The head's rotation** comes from a node that sets one quaternion as an instance parameter each frame; materials stay shared. Not through TANGENT: Godot 4.7.2's Compatibility renderer hands a wrong tangent to skinned meshes.
- **Cast shadows ruin the map**: fringe and nose draw blotches over it. Write `LIGHT_VERTEX` with one point 42 cm before the head toward the sun. A wall or roof then darkens the face as a whole. Works in Forward+ and Mobile, **not in Compatibility**.
- **Only the sun or moon draws shapes.** Lamps get a wide soft ramp from the normals; three lights that each cut the map gave a patchwork.
- Shade colour .80 .47 .44 on skin: warm pink, not grey. Lit side one flat tone.
- Expressions keep the map in place, because it is tied to the skin points. No face rim light where the map is on.

### Hard painted shades on top (tested on Leon, Silver, Mike)

- Shadow edge one pixel wide at every distance: soften the step by `fwidth` of the map value (`face_w`). A fixed width blurs close up and flickers far away. Tested on 14 faces.

- One 1024 map per character. R and G as before; **B = always in shade**, whatever the light: under the jaw, neck, bowl of the ear, under the lip, hollow under the inner brow when the drawing has it. Shader: `lit *= smoothstep(.44, .56, map.b)` for the key light, a soft factor for lamps.
- Draw those shapes from the drawing's pixels through the same map coordinates. Lowest fifth of the map: the neck, with its own angle and height, holding the V of the jaw's shadow.
- Give face and neck their own copies of the points along the jaw edge (same normals), so the shade ends exactly on the edge.
- `face_soft` .007 at 8 bits. At .004 the edge shows stairs.
- The lid's shade on the eye white is a hard shape in the eye picture, following the lid curve.
- No shade from the fringe: 2AM paints none.

## Hair shine and shade that react (2AM on Wuthering Waves, read and seen, not built here)

- Directions from one smooth shape round the whole hair, long hair included. Then two painted maps push single strands: light lingers here, shade lingers there. Strength only **.01-.05** added to the light value, strokes placed between the strands already in the colour texture, shade at roots and middle.
- Shine ring: normal in camera space, so it moves with the view and fades at the crown. A second UV set exists only to line the ring up across the strands. A mask cuts it off above and below; thin straight strokes break it up. In shade keep it dim, not gone.
- Here the ring is baked by place instead: no extra UV set or map. The strand maps would be one number per point (vertex colour) on our hair.

## Rules

- **One key light decides the bands.** Lamps only tint. Eight lamps that each cut their own band make a patchy figure.
- Two tones, and a third only for large smooth forms. More bands read as plastic.
- Keep the edge soft by a fixed width when the look is soft anyway. With `storybook` at 1 the measured width is thrown away, so `fwidth` is wasted there.
- No rim, highlight or specular on faces.
- A new effect must say where it runs: once in Blender, per point, per pixel, or per pixel and lamp. Take the first that works.
- Judge a change with two pictures from the same camera and a difference in numbers, then in the game.

Sources: Godot docs on [spatial shaders](https://docs.godotengine.org/en/4.4/tutorials/shaders/shader_reference/spatial_shader.html); [godotlearning.com](https://godotlearning.com/shaders/toon-shader) on the cost of `light()`; [threejsresources.com](https://threejsresources.com/guides/toon-shading-outlines) on hull cost; [taotamago.com](https://www.taotamago.com/en/blog/unity-shader-3-thin-film-interference) on line width in vertex colour; GDC 2015 on Guilty Gear Xrd.
