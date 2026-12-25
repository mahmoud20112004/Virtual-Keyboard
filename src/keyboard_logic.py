def key_at(keys, x, y):
    return next((key for key in keys if key.contains(x, y)), None)


class HoverStabilizer:

    def __init__(self, dwell_ms=80):
        self.dwell_ms = dwell_ms
        self.reset()

    def update(self, key, now_ms):
        if key != self._candidate:
            self._candidate, self._since = key, now_ms
        if key is None or now_ms - self._since >= self.dwell_ms:
            self.active = key
        return self.active

    def reset(self):
        self.active, self._candidate, self._since = None, None, 0
