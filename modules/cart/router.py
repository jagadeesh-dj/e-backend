from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.cart.service import CartService
from modules.cart.schemas import CartItemCreate, CartItemUpdate, CartSummaryOut
from dependencies import get_current_user
from core.responses import success_response, created_response, deleted_response

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.get("/")
async def get_cart(
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = request.cookies.get("cart_session_id")
    user_id = current_user.id if current_user else None
    
    cart = await CartService(db).get_cart_summary(user_id, session_id)
    return success_response(
        data=cart.model_dump() if hasattr(cart, 'model_dump') else dict(cart),
        message="Cart retrieved successfully"
    )


@router.post("/items", status_code=201)
async def add_to_cart(
    item: CartItemCreate,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = request.cookies.get("cart_session_id")
    user_id = current_user.id if current_user else None

    result = await CartService(db).add_item(
        user_id=user_id,
        session_id=session_id,
        product_id=item.product_id,
        product_uid=item.product_uid,
        quantity=item.quantity,
        variant_id=item.variant_id,
        variant_uid=item.variant_uid,
        customization=item.customization,
    )
    return created_response(
        data=result.model_dump() if hasattr(result, 'model_dump') else dict(result),
        message="Item added to cart successfully"
    )


@router.put("/items/{item_id}")
async def update_cart_item(
    item_id: int,
    item: CartItemUpdate,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = request.cookies.get("cart_session_id")
    user_id = current_user.id if current_user else None

    result = await CartService(db).update_item_quantity(
        user_id=user_id,
        session_id=session_id,
        item_id=item_id,
        quantity=item.quantity
    )
    return success_response(
        data=result.model_dump() if hasattr(result, 'model_dump') else dict(result),
        message="Cart item updated successfully"
    )


@router.put("/items/uid/{item_uid}")
async def update_cart_item_by_uid(
    item_uid: str,
    item: CartItemUpdate,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = request.cookies.get("cart_session_id")
    user_id = current_user.id if current_user else None

    result = await CartService(db).update_item_quantity(
        user_id=user_id,
        session_id=session_id,
        item_uid=item_uid,
        quantity=item.quantity
    )
    return success_response(
        data=result.model_dump() if hasattr(result, 'model_dump') else dict(result),
        message="Cart item updated successfully"
    )


@router.delete("/items/{item_id}", status_code=204)
async def remove_from_cart(
    item_id: int,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = request.cookies.get("cart_session_id")
    user_id = current_user.id if current_user else None

    await CartService(db).remove_item(
        user_id=user_id,
        session_id=session_id,
        item_id=item_id
    )
    return deleted_response(message="Item removed from cart successfully")


@router.delete("/items/uid/{item_uid}", status_code=204)
async def remove_from_cart_by_uid(
    item_uid: str,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = request.cookies.get("cart_session_id")
    user_id = current_user.id if current_user else None

    await CartService(db).remove_item_by_uid(
        user_id=user_id,
        session_id=session_id,
        item_uid=item_uid
    )
    return deleted_response(message="Item removed from cart successfully")


@router.delete("/clear", status_code=204)
async def clear_cart(
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = request.cookies.get("cart_session_id")
    user_id = current_user.id if current_user else None
    
    await CartService(db).clear_cart(user_id, session_id)
    return deleted_response(message="Cart cleared successfully")
