"""
GLSL Shaders for Episode 04: VICTOR VON DOOM (Binary "DOOM" Backdrop + Exact Doom Foreground).

Features:
1. BINARY_DOOM_VERT_SRC / BINARY_DOOM_FRAG_SRC:
   - Fullscreen background pass rendering falling vertical rain streaks on pitch-black storm sky.
   - Colossal "DOOM" typography mask filled with flickering, blinking 0 and 1 binary digits
     that continuously swap (0 <-> 1) and reveal from TOP to BOTTOM in Scene 2.
2. DOOM_FG_VERT_SRC / DOOM_FG_FRAG_SRC:
   - Renders Victor Von Doom's exact high-detail segmented body (emerald cloak, gold clasps/chain,
     outstretched armored gauntlets, pointed hood, iron mask) over the binary "DOOM" backdrop.
   - Scene 1: Bottom-to-top materialization with glowing emerald-silver code scanline frontier.
   - Interval-blinking piercing emerald-green eyes aligned to the exact mask eye slits.
   - Animated vertical rain streaks across the foreground.
"""

BINARY_DOOM_VERT_SRC = """
#version 330 core

in vec2 in_pos;
out vec2 v_uv;

void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""

BINARY_DOOM_FRAG_SRC = """
#version 330 core

in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D u_doom_mask;   // Bold "DOOM" typography mask (R channel)
uniform sampler2D u_glyph_atlas; // Crisp monospace "0" (left half) and "1" (right half)
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_text_reveal;     // 0.0 -> 1.0 (Reveals "DOOM" from TOP to BOTTOM)

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

float rainLayer(vec2 uv, float scale_x, float scale_y, float speed, float seed) {
    vec2 st = vec2(uv.x * scale_x, uv.y * scale_y + u_time * speed);
    vec2 id = floor(st);
    vec2 f = fract(st);
    float rnd = hash12(id + seed);
    if (rnd < 0.70) return 0.0;
    float x_dist = abs(f.x - 0.5 - (rnd - 0.85) * 1.1);
    float streak = smoothstep(0.06, 0.0, x_dist) * smoothstep(0.0, 0.25, f.y) * smoothstep(1.0, 0.35, f.y);
    return streak * (0.25 + 0.75 * fract(rnd * 17.3));
}

void main() {
    float aspect = u_resolution.x / u_resolution.y;
    vec2 centered = (v_uv - 0.5) * vec2(aspect, 1.0);

    // 1. Pitch-black stormy backdrop with subtle emerald center aura
    float center_glow = exp(-dot(centered, centered) * 2.4) * 0.07;
    vec3 col = vec3(0.008, 0.010, 0.012) + vec3(0.02, 0.08, 0.04) * center_glow;

    // 2. Vertical atmospheric rain streaks
    float rain = 0.0;
    rain += rainLayer(v_uv, 95.0 * aspect, 4.5, 2.8, 1.3) * 0.22;
    rain += rainLayer(v_uv, 155.0 * aspect, 6.2, 3.6, 7.9) * 0.15;
    col += vec3(0.62, 0.68, 0.72) * rain;

    // 3. Giant "DOOM" Binary Typography (Reveals TOP -> BOTTOM)
    if (u_text_reveal > 0.001) {
        vec2 mask_uv = v_uv;
        mask_uv.y = (v_uv.y - 0.09) / 0.82;

        if (mask_uv.x >= 0.0 && mask_uv.x <= 1.0 && mask_uv.y >= 0.0 && mask_uv.y <= 1.0) {
            float in_letter = texture(u_doom_mask, mask_uv).r;

            // Top-to-bottom reveal threshold (mask_uv.y = 1.0 is TOP, 0.0 is BOTTOM)
            float reveal_edge = 1.02 - u_text_reveal * 1.05;
            float revealed = smoothstep(reveal_edge - 0.015, reveal_edge + 0.015, mask_uv.y);
            float scan_band = exp(-abs(mask_uv.y - reveal_edge) * 65.0) * step(u_text_reveal, 0.99);

            if (in_letter > 0.22 && revealed > 0.01) {
                // Crisp binary 0 / 1 character grid inside the letters
                vec2 grid_res = vec2(104.0 * max(1.0, aspect * 0.56), 68.0);
                vec2 grid_uv = v_uv * grid_res;
                vec2 cell_id = floor(grid_uv);
                vec2 cell_f  = fract(grid_uv);

                // Dynamic 0 <-> 1 flipping at staggered speeds per cell
                float cell_seed = hash12(cell_id);
                float flip_rate = 2.4 + cell_seed * 4.8;
                float flip_tick = floor(u_time * flip_rate + cell_seed * 20.0);
                float bit_val   = step(0.5, hash12(cell_id + flip_tick * 0.37));

                // Smooth blinking intensity per digit
                float blink_wave = sin(u_time * (4.5 + cell_seed * 6.5) + cell_seed * 31.4);
                float blink = 0.38 + 0.62 * smoothstep(-0.6, 0.9, blink_wave);

                // Sample glyph from atlas: bit_val == 0 -> left half [0, 0.5], bit_val == 1 -> right half [0.5, 1.0]
                vec2 atlas_uv = vec2(cell_f.x * 0.5 + bit_val * 0.5, 1.0 - cell_f.y);
                float glyph = texture(u_glyph_atlas, atlas_uv).r;

                // Subtle emerald-green pulse on fresh 0 <-> 1 flips
                float just_flipped = fract(u_time * flip_rate + cell_seed * 20.0);
                float flash_green = exp(-just_flipped * 6.0) * 0.65;

                vec3 digit_col = mix(vec3(0.86, 0.90, 0.92), vec3(0.18, 1.0, 0.52), flash_green);
                vec3 letter_base = vec3(0.10, 0.12, 0.12) * in_letter;

                vec3 final_letter = letter_base + digit_col * glyph * blink * 1.25;
                final_letter += vec3(0.2, 1.0, 0.55) * scan_band * 1.8;

                col = mix(col, final_letter, revealed * smoothstep(0.15, 0.6, in_letter));
            } else if (in_letter > 0.22 && scan_band > 0.02) {
                col += vec3(0.25, 1.0, 0.55) * scan_band * 1.4 * in_letter;
            }
        }
    }

    fragColor = vec4(col, 1.0);
}
"""

# ==============================================================================
# FOREGROUND EXACT VICTOR VON DOOM SHADER
# ==============================================================================
DOOM_FG_VERT_SRC = """
#version 330 core

in vec2 in_pos;
out vec2 v_uv;

void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""

DOOM_FG_FRAG_SRC = """
#version 330 core

in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D u_doom_fg;     // High-detail RGBA Doom cutout
uniform sampler2D u_glyph_atlas; // Binary 0/1 atlas for materialization edge
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_body_reveal;     // 0.0 -> 1.0 (Bottom-to-top body generation)
uniform float u_eye_blink;       // 0.0 -> 1.0 (Blinking emerald-green eyes)

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

void main() {
    // Aspect-fit Doom foreground (16:9 image) cleanly onto screen
    float screen_aspect = u_resolution.x / u_resolution.y;
    float img_aspect = 1468.0 / 824.0;
    vec2 fg_uv = v_uv;

    if (screen_aspect > img_aspect) {
        float scale = screen_aspect / img_aspect;
        fg_uv.x = (v_uv.x - 0.5) * scale + 0.5;
    } else {
        float scale = img_aspect / screen_aspect;
        fg_uv.y = (v_uv.y - 0.5) * scale + 0.5;
    }

    if (fg_uv.x < 0.0 || fg_uv.x > 1.0 || fg_uv.y < 0.0 || fg_uv.y > 1.0) {
        discard;
    }

    // Subtle heroic breathing motion
    float breath = sin(u_time * 1.4) * 0.0025;
    fg_uv.y -= breath * smoothstep(0.1, 0.8, fg_uv.y);

    vec4 tex = texture(u_doom_fg, fg_uv);
    if (tex.a < 0.05) {
        discard;
    }

    // 1. Scene 1: Bottom-to-Top Materialization (y from 0.0 up to 0.92)
    float reveal_y = mix(-0.04, 0.94, u_body_reveal);
    if (fg_uv.y > reveal_y) {
        discard;
    }

    vec3 col = tex.rgb;

    // 2. Glowing Emerald-Silver Binary/Laser Scanline at the Rising Materialization Edge
    float delta_y = reveal_y - fg_uv.y;
    if (u_body_reveal < 0.99 && delta_y >= 0.0 && delta_y < 0.09) {
        float norm_d = 1.0 - (delta_y / 0.09);
        float scan = pow(norm_d, 2.2);

        // Matrix 0/1 code shimmer right inside the rising frontier
        vec2 grid_uv = fg_uv * vec2(120.0, 68.0);
        vec2 cid = floor(grid_uv);
        vec2 cf  = fract(grid_uv);
        float bit = step(0.5, hash12(cid + floor(u_time * 12.0) * 0.17));
        float glyph = texture(u_glyph_atlas, vec2(cf.x * 0.5 + bit * 0.5, 1.0 - cf.y)).r;

        vec3 glow_col = mix(vec3(0.12, 1.0, 0.48), vec3(0.85, 1.0, 0.92), scan * 0.6);
        col = mix(col, glow_col * (0.8 + 1.4 * glyph), scan * 0.85);
        col += vec3(0.2, 1.0, 0.55) * pow(norm_d, 5.0) * 1.6;
    }

    // 3. Interval-Blinking Emerald-Green Eyes (aligned to exact mask eye slits)
    if (u_eye_blink > 0.01) {
        // Exact eye slit centers in fg_uv space (measured from cutout)
        vec2 left_eye  = vec2(0.491, 0.703);
        vec2 right_eye = vec2(0.529, 0.701);

        // Anisotropic horizontal eye-slit shape (wide in X, narrow in Y)
        vec2 d_l = (fg_uv - left_eye)  * vec2(115.0, 260.0);
        vec2 d_r = (fg_uv - right_eye) * vec2(115.0, 260.0);

        float eye_core = exp(-dot(d_l, d_l)) + exp(-dot(d_r, d_r));
        // Soft wider emerald halo spilling onto the brow and cheekbones
        vec2 h_l = (fg_uv - left_eye)  * vec2(42.0, 75.0);
        vec2 h_r = (fg_uv - right_eye) * vec2(42.0, 75.0);
        float eye_halo = exp(-dot(h_l, h_l)) + exp(-dot(h_r, h_r));

        vec3 emerald_core = vec3(0.45, 1.0, 0.65) * eye_core * 2.4 * u_eye_blink;
        vec3 emerald_glow = vec3(0.06, 0.95, 0.38) * eye_halo * 0.95 * u_eye_blink;
        col += emerald_core + emerald_glow;
    }

    // 4. Subtle animated rain glints falling over Doom's cloak & armor
    float r_st = hash12(vec2(floor(gl_FragCoord.x * 0.45), floor((gl_FragCoord.y + u_time * 420.0) * 0.032)));
    if (r_st > 0.978) {
        col += vec3(0.32, 0.40, 0.38) * 0.28;
    }

    fragColor = vec4(col, tex.a);
}
"""
