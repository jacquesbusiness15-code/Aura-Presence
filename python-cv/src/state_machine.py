"""
Gesture State Machine - Finite State Machine for gesture recognition
Manages state transitions based on hand gestures and movement
"""

from enum import Enum
import time
import numpy as np
from gesture_engine import FingerCurlState


class GestureState(Enum):
    """Gesture recognition states"""
    IDLE = "IDLE"
    READY = "READY"
    POINTER_ACTIVE = "POINTER_ACTIVE"
    CLICK_PENDING_INDEX = "CLICK_PENDING_INDEX"
    CLICK_PENDING_MIDDLE = "CLICK_PENDING_MIDDLE"
    SCROLL_ACTIVE = "SCROLL_ACTIVE"
    IGNORED = "IGNORED"


class GestureStateMachine:
    """
    Finite State Machine for gesture recognition
    
    States:
    - IDLE: No hand detected or no valid gesture
    - READY: Index+Middle extended, waiting for movement
    - POINTER_ACTIVE: Cursor actively following palm movement
    - CLICK_PENDING_INDEX: Index curl detected, debouncing
    - CLICK_PENDING_MIDDLE: Middle curl detected, debouncing
    - SCROLL_ACTIVE: Thumb+Index+Middle extended, vertical movement
    - IGNORED: Fist or ambiguous state (suppress all input)
    """
    
    def __init__(self, config):
        """
        Initialize state machine
        
        Args:
            config (dict): Configuration with thresholds and timings
        """
        self.config = config
        self.state = GestureState.IDLE
        self.prev_state = None
        
        # Timers for debouncing
        self.timers = {}
        
        # Previous finger states for edge detection
        self.prev_finger_states = {}
        
        # Previous palm data
        self.prev_palm_center = None
        self.prev_palm_delta = 0.0
        
        # Frame counters for stability checks
        self.deadzone_frame_counter = 0
        self.ignored_frame_counter = 0
        
        # Timestamp tracking
        self.last_update_time = time.time()
        
        print("[FSM] State Machine initialized")
    
    def update(self, gesture_data):
        """
        Update state machine with new gesture data
        
        Args:
            gesture_data (dict): Output from GestureEngine.process_landmarks()
                {
                    'palm_center': dict,
                    'palm_size': float,
                    'palm_delta': float,
                    'fingers': dict,
                    'is_fist': bool,
                    'frame_count': int
                }
        
        Returns:
            dict: State machine output
                {
                    'state': str,
                    'action': str or None,
                    'palm_center': dict,
                    'palm_delta': float,
                    'scroll_amount': float or None
                }
        """
        current_time = time.time()
        dt = current_time - self.last_update_time
        self.last_update_time = current_time
        self._last_dt = dt  # Store for use in parallel scroll calculation
        
        fingers = gesture_data['fingers']
        palm_center = gesture_data['palm_center']
        palm_delta = gesture_data['palm_delta']
        palm_size = gesture_data['palm_size']
        is_fist = gesture_data['is_fist']
        
        # Normalize palm_delta by palm_size
        normalized_delta = palm_delta / palm_size if palm_size > 0 else 0.0
        
        # Store for next update
        self.prev_palm_center = palm_center
        self.prev_palm_delta = normalized_delta
        
        # Initialize output
        output = {
            'state': self.state.value,
            'prev_state': self.prev_state.value if self.prev_state else None,
            'action': None,
            'palm_center': palm_center,
            'palm_delta': normalized_delta,
            'palm_size': palm_size,
            'scroll_amount': None,
            'fingers': fingers,
            'is_fist': is_fist
        }
        
        # State transition logic
        if self.state == GestureState.IDLE:
            output = self._handle_idle(fingers, is_fist, normalized_delta, output)
        
        elif self.state == GestureState.READY:
            output = self._handle_ready(fingers, is_fist, normalized_delta, palm_center, dt, output)
        
        elif self.state == GestureState.POINTER_ACTIVE:
            output = self._handle_pointer_active(fingers, is_fist, normalized_delta, output)
        
        elif self.state == GestureState.CLICK_PENDING_INDEX:
            output = self._handle_click_pending_index(fingers, output)
        
        elif self.state == GestureState.CLICK_PENDING_MIDDLE:
            output = self._handle_click_pending_middle(fingers, output)
        
        elif self.state == GestureState.SCROLL_ACTIVE:
            output = self._handle_scroll_active(fingers, normalized_delta, palm_center, dt, output)
        
        elif self.state == GestureState.IGNORED:
            output = self._handle_ignored(is_fist, output)
        
        # Store previous finger states for next frame
        self.prev_finger_states = fingers
        
        return output
    
    def _handle_idle(self, fingers, is_fist, normalized_delta, output):
        """Handle IDLE state transitions"""
        # IDLE → READY: Index AND Middle EXTENDED (not half_curled) AND NOT fist
        index_extended = fingers['index']['curl_state'] == FingerCurlState.EXTENDED
        middle_extended = fingers['middle']['curl_state'] == FingerCurlState.EXTENDED
        
        if index_extended and middle_extended and not is_fist:
            self._transition_to(GestureState.READY)
            output['state'] = self.state.value
        
        return output
    
    def _handle_ready(self, fingers, is_fist, normalized_delta, palm_center, dt, output):
        """Handle READY state transitions"""
        deadzone = self.config.get('hand_move_deadzone', 0.03)
        
        index_extended = fingers['index']['curl_state'] == FingerCurlState.EXTENDED
        middle_extended = fingers['middle']['curl_state'] == FingerCurlState.EXTENDED
        
        # READY → IGNORED: Fist detected
        if is_fist:
            self._transition_to(GestureState.IGNORED)
            output['state'] = self.state.value
            return output
        
        # READY → IDLE: Index or Middle not extended
        if not index_extended or not middle_extended:
            self._transition_to(GestureState.IDLE)
            output['state'] = self.state.value
            return output
        
        # READY → SCROLL_ACTIVE: Thumb+Index parallel BUT Middle NOT extended
        # (If middle is also extended, we go to POINTER_ACTIVE for cursor control)
        if self._is_scroll_gesture(fingers) and not middle_extended:
            self._transition_to(GestureState.SCROLL_ACTIVE)
            output['state'] = self.state.value
            return output
        
        # READY → POINTER_ACTIVE: Significant hand movement
        if normalized_delta > deadzone:
            self._transition_to(GestureState.POINTER_ACTIVE)
            output['state'] = self.state.value
        
        return output
    
    def _handle_pointer_active(self, fingers, is_fist, normalized_delta, output):
        """Handle POINTER_ACTIVE state transitions and parallel scroll execution"""
        deadzone = self.config.get('hand_move_deadzone', 0.03)
        
        index_extended = fingers['index']['curl_state'] == FingerCurlState.EXTENDED
        middle_extended = fingers['middle']['curl_state'] == FingerCurlState.EXTENDED
        
        # POINTER_ACTIVE → IGNORED: Fist detected
        if is_fist:
            self._transition_to(GestureState.IGNORED)
            output['state'] = self.state.value
            return output
        
        # POINTER_ACTIVE → IDLE: Index or Middle not extended
        if not index_extended or not middle_extended:
            self._transition_to(GestureState.IDLE)
            output['state'] = self.state.value
            return output
        
        # NEW: Check for scroll gesture WITHOUT state transition
        # If thumb+index are parallel, calculate scroll in parallel with cursor movement
        if self._is_scroll_gesture(fingers):
            # Calculate vertical scroll velocity (parallel execution!)
            if self.prev_palm_center is not None:
                dy = output['palm_center']['y'] - self.prev_palm_center['y']
                # Use time delta from last frame
                dt = 0.033  # Approximate frame time, will be overridden by actual dt
                if hasattr(self, '_last_dt'):
                    dt = self._last_dt
                
                if dt > 0:
                    vy = dy / dt  # Vertical velocity
                    
                    scroll_threshold = self.config.get('scroll_threshold', 0.02)
                    scroll_gain = self.config.get('scroll_gain', 1000)
                    
                    # Natural mapping: hand up → scroll up, hand down → scroll down
                    if vy < -scroll_threshold:  # Hand moving UP (negative Y)
                        output['scroll_amount'] = abs(vy) * scroll_gain  # Scroll UP (positive)
                    elif vy > scroll_threshold:  # Hand moving DOWN (positive Y)
                        output['scroll_amount'] = -abs(vy) * scroll_gain   # Scroll DOWN (negative)
            
            # If middle finger is NOT extended, transition to SCROLL_ACTIVE
            # (Pure scroll mode without cursor movement)
            if not middle_extended:
                self._transition_to(GestureState.SCROLL_ACTIVE)
                output['state'] = self.state.value
                return output
        
        # Check for click gestures (edge-triggered: EXTENDED → HALF_CURLED or FULLY_CURLED)
        index_curl_transition = self._detect_curl_transition('index', fingers)
        middle_curl_transition = self._detect_curl_transition('middle', fingers)
        
        # DEBUG: Log curl transitions
        if index_curl_transition:
            print(f"[FSM] Index curl detected! Middle extended: {middle_extended}")
        if middle_curl_transition:
            print(f"[FSM] Middle curl detected! Index extended: {index_extended}")
        
        if index_curl_transition and middle_extended:
            self._transition_to(GestureState.CLICK_PENDING_INDEX)
            output['state'] = self.state.value
            return output
        
        if middle_curl_transition and index_extended:
            self._transition_to(GestureState.CLICK_PENDING_MIDDLE)
            output['state'] = self.state.value
            return output
        
        # POINTER_ACTIVE → READY: Below deadzone for 2 frames (stability)
        if normalized_delta < deadzone:
            self.deadzone_frame_counter += 1
            if self.deadzone_frame_counter >= 2:
                self._transition_to(GestureState.READY)
                output['state'] = self.state.value
        else:
            self.deadzone_frame_counter = 0
        
        return output
    
    def _handle_click_pending_index(self, fingers, output):
        """Handle CLICK_PENDING_INDEX state (left click debounce)"""
        # Check if debounce timer expired
        if self._debounce_expired('click_index'):
            # Check if index is curled (NOT extended)
            index_curled = fingers['index']['curl_state'] != FingerCurlState.EXTENDED
            if index_curled:
                output['action'] = 'left_click'
                print("[FSM] Left click fired")
            
            # Transition back to READY
            self._transition_to(GestureState.READY)
            output['state'] = self.state.value
        
        return output
    
    def _handle_click_pending_middle(self, fingers, output):
        """Handle CLICK_PENDING_MIDDLE state (right click debounce)"""
        # Check if debounce timer expired
        if self._debounce_expired('click_middle'):
            # Check if middle is curled (NOT extended)
            middle_curled = fingers['middle']['curl_state'] != FingerCurlState.EXTENDED
            if middle_curled:
                output['action'] = 'right_click'
                print("[FSM] Right click fired")
            
            # Transition back to READY
            self._transition_to(GestureState.READY)
            output['state'] = self.state.value
        
        return output
    
    def _handle_scroll_active(self, fingers, normalized_delta, palm_center, dt, output):
        """Handle SCROLL_ACTIVE state"""
        middle_extended = fingers['middle']['curl_state'] == FingerCurlState.EXTENDED
        
        # SCROLL_ACTIVE → IGNORED: Fist detected
        if output['is_fist']:
            self._transition_to(GestureState.IGNORED)
            output['state'] = self.state.value
            return output
        
        # SCROLL_ACTIVE → POINTER_ACTIVE: Middle finger extended (enable cursor movement)
        if middle_extended:
            self._transition_to(GestureState.POINTER_ACTIVE)
            output['state'] = self.state.value
            return output
        
        # SCROLL_ACTIVE → READY: Scroll gesture no longer active
        if not self._is_scroll_gesture(fingers):
            self._transition_to(GestureState.READY)
            output['state'] = self.state.value
            return output
        
        # Calculate vertical scroll velocity
        if self.prev_palm_center is not None and dt > 0:
            dy = palm_center['y'] - self.prev_palm_center['y']
            vy = dy / dt  # Vertical velocity
            
            scroll_threshold = self.config.get('scroll_threshold', 0.02)
            scroll_gain = self.config.get('scroll_gain', 1000)
            
            # Natural mapping: hand up → scroll up, hand down → scroll down
            if vy < -scroll_threshold:  # Hand moving UP (negative Y)
                output['scroll_amount'] = abs(vy) * scroll_gain  # Scroll UP (positive)
            elif vy > scroll_threshold:  # Hand moving DOWN (positive Y)
                output['scroll_amount'] = -abs(vy) * scroll_gain   # Scroll DOWN (negative)
        
        return output
    
    def _handle_ignored(self, is_fist, output):
        """Handle IGNORED state (fist or ambiguous)"""
        # IGNORED → IDLE: NOT fist for 2 frames (stability)
        if not is_fist:
            self.ignored_frame_counter += 1
            if self.ignored_frame_counter >= 2:
                self._transition_to(GestureState.IDLE)
                output['state'] = self.state.value
        else:
            self.ignored_frame_counter = 0
        
        return output
    
    def _is_scroll_gesture(self, fingers):
        """
        Check if scroll gesture is active (Thumb + Index parallel and extended)
        
        Args:
            fingers (dict): Finger states
            
        Returns:
            bool: True if scroll gesture detected
        """
        thumb_extended = fingers['thumb']['curl_state'] == FingerCurlState.EXTENDED
        index_extended = fingers['index']['curl_state'] == FingerCurlState.EXTENDED
        
        return (
            thumb_extended and
            index_extended and
            fingers['thumb'].get('parallel_with_index', False)
        )
    
    def _detect_curl_transition(self, finger_name, current_fingers):
        """
        Detect edge-triggered curl transition (EXTENDED → HALF_CURLED or FULLY_CURLED)
        
        Args:
            finger_name (str): 'index' or 'middle'
            current_fingers (dict): Current finger states
            
        Returns:
            bool: True if curl transition detected
        """
        if not self.prev_finger_states:
            return False
        
        prev_state = self.prev_finger_states.get(finger_name, {}).get('curl_state')
        current_state = current_fingers[finger_name]['curl_state']
        
        was_extended = prev_state == FingerCurlState.EXTENDED
        now_curled = current_state in [FingerCurlState.HALF_CURLED, FingerCurlState.FULLY_CURLED]
        
        return was_extended and now_curled
    
    def _transition_to(self, new_state):
        """
        Transition to a new state
        
        Args:
            new_state (GestureState): Target state
        """
        if self.state == new_state:
            return
        
        print(f"[FSM] {self.state.value} -> {new_state.value}")
        
        self.prev_state = self.state
        self.state = new_state
        
        # Reset frame counters
        self.deadzone_frame_counter = 0
        self.ignored_frame_counter = 0
        
        # Start debounce timers for click states
        if new_state == GestureState.CLICK_PENDING_INDEX:
            self.timers['click_index'] = time.time()
        elif new_state == GestureState.CLICK_PENDING_MIDDLE:
            self.timers['click_middle'] = time.time()
    
    def _debounce_expired(self, timer_key):
        """
        Check if debounce timer has expired
        
        Args:
            timer_key (str): Timer identifier ('click_index' or 'click_middle')
            
        Returns:
            bool: True if timer expired
        """
        if timer_key not in self.timers:
            return False
        
        elapsed_ms = (time.time() - self.timers[timer_key]) * 1000
        debounce_ms = self.config.get('clickDebounceMs', 150)
        
        return elapsed_ms >= debounce_ms
    
    def reset(self):
        """Reset state machine to IDLE"""
        print("[FSM] Reset to IDLE")
        self.state = GestureState.IDLE
        self.prev_state = None
        self.timers.clear()
        self.prev_finger_states.clear()
        self.prev_palm_center = None
        self.deadzone_frame_counter = 0
        self.ignored_frame_counter = 0

