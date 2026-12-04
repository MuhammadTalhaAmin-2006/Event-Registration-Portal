
import os

from dotenv import load_dotenv
from cryptography.fernet import Fernet

load_dotenv()

FERNET_KEY = os.getenv("FERNET_KEY")

if not FERNET_KEY:
    raise RuntimeError("FERNET_KEY is not configured")

fernet = Fernet(FERNET_KEY.encode())


def encrypt_phone(phone: str) -> str:
    return fernet.encrypt(phone.encode()).decode()


def decrypt_phone(encrypted_phone: str) -> str:
    return fernet.decrypt(encrypted_phone.encode()).decode()
