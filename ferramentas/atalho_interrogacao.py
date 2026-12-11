r"""Atalho de emergencia para digitar '?' (Alt+Q, Ctrl+Shift+Q, Alt+/, Ctrl+Shift+/) quando Ctrl+Alt+W esta bloqueado."""
import ctypes
import ctypes.wintypes as w
import time

u = ctypes.windll.user32
u.SetThreadDesktop(u.OpenInputDesktop(0, False, 0x01FF))


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ('wVk', w.WORD),
        ('wScan', w.WORD),
        ('dwFlags', w.DWORD),
        ('time', w.DWORD),
        ('dwExtraInfo', ctypes.POINTER(ctypes.c_ulong)),
    ]


class INPUT(ctypes.Structure):
    class _I(ctypes.Union):
        _fields_ = [('ki', KEYBDINPUT), ('pad', ctypes.c_ubyte * 32)]
    _anonymous_ = ('_i',)
    _fields_ = [('type', w.DWORD), ('_i', _I)]


def envia_interrogacao():
    for vk in (0x10, 0x11, 0x12, 0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5):
        if u.GetAsyncKeyState(vk) & 0x8000:
            u.keybd_event(vk, 0, 2, 0)
    time.sleep(0.05)
    arr = (INPUT * 2)()
    arr[0].type = 1
    arr[0].ki = KEYBDINPUT(0, 0x003F, 0x0004, 0, None)
    arr[1].type = 1
    arr[1].ki = KEYBDINPUT(0, 0x003F, 0x0006, 0, None)
    u.SendInput(2, arr, ctypes.sizeof(INPUT))


if __name__ == '__main__':
    for idx, (mod, vk) in enumerate((
        (0x0000, 0x78),  # F9 (tecla unica, sem modificador)
        (0x0001, 0x51),  # Alt + Q
        (0x0006, 0x51),  # Ctrl + Shift + Q
        (0x0001, 0xBF),  # Alt + ; /
        (0x0001, 0xC1),  # Alt + / (ABNT)
        (0x0006, 0xBF),  # Ctrl + Shift + ; /
        (0x0006, 0xC1),  # Ctrl + Shift + / (ABNT)
    ), start=1):
        u.RegisterHotKey(None, idx, mod, vk)
    msg = w.MSG()
    while u.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
        if msg.message == 0x0312:
            envia_interrogacao()
