"""Read keyboard button transitions without translating them to text."""
import ctypes as c
from ctypes import wintypes as w

user = c.WinDLL("user32", use_last_error=True)


class Device(c.Structure):
    _fields_ = [("page", w.USHORT), ("usage", w.USHORT),
                ("flags", w.DWORD), ("target", w.HWND)]


class Header(c.Structure):
    _fields_ = [("kind", w.DWORD), ("size", w.DWORD),
                ("device", w.HANDLE), ("param", w.WPARAM)]


class Keyboard(c.Structure):
    _fields_ = [("header", Header), ("scan", w.USHORT), ("flags", w.USHORT),
                ("reserved", w.USHORT), ("vk", w.USHORT),
                ("message", w.UINT), ("extra", w.ULONG)]


def register(hwnd, background=False):
    # RIDEV_INPUTSINK is enabled only by the visible checkbox.
    device = Device(1, 6, 0x100 if background else 0, hwnd)
    if not user.RegisterRawInputDevices(c.byref(device), 1, c.sizeof(device)):
        raise c.WinError(c.get_last_error())


def process(message, counts):
    msg = w.MSG.from_address(int(message))
    if msg.message != 0xFF:  # WM_INPUT
        return False
    data = Keyboard()
    size = w.UINT(c.sizeof(data))
    result = user.GetRawInputData(w.HANDLE(msg.lParam), 0x10000003,
                                  c.byref(data), c.byref(size), c.sizeof(Header))
    if result != c.sizeof(data) or data.header.kind != 1:
        return False
    code = data.vk
    extended = bool(data.flags & 2)
    if code == 16:
        code = 161 if data.scan == 54 else 160
    elif code in (17, 18):
        code = (162 if code == 17 else 164) + extended
    elif (code == 13 and extended) or (33 <= code <= 40 or code in (45,46)) and not extended:
        return False  # numeric keypad
    if code == 44 and data.flags & 1 and code not in counts.down:
        counts.update(code, True)  # Some keyboards only send Print Screen release.
        counts.update(code, False)
        return True
    return counts.update(code, not data.flags & 1)
