from sqlalchemy import ForeignKey
from sqlalchemy import String, Integer
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import create_engine

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'user_table'
    id: Mapped[int] = mapped_column(primary_key = True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique = True, nullable = False)
    password: Mapped[str] = mapped_column(nullable = False)
    tasks: Mapped[list["Task"]] = relationship(back_populates = "user")
    
class Task(Base):
    __tablename__ = 'task_table'
    id: Mapped[int] = mapped_column(primary_key = True)
    title: Mapped[str]  
    description: Mapped[str] = mapped_column()
    status: Mapped[str] = mapped_column(String(30))
    user: Mapped["User"] = relationship(back_populates = "tasks")    
    user_id: Mapped[int] = mapped_column(ForeignKey("user_table.id"))
    

engine = create_engine("sqlite:///database.db")
SessionLocal = sessionmaker(engine)
Base.metadata.create_all(engine)


