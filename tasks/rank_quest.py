"""Rank quests (排名 tab of the quest panel): complete finished ones, reject plain ones."""
from core import input as inp
from core import vision


def sort_list(reverse):
    """Click ▼ only if the list is not already in the wanted order."""
    want = "is_rank_reversed" if reverse else "is_rank_normal"
    if not vision.match(vision.wait_ready("is_quest_panel"), want):
        inp.click("rank_sort")


def claim_first():
    """Claim the top quest; return False if 結束 is greyed out (daily completion cap reached)."""
    inp.click("rank_first_row")
    if vision.wait_any("is_rank_claim_dialog", "is_rank_claim_grey") == "is_rank_claim_grey":
        inp.click("quest_close")  # the dialog X sits where the panel X is
        vision.wait_ready("is_quest_panel")
        return False
    inp.click("rank_claim")
    # the list does not show between the claim loading and the rank-up popup
    if vision.wait_any("is_rank_normal", "is_rank_up_popup") == "is_rank_up_popup":
        inp.click("rank_up_confirm")  # rank up also resets the daily completion and reject counts
    return True


def complete_all():
    """Claim finished quests from the top of the default-sorted list until none left or cap reached."""
    sort_list(reverse=False)
    while vision.match(vision.wait_ready("is_quest_panel", "is_rank_normal"), "is_rank_first_done"):
        if not claim_first():
            print("daily completion cap reached")
            return


def reject_first():
    """Reject the top quest; return False if 拒絕 is greyed out (daily reject cap reached)."""
    inp.click("rank_first_row")
    if vision.wait_any("is_rank_reject_dialog", "is_rank_reject_grey") == "is_rank_reject_grey":
        inp.click("quest_close")  # the dialog X sits where the panel X is
        vision.wait_ready("is_quest_panel")
        return False
    inp.click("rank_reject")
    vision.wait_ready("is_rank_reject_confirm")
    inp.click("rank_reject_confirm")
    return True


def reject_plain():
    """Reverse the list, then reject plain (unframed) quests from the top until a framed one or the cap."""
    sort_list(reverse=True)
    while vision.match(vision.wait_ready("is_quest_panel", "is_rank_reversed"), "is_rank_first_plain"):
        if not reject_first():
            print("daily reject cap reached")
            return


def manage_rank_quests():
    """排名任務：放棄無框 → 完成已完成 → 再放棄無框（完成時升級會重置放棄數）"""
    inp.click("quest_home")
    reject_plain()
    complete_all()
    reject_plain()
    inp.click("quest_close")
    vision.wait_ready("is_quest_home")
