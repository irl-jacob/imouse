# iMouse - Eye-Controlled Mouse

> Control your Linux cursor with eye movement and dwell-click using MediaPipe face tracking

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange.svg)](https://mediapipe.dev/)

Hands-free mouse control for X11 Linux using real-time iris tracking and dwell-based clicking. Built with MediaPipe Face Landmarker for accurate, low-latency eye tracking.

## Features

- Real-time cursor control via iris tracking (MediaPipe landmark 474)
- Dwell-based clicking (hover to click) - no accidental blinks
- Optional blink-to-click mode
- Live sensitivity adjustment with keyboard shortcuts
- Rolling average smoothing for stable cursor movement
- Visual feedback overlay with dwell progress indicator
- Configurable click cooldown and sensitivity

## Prerequisites

- Linux with X11 (Wayland not supported)
- Python 3.11 or higher
- Webcam
- Adequate lighting for face detection

## Installation

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/imouse.git
cd imouse

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download MediaPipe face landmarker model
wget https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
```

## Usage

```bash
source venv/bin/activate
python eye_mouse.py
```

### Controls

| Key | Action |
|-----|--------|
| `+` / `-` | Increase/decrease both X and Y sensitivity |
| `↑` / `↓` | Adjust Y-axis sensitivity |
| `←` / `→` | Adjust X-axis sensitivity |
| `C` | Cycle click mode (dwell → blink → off) |
| `R` | Reset sensitivity and recalibrate center |
| `Q` | Quit |

## How It Works

- **Cursor Movement**: Tracks your left iris (MediaPipe landmark 474) and maps it directly to screen coordinates
- **Click**: Blink your left eye to trigger a mouse click
- **Debug Overlay**: Shows iris position and blink distance in real-time

## Tuning

### Cursor Range (SENSITIVITY_X / SENSITIVITY_Y)

If the cursor doesn't reach the screen edges, increase the sensitivity multipliers in `eye_mouse.py`:

- **Default**: 3.0 for both X and Y
- **Limited range**: Increase to 4.0, 5.0, or higher
- **Too sensitive/jittery**: Decrease to 2.0 or 2.5
- **Note**: The cursor starts centered on screen when you first run it. Look at the center of your screen to initialize, then move your eyes to control the cursor.

### Blink Sensitivity (BLINK_THRESHOLD)

If clicks are too sensitive or not registering, adjust `BLINK_THRESHOLD` in `eye_mouse.py`:

- **Default**: 0.004
- **Typical range**: 0.003 - 0.008
- **Too many accidental clicks**: Increase the value (e.g., 0.006)
- **Clicks not registering**: Decrease the value (e.g., 0.003)

Watch the debug overlay to see your natural blink distance and adjust accordingly.

### Cursor Smoothness (SMOOTH_N)

Adjust the smoothing buffer size to balance responsiveness vs stability:

- **SMOOTH_N = 3**: Fast but jittery
- **SMOOTH_N = 5**: Good balance (default)
- **SMOOTH_N = 10**: Smooth but laggy

### Click Cooldown (CLICK_COOLDOWN)

Time in seconds between clicks to prevent double-firing:

- **Default**: 1.0 second
- Decrease if you need faster clicking
- Increase if you get accidental double-clicks

## Configuration

Edit constants in `eye_mouse.py`:

```python
SENSITIVITY_X = 7.0        # Horizontal movement amplification
SENSITIVITY_Y = 7.0        # Vertical movement amplification
SMOOTH_N = 5               # Smoothing buffer size (3-10)
CLICK_COOLDOWN = 1.0       # Seconds between clicks
DWELL_TIME = 1.5           # Hover duration for dwell click
DWELL_RADIUS = 30          # Movement tolerance while dwelling (pixels)
BLINK_THRESHOLD = 0.004    # Blink sensitivity (0.003-0.008)
```

## Known Limitations

- Cursor range limited by natural iris movement (head movement extends range)
- Works best facing camera directly
- Requires adequate lighting for face detection
- Single-monitor setups only (multi-monitor needs coordinate adjustments)
- X11 only (Wayland not supported)

## Troubleshooting

**Cursor doesn't reach screen edges**: Increase `SENSITIVITY_X` / `SENSITIVITY_Y` or use `+` key

**Cursor too jittery**: Decrease sensitivity or increase `SMOOTH_N`

**Accidental clicks**: Switch to dwell mode (`C` key) or increase `CLICK_COOLDOWN`

**Clicks not registering**: Decrease `BLINK_THRESHOLD` (blink mode) or `DWELL_TIME` (dwell mode)

## Contributing

Contributions welcome. Open an issue or submit a pull request.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- [MediaPipe](https://mediapipe.dev/) for face landmark detection
- Built for accessibility and hands-free computing
