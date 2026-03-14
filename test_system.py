"""
Test Script for Gesture Controller
Run this to verify all components are working correctly.
"""

import sys
import time

def print_header(text):
    print("\n" + "=" * 60)
    print(f" {text}")
    print("=" * 60)

def print_status(name, status, details=""):
    symbol = "✓" if status else "✗"
    color_status = "PASS" if status else "FAIL"
    print(f"  [{symbol}] {name}: {color_status} {details}")
    return status

def test_imports():
    """Test that all required packages can be imported."""
    print_header("TESTING PACKAGE IMPORTS")
    
    all_passed = True
    
    # Test OpenCV
    try:
        import cv2
        version = cv2.__version__
        all_passed &= print_status("OpenCV", True, f"(version {version})")
    except ImportError as e:
        all_passed &= print_status("OpenCV", False, f"- {e}")
    
    # Test MediaPipe
    try:
        import mediapipe as mp
        version = mp.__version__
        all_passed &= print_status("MediaPipe", True, f"(version {version})")
    except ImportError as e:
        all_passed &= print_status("MediaPipe", False, f"- {e}")
    
    # Test PyAutoGUI
    try:
        import pyautogui
        version = pyautogui.__version__
        all_passed &= print_status("PyAutoGUI", True, f"(version {version})")
    except ImportError as e:
        all_passed &= print_status("PyAutoGUI", False, f"- {e}")
    
    # Test NumPy
    try:
        import numpy as np
        version = np.__version__
        all_passed &= print_status("NumPy", True, f"(version {version})")
    except ImportError as e:
        all_passed &= print_status("NumPy", False, f"- {e}")
    
    return all_passed

def test_camera():
    """Test that the camera can be accessed."""
    print_header("TESTING CAMERA ACCESS")
    
    try:
        import cv2
        
        # Try to open camera
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print_status("Camera Open", False, "- Could not open camera")
            print("\n  Possible solutions:")
            print("    - Check if webcam is connected")
            print("    - Close other apps using the camera")
            print("    - Try running as Administrator")
            return False
        
        print_status("Camera Open", True)
        
        # Try to read a frame
        ret, frame = cap.read()
        if not ret or frame is None:
            print_status("Frame Capture", False, "- Could not read frame")
            cap.release()
            return False
        
        height, width = frame.shape[:2]
        print_status("Frame Capture", True, f"({width}x{height})")
        
        cap.release()
        return True
        
    except Exception as e:
        print_status("Camera Test", False, f"- {e}")
        return False

def test_mediapipe_pose():
    """Test MediaPipe pose detection."""
    print_header("TESTING MEDIAPIPE POSE DETECTION")
    
    try:
        import cv2
        import mediapipe as mp
        
        # Initialize pose detector
        mp_pose = mp.solutions.pose
        pose = mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        print_status("Pose Model Load", True)
        
        # Open camera and test detection
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print_status("Camera for Pose Test", False)
            return False
        
        print("\n  Testing pose detection (5 frames)...")
        detections = 0
        
        for i in range(5):
            ret, frame = cap.read()
            if not ret:
                continue
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb_frame)
            
            if results.pose_landmarks:
                detections += 1
                print(f"    Frame {i+1}: Pose detected ({len(results.pose_landmarks.landmark)} landmarks)")
            else:
                print(f"    Frame {i+1}: No pose detected (make sure you're visible)")
            
            time.sleep(0.2)
        
        cap.release()
        pose.close()
        
        if detections > 0:
            print_status("Pose Detection", True, f"({detections}/5 frames)")
            return True
        else:
            print_status("Pose Detection", False, "- No poses detected")
            print("\n  Tips:")
            print("    - Make sure your upper body is visible to the camera")
            print("    - Ensure good lighting")
            return False
            
    except Exception as e:
        print_status("MediaPipe Test", False, f"- {e}")
        return False

def test_keyboard_controller():
    """Test keyboard controller (without actual key presses)."""
    print_header("TESTING KEYBOARD CONTROLLER")
    
    try:
        from keyboard_controller import KeyboardController
        
        controller = KeyboardController()
        print_status("Controller Init", True)
        
        # Test key mapping
        expected_keys = ['punch', 'kick', 'block']
        mapping_ok = all(k in controller.key_mapping for k in expected_keys)
        print_status("Key Mapping", mapping_ok, f"({controller.key_mapping})")
        
        # Test cooldown setting
        controller.set_cooldown(0.5)
        print_status("Cooldown Setting", True)
        
        return True
        
    except Exception as e:
        print_status("Keyboard Controller", False, f"- {e}")
        return False

def test_gesture_detector():
    """Test gesture detector initialization."""
    print_header("TESTING GESTURE DETECTOR")
    
    try:
        from gesture_detector import GestureDetector
        
        detector = GestureDetector()
        print_status("Detector Init", True)
        
        # Check thresholds
        has_thresholds = len(detector.thresholds) > 0
        print_status("Thresholds Loaded", has_thresholds, f"({len(detector.thresholds)} thresholds)")
        
        detector.release()
        return True
        
    except Exception as e:
        print_status("Gesture Detector", False, f"- {e}")
        return False

def run_quick_demo():
    """Run a quick demo to show everything working."""
    print_header("QUICK DEMO (Press 'Q' to quit)")
    
    try:
        import cv2
        from gesture_detector import GestureDetector
        
        detector = GestureDetector()
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("  Could not open camera for demo")
            return
        
        print("\n  Demo running... Perform gestures to test detection!")
        print("  - PUNCH: Extend arm forward")
        print("  - KICK: Raise your knee")
        print("  - BLOCK: Raise both hands above shoulders")
        print("\n  Press 'Q' in the window to quit\n")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            gesture, annotated_frame = detector.process_frame(frame)
            
            if gesture:
                print(f"  >>> Detected: {gesture.upper()}")
            
            cv2.imshow('Gesture Test Demo', annotated_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        detector.release()
        print("\n  Demo ended")
        
    except Exception as e:
        print(f"  Demo error: {e}")

def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print(" GESTURE CONTROLLER - SYSTEM TEST")
    print("=" * 60)
    print(f" Python version: {sys.version}")
    print(f" Platform: {sys.platform}")
    
    results = []
    
    # Run tests
    results.append(("Package Imports", test_imports()))
    results.append(("Camera Access", test_camera()))
    results.append(("MediaPipe Pose", test_mediapipe_pose()))
    results.append(("Keyboard Controller", test_keyboard_controller()))
    results.append(("Gesture Detector", test_gesture_detector()))
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for _, status in results if status)
    total = len(results)
    
    for name, status in results:
        symbol = "✓" if status else "✗"
        print(f"  [{symbol}] {name}")
    
    print(f"\n  Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n  🎉 All tests passed! System is ready.")
        print("\n  Run the demo? (y/n): ", end="")
        
        try:
            response = input().strip().lower()
            if response == 'y':
                run_quick_demo()
        except:
            pass
        
        print("\n  To start the full controller, run:")
        print("    python main.py")
    else:
        print("\n  ⚠️ Some tests failed. Please fix the issues above.")
        print("  Common solutions:")
        print("    - pip install -r requirements.txt")
        print("    - Check camera connection")
        print("    - Run as Administrator")
    
    print()

if __name__ == "__main__":
    main()
