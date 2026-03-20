#!/bin/bash
# deploy.sh — Deploy TianJi CaiShi v6.1 ke server
# Jalankan: bash deploy.sh
# Pastikan .env sudah dikonfigurasi sebelum menjalankan

set -e

DEPLOY_DIR="/opt/tianji-caishe-v6.1"
LOG_FILE="$DEPLOY_DIR/install.log"

log() { echo "[$(date '+%H:%M:%S')] $1" | tee -a "$LOG_FILE"; }

log "=== TianJi CaiShi v6.1 Deploy ==="
log "Deploy directory: $DEPLOY_DIR"

# Pastikan .env ada
if [ ! -f "$DEPLOY_DIR/.env" ]; then
  log "ERROR: .env tidak ditemukan. Salin .env.example menjadi .env dan isi nilai yang benar."
  exit 1
fi

export $(grep -v '^#' "$DEPLOY_DIR/.env" | xargs) 2>/dev/null || true

# ── Backend ───────────────────────────────────────────────────────
log "--- Setup Backend ---"
cd "$DEPLOY_DIR/backend"

if [ ! -d "venv" ]; then
  log "Membuat virtual environment..."
  python3.11 -m venv venv
fi

source venv/bin/activate
log "Install Python dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

log "Inisialisasi database..."
python init_db.py

log "Menjalankan seed data..."
if [ -f "../scripts/seed_data.py" ]; then
  python ../scripts/seed_data.py || log "Seed skip (mungkin sudah ada data)"
fi

deactivate

# ── Frontend ──────────────────────────────────────────────────────
log "--- Build Frontend ---"
cd "$DEPLOY_DIR/frontend"

if [ ! -d "node_modules" ]; then
  log "Install npm dependencies..."
  npm install --silent
fi

log "Build production..."
npm run build

# ── Nginx ─────────────────────────────────────────────────────────
log "--- Konfigurasi Nginx ---"
if [ -f "$DEPLOY_DIR/nginx/nginx.conf" ]; then
  # Untuk non-Docker: update nginx conf manual
  if command -v nginx &>/dev/null; then
    sudo cp "$DEPLOY_DIR/nginx/nginx.conf" /etc/nginx/conf.d/tianji.conf
    sudo nginx -t && sudo systemctl reload nginx
    log "Nginx reloaded"
  fi
fi

# ── Systemd Service ───────────────────────────────────────────────
log "--- Setup Systemd Service ---"
SERVICE_FILE="/etc/systemd/system/tianji-backend.service"
if [ ! -f "$SERVICE_FILE" ]; then
  sudo tee "$SERVICE_FILE" > /dev/null << EOF
[Unit]
Description=TianJi CaiShi Backend
After=network.target postgresql-15.service
Requires=postgresql-15.service

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$DEPLOY_DIR/backend
EnvironmentFile=$DEPLOY_DIR/.env
ExecStart=$DEPLOY_DIR/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8001 --workers 2
Restart=on-failure
RestartSec=5
SyslogIdentifier=tianji-backend

[Install]
WantedBy=multi-user.target
EOF
  sudo systemctl daemon-reload
  log "Service file dibuat"
fi

sudo systemctl enable tianji-backend 2>/dev/null || true
sudo systemctl restart tianji-backend
sleep 3

# ── Validasi ─────────────────────────────────────────────────────
log "--- Validasi ---"
if curl -sf http://localhost:8001/api/health > /dev/null 2>&1; then
  log "✓ Backend health check OK"
else
  log "✗ Backend tidak merespon — cek: sudo journalctl -u tianji-backend -n 30"
fi

if curl -sf http://localhost/ > /dev/null 2>&1; then
  log "✓ Frontend accessible via Nginx"
else
  log "✗ Frontend tidak accessible — cek Nginx"
fi

log "=== Deploy selesai ==="
log "Akses: http://$(curl -s ifconfig.me 2>/dev/null || echo 'SERVER_IP')/"
log "Login: admin@tianji.com / TianJi2024!"
log "API Docs: http://localhost:8001/docs"
