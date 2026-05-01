"""
Cursor Controller Module
Controls system mouse cursor with smoothing and dry-run mode for safe testing
"""

import pyautogui
import numpy as np
from collections import deque


class CursorController:
    def __init__(self, dry_run=True, smoothing_window=5, sensitivity=1.0, deadzone=0.02):
        """
        Initialize cursor controller
        
        Args:
            dry_run: If True, only log movements without actually moving cursor (SAFE!)
            smoothing_window: Number of positions to average for smooth movement
            sensitivity: Cursor speed multiplier (0.5 - 3.0)
            deadzone: Minimum movement threshold to ignore micro-movements
        """
        self.dry_run = dry_run
        self.sensitivity = sensitivity
        self.deadzone = deadzone
        self.screen_width, self.screen_height = pyautogui.size()
        self.smoothing_buffer = deque(maxlen=smoothing_window)
        self.last_position = None
        self.last_click_state = False  # Track click state for debouncing
        self.last_right_click_state = False  # Track right-click state
        self.is_dragging = False  # Track drag state
        self.last_double_click_time = 0  # For double-click detection
        
        # Safety features
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        pyautogui.PAUSE = 0.01     # Minimal delay between actions
        
        print(f"Cursor Controller initialisiert")
        print(f"    Screen: {self.screen_width}x{self.screen_height}")
        print(f"    Sensitivity: {sensitivity}x")
        print(f"    Smoothing: {smoothing_window} frames")
        print(f"    Deadzone: {deadzone*100:.1f}%")
        print(f"    Dry-Run: {'AN (sicher - bewegt Cursor NICHT)' if dry_run else 'AUS (bewegt echten Cursor!)'}")
    
    def move(self, normalized_x, normalized_y):
        """
        Move cursor based on normalized coordinates (0-1 range)
        
        Args:
            normalized_x: X position (0.0 = left, 1.0 = right)
            normalized_y: Y position (0.0 = top, 1.0 = bottom)
        """
        # Add to smoothing buffer
        self.smoothing_buffer.append((normalized_x, normalized_y))
        
        # Calculate smoothed average
        avg_x = np.mean([p[0] for p in self.smoothing_buffer])
        avg_y = np.mean([p[1] for p in self.smoothing_buffer])
        
        # Apply deadzone (ignore micro-movements)
        if self.last_position:
            dx = abs(avg_x - self.last_position[0])
            dy = abs(avg_y - self.last_position[1])
            if dx < self.deadzone and dy < self.deadzone:
                return  # Movement too small, ignore
        
        # Map to screen coordinates with sensitivity
        target_x = int(avg_x * self.screen_width)
        target_y = int(avg_y * self.screen_height)
        
        # Apply sensitivity if moving (not first position)
        if self.last_position:
            delta_x = (target_x - self.last_position[0]) * self.sensitivity
            delta_y = (target_y - self.last_position[1]) * self.sensitivity
            target_x = int(self.last_position[0] + delta_x)
            target_y = int(self.last_position[1] + delta_y)
        
        # Clamp to screen bounds
        target_x = max(0, min(target_x, self.screen_width - 1))
        target_y = max(0, min(target_y, self.screen_height - 1))
        
        if self.dry_run:
            # DRY-RUN: Only log, don't move cursor
            print(f"[DRY-RUN] Cursor -> ({target_x:4d}, {target_y:4d})")
        else:
            # LIVE: Actually move the system cursor
            pyautogui.moveTo(target_x, target_y, duration=0)
        
        self.last_position = (target_x, target_y)
    
    def toggle_dry_run(self):
        """Toggle dry-run mode on/off"""
        self.dry_run = not self.dry_run
        status = "AN (sicher)" if self.dry_run else "AUS (LIVE!)"
        print(f"\n{'='*60}")
        print(f"Dry-Run Mode: {status}")
        print(f"{'='*60}\n")
        return self.dry_run
    
    def click(self, is_clicking):
        """
        Perform mouse click (respects dry-run mode)
        Uses debouncing to prevent multiple clicks
        
        Args:
            is_clicking: True if click gesture is detected
        """
        import time
        
        # Debounce: Only click on rising edge (False -> True)
        if is_clicking and not self.last_click_state:
            if self.dry_run:
                print("[DRY-RUN] Click")
            else:
                pyautogui.click()
                
                # Check for double-click (within 500ms)
                current_time = time.time()
                if current_time - self.last_double_click_time < 0.5:
                    if not self.dry_run:
                        pyautogui.click()  # Second click for double-click
                    print("[DOUBLE-CLICK]" if not self.dry_run else "[DRY-RUN] Double-Click")
                    self.last_double_click_time = 0  # Reset
                else:
                    self.last_double_click_time = current_time
        
        self.last_click_state = is_clicking
    
    def right_click(self, is_right_clicking):
        """
        Perform right-click (respects dry-run mode)
        
        Args:
            is_right_clicking: True if right-click gesture detected
        """
        # Debounce: Only click on rising edge
        if is_right_clicking and not self.last_right_click_state:
            if self.dry_run:
                print("[DRY-RUN] Right-Click")
            else:
                pyautogui.rightClick()
        
        self.last_right_click_state = is_right_clicking
    
    def scroll(self, scroll_amount):
        """
        Perform scroll action (respects dry-run mode)
        
        Args:
            scroll_amount: Amount to scroll (negative = down, positive = up)
        """
        if scroll_amount != 0:
            if self.dry_run:
                direction = "UP" if scroll_amount > 0 else "DOWN"
                print(f"[DRY-RUN] Scroll {direction} ({abs(scroll_amount)} pixels)")
            else:
                pyautogui.scroll(scroll_amount)
    
    def drag(self, is_dragging):
        """
        Handle drag state (mouse down/up for drag & drop)
        
        Args:
            is_dragging: True if drag gesture (fist) is active
        """
        # Start dragging
        if is_dragging and not self.is_dragging:
            if self.dry_run:
                print("[DRY-RUN] Drag START (mouse down)")
            else:
                pyautogui.mouseDown()
            self.is_dragging = True
        
        # Stop dragging
        elif not is_dragging and self.is_dragging:
            if self.dry_run:
                print("[DRY-RUN] Drag END (mouse up)")
            else:
                pyautogui.mouseUp()
            self.is_dragging = False

