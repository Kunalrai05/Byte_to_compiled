"""
Procedural Neon-Green Eldritch Mandala & Rectangular Portal Renderer
for Episode 05: Doctor Doom Hand-Tracking AR.
"""

import math
import os
import cv2
import numpy as np


def create_eldritch_mandala(size=512):
    """
    Pre-render a high-resolution glowing neon-green Doctor Doom / Doctor Strange
    concentric runic mandala (BGRA) with soft radial bloom.
    """
    canvas = np.zeros((size, size, 3), dtype=np.float32)
    cx, cy = size // 2, size // 2
    max_r = int(size * 0.44)

    neon_green = (0.30, 1.00, 0.48)  # BGR float
    pale_core = (0.82, 1.00, 0.88)

    # 1. Outer double concentric rings
    cv2.circle(canvas, (cx, cy), max_r, neon_green, 3, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), int(max_r * 0.92), neon_green, 2, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), int(max_r * 0.74), neon_green, 2, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), int(max_r * 0.42), neon_green, 2, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), int(max_r * 0.18), pale_core, 2, cv2.LINE_AA)

    # 2. 48 radial tick marks between outer rings
    for i in range(48):
        ang = (i / 48.0) * 2.0 * math.pi
        r_in = max_r * 0.92
        r_out = max_r * (1.0 if i % 2 == 0 else 0.96)
        p1 = (int(cx + math.cos(ang) * r_in), int(cy + math.sin(ang) * r_in))
        p2 = (int(cx + math.cos(ang) * r_out), int(cy + math.sin(ang) * r_out))
        cv2.line(canvas, p1, p2, neon_green, 2, cv2.LINE_AA)

    # 3. 12-point rune glyphs around middle ring
    for i in range(12):
        ang = (i / 12.0) * 2.0 * math.pi
        r_mid = max_r * 0.83
        px = int(cx + math.cos(ang) * r_mid)
        py = int(cy + math.sin(ang) * r_mid)
        cv2.circle(canvas, (px, py), 6, pale_core, 1, cv2.LINE_AA)
        # Small cross/rune tick
        dx = int(math.cos(ang + math.pi * 0.5) * 8)
        dy = int(math.sin(ang + math.pi * 0.5) * 8)
        cv2.line(canvas, (px - dx, py - dy), (px + dx, py + dy), neon_green, 2, cv2.LINE_AA)

    # 4. Twin 45-degree rotated squares (Octagram)
    for offset_deg in (0.0, 45.0):
        pts = []
        r_sq = max_r * 0.73
        for k in range(4):
            a = math.radians(offset_deg + k * 90.0)
            pts.append([int(cx + math.cos(a) * r_sq), int(cy + math.sin(a) * r_sq)])
        pts_np = np.array(pts, dtype=np.int32).reshape((-1, 1, 2))
        cv2.polylines(canvas, [pts_np], True, neon_green, 2, cv2.LINE_AA)

    # 5. Inner 6-point hexagram star
    for offset_deg in (0.0, 60.0):
        pts = []
        r_tri = max_r * 0.41
        for k in range(3):
            a = math.radians(offset_deg + k * 120.0)
            pts.append([int(cx + math.cos(a) * r_tri), int(cy + math.sin(a) * r_tri)])
        pts_np = np.array(pts, dtype=np.int32).reshape((-1, 1, 2))
        cv2.polylines(canvas, [pts_np], True, pale_core, 2, cv2.LINE_AA)

    # 6. Soft radial bloom + white-green core
    glow_wide = cv2.GaussianBlur(canvas, (35, 35), 11.0)
    glow_tight = cv2.GaussianBlur(canvas, (11, 11), 3.0)
    combined = np.clip(canvas * 0.95 + glow_tight * 0.85 + glow_wide * 0.75, 0.0, 1.0)

    # Add soft central core glow
    yy, xx = np.mgrid[0:size, 0:size]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1.0, max_r)
    core_halo = np.exp(-dist * dist * 14.0)[:, :, None] * np.array([0.55, 1.0, 0.65], dtype=np.float32)
    combined = np.clip(combined + core_halo * 0.65, 0.0, 1.0)

    return (combined * 255.0).astype(np.uint8)


def overlay_mandala(frame, mandala_img, center, radius_px, angle_deg, alpha=1.0):
    """
    Rotate, scale, and additively blend the neon-green mandala onto the webcam frame
    at `center = (x, y)`.
    """
    if alpha <= 0.02 or radius_px < 10:
        return frame

    fh, fw = frame.shape[:2]
    msize = mandala_img.shape[0]
    target_d = max(20, int(radius_px * 2.2))

    # Rotate around center
    M = cv2.getRotationMatrix2D((msize * 0.5, msize * 0.5), angle_deg, target_d / float(msize))
    M[0, 2] += (target_d * 0.5) - (msize * 0.5)
    M[1, 2] += (target_d * 0.5) - (msize * 0.5)
    warped = cv2.warpAffine(mandala_img, M, (target_d, target_d), flags=cv2.INTER_LINEAR)

    # Compute ROI bounds safely
    x0 = int(center[0] - target_d * 0.5)
    y0 = int(center[1] - target_d * 0.5)
    x1 = x0 + target_d
    y1 = y0 + target_d

    rx0, ry0 = max(0, x0), max(0, y0)
    rx1, ry1 = min(fw, x1), min(fh, y1)
    if rx1 <= rx0 or ry1 <= ry0:
        return frame

    wx0, wy0 = rx0 - x0, ry0 - y0
    wx1, wy1 = wx0 + (rx1 - rx0), wy0 + (ry1 - ry0)

    roi = frame[ry0:ry1, rx0:rx1].astype(np.float32)
    patch = warped[wy0:wy1, wx0:wx1].astype(np.float32) * alpha
    # Additive screen-like glow
    blended = np.clip(roi + patch, 0.0, 255.0).astype(np.uint8)
    frame[ry0:ry1, rx0:rx1] = blended
    return frame


class DoomPortalVideoSource:
    """
    Provides frames for the Doctor Doom portal rectangle.
    Auto-loads the trimmed 10-second `doom_portal_clip.mp4` (or custom `--video`),
    
    pre-crops black letterbox bars, and caches frames in RAM for zero-stutter 60 FPS playback.
    """

    def __init__(self, video_path=None):
        self.frames = []
        self.fps = 24.0

        if video_path is None:
            default_clip = os.path.join(os.path.dirname(os.path.abspath(__file__)), "doom_portal_clip.mp4")
            
            if os.path.exists(default_clip):
                video_path = default_clip

        if video_path and os.path.exists(video_path):
            cap = cv2.VideoCapture(video_path)
            if cap.isOpened():
                self.fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
                while True:
                    ret, f = cap.read()
                    if not ret:
                        break
                    # Crop out top/bottom cinemascope black letterbox bars
                    h = f.shape[0]
                    cropped = f[int(h * 0.135):int(h * 0.865), :]
                    self.frames.append(cropped)
                cap.release()

        # Load procedural Doom foreground if available from Episode 04 or local folder
        self.doom_fg = None
        candidates = [
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "doom_foreground.png"),
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "04_doomsday_incursion", "doom_foreground.png"),
        ]
        for path in candidates:
            if os.path.exists(path):
                img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
                if img is not None:
                    self.doom_fg = img
                    break

        # Precompute gothic arch background cache (640x360)
        self.bg_w, self.bg_h = 640, 360
        self.gothic_bg = self._build_gothic_backdrop(self.bg_w, self.bg_h)

    def _build_gothic_backdrop(self, w, h):
        """Dark gothic pillars bathed in eerie emerald-green fog (matching the reel)."""
        bg = np.zeros((h, w, 3), dtype=np.float32)
        yy, xx = np.mgrid[0:h, 0:w]
        nx = (xx / float(w)) * 2.0 - 1.0
        ny = (yy / float(h)) * 2.0 - 1.0

        # Radial emerald fog glow behind throne
        glow = np.exp(-(nx * nx * 2.4 + ny * ny * 1.8))
        bg[:, :, 0] = 6 + glow * 28
        bg[:, :, 1] = 14 + glow * 135
        bg[:, :, 2] = 8 + glow * 45

        # Gothic arched pillars on left & right
        bg_u8 = np.clip(bg, 0, 255).astype(np.uint8)
        for px in (int(w * 0.12), int(w * 0.28), int(w * 0.72), int(w * 0.88)):
            cv2.rectangle(bg_u8, (px - 18, 0), (px + 18, h), (10, 22, 12), -1)
            cv2.line(bg_u8, (px - 18, 0), (px - 18, h), (35, 95, 45), 2)
            cv2.line(bg_u8, (px + 18, 0), (px + 18, h), (35, 95, 45), 2)

        # Throne silhouette behind center
        cv2.rectangle(bg_u8, (w // 2 - 55, int(h * 0.14)), (w // 2 + 55, h), (12, 26, 15), -1)
        cv2.ellipse(bg_u8, (w // 2, int(h * 0.16)), (55, 36), 0, 180, 360, (18, 42, 22), -1)
        return bg_u8

    def get_frame(self, t):
        """Return a BGR image for time t."""
        if self.frames:
            idx = int(t * self.fps) % len(self.frames)
            return self.frames[idx]

        # Fallback procedural animated Doctor Doom on Gothic Emerald Throne
        frame = self.gothic_bg.copy()
        h, w = frame.shape[:2]

        # Pulsing emerald mist waves
        pulse = 0.75 + 0.25 * math.sin(t * 2.6)
        overlay = frame.copy()
        cv2.circle(overlay, (w // 2, int(h * 0.45)), int(w * 0.26), (30, int(180 * pulse), 65), -1)
        overlay = cv2.GaussianBlur(overlay, (75, 75), 25.0)
        frame = cv2.addWeighted(frame, 0.75, overlay, 0.45, 0)

        if self.doom_fg is not None:
            # Crop Doom bust + shoulders cleanly into the gothic portal
            fg_h, fg_w = self.doom_fg.shape[:2]
            crop = self.doom_fg[int(fg_h * 0.06):int(fg_h * 0.78), int(fg_w * 0.24):int(fg_w * 0.76)]
            # Subtle breathing scale
            scale_h = int(h * (0.94 + 0.02 * math.sin(t * 1.8)))
            scale_w = int(scale_h * (crop.shape[1] / float(crop.shape[0])))
            resized = cv2.resize(crop, (scale_w, scale_h), interpolation=cv2.INTER_LINEAR)

            x0 = (w - scale_w) // 2
            y0 = h - scale_h + int(h * 0.04)
            rx0, ry0 = max(0, x0), max(0, y0)
            rx1, ry1 = min(w, x0 + scale_w), min(h, y0 + scale_h)
            if rx1 > rx0 and ry1 > ry0:
                sub = resized[ry0 - y0:ry1 - y0, rx0 - x0:rx1 - x0]
                alpha = (sub[:, :, 3:4].astype(np.float32) / 255.0)
                bgr = sub[:, :, :3].astype(np.float32)
                dst = frame[ry0:ry1, rx0:rx1].astype(np.float32)
                frame[ry0:ry1, rx0:rx1] = np.clip(bgr * alpha + dst * (1.0 - alpha), 0, 255).astype(np.uint8)

            # Subtle soft emerald eye-glow inside the shadowed eye slits
            eye_pulse = 0.65 + 0.35 * math.sin(t * 4.0)
            eye_glow = np.zeros_like(frame)
            for ex in (int(w * 0.486), int(w * 0.514)):
                ey = int(h * 0.405)
                cv2.ellipse(eye_glow, (ex, ey), (6, 2), 0, 0, 360, (120, int(255 * eye_pulse), 150), -1)
            eye_glow = cv2.GaussianBlur(eye_glow, (15, 15), 4.0)
            frame = np.clip(frame.astype(np.float32) + eye_glow.astype(np.float32) * 1.1, 0, 255).astype(np.uint8)

        return frame

    def release(self):
        self.frames.clear()


def draw_neon_portal(frame, corners_4x2, portal_img, alpha=1.0):
    """
    Warp `portal_img` into the rotated/stretched 4-corner quadrilateral `corners_4x2`
    (order: top-left, top-right, bottom-right, bottom-left) and draw a glowing
    neon-green border matching the Instagram Reel.
    """
    if alpha <= 0.02:
        return frame

    fh, fw = frame.shape[:2]
    ph, pw = portal_img.shape[:2]

    src_pts = np.array([[0, 0], [pw - 1, 0], [pw - 1, ph - 1], [0, ph - 1]], dtype=np.float32)
    dst_pts = np.array(corners_4x2, dtype=np.float32)

    M = cv2.getPerspectiveTransform(src_pts, dst_pts)
    warped_portal = cv2.warpPerspective(portal_img, M, (fw, fh), flags=cv2.INTER_LINEAR)

    # Create solid polygon mask for inside of portal
    poly_mask = np.zeros((fh, fw), dtype=np.uint8)
    poly_pts = dst_pts.astype(np.int32).reshape((-1, 1, 2))
    cv2.fillPoly(poly_mask, [poly_pts], 255)

    # Composite warped portal inside the mask
    mask_f = (poly_mask[:, :, None].astype(np.float32) / 255.0) * alpha
    comp = frame.astype(np.float32) * (1.0 - mask_f) + warped_portal.astype(np.float32) * mask_f

    # Draw glowing neon-green rectangular border
    border_layer = np.zeros((fh, fw, 3), dtype=np.float32)
    cv2.polylines(border_layer, [poly_pts], True, (75.0, 255.0, 120.0), 8, cv2.LINE_AA)
    glow = cv2.GaussianBlur(border_layer, (25, 25), 8.0)
    core = np.zeros((fh, fw, 3), dtype=np.float32)
    cv2.polylines(core, [poly_pts], True, (205.0, 255.0, 220.0), 2, cv2.LINE_AA)

    comp = np.clip(comp + (glow * 0.9 + core) * alpha, 0.0, 255.0).astype(np.uint8)
    return comp
