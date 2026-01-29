from datetime import datetime, timedelta
from flask import current_app
from app.database.db import get_db


def save_refresh_token(user_id, token):
    expires_at = datetime.utcnow() + timedelta(
        days=current_app.config["REFRESH_TOKEN_EXPIRES_DAYS"]
    )

    db = get_db()

    # Optional: allow only one active session per user
    db.execute(
        "DELETE FROM refresh_tokens WHERE user_id = ?",
        (user_id,),
    )

    db.execute(
        """
        INSERT INTO refresh_tokens (user_id, token, expires_at)
        VALUES (?, ?, ?)
        """,
        (user_id, token, expires_at),
    )
    db.commit()

def validate_refresh_token(token):
    db = get_db()
    return db.execute(
        """
        SELECT * FROM refresh_tokens
        WHERE token = ?
        AND expires_at > CURRENT_TIMESTAMP
        """,
        (token,),
    ).fetchone()

def revoke_refresh_token(token):
    db = get_db()
    db.execute(
        "DELETE FROM refresh_tokens WHERE token = ?",
        (token,),
    )
    db.commit()
