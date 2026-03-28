# backend/app/engines/almanac_engine.py
# Tong Shu / Almanac Engine (通書) — Day Officer & Daily Auspiciousness
# Berdasarkan METAPHYSICS_SPEC.md Section 6

from datetime import datetime
from typing import Dict, Any

BRANCHES       = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
BRANCH_ELEMENTS= {"子":"Water","丑":"Earth","寅":"Wood","卯":"Wood","辰":"Earth",
                   "巳":"Fire","午":"Fire","未":"Earth","申":"Metal","酉":"Metal","戌":"Earth","亥":"Water"}

# 12 Day Officers and their trading scores
DAY_OFFICERS = {
    "建": {"score":5,  "verdict":"★★★",   "trading":"Start new positions",    "allowed":["Open account","Buy stocks"]},
    "除": {"score":5,  "verdict":"★★★",   "trading":"Close old positions",    "allowed":["Stop loss","Rebalance"]},
    "滿": {"score":5,  "verdict":"★★★",   "trading":"Take profit",            "allowed":["Sell at high","Collect gains"]},
    "平": {"score":3,  "verdict":"★★★",   "trading":"Sideways play",          "allowed":["Options neutral","Hold"]},
    "定": {"score":5,  "verdict":"★★★",   "trading":"Long-term entry",        "allowed":["DCA","Accumulate"]},
    "執": {"score":0,  "verdict":"★★",    "trading":"Hold only",              "allowed":["Monitor","No new trades"]},
    "破": {"score":-20,"verdict":"☆",     "trading":"AVOID — broken day",     "allowed":[]},
    "危": {"score":-10,"verdict":"☆",     "trading":"Danger — extreme caution","allowed":["Emergency exit only"]},
    "成": {"score":15, "verdict":"★★★★",  "trading":"BEST — full action",     "allowed":["Open large positions","Contracts"]},
    "收": {"score":8,  "verdict":"★★★",   "trading":"Receive & collect",      "allowed":["Collect dividends","Receive proceeds"]},
    "開": {"score":12, "verdict":"★★★★",  "trading":"Open & expand",          "allowed":["Breakout entry","IPO","Grand opening"]},
    "閉": {"score":-5, "verdict":"★",     "trading":"Close only",             "allowed":["Exit positions only"]},
}
OFFICER_SEQUENCE = ["建","除","滿","平","定","執","破","危","成","收","開","閉"]

# Yellow Belt (黃道) stars — auspicious
YELLOW_BELT = ["青龍","明堂","金匱","天德","玉堂","司命"]
# Black Belt (黑道) stars — inauspicious
BLACK_BELT  = ["天刑","朱雀","白虎","天牢","玄武","勾陳"]

# Yellow/Black belt by branch (simplified monthly cycle)
BELT_BY_BRANCH = {
    "子":"青龍","丑":"明堂","寅":"天刑","卯":"朱雀","辰":"金匱","巳":"天德",
    "午":"白虎","未":"玉堂","申":"天牢","酉":"玄武","戌":"司命","亥":"勾陳"
}

CLASH_MAP = {"子":"午","午":"子","丑":"未","未":"丑","寅":"申","申":"寅",
             "卯":"酉","酉":"卯","辰":"戌","戌":"辰","巳":"亥","亥":"巳"}

# 28 Lunar Mansions (二十八宿) — v6.2
LUNAR_MANSIONS_QUALITY = {
    '角': 'good', '亢': 'neutral', '氐': 'good', '房': 'good',
    '心': 'good', '尾': 'good', '箕': 'good', '斗': 'neutral',
    '牛': 'neutral', '女': 'neutral', '虛': 'bad', '危': 'bad',
    '室': 'good', '壁': 'good', '奎': 'neutral', '婁': 'good',
    '胃': 'neutral', '昂': 'neutral', '畢': 'good', '觜': 'neutral',
    '參': 'neutral', '井': 'good', '鬼': 'bad', '柳': 'bad',
    '星': 'neutral', '張': 'good', '翼': 'bad', '軫': 'neutral',
}
LUNAR_MANSION_LIST = list(LUNAR_MANSIONS_QUALITY.keys())

STEMS = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]


class AlmanacEngine:
    """Tong Shu / Almanac Engine — Daily Auspiciousness Filter"""

    def calculate_chart(self, query_date: datetime) -> Dict:
        # Get day branch (from Ba Zi day pillar)
        day_branch = self._get_day_branch(query_date)
        day_stem   = self._get_day_stem(query_date)

        # Day Officer (12-cycle based on branch)
        officer = self._get_day_officer(day_branch, query_date.month)

        # Yellow/Black belt
        belt_star = BELT_BY_BRANCH.get(day_branch, "明堂")
        is_yellow = belt_star in YELLOW_BELT
        is_black  = belt_star in BLACK_BELT

        # Sha direction (inauspicious direction for today)
        sha_dir = self._get_sha_direction(day_branch)

        officer_info = DAY_OFFICERS.get(officer, DAY_OFFICERS["平"])

        return {
            "day_branch":    day_branch,
            "day_stem":      day_stem,
            "day_officer":   officer,
            "officer_info":  officer_info,
            "belt_star":     belt_star,
            "is_yellow_belt": is_yellow,
            "is_black_belt":  is_black,
            "sha_direction":  sha_dir,
            "base_modifier":  officer_info["score"],
            "is_break_day":   officer == "破",
            "is_danger_day":  officer == "危",
        }

    def calculate_modifier(self, chart: Dict, user_birth_branch: str = None) -> int:
        """Return almanac modifier: -20 to +20"""
        modifier = chart.get("base_modifier", 0)
        modifier = max(-20, min(20, modifier))

        # Belt modifier
        if chart.get("is_yellow_belt"): modifier += 5
        elif chart.get("is_black_belt"): modifier -= 8

        # Personal clash
        if user_birth_branch:
            day_branch = chart.get("day_branch","子")
            if CLASH_MAP.get(user_birth_branch) == day_branch:
                modifier -= 12

        return max(-20, min(20, round(modifier)))

    def _get_day_branch(self, date: datetime) -> str:
        # Simplified: use day of month to map to branch cycle
        jdn = self._gregorian_to_jdn(date.year, date.month, date.day)
        idx = (jdn - 2450084 + 40) % 12
        return BRANCHES[idx % 12]

    def _get_day_stem(self, date: datetime) -> str:
        jdn = self._gregorian_to_jdn(date.year, date.month, date.day)
        idx = (jdn - 2450084 + 40) % 10
        return STEMS[idx % 10]

    def _gregorian_to_jdn(self, year: int, month: int, day: int) -> int:
        a = (14 - month) // 12
        y = year + 4800 - a
        m = month + 12 * a - 3
        return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045

    def _get_day_officer(self, day_branch: str, month: int) -> str:
        """Officer based on branch index + month offset"""
        branch_idx = BRANCHES.index(day_branch)
        # Month start officer varies; simplified: Tiger month (寅) = 建
        month_offset = (month - 2) % 12
        officer_idx  = (branch_idx + month_offset) % 12
        return OFFICER_SEQUENCE[officer_idx]

    def _get_sha_direction(self, day_branch: str) -> str:
        sha_map = {
            "子":"S","丑":"E","寅":"N","卯":"W","辰":"S","巳":"E",
            "午":"N","未":"W","申":"S","酉":"E","戌":"N","亥":"W"
        }
        return sha_map.get(day_branch, "N")

    def get_lunar_mansion(self, jdn: int) -> dict:
        """Get the Lunar Mansion (二十八宿) for a given Julian Day Number."""
        # Reference: JDN 2451545 (Jan 1.5 2000) = mansion index 10 (虛)
        ref_jdn = 2451545
        idx = ((jdn - ref_jdn) % 28 + 28) % 28
        mansion = LUNAR_MANSION_LIST[idx]
        quality = LUNAR_MANSIONS_QUALITY[mansion]
        return {
            'mansion': mansion,
            'quality': quality,
            'trading_note': {'good':'Favorable for trading',
                             'neutral':'Neutral',
                             'bad':'Avoid trading'}[quality]
        }
