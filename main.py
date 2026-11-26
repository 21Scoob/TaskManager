from fastapi import FastAPI, Depends
from models import User, Task, SessionLocal
from pydantic import BaseModel
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import select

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
        

@app.post('/register')
def create_user(user: UserRegister, db: Annotated[Session, Depends(get_db)]):
    user_email = user.email
    user_password = user.password
    right_email = select(User).where(User.email == user_email)
    return {
        "email": user_email,
        "password": user_password
    }
 