from fastapi import HTTPException
from app.core.security import create_access_token, get_password_hash, verify_password
from app.schemas.user import UserCreate, UserLogin
from app.models.user import User
from sqlalchemy.orm import Session

class AuthService:
    
    def register_user(self, user: UserCreate, db: Session) -> User:

        existing_user = db.query(User).filter(User.email == user.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")

        existing_username = db.query(User).filter(User.username == user.username).first()
        if existing_username:
            raise HTTPException(status_code=400, detail="Username already taken")
        
        hashed_password = get_password_hash(user.password)
        new_user = User(email=user.email, username=user.username, password=hashed_password)

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    def login_user(self, login_data:UserLogin, db: Session) -> tuple[User, str]:
        user = db.query(User).filter(User.email == login_data.email).first()

        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        if not verify_password(login_data.password, user.password):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email,
                "username": user.username
            }
        )

        return user, access_token

auth_service = AuthService()   