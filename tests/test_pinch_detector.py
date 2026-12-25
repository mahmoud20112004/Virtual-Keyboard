from src.controller import Controller
from src.pinch_detector import PinchDetector


def test_one_click_per_pinch_with_hysteresis():
    d = PinchDetector(0.3, 0.45, 0)
    ratios = [1.0, 0.2, 0.2, 0.35, 0.2, 1.0, 0.2]
    assert [d.update(r, i * 100) for i, r in enumerate(ratios)] == [
        False, True, False, False, False, False, True]


def test_no_click_when_hand_appears_pinched():
    d = PinchDetector(0.3, 0.45, 0)
    assert not d.update(0.1, 0)
    d.update(1.0, 1)
    d.reset()
    assert not d.update(0.1, 2)


def test_cooldown():
    d = PinchDetector(0.3, 0.45, 500)
    d.update(1.0, 0)
    assert d.update(0.1, 10)
    d.update(1.0, 20)
    assert not d.update(0.1, 30)


def hand(x, y, gap):
    points = [(x, y + 100)] * 21
    points[9] = (x, y)
    points[8] = (x, y - 50)
    points[4] = (x + gap, y - 50)
    return points


def over(c, key, gap):
    return hand(key.x + key.width / 2, key.y + key.height / 2 + 50, gap)


def make_controller():
    c = Controller(900, 300, (0.0, 0.0, 1.0, 1.0))
    c.hover.dwell_ms = 0
    return c


def values(keys):
    return [k.value for k in keys]


def test_controller_types_the_hovered_key():
    c = make_controller()
    q = c.keys[0]
    assert c.update({"Right": over(c, q, 100)}, 900, 300, 0) == []
    assert values(c.update({"Right": over(c, q, 10)}, 900, 300, 100)) == ["q"]
    assert c.update({"Right": over(c, q, 10)}, 900, 300, 2000) == []


def test_two_hands_type_independently():
    c = make_controller()
    q, p = c.keys[0], c.keys[9]
    c.update({"Left": over(c, q, 100), "Right": over(c, p, 100)}, 900, 300, 0)
    assert values(c.update({"Left": over(c, q, 10), "Right": over(c, p, 100)}, 900, 300, 100)) == ["q"]
    assert values(c.update({"Left": over(c, q, 10), "Right": over(c, p, 10)}, 900, 300, 150)) == ["p"]
