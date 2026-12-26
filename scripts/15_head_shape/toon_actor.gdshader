shader_type spatial;
// toon_actor.gdshader: toon.gdshader for characters, bosses, NPCs and weapons only. Same uniform names, same picture; the city code
// (cut-away, seasons, puddles, road and facade surfaces) is gone and per-lamp work is reduced. Test copy, 26 Dec 2026.
render_mode cull_back, depth_draw_opaque, diffuse_lambert, specular_schlick_ggx;
uniform vec4 albedo : source_color = vec4(1.0);
uniform vec4 emission : source_color = vec4(0.0);
uniform float emission_energy = 0.0;
uniform float metallic = 0.0;
uniform float roughness = 0.5;
uniform float rim = 0.28;
uniform float bands = 2.0;
uniform float rim_hard = 0.0;
uniform float lift = 0.0;
uniform float key_fill = 0.0;
uniform float vivid = 0.7;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform bool use_tex = false;
uniform bool boost_dark_paint = false;
uniform sampler2D emission_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform bool use_emission_tex = false;
uniform bool use_vcol = false;
uniform vec2 uv_scale = vec2(1.0);
uniform vec2 uv_offset = vec2(0.0);
uniform float cutoff = 0.0;
uniform float recolor_lum = 0.0;
uniform float hue_set = -1.0;
uniform float hue_shift = 0.0;
uniform float hue_sat = 1.0;
uniform float skin_guard = 0.0;
uniform vec4 tint_a : source_color = vec4(0.0);
uniform vec4 tint_b : source_color = vec4(0.0);
uniform vec4 shade : source_color = vec4(0.0, 0.0, 0.0, 1.0);
global uniform vec4 hemi_sky;
global uniform vec4 hemi_ground;
global uniform float hemi_amount;
global uniform float rim_light;
global uniform vec4 cel_shade;
uniform vec4 focus : source_color = vec4(0.0);
global uniform float focus_width;
global uniform float storybook;
varying float wny;
varying vec3 l_paint;
varying vec2 l_spec;
varying float l_fr;

void vertex() {
	wny = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	vec4 t = vec4(1.0);
	if (use_tex) {
		t = texture(tex, UV * uv_scale + uv_offset);
		if (cutoff > 0.0 && t.a * albedo.a < cutoff) {
			discard;
		}
	}
	if (hue_set >= 0.0 || hue_shift != 0.0 || hue_sat != 1.0) {
		// v2.72: recolour the painted accents (the saturated texels) of a Tripo mob: a region's hue,
		// a turn of the wheel, or more / less saturation. Greys, blacks and whites keep their tone,
		// so the armour keeps its shading while the scheme changes
		vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
		vec4 p = mix(vec4(t.bg, K.wz), vec4(t.gb, K.xy), step(t.b, t.g));
		vec4 q = mix(vec4(p.xyw, t.r), vec4(t.r, p.yzx), step(p.x, t.r));
		float d = q.x - min(q.w, q.y);
		vec3 hsv = vec3(abs(q.z + (q.w - q.y) / (6.0 * d + 1e-10)), d / (q.x + 1e-10), q.x);
		float m = smoothstep(0.16, 0.38, hsv.y) * smoothstep(0.08, 0.2, hsv.z);
		if (skin_guard > 0.0) {
			float hd = abs(hsv.x - 0.065);
			float skin = (1.0 - smoothstep(0.045, 0.075, hd)) * (1.0 - smoothstep(0.55, 0.66, hsv.y)) * smoothstep(0.28, 0.42, hsv.z);
			m *= 1.0 - skin * skin_guard;
		}
		float h = hue_set >= 0.0 ? hue_set : hsv.x;
		hsv.x = fract(h + hue_shift);
		hsv.y = clamp(hsv.y * hue_sat, 0.0, 1.0);
		vec3 rgb = hsv.z * mix(vec3(1.0), clamp(abs(mod(hsv.x * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0), hsv.y);
		t.rgb = mix(t.rgb, rgb, m);
	}
	if (tint_a.a > 0.0 || tint_b.a > 0.0) {
		// v2.80 · the character creator's per-piece colours (PartMix.set_tint). Skin tones are kept.
		float mx = max(t.r, max(t.g, t.b));
		float mn = min(t.r, min(t.g, t.b));
		float sat = (mx - mn) / (mx + 1e-5);
		float lum = dot(t.rgb, vec3(0.3, 0.59, 0.11));
		vec3 tt = t.rgb;
		float hue_r = step(t.b, t.r) * step(t.b, t.g) * step(t.g, t.r);   // red-orange-yellow (skin lives here)
		float skinish = hue_r * (1.0 - smoothstep(0.5, 0.68, sat)) * smoothstep(0.3, 0.45, mx) * (1.0 - step(0.85, (t.g - t.b) / (t.r - t.b + 1e-5)));
		float m_a = smoothstep(0.18, 0.4, sat) * smoothstep(0.08, 0.2, mx) * (1.0 - skinish) * tint_a.a;
		float ta_mx = max(tint_a.r, max(tint_a.g, tint_a.b));
		vec3 pa = tint_a.rgb / max(ta_mx, 0.05) * mx;
		tt = mix(tt, pa, m_a);
		float m_b = (1.0 - smoothstep(0.1, 0.24, sat)) * smoothstep(0.18, 0.5, lum) * tint_b.a;
		tt = mix(tt, tint_b.rgb * (0.35 + 0.9 * lum), m_b);
		t.rgb = tt;
	}
	vec3 col = albedo.rgb * t.rgb;
	if (use_vcol) {
		col *= COLOR.rgb;
	}
	if (recolor_lum > 0.0) {
		float l = dot(t.rgb, vec3(0.3, 0.59, 0.11)) / recolor_lum;
		col = albedo.rgb * clamp(l, 0.0, 1.6);
	}
	if (boost_dark_paint) {
		float peak = max(col.r, max(col.g, col.b));
		col *= 1.0 + 0.42 * (1.0 - smoothstep(0.08, 0.55, peak));
	}
	float rough_out = roughness;
	float metal_out = metallic;
	ALBEDO = col;
	METALLIC = metal_out;
	ROUGHNESS = rough_out;
	SPECULAR = 0.5;
	float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float f = pow(1.0 - nv, 3.5);
	// the sky above and the street below fill in what the sun doesn't reach
	float up = clamp(wny * 0.5 + 0.5, 0.0, 1.0);
	vec3 hemi = mix(hemi_ground.rgb, hemi_sky.rgb, up) * hemi_amount;
	vec3 glow = emission.rgb * emission_energy;
	if (use_emission_tex) {
		glow *= texture(emission_tex, UV * uv_scale + uv_offset).rgb;
	}
	// the darkest paint leans to the hour's shade colour instead of going to black
	float dark = 1.0 - smoothstep(0.0, 0.35, dot(col, vec3(0.3, 0.59, 0.11)));
	// actors carry a fill of their own that grows as the light goes: at night the cast stays
	// readable against the dark street, the way a cel is painted brighter than its background
	EMISSION = glow + col * f * rim + col * hemi + cel_shade.rgb * (lift * dark) + col * (key_fill * cel_shade.a);
	// the focus rim (anti-aliased like the bands)
	if (focus.a > 0.001) {
		float fr = 1.0 - nv;
		float fw = clamp(fwidth(fr) * 1.2, 0.01, 0.12);
		float edge = smoothstep(1.0 - focus_width - fw, 1.0 - focus_width + fw, fr);
		EMISSION += focus.rgb * focus.a * edge * 1.4;
	}
	// once per pixel here instead of once per lamp in light()
	float peak_c = max(max(col.r, max(col.g, col.b)), 0.02);
	l_paint = mix(vec3(1.0), col / peak_c, vivid) * ((1.0 - metallic * 0.55) / PI);
	float gloss = 1.0 - roughness;
	l_spec = vec2(gloss * gloss * (0.35 + metallic * 0.6), mix(90.0, 24.0, roughness));
	l_fr = 1.0 - nv;
}

void light() {
	float nl = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float w = mix(clamp(fwidth(nl) * 0.8, 0.008, 0.12), 0.16, storybook);
		float att = smoothstep(0.3, 0.6, ATTENUATION);
		float lit = smoothstep(0.1 - w, 0.1 + w, nl);
		float l = lit;
		if (bands > 2.5) {
			l = mix(lit, smoothstep(0.60 - w, 0.60 + w, nl), 0.54);
		}
		l *= att;
		DIFFUSE_LIGHT += l_paint * LIGHT_COLOR * (l + shade.rgb * (0.5 * att * (1.0 - l)));
		if (l_spec.x > 0.002) {
			float s = pow(max(dot(NORMAL, normalize(VIEW + LIGHT)), 0.0), l_spec.y);
			float sw = clamp(fwidth(s), 0.01, 0.2);
			SPECULAR_LIGHT += LIGHT_COLOR / PI * smoothstep(0.5 - sw, 0.5 + sw, s) * l_spec.x * att;
		}
		float back = clamp(dot(LIGHT, -VIEW), 0.0, 1.0);
		float f2 = l_fr * l_fr;
		DIFFUSE_LIGHT += LIGHT_COLOR * smoothstep(0.35, 0.6, f2 * f2 * (0.4 + back)) * rim_light * back * att;
		if (rim_hard > 0.0) {
			float rw = clamp(fwidth(l_fr) * 1.2, 0.01, 0.1);
			float rk = smoothstep(0.7 - rw, 0.7 + rw, l_fr * (0.62 + 0.38 * clamp(nl, 0.0, 1.0)));
			vec3 rimc = mix(LIGHT_COLOR, vec3(1.0, 0.74, 0.48) * max(dot(LIGHT_COLOR, vec3(0.3, 0.59, 0.11)), 0.6), storybook * 0.7);
			SPECULAR_LIGHT += rimc / PI * mix(vec3(1.0), ALBEDO * 2.0, 0.35) * rk * rim_hard * (1.0 + 3.0 * cel_shade.a) * lit * att;
		}
	} else if (ATTENUATION > 0.002) {
		// a lamp: one soft band and its fill, no highlight, no rim. This part runs once for every lamp in reach
		float l = smoothstep(-0.06, 0.26, nl);
		if (bands > 2.5) {
			l = max(l, smoothstep(-0.36, -0.04, nl) * 0.42);
		}
		l *= ATTENUATION;
		DIFFUSE_LIGHT += l_paint * LIGHT_COLOR * (l + shade.rgb * (0.5 * ATTENUATION * (1.0 - l)));
	}
}
