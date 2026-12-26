shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform vec4 flat_col : source_color = vec4(1.0);
uniform bool use_tex = false;
uniform float skin = 0.0;
uniform float glow = 0.0;
uniform float gloss = 0.0;
uniform vec3 key = vec3(-0.45, 0.62, 0.64);
void fragment(){
	vec4 t = use_tex ? texture(paint, UV) : vec4(1.0);
	vec3 c = flat_col.rgb * t.rgb;
	vec3 n = normalize(NORMAL);
	float f = dot(n, normalize(key));
	float w = max(fwidth(f) * 0.8, 0.012);
	float a = 0.66 + 0.24 * smoothstep(0.02 - w, 0.02 + w, f) + 0.13 * smoothstep(0.56 - w, 0.56 + w, f);
	a += 0.05 * f;
	vec3 cool = mix(vec3(0.86, 0.90, 1.06), vec3(1.0), smoothstep(0.6, 0.95, a));
	if (skin > 0.5) { a = 0.86 + 0.15 * smoothstep(-0.12 - w, -0.12 + w, f); cool = mix(vec3(1.0, 0.86, 0.84), vec3(1.0), smoothstep(0.88, 1.0, a)); }
	c *= mix(a, 1.0, glow) * mix(cool, vec3(1.0), glow);
	float s = pow(max(dot(n, normalize(vec3(-0.28, 0.5, 0.82))), 0.0), 40.0);
	c += gloss * smoothstep(0.45, 0.55, s) * 0.16;
	ALBEDO = c;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALPHA = t.a;
}
