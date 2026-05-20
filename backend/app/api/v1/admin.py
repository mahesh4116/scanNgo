"""
Admin API — restricted to internal/admin use.
Provides product management, store management, order oversight, and fraud review.

Security note: In production, protect these routes with an admin role check.
Currently uses the same JWT auth — add role-based access control (RBAC) before deploying.
"""
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.store import Store
from app.models.product import Product
from app.models.order import Order, OrderItem
from app.models.ai_fraud_loyalty import FraudEvent
from app.schemas.schemas import (
    ProductCreateRequest, StoreCreateRequest,
    ProductResponse, StoreResponse, FraudEventResponse,
)
from app.core.s3_client import upload_product_image, upload_store_banner

router = APIRouter(prefix="/admin", tags=["Admin"])


# ── Guard helper ──────────────────────────────────────────────────────────────
# TODO: Replace with actual role check when RBAC is added
async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Placeholder admin guard — currently allows any verified user."""
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required. Please verify your account.",
        )
    return current_user


# ── Product Management ────────────────────────────────────────────────────────
@router.post("/products", response_model=ProductResponse, status_code=201)
async def add_product(
    payload: ProductCreateRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Add a new product to a store's inventory."""
    # Verify store exists
    store_res = await db.execute(select(Store).where(Store.id == payload.store_id))
    if not store_res.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Store not found")

    # Prevent duplicate barcode in same store
    dup = await db.execute(
        select(Product).where(
            Product.barcode == payload.barcode,
            Product.store_id == payload.store_id,
        )
    )
    if dup.scalar_one_or_none():
        raise HTTPException(
            status_code=409,
            detail=f"Product with barcode '{payload.barcode}' already exists in this store",
        )

    product = Product(
        id=uuid.uuid4(),
        barcode=payload.barcode,
        product_name=payload.product_name,
        category=payload.category,
        brand=payload.brand,
        description=payload.description,
        price=payload.price,
        mrp=payload.mrp,
        stock_quantity=payload.stock_quantity,
        gst_percentage=payload.gst_percentage,
        store_id=payload.store_id,
        is_active=True,
    )
    db.add(product)
    await db.flush()
    return product


@router.post("/products/{product_id}/image", response_model=ProductResponse)
async def upload_product_image_endpoint(
    product_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Upload and attach an image to a product (stores URL in DB, file in S3)."""
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(status_code=400, detail="Only JPEG/PNG/WEBP images accepted")

    result = await db.execute(select(Product).where(Product.id == uuid.UUID(product_id)))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    contents = await file.read()
    url = upload_product_image(contents)
    product.product_image = url
    await db.flush()
    return product


@router.put("/products/{product_id}/stock")
async def update_stock(
    product_id: str,
    quantity: int = Query(..., ge=0),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Update product stock quantity (restock / adjustment)."""
    result = await db.execute(select(Product).where(Product.id == uuid.UUID(product_id)))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.stock_quantity = quantity
    await db.flush()
    return {"product_id": product_id, "new_stock": quantity}


@router.delete("/products/{product_id}")
async def deactivate_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Soft-delete a product (sets is_active=False, preserves order history)."""
    result = await db.execute(select(Product).where(Product.id == uuid.UUID(product_id)))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.is_active = False
    await db.flush()
    return {"message": "Product deactivated", "product_id": product_id}


# ── Store Management ──────────────────────────────────────────────────────────
@router.post("/stores", response_model=StoreResponse, status_code=201)
async def add_store(
    payload: StoreCreateRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Create a new store location."""
    from datetime import time
    store = Store(
        id=uuid.uuid4(),
        store_name=payload.store_name,
        address=payload.address,
        city=payload.city,
        pincode=payload.pincode,
        latitude=payload.latitude,
        longitude=payload.longitude,
        opening_time=time.fromisoformat(payload.opening_time),
        closing_time=time.fromisoformat(payload.closing_time),
        phone=payload.phone,
        status="open",
    )
    db.add(store)
    await db.flush()
    return StoreResponse(
        id=store.id,
        store_name=store.store_name,
        address=store.address,
        city=store.city,
        latitude=float(store.latitude),
        longitude=float(store.longitude),
        opening_time=str(store.opening_time),
        closing_time=str(store.closing_time),
        store_image=store.store_image,
        status=store.status,
    )


@router.post("/stores/{store_id}/image", response_model=StoreResponse)
async def upload_store_image(
    store_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Upload a banner/image for a store."""
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(status_code=400, detail="Only JPEG/PNG/WEBP images accepted")

    result = await db.execute(select(Store).where(Store.id == uuid.UUID(store_id)))
    store = result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")

    contents = await file.read()
    url = upload_store_banner(contents)
    store.store_image = url
    await db.flush()
    return StoreResponse(
        id=store.id,
        store_name=store.store_name,
        address=store.address,
        city=store.city,
        latitude=float(store.latitude),
        longitude=float(store.longitude),
        opening_time=str(store.opening_time),
        closing_time=str(store.closing_time),
        store_image=store.store_image,
        status=store.status,
    )


@router.put("/stores/{store_id}/status")
async def update_store_status(
    store_id: str,
    store_status: str = Query(..., pattern="^(open|closed|maintenance)$"),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Open, close, or set maintenance mode for a store."""
    result = await db.execute(select(Store).where(Store.id == uuid.UUID(store_id)))
    store = result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    store.status = store_status
    await db.flush()
    return {"store_id": store_id, "status": store_status}


# ── Fraud Event Management ────────────────────────────────────────────────────
@router.get("/fraud-events", response_model=list[FraudEventResponse])
async def list_fraud_events(
    resolved: bool | None = Query(None),
    event_type: str | None = Query(None),
    min_risk: int = Query(0, ge=0, le=100),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """List fraud events with optional filters."""
    query = select(FraudEvent).where(FraudEvent.risk_score >= min_risk)
    if resolved is not None:
        query = query.where(FraudEvent.resolved == resolved)
    if event_type:
        query = query.where(FraudEvent.event_type == event_type)
    query = query.order_by(FraudEvent.created_at.desc()).limit(limit)
    result = await db.execute(query)
    return [
        FraudEventResponse(
            id=e.id,
            user_id=e.user_id,
            event_type=e.event_type,
            risk_score=e.risk_score,
            activity_log=e.activity_log,
            ip_address=e.ip_address,
            device_id=e.device_id,
            resolved=e.resolved,
            created_at=e.created_at,
        )
        for e in result.scalars().all()
    ]


@router.put("/fraud-events/{event_id}/resolve")
async def resolve_fraud_event(
    event_id: str,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Mark a fraud event as reviewed and resolved."""
    result = await db.execute(
        select(FraudEvent).where(FraudEvent.id == uuid.UUID(event_id))
    )
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Fraud event not found")
    event.resolved = True
    await db.flush()
    return {"message": "Fraud event resolved", "event_id": event_id}


# ── Order Oversight ───────────────────────────────────────────────────────────
@router.get("/orders")
async def list_all_orders(
    store_id: str | None = Query(None),
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """List all orders across all stores (admin view)."""
    query = select(Order)
    if store_id:
        query = query.where(Order.store_id == uuid.UUID(store_id))
    if status:
        query = query.where(Order.order_status == status)
    offset = (page - 1) * limit
    query = query.order_by(Order.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    orders = result.scalars().all()
    return [
        {
            "id": str(o.id),
            "order_number": o.order_number,
            "user_id": str(o.user_id),
            "store_id": str(o.store_id),
            "order_total": float(o.order_total),
            "payment_status": o.payment_status,
            "order_status": o.order_status,
            "created_at": o.created_at,
        }
        for o in orders
    ]


# ── Dashboard Stats ───────────────────────────────────────────────────────────
@router.get("/dashboard/stats")
async def dashboard_stats(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Quick stats for admin dashboard."""
    from app.models.user import User as UserModel
    from sqlalchemy import text

    total_users = (await db.execute(
        select(func.count(UserModel.id))
    )).scalar()

    total_orders = (await db.execute(
        select(func.count(Order.id))
    )).scalar()

    total_revenue = (await db.execute(
        select(func.sum(Order.order_total)).where(Order.payment_status == "paid")
    )).scalar() or 0.0

    open_fraud = (await db.execute(
        select(func.count(FraudEvent.id)).where(FraudEvent.resolved == False)  # noqa: E712
    )).scalar()

    total_stores = (await db.execute(
        select(func.count(Store.id))
    )).scalar()

    return {
        "total_users": total_users,
        "total_orders": total_orders,
        "total_revenue_inr": round(float(total_revenue), 2),
        "open_fraud_events": open_fraud,
        "total_stores": total_stores,
    }
