import win32con
import win32gui

import config

hwnd = None  # set by attach(); shared by input and capture


def attach():
    """Find Vysor, fix its client size, and remember its hwnd."""
    global hwnd
    hwnd = find_window()
    ensure_client_size(hwnd)
    return hwnd


def find_window(keyword=config.WINDOW_KEYWORD):
    """Return the hwnd of the first visible window whose title contains keyword."""
    found = []
    def handler(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and keyword.lower() in win32gui.GetWindowText(hwnd).lower():
            found.append(hwnd)
    win32gui.EnumWindows(handler, None)
    if not found:
        raise RuntimeError(f"No visible window title contains '{keyword}'. Is Vysor open?")
    return found[0]


def client_rect(hwnd):
    """Return (left, top, width, height) of the client area in screen coordinates."""
    left, top = win32gui.ClientToScreen(hwnd, (0, 0))
    _, _, width, height = win32gui.GetClientRect(hwnd)
    return left, top, width, height


def ensure_client_size(hwnd, size=config.CLIENT_SIZE):
    """Resize the window so its client area equals size; raise if it does not stick."""
    if size is None:
        return
    win32gui.SetWindowPos(hwnd, None, 0, 0, size[0], size[1],
                          win32con.SWP_NOMOVE | win32con.SWP_NOZORDER)
    actual = tuple(client_rect(hwnd)[2:])
    if actual != tuple(size):
        raise RuntimeError(f"Client size is {actual} after resize, expected {tuple(size)}")
