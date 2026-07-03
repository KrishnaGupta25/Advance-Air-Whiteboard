import cv2
import numpy as np
import math
from hand_tracker import HandTracker
from gesture_controller import GestureController

xp, yp = 0, 0
smooth_x, smooth_y = 0, 0

canvas = None

draw_color = (255, 0, 255)

brush_thickness = 4
eraser_thickness = 50
max_stroke_jump = 90

colors = [
    ((255, 0, 255), "Purple"),
    ((255, 0, 0), "Blue"),
    ((0, 255, 0), "Green"),
    ((0, 0, 255), "Red"),
    ((0, 255, 255), "Yellow"),
    ((0, 165, 255), "Orange"),
    ((255, 255, 0), "Cyan"),
    ((255, 255, 255), "White"),
    ((0, 0, 0), "Black")
]


def smooth_point(raw_x, raw_y):
    global smooth_x, smooth_y

    if smooth_x == 0 and smooth_y == 0:
        smooth_x, smooth_y = raw_x, raw_y
        return smooth_x, smooth_y

    distance = math.hypot(raw_x - smooth_x, raw_y - smooth_y)
    alpha = np.interp(distance, [0, 60], [0.30, 0.75])

    smooth_x = int(alpha * raw_x + (1 - alpha) * smooth_x)
    smooth_y = int(alpha * raw_y + (1 - alpha) * smooth_y)

    return smooth_x, smooth_y


def map_to_screen(raw_x, raw_y, width, height):
    x_margin = int(width * 0.05)
    top_margin = int(height * 0.10)
    bottom_margin = int(height * 0.05)

    mapped_x = np.interp(raw_x, [x_margin, width - x_margin], [0, width - 1])
    mapped_y = np.interp(raw_y, [top_margin, height - bottom_margin], [80, height - 1])

    mapped_x = int(np.clip(mapped_x, 0, width - 1))
    mapped_y = int(np.clip(mapped_y, 80, height - 1))

    return mapped_x, mapped_y


def draw_toolbar(frame):
    height, width, _ = frame.shape
    box_width = width // len(colors)

    for i, (color, name) in enumerate(colors):

        x1 = i * box_width
        x2 = width if i == len(colors) - 1 else (i + 1) * box_width

        cv2.rectangle(frame,
                      (x1, 0),
                      (x2, 80),
                      color,
                      -1)

        text_color = (0, 0, 0)

        if color == (0, 0, 0):
            text_color = (255, 255, 255)

        cv2.putText(frame,
                    name,
                    (x1 + 10, 45),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    text_color,
                    2)

    return frame


def main():

    global xp, yp
    global smooth_x, smooth_y
    global canvas
    global brush_thickness
    global draw_color

    print("Opening webcam...")
    cap = cv2.VideoCapture(0)

    cap.set(3, 1280)
    cap.set(4, 720)

    print("Initializing HandTracker...")
    detector = HandTracker()
    print("HandTracker initialized. Starting loop.")

    active_mode = "NONE"
    pending_mode = "NONE"
    pending_count = 0
    last_mode = "NONE"
    pen_down = False

    frame_count = 0
    while True:

        success, frame = cap.read()

        if not success:
            print("Failed to read from webcam!")
            break
        if frame_count == 0:
            print("Successfully read first frame from webcam. Showing window...")
        frame_count += 1

        frame = cv2.flip(frame, 1)
        height, width, _ = frame.shape

        if canvas is None or canvas.shape[:2] != frame.shape[:2]:
            canvas = np.zeros((height, width, 3), np.uint8)

        frame = draw_toolbar(frame)

        frame = detector.find_hands(frame)

        landmarks = detector.find_position(frame)

        if landmarks:

            raw_x, raw_y = landmarks[8][1], landmarks[8][2]
            mapped_x, mapped_y = map_to_screen(raw_x, raw_y, width, height)
            x1, y1 = smooth_point(mapped_x, mapped_y)

            fingers = GestureController.fingers_up(landmarks)

            raw_mode = GestureController.detect_mode(fingers)
            thumb_x, thumb_y = landmarks[4][1], landmarks[4][2]
            wrist_x, wrist_y = landmarks[0][1], landmarks[0][2]
            palm_x, palm_y = landmarks[9][1], landmarks[9][2]

            pinch_distance = math.hypot(raw_x - thumb_x, raw_y - thumb_y)
            palm_size = max(math.hypot(palm_x - wrist_x, palm_y - wrist_y), 1)
            pinch_ratio = pinch_distance / palm_size

            if pinch_ratio < 0.35:
                pen_down = True
            elif pinch_ratio > 0.52:
                pen_down = False

            gesture_mode = "NONE" if raw_mode == "DRAW" else raw_mode

            if gesture_mode == pending_mode:
                pending_count += 1
            else:
                pending_mode = gesture_mode
                pending_count = 1

            required_frames = 3
            if gesture_mode in ("ERASE", "CLEAR"):
                required_frames = 8
            elif gesture_mode == "SELECT":
                required_frames = 2

            if pending_count >= required_frames:
                active_mode = gesture_mode

            mode = "DRAW" if pen_down else active_mode

            if mode != last_mode:
                xp, yp = 0, 0
                last_mode = mode

            # COLOR SELECTION
            if mode == "SELECT" and raw_y < 80:
                color_values = [color for color, _ in colors]
                box_width = width // len(color_values)

                selected = raw_x // box_width

                if selected < len(color_values):
                    draw_color = color_values[selected]

                xp, yp = 0, 0
                smooth_x, smooth_y = 0, 0

            cv2.putText(frame,
                        f"Mode: {mode}",
                        (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2)

            cv2.putText(frame,
                        f"Thickness: {brush_thickness}",
                        (20, 170),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (255, 0, 0),
                        2)

            pinch_text = "Pinch: DOWN" if pen_down else "Pinch: UP"
            pinch_color = (0, 255, 0) if pen_down else (0, 0, 255)
            cv2.putText(frame,
                        pinch_text,
                        (20, 220),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        pinch_color,
                        2)

            # DRAW
            if mode == "DRAW":

                cv2.circle(frame,
                           (x1, y1),
                           15,
                           draw_color,
                           cv2.FILLED)

                if xp == 0 and yp == 0:
                    xp, yp = x1, y1

                stroke_jump = math.hypot(x1 - xp, y1 - yp)

                if stroke_jump <= max_stroke_jump:
                    cv2.line(canvas,
                             (xp, yp),
                             (x1, y1),
                             draw_color,
                             brush_thickness,
                             cv2.LINE_AA)

                xp, yp = x1, y1

            # THICKNESS CONTROL
            elif mode == "THICKNESS" and not pen_down:

                raw_tx, raw_ty = landmarks[4][1], landmarks[4][2]
                tx, ty = map_to_screen(raw_tx, raw_ty, width, height)

                cv2.circle(frame,
                           (tx, ty),
                           10,
                           (0, 255, 255),
                           cv2.FILLED)

                cv2.line(frame,
                         (tx, ty),
                         (x1, y1),
                         (0, 255, 255),
                         3)

                distance = math.hypot(
                    x1 - tx,
                    y1 - ty
                )

                new_thickness = int(
                    np.interp(
                        distance,
                        [40, 180],
                        [5, 40]
                    )
                )

                brush_thickness = int(
                    0.8 * brush_thickness +
                    0.2 * new_thickness
                )

                xp, yp = 0, 0
                smooth_x, smooth_y = 0, 0

            # ERASER
            elif mode == "ERASE" and gesture_mode == "ERASE" and not pen_down:

                cv2.circle(frame,
                           (x1, y1),
                           20,
                           (0, 0, 255),
                           cv2.FILLED)

                if xp == 0 and yp == 0:
                    xp, yp = x1, y1

                stroke_jump = math.hypot(x1 - xp, y1 - yp)

                if stroke_jump <= max_stroke_jump:
                    cv2.line(canvas,
                             (xp, yp),
                             (x1, y1),
                             (0, 0, 0),
                             eraser_thickness,
                             cv2.LINE_AA)

                xp, yp = x1, y1

            # CLEAR CANVAS
            elif mode == "CLEAR":

                canvas = np.zeros((height, width, 3), np.uint8)

                xp, yp = 0, 0
                smooth_x, smooth_y = 0, 0

            else:
                xp, yp = 0, 0

        else:
            xp, yp = 0, 0
            smooth_x, smooth_y = 0, 0
            active_mode = "NONE"
            pending_mode = "NONE"
            pending_count = 0
            pen_down = False

        gray = cv2.cvtColor(canvas,
                            cv2.COLOR_BGR2GRAY)

        _, inv = cv2.threshold(gray,
                               50,
                               255,
                               cv2.THRESH_BINARY_INV)

        inv = cv2.cvtColor(inv,
                           cv2.COLOR_GRAY2BGR)

        frame = cv2.bitwise_and(frame,
                                inv)

        frame = cv2.bitwise_or(frame,
                               canvas)

        cv2.imshow("Advanced Air Whiteboard",
                   frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('c'):
            canvas = np.zeros((height, width, 3), np.uint8)

        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
