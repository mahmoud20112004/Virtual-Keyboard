from src.keyboard_layout import Key, build_layout
from src.keyboard_logic import HoverStabilizer
from src.typing_engine import TypingEngine


def key(kind, value=""):
    return Key(value, value, kind, 0, 0, 1, 1)


def test_typing_functions():
    engine = TypingEngine()
    for k in (key("char", "a"), key("space", " "), key("char", "b"), key("enter"),
              key("char", "c"), key("backspace")):
        assert engine.press(k, 0)
    assert engine.text == "a b\n"
    assert not engine.press(None, 0)
    assert not engine.press(key("language"), 0)


def test_clear_needs_two_presses():
    engine = TypingEngine()
    engine.press(key("char", "a"), 0)
    assert not engine.press(key("clear"), 1000) and engine.text == "a"
    assert not engine.press(key("clear"), 9000) and engine.text == "a"
    assert engine.press(key("clear"), 9500) and engine.text == ""


def test_wpm():
    engine = TypingEngine()
    for i in range(10):
        engine.press(key("char", "a"), i * 60000 / 9)
    assert engine.stats()["wpm"] == 2.0


def test_dwell():
    hover = HoverStabilizer(100)
    a = key("char", "a")
    assert hover.update(a, 0) is None
    assert hover.update(a, 100) == a


def test_layouts_fit():
    for language in ("en", "ar"):
        for k in build_layout(language, 900, 300):
            assert k.x >= 0 and k.y >= 0 and k.x + k.width <= 900 and k.y + k.height <= 300
