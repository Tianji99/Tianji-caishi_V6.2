#!/usr/bin/env python3
# backend/init_db.py
"""Inisialisasi database: buat semua tabel dan user admin pertama."""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

# Load .env dari root project
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

from app.database import engine, Base
from app.models_module import *  # noqa
from app.auth import hash_password
from datetime import datetime

def init():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("  ✓ Tables created")

    # Buat admin user jika belum ada
    from app.database import SessionLocal
    from app.models.user import User, Profile

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == "admin@tianji.com").first()
        if existing:
            print("  ✓ Admin user already exists")
        else:
            admin = User(
                email           = "admin@tianji.com",
                username        = "admin",
                hashed_password = hash_password("TianJi2024!"),
                full_name       = "Administrator",
                role            = "enterprise",
                is_active       = True,
                is_verified     = True,
            )
            db.add(admin)
            db.flush()

            profile = Profile(user_id=admin.id, timezone_offset=7.0)
            db.add(profile)
            db.commit()
            print("  ✓ Admin user created: admin@tianji.com / TianJi2024!")

        # Demo user
        demo = db.query(User).filter(User.email == "demo@tianji.com").first()
        if not demo:
            from datetime import date, time
            demo_user = User(
                email           = "demo@tianji.com",
                username        = "demo",
                hashed_password = hash_password("Demo1234!"),
                full_name       = "Demo User",
                role            = "premium",
                is_active       = True,
                is_verified     = True,
            )
            db.add(demo_user)
            db.flush()
            demo_profile = Profile(
                user_id        = demo_user.id,
                birth_date     = date(1990, 6, 20),
                birth_time     = time(14, 0),
                birth_place    = "Jakarta",
                gender         = "male",
                longitude      = 106.8,
                timezone_offset= 7.0,
            )
            db.add(demo_profile)
            db.commit()
            print("  ✓ Demo user created: demo@tianji.com / Demo1234!")

    except Exception as e:
        db.rollback()
        print(f"  ✗ Error: {e}")
        sys.exit(1)
    finally:
        db.close()

    print("\nDatabase initialization complete.")
    print("Login credentials:")
    print("  Admin:  admin@tianji.com  / TianJi2024!")
    print("  Demo:   demo@tianji.com   / Demo1234!")

if __name__ == "__main__":
    init()
