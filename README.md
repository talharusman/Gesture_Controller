# 🎮 Laptop Webcam Gesture Controlled Fighting Game

A Python-based system that uses your laptop's webcam to detect real-time human gestures (punch, kick, block) and converts them into keyboard inputs to control fighting games like **Little Fighter 2**.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green.svg)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)

## 🌟 Features

- **Real-time gesture detection** using MediaPipe Pose
- **Low-latency** keyboard input simulation
- **No GPU required** - runs on CPU
- **No paid APIs** - completely free and offline
- **Easy calibration** for different users and environments
- **Visual feedback** with pose landmarks overlay

## 🎯 Supported Gestures

| Gesture | Action | Key | How to Perform |
|---------|--------|-----|----------------|
| **Punch** | Attack | `J` | Extend your arm forward quickly |
| **Kick** | Kick | `K` | Raise your knee/leg |
| **Block** | Defend | `L` | Raise both hands above shoulder level |

## 📋 Requirements

### Hardware
- Laptop with built-in webcam (or external USB webcam)
- Windows 10/11
- No GPU required

### Software
- Python 3.8 or higher
- pip (Python package manager)

## 🚀 Installation

### Step 1: Install Python

1. Download Python from [python.org](https://www.python.org/downloads/)
2. During installation, **check "Add Python to PATH"**
3. Verify installation:
   ```bash
   python --version
   ```

### Step 2: Clone or Download This Project

Download all files to a folder on your computer:
```
Gesture_controller/
├── main.py
├── gesture_detector.py
├── keyboard_controller.py
├── requirements.txt
└── README.md
```

### Step 3: Install Dependencies

Open Command Prompt or PowerShell in the project folder and run:

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install opencv-python==4.8.1.78
pip install mediapipe==0.10.8
pip install pyautogui==0.9.54
pip install numpy==1.24.3
```

### Step 4: Verify Installation

```bash
python -c "import cv2; import mediapipe; import pyautogui; print('All packages installed successfully!')"
```

## 🎮 How to Run

### Basic Usage

1. Open Command Prompt in the project folder
2. Run:
   ```bash
   python main.py
   ```

### Command Line Options

```bash
# Run with default settings
python main.py

# Use a different camera (e.g., external webcam)
python main.py --camera 1

# Test mode (no keyboard output) - great for testing gestures
python main.py --no-keyboard

# Lower FPS for slower computers
python main.py --fps 20

# Disable mirror mode
python main.py --no-mirror
```

## 🕹️ Playing with Little Fighter 2

### Setup

1. Download and install [Little Fighter 2](https://lf2.net/)
2. Launch Little Fighter 2
3. Go to **Options → Control Settings** and set:
   - Attack: `J`
   - Jump: `K` (or use default)
   - Defend: `L`
4. Start a game (VS Mode or Stage Mode)
5. **Keep the game window focused**
6. Run the gesture controller:
   ```bash
   python main.py
   ```
7. Position yourself in front of the webcam
8. Start playing with gestures!

### Tips for Best Performance

1. **Lighting**: Ensure good, even lighting on your body
2. **Distance**: Stand 1-2 meters from the camera
3. **Background**: Plain backgrounds work best
4. **Clothing**: Wear contrasting colors to your background
5. **Camera angle**: Position camera at chest level

## ⌨️ Keyboard Shortcuts (While Running)

| Key | Action |
|-----|--------|
| `Q` | Quit the application |
| `P` | Pause/Resume gesture detection |
| `C` | Enter calibration mode |
| `R` | Reset statistics |

## 🔧 Calibration

If gestures aren't being detected properly:

1. Press `C` to enter calibration mode
2. Adjust thresholds using number keys:
   - `1/2` - Decrease/Increase punch sensitivity
   - `3/4` - Decrease/Increase kick sensitivity
   - `5/6` - Decrease/Increase block sensitivity
3. Press `ESC` to exit calibration

### Calibration Tips

- **Punch not detecting?** Lower the punch velocity threshold
- **False punch detections?** Increase the punch velocity threshold
- **Kick not detecting?** Lower the kick height threshold
- **Block not detecting?** Increase the block width threshold

## 📁 Project Structure

```
Gesture_controller/
│
├── main.py                 # Main entry point and game controller
├── gesture_detector.py     # MediaPipe pose detection and gesture recognition
├── keyboard_controller.py  # PyAutoGUI keyboard simulation
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🔍 How It Works

### 1. Pose Detection (MediaPipe)
- Captures video frames from webcam
- Detects 33 body landmarks in real-time
- Tracks positions of key body parts (wrists, elbows, shoulders, knees, ankles)

### 2. Gesture Recognition
- **Punch**: Detects rapid forward wrist movement + arm extension
- **Kick**: Detects knee/ankle elevation above threshold
- **Block**: Detects both wrists raised above shoulder level

### 3. Keyboard Simulation (PyAutoGUI)
- Converts detected gestures to keyboard key presses
- Includes cooldown to prevent rapid repeated inputs
- Simulates key press as if typing on keyboard

## 🐛 Troubleshooting

### Camera not found
```
ERROR: Could not open camera!
```
**Solution**: 
- Check if webcam is connected
- Close other apps using the camera (Zoom, Teams, etc.)
- Try a different camera ID: `python main.py --camera 1`

### MediaPipe installation fails
```bash
pip install --upgrade pip
pip install mediapipe
```

### Gestures not detected
- Ensure your full upper body is visible
- Improve lighting conditions
- Try calibration mode (`C` key)
- Stand further from the camera

### Key presses not working in game
- Make sure the game window is focused
- Run Command Prompt as Administrator
- Check if the game accepts the correct keys (J, K, L)

### Low FPS / Lag
```bash
python main.py --fps 15
```
- Close other applications
- Reduce webcam resolution (edit `main.py`)

## 📊 Performance

| Metric | Value |
|--------|-------|
| Target FPS | 20-30 |
| Latency | ~50-100ms |
| CPU Usage | 10-30% (varies) |
| Memory | ~200-400 MB |

## 🔄 Customization

### Change Key Mapping

Edit `keyboard_controller.py`:
```python
DEFAULT_KEY_MAPPING = {
    'punch': 'j',  # Change to your preferred key
    'kick': 'k',
    'block': 'l',
}
```

### Add New Gestures

Edit `gesture_detector.py` to add custom gesture detection logic.

## 📝 License

This project is open source and available for personal and educational use.

## 🙏 Acknowledgments

- [MediaPipe](https://mediapipe.dev/) - Google's ML framework for pose detection
- [OpenCV](https://opencv.org/) - Computer vision library
- [PyAutoGUI](https://pyautogui.readthedocs.io/) - Cross-platform GUI automation
- [Little Fighter 2](https://lf2.net/) - The classic fighting game

## 📧 Support

If you encounter issues:
1. Check the Troubleshooting section
2. Ensure all dependencies are installed correctly
3. Try running in test mode: `python main.py --no-keyboard`

---

**Happy Gaming! 🎮👊**
