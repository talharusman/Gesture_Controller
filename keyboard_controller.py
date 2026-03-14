"""
Keyboard Controller Module
Handles keyboard input simulation for game control using PyAutoGUI.
"""

import pyautogui
import time
from typing import Optional

# Disable PyAutoGUI's fail-safe (moving mouse to corner stops program)
# Enable this for safety during development
pyautogui.FAILSAFE = True

# Set PyAutoGUI to be faster
pyautogui.PAUSE = 0.01


class KeyboardController:
    """
    Controls keyboard input simulation for the fighting game.
    Maps gestures to specific keyboard keys.
    """
    
    # Default gesture to key mapping for Little Fighter 2
    DEFAULT_KEY_MAPPING = {
        'punch': 'j',
        'kick': 'k', 
        'block': 'l',
        'move_left': 'a',
        'move_right': 'd',
        'jump': 'w',
        'crouch': 's'
    }
    
    def __init__(self, key_mapping: Optional[dict] = None):
        """
        Initialize the keyboard controller.
        
        Args:
            key_mapping: Optional custom mapping of gestures to keys.
                        Uses default mapping if not provided.
        """
        self.key_mapping = key_mapping if key_mapping else self.DEFAULT_KEY_MAPPING.copy()
        
        # Track key states to prevent key spam
        self.key_states = {gesture: False for gesture in self.key_mapping}
        
        # Cooldown tracking to prevent rapid repeated inputs
        self.last_press_time = {gesture: 0 for gesture in self.key_mapping}
        self.cooldown_duration = 0.3  # 300ms cooldown between same gesture
        
        # Track currently held keys
        self.held_keys = set()
        
    def press_key(self, gesture: str, hold: bool = False) -> bool:
        """
        Press the key associated with a gesture.
        
        Args:
            gesture: The gesture name (e.g., 'punch', 'kick', 'block')
            hold: If True, holds the key down. If False, does a quick press.
            
        Returns:
            True if key was pressed, False if gesture not found or on cooldown.
        """
        if gesture not in self.key_mapping:
            return False
            
        current_time = time.time()
        
        # Check cooldown
        if current_time - self.last_press_time[gesture] < self.cooldown_duration:
            return False
            
        key = self.key_mapping[gesture]
        
        try:
            if hold:
                if key not in self.held_keys:
                    pyautogui.keyDown(key)
                    self.held_keys.add(key)
                    self.key_states[gesture] = True
                    print(f"[KEY PRESSED] '{key.upper()}' - Gesture: {gesture.upper()} (HOLDING)")
            else:
                pyautogui.press(key)
                self.key_states[gesture] = True
                print(f"[KEY PRESSED] '{key.upper()}' - Gesture: {gesture.upper()}")
                
            self.last_press_time[gesture] = current_time
            return True
            
        except Exception as e:
            print(f"Error pressing key '{key}' for gesture '{gesture}': {e}")
            return False
    
    def release_key(self, gesture: str) -> bool:
        """
        Release a held key associated with a gesture.
        
        Args:
            gesture: The gesture name
            
        Returns:
            True if key was released, False if gesture not found.
        """
        if gesture not in self.key_mapping:
            return False
            
        key = self.key_mapping[gesture]
        
        try:
            if key in self.held_keys:
                pyautogui.keyUp(key)
                self.held_keys.remove(key)
                print(f"[KEY RELEASED] '{key.upper()}' - Gesture: {gesture.upper()}")
            self.key_states[gesture] = False
            return True
            
        except Exception as e:
            print(f"Error releasing key '{key}' for gesture '{gesture}': {e}")
            return False
    
    def release_all_keys(self):
        """Release all currently held keys."""
        for key in list(self.held_keys):
            try:
                pyautogui.keyUp(key)
            except Exception as e:
                print(f"Error releasing key '{key}': {e}")
        self.held_keys.clear()
        self.key_states = {gesture: False for gesture in self.key_mapping}
    
    def tap_key(self, gesture: str, duration: float = 0.05) -> bool:
        """
        Tap a key with a specified duration.
        
        Args:
            gesture: The gesture name
            duration: How long to hold the key (in seconds)
            
        Returns:
            True if successful, False otherwise.
        """
        if gesture not in self.key_mapping:
            return False
            
        current_time = time.time()
        
        # Check cooldown
        if current_time - self.last_press_time[gesture] < self.cooldown_duration:
            return False
            
        key = self.key_mapping[gesture]
        
        try:
            pyautogui.keyDown(key)
            time.sleep(duration)
            pyautogui.keyUp(key)
            print(f"[KEY TAPPED] '{key.upper()}' - Gesture: {gesture.upper()} (duration: {duration}s)")
            self.last_press_time[gesture] = current_time
            return True
            
        except Exception as e:
            print(f"Error tapping key '{key}' for gesture '{gesture}': {e}")
            return False
    
    def set_cooldown(self, duration: float):
        """
        Set the cooldown duration between repeated gestures.
        
        Args:
            duration: Cooldown time in seconds
        """
        self.cooldown_duration = max(0.1, duration)  # Minimum 100ms
    
    def update_key_mapping(self, gesture: str, key: str) -> bool:
        """
        Update the key mapping for a specific gesture.
        
        Args:
            gesture: The gesture name
            key: The new key to map to
            
        Returns:
            True if updated, False if gesture doesn't exist.
        """
        if gesture in self.key_mapping:
            self.key_mapping[gesture] = key.lower()
            return True
        return False
    
    def add_gesture_mapping(self, gesture: str, key: str):
        """
        Add a new gesture to key mapping.
        
        Args:
            gesture: The gesture name
            key: The key to map to
        """
        self.key_mapping[gesture] = key.lower()
        self.key_states[gesture] = False
        self.last_press_time[gesture] = 0
    
    def get_active_keys(self) -> set:
        """
        Get the set of currently held keys.
        
        Returns:
            Set of key names that are currently held down.
        """
        return self.held_keys.copy()
    
    def is_gesture_active(self, gesture: str) -> bool:
        """
        Check if a gesture's key is currently active.
        
        Args:
            gesture: The gesture name
            
        Returns:
            True if the gesture's key is pressed/held.
        """
        return self.key_states.get(gesture, False)


# Test the keyboard controller
if __name__ == "__main__":
    print("Testing Keyboard Controller...")
    print("This will simulate key presses. Make sure a text editor is focused!")
    print("Starting in 3 seconds...")
    time.sleep(3)
    
    controller = KeyboardController()
    
    # Test each gesture
    print("Testing PUNCH (J key)...")
    controller.press_key('punch')
    time.sleep(0.5)
    
    print("Testing KICK (K key)...")
    controller.press_key('kick')
    time.sleep(0.5)
    
    print("Testing BLOCK (L key)...")
    controller.press_key('block')
    time.sleep(0.5)
    
    print("\nKeyboard Controller test complete!")
