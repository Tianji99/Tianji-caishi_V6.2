# backend/app/engines/ziwei_engine.py
# Zi Wei Dou Shu (紫微斗數) Engine
# Berdasarkan METAPHYSICS_SPEC.md Section 3

import json
import os
from datetime import datetime, time
from typing import Dict, List, Any
from ..utils.lunar_accurate import get_lunar_month_for_ziwei

STEMS   = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
BRANCHES= ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
STEM_ELEMENTS = {
    "甲":"Wood","乙":"Wood","丙":"Fire","丁":"Fire","戊":"Earth",
    "己":"Earth","庚":"Metal","辛":"Metal","壬":"Water","癸":"Water"
}

PALACES = [
    "命宮","兄弟","夫妻","子女","財帛","疾厄",
    "遷移","奴僕","官祿","田宅","福德","父母"
]
PALACE_TRADING = {
    "命宮": "Life — core personality & destiny",
    "財帛": "Wealth — direct financial fortune",
    "官祿": "Career — professional achievement",
    "福德": "Fortune — luck & wellbeing",
    "遷移": "Travel/Change — market shifts",
    "田宅": "Property — real estate, physical assets",
}

MAJOR_STARS = {
    "紫微": {"type":"Emperor","element":"Earth","trading":"Long-term wealth accumulation"},
    "天機": {"type":"Strategy","element":"Wood","trading":"Analytical trading, research-based"},
    "太陽": {"type":"Sun","element":"Fire","trading":"Public stocks, high-visibility assets"},
    "武曲": {"type":"General","element":"Metal","trading":"Financial discipline, metal sector"},
    "天同": {"type":"Harmony","element":"Water","trading":"Passive income, dividends"},
    "廉貞": {"type":"Political","element":"Fire","trading":"High-risk high-return, derivatives"},
    "天府": {"type":"Treasury","element":"Earth","trading":"Best for asset accumulation"},
    "太陰": {"type":"Moon","element":"Water","trading":"FX, liquid assets, private equity"},
    "貪狼": {"type":"Wolf","element":"Wood/Water","trading":"Speculative, crypto, high leverage"},
    "巨門": {"type":"Controversy","element":"Water","trading":"Conflict potential, caution partners"},
    "天相": {"type":"Minister","element":"Water","trading":"Support role, index funds"},
    "天梁": {"type":"Elder","element":"Earth","trading":"Blue chip, defensive, dividend"},
    "七殺": {"type":"Kills","element":"Metal","trading":"Active trader, aggressive"},
    "破軍": {"type":"Breaker","element":"Water","trading":"Turnaround plays, restructuring"},
}

SI_HUA_TABLE = {
    "甲": {"LU":"廉貞","QUAN":"破軍","KE":"武曲","JI":"太陽"},
    "乙": {"LU":"天機","QUAN":"天梁","KE":"紫微","JI":"太陰"},
    "丙": {"LU":"天同","QUAN":"天機","KE":"文昌","JI":"廉貞"},
    "丁": {"LU":"太陰","QUAN":"天同","KE":"天機","JI":"巨門"},
    "戊": {"LU":"貪狼","QUAN":"太陰","KE":"右弼","JI":"天機"},
    "己": {"LU":"武曲","QUAN":"貪狼","KE":"天梁","JI":"文曲"},
    "庚": {"LU":"太陽","QUAN":"武曲","KE":"太陰","JI":"天同"},
    "辛": {"LU":"巨門","QUAN":"太陽","KE":"文曲","JI":"文昌"},
    "壬": {"LU":"天梁","QUAN":"紫微","KE":"左輔","JI":"武曲"},
    "癸": {"LU":"破軍","QUAN":"巨門","KE":"太陰","JI":"貪狼"},
}

# Load Zi Wei star table from JSON (BUG-02 Fix)
ZIWEI_TABLE_PATH = os.path.join(os.path.dirname(__file__), '../data/ziwei_star_table.json')
try:
    with open(ZIWEI_TABLE_PATH, 'r', encoding='utf-8') as f:
        ZIWEI_DATA = json.load(f)
    ZIWEI_POS_TABLE = ZIWEI_DATA['ziwei_position_table']
    STAR_OFFSETS = ZIWEI_DATA['star_offsets_from_ziwei']
except Exception as e:
    print(f"Warning: Could not load Zi Wei star table: {e}")
    ZIWEI_POS_TABLE = {}
    STAR_OFFSETS = {}

# Star placement in Ming Gong based on lunar month (simplified mapping) - OLD, KEEP FOR COMPATIBILITY
STAR_IN_MING = {
    1:"紫微",2:"天機",3:"太陽",4:"武曲",5:"天同",6:"廉貞",
    7:"天府",8:"太陰",9:"貪狼",10:"巨門",11:"天相",12:"天梁",
}


class ZiWeiEngine:
    """Zi Wei Dou Shu Engine — Destiny Star Chart"""

    def calculate_chart(self, birth_date: datetime, birth_time,
                        gender: str, current_date: datetime) -> Dict:
        if isinstance(birth_time, datetime):
            bt = birth_time.time()
        else:
            bt = getattr(birth_time, 'time', lambda: birth_time)() \
                 if hasattr(birth_time, 'time') else birth_time

        # ✅ KODE BENAR — BUG-02 & BUG-03: Gunakan lunar day yang akurat dan sistem bintang baru
        # 1. Dapatkan data lunar yang akurat
        from ..utils.lunar_accurate import solar_to_lunar
        
        try:
            lunar_data = solar_to_lunar(birth_date.year, birth_date.month, birth_date.day)
            lunar_year = lunar_data.get("lunar_year", birth_date.year)
            lunar_month = lunar_data.get("lunar_month", 1)
            lunar_day = lunar_data.get("lunar_day", 1)
            is_leap = lunar_data.get("is_leap_month", False)
        except Exception:
            # Fallback ke approximation jika lunar_accurate gagal
            lunar_month = self._approx_lunar_month(
                birth_date.month,
                birth_year=birth_date.year,
                birth_day=birth_date.day
            )
            lunar_day = birth_date.day  # Approximation
        
        birth_hour_branch = self._get_hour_branch(bt.hour if hasattr(bt, 'hour') else 12)
        
        # 2. Hitung Ming Gong & Shen Gong dengan formula benar
        ming_gong_branch = self._get_ming_gong(lunar_month, birth_hour_branch)
        ming_gong_idx    = BRANCHES.index(ming_gong_branch)
        shen_gong_branch = self._get_shen_gong(lunar_month, birth_hour_branch)
        
        # 3. Dapatkan year stem untuk tabel Zi Wei (gunakan tahun lahir)
        birth_year_stem = self._get_year_stem(birth_date.year)
        
        # 4. Tempatkan bintang-bintang utama menggunakan tabel resmi
        star_placements = self._place_main_stars_v2(lunar_day, birth_year_stem, ming_gong_idx)
        
        # 5. Bangun 12 palaces dengan bintang yang benar
        palaces = []
        for i, palace_name in enumerate(PALACES):
            branch = BRANCHES[(ming_gong_idx + i) % 12]
            # Cari bintang yang ada di palace ini
            palace_stars = []
            for star_name, star_branch in star_placements.items():
                if star_branch == branch:
                    palace_stars.append(star_name)
            
            # Main star untuk palace (ambil yang pertama jika ada)
            main_star = palace_stars[0] if palace_stars else "天機"
            
            is_wealth = palace_name == "財帛"
            is_career = palace_name == "官祿"
            palaces.append({
                "name":      palace_name,
                "branch":    branch,
                "main_star": main_star,
                "palace_stars": palace_stars,  # Semua bintang di palace ini
                "star_info": MAJOR_STARS.get(main_star, {}),
                "rating":    self._rate_palace(palace_name, main_star),
                "is_wealth": is_wealth,
                "is_career": is_career,
            })
        
        # 6. Year Si Hua (tetap pakai tahun saat ini untuk analisis)
        current_year_stem = self._get_year_stem(current_date.year)
        si_hua = SI_HUA_TABLE.get(current_year_stem, {})
        annual_sihua = {
            "year_stem":    current_year_stem,
            "LU_star":      si_hua.get("LU","武曲"),
            "QUAN_star":    si_hua.get("QUAN","貪狼"),
            "KE_star":      si_hua.get("KE","天梁"),
            "JI_star":      si_hua.get("JI","文曲"),
            "LU_palace":    self._find_star_palace(palaces, si_hua.get("LU","")),
            "JI_palace":    self._find_star_palace(palaces, si_hua.get("JI","")),
        }
        
        # 7. Da Yun (Major Luck Period)
        age_now = current_date.year - birth_date.year
        da_yun = f"{(age_now // 10) * 10}-{(age_now // 10) * 10 + 9}"
        
        # 8. Wealth star: cari bintang di wealth palace
        wealth_star = "武曲"  # default
        for palace in palaces:
            if palace["is_wealth"] and palace["palace_stars"]:
                wealth_star = palace["palace_stars"][0]
                break
        
        # 9. Main star di Ming Gong
        main_star = star_placements.get("紫微", "紫微")  # Zi Wei star
        
        return {
            "ming_gong":    ming_gong_branch,
            "shen_gong":    shen_gong_branch,
            "main_star":    main_star,
            "palaces":      palaces,
            "annual_sihua": annual_sihua,
            "da_yun":       da_yun,
            "year_luck":    self._assess_year_luck(annual_sihua),
            "wealth_star":  wealth_star,
            "major_stars":  list(star_placements.keys()),  # Semua bintang yang ditempatkan
            "lunar_data":   {
                "lunar_year": lunar_year if 'lunar_year' in locals() else birth_date.year,
                "lunar_month": lunar_month,
                "lunar_day": lunar_day if 'lunar_day' in locals() else birth_date.day,
                "birth_year_stem": birth_year_stem
            }
        }

    def calculate_energy_score(self, chart: Dict, profile: Any = None) -> int:
        score = 50
        sihua = chart.get("annual_sihua", {})

        # 化祿 in Wealth palace = strong positive
        if sihua.get("LU_palace") == "財帛":
            score += 25
        elif sihua.get("LU_palace") in ["官祿","命宮"]:
            score += 15

        # 化忌 in Wealth palace = strong negative
        if sihua.get("JI_palace") == "財帛":
            score -= 22
        elif sihua.get("JI_palace") in ["官祿","命宮"]:
            score -= 12

        # Main star in Ming Gong quality
        main_star = chart.get("main_star","天機")
        star_ratings = {
            "紫微":+15,"天府":+12,"武曲":+10,"太陽":+8,"天同":+5,
            "天機":+3,"太陰":+3,"天相":+2,"天梁":+2,"廉貞":0,
            "貪狼":-5,"巨門":-8,"七殺":-5,"破軍":-8,
        }
        score += star_ratings.get(main_star, 0)

        return max(0, min(100, round(score)))

    def _approx_lunar_month(self, solar_month: int, birth_year: int = None, birth_day: int = None) -> int:
        """v6.2: Uses Gao Ping algorithm instead of static approximation."""
        if birth_year is not None and birth_day is not None:
            try:
                return get_lunar_month_for_ziwei(birth_year, solar_month, birth_day)
            except Exception:
                pass # fallback to approximation below
        # v6.1 fallback approximation (used only if exact calc fails)
        offset = {1:11,2:12,3:1,4:2,5:3,6:4,7:5,8:6,9:7,10:8,11:9,12:10}
        return offset.get(solar_month, solar_month)

    # BUG-02 & BUG-03 Fix Methods
    def _get_ziwei_palace(self, lunar_day: int, year_stem: str) -> int:
        """Cari posisi 紫微 dari tabel resmi berdasarkan hari lunar dan stem tahun."""
        YEAR_STEMS = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
        stem_idx = YEAR_STEMS.index(year_stem) if year_stem in YEAR_STEMS else 0
        day_key = str(lunar_day)
        row = ZIWEI_POS_TABLE.get(day_key, [0]*10)
        return row[stem_idx]

    def _calc_tianfu_position(self, ming_gong_idx: int) -> int:
        """
       天府 diposisikan SIMETRIS terhadap Ming Gong,
        bukan sebagai offset dari 紫微.
        Formula: tianfu_idx = (12 - ming_gong_idx + 2) % 12
        (子=0, 丑=1, ..., 亥=11)
        """
        return (14 - ming_gong_idx) % 12

    def _place_main_stars_v2(self, lunar_day: int, year_stem: str, ming_gong_idx: int) -> dict:
        """Tempatkan 14 bintang utama Zi Wei Dou Shu (versi benar)."""
        stars = {}
        
        # 1. Cari posisi 紫微 dari tabel
        ziwei_idx = self._get_ziwei_palace(lunar_day, year_stem)
        
        # 2. Tempatkan bintang-bintang berdasarkan offset dari 紫微
        for star_name, offset in STAR_OFFSETS.items():
            if star_name == "天府":
                # 天府 dihitung dari Ming Gong, bukan dari 紫微
                tianfu_idx = self._calc_tianfu_position(ming_gong_idx)
                stars[star_name] = BRANCHES[tianfu_idx]
            else:
                star_idx = (ziwei_idx + offset) % 12
                stars[star_name] = BRANCHES[star_idx]
        
        return stars

    def _get_hour_branch(self, hour: int) -> str:
        return BRANCHES[((hour + 1) // 2) % 12]

    def _get_ming_gong(self, lunar_month: int, hour_branch: str) -> str:
        """
        Hitung Ming Gong (命宮) berdasarkan bulan lunar dan cabang jam lahir.
        Formula Tradisional:
        Ming Gong = (寅宮 index=2) + (bulan_lunar - 1) - hour_branch_index
        Tapi dalam representasi standar BRANCHES (子=0):
        ming_index = (14 - lunar_month - hour_idx) % 12
        Derivasi:
        - 寅 adalah bulan Ba Zi ke-1 (正月=寅月)
        - Ming Gong dihitung dari 寅 ke depan sesuai bulan, lalu dikurangi jam
        - Referensi: 紫微斗數全書 — 安命身宮法
        """
        hour_idx = BRANCHES.index(hour_branch) if hour_branch in BRANCHES else 0
        # Formula resmi Zi Wei: ming = (14 - lunar_month - hour_idx) mod 12
        ming_index = (14 - lunar_month - hour_idx) % 12
        return BRANCHES[ming_index]
    
    def _get_shen_gong(self, lunar_month: int, hour_branch: str) -> str:
        """
        Hitung Shen Gong (身宮) — selalu SIMETRIS dengan Ming Gong.
        shen_index = (ming_index + 6) % 12
        """
        ming = self._get_ming_gong(lunar_month, hour_branch)
        ming_idx = BRANCHES.index(ming)
        return BRANCHES[(ming_idx + 6) % 12]

    def _get_year_stem(self, year: int) -> str:
        return STEMS[(year - 4) % 10]

    def _rate_palace(self, palace_name: str, star: str) -> int:
        base = {"財帛": 80,"官祿": 75,"命宮": 70,"福德": 65}.get(palace_name, 50)
        bonus = {"紫微":10,"天府":8,"武曲":5,"太陽":4,"天機":3,
                 "破軍":-5,"巨門":-6,"七殺":-3}.get(star, 0)
        return min(100, max(0, base + bonus))

    def _find_star_palace(self, palaces: List[Dict], star: str) -> str:
        for p in palaces:
            # Cek main_star dan palace_stars
            if p.get("main_star") == star:
                return p.get("name", "unknown")
            # Cek di array palace_stars
            palace_stars = p.get("palace_stars", [])
            if star in palace_stars:
                return p.get("name", "unknown")
        return "unknown"

    def _assess_year_luck(self, sihua: Dict) -> str:
        lu_palace = sihua.get("LU_palace","")
        ji_palace = sihua.get("JI_palace","")
        if lu_palace in ["財帛","官祿"]:
            if ji_palace not in ["財帛","官祿","命宮"]:
                return "Highly Favorable"
            return "Mixed"
        if ji_palace in ["財帛","官祿","命宮"]:
            return "Challenging"
        return "Moderately Favorable"
