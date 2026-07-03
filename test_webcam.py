import cv2
print("Testing webcam 0")
cap = cv2.VideoCapture(0)
success, frame = cap.read()
print(f"Webcam 0 success: {success}")
if not success:
    print("Trying webcam 1")
    cap = cv2.VideoCapture(1)
    success, frame = cap.read()
    print(f"Webcam 1 success: {success}")
