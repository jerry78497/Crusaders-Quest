"""流浪商人 popo: delegate stages until he shows up, buy 競技場入場券 and 鑰匙 from him."""
from core import input as inp
from core import vision
from tasks import stage

WANTED = {"popo_ticket": "競技場入場券", "popo_key": "鑰匙"}  # icon template -> text the buy dialog must show
ICON_THRESHOLD = 0.04  # a list stopped between two pixels scores up to 0.021; other and sold-out items score 0.078 or more
LIST_DRAG = (880, 600, 215)  # x from, x to, y; 280 px of the 418 px list, so no item is skipped
LIST_DRAG_HOLD = 0.4  # hold before release so the list stops where the finger stops
LIST_MAX_DRAGS = 10  # 8 items needed 2 drags; more than this means the end is never detected
LIST_STILL = 5.0  # mean change below this: the list did not move (animated items reach 1.3, a real drag gives 22+)


def buy_visible():
    """Popo's shop: buy every wanted item now on screen; return their names."""
    bought = []
    for icon, text in WANTED.items():
        last = None
        while (pos := vision.locate_template(vision.grab(), icon, ICON_THRESHOLD)) is not None:
            if pos == last:  # a bought item fades and stops matching
                raise RuntimeError(f"{text} 付款後仍可購買，停止以免重複付款")
            inp.click_xy(*pos)
            frame = vision.wait_ready("is_popo_buy_dialog")
            name = vision.read_text(frame, "popo_buy_name")
            if text not in name:
                raise RuntimeError(f"要買 {text}，購買視窗是 {name!r}")
            inp.click("popo_buy_pay")  # no confirm box and no retry: a second tap could pay twice
            vision.wait_ready("is_popo_shop", "is_popo_shop_x")  # too little gold never gets back here and times out
            print(f"購買 {name}")
            bought.append(name)
            last = pos
    return bought


def scroll_items():
    """Popo's shop: drag the item list left; return False if it did not move."""
    r = vision.regions()["popo_ticket"]
    area = slice(r["y"], r["y"] + r["h"]), slice(r["x"], r["x"] + r["w"])
    before = vision.grab()[area].astype(int)
    x1, x2, y = LIST_DRAG
    inp.drag(x1, y, x2, y, 0.6, LIST_DRAG_HOLD)
    inp.wait(vision.MIN_CLICK_GAP)
    return abs(vision.grab()[area] - before).mean() > LIST_STILL


def buy_from_popo():
    """Town with popo in it -> buy every 競技場入場券 and 鑰匙 he sells -> back to town."""
    vision.wait_ready("is_popo_in_town")
    inp.click_until("popo", "is_popo_shop", "is_popo_shop_x")
    bought = buy_visible()
    for _ in range(LIST_MAX_DRAGS):
        # drag again before calling it the end: a swallowed drag looks the same
        if not scroll_items() and not scroll_items():
            break
        bought += buy_visible()
    else:
        raise RuntimeError(f"popo 商品左滑 {LIST_MAX_DRAGS} 次還沒到底")
    inp.click("popo_shop_close")
    vision.wait_ready("is_town")
    print(f"popo 共買 {len(bought)} 件：{bought}")
    return bought


def farm_popo(stage_no, times=1):
    """Town -> delegate 最後的審判 stage 1-3 until popo shows up and buy from him, for `times` popos."""
    for i in range(times):
        print(f"popo 第 {i + 1}/{times} 隻：最後的審判第 {stage_no} 關")
        stage.goto_judgment(stage_no)
        stage.delegate_battle(booster=True, until_merchant=True)
        buy_from_popo()  # times out if the delegation ended without him (out of meat, storage full)
