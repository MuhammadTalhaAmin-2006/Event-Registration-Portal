
import os

from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/whoami")
def whoami(request: Request):
    # Use forwarded IP when supplied by a trusted proxy.
    forwarded_for = request.headers.get("x-forwarded-for")

    if forwarded_for:
        client_ip = forwarded_for.split(",")[0].strip()
    else:
        client_ip = request.client.host if request.client else "Unknown"

    server_ip = os.getenv("SERVER_IP", "Not configured")

    local_addresses = {"127.0.0.1", "::1", server_ip, "172.23.208.1"}

    connection_type = (
        "LOCAL" if client_ip in local_addresses else "REMOTE"
    )

    return {
        "client_ip": client_ip,
        "server_ip": server_ip,
        "connection_type": connection_type
    }
