# FastAPI ToDo App

A simple ToDo API built with **FastAPI** + **SQLAlchemy** using a local **SQLite** database. It includes user registration/login with **JWT (Bearer) auth**, per-user todos, and the ability to share a todo with another user.

## Features

- Authentication
  - Register: create a new user
  - Login: get a JWT access token (OAuth2 password flow)
  - `GET /auth/me`: get current user details
- Todos (authenticated)
  - Create todo (non-admin users only)
  - List your todos (pagination)
  - Search your todos by title
  - Get a single todo (owner-only)
  - Delete a todo (owner or admin)
  - Share a todo with another user
  - List todos shared with you
- Users (authenticated)
  - Search users by email (keyword)

## Tech Stack

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- JWT: `python-jose`
- Password hashing: `passlib[bcrypt]`
- Environment variables: `python-dotenv`

## Project Structure

```
FastApi_ToDo_App/
  app/
    main.py
    database.py
    core/
      security.py
      config.py
    dependencies/
      auth.py
    exceptions/
      handlers.py
    middleware/
      logging.py
    models/
      user.py
      todo.py
      shared_todo.py
    routes/
      auth.py
      todos.py
      user.py
    schemas/
      auth.py
      todo.py
      user.py
    .env
  requirements.txt
  todo.db
  venv/                 # local virtual environment (not required to commit)
```

## Setup (Windows / PowerShell)

### 1) Create and activate a virtual environment

This repo works well with **Python 3.12** (recommended). If you have the Windows `py` launcher installed:

```powershell
py -3.12 -m venv venv

# If script execution is blocked in PowerShell, enable it for this session only:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

. .\venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3) Run the API

```powershell
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

## Configuration (.env)

The app loads environment variables from `app/.env` (via `python-dotenv`).

Expected variables:

- `SECRET_KEY` — used to sign JWTs
- `ALGORITHM` — e.g. `HS256`

Notes:
- `ACCESS_TOKEN_EXPIRE_MINUTES` exists in `app/.env`, but the current code sets expiry to **30 minutes** directly in `app/core/security.py`.
- For real deployments, use a strong random `SECRET_KEY` and avoid committing secrets.

## Database

- Database: SQLite
- File: `todo.db`
- URL: `sqlite:///./todo.db`

Tables are created automatically at startup in `app/main.py` via `Base.metadata.create_all(bind=engine)`.

To reset local data, stop the server and delete `todo.db`.

## API Quickstart

### Register

`POST /auth/register` (JSON)

```json
{
  "name": "Jane",
  "email": "jane@example.com",
  "password": "secret123"
}
```

### Login

`POST /auth/login` uses `OAuth2PasswordRequestForm`, so it expects **form data**:

- `username`: your email
- `password`: your password

Example (PowerShell):

```powershell
curl -X POST "http://127.0.0.1:8000/auth/login" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=jane@example.com&password=secret123"
```

Copy the returned `access_token` and use it as:

`Authorization: Bearer <token>`

In Swagger (`/docs`), click **Authorize** and paste `Bearer <token>`.

## Endpoints (Overview)

Authentication:
- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`

Todos (requires auth):
- `POST /todos`
- `GET /todos` (pagination: `page`, `limit`)
- `GET /todos/search?keyword=...`
- `GET /todos/{todo_id}`
- `DELETE /todos/{todo_id}`
- `POST /todos/{todo_id}/share?user_id=...`
- `GET /todos/shared/list`

Users (requires auth):
- `GET /users/search?keyword=...`

## Notes

- Admin behavior: `is_admin` defaults to `false` on new users. Admins cannot create todos, but can delete any user’s todo.
- Request logging: middleware logs method/path and adds an `X-Process-Time` header to responses.
