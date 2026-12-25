import time

import config
from src.camera import Camera, CameraError

SECONDS = 5


def measure(backend, fourcc):
    camera = Camera(config.CAMERA_INDEX, config.FRAME_WIDTH, config.FRAME_HEIGHT, backend, fourcc)
    try:
        with camera:
            for _ in range(10):
                camera.read()
            frames, start = 0, time.perf_counter()
            while time.perf_counter() - start < SECONDS:
                if camera.read() is not None:
                    frames += 1
            return f"{frames / (time.perf_counter() - start):.1f} FPS"
    except CameraError as error:
        return f"failed ({error})"


if __name__ == "__main__":
    for backend in ("dshow", "msmf"):
        for fourcc in (None, "MJPG"):
            print(f"{backend:<6} {fourcc or 'default':<8}: {measure(backend, fourcc)}", flush=True)
