from app.database.db import get_db

def create_task(user_id, title):
    db = get_db()
    db.execute(
        "INSERT INTO tasks (user_id, title) VALUES (?, ?)",
        (user_id, title)
    )
    db.commit()

def get_user_tasks(user_id):
    db = get_db()
    return db.execute(
        "SELECT * FROM tasks WHERE user_id = ?",
        (user_id,)
    ).fetchall()
