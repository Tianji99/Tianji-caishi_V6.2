# backend/app/engines/qimen_engine.py
# Qi Men Dun Jia (奇門遁甲) Engine — Real Implementation
# Berdasarkan METAPHYSICS_SPEC.md Section 2

import json, os
from datetime import datetime, time
from typing import Dict, List, Tuple, Any

STEMS   = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
BRANCHES= ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]

# Gate definitions
GATES = {
    "休門": {"element":"Water","direction":"N","palace":1,"score":65,"trading":"Hold & plan"},
    "生門": {"element":"Earth","direction":"NE","palace":8,"score":90,"trading":"BEST: buy & invest"},
    "傷門": {"element":"Wood","direction":"E","palace":3,"score":50,"trading":"Aggressive action"},
    "杜門": {"element":"Wood","direction":"SE","palace":4,"score":40,"trading":"Obstruction"},
    "景門": {"element":"Fire","direction":"S","palace":9,"score":55,"trading":"Communication"},
    "死門": {"element":"Earth","direction":"SW","palace":2,"score":10,"trading":"AVOID all trades"},
    "驚門": {"element":"Metal","direction":"W","palace":7,"score":30,"trading":"Shock & surprise"},
    "開門": {"element":"Metal","direction":"NW","palace":6,"score":80,"trading":"Opportunity"},
}

STARS = {
    "天蓬":"Water",  "天芮":"Earth", "天冲":"Wood",
    "天輔":"Wood",   "天禽":"Earth", "天心":"Metal",
    "天柱":"Metal",  "天任":"Earth", "天英":"Fire",
}
STAR_SCORES = {
    "天輔":85,"天心":80,"天任":75,"天英":65,"天冲":60,
    "天禽":55,"天柱":35,"天芮":30,"天蓬":15
}
DEITIES = ["值符","螣蛇","太陰","六合","白虎","玄武","九地","九天"]
DEITY_SCORES = {
    "值符":95,"九天":85,"六合":75,"太陰":60,
    "九地":55,"白虎":35,"玄武":25,"螣蛇":10
}

# Palace layout (number → position)
PALACE_POSITIONS = {
    1:"N",2:"SW",3:"E",4:"SE",5:"Center",6:"NW",7:"W",8:"NE",9:"S"
}
PALACE_ELEMENTS = {
    1:"Water",2:"Earth",3:"Wood",4:"Wood",
    5:"Earth",6:"Metal",7:"Metal",8:"Earth",9:"Fire"
}

# Gate sequence by palace (fixed positions)
GATE_BY_PALACE = {
    1:"休門",2:"死門",3:"傷門",4:"杜門",
    6:"開門",7:"驚門",8:"生門",9:"景門"
}
# Star sequence (original positions before movement)
STAR_SEQUENCE = ["天蓬","天芮","天冲","天輔","天禽","天心","天柱","天任","天英"]

# Deity start positions (values符 starts at the Ju palace)
DEITY_SEQUENCE = DEITIES  # 8 deities rotate


class QiMenEngine:
    """Qi Men Dun Jia Engine — Strategic Timing"""

    def __init__(self):
        self._ju_table = self._load_ju_table()

    def _load_ju_table(self) -> Dict:
        """Load pre-computed Ju table or use simplified calculation"""
        table_path = os.path.join(os.path.dirname(__file__),
                                   '..', '..', 'data', 'qimen_ju_table.json')
        try:
            with open(table_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}

    def calculate_chart(self, query_date: datetime, query_time) -> Dict:
        if isinstance(query_time, datetime):
            qt = query_time.time()
        elif isinstance(query_time, time):
            qt = query_time
        else:
            qt = datetime.now().time()

        # Tentukan Yang/Yin Dun
        is_yang_dun = self._is_yang_dun(query_date)

        # Hitung Ju number (1-9)
        ju = self._get_ju_number(query_date, is_yang_dun)

        # Tentukan hour branch
        hour_branch = self._get_hour_branch(qt.hour)
        hour_branch_idx = BRANCHES.index(hour_branch)

        # Hitung posisi gate aktif berdasarkan Ju dan jam
        active_palace = self._get_active_palace(ju, hour_branch_idx, is_yang_dun)
        active_gate   = GATE_BY_PALACE.get(active_palace, "景門")

        # Hitung star di palace aktif
        star_offset = (hour_branch_idx + (ju - 1)) % 9
        active_star = STAR_SEQUENCE[star_offset]

        # Deity di palace aktif
        deity_offset = (active_palace - 1) % 8
        active_deity = DEITY_SEQUENCE[deity_offset]

        # Buat full 9-palace grid
        palace_grid = self._build_palace_grid(ju, hour_branch_idx, is_yang_dun)

        # Best trading windows hari ini
        best_windows = self._get_best_windows(query_date, is_yang_dun, ju)
        
        # ✅ KODE BENAR — BUG-06: Hitung Xun Shou (旬首) dan Void Branches
        day_stem, day_branch = self._get_day_stem_branch(query_date)
        xun_shou_data = self._get_xun_shou(day_stem, day_branch)

        return {
            "gate":       active_gate,
            "star":       active_star,
            "deity":      active_deity,
            "palace":     active_palace,
            "direction":  PALACE_POSITIONS.get(active_palace, "N"),
            "ju_number":  ju,
            "is_yang_dun": is_yang_dun,
            "formation":  self._get_formation_name(active_gate, active_star, active_deity),
            "pattern":    self._assess_pattern(active_gate, active_star, active_deity),
            "palace_grid": palace_grid,
            "best_windows": best_windows,
            "gate_info":  GATES.get(active_gate, {}),
            "xun_shou":   xun_shou_data,
        }

    def calculate_energy_score(self, chart: Dict, profile: Any = None) -> int:
        gate  = chart.get("gate", "景門")
        star  = chart.get("star", "天禽")
        deity = chart.get("deity", "九地")

        gate_score  = GATES.get(gate, {}).get("score", 50)
        star_score  = STAR_SCORES.get(star, 50)
        deity_score = DEITY_SCORES.get(deity, 50)

        base = gate_score * 0.40 + star_score * 0.30 + deity_score * 0.30

        # Bonus jika gate element selaras dengan user useful god
        if profile:
            useful = getattr(profile, 'useful_god', None)
            gate_elem = GATES.get(gate, {}).get("element", "")
            from .bazi_engine import PRODUCES, CONTROLS
            if gate_elem == useful:
                base += 8
            elif PRODUCES.get(gate_elem) == useful:
                base += 4
            elif CONTROLS.get(gate_elem) == useful:
                base -= 8

        return max(0, min(100, round(base)))

    # ── Private ───────────────────────────────────────

    def _is_yang_dun(self, date: datetime) -> bool:
        """Spring Equinox (Mar 20) → Autumn Equinox (Sep 23) = Yang Dun"""
        month = date.month
        day   = date.day
        if month > 3 and month < 9: return True
        if month == 3 and day >= 20: return True
        if month == 9 and day < 23:  return True
        return False

    # ✅ KODE BENAR — BUG-06: Xun Shou (旬首) Implementation
    def _get_xun_shou(self, day_stem: str, day_branch: str) -> dict:
        """
        Hitung 旬首 (Xun Shou) dari stem dan branch hari.
        旬首 = stem kepala dasarian (selalu 甲, 乙... tergantung siklus 60 jiazi).
        Metode: Hitung posisi dalam siklus 60 jiazi, lalu cari kepala dasarian.
        Setiap 10 posisi dimulai dari stem 甲,乙,丙,丁,戊 + branch tertentu.
        """
        stem_idx = STEMS.index(day_stem) if day_stem in STEMS else 0
        branch_idx = BRANCHES.index(day_branch) if day_branch in BRANCHES else 0
        
        # Cari posisi dalam siklus 60 jiazi
        jiazi_pos = -1
        for pos in range(60):
            if pos % 10 == stem_idx and pos % 12 == branch_idx:
                jiazi_pos = pos
                break
        
        if jiazi_pos == -1:
            jiazi_pos = stem_idx  # fallback
        
        # Xun Shou = awal dasarian = jiazi_pos // 10 * 10
        xun_start = (jiazi_pos // 10) * 10
        xun_stem_idx = xun_start % 10
        xun_branch_idx = xun_start % 12
        
        return {
            'stem': STEMS[xun_stem_idx],
            'branch': BRANCHES[xun_branch_idx],
            'xun_name': STEMS[xun_stem_idx] + BRANCHES[xun_branch_idx],  # e.g. '甲子'
            'void_branches': self._get_void_branches_from_xun(xun_start),
            'jiazi_position': jiazi_pos,
            'xun_start_position': xun_start
        }
    
    def _get_void_branches_from_xun(self, xun_start: int) -> list:
        """
        Hitung 空亡 (Void Branches) dari posisi 旬首.
        Setiap 旬 memiliki 2 branch yang 'kosong' (tidak ada stem yang menempatinya).
        Posisi void = branch index 10 dan 11 relatif dari xun_start branch.
        """
        xun_branch_start = xun_start % 12
        void1 = BRANCHES[(xun_branch_start + 10) % 12]
        void2 = BRANCHES[(xun_branch_start + 11) % 12]
        return [void1, void2]
    
    def _calc_ju_number_from_jdn(self, date_obj: datetime) -> tuple:
        """
        Hitung Ju Number dari tanggal menggunakan Julian Day Number.
        Return: (ju_number: int 1-9, is_yang_dun: bool)
        """
        from datetime import date
        
        # Epoch referensi: 冬至 (Winter Solstice) 2020-12-21 = Yang Dun Ju 1 start
        YANG_EPOCH = date(2020, 12, 21)
        # Epoch referensi: 夏至 (Summer Solstice) 2021-06-21 = Yin Dun Ju 1 start
        YIN_EPOCH = date(2021, 6, 21)
        
        target = date_obj if isinstance(date_obj, date) else date_obj.date()
        
        # Hitung jarak dari kedua epoch
        days_yang = (target - YANG_EPOCH).days % 180  # 180 hari = 20 siklus Ju
        days_yin  = (target - YIN_EPOCH).days % 180
        
        # Tentukan apakah dalam phase Yang atau Yin
        # Yang Dun: 冬至 → 夏至 (approximately Dec-Jun)
        month = target.month
        is_yang = month in [12, 1, 2, 3, 4, 5] or (month == 6 and target.day < 21)
        
        # Ju Number: 1 siklus Ju = 9 hari (3 stems × 3 days each)
        days_from_epoch = days_yang if is_yang else days_yin
        ju_number = (days_from_epoch // 9) % 9 + 1
        
        return ju_number, is_yang
    
    def _get_day_stem_branch(self, date: datetime) -> tuple:
        """
        Hitung Day Stem dan Branch dari tanggal Gregorian.
        Menggunakan formula: JDN 2450084 = 1 Jan 1996 = 甲子 (index 0).
        """
        # Konversi ke Julian Day Number (simplified)
        a = (14 - date.month) // 12
        y = date.year + 4800 - a
        m = date.month + 12 * a - 3
        
        # Formula Julian Day Number
        jdn = date.day + ((153 * m + 2) // 5) + 365 * y + (y // 4) - (y // 100) + (y // 400) - 32045
        
        # Reference: JDN 2450084 = 1 Jan 1996 = 甲子 (index 0)
        reference_jdn = 2450084
        day_idx = (jdn - reference_jdn + 40) % 60  # +40 untuk offset ke tahun 2020-an
        
        stem_idx = day_idx % 10
        branch_idx = day_idx % 12
        
        return STEMS[stem_idx], BRANCHES[branch_idx]

    def _get_ju_number(self, date: datetime, is_yang_dun: bool) -> int:
        """Hitung Ju Number dengan prioritas: tabel → JDN calculation → fallback ordinal"""
        # Coba dari tabel terlebih dahulu
        key = f"{date.month}_{date.day // 6}_{1 if is_yang_dun else 0}"
        if key in self._ju_table:
            return self._ju_table[key]
        
        # ✅ KODE BENAR — BUG-06: Gunakan JDN-based calculation sebagai fallback yang lebih akurat
        try:
            ju_number, calculated_yang = self._calc_ju_number_from_jdn(date)
            # Gunakan calculated_yang jika berbeda dari parameter is_yang_dun?
            # Untuk konsistensi, gunakan parameter is_yang_dun yang diberikan
            # Tapi jika tabel tidak ada, kemungkinan perhitungan JDN lebih akurat
            return ju_number
        except Exception:
            # Fallback ultimate: hitung dari ordinal hari (v6.1 logic)
            day_of_year = date.timetuple().tm_yday
            if is_yang_dun:
                return ((day_of_year - 1) % 9) + 1
            else:
                return 9 - ((day_of_year - 1) % 9)

    def _get_hour_branch(self, hour: int) -> str:
        branch_idx = ((hour + 1) // 2) % 12
        return BRANCHES[branch_idx]

    def _get_active_palace(self, ju: int, hour_idx: int, is_yang_dun: bool) -> int:
        """Gate of Heaven (值符) starts at Ju palace, moves per hour"""
        if is_yang_dun:
            offset = hour_idx % 9
        else:
            offset = -(hour_idx % 9)
        palace = ((ju - 1 + offset) % 9) + 1
        # ✅ KODE BENAR — BUG-05: Palace 5 redirect berdasarkan Yang/Yin Dun
        if palace == 5:
            return 2 if is_yang_dun else 8  # Yang→2 (坤), Yin→8 (艮)
        return palace

    def _build_palace_grid(self, ju: int, hour_idx: int, is_yang_dun: bool) -> List[Dict]:
        grid = []
        for palace in range(1, 10):
            if palace == 5:
                grid.append({
                    "palace": 5, "position": "Center",
                    "element": "Earth", "gate": None,
                    "star": "天禽", "deity": None, "is_active": False
                })
                continue
            p_offset = (palace - 1 + hour_idx) % 9
            star  = STAR_SEQUENCE[p_offset]
            deity_idx = (palace + hour_idx) % 8
            deity = DEITY_SEQUENCE[deity_idx]
            is_active = (palace == self._get_active_palace(ju, hour_idx, is_yang_dun))
            grid.append({
                "palace":    palace,
                "position":  PALACE_POSITIONS.get(palace, ""),
                "element":   PALACE_ELEMENTS.get(palace, "Earth"),
                "gate":      GATE_BY_PALACE.get(palace),
                "star":      star,
                "deity":     deity,
                "is_active": is_active,
            })
        return grid

    def _get_best_windows(self, date: datetime, is_yang_dun: bool, ju: int) -> List[str]:
        windows = []
        for hour in range(0, 24, 2):
            hour_branch = self._get_hour_branch(hour)
            hour_idx = BRANCHES.index(hour_branch)
            palace = self._get_active_palace(ju, hour_idx, is_yang_dun)
            gate   = GATE_BY_PALACE.get(palace, "景門")
            score  = GATES.get(gate, {}).get("score", 50)
            if score >= 65:
                label = "★★★★" if score >= 85 else "★★★"
                windows.append(f"{hour:02d}:00-{hour+2:02d}:00 [{gate} {label} score:{score}]")
        return windows[:4]  # max 4 windows

    def _get_formation_name(self, gate: str, star: str, deity: str) -> str:
        special = {
            ("生門","天輔","值符"): "三奇得使 (Three Wonders)",
            ("開門","天心","九天"): "飛鳥跌穴 (Flying Bird)",
            ("死門","天蓬","螣蛇"): "龍逃走穴 (Dragon Escape)",
        }
        return special.get((gate, star, deity), f"{gate}+{star}+{deity}")

    def _assess_pattern(self, gate: str, star: str, deity: str) -> str:
        gate_score  = GATES.get(gate, {}).get("score", 50)
        star_score  = STAR_SCORES.get(star, 50)
        deity_score = DEITY_SCORES.get(deity, 50)
        avg = (gate_score + star_score + deity_score) / 3
        if avg >= 75: return "Highly Favorable"
        if avg >= 60: return "Favorable"
        if avg >= 45: return "Neutral"
        if avg >= 30: return "Unfavorable"
        return "Highly Unfavorable"
