import time
import utils
from run_flows import run_flow

if __name__ == "__main__":
    # hwnd, title = utils.find_window_handle("XQ")
    # if hwnd:
    #     utils.move_window_only_by_handle(hwnd, 1920, 0)
    #     utils.bring_window_to_top(hwnd)
    # else:
    #     print("找不到視窗")
    
    flows = utils.load_flows('flows.json')
    # time.sleep(5.0)
    
    run_flow(flows["collect_friends_reward"])
    run_flow(flows["collect_shop_reward"])
    run_flow(flows["orchard_harvest"])
    run_flow(flows["play_soul_fortress"])
    run_flow(flows["play_primal_flames"])
    run_flow(flows["play_JJC"])
    run_flow(flows["play_MaximumAttack"])