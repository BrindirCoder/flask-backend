from app.database.db import get_db
from werkzeug.security import generate_password_hash, check_password_hash
from app.auth import generate_access_token, generate_refresh_token
from app.services.token_service import save_refresh_token


def register_user(username, password):
    if not username or not password:
        return {"error": "Username and password are required"}, 400

    if len(password) < 6:
        return {"error": "Password must be at least 6 characters"}, 400

    hashed_password = generate_password_hash(password)

    db = get_db()
    role = "user"

    try:
        db.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, hashed_password, role),
        )
        db.commit()
    except Exception:
        return {"error": "Username already exists"}, 409

    return {"status": "success", "message": "User registered successfully"}, 201


def login_user(username, password):
    if not username or not password:
        return {"error": "Username and password are required"}, 400

    db = get_db()

    user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

    if user is None:
        return {"error": "Invalid credentials"}, 401

    if not check_password_hash(user["password"], password):
        return {"error": "Invalid credentials"}, 401

    access_token = generate_access_token(username, user["role"])
    refresh_token = generate_refresh_token(user["id"])


    save_refresh_token(user["id"], refresh_token)
    
    return {
        "status": "success",
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
    }, 200
