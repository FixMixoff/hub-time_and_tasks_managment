import threading, tracker, pystray, server, webbrowser
from PIL import Image

image = Image.new("RGB", (32, 32), "red")

def open_site():
    webbrowser.open("http://127.0.0.1:5000")

def close_app(icon):
    stop_event.set()
    icon.stop()

pystrmenusite = pystray.MenuItem("Открыть сайт", open_site, default=True)
pystrmenuclose = pystray.MenuItem("Закрыть приложение", close_app)

menu = pystray.Menu(pystrmenusite, pystrmenuclose)

icon = pystray.Icon("HUB", image, "HUB - планирование задач и времени", menu)

stop_event = threading.Event()

tracker_thread = threading.Thread(target = tracker.run_tracker, args = (stop_event,))
server_thread =  threading.Thread(target = server.run_server, daemon = True)

tracker_thread.start()
server_thread.start()
icon.run()
tracker_thread.join()