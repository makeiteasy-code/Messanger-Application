from fastapi import FastAPI
import os
import socket
from sqlalchemy import text
from app.database import engine
app = FastAPI(title="Messenger Application",description="Backend API for secure messaging and communication medium between fontend and database.",version="1.0.0")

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
