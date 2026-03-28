#!/usr/bin/env python3

# backend/test_v7_complete.py

# Master validation script untuk semua V7 fixes

# Jalankan: cd backend && python test_v7_complete.py

import sys

import traceback

from datetime import datetime, date

RESULTS = []

TOTAL_PASS = 0

TOTAL_FAIL = 0

def run_test(name, fn, critical=False):

global TOTAL_PASS, TOTAL_FAIL

try:

fn()

RESULTS.append(('PASS', name, None))

TOTAL_PASS += 1

print(f' ✓ {name}')

except Exception as e:

RESULTS.append(('FAIL', name, str(e)))

TOTAL_FAIL += 1

marker = '🚨 CRITICAL' if critical else '✗'

print(f' {marker} {name}: {e}')

if critical:

traceback.print_exc()

# ════════════════════════════════════════════════

# TEST GROUP P0-01: bazi_engine_v2

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('GROUP P0-01: bazi_engine_v2 exports')

print('='*60)

def test_bazi_v2_solar_terms():

from app.engines.bazi_engine_v2 import SOLAR_TERMS

assert isinstance(SOLAR_TERMS, dict), 'SOLAR_TERMS harus dict'

assert len(SOLAR_TERMS) == 24, f'Expected 24 solar terms, got
{len(SOLAR_TERMS)}'

assert '立春' in SOLAR_TERMS, '立春 tidak ada di SOLAR_TERMS'

def test_bazi_v2_lunar_offset():

from app.engines.bazi_engine_v2 import LUNAR_MONTH_OFFSET

assert isinstance(LUNAR_MONTH_OFFSET, dict)

assert len(LUNAR_MONTH_OFFSET) == 12

assert LUNAR_MONTH_OFFSET[1] == 11

def test_bazi_v2_hour_branches():

from app.engines.bazi_engine_v2 import HOUR_BRANCHES

assert isinstance(HOUR_BRANCHES, list)

assert len(HOUR_BRANCHES) == 12

assert HOUR_BRANCHES[0] == '子'

def test_bazi_v2_engine_works():

from app.engines.bazi_engine_v2 import BaZiEngineV2

e = BaZiEngineV2()

chart = e.calculate_chart(

datetime(1985, 3, 15), __import__('datetime').time(8, 30),

'Jakarta', 'male', 107.0, 7.0

)

assert chart['day_master'] in list('甲乙丙丁戊己庚辛壬癸')

run_test('SOLAR_TERMS ada dan berisi 24 entri',
test_bazi_v2_solar_terms, critical=True)

run_test('LUNAR_MONTH_OFFSET ada dan valid', test_bazi_v2_lunar_offset,
critical=True)

run_test('HOUR_BRANCHES ada dan berisi 12 entri',
test_bazi_v2_hour_branches, critical=True)

run_test('BaZiEngineV2 calculate_chart berfungsi',
test_bazi_v2_engine_works, critical=True)

# ════════════════════════════════════════════════

# TEST GROUP P0-02: King Wen Table

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('GROUP P0-02: King Wen Table integrity')

print('='*60)

def test_king_wen_64_entries():

from app.engines.liuyao_engine import LiuYaoEngine

t = LiuYaoEngine.KING_WEN_TABLE

assert len(t) == 64, f'Expected 64 entries, got {len(t)}'

def test_king_wen_no_duplicates():

from app.engines.liuyao_engine import LiuYaoEngine

t = LiuYaoEngine.KING_WEN_TABLE

values = list(t.values())

assert len(set(values)) == 64, f'Duplicate hexagrams: {64 -
len(set(values))} duplicates'

def test_king_wen_all_hexagrams():

from app.engines.liuyao_engine import LiuYaoEngine

t = LiuYaoEngine.KING_WEN_TABLE

missing = set(range(1, 65)) - set(t.values())

assert not missing, f'Missing hexagrams: {missing}'

def test_king_wen_key_hexagrams():

from app.engines.liuyao_engine import LiuYaoEngine

t = LiuYaoEngine.KING_WEN_TABLE

# Hexagram yang sebelumnya hilang karena duplicate keys

assert t.get((2,4)) == 3, f'水雷屯 should be (2,4)=3, got
{t.get((2,4))}'

assert t.get((2,1)) == 4, f'山水蒙 should be (2,1)=4, got
{t.get((2,1))}'

assert t.get((2,0)) == 8, f'水地比 should be (2,0)=8, got
{t.get((2,0))}'

assert t.get((0,1)) == 23, f'山地剝 should be (0,1)=23, got
{t.get((0,1))}'

assert t.get((7,4)) == 25, f'天雷無妄 should be (7,4)=25, got
{t.get((7,4))}'

run_test('King Wen Table: 64 unique entries', test_king_wen_64_entries,
critical=True)

run_test('King Wen Table: no duplicate hexagram numbers',
test_king_wen_no_duplicates, critical=True)

run_test('King Wen Table: all 1-64 present',
test_king_wen_all_hexagrams, critical=True)

run_test('King Wen Table: key hexagrams (3,4,8,23,25) benar',
test_king_wen_key_hexagrams, critical=True)

# ════════════════════════════════════════════════

# TEST GROUP P0-03: Fibonacci Engine

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('GROUP P0-03: Fibonacci Engine')

print('='*60)

def test_fib_get_energy_zone():

from app.engines.fibonacci_engine import FibonacciEngine

f = FibonacciEngine()

assert f.get_energy_zone(65.0)['zone'] == 'Golden Zone'

assert f.get_energy_zone(50.0)['zone'] == 'Momentum Building'

assert f.get_energy_zone(30.0)['zone'] == 'Recovery Zone'

assert f.get_energy_zone(10.0)['zone'] == 'Deep Value Zone'

assert f.get_energy_zone(85.0)['zone'] == 'Peak Zone'

def test_fib_deterministic():

from app.engines.fibonacci_engine import FibonacciEngine

f = FibonacciEngine()

r1 = f.get_energy_zone(67.5)

r2 = f.get_energy_zone(67.5)

assert r1 == r2, 'Fibonacci Engine TIDAK deterministik!'

def test_fib_cosmic_price_5params():

from app.engines.fibonacci_engine import FibonacciEngine

f = FibonacciEngine()

r = f.calc_cosmic_price_fibonacci(

swing_high=1100, swing_low=1000,

energy_score=75, dominant_element='Fire',

direction='retracement'

)

assert 'levels' in r, 'Missing levels in result'

assert 'F61.8' in r['levels'], 'F61.8 tidak ada di levels'

def test_fib_calc_femo():

from app.engines.fibonacci_engine import FibonacciEngine

f = FibonacciEngine()

r = f.calc_femo([50, 55, 62, 70, 75])

assert 'femo' in r

assert -100 <= r['femo'] <= 100

assert 'trend' in r

def test_fib_full_analysis():

from app.engines.fibonacci_engine import FibonacciEngine

f = FibonacciEngine()

r = f.full_fibonacci_analysis(65, prev_score=55,
dominant_element='Metal')

assert 'fibonacci_bonus' in r

assert 'zone' in r

run_test('Fibonacci: get_energy_zone() 5 zones benar',
test_fib_get_energy_zone, critical=True)

run_test('Fibonacci: deterministik (same input = same output)',
test_fib_deterministic, critical=True)

run_test('Fibonacci: calc_cosmic_price_fibonacci() 5 params',
test_fib_cosmic_price_5params, critical=True)

run_test('Fibonacci: calc_femo() berfungsi', test_fib_calc_femo,
critical=True)

run_test('Fibonacci: full_fibonacci_analysis() berfungsi',
test_fib_full_analysis)

# ════════════════════════════════════════════════

# TEST GROUP P0-04: EnergyLog fields

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('GROUP P0-04: EnergyLog field names')

print('='*60)

def test_no_energy_score_in_routers():

import subprocess, os

result = subprocess.run(

['grep', '-rn', r'\.energy_score', 'app/routers/'],

capture_output=True, text=True, cwd=os.getcwd()

)

matches = [l for l in result.stdout.strip().split('\n') if l.strip()]

# Filter out legitimate uses (parameter names in function signatures)

db_access = [m for m in matches

if 'l.energy_score' in m or 'log.energy_score' in m]

assert not db_access, f'Masih ada l.energy_score di routers:
{db_access}'

run_test('Tidak ada l.energy_score di routers/',
test_no_energy_score_in_routers, critical=True)

# ════════════════════════════════════════════════

# TEST GROUP P1-01: Market Cosmic Engine

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('GROUP P1-01: Market Cosmic Engine deterministic')

print('='*60)

def test_market_no_random():

import inspect

from app.engines import market_cosmic_engine as mce_module

src = inspect.getsource(mce_module)

# random() hanya boleh ada di STATIC_PRICES fallback service, bukan
engine

lines_with_random = [

l for l in src.split('\n')

if 'random.randint' in l or 'random.uniform' in l or 'random.choice' in
l

if not l.strip().startswith('#')

]

assert not lines_with_random, f'Masih ada random() di
market_cosmic_engine: {lines_with_random}'

def test_market_score_deterministic():

from app.engines.market_cosmic_engine import MarketCosmicEngine

m = MarketCosmicEngine()

d = datetime(2026, 3, 28, 10, 0)

s1 = m.score_ticker('2003-11-10', 'Metal', 'Banking', 'Water', d)

s2 = m.score_ticker('2003-11-10', 'Metal', 'Banking', 'Water', d)

assert s1['cosmic_score'] == s2['cosmic_score'], 'Non-deterministic!'

assert 0 <= s1['cosmic_score'] <= 100

def test_global_indices_diverse():

from app.engines.market_cosmic_engine import MarketCosmicEngine

m = MarketCosmicEngine()

r = m.score_global_indices(current_date=datetime(2026, 3, 28))

scores = [v['cosmic_score'] for v in r['indices'].values()]

assert len(scores) == 6, f'Expected 6 indices, got {len(scores)}'

assert len(set(scores)) > 1, 'Semua global index score sama — masih ada
bug!'

def test_alignment_affects_score():

from app.engines.market_cosmic_engine import MarketCosmicEngine

m = MarketCosmicEngine()

d = datetime(2026, 3, 28)

# Metal ticker vs Water useful god (Metal produces Water) = 1.15x

s_water = m.score_ticker('2003-11-10', 'Metal', 'Banking', 'Water', d)

# Metal ticker vs Wood useful god (Metal controls Wood) = 0.90x

s_wood = m.score_ticker('2003-11-10', 'Metal', 'Banking', 'Wood', d)

assert s_water['aligned_score'] > s_wood['aligned_score'], \

f'Water ({s_water["aligned_score"]}) should > Wood
({s_wood["aligned_score"]})'

run_test('Market Cosmic Engine: tidak ada random()',
test_market_no_random, critical=True)

run_test('Market Cosmic Engine: score deterministik',
test_market_score_deterministic, critical=True)

run_test('Global indices: 6 index dengan score berbeda',
test_global_indices_diverse, critical=True)

run_test('Alignment multiplier berpengaruh pada scored',
test_alignment_affects_score)

# ════════════════════════════════════════════════

# TEST GROUP P1-02: Liu Yao Void Dynamic

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('GROUP P1-02: Liu Yao void branches dynamic')

print('='*60)

def test_void_dynamic_method_exists():

from app.engines.liuyao_engine import LiuYaoEngine

e = LiuYaoEngine()

assert hasattr(e, '_get_void_branches_for_date')

def test_void_not_hardcoded():

import inspect

from app.engines import liuyao_engine as lye_module

src = inspect.getsource(lye_module.LiuYaoEngine._assign_relatives)

# Tidak boleh ada: is_void = branch in ['戌','亥'] tanpa kondisi apapun

assert 'is_void = branch in [' not in src, \

'Void masih hardcoded! Ganti dengan _get_void_branches_for_date()'

def test_void_changes_by_date():

from app.engines.liuyao_engine import LiuYaoEngine

e = LiuYaoEngine()

# Dua tanggal jauh berbeda harus punya void yang berbeda

v1 = e._get_void_branches_for_date(datetime(2026, 1, 5))

v2 = e._get_void_branches_for_date(datetime(2026, 6, 15))

# Tidak harus berbeda tapi method harus return list of 2 branches

assert len(v1) == 2, f'Expected 2 void branches, got {len(v1)}'

assert len(v2) == 2, f'Expected 2 void branches, got {len(v2)}'

assert all(b in
['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']

for b in v1+v2), f'Invalid branch in void: {v1} {v2}'

run_test('Liu Yao: _get_void_branches_for_date() ada',
test_void_dynamic_method_exists)

run_test('Liu Yao: void tidak hardcoded di _assign_relatives',
test_void_not_hardcoded, critical=True)

run_test('Liu Yao: void method return 2 valid branches',
test_void_changes_by_date)

# ════════════════════════════════════════════════

# TEST GROUP P2: Medium fixes

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('GROUP P2: Medium priority fixes')

print('='*60)

def test_version_from_config():

import subprocess, os

result = subprocess.run(

['grep', '-n', "'7.0.0'", 'app/main.py'],

capture_output=True, text=True, cwd=os.getcwd()

)

# Hanya boleh ada di komentar, bukan di kode aktif

hardcoded = [l for l in result.stdout.strip().split('\n')

if l.strip() and not l.strip().startswith('#')]

assert not hardcoded, f'APP VERSION masih hardcoded di main.py:
{hardcoded}'

def test_bazi_month_uses_solar_term():

import inspect

from app.engines import bazi_engine as bze

src = inspect.getsource(bze.BaZiEngine._get_month_pillar)

assert 'get_solar_term_date' in src or 'solar_term' in src.lower(), \

'Month pillar masih tidak menggunakan solar term!'

run_test('APP_VERSION tidak hardcoded di main.py',
test_version_from_config)

run_test('Ba Zi month pillar menggunakan solar term',
test_bazi_month_uses_solar_term)

# ════════════════════════════════════════════════

# TEST GROUP INTEGRATION: End-to-end

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('GROUP INTEGRATION: End-to-end')

print('='*60)

def test_energy_service_full():

from app.services.energy_service import EnergyService

from datetime import time

class MockProfile:

birth_date = date(1985, 3, 15)

birth_time = time(8, 30)

birth_place = 'Jakarta'

gender = 'male'

longitude = 106.8

timezone_offset = 7.0

useful_god = 'Metal'

svc = EnergyService()

result = svc.calculate_full_energy(MockProfile())

score = result['consensus_score']

assert 0 <= score <= 100, f'Score out of range: {score}'

assert score != 69, 'Score masih stub 69!'

# Semua engine harus menghasilkan score yang berbeda

engines = result['engines']

scores = [v['score'] for v in engines.values()]

assert len(set(scores)) > 1, f'Semua engine score sama {scores} —
kemungkinan masih stub'

def test_dual_fusion_service():

from app.services.dual_fusion_service import DualFusionService

svc = DualFusionService()

r = svc.fuse(

personal_score=65,

market_cosmic_score=70,

useful_god='Metal',

ticker_element='Water',

)

assert 'final_score' in r

assert 0 <= r['final_score'] <= 100

assert r['alignment']['multiplier'] == 1.15, \

f'Metal→Water should be 1.15x, got {r["alignment"]["multiplier"]}'

run_test('EnergyService: full calculation, diverse scores',
test_energy_service_full)

run_test('DualFusionService: fuse() berhasil dengan alignment',
test_dual_fusion_service)

# ════════════════════════════════════════════════

# FINAL REPORT

# ════════════════════════════════════════════════

print('\n' + '='*60)

print('FINAL REPORT')

print('='*60)

print(f' PASS: {TOTAL_PASS}')

print(f' FAIL: {TOTAL_FAIL}')

print(f' TOTAL: {TOTAL_PASS + TOTAL_FAIL}')

if TOTAL_FAIL > 0:

print('\n❌ FAILED TESTS:')

for status, name, err in RESULTS:

if status == 'FAIL':

print(f' ✗ {name}')

if err:

print(f' Error: {err}')

print('\n⚠️ Selesaikan semua FAILED test sebelum deploy!')

sys.exit(1)

else:

print('\n✅ Semua test PASS! V7 siap untuk development lanjutan.')

sys.exit(0)
-----------------------------------------------------------------------

+-----------------------------------------------------------------------+
| 📌 Cara Menjalankan Master Test                                       |
|                                                                       |
| cd backend                                                            |
|                                                                       |
| python test_v7_complete.py                                            |
|                                                                       |
| Jika semua PASS, output terakhir:                                     |
|                                                                       |
| ✅ Semua test PASS! V7 siap untuk development lanjutan.               |
|                                                                       |
| Jika ada FAIL:                                                        |
|                                                                       |
| Setiap FAILED test menampilkan nama dan error message.                |
|                                                                       |
| Kembali ke Part 1/2/3 yang relevan dan perbaiki sesuai panduan.       |
|                                                                       |
| Jalankan ulang test sampai semua PASS.                                |
|                                                                       |
| Jika masih FAIL setelah mengikuti panduan:                            |
|                                                                       |
| Cek __pycache__: find backend -name '*.pyc' -delete                   |
|                                                                       |
| Cek apakah ada file .bak yang ter-load: grep -rn 'import.*bak' app/   |
|                                                                       |
| Restart server dan coba lagi                                          |
+-----------------------------------------------------------------------+
