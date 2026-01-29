from flask import Blueprint, jsonify, request, current_app
from app.services.user_service import register_user, login_user
import logging
import jwt
from app.auth import token_required
from flask import g
from app.auth import admin_required
from app.services.token_service import validate_refresh_token
from app.auth import decode_token, generate_access_token
from app.database.db import get_db
from app.services.token_service import revoke_refresh_token
from app.services.task_service import create_task, get_user_tasks


logger = logging.getLogger(__name__)

main = Blueprint("main", __name__)


@main.route("/", methods=["GET"])
def home():
    return jsonify({"status": "success", "message": "Flask app is running"})


@main.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    response, status_code = register_user(
        username=data.get("username"), password=data.get("password")
    )

    logger.info("Register response status: %s", status_code)

    return jsonify(response), status_code


@main.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    response, status_code = login_user(
        username=data.get("username"), password=data.get("password")
    )

    return jsonify(response), status_code


@main.route("/profile", methods=["GET"])
@token_required
def profile():
    return jsonify(
        {
            "status": "success",
            "user": g.current_user,
            "message": f"Welcome back, {g.current_user}",
        }
    )


@main.route("/admin", methods=["GET"])
@token_required
@admin_required
def admin_panel():
    return jsonify(
        {
            "status": "success",
            "message": "Welcome to the admin panel",
            "user": g.current_user,
        }
    )


@main.route("/refresh", methods=["POST"])
def refresh():
    data = request.get_json(silent=True)

    if not data or "refresh_token" not in data:
        return jsonify({"error": "Refresh token required"}), 400

    refresh_token = data["refresh_token"]

    try:
        payload = jwt.decode(
            refresh_token,
            current_app.config["SECRET_KEY"],
            algorithms=[current_app.config["JWT_ALGORITHM"]],
        )

        if payload.get("type") != "refresh":
            return jsonify({"error": "Invalid refresh token"}), 401

    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Refresh token expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Invalid refresh token"}), 401

    stored = validate_refresh_token(refresh_token)
    if not stored:
        return jsonify({"error": "Refresh token revoked or invalid"}), 401

    db = get_db()
    user = db.execute(
        "SELECT username, role FROM users WHERE id = ?",
        (payload["user_id"],),
    ).fetchone()

    if not user:
        return jsonify({"error": "User not found"}), 404

    new_access_token = generate_access_token(user["username"], user["role"])

    return jsonify({"status": "success", "access_token": new_access_token}), 200


@main.route("/me", methods=["GET"])
@token_required
def me():
    return jsonify({"status": "success", "username": g.current_user})


@main.route("/dashboard", methods=["GET"])
@token_required
def dashboard():
    if g.current_role == "admin":
        return jsonify({
            "status": "success",
            "role": "admin",
            "data": "Full system overview"
        })

    return jsonify({
        "status": "success",
        "role": "user",
        "data": "Your personal dashboard"
    })



@main.route("/logout", methods=["POST"])
def logout():
    data = request.get_json(silent=True)

    if not data or "refresh_token" not in data:
        return jsonify({"error": "Refresh token required"}), 400

    revoke_refresh_token(data["refresh_token"])

    return jsonify({
        "status": "success",
        "message": "Logged out successfully"
    }), 200




@main.route("/tasks", methods=["POST"])
@token_required
def add_task():
    data = request.get_json()

    if not data or "title" not in data:
        return jsonify({"error": "Title required"}), 400

    db = get_db()
    user = db.execute(
        "SELECT id FROM users WHERE username = ?",
        (g.current_user,)
    ).fetchone()

    create_task(user["id"], data["title"])

    return jsonify({"status": "success"}), 201

@main.route("/tasks", methods=["GET"])
@token_required
def list_tasks():
    db = get_db()

    user = db.execute(
        "SELECT id FROM users WHERE username = ?",
        (g.current_user,),
    ).fetchone()

    # Query params
    completed = request.args.get("completed")
    limit = int(request.args.get("limit", 10))
    offset = int(request.args.get("offset", 0))

    query = "SELECT * FROM tasks WHERE user_id = ?"
    params = [user["id"]]

    if completed is not None:
        query += " AND completed = ?"
        params.append(1 if completed == "true" else 0)

    query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    tasks = db.execute(query, tuple(params)).fetchall()

    return jsonify({
        "tasks": [dict(task) for task in tasks],
        "limit": limit,
        "offset": offset
    })


@main.route("/tasks/<int:task_id>/complete", methods=["PATCH"])
@token_required
def complete_task(task_id):
    db = get_db()

    # Get current user
    user = db.execute(
        "SELECT id FROM users WHERE username = ?",
        (g.current_user,),
    ).fetchone()

    if not user:
        return jsonify({"error": "User not found"}), 404

    # Verify ownership
    task = db.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, user["id"]),
    ).fetchone()

    if not task:
        return jsonify({"error": "Task not found or access denied"}), 404

    # Mark completed
    db.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ?",
        (task_id,),
    )
    db.commit()

    return jsonify({"status": "success", "message": "Task completed"}), 200

@main.route("/tasks/<int:task_id>", methods=["DELETE"])
@token_required
def delete_task(task_id):
    db = get_db()

    user = db.execute(
        "SELECT id, role FROM users WHERE username = ?",
        (g.current_user,),
    ).fetchone()

    if not user:
        return jsonify({"error": "User not found"}), 404

    # Admin can delete anything
    if user["role"] == "admin":
        db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        db.commit()
        return jsonify({"status": "success", "message": "Task deleted"}), 200

    # Normal user: only own task
    task = db.execute(
        "SELECT id FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, user["id"]),
    ).fetchone()

    if not task:
        return jsonify({"error": "Task not found or access denied"}), 404

    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()

    return jsonify({"status": "success", "message": "Task deleted"}), 200
