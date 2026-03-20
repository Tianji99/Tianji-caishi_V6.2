-- TianJi CaiShi v6.1 — Database Schema
-- PostgreSQL 15+
-- Run: psql -U tianji_user -d tianji_caishi -f database_schema.sql

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users
CREATE TABLE IF NOT EXISTS users (
    id               UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email            VARCHAR(255) UNIQUE NOT NULL,
    username         VARCHAR(100) UNIQUE,
    hashed_password  VARCHAR(255) NOT NULL,
    full_name        VARCHAR(255),
    role             VARCHAR(20)  NOT NULL DEFAULT 'free',
    is_active        BOOLEAN NOT NULL DEFAULT TRUE,
    is_verified      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at       TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMP DEFAULT NOW(),
    last_login       TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Profiles
CREATE TABLE IF NOT EXISTS profiles (
    id                   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id              UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    birth_date           DATE,
    birth_time           TIME,
    birth_place          VARCHAR(255),
    gender               VARCHAR(10),
    longitude            FLOAT,
    latitude             FLOAT,
    timezone_offset      FLOAT DEFAULT 7.0,
    kua_number           INTEGER,
    useful_god           VARCHAR(20),
    day_master           VARCHAR(5),
    day_master_element   VARCHAR(20),
    zodiac               VARCHAR(20),
    subscription_tier    VARCHAR(20) DEFAULT 'free',
    subscription_expiry  TIMESTAMP,
    created_at           TIMESTAMP DEFAULT NOW(),
    updated_at           TIMESTAMP DEFAULT NOW()
);

-- Energy Logs
CREATE TABLE IF NOT EXISTS energy_logs (
    id               UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id          UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    calculated_at    TIMESTAMP NOT NULL DEFAULT NOW(),
    consensus_score  INTEGER NOT NULL,
    signal           VARCHAR(20) NOT NULL,
    trend            VARCHAR(20),
    bazi_score       INTEGER,
    ziwei_score      INTEGER,
    qimen_score      INTEGER,
    fengshui_score   INTEGER,
    liuyao_score     INTEGER,
    almanac_modifier INTEGER,
    is_vetoed        BOOLEAN DEFAULT FALSE,
    veto_reasons     TEXT,
    useful_god       VARCHAR(20),
    recommended_assets TEXT
);
CREATE INDEX IF NOT EXISTS idx_energy_logs_user_date ON energy_logs(user_id, calculated_at DESC);

-- Trade Logs
CREATE TABLE IF NOT EXISTS trade_logs (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    logged_at     TIMESTAMP NOT NULL DEFAULT NOW(),
    asset         VARCHAR(50),
    action        VARCHAR(10),
    entry_price   FLOAT,
    exit_price    FLOAT,
    position_size FLOAT,
    result_pct    FLOAT,
    signal_used   VARCHAR(20),
    energy_score  INTEGER,
    notes         TEXT
);
CREATE INDEX IF NOT EXISTS idx_trade_logs_user ON trade_logs(user_id);

-- Market Data
CREATE TABLE IF NOT EXISTS market_data (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol      VARCHAR(20) NOT NULL,
    name        VARCHAR(100),
    price       FLOAT,
    change_pct  FLOAT,
    volume      FLOAT,
    market_cap  FLOAT,
    element     VARCHAR(20),
    sector      VARCHAR(50),
    exchange    VARCHAR(20),
    updated_at  TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_market_data_symbol ON market_data(symbol);

-- Seed market data
INSERT INTO market_data (symbol, name, price, change_pct, element, sector, exchange)
VALUES
  ('BBRI',  'Bank BRI',           4320,  1.2,  'Metal', 'Banking',    'IDX'),
  ('TLKM',  'Telkom Indonesia',   3890, -0.5,  'Wood',  'Telecom',    'IDX'),
  ('GOTO',  'GoTo Group',           62,  2.1,  'Wood',  'Tech',       'IDX'),
  ('ANTM',  'Aneka Tambang',      1640,  0.8,  'Earth', 'Mining',     'IDX'),
  ('PGAS',  'PGN',                1590, -1.1,  'Fire',  'Energy',     'IDX'),
  ('BSDE',  'BSD City',           1320,  0.3,  'Earth', 'Property',   'IDX'),
  ('XAU',   'Gold',               2340,  0.6,  'Metal', 'Commodity',  'FOREX'),
  ('BTC',   'Bitcoin',           82000,  1.8,  'Metal', 'Crypto',     'CRYPTO'),
  ('ETH',   'Ethereum',           3800,  2.3,  'Water', 'Crypto',     'CRYPTO'),
  ('NVDA',  'NVIDIA Corp',         880, -0.3,  'Wood',  'Tech',       'NYSE')
ON CONFLICT DO NOTHING;
