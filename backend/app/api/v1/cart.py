import json
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.cart import CartItem
from app.models.product import Product
from app.schemas.schemas import CartSummaryResponse, CartItemResponse, AddToCartRequest, UpdateCartRequest
from app.core.redis_client import cache_cart, get_cached_cart, invalidate_cart_cache

router = APIRouter(prefix="/cart", tags=["Cart"])


async def _build_summary(items: list[CartItem]) -> CartSummaryResponse:
    result_items = []
    subtotal = 0.0
    gst_total = 0.0
    for item in items:
        p = item.product
        result_items.append(CartItemResponse(
            id=item.id,
            product_id=item.product_id,
            product_name=p.product_name if p else "Unknown",
            product_image=p.product_image if p else None,
            quantity=item.quantity,
            unit_price=float(item.unit_price),
            total_price=float(item.total_price),
        ))
        subtotal += float(item.total_price)
        if p:
            gst_total += float(item.total_price) * float(p.gst_percentage) / 100

    discount = subtotal * 0.10
    return CartSummaryResponse(
        items=result_items,
        subtotal=round(subtotal, 2),
        gst_total=round(gst_total, 2),
        discount=round(discount, 2),
        final_total=round(subtotal + gst_total - discount, 2),
        item_count=sum(i.quantity for i in items),
    )


@router.get("/{store_id}", response_model=CartSummaryResponse)
async def get_cart(
    store_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(CartItem).where(
            CartItem.user_id == current_user.id,
            CartItem.store_id == uuid.UUID(store_id),
        )
    )
    items = result.scalars().all()
    # Load products (eager-ish)
    for item in items:
        await db.refresh(item, ["product"])
    return await _build_summary(items)


@router.post("/add", response_model=CartSummaryResponse)
async def add_to_cart(
    payload: AddToCartRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Get product price
    res = await db.execute(select(Product).where(Product.id == payload.product_id))
    product = res.scalar_one_or_none()
    if not product or not product.is_active:
        raise HTTPException(status_code=404, detail="Product not found or inactive")
    if product.stock_quantity < payload.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    # Check if already in cart
    res2 = await db.execute(
        select(CartItem).where(
            CartItem.user_id == current_user.id,
            CartItem.product_id == payload.product_id,
            CartItem.store_id == payload.store_id,
        )
    )
    existing = res2.scalar_one_or_none()
    if existing:
        existing.quantity += payload.quantity
        existing.total_price = existing.unit_price * existing.quantity
    else:
        cart_item = CartItem(
            id=uuid.uuid4(),
            user_id=current_user.id,
            product_id=payload.product_id,
            store_id=payload.store_id,
            quantity=payload.quantity,
            unit_price=product.price,
            total_price=product.price * payload.quantity,
        )
        db.add(cart_item)
    await db.flush()
    await invalidate_cart_cache(str(current_user.id), str(payload.store_id))

    # Return updated cart
    return await get_cart(str(payload.store_id), db, current_user)


@router.put("/item/{item_id}", response_model=CartSummaryResponse)
async def update_cart_item(
    item_id: str,
    payload: UpdateCartRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    res = await db.execute(
        select(CartItem).where(CartItem.id == uuid.UUID(item_id), CartItem.user_id == current_user.id)
    )
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    if payload.quantity == 0:
        await db.delete(item)
    else:
        item.quantity = payload.quantity
        item.total_price = item.unit_price * payload.quantity
    await db.flush()
    await invalidate_cart_cache(str(current_user.id), str(item.store_id))
    return await get_cart(str(item.store_id), db, current_user)


@router.delete("/item/{item_id}")
async def remove_cart_item(
    item_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    res = await db.execute(
        select(CartItem).where(CartItem.id == uuid.UUID(item_id), CartItem.user_id == current_user.id)
    )
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    store_id = str(item.store_id)
    await db.delete(item)
    await db.flush()
    await invalidate_cart_cache(str(current_user.id), store_id)
    return {"message": "Item removed"}


@router.delete("/clear/{store_id}")
async def clear_cart(
    store_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await db.execute(
        delete(CartItem).where(
            CartItem.user_id == current_user.id,
            CartItem.store_id == uuid.UUID(store_id),
        )
    )
    await invalidate_cart_cache(str(current_user.id), store_id)
    return {"message": "Cart cleared"}
