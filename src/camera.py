import os
import time
from collections import deque

import cv2


class CameraError(RuntimeError):
    pass


def backends_for(name):
    if name == "dshow":
        return [cv2.CAP_DSHOW]
    if name == "msmf":
        return [cv2.CAP_MSMF]
    if name != "auto":
        raise ValueError(f"unknown camera backend: {name}")
    return [cv2.CAP_DSHOW, cv2.CAP_MSMF] if os.name == "nt" else [cv2.CAP_ANY]


class Camera:
    def __init__(self, index=0, width=640, height=480, backend="auto", fourcc=None,
                 max_failed_reads=10, capture_factory=cv2.VideoCapture):
        self.index, self.width, self.height = index, width, height
        self.backend, self.fourcc = backend, fourcc
        self.max_failed_reads = max_failed_reads
        self._factory = capture_factory
        self._capture = None
        self._failed = 0

    @property
    def is_open(self):
        return self._capture is not None

    def open(self):
        self.release()
        for backend in backends_for(self.backend):
            capture = self._factory(self.index, backend)
            if capture.isOpened():
                if self.fourcc:
                    capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*self.fourcc))
                capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
                capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
                if capture.read()[0]:
                    self._capture, self._failed = capture, 0
                    return
            capture.release()
        raise CameraError(f"could not read from camera {self.index}")

    def read(self):
        if self._capture is None:
            raise CameraError("camera is not open")
        ok, frame = self._capture.read()
        if ok:
            self._failed = 0
            return frame
        self._failed += 1
        if self._failed >= self.max_failed_reads:
            self.release()
            raise CameraError("camera stopped delivering frames")
        return None

    def release(self):
        if self._capture is not None:
            self._capture.release()
            self._capture = None

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *exc):
        self.release()


class FpsCounter:

    def __init__(self, window=30, clock=time.perf_counter):
        self._times = deque(maxlen=window)
        self._clock = clock

    def tick(self):
        self._times.append(self._clock())
        if len(self._times) < 2:
            return 0.0
        span = self._times[-1] - self._times[0]
        return (len(self._times) - 1) / span if span > 0 else 0.0

    def reset(self):
        self._times.clear()
