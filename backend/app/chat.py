
import asyncio
import os
import jwt

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.database import SessionLocal
from app.models import User

router = APIRouter()


@router.websocket("/ws/chat")
async def chat_socket(websocket: WebSocket):

    token = websocket.cookies.get("access_token")

    if not token:
        await websocket.close(code=1008)
        return

    try:
        payload = jwt.decode(
            token,
            os.getenv("JWT_SECRET"),
            algorithms=["HS256"]
        )
        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        await websocket.close(code=1008)
        return

    db = SessionLocal()

    try:
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            await websocket.close(code=1008)
            return

        username = user.username

    finally:
        db.close()

    await websocket.accept()

    writer = None

    try:
        reader, writer = await asyncio.open_connection(
            "127.0.0.1", 9001
        )

        writer.write((username + "\n").encode())
        await writer.drain()

        async def receive_messages():
            while True:
                message = await reader.readline()

                if not message:
                    break

                await websocket.send_text(message.decode().strip())

        async def send_messages():
            while True:
                message = await websocket.receive_text()

                writer.write((message + "\n").encode())
                await writer.drain()

        await asyncio.gather(
            receive_messages(),
            send_messages()
        )

    except WebSocketDisconnect:
        pass

    except OSError:
        await websocket.close(code=1011)

    finally:
        if writer:
            writer.close()
            await writer.wait_closed()
