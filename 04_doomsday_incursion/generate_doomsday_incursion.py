"""
Episode 04: VICTOR VON DOOM 🟢⚡🎭
Exact Victor Von Doom Sculpture + Binary "DOOM" Matrix Backdrop + Blinking Emerald Eyes.
Built for Byte to Compiled (15.0s Runtime, 60 FPS Full Laptop Screen).

Choreography:
1. Scene 1 (0.0s - 6.0s): Victor Von Doom's body generates slowly from bottom to top with a glowing
   emerald-silver binary code scanline frontier.
2. Scene 2 (6.0s - 10.0s): The colossal word "DOOM" behind him sweeps in from TOP to BOTTOM,
   constructed entirely out of flickering 0 and 1 binary digits that swap (0 <-> 1) and blink.
3. Scene 3 (10.0s - 15.0s): Full sovereign pose amidst falling rain as the binary "DOOM" matrix
   shimmers and Doom's eyes blink with piercing emerald-green light at regular intervals.
"""

import os
import argparse
import math
import numpy as np
import moderngl
import pygame
import cv2
from PIL import Image, ImageDraw, ImageFont

import shaders


def set_uniform(prog, name, val):
    """Safely set a ModernGL uniform value if present in the compiled program."""
    if name in prog:
        if isinstance(val, (bytes, bytearray, memoryview)):
            prog[name].write(val)
        elif isinstance(val, (list, tuple)):
            prog[name].value = tuple(val)
        else:
            prog[name].value = val


def smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / max(1e-6, (edge1 - edge0))))
    return t * t * (3.0 - 2.0 * t)


def _load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def create_doom_mask_texture(ctx, width=1024, height=512):
    """Generate a high-resolution bold 'DOOM' typography mask texture."""
    img = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(img)

    font_candidates = [
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\ariblk.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\seguibl.ttf",
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    font = _load_font(font_candidates, int(height * 0.88))

    text = "DOOM"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    x = (width - tw) * 0.5 - bbox[0]
    y = (height - th) * 0.5 - bbox[1]
    draw.text((x, y), text, fill=255, font=font)

    img = img.transpose(Image.FLIP_TOP_BOTTOM)
    data = np.array(img, dtype=np.uint8).tobytes()
    tex = ctx.texture((width, height), 1, data)
    tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
    tex.repeat_x = False
    tex.repeat_y = False
    return tex


def create_binary_glyph_atlas(ctx, cell_size=64):
    """Generate a crisp 2-glyph texture atlas: '0' (left half) and '1' (right half)."""
    w, h = cell_size * 2, cell_size
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)

    font_candidates = [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\courbd.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ]
    font = _load_font(font_candidates, int(cell_size * 0.82))

    for idx, ch in enumerate(["0", "1"]):
        bbox = draw.textbbox((0, 0), ch, font=font)
        cw = bbox[2] - bbox[0]
        ch_h = bbox[3] - bbox[1]
        cx = idx * cell_size + (cell_size - cw) * 0.5 - bbox[0]
        cy = (cell_size - ch_h) * 0.5 - bbox[1]
        draw.text((cx, cy), ch, fill=255, font=font)

    data = np.array(img, dtype=np.uint8).tobytes()
    tex = ctx.texture((w, h), 1, data)
    tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
    tex.repeat_x = False
    tex.repeat_y = False
    return tex


def load_doom_foreground_texture(ctx):
    """Load the high-detail segmented Victor Von Doom RGBA foreground texture."""
    fg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "doom_foreground.png")
    bgra = cv2.imread(fg_path, cv2.IMREAD_UNCHANGED)
    if bgra is None:
        raise FileNotFoundError(f"Missing {fg_path}. Run prepare_doom_cutout.py first.")
    rgba = cv2.cvtColor(bgra, cv2.COLOR_BGRA2RGBA)
    rgba = np.flipud(rgba)
    h, w = rgba.shape[:2]
    tex = ctx.texture((w, h), 4, rgba.tobytes())
    tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
    tex.repeat_x = False
    tex.repeat_y = False
    return tex


class VictorVonDoomEngine:
    def __init__(self, width=1536, height=864, fullscreen=True, is_headless=False):
        self.width = width
        self.height = height
        self.fullscreen = fullscreen
        self.is_headless = is_headless
        self.total_duration = 15.0

        self.is_paused = False
        self.sim_time = 0.0
        self.playback_speed = 1.0

        if not self.is_headless:
            self._init_window()
            self._init_gl()
            self._init_geometry()

    def _init_window(self):
        pygame.init()
        pygame.display.set_caption("Episode 04: VICTOR VON DOOM // Binary Matrix 60 FPS")

        info = pygame.display.Info()
        self.desktop_w = info.current_w
        self.desktop_h = info.current_h

        if self.fullscreen:
            self.width = self.desktop_w
            self.height = self.desktop_h
            flags = pygame.OPENGL | pygame.DOUBLEBUF | pygame.FULLSCREEN
        else:
            flags = pygame.OPENGL | pygame.DOUBLEBUF

        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
        pygame.display.gl_set_attribute(pygame.GL_DOUBLEBUFFER, 1)

        self.screen = pygame.display.set_mode((self.width, self.height), flags)

    def _init_gl(self):
        if not self.is_headless:
            self.ctx = moderngl.create_context()
        else:
            self.ctx = moderngl.create_context(standalone=True)

        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)

        self.bg_prog = self.ctx.program(
            vertex_shader=shaders.BINARY_DOOM_VERT_SRC,
            fragment_shader=shaders.BINARY_DOOM_FRAG_SRC,
        )
        self.fg_prog = self.ctx.program(
            vertex_shader=shaders.DOOM_FG_VERT_SRC,
            fragment_shader=shaders.DOOM_FG_FRAG_SRC,
        )

        self.doom_mask_tex = create_doom_mask_texture(self.ctx)
        self.glyph_atlas_tex = create_binary_glyph_atlas(self.ctx)
        self.doom_fg_tex = load_doom_foreground_texture(self.ctx)

    def _init_geometry(self):
        quad_data = np.array([
            -1.0, -1.0,
             1.0, -1.0,
            -1.0,  1.0,
            -1.0,  1.0,
             1.0, -1.0,
             1.0,  1.0,
        ], dtype=np.float32)
        self.quad_vbo = self.ctx.buffer(quad_data.tobytes())
        self.bg_vao = self.ctx.simple_vertex_array(self.bg_prog, self.quad_vbo, 'in_pos')
        self.fg_vao = self.ctx.simple_vertex_array(self.fg_prog, self.quad_vbo, 'in_pos')

    def get_timeline_state(self, t):
        """
        Scene 1 (0.0s - 6.0s): Doom body generates slowly from bottom to top.
        Scene 2 (6.0s - 10.0s): Giant binary "DOOM" appears behind him from top to bottom.
        Scene 3 (10.0s - 15.0s): Binary 0/1 flips & blinks + Doom's eyes blink green at intervals.
        """
        body_reveal = smoothstep(0.0, 6.0, t)
        text_reveal = smoothstep(6.0, 10.0, t)

        # Interval-blinking emerald-green eyes once head is revealed (t > 5.0s)
        eye_blink = 0.0
        if t > 5.0:
            blink_times = [5.4, 7.3, 9.2, 11.1, 13.0, 14.3]
            for bt in blink_times:
                dt = t - bt
                if 0.0 <= dt < 0.90:
                    eye_blink += smoothstep(0.0, 0.08, dt) * math.exp(-3.4 * max(0.0, dt - 0.08))
            eye_blink = min(1.0, eye_blink)

        return {
            'body_reveal': body_reveal,
            'text_reveal': text_reveal,
            'eye_blink': eye_blink,
        }

    def render_scene(self, sim_t, width, height, target_fbo=None):
        if target_fbo:
            target_fbo.use()
        else:
            self.ctx.screen.use()

        self.ctx.viewport = (0, 0, width, height)
        self.ctx.clear(0.0, 0.0, 0.0, 1.0)

        state = self.get_timeline_state(sim_t)

        # Pass 1: Binary "DOOM" Backdrop & Rain
        self.doom_mask_tex.use(location=0)
        self.glyph_atlas_tex.use(location=1)
        set_uniform(self.bg_prog, 'u_doom_mask', 0)
        set_uniform(self.bg_prog, 'u_glyph_atlas', 1)
        set_uniform(self.bg_prog, 'u_resolution', (float(width), float(height)))
        set_uniform(self.bg_prog, 'u_time', float(sim_t))
        set_uniform(self.bg_prog, 'u_text_reveal', float(state['text_reveal']))
        self.bg_vao.render()

        # Pass 2: Exact Victor Von Doom Foreground (Alpha Blended)
        self.doom_fg_tex.use(location=2)
        self.glyph_atlas_tex.use(location=1)
        set_uniform(self.fg_prog, 'u_doom_fg', 2)
        set_uniform(self.fg_prog, 'u_glyph_atlas', 1)
        set_uniform(self.fg_prog, 'u_resolution', (float(width), float(height)))
        set_uniform(self.fg_prog, 'u_time', float(sim_t))
        set_uniform(self.fg_prog, 'u_body_reveal', float(state['body_reveal']))
        set_uniform(self.fg_prog, 'u_eye_blink', float(state['eye_blink']))
        self.fg_vao.render()

    def run_interactive(self):
        clock = pygame.time.Clock()
        running = True
        last_ticks = pygame.time.get_ticks()

        print("\n" + "=" * 70)
        print("  EPISODE 04: VICTOR VON DOOM // BINARY MATRIX 60 FPS")
        print("  Running at 60 FPS Fullscreen (1536x864 native laptop resolution)")
        print("=" * 70)
        print("  Controls:")
        print("    [SPACE]       : Pause / Resume simulation")
        print("    [R]           : Replay from 0.0s")
        print("    [[] / []]     : Adjust playback speed (0.2x to 3.0x)")
        print("    [F]           : Toggle Fullscreen / Windowed")
        print("    [ESC / Q]     : Exit")
        print("=" * 70 + "\n")

        while running:
            current_ticks = pygame.time.get_ticks()
            dt = (current_ticks - last_ticks) / 1000.0
            last_ticks = current_ticks
            dt = min(dt, 0.1)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_q):
                        running = False
                    elif event.key == pygame.K_SPACE:
                        self.is_paused = not self.is_paused
                    elif event.key == pygame.K_r:
                        self.sim_time = 0.0
                    elif event.key == pygame.K_LEFTBRACKET:
                        self.playback_speed = max(0.2, self.playback_speed - 0.2)
                    elif event.key == pygame.K_RIGHTBRACKET:
                        self.playback_speed = min(3.0, self.playback_speed + 0.2)
                    elif event.key == pygame.K_f:
                        self.fullscreen = not self.fullscreen
                        pygame.display.quit()
                        self._init_window()
                        self._init_gl()
                        self._init_geometry()

            if not self.is_paused:
                self.sim_time += dt * self.playback_speed
                if self.sim_time > self.total_duration:
                    # Keep time advancing past 15s so binary 0/1 & rain keep animating smoothly
                    # while body & DOOM remain fully revealed
                    pass

            self.render_scene(self.sim_time, self.width, self.height)
            pygame.display.flip()
            clock.tick(60)

        pygame.quit()


def main():
    parser = argparse.ArgumentParser(description="Episode 04: Victor Von Doom")
    parser.add_argument("--windowed", action="store_true", help="Launch in windowed mode instead of fullscreen")
    args = parser.parse_args()

    fullscreen = not args.windowed
    engine = VictorVonDoomEngine(fullscreen=fullscreen, is_headless=False)
    engine.run_interactive()


if __name__ == "__main__":
    main()
