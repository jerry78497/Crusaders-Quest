"""
imgproc.py

Contains constants and functions for image processing.
"""

import cv2

img_raw = dict(
    cast_rod=cv2.imread("./img/cast_rod.png", cv2.IMREAD_UNCHANGED),
    exclamation_mark=cv2.imread("./img/exclamation_mark.png", cv2.IMREAD_UNCHANGED)
)

region_raw = dict(
    cast_rod=(2256, 121, 2710, 155),
    exclamation_mark=(2111, 253, 55, 53)
)

templates = {}
for name, img in img_raw.items():
    templates[name] = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

masks = {}
for name, img in img_raw.items():
    masks[name] = cv2.extractChannel(img, 3)

region = {}
for name, coord in region_raw.items():
    region[name] = coord

#%%
import cv2
exclamation_mark=cv2.imread("./img/exclamation_mark.png", cv2.IMREAD_UNCHANGED)
cv2.extractChannel(exclamation_mark, 3)
# %%
