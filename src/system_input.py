import ctypes
import os
from ctypes import wintypes

VK_BACK, VK_RETURN, VK_ESCAPE = 0x08, 0x0D, 0x1B


class _KeyboardInput(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class _MouseInput(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t)]


class _Union(ctypes.Union):
    _fields_ = [("ki", _KeyboardInput), ("mi", _MouseInput)]


class _Input(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _Union)]


class WindowsBackend:
    KEYUP, UNICODE = 0x0002, 0x0004

    def __init__(self):
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.kernel32.OpenProcess.restype = wintypes.HANDLE
        self.user32.GetForegroundWindow.restype = wintypes.HWND

    def foreground(self):
        pid = wintypes.DWORD()
        self.user32.GetWindowThreadProcessId(self.user32.GetForegroundWindow(), ctypes.byref(pid))
        handle = self.kernel32.OpenProcess(0x1000, False, pid.value)
        if not handle:
            return pid.value, ""
        try:
            size, buffer = wintypes.DWORD(1024), ctypes.create_unicode_buffer(1024)
            ok = self.kernel32.QueryFullProcessImageNameW(
                wintypes.HANDLE(handle), 0, buffer, ctypes.byref(size))
            return pid.value, os.path.basename(buffer.value).lower() if ok else ""
        finally:
            self.kernel32.CloseHandle(wintypes.HANDLE(handle))

    def escape_pressed(self):
        return bool(self.user32.GetAsyncKeyState(VK_ESCAPE) & 0x8000)

    def _send(self, vk, scan, flags):
        event = _Input(1, _Union(ki=_KeyboardInput(vk, scan, flags, 0, 0)))
        self.user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(_Input))

    def send_char(self, char):
        for flags in (self.UNICODE, self.UNICODE | self.KEYUP):
            self._send(0, ord(char), flags)

    def send_key(self, vk):
        for flags in (0, self.KEYUP):
            self._send(vk, 0, flags)


class SystemTyper:

    def __init__(self, allowed, backend=None):
        self.allowed = tuple(name.lower() for name in allowed)
        self.backend = backend
        if backend is None and os.name == "nt":
            self.backend = WindowsBackend()
        self.enabled = False

    @property
    def available(self):
        return self.backend is not None

    def enable(self):
        self.enabled = self.available
        return self.enabled

    def disable(self):
        self.enabled = False

    def check_emergency(self):
        if self.enabled and self.backend.escape_pressed():
            self.disable()
            return True
        return False

    def send(self, key):
        if not self.enabled or self.check_emergency():
            return False
        if self.backend.foreground()[1] not in self.allowed:
            return False
        if key.kind in ("char", "space") and len(key.value) == 1 and key.value.isprintable():
            self.backend.send_char(key.value)
        elif key.kind == "backspace":
            self.backend.send_key(VK_BACK)
        elif key.kind == "enter":
            self.backend.send_key(VK_RETURN)
        else:
            return False
        return True
