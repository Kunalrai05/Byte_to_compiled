"""
Episode 05: Doctor Doom Hand-Tracking AR (Real-Time OpenCV + MediaPipe).
Exact recreation of the viral hand-tracked Doctor Doom portal & eldritch mandalas:
1. Closed Fists -> Clean webcam feed (no overlay).
2. Open Palms -> Glowing neon-green concentric Doctor Strange / Doom runic mandalas
   locked to each palm, scaling and rotating in real time.
3. Opposing L-Shape / Frame Gesture (2 hands) -> Glowing neon-green rectangular portal
   stretches, widens, and tilts between your hands, playing Doctor Doom inside!

Controls:
  [F]     : Toggle Fullscreen / Windowed
  [D]     : Toggle hand landmark debug skeleton
  [Q/ESC] : Quit
"""

import argparse
import math
import time
import cv2
import mediapipe as mp
import numpy as np
import pygame

from doom_mandala import (
    create_eldritch_mandala,
    overlay_mandala,
    DoomPortalVideoSource,
    draw_neon_portal,
)


def _dist(lm_a, lm_b, w, h):
    dx = (lm_a.x - lm_b.x) * w
    dy = (lm_a.y - lm_b.y) * h
    return math.hypot(dx, dy)


def _finger_extended(lms, tip_idx, pip_idx, w, h, ratio=1.10):
    """Rotation-invariant check whether a finger is extended relative to wrist (0)."""
    wrist = lms[0]
    return _dist(lms[tip_idx], wrist, w, h) > _dist(lms[pip_idx], wrist, w, h) * ratio


def _thumb_extended(lms, w, h):
    """Check whether thumb is extended away from pinky MCP (17)."""
    return _dist(lms[4], lms[17], w, h) > _dist(lms[3], lms[17], w, h) * 1.08


def classify_hand_gesture(lms, w, h):
    """
    Classify single hand landmarks into:
    - 'OPEN_PALM': 4 main fingers extended
    - 'L_FRAME'  : index + thumb extended, middle/ring/pinky curled (or <=1 extra finger)
    - 'FIST'     : fingers curled
    """
    idx_ext = _finger_extended(lms, 8, 6, w, h)
    mid_ext = _finger_extended(lms, 12, 10, w, h)
    rng_ext = _finger_extended(lms, 16, 14, w, h)
    pnk_ext = _finger_extended(lms, 20, 18, w, h)
    thm_ext = _thumb_extended(lms, w, h)

    extended_count = int(idx_ext) + int(mid_ext) + int(rng_ext) + int(pnk_ext)

    if extended_count >= 3 and idx_ext and mid_ext:
        return "OPEN_PALM"
    if idx_ext and thm_ext and not mid_ext and not pnk_ext:
        return "L_FRAME"
    if idx_ext and not mid_ext and not rng_ext and not pnk_ext:
        return "L_FRAME"
    return "FIST"


def compute_portal_corners(hand_l, hand_r, w, h):
    """
    Compute the 4 corners (TL, TR, BR, BL) of the rotated/stretched rectangular
    portal spanned between the left and right framing hands.
    """
    # Anchor at index-thumb web midpoint (between landmark 4 and 5) on each hand
    lx = ((hand_l[4].x + hand_l[5].x) * 0.5) * w
    ly = ((hand_l[4].y + hand_l[5].y) * 0.5) * h
    rx = ((hand_r[4].x + hand_r[5].x) * 0.5) * w
    ry = ((hand_r[4].y + hand_r[5].y) * 0.5) * h

    cx, cy = (lx + rx) * 0.5, (ly + ry) * 0.5
    dx, dy = rx - lx, ry - ly
    span = math.hypot(dx, dy)
    if span < 60.0:
        return None

    # Unit vectors along portal width (u) and height (v)
    ux, uy = dx / span, dy / span
    vx, vy = -uy, ux  # perpendicular upward/downward

    half_w = span * 0.44
    # Height adapts dynamically to hand span & finger opening
    l_finger_h = _dist(hand_l[8], hand_l[4], w, h)
    r_finger_h = _dist(hand_r[8], hand_r[4], w, h)
    half_h = max(45.0, min(span * 0.24, max(l_finger_h, r_finger_h) * 0.72))

    tl = [cx - ux * half_w - vx * half_h, cy - uy * half_w - vy * half_h]
    tr = [cx + ux * half_w - vx * half_h, cy + uy * half_w - vy * half_h]
    br = [cx + ux * half_w + vx * half_h, cy + uy * half_w + vy * half_h]
    bl = [cx - ux * half_w + vx * half_h, cy - uy * half_w + vy * half_h]
    return np.array([tl, tr, br, bl], dtype=np.float32)


def main():
    parser = argparse.ArgumentParser(description="Episode 05: Doctor Doom Hand-Tracking AR")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index (default 0)")
    parser.add_argument("--video", type=str, default=None, help="Optional Doctor Doom video path for portal")
    parser.add_argument("--windowed", action="store_true", help="Run in windowed mode instead of fullscreen")
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open webcam index {args.camera}")

    pygame.init()
    pygame.display.set_caption("Doctor Doom Hand-Tracking AR")
    info = pygame.display.Info()
    desktop_w, desktop_h = info.current_w, info.current_h

    fullscreen = not args.windowed
    if fullscreen:
        disp_w, disp_h = desktop_w, desktop_h
        screen = pygame.display.set_mode((disp_w, disp_h), pygame.FULLSCREEN | pygame.DOUBLEBUF)
    else:
        disp_w, disp_h = 1280, 720
        screen = pygame.display.set_mode((disp_w, disp_h), pygame.DOUBLEBUF)

    clock = pygame.time.Clock()

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        model_complexity=1,
        min_detection_confidence=0.65,
        min_tracking_confidence=0.65,
    )

    mandala_tex = create_eldritch_mandala(512)
    portal_source = DoomPortalVideoSource(video_path=args.video)

    show_debug = False
    palm_alphas = [0.0, 0.0]
    portal_alpha = 0.0
    portal_open_t = None
    smooth_corners = None
    t_start = time.time()

    print("\n" + "=" * 65)
    print("  DOCTOR DOOM HAND-TRACKING AR // LIVE WEBCAM")
    print("=" * 65)
    print("  Gestures:")
    print("    - Closed Fists         : Clean feed")
    print("    - Open Palms           : Neon-green eldritch runic mandalas")
    print("    - Two-Hand L-Frame     : Glowing Doctor Doom portal window")
    print("  Controls:")
    print("    [F] Toggle Fullscreen | [D] Debug Landmarks | [Q/ESC] Quit")
    print("=" * 65 + "\n")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            fh, fw = frame.shape[:2]
            t_now = time.time() - t_start

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            hand_list = []
            if results.multi_hand_landmarks:
                for h_lms in results.multi_hand_landmarks:
                    lms = h_lms.landmark
                    gesture = classify_hand_gesture(lms, fw, fh)
                    hand_list.append((h_lms, lms, gesture))
                    if show_debug:
                        mp_draw.draw_landmarks(frame, h_lms, mp_hands.HAND_CONNECTIONS)

            # Check if 2-hand L-Frame portal gesture is active
            portal_active = False
            if len(hand_list) == 2:
                g0, g1 = hand_list[0][2], hand_list[1][2]
                if (g0 == "L_FRAME" and g1 in ("L_FRAME", "FIST")) or (g1 == "L_FRAME" and g0 in ("L_FRAME", "FIST")):
                    # Ensure at least one is L_FRAME and neither is OPEN_PALM; ideally both L_FRAME
                    if g0 == "L_FRAME" and g1 == "L_FRAME":
                        portal_active = True

            # 1. Open-Palm Eldritch Mandalas (when portal is not active)
            for idx in range(2):
                is_open = (not portal_active) and (idx < len(hand_list)) and (hand_list[idx][2] == "OPEN_PALM")
                target_a = 1.0 if is_open else 0.0
                palm_alphas[idx] += (target_a - palm_alphas[idx]) * 0.25

                if is_open and palm_alphas[idx] > 0.03:
                    lms = hand_list[idx][1]
                    cx = ((lms[0].x + lms[9].x) * 0.5) * fw
                    cy = ((lms[0].y + lms[9].y) * 0.5) * fh
                    hand_scale = _dist(lms[0], lms[9], fw, fh)
                    radius_px = max(48.0, hand_scale * 1.45)
                    spin_dir = 1.0 if cx < fw * 0.5 else -1.0
                    angle_deg = t_now * 55.0 * spin_dir
                    frame = overlay_mandala(frame, mandala_tex, (cx, cy), radius_px, angle_deg, alpha=palm_alphas[idx])

            # 2. Two-Hand Rectangular Doctor Doom Portal
            portal_alpha += ((1.0 if portal_active else 0.0) - portal_alpha) * 0.25
            if portal_active:
                if portal_open_t is None:
                    portal_open_t = t_now
                # Sort left-to-right
                h_sorted = sorted(hand_list, key=lambda item: item[1][0].x)
                corners = compute_portal_corners(h_sorted[0][1], h_sorted[1][1], fw, fh)
                if corners is not None:
                    if smooth_corners is None:
                        smooth_corners = corners
                    else:
                        smooth_corners = smooth_corners * 0.65 + corners * 0.35
            elif portal_alpha <= 0.03:
                smooth_corners = None
                portal_open_t = None

            if smooth_corners is not None and portal_alpha > 0.03:
                clip_t = (t_now - portal_open_t) if portal_open_t is not None else 0.0
                portal_img = portal_source.get_frame(clip_t)
                frame = draw_neon_portal(frame, smooth_corners, portal_img, alpha=portal_alpha)

            # Display via Pygame (works cleanly even with headless OpenCV)
            rgb_out = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            if (fw, fh) != (disp_w, disp_h):
                rgb_out = cv2.resize(rgb_out, (disp_w, disp_h), interpolation=cv2.INTER_LINEAR)
            surf = pygame.surfarray.make_surface(np.transpose(rgb_out, (1, 0, 2)))
            screen.blit(surf, (0, 0))
            pygame.display.flip()
            clock.tick(60)

            running = True
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_q, pygame.K_ESCAPE):
                        running = False
                    elif event.key == pygame.K_f:
                        fullscreen = not fullscreen
                        if fullscreen:
                            disp_w, disp_h = desktop_w, desktop_h
                            screen = pygame.display.set_mode((disp_w, disp_h), pygame.FULLSCREEN | pygame.DOUBLEBUF)
                        else:
                            disp_w, disp_h = 1280, 720
                            screen = pygame.display.set_mode((disp_w, disp_h), pygame.DOUBLEBUF)
                    elif event.key == pygame.K_d:
                        show_debug = not show_debug
            if not running:
                break
    finally:
        hands.close()
        cap.release()
        portal_source.release()
        pygame.quit()


if __name__ == "__main__":
    main()
