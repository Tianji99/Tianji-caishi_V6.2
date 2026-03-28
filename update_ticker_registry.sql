-- Update existing tickers with day_master and useful_god

UPDATE ticker_registry SET 
  day_master = '庚',
  useful_god = 'Water',
  element = 'Metal'
WHERE symbol = 'SPX' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '壬',
  useful_god = 'Metal',
  element = 'Water'
WHERE symbol = 'HSI' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '甲',
  useful_god = 'Water',
  element = 'Wood'
WHERE symbol = 'IDX' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '己',
  useful_god = 'Fire',
  element = 'Earth'
WHERE symbol = 'IXIC' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '丙',
  useful_god = 'Wood',
  element = 'Fire'
WHERE symbol = 'DXY' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '丁',
  useful_god = 'Wood',
  element = 'Fire'
WHERE symbol = 'BTC' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '庚',
  useful_god = 'Fire',
  element = 'Wood'
WHERE symbol = 'ETH' AND (day_master IS NULL OR day_master = '');

-- SOL belum ada, akan diinsert nanti

UPDATE ticker_registry SET 
  day_master = '壬',
  useful_god = 'Metal',
  element = 'Water'
WHERE symbol = 'BBCA' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '庚',
  useful_god = 'Water',
  element = 'Metal'
WHERE symbol = 'BBRI' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '壬',
  useful_god = 'Metal',
  element = 'Water'
WHERE symbol = 'BMRI' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '戊',
  useful_god = 'Water',
  element = 'Fire'
WHERE symbol = 'TLKM' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '甲',
  useful_god = 'Water',
  element = 'Wood'
WHERE symbol = 'GOTO' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '壬',
  useful_god = 'Metal',
  element = 'Water'
WHERE symbol = 'ANTM' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '庚',
  useful_god = 'Water',
  element = 'Metal'
WHERE symbol = 'BSDE' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '庚',
  useful_god = 'Water',
  element = 'Metal'
WHERE symbol = 'INCO' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '丁',
  useful_god = 'Fire',
  element = 'Earth'
WHERE symbol = 'PTBA' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '甲',
  useful_god = 'Water',
  element = 'Wood'
WHERE symbol = 'NVDA' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '庚',
  useful_god = 'Water',
  element = 'Metal'
WHERE symbol = 'AAPL' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '甲',
  useful_god = 'Water',
  element = 'Wood'
WHERE symbol = 'TSLA' AND (day_master IS NULL OR day_master = '');

UPDATE ticker_registry SET 
  day_master = '庚',
  useful_god = 'Water',
  element = 'Metal'
WHERE symbol = 'XAU' AND (day_master IS NULL OR day_master = '');

-- Show updated rows
SELECT symbol, name, element, day_master, useful_god FROM ticker_registry WHERE day_master IS NOT NULL AND day_master != '' ORDER BY symbol;