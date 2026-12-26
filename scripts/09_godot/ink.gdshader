shader_type spatial;
render_mode cull_front, unshaded, shadows_disabled;
uniform float width = 1.3;
uniform vec4 col : source_color = vec4(0.02, 0.03, 0.07, 1.0);
void vertex(){
	vec4 clip = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	vec3 cn = mat3(PROJECTION_MATRIX) * (MODELVIEW_NORMAL_MATRIX * NORMAL);
	vec2 d = cn.xy * VIEWPORT_SIZE; d /= max(length(d), 1e-5);
	clip.xy += d * width * VIEWPORT_SIZE.y / 1000.0 * 2.0 / VIEWPORT_SIZE * clip.w;
	POSITION = clip;
}
void fragment(){ ALBEDO = col.rgb; }
