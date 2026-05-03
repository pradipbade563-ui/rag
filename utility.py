from fastapi import Depends, HTTPException
from fastapi.security import  HTTPAuthorizationCredentials, HTTPBearer
from config import ALGORITHM, SECRET_KEY
import jwt
from sqlalchemy.orm import Session

from datetime import datetime, timedelta
import bcrypt
from models import User
from db import SessionLocal, engine
import hashlib
import base64


db = SessionLocal()

db : Session = Depends(db)

security = HTTPBearer()

def hash_password(password: str):
    # Pre-hash with SHA256 and base64-encode to ensure fixed-size ASCII input
    # well under bcrypt's 72-byte limit.
    sha = hashlib.sha256(password.encode("utf-8")).digest()
    b64 = base64.urlsafe_b64encode(sha).decode("ascii")
    hashed = bcrypt.hashpw(b64.encode("ascii"), bcrypt.gensalt())
    return hashed.decode("utf-8")

def verify_password(plain, hashed):
    # Pre-hash and base64-encode the plain password before verifying.
    sha = hashlib.sha256(plain.encode("utf-8")).digest()
    b64 = base64.urlsafe_b64encode(sha).decode("ascii")
    return bcrypt.checkpw(b64.encode("ascii"), hashed.encode("utf-8"))

def authenticate_user(username: str, password: str):
    user = db.query(User).filter(User.name == username).first()
    if not user or not verify_password(password, user.password):
        return None
    return user

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=2))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Dependency to protect routes
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return username
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")