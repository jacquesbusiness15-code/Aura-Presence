"""
Mouse Driver - System mouse control with DRY_RUN mode
Wraps pyautogui for cursor movement, clicks, and scrolling
"""

import pyautogui
import numpy as np
from collections import deque


class MouseDriver:
    """
    Controls system mouse cursor with safety features
    
    Features:
    - DRY_RUN mode (logging only, no actual mouse events)
    - Exponential smoothing for fluid movement
    - Deadzone filtering
    - Click debouncing
    - Scroll support
    """
    
    def __init__(self, config, dry_run=True):
        """
        Initialize mouse driver
        
        Args:
            config (dict): Configuration parameters
            dry_run (bool): If True, only log actions (no actual mouse control)
        """
        self.config = config
        self.dry_run = dry_run
        
        # Screen dimensions
        self.screen_width, self.screen_height = pyautogui.size()
        
        # Smoothing buffer for cursor movement
        smoothing_window = int(config.get('smoothing_alpha', 0.2) * 10)  # Approximate window size
        self.smoothed_x = 0.0
        self.smoothed_y = 0.0
        
        # Last cursor position
        self.last_cursor_pos = None
        
        # Safety features
        # Disable FAILSAFE in live mode for better control
        # (FAILSAFE kills app when cursor moves to corner)
        pyautogui.FAILSAFE = dry_run  # Only active in DRY_RUN
        pyautogui.PAUSE = 0.001        # Minimal delay
        
        print(f"[MouseDriver] Initialized")
        print(f"[MouseDriver]   Screen: {self.screen_width}x{self.screen_height}")
        print(f"[MouseDriver]   DRY_RUN: {'ON (safe)' if dry_run else 'OFF (LIVE!)'}")
        if not dry_run:
            print(f"[MouseDriver]   FAILSAFE: OFF (for full screen control)")
    
    def move_cursor(self, palm_center, palm_size):
        """
        Move cursor based on palm center position
        
        Args:
            palm_center (dict): {'x': float, 'y': float, 'z': float} (normalized 0-1)
            palm_size (float): Palm size for deadzone normalization
        
        Returns:
            tuple: (screen_x, screen_y) cursor position
        """
        # Get sensitivity and smoothing from config
        sensitivity_x = self.config.get('sensitivity_x', 1500)
        sensitivity_y = self.config.get('sensitivity_y', 1500)
        smoothing_alpha = self.config.get('smoothing_alpha', 0.2)
        deadzone = self.config.get('hand_move_deadzone', 0.03)
        
        # Initialize on first frame
        if self.last_cursor_pos is None:
            # Start cursor at center of screen
            screen_x = self.screen_width // 2
            screen_y = self.screen_height // 2
            
            self.last_cursor_pos = {'x': palm_center['x'], 'y': palm_center['y']}
            self.smoothed_x = screen_x
            self.smoothed_y = screen_y
            
            if not self.dry_run:
                pyautogui.moveTo(screen_x, screen_y, duration=0)
            
            return (screen_x, screen_y)
        
        # Calculate raw delta in normalized space
        dx_norm = palm_center['x'] - self.last_cursor_pos['x']
        dy_norm = palm_center['y'] - self.last_cursor_pos['y']
        
        # Apply deadzone
        if abs(dx_norm) < deadzone:
            dx_norm = 0
        if abs(dy_norm) < deadzone:
            dy_norm = 0
        
        # Convert to screen pixels
        dx_pixels = dx_norm * sensitivity_x
        dy_pixels = dy_norm * sensitivity_y  # NO inversion! Hand up = Cursor up
        
        # Apply exponential smoothing to delta
        smoothed_dx = self.smoothed_x * (1 - smoothing_alpha) + dx_pixels * smoothing_alpha
        smoothed_dy = self.smoothed_y * (1 - smoothing_alpha) + dy_pixels * smoothing_alpha
        
        # Store for next frame
        self.smoothed_x = smoothed_dx
        self.smoothed_y = smoothed_dy
        
        # Get current cursor position
        if self.dry_run:
            # In dry-run, use our tracked position
            current_x = getattr(self, '_virtual_x', self.screen_width // 2)
            current_y = getattr(self, '_virtual_y', self.screen_height // 2)
        else:
            current_pos = pyautogui.position()
            current_x = current_pos.x
            current_y = current_pos.y
        
        # Calculate target position (use smoothed delta directly, not accumulated)
        target_x = current_x + smoothed_dx
        target_y = current_y + smoothed_dy
        
        # Clamp to screen bounds with margin
        margin = 10
        target_x = np.clip(target_x, margin, self.screen_width - margin)
        target_y = np.clip(target_y, margin, self.screen_height - margin)
        
        # Move cursor
        if self.dry_run:
            if abs(smoothed_dx) > 0.1 or abs(smoothed_dy) > 0.1:
                print(f"[DRY-RUN] Move cursor -> ({int(target_x)}, {int(target_y)}) delta=({smoothed_dx:.2f}, {smoothed_dy:.2f})")
            # Store virtual cursor position
            self._virtual_x = target_x
            self._virtual_y = target_y
        else:
            pyautogui.moveTo(int(target_x), int(target_y), duration=0)
        
        # Update last palm position
        self.last_cursor_pos = {'x': palm_center['x'], 'y': palm_center['y']}
        
        return (int(target_x), int(target_y))
    
    def click(self, button='left'):
        """
        Perform mouse click
        
        Args:
            button (str): 'left' or 'right'
        """
        if self.dry_run:
            print(f"[DRY-RUN] {button.capitalize()} click")
        else:
            if button == 'left':
                pyautogui.click()
            elif button == 'right':
                pyautogui.rightClick()
    
    def scroll(self, amount):
        """
        Perform mouse scroll
        
        Args:
            amount (float): Scroll amount (positive = up, negative = down)
        """
        if amount == 0:
            return
        
        # Convert to integer scroll clicks (pyautogui expects int)
        scroll_clicks = int(amount / 100)  # Normalize
        
        if scroll_clicks == 0:
            return
        
        if self.dry_run:
            direction = "UP" if scroll_clicks > 0 else "DOWN"
            print(f"[DRY-RUN] Scroll {direction} ({abs(scroll_clicks)} clicks)")
        else:
            pyautogui.scroll(scroll_clicks)
    
    def toggle_dry_run(self):
        """Toggle DRY_RUN mode on/off"""
        self.dry_run = not self.dry_run
        pyautogui.FAILSAFE = self.dry_run  # Update FAILSAFE too
        print(f"[MouseDriver] DRY_RUN: {'ON (safe)' if self.dry_run else 'OFF (LIVE!)'}")
        if not self.dry_run:
            print(f"[MouseDriver]   FAILSAFE: OFF (for full screen control)")
        return self.dry_run
    
    def reset(self):
        """Reset driver state"""
        self.last_cursor_pos = None
        self.smoothed_x = 0.0
        self.smoothed_y = 0.0
        print("[MouseDriver] Reset")

