#!/usr/bin/env python3
# backend/scripts/seed_tickers.py
# Run: cd /opt/tianji-caishe-v6.1/backend && python scripts/seed_tickers.py
#
# Purpose: Insert all ticker_registry_seed.json entries into the database.
# Safe to run multiple times — skips existing symbols.

import sys
import os
import json
from datetime import date

# Add backend root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load .env before importing app modules
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

from app.database import SessionLocal, engine
from app.models_module import Base
from app.models.ticker import TickerRegistry

def main():
    print("═══════════════════════════════════════")
    print("  TianJi v6.2 — Ticker Registry Seeder")
    print("═══════════════════════════════════════")

    # Create tables if not exist
    Base.metadata.create_all(bind=engine)
    print("✓ Tables verified/created\n")

    # Load seed data
    seed_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "data", "ticker_registry_seed.json"
    )
    if not os.path.exists(seed_path):
        print(f"✗ Seed file not found: {seed_path}")
        sys.exit(1)

    with open(seed_path, "r") as f:
        tickers = json.load(f)
    print(f"Seed file loaded: {len(tickers)} tickers\n")

    db = SessionLocal()
    added = 0
    skipped = 0
    errors = 0

    try:
        for t in tickers:
            symbol = t["symbol"]
            try:
                # Check if already exists
                existing = db.query(TickerRegistry).filter(
                    TickerRegistry.symbol == symbol
                ).first()

                if existing:
                    print(f"  SKIP  {symbol:<8} (already exists)")
                    skipped += 1
                    continue

                # Parse IPO date
                ipo_parts = [int(x) for x in t["ipo_date"].split("-")]
                ipo_date  = date(*ipo_parts)

                ticker = TickerRegistry(
                    symbol          = symbol,
                    name            = t["name"],
                    ipo_date        = ipo_date,
                    sector          = t.get("sector", ""),
                    exchange        = t.get("exchange", ""),
                    element         = t.get("element", "Earth"),
                    is_global_index = t.get("is_global_index", False),
                    is_active       = True,
                )
                db.add(ticker)
                db.flush()  # Get ID without committing
                print(f"  ADD   {symbol:<8} [{t.get('element','?'):<6}] {t['name']}")
                added += 1

            except Exception as e:
                print(f"  ERROR {symbol:<8} {str(e)}")
                errors += 1
                db.rollback()

        if errors == 0:
            db.commit()
            print(f"\n✓ Committed to database")
        else:
            db.rollback()
            print(f"\n✗ Rolled back due to {errors} errors")

    finally:
        db.close()

    print("\n═══════════════════════════════════════")
    print(f"  Added:   {added}")
    print(f"  Skipped: {skipped}")
    print(f"  Errors:  {errors}")
    print("═══════════════════════════════════════")

    if errors > 0:
        sys.exit(1)
    print("✓ Seeding complete!")


if __name__ == "__main__":
    main()
