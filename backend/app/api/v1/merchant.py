import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.store import Store
from app.models.product import Product
from app.schemas.schemas import StoreResponse, ProductResponse, ProductCreateRequest

router = APIRouter(prefix="/merchant", tags=["Merchant"])


async def require_merchant(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "store_owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Merchant credentials required.",
        )
    return current_user


@router.get("/store", response_model=StoreResponse)
async def get_merchant_store(
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found for this merchant.")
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


@router.get("/products", response_model=list[ProductResponse])
async def get_merchant_products(
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Get store first
    store_result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = store_result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found for this merchant.")

    # Get products
    prod_result = await db.execute(
        select(Product).where(Product.store_id == store.id, Product.is_active == True)
    )
    return prod_result.scalars().all()


@router.post("/products", response_model=ProductResponse, status_code=201)
async def add_merchant_product(
    payload: ProductCreateRequest,
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Get store
    store_result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = store_result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found for this merchant.")

    # Check duplicate barcode in this store
    dup = await db.execute(
        select(Product).where(
            Product.barcode == payload.barcode,
            Product.store_id == store.id,
        )
    )
    if dup.scalar_one_or_none():
        raise HTTPException(
            status_code=409,
            detail=f"Product with barcode '{payload.barcode}' already exists in your store.",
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
        store_id=store.id,
        is_active=True,
    )
    db.add(product)
    await db.flush()
    await db.commit()
    return product


@router.put("/products/{product_id}/stock")
async def update_merchant_stock(
    product_id: str,
    quantity: int = Query(..., ge=0),
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Get store
    store_result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = store_result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found.")

    result = await db.execute(
        select(Product).where(Product.id == uuid.UUID(product_id), Product.store_id == store.id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found in your store.")

    product.stock_quantity = quantity
    await db.flush()
    await db.commit()
    return {"product_id": product_id, "new_stock": quantity}


@router.delete("/products/{product_id}")
async def delete_merchant_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Get store
    store_result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = store_result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found.")

    result = await db.execute(
        select(Product).where(Product.id == uuid.UUID(product_id), Product.store_id == store.id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found in your store.")

    product.is_active = False
    await db.flush()
    await db.commit()
    return {"message": "Product deleted successfully.", "product_id": product_id}
