from fastapi import Depends,FastAPI,HTTPException,status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import Base,engine,get_db,User
from auth import create_access_token,hash_password,verify_password,get_current_user


Base.metadata.create_all(bind=engine)


app = FastAPI()

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    
    
@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        name=user_in.name,
        email=user_in.email,
        password_hash=hash_password(user_in.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"id": new_user.id, "name": new_user.name, "email": new_user.email}


@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    # OAuth2PasswordRequestForm uses the field name 'username'
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    token = create_access_token(user_id=user.id)
    return {"access_token": token, "token_type": "bearer"}



@app.post('/seats/{seat_id}/book')
def book_seat(seat_id:int,db:Session=Depends(get_db),current_user : User = Depends(get_current_user)):
    result = db.execute(
        text("UPDATE seats SET user_id = :uid WHERE id = :sid AND user_id IS NULL"),
        {"uid": current_user.id, "sid": seat_id},
    )
    
    db.commit()
    
    if result.rowcount == 0:
        raise HTTPException(status_code=409, detail="Seat already booked")

    return {"message": f"Seat booked successfully by {current_user.name}"}

@app.post("/seats/{seat_id}/cancel")
def cancel_seat(
    seat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = db.execute(
        text("UPDATE seats SET user_id = NULL WHERE id = :sid AND user_id = :uid"),
        {"sid": seat_id, "uid": current_user.id},
    )
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=403,
            detail="Seat not booked by you or does not exist",
        )

    return {"message": "Booking cancelled successfully"}


@app.get("/events/{event_id}/seats")
def get_event_seats(event_id: int, db: Session = Depends(get_db)):
    rows = db.execute(
        text("""
            SELECT id, seat_number, (user_id IS NULL) AS is_available
            FROM seats
            WHERE event_id = :eid
            ORDER BY seat_number
        """),
        {"eid": event_id},
    ).mappings().all()

    return [
        {
            "id": row["id"],
            "seat_number": row["seat_number"],
            "is_available": row["is_available"],
        }
        for row in rows
    ]