"""
Unit tests for geometry utility functions
"""

import pytest
import numpy as np
from unittest.mock import Mock


# Import from src.utils.geometry
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.geometry import (
    distance, 
    angle_between_vectors, 
    compute_palm_center, 
    compute_palm_size,
    vector_from_points,
    magnitude
)


class TestDistance:
    """Test distance calculation"""
    
    def test_distance_unit_vectors(self):
        """Test distance between points at (0,0,0) and (1,1,1)"""
        p1 = Mock(x=0.0, y=0.0, z=0.0)
        p2 = Mock(x=1.0, y=1.0, z=1.0)
        
        result = distance(p1, p2)
        expected = np.sqrt(3)  # sqrt(1^2 + 1^2 + 1^2)
        
        assert np.isclose(result, expected)
    
    def test_distance_same_point(self):
        """Test distance between same point is zero"""
        p1 = Mock(x=0.5, y=0.5, z=0.5)
        p2 = Mock(x=0.5, y=0.5, z=0.5)
        
        result = distance(p1, p2)
        assert result == 0.0
    
    def test_distance_xy_plane(self):
        """Test 2D distance (z=0)"""
        p1 = Mock(x=0.0, y=0.0, z=0.0)
        p2 = Mock(x=3.0, y=4.0, z=0.0)
        
        result = distance(p1, p2)
        expected = 5.0  # 3-4-5 triangle
        
        assert np.isclose(result, expected)


class TestAngleBetweenVectors:
    """Test angle calculation"""
    
    def test_angle_parallel_vectors(self):
        """Parallel vectors should have 0 degree angle"""
        v1 = np.array([1.0, 0.0, 0.0])
        v2 = np.array([2.0, 0.0, 0.0])
        
        result = angle_between_vectors(v1, v2)
        assert np.isclose(result, 0.0)
    
    def test_angle_perpendicular_vectors(self):
        """Perpendicular vectors should have 90 degree angle"""
        v1 = np.array([1.0, 0.0, 0.0])
        v2 = np.array([0.0, 1.0, 0.0])
        
        result = angle_between_vectors(v1, v2)
        assert np.isclose(result, 90.0)
    
    def test_angle_opposite_vectors(self):
        """Opposite vectors should have 180 degree angle"""
        v1 = np.array([1.0, 0.0, 0.0])
        v2 = np.array([-1.0, 0.0, 0.0])
        
        result = angle_between_vectors(v1, v2)
        assert np.isclose(result, 180.0)
    
    def test_angle_45_degrees(self):
        """Test 45 degree angle"""
        v1 = np.array([1.0, 0.0, 0.0])
        v2 = np.array([1.0, 1.0, 0.0])
        
        result = angle_between_vectors(v1, v2)
        assert np.isclose(result, 45.0, atol=0.1)
    
    def test_angle_zero_vector(self):
        """Zero vector should return 0 degrees"""
        v1 = np.array([0.0, 0.0, 0.0])
        v2 = np.array([1.0, 1.0, 1.0])
        
        result = angle_between_vectors(v1, v2)
        assert result == 0.0


class TestPalmCenter:
    """Test palm center calculation"""
    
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
    
    def test_palm_center_uniform_grid(self):
        """Test palm center with uniform coordinates"""
        # Create 21 landmarks (only first 18 matter for palm center)
        positions = [(0.1, 0.1, 0.0)] * 21
        positions[0] = (0.0, 0.0, 0.0)   # Wrist
        positions[5] = (0.1, 0.0, 0.0)   # Index MCP
        positions[9] = (0.2, 0.0, 0.0)   # Middle MCP
        positions[13] = (0.3, 0.0, 0.0)  # Ring MCP
        positions[17] = (0.4, 0.0, 0.0)  # Pinky MCP
        
        landmarks = self._create_mock_landmarks(positions)
        result = compute_palm_center(landmarks)
        
        # Mean of [0.0, 0.1, 0.2, 0.3, 0.4] = 0.2
        assert np.isclose(result['x'], 0.2)
        assert np.isclose(result['y'], 0.0)
        assert np.isclose(result['z'], 0.0)
    
    def test_palm_center_all_same(self):
        """Test when all key landmarks are at same position"""
        positions = [(0.5, 0.5, 0.5)] * 21
        landmarks = self._create_mock_landmarks(positions)
        
        result = compute_palm_center(landmarks)
        
        assert result['x'] == 0.5
        assert result['y'] == 0.5
        assert result['z'] == 0.5
    
    def test_palm_center_realistic(self):
        """Test with realistic hand landmark positions"""
        positions = [(0.0, 0.0, 0.0)] * 21
        positions[0] = (0.5, 0.8, 0.0)   # Wrist
        positions[5] = (0.4, 0.6, 0.0)   # Index MCP
        positions[9] = (0.5, 0.6, 0.0)   # Middle MCP
        positions[13] = (0.6, 0.6, 0.0)  # Ring MCP
        positions[17] = (0.7, 0.6, 0.0)  # Pinky MCP
        
        landmarks = self._create_mock_landmarks(positions)
        result = compute_palm_center(landmarks)
        
        # Mean x = (0.5 + 0.4 + 0.5 + 0.6 + 0.7) / 5 = 0.54
        # Mean y = (0.8 + 0.6 + 0.6 + 0.6 + 0.6) / 5 = 0.64
        assert np.isclose(result['x'], 0.54)
        assert np.isclose(result['y'], 0.64)


class TestPalmSize:
    """Test palm size calculation"""
    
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
    
    def test_palm_size_unit_distance(self):
        """Test palm size with unit distance"""
        positions = [(0.0, 0.0, 0.0)] * 21
        positions[0] = (0.0, 0.0, 0.0)   # Wrist
        positions[9] = (1.0, 0.0, 0.0)   # Middle MCP
        
        landmarks = self._create_mock_landmarks(positions)
        result = compute_palm_size(landmarks)
        
        assert np.isclose(result, 1.0)
    
    def test_palm_size_realistic(self):
        """Test with realistic hand proportions"""
        positions = [(0.0, 0.0, 0.0)] * 21
        positions[0] = (0.5, 0.8, 0.0)   # Wrist
        positions[9] = (0.5, 0.6, 0.0)   # Middle MCP (20% above wrist)
        
        landmarks = self._create_mock_landmarks(positions)
        result = compute_palm_size(landmarks)
        
        expected = 0.2  # Distance in y-axis
        assert np.isclose(result, expected)


class TestVectorOperations:
    """Test vector helper functions"""
    
    def test_vector_from_points(self):
        """Test vector creation from two points"""
        p1 = Mock(x=0.0, y=0.0, z=0.0)
        p2 = Mock(x=1.0, y=2.0, z=3.0)
        
        result = vector_from_points(p1, p2)
        expected = np.array([1.0, 2.0, 3.0])
        
        assert np.allclose(result, expected)
    
    def test_magnitude_unit_vector(self):
        """Test magnitude of unit vector"""
        v = np.array([1.0, 0.0, 0.0])
        result = magnitude(v)
        assert np.isclose(result, 1.0)
    
    def test_magnitude_3d_vector(self):
        """Test magnitude of 3D vector"""
        v = np.array([3.0, 4.0, 0.0])
        result = magnitude(v)
        assert np.isclose(result, 5.0)  # 3-4-5 triangle


if __name__ == '__main__':
    pytest.main([__file__, '-v'])



