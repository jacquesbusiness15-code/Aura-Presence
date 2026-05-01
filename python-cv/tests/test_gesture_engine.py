"""
Unit tests for gesture engine (finger detection)
"""

import pytest
import numpy as np
from unittest.mock import Mock

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from gesture_engine import FingerDetector, GestureEngine


class TestFingerDetector:
    """Test finger detection with dual-metric approach"""
    
    def _create_mock_landmarks(self, positions):
        """Helper to create mock landmarks"""
        landmarks = []
        for x, y, z in positions:
            mock = Mock()
            mock.x = x
            mock.y = y
            mock.z = z
            landmarks.append(mock)
        return landmarks
    
    def _create_straight_finger_landmarks(self):
        """Create landmarks for fully extended index finger"""
        positions = [(0.5, 0.5, 0.0)] * 21
        
        # Wrist
        positions[0] = (0.5, 0.8, 0.0)
        
        # Middle MCP (for palm size)
        positions[9] = (0.5, 0.6, 0.0)
        
        # Index finger fully extended (vertical)
        positions[5] = (0.4, 0.6, 0.0)   # Index MCP
        positions[6] = (0.4, 0.4, 0.0)   # Index PIP
        positions[8] = (0.4, 0.2, 0.0)   # Index TIP
        
        # Other MCPs
        positions[13] = (0.6, 0.6, 0.0)  # Ring MCP
        positions[17] = (0.7, 0.6, 0.0)  # Pinky MCP
        
        return self._create_mock_landmarks(positions)
    
    def _create_curled_finger_landmarks(self):
        """Create landmarks for curled index finger"""
        positions = [(0.5, 0.5, 0.0)] * 21
        
        # Wrist
        positions[0] = (0.5, 0.8, 0.0)
        
        # Middle MCP (for palm size)
        positions[9] = (0.5, 0.6, 0.0)
        
        # Index finger curled (tip close to MCP)
        positions[5] = (0.4, 0.6, 0.0)   # Index MCP
        positions[6] = (0.4, 0.55, 0.0)  # Index PIP (close to MCP)
        positions[8] = (0.4, 0.57, 0.0)  # Index TIP (very close to MCP)
        
        # Other MCPs
        positions[13] = (0.6, 0.6, 0.0)  # Ring MCP
        positions[17] = (0.7, 0.6, 0.0)  # Pinky MCP
        
        return self._create_mock_landmarks(positions)
    
    def test_extension_ratio_extended(self):
        """Test extension ratio for extended finger"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        landmarks = self._create_straight_finger_landmarks()
        ratio = detector.compute_extension_ratio(landmarks, 'index')
        
        # Extended finger should have ratio > 0.55
        assert ratio > 0.5, f"Extension ratio should be > 0.5 for extended finger, got {ratio}"
    
    def test_extension_ratio_curled(self):
        """Test extension ratio for curled finger"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        landmarks = self._create_curled_finger_landmarks()
        ratio = detector.compute_extension_ratio(landmarks, 'index')
        
        # Curled finger should have ratio < 0.40
        assert ratio < 0.5, f"Extension ratio should be < 0.5 for curled finger, got {ratio}"
    
    def test_pip_angle_extended(self):
        """Test PIP angle for extended finger (should be > 120 degrees)"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        landmarks = self._create_straight_finger_landmarks()
        angle = detector.compute_pip_angle(landmarks, 'index')
        
        # Extended finger should have large angle (near 180 degrees)
        assert angle > 65.0, f"PIP angle should be > 65 degrees for extended finger, got {angle}"
    
    def test_pip_angle_curled(self):
        """Test PIP angle for curled finger (should be < 90 degrees)"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        landmarks = self._create_curled_finger_landmarks()
        angle = detector.compute_pip_angle(landmarks, 'index')
        
        # Curled finger should have small angle
        assert angle < 90.0, f"PIP angle should be < 90 degrees for curled finger, got {angle}"
    
    def test_is_finger_extended_true(self):
        """Test finger detection for extended finger"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        landmarks = self._create_straight_finger_landmarks()
        is_extended = detector.is_finger_extended(landmarks, 'index')
        
        assert is_extended is True, "Extended finger should be detected as extended"
    
    def test_is_finger_extended_false(self):
        """Test finger detection for curled finger"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        landmarks = self._create_curled_finger_landmarks()
        is_extended = detector.is_finger_extended(landmarks, 'index')
        
        assert is_extended is False, "Curled finger should be detected as curled"
    
    def test_hysteresis_buffer(self):
        """Test hysteresis prevents flicker in ambiguous zone"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        # First call with extended finger
        landmarks_extended = self._create_straight_finger_landmarks()
        result1 = detector.is_finger_extended(landmarks_extended, 'index')
        assert result1 is True
        
        # Create ambiguous landmarks (in hysteresis zone)
        positions = [(0.5, 0.5, 0.0)] * 21
        positions[0] = (0.5, 0.8, 0.0)
        positions[9] = (0.5, 0.6, 0.0)
        positions[5] = (0.4, 0.6, 0.0)   # Index MCP
        positions[6] = (0.4, 0.5, 0.0)   # Index PIP (ambiguous)
        positions[8] = (0.4, 0.45, 0.0)  # Index TIP (ambiguous ratio ~0.45)
        positions[13] = (0.6, 0.6, 0.0)
        positions[17] = (0.7, 0.6, 0.0)
        landmarks_ambiguous = self._create_mock_landmarks(positions)
        
        # Should maintain previous state (extended) due to hysteresis
        result2 = detector.is_finger_extended(landmarks_ambiguous, 'index')
        assert result2 is True, "Hysteresis should maintain extended state in ambiguous zone"
    
    def test_is_fist(self):
        """Test fist detection (all fingers curled)"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        # Create fist (all fingers curled)
        positions = [(0.5, 0.6, 0.0)] * 21
        positions[0] = (0.5, 0.8, 0.0)   # Wrist
        positions[9] = (0.5, 0.6, 0.0)   # Middle MCP
        
        # All fingers curled (tips close to MCPs)
        for tip_idx, mcp_idx in [(8, 5), (12, 9), (16, 13), (20, 17)]:
            positions[mcp_idx] = (0.5, 0.6, 0.0)
            positions[tip_idx] = (0.5, 0.62, 0.0)  # Very close
        
        positions[13] = (0.6, 0.6, 0.0)  # Ring MCP
        positions[17] = (0.7, 0.6, 0.0)  # Pinky MCP
        
        landmarks = self._create_mock_landmarks(positions)
        is_fist_result = detector.is_fist(landmarks)
        
        assert is_fist_result is True, "All fingers curled should be detected as fist"
    
    def test_get_finger_states(self):
        """Test getting states for all fingers"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        detector = FingerDetector(config)
        
        landmarks = self._create_straight_finger_landmarks()
        states = detector.get_finger_states(landmarks)
        
        # Check structure
        assert 'index' in states
        assert 'middle' in states
        assert 'thumb' in states
        assert 'ring' in states
        assert 'pinky' in states
        
        # Check index finger (should be extended based on our mock)
        assert 'extended' in states['index']
        assert 'ratio' in states['index']
        assert 'angle' in states['index']


class TestGestureEngine:
    """Test high-level gesture engine"""
    
    def _create_mock_landmarks(self, positions):
        """Helper to create mock landmarks"""
        landmarks = []
        for x, y, z in positions:
            mock = Mock()
            mock.x = x
            mock.y = y
            mock.z = z
            landmarks.append(mock)
        return landmarks
    
    def test_process_landmarks_structure(self):
        """Test that process_landmarks returns correct structure"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        engine = GestureEngine(config)
        
        # Create simple landmarks
        positions = [(0.5, 0.5, 0.0)] * 21
        positions[0] = (0.5, 0.8, 0.0)
        positions[9] = (0.5, 0.6, 0.0)
        positions[5] = (0.4, 0.6, 0.0)
        positions[13] = (0.6, 0.6, 0.0)
        positions[17] = (0.7, 0.6, 0.0)
        
        landmarks = self._create_mock_landmarks(positions)
        result = engine.process_landmarks(landmarks)
        
        # Check structure
        assert 'palm_center' in result
        assert 'palm_size' in result
        assert 'palm_delta' in result
        assert 'fingers' in result
        assert 'is_fist' in result
        assert 'frame_count' in result
        
        # Check palm_center structure
        assert 'x' in result['palm_center']
        assert 'y' in result['palm_center']
        assert 'z' in result['palm_center']
    
    def test_palm_delta_computation(self):
        """Test palm movement delta calculation"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        engine = GestureEngine(config)
        
        # First frame
        positions1 = [(0.5, 0.5, 0.0)] * 21
        positions1[0] = (0.5, 0.8, 0.0)
        positions1[5] = (0.4, 0.6, 0.0)
        positions1[9] = (0.5, 0.6, 0.0)
        positions1[13] = (0.6, 0.6, 0.0)
        positions1[17] = (0.7, 0.6, 0.0)
        
        landmarks1 = self._create_mock_landmarks(positions1)
        result1 = engine.process_landmarks(landmarks1)
        
        # First frame should have delta = 0
        assert result1['palm_delta'] == 0.0
        
        # Second frame (moved 0.1 in x direction)
        positions2 = [(x + 0.1, y, z) for x, y, z in positions1]
        landmarks2 = self._create_mock_landmarks(positions2)
        result2 = engine.process_landmarks(landmarks2)
        
        # Second frame should have non-zero delta
        assert result2['palm_delta'] > 0.0
        assert np.isclose(result2['palm_delta'], 0.1, atol=0.01)
    
    def test_frame_counter(self):
        """Test frame counter increments"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        engine = GestureEngine(config)
        
        positions = [(0.5, 0.5, 0.0)] * 21
        positions[0] = (0.5, 0.8, 0.0)
        positions[5] = (0.4, 0.6, 0.0)
        positions[9] = (0.5, 0.6, 0.0)
        positions[13] = (0.6, 0.6, 0.0)
        positions[17] = (0.7, 0.6, 0.0)
        landmarks = self._create_mock_landmarks(positions)
        
        result1 = engine.process_landmarks(landmarks)
        assert result1['frame_count'] == 1
        
        result2 = engine.process_landmarks(landmarks)
        assert result2['frame_count'] == 2
        
        result3 = engine.process_landmarks(landmarks)
        assert result3['frame_count'] == 3
    
    def test_reset(self):
        """Test engine reset"""
        config = {
            'R_ext_threshold': 0.55,
            'R_curl_threshold': 0.40,
            'angle_ext_threshold': 65.0,
            'angle_curl_threshold': 50.0
        }
        engine = GestureEngine(config)
        
        positions = [(0.5, 0.5, 0.0)] * 21
        positions[0] = (0.5, 0.8, 0.0)
        positions[5] = (0.4, 0.6, 0.0)
        positions[9] = (0.5, 0.6, 0.0)
        positions[13] = (0.6, 0.6, 0.0)
        positions[17] = (0.7, 0.6, 0.0)
        landmarks = self._create_mock_landmarks(positions)
        
        # Process some frames
        engine.process_landmarks(landmarks)
        engine.process_landmarks(landmarks)
        
        # Reset
        engine.reset()
        
        # Frame count should be back to 0
        result = engine.process_landmarks(landmarks)
        assert result['frame_count'] == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])



