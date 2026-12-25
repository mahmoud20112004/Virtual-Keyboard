import json
import os

MIN_SIZE = 0.2


def make_area(first, second):
    x1, x2 = sorted((first[0], second[0]))
    y1, y2 = sorted((first[1], second[1]))
    if x2 - x1 < MIN_SIZE or y2 - y1 < MIN_SIZE:
        return None
    return (x1, y1, x2, y2)


class Calibrator:
    def __init__(self):
        self.active, self._first = False, None

    def start(self):
        self.active, self._first = True, None

    @property
    def prompt(self):
        return ("Calibration: pinch at the TOP-LEFT corner" if self._first is None
                else "Calibration: pinch at the BOTTOM-RIGHT corner")

    def add(self, point):
        if self._first is None:
            self._first = point
            return None
        area = make_area(self._first, point)
        self._first = None
        self.active = area is None
        return area


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle)


def load_area(path, default):
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as handle:
                x1, y1, x2, y2 = json.load(handle)["area"]
            if make_area((x1, y1), (x2, y2)):
                return (x1, y1, x2, y2)
        except (OSError, ValueError, KeyError, TypeError):
            print("Calibration file is invalid; using the default area.")
    return tuple(default)
