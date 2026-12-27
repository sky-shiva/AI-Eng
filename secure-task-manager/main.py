from fastapi import (
    FastAPI, Depends, HTTPException, status,
    Request, Response
)
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordBearer
from fastapi.exceptions import RequestValidationError

from sqlalchemy.exc import IntegrityError
from sqlite3 import IntegrityError as SQLiteIntegrityError

import jwt

from create_table import get_db, create_tables
from schemas import UserRegister, UserLogin, TaskCreate, TaskUpdate
from security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

app = FastAPI(title="Secure Task Manager")

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@app.on_event("startup")
def startup():
    create_tables()


# ---------------- AUTHENTICATION ----------------

def get_current_user(
    token: str = Depends(oauth2_scheme),
    conn=Depends(get_db)
):
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise credentials_error

    user = conn.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    if not user or not user["is_active"]:
        raise credentials_error

    return user


def require_admin(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return user


# ---------------- GENERAL ----------------

@app.get("/")
def home():
    return {"message": "Secure Task Manager API"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# ---------------- HTML PAGES ----------------

@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html"
    )


# ---------------- REGISTRATION ----------------

@app.post("/auth/register")
def register(
    data: UserRegister,
    conn=Depends(get_db)
):
    hashed_password = hash_password(data.password)

    try:
        cursor = conn.execute(
            """
            INSERT INTO users (email, pass_hash)
            VALUES (?, ?)
            """,
            (str(data.email), hashed_password)
        )
        conn.commit()

    except SQLiteIntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return {
        "message": "Registration successful",
        "user_id": cursor.lastrowid
    }


# ---------------- LOGIN ----------------

@app.post("/auth/login")
def login(
    data: UserLogin,
    response: Response,
    conn=Depends(get_db)
):
    user = conn.execute(
        "SELECT * FROM users WHERE email = ?",
        (str(data.email),)
    ).fetchone()

    if not user or not verify_password(
        data.password,
        user["pass_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user["is_active"]:
        raise HTTPException(
            status_code=403,
            detail="Account disabled"
        )

    token = create_access_token(
        user["id"],
        user["role"]
    )

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=False,  # Set True when using HTTPS
        samesite="lax",
        max_age=1800,
        path="/"
    )

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer"
    }


# ---------------- CURRENT USER ----------------

@app.get("/users/me")
def get_me(user=Depends(get_current_user)):
    return {
        "id": user["id"],
        "email": user["email"],
        "role": user["role"]
    }


# ---------------- TASK CREATION ----------------

@app.post("/tasks")
def create_task(
    data: TaskCreate,
    user=Depends(get_current_user),
    conn=Depends(get_db)
):
    cursor = conn.execute(
        """
        INSERT INTO tasks (title, description, user_id)
        VALUES (?, ?, ?)
        """,
        (data.title, data.description, user["id"])
    )

    conn.commit()

    return {
        "message": "Task created",
        "task_id": cursor.lastrowid
    }


# ---------------- GET USER TASKS ----------------

@app.get("/tasks")
def get_tasks(
    user=Depends(get_current_user),
    conn=Depends(get_db)
):
    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id = ?",
        (user["id"],)
    ).fetchall()

    return [dict(task) for task in tasks]


# ---------------- UPDATE TASK ----------------

@app.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    data: TaskUpdate,
    user=Depends(get_current_user),
    conn=Depends(get_db)
):
    cursor = conn.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, is_completed = ?
        WHERE id = ? AND user_id = ?
        """,
        (
            data.title,
            data.description,
            int(data.is_completed),
            task_id,
            user["id"]
        )
    )

    conn.commit()

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task updated"}


# ---------------- DELETE TASK ----------------

@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    user=Depends(get_current_user),
    conn=Depends(get_db)
):
    cursor = conn.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, user["id"])
    )

    conn.commit()

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task deleted"}


# ---------------- ADMIN ONLY ----------------

@app.get("/admin/users")
def get_all_users(
    admin=Depends(require_admin),
    conn=Depends(get_db)
):
    users = conn.execute(
        "SELECT id, email, role, is_active FROM users"
    ).fetchall()

    return [dict(user) for user in users]


# ---------------- LOGOUT ----------------

@app.post("/auth/logout")
def logout(response: Response):
    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return {"message": "Logged out"}