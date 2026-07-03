import cv2
import mediapipe as mp
import numpy as np

class HandTracker:
    def __init__(self):
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        VisionRunningMode = mp.tasks.vision.RunningMode

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
            running_mode=VisionRunningMode.IMAGE,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.detector = HandLandmarker.create_from_options(options)
        self.results = None

    def find_hands(self, img, draw=True):
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        
        self.results = self.detector.detect(mp_image)

        if self.results and self.results.hand_landmarks:
            for hand_landmarks in self.results.hand_landmarks:
                if draw:
                    h, w, _ = img.shape
                    points = [(int(lm.x * w), int(lm.y * h)) for lm in hand_landmarks]
                    
                    connections = [
                        (0, 1), (1, 2), (2, 3), (3, 4),
                        (0, 5), (5, 6), (6, 7), (7, 8),
                        (5, 9), (9, 10), (10, 11), (11, 12),
                        (9, 13), (13, 14), (14, 15), (15, 16),
                        (13, 17), (17, 18), (18, 19), (19, 20), (0, 17)
                    ]
                    
                    for connection in connections:
                        cv2.line(img, points[connection[0]], points[connection[1]], (0, 255, 0), 2)
                        
                    for point in points:
                        cv2.circle(img, point, 4, (0, 0, 255), cv2.FILLED)

        return img

    def find_position(self, img):
        landmarks = []

        if self.results and self.results.hand_landmarks:
            hand_landmarks = self.results.hand_landmarks[0]
            h, w, _ = img.shape

            for idx, lm in enumerate(hand_landmarks):
                cx = int(lm.x * w)
                cy = int(lm.y * h)
                landmarks.append([idx, cx, cy])

        return landmarks