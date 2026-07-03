# Advanced Air Whiteboard

Advanced Air Whiteboard is a webcam-based drawing app built with Python, OpenCV, and MediaPipe. It tracks your hand in real time and lets you draw in the air using hand gestures.

## Features

- Real-time hand tracking with MediaPipe
- Air drawing on a virtual canvas
- Pinch-to-draw control for cleaner handwriting
- Color toolbar at the top of the screen
- Brush thickness control
- Eraser and clear-canvas gestures
- Keyboard shortcuts for quick control

## Tech Stack

- Python
- OpenCV
- MediaPipe
- NumPy

## Installation

Clone the repository:

```bash
git clone https://github.com/KrishnaGupta25/Advance-Air-Whiteboard.git
cd Advance-Air-Whiteboard
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the App

```bash
python main.py
```

Make sure your webcam is available and not being used by another application.

## Terminal Commands

If you are running this project from the downloaded folder on Windows, use:

```powershell
cd C:\Users\krish\Downloads\AirDrawing-main\AirDrawing-main
python main.py
```

If dependencies are not installed yet, run this first:

```powershell
pip install -r requirements.txt
```

To quit the app, press `q` in the app window.

## Hand Gestures

| Gesture | Mode | What It Does |
|---|---|---|
| Thumb and index finger separated | Pinch: UP | Pen is lifted. Move your hand without drawing. |
| Thumb and index finger close/touching | Pinch: DOWN | Pen is down. Move your hand to draw. |
| Index + middle fingers up | SELECT | Select a color from the top toolbar. |
| Thumb + index fingers up | THICKNESS | Adjust brush thickness by changing the distance between thumb and index. |
| Fist / all fingers down | ERASE | Erase from the canvas. Hold deliberately to avoid accidental erasing. |
| Four fingers up | CLEAR | Clear the full canvas. Hold deliberately. |

## Keyboard Shortcuts

| Key | Action |
|---|---|
| `c` | Clear canvas |
| `q` | Quit app |

## How to Write Better

- Use pinch control like a real pen:
  - `Pinch: UP` to move without drawing
  - `Pinch: DOWN` to write
- Write larger letters first, then reduce size as you get comfortable.
- Keep your hand well-lit.
- Keep your hand fully visible to the webcam.
- Avoid busy backgrounds if tracking becomes unstable.

## Troubleshooting

### Webcam Not Opening

Close any other app using the camera, then run:

```bash
python test_webcam.py
```

### App Feels Laggy or Inaccurate

Try these:

- Improve lighting.
- Move your hand slightly farther from the camera.
- Keep only one hand in the frame.
- Use slower, larger strokes.

### Random Lines While Writing

Use the pinch behavior:

- Separate thumb and index finger before moving to a new letter.
- Touch thumb and index finger only while making a stroke.

## Project Structure

```text
.
├── main.py
├── hand_tracker.py
├── gesture_controller.py
├── requirements.txt
├── hand_landmarker.task
├── test_webcam.py
├── assets/
└── utils/
```

## License

This project is for learning and experimentation.
