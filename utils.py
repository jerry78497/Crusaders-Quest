import win32gui, win32con, win32api
import mss
import numpy as np
import json
import pyautogui
import random
import time



def find_window_handle(title_keyword):
    """
    回傳第一個標題包含 title_keyword 的視窗 handle 與標題
    """
    result = []
    def handler(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title_keyword.lower() in title.lower():
                result.append((hwnd, title))
    win32gui.EnumWindows(handler, None)
    return result[0] if result else (None, None)

hwnd, title = find_window_handle("XQ")

def move_window_only_by_handle(hwnd, x, y):
    rect = win32gui.GetWindowRect(hwnd)
    width = rect[2] - rect[0]
    height = rect[3] - rect[1]
    win32gui.SetWindowPos(
        hwnd,
        win32con.HWND_TOP,
        x, y,
        width, height,
        win32con.SWP_NOZORDER | win32con.SWP_NOSIZE
    )
    print(f"已移動 hwnd={hwnd} 到 ({x}, {y})")


def bring_window_to_top(hwnd):
    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    win32gui.SetForegroundWindow(hwnd)


def load_flows(path='flows.json'):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_points_and_colors(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
points = load_points_and_colors("points_and_colors.json")


def load_coords(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)
coords = load_coords('coords.json')


def click_screen_old(coord_name):
    x_error = random.uniform(-5, 5)
    y_error = random.uniform(-5, 5)
    x = coords[coord_name]["x"]+x_error
    y = coords[coord_name]["y"]+y_error
    pyautogui.click(x, y)
    print(f'點擊 {coord_name} ({x:.1f}, {y:.1f})')


def click_screen_coor_old(x, y):
    x_error = random.uniform(-5, 5)
    y_error = random.uniform(-5, 5)
    pyautogui.click(x+x_error, y+y_error)


def click_screen(coord_name):
    x_error = random.uniform(-5, 5)
    y_error = random.uniform(-5, 5)
    x = int(coords[coord_name]["x"] + x_error)
    y = int(coords[coord_name]["y"] + y_error)
    if x > 1920: x -= 1920 # win32gui好像是視窗獨立計算座標的?
    lParam = win32api.MAKELONG(x, y)
    win32gui.SendMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
    win32gui.SendMessage(hwnd, win32con.WM_LBUTTONUP, None, lParam)
    print(f"背景點擊 {coord_name} at ({x}, {y}) on hwnd={hwnd}", end='\r')


def click_screen_coord(x, y):
    x_error = random.uniform(-5, 5)
    y_error = random.uniform(-5, 5)
    if x > 1920: x -= 1920 # win32gui好像是視窗獨立計算座標的?
    lParam = win32api.MAKELONG(int(x+x_error), int(y+y_error))
    win32gui.SendMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
    time.sleep(random.uniform(0.05, 0.1)) # 模擬按下的延遲
    win32gui.SendMessage(hwnd, win32con.WM_LBUTTONUP, None, lParam)
    print(f"在視窗 {hwnd} 的 ({int(x)}, {int(y)}) 位置進行了點擊", end='\r')


def mouse_drag_old(x1, y1, x2, y2, duration):
    """從(x1, y1)按下滑鼠左鍵拖曳到(x2, y2)，可指定移動時間（秒）"""
    pyautogui.moveTo(x1, y1)
    pyautogui.mouseDown()
    pyautogui.moveTo(x2, y2, duration=duration)
    pyautogui.mouseUp()
    print(f"滑鼠從 ({x1},{y1}) 拖曳到 ({x2},{y2}) 完成")


def mouse_drag(x1, y1, x2, y2, duration):
    """
    在目標視窗 (hwnd) 內從(x1, y1)拖到(x2, y2)（背景），duration為總拖曳秒數。
    steps 決定拖曳過程分幾步送 WM_MOUSEMOVE 訊息
    """
    steps = 50
    if x1 > 1920: x1 -= 1920 # win32gui好像是視窗獨立計算座標的?
    if x2 > 1920: x2 -= 1920
    lParam1 = win32api.MAKELONG(int(x1), int(y1))
    lParam2 = win32api.MAKELONG(int(x2), int(y2))

    # 按下滑鼠左鍵
    win32gui.SendMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam1)
    time.sleep(0.05)
    # 拖曳過程可模擬人類
    for i in range(steps+1):
        xi = int(x1 + (x2 - x1) * i / steps)
        yi = int(y1 + (y2 - y1) * i / steps)
        lParam_move = win32api.MAKELONG(xi, yi)
        win32gui.SendMessage(hwnd, win32con.WM_MOUSEMOVE, win32con.MK_LBUTTON, lParam_move)
        time.sleep(duration / steps)

    # 抬起滑鼠左鍵
    win32gui.SendMessage(hwnd, win32con.WM_LBUTTONUP, 0, lParam2)
    print(f"背景滑鼠從 ({x1},{y1}) 拖曳到 ({x2},{y2}) 完成 (hwnd={hwnd})")

def point_color_match(name):
    """
    取得(x, y)座標顏色，計算與 target_rgb 的相似度 ratio (0~1)
    """
    data = points[name]
    x = data["x"]
    y = data["y"]
    target_rgb = data["target_rgb"]
    tolerance = data["tolerance"]

    with mss.mss() as sct:
        monitor = {"left": x, "top": y, "width": 1, "height": 1}
        img = np.array(sct.grab(monitor))
        pixel_rgb = img[0, 0][:3][::-1]  # BGRA 轉 RGB

    # 計算每個 channel 的相對差距
    diff = np.abs(pixel_rgb - np.array(target_rgb))
    ch_ratio = 1 - diff / 255
    ratio = np.mean(ch_ratio)
    # print(f'{ratio:.3f}')
    return ratio > tolerance
