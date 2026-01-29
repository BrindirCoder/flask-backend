📌 Flask Task API

A secure RESTful Task Management API built with Flask, featuring JWT authentication, role-based access control, and Swagger documentation.

🚀 Features

User authentication (JWT Access & Refresh tokens)

Secure password hashing

Token refresh & logout (token revocation)

Role-based access (admin / user)

Task CRUD operations

Pagination & filtering

Swagger UI (OpenAPI 3.0)

SQLite database

Clean service-based architecture

🏗 Project Structure
flask_backend/
├─ app/
│  ├─ database/
│  ├─ services/
│  ├─ static/
│  ├─ auth.py
│  ├─ routes.py
│  ├─ config.py
│  └─ errors.py
├─ app.py
├─ init_db.py
├─ requirements.txt
└─ README.md

⚙️ Installation & Run
git clone https://github.com/BrindirCoder/flask-backend.git
cd flask-backend

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
python init_db.py
python app.py


Server runs at:

http://127.0.0.1:5000

📖 API Documentation (Swagger)

Open in browser:

http://127.0.0.1:5000/

🔐 Authentication Flow

Login → receive access_token & refresh_token

Use access_token in Swagger Authorize

Refresh token when expired

Logout revokes refresh token

🧠 Why This Project Matters

This project demonstrates real-world backend concepts:

Auth flows used in production

Clean architecture

API documentation

Secure session handling

📜 License

MIT