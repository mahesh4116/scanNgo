#!/usr/bin/env python3
"""
Scan N Go — Create Admin / Superuser Script

Creates a verified admin user in the database.
Run this once after applying migrations.

Usage:
    cd backend
    DATABASE_URL_SYNC=postgresql://scanngo_user:strongpassword@localhost:5432/scanngo_db \
    python scripts/create_admin.py

Or with all options:
    EMAIL=admin@scanngo.com PASSWORD=secret123 \
    DATABASE_URL_SYNC=postgresql://... python scripts/create_admin.py
"""
import sys
import os
import uuid
import getpass

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text

DATABASE_URL = os.environ.get(
    "DATABASE_URL_SYNC",
    "postgresql://scanngo_user:strongpassword@localhost:5432/scanngo_db",
)

engine = create_engine(DATABASE_URL, echo=False)


def hash_password(password: str) -> str:
    from passlib.context import CryptContext
    ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
    return ctx.hash(password)


def create_admin():
    print("🔐 Scan N Go — Create Admin User")
    print("─" * 40)

    full_name = os.environ.get("ADMIN_NAME") or input("Full name: ").strip()
    email = os.environ.get("EMAIL") or input("Email: ").strip()
    phone = os.environ.get("PHONE") or input("Phone (e.g. +919876543210): ").strip()
    password = os.environ.get("PASSWORD") or getpass.getpass("Password (min 8 chars): ")

    if len(password) < 8:
        print("❌ Password must be at least 8 characters")
        sys.exit(1)

    password_hash = hash_password(password)
    user_id = uuid.uuid4()

    with engine.connect() as conn:
        # Check if email already exists
        existing = conn.execute(
            text("SELECT id FROM users WHERE email = :email"), {"email": email}
        ).fetchone()

        if existing:
            print(f"⚠️  User with email {email} already exists.")
            confirm = input("Update to admin (verified)? [y/N]: ").strip().lower()
            if confirm == "y":
                conn.execute(
                    text("UPDATE users SET is_verified = true WHERE email = :email"),
                    {"email": email},
                )
                conn.commit()
                print(f"✅ User {email} promoted to verified/admin.")
            else:
                print("Aborted.")
            return

        conn.execute(
            text("""
                INSERT INTO users (id, full_name, email, phone, password_hash, is_active, is_verified)
                VALUES (:id, :full_name, :email, :phone, :password_hash, true, true)
            """),
            {
                "id": user_id,
                "full_name": full_name,
                "email": email,
                "phone": phone,
                "password_hash": password_hash,
            },
        )
        conn.commit()

    print(f"\n✅ Admin user created!")
    print(f"   ID:    {user_id}")
    print(f"   Email: {email}")
    print(f"\n💡 Login at POST /api/v1/auth/login with your email and password.")


if __name__ == "__main__":
    create_admin()
