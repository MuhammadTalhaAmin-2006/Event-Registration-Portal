
import socket
import os

from fastapi import APIRouter
from sqlalchemy import text

from app.database import engine

router = APIRouter()


@router.get("/health")
def health_check():
    hostname = socket.gethostname()
    server_ip = os.getenv("SERVER_IP", "Not configured")

    try:
        if engine is None:
            raise RuntimeError("Database is not configured")

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        database_connected = True

    except Exception:
        database_connected = False

    return {
        "hostname": hostname,
        "server_ip": server_ip,
        "database_connected": database_connected
    }
