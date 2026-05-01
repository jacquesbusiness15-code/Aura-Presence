"""
Camera Capture Module
Handles webcam access and frame reading with OpenCV
"""

import cv2


class Camera:
    def __init__(self, device_id=0, width=640, height=480):
        """
        Initialize camera capture
        
        Args:
            device_id: Camera device ID (0 for default camera)
            width: Frame width
            height: Frame height
        """
        self.cap = cv2.VideoCapture(device_id)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        if not self.cap.isOpened():
            raise RuntimeError("Kamera konnte nicht geoeffnet werden. Bitte pruefe deine Webcam-Verbindung.")
        
        print(f"Kamera initialisiert: {width}x{height}")
    
    def read_frame(self):
        """
        Read a single frame from camera
        
        Returns:
            Frame as numpy array (BGR format), or None if failed
        """
        ret, frame = self.cap.read()
        if ret:
            # Mirror frame for natural control (like looking in a mirror)
            return cv2.flip(frame, 1)
        return None
    
    def release(self):
        """Release camera resources"""
        self.cap.release()
        print("Kamera freigegeben")

