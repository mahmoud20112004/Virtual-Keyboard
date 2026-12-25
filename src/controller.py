import config
from src.calibration import Calibrator
from src.cursor_controller import Smoother, map_to_area
from src.keyboard_layout import build_layout
from src.keyboard_logic import HoverStabilizer, key_at
from src.pinch_detector import INDEX_TIP, PinchDetector, pinch_ratio
from src.typing_engine import TypingEngine


class HandState:
    def __init__(self):
        self.smoother = Smoother(config.SMOOTHING)
        self.pinch = PinchDetector(config.PINCH_ON, config.PINCH_OFF, config.COOLDOWN_MS)
        self.hover = HoverStabilizer(config.DWELL_MS)
        self.cursors = []
        self.hover_keys = []


class Controller:
    def __init__(self, width, height, area=config.DEFAULT_AREA):
        self.width, self.height, self.area = width, height, area
        self.language = "en"
        self.keys = build_layout("en", width, height)
        self.settings = HandState()
        self.smoother, self.pinch = self.settings.smoother, self.settings.pinch
        self.hover = self.settings.hover
        self.hands = {}
        self.engine = TypingEngine()
        self.calibrator = Calibrator()

    @property
    def cursors(self):
        return [c for state in self.hands.values() for c in state.cursors]

    @property
    def hover_keys(self):
        return [k for state in self.hands.values() for k in state.hover_keys]

    @property
    def pinched(self):
        return any(state.pinch.pinched for state in self.hands.values())

    def resize(self, width, height):
        self.width, self.height = width, height
        self.keys = build_layout(self.language, width, height)
        for state in self.hands.values():
            state.hover.reset()
            state.hover_keys = []

    def toggle_language(self):
        self.language = "ar" if self.language == "en" else "en"
        self.resize(self.width, self.height)

    def hand_lost(self):
        self.hands.clear()

    def _key(self, position, width, height):
        point = map_to_area((position[0] / width, position[1] / height),
                            self.area, self.width, self.height)
        return point, key_at(self.keys, *point)

    def update(self, hands, frame_width, frame_height, now_ms):
        for side in list(self.hands):
            if side not in hands:
                del self.hands[side]
        clicked = []
        for side, points in hands.items():
            state = self.hands.setdefault(side, HandState())
            self._copy_settings(state)
            clicked += self._pinch(state, points, frame_width, frame_height, now_ms)
        for key in clicked:
            if key.kind == "language":
                self.toggle_language()
                break
        return clicked

    def _copy_settings(self, state):
        state.smoother.alpha = self.smoother.alpha
        state.pinch.on, state.pinch.off = self.pinch.on, self.pinch.off
        state.pinch.cooldown_ms = self.pinch.cooldown_ms
        state.hover.dwell_ms = self.hover.dwell_ms

    def _pinch(self, state, points, width, height, now_ms):
        ratio = pinch_ratio(points)
        tip = points[INDEX_TIP]
        if ratio >= state.pinch.off or not state.cursors:
            point, _ = self._key(tip, width, height)
            point = state.smoother.update(point)
            state.cursors = [point]
            state.hover.update(key_at(self.keys, *point), now_ms)
            state.hover_keys = [state.hover.active] if state.hover.active else []
        if not state.pinch.update(ratio, now_ms):
            return []
        if self.calibrator.active:
            area = self.calibrator.add((tip[0] / width, tip[1] / height))
            if area:
                self.area = area
            return []
        return state.hover_keys[:1]
