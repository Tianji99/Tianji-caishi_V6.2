-- Seed ticker_registry dengan data lengkap sesuai V7 Part 2
-- Menggunakan ON CONFLICT untuk update kolom yang kosong

INSERT INTO ticker_registry (symbol, name, ipo_date, sector, exchange, element, day_master, useful_god, is_global_index, is_active, notes) VALUES
('SPX', 'S&P 500', '1957-03-04', 'Index', 'INDEX', 'Metal', '庚', 'Water', true, true, '{"source": "manual", "description": "S&P 500 Index"}'),
('HSI', 'Hang Seng Index', '1969-11-24', 'Index', 'INDEX', 'Water', '壬', 'Metal', true, true, '{"source": "manual", "description": "Hong Kong Stock Index"}'),
('IDX', 'Indonesia Composite', '1977-08-10', 'Index', 'INDEX', 'Wood', '甲', 'Water', true, true, '{"source": "manual", "description": "IHSG Indonesia"}'),
('IXIC', 'Nasdaq Composite', '1971-02-05', 'Index', 'INDEX', 'Earth', '己', 'Fire', true, true, '{"source": "manual", "description": "Nasdaq Composite Index"}'),
('DXY', 'US Dollar Index', '1973-01-01', 'Forex', 'FOREX', 'Fire', '丙', 'Wood', true, true, '{"source": "manual", "description": "US Dollar Index"}'),
('BTC', 'Bitcoin', '2009-01-03', 'Crypto', 'CRYPTO', 'Fire', '丁', 'Wood', false, true, '{"source": "manual", "description": "Bitcoin"}'),
('ETH', 'Ethereum', '2015-07-30', 'Crypto', 'CRYPTO', 'Wood', '庚', 'Fire', false, true, '{"source": "manual", "description": "Ethereum"}'),
('SOL', 'Solana', '2020-03-24', 'Crypto', 'CRYPTO', 'Earth', '庚', 'Fire', false, true, '{"source": "manual", "description": "Solana"}'),
('BBCA', 'Bank Central Asia', '2000-05-31', 'Banking', 'IDX', 'Water', '壬', 'Metal', false, true, '{"source": "manual", "description": "Bank BCA"}'),
('BBRI', 'Bank BRI', '2003-11-10', 'Banking', 'IDX', 'Metal', '庚', 'Water', false, true, '{"source": "manual", "description": "Bank BRI"}'),
('BMRI', 'Bank Mandiri', '2003-07-14', 'Banking', 'IDX', 'Water', '壬', 'Metal', false, true, '{"source": "manual", "description": "Bank Mandiri"}'),
('TLKM', 'Telkom Indonesia', '1995-11-14', 'Telecom', 'IDX', 'Fire', '戊', 'Water', false, true, '{"source": "manual", "description": "Telkom Indonesia"}'),
('GOTO', 'GoTo Group', '2022-04-11', 'Tech', 'IDX', 'Wood', '甲', 'Water', false, true, '{"source": "manual", "description": "GoTo Group"}'),
('ANTM', 'Aneka Tambang', '1997-11-27', 'Mining', 'IDX', 'Water', '壬', 'Metal', false, true, '{"source": "manual", "description": "Aneka Tambang"}'),
('BSDE', 'BSD City', '2008-06-06', 'Property', 'IDX', 'Metal', '庚', 'Water', false, true, '{"source": "manual", "description": "BSD City"}'),
('INCO', 'Vale Indonesia', '1990-05-16', 'Mining', 'IDX', 'Metal', '庚', 'Water', false, true, '{"source": "manual", "description": "Vale Indonesia"}'),
('PTBA', 'Bukit Asam', '2002-12-23', 'Mining', 'IDX', 'Earth', '丁', 'Fire', false, true, '{"source": "manual", "description": "Bukit Asam"}'),
('NVDA', 'NVIDIA Corp', '1999-01-22', 'Tech', 'NASDAQ', 'Wood', '甲', 'Water', false, true, '{"source": "manual", "description": "NVIDIA Corporation"}'),
('AAPL', 'Apple Inc', '1980-12-12', 'Tech', 'NASDAQ', 'Metal', '庚', 'Water', false, true, '{"source": "manual", "description": "Apple Inc."}'),
('TSLA', 'Tesla Inc', '2010-06-29', 'EV', 'NASDAQ', 'Wood', '甲', 'Water', false, true, '{"source": "manual", "description": "Tesla Inc."}'),
('XAU', 'Gold Spot', '1971-08-15', 'Commodity', 'FOREX', 'Metal', '庚', 'Water', false, true, '{"source": "manual", "description": "Gold Spot Price"}')
ON CONFLICT (symbol) DO UPDATE SET
  name = EXCLUDED.name,
  ipo_date = EXCLUDED.ipo_date,
  sector = EXCLUDED.sector,
  exchange = EXCLUDED.exchange,
  element = EXCLUDED.element,
  day_master = EXCLUDED.day_master,
  useful_god = EXCLUDED.useful_god,
  is_global_index = EXCLUDED.is_global_index,
  notes = EXCLUDED.notes,
  is_active = true;

-- Tampilkan hasil
SELECT symbol, name, element, day_master, useful_god FROM ticker_registry ORDER BY is_global_index DESC, symbol;
SELECT COUNT(*) as total_tickers FROM ticker_registry;