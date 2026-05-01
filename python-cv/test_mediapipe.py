"""
Quick test to check MediaPipe API
"""
import mediapipe as mp

print("MediaPipe version:", mp.__version__)
print("\nAvailable attributes:")
print(dir(mp))

try:
    print("\nTrying mp.solutions.hands...")
    hands = mp.solutions.hands
    print("SUCCESS: mp.solutions.hands exists")
    print("Hands attributes:", dir(hands))
except AttributeError as e:
    print(f"ERROR: {e}")

try:
    print("\nTrying direct import...")
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    print("SUCCESS: Direct import works")
    print("Vision module:", dir(vision))
except Exception as e:
    print(f"ERROR: {e}")



