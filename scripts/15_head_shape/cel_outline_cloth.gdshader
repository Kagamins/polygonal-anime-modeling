// the line shader that reads them
shader_type spatial;
// The inked hull for cloth, with Guilty Gear's per-point control (after Arc System Works' lecture on toon lines).
// Same line as cel_outline.gdshader, plus two numbers for every point of the mesh:
//   UV2.x  line width: 0 none, 0.5 the normal line, 1 double. Fold floors about 0.1-0.2, so the line lies in the dent and does not float.
//   UV2.y  step back from the camera: 1 = step_back metres. Linings 1: the hull of the inner side can't come through a twisted sheet.
//          -1 .. -4 = a free edge (hem, front edge): the line also goes out of the sheet, or the hem would have none.
//          -1 along cross(NORMAL, TANGENT), -2 against it, -3 along TANGENT, -4 against it. TANGENT = level direction round the cloth, cross(NORMAL, up).
//          Give it to both sides of the edge: if only the outer side moves, that strip flips over and is culled.
//          TANGENT must stand at a right angle to the normal, Godot stores nothing else there. The toon shader has no normal map, so the slot is free.
// A mesh without UV2 has 0,0 and gets no line: only give this shader to parts that carry the numbers.
render_mode cull_front, unshaded, shadows_disabled;
uniform float width = 1.5;                   // pixels on a 720-line picture
uniform float step_back = 0.05;
uniform vec4 ink : source_color = vec4(0.03, 0.02, 0.06, 1.0);
uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform bool use_tex = false;
uniform vec2 uv_scale = vec2(1.0);
uniform vec2 uv_offset = vec2(0.0);
uniform float tint = 0.55;
global uniform float cel_line;
global uniform float storybook;
uniform float line_mul = 1.0;

void vertex() {
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec4 clip = PROJECTION_MATRIX * view;
	vec3 line_normal = NORMAL;
	if (UV2.y < -0.5) {
		vec3 b = cross(NORMAL, TANGENT);
		vec3 out_dir = UV2.y > -1.5 ? b : UV2.y > -2.5 ? -b : UV2.y > -3.5 ? TANGENT : -TANGENT;
		line_normal = NORMAL * 0.45 + out_dir;
	}
	vec3 cn = mat3(PROJECTION_MATRIX) * (MODELVIEW_NORMAL_MATRIX * line_normal);
	vec2 dir = cn.xy * VIEWPORT_SIZE;
	dir = dir / max(length(dir), 1e-5);
	float px = width * 2.0 * UV2.x * line_mul * cel_line * VIEWPORT_SIZE.y / 720.0 * clamp(6.0 / max(clip.w, 0.1), 0.3, 1.3);
	clip.xy += dir * px * 2.0 / VIEWPORT_SIZE * clip.w;
	// only the depth steps back, the place on the screen stays
	vec3 ray = PROJECTION_MATRIX[3][3] > 0.5 ? vec3(0.0, 0.0, -1.0) : normalize(view.xyz);
	vec4 deep = PROJECTION_MATRIX * vec4(view.xyz + ray * step_back * max(UV2.y, 0.0), 1.0);
	clip.z = deep.z / deep.w * clip.w;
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
