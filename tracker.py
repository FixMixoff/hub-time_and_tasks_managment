import time, psutil, win32gui, win32process, ctypes, db
from datetime import datetime, timedelta

afk_limit = 120
currentwindow = None
window = None

class LASTINPUTINFO(ctypes.Structure):   # структура, которую заполнит Windows
    _fields_ = [("cbSize", ctypes.c_uint),   # размер самой структуры
                ("dwTime", ctypes.c_uint)]   # время последнего ввода, мс с запуска ПК


def get_last_input_info():
    info=LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(info)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info))
    Time_now = ctypes.windll.kernel32.GetTickCount()
    return (Time_now - info.dwTime)/1000
    
def get_active_window():
    active_window = win32gui.GetForegroundWindow() # Возвращает hwnd активного окна, если такового нету, возвращает 0
    if active_window == 0:
            return None
    window_title = win32gui.GetWindowText(active_window) # Возвращает строку - заголовок активного окна
    process_id = win32process.GetWindowThreadProcessId(active_window) # Возвращает кортеж - (thread_id, pid) активного окна
    try:
        process_name = psutil.Process(process_id[1]).name() # Возвращает имя активного процесса окна, например chrome.exe
    except (psutil.NoSuchProcess, psutil.AccessDenied, ValueError):
        return "unknown", window_title
    return process_name, window_title

def finish_session(connection, window, started_at, last_input):
    process, title = window
    ended_at = datetime.now()
    if last_input > afk_limit:
        ended_at = max(started_at, ended_at - timedelta(seconds=last_input))
    db.save_session(connection, process, title, started_at, ended_at)

if __name__ == "__main__":
    connection = db.connect_db()
    try:
        started_at = datetime.now()
        while True:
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
             
        
        