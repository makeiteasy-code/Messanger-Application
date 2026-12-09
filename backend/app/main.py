#fastapi for http configs like request and its validationn
from fastapi import FastAPI,HTTPException,Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import os
import socket
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from app.database import engine,SessionLocal
from app.models import User

import re #using it for email format verification
import bcrypt #using this for password hashing

from pydantic import BaseModel,Field,field_validator

from app.whoami import router as whoami_router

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
