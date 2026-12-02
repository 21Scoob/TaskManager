from fastapi import FastAPI, Depends, HTTPException, status
from models import User, Task, SessionLocal
from pydantic import BaseModel
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import select
from pwdlib import PasswordHash
import os
from dotenv import load_dotenv

load_dotenv()

SEC_KEY = os.getenv('SECRET_KEY')
ALG = os.getenv('ALGORITHM')

app = FastAPI()

class UserRegister(BaseModel):
    name: str
    email: str
    password: str
    
async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

password_hash = PasswordHash.recommended()

def verify_password(password: UserRegister, hashed_password):
    return password_hash.verify(password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)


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
        