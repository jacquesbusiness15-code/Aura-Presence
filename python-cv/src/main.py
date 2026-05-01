"""
Aura Presence - Gesture Recognition Engine (NEW ARCHITECTURE)
Main application entry point with palm-center tracking and WebSocket IPC

Controls:
  Index+Middle extended → Cursor movement (palm-center based)
  Index curl → Left click
  Middle curl → Right click
  Thumb+Index+Middle + hand up/down → Scroll
  Fist → Ignored (no input)
  'D' key → Toggle DRY_RUN mode
  'K' key → Take screenshot
  'Q' key → Quit
"""

import cv2
import time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import os
import urllib.request
from datetime import datetime

# Import our modules
from camera import Camera
from gesture_engine import GestureEngine
from state_machine import GestureStateMachine
from mouse_driver import MouseDriver
from config_manager import ConfigManager


class HandLandmarkerWrapper:
    """Wrapper for MediaPipe HandLandmarker"""
    
    def __init__(self, config):
        """Initialize MediaPipe Hand Landmarker"""
        self.config = config
        
        # Download model if not exists
        model_path = self._ensure_model()
        
        # Create Hand Landmarker options
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=config.get('mediapipe_num_hands', 1),
            min_hand_detection_confidence=config.get('mediapipe_confidence', 0.5),
            min_hand_presence_confidence=config.get('mediapipe_confidence', 0.5),
            min_tracking_confidence=config.get('mediapipe_confidence', 0.5)
        )
        
        # Create the hand landmarker
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self.frame_counter = 0
        
        print("[MediaPipe] Hand Landmarker initialized")
    
    def _ensure_model(self):
        """Download hand landmarker model if not exists"""
        model_dir = "models"
        model_filename = "hand_landmarker.task"
        model_path = os.path.join(model_dir, model_filename)
        
        if not os.path.exists(model_dir):
            os.makedirs(model_dir)
            print(f"[MediaPipe] Created directory: {model_dir}")
        
        if not os.path.exists(model_path):
            print("[MediaPipe] Downloading hand tracking model...")
            print("[MediaPipe] (Only needed on first start, ~10 MB)")
            
            model_url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            
            try:
                urllib.request.urlretrieve(model_url, model_path)
                print(f"[MediaPipe] Model downloaded: {model_path}")
            except Exception as e:
                raise RuntimeError(f"Error downloading model: {e}")
        
        return model_path
    
    def process_frame(self, frame):
        """
        Process frame and detect hand landmarks
        
        Args:
            frame: OpenCV frame (BGR)
            
        Returns:
            list or None: Hand landmarks if detected, None otherwise
        """
        self.frame_counter += 1
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Create MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Detect landmarks (with timestamp)
        timestamp_ms = int(time.time() * 1000)
        detection_result = self.landmarker.detect_for_video(mp_image, timestamp_ms)
        
        if detection_result.hand_landmarks:
            return detection_result.hand_landmarks[0]  # First hand
        
        return None


def draw_hand_landmarks(frame, landmarks):
    """
    Draw MediaPipe hand landmarks on frame (manual drawing for MediaPipe 0.10.31+)
    
    Args:
        frame: OpenCV frame
        landmarks: MediaPipe hand landmarks (NormalizedLandmarkList)
    """
    if landmarks is None:
        return
    
    # Get frame dimensions
    h, w, _ = frame.shape
    
    # Hand connections (MediaPipe topology)
    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
        (0, 5), (5, 6), (6, 7), (7, 8),  # Index
        (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
        (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
        (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
        (5, 9), (9, 13), (13, 17)  # Palm
    ]
    
    # Draw connections (lines)
    for connection in HAND_CONNECTIONS:
        start_idx, end_idx = connection
        start = landmarks[start_idx]
        end = landmarks[end_idx]
        
        start_point = (int(start.x * w), int(start.y * h))
        end_point = (int(end.x * w), int(end.y * h))
        
        # Draw line
        cv2.line(frame, start_point, end_point, (0, 255, 0), 2)
    
    # Draw landmarks (circles)
    for i, landmark in enumerate(landmarks):
        x = int(landmark.x * w)
        y = int(landmark.y * h)
        
        # Fingertips are larger
        if i in [4, 8, 12, 16, 20]:  # Fingertip indices
            cv2.circle(frame, (x, y), 6, (255, 0, 255), -1)
        else:
            cv2.circle(frame, (x, y), 4, (0, 255, 255), -1)


def draw_debug_overlay(frame, fsm_output, config):
    """
    Draw debug information on frame
    
    Args:
        frame: OpenCV frame
        fsm_output: State machine output dict
        config: Configuration manager
    """
    if not config.get('show_debug_overlay', True):
        return
    
    state = fsm_output['state']
    palm_center = fsm_output['palm_center']
    palm_delta = fsm_output['palm_delta']
    fingers = fsm_output['fingers']
    
    # State indicator (top-left)
    color_map = {
        'IDLE': (128, 128, 128),       # Gray
        'READY': (0, 255, 255),         # Yellow
        'POINTER_ACTIVE': (0, 255, 0),  # Green
        'CLICK_PENDING_INDEX': (0, 0, 255),  # Red
        'CLICK_PENDING_MIDDLE': (0, 165, 255),  # Orange
        'SCROLL_ACTIVE': (255, 0, 255),  # Magenta
        'IGNORED': (0, 0, 128)           # Dark Red
    }
    
    color = color_map.get(state, (255, 255, 255))
    
    cv2.putText(frame, f"State: {state}", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    
    # DRY_RUN Mode Indicator (IMPORTANT!)
    dry_run = config.get('dry_run', True)
    mode_text = "TEST MODE" if dry_run else "LIVE MODE"
    mode_color = (0, 255, 255) if dry_run else (0, 0, 255)  # Yellow for test, Red for live
    cv2.putText(frame, mode_text, (10, 70), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, mode_color, 2)
    
    # Palm center position
    cv2.putText(frame, f"Palm: ({palm_center['x']:.2f}, {palm_center['y']:.2f})", 
                (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Palm delta
    cv2.putText(frame, f"Delta: {palm_delta:.4f}", 
                (10, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # NEW: Finger curl states with 3-level display (right side)
    y_offset = 30
    for finger_name in ['thumb', 'index', 'middle', 'ring', 'pinky']:
        finger = fingers[finger_name]
        curl_state = finger['curl_state']
        
        # Color based on curl state
        if curl_state.value == 'extended':
            state_text = "EXTENDED"
            finger_color = (0, 255, 0)  # Green
        elif curl_state.value == 'half_curled':
            state_text = "HALF"
            finger_color = (0, 255, 255)  # Yellow
        else:  # fully_curled
            state_text = "CURLED"
            finger_color = (128, 128, 128)  # Gray
        
        cv2.putText(frame, f"{finger_name.capitalize()}: {state_text}", 
                    (frame.shape[1] - 220, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, finger_color, 1)
        y_offset += 25
    
    # NEW: Thumb X-angle display
    if 'x_angle_state' in fingers['thumb']:
        thumb_angle = fingers['thumb']['x_angle']
        thumb_angle_state = fingers['thumb']['x_angle_state']
        cv2.putText(frame, f"Thumb Angle: {thumb_angle:.1f}deg ({thumb_angle_state.value}deg)", 
                    (frame.shape[1] - 350, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 165, 0), 1)
    
    # Action indicator
    if fsm_output['action']:
        action_text = fsm_output['action'].replace('_', ' ').upper()
        cv2.putText(frame, f"ACTION: {action_text}", 
                    (10, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)


def main():
    """Main application loop"""
    print("=" * 80)
    print("Aura Presence - Gesture Recognition Engine (NEW ARCHITECTURE)")
    print("=" * 80)
    print()
    print("Controls:")
    print("  Index+Middle extended -> Cursor movement (palm-center based)")
    print("  Index curl -> Left click")
    print("  Middle curl -> Right click")
    print("  Thumb+Index+Middle + hand up/down -> Scroll")
    print("  Fist -> Ignored (no input)")
    print("  'D' key -> Toggle DRY_RUN mode")
    print("  'Q' key -> Quit")
    print()
    print("="* 80)
    print()
    
    # Load configuration
    config_manager = ConfigManager('config.json')
    config = config_manager.get_all()
    
    # Print configuration
    config_manager.print_config()
    
    # Validate configuration
    is_valid, errors = config_manager.validate()
    if not is_valid:
        print("[ERROR] Invalid configuration:")
        for error in errors:
            print(f"  - {error}")
        return
    
    print("[OK] Configuration valid")
    print()
    
    # Initialize components
    try:
        print("Initializing components...")
        
        # Camera
        camera = Camera(
            device_id=0,
            width=config.get('camera_width', 640),
            height=config.get('camera_height', 480)
        )
        
        # MediaPipe
        mediapipe = HandLandmarkerWrapper(config)
        
        # Gesture Engine
        gesture_engine = GestureEngine(config)
        
        # State Machine
        fsm = GestureStateMachine(config)
        
        # Mouse Driver
        mouse_driver = MouseDriver(config, dry_run=config.get('dry_run', True))
        
        print("[OK] All components initialized")
        print()
        
    except Exception as e:
        print(f"[ERROR] Initialization failed: {e}")
        return
    
    print("Starting main loop...")
    print("Press 'D' to toggle DRY_RUN, 'Q' to quit")
    print()
    
    # FPS tracking
    fps_start_time = time.time()
    fps_frame_count = 0
    current_fps = 0.0
    
    try:
        while True:
            # Read frame
            frame = camera.read_frame()
            if frame is None:
                print("[WARNING] Failed to read frame")
                continue
            
            # Detect hand landmarks
            landmarks = mediapipe.process_frame(frame)
            
            if landmarks is not None:
                # Draw MediaPipe hand landmarks
                draw_hand_landmarks(frame, landmarks)
                
                # Process with gesture engine
                gesture_data = gesture_engine.process_landmarks(landmarks)
                
                # Update state machine
                fsm_output = fsm.update(gesture_data)
                
                # Execute actions based on state
                if fsm_output['state'] == 'POINTER_ACTIVE':
                    # Move cursor
                    mouse_driver.move_cursor(
                        fsm_output['palm_center'],
                        fsm_output['palm_size']
                    )
                
                # Check for actions (separate if statements, not elif!)
                if fsm_output['action'] == 'left_click':
                    mouse_driver.click('left')
                
                if fsm_output['action'] == 'right_click':
                    mouse_driver.click('right')
                
                if fsm_output['scroll_amount'] is not None:
                    mouse_driver.scroll(fsm_output['scroll_amount'])
                
                # Draw debug overlay
                draw_debug_overlay(frame, fsm_output, config)
            
            else:
                # No hand detected
                cv2.putText(frame, "No hand detected", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # FPS counter
            fps_frame_count += 1
            if time.time() - fps_start_time >= 1.0:
                current_fps = fps_frame_count / (time.time() - fps_start_time)
                fps_frame_count = 0
                fps_start_time = time.time()
            
            if config.get('show_fps', True):
                cv2.putText(frame, f"FPS: {current_fps:.1f}", 
                            (frame.shape[1] - 120, frame.shape[0] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Display frame
            cv2.imshow('Aura Presence - Gesture Recognition', frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            # Debug: Log all key presses
            if key != 255:  # 255 means no key pressed
                print(f"[DEBUG] Key pressed: {key} (char: {chr(key) if 32 <= key <= 126 else 'N/A'})")
            
            if key == ord('q') or key == ord('Q'):
                print("\n[INFO] Quit key pressed")
                break
            
            elif key == ord('d') or key == ord('D'):
                mouse_driver.toggle_dry_run()
            
            elif key == ord('k') or key == ord('K'):
                print("[DEBUG] K key detected! Taking screenshot...")
                # Take screenshot
                try:
                    # Use Windows Downloads folder
                    downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
                    
                    if not os.path.exists(downloads_folder):
                        print(f"[SCREENSHOT] ERROR: Downloads folder not found: {downloads_folder}")
                    else:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        screenshot_path = os.path.join(downloads_folder, f"AuraPresence_Screenshot_{timestamp}.png")
                        
                        success = cv2.imwrite(screenshot_path, frame)
                        if success:
                            print(f"\n{'='*60}")
                            print(f"[SCREENSHOT] SUCCESS!")
                            print(f"[SCREENSHOT] Saved to: {screenshot_path}")
                            print(f"{'='*60}\n")
                        else:
                            print(f"[SCREENSHOT] ERROR: Failed to save image")
                except Exception as e:
                    print(f"[SCREENSHOT] ERROR: {e}")
                    import traceback
                    traceback.print_exc()
    
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user")
    
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\nCleaning up...")
        camera.release()
        cv2.destroyAllWindows()
        print("[OK] Shutdown complete")


if __name__ == "__main__":
    main()
