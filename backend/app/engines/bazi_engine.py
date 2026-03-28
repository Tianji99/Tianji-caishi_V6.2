# backend/app/engines/bazi_engine.py
# Ba Zi (八字) Engine — Real Implementation
# Berdasarkan METAPHYSICS_SPEC.md Section 1

from datetime import datetime, time, timedelta
from typing import Dict, List, Optional, Tuple
from ..utils.hidden_stems import (
    calc_element_distribution_v2,
    calc_dm_strength_v2,
    get_useful_god_v2,
    HIDDEN_STEMS,
)

STEMS = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
BRANCHES = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]

STEM_ELEMENTS = {
    "甲":"Wood","乙":"Wood","丙":"Fire","丁":"Fire","戊":"Earth",
    "己":"Earth","庚":"Metal","辛":"Metal","壬":"Water","癸":"Water"
}
STEM_POLARITY = {
    "甲":"Yang","乙":"Yin","丙":"Yang","丁":"Yin","戊":"Yang",
    "己":"Yin","庚":"Yang","辛":"Yin","壬":"Yang","癸":"Yin"
}
BRANCH_ELEMENTS = {
    "子":"Water","丑":"Earth","寅":"Wood","卯":"Wood","辰":"Earth","巳":"Fire",
    "午":"Fire","未":"Earth","申":"Metal","酉":"Metal","戌":"Earth","亥":"Water"
}
BRANCH_ANIMALS = {
    "子":"Rat","丑":"Ox","寅":"Tiger","卯":"Rabbit","辰":"Dragon","巳":"Snake",
    "午":"Horse","未":"Goat","申":"Monkey","酉":"Rooster","戌":"Dog","亥":"Pig"
}

# Siklus musim kekuatan Day Master
SEASON_STRENGTH = {
    "Wood":  {"strong":["寅","卯"],"alive":["亥","子"],"rest":["巳","午"],"drain":["辰","戌","丑","未"],"dead":["申","酉"]},
    "Fire":  {"strong":["巳","午"],"alive":["寅","卯"],"rest":["辰","戌","丑","未"],"drain":["申","酉"],"dead":["亥","子"]},
    "Earth": {"strong":["辰","戌","丑","未"],"alive":["巳","午"],"rest":["申","酉"],"drain":["亥","子"],"dead":["寅","卯"]},
    "Metal": {"strong":["申","酉"],"alive":["辰","戌","丑","未"],"rest":["亥","子"],"drain":["寅","卯"],"dead":["巳","午"]},
    "Water": {"strong":["亥","子"],"alive":["申","酉"],"rest":["寅","卯"],"drain":["巳","午"],"dead":["辰","戌","丑","未"]},
}

# Production cycle
PRODUCES = {"Wood":"Fire","Fire":"Earth","Earth":"Metal","Metal":"Water","Water":"Wood"}
# Control cycle
CONTROLS = {"Wood":"Earth","Earth":"Water","Water":"Fire","Fire":"Metal","Metal":"Wood"}

# Month pillar stem start (untuk branch 寅=bulan1)
MONTH_STEM_START = {
    "甲":"丙","乙":"戊","丙":"庚","丁":"壬","戊":"甲",
    "己":"丙","庚":"戊","辛":"庚","壬":"壬","癸":"甲"
}

# Hour stem start (untuk branch 子=jam0)
HOUR_STEM_START = {
    "甲":"甲","乙":"丙","丙":"戊","丁":"庚","戊":"壬",
    "己":"甲","庚":"丙","辛":"戊","壬":"庚","癸":"壬"
}

# Shen Sha mapping
TIANYIGUI = {
    "甲":["丑","未"],"乙":["子","申"],"丙":["亥","酉"],"丁":["亥","酉"],
    "戊":["丑","未"],"己":["子","申"],"庚":["丑","未"],"辛":["寅","午"],
    "壬":["卯","巳"],"癸":["卯","巳"]
}
YIMA_MAP = {"寅":"申","申":"寅","巳":"亥","亥":"巳",
            "子":"午","午":"子","卯":"酉","酉":"卯",
            "辰":"戌","戌":"辰","丑":"未","未":"丑"}
CLASH_MAP = {"子":"午","午":"子","丑":"未","未":"丑","寅":"申","申":"寅",
             "卯":"酉","酉":"卯","辰":"戌","戌":"辰","巳":"亥","亥":"巳"}

# Void pairs per 60-cycle group
VOID_GROUPS = [
    (0, ["戌","亥"]),(1,["申","酉"]),(2,["午","未"]),(3,["辰","巳"]),
    (4,["寅","卯"]),(5,["子","丑"])
]


class BaZiEngine:
    """Ba Zi (八字) Engine — Four Pillars of Destiny"""

    def calculate_chart(self, birth_date: datetime, birth_time,
                        birth_place: str, gender: str,
                        longitude: float = 107.0,
                        timezone_offset: float = 7.0) -> Dict:
        # Handle birth_time sebagai datetime atau time
        if isinstance(birth_time, datetime):
            bt = birth_time.time()
        elif isinstance(birth_time, time):
            bt = birth_time
        else:
            bt = time(12, 0)

        # TST correction
        tst = self._get_tst(bt, longitude, timezone_offset)

        # Tentukan apakah sebelum 立春
        lichun_date = self._get_lichun(birth_date.year)
        before_lichun = birth_date < lichun_date

        # Hitung 4 pilar
        year_stem, year_branch = self._get_year_pillar(birth_date.year, before_lichun)
        month_stem, month_branch = self._get_month_pillar(birth_date.month, birth_date.day, birth_date.year, year_stem)
        day_stem, day_branch = self._get_day_pillar(birth_date.year, birth_date.month, birth_date.day)
        hour_stem, hour_branch = self._get_hour_pillar(tst.hour, day_stem)

        pillars = {
            "year":  {"stem": year_stem,  "branch": year_branch,
                      "element": STEM_ELEMENTS[year_stem],  "polarity": STEM_POLARITY[year_stem]},
            "month": {"stem": month_stem, "branch": month_branch,
                      "element": STEM_ELEMENTS[month_stem], "polarity": STEM_POLARITY[month_stem]},
            "day":   {"stem": day_stem,   "branch": day_branch,
                      "element": STEM_ELEMENTS[day_stem],   "polarity": STEM_POLARITY[day_stem]},
            "hour":  {"stem": hour_stem,  "branch": hour_branch,
                      "element": STEM_ELEMENTS[hour_stem],  "polarity": STEM_POLARITY[hour_stem]},
        }

        day_master_element = STEM_ELEMENTS[day_stem]

        # Element distribution
        all_stems = [year_stem, month_stem, day_stem, hour_stem]
        all_branches = [year_branch, month_branch, day_branch, hour_branch]
        elem_dist = self._calc_element_distribution(all_stems, all_branches)

        # DM strength
        dm_strength = self._calc_dm_strength(day_master_element, month_branch, all_stems, all_branches)

        # Useful / Conflict god
        useful_god   = self._get_useful_god(day_master_element, dm_strength)
        conflict_god = self._get_conflict_god(useful_god)

        # Kua number
        kua = self._calc_kua(birth_date.year, gender)
        kua_group = "East" if kua in [1, 3, 4, 9] else "West"

        # Zodiac dari year branch
        zodiac = BRANCH_ANIMALS.get(year_branch, "Unknown")

        # Shen Sha
        shen_sha = self._calc_shen_sha(day_stem, year_branch, day_branch, all_branches)

        # Luck pillars
        luck_pillars = self._calc_luck_pillars(birth_date, gender, year_stem, month_stem)

        return {
            "pillars": pillars,
            "day_master": day_stem,
            "day_master_element": day_master_element,
            "day_master_strength": dm_strength,
            "useful_god": useful_god,
            "conflict_god": conflict_god,
            "element_distribution": elem_dist,
            "kua_number": kua,
            "kua_group": kua_group,
            "zodiac": zodiac,
            "shen_sha": shen_sha,
            "luck_pillars": luck_pillars,
            "tst_correction_minutes": self._get_tst_offset(longitude, timezone_offset),
        }

    def calculate_energy_score(self, chart: Dict, current_date: datetime) -> int:
        """Hitung energy score Ba Zi 0-100 untuk tanggal tertentu"""
        useful = chart.get("useful_god", "Metal")
        conflict = chart.get("conflict_god", "Fire")
        dm_elem = chart.get("day_master_element", "Metal")
        shen_sha = chart.get("shen_sha", [])

        # Dapatkan elemen hari ini
        day_stem_today, day_branch_today = self._get_day_pillar(
            current_date.year, current_date.month, current_date.day
        )
        day_elem_today = STEM_ELEMENTS[day_stem_today]
        branch_elem_today = BRANCH_ELEMENTS[day_branch_today]

        score = 50

        # Elemen hari selaras dengan useful god
        if day_elem_today == useful:
            score += 20
        elif PRODUCES.get(day_elem_today) == useful:
            score += 10
        elif day_elem_today == conflict:
            score -= 18
        elif CONTROLS.get(day_elem_today) == useful:
            score -= 8

        # Branch hari
        if branch_elem_today == useful:
            score += 8
        elif branch_elem_today == conflict:
            score -= 8

        # Luck pillar alignment
        lp = chart.get("luck_pillars", {})
        lp_stem = lp.get("active_stem", "")
        if lp_stem and STEM_ELEMENTS.get(lp_stem) == useful:
            score += 10

        # Shen Sha modifiers
        if "空亡" in shen_sha:
            score -= 20
        if "天乙貴人" in shen_sha:
            score += 10
        if "驛馬" in shen_sha:
            score += 5
        if "羊刃" in shen_sha:
            score -= 5

        # Clash penalty jika hari clash dengan day branch lahir
        day_branch_birth = chart["pillars"]["day"]["branch"]
        if CLASH_MAP.get(day_branch_birth) == day_branch_today:
            score -= 12

        return max(0, min(100, round(score)))

    # ── Private Methods ──────────────────────────────────

    def _get_tst(self, local_time: time, longitude: float, tz_offset: float) -> time:
        standard_meridian = tz_offset * 15
        diff_minutes = (longitude - standard_meridian) * 4
        dt = datetime(2000, 1, 1, local_time.hour, local_time.minute)
        dt += timedelta(minutes=diff_minutes)
        return dt.time()

    def _get_tst_offset(self, longitude: float, tz_offset: float) -> int:
        return round((longitude - tz_offset * 15) * 4)

    def _get_lichun(self, year: int) -> datetime:
        """Approx 立春 = 4 Februari (akurat ±1 hari)"""
        return datetime(year, 2, 4)

    def _gregorian_to_jdn(self, year: int, month: int, day: int) -> int:
        a = (14 - month) // 12
        y = year + 4800 - a
        m = month + 12 * a - 3
        return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045

    def _get_year_pillar(self, year: int, before_lichun: bool) -> Tuple[str, str]:
        eff_year = year - 1 if before_lichun else year
        idx = (eff_year - 4) % 60
        return STEMS[idx % 10], BRANCHES[idx % 12]

    def _get_month_pillar(self, month: int, day: int, year: int, year_stem: str) -> Tuple[str, str]:
        """
        Hitung bulan Ba Zi berdasarkan solar term boundary yang akurat.
        Menggunakan get_solar_term_date() dari lunar_accurate.py.
        Solar terms yang relevan per bulan Gregorian:
        Feb→寅: 立春 | Mar→卯: 驚蟄 | Apr→辰: 清明
        May→巳: 立夏 | Jun→午: 芒種 | Jul→未: 小暑
        Aug→申: 立秋 | Sep→酉: 白露 | Oct→戌: 寒露
        Nov→亥: 立冬 | Dec→子: 大雪 | Jan→丑: 小寒
        """
        # Solar term yang menandai AWAL setiap bulan Ba Zi
        MONTH_START_TERMS = {
            2: '立春', 3: '驚蟄', 4: '清明', 5: '立夏',
            6: '芒種', 7: '小暑', 8: '立秋', 9: '白露',
            10: '寒露', 11: '立冬', 12: '大雪', 1: '小寒',
        }
        ba_zi_month = month
        ba_zi_year = year
        
        try:
            from ..utils.lunar_accurate import get_solar_term_date
            term_name = MONTH_START_TERMS.get(month)
            if term_name:
                term_date = get_solar_term_date(year, term_name)
                # Jika hari lahir SEBELUM solar term bulan ini,
                # berarti masih dalam bulan Ba Zi sebelumnya
                if day < term_date.day:
                    ba_zi_month = month - 1
                    if ba_zi_month == 0:
                        ba_zi_month = 12
                        ba_zi_year = year - 1
        except Exception:
            # Fallback: gunakan cutoff hari ke-6 jika solar term gagal
            if day < 6:
                ba_zi_month = month - 1
                if ba_zi_month == 0:
                    ba_zi_month = 12
                    ba_zi_year = year - 1
        
        # Map Gregorian month to Ba Zi month index (寅=0 di Feb)
        month_map = {1:11, 2:0, 3:1, 4:2, 5:3, 6:4, 7:5, 8:6, 9:7, 10:8, 11:9, 12:10}
        m_idx = month_map.get(ba_zi_month, 0)
        
        # Hitung month stem berdasarkan year stem
        start_stem = MONTH_STEM_START[year_stem]
        s_idx = STEMS.index(start_stem)
        month_stem = STEMS[(s_idx + m_idx) % 10]
        month_branch = BRANCHES[(2 + m_idx) % 12]
        
        return month_stem, month_branch


    def _get_day_pillar(self, year: int, month: int, day: int) -> Tuple[str, str]:
        jdn = self._gregorian_to_jdn(year, month, day)
        # Reference: JDN 2450084 = 1 Jan 1996 = 甲子 (index 0)
        day_idx = (jdn - 2450084 + 40) % 60
        return STEMS[day_idx % 10], BRANCHES[day_idx % 12]

    def _get_hour_pillar(self, tst_hour: int, day_stem: str) -> Tuple[str, str]:
        # Setiap 2 jam = 1 branch, mulai dari 子(23-1)
        branch_idx = ((tst_hour + 1) // 2) % 12
        start_stem = HOUR_STEM_START[day_stem]
        s_idx = STEMS.index(start_stem)
        hour_stem = STEMS[(s_idx + branch_idx) % 10]
        hour_branch = BRANCHES[branch_idx]
        return hour_stem, hour_branch

    def _calc_element_distribution(self, stems: List[str], branches: List[str]) -> Dict:
        """v6.2: Upgraded to use hidden stems for accuracy (was v6.1 surface-only)."""
        return calc_element_distribution_v2(stems, branches)

    def _calc_dm_strength(self, dm_elem: str, month_branch: str,
                           stems: List[str], branches: List[str]) -> str:
        """v6.2: Includes hidden stems in DM strength calculation."""
        return calc_dm_strength_v2(dm_elem, month_branch, stems, branches)

    def _get_useful_god(self, dm_elem: str, strength: str) -> str:
        # ✅ KODE BENAR — GANTI DENGAN INI
        # Relasi Lima Elemen (五行生克)
        PRODUCES = {  # A produces B: PRODUCES[A] = B
            'Wood': 'Fire', 'Fire': 'Earth', 'Earth': 'Metal',
            'Metal': 'Water', 'Water': 'Wood'
        }
        CONTROLS = {  # A controls B: CONTROLS[A] = B
            'Wood': 'Earth', 'Earth': 'Water', 'Water': 'Fire',
            'Fire': 'Metal', 'Metal': 'Wood'
        }
        # MOTHER element = elemen yang MENGHASILKAN DM (印星)
        # Misal DM=Water → Mother=Metal (Metal produces Water)
        MOTHER = {v: k for k, v in PRODUCES.items()}
        # {Fire:Wood, Earth:Fire, Metal:Earth, Water:Metal, Wood:Water}
        if strength == "weak":
            # DM lemah butuh SUPPORT → gunakan Mother/印星
            return MOTHER.get(dm_elem, 'Metal')
        elif strength == "strong":
            # DM kuat perlu OUTLET → gunakan apa yang DM hasilkan (食傷)
            return PRODUCES.get(dm_elem, 'Fire')
        else:  # balanced
            # DM balanced → gunakan 財星 (apa yang DM controls)
            return CONTROLS.get(dm_elem, 'Earth')

    def _get_conflict_god(self, useful_god: str) -> str:
        return CONTROLS.get(useful_god, "Water")

    def _calc_kua(self, birth_year: int, gender: str) -> int:
        digits = sum(int(d) for d in str(birth_year))
        while digits > 9:
            digits = sum(int(d) for d in str(digits))
        if gender.lower() in ["male", "m", "pria", "laki"]:
            kua = (10 - digits) % 9 if birth_year < 2000 else (9 - digits) % 9
        else:
            kua = (digits + 5) % 9 if birth_year < 2000 else (digits + 6) % 9
        return 9 if kua == 0 else kua

    def _calc_shen_sha(self, day_stem: str, year_branch: str,
                        day_branch: str, all_branches: List[str]) -> List[str]:
        result = []
        # 天乙貴人
        tiangui = TIANYIGUI.get(day_stem, [])
        if any(b in tiangui for b in all_branches):
            result.append("天乙貴人")
        # 驛馬 (Travel Horse) — dari year branch
        yima_target = YIMA_MAP.get(year_branch)
        if yima_target and yima_target in all_branches:
            result.append("驛馬")
        # 空亡 (Void)
        day_idx = (STEMS.index(day_stem) + 0) % 60
        group_idx = day_idx // 10
        if group_idx < len(VOID_GROUPS):
            void_branches = VOID_GROUPS[group_idx][1]
            if any(b in void_branches for b in all_branches):
                result.append("空亡")
        # 羊刃 (Goat Blade) — Yang stem DM → next branch
        yang_stems = ["甲","丙","戊","庚","壬"]
        if day_stem in yang_stems:
            blade_map = {"甲":"卯","丙":"午","戊":"午","庚":"酉","壬":"子"}
            blade = blade_map.get(day_stem)
            if blade and blade in all_branches:
                result.append("羊刃")
        return result

    def _calc_luck_pillars(self, birth_date: datetime, gender: str,
                            year_stem: str, month_stem: str) -> Dict:
        # ✅ KODE BENAR — GANTI DENGAN INI (BUG-07 & BUG-08)
        # Parameter: birth_date, gender, year_stem, month_stem
        # Kita perlu month_branch dan perhitungan solar term
        
        # Dapatkan month_branch dari birth_date dan year_stem
        month_stem, month_branch = self._get_month_pillar(
            birth_date.month, birth_date.day, birth_date.year, year_stem
        )
        
        # Import untuk perhitungan solar term
        from ..utils.lunar_accurate import get_next_solar_term, get_prev_solar_term
        
        BRANCHES = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
        STEMS = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
        YANG_STEMS = ['甲','丙','戊','庚','壬']
        
        # Tentukan arah Luck Pillar (顺逆)
        year_yang = year_stem in YANG_STEMS
        male = gender.lower() in ['male', 'm', 'pria', 'laki']
        forward = (male and year_yang) or (not male and not year_yang)
        
        # Hitung usia masuk LP dari solar term distance (3 hari = 1 tahun)
        try:
            if forward:
                term_dt = get_next_solar_term(birth_date)
                days = (term_dt - birth_date).days
            else:
                term_dt = get_prev_solar_term(birth_date)
                days = (birth_date - term_dt).days
            start_age = round(days / 3.0)  # 3 hari = 1 tahun besar
        except Exception:
            # Fallback jika lunar_accurate tidak tersedia
            start_age = 3
        
        # Branch dan Stem dimulai dari month pillar, maju/mundur
        month_branch_idx = BRANCHES.index(month_branch)
        month_stem_idx = STEMS.index(month_stem)
        
        luck_pillars = []
        for i in range(1, 9):  # 8 luck pillars
            if forward:
                b_idx = (month_branch_idx + i) % 12
                s_idx = (month_stem_idx + i) % 10
            else:
                b_idx = (month_branch_idx - i) % 12
                s_idx = (month_stem_idx - i) % 10
            
            age = start_age + (i - 1) * 10
            luck_pillars.append({
                'stem': STEMS[s_idx],
                'branch': BRANCHES[b_idx],
                'age': age,
                'end_age': age + 9
            })
        
        # Hitung pillar aktif berdasarkan usia saat ini
        age_now = datetime.now().year - birth_date.year
        active_pillar = None
        for pillar in luck_pillars:
            if pillar['age'] <= age_now <= pillar['end_age']:
                active_pillar = pillar
                break
        
        if active_pillar:
            active_stem = active_pillar['stem']
            active_branch = active_pillar['branch']
        else:
            # Fallback jika tidak ada yang cocok
            active_stem = month_stem
            active_branch = month_branch
        
        return {
            "active_stem": active_stem,
            "active_branch": active_branch,
            "active_element": STEM_ELEMENTS[active_stem],
            "age_range": f"{age_now//10*10}-{(age_now//10*10)+9}",
            "pillars": luck_pillars
        }
