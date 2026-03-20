import sys
sys.path.insert(0, '.')
from app.database import SessionLocal
from app.models.user import EnergyLog, User
from datetime import datetime, timedelta
import uuid

db = SessionLocal()

# Cari user admin
user = db.query(User).filter(User.email == 'admin@tianji.com').first()
if not user:
    print("User admin tidak ditemukan")
    sys.exit(1)

print(f"Found user: {user.email}")

# Hapus data lama (opsional)
# db.query(EnergyLog).filter(EnergyLog.user_id == user.id).delete()

# Tambah data untuk 7 hari terakhir
for i in range(7):
    day = datetime.utcnow() - timedelta(days=i)
    log = EnergyLog(
        user_id=user.id,
        calculated_at=day,
        consensus_score=70 + i*3,
        signal='BUY' if (70 + i*3) >= 70 else 'HOLD',
        trend='Rising' if i < 4 else 'Declining',
        bazi_score=60 + i*2,
        ziwei_score=80 + i,
        qimen_score=70 - i*2,
        fengshui_score=90,
        liuyao_score=50 + i*4,
        almanac_modifier=10 if i % 2 == 0 else -5,
        is_vetoed=False,
        useful_god='Wood',
        recommended_assets='["NVDA", "AAPL", "GOOGL"]'
    )
    db.add(log)
    print(f"Added log for {day.date()} with score {log.consensus_score}")

db.commit()
print(f"Added {7} days of test data")

# Verifikasi
count = db.query(EnergyLog).filter(EnergyLog.user_id == user.id).count()
print(f"Total energy logs for user: {count}")

db.close()
