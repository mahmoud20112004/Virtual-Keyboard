import math

WRIST, THUMB_TIP, INDEX_TIP, MIDDLE_MCP = 0, 4, 8, 9


def pinch_ratio(points):
    size = math.dist(points[WRIST], points[MIDDLE_MCP])
    if size <= 0:
        return float("inf")
    return math.dist(points[THUMB_TIP], points[INDEX_TIP]) / size


class PinchDetector:
    def __init__(self, on=0.30, off=0.45, cooldown_ms=250):
        self.on, self.off, self.cooldown_ms = on, off, cooldown_ms
        self.pinched = False
        self._armed = False
        self._last_click = -math.inf

    def update(self, ratio, now_ms):
        if self.pinched:
            if ratio > max(self.off, self.on):
                self.pinched, self._armed = False, True
            return False
        if ratio < self.on:
            self.pinched = True
            fire = self._armed and now_ms - self._last_click >= self.cooldown_ms
            self._armed = False
            if fire:
                self._last_click = now_ms
            return fire
        if ratio > self.off:
            self._armed = True
        return False

    def reset(self):
        self.pinched = self._armed = False
