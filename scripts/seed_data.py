#!/usr/bin/env python3
# scripts/seed_data.py
# Membuat data awal: admin user, contoh profil, tier data

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from datetime import datetime, date, time
from app.database import SessionLocal, engine
from app.models_module import Base, User, Profile
from passlib.context import CryptContext

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

SEED_USERS = [
    {
        "email": "admin@tianji.com",
        "username": "admin",
        "password": "TianJi2024!",
        "role": "enterprise",
        "full_name": "Administrator",
        "birth_date": date(1985, 3, 15),
        "birth_time": time(8, 30),
        "birth_place": "Jakarta",
        "gender": "male",
        "longitude": 106.8,
        "timezone_offset": 7.0,
    },
    {
        "email": "demo@tianji.com",
        "username": "demo",
        "password": "Demo1234!",
        "role": "premium",
        "full_name": "Demo User",
        "birth_date": date(1990, 6, 20),
        "birth_time": time(14, 0),
        "birth_place": "Surabaya",
        "gender": "male",
        "longitude": 112.7,
        "timezone_offset": 7.0,
    },
]


def seed():
    print("Creating tables if not exist...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        for u in SEED_USERS:
            existing = db.query(User).filter(User.email == u["email"]).first()
            if existing:
                print(f"  SKIP {u['email']} — already exists")
                continue

            user = User(
                email=u["email"],
                username=u["username"],
                hashed_password=pwd_ctx.hash(u["password"]),
                role=u["role"],
                full_name=u["full_name"],
                is_active=True,
                created_at=datetime.utcnow(),
            )
            db.add(user)
            db.flush()

            profile = Profile(
                user_id=user.id,
                birth_date=u["birth_date"],
                birth_time=u["birth_time"],
                birth_place=u["birth_place"],
                gender=u["gender"],
                longitude=u["longitude"],
                timezone_offset=u["timezone_offset"],
            )
            db.add(profile)
            print(f"  CREATED {u['email']} [{u['role']}]")

        db.commit()
        print("\nSeed selesai. Login credentials:")
        for u in SEED_USERS:
            print(f"  Email: {u['email']} | Password: {u['password']} | Tier: {u['role']}")
    except Exception as e:
        db.rollback()
        print(f"ERROR: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    seed()
