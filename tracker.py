import time, psutil, win32gui, win32process, ctypes, db, threading
from datetime import datetime, timedelta

afk_limit = 120
currentwindow = None
window = None

class LASTINPUTINFO(ctypes.Structure):  
    _fields_ = [("cbSize", ctypes.c_uint), 
                ("dwTime", ctypes.c_uint)]  


def get_last_input_info():
    info=LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(info)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info))
    Time_now = ctypes.windll.kernel32.GetTickCount()
    return (Time_now - info.dwTime)/1000
    
def get_active_window():
    active_window = win32gui.GetForegroundWindow() 
    if active_window == 0:
            return None
    window_title = win32gui.GetWindowText(active_window) 
    process_id = win32process.GetWindowThreadProcessId(active_window) 
    try:
        process_name = psutil.Process(process_id[1]).name() 
    except (psutil.NoSuchProcess, psutil.AccessDenied, ValueError):
        return "unknown", window_title
    return process_name, window_title

def finish_session(connection, window, started_at, last_input):
    process, title = window
    ended_at = datetime.now()
    if last_input > afk_limit:
        ended_at = max(started_at, ended_at - timedelta(seconds=last_input))
    db.save_session(connection, process, title, started_at, ended_at)

def run_tracker(stop_event):
    connection = db.connect_db()
    last_input = 0
    window = None
    try:
        started_at = datetime.now()
        while not stop_event.is_set():
            last_input = get_last_input_info()
            if last_input > afk_limit:
                currentwindow = None
            else:
                currentwindow = get_active_window()
            if currentwindow != window:
                if window != None:
                    finish_session(connection, window, started_at, last_input)
                window = currentwindow
                started_at = datetime.now()
            time.sleep(0.5)
    finally:
        if window != None:
            finish_session(connection, window, started_at, last_input)
        db.close_connection(connection)

if __name__ == "__main__":
    run_tracker(threading.Event())