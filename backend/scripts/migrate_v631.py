#!/usr/bin/env python3
# backend/scripts/migrate_v631.py
# FIX v6.3.1 — Migration script: tambah kolom & tabel yang dibutuhkan
#
# Jalankan SEKALI di server:
#   cd /opt/tianji-caishe-v6.1/backend
#   python3 scripts/migrate_v631.py
#
# Yang dilakukan:
#   1. Tambah kolom 'notes' (TEXT) ke tabel profiles — untuk simpan watchlist JSON
#   2. Buat tabel user_watchlist jika belum ada
#   3. Update version di app_config jika ada

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.database import engine, SessionLocal

def run_migration():
    db = SessionLocal()
    try:
        print("=" * 55)
        print("TianJi CaiShi v6.3.1 — Database Migration")
        print("=" * 55)

        # 1. Tambah kolom notes ke profiles
        print("\n[1] Cek kolom 'notes' di tabel profiles...")
        try:
            db.execute(text("SELECT notes FROM profiles LIMIT 1"))
            print("    ✓ Kolom 'notes' sudah ada")
        except Exception:
            db.rollback()
            print("    → Tambah kolom 'notes'...")
            db.execute(text("ALTER TABLE profiles ADD COLUMN notes TEXT"))
            db.commit()
            print("    ✓ Kolom 'notes' berhasil ditambahkan")

        # 2. Buat tabel user_watchlist
        print("\n[2] Cek tabel user_watchlist...")
        try:
            db.execute(text("SELECT COUNT(*) FROM user_watchlist"))
            print("    ✓ Tabel user_watchlist sudah ada")
        except Exception:
            db.rollback()
            print("    → Buat tabel user_watchlist...")
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS user_watchlist (
                    id          TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                    user_id     TEXT NOT NULL,
                    symbol      TEXT NOT NULL,
                    added_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_score  INTEGER DEFAULT 50,
                    alert_threshold INTEGER,
                    UNIQUE(user_id, symbol)
                )
            """))
            db.commit()
            print("    ✓ Tabel user_watchlist berhasil dibuat")

        # 3. Cek & update engine_logs jika ada kolom yang kurang
        print("\n[3] Cek tabel energy_logs...")
        try:
            count = db.execute(text("SELECT COUNT(*) FROM energy_logs")).fetchone()[0]
            print(f"    ✓ energy_logs ada {count} records")
            if count == 0:
                print("    ⚠ energy_logs kosong — user perlu buka Oracle minimal 1x untuk mengisi data")
        except Exception as e:
            print(f"    ⚠ energy_logs issue: {e}")

        print("\n✅ Migration v6.3.1 selesai!")
        print("\nLangkah selanjutnya:")
        print("  1. Restart backend: systemctl restart tianji-backend")
        print("  2. Buka Oracle di browser untuk generate energy_logs pertama")
        print("  3. Cek /api/health untuk konfirmasi version 6.3.1")
        print("=" * 55)

    except Exception as e:
        db.rollback()
        print(f"\n❌ Migration error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    run_migration()
