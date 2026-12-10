# Episode 04: VICTOR VON DOOM 🟢⚡🎭
## Real-Time Binary Matrix & Dual-Pass GLSL Compositing Engine

A real-time 60 FPS Python + ModernGL simulation featuring Victor Von Doom's sovereign outstretched-arms silhouette over a dynamic `0101` binary typography backdrop and falling atmospheric rain.

---

## 1. System Architecture & Rendering Pipeline

```
┌────────────────────────────────────────────────────────────────────────┐
│               Dual-Pass GLSL 330 Rendering Pipeline (60 FPS)           │
└────────────────────────────────────────────────────────────────────────┘
                               │
       ┌───────────────────────┴───────────────────────┐
       ▼                                               ▼
┌───────────────────────────────┐     ┌──────────────────────────────────┐
│  Pass 1: Binary "DOOM" & Rain │     │  Pass 2: Victor Von Doom Layer   │
│  - Storm Backdrop + Rain      │     │  - High-Detail RGBA Foreground   │
│  - Bold "DOOM" Typography Mask│     │  - Bottom-to-Top Materialization │
│  - Dynamic 0 <-> 1 Flipping   │     │  - Emerald Binary Scan Frontier  │
│  - Per-Cell Blinking Matrix   │     │  - Interval-Blinking Green Eyes  │
│  - Top-to-Bottom Text Reveal  │     │  - Foreground Rain Streaks       │
└───────────────────────────────┘     └──────────────────────────────────┘
```

---

## 2. Choreographed Timeline

| Phase | Time Window | Visual Behavior |
| :--- | :--- | :--- |
| **Scene 1** | `0.0s -> 6.0s` | Doom's body (`doom_foreground.png`) materializes slowly from bottom to top (`u_body_reveal`), accompanied by a glowing emerald-silver binary code scanline frontier. |
| **Scene 2** | `6.0s -> 10.0s` | The colossal `"DOOM"` backdrop sweeps in from top to bottom (`u_text_reveal`), rendered exclusively with flickering `0` and `1` binary digits. |
| **Scene 3** | `10.0s -> 15.0s+` | Continuous `0 <-> 1` digit swapping, staggered matrix blinking, falling rain streaks, and interval-blinking emerald-green eyes (`u_eye_blink`). |

---

## 3. Controls & Interactive Keybindings

Launch in real-time interactive mode (default `1536x864` borderless fullscreen at 60 FPS):
```bash
python generate_doomsday_incursion.py
```

| Key / Action | Function |
| :--- | :--- |
| **`[SPACE]`** | Pause / Resume simulation timeline |
| **`[R]`** | Replay simulation from $0.0\text{s}$ |
| **`[` / `]`** | Adjust playback speed ($0.2\times$ to $3.0\times$) |
| **`[F]`** | Toggle Fullscreen / Windowed display |
| **`[ESC]` / `[Q]`** | Exit application |
