import cv2
import numpy as np
from hand_tracker import HandTracker

try:
    print("Testing HandTracker init")
    tracker = HandTracker()
    print("Init successful")
    
    img = np.zeros((720, 1280, 3), dtype=np.uint8)
    print("Testing find_hands")
    img = tracker.find_hands(img)
    print("find_hands successful")
    
    print("Testing find_position")
    pos = tracker.find_position(img)
    print("find_position successful")
except Exception as e:
    print(f"ERROR: {e}")
