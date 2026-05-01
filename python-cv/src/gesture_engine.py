"""
Gesture Engine - Core hand gesture recognition
Implements 3-state finger curl detection using palm plane distance and local angles
"""

import numpy as np
from enum import Enum
from collections import deque
from utils.geometry import (
    distance, 
    compute_palm_center, 
    compute_palm_size,
    compute_y_angle,
    compute_x_distance,
    angle_between_vectors
)


class FingerCurlState(Enum):
    """Curl-Zustände für Finger"""
    FULLY_CURLED = "fully_curled"    # Komplett gekrümmt (Faust)
    HALF_CURLED = "half_curled"      # Halb gekrümmt (Mittelstellung)
    EXTENDED = "extended"             # Vollständig gestreckt


class FingerDetector:
    """
    Detects finger curl states (3-level) using orientation-independent metrics:
    1. Distance from fingertip to palm plane
    2. Joint angle in local hand coordinate system
    
    Uses universal thresholds and temporal smoothing for robustness.
    """
    
    # MediaPipe Hand Landmark indices
    WRIST = 0
    
    THUMB_TIP = 4
    THUMB_IP = 3
    THUMB_MCP = 2
    THUMB_CMC = 1
    
    INDEX_TIP = 8
    INDEX_DIP = 7
    INDEX_PIP = 6
    INDEX_MCP = 5
    
    MIDDLE_TIP = 12
    MIDDLE_DIP = 11
    MIDDLE_PIP = 10
    MIDDLE_MCP = 9
    
    RING_TIP = 16
    RING_DIP = 15
    RING_PIP = 14
    RING_MCP = 13
    
    PINKY_TIP = 20
    PINKY_DIP = 19
    PINKY_PIP = 18
    PINKY_MCP = 17
    
    def __init__(self, config):
        """
        Initialize finger detector with configuration
        
        Args:
            config (dict): Configuration with thresholds
        """
        self.config = config
        
        # State history for temporal smoothing
        self.state_history_frames = config.get('state_history_frames', 5)
        self.state_history = {}  # finger_name -> deque of recent states
        
        # Measurement history for smoothing (reduces jitter)
        self.measurement_history = {}  # finger_name -> {metric: deque}
        self.measurement_smoothing_frames = 3  # Smooth over 3 frames
    
    def compute_finger_y_angles(self, landmarks, finger_name):
        """
        Compute PIP and DIP joint angles, plus finger length ratio
        
        Applies temporal smoothing to reduce jitter from MediaPipe landmarks.
        
        Args:
            landmarks: MediaPipe hand landmarks
            finger_name (str): 'index', 'middle', 'ring', or 'pinky'
            
        Returns:
            dict: {'pip_angle': float, 'dip_angle': float, 'length_ratio': float}
        """
        # Get indices for the finger (MCP, PIP, DIP, TIP)
        if finger_name == 'index':
            mcp_idx, pip_idx, dip_idx, tip_idx = 5, 6, 7, 8
        elif finger_name == 'middle':
            mcp_idx, pip_idx, dip_idx, tip_idx = 9, 10, 11, 12
        elif finger_name == 'ring':
            mcp_idx, pip_idx, dip_idx, tip_idx = 13, 14, 15, 16
        elif finger_name == 'pinky':
            mcp_idx, pip_idx, dip_idx, tip_idx = 17, 18, 19, 20
        else:
            return {'pip_angle': 180.0, 'dip_angle': 180.0, 'length_ratio': 1.0}
        
        # Calculate raw measurements
        # PIP angle: Angle at PIP joint (always reliable)
        pip_angle_raw = compute_y_angle(
            landmarks[mcp_idx],  # Reference: MCP
            landmarks[pip_idx],  # Joint: PIP
            landmarks[dip_idx]   # End: DIP
        )
        
        # DIP angle: Angle at DIP joint (always reliable)
        dip_angle_raw = compute_y_angle(
            landmarks[pip_idx],  # Reference: PIP
            landmarks[dip_idx],  # Joint: DIP
            landmarks[tip_idx]   # End: TIP
        )
        
        # Finger length ratio: distance from TIP to MCP
        mcp = landmarks[mcp_idx]
        tip = landmarks[tip_idx]
        
        tip_to_mcp_distance = np.sqrt(
            (tip.x - mcp.x)**2 + 
            (tip.y - mcp.y)**2 + 
            (tip.z - mcp.z)**2
        )
        
        # Normalize by palm size
        palm_size = compute_palm_size(landmarks)
        length_ratio_raw = tip_to_mcp_distance / palm_size if palm_size > 0 else 0.5
        
        # Apply temporal smoothing to reduce jitter
        pip_angle = self._smooth_measurement(finger_name, 'pip_angle', pip_angle_raw)
        dip_angle = self._smooth_measurement(finger_name, 'dip_angle', dip_angle_raw)
        length_ratio = self._smooth_measurement(finger_name, 'length_ratio', length_ratio_raw)
        
        return {
            'pip_angle': pip_angle,
            'dip_angle': dip_angle,
            'length_ratio': length_ratio
        }
    
    def _compute_all_finger_metrics(self, landmarks, finger_name):
        """
        Compute ALL metrics for robust, perspective-independent finger detection
        
        Returns:
            dict with:
            - tip_mcp_ratio: Normalized tip-to-MCP distance (0=curled, 1=extended)
            - tip_palm_dist: 3D distance from tip to palm center
            - total_curvature: Sum of all bending angles (0=straight, high=curled)
            - pip_angle, dip_angle: Individual joint angles
        """
        # Get finger landmarks
        if finger_name == 'index':
            mcp_idx, pip_idx, dip_idx, tip_idx = 5, 6, 7, 8
        elif finger_name == 'middle':
            mcp_idx, pip_idx, dip_idx, tip_idx = 9, 10, 11, 12
        elif finger_name == 'ring':
            mcp_idx, pip_idx, dip_idx, tip_idx = 13, 14, 15, 16
        elif finger_name == 'pinky':
            mcp_idx, pip_idx, dip_idx, tip_idx = 17, 18, 19, 20
        else:
            return {
                'tip_mcp_ratio': 1.0,
                'tip_palm_dist': 1.0,
                'total_curvature': 0.0,
                'pip_angle': 180.0,
                'dip_angle': 180.0
            }
        
        mcp = landmarks[mcp_idx]
        pip = landmarks[pip_idx]
        dip = landmarks[dip_idx]
        tip = landmarks[tip_idx]
        
        # 1. Tip-to-MCP distance (normalized by palm size)
        tip_mcp_dist = np.sqrt(
            (tip.x - mcp.x)**2 + 
            (tip.y - mcp.y)**2 + 
            (tip.z - mcp.z)**2
        )
        palm_size = compute_palm_size(landmarks)
        tip_mcp_ratio = tip_mcp_dist / (palm_size + 1e-6)
        
        # 2. Tip-to-Palm distance (3D distance from tip to palm center)
        palm_center = compute_palm_center(landmarks)
        tip_palm_dist = np.sqrt(
            (tip.x - palm_center['x'])**2 + 
            (tip.y - palm_center['y'])**2 + 
            (tip.z - palm_center['z'])**2
        )
        tip_palm_dist_norm = tip_palm_dist / (palm_size + 1e-6)
        
        # 3. Total curvature: ONLY measure actual finger bending (PIP + DIP)
        # DO NOT include MCP angle from wrist (too perspective-dependent!)
        # For a straight finger: PIP ~180° + DIP ~180° = 360°
        # For a half-curled finger: PIP ~135° + DIP ~150° = 285°
        # For a curled finger: PIP ~90° + DIP ~90° = 180°
        pip_angle = compute_y_angle(mcp, pip, dip)  # MCP-PIP-DIP
        dip_angle = compute_y_angle(pip, dip, tip)  # PIP-DIP-TIP
        
        # Total curvature: 360° (all straight) - actual sum
        # Normalized: 0 = straight, 1 = fully curled
        total_angle_sum = pip_angle + dip_angle
        total_curvature = (360.0 - total_angle_sum) / 180.0  # 0=straight, 1=fully curled
        # Clamp to [0, 1] range
        total_curvature = max(0.0, min(1.0, total_curvature))
        
        return {
            'tip_mcp_ratio': tip_mcp_ratio,
            'tip_palm_dist': tip_palm_dist_norm,
            'total_curvature': total_curvature,
            'pip_angle': pip_angle,
            'dip_angle': dip_angle
        }
    
    def _smooth_measurement(self, finger_name, metric_name, new_value):
        """
        Apply temporal smoothing to a measurement to reduce jitter
        
        Args:
            finger_name: Name of the finger
            metric_name: Name of the metric (e.g., 'pip_angle')
            new_value: New measured value
            
        Returns:
            float: Smoothed value (average over recent frames)
        """
        # Initialize history if needed
        if finger_name not in self.measurement_history:
            self.measurement_history[finger_name] = {}
        
        if metric_name not in self.measurement_history[finger_name]:
            self.measurement_history[finger_name][metric_name] = deque(maxlen=self.measurement_smoothing_frames)
        
        # Add new measurement
        self.measurement_history[finger_name][metric_name].append(new_value)
        
        # Return average over history
        history = self.measurement_history[finger_name][metric_name]
        return sum(history) / len(history)
    
    def compute_thumb_metrics(self, landmarks):
        """
        Compute X-distance and THUMB_IP Y-angle for thumb
        
        Args:
            landmarks: MediaPipe hand landmarks
            
        Returns:
            dict: {'x_distance': float, 'ip_angle': float}
        """
        # X-distance: THUMB_CMC (1) to INDEX_MCP (5)
        thumb_cmc = landmarks[1]
        index_mcp = landmarks[5]
        palm_size = compute_palm_size(landmarks)
        x_distance = compute_x_distance(thumb_cmc, index_mcp, palm_size)
        
        # THUMB_IP Y-angle: THUMB_MCP (2) - THUMB_IP (3) - THUMB_TIP (4)
        ip_angle = compute_y_angle(
            landmarks[2],  # THUMB_MCP
            landmarks[3],  # THUMB_IP
            landmarks[4]   # THUMB_TIP
        )
        
        return {'x_distance': x_distance, 'ip_angle': ip_angle}
    
    def get_finger_curl_state(self, landmarks, finger_name):
        """
        Determine finger state using Y-angles at MCP and PIP
        
        LOGIC:
        - For fingers: MCP and PIP Y-angles determine state
        - For thumb: X-distance and THUMB_IP Y-angle determine state
        
        Args:
            landmarks: List of MediaPipe hand landmarks
            finger_name (str): Finger name
            
        Returns:
            FingerCurlState: Current curl state
        """
        if finger_name == 'thumb':
            measured_state = self._classify_thumb(landmarks)
        else:
            measured_state = self._classify_finger(landmarks, finger_name)
        
        # Apply temporal smoothing
        smoothed_state = self._apply_temporal_smoothing(finger_name, measured_state)
        
        return smoothed_state
    
    def _classify_finger(self, landmarks, finger_name):
        """
        Classify finger based on MULTIPLE robust metrics that work across ALL perspectives
        
        NEW MULTI-METRIC APPROACH:
        1. Tip-to-MCP distance (normalized) - perspective independent
        2. Tip-to-Palm distance (Z-depth) - shows if finger points forward
        3. Total curvature (sum of joint angles) - measures how bent the finger is
        4. Y-angles as secondary indicators
        
        - EXTENDED: All metrics indicate straight finger
        - HALF_CURLED: Moderate bending, tip away from palm
        - FULLY_CURLED: All metrics indicate finger in fist
        
        Args:
            landmarks: MediaPipe hand landmarks
            finger_name (str): Finger name
            
        Returns:
            FingerCurlState: Measured state (before smoothing)
        """
        # Get all metrics
        metrics = self._compute_all_finger_metrics(landmarks, finger_name)
        
        # Extract metrics
        tip_mcp_ratio = metrics['tip_mcp_ratio']  # Length metric (0=curled, 1=extended)
        tip_palm_dist = metrics['tip_palm_dist']  # Distance from palm plane
        total_curvature = metrics['total_curvature']  # Sum of all joint angles (0=straight, 270=fully curled)
        pip_angle = metrics['pip_angle']
        dip_angle = metrics['dip_angle']
        
        # Finger-specific thresholds (UPDATED for PIP+DIP curvature!)
        # Based on real data from terminal logs:
        # EXTENDED: C=0.10-0.35, L=0.64+
        # HALF_CURLED: C=0.35-0.70, L=0.50-0.70
        # FULLY_CURLED: C=0.70+, L=0.21-0.50
        
        if finger_name in ['ring', 'pinky']:
            # EXTENDED thresholds
            ext_length = 0.60
            ext_curvature_max = 0.35  # Raised! (was 0.18)
            ext_palm_dist = 0.52
            
            # HALF_CURLED thresholds (narrow range!)
            half_length_min = 0.45  # Lowered! (was 0.52)
            half_length_max = 0.72
            half_curvature_min = 0.35  # Raised! (was 0.18)
            half_curvature_max = 0.70  # Raised! (was 0.48)
            half_palm_dist_min = 0.40  # Lowered! (was 0.42)
            
            # FULLY_CURLED thresholds
            curl_length_max = 0.45  # Lowered! (was 0.52)
            curl_curvature_min = 0.70  # Raised! (was 0.55)
            curl_palm_dist_max = 0.40  # Lowered! (was 0.42)
        else:
            # Index and Middle
            # EXTENDED thresholds
            ext_length = 0.64  # Lowered! (was 0.67)
            ext_curvature_max = 0.35  # Raised! (was 0.18)
            ext_palm_dist = 0.57
            
            # HALF_CURLED thresholds (narrow range!)
            half_length_min = 0.50  # Lowered! (was 0.57)
            half_length_max = 0.77
            half_curvature_min = 0.35  # Raised! (was 0.18)
            half_curvature_max = 0.70  # Raised! (was 0.48)
            half_palm_dist_min = 0.45  # Lowered! (was 0.47)
            
            # FULLY_CURLED thresholds
            curl_length_max = 0.50  # Lowered! (was 0.57)
            curl_curvature_min = 0.70  # Raised! (was 0.55)
            curl_palm_dist_max = 0.45  # Lowered! (was 0.47)
        
        # DECISION TREE: Use multiple metrics with voting
        votes = {'extended': 0, 'half': 0, 'curled': 0}
        
        # NEW STRATEGY: HALF_CURLED needs clear, dominant detection!
        # Based on real half-curled data from screenshots:
        # - Curvature is in middle range (0.35-0.70)
        # - Length is moderate (0.50-0.70)
        # - Palm distance is medium (not too far, not too close)
        
        # Finger-specific adjustments (ring/pinky are shorter and curl differently)
        if finger_name in ['ring', 'pinky']:
            extended_curvature_max = 0.30  # Unverändert
            extended_length_min = 0.50  # LOWERED from 0.70 (much more lenient - pinky is short!)
            extended_palm_dist_min = 0.65  # LOWERED from 0.90 (much more lenient!)
            
            curled_curvature_min = 0.70  # LOWERED from 0.90 (more realistic for MediaPipe!)
            curled_palm_dist_max = 0.48  # LOWERED from 0.60 (stricter!)
            curled_length_max = 0.50  # RAISED from 0.42 (more lenient!)
        else:  # index, middle
            extended_curvature_max = 0.25  # Unverändert
            extended_length_min = 0.70  # LOWERED from 0.80 (more lenient!)
            extended_palm_dist_min = 0.85  # LOWERED from 0.90 (more lenient!)
            
            curled_curvature_min = 0.70  # LOWERED from 0.90 (more realistic for MediaPipe!)
            curled_palm_dist_max = 0.48  # LOWERED from 0.60 (stricter!)
            curled_length_max = 0.50  # RAISED from 0.40 (more lenient!)
        
        # STEP 1: Check for CLEAR EXTENDED (ALL metrics must agree)
        is_clearly_extended = (
            total_curvature < extended_curvature_max and 
            tip_mcp_ratio > extended_length_min and 
            tip_palm_dist > extended_palm_dist_min
        )
        
        if is_clearly_extended:
            state = FingerCurlState.EXTENDED
            # Debug output for all fingers
            if finger_name == 'index':
                print(f"[I] CLEAR_EXT L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'middle':
                print(f"[M] CLEAR_EXT L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'ring':
                print(f"[R] CLEAR_EXT L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'pinky':
                print(f"[P] CLEAR_EXT L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}")
                print(f"-> extended")
            return state
        
        # STEP 2: Emergency override - if VERY close to palm, it's fully curled
        if tip_palm_dist < 0.30:  # Emergency override for very close fingers
            state = FingerCurlState.FULLY_CURLED
            # Debug output for all fingers
            if finger_name == 'index':
                print(f"[I] PALM_OVERRIDE L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'middle':
                print(f"[M] PALM_OVERRIDE L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'ring':
                print(f"[R] PALM_OVERRIDE L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'pinky':
                print(f"[P] PALM_OVERRIDE L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}")
                print(f"-> fully_curled")
            return state
        
        # STEP 3: Removed - was causing false FULLY_CURLED detections
        # Now we only use the "2 of 3" voting system in STEP 4
        
        # STEP 4: "2 of 3" voting for FULLY_CURLED with LENIENT thresholds!
        curled_votes = 0
        
        # Use different thresholds for ring/pinky (they curl differently)
        if finger_name in ['ring', 'pinky']:
            # Lenient thresholds for ring/pinky:
            # Real FULLY_CURLED: C=0.38-1.00, P=0.08-0.79, L=0.16-0.47
            # Real HALF_CURLED: C=0.75-0.92, P=0.50-0.67, L=0.26-0.46
            # → Key: C and L are most reliable for ring/pinky!
            if total_curvature > 0.85:  # LOWERED from 0.90 (more lenient!)
                curled_votes += 1
            if tip_palm_dist < 0.65:  # RAISED from 0.45 (MUCH more lenient!)
                curled_votes += 1
            if tip_mcp_ratio < 0.48:  # RAISED from 0.45 (slightly more lenient!)
                curled_votes += 1
        else:  # index, middle
            # Lenient thresholds for index/middle:
            # Real FULLY_CURLED: C=0.38-1.00, P=0.18-1.22, L=0.23-1.12
            # Real HALF_CURLED: C=0.80-0.94, P=0.50-0.65, L=0.22-0.39
            # → Key: C is most reliable! P can be very high from some angles!
            if total_curvature > 0.82:  # LOWERED from 0.85 (more lenient!)
                curled_votes += 1
            if tip_palm_dist < 0.70:  # RAISED from 0.48 (MUCH more lenient!)
                curled_votes += 1
            if tip_mcp_ratio < 0.75:  # RAISED from 0.48 (MUCH more lenient!)
                curled_votes += 1
        
        # TWO of 3 metrics must agree for FULLY_CURLED
        is_clearly_curled = (curled_votes >= 2)
        
        if is_clearly_curled:
            state = FingerCurlState.FULLY_CURLED
            # Debug output for all fingers
            if finger_name == 'index':
                print(f"[I] CLEAR_CURL L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'middle':
                print(f"[M] CLEAR_CURL L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'ring':
                print(f"[R] CLEAR_CURL L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
            elif finger_name == 'pinky':
                print(f"[P] CLEAR_CURL L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}")
                print(f"-> fully_curled")
            return state
        
        # STEP 5: HALF_CURLED is the middle ground!
        # If not clearly extended or clearly curled, it's HALF_CURLED
        state = FingerCurlState.HALF_CURLED
        # Debug output for all fingers
        if finger_name == 'index':
            print(f"[I] HALF_CURL L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
        elif finger_name == 'middle':
            print(f"[M] HALF_CURL L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
        elif finger_name == 'ring':
            print(f"[R] HALF_CURL L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}", end=" ")
        elif finger_name == 'pinky':
            print(f"[P] HALF_CURL L={tip_mcp_ratio:.2f} C={total_curvature:.2f} P={tip_palm_dist:.2f}")
            print(f"-> half_curled")
        
        return state
        
        # Finger-specific thresholds
        if finger_name in ['ring', 'pinky']:
            # EXTENDED thresholds
            extended_pip = 145.0
            extended_dip = 145.0
            extended_length = 0.58
            
            # HALF_CURLED thresholds (knuckle bent, tip relatively straight)
            half_pip_min = 95.0    # Lower bound: knuckle is bent
            half_pip_max = 145.0   # Upper bound: not too straight
            half_dip_min = 100.0   # LOWERED: DIP must be somewhat straight (perspective-robust)
            half_length_min = 0.48 # Reasonable length
            half_length_max = 1.00 # Not fully extended
            
            # FULLY_CURLED thresholds
            curled_pip = 95.0
            curled_dip = 100.0     # LOWERED to match half_dip_min
            curled_length = 0.45
        else:
            # Index and Middle
            # EXTENDED thresholds
            extended_pip = 150.0
            extended_dip = 150.0
            extended_length = 0.63
            
            # HALF_CURLED thresholds (knuckle bent, tip relatively straight)
            half_pip_min = 100.0   # Lower bound: knuckle is bent
            half_pip_max = 145.0   # Upper bound: not too straight
            half_dip_min = 105.0   # LOWERED: DIP must be somewhat straight (perspective-robust)
            half_length_min = 0.53 # Reasonable length
            half_length_max = 1.10 # Not fully extended
            
            # FULLY_CURLED thresholds
            curled_pip = 100.0
            curled_dip = 105.0     # LOWERED to match half_dip_min
            curled_length = 0.50
        
        # Priority 1: EXTENDED (all joints straight, finger fully extended)
        is_extended = (
            pip_angle > extended_pip and
            dip_angle > extended_dip and
            length_ratio > extended_length
        )
        
        if is_extended:
            state = FingerCurlState.EXTENDED
        
        # Priority 2: HALF_CURLED (knuckle bent, tip somewhat straight)
        # Key insight: PIP is in middle range (bent at knuckle)
        # DIP and length are secondary indicators
        elif half_pip_min <= pip_angle <= half_pip_max:
            # If PIP is in the right range, check DIP and length
            if (dip_angle > half_dip_min and
                half_length_min <= length_ratio <= half_length_max):
                state = FingerCurlState.HALF_CURLED
            # If PIP is bent but DIP/length suggest fully curled
            elif dip_angle < curled_dip or length_ratio < curled_length:
                state = FingerCurlState.FULLY_CURLED
            # Ambiguous: default to HALF_CURLED if PIP is in range
            else:
                state = FingerCurlState.HALF_CURLED
        
        # Priority 3: FULLY_CURLED (finger in fist)
        elif (pip_angle < curled_pip or
              dip_angle < curled_dip or
              length_ratio < curled_length):
            state = FingerCurlState.FULLY_CURLED
        
        # Default: HALF_CURLED if nothing else matches
        else:
            state = FingerCurlState.HALF_CURLED
        
        # DEBUG: Print for index and middle fingers
        if finger_name in ['index', 'middle']:
            print(f"[{finger_name[0].upper()}] PIP={pip_angle:.0f}° DIP={dip_angle:.0f}° L={length_ratio:.2f}", end=" ")
        
        if finger_name == 'middle':
            print(f"-> {state.value}")
        
        return state
    
    def _classify_thumb(self, landmarks):
        """
        Classify thumb based on X-distance and THUMB_IP Y-angle
        
        FULLY_CURLED: X-distance ≈ 0, IP ≈ 90°
        HALF_CURLED: X-distance > 0, IP ≈ 90°
        EXTENDED: X-distance > 0, IP ≈ 180°
        
        Args:
            landmarks: MediaPipe hand landmarks
            
        Returns:
            FingerCurlState: Measured state (before smoothing)
        """
        metrics = self.compute_thumb_metrics(landmarks)
        x_distance = metrics['x_distance']
        ip_angle = metrics['ip_angle']
        
        # Get thresholds from config
        extended_thresh = self.config.get('y_angle_extended_threshold', 160.0)
        curled_thresh = self.config.get('y_angle_curled_threshold', 100.0)
        x_extended_thresh = self.config.get('thumb_x_distance_extended_threshold', 0.05)
        x_curled_thresh = self.config.get('thumb_x_distance_curled_threshold', 0.02)
        
        # Determine states
        x_extended = x_distance > x_extended_thresh
        x_curled = x_distance < x_curled_thresh
        ip_extended = ip_angle > extended_thresh
        ip_curled = ip_angle < curled_thresh
        
        # Classify
        if x_curled and ip_curled:
            state = FingerCurlState.FULLY_CURLED
        elif x_extended and ip_curled:
            state = FingerCurlState.HALF_CURLED
        elif x_extended and ip_extended:
            state = FingerCurlState.EXTENDED
        else:
            # Ambiguous
            state = FingerCurlState.HALF_CURLED
        
        return state
    
    def _apply_temporal_smoothing(self, finger_name, new_state):
        """
        Apply temporal smoothing to prevent flickering
        State changes only if new state persists for N frames
        
        Args:
            finger_name (str): Finger identifier
            new_state (FingerCurlState): Newly measured state
            
        Returns:
            FingerCurlState: Smoothed state
        """
        # Initialize history if needed
        if finger_name not in self.state_history:
            self.state_history[finger_name] = deque(
                [new_state] * self.state_history_frames,
                maxlen=self.state_history_frames
            )
            return new_state
        
        # Add new measurement
        self.state_history[finger_name].append(new_state)
        
        # Count occurrences
        state_counts = {}
        for state in self.state_history[finger_name]:
            state_counts[state] = state_counts.get(state, 0) + 1
        
        # Return most common state (majority vote)
        most_common_state = max(state_counts, key=state_counts.get)
        return most_common_state
    
    def are_fingers_parallel(self, landmarks, finger1_name, finger2_name):
        """
        Check if two fingers are pointing in parallel directions
        
        Args:
            landmarks: List of MediaPipe hand landmarks
            finger1_name (str): First finger name
            finger2_name (str): Second finger name
            
        Returns:
            bool: True if fingers are parallel within threshold
        """
        # Get landmark indices for both fingers
        tip1_idx, mcp1_idx = self._get_finger_indices(finger1_name, full=False)
        tip2_idx, mcp2_idx = self._get_finger_indices(finger2_name, full=False)
        
        # Get direction vectors (MCP -> TIP)
        vec1 = np.array([
            landmarks[tip1_idx].x - landmarks[mcp1_idx].x,
            landmarks[tip1_idx].y - landmarks[mcp1_idx].y,
            landmarks[tip1_idx].z - landmarks[mcp1_idx].z
        ])
        vec2 = np.array([
            landmarks[tip2_idx].x - landmarks[mcp2_idx].x,
            landmarks[tip2_idx].y - landmarks[mcp2_idx].y,
            landmarks[tip2_idx].z - landmarks[mcp2_idx].z
        ])
        
        # Calculate angle between vectors
        angle = angle_between_vectors(vec1, vec2)
        
        # Get threshold from config
        max_angle_deviation = self.config.get('parallel_angle_threshold', 20.0)
        
        # Parallel if angle is small
        return angle < max_angle_deviation
    
    def get_finger_states(self, landmarks):
        """
        Get complete finger state information for all fingers
        
        Args:
            landmarks: List of 21 MediaPipe hand landmarks
            
        Returns:
            dict: Complete finger state information
                {
                    'index': {
                        'curl_state': FingerCurlState,
                        'mcp_angle': float,
                        'pip_angle': float
                    },
                    'middle': {...},
                    'ring': {...},
                    'pinky': {...},
                    'thumb': {
                        'curl_state': FingerCurlState,
                        'x_distance': float,
                        'ip_angle': float,
                        'parallel_with_index': bool
                    }
                }
        """
        fingers = ['index', 'middle', 'ring', 'pinky']
        states = {}
        
        for finger in fingers:
            metrics = self.compute_finger_y_angles(landmarks, finger)
            states[finger] = {
                'curl_state': self.get_finger_curl_state(landmarks, finger),
                'pip_angle': metrics['pip_angle'],
                'dip_angle': metrics['dip_angle'],
                'length_ratio': metrics['length_ratio']
            }
        
        # Add thumb with its specific metrics
        thumb_metrics = self.compute_thumb_metrics(landmarks)
        states['thumb'] = {
            'curl_state': self.get_finger_curl_state(landmarks, 'thumb'),
            'x_distance': thumb_metrics['x_distance'],
            'ip_angle': thumb_metrics['ip_angle'],
            'parallel_with_index': self.are_fingers_parallel(landmarks, 'thumb', 'index')
        }
        
        return states
    
    def is_fist(self, landmarks):
        """
        Check if hand is in fist position (all fingers fully curled)
        
        Args:
            landmarks: List of MediaPipe hand landmarks
            
        Returns:
            bool: True if fist detected
        """
        # Check all main fingers (exclude thumb for robustness)
        fingers_fully_curled = [
            self.get_finger_curl_state(landmarks, 'index') == FingerCurlState.FULLY_CURLED,
            self.get_finger_curl_state(landmarks, 'middle') == FingerCurlState.FULLY_CURLED,
            self.get_finger_curl_state(landmarks, 'ring') == FingerCurlState.FULLY_CURLED,
            self.get_finger_curl_state(landmarks, 'pinky') == FingerCurlState.FULLY_CURLED
        ]
        
        # Fist if all 4 fingers are fully curled
        return all(fingers_fully_curled)
    
    def _get_finger_indices(self, finger_name, full=False):
        """
        Get MediaPipe landmark indices for a finger
        
        Args:
            finger_name (str): 'index', 'middle', 'thumb', 'ring', or 'pinky'
            full (bool): If True, return (tip, pip, mcp), else return (tip, mcp)
            
        Returns:
            tuple: Landmark indices
        """
        mapping = {
            'index': (self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP),
            'middle': (self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP),
            'thumb': (self.THUMB_TIP, self.THUMB_IP, self.THUMB_MCP),
            'ring': (self.RING_TIP, self.RING_PIP, self.RING_MCP),
            'pinky': (self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        }
        
        indices = mapping.get(finger_name)
        if indices is None:
            raise ValueError(f"Unknown finger name: {finger_name}")
        
        if full:
            return indices  # (tip, pip, mcp)
        else:
            return (indices[0], indices[2])  # (tip, mcp)


class GestureEngine:
    """
    High-level gesture recognition engine
    Processes hand landmarks and outputs gesture state
    """
    
    def __init__(self, config):
        """
        Initialize gesture engine
        
        Args:
            config (dict): Configuration parameters
        """
        self.config = config
        self.finger_detector = FingerDetector(config)
        self.prev_palm_center = None
        self.frame_count = 0
    
    def process_landmarks(self, landmarks):
        """
        Process hand landmarks and extract gesture data
        
        Args:
            landmarks: List of 21 MediaPipe hand landmarks
            
        Returns:
            dict: Gesture data
                {
                    'palm_center': dict,
                    'palm_size': float,
                    'palm_delta': float,
                    'fingers': dict,
                    'is_fist': bool,
                    'frame_count': int
                }
        """
        self.frame_count += 1
        
        # Compute palm metrics
        palm_center = compute_palm_center(landmarks)
        palm_size = compute_palm_size(landmarks)
        
        # Compute palm movement
        palm_delta = 0.0
        if self.prev_palm_center is not None:
            dx = palm_center['x'] - self.prev_palm_center['x']
            dy = palm_center['y'] - self.prev_palm_center['y']
            palm_delta = np.sqrt(dx**2 + dy**2)
        
        self.prev_palm_center = palm_center
        
        # Get finger states
        finger_states = self.finger_detector.get_finger_states(landmarks)
        
        # Check for fist
        is_fist = self.finger_detector.is_fist(landmarks)
        
        return {
            'palm_center': palm_center,
            'palm_size': palm_size,
            'palm_delta': palm_delta,
            'fingers': finger_states,
            'is_fist': is_fist,
            'frame_count': self.frame_count,
            'landmarks': landmarks  # Keep reference for drawing
        }
    
    def reset(self):
        """Reset engine state"""
        self.prev_palm_center = None
        self.frame_count = 0
        self.finger_detector.state_history.clear()
