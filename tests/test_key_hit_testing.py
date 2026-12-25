from src.calibration import Calibrator
from src.cursor_controller import Smoother, map_to_area
from src.keyboard_layout import build_layout
from src.keyboard_logic import key_at


def test_every_key_center_hits_itself():
    keys = build_layout("en", 900, 300)
    for key in keys:
        assert key_at(keys, key.x + key.width / 2, key.y + key.height / 2) == key


def test_outside_hits_nothing():
    assert key_at(build_layout("en", 900, 300), -5, -5) is None


def test_mapping_corners_and_center():
    area = (0.2, 0.2, 0.8, 0.8)
    assert map_to_area((0.2, 0.2), area, 101, 101) == (0, 0)
    assert map_to_area((0.9, 0.9), area, 101, 101) == (100, 100)
    assert [round(v) for v in map_to_area((0.5, 0.5), area, 101, 101)] == [50, 50]


def test_smoothing():
    smoother = Smoother(0.5)
    smoother.update((0, 0))
    assert smoother.update((10, 20)) == (5, 10)


def test_calibration():
    calibrator = Calibrator()
    calibrator.start()
    assert calibrator.add((0.1, 0.2)) is None
    assert calibrator.add((0.8, 0.9)) == (0.1, 0.2, 0.8, 0.9)
    assert not calibrator.active
