class TypingEngine:
    CLEAR_CONFIRM_MS = 3000

    def __init__(self):
        self.text = ""
        self.typed = 0
        self._started = self._last = None
        self._clear_requested = None

    def press(self, key, now_ms):
        if key is None or key.kind not in ("char", "space", "backspace", "enter", "clear"):
            return False
        if key.kind == "clear":
            if self._clear_requested is None or now_ms - self._clear_requested > self.CLEAR_CONFIRM_MS:
                self._clear_requested = now_ms
                return False
            self.clear()
            return True
        self._clear_requested = None
        if key.kind == "backspace":
            self.text = self.text[:-1]
        else:
            self.text += {"char": key.value, "space": " ", "enter": "\n"}[key.kind]
            self.typed += 1
        self._started = now_ms if self._started is None else self._started
        self._last = now_ms
        return True

    def clear(self):
        self.text, self._clear_requested = "", None

    def stats(self):
        seconds = (self._last - self._started) / 1000 if self._started is not None else 0.0
        wpm = (len(self.text) / 5) / (seconds / 60) if seconds > 0 else 0.0
        return {"characters": len(self.text), "words": len(self.text.split()),
                "seconds": round(seconds, 1), "wpm": round(wpm, 1)}
