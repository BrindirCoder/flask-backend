from datetime import datetime, timedelta
from flask import current_app, request, jsonify, g
import jwt
from functools import wraps



def decode_token(token):
    return jwt.decode(
        token,
        current_app.config["SECRET_KEY"],
        algorithms=[current_app.config["JWT_ALGORITHM"]],
    )


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Token missing or invalid"}), 401

        token = auth_header.split(" ")[1]

        try:
            payload = decode_token(token)
            g.current_user = payload["sub"]
            g.current_role = payload["role"]
        except Exception:
            return jsonify({"error": "Token invalid or expired"}), 401

        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if g.current_role != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)

    return decorated


def generate_access_token(username, role):
    payload = {
        "sub": username,
        "role": role,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow()
        + timedelta(minutes=current_app.config["ACCESS_TOKEN_EXPIRES_MINUTES"]),
    }

    return jwt.encode(
        payload,
        current_app.config["SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )


def generate_refresh_token(user_id):
    return jwt.encode(
        {
            "type": "refresh",
            "user_id": user_id,
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow()
            + timedelta(days=current_app.config["REFRESH_TOKEN_EXPIRES_DAYS"]),
        },
        current_app.config["SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )

