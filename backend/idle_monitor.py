import ctypes
import json
from pathlib import Path
from ctypes import wintypes


# Windows API structures and functions
class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwTime", wintypes.DWORD),
    ]


user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

user32.GetLastInputInfo.argtypes = [ctypes.POINTER(LASTINPUTINFO)]
user32.GetLastInputInfo.restype = wintypes.BOOL

kernel32.GetTickCount.restype = wintypes.DWORD


def get_idle_seconds():
    """
    Return the number of seconds since the last keyboard or mouse input.

    This function only reads the time of the last input event.
    It does NOT record or inspect keyboard keys or their contents.
    """
    last_input = LASTINPUTINFO()
    last_input.cbSize = ctypes.sizeof(LASTINPUTINFO)

    if not user32.GetLastInputInfo(ctypes.byref(last_input)):
        raise ctypes.WinError(ctypes.get_last_error())

    current_tick = kernel32.GetTickCount()

    # Handle the 32-bit Windows tick counter wraparound.
    elapsed_ms = (current_tick - last_input.dwTime) & 0xFFFFFFFF

    return elapsed_ms / 1000.0


def load_config():
    """Load the idle threshold from config.json."""
    config_path = Path(__file__).with_name("config.json")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    return float(config.get("idle_threshold_seconds", 300))


def get_activity_state():
    """Return ACTIVE or IDLE based on the configured threshold."""
    idle_seconds = get_idle_seconds()
    threshold = load_config()

    if idle_seconds > threshold:
        return "IDLE"

    return "ACTIVE"


if __name__ == "__main__":
    idle_seconds = get_idle_seconds()
    state = get_activity_state()

    print(f"Idle seconds: {idle_seconds:.1f}")
    print(f"State: {state}")