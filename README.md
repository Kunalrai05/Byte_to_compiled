# ⚡ Byte to Compiled — Creative Coding & Mathematical Visualizations

> *"What happens when imagination meets Python? Something beautiful gets compiled."*

Welcome to **Byte to Compiled**, an open-source series of procedural simulations, 3D botanical compilations, and mathematical creative coding engines written in Python.

Every episode is self-contained and comes equipped with:
- **Real-Time Interactive Viewer** (60 FPS, keyboard/mouse controls)
- **One-Click Headless 9:16 Vertical MP4 Exporter** (Direct video generation)
- **Complete Mathematical Derivations & Shading Architecture**

---

## 📽️ Episodes Directory

| # | Episode | Concept & Mathematical Model | Tech Stack | Status |
|:---:|:---|:---|:---:|:---:|
| **01** | [**Lilium Orientalis**](01_lilium_orientalis/) | Procedural 3D blooming Oriental Lily with cubic Bézier spines, Bishop parallel transport frames, organic subsurface scattering (SSS), and scientific HUD telemetry. | `ModernGL`, `Pygame`, `NumPy`, `OpenCV` | ✅ Available |
| **02** | [**Prunus Serrulata (Sakura Tree)**](02_cherry_blossom/) | Japanese Cherry Blossom Tree growing on a green meadow at evening dusk with Moyogi bonsai splines, setting sun, twilight stars, branch sway, and falling petals (*Hanafubuki*). | `ModernGL`, `Pygame`, `NumPy`, `OpenCV` | 🌸 Available |
| **03** | [**Diamond Engagement Ring**](03_diamond_ring/) | 3D Solitaire Diamond Ring rendered as a monochrome Black & White matrix of pixelated binary digits (`0`, `1`) and coded keywords (`def`, `vec`, `gem`, `void`, `{}`) with bottom-to-top materialization, concentric halo shockwave burst, and continuous 3D rotation. | `ModernGL`, `Pygame`, `NumPy`, `OpenCV` | 💍 Available |
| **04** | [**Victor Von Doom**](04_doomsday_incursion/) | Dual-pass GLSL simulation featuring Victor Von Doom's exact outstretched-arms silhouette with bottom-to-top binary code materialization, interval-blinking emerald-green eyes, falling rain, and a colossal `"DOOM"` backdrop built from flickering, swapping `0` and `1` binary digits revealing top-to-bottom. | `ModernGL`, `Pygame`, `NumPy`, `OpenCV`, `Pillow` | 🟢 Available |
| **05** | [**Doctor Doom Hand-Tracking AR**](05_doom_hand_portal/) | Real-time MediaPipe 2-hand gesture recognition & webcam AR: open palms summon rotating neon-green eldritch runic mandalas, and a two-hand opposing L-frame gesture opens a perspective-warped neon-green portal playing a Doctor Doom throne clip in real time. | `OpenCV`, `MediaPipe`, `Pygame`, `NumPy` | 🖐️ Available |

---

## 📁 Project Directory

```text
Byte_to_compiled/
├── 01_lilium_orientalis/       # Ep 01: Procedural 3D Oriental Lily
├── 02_cherry_blossom/          # Ep 02: Procedural Japanese Sakura Tree
├── 03_diamond_ring/            # Ep 03: Monochrome Coded & Binary Diamond Ring
├── 04_doomsday_incursion/      # Ep 04: Victor Von Doom Binary Matrix
├── 05_doom_hand_portal/        # Ep 05: Doctor Doom Hand-Tracking AR Portal
└── README.md
```

---

## 🛠️ Global Requirements & Setup

To run any episode in this repository:

```bash
# Clone the repository
git clone https://github.com/Kunalrai05/Byte_to_compiled.git
cd Byte_to_compiled

# Install dependencies
pip install moderngl moderngl-window pygame numpy opencv-python pillow scipy mediapipe
```

---

## 🖐️ Episode 05: Doctor Doom Hand-Tracking AR (OpenCV + MediaPipe + Pygame)

### Full Laptop Screen Interactive Run:
```bash
cd 05_doom_hand_portal
python doom_hand_tracker.py
```
* **Hand Gestures:**
  * `Closed Fists`: Clean mirrored webcam feed
  * `Open Palms`: Rotating neon-green eldritch runic mandalas locked to each palm
  * `Two-Hand L-Frame`: Stretches, widens, and tilts a glowing neon-green rectangular portal playing the Doctor Doom throne clip inside
* **Optional Flags:** `--windowed`, `--video path/to/clip.mp4`, `--camera 0`
* **Interactive Controls:**
  * `F`: Toggle Fullscreen / Windowed
  * `D`: Toggle MediaPipe hand landmark debug skeleton
  * `ESC` / `Q`: Quit


---

## 🟢 Episode 04: Victor Von Doom (Binary Matrix & Dual-Pass GLSL Engine)

### Full Laptop Screen Interactive Run:
```bash
cd 04_doomsday_incursion
python generate_doomsday_incursion.py
```
* **Interactive Controls:**
  * `Spacebar`: Pause / Resume simulation
  * `R`: Replay simulation from $0.0\text{s}$
  * `[` / `]`: Adjust playback speed ($0.2\times$ to $3.0\times$)
  * `F`: Toggle Fullscreen / Windowed (`1536x864`)
  * `ESC` / `Q`: Quit


---

## 💍 Episode 03: 3D Diamond Engagement Ring // Monochrome Coded & Binary Matrix

### Full Laptop Screen Interactive Run:
```bash
cd 03_diamond_ring
python generate_diamond_ring.py
```
* **Interactive Controls:**
  * `Spacebar`: Pause / Resume animation
  * `R`: Replay materialization & halo shockwave
  * `[` / `]`: Slow down / speed up playback speed in real-time
  * `M`: Cycle mode (0: Coded Words + Binary, 1: Pure Binary `0`/`1`, 2: ASCII Density Ramp)
  * `B`: Toggle subtle background digital rain ON / OFF
  * `1` / `2` / `3`: Change cell size (Fine, Medium, Large)
  * `Left Click + Drag`: Orbit 3D camera
  * `Mouse Scroll`: Dynamic camera zoom
  * `F` / `F11`: Toggle Fullscreen / Windowed
  * `E`: Export direct 9:16 vertical MP4 video
  * `ESC` / `Q`: Quit

### Headless Video Export:
```bash
python generate_diamond_ring.py --export
```

---

## 🌸 Episode 02: Prunus Serrulata (Japanese Cherry Blossom)

### Quick Run:
```bash
cd 02_cherry_blossom
python generate_sakura_animation.py
```

### Headless Video Export:
```bash
python generate_sakura_animation.py --export
```

---

## 🌷 Episode 01: Lilium Orientalis (Blooming Lily)

### Quick Run:
```bash
cd 01_lilium_orientalis
python generate_lily_animation.py
```

### Headless Video Export:
```bash
python generate_lily_animation.py --export
```
