from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.auth.service import AuthService
from modules.auth.schemas import LoginRequest, TokenResponse, RefreshRequest
from modules.users.schemas import UserCreate, UserOut
from modules.users.service import UserService
from core.responses import success_response, created_response, ApiResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", status_code=201, response_model=ApiResponse[UserOut])
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    user = await UserService(db).create_user(payload)

    return ApiResponse[UserOut](
            success=True,
            message="User registered successfully",
            data=UserOut.model_validate(user)
        )

@router.post("/login", response_model=ApiResponse[TokenResponse])
async def login(
    payload: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)
):
    result = await AuthService(db).login(
        email=payload.email,
        password=payload.password,
        device_info=request.headers.get("user-agent", "unknown"),
        ip=request.client.host,
    )
    return ApiResponse(
        success=True,
        data=TokenResponse.model_validate(result),
        message="Login successful"
    )


@router.post("/refresh", response_model=ApiResponse[RefreshRequest])
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    result = await AuthService(db).refresh_access_token(payload.refresh_token)
    return ApiResponse(
        success=True,
        data=RefreshRequest.model_validate(result),
        message="Token refreshed successfully"
    )


@router.post("/logout", response_model=ApiResponse)
async def logout(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    await AuthService(db).logout(payload.refresh_token)
    return ApiResponse(
        success=True,
        message="Logout successful"
    )


@router.get("/token/uid/{uid}", response_model=ApiResponse)
async def get_token_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    """Get refresh token info by uid"""
    result = await AuthService(db).get_token_by_uid(uid)
    return ApiResponse(
        success=True,
        data=result,
        message="Token retrieved successfully"
    )
