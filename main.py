from fastapi import FastAPI, Depends, HTTPException, status
from models import User, Task, SessionLocal
from pydantic import BaseModel
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import select
from pwdlib import PasswordHash
import os
from dotenv import load_dotenv
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import UTC, datetime, timedelta
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

load_dotenv()

SEC_KEY = os.getenv('SECRET_KEY')
ALG = os.getenv('ALGORITHM')
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI()

class UserRegister(BaseModel):
    name: str
    email: str
    password: str
    
class UserLogin(BaseModel):
    email: str
    password: str
    
class Token(BaseModel):
    access_token: str
    token_type: str
    
class TokenData(BaseModel):
    id: str | None = None
    
async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="")

security = HTTPBearer()

def verify_password(password: str, hashed_password):
    return password_hash.verify(password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)

def get_user(db: Annotated[Session, Depends(get_db)], email: str):
    user_email = select(User).where(User.email == email)
    result = db.scalar(user_email)
    return result

def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[Session, Depends(get_db)]
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            credentials.credentials,
            SEC_KEY,
            algorithms=[ALG],
            options={"require": ["sub", "exp"]}
        )

        user_id = int(payload["sub"])

    except (InvalidTokenError, ValueError):
        raise credentials_exception

    user = db.get(User, user_id)

    if user is None:
        raise credentials_exception

    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SEC_KEY, algorithm=ALG)
    return encoded_jwt

def authenticate_user(db: Annotated[Session, Depends(get_db)], email: str, password: str):
    user = get_user(db, email)
    if not user:
        return False
    if not verify_password(password, user.password):
        return False
    return user

@app.post('/register', status_code = status.HTTP_201_CREATED)
def create_user(user: UserRegister, db: Annotated[Session, Depends(get_db)]):
    user_email = user.email
    user_password = user.password
    right_email = select(User).where(User.email == user_email)
    result = db.scalar(right_email)
    if result is not None:
        raise HTTPException(status_code = 409, detail = "There is already an User with this email")
    hashed_pass = get_password_hash(user_password)
    new_user = User(name = user.name, email = user.email, password = hashed_pass)
    db.add(new_user)    
    db.commit()
    return {"message": "User created successfully"}


@app.post('/login', status_code = status.HTTP_200_OK)
def login_user(user: UserLogin, db: Annotated[Session, Depends(get_db)]):
    user_email = user.email
    user_password = user.password
    auth_user = authenticate_user(db, user_email, user_password)
    if auth_user is False:
        raise HTTPException(status_code = 401, detail = "Invalid Email or Password")
    access_token = create_access_token(data = {"sub": str(auth_user.id)}, expires_delta = timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES))
    return Token(access_token = access_token, token_type = "bearer")