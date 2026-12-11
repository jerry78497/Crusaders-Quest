#%%
import cv2
import numpy as np
import mss
from imgproc import templates, masks, region


def rect_to_region(rect):
    left, top, right, bottom = rect
    return (left, top, right - left, bottom - top)


def get_roi(search_region):
    with mss.mss() as sct:
        img = np.array(sct.grab({
            "left": search_region[0],
            "top": search_region[1],
            "width": search_region[2],
            "height": search_region[3]
        }))
        roi = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return roi


def img_detecting(name):
    search_region = rect_to_region(region[name])
    roi = get_roi(search_region)

    template = templates[name]
    mask = masks[name]

    result = cv2.matchTemplate(roi, template, cv2.TM_SQDIFF_NORMED, mask=mask)
    min_val, _, min_loc, _ = cv2.minMaxLoc(result)

    if min_val < 0.01:
        print("比對分數:", min_val)
        print("找到圖案！位置:", (min_loc[0] + search_region[0], min_loc[1] + search_region[1]))
        return True
    return False