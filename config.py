"""
Configuration Settings for Gesture Controller
Edit this file to customize the gesture detection system.
"""

# =============================================================================
# CAMERA SETTINGS
# =============================================================================
CAMERA_ID = 0                    # Default webcam (try 1, 2 for external cameras)
CAMERA_WIDTH = 640               # Frame width
CAMERA_HEIGHT = 480              # Frame height
TARGET_FPS = 30                  # Target frames per second
MIRROR_DISPLAY = True            # Mirror the camera feed

# =============================================================================
# GESTURE TO KEY MAPPING
# =============================================================================
# Customize these keys to match your game's controls
KEY_MAPPING = {
    'punch': 'j',                # Little Fighter 2: Attack
    'kick': 'k',                 # Little Fighter 2: Jump (or custom)
    'block': 'l',                # Little Fighter 2: Defend
    'move_left': 'a',            # Move left
    'move_right': 'd',           # Move right
    'jump': 'w',                 # Jump
    'crouch': 's',               # Crouch
}

# =============================================================================
# GESTURE DETECTION THRESHOLDS
# =============================================================================
# Adjust these values if gestures are too sensitive or not sensitive enough

GESTURE_THRESHOLDS = {
    # PUNCH detection
    'punch_velocity': 1.5,       # Higher = need faster punch motion
    'punch_extension': 0.15,     # How far wrist must extend past elbow
    
    # KICK detection  
    'kick_height': 0.1,          # How high knee must rise (0.1 = 10% of body)
    'kick_velocity': 1.0,        # Ankle upward velocity threshold
    
    # BLOCK detection
    'block_height': 0.0,         # Wrists must be above shoulders (negative = higher)
    'block_width': 0.3,          # Max distance between wrists for block
}

# =============================================================================
# TIMING SETTINGS
# =============================================================================
GESTURE_COOLDOWN = 0.4           # Seconds between same gesture detection
KEY_PRESS_COOLDOWN = 0.3         # Seconds between same key presses

# =============================================================================
# MEDIAPIPE SETTINGS
# =============================================================================
MIN_DETECTION_CONFIDENCE = 0.7   # Pose detection confidence (0.0-1.0)
MIN_TRACKING_CONFIDENCE = 0.7    # Pose tracking confidence (0.0-1.0)
MODEL_COMPLEXITY = 1             # 0=Lite, 1=Full, 2=Heavy (higher=more accurate but slower)

# =============================================================================
# DISPLAY SETTINGS
# =============================================================================
WINDOW_NAME = "Gesture Controller"
SHOW_LANDMARKS = True            # Show pose skeleton
SHOW_FPS = True                  # Show FPS counter
SHOW_GESTURE_STATUS = True       # Show gesture cooldown status
