#fastapi for http configs like request and its validationn
from fastapi import FastAPI,HTTPException,Request,Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import os
import socket
from sqlalchemy import text,or_
from sqlalchemy.exc import IntegrityError
from app.database import engine,SessionLocal
from app.models import User,Record
import re #using it for email format verification
import bcrypt #using this for password hashing
from pydantic import BaseModel,Field,field_validator
from app.whoami import router as whoami_router
from app.whoami import find_server_ip
from app.chat import router as chat_router
from datetime import datetime, timedelta, timezone
import jwt
from cryptography.fernet import Fernet, InvalidToken
app = FastAPI(title="Messenger Application",description="Backend API for secure messaging and communication medium between fontend and database.",version="1.0.0")

app.include_router(whoami_router)
app.include_router(chat_router, prefix="/api/v1")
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
        "ip": os.getenv("SERVER_IP")or find_server_ip(),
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

class RecordCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1, max_length=1000)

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
        raise HTTPException(status_code=401,detail="Invalid or expired token")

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
        raise HTTPException(status_code=401,detail="Invalid or expired token")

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
        raise HTTPException(status_code=401,detail="Invalid or expired token")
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


def get_fernet():
    key = os.getenv("FERNET_KEY")
    if not key:
        raise HTTPException(status_code=500,detail="Encryption key is not configured")
    return Fernet(key.encode())

def encrypt_content(content: str) -> str:
    encrypted = get_fernet().encrypt(content.encode("utf-8"))
    return encrypted.decode("utf-8")

def decrypt_content(encrypted_content: str) -> str:
    try:
        decrypted = get_fernet().decrypt(encrypted_content.encode("utf-8"))
        return decrypted.decode("utf-8")

    except InvalidToken:
        raise HTTPException(status_code=500,detail="Unable to decrypt record")

def get_logged_in_user(request: Request, db):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401,detail="Not authenticated")
    try:
        payload = jwt.decode(token,os.getenv("JWT_SECRET"),algorithms=["HS256"])
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(status_code=401,detail="Invalid or expired token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401,detail="User not found")

    return user

@app.post("/api/v1/records", status_code=201)
def create_record(data: RecordCreateRequest, request: Request):
    db = SessionLocal()
    try:
        user = get_logged_in_user(request, db)
        record = Record(user_id=user.id,title=data.title.strip(),encrypted_content=encrypt_content(data.content))

        db.add(record)
        db.commit()
        db.refresh(record)

        return {
            "message": "Record created successfully",
            "id": record.id,
            "title": record.title,
            "content": data.content,
            "created_at": record.created_at
        }

    finally:
        db.close()

@app.get("/api/v1/records")
def get_records(request: Request):
    db = SessionLocal()
    try:
        user = get_logged_in_user(request, db)
        records = db.query(Record).filter(Record.user_id == user.id).all()

        return {
            "records": [
                {
                    "id": record.id,
                    "title": record.title,
                    "content": decrypt_content(record.encrypted_content),
                    "created_at": record.created_at
                }
                for record in records
            ]
        }

    finally:
        db.close()






