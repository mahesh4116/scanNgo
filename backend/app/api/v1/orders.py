import uuid
import hmac
import hashlib
import json
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.cart import CartItem
from app.models.product import Product
from app.models.order import Order, OrderItem
from app.models.qr_token import QRToken
from app.models.ai_fraud_loyalty import LoyaltyTransaction
from app.schemas.schemas import PlaceOrderRequest, OrderResponse, QRValidateRequest, QRValidateResponse, OrderItemResponse
from app.core.config import settings
from app.core.redis_client import store_qr_token, validate_and_consume_qr

router = APIRouter(prefix="/orders", tags=["Orders"])


def _generate_order_number() -> str:
    import random, string
    suffix = "".join(random.choices(string.digits, k=6))
    return f"SNG-{suffix}"


def _sign_qr_token(order_id: str, user_id: str, amount: float) -> str:
    """HMAC-SHA256 signed token — tamper-proof."""
    payload = f"{order_id}:{user_id}:{amount}:{uuid.uuid4().hex}"
    sig = hmac.new(settings.QR_SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def _verify_qr_signature(token: str) -> bool:
    try:
        parts = token.rsplit(".", 1)
        if len(parts) != 2:
            return False
        payload, sig = parts
        expected = hmac.new(settings.QR_SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(sig, expected)
    except Exception:
        return False


@router.post("/place", response_model=OrderResponse)
async def place_order(
    payload: PlaceOrderRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Fetch cart
    cart_result = await db.execute(
        select(CartItem).where(
            CartItem.user_id == current_user.id,
            CartItem.store_id == payload.store_id,
        )
    )
    cart_items = cart_result.scalars().all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # 2. Validate loyalty points redeem
    if payload.loyalty_points_to_redeem > current_user.loyalty_points:
        raise HTTPException(status_code=400, detail="Insufficient loyalty points")

    # 3. Calculate totals
    subtotal = 0.0
    gst_total = 0.0
    order_items_data = []
    for ci in cart_items:
        prod_res = await db.execute(select(Product).where(Product.id == ci.product_id))
        product = prod_res.scalar_one_or_none()
        if not product:
            raise HTTPException(status_code=400, detail=f"Product {ci.product_id} not found")
        if product.stock_quantity < ci.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for '{product.product_name}'. Available: {product.stock_quantity}, requested: {ci.quantity}"
            )
        # Decrement stock
        product.stock_quantity -= ci.quantity
        
        line = float(ci.unit_price) * ci.quantity
        gst = line * float(product.gst_percentage) / 100
        subtotal += line
        gst_total += gst
        order_items_data.append({
            "product": product,
            "quantity": ci.quantity,
            "unit_price": float(ci.unit_price),
            "line_total": round(line, 2),
        })

    discount = subtotal * 0.10
    points_discount = payload.loyalty_points_to_redeem * 0.25  # 1 point = ₹0.25
    final_total = round(subtotal + gst_total - discount - points_discount, 2)

    # 4. Create Order
    order = Order(
        id=uuid.uuid4(),
        user_id=current_user.id,
        store_id=payload.store_id,
        order_number=_generate_order_number(),
        subtotal=round(subtotal, 2),
        gst_amount=round(gst_total, 2),
        discount_amount=round(discount + points_discount, 2),
        order_total=final_total,
        payment_status="paid",
        payment_method=payload.payment_method,
        payment_reference=payload.payment_reference,
        order_status="active",
        loyalty_points_earned=int(final_total // 10),   # 1 point per ₹10
        loyalty_points_redeemed=payload.loyalty_points_to_redeem,
    )
    db.add(order)
    await db.flush()

    # 5. Create OrderItems
    for oid in order_items_data:
        oi = OrderItem(
            id=uuid.uuid4(),
            order_id=order.id,
            product_id=oid["product"].id,
            product_name=oid["product"].product_name,
            barcode=oid["product"].barcode,
            quantity=oid["quantity"],
            unit_price=oid["unit_price"],
            gst_percentage=float(oid["product"].gst_percentage),
            line_total=oid["line_total"],
        )
        db.add(oi)

    # 6. Generate signed QR token
    qr_token = _sign_qr_token(str(order.id), str(current_user.id), final_total)
    expires_at = datetime.utcnow() + timedelta(seconds=settings.QR_EXPIRY_SECONDS)
    qr_record = QRToken(
        id=uuid.uuid4(),
        order_id=order.id,
        token_hash=qr_token,
        expires_at=expires_at,
    )
    db.add(qr_record)
    order.qr_code = qr_token

    # 7. Cache QR in Redis (one-time, auto-expires)
    await store_qr_token(qr_token, str(order.id), ttl=settings.QR_EXPIRY_SECONDS)

    # 8. Update Loyalty Points
    current_user.loyalty_points += order.loyalty_points_earned - payload.loyalty_points_to_redeem
    if order.loyalty_points_earned > 0:
        db.add(LoyaltyTransaction(
            id=uuid.uuid4(),
            user_id=current_user.id,
            order_id=order.id,
            transaction_type="earn",
            points=order.loyalty_points_earned,
            balance_after=current_user.loyalty_points,
            description=f"Earned from order {order.order_number}",
        ))

    # 9. Clear Cart
    await db.execute(
        delete(CartItem).where(
            CartItem.user_id == current_user.id,
            CartItem.store_id == payload.store_id,
        )
    )

    await db.flush()
    # Load items
    items_result = await db.execute(select(OrderItem).where(OrderItem.order_id == order.id))
    items = items_result.scalars().all()

    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        store_id=order.store_id,
        subtotal=float(order.subtotal),
        gst_amount=float(order.gst_amount),
        discount_amount=float(order.discount_amount),
        order_total=float(order.order_total),
        payment_status=order.payment_status,
        payment_method=order.payment_method,
        order_status=order.order_status,
        qr_code=order.qr_code,
        items=[
            OrderItemResponse(
                product_name=item.product_name,
                barcode=item.barcode,
                quantity=item.quantity,
                unit_price=float(item.unit_price),
                line_total=float(item.line_total)
            ) for item in items
        ],
        loyalty_points_earned=order.loyalty_points_earned,
        created_at=order.created_at,
    )


@router.get("/history", response_model=list[OrderResponse])
async def order_history(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    offset = (page - 1) * limit
    result = await db.execute(
        select(Order)
        .where(Order.user_id == current_user.id)
        .options(selectinload(Order.items))
        .order_by(Order.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    orders = result.scalars().all()
    return [
        OrderResponse(
            id=o.id, order_number=o.order_number, store_id=o.store_id,
            subtotal=float(o.subtotal), gst_amount=float(o.gst_amount),
            discount_amount=float(o.discount_amount), order_total=float(o.order_total),
            payment_status=o.payment_status, payment_method=o.payment_method,
            order_status=o.order_status, qr_code=o.qr_code,
            items=[
                OrderItemResponse(
                    product_name=item.product_name,
                    barcode=item.barcode,
                    quantity=item.quantity,
                    unit_price=float(item.unit_price),
                    line_total=float(item.line_total)
                ) for item in o.items
            ],
            loyalty_points_earned=o.loyalty_points_earned, created_at=o.created_at,
        )
        for o in orders
    ]


@router.post("/qr/validate", response_model=QRValidateResponse)
async def validate_qr(
    payload: QRValidateRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Gate scanner calls this endpoint.
    1. Verify HMAC signature (tamper check)
    2. Atomic Redis check+delete (one-time use)
    3. Mark QRToken as used in DB
    4. Mark order as completed
    """
    # 1. Signature check
    if not _verify_qr_signature(payload.token):
        return QRValidateResponse(valid=False, order_id=None, message="Invalid QR signature")

    # 2. Redis atomic consume
    order_id = await validate_and_consume_qr(payload.token)
    if not order_id:
        return QRValidateResponse(valid=False, order_id=None, message="QR expired or already used")

    # 3. Mark QR as used in DB
    qr_res = await db.execute(select(QRToken).where(QRToken.token_hash == payload.token))
    qr_record = qr_res.scalar_one_or_none()
    if qr_record:
        qr_record.is_used = True
        qr_record.used_at = datetime.utcnow()
        qr_record.scanned_by = payload.gate_device_id

    # 4. Complete order
    order_res = await db.execute(select(Order).where(Order.id == uuid.UUID(order_id)))
    order = order_res.scalar_one_or_none()
    if order:
        order.order_status = "completed"
        order.completed_at = datetime.utcnow()

    await db.flush()
    return QRValidateResponse(valid=True, order_id=order_id, message="Exit authorized. Have a great day! 🛒")
