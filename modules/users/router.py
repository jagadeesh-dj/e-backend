from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.users.service import UserService
from modules.users.schemas import UserOut, UserUpdate, AddressCreate, AddressUpdate, AddressOut
from dependencies import get_current_user
from core.responses import success_response, ApiResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/uid/{uid}", response_model=ApiResponse[UserOut])
async def get_user_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    user = await UserService(db).get_by_uid(uid)
    return ApiResponse(
        success=True,
        data=UserOut.model_validate(user),
        message="User retrieved successfully"
    )


@router.get("/me", response_model=ApiResponse[UserOut])
async def get_current_user_profile(current_user=Depends(get_current_user)):

    return ApiResponse(
        success=True,
        data=UserOut.model_validate(current_user),
        message="User profile retrieved successfully"
    )


@router.put("/me", response_model=ApiResponse[UserOut])
async def update_current_user_profile(
    payload: UserUpdate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user = UserService(db)
    result = await user.update_user(user_id=current_user.id, payload=payload)

    return ApiResponse(
        success=True,
        data=UserOut.model_validate(result),
        message="User profile updated successfully"
    )
  

@router.post("/me/addresses", response_model=ApiResponse[AddressOut])
async def create_address(
    data: AddressCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = UserService(db)
    result = await svc.create_address(current_user.id, data)
    return ApiResponse(
            success=True,
            data=AddressOut.model_validate(result),
            message="User address created successfully"
        )


@router.get("/me/addresses", response_model=ApiResponse[list[AddressOut]])
async def get_addresses(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = UserService(db)
    result = await svc.get_addresses(current_user.id)

    # if not result:
    #     raise HTTPException(status_code=404, detail="Address not found")

    return ApiResponse(
            success=True,
            data=result,
            message="User address retrieved successfully"
        )
    

@router.get("/me/addresses/{uid}", response_model=ApiResponse[AddressOut])
async def get_address(
    uid: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = UserService(db)
    result = await svc.get_address(current_user.id, uid)
    return ApiResponse(
                success=True,
                data=AddressOut.model_validate(result),
                message="User address retrieved successfully"
            )
    

@router.put("/me/addresses/{uid}", response_model=ApiResponse[AddressOut])
async def update_address(
    uid: str,
    data: AddressUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = UserService(db)
    result = await svc.update_address(current_user.id, uid, data)
    return ApiResponse(
                success=True,
                data=AddressOut.model_validate(result),
                message="Address updated successfully"          
                )


@router.delete("/me/addresses/{uid}")
async def delete_address(
    uid: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = UserService(db)
    await svc.delete_address(current_user.id, uid)
    return success_response(
                data=None,
                message="Address deleted successfully"
    )
