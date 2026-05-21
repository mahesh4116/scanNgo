from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
from app.models.user import User
from app.models.store import Store
from app.schemas.schemas import SignupRequest, LoginRequest, TokenResponse, RefreshRequest
import uuid
from datetime import time

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(payload: SignupRequest, db: AsyncSession = Depends(get_db)):
    # 1. Resolve email
    email = payload.email or f"{payload.phone}@scanngo.com"

    # 2. Check duplicate email or phone
    result = await db.execute(
        select(User).where((User.email == email) | (User.phone == payload.phone))
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Mobile number or email already registered")

    # 3. Handle Store Owner specific validation
    if payload.role == "store_owner":
        if not all([payload.store_name, payload.address, payload.city, payload.pincode]):
            raise HTTPException(
                status_code=400,
                detail="Store name, address, city, and pincode are required for Store Owners."
            )

    # 4. Create User
    user = User(
        id=uuid.uuid4(),
        full_name=payload.full_name,
        email=email,
        phone=payload.phone,
        password_hash=get_password_hash(payload.password),
        role=payload.role,
        is_verified=True if payload.role == "store_owner" else False, # auto verify store owners for dev
    )
    db.add(user)
    await db.flush()

    # 5. Create Store if Store Owner
    if payload.role == "store_owner":
        store = Store(
            id=uuid.uuid4(),
            store_name=payload.store_name,
            address=payload.address,
            city=payload.city,
            pincode=payload.pincode,
            latitude=12.9349,  # Default Mock location (Koramangala, Bengaluru)
            longitude=77.6177,
            opening_time=time(9, 0),
            closing_time=time(22, 0),
            status="open",
            owner_id=user.id,
        )
        db.add(store)
        await db.flush()

    await db.commit()

    return TokenResponse(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
        user_id=str(user.id),
        full_name=user.full_name,
        role=user.role,
    )


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    # Lookup by phone (or email for backwards compatibility)
    result = await db.execute(
        select(User).where((User.phone == payload.phone) | (User.email == payload.phone))
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid mobile number or password")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")

    return TokenResponse(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
        user_id=str(user.id),
        full_name=user.full_name,
        role=user.role,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    token_data = decode_token(payload.refresh_token)
    if not token_data or token_data.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    result = await db.execute(select(User).where(User.id == uuid.UUID(token_data["sub"])))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return TokenResponse(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
        user_id=str(user.id),
        full_name=user.full_name,
        role=user.role,
    )
