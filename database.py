from sqlalchemy import (
    Column,ForeignKey,
    Integer,UniqueConstraint,
    String,create_engine
)
from sqlalchemy.orm import declarative_base,sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

engine = create_engine(os.getenv('DATABASE_URL'))
SessionLocal = sessionmaker(autoflush=False,autocommit=False,bind=engine)

Base = declarative_base()

class User(Base):
    
    __tablename__ = 'users'
    
    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False)
    email = Column(String,unique=True,nullable=False)
    password_hash = Column(String,nullable=False)
    
    
class Event(Base):
    
    __tablename__ = 'events'
    
    id = Column(Integer,primary_key=True,index=True)
    title = Column(String,nullable=False)
    
class Seat(Base):
    
    __tablename__ = 'seats'
    
    id = Column(Integer,primary_key=True,index=True)
    event_id = Column(Integer,ForeignKey('events.id'),nullable=False)
    seat_number = Column(String,nullable=False)
    user_id = Column(Integer,ForeignKey('users.id'),nullable=True)
    
    __table_args__ = (
        UniqueConstraint('event_id','seat_number',name = 'uq_event_seat'),
    )
    
    
def get_db():
    db = SessionLocal()
    
    try:
        yield db
    finally:
        db.close()
    