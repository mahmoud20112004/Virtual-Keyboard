from src.keyboard_layout import Key
from src.metrics import EvaluationSession
from src.system_input import SystemTyper


class FakeBackend:
    def __init__(self, app="notepad.exe"):
        self.app, self.escape, self.sent = app, False, []

    def foreground(self):
        return 1, self.app

    def escape_pressed(self):
        return self.escape

    def send_char(self, char):
        self.sent.append(char)

    def send_key(self, vk):
        self.sent.append(vk)


A = Key("A", "a", "char", 0, 0, 1, 1)
CLEAR = Key("Clear", "clear", "clear", 0, 0, 1, 1)


def test_system_typing_safety():
    backend = FakeBackend()
    typer = SystemTyper(["notepad.exe"], backend)
    assert not typer.send(A)
    typer.enable()
    assert typer.send(A) and backend.sent == ["a"]
    assert not typer.send(CLEAR)
    backend.app = "cmd.exe"
    assert not typer.send(A)
    backend.app, backend.escape = "notepad.exe", True
    assert not typer.send(A) and not typer.enabled


def test_evaluation_summary(tmp_path):
    s = EvaluationSession(["a"], trials=3)
    s.record("a", 10)
    s.record("b", 20)
    s.record("", clicked=False)
    summary = s.summary()
    assert summary["key_selection_accuracy"] == 0.5
    assert summary["missed_click_rate"] == 1 / 3
    assert summary["mean_latency_ms"] == 15
    s.save(str(tmp_path / "r.csv"))
    assert (tmp_path / "r.csv").read_text(encoding="utf-8-sig").startswith("test_id,")
