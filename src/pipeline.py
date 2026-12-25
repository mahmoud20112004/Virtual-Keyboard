import threading
import time

import cv2

from src.camera import CameraError, FpsCounter


class Pipeline(threading.Thread):
    def __init__(self, camera, tracker, retry_seconds=2.0, idle_timeout=None):
        super().__init__(daemon=True)
        self.camera, self.tracker, self.retry_seconds = camera, tracker, retry_seconds
        self.preferred = "Auto"
        self.idle_timeout = idle_timeout
        self._taken = time.monotonic()
        self.error = ""
        self._latest = None
        self._lock = threading.Lock()
        self._stop_event = threading.Event()

    def run(self):
        fps = FpsCounter()
        try:
            while not self._stop_event.is_set():
                if self.idle_timeout and time.monotonic() - self._taken > self.idle_timeout:
                    break
                try:
                    if not self.camera.is_open:
                        self.camera.open()
                        fps.reset()
                    frame = self.camera.read()
                    if frame is None:
                        continue
                    captured = time.perf_counter()
                    frame = cv2.flip(frame, 1)
                    hands = self.tracker.detect(frame, captured * 1000, self.preferred)
                    self.error = ""
                    self._publish((frame, hands, captured, fps.tick()))
                except CameraError as error:
                    self.error = str(error)
                    self._publish(None)
                    self._stop_event.wait(self.retry_seconds)
        except Exception as error:
            self.error = f"tracking stopped: {error}"
            self._publish(None)
            raise
        finally:
            self.camera.release()

    def _publish(self, item):
        with self._lock:
            self._latest = item

    def take(self):
        self._taken = time.monotonic()
        with self._lock:
            item, self._latest = self._latest, None
            return item

    def stop(self):
        self._stop_event.set()
        if self.is_alive():
            self.join(timeout=5)
