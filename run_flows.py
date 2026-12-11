import time
import random
from utils import click_screen, mouse_drag, load_flows
from battle_tasks import play_soul_fortress, play_primal_flames, play_JJC, play_MaximumAttack
from other_tasks import choose_fruit


def run_flow(flow):
    context = {}
    time_error = random.uniform(-0.3, 0.3)

    for step in flow['steps']:
        action = step['action']

        if action == "click":
            click_screen(step['target'])
            time.sleep(step.get('wait', 1.0)+time_error)

        elif action == "drag":
            x1, y1, x2, y2 = step["coords"]
            mouse_drag(x1, y1, x2, y2, duration=step.get('duration', 0.5))
            time.sleep(1.0)

        elif action == "run_func":
            func_name = step["func"]
            func = globals().get(func_name)
            if callable(func):
                # 支援 args 參數
                args = step.get("args", [])
                # 若參數要支援 context 變數展開（如 "leader_color"）
                args_resolved = [
                    context[arg] if isinstance(arg, str) and arg in context else arg
                    for arg in args
                ]
                func(*args_resolved)
            else:
                print(f"找不到 function: {func_name}")
            time.sleep(step.get('wait', 1.0)+time_error)

        else:
            print(f"未知動作: {action}")

if __name__ == "__main__":
    # flows = load_flows('flows.json')
    # time.sleep(5.0)
    
    # run_flow(flows["collect_friends_reward"])
    # run_flow(flows["collect_shop_reward"])
    # run_flow(flows["orchard_harvest"])
    # run_flow(flows["play_soul_fortress"])
    # run_flow(flows["play_primal_flames"])
    # run_flow(flows["play_JJC"])
    # run_flow(flows["play_MaximumAttack"])

    mouse_drag(2750, 385, 2750, 200, duration=0.2)