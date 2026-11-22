from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from ....db.session import get_db
from ....db import models
from ....schemas.users import UserCreate, UserLogin
from ....core.security import get_password_hash, verify_password, create_access_token

router = APIRouter()


@router.post("/auth/register")
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new user account."""
    existing = db.query(models.User).filter(models.User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user = models.User(
        email=user_in.email,
        password_hash=get_password_hash(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": user.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "plan": user.plan,
            "created_at": user.created_at.isoformat() if user.created_at else "",
        },
    }


@router.post("/auth/login")
def login(creds: UserLogin, db: Session = Depends(get_db)):
    """Authenticate and obtain JWT bearer token."""
    user = db.query(models.User).filter(models.User.email == creds.email).first()
    if not user or not verify_password(creds.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token({"sub": user.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "plan": user.plan,
            "created_at": user.created_at.isoformat() if user.created_at else "",
        },
    }
