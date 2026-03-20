#!/bin/bash
# validate.sh — Validasi instalasi TianJi CaiShi v6.1
# Jalankan: bash validate.sh

PASS=0; FAIL=0

check() {
  local desc="$1" cmd="$2"
  if eval "$cmd" &>/dev/null; then
    echo "  ✓ $desc"; ((PASS++))
  else
    echo "  ✗ $desc"; ((FAIL++))
  fi
}

echo "════════════════════════════════════════════"
echo "  TianJi CaiShi v6.1 — Validasi Instalasi"
echo "════════════════════════════════════════════"

echo ""
echo "── Sistem ──────────────────────────────────"
check "Python 3.11+"  "python3.11 --version"
check "Node.js 20+"   "node -e 'process.exit(parseInt(process.version.slice(1))>=20?0:1)'"
check "PostgreSQL"    "psql --version"
check "Nginx"         "systemctl is-active nginx >/dev/null 2>&1"
check "Git"           "git --version"

echo ""
echo "── Services ────────────────────────────────"
check "PostgreSQL aktif" "systemctl is-active postgresql* && ss -tln | grep -q ':5432 '"
check "Nginx aktif"      "systemctl is-active nginx"
check "Backend aktif"    "systemctl is-active tianji-backend"

echo ""
echo "── File Project ────────────────────────────"
check ".env tersedia"           "test -f /opt/tianji-caishe-v6.1/.env"
check "Frontend dist build"     "test -f /opt/tianji-caishe-v6.1/frontend/dist/index.html"
check "Backend venv"            "test -f /opt/tianji-caishe-v6.1/backend/venv/bin/python"
check "Engines tersedia"        "test -f /opt/tianji-caishe-v6.1/backend/app/engines/bazi_engine.py"
check "Services tersedia"       "test -f /opt/tianji-caishe-v6.1/backend/app/services/energy_service.py"

echo ""
echo "── Python Dependencies ─────────────────────"
cd /opt/tianji-caishe-v6.1/backend && source venv/bin/activate 2>/dev/null
check "PyJWT"       "python -c 'import jwt'"
check "FastAPI"     "python -c 'import fastapi'"
check "SQLAlchemy"  "python -c 'import sqlalchemy'"
check "psycopg2"    "python -c 'import psycopg2'"
check "passlib"     "python -c 'import passlib'"
check "pydantic v2" "python -c 'import pydantic; assert pydantic.VERSION.startswith(\"2\")'"

echo ""
echo "── Engine Import ────────────────────────────"
check "BaZi engine"    "python -c 'from app.engines.bazi_engine import BaZiEngine'"
check "QiMen engine"   "python -c 'from app.engines.qimen_engine import QiMenEngine'"
check "ZiWei engine"   "python -c 'from app.engines.ziwei_engine import ZiWeiEngine'"
check "Almanac engine" "python -c 'from app.engines.almanac_engine import AlmanacEngine'"
check "EnergyService"  "python -c 'from app.services.energy_service import EnergyService'"
check "SignalService"  "python -c 'from app.services.signal_service import SignalService'"

echo ""
echo "── API Endpoints ────────────────────────────"
export $(grep -v '^#' /opt/tianji-caishe-v6.1/.env | xargs) 2>/dev/null
check "Health endpoint"      "curl -sf http://localhost:8001/api/health"
check "Login endpoint"       "curl -sf -o/dev/null -w '%{http_code}' -X POST http://localhost:8001/api/v1/auth/login | grep -qE '200|401|422'"
check "Almanac endpoint"     "curl -sf -o/dev/null -w '%{http_code}' http://localhost:8001/api/v1/almanac/today | grep -q '401'"

echo ""
echo "── Database ────────────────────────────────"
check "DB connection"  "PGPASSWORD=\$DB_PASSWORD psql -U tianji_user -d tianji_caishi -h localhost -c 'SELECT 1' >/dev/null 2>&1"
check "Tabel users"    "PGPASSWORD=\$DB_PASSWORD psql -U tianji_user -d tianji_caishi -h localhost -c '\dt' | grep -q users"
check "Tabel profiles" "PGPASSWORD=\$DB_PASSWORD psql -U tianji_user -d tianji_caishi -h localhost -c '\dt' | grep -q profiles"
check "Admin user ada" "PGPASSWORD=\$DB_PASSWORD psql -U tianji_user -d tianji_caishi -h localhost -c 'SELECT email FROM users LIMIT 1' | grep -q '@'"

echo ""
echo "── Score Check ──────────────────────────────"
TOKEN=$(curl -s -X POST http://localhost:8001/api/v1/auth/login \
  -d "username=admin@tianji.com&password=TianJi2024!" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('access_token',''))" 2>/dev/null)
if [ -n "$TOKEN" ]; then
  SCORE=$(curl -s -X POST http://localhost:8001/api/v1/energy/calculate \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d "{}" \
    | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('consensus_score','?'))" 2>/dev/null)
  if [ "$SCORE" != "69" ] && [ -n "$SCORE" ]; then
    echo "  ✓ Engine score nyata: $SCORE (bukan hardcoded 69)"; ((PASS++))
  else
    echo "  ✗ Score masih 69 atau gagal: $SCORE"; ((FAIL++))
  fi
else
  echo "  ✗ Login gagal — tidak bisa test score"; ((FAIL++))
fi

echo ""
echo "════════════════════════════════════════════"
echo "  HASIL: $PASS passed | $FAIL failed"
echo "════════════════════════════════════════════"

if [ $FAIL -eq 0 ]; then
  echo "  ✓ Instalasi BERHASIL — sistem siap digunakan"
  echo "  → Akses: http://$(curl -s ifconfig.me 2>/dev/null)/"
  echo "  → Login: admin@tianji.com / TianJi2024!"
else
  echo "  ✗ Ada $FAIL item gagal — periksa log di atas"
  exit 1
fi
