"""
Configuration Manager - Load, save, and validate JSON configuration
Provides default values and runtime parameter updates
"""

import json
import os
from copy import deepcopy


class ConfigManager:
    """
    Manages application configuration with JSON persistence
    """
    
    # Default configuration values
    DEFAULT_CONFIG = {
        # Core behavior
        "dry_run": True,
        
        # Cursor movement
        "sensitivity_x": 1500,
        "sensitivity_y": 1500,
        "smoothing_alpha": 0.3,
        "hand_move_deadzone": 0.03,
        
        # NEW: 3-State Finger Curl Detection
        "finger_curl_extended_ratio": 0.65,
        "finger_curl_extended_angle": 140.0,
        "finger_curl_fully_curled_ratio": 0.30,
        "finger_curl_fully_curled_angle": 70.0,
        
        # NEW: Thumb-specific curl thresholds
        "thumb_curl_extended_ratio": 0.55,
        "thumb_curl_fully_curled_ratio": 0.25,
        "thumb_curl_extended_angle": 120.0,
        "thumb_curl_fully_curled_angle": 60.0,
        
        # NEW: Thumb X-angle classification
        "thumb_angle_tolerance": 22.5,
        
        # Parallel finger detection
        "parallel_angle_threshold": 20.0,
        
        # NEW: Temporal smoothing
        "state_history_frames": 3,
        
        # Click behavior
        "clickDebounceMs": 150,
        "clickHoldForDragMs": 500,
        
        # Scroll behavior
        "scroll_threshold": 0.02,
        "scroll_gain": 1000,
        
        # WebSocket IPC
        "websocket_port": 8765,
        "websocket_broadcast_hz": 10,
        
        # Calibration
        "calibration_frames": 60,
        
        # MediaPipe
        "mediapipe_confidence": 0.5,
        "mediapipe_num_hands": 1,
        
        # Debug/Display
        "show_debug_overlay": True,
        "show_fps": True,
        "camera_width": 640,
        "camera_height": 480
    }
    
    def __init__(self, config_file='config.json'):
        """
        Initialize configuration manager
        
        Args:
            config_file (str): Path to JSON config file
        """
        self.config_file = config_file
        self.config = deepcopy(self.DEFAULT_CONFIG)
        self.load()
    
    def load(self):
        """
        Load configuration from JSON file
        If file doesn't exist, use defaults and create file
        
        Returns:
            dict: Loaded configuration
        """
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                
                # Merge with defaults (add any new keys from defaults)
                self.config = {**self.DEFAULT_CONFIG, **loaded_config}
                
                print(f"[Config] Loaded from {self.config_file}")
                return self.config
            
            except json.JSONDecodeError as e:
                print(f"[Config] Error parsing {self.config_file}: {e}")
                print("[Config] Using default configuration")
                self.config = deepcopy(self.DEFAULT_CONFIG)
                return self.config
            
            except Exception as e:
                print(f"[Config] Error loading {self.config_file}: {e}")
                print("[Config] Using default configuration")
                self.config = deepcopy(self.DEFAULT_CONFIG)
                return self.config
        else:
            # File doesn't exist, create with defaults
            print(f"[Config] File not found: {self.config_file}")
            print("[Config] Creating with default values")
            self.config = deepcopy(self.DEFAULT_CONFIG)
            self.save()
            return self.config
    
    def save(self):
        """
        Save current configuration to JSON file
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            
            print(f"[Config] Saved to {self.config_file}")
            return True
        
        except Exception as e:
            print(f"[Config] Error saving to {self.config_file}: {e}")
            return False
    
    def get(self, key, default=None):
        """
        Get configuration value by key
        
        Args:
            key (str): Configuration key
            default: Default value if key not found
            
        Returns:
            Value for key, or default if not found
        """
        return self.config.get(key, default)
    
    def set(self, key, value):
        """
        Set configuration value (runtime update, not persisted until save())
        
        Args:
            key (str): Configuration key
            value: Value to set
        """
        self.config[key] = value
    
    def update(self, updates):
        """
        Update multiple configuration values
        
        Args:
            updates (dict): Dictionary of key-value pairs to update
        """
        self.config.update(updates)
    
    def reset_to_defaults(self):
        """
        Reset configuration to default values
        
        Returns:
            dict: Default configuration
        """
        self.config = deepcopy(self.DEFAULT_CONFIG)
        print("[Config] Reset to defaults")
        return self.config
    
    def get_all(self):
        """
        Get entire configuration dictionary
        
        Returns:
            dict: Current configuration
        """
        return deepcopy(self.config)
    
    def validate(self):
        """
        Validate configuration values are within acceptable ranges
        
        Returns:
            tuple: (is_valid: bool, errors: list)
        """
        errors = []
        
        # Validate numeric ranges
        validations = [
            ('sensitivity_x', 100, 10000, "Sensitivity X must be between 100 and 10000"),
            ('sensitivity_y', 100, 10000, "Sensitivity Y must be between 100 and 10000"),
            ('smoothing_alpha', 0.0, 1.0, "Smoothing alpha must be between 0.0 and 1.0"),
            ('hand_move_deadzone', 0.0, 0.2, "Hand move deadzone must be between 0.0 and 0.2"),
            ('R_ext_threshold', 0.3, 1.0, "Extension ratio threshold must be between 0.3 and 1.0"),
            ('R_curl_threshold', 0.1, 0.8, "Curl ratio threshold must be between 0.1 and 0.8"),
            ('angle_ext_threshold', 30.0, 180.0, "Extension angle must be between 30 and 180 degrees"),
            ('angle_curl_threshold', 0.0, 120.0, "Curl angle must be between 0 and 120 degrees"),
            ('parallel_angle_threshold', 5.0, 60.0, "Parallel angle threshold must be between 5 and 60 degrees"),
            ('clickDebounceMs', 50, 1000, "Click debounce must be between 50 and 1000 ms"),
            ('clickHoldForDragMs', 200, 2000, "Click hold for drag must be between 200 and 2000 ms"),
            ('scroll_threshold', 0.0, 0.1, "Scroll threshold must be between 0.0 and 0.1"),
            ('scroll_gain', 100, 5000, "Scroll gain must be between 100 and 5000"),
            ('websocket_port', 1024, 65535, "WebSocket port must be between 1024 and 65535"),
            ('websocket_broadcast_hz', 1, 60, "Broadcast Hz must be between 1 and 60"),
            ('calibration_frames', 10, 300, "Calibration frames must be between 10 and 300"),
            ('mediapipe_confidence', 0.0, 1.0, "MediaPipe confidence must be between 0.0 and 1.0"),
        ]
        
        for key, min_val, max_val, error_msg in validations:
            value = self.config.get(key)
            if value is not None and (value < min_val or value > max_val):
                errors.append(f"{error_msg} (got {value})")
        
        # Validate logical constraints
        if self.config.get('R_curl_threshold', 0) >= self.config.get('R_ext_threshold', 1):
            errors.append("Curl threshold must be less than extension threshold")
        
        if self.config.get('angle_curl_threshold', 0) >= self.config.get('angle_ext_threshold', 180):
            errors.append("Curl angle must be less than extension angle")
        
        is_valid = len(errors) == 0
        return (is_valid, errors)
    
    def print_config(self):
        """Print current configuration in a readable format"""
        print("\n" + "="*60)
        print("Current Configuration")
        print("="*60)
        
        # Group by category
        categories = {
            "Core": ["dry_run"],
            "Cursor Movement": ["sensitivity_x", "sensitivity_y", "smoothing_alpha", "hand_move_deadzone"],
            "Finger Detection": ["R_ext_threshold", "R_curl_threshold", "angle_ext_threshold", "angle_curl_threshold"],
            "Clicks": ["clickDebounceMs", "clickHoldForDragMs"],
            "Scroll": ["scroll_threshold", "scroll_gain"],
            "WebSocket": ["websocket_port", "websocket_broadcast_hz"],
            "Calibration": ["calibration_frames"],
            "MediaPipe": ["mediapipe_confidence", "mediapipe_num_hands"],
            "Display": ["show_debug_overlay", "show_fps", "camera_width", "camera_height"]
        }
        
        for category, keys in categories.items():
            print(f"\n{category}:")
            for key in keys:
                value = self.config.get(key, "N/A")
                print(f"  {key}: {value}")
        
        print("\n" + "="*60 + "\n")

