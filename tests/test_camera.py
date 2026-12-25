import pytest

from src.camera import Camera, CameraError, FpsCounter


class FakeCapture:
    def __init__(self, opened=True, reads=()):
        self.opened, self.reads, self.released = opened, list(reads), False

    def isOpened(self):
        return self.opened

    def set(self, prop, value):
        return True

    def read(self):
        ok = self.reads.pop(0) if self.reads else False
        return ok, "frame" if ok else None

    def release(self):
        self.released = True


def make_camera(fake, **kwargs):
    return Camera(backend="dshow", capture_factory=lambda *args: fake, **kwargs)


def test_missing_camera_raises_and_releases():
    fake = FakeCapture(opened=False)
    with pytest.raises(CameraError):
        make_camera(fake).open()
    assert fake.released


def test_single_dropped_frame_is_tolerated():
    camera = make_camera(FakeCapture(reads=[True, False, True]))
    camera.open()
    assert camera.read() is None
    assert camera.read() == "frame"


def test_repeated_failures_mean_camera_lost():
    fake = FakeCapture(reads=[True])
    camera = make_camera(fake, max_failed_reads=3)
    camera.open()
    assert camera.read() is None
    assert camera.read() is None
    with pytest.raises(CameraError):
        camera.read()
    assert fake.released and not camera.is_open


def test_context_manager_releases():
    fake = FakeCapture(reads=[True])
    with make_camera(fake):
        pass
    assert fake.released


def test_fps_counter():
    times = iter([0.0, 0.1, 0.2])
    counter = FpsCounter(clock=lambda: next(times))
    counter.tick()
    counter.tick()
    assert counter.tick() == pytest.approx(10.0)
