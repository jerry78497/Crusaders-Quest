#%%
import pyautogui
import mss
import numpy as np
# %%
x, y = pyautogui.position()
print(f"Mouse at: ({x}, {y})", end="\r")

#%%
def get_mouse_color(x, y):
    with mss.mss() as sct:
        monitor = {"left": x, "top": y, "width": 1, "height": 1}
        img = np.array(sct.grab(monitor))
        # img.shape = (1, 1, 4), BGRA
        b, g, r, a = img[0, 0]
        return (int(r), int(g), int(b))

x, y = pyautogui.position()
# x, y = 2765, 407

color = get_mouse_color(x, y)
json_str = f'''"": {{
    "x": {x},
    "y": {y},
    "target_rgb": [{color[0]}, {color[1]}, {color[2]}],
    "tolerance": 0.95,
    "comment": ""
}},'''
print(json_str)

# count, count_limit = 0, 100
# target_block = 0
# while count < count_limit:
#     color = get_mouse_color(x, y)
#     print(f"位置: ({x}, {y}), 顏色(RGB): {color}")
#     count += 1
#     time.sleep(0.1)







# %%
def point_color_ratio(x, y, target_rgb, tolerance):
    """
    取得(x, y)座標顏色，計算與 target_rgb 的相似度 ratio (0~1)
    tolerance: 每一色差最大值，僅做 True/False 判斷時用
    """
    with mss.mss() as sct:
        monitor = {"left": x, "top": y, "width": 1, "height": 1}
        img = np.array(sct.grab(monitor))
        pixel_rgb = img[0, 0][:3][::-1]  # BGRA 轉 RGB

    # 計算每個 channel 的相對差距
    diff = np.abs(pixel_rgb - np.array(target_rgb))
    # 每個 channel 相似度
    ch_ratio = 1 - diff / 255
    ratio = np.mean(ch_ratio)
    # 是否在 tolerance 以內（全部 channel 都要在容許範圍內才算 True）
    match = np.all(ratio > tolerance)
    return ratio, match, pixel_rgb.tolist()

# 範例用法
x, y = 2765, 407 # 你要測的螢幕座標
target_rgb = (152, 225, 216)
tolerance = 0.85
ratio, match, real_rgb = point_color_ratio(x, y, target_rgb, tolerance)
print(f"座標({x},{y})實際色={real_rgb}, 與目標色{target_rgb}相似度={ratio:.2f}, 是否匹配={match}")

# %%
# b0: 2781, 439
# b1: 2695, 439
# b2: 2610, 439
# orange: 177, 94, 38
# blue: 111, 109, 226
# green: 67, 131, 81
# %%
