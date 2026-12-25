# Architecture

```
Webcam -> Camera -> mirror -> HandTracker (MediaPipe)      [worker thread: Pipeline]
                                   |
                                   v
Controller: map to work area -> EMA smoothing -> hit test -> dwell -> pinch
                                   |
                                   v
TypingEngine (text) -> SystemTyper (optional, Notepad only)  [Streamlit script]
```

| File | Role |
|---|---|
| src/camera.py | open/read/release, loss detection, FPS |
| src/pipeline.py | camera and tracking thread, keeps only the newest frame |
| src/hand_tracker.py | 21 hand landmarks, hand side |
| src/cursor_controller.py | coordinate mapping and smoothing |
| src/calibration.py | two-corner work area |
| src/pinch_detector.py | distance / palm length, hysteresis, cooldown |
| src/keyboard_layout.py, keyboard_logic.py | key rectangles, hit test, dwell |
| src/typing_engine.py | text, Clear confirmation, WPM |
| src/system_input.py | SendInput with safety rules |
| src/metrics.py | evaluation and CSV |
| src/controller.py | connects the logic, testable without camera or UI |
| app.py | Streamlit page and main loop |
| src/ui/web.py | keyboard and text HTML |

Design notes:
- The cursor freezes while the fingers are closing, so the pinch does not move it off the key.
- A click needs an open hand first, so a hand appearing already pinched types nothing.
- Deep learning is only the pre-trained MediaPipe model. No custom model was trained.
