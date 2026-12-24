from flask import Flask, render_template, request, redirect
import db, time
from pathlib import Path
from uuid import uuid4
from flask import send_from_directory

IMAGE_DIR = Path(__file__).with_name("photos")
IMAGE_DIR.mkdir(exist_ok=True)

def run_server():
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader = False)

def returntasks():
    connection = db.connect_db()
    tasks = db.get_tasks(connection)
    db.close_connection(connection)
    return tasks

app = Flask(__name__)          # объект приложения

@app.route("/")                # адрес главной страницы
def index():
    return render_template("index.html", tasks = returntasks())

@app.route("/addtask", methods=["POST"])
def add():
    title = request.form["title"]
    connection = db.connect_db()
    db.add_task(connection, title)
    db.close_connection(connection)
    return redirect("/")

@app.route("/move", methods = ["POST"])
def move():
    status_new = request.form["status_new"]
    id = request.form["task_id"]
    connection = db.connect_db()
    if status_new == "delete":
        task_notes = db.get_notes_id_from_task(connection,id)
        for note in task_notes:
            imgpaths = db.get_images_from_note(connection,note[0])
            try:
                for photoname in imgpaths:
                    Path((Path(__file__).resolve().parent)/'photos'/photoname[0]).unlink(missing_ok=True)
            finally:
                None
        db.delete_task(connection,id)
    else:
        db.move_task(connection, id, status_new)
    db.close_connection(connection)
    return redirect("/")

@app.route("/task/<int:task_id>", methods=["GET", "POST"])
def task_page(task_id):
    connection = db.connect_db()
    if request.method == "POST":
        note_id = db.add_note(connection, task_id, request.form["text"])

        file = request.files.get("image")     
        if file and file.filename:            
            ext = Path(file.filename).suffix.lower()  
            if ext in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
                name = uuid4().hex + ext      
                file.save(IMAGE_DIR / name)    
                db.add_image(connection, note_id, name) 

        db.close_connection(connection)
        return redirect(f"/task/{task_id}")

    task = db.get_task(connection, task_id)
    if not task:
        db.close_connection(connection)
        return redirect("/")

    notes = db.get_notes(connection, task_id)
    rows = db.get_images(connection, task_id)   
    db.close_connection(connection)
    images = {}                             
    for note_id, name in rows:
        images.setdefault(note_id, []).append(name)

    return render_template("task.html", task=task, notes=notes, images=images)

@app.route("/note/<int:note_id>/edit", methods = ["POST"])
def edit_note(note_id):
    task_id = request.form["task_id"]
    text = request.form["text"]
    connection = db.connect_db()
    db.update_note(connection,note_id, text)
    db.close_connection(connection)
    return redirect(f"/task/{task_id}")

@app.route("/note/<int:note_id>/delete", methods = ["POST"])
def delete_note(note_id):
    task_id = request.form["task_id"]
    connection = db.connect_db()
    imgpaths = db.get_images_from_note(connection,note_id)
    try:
        for photoname in imgpaths:
            Path((Path(__file__).resolve().parent)/'photos'/photoname[0]).unlink(missing_ok=True)
    finally:
        db.delete_note(connection,note_id)
        db.close_connection(connection)
    return redirect(f"/task/{task_id}")

@app.route("/images/<name>")   
def image(name):
    return send_from_directory(IMAGE_DIR, name)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)