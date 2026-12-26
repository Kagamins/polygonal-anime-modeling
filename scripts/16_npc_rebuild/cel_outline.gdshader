shader_type spatial;
// v2.37 · The inked hull: an actor's second pass. The back faces are pushed outward along the normal
// by a fixed number of pixels (thinning with distance), so every character, boss and weapon wears a
// line of even weight round its silhouette and wherever one part passes in front of another -- the
// lines the depth-jump ink pass cannot draw (an arm across the chest, feet on the ground). The line
// takes a dark tone of the surface's own colour: black armour gets a navy line, skin a brown one.
render_mode cull_front, unshaded, shadows_disabled;
uniform float width = 1.5;                   // pixels on a 720-line picture
uniform vec4 ink : source_color = vec4(0.03, 0.02, 0.06, 1.0);
uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform bool use_tex = false;
uniform vec2 uv_scale = vec2(1.0);
uniform vec2 uv_offset = vec2(0.0);
uniform float tint = 0.55;                   // how much of the surface colour the line carries
global uniform float cel_line;               // 0: lines off (Settings), 1: on
global uniform float storybook;              // v3.17: the lines lean to a dark sepia
// v2.49: the line's weight (FocusFX's copies: heroes and bosses draw heavier)
uniform float line_mul = 1.0;
// 26 Dec: a fine face (materials marked "calm_line", see toon.gd). Where the skin looks at the camera
// its normals barely lean, yet every point was pushed the full width: at the wing of the nose and the
// corner of the mouth neighbours crossed over and left specks of ink at town distance. With calm > 0
// the push grows with the lean, and the hull lies a few millimetres deeper. 0 = as before.
uniform float calm = 0.0;

void vertex() {
	vec4 eye = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	if (calm > 0.0) {
		eye.z -= 0.008;
	}
	vec4 clip = PROJECTION_MATRIX * eye;
	vec3 cn = mat3(PROJECTION_MATRIX) * (MODELVIEW_NORMAL_MATRIX * NORMAL);
	vec2 dir = cn.xy * VIEWPORT_SIZE;
	dir = dir / max(length(dir), 1e-5);
	float px = width * line_mul * cel_line * VIEWPORT_SIZE.y / 720.0 * clamp(6.0 / max(clip.w, 0.1), 0.3, 1.3);
	if (calm > 0.0) {
		px *= smoothstep(calm, calm + 0.35, length(normalize(MODELVIEW_NORMAL_MATRIX * NORMAL).xy));
	}
	clip.xy += dir * px * 2.0 / VIEWPORT_SIZE * clip.w;
	POSITION = clip;
}

void fragment() {
	vec3 c = albedo.rgb;
	if (use_tex) {
		c *= textureLod(tex, UV * uv_scale + uv_offset, 3.0).rgb;
	}
	vec3 ik = mix(ink.rgb, vec3(0.2, 0.11, 0.06), storybook);
	ALBEDO = mix(ik, c * 0.3 + ik, tint * (1.0 - 0.4 * storybook));
}
