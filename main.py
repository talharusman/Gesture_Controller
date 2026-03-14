"""
Laptop Webcam Gesture Controlled Fighting Game
Main Entry Point

This system uses your laptop webcam to detect real-time human gestures
(punch, kick, block) and converts them into keyboard inputs to control
fighting games like Little Fighter 2.

Controls:
- PUNCH gesture → J key
- KICK gesture → K key  
- BLOCK gesture → L key

Press 'Q' to quit the application.
Press 'C' to enter calibration mode.
Press 'P' to pause/resume gesture detection.
"""

import cv2
import sys
import time
import argparse
from typing import Optional

from gesture_detector import GestureDetector
from keyboard_controller import KeyboardController


class GestureGameController:
    """
    Main controller class that integrates gesture detection with keyboard control.
    """
    
    def __init__(self, 
                 camera_id: int = 0,
                 target_fps: int = 30,
                 enable_keyboard: bool = True,
                 mirror_display: bool = True,
                 window_name: str = "Gesture Controller"):
        """
        Initialize the gesture game controller.
        
        Args:
            camera_id: Camera device ID (0 for default webcam)
            target_fps: Target frames per second
            enable_keyboard: Whether to send keyboard inputs
            mirror_display: Whether to mirror the camera feed
            window_name: Name of the display window
        """
        self.camera_id = camera_id
        self.target_fps = target_fps
        self.enable_keyboard = enable_keyboard
        self.mirror_display = mirror_display
        self.window_name = window_name
        
        # Initialize components
        self.gesture_detector: Optional[GestureDetector] = None
        self.keyboard_controller: Optional[KeyboardController] = None
        self.camera: Optional[cv2.VideoCapture] = None
        
        # State
        self.is_running = False
        self.is_paused = False
        self.frame_count = 0
        self.start_time = 0
        self.gesture_counts = {'punch': 0, 'kick': 0, 'block': 0}
        
        # Performance tracking
        self.fps_history = []
        self.current_fps = 0
        
    def initialize(self) -> bool:
        """
        Initialize all components.
        
        Returns:
            True if initialization successful, False otherwise.
        """
        print("=" * 50)
        print("GESTURE CONTROLLED FIGHTING GAME")
        print("=" * 50)
        print()
        
        # Initialize camera
        print("[1/3] Initializing camera...")
        self.camera = cv2.VideoCapture(self.camera_id)
        
        if not self.camera.isOpened():
            print("ERROR: Could not open camera!")
            print("Please check that:")
            print("  - Your webcam is connected")
            print("  - No other application is using the camera")
            print("  - Camera drivers are installed")
            return False
        
        # Set camera properties for better performance
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera.set(cv2.CAP_PROP_FPS, self.target_fps)
        self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize latency
        
        # Get actual camera properties
        actual_width = int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
        actual_fps = int(self.camera.get(cv2.CAP_PROP_FPS))
        
        print(f"   Camera initialized: {actual_width}x{actual_height} @ {actual_fps}fps")
        
        # Initialize gesture detector
        print("[2/3] Initializing gesture detector...")
        try:
            self.gesture_detector = GestureDetector(
                min_detection_confidence=0.7,
                min_tracking_confidence=0.7
            )
            print("   Gesture detector ready (MediaPipe Pose)")
        except Exception as e:
            print(f"ERROR: Failed to initialize gesture detector: {e}")
            return False
        
        # Initialize keyboard controller
        print("[3/3] Initializing keyboard controller...")
        if self.enable_keyboard:
            self.keyboard_controller = KeyboardController()
            print("   Keyboard controller ready")
            print("   Key mapping: PUNCH=J, KICK=K, BLOCK=L")
        else:
            print("   Keyboard control disabled (test mode)")
        
        print()
        print("=" * 50)
        print("INITIALIZATION COMPLETE!")
        print("=" * 50)
        print()
        print("Instructions:")
        print("  - Stand facing the camera with full upper body visible")
        print("  - Perform gestures to control the game:")
        print("    * PUNCH: Extend arm forward quickly")
        print("    * KICK: Raise knee/leg")
        print("    * BLOCK: Raise both hands above shoulders")
        print()
        print("Keyboard shortcuts:")
        print("  Q - Quit application")
        print("  P - Pause/Resume detection")
        print("  C - Calibration mode")
        print("  R - Reset statistics")
        print()
        
        return True
    
    def run(self):
        """Main loop - process frames and detect gestures."""
        if not self.initialize():
            return
        
        self.is_running = True
        self.start_time = time.time()
        frame_time = 1.0 / self.target_fps
        
        print("Starting gesture detection... Press 'Q' to quit")
        print("-" * 50)
        
        try:
            while self.is_running:
                loop_start = time.time()
                
                # Read frame from camera
                ret, frame = self.camera.read()
                
                if not ret:
                    print("Warning: Failed to read frame from camera")
                    continue
                
                # Mirror the frame if enabled
                if self.mirror_display:
                    frame = cv2.flip(frame, 1)
                
                # Process frame for gestures (unless paused)
                gesture = None
                if not self.is_paused:
                    gesture, annotated_frame = self.gesture_detector.process_frame(frame)
                else:
                    annotated_frame = frame.copy()
                    cv2.putText(annotated_frame, "PAUSED", (250, 240),
                               cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 4)
                
                # Handle detected gesture
                if gesture and self.enable_keyboard:
                    self._handle_gesture(gesture)
                
                # Draw FPS and stats
                self._draw_overlay(annotated_frame)
                
                # Show the frame
                cv2.imshow(self.window_name, annotated_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                self._handle_key(key)
                
                # Update frame count and FPS
                self.frame_count += 1
                frame_end = time.time()
                self.current_fps = 1.0 / max(frame_end - loop_start, 0.001)
                
                # Limit frame rate
                elapsed = frame_end - loop_start
                if elapsed < frame_time:
                    time.sleep(frame_time - elapsed)
                    
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        finally:
            self.cleanup()
    
    def _handle_gesture(self, gesture: str):
        """Handle a detected gesture by sending keyboard input."""
        if gesture in self.gesture_counts:
            self.gesture_counts[gesture] += 1
            
            # Send keyboard input (keyboard_controller will print the message)
            if self.keyboard_controller:
                self.keyboard_controller.press_key(gesture)
    
    def _handle_key(self, key: int):
        """Handle keyboard input for controlling the application."""
        if key == ord('q') or key == ord('Q'):
            print("\nQuitting...")
            self.is_running = False
            
        elif key == ord('p') or key == ord('P'):
            self.is_paused = not self.is_paused
            status = "PAUSED" if self.is_paused else "RESUMED"
            print(f"\n[{status}] Gesture detection {status.lower()}")
            
        elif key == ord('c') or key == ord('C'):
            self._calibration_mode()
            
        elif key == ord('r') or key == ord('R'):
            self.gesture_counts = {'punch': 0, 'kick': 0, 'block': 0}
            self.frame_count = 0
            self.start_time = time.time()
            print("\n[RESET] Statistics reset")
    
    def _draw_overlay(self, frame):
        """Draw status overlay on the frame."""
        height, width = frame.shape[:2]
        
        # FPS display
        fps_text = f"FPS: {int(self.current_fps)}"
        cv2.putText(frame, fps_text, (width - 100, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Gesture statistics
        stats_y = height - 60
        stats_text = f"Punches: {self.gesture_counts['punch']} | "
        stats_text += f"Kicks: {self.gesture_counts['kick']} | "
        stats_text += f"Blocks: {self.gesture_counts['block']}"
        cv2.putText(frame, stats_text, (10, stats_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        
        # Runtime
        runtime = time.time() - self.start_time
        runtime_text = f"Runtime: {int(runtime)}s"
        cv2.putText(frame, runtime_text, (width - 130, height - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    def _calibration_mode(self):
        """Enter calibration mode to adjust thresholds."""
        print("\n" + "=" * 50)
        print("CALIBRATION MODE")
        print("=" * 50)
        print("Adjusting gesture sensitivity...")
        print()
        print("Current thresholds:")
        
        if self.gesture_detector:
            for name, value in self.gesture_detector.thresholds.items():
                print(f"  {name}: {value}")
        
        print()
        print("Use these keys to adjust:")
        print("  1/2 - Decrease/Increase punch sensitivity")
        print("  3/4 - Decrease/Increase kick sensitivity")
        print("  5/6 - Decrease/Increase block sensitivity")
        print("  ESC - Exit calibration")
        print()
        
        calibrating = True
        while calibrating and self.is_running:
            ret, frame = self.camera.read()
            if not ret:
                continue
                
            if self.mirror_display:
                frame = cv2.flip(frame, 1)
            
            _, annotated_frame = self.gesture_detector.process_frame(frame)
            
            # Add calibration overlay
            cv2.putText(annotated_frame, "CALIBRATION MODE", (180, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            
            # Show current thresholds
            y = 80
            for name, value in self.gesture_detector.thresholds.items():
                cv2.putText(annotated_frame, f"{name}: {value:.2f}", (10, y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                y += 20
            
            cv2.imshow(self.window_name, annotated_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == 27:  # ESC
                calibrating = False
            elif key == ord('1'):
                self.gesture_detector.thresholds['punch_velocity'] -= 0.1
                print(f"Punch velocity: {self.gesture_detector.thresholds['punch_velocity']:.2f}")
            elif key == ord('2'):
                self.gesture_detector.thresholds['punch_velocity'] += 0.1
                print(f"Punch velocity: {self.gesture_detector.thresholds['punch_velocity']:.2f}")
            elif key == ord('3'):
                self.gesture_detector.thresholds['kick_height'] -= 0.02
                print(f"Kick height: {self.gesture_detector.thresholds['kick_height']:.2f}")
            elif key == ord('4'):
                self.gesture_detector.thresholds['kick_height'] += 0.02
                print(f"Kick height: {self.gesture_detector.thresholds['kick_height']:.2f}")
            elif key == ord('5'):
                self.gesture_detector.thresholds['block_width'] -= 0.05
                print(f"Block width: {self.gesture_detector.thresholds['block_width']:.2f}")
            elif key == ord('6'):
                self.gesture_detector.thresholds['block_width'] += 0.05
                print(f"Block width: {self.gesture_detector.thresholds['block_width']:.2f}")
            elif key == ord('q') or key == ord('Q'):
                self.is_running = False
                calibrating = False
        
        print("Exiting calibration mode...")
        print("=" * 50)
    
    def cleanup(self):
        """Clean up resources."""
        print("\nCleaning up...")
        
        # Release keyboard controller
        if self.keyboard_controller:
            self.keyboard_controller.release_all_keys()
        
        # Release gesture detector
        if self.gesture_detector:
            self.gesture_detector.release()
        
        # Release camera
        if self.camera:
            self.camera.release()
        
        # Close windows
        cv2.destroyAllWindows()
        
        # Print final statistics
        runtime = time.time() - self.start_time
        print()
        print("=" * 50)
        print("SESSION STATISTICS")
        print("=" * 50)
        print(f"Total runtime: {int(runtime)} seconds")
        print(f"Total frames: {self.frame_count}")
        print(f"Average FPS: {self.frame_count / max(runtime, 1):.1f}")
        print(f"Gestures detected:")
        print(f"  - Punches: {self.gesture_counts['punch']}")
        print(f"  - Kicks: {self.gesture_counts['kick']}")
        print(f"  - Blocks: {self.gesture_counts['block']}")
        print("=" * 50)
        print("Goodbye!")


def main():
    """Main entry point with argument parsing."""
    parser = argparse.ArgumentParser(
        description='Webcam Gesture Controlled Fighting Game',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Run with default settings
  python main.py --camera 1         # Use camera ID 1
  python main.py --no-keyboard      # Test mode (no keyboard output)
  python main.py --fps 20           # Lower FPS for slower computers
        """
    )
    
    parser.add_argument('--camera', type=int, default=0,
                       help='Camera device ID (default: 0)')
    parser.add_argument('--fps', type=int, default=30,
                       help='Target FPS (default: 30)')
    parser.add_argument('--no-keyboard', action='store_true',
                       help='Disable keyboard output (test mode)')
    parser.add_argument('--no-mirror', action='store_true',
                       help='Disable mirroring of camera feed')
    
    args = parser.parse_args()
    
    # Create and run controller
    controller = GestureGameController(
        camera_id=args.camera,
        target_fps=args.fps,
        enable_keyboard=not args.no_keyboard,
        mirror_display=not args.no_mirror
    )
    
    controller.run()


if __name__ == "__main__":
    main()
