import json
import os

CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
CAMERA_BACKEND = "auto"
CAMERA_FOURCC = None
MAX_FAILED_READS = 10
RECONNECT_SECONDS = 2.0

MODEL_PATH = "assets/models/hand_landmarker.task"
CALIBRATION_PATH = "calibration.json"
SETTINGS_PATH = "settings.json"
RESULTS_DIR = "results"

PINCH_ON = 0.30
PINCH_OFF = 0.45
COOLDOWN_MS = 250
SMOOTHING = 0.5
DWELL_MS = 80
DEFAULT_AREA = (0.10, 0.35, 0.90, 0.90)

ALLOWED_TARGETS = ("notepad.exe",)

KEY_COLORS = {"normal": "#262b3a", "special": "#1f2330", "hover": "#5b8cff",
              "pressed": "#35c47c", "disabled": "#1b1e28"}

# Thresholds exported by the notebook. Only values measured on real recordings are applied.
_PINCH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "assets", "models", "pinch_config.json")
if os.path.exists(_PINCH_FILE):
    with open(_PINCH_FILE, encoding="utf-8") as _handle:
        _saved = json.load(_handle)
    if _saved.get("source") == "recorded":
        PINCH_ON, PINCH_OFF = _saved["pinch_on"], _saved["pinch_off"]
