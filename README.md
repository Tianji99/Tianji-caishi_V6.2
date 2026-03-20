# TianJi CaiShi v6.1 — 天機財市

> Chinese Metaphysics Financial Oracle — Multi-engine consensus system

## Stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.11 · FastAPI 0.109 · SQLAlchemy 2 |
| Frontend | Vue 3.5 · Pinia 3 · Vite 5 |
| Database | PostgreSQL 15 |
| Web Server | Nginx 1.24 |
| Auth | JWT (PyJWT) · bcrypt |

## Engine Weights

| Engine | Bobot | Sistem |
|--------|-------|--------|
| Ba Zi 八字 | 35% | Four Pillars of Destiny |
| Zi Wei 紫微 | 25% | Purple Star Astrology |
| Qi Men 奇門 | 20% | Strategic Timing |
| Feng Shui 風水 | 10% | Environmental Energy |
| Liu Yao 六爻 | 10% | I Ching Divination |
| Almanac 通書 | ±10 | Daily Officer modifier |

## Quick Start

```bash
# 1. Clone dan setup
cp .env.example .env
# Edit .env dengan nilai yang benar

# 2. Deploy manual (direkomendasikan)
bash deploy.sh

# 3. Validasi
bash validate.sh
```

## Struktur Project

```
tianji-caishe-v6.1/
├── backend/
│   ├── app/
│   │   ├── engines/        ← 6 engine metafisika
│   │   ├── services/       ← energy_service, signal_service
│   │   ├── routers/        ← 9 API router
│   │   ├── models/         ← SQLAlchemy models
│   │   └── schemas/        ← Pydantic schemas
│   ├── data/               ← qimen_ju_table.json
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/          ← 11 halaman
│   │   ├── stores/         ← Pinia stores
│   │   ├── components/     ← Oracle + UI components
│   │   └── layouts/        ← AppLayout, Sidebar, TopBar
│   └── package.json
├── nginx/nginx.conf
├── scripts/seed_data.py
├── .env.example
├── deploy.sh
└── validate.sh
```

## Login Default

```
Email:    admin@tianji.com
Password: TianJi2024!
```

⚠️ Ganti password setelah login pertama!

## API Docs

Setelah server berjalan: `http://localhost:8001/docs`

## Signal Scale

| Score | Signal | Posisi |
|-------|--------|--------|
| 85-100 | STRONG_BUY 🟢🟢 | 25% kapital |
| 70-84 | BUY 🟢 | 15% kapital |
| 45-69 | HOLD 🟡 | 8% kapital |
| 25-44 | SELL 🔴 | Exit |
| 0-24 | STRONG_SELL 🔴🔴 | Exit semua |

Veto absolut: 破日 (Break Day) · 死門 (Death Gate) · 空亡 (Void)
