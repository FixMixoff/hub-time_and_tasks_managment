import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).with_name("hub.db")  # база всегда рядом со скриптом

def move_task(connection, task_id, status):
    with connection:   # оба изменения применятся вместе или никак
        if status == "in_progress":
            connection.execute(
                "UPDATE tasks SET status = 'paused' WHERE status = 'in_progress'"
            )
        connection.execute(
            "UPDATE tasks SET status = ? WHERE id = ?", (status, task_id)
        )

def delete_task(connection, task_id):
    with connection:   # оба изменения применятся вместе или никак
        connection.execute(
            "DELETE FROM tasks WHERE id = ?", (task_id,)
        )
        

def add_task(connection, title):
    with connection:
        connection.execute(
            "INSERT INTO tasks(title, status, created_at) VALUES (?, 'backlog', ?)",
            (title, datetime.now().isoformat(" ", "seconds")),
        )

def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")  # нужно в каждом подключении
    return connection


def close_connection(connection):
    if connection:
        connection.close()

def save_session(connection, process, title, started_at, ended_at):
    duration = int((ended_at - started_at).total_seconds())
    with connection:  # сам сделает commit
        connection.execute(
            "INSERT INTO sessions(process, window_title, started_at, ended_at, duration) "
            "VALUES (?, ?, ?, ?, ?)",
            (process, title, started_at.isoformat(" ", "seconds"),
             ended_at.isoformat(" ", "seconds"), duration),
        )

def get_tasks(connection):
    return connection.execute("SELECT id, title, status FROM tasks").fetchall()

def create_db(connection):
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS tasks(
            id integer primary key AUTOINCREMENT,
            title text not null,
            project text,
            status text not null default 'backlog'
                CHECK (status IN ('backlog', 'in_progress', 'paused', 'done')),
            created_at text not null
        );

        -- не больше одной карточки "в работе"
        CREATE UNIQUE INDEX IF NOT EXISTS one_in_progress
            ON tasks(status) WHERE status = 'in_progress';

        CREATE TABLE IF NOT EXISTS notes(
            id integer primary key AUTOINCREMENT,
            task_id integer not null,
            text text not null,
            created_at text not null,
            foreign key (task_id) references tasks(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS note_images(
            id integer primary key AUTOINCREMENT,
            note_id integer not null,
            image_path text not null,
            created_at text not null,
            foreign key (note_id) references notes(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS sessions(
            id integer primary key AUTOINCREMENT,
            process text not null,
            window_title text,
            started_at text not null,
            ended_at text not null,
            duration integer not null,
            counted integer not null default 1
        );
    """)


if __name__ == "__main__":
    connection = connect_db()
    create_db(connection)
    close_connection(connection)