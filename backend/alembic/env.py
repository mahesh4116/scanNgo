"""
Alembic env.py — wired to SQLAlchemy models with async support.
Supports both offline (SQL script output) and online (live DB) modes.
"""
import os
from logging.config import fileConfig

from sqlalchemy import pool, create_engine
from sqlalchemy.engine import Connection

from alembic import context

# ── Alembic Config object ─────────────────────────────────────────────────────
config = context.config

# Set up logging as defined in alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ── Import all models so Base.metadata is fully populated ─────────────────────
# Import Base first, then all models (each registers itself to Base.metadata)
from app.db.base import Base  # noqa: E402

# Explicit model imports — required for Alembic autogenerate
from app.models.user import User  # noqa: F401, E402
from app.models.store import Store  # noqa: F401, E402
from app.models.product import Product  # noqa: F401, E402
from app.models.cart import CartItem  # noqa: F401, E402
from app.models.order import Order, OrderItem  # noqa: F401, E402
from app.models.qr_token import QRToken  # noqa: F401, E402
from app.models.ai_fraud_loyalty import (  # noqa: F401, E402
    AiChatHistory, FraudEvent, LoyaltyTransaction
)

# ── Target metadata for autogenerate ─────────────────────────────────────────
target_metadata = Base.metadata

# ── Override sqlalchemy.url from environment ──────────────────────────────────
# Alembic uses the SYNC psycopg2 driver (not asyncpg).
_db_url = os.environ.get(
    "DATABASE_URL_SYNC",
    config.get_main_option("sqlalchemy.url", fallback=""),
)
if _db_url:
    config.set_main_option("sqlalchemy.url", _db_url)


# ── Offline mode ──────────────────────────────────────────────────────────────
def run_migrations_offline() -> None:
    """
    Run migrations without a live DB — emits SQL to stdout.
    Useful for generating migration scripts to review before applying.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


# ── Online mode ───────────────────────────────────────────────────────────────
def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Connect to DB and run migrations synchronously (Alembic CLI mode)."""
    url = config.get_main_option("sqlalchemy.url")
    connectable = create_engine(url, poolclass=pool.NullPool)
    with connectable.connect() as connection:
        do_run_migrations(connection)


# ── Entry point ───────────────────────────────────────────────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
