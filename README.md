# Virtual On-Screen Keyboard Using Computer Vision

Type in the air with your index finger in front of a webcam. MediaPipe (pre-trained) finds the
hand landmarks; a thumb-index **pinch** presses the key under the cursor.

## Features
- Both hands, English and Arabic layouts, calibration, smoothing, live FPS and WPM
- Optional typing into Notepad (Windows), with an emergency stop
- Test mode that saves accuracy and latency to CSV

## Demo
No deployed demo. The app reads the webcam of the computer it runs on (OpenCV), so it does not
work on Streamlit Cloud. Run it locally.

## Run locally (Windows, Python 3.12)
Double-click `setup.bat` once, then `run.bat`. Or:

```powershell
git clone https://github.com/mahmoud20112004/Virtual-Keyboard.git
cd Virtual-Keyboard
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Dataset
No public dataset: hand detection uses the pre-trained MediaPipe Hand Landmarker.
The notebook can record our own open/pinch samples to tune the click threshold.
The outputs saved in the notebook use simulated samples unless it was re-run with a recording.

## Project structure
- `app.py`: Streamlit interface
- `model/`: preprocessing and `inference(data)`
- `src/`: camera, tracking and typing logic
- `notebooks/virtual_keyboard.ipynb`: experiments (`pip install -r requirements-notebook.txt`)
- `tests/`: run with `python -m pytest`
- `docs/`: architecture, user manual (Arabic), testing, limitations

See [CONTRIBUTIONS.md](CONTRIBUTIONS.md) for team roles.
