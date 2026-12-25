import ctypes
import os
import platform
import shutil
import subprocess
import sys


def command_version(name):
    path = shutil.which(name)
    if not path:
        return "NOT FOUND"
    try:
        result = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=30)
        return result.stdout.strip().splitlines()[0]
    except (OSError, subprocess.SubprocessError, IndexError) as error:
        return f"found at {path}, but version check failed: {error}"


def total_ram_gb():
    if os.name != "nt":
        return "unknown (not Windows)"

    class MemoryStatus(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong)
            for name in ("ullTotalPhys", "ullAvailPhys", "ullTotalPageFile",
                         "ullAvailPageFile", "ullTotalVirtual", "ullAvailVirtual",
                         "ullAvailExtendedVirtual")
        ]

    status = MemoryStatus()
    status.dwLength = ctypes.sizeof(status)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return f"{status.ullTotalPhys / 1024 ** 3:.1f} GB"


def main():
    print("OS          :", platform.platform())
    print("CPU         :", platform.processor())
    print("RAM         :", total_ram_gb())
    print("Python      :", platform.python_version(), platform.architecture()[0])
    print("Python path :", sys.executable)
    print("In venv     :", sys.prefix != sys.base_prefix)
    print("Git         :", command_version("git"))
    print("VS Code     :", command_version("code"))
    for module in ("cv2", "numpy"):
        try:
            print(f"{module:<12}:", __import__(module).__version__)
        except ImportError as error:
            print(f"{module:<12}: NOT AVAILABLE ({error})")


if __name__ == "__main__":
    main()
