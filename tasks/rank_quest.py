"""Rank quests (排名 tab of the quest panel): complete finished ones, reject plain ones."""
from core import input as inp
from core import vision


def sort_list(reverse):
    """Click ▼ only if the list is not already in the wanted order."""
    want = "is_rank_reversed" if reverse else "is_rank_normal"
    if vision.wait_any("is_rank_reversed", "is_rank_normal") != want:
        inp.click("rank_sort")


def claim_first():
    """Claim the top quest; return "cap" if 結束 is greyed out, "rank_up" if RANK went up, else "claimed"."""
    inp.click("rank_first_row")
    if vision.wait_any("is_rank_claim_dialog", "is_rank_claim_grey") == "is_rank_claim_grey":
        inp.click("quest_close")  # the dialog X sits where the panel X is
        vision.wait_ready("is_quest_panel")
        return "cap"
    inp.click("rank_claim")
    # the list does not show between the claim loading and the rank-up popup
    if vision.wait_any("is_rank_normal", "is_rank_up_popup") == "is_rank_normal":
        return "claimed"
    inp.click("rank_up_confirm")
    return "rank_up"


def complete_all():
    """Claim finished quests from the top of the default-sorted list until none left or cap; return True if RANK went up."""
    sort_list(reverse=False)
    ranked_up = False
    while vision.match(vision.wait_ready("is_quest_panel", "is_rank_normal"), "is_rank_first_done"):
        result = claim_first()
        if result == "cap":
            print("daily completion cap reached")
            break
        ranked_up |= result == "rank_up"
    return ranked_up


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
    """Reverse the list, reject plain (unframed) quests from the top until a framed one or the cap; return True at the cap."""
    sort_list(reverse=True)
    while vision.match(vision.wait_ready("is_quest_panel", "is_rank_reversed"), "is_rank_first_plain"):
        if not reject_first():
            print("daily reject cap reached")
            return True
    return False


def manage_rank_quests():
    """排名任務：放棄無框 → 完成已完成 → 再放棄無框（完成時升級會重置放棄數）"""
    inp.click("quest_home")
    vision.wait_ready("is_quest_panel")
    inp.click("quest_rank_tab")  # the panel reopens on whichever tab was last used
    vision.wait_ready("is_quest_rank_tab_sel")
    capped = reject_plain()
    ranked_up = complete_all()
    # a second pass helps only if rejects are left, or a rank up reset the reject count
    if ranked_up or not capped:
        reject_plain()
    inp.click("quest_close")
    vision.wait_ready("is_quest_home")
