# Episode 05: Doctor Doom Hand-Tracking AR 🟢🖐️🌀
## Real-Time MediaPipe 2-Hand Gesture Recognition & Perspective-Warped Neon Portal

A real-time computer-vision AR application built in Python using OpenCV and MediaPipe Hands. Tracks both hands from a live webcam feed and maps three distinct hand gestures to Doctor Doom sorcery and portal effects:

1. **Closed Fists:** Clean unoccluded webcam feed.
2. **Open Palms:** Spawns glowing neon-green concentric eldritch runic mandalas locked to each palm center, dynamically scaling with hand distance and counter-rotating in real time.
3. **Two-Hand Opposing L-Frame Gesture:** Opens a glowing neon-green rectangular portal between the user's hands that stretches, widens, and tilts smoothly with fingertip span and angle, rendering an animated Doctor Doom gothic throne scene (or custom `--video` clip) inside via perspective warping (`cv2.warpPerspective`).

---

## Requirements & Setup

```bash
pip install opencv-python mediapipe numpy
```

---

## Usage

Run in full laptop screen mode (default):
```bash
cd 05_doom_hand_portal
python doom_hand_tracker.py
```

Optional flags:
```bash
# Run in windowed mode
python doom_hand_tracker.py --windowed

# Use a custom Doctor Doom video file inside the hand portal
python doom_hand_tracker.py --video path/to/doom_clip.mp4

# Specify a different webcam index
python doom_hand_tracker.py --camera 1
```

### Controls
| Key | Action |
| :--- | :--- |
| **`[F]`** | Toggle Fullscreen / Windowed |
| **`[D]`** | Toggle MediaPipe hand landmark debug skeleton |
| **`[Q]`** / **`[ESC]`** | Exit |
