from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
import uvicorn
from database import DBSettings
from models import User, Role
from response_models import UserCreate, RoleCreate, UserRead, RoleRead
from security import hash_password, verify_password, create_access_token
from dependencies import get_current_user

app = FastAPI(
    title="yourtitle",
    description="pracAPI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# ---------- GET: получить пользователя по id ----------
@app.get("/users/select/{user_id}", response_model=UserRead)
async def get_user(user_id: int):
    try:
        with DBSettings.get_session() as conn:
            user = conn.query(User).filter(User.id == user_id).first()
            if user is None:
                raise HTTPException(status_code=404, detail="User not found")
            return user
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=404, detail="User not found")


# ---------- GET: получить всех пользователей ----------
@app.get("/users/select", response_model=list[UserRead])
async def get_users():
    with DBSettings.get_session() as conn:
        users = conn.query(User).all()
        return users


# ---------- POST: создать пользователя ----------
@app.post("/users/create", response_model=UserRead)
async def create_user(user: UserCreate):
    with DBSettings.get_session() as conn:
        role = conn.query(Role).filter(Role.name == user.role).first()
        if role is None:
            role = Role(name=user.role)
            conn.add(role)
            conn.commit()
            conn.refresh(role)

        new_user = User(name=user.name, role_id=role.id)
        conn.add(new_user)
        conn.commit()
        conn.refresh(new_user)
        return new_user


# ---------- PUT: обновить пользователя ----------
@app.put("/users/update/{user_id}", response_model=UserRead)
async def update_user(user_id: int, user: UserCreate):
    with DBSettings.get_session() as conn:
        db_user = conn.query(User).filter(User.id == user_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="User not found")

        role = conn.query(Role).filter(Role.name == user.role).first()
        if role is None:
            role = Role(name=user.role)
            conn.add(role)
            conn.commit()
            conn.refresh(role)

        db_user.name = user.name
        db_user.role_id = role.id
        conn.commit()
        conn.refresh(db_user)
        return db_user


# ---------- DELETE: удалить пользователя ----------
@app.delete("/users/delete/{user_id}")
async def delete_user(user_id: int):
    with DBSettings.get_session() as conn:
        db_user = conn.query(User).filter(User.id == user_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="User not found")
        conn.delete(db_user)
        conn.commit()
        return {"message": "User deleted"}


# ---------- POST: создать роль ----------
@app.post("/roles/create", response_model=RoleRead)
async def create_role(role: RoleCreate):
    with DBSettings.get_session() as conn:
        new_role = Role(name=role.name)
        conn.add(new_role)
        conn.commit()
        conn.refresh(new_role)
        return new_role


# ---------- GET: получить все роли ----------
@app.get("/roles/select", response_model=list[RoleRead])
async def get_roles():
    with DBSettings.get_session() as conn:
        roles = conn.query(Role).all()
        return roles


# ---------- POST /auth/register ----------
@app.post("/auth/register", response_model=UserRead)
async def register(user: UserCreate):
    with DBSettings.get_session() as conn:
        existing = conn.query(User).filter(User.username == user.name).first()
        if existing:
            raise HTTPException(status_code=409, detail="Пользователь уже существует")

        new_user = User(
            name=user.name,
            username=user.name,
            hashed_password=hash_password("default_password"),
            role=user.role,
        )
        conn.add(new_user)
        conn.commit()
        conn.refresh(new_user)
        return new_user


# ---------- POST /auth/login ----------
@app.post("/auth/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    with DBSettings.get_session() as conn:
        user = conn.query(User).filter(User.username == form_data.username).first()
        if not user or not verify_password(form_data.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Неверный логин или пароль")
        if not user.is_active:
            raise HTTPException(status_code=401, detail="Пользователь заблокирован")

        token = create_access_token(user.id)
        return {"access_token": token, "token_type": "bearer"}


# ---------- GET /users/me ----------
@app.get("/users/me", response_model=UserRead)
async def get_me(current_user: UserRead = Depends(get_current_user)):
    return current_user


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)