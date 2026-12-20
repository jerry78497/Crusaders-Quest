"""Storage housekeeping: free space when a stage refuses to start because an item is over its cap."""
from core import input as inp
from core import vision

SELL_FRUIT_STARS = ["fruit_star1", "fruit_star2", "fruit_star3", "fruit_star4"]  # keep 5-6 stars; a star with no fruit is grey and ignores the click


def sell_fruits():
    """From the 成長 fruit tab, sell every 1–4 star fruit (萬能、成功 stay excluded), then close 成長."""
    vision.wait_ready("is_fruit_tab")
    inp.click("fruit_sell")
    vision.wait_ready("is_fruit_sell_mode")
    for star in SELL_FRUIT_STARS:
        inp.click(star)
        inp.wait(vision.MIN_CLICK_GAP)
    if not vision.see("is_fruit_sell_ready"):  # 賣出 stays grey: every fruit left is 5-6 stars or excluded
        raise RuntimeError("果實已滿，但沒有 1–4 星果實可賣")
    inp.click("fruit_sell_ok")
    vision.wait_ready("is_fruit_sell_confirm")
    inp.click("fruit_sell_confirm")
    vision.wait_ready("is_coin_popup")
    inp.click("coin_ok")
    vision.wait_ready("is_fruit_tab")
    inp.click("growth_close")
