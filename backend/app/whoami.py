import os
import socket
from fastapi import APIRouter, Request

router = APIRouter()

def find_server_ip():
    temp = None

    try:
        temp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        temp.connect(("8.8.8.8", 53))
        sIP = temp.getsockname()[0]

        return sIP

    except OSError as error:
        print(f"Unable To Grt Server IP: {error}")
        return "127.0.0.1"

    finally:
        if temp is not None:
            temp.close()


@router.get("/api/v1/whoami")

def whoami(request: Request):
    cIP = request.client.host
    realIP = request.headers.get("X-Real-IP")

    sIP = os.getenv("SERVER_IP")

    if not sIP:
        sIP = find_server_ip()

    connection = "REMOTE"

    if cIP == "127.0.0.1" or cIP == sIP:
        connection = "LOCAL"

    return {
        "client_ip": cIP,
        "real_client_ip": realIP,
        "server_ip": sIP,
        "connection_type": connection
    }
