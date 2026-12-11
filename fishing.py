import win32gui, win32con, win32api
import time
import random
from utils import point_color_match, click_screen, find_window_handle, mouse_drag
from img_matching import img_detecting
from other_tasks import detected_question

hwnd, title = find_window_handle("XQ")

def detected_pause():
    if not point_color_match("is_pause0"):
        return False
    if not point_color_match("is_pause1"):
        return False
    if not point_color_match("is_pause2"):
        return False
    if not point_color_match("is_pause3"):
        return False
    print("暫停")
    return True

def start_fishing():
    if point_color_match("is_waiting_fishing"):
        print("開始釣魚")
        click_screen("fishing_rod")
        time.sleep(0.8)


def detect_cast_rod():
    while not img_detecting("cast_rod"):
        time.sleep(0.1)
    print("下鉤")
    click_screen("fishing_rod")


def detect_exclamation_mark():
    while not point_color_match("is_exclamation_mark"):
        time.sleep(0.1)
    print("起鉤")
    click_screen("fishing_rod")
    time.sleep(1.5)

def pull_rod2left():
    mouse_drag(2786-1920, 446, 2618-1920, 446, 0.5)
    time.sleep(1.5)

def pull_the_fish():
    print("開始拉魚")
    while True:
        
        fishing = point_color_match("is_fishing_tightness_bar")
        needed_pulling = point_color_match("is_rod_needed_pull")
        needed_pull_rod2left = point_color_match("is_need_pull_rod2left")
        fishing_QTE = point_color_match("is_fishing_QTE")
        
        if not fishing and not fishing_QTE: break
        if detected_pause(): return
        lParam = win32api.MAKELONG(2786-1920, 446)
        
        if needed_pulling:
            print("mouseDown", end='\r')
            win32gui.SendMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
        else:
            time_error = random.uniform(-0.02, 0.02)
            print("mouseUp  ", end='\r')
            win32gui.SendMessage(hwnd, win32con.WM_LBUTTONUP, None, lParam)
            time.sleep(0.1+time_error)
        
        if needed_pull_rod2left:
            pull_rod2left()
        
        if fishing_QTE:
            for _ in range(5):
                click_screen("fishing_rod")
                time.sleep(0.1)
            
        
    time.sleep(3.0)


def get_fish():
    if point_color_match("is_get_fish"):
        print("釣魚結算")
        click_screen("fishing_rod")
    time.sleep(2.0)


def fishing(fishing_times):
    
    for _ in range(fishing_times):

        start_fishing()

        while detected_question():
            time.sleep(3.0)
        
        detect_cast_rod()

        detect_exclamation_mark()

        pull_the_fish()

        get_fish()
        
        if detected_pause(): return

if __name__ == "__main__":
    
    # time.sleep(5.0)
    fishing(50)
    # print(point_color_match("is_need_pull_rod2left"))
