#fastapi for http configs like request and its validationn
from fastapi import FastAPI,HTTPException,Request,Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import os
import socket
from sqlalchemy import text,or_
from sqlalchemy.exc import IntegrityError
from app.database import engine,SessionLocal
from app.models import User
import re #using it for email format verification
import bcrypt #using this for password hashing
from pydantic import BaseModel,Field,field_validator
from app.whoami import router as whoami_router
from datetime import datetime, timedelta, timezone
import jwt

app = FastAPI(title="Messenger Application",description="Backend API for secure messaging and communication medium between fontend and database.",version="1.0.0")

app.include_router(whoami_router)

@app.get("/")
#simple function for testing
def home():
    return {
        #impicit conversion of dictionary to json format
        "testAPI": "API is running"
    }

#this checks for database health
@app.get("/api/v1/health")
def health():
    db_reachable = False

    try:
        connection = engine.connect()
        connection.execute(text("SELECT 1"))
        connection.close()
        db_reachable = True
    except Exception:
        db_reachable = False
    return {
        "hostname": socket.gethostname(),
        "ip": os.getenv("SERVER_IP"),
        "db_reachable": db_reachable
    }


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=100)
    password: str = Field(min_length=8)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Username cannot be empty")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Invalid email address")
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password is too long")
        return value

class LoginRequest(BaseModel):
    identifier: str = Field(min_length=1)
    password: str = Field(min_length=1)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=400,content={"detail": "Invalid request data"})


@app.post("/api/v1/auth/register", status_code=201)
def register(data: RegisterRequest):
    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.username == data.username).first()
        if existing_user:
            raise HTTPException(status_code=400,detail="Username already exists")

        existing_email = db.query(User).filter(User.email == data.email).first()

        if existing_email:
            raise HTTPException(status_code=400,detail="Email already registered")

        password_hash = bcrypt.hashpw(data.password.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")

        new_user = User(
            username=data.username,
            email=data.email,
            password_hash=password_hash
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "message": "User registered successfully",
            "user": {
                "id": new_user.id,
                "username": new_user.username,
                "email": new_user.email,
                "role": new_user.role,
                "created_at": new_user.created_at
            }
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400,detail="Username or email already exists")
    finally:
        db.close()

@app.post("/api/v1/auth/login")
def login(data: LoginRequest, response: Response):
    db = SessionLocal()
    try:
        identifier = data.identifier.strip()
        user = db.query(User).filter(or_(User.username == identifier,User.email == identifier.lower())).first()

        if not user or not bcrypt.checkpw(data.password.encode("utf-8"),user.password_hash.encode("utf-8")):
            raise HTTPException(status_code=401,detail="Invalid username/email or password")

        secret_key = os.getenv("JWT_SECRET")

        if not secret_key:
            raise HTTPException(status_code=500,detail="JWT secret is not configured")

        payload = {
            "sub": str(user.id),
            "role": user.role,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
        }

        token = jwt.encode(payload,secret_key,algorithm="HS256")

        response.set_cookie(key="access_token",value=token,httponly=True,secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",samesite="strict",max_age=1800,path="/")

        return {
            "message": "Login successful",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role
            }
        }

    finally:
        db.close()

@app.get("/api/v1/auth/me")
def get_current_user(request: Request):

    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401,detail="Not authenticated")

    secret_key = os.getenv("JWT_SECRET")
    try:
        payload = jwt.decode(token,secret_key,algorithms=["HS256"])
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(status_code=401,etail="Invalid or expired token")

    db = SessionLocal()

    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401,detail="User not found")

        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role
        }

    finally:
        db.close()

@app.post("/api/v1/auth/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token",httponly=True,secure=os.getenv("COOKIE_SECURE", "false").lower() == "true", samesite="strict",path="/")

    return {
        "message": "Logout successful"
    }

class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8)
    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, value):
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password is too long")
        return value


@app.put("/api/v1/auth/change-password")
def change_password(data: ChangePasswordRequest, request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401,detail="Not authenticated")

    secret_key = os.getenv("JWT_SECRET")
    try:
        payload = jwt.decode(token,secret_key,algorithms=["HS256"])
        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(tatus_code=401,detail="Invalid or expired token")

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401,detail="User not found")

        if not bcrypt.checkpw(data.current_password.encode("utf-8"),user.password_hash.encode("utf-8")):
            raise HTTPException(status_code=400,detail="Current password is incorrect")

        user.password_hash = bcrypt.hashpw(data.new_password.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
        db.commit()
        return {
            "message": "Password changed successfully"
        }

    finally:
        db.close()

@app.get("/api/v1/admin/dashboard")
def admin_dashboard(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401,detail="Not authenticated")


    secret_key = os.getenv("JWT_SECRET")
    try:
        payload = jwt.decode(token,secret_key,algorithms=["HS256"])
        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(tatus_code=401,detail="Invalid or expired token")
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401,detail="User not found")

        if user.role != "admin":
            raise HTTPException(status_code=403,detail="Admin access required")
        return {
            "message": "Welcome to the admin dashboard",
            "username": user.username,
            "role": user.role
        }
    finally:
        db.close()