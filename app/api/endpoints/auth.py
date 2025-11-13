from app.core.database import get_db
from fastapi import APIRouter, HTTPException, security
from fastapi import APIRouter, Depends
from app.core.deps import get_current_user
from app.core.security import create_access_token
from app.models.user import User
from app.schemas.responses import ErrorDetail, StandardResponse
from app.schemas.user import UserCreate, UserLogin, UserResponse

from sqlalchemy.orm import Session

from app.services.auth import auth_service

router = APIRouter()


@router.post("/register", response_model=StandardResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):

    try:
        user = auth_service.register_user(user, db)

        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email,
                "username": user.username
            }
        )

        return StandardResponse(
            success=True,
            message="User registered successfully",
            data={
                "user": UserResponse.model_validate(user),
                "access_token": access_token,
            },
        )

    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code) , message=e.detail)],
        )
    except Exception as e:
        return StandardResponse(
            success=False,
            message="An error occurred",
            errors=[ErrorDetail(code="internal_server_error", message=str(e))],
        )

@router.post("/login", response_model=StandardResponse)
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
    try:

        user , access_token = auth_service.login_user(login_data, db)

        return StandardResponse(
            success=True,
            message="User logged in successfully",
            data={
                "user": UserResponse.model_validate(user),
                "access_token": access_token,
            },
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )
    except Exception as e:
        return StandardResponse(
            success=False,
            message="An error occurred",
            errors=[ErrorDetail(code="internal_server_error", message=str(e))],
        )

@router.get("/me" , response_model=StandardResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return StandardResponse(
        success=True,
        message="User information retrieved successfully",
        data={
            "user": UserResponse.model_validate(current_user),
        },
    )