from fastapi import APIRouter

from app.auth.schemas import (
    LoginRequest,
    TokenResponse
)

from app.auth.services import AuthService


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(data: LoginRequest):

    token = AuthService.login(
        data.user_id,
        data.password
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


from fastapi import Depends
from app.auth.schemas import ChangePasswordRequest
from app.auth.dependencies import get_current_user

@router.post("/change-password")
def change_password(
    data: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user)
):
    return AuthService.change_password(
        user_id=current_user["user_id"],
        role=current_user["role"],
        current_password=data.current_password,
        new_password=data.new_password
    )