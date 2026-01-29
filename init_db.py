import sqlite3
from app.database.db import DATABASE

with open("app/database/schema.sql", "r") as f:
    schema = f.read()

conn = sqlite3.connect(DATABASE)
conn.executescript(schema)
conn.commit()
conn.close()

print("Database initialized successfully.")
