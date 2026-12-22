"""Get the Roblox Studio window ready for captures WITHOUT taking focus from whatever the owner is doing.

  python tools/studio_win.py <cmd>
    big   restore it if minimized and fill the work area (clips want a large viewport)
    show  restore it if minimized
    wake  lift Studio's background frame cap (Play renders at about 15 fps while another window has focus)
    rest  give the cap back

Nothing here activates the window, sends keys or changes the foreground window (the owner, 2026-12-10: tools must not
tab the screen to Studio). A minimized Studio gives grey captures, so it is restored with SW_SHOWNOACTIVATE and put
behind the other windows. "wake" sends WM_ACTIVATE to Studio's main window: measured 15 -> 60 fps in Play with the
foreground window unchanged (WM_ACTIVATEAPP and WM_NCACTIVATE alone did nothing)."""
import ctypes, sys
from ctypes import wintypes

u = ctypes.windll.user32
SW_SHOWNOACTIVATE = 4
SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER, SWP_NOACTIVATE = 0x1, 0x2, 0x4, 0x10
HWND_BOTTOM = 1
WM_ACTIVATE = 0x0006
u.SendMessageTimeoutW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM, wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)]
u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
u.GetWindow.restype, u.GetWindow.argtypes = wintypes.HWND, [wintypes.HWND, wintypes.UINT]
u.MonitorFromWindow.restype = wintypes.HANDLE
u.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


u.GetMonitorInfoW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MONITORINFO)]


def studio_windows():
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(h, _):
        n = u.GetWindowTextLengthW(h)
        if n:
            b = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(h, b, n + 1)
            # not its dialogs (they have an owner): waking an open dialog caps the main window at 12 fps
            if "Roblox Studio" in b.value and u.IsWindowVisible(h) and not u.GetWindow(h, 4):
                found.append(h)
        return True
    u.EnumWindows(cb, 0)
    return found


def restore(h):
    """un-minimize without activating, behind the other windows; True if it was minimized"""
    if not u.IsIconic(h):
        return False
    u.ShowWindow(h, SW_SHOWNOACTIVATE)
    u.SetWindowPos(h, HWND_BOTTOM, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
    return True


def fill(h):
    """size a window that is not maximized to its monitor's work area, without activating or raising it"""
    if u.IsZoomed(h):
        return
    mi = MONITORINFO()
    mi.cbSize = ctypes.sizeof(MONITORINFO)
    if u.GetMonitorInfoW(u.MonitorFromWindow(h, 2), ctypes.byref(mi)):
        w = mi.rcWork
        u.SetWindowPos(h, 0, w.left, w.top, w.right - w.left, w.bottom - w.top, SWP_NOZORDER | SWP_NOACTIVATE)


def activate_message(h, on):
    r = ctypes.c_size_t(0)
    u.SendMessageTimeoutW(h, WM_ACTIVATE, 1 if on else 0, 0, 2, 500, ctypes.byref(r))


def run(cmd):
    wins = studio_windows()
    if not wins:
        return "no Studio window"
    h = wins[0]
    if cmd == "wake":
        restore(h)
        activate_message(h, True)
    elif cmd == "rest":
        activate_message(h, False)
    else:
        restore(h)
        if cmd == "big":
            fill(h)
    return "ok"


if __name__ == "__main__":
    print(run(sys.argv[1] if len(sys.argv) > 1 else "show"))
