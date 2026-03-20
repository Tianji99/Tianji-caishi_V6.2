#!/usr/bin/env python3
# backend/test_import.py
# Script untuk validasi semua engine bisa di-import dengan benar
# Jalankan: cd backend && source venv/bin/activate && python test_import.py

import sys, traceback

results = []

def test(name, fn):
    try:
        fn()
        results.append(("PASS", name))
        print(f"  ✓ {name}")
    except Exception as e:
        results.append(("FAIL", name, str(e)))
        print(f"  ✗ {name}: {e}")
        traceback.print_exc()

print("\n=== TianJi Engine Import Test ===\n")

test("BaZi import", lambda: __import__("app.engines.bazi_engine", fromlist=["BaZiEngine"]))
test("QiMen import", lambda: __import__("app.engines.qimen_engine", fromlist=["QiMenEngine"]))
test("ZiWei import", lambda: __import__("app.engines.ziwei_engine", fromlist=["ZiWeiEngine"]))
test("FengShui import", lambda: __import__("app.engines.fengshui_engine", fromlist=["FengShuiEngine"]))
test("LiuYao import", lambda: __import__("app.engines.liuyao_engine", fromlist=["LiuYaoEngine"]))
test("Almanac import", lambda: __import__("app.engines.almanac_engine", fromlist=["AlmanacEngine"]))
test("EnergyService import", lambda: __import__("app.services.energy_service", fromlist=["EnergyService"]))
test("SignalService import", lambda: __import__("app.services.signal_service", fromlist=["SignalService"]))

print("\n=== Engine Calculation Test ===\n")

from datetime import datetime, time

def test_bazi():
    from app.engines.bazi_engine import BaZiEngine
    e = BaZiEngine()
    chart = e.calculate_chart(datetime(1985, 3, 15), time(8, 30), "Jakarta", "male")
    assert chart["day_master"] in ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"], "Invalid day master"
    score = e.calculate_energy_score(chart, datetime.now())
    assert 0 <= score <= 100, f"Score out of range: {score}"
    assert score != 69, "Score masih hardcoded 69 — engine tidak bekerja!"
    print(f"    Ba Zi score: {score}, Day Master: {chart['day_master']} ({chart['day_master_element']})")

def test_qimen():
    from app.engines.qimen_engine import QiMenEngine
    e = QiMenEngine()
    chart = e.calculate_chart(datetime.now(), datetime.now().time())
    assert chart["gate"] in ["休門","生門","傷門","杜門","景門","死門","驚門","開門"], "Invalid gate"
    score = e.calculate_energy_score(chart)
    assert 0 <= score <= 100
    print(f"    Qi Men score: {score}, Gate: {chart['gate']}, Star: {chart['star']}")

def test_ziwei():
    from app.engines.ziwei_engine import ZiWeiEngine
    e = ZiWeiEngine()
    chart = e.calculate_chart(datetime(1985, 3, 15), time(8, 30), "male", datetime.now())
    assert chart["main_star"], "No main star"
    score = e.calculate_energy_score(chart)
    assert 0 <= score <= 100
    print(f"    Zi Wei score: {score}, Main Star: {chart['main_star']}, Year Luck: {chart['year_luck']}")

def test_liuyao():
    from app.engines.liuyao_engine import LiuYaoEngine
    e = LiuYaoEngine()
    chart = e.cast_hexagram(datetime.now(), datetime.now().time())
    assert 1 <= chart["hexagram"] <= 64, "Invalid hexagram"
    score = e.calculate_energy_score(chart)
    assert 0 <= score <= 100
    print(f"    Liu Yao score: {score}, Hexagram: {chart['hexagram_name']}")

def test_almanac():
    from app.engines.almanac_engine import AlmanacEngine
    e = AlmanacEngine()
    chart = e.calculate_chart(datetime.now())
    assert chart["day_officer"] in ["建","除","滿","平","定","執","破","危","成","收","開","閉"]
    modifier = e.calculate_modifier(chart)
    assert -20 <= modifier <= 20
    print(f"    Almanac officer: {chart['day_officer']}, modifier: {modifier:+d}")

def test_energy_service():
    from app.services.energy_service import EnergyService
    svc = EnergyService()
    class MockProfile:
        birth_date = datetime(1985, 3, 15).date()
        birth_time = time(8, 30)
        birth_place = "Jakarta"
        gender = "male"
        longitude = 106.8
        timezone_offset = 7.0
        useful_god = "Metal"
    result = svc.calculate_full_energy(MockProfile())
    score = result["consensus_score"]
    assert 0 <= score <= 100
    assert score != 69, f"Score masih 69 — stub belum diganti! Score: {score}"
    print(f"    Consensus score: {score}, Signal: {result['signal']['signal']}")
    print(f"    Trend: {result['trend']}")
    print(f"    Veto: {result['veto']['is_vetoed']}")
    engines = result["engines"]
    scores = [v['score'] for v in engines.values()]
    assert not all(s == scores[0] for s in scores), "Semua engine score sama — kemungkinan masih stub!"
    scores_str = ', '.join(f"{k}={v['score']}" for k,v in engines.items())
    print(f"    Engine scores: {scores_str}")

test("Ba Zi calculation", test_bazi)
test("Qi Men calculation", test_qimen)
test("Zi Wei calculation", test_ziwei)
test("Liu Yao calculation", test_liuyao)
test("Almanac calculation", test_almanac)
test("Full Energy Service", test_energy_service)

print("\n=== Results ===")
passed = sum(1 for r in results if r[0] == "PASS")
failed = sum(1 for r in results if r[0] == "FAIL")
print(f"  PASS: {passed} | FAIL: {failed} | TOTAL: {len(results)}")

if failed > 0:
    print("\nFailed tests:")
    for r in results:
        if r[0] == "FAIL":
            print(f"  ✗ {r[1]}: {r[2] if len(r) > 2 else ''}")
    sys.exit(1)
else:
    print("\n✓ Semua test pass — engine siap digunakan!")
    sys.exit(0)
