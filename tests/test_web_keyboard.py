from src.keyboard_layout import build_layout
from src.ui.web import HEIGHT, WIDTH, keyboard_html, text_html

def test_keyboard_marks_hover_and_pressed():
    keys = build_layout("en", WIDTH, HEIGHT)
    page = keyboard_html(keys, hover_keys=[keys[0]], pressed=keys[1])
    assert page.count('data-state="hover"') == 1
    assert page.count('data-state="pressed"') == 1

def test_typed_text_is_escaped():
    assert "<script>" not in text_html("<script>")