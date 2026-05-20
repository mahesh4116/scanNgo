# Scan N Go — AI-Powered Self-Checkout Backend

> **Production-ready** backend for a smart self-checkout system — similar to Amazon Go, Blinkit, and Zepto.
> Built with **FastAPI + PostgreSQL + Redis + AWS S3** and powered by **Gemini AI**.

---

## 📐 Architecture

```
Android App (Kotlin)
        │
        ▼
  Nginx (Port 80)
        │
        ▼
  FastAPI (Port 8000)        Redis 7
   ├── JWT Auth           ← Cart Cache
   ├── Cart API           ← QR Token Cache
   ├── Orders + QR        ← AI Response Cache
   ├── AI Assistant       ← OTP Storage
   ├── Loyalty Points     ← Session Store
   ├── Fraud Detection
   └── Admin APIs
        │                      │
        ▼                      ▼
  PostgreSQL 16           AWS S3 (ap-south-1)
  (9 tables, indexed)     Product images
                          Store banners
                          Receipts
                          AI uploads
                          Profile photos
```

---

## 🗄️ Database Schema

| Table | Description |
|-------|-------------|
| `users` | Customer accounts with loyalty + wallet |
| `stores` | Store locations with GPS coordinates |
| `products` | Products with barcodes, GST, per-store inventory |
| `cart_items` | Persistent cart (user + store scoped) |
| `orders` | Orders with payment tracking |
| `order_items` | Snapshot of items at order time |
| `qr_tokens` | HMAC-SHA256 signed exit-pass tokens |
| `ai_chat_history` | AI assistant conversations by session |
| `fraud_events` | Suspicious activity log (0–100 risk score) |
| `loyalty_transactions` | Points earn/redeem/expire history |

**All tables use UUID primary keys, indexed foreign keys, and timestamptz timestamps.**

---

## 🚀 Quick Start

### Prerequisites
- Docker + Docker Compose
- Python 3.12+ (for local dev)

### 1. Clone & Configure

```bash
git clone https://github.com/your-org/scanngo.git
cd scanngo/backend
cp .env.example .env
# Edit .env with your secrets (JWT_SECRET_KEY, QR_SECRET_KEY, GEMINI_API_KEY, AWS credentials)
```

### 2. Start Services

```bash
# Production (API + PostgreSQL + Redis + Nginx)
docker compose up -d

# Development (includes pgAdmin at http://localhost:5050)
docker compose --profile dev up -d
```

### 3. Apply Migrations

```bash
# If running locally without Docker:
alembic upgrade head

# Migrations run automatically in Docker on startup
```

### 4. Seed Demo Data

```bash
# Creates 3 stores (Mumbai, Bengaluru, Delhi) + 26 products
docker compose exec api python scripts/seed_data.py

# Or locally:
DATABASE_URL_SYNC=postgresql://scanngo_user:strongpassword@localhost:5432/scanngo_db \
python scripts/seed_data.py
```

### 5. Create Admin User

```bash
docker compose exec api python scripts/create_admin.py
```

### 6. API Docs

| URL | Description |
|-----|-------------|
| http://localhost/docs | Swagger UI (interactive) |
| http://localhost/redoc | Redoc (clean reference) |
| http://localhost/health | Health check |
| http://localhost:5050 | pgAdmin (dev profile only) |

---

## 📁 Folder Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── deps.py              # JWT auth dependency
│   │   └── v1/
│   │       ├── auth.py          # Signup, login, token refresh
│   │       ├── users.py         # Profile, avatar, wallet
│   │       ├── stores.py        # Store listing, nearest store
│   │       ├── products.py      # Barcode scan, product listing
│   │       ├── cart.py          # Add/update/remove cart items
│   │       ├── orders.py        # Place order, history, QR validate
│   │       ├── ai.py            # Gemini AI chat, product analysis
│   │       ├── loyalty.py       # Points, history, cashback
│   │       ├── admin.py         # Product/store mgmt, fraud review
│   │       └── fraud.py         # Report events, risk score
│   ├── core/
│   │   ├── config.py            # Pydantic settings (reads .env)
│   │   ├── security.py          # JWT + bcrypt
│   │   ├── redis_client.py      # Redis helpers (cart, QR, OTP, AI cache)
│   │   └── s3_client.py         # AWS S3 upload/delete/presigned
│   ├── db/
│   │   ├── base.py              # DeclarativeBase (imports all models)
│   │   └── session.py           # Async engine + session factory
│   ├── models/
│   │   ├── user.py              # User model
│   │   ├── store.py             # Store model
│   │   ├── product.py           # Product model
│   │   ├── cart.py              # CartItem model
│   │   ├── order.py             # Order + OrderItem models
│   │   ├── qr_token.py          # QRToken model
│   │   └── ai_fraud_loyalty.py  # AiChatHistory, FraudEvent, LoyaltyTransaction
│   ├── repositories/
│   │   ├── user_repo.py         # User CRUD
│   │   ├── store_repo.py        # Store CRUD
│   │   ├── product_repo.py      # Product + barcode lookup
│   │   ├── cart_repo.py         # Cart CRUD + summary
│   │   ├── order_repo.py        # Order CRUD
│   │   ├── loyalty_repo.py      # LoyaltyTransaction + FraudEvent
│   │   ├── qr_repo.py           # QR token CRUD
│   │   └── ai_repo.py           # AI chat history CRUD
│   ├── schemas/
│   │   └── schemas.py           # All Pydantic request/response models
│   └── main.py                  # FastAPI app + router registration
├── alembic/
│   ├── env.py                   # Alembic env (wired to models)
│   └── versions/
│       └── 001_initial_schema.py # Full initial migration
├── scripts/
│   ├── seed_data.py             # Demo stores + products
│   └── create_admin.py          # Create admin user
├── schema.sql                   # Raw SQL schema (reference)
├── nginx.conf                   # Nginx reverse proxy config
├── Dockerfile                   # Multi-stage production image
├── docker-compose.yml           # Full stack (API + DB + Redis + Nginx)
├── requirements.txt             # Python dependencies
├── alembic.ini                  # Alembic configuration
└── .env.example                 # Environment variables template
```

---

## 🔌 API Reference

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/signup` | Register new user |
| POST | `/api/v1/auth/login` | Login → returns JWT tokens |
| POST | `/api/v1/auth/refresh` | Refresh access token |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/users/me` | Get profile |
| PUT | `/api/v1/users/me` | Update name/phone |
| POST | `/api/v1/users/me/avatar` | Upload profile photo |
| GET | `/api/v1/users/me/wallet` | Wallet + points balance |

### Stores
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/stores/` | All open stores |
| GET | `/api/v1/stores/nearest?lat=&lng=` | Nearest stores by GPS |
| GET | `/api/v1/stores/{store_id}` | Store details |

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/products/scan/{barcode}?store_id=` | **Barcode scan** (Redis-cached) |
| GET | `/api/v1/products/?store_id=&category=` | List products |
| GET | `/api/v1/products/{product_id}` | Product detail |

### Cart
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/cart/{store_id}` | Get cart with totals |
| POST | `/api/v1/cart/add` | Add item to cart |
| PUT | `/api/v1/cart/item/{item_id}` | Update quantity |
| DELETE | `/api/v1/cart/item/{item_id}` | Remove item |
| DELETE | `/api/v1/cart/clear/{store_id}` | Clear cart |

### Orders
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/orders/place` | Place order + generate QR |
| GET | `/api/v1/orders/history` | Order history |
| POST | `/api/v1/orders/qr/validate` | **Gate scanner QR validation** |

### AI Assistant
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/ai/chat` | Chat with Gemini AI |
| POST | `/api/v1/ai/analyze-product` | Identify product from image |
| GET | `/api/v1/ai/history` | Chat history |

### Loyalty
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/loyalty/points` | Current points + rupee value |
| GET | `/api/v1/loyalty/history` | Transaction history |

### Fraud Detection
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/fraud/report` | Report suspicious event |
| GET | `/api/v1/fraud/my-score` | Risk score (0–100) |
| GET | `/api/v1/fraud/my-events` | My fraud events |

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/admin/products` | Add product |
| POST | `/api/v1/admin/products/{id}/image` | Upload product image |
| PUT | `/api/v1/admin/products/{id}/stock` | Update stock |
| DELETE | `/api/v1/admin/products/{id}` | Deactivate product |
| POST | `/api/v1/admin/stores` | Add store |
| POST | `/api/v1/admin/stores/{id}/image` | Upload store image |
| PUT | `/api/v1/admin/stores/{id}/status` | Open/close store |
| GET | `/api/v1/admin/fraud-events` | List fraud events |
| PUT | `/api/v1/admin/fraud-events/{id}/resolve` | Resolve fraud event |
| GET | `/api/v1/admin/orders` | All orders |
| GET | `/api/v1/admin/dashboard/stats` | Stats summary |

---

## 🔐 Security Features

| Feature | Implementation |
|---------|---------------|
| Password hashing | bcrypt (passlib) |
| JWT auth | HS256 signed access + refresh tokens |
| QR signing | HMAC-SHA256 with server secret |
| One-time QR | Redis atomic check+delete |
| Rate limiting | slowapi (per-IP) |
| SQL injection | SQLAlchemy ORM (parameterised queries) |
| File validation | Content-type check before S3 upload |
| CORS | Configurable origins via `.env` |
| Security headers | X-Frame-Options, X-XSS-Protection via Nginx |

---

## ⚡ Performance

| Feature | Technique |
|---------|-----------|
| Barcode scan | Redis cache hit → sub-1ms; DB miss uses `idx_products_barcode` |
| Cart retrieval | Redis cache; DB fallback with composite index |
| Async DB | SQLAlchemy 2.0 async + asyncpg driver |
| Connection pool | 10 connections, 20 overflow, 1h recycle |
| QR validation | Redis atomic GET+DEL (no DB round-trip for fast-path) |
| AI responses | MD5-hashed message caching in Redis (1h TTL) |

---

## 🌱 Local Development

```bash
cd backend

# Create virtual environment
python -m venv venv && source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start only DB + Redis via Docker
docker compose up postgres redis -d

# Copy and edit env
cp .env.example .env

# Apply migrations
alembic upgrade head

# Seed demo data
python scripts/seed_data.py

# Run dev server (auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🛠️ Useful Commands

```bash
# Create a new migration after model changes
alembic revision --autogenerate -m "add_column_xyz"

# Apply all pending migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1

# View migration history
alembic history

# Check current DB revision
alembic current
```

---

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | ✅ | Async PostgreSQL URL (asyncpg) |
| `DATABASE_URL_SYNC` | ✅ | Sync PostgreSQL URL (psycopg2, for Alembic) |
| `JWT_SECRET_KEY` | ✅ | Min 32 chars random secret |
| `QR_SECRET_KEY` | ✅ | HMAC key for QR signing |
| `REDIS_URL` | ✅ | Redis connection URL |
| `AWS_ACCESS_KEY_ID` | ✅ (S3) | AWS credentials |
| `AWS_SECRET_ACCESS_KEY` | ✅ (S3) | AWS credentials |
| `AWS_S3_BUCKET` | ✅ (S3) | S3 bucket name |
| `GEMINI_API_KEY` | ✅ (AI) | Google Gemini API key |
| `APP_ENV` | ❌ | `development` / `production` |

---

## 📱 Android Integration

Base URL: `http://<your-server>/api/v1`

**Flow:**
1. Signup/Login → save `access_token` + `refresh_token`
2. All requests: `Authorization: Bearer <access_token>`
3. Scan barcode → `GET /products/scan/{barcode}?store_id=xxx`
4. Add to cart → `POST /cart/add`
5. Checkout → `POST /orders/place` → receive `qr_code`
6. Show QR → Gate scanner calls `POST /orders/qr/validate`

---

*Built with ❤️ for Scan N Go — India's smartest self-checkout experience.*