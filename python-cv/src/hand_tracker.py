"""
Hand Tracker Module
Uses MediaPipe HandLandmarker (new API 0.10.31+) to detect hand landmarks and recognize gestures
"""

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2
import numpy as np
import urllib.request
import os


class HandTracker:
    def __init__(self):
        """Initialize MediaPipe Hand Landmarker"""
        
        # Download model if not exists
        model_path = self._ensure_model()
        
        # Create Hand Landmarker options
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Create the hand landmarker
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        
        # MediaPipe Hand Landmark IDs (same as before)
        self.THUMB_TIP = 4       # Thumb tip
        self.THUMB_MCP = 2       # Thumb base
        self.INDEX_TIP = 8       # Index finger tip
        self.INDEX_MCP = 5       # Index finger base
        self.MIDDLE_TIP = 12     # Middle finger tip
        self.MIDDLE_MCP = 9      # Middle finger base
        self.RING_TIP = 16       # Ring finger tip
        self.RING_MCP = 13       # Ring finger base
        self.PINKY_TIP = 20      # Pinky tip
        self.PINKY_MCP = 17      # Pinky base
        self.WRIST = 0           # Wrist
        
        # For tracking state
        self.last_hand_position_y = None
        self.scroll_accumulator = 0
        
        self.frame_counter = 0
        
        print("MediaPipe Hands initialisiert")
    
    def _ensure_model(self):
        """Download hand landmarker model if not exists"""
        model_dir = "models"
        model_filename = "hand_landmarker.task"
        model_path = os.path.join(model_dir, model_filename)
        
        # Create models directory if not exists
        if not os.path.exists(model_dir):
            os.makedirs(model_dir)
            print(f"Erstelle Ordner: {model_dir}")
        
        # Download model if not exists
        if not os.path.exists(model_path):
            print("Lade Hand-Tracking-Modell herunter...")
            print("(Nur beim ersten Start noetig, ~10 MB)")
            
            model_url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            
            try:
                urllib.request.urlretrieve(model_url, model_path)
                print(f"Modell heruntergeladen: {model_path}")
            except Exception as e:
                raise RuntimeError(f"Fehler beim Herunterladen des Modells: {e}")
        
        return model_path
    
    def process(self, frame, click_threshold=0.05):
        """
        Process frame and detect hand landmarks
        
        Args:
            frame: BGR image from OpenCV
            click_threshold: Distance threshold for click gesture
            
        Returns:
            Dictionary with detection results
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Create MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Process the frame
        self.frame_counter += 1
        timestamp_ms = self.frame_counter * 33  # Assuming ~30 FPS
        
        result = self.landmarker.detect_for_video(mp_image, timestamp_ms)
        
        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]  # First hand
            
            # Check if only index finger is extended
            is_pointing = self._is_index_only_extended(landmarks)
            
            # Check for click gesture (thumb + index finger close together)
            is_clicking = self._is_click_gesture(landmarks, click_threshold)
            
            # Check for right-click gesture (thumb + middle finger)
            is_right_clicking = self._is_right_click_gesture(landmarks, click_threshold)
            
            # Check for fist (all fingers closed)
            is_fist = self._is_fist_closed(landmarks)
            
            # Check for scroll gesture and get scroll amount
            scroll_amount = self._get_scroll_amount(landmarks)
            
            # Get index finger tip position
            index_tip = landmarks[self.INDEX_TIP]
            
            return {
                'detected': True,
                'is_pointing': is_pointing,
                'is_clicking': is_clicking,
                'is_right_clicking': is_right_clicking,
                'is_fist': is_fist,
                'scroll_amount': scroll_amount,
                'position': {
                    'x': index_tip.x,
                    'y': index_tip.y,
                    'z': index_tip.z
                },
                'landmarks': landmarks
            }
        
        return {'detected': False}
    
    def _is_index_only_extended(self, landmarks):
        """
        Check if only the index finger is extended
        
        Args:
            landmarks: List of normalized landmarks
            
        Returns:
            True if pointing gesture detected
        """
        index_tip = landmarks[self.INDEX_TIP]
        index_mcp = landmarks[self.INDEX_MCP]
        middle_tip = landmarks[self.MIDDLE_TIP]
        middle_mcp = landmarks[self.MIDDLE_MCP]
        ring_tip = landmarks[self.RING_TIP]
        ring_mcp = landmarks[self.RING_MCP]
        pinky_tip = landmarks[self.PINKY_TIP]
        pinky_mcp = landmarks[self.PINKY_MCP]
        
        # Index must be extended (tip Y < base Y)
        index_extended = index_tip.y < index_mcp.y
        
        # Others must be folded (tip Y > base Y)
        middle_folded = middle_tip.y > middle_mcp.y
        ring_folded = ring_tip.y > ring_mcp.y
        pinky_folded = pinky_tip.y > pinky_mcp.y
        
        return index_extended and middle_folded and ring_folded and pinky_folded
    
    def _is_click_gesture(self, landmarks, threshold=0.05):
        """
        Check if thumb and index finger are close together (click gesture)
        
        Args:
            landmarks: List of normalized landmarks
            threshold: Distance threshold for click (default 0.05 = 5%)
            
        Returns:
            True if click gesture detected
        """
        thumb_tip = landmarks[self.THUMB_TIP]
        index_tip = landmarks[self.INDEX_TIP]
        
        # Calculate Euclidean distance between thumb and index tips
        dx = thumb_tip.x - index_tip.x
        dy = thumb_tip.y - index_tip.y
        dz = thumb_tip.z - index_tip.z
        
        distance = (dx**2 + dy**2 + dz**2) ** 0.5
        
        return distance < threshold
    
    def _is_right_click_gesture(self, landmarks, threshold=0.05):
        """
        Check if thumb and middle finger are close together (right-click gesture)
        
        Args:
            landmarks: List of normalized landmarks
            threshold: Distance threshold for right-click
            
        Returns:
            True if right-click gesture detected
        """
        thumb_tip = landmarks[self.THUMB_TIP]
        middle_tip = landmarks[self.MIDDLE_TIP]
        
        # Calculate distance
        dx = thumb_tip.x - middle_tip.x
        dy = thumb_tip.y - middle_tip.y
        dz = thumb_tip.z - middle_tip.z
        
        distance = (dx**2 + dy**2 + dz**2) ** 0.5
        
        return distance < threshold
    
    def _is_fist_closed(self, landmarks):
        """
        Check if hand is in a fist (all fingers closed)
        
        Args:
            landmarks: List of normalized landmarks
            
        Returns:
            True if fist is closed
        """
        # All fingertips should be below their MCP joints
        index_closed = landmarks[self.INDEX_TIP].y > landmarks[self.INDEX_MCP].y
        middle_closed = landmarks[self.MIDDLE_TIP].y > landmarks[self.MIDDLE_MCP].y
        ring_closed = landmarks[self.RING_TIP].y > landmarks[self.RING_MCP].y
        pinky_closed = landmarks[self.PINKY_TIP].y > landmarks[self.PINKY_MCP].y
        
        # Thumb should be close to palm
        thumb_closed = landmarks[self.THUMB_TIP].x < landmarks[self.THUMB_MCP].x + 0.05
        
        return index_closed and middle_closed and ring_closed and pinky_closed and thumb_closed
    
    def _get_scroll_amount(self, landmarks):
        """
        Get scroll amount based on hand movement when fist is closed
        
        Args:
            landmarks: List of normalized landmarks
            
        Returns:
            Scroll amount (negative = down, positive = up), or 0 if not scrolling
        """
        # Only scroll if fist is closed
        if not self._is_fist_closed(landmarks):
            self.last_hand_position_y = None
            self.scroll_accumulator = 0
            return 0
        
        # Get current wrist position
        wrist_y = landmarks[self.WRIST].y
        
        # Calculate movement
        if self.last_hand_position_y is not None:
            delta_y = self.last_hand_position_y - wrist_y  # Inverted (up = positive)
            
            # Accumulate small movements
            self.scroll_accumulator += delta_y
            
            # Only trigger scroll if accumulated enough movement
            if abs(self.scroll_accumulator) > 0.02:  # 2% threshold
                scroll_amount = int(self.scroll_accumulator * 500)  # Scale to pixels
                self.scroll_accumulator = 0  # Reset
                self.last_hand_position_y = wrist_y
                return scroll_amount
        
        self.last_hand_position_y = wrist_y
        return 0
    
    def draw_landmarks(self, frame, landmarks):
        """
        Draw hand landmarks on frame
        
        Args:
            frame: OpenCV frame (BGR)
            landmarks: List of normalized landmarks
        """
        h, w, _ = frame.shape
        
        # Draw connections
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),  # Index
            (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
            (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
            (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
            (5, 9), (9, 13), (13, 17)  # Palm
        ]
        
        # Draw connections (yellow)
        for start, end in connections:
            start_point = (int(landmarks[start].x * w), int(landmarks[start].y * h))
            end_point = (int(landmarks[end].x * w), int(landmarks[end].y * h))
            cv2.line(frame, start_point, end_point, (0, 255, 255), 2)
        
        # Draw landmarks (green)
        for landmark in landmarks:
            x = int(landmark.x * w)
            y = int(landmark.y * h)
            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)
            cv2.circle(frame, (x, y), 5, (255, 255, 255), 1)
