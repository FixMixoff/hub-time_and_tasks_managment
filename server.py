from flask import Flask, render_template, request, redirect
import db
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
        db.delete_task(connection,id)
    else:
        db.move_task(connection, id, status_new)
    db.close_connection(connection)
    return redirect("/")

@app.route("/task/<int:task_id>", methods=["GET", "POST"])
def task_page(task_id):
    connection = db.connect_db()
    if request.method == "POST":
        db.add_note(connection, task_id,text = request.form["text"])
        db.close_connection(connection)
        return redirect(f"/task/{task_id}")
    else:
        task = db.get_task(connection,task_id)
        if not task:
            db.close_connection(connection)
            return redirect("/")
        else:
            notes = db.get_notes(connection,task_id)
            db.close_connection(connection)
            return render_template(task.html)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)