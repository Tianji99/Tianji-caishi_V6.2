import sys
import os
sys.path.insert(0, '.')

# Load environment variables from .env
from dotenv import load_dotenv
load_dotenv('/opt/tianji-caishe-v6.1/.env')

from app.database import SessionLocal
from app.models.user import EnergyLog, User
from datetime import datetime, timedelta
import uuid

db = SessionLocal()

try:
    # Cari user admin
    user = db.query(User).filter(User.email == 'admin@tianji.com').first()
    if not user:
        print("User admin tidak ditemukan")
        sys.exit(1)

    print(f"Found user: {user.email}")
    print(f"Current user ID: {user.id}")

    # Hapus semua data energy_logs untuk user ini
    deleted = db.query(EnergyLog).filter(EnergyLog.user_id == user.id).delete()
    print(f"Deleted {deleted} existing energy logs")
    db.commit()

    # Tambah data untuk 30 hari terakhir (termasuk hari ini)
    added = 0
    for i in range(30):
        day = datetime.utcnow() - timedelta(days=i)
        
        # Buat 1-3 records per hari
        records_per_day = (i % 3) + 1  # 1, 2, atau 3 records per hari
        for j in range(records_per_day):
            # Score bervariasi antara 45-95
            base_score = 45 + (i * 1.5) + (j * 3)
            if base_score > 95:
                base_score = 95 - (i % 10)
            
            score = int(base_score)
            if score < 45:
                score = 45
            elif score > 95:
                score = 95
            
            # Tentukan signal berdasarkan score
            if score >= 70:
                signal = 'BUY' if score < 85 else 'STRONG_BUY'
            elif score >= 45:
                signal = 'HOLD'
            else:
                signal = 'SELL' if score >= 25 else 'STRONG_SELL'
            
            log = EnergyLog(
                user_id=user.id,
                calculated_at=day.replace(hour=9 + j, minute=30 + (j * 10), second=0),
                consensus_score=score,
                signal=signal,
                trend='Rising' if i < 15 else 'Declining',
                bazi_score=score - 10 if score > 55 else score + 5,
                ziwei_score=score + 5 if i % 2 == 0 else score - 5,
                qimen_score=score + (i % 3) - 1,
                fengshui_score=90 - (i % 5),
                liuyao_score=50 + (i * 2) % 40,
                almanac_modifier=10 if i % 2 == 0 else -5,
                is_vetoed=(i % 7 == 0),  # Hari ke-7 veto
                veto_reasons='["Hari tidak baik"]' if i % 7 == 0 else None,
                useful_god='Wood' if i % 5 == 0 else 'Fire' if i % 5 == 1 else 'Earth' if i % 5 == 2 else 'Metal' if i % 5 == 3 else 'Water',
                recommended_assets='["NVDA", "AAPL", "GOOGL"]' if score >= 70 else '["XAU", "BONDS"]'
            )
            db.add(log)
            added += 1
    
    db.commit()
    print(f"Added {added} energy logs for 30 days")
    
    # Verifikasi
    count = db.query(EnergyLog).filter(EnergyLog.user_id == user.id).count()
    distinct_days = db.query(EnergyLog.calculated_at).filter(EnergyLog.user_id == user.id).distinct().count()
    print(f"Total energy logs for user: {count}")
    print(f"Distinct days with data: {distinct_days}")
    
    # Tampilkan summary per hari
    from sqlalchemy import func, Date
    result = db.query(
        func.date(EnergyLog.calculated_at).label('date'),
        func.count(EnergyLog.id).label('count'),
        func.avg(EnergyLog.consensus_score).label('avg_score')
    ).filter(
        EnergyLog.user_id == user.id
    ).group_by(
        func.date(EnergyLog.calculated_at)
    ).order_by(
        func.date(EnergyLog.calculated_at).desc()
    ).all()
    
    print("\nData per hari:")
    for row in result[:10]:  # Tampilkan 10 hari terakhir
        print(f"  {row.date}: {row.count} records, avg score {row.avg_score:.1f}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    db.rollback()
finally:
    db.close()
