# backend/app/engines/liuyao_engine.py
# Liu Yao (六爻) Engine — I Ching Divination
# Berdasarkan METAPHYSICS_SPEC.md Section 5

from datetime import datetime, time
from typing import Dict, List, Any
import hashlib as _hashlib

BRANCHES       = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
BRANCH_ELEMENTS= {"子":"Water","丑":"Earth","寅":"Wood","卯":"Wood","辰":"Earth",
                   "巳":"Fire","午":"Fire","未":"Earth","申":"Metal","酉":"Metal","戌":"Earth","亥":"Water"}
PRODUCES = {"Wood":"Fire","Fire":"Earth","Earth":"Metal","Metal":"Water","Water":"Wood"}
CONTROLS = {"Wood":"Earth","Earth":"Water","Water":"Fire","Fire":"Metal","Metal":"Wood"}

HEXAGRAM_NAMES = {
    1:"乾 Creative",2:"坤 Receptive",3:"屯 Difficulty",4:"蒙 Ignorance",
    5:"需 Waiting",6:"訟 Conflict",7:"師 Army",8:"比 Union",
    9:"小畜 Taming",10:"履 Treading",11:"泰 Peace",12:"否 Standstill",
    13:"同人 Fellowship",14:"大有 Great Having",15:"謙 Modesty",16:"豫 Enthusiasm",
    17:"隨 Following",18:"蠱 Decay",19:"臨 Approach",20:"觀 Contemplation",
    21:"噬嗑 Biting",22:"賁 Grace",23:"剥 Splitting",24:"復 Return",
    25:"無妄 Innocence",26:"大畜 Great Taming",27:"頤 Nourishment",28:"大過 Great Excess",
    29:"坎 Water",30:"離 Fire",31:"咸 Influence",32:"恆 Duration",
    33:"遯 Retreat",34:"大壯 Great Power",35:"晉 Progress",36:"明夷 Dimming",
    37:"家人 Family",38:"睽 Opposition",39:"蹇 Obstruction",40:"解 Release",
    41:"損 Decrease",42:"益 Increase",43:"夬 Breakthrough",44:"姤 Meeting",
    45:"萃 Gathering",46:"升 Rising",47:"困 Exhaustion",48:"井 Well",
    49:"革 Revolution",50:"鼎 Cauldron",51:"震 Thunder",52:"艮 Mountain",
    53:"漸 Development",54:"歸妹 Marrying",55:"豐 Abundance",56:"旅 Wandering",
    57:"巽 Wind",58:"兌 Lake",59:"渙 Dispersion",60:"節 Limitation",
    61:"中孚 Inner Truth",62:"小過 Small Excess",63:"既濟 Completion",64:"未濟 Incompletion",
}

HEXAGRAM_TRADING = {
    11: "Peace — excellent for new investments",
    14: "Great Having — wealth acquisition favored",
    34: "Great Power — aggressive trading ok",
    43: "Breakthrough — exit old positions",
    46: "Rising — accumulate, uptrend",
    55: "Abundance — peak, consider taking profit",
    12: "Standstill — avoid market, wait",
    23: "Splitting — stop losses, defensive",
    29: "Danger — extreme caution",
    47: "Exhaustion — close positions",
}

SIX_RELATIVES = ["父母","兄弟","妻財","子孫","官鬼","妻財"]  # simplified 6 positions

# Trigram elements for body calculation
TRIGRAM_ELEMENTS = {
    "乾":"Metal","坤":"Earth","震":"Wood","巽":"Wood",
    "坎":"Water","離":"Fire","艮":"Earth","兌":"Metal"
}

# Clash pairs
CLASH_MAP = {"子":"午","午":"子","丑":"未","未":"丑","寅":"申","申":"寅",
             "卯":"酉","酉":"卯","辰":"戌","戌":"辰","巳":"亥","亥":"巳"}

# Void groups per dasarian (旬首 → 空亡 branches)
# Format: jiazi_start_idx (0-59, step 10) → [void_branch1, void_branch2]
VOID_GROUPS_LIUYAO = [
    (0, ['戌', '亥']),   # 甲子旬: 子丑寅卯辰巳午未申酉 → 戌亥 void
    (10, ['申', '酉']),  # 甲戌旬: 戌亥子丑寅卯辰巳午未 → 申酉 void
    (20, ['午', '未']),  # 甲申旬: 申酉戌亥子丑寅卯辰巳 → 午未 void
    (30, ['辰', '巳']),  # 甲午旬: 午未申酉戌亥子丑寅卯 → 辰巳 void
    (40, ['寅', '卯']),  # 甲辰旬: 辰巳午未申酉戌亥子丑 → 寅卯 void
    (50, ['子', '丑']),  # 甲寅旬: 寅卯辰巳午未申酉戌亥 → 子丑 void
]

STEMS_LY = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
BRANCHES_LY = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']

class LiuYaoEngine:
    """Liu Yao (六爻) Engine — I Ching Six Lines Divination"""
    
    # ✅ King Wen Sequence Lookup Table (BUG-04)
    KING_WEN_TABLE = {
        # ─── Baris 1-8: Hexagram dengan lower trigram 乾(7) ───
        (7, 7): 1,   # 乾為天 Qian - The Creative
        (0, 7): 11,  # 地天泰 Tai - Peace
        (5, 7): 13,  # 天火同人 Tongren - Fellowship
        (2, 7): 6,   # 天水訟 Song - Conflict
        (4, 7): 34,  # 雷天大壯 Dazhuang - Great Power
        (3, 7): 44,  # 天風姤 Gou - Coming to Meet
        (6, 7): 10,  # 天澤履 Lü - Treading
        (1, 7): 33,  # 天山遯 Dun - Retreat
        
        # ─── Baris 2: lower trigram 坤(0) ───
        (7, 0): 12,  # 天地否 Pi - Standstill
        (0, 0): 2,   # 坤為地 Kun - The Receptive
        (5, 0): 35,  # 火地晉 Jin - Progress
        (2, 0): 7,   # 地水師 Shi - The Army
        (4, 0): 16,  # 雷地豫 Yu - Enthusiasm
        (3, 0): 46,  # 地風升 Sheng - Pushing Upward
        (6, 0): 19,  # 地澤臨 Lin - Approach
        (1, 0): 15,  # 地山謙 Qian - Modesty
        
        # ─── Baris 3: lower trigram 離(5) ───
        (7, 5): 14,  # 火天大有 Dayou - Great Possessing
        (0, 5): 36,  # 地火明夷 Mingyi - Darkening
        (5, 5): 30,  # 離為火 Li - The Clinging
        (2, 5): 64,  # 火水未濟 Weiji - Before Completion
        (4, 5): 55,  # 雷火豐 Feng - Abundance
        (3, 5): 37,  # 風火家人 Jiaren - The Family
        (6, 5): 49,  # 澤火革 Ge - Revolution
        (1, 5): 56,  # 火山旅 Lü - The Wanderer
        
        # ─── Baris 4: lower trigram 坎(2) ───
        (7, 2): 5,   # 水天需 Xu - Waiting
        (0, 2): 8,   # 水地比 Bi - Union
        (5, 2): 63,  # 水火既濟 Jiji - After Completion
        (2, 2): 29,  # 坎為水 Kan - The Abysmal
        (4, 2): 40,  # 雷水解 Xie - Deliverance
        (3, 2): 59,  # 風水渙 Huan - Dispersion
        (6, 2): 47,  # 澤水困 Kun - Oppression
        (1, 2): 39,  # 水山蹇 Jian - Obstruction
        
        # ─── Baris 5: lower trigram 震(4) ───
        (7, 4): 25,  # 天雷無妄 Wuwang - Innocence
        (0, 4): 24,  # 地雷復 Fu - Return
        (5, 4): 21,  # 火雷噬嗑 Shike - Biting Through
        (2, 4): 3,   # 水雷屯 Zhun - Difficulty
        (4, 4): 51,  # 震為雷 Zhen - The Arousing
        (3, 4): 42,  # 風雷益 Yi - Increase
        (6, 4): 17,  # 澤雷隨 Sui - Following
        (1, 4): 27,  # 山雷頤 Yi - Nourishment
        
        # ─── Baris 6: lower trigram 巽(3) ───
        (7, 3): 9,   # 風天小畜 Xiaochu - Taming Small
        (0, 3): 20,  # 風地觀 Guan - Contemplation
        (5, 3): 50,  # 火風鼎 Ding - The Cauldron
        (2, 3): 48,  # 水風井 Jing - The Well
        (4, 3): 32,  # 雷風恆 Heng - Duration
        (3, 3): 57,  # 巽為風 Xun - The Gentle
        (6, 3): 28,  # 澤風大過 Daguo - Great Excess
        (1, 3): 18,  # 山風蠱 Gu - Work on Decayed
        
        # ─── Baris 7: lower trigram 兌(6) ───
        (7, 6): 43,  # 澤天夬 Guai - Breakthrough
        (0, 6): 45,  # 澤地萃 Cui - Gathering
        (5, 6): 38,  # 火澤睽 Kui - Opposition
        (2, 6): 60,  # 水澤節 Jie - Limitation
        (4, 6): 54,  # 雷澤歸妹 Guimei - Marrying Maiden
        (3, 6): 61,  # 風澤中孚 Zhongfu - Inner Truth
        (6, 6): 58,  # 兌為澤 Dui - The Joyous
        (1, 6): 31,  # 澤山咸 Xian - Influence
        
        # ─── Baris 8: lower trigram 艮(1) ───
        (7, 1): 26,  # 山天大畜 Dachu - Great Taming
        (0, 1): 23,  # 山地剝 Bo - Splitting Apart
        (5, 1): 22,  # 山火賁 Bi - Grace
        (2, 1): 4,   # 山水蒙 Meng - Youthful Folly
        (4, 1): 62,  # 雷山小過 Xiaoguo - Small Excess
        (3, 1): 53,  # 風山漸 Jian - Development
        (6, 1): 41,  # 山澤損 Sun - Decrease
        (1, 1): 52,  # 艮為山 Gen - Keeping Still
    }

    def _make_seed(self, dt, user_id='', intent='') -> int:
        """v6.2: Multi-source seed for Liu Yao — less deterministic."""
        raw = f"{dt.strftime('%Y%m%d%H')}_{user_id[:8]}_{intent}"
        h = _hashlib.md5(raw.encode()).hexdigest()
        return int(h[:8], 16)  # 32-bit int from MD5

    def cast_hexagram(self, query_date: datetime, query_time) -> Dict:
        # Deterministic seed dari timestamp
        if isinstance(query_time, datetime):
            qt = query_time
        elif isinstance(query_time, time):
            qt = datetime(query_date.year, query_date.month, query_date.day,
                          query_time.hour, query_time.minute)
        else:
            qt = query_date

        seed = self._make_seed(qt, user_id='', intent='liuyao')

        # Simulate 6 coin tosses (each line: 6=old yin, 7=yang, 8=yin, 9=old yang)
        lines = []
        for i in range(6):
            c1 = (seed >> (i * 3))     & 1
            c2 = (seed >> (i * 3 + 1)) & 1
            c3 = (seed >> (i * 3 + 2)) & 1
            val = (c1 + 2) + (c2 + 2) + (c3 + 2)  # 6,7,8,9
            lines.append(val)

        # Convert lines to trigrams then hexagram number
        primary_hex  = self._lines_to_hexagram(lines)
        changing_pos = [i+1 for i, l in enumerate(lines) if l in (6, 9)]
        result_lines  = [9 if l == 6 else (6 if l == 9 else l) for l in lines]
        resulting_hex = self._lines_to_hexagram(result_lines) if changing_pos else primary_hex

        # Six relatives assignment
        body_element = self._get_body_element(primary_hex)
        six_relatives = self._assign_relatives(lines, body_element, query_date=query_date)

        # World line (世爻) = line 1 if hex < 32, line 4 otherwise (simplified)
        world_line = 1 if primary_hex <= 32 else 4

        # Wealth (妻財) line analysis
        wealth_lines = [r for r in six_relatives if r["relative"] == "妻財"]

        return {
            "hexagram":           primary_hex,
            "hexagram_name":      HEXAGRAM_NAMES.get(primary_hex, f"#{primary_hex}"),
            "hexagram_unicode":   self._to_unicode(primary_hex),
            "changing_lines":     changing_pos,
            "resulting_hexagram": resulting_hex,
            "resulting_name":     HEXAGRAM_NAMES.get(resulting_hex, f"#{resulting_hex}"),
            "six_relatives":      six_relatives,
            "world_line":         world_line,
            "body_element":       body_element,
            "wealth_lines":       wealth_lines,
            "judgment":           HEXAGRAM_TRADING.get(primary_hex,
                                   "Proceed with standard caution"),
        }

    def calculate_energy_score(self, chart: Dict, profile: Any = None) -> int:
        score = 50
        wealth_lines = chart.get("wealth_lines", [])
        world_line   = chart.get("world_line", 1)

        if not wealth_lines:
            return 35  # no wealth line = weak

        for wl in wealth_lines:
            pos = wl.get("position", 1)
            is_world     = (pos == world_line)
            is_changing  = wl.get("is_changing", False)
            is_void      = wl.get("is_void", False)
            line_val     = wl.get("value", 7)

            if is_world:    score += 20
            if is_changing: score += 15
            if line_val == 9: score += 5   # old yang — strong active
            if is_void:     score -= 25

        # Siblings (兄弟) on world line = wealth eaten
        for r in chart.get("six_relatives", []):
            if r.get("relative") == "兄弟" and r.get("position") == world_line:
                score -= 15

        # Hexagram quality
        hex_num = chart.get("hexagram", 11)
        good_hex = [11,14,34,43,46,55,13,25,42]
        bad_hex  = [12,23,29,47,6,39]
        if hex_num in good_hex: score += 8
        if hex_num in bad_hex:  score -= 8

        return max(0, min(100, round(score)))

    def _lines_to_hexagram(self, lines: List[int]) -> int:
        # ✅ KODE BENAR — BUG-04: King Wen Sequence Lookup Table
        # Convert 6 lines to binary (yang=1, yin=0)
        bits = [1 if l in (7, 9) else 0 for l in lines]
        # Upper trigram = lines 4,5,6; lower = lines 1,2,3
        upper = bits[5] * 4 + bits[4] * 2 + bits[3]
        lower = bits[2] * 4 + bits[1] * 2 + bits[0]
        
        # Use class-level King Wen Table
        hexagram_num = self.KING_WEN_TABLE.get((upper, lower))
        if hexagram_num is None:
            # Fallback: try to load from JSON file
            import json, os
            kw_path = os.path.join(os.path.dirname(__file__), '../data/king_wen_table.json')
            if os.path.exists(kw_path):
                try:
                    with open(kw_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        mapping = data.get('king_wen_mapping', {})
                        key = f"{upper},{lower}"
                        hexagram_num = mapping.get(key)
                except Exception:
                    pass
        
        # Ultimate fallback to binary formula (less accurate)
        if hexagram_num is None:
            hexagram_num = max(1, min(64, upper * 8 + lower + 1))
        
        return hexagram_num

    def _get_body_element(self, hex_num: int) -> str:
        # ✅ KODE BENAR — BUG-04: Get trigram from King Wen mapping
        # Cari upper trigram dari mapping King Wen
        upper_tri = None
        for (upper, lower), hnum in self.KING_WEN_TABLE.items():
            if hnum == hex_num:
                upper_tri = upper
                break
        
        # Fallback jika tidak ditemukan (seharusnya tidak terjadi)
        if upper_tri is None:
            # Fallback ke formula lama (kurang akurat)
            upper_tri = (hex_num - 1) // 8
        
        trigram_map = {0:"坤",1:"震",2:"坎",3:"艮",4:"巽",5:"離",6:"兌",7:"乾"}
        elem = TRIGRAM_ELEMENTS.get(trigram_map.get(upper_tri, "乾"), "Metal")
        return elem

    def _get_void_branches_for_date(self, query_date: datetime) -> list:
        """
        Hitung void branches (空亡) secara dinamis dari tanggal query.
        Berdasarkan Xun Shou (旬首) dari hari tersebut.
        BUKAN hardcoded 戌亥 seperti kode lama!
        """
        # Hitung Julian Day Number
        y, m, d = query_date.year, query_date.month, query_date.day
        a = (14 - m) // 12
        yr = y + 4800 - a
        mo = m + 12 * a - 3
        jdn = d + (153 * mo + 2) // 5 + 365 * yr + yr // 4 - yr // 100 + yr // 400 - 32045
        
        # Posisi dalam siklus 60 jiazi
        jiazi_pos = (jdn - 2450084 + 40) % 60
        
        # Xun Shou: awal dasarian = jiazi_pos // 10 * 10
        xun_start = (jiazi_pos // 10) * 10
        
        # Cari void branches dari VOID_GROUPS_LIUYAO
        for start_idx, void_branches in VOID_GROUPS_LIUYAO:
            if start_idx == xun_start:
                return void_branches
        
        # Fallback (seharusnya tidak terjadi)
        return ['戌', '亥']

    def _assign_relatives(
        self,
        lines: list,
        body_element: str,
        query_date: datetime = None,  # ← TAMBAH PARAMETER INI
    ) -> list:
        """
        Assign 6 relatives ke 6 lines, dengan void check yang dinamis.
        query_date digunakan untuk kalkulasi void branches yang akurat.
        """
        relatives = []
        branch_start_idx = 0  # simplified: start from 子
        
        # Dynamic void calculation
        if query_date is not None:
            void_branches = self._get_void_branches_for_date(query_date)
        else:
            void_branches = ['戌', '亥']  # ← KODE LAMA, fallback jika tidak ada date

        for i, line_val in enumerate(lines):
            branch = BRANCHES[(branch_start_idx + i) % 12]
            b_elem = BRANCH_ELEMENTS[branch]
            relative = self._get_relative(b_elem, body_element)
            is_void = branch in void_branches  # ← dynamic, bukan hardcoded
            relatives.append({
                "position": i + 1,
                "branch": branch,
                "element": b_elem,
                "relative": relative,
                "value": line_val,
                "is_changing": line_val in (6, 9),
                "is_void": is_void,
                "void_branches": void_branches,  # ← expose untuk debugging
            })
        return relatives

    def _get_relative(self, line_elem: str, body_elem: str) -> str:
        if PRODUCES.get(body_elem) == line_elem:    return "子孫"
        if PRODUCES.get(line_elem) == body_elem:    return "父母"
        if CONTROLS.get(body_elem) == line_elem:    return "妻財"
        if CONTROLS.get(line_elem) == body_elem:    return "官鬼"
        return "兄弟"

    def _to_unicode(self, hex_num: int) -> str:
        # Unicode hexagram block starts at U+4DC0
        return chr(0x4DC0 + hex_num - 1)
