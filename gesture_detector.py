"""
Gesture Detector Module
Uses MediaPipe Pose to detect human body landmarks and recognize fighting gestures.
"""

import cv2
import mediapipe as mp
import numpy as np
import time
from typing import Tuple, Optional, Dict, List
from collections import deque


class GestureDetector:
    """
    Detects fighting game gestures using MediaPipe Pose estimation.
    Recognizes: Punch, Kick, Block gestures based on body landmark positions and velocities.
    """
    
    # MediaPipe Pose landmark indices
    LANDMARKS = {
        'nose': 0,
        'left_shoulder': 11,
        'right_shoulder': 12,
        'left_elbow': 13,
        'right_elbow': 14,
        'left_wrist': 15,
        'right_wrist': 16,
        'left_hip': 23,
        'right_hip': 24,
        'left_knee': 25,
        'right_knee': 26,
        'left_ankle': 27,
        'right_ankle': 28,
    }
    
    def __init__(self, 
                 min_detection_confidence: float = 0.7,
                 min_tracking_confidence: float = 0.7,
                 history_size: int = 10):
        """
        Initialize the gesture detector.
        
        Args:
            min_detection_confidence: Minimum confidence for pose detection
            min_tracking_confidence: Minimum confidence for pose tracking
            history_size: Number of frames to keep for velocity calculation
        """
        # Initialize MediaPipe Pose
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,  # 0=lite, 1=full, 2=heavy
            smooth_landmarks=True,
            enable_segmentation=False,
            smooth_segmentation=False,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        
        # Position history for velocity calculation
        self.history_size = history_size
        self.position_history: Dict[str, deque] = {
            'right_wrist': deque(maxlen=history_size),
            'left_wrist': deque(maxlen=history_size),
            'right_ankle': deque(maxlen=history_size),
            'left_ankle': deque(maxlen=history_size),
            'right_knee': deque(maxlen=history_size),
            'left_knee': deque(maxlen=history_size),
        }
        self.time_history: deque = deque(maxlen=history_size)
        
        # Gesture detection thresholds (calibratable)
        self.thresholds = {
            # Punch: wrist velocity threshold (normalized units per second)
            # STRICTLY velocity-based - NO position detection
            'punch_velocity': 2.5,  # Must be VERY fast forward motion
            'punch_extension': 0.15,  # NOT USED - velocity only
            
            # Kick: knee velocity threshold
            # STRICTLY velocity-based - NO position detection  
            'kick_height': 0.1,  # NOT USED - velocity only
            'kick_velocity': 2.0,  # Must be VERY fast upward motion
            
            # Block: both wrists above chest (position-based, this is OK)
            'block_height': 0.0,  # Wrists above shoulder level (negative = above)
            'block_width': 0.3,  # Wrists within this distance of each other
        }
        
        # Cooldown to prevent rapid repeated detections
        self.gesture_cooldowns = {
            'punch': 0,
            'kick': 0,
            'block': 0,
        }
        self.cooldown_duration = 0.6  # seconds - prevents multiple detections from one gesture
        
        # Store last landmarks for drawing
        self.last_landmarks = None
        self.last_gesture = None
        self.gesture_confidence = 0.0
        
        # Calibration reference points
        self.calibration_data = {
            'shoulder_width': None,
            'torso_height': None,
        }
        
    def process_frame(self, frame: np.ndarray) -> Tuple[Optional[str], np.ndarray]:
        """
        Process a video frame to detect gestures.
        
        Args:
            frame: BGR image from webcam
            
        Returns:
            Tuple of (detected_gesture or None, annotated_frame)
        """
        current_time = time.time()
        
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        
        # Process the frame
        results = self.pose.process(rgb_frame)
        
        # Make frame writeable again for drawing
        rgb_frame.flags.writeable = True
        annotated_frame = frame.copy()
        
        detected_gesture = None
        
        if results.pose_landmarks:
            self.last_landmarks = results.pose_landmarks
            
            # Draw pose landmarks on frame
            self._draw_landmarks(annotated_frame, results.pose_landmarks)
            
            # Extract landmark positions
            landmarks = self._extract_landmarks(results.pose_landmarks, frame.shape)
            
            # Update position history
            self._update_history(landmarks, current_time)
            
            # Update calibration data
            self._update_calibration(landmarks)
            
            # Detect gestures (priority: block > punch > kick)
            if self._detect_block(landmarks, current_time):
                detected_gesture = 'block'
            elif self._detect_punch(landmarks, current_time):
                detected_gesture = 'punch'
            elif self._detect_kick(landmarks, current_time):
                detected_gesture = 'kick'
            
            # Draw gesture indicator
            if detected_gesture:
                self.last_gesture = detected_gesture
                self._draw_gesture_indicator(annotated_frame, detected_gesture)
        else:
            # No pose detected
            cv2.putText(annotated_frame, "No pose detected", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        # Draw status information
        self._draw_status(annotated_frame, detected_gesture)
        
        return detected_gesture, annotated_frame
    
    def _extract_landmarks(self, pose_landmarks, frame_shape) -> Dict[str, Tuple[float, float, float]]:
        """Extract relevant landmarks as dictionary with normalized coordinates."""
        height, width = frame_shape[:2]
        landmarks = {}
        
        for name, idx in self.LANDMARKS.items():
            lm = pose_landmarks.landmark[idx]
            # Store as (x, y, z, visibility) - normalized 0-1
            landmarks[name] = (lm.x, lm.y, lm.z, lm.visibility)
        
        return landmarks
    
    def _update_history(self, landmarks: Dict, current_time: float):
        """Update position history for velocity calculations."""
        self.time_history.append(current_time)
        
        for key in self.position_history:
            if key in landmarks:
                self.position_history[key].append(landmarks[key][:3])
    
    def _update_calibration(self, landmarks: Dict):
        """Update calibration reference measurements."""
        # Calculate shoulder width
        if landmarks['left_shoulder'][3] > 0.5 and landmarks['right_shoulder'][3] > 0.5:
            self.calibration_data['shoulder_width'] = abs(
                landmarks['left_shoulder'][0] - landmarks['right_shoulder'][0]
            )
        
        # Calculate torso height (shoulder to hip)
        if (landmarks['left_shoulder'][3] > 0.5 and landmarks['left_hip'][3] > 0.5):
            self.calibration_data['torso_height'] = abs(
                landmarks['left_hip'][1] - landmarks['left_shoulder'][1]
            )
    
    def _calculate_velocity(self, history_key: str) -> Optional[Tuple[float, float, float]]:
        """Calculate velocity from position history."""
        history = self.position_history.get(history_key)
        
        if len(history) < 3 or len(self.time_history) < 3:
            return None
        
        # Use recent positions for velocity calculation
        recent_pos = list(history)[-3:]
        recent_time = list(self.time_history)[-3:]
        
        dt = recent_time[-1] - recent_time[0]
        if dt < 0.001:
            return None
        
        # Calculate velocity components
        vx = (recent_pos[-1][0] - recent_pos[0][0]) / dt
        vy = (recent_pos[-1][1] - recent_pos[0][1]) / dt
        vz = (recent_pos[-1][2] - recent_pos[0][2]) / dt
        
        return (vx, vy, vz)
    
    def _detect_punch(self, landmarks: Dict, current_time: float) -> bool:
        """
        Detect punch gesture.
        Logic: STRICTLY velocity-based - ONLY FAST forward motion, NO static positions.
        """
        if current_time < self.gesture_cooldowns['punch']:
            return False
        
        # Need at least 5 frames of history for reliable velocity
        if len(self.time_history) < 5:
            return False
        
        # Check both arms for punch
        for side in ['right', 'left']:
            wrist = landmarks[f'{side}_wrist']
            shoulder = landmarks[f'{side}_shoulder']
            
            # Check visibility
            if wrist[3] < 0.5 or shoulder[3] < 0.5:
                continue
            
            # Calculate velocity - MUST have velocity data
            velocity = self._calculate_velocity(f'{side}_wrist')
            if velocity is None:
                continue
            
            # Forward velocity (z axis - negative = toward camera)
            forward_velocity = -velocity[2]  # Make positive when punching forward
            
            # STRICT CHECK: Must have FAST forward motion AND wrist ahead of shoulder
            # No extension checks - ONLY velocity and basic direction
            wrist_forward = wrist[2] < shoulder[2]  # Wrist closer to camera than shoulder
            
            if forward_velocity > self.thresholds['punch_velocity'] and wrist_forward:
                self.gesture_cooldowns['punch'] = current_time + self.cooldown_duration
                self.gesture_confidence = min(forward_velocity / self.thresholds['punch_velocity'], 1.0)
                print(f"[PUNCH DETECTED] Forward velocity: {forward_velocity:.2f} (threshold: {self.thresholds['punch_velocity']})")
                return True
        
        return False
    
    def _detect_kick(self, landmarks: Dict, current_time: float) -> bool:
        """
        Detect kick gesture.
        Logic: STRICTLY velocity-based - ONLY FAST upward motion, NO static positions.
        """
        if current_time < self.gesture_cooldowns['kick']:
            return False
        
        # Need at least 5 frames of history for reliable velocity
        if len(self.time_history) < 5:
            return False
        
        # Check both legs
        for side in ['right', 'left']:
            knee = landmarks[f'{side}_knee']
            hip = landmarks[f'{side}_hip']
            
            # Check visibility
            if knee[3] < 0.5 or hip[3] < 0.5:
                continue
            
            # Calculate knee velocity - MUST have velocity data
            knee_velocity = self._calculate_velocity(f'{side}_knee')
            if knee_velocity is None:
                continue
            
            # Upward velocity (negative y = upward in image coords)
            upward_velocity = -knee_velocity[1]
            
            # STRICT CHECK: Must have FAST upward motion
            # No position checks - ONLY velocity matters
            if upward_velocity > self.thresholds['kick_velocity']:
                self.gesture_cooldowns['kick'] = current_time + self.cooldown_duration
                self.gesture_confidence = min(upward_velocity / self.thresholds['kick_velocity'], 1.0)
                print(f"[KICK DETECTED] Upward velocity: {upward_velocity:.2f} (threshold: {self.thresholds['kick_velocity']})")
                return True
        
        return False
    
    def _detect_block(self, landmarks: Dict, current_time: float) -> bool:
        """
        Detect block gesture.
        Logic: Both wrists raised above chest/shoulder level.
        """
        if current_time < self.gesture_cooldowns['block']:
            return False
        
        left_wrist = landmarks['left_wrist']
        right_wrist = landmarks['right_wrist']
        left_shoulder = landmarks['left_shoulder']
        right_shoulder = landmarks['right_shoulder']
        
        # Check visibility
        if (left_wrist[3] < 0.5 or right_wrist[3] < 0.5 or 
            left_shoulder[3] < 0.5 or right_shoulder[3] < 0.5):
            return False
        
        # Average shoulder height
        shoulder_y = (left_shoulder[1] + right_shoulder[1]) / 2
        
        # Check if both wrists are above shoulders (lower y = higher)
        left_wrist_high = left_wrist[1] < shoulder_y + self.thresholds['block_height']
        right_wrist_high = right_wrist[1] < shoulder_y + self.thresholds['block_height']
        
        # Check if wrists are relatively close together (blocking pose)
        wrist_distance = abs(left_wrist[0] - right_wrist[0])
        wrists_close = wrist_distance < self.thresholds['block_width']
        
        # Both wrists high and close together = block
        if left_wrist_high and right_wrist_high and wrists_close:
            self.gesture_cooldowns['block'] = current_time + self.cooldown_duration
            self.gesture_confidence = 1.0
            return True
        
        return False
    
    def _draw_landmarks(self, frame: np.ndarray, pose_landmarks):
        """Draw pose landmarks on the frame."""
        self.mp_drawing.draw_landmarks(
            frame,
            pose_landmarks,
            self.mp_pose.POSE_CONNECTIONS,
            landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
        )
    
    def _draw_gesture_indicator(self, frame: np.ndarray, gesture: str):
        """Draw a visual indicator for detected gesture."""
        height, width = frame.shape[:2]
        
        # Color and text based on gesture
        colors = {
            'punch': (0, 0, 255),    # Red
            'kick': (0, 165, 255),    # Orange
            'block': (0, 255, 0),     # Green
        }
        color = colors.get(gesture, (255, 255, 255))
        
        # Draw large gesture text
        text = gesture.upper()
        font_scale = 2
        thickness = 4
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
        text_x = (width - text_size[0]) // 2
        text_y = 80
        
        # Draw background rectangle
        cv2.rectangle(frame, 
                     (text_x - 10, text_y - text_size[1] - 10),
                     (text_x + text_size[0] + 10, text_y + 10),
                     color, -1)
        
        # Draw text
        cv2.putText(frame, text, (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), thickness)
    
    def _draw_status(self, frame: np.ndarray, current_gesture: Optional[str]):
        """Draw status information on the frame."""
        height, width = frame.shape[:2]
        
        # Draw key mapping info
        info_y = height - 100
        cv2.putText(frame, "Controls: PUNCH=J | KICK=K | BLOCK=L", 
                   (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "Press 'Q' to quit | 'C' to calibrate", 
                   (10, info_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Draw cooldown status
        current_time = time.time()
        cooldown_y = 120
        for gesture, cooldown_end in self.gesture_cooldowns.items():
            remaining = max(0, cooldown_end - current_time)
            status = "READY" if remaining == 0 else f"{remaining:.1f}s"
            color = (0, 255, 0) if remaining == 0 else (128, 128, 128)
            cv2.putText(frame, f"{gesture.upper()}: {status}", 
                       (10, cooldown_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            cooldown_y += 20
    
    def set_threshold(self, threshold_name: str, value: float):
        """Update a detection threshold."""
        if threshold_name in self.thresholds:
            self.thresholds[threshold_name] = value
            return True
        return False
    
    def set_cooldown(self, duration: float):
        """Set the cooldown duration between gesture detections."""
        self.cooldown_duration = max(0.1, duration)
    
    def reset(self):
        """Reset the detector state."""
        for key in self.position_history:
            self.position_history[key].clear()
        self.time_history.clear()
        self.gesture_cooldowns = {g: 0 for g in self.gesture_cooldowns}
        self.last_gesture = None
    
    def release(self):
        """Release MediaPipe resources."""
        self.pose.close()


# Test the gesture detector
if __name__ == "__main__":
    print("Testing Gesture Detector...")
    print("Press 'Q' to quit")
    
    detector = GestureDetector()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        exit(1)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame")
            break
        
        # Mirror the frame for more intuitive interaction
        frame = cv2.flip(frame, 1)
        
        gesture, annotated_frame = detector.process_frame(frame)
        
        if gesture:
            print(f"Detected: {gesture}")
        
        cv2.imshow('Gesture Detector Test', annotated_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    detector.release()
    print("Test complete!")
